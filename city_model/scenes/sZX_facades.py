# -*- coding: utf-8 -*-
# 路边素墙的立面细化（路线白模排查 P3–P5）。在其他场景模块都建好之后，按物体名找出大面的墙体块（连通块 → 自动求朝向和尺寸），
# 在朝外、不贴着别的东西的立面上加：壁柱 / 挑檐 / 高窗带 / 通风口 / 外挂竖管 / 门 / 局部破损（P3），或只加墙板分缝和顶上的雪（P4）；
# P5：把光滑方块形状的碎块原地歪一歪、压扁一点，再加一小块碎块和外露钢筋。
# 落在截图机位画面里的立面跳过（透视 + 遮挡判断）。全部用坐标哈希 hrng，不影响布局。文件名 sZX 排在 sZY、sZZ 之前。
import bmesh as _bmx
from mathutils import Matrix as _Mx
COL.setdefault("trim", (0.62, 0.61, 0.58, 1))
_dgf = bpy.context.evaluated_depsgraph_get()
_SHOTSF = []
for c in S["cameras"]["list"]:
    o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
    _SHOTSF.append((o, f, r_, u_, 18.0 / c["lens"] * 1.08))
def _shot_sees(q):
    for (o, f, r_, u_, tx) in _SHOTSF:
        v = q - o; d = v.dot(f)
        if 0.5 < d < 2500 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < tx * 0.5625:
            if not SCENE.ray_cast(_dgf, o, v.normalized(), distance=v.length - 1.5)[0]:
                return True
    return False
def _box_islands(ob, max_verts=40):
    """物体里形状接近长方体的连通块：返回 (中心, u 轴, v 轴, 半长 u, 半长 v, zmin, zmax)"""
    bm_ = _bmx.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update()
    out = []
    for isl in _islands(bm_):
        if len(isl) > max_verts or len(isl) < 8:
            continue
        best = None
        for v in isl:
            for e in v.link_edges:
                a, b = e.verts[0].co, e.verts[1].co
                if abs(a.z - b.z) < 0.01:
                    L_ = (Vector((b.x - a.x, b.y - a.y))).length
                    if best is None or L_ > best[0]:
                        best = (L_, Vector((b.x - a.x, b.y - a.y)).normalized())
        if best is None:
            continue
        u = best[1]; vv = Vector((-u.y, u.x))
        pu = [Vector((p.co.x, p.co.y)).dot(u) for p in isl]; pv = [Vector((p.co.x, p.co.y)).dot(vv) for p in isl]; pz = [p.co.z for p in isl]
        cu, cv = (max(pu) + min(pu)) / 2, (max(pv) + min(pv)) / 2
        c2 = u * cu + vv * cv
        out.append((Vector((c2.x, c2.y)), u, vv, (max(pu) - min(pu)) / 2, (max(pv) - min(pv)) / 2, min(pz), max(pz)))
    bm_.free()
    return out
def _faces(isl):
    c, u, vv, hu, hv, z0, z1 = isl
    for (n2, t2, L_, off) in ((vv, u, 2 * hu, hv), (-vv, -u, 2 * hu, hv), (u, -vv, 2 * hv, hu), (-u, vv, 2 * hv, hu)):
        yield c + n2 * off, n2, t2, L_, z0, z1
def _free_face(fc, n2, z0, z1):
    """立面外面 2 m 内没贴着别的东西"""
    q = Vector((fc.x, fc.y, (z0 + z1) / 2))
    return not SCENE.ray_cast(_dgf, q + n2.to_3d() * 0.3, n2.to_3d(), distance=2.0)[0]
