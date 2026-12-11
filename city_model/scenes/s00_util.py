# -*- coding: utf-8 -*-
# 精修场景共用工具（文件名以 s00 开头，最先执行）。不使用全局随机数 R。
import bmesh as _bmesh
# 场景模块里的“截图看不看得见”判断用的是视口 depsgraph 的射线；“95 精修预留”的线框盒在渲染里是隐藏的，却会挡住射线，
# 让被它们挡住的东西被误判成“看不见”。构建期间先把它从视口里隐藏（不进 depsgraph），sZZ_route.py 最后再恢复。
RES.hide_viewport = True

def clear_scatter(lid, poly, zmax=None, names=None):
    """删除某层已生成的散布楼房里、落在 poly 平面范围内的整栋楼（按网格连通块判断，看中心点）。
    只改几何，不影响随机数流和其他楼的位置。names: 只处理名字以这些前缀开头的物体（默认：该层集合里的所有“建筑”物体）。"""
    top = TOPC.get(lid)
    if top is None:
        return 0
    obs = [o for c in top.children if c.name.endswith("_建筑") for o in c.objects if o.type == "MESH"]
    if names:
        obs = [o for o in obs if o.name.startswith(tuple(names))]
    removed = 0
    for ob in obs:
        bm_ = _bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table()
        seen, kill = set(), []
        for v in bm_.verts:
            if v.index in seen:
                continue
            stack, isl = [v], []
            seen.add(v.index)
            while stack:
                u = stack.pop(); isl.append(u)
                for e in u.link_edges:
                    w = e.other_vert(u)
                    if w.index not in seen:
                        seen.add(w.index); stack.append(w)
            n = len(isl); cx = sum(p.co.x for p in isl) / n; cy = sum(p.co.y for p in isl) / n
            if pip(cx, cy, poly) and (zmax is None or min(p.co.z for p in isl) < zmax):
                kill.extend(isl)
        if kill:
            removed += 1
            _bmesh.ops.delete(bm_, geom=kill, context="VERTS")
            bm_.to_mesh(ob.data); ob.data.update()
        bm_.free()
    return removed

def lattice_col(bm_, base, h, a=1.4, step=1.6, w=0.18, wd=0.08):
    """方形格构柱：四根角柱 + 每节交替斜撑 + 横杆"""
    x_, y_, z_ = base; hx = a / 2
    cs = [(x_ - hx, y_ - hx), (x_ + hx, y_ - hx), (x_ + hx, y_ + hx), (x_ - hx, y_ + hx)]
    for cx, cy in cs:
        add_beam(bm_, (cx, cy, z_), (cx, cy, z_ + h), w)
    zz = z_; i = 0
    while zz < z_ + h - 0.1:
        for j in range(4):
            p, q = cs[j], cs[(j + 1) % 4]
            if i % 2 == 0:
                add_beam(bm_, (p[0], p[1], zz), (q[0], q[1], zz + step), wd)
            else:
                add_beam(bm_, (q[0], q[1], zz), (p[0], p[1], zz + step), wd)
            add_beam(bm_, (p[0], p[1], zz), (q[0], q[1], zz), wd)
        zz += step; i += 1

def lattice_girder(bm_, p0, p1, h=1.6, wd=1.2, w=0.18, wb=0.08):
    """平行弦格构梁（两片 Warren 桁架）"""
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0); n = max(2, int(d.length / max(h, 1.0)))
    side = Vector((-d.y, d.x, 0)).normalized() * wd / 2
    for s_ in (-1, 1):
        for zz in (0, h):
            add_beam(bm_, p0 + side * s_ + Vector((0, 0, zz)), p1 + side * s_ + Vector((0, 0, zz)), w)
        for k in range(n):
            a_ = p0 + d * (k / n) + side * s_; b_ = p0 + d * ((k + 1) / n) + side * s_
            add_beam(bm_, a_ + Vector((0, 0, 0 if k % 2 == 0 else h)), b_ + Vector((0, 0, h if k % 2 == 0 else 0)), wb)

