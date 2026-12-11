# -*- coding: utf-8 -*-
"""悬空判断用的“支撑图”（qa_check.py 的 D 项和构建末尾的 scenes/sZZb_qa_fix.py 共用，保证是同一套判断）。

- 节点 = 每个物体的连通块。
- 锚点 = 楼板、沙地、基干塔、联络塔塔身、各层支柱、外延 L1 楼板和柱、水面（D_ANCHOR）；
  散布楼（立在楼板上，不查但可以当支撑）；白名单（设计上悬挂的，WHITE_FLOAT）。
- 两块之间有接触就连一条边：三角面相交；一块往下挪 GAP 后和另一块相交（= 搭在上面）；
  顶点离另一块 ≤GAP；整块嵌在另一块里面（从最低点往下打射线，先打到朝下的面）。
- 通过接触链连不到锚点的连通块按“团”（并查集的根）返回。
- 完全不进图：标记、预留线框、占位、海面、窗和玻璃（D_EXCLUDE）。
- 进图、能传导支撑、但不单独报告：暗部贴片等（D_SILENT）。
"""
import re
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

GAP = 0.3
WHITE_FLOAT = re.compile(r"垂挂|挂着|冰棱|飞机|底部管线|云顶|吊|^70 对岸|^08 L2南缘|^E4|外挂楼|^16 |光环")   # 设计上悬挂/悬空的东西（含 10 神像光环）
D_EXCLUDE = re.compile(r"^(标记 |预留_|96 |海 Sea$|路线)|_窗$|_窗格$|窗与管口|门窗|_玻璃$|车窗")   # 不进支撑图
D_SILENT = re.compile(r"暗部|暗洞|破口$|破洞$|热水$")                                               # 不单独报告，但进图、能传导支撑
# 远景外延（70 开头）只追求视觉效果，不查悬空、构建末尾也不自动改它（柱到柱主梁和自动落地/删除会让它显得太“重”）。
# 只有“70 塌落斜板与碎块”例外：散落的碎块落到沙地上。
D_ANCHOR = re.compile(r"_楼板 Plate$|^沙地|^基干塔\d$|^联络塔0\d$|_支柱 Pillars$|^70 (?!塌落斜板与碎块$)|水面$")
D_PLATEPART = re.compile(r"_(楼板 Plate|桁架 Truss|支柱 Pillars|边缘护墙 Parapets|边缘破损 Broken edge|底部管线 Under-pipes|碎片与台地|碎片支撑)$")
SCATTER = re.compile(r"^L(0|1|2|3|4|5|5U)_")


def kind_of(n):
    if D_ANCHOR.search(n):
        return "anchor"
    if SCATTER.search(n) and not D_PLATEPART.search(n) and not D_SILENT.search(n):
        return "scatter"
    if WHITE_FLOAT.search(n):
        return "white"
    if D_SILENT.search(n):
        return "silent"
    return "check"


class G:
    pass


def geo(ob, dg):
    """世界坐标的顶点、三角形、连通块（按三角形共享顶点）、BVH。用求值后的网格（顶点顺序和 ob.data 一样，物体上没有修改器）。"""
    ev = ob.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles()
    nv, nt = len(me.vertices), len(me.loop_triangles)
    g = G(); g.name = ob.name
    co = np.empty(nv * 3, np.float64); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    tri = np.empty(nt * 3, np.int64); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
    ev.to_mesh_clear()
    g.co, g.tri = co, tri
    lab = np.arange(nv)
    if nt:
        for _ in range(200):
            old = lab.copy()
            m = np.minimum(np.minimum(lab[tri[:, 0]], lab[tri[:, 1]]), lab[tri[:, 2]])
            for k in range(3):
                np.minimum.at(lab, tri[:, k], m)
            lab = lab[lab]
            if np.array_equal(lab, old):
                break
    u, inv = np.unique(lab, return_inverse=True)
    g.vis = inv; g.nis = len(u)
    g.tis = inv[tri[:, 0]] if nt else np.zeros(0, np.int64)
    bmin = np.full((g.nis, 3), np.inf); bmax = np.full((g.nis, 3), -np.inf)
    np.minimum.at(bmin, inv, co); np.maximum.at(bmax, inv, co)
    g.bmin, g.bmax = bmin, bmax
    g.omin = co.min(0) if nv else np.zeros(3); g.omax = co.max(0) if nv else np.zeros(3)
    g.bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(t) for t in tri], all_triangles=True) if nt else None
    return g