bTr, bDk, bSn = _bmx.new(), _bmx.new(), _bmx.new()
_nf = {"P3": 0, "P4": 0, "skip_shot": 0}
def _dress_face(fc, n2, t2, L_, z0, z1, rr, style):
    H = z1 - z0; rz = math.atan2(t2.y, t2.x)
    def at(s, z, d=0.0):
        q = fc + t2 * s + n2 * d; return (q.x, q.y, z)
    if style == "joints":                                                 # P4：只有墙板分缝（横向）+ 竖向几道
        for k in range(1, int(H // 3.6)):
            add_box(bDk, at(0, z0 + k * 3.6, 0.03), (L_ - 0.4, 0.06, 0.08), rz)
        for k in range(1, int(L_ // 7.2)):
            add_box(bDk, at(-L_ / 2 + k * 7.2, (z0 + z1) / 2, 0.03), (0.08, 0.06, H - 0.4), rz)
        return
    bay = rr.uniform(6, 9); nb = max(1, int(L_ // bay)); bay = L_ / nb
    for k in range(nb + 1):                                               # 壁柱
        add_box(bTr, at(-L_ / 2 + k * bay, (z0 + z1) / 2, 0.3), (0.7, 0.6, H), rz)
    add_box(bTr, at(0, z1 - 0.4, 0.45), (L_ + 0.6, 0.9, 0.8), rz)        # 挑檐
    if H > 7 and rr.random() < 0.7:                                       # 高窗带
        for k in range(nb):
            if rr.random() < 0.85:
                add_box(bDk, at(-L_ / 2 + (k + 0.5) * bay, z1 - 2.8, 0.05), (bay * 0.62, 0.12, 1.3), rz)
    for k in range(rr.randint(1, 4)):                                     # 通风口
        add_box(bDk, at(rr.uniform(-L_ / 2 + 1, L_ / 2 - 1), z0 + rr.uniform(2, max(2.5, H - 4)), 0.05), (1.0, 0.12, 1.0), rz)
    if rr.random() < 0.5:                                                 # 外挂竖管
        s_ = rr.choice((-1, 1)) * (L_ / 2 - 1.2)
        q0 = at(s_, z0, 0.7); q1 = at(s_, z1 + 0.5, 0.7)
        add_cyl(bTr, q0, q1, 0.3, seg=8)
        add_cyl(bTr, q1, at(s_, z1 + 0.5, -0.5), 0.3, seg=8)
    if H > 6 and rr.random() < 0.45:                                      # 门（暗）
        add_box(bDk, at(rr.uniform(-L_ / 3, L_ / 3), z0 + 2.2, 0.05), (3.2, 0.14, 4.4), rz)
    if rr.random() < 0.3:                                                 # 局部破损：一块暗的破口 + 墙脚碎块
        s_, zz = rr.uniform(-L_ / 2 + 2, L_ / 2 - 2), z0 + rr.uniform(1.5, H * 0.7)
        add_box(bDk, at(s_, zz, 0.05), (rr.uniform(1.5, 4), 0.14, rr.uniform(1.2, 3)), rz + rr.uniform(-0.1, 0.1))
        for k in range(4):
            add_box(bTr, at(s_ + rr.uniform(-2, 2), z0 + 0.3, rr.uniform(0.6, 2.5)), (rr.uniform(0.5, 1.4), rr.uniform(0.4, 1.2), rr.uniform(0.3, 0.8)), rz + rr.uniform(0, 3))
TARGETS = [("23 养鱼场外墙", "P3"), ("29 厂房", "P3"), ("42 火箭厂房与控制室", "P3"),
           ("L2_粮食基地外围管廊（第17话）", "P3"), ("L2_粮食基地外围管廊（第17话）_2", "P3"),
           ("L1_旧发电所", "P3"), ("L1_旧发电所_2", "P3"), ("08 拱券高架路", "P3"),
           ("03 发电所", "P4"), ("45 巨型台阶", "P4")]
for (nm, kind) in TARGETS:
    ob = bpy.data.objects.get(nm)
    if ob is None:
        print("立面细化：找不到", nm); continue
    for isl in _box_islands(ob):
        c, u, vv, hu, hv, z0, z1 = isl
        for (fc, n2, t2, L_, fz0, fz1) in _faces(isl):
            if L_ < 12 or fz1 - fz0 < 6:
                continue
            rr = glt_detail.hrng(fc.x, fc.y, 1801)
            if not _free_face(fc, n2, fz0, fz1):
                continue
            if _shot_sees(Vector((fc.x, fc.y, (fz0 + fz1) / 2)) + n2.to_3d() * 1.0):
                _nf["skip_shot"] += 1; continue
            _dress_face(fc, n2, t2, L_, fz0, fz1, rr, "joints" if kind == "P4" else "full"); _nf[kind] += 1
        if nm == "45 巨型台阶":                                           # 台阶顶上的雪
            cc_ = c + vv * 0.0
            add_box(bSn, (c.x, c.y, z1 + 0.25), (2 * hu - 0.6, 2 * hv - 0.6, 0.5), math.atan2(u.y, u.x))
        if nm == "03 发电所" and 2 * hu > 30:                              # 发电所顶上的积雪檐
            add_box(bSn, (c.x, c.y, z1 + 0.3), (2 * hu - 1, 2 * hv - 1, 0.6), math.atan2(u.y, u.x))
print("立面细化：P3 %d 面，P4 %d 面，截图画面里跳过 %d 面" % (_nf["P3"], _nf["P4"], _nf["skip_shot"]))
mk("ZX 立面细部", bTr, coll("88 路边杂物 Route dressing"), COL["trim"])
mk("ZX 立面暗部", bDk, coll("88 路边杂物 Route dressing"), COL["black"])
mk("ZX 顶上积雪", bSn, coll("88 路边杂物 Route dressing"), COL["snow"])

# ------------------------------------------------------------------ P5：光滑方块碎块 → 原地歪一歪、压扁一点，旁边加一小块和钢筋
bP5 = _bmx.new(); _n5 = 0
for nm in ("02 战场杂物", "27 瓦砾与断楼"):
    ob = bpy.data.objects.get(nm)
    if ob is None:
        continue
    bm_ = _bmx.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update()
    for isl in _islands(bm_):
        if len(isl) != 8 and len(isl) != 24:
            continue
        xs = [v.co.x for v in isl]; ys = [v.co.y for v in isl]; zs = [v.co.z for v in isl]
        dx, dy, dz = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
        if max(dx, dy) > 9 or dz > 6:
            continue
        cen = Vector(((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, min(zs)))
        rr = glt_detail.hrng(cen.x, cen.y, 1805)
        if _shot_sees(cen + Vector((0, 0, dz / 2))) and rr.random() < 0.7:
            continue                                                       # 截图里大多不动
        M = (_Mx.Translation(cen) @ _Mx.Rotation(rr.uniform(-0.35, 0.35), 4, "X") @ _Mx.Rotation(rr.uniform(-0.35, 0.35), 4, "Y")
             @ _Mx.Diagonal((rr.uniform(0.8, 1.15), rr.uniform(0.8, 1.15), rr.uniform(0.55, 0.9), 1)) @ _Mx.Translation(-cen))
        for v in isl:
            v.co = M @ v.co
        s2 = max(dx, dy) * rr.uniform(0.25, 0.45)
        add_box(bP5, (cen.x + rr.uniform(-dx, dx) * 0.6, cen.y + rr.uniform(-dy, dy) * 0.6, cen.z + s2 * 0.25), (s2, s2 * rr.uniform(0.6, 1.2), s2 * 0.5), rr.uniform(0, 3))
        for k in range(rr.randint(1, 3)):
            q = cen + Vector((rr.uniform(-dx, dx) * 0.4, rr.uniform(-dy, dy) * 0.4, dz * 0.6))
            add_beam(bP5, q, q + Vector((rr.uniform(-1.5, 1.5), rr.uniform(-1.5, 1.5), rr.uniform(0.3, 1.5))), 0.07)
        _n5 += 1
    bm_.to_mesh(ob.data); ob.data.update(); bm_.free()
print("P5 碎块：%d 块" % _n5)
mk("ZX 碎块补充", bP5, coll("88 路边杂物 Route dressing"), COL.get("rubble", COL["concrete"]))