def slab_tower(bm_, bw_, c, w, d, h, rz=0.0, fh=3.4, bay=3.2, grid=True):
    """幕墙网格高层板楼（截图 06 那种）：主体 + 每层横线 + 竖向窗格（暗）"""
    add_box(bm_, (c[0], c[1], c[2] + h / 2), (w, d, h), rz)
    cs, sn = math.cos(rz), math.sin(rz)
    def Wp(lx, ly, z):
        return (c[0] + lx * cs - ly * sn, c[1] + lx * sn + ly * cs, z)
    nf = int(h // fh)
    for f in range(1, nf):
        z = c[2] + f * fh
        for sgn in (-1, 1):
            add_box(bm_, Wp(0, sgn * (d / 2 + 0.15), z), (w + 0.3, 0.3, 0.35), rz)
        if grid:
            for sgn in (-1, 1):
                nb = int(w // bay)
                for k in range(nb):
                    add_box(bw_, Wp(-w / 2 + bay * (k + 0.5), sgn * (d / 2 + 0.05), z + fh / 2), (bay * 0.7, 0.2, fh * 0.55), rz)
    add_box(bm_, Wp(0, 0, c[2] + h + 1.2), (w * 0.3, d * 0.5, 2.4), rz)                # 屋顶机房

def _islands(bm_):
    bm_.verts.ensure_lookup_table(); seen, out = set(), []
    for v in bm_.verts:
        if v.index in seen:
            continue
        stack, isl = [v], []
        seen.add(v.index)
        while stack:
            u = stack.pop(); isl.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen:
                    seen.add(w.index); stack.append(w)
        out.append(isl)
    return out

def thin_scatter(lid, keep_fn, bbox=None, with_bbox=False, obs=None):
    """按规则删减某层的散布楼房。先看楼本体（高 > 4 m 或占地 > 40 m² 的连通块）：keep_fn(cx, cy, zmin, zmax) 返回 False 就删；
    with_bbox=True 时用 keep_fn(cx, cy, zmin, zmax, (x0, x1, y0, y1))，给穿模检查用；
    附属件（屋顶设备、阳台等小块）和 *_窗 物体里的窗，中心落在被删楼的占地范围内就一起删。不影响随机数流。
    给了 obs 时不删散布楼，而是删这几个物体里的楼（例如场景模块生成的楼，连同它的 *_窗 物体）。"""
    if obs is None:
        top = TOPC.get(lid)
        if top is None:
            return 0
        obs = [o for c in top.children if c.name.endswith("_建筑") for o in c.objects if o.type == "MESH"]
    dead, n_del = [], 0
    def _in_dead(x, y):
        return any(b[0] <= x <= b[1] and b[2] <= y <= b[3] for b in dead)
    for pass_ in (0, 1):
        for ob in obs:
            if (pass_ == 0) == ob.name.endswith("_窗"):
                continue
            bm_ = _bmesh.new(); bm_.from_mesh(ob.data); kill = []
            for isl in _islands(bm_):
                xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]; zs = [p.co.z for p in isl]
                cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
                if bbox and not (bbox[0] <= cx <= bbox[1] and bbox[2] <= cy <= bbox[3]):
                    continue
                big = (max(zs) - min(zs) > 4 or (max(xs) - min(xs)) * (max(ys) - min(ys)) > 40) and pass_ == 0
                if big:
                    if not (keep_fn(cx, cy, min(zs), max(zs), (min(xs), max(xs), min(ys), max(ys))) if with_bbox else keep_fn(cx, cy, min(zs), max(zs))):
                        kill.extend(isl); n_del += 1
                        dead.append((min(xs) - 2, max(xs) + 2, min(ys) - 2, max(ys) + 2))
            if pass_ == 0:
                pass
            if kill:
                _bmesh.ops.delete(bm_, geom=kill, context="VERTS")
                bm_.to_mesh(ob.data); ob.data.update()
            bm_.free()
        if pass_ == 0:                                                    # 小附属件：跟着楼走
            for ob in obs:
                if ob.name.endswith("_窗"):
                    continue
                bm_ = _bmesh.new(); bm_.from_mesh(ob.data); kill = []
                for isl in _islands(bm_):
                    xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]
                    if _in_dead(sum(xs) / len(xs), sum(ys) / len(ys)):
                        kill.extend(isl)
                if kill:
                    _bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(ob.data); ob.data.update()
                bm_.free()
        else:
            for ob in obs:
                if not ob.name.endswith("_窗"):
                    continue
                bm_ = _bmesh.new(); bm_.from_mesh(ob.data); kill = []
                for isl in _islands(bm_):
                    xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]
                    if _in_dead(sum(xs) / len(xs), sum(ys) / len(ys)):
                        kill.extend(isl)
                if kill:
                    _bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(ob.data); ob.data.update()
                bm_.free()
    return n_del