def bb_hit(a0, a1, b0, b1, pad=0.0):
    return bool(np.all(a0 - pad <= b1) and np.all(b0 - pad <= a1))


class SupportGraph:
    def __init__(self, objects, dg, gap=GAP, log=print):
        self.gap = gap
        self.objs = [ob for ob in objects if ob.type == "MESH" and ob.visible_get() and not D_EXCLUDE.search(ob.name)]
        self.kind = {ob.name: kind_of(ob.name) for ob in self.objs}
        self.G = {}
        for ob in self.objs:
            g = geo(ob, dg)
            if g.bvh is not None:
                self.G[ob.name] = g
        self.objs = [ob for ob in self.objs if ob.name in self.G]
        self.off, tot = {}, 0
        for ob in self.objs:
            self.off[ob.name] = tot; tot += self.G[ob.name].nis
        self.par = np.arange(tot); self.anc = np.zeros(tot, bool)
        for ob in self.objs:
            g = self.G[ob.name]; o_ = self.off[ob.name]
            if self.kind[ob.name] not in ("check", "silent"):
                self.anc[o_:o_ + g.nis] = True
            else:
                sz = (g.bmax - g.bmin).max(1)
                self.anc[o_:o_ + g.nis] |= (sz < 0.15) | (g.bmin[:, 2] < 0.5)   # 太小的不管；落在海里 / 沙地标高（海里没有海床几何）
        self.chk = [ob for ob in self.objs if self.kind[ob.name] in ("check", "silent")]
        self._edges()
        log("   support graph: contact edges done")
        self._fallback()
        log("   support graph: fallback done")

    def find(self, a):
        par = self.par; r = a
        while par[r] != r:
            r = par[r]
        while par[a] != r:
            par[a], a = r, par[a]
        return r

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.par[ra] = rb; self.anc[rb] = self.anc[rb] or self.anc[ra]

    def _dn(self, g):
        if not hasattr(g, "bvh_dn"):
            g.bvh_dn = BVHTree.FromPolygons([tuple(v) for v in g.co - np.array([0, 0, self.gap + 0.05])], [tuple(t) for t in g.tri], all_triangles=True)   # 多挪 5 cm：正好离 GAP 的面挪下去是共面，查不出相交
        return g.bvh_dn

    def _link(self, gA, oA, gB, oB, prs):
        if not prs:
            return
        a = np.array(prs, np.int64)
        ia, ib = gA.tis[a[:, 0]] + oA, gB.tis[a[:, 1]] + oB
        m = ia != ib
        for x_, y_ in set(zip(ia[m].tolist(), ib[m].tolist())):
            self.union(x_, y_)

    def _edges(self):
        dz = np.array([0, 0, self.gap + 0.05])
        for ob in self.chk:
            gA = self.G[ob.name]; oA = self.off[ob.name]
            self._link(gA, oA, gA, oA, gA.bvh.overlap(gA.bvh)); self._link(gA, oA, gA, oA, self._dn(gA).overlap(gA.bvh))
            for o2 in self.objs:
                if o2 is ob:
                    continue
                gB = self.G[o2.name]
                if not bb_hit(gA.omin - dz, gA.omax, gB.omin, gB.omax, 0.01):
                    continue
                oB = self.off[o2.name]
                self._link(gA, oA, gB, oB, gA.bvh.overlap(gB.bvh)); self._link(gA, oA, gB, oB, self._dn(gA).overlap(gB.bvh))

    def _fallback(self):
        """只对还没连到锚点的块：顶点离别的团 ≤GAP；整块嵌在别的东西里。只认通向别的团的接触。"""
        GAPv = self.gap
        for it in range(8):
            changed = False
            for ob in self.chk:
                g = self.G[ob.name]; o_ = self.off[ob.name]
                for isl in range(g.nis):
                    if self.anc[self.find(o_ + isl)]:
                        continue
                    me_ = self.find(o_ + isl)
                    vid = np.nonzero(g.vis == isl)[0]; pts = g.co[vid]; b0, b1 = g.bmin[isl], g.bmax[isl]
                    if len(pts) > 400:
                        pts = pts[:: len(pts) // 400 + 1]
                    hit = None
                    for p in pts:
                        for (_, _, fi, _) in g.bvh.find_nearest_range(Vector(p), GAPv):
                            if fi is not None and g.tis[fi] != isl and self.find(o_ + int(g.tis[fi])) != me_:
                                hit = o_ + int(g.tis[fi]); break
                        if hit is not None:
                            break
                    if hit is None:
                        for o2 in self.objs:
                            if o2 is ob:
                                continue
                            h = self.G[o2.name]; oo_ = self.off[o2.name]
                            if not bb_hit(b0, b1, h.omin, h.omax, GAPv):
                                continue
                            for p in pts:
                                for (_, _, fi, _) in h.bvh.find_nearest_range(Vector(p), GAPv):
                                    if fi is not None and self.find(oo_ + int(h.tis[fi])) != me_:
                                        hit = oo_ + int(h.tis[fi]); break
                                if hit is not None:
                                    break
                            if hit is not None:
                                break
                    if hit is None:
                        lo = g.co[vid][np.argmin(g.co[vid][:, 2])]; org = Vector((lo[0], lo[1], lo[2] - 0.01)); best = None
                        for o2 in self.objs:
                            h = self.G[o2.name]
                            if not (h.omin[0] <= org.x <= h.omax[0] and h.omin[1] <= org.y <= h.omax[1] and h.omin[2] <= org.z):
                                continue
                            loc, nrm, fi, dist = h.bvh.ray_cast(org, Vector((0, 0, -1)))
                            if loc is not None and self.find(self.off[o2.name] + int(h.tis[fi])) != me_ and (best is None or dist < best[0]):
                                best = (dist, nrm, self.off[o2.name] + int(h.tis[fi]))
                        if best is not None and best[1].z < -0.2:
                            hit = best[2]
                    if hit is not None:
                        self.union(o_ + isl, hit); changed = True
            if not changed:
                break

    def clusters(self):
        """连不到锚点的团：[{members: [(物体名, 连通块号)], lo, hi, objs}]，只含 check 物体的块（silent 的块不报告）"""
        groups = {}
        for ob in self.chk:
            if self.kind[ob.name] != "check":
                continue
            g = self.G[ob.name]; o_ = self.off[ob.name]
            for i in range(g.nis):
                r_ = self.find(o_ + i)
                if not self.anc[r_]:
                    groups.setdefault(r_, []).append((ob.name, i))
        out = []
        for r_, mem in groups.items():
            lo = np.min([self.G[n].bmin[i] for n, i in mem], 0); hi = np.max([self.G[n].bmax[i] for n, i in mem], 0)
            out.append({"root": int(r_), "members": mem, "lo": lo, "hi": hi, "objs": sorted({n for n, _ in mem})})
        return out

    def nearest(self, cl, maxd):
        """团到“有支撑的”几何（连到锚点的块）的最近距离（≤maxd），返回 (距离, 团上的点, 团外的点) 或 None"""
        mem = set(cl["members"]); best = None
        lo, hi = cl["lo"] - maxd, cl["hi"] + maxd
        for (n, i) in cl["members"]:
            g = self.G[n]; pts = g.co[g.vis == i]
            if len(pts) > 200:
                pts = pts[:: len(pts) // 200 + 1]
            for ob in self.objs:
                h = self.G[ob.name]
                if not bb_hit(lo, hi, h.omin, h.omax):
                    continue
                for p in pts:
                    for (q, _, fi, d) in h.bvh.find_nearest_range(Vector(p), maxd if best is None else best[0]):
                        if fi is not None and (best is None or d < best[0]) and (ob.name, int(h.tis[fi])) not in mem \
                                and self.anc[self.find(self.off[ob.name] + int(h.tis[fi]))]:
                            best = (d, Vector(p), q)
        return best
