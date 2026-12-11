# -*- coding: utf-8 -*-
# 验收修正（最后执行；文件名 sZZb 排在 sZZ_route 之后）。和 qa_check.py 用同一套判断：
#   1. 散布楼 × 场景构件（桥、坡道、站台、交通核、场景楼、残骸……）三角面相交、深度 ≥ 0.5 m：删掉散布楼（大楼连同附件和窗一起删，小附件单删）。
#      设计上就该相接的不算：楼板、桁架、柱子、塔、沙地这些支撑面；立面细部（ZX）；路边杂物（在 sZY 里按落点规则处理）。
#   2. 悬空（和 qa_check 的 D 项用同一张支撑图 qa_graph.py，默认全查）：连不到锚点的“团”先贴上（≤0.6 m）、再落地（≤40 m 的团），
#      落不下去的删掉；更大的团打印出来，在源头修。设计上悬挂的（钢索吊着的残板、冰棱、飞机、光环……）不动。
# 只改几何，不碰随机数。
import numpy as _np
from mathutils.bvhtree import BVHTree as _BVH
RES.hide_viewport = True
_dgQ = bpy.context.evaluated_depsgraph_get(); _dgQ.update()
_GQ = {}
def _geo(ob):
    if ob.name in _GQ:
        return _GQ[ob.name]
    me = ob.data
    me.calc_loop_triangles()
    nv, nt = len(me.vertices), len(me.loop_triangles)
    co = _np.empty(nv * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = _np.array(ob.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    tri = _np.empty(nt * 3, _np.int64); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
    lab = _np.arange(nv)
    if nt:
        for _ in range(200):
            old = lab.copy(); mm = _np.minimum(_np.minimum(lab[tri[:, 0]], lab[tri[:, 1]]), lab[tri[:, 2]])
            for k in range(3):
                _np.minimum.at(lab, tri[:, k], mm)
            lab = lab[lab]
            if _np.array_equal(lab, old):
                break
    u, inv = _np.unique(lab, return_inverse=True)
    g = {"co": co, "tri": tri, "vis": inv, "nis": len(u), "tis": inv[tri[:, 0]] if nt else _np.zeros(0, _np.int64)}
    bmin = _np.full((len(u), 3), _np.inf); bmax = _np.full((len(u), 3), -_np.inf)
    _np.minimum.at(bmin, inv, co); _np.maximum.at(bmax, inv, co)
    g["bmin"], g["bmax"] = bmin, bmax
    g["omin"] = co.min(0) if nv else _np.zeros(3); g["omax"] = co.max(0) if nv else _np.zeros(3)
    g["bvh"] = _BVH.FromPolygons([tuple(v) for v in co], [tuple(t) for t in tri], all_triangles=True) if nt else None
    _GQ[ob.name] = g
    return g
def _bbhit(a0, a1, b0, b1, pad=0.0):
    return bool(_np.all(a0 - pad <= b1) and _np.all(b0 - pad <= a1))

import re as _re
_SKIPQ = _re.compile(r"^(标记 |预留_|96 |路线)|_窗$|_窗格$|窗与管口|门窗|_玻璃$|水面$|光环$|发光体块$|^海 Sea$|暗部|暗洞|破口$|破洞$|冰棱")
_SUPPQ = _re.compile(r"积雪|_楼板 Plate$|_桁架 Truss$|^沙地|_碎片与台地$|_碎片支撑$|_边缘破损 Broken edge$|_边缘护墙 Parapets$|_支柱 Pillars$|^ZU |_底部管线 Under-pipes$|^基干塔\d$|^联络塔0\d$|^70 |^L0工地_骨架$|楼板分缝|^ZX |^路边 |^ZW 破损柱")
_DEBQ = _re.compile(r"^ZW |残骸|瓦砾|碎块|碎片$|^27 |塌落|断柱|散落构件|断梁|^28 战车$|坠毁|^44 (倾倒楼板|板底残余与钢筋|粗管|齿轮机械)|^45 残柱|^06 倒楼$|^06 倒楼_外露柱与钢筋$|^TW |^13 杂物$|^20 杂物$|^02 战场杂物$|^04 台地断边钢筋$|^14 停机坪断钢柱$|^41 T形桩$|^41 斜柱林$|^L0工地_斜插柱与断柱$|^21 联络塔09 断塔残骸$")
_WHITEQ = _re.compile(r"垂挂|挂着|冰棱|飞机|底部管线|云顶|吊|^70 对岸|^08 L2南缘|^E4|外挂楼|^16 |^70 楼板碎片$|^44 履带摩托")
_ALLQ = [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and not _SKIPQ.search(o.name)]
_SCAT = [o for c in TOPC.values() for cc in c.children if cc.name.endswith("_建筑") for o in cc.objects if o.type == "MESH" and not o.name.endswith("_窗")]
_SCATN = {o.name for o in _SCAT}

# ------------------------------------------------------------------ 1. 散布楼 × 场景构件
_dead = {}                                                     # 物体名 → 要删的连通块号
_n_pairs = 0
for a in _ALLQ:
    if a.name in _SCATN or _SUPPQ.search(a.name):
        continue
    ga = _geo(a)
    if ga["bvh"] is None:
        continue
    for b in _SCAT:
        gb = _geo(b)
        if gb["bvh"] is None or not _bbhit(ga["omin"], ga["omax"], gb["omin"], gb["omax"]):
            continue
        for i, j in ga["bvh"].overlap(gb["bvh"]):
            ia, ib = int(ga["tis"][i]), int(gb["tis"][j])
            lo = _np.maximum(ga["bmin"][ia], gb["bmin"][ib]); hi = _np.minimum(ga["bmax"][ia], gb["bmax"][ib])
            if (hi - lo).min() >= 0.5:
                _dead.setdefault(b.name, set()).add(ib); _n_pairs += 1
_n_big = _n_small = 0
_BIGBOX, _SMALL = {}, {}
for bn, isls in _dead.items():
    gb = _GQ[bn]; lid = bn.split("_")[0]
    for ib in isls:
        d = gb["bmax"][ib] - gb["bmin"][ib]
        if d[2] > 4 or d[0] * d[1] > 40:
            _BIGBOX.setdefault(lid, []).append(tuple(float(v) for v in (gb["bmin"][ib][0], gb["bmax"][ib][0], gb["bmin"][ib][1], gb["bmax"][ib][1])))
        else:
            _SMALL.setdefault(bn, set()).update(_np.nonzero(gb["vis"] == ib)[0].tolist()); _n_small += 1
for bn, vid in _SMALL.items():                                 # 小附件：同一个物体里的一次删完（删了顶点编号会变）
    ob = bpy.data.objects[bn]; bm_ = bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table()
    bmesh.ops.delete(bm_, geom=[bm_.verts[k] for k in vid], context="VERTS"); bm_.to_mesh(ob.data); ob.data.update(); bm_.free()
    _GQ.pop(bn, None)
for lid, boxes in _BIGBOX.items():
    def _keep_q(cx, cy, z0, z1, bb, boxes=boxes):
        return not any(abs(bb[0] - q[0]) < 0.05 and abs(bb[1] - q[1]) < 0.05 and abs(bb[2] - q[2]) < 0.05 and abs(bb[3] - q[3]) < 0.05 for q in boxes)
    _n_big += thin_scatter(lid, _keep_q, with_bbox=True)
for o in _SCAT:
    _GQ.pop(o.name, None)
print("   QA fix: scatter vs scene clips %d pairs → removed %d buildings, %d attachments" % (_n_pairs, _n_big, _n_small))

# ------------------------------------------------------------------ 1b. 路边杂物（sZY）压进楼、墙、石像的：删掉那一小堆
_n_rd = 0
for b in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("路边 ") and not o.name.endswith("楼板分缝")]:
    gb = _geo(b); kill = set()
    for a in _ALLQ:
        if a.name.startswith("路边 ") or _SUPPQ.search(a.name) and not a.name.startswith("ZX "):
            continue
        ga = _geo(a)
        if ga["bvh"] is None or gb["bvh"] is None or not _bbhit(ga["omin"], ga["omax"], gb["omin"], gb["omax"]):
            continue
        for i, j in ga["bvh"].overlap(gb["bvh"]):
            ia, ib = int(ga["tis"][i]), int(gb["tis"][j])
            lo = _np.maximum(ga["bmin"][ia], gb["bmin"][ib]); hi = _np.minimum(ga["bmax"][ia], gb["bmax"][ib])
            if (hi - lo).min() >= 0.5:
                kill.add(ib)
    if kill:
        vid = set(_np.nonzero(_np.isin(gb["vis"], list(kill)))[0].tolist())
        bm_ = bmesh.new(); bm_.from_mesh(b.data); bm_.verts.ensure_lookup_table()
        bmesh.ops.delete(bm_, geom=[bm_.verts[k] for k in vid], context="VERTS"); bm_.to_mesh(b.data); b.data.update(); bm_.free()
        _GQ.pop(b.name, None); _n_rd += len(kill)
print("   QA fix: route dressing pieces removed", _n_rd)

# ------------------------------------------------------------------ 2. 悬空（和 qa_check 的 D 项同一张支撑图，qa_graph.py）
# 默认全查：通过接触链连不到锚点（楼板、沙地、基干塔、联络塔塔身、支柱、水面、散布楼、白名单）的“团”，整团处理：
#   a. 贴上：团外 0.6 m 以内有东西（“差一点没贴上”；>40 m 的大构件放宽到 2 m）——整团沿最近点方向挪过去，挪到离它 0.05 m；
#   b. 落地：团的最大尺寸 ≤40 m——最低的十几个顶点向下打射线（穿过团自己），整团落到最近的支撑面上，压进去 0.15 m；
#      下面是空的、离下面 80 m 以上、或者是悬在 3 m 以上的细钢筋 / 细杆，删掉；落下去会压在动线上的，删掉；
#   c. 更大的团：远景外延（70 开头）的删掉，其余不自动处理（应该在源头修），打印出来。
#   远景外延（70 开头，除了“塌落斜板与碎块”）在 qa_graph 里算锚点，不查也不改。
# 跑几遍：上面压着的团，下面的团落下去以后它也要跟着处理。
import importlib as _il, qa_graph as _qg
_il.reload(_qg)
_RTQ = []                                                       # 路线线段（带高度）
for r_ in S["route"]:
    _pp = [(p[0], p[1], p[2] if len(p) > 2 else Z[r_["layer"]]) for p in r_["pts"]]
    _RTQ += list(zip(_pp, _pp[1:]))
def _on_route_q(b0, b1, dz, m=3.0):
    """落下 dz 以后，这块的范围是不是压在路线 m 米以内（同一高度；按线段距离）"""
    z0, z1 = b0[2] - dz, b1[2] - dz; cx, cy = (b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2; rr_ = max(b1[0] - b0[0], b1[1] - b0[1]) / 2 + m
    for (pa, pb) in _RTQ:
        if min(pa[2], pb[2]) - 2 <= z1 + 1 and max(pa[2], pb[2]) + 2 >= z0 and seg_dist(cx, cy, pa[:2], pb[:2]) < rr_:
            return True
    return False
def _drop_gap(SG, cl):
    """团最低的十几个顶点向下打射线（穿过团自己和别的悬空的东西），返回落到有支撑的面上的最小落差；没有返回 None"""
    mem = set(cl["members"]); pts = []
    for (n, i) in cl["members"]:
        g = SG.G[n]; pts.append(g.co[g.vis == i])
    pts = _np.concatenate(pts); pts = pts[_np.argsort(pts[:, 2])[:16]]
    best = None
    for p in pts:
        org0 = Vector((p[0], p[1], p[2] - 0.02))
        for ob in SG.objs:
            h = SG.G[ob.name]
            if not (h.omin[0] <= p[0] <= h.omax[0] and h.omin[1] <= p[1] <= h.omax[1] and h.omin[2] < p[2]):
                continue
            org = org0.copy()
            for _ in range(6):
                loc, nrm, fi, d = h.bvh.ray_cast(org, Vector((0, 0, -1)))
                if loc is None:
                    break
                if (ob.name, int(h.tis[fi])) in mem or not SG.anc[SG.find(SG.off[ob.name] + int(h.tis[fi]))]:   # 穿过团自己，也穿过别的悬空的东西（只落在有支撑的面上）
                    org = loc - Vector((0, 0, 0.02)); continue
                gap = p[2] - loc.z
                if best is None or gap < best:
                    best = gap
                break
    return best
_stat = {"snap": 0, "drop": 0, "del": 0, "big": 0}; _by_obj = {}; _big = []; _act = {}
def _note(cl, what):
    k_ = (cl["objs"][0], what); _act[k_] = _act.get(k_, 0) + 1
    if os.environ.get("GLT_QA_DEBUG") and any(n.startswith(os.environ["GLT_QA_DEBUG"]) for n in cl["objs"]):   # 调试：打印指定模块被自动处理的团
        print("   QA debug:", what, cl["objs"][:3], [round(float(v), 1) for v in cl["lo"]], [round(float(v), 1) for v in cl["hi"]])
for _pass in range(6):
    _dgQ.update()
    SG = _qg.SupportGraph(bpy.data.objects, _dgQ, 0.3, log=lambda m: None)
    cls = SG.clusters()
    print("   QA fix pass %d: %d floating clusters" % (_pass, len(cls)))
    if not cls:
        break
    _mv = {}; _kl = {}; _big = []
    for cl in cls:
        size = cl["hi"] - cl["lo"]
        nr = SG.nearest(cl, 2.0 if size.max() > 40 else 0.6)              # 大构件（>40 m）没对齐 2 m 以内的也贴上：在这个尺度上看不出来
        if nr is not None:
            d_, p_, q_ = nr
            delta = (q_ - p_) * ((d_ - 0.05) / d_) if d_ > 0.06 else Vector((0, 0, 0))
            for (n, i) in cl["members"]:
                _mv.setdefault(n, []).append((i, delta))
            _stat["snap"] += 1; _by_obj[cl["objs"][0]] = _by_obj.get(cl["objs"][0], 0) + 1; _note(cl, "贴上")
            continue
        if size.max() > 40:
            if all(n.startswith("70 ") for n in cl["objs"]):           # 远景外延的大块（只有“70 塌落斜板与碎块”会进来）：删掉
                for (n, i) in cl["members"]:
                    _kl.setdefault(n, []).append(i)
                _stat["del"] += 1; _by_obj[cl["objs"][0]] = _by_obj.get(cl["objs"][0], 0) + 1; _note(cl, "删除")
            else:
                _big.append(cl)
            continue
        gap = _drop_gap(SG, cl)
        thin = size.max() < 6 and sorted(size)[1] < 0.8
        if gap is None or gap > 80 or (thin and gap > 3) or (gap > 2.0 and _on_route_q(cl["lo"], cl["hi"], gap - 0.15)):
            for (n, i) in cl["members"]:
                _kl.setdefault(n, []).append(i)
            _stat["del"] += 1; _note(cl, "删除")
        else:
            for (n, i) in cl["members"]:
                _mv.setdefault(n, []).append((i, Vector((0, 0, -(gap - 0.15)))))
            _stat["drop"] += 1; _note(cl, "落地")
        _by_obj[cl["objs"][0]] = _by_obj.get(cl["objs"][0], 0) + 1
    for n in set(_mv) | set(_kl):
        ob = bpy.data.objects[n]; g = SG.G[n]
        if len(ob.data.vertices) != len(g.co):
            print("   QA fix: %s 的网格和求值结果对不上，跳过" % n); continue
        bm_ = bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table()
        Minv = ob.matrix_world.inverted().to_3x3()
        for (i, delta) in _mv.get(n, []):
            dl = Minv @ delta
            for k in _np.nonzero(g.vis == i)[0]:
                bm_.verts[int(k)].co += dl
        kill = [bm_.verts[int(k)] for i in _kl.get(n, []) for k in _np.nonzero(g.vis == i)[0]]
        if kill:
            bmesh.ops.delete(bm_, geom=kill, context="VERTS")
        bm_.to_mesh(ob.data); ob.data.update(); bm_.free()
    if not _mv and not _kl:
        break
_stat["big"] = len(_big)
print("   QA fix: floating clusters snapped %(snap)d, dropped %(drop)d, removed %(del)d, left (too big, fix at source) %(big)d" % _stat)
print("   QA fix floating by object:", dict(sorted(_by_obj.items(), key=lambda kv: -kv[1])[:40]))
print("   QA fix floating actions:", {"%s/%s" % k_: v for k_, v in sorted(_act.items(), key=lambda kv: -kv[1])})
for cl in _big:
    print("     big floating:", cl["objs"][:3], [round(float(v)) for v in cl["lo"]], [round(float(v)) for v in cl["hi"] - cl["lo"]])
RES.hide_viewport = False