def scatter_footprints(lid, bbox):
    """返回某层散布楼房（楼本体）落在 bbox=(x0,x1,y0,y1) 里的占地框列表 [(x0,x1,y0,y1)]，给过渡带避让用。"""
    top = TOPC.get(lid); out = []
    if top is None:
        return out
    for c in top.children:
        if not c.name.endswith("_建筑"):
            continue
        for ob in c.objects:
            if ob.type != "MESH" or ob.name.endswith("_窗"):
                continue
            bm_ = _bmesh.new(); bm_.from_mesh(ob.data)
            for isl in _islands(bm_):
                xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]
                if max(xs) < bbox[0] or min(xs) > bbox[1] or max(ys) < bbox[2] or min(ys) > bbox[3]:
                    continue
                out.append((min(xs), max(xs), min(ys), max(ys)))
            bm_.free()
    return out

def poly_edge_dist(x, y, poly):
    """点到多边形边界的距离（不分内外）"""
    return min(seg_dist(x, y, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))

def cut_plate(lid, poly, z_pad=2.0):
    """在某层楼板上开洞（布尔差集，只改几何，不碰随机数，也不改 spec 里的 holes，所以不影响散布）。
    楼板用 MANIFOLD 布尔；桁架是一堆梁，碰到洞的梁整根删掉。"""
    pl = bpy.data.objects.get("%s_楼板 Plate" % lid)
    zt, zb = Z[lid] + z_pad, plate_bottom(lid) - z_pad
    if pl is not None:
        bmc = _bmesh.new(); extrude_poly(bmc, poly, zb - 5, zt); boolean_cut(pl, bmc)
    tr = bpy.data.objects.get("%s_桁架 Truss" % lid)
    if tr is not None:                                                # 按连通块整根删（只删洞里的顶点的话，跨在洞边的梁会剩下孤零零的端面）
        bm_ = _bmesh.new(); bm_.from_mesh(tr.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update()
        kill = [v for isl in _islands(bm_) if any(pip(p.co.x, p.co.y, poly) for p in isl) for v in isl]
        if kill:
            _bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(tr.data); tr.data.update()
        bm_.free()

def del_islands(prefixes, poly, zmin=None, zmax=None):
    """删掉名字以 prefixes 开头的物体里、中心落在 poly 内（且在 zmin..zmax 高度范围内）的连通块。用来给动线清出通道。"""
    n = 0
    for ob in list(bpy.data.objects):
        if ob.type != "MESH" or not ob.name.startswith(tuple(prefixes)):
            continue
        bm_ = _bmesh.new(); bm_.from_mesh(ob.data); kill = []
        for isl in _islands(bm_):
            m = len(isl); cx = sum(p.co.x for p in isl) / m; cy = sum(p.co.y for p in isl) / m; cz = sum(p.co.z for p in isl) / m
            if pip(cx, cy, poly) and (zmin is None or cz >= zmin) and (zmax is None or cz <= zmax):
                kill.extend(isl); n += 1
        if kill:
            _bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(ob.data); ob.data.update()
        bm_.free()
    return n

def rect(cx, cy, w, d, rz=0.0):
    """以 (cx,cy) 为中心、转角 rz 的矩形多边形"""
    cs, sn = math.cos(rz), math.sin(rz)
    return [(cx + lx * cs - ly * sn, cy + lx * sn + ly * cs) for lx, ly in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]

def finger_statue(bm_, x, y, z0, h, r):
    """指状石像（第9、19话）：略收分的柱身 + 圆头"""
    add_cyl(bm_, (x, y, z0), (x, y, z0 + h - r), r, seg=12, r2=r * 0.85)
    add_sphere(bm_, (x, y, z0 + h - r), r * 0.85)

def incline_lift(bm_, bk_, p0, p1, w=12.0):
    """斜坡升降机（第26话 p034–038）：一面陡的斜墙 + 两条导轨 + 停在中段的升降平台（带栏杆）。p0 下端、p1 上端（含 z）"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; dn = d.normalized(); nn = Vector((-dn.y, dn.x, 0)).normalized()
    if nn.length < 0.5:
        nn = Vector((1, 0, 0))
    add_beam(bm_, p0 - Vector((0, 0, 2.5)), p1 - Vector((0, 0, 2.5)), w + 6, 4.0)                    # 斜面
    for s_ in (-1, 1):
        add_beam(bm_, p0 + nn * s_ * (w / 2 - 1), p1 + nn * s_ * (w / 2 - 1), 0.6, 0.8)               # 导轨
        add_beam(bm_, p0 + nn * s_ * (w / 2 + 3) + Vector((0, 0, 1.2)), p1 + nn * s_ * (w / 2 + 3) + Vector((0, 0, 1.2)), 0.12)
    q = p0 + d * 0.42
    dh = Vector((dn.x, dn.y, 0)).normalized()
    add_beam(bm_, q + Vector((0, 0, 0.6)), q + dh * 9 + Vector((0, 0, 0.6)), w - 2, 1.0)            # 水平的升降平台
    for s_ in (-1, 1):
        add_beam(bm_, q + nn * s_ * (w / 2 - 1.2) + Vector((0, 0, 1.1)), q + nn * s_ * (w / 2 - 1.2) + dn * 4 + Vector((0, 0, 2.1)), 0.08)
    add_box(bk_, (p0.x - dn.x * 3, p0.y - dn.y * 3, p0.z + 1.2), (2, 2, 2.4))                         # 下端的操作箱

# ------------------------------------------------------------------ 向下打射线找落点（s21、s34 共用）
def ray_dg():
    """刷新并返回 depsgraph（新建了物体之后要先刷新，射线才打得到它们）"""
    dg_ = bpy.context.evaluated_depsgraph_get(); dg_.update(); return dg_

def ray_down(dg_, px, py, z0, dist=400.0):
    """从 (px,py,z0) 竖直向下打射线，返回 (落点 z, 法线 z, 物体名)，没打到返回 None"""
    hit, loc, n, i_, ob, mw = SCENE.ray_cast(dg_, Vector((px, py, z0)), Vector((0, 0, -1)), distance=dist)
    if not hit:
        return None
    return loc.z, abs(n.z), ob.name

def drop_z(dg_, pts, z0, ok=None, flat=None, dist=400.0):
    """一组 (x,y) 采样点各向下打一条射线，返回最高的落点 z（散件就放在它上面）。
    有一点没打到、打到的物体名不以 ok 里的前缀开头、或各点高差超过 flat，返回 None（不放）。"""
    zs = []
    for (px, py) in pts:
        h = ray_down(dg_, px, py, z0, dist)
        if h is None or (ok and not h[2].startswith(tuple(ok))):
            return None
        zs.append(h[0])
    if flat is not None and max(zs) - min(zs) > flat:
        return None
    return max(zs)

def bisect_keep_below(ob, co, no=(0, 0, 1), fill_sides=4):
    """用平面切开物体，丢掉平面上方（法线一侧）的部分；切口上边数 ≤fill_sides 的小洞（梁、导轨的断面）补上面。
    不用“按位置删顶点”：粗糙基本体（两圈顶点的圆柱、8 个顶点的梁）删掉一端的顶点会把整个侧面一起删掉、剩下孤立的端面。"""
    bm_ = _bmesh.new(); bm_.from_mesh(ob.data)
    res = _bmesh.ops.bisect_plane(bm_, geom=bm_.verts[:] + bm_.edges[:] + bm_.faces[:], plane_co=Vector(co), plane_no=Vector(no), clear_outer=True)
    cut = [e for e in res["geom_cut"] if isinstance(e, _bmesh.types.BMEdge)]
    if cut and fill_sides:
        _bmesh.ops.holes_fill(bm_, edges=cut, sides=fill_sides)
    bm_.to_mesh(ob.data); ob.data.update(); bm_.free()
