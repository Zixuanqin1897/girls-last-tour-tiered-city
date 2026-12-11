# -*- coding: utf-8 -*-
# 46–47 沉默 / 终末（截图“47 终末”×3；第6卷 p109–152，考证 Q7b）。
# 竖井：黑色、圆柱形；中心一根细柱，悬挑的踏步绕着它螺旋上升，顶上是圆形开口（通到顶层雪原），底部是一道发亮的拱门（入口）。
# 顶层：平坦的雪原，只有楼梯出口和一块黑色石柱，没有残骸。
# 替换占位“46 螺旋楼梯竖井”“46-47 螺旋楼梯”。顶层出口的圆洞（r=7）不变。
PLACEHOLDER_OFF.add("46 螺旋楼梯竖井"); PLACEHOLDER_OFF.add("46-47 螺旋楼梯")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
r47 = random.Random(4701)
c47 = lc("L5U", "精修")
bSh, bSt, bD, bT = (bmesh.new() for _ in range(4))                 # 竖井 / 楼梯 / 门（亮）/ 顶层残骸
SX, SY = shaft_c
Z0, Z1 = Z["L5U"], Z["TOP"] - THICK["TOP"][0]
RI, RO = 15.0, 19.0
# 竖井：圆筒墙（南侧底部留拱门），顶盖中间开圆洞
SEG = 48
for k in range(SEG):
    a0, a1 = k / SEG * 6.283, (k + 1) / SEG * 6.283; am = (a0 + a1) / 2
    door = abs(((am - 4.712 + 3.1416) % 6.283) - 3.1416) < 0.33       # 朝南（-y）的门洞
    zb = Z0 + (22 if door else 0)
    vs = []
    for (r_, a_) in ((RI, a0), (RO, a0), (RO, a1), (RI, a1)):
        vs.append((SX + r_ * math.cos(a_), SY + r_ * math.sin(a_)))
    extrude_poly(bSh, vs[::-1], zb, Z1)
add_ring(bSh, (SX, SY), 7.0, RO, Z1 - 3, Z1, seg=48)                  # 顶盖（中间 r=7 的圆洞，同顶层出口）
for k in range(16):                                                    # 拱门：半圆拱顶
    a0 = k / 16 * math.pi
    add_box(bSh, (SX + 5.5 * math.cos(a0), SY - RI - 2, Z0 + 16 + 5.5 * math.sin(a0) + 3), (1.2, RO - RI + 0.5, 6))
add_box(bD, (SX, SY - RO - 6, Z0 + 0.2), (14, 10, 0.4))               # 门外的亮地面（“看到光”）
# 中心柱 + 悬挑踏步（每步 0.45 m，一圈 24 步）
add_cyl(bSt, (SX, SY, Z0), (SX, SY, Z["TOP"] + 6), 0.7, seg=12)
zz, k = Z0 + 0.45, 0
while zz < Z["TOP"] + 5.5:
    a_ = k * 6.283 / 24
    c_ = (SX + math.cos(a_) * 3.6, SY + math.sin(a_) * 3.6)
    add_box(bSt, (c_[0], c_[1], zz), (5.8, 1.1, 0.18), a_)
    if k % 3 == 0:                                                     # 栏杆立柱
        p_ = (SX + math.cos(a_) * 6.3, SY + math.sin(a_) * 6.3)
        add_beam(bSt, (p_[0], p_[1], zz), (p_[0], p_[1], zz + 1.0), 0.05)
    zz += 0.45; k += 1
# ------------------------------------------------------------------ 顶层：除了露出地面的一小段螺旋楼梯，雪原上什么都没有，
# 只有远处一块黑色的石柱（第6卷 p125–126：“这个是？”“好像只是黑色的石柱而已”“只剩下石头了吗”），两人靠着它坐下。
# 石柱：比人高一截的竖长方块，略歪，半埋在雪里。位置在出口西北约 125 m（不进“远眺城市”的画面中心）。
KX, KY = -450.0, 1490.0
add_box(bT, (KX, KY, Z["TOP"] + 1.6), (3.0, 1.5, 4.2), 0.35)
add_box(bT, (KX + 0.4, KY + 0.2, Z["TOP"] + 3.75), (2.6, 1.3, 0.3), 0.35)
mk("46 竖井", bSh, c47, COL["black"]); mk("46-47 螺旋楼梯", bSt, c47, COL["steel"]); mk("46 门外亮地", bD, c47, COL["snow"])
mk("47 黑色石柱", bT, lc("TOP", "精修"), COL["black"])

# ------------------------------------------------------------------ 第47话 p143–144 云顶上露出的骨架（spec top_skeletons）
TS = S.get("top_skeletons")
if TS:
    s47 = random.Random(4717)
    bKF, bKN = bmesh.new(), bmesh.new()                              # 骨架（钢/混凝土）/ 顶上的雪
    def _seen_by_other_cam(x, y, z0, z1):
        """柱子（z0→z1）在其他截图机位（47 以外）的画面里（透视投影，画幅 16:9，外扩 10%）就不放，免得改到别的截图"""
        for c in S["cameras"]["list"]:
            if c["name"].startswith("47"):
                continue
            o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
            tx = 18.0 / c["lens"] * 1.1; ty = tx * 450 / 800
            for k in range(9):
                v = Vector((x, y, z0 + (z1 - z0) * k / 8)) - o; d = v.dot(f)
                if d > 1 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < ty:
                    hit, loc_, nor_, idx_, ob_, mw_ = SCENE.ray_cast(_dg47, o, v.normalized(), distance=v.length - 3)
                    if not hit:                                       # 在画面里而且没被楼板挡住
                        return c["name"]
        return None
    _dg47 = bpy.context.evaluated_depsgraph_get()
    def _zcol(x_, y_, zs_):
        """柱脚向下打射线落到真正的面上（spec 说有楼板的地方，可能正好是 refine() 切出的缺口）；埋进去 0.3 m"""
        h_ = ray_down(_dg47, x_, y_, zs_ + 30, 900)
        return (h_[0] if h_ else zs_) - 0.3
    n_ok = 0
    for (gx, gy, zt, kind) in TS["groups"]:
        zs = surface_below(gx, gy, Z["TOP"] - 1)
        who = _seen_by_other_cam(gx, gy, zs, zt + 25)
        if who:
            print("47 骨架：跳过 (%d,%d)，在机位“%s”的画面里" % (gx, gy, who)); continue
        if zs < 500:
            print("47 骨架：跳过 (%d,%d)，下面没有楼板" % (gx, gy)); continue
        n_ok += 1; rz = s47.uniform(-0.3, 0.3); cs, sn = math.cos(rz), math.sin(rz)
        def Wl(u, v):
            return (gx + u * cs - v * sn, gy + u * sn + v * cs)
        if kind in ("frame", "town"):
            nu, nv = s47.choice(((2, 2), (3, 2), (2, 3))); sp = s47.uniform(14, 22)
            pts = [(-(nu - 1) * sp / 2 + i * sp, -(nv - 1) * sp / 2 + j * sp) for i in range(nu) for j in range(nv)]
            for (u, v) in pts:                                        # 柱：从楼板一直到顶，个别断头
                x_, y_ = Wl(u, v); top_ = zt + (s47.uniform(4, 18) if s47.random() < 0.25 else 0); z_ = _zcol(x_, y_, zs)
                add_box(bKF, (x_, y_, (z_ + top_) / 2), (1.8, 1.8, top_ - z_))
            for (a, b) in [(pts[i], pts[j]) for i in range(len(pts)) for j in range(i + 1, len(pts)) if abs(pts[i][0] - pts[j][0]) + abs(pts[i][1] - pts[j][1]) < sp * 1.01]:
                for dz in (0.0, -22.0):                               # 顶层梁 + 下一层梁
                    if dz < 0 and s47.random() < 0.4:
                        continue
                    pa, pb = Wl(*a), Wl(*b); add_beam(bKF, (pa[0], pa[1], zt + dz - 1), (pb[0], pb[1], zt + dz - 1), 1.0, 1.6)
            if s47.random() < 0.85 or kind == "town":                 # 顶上的平板（不规则，没铺满），积雪
                U0, U1 = -(nu - 1) * sp / 2 - s47.uniform(0, 6), (nu - 1) * sp / 2 + s47.uniform(-sp * 0.6, 6)
                V0, V1 = -(nv - 1) * sp / 2 - s47.uniform(0, 6), (nv - 1) * sp / 2 + s47.uniform(-sp * 0.6, 6)
                poly = [Wl(U0, V0), Wl(U1, V0 + s47.uniform(-3, 3)), Wl(U1 + s47.uniform(-4, 4), V1), Wl(U0 + s47.uniform(0, 8), V1)]
                extrude_poly(bKF, poly, zt - 0.6, zt + 0.6)
                extrude_poly(bKN, [(p[0] + (gx - p[0]) * 0.06, p[1] + (gy - p[1]) * 0.06) for p in poly], zt + 0.6, zt + 1.4)
                if kind == "town":                                   # p144：平板上几栋低矮的小楼块
                    for k in range(s47.randint(5, 9)):
                        u, v = s47.uniform(U0 + 3, U1 - 3), s47.uniform(V0 + 3, V1 - 3); h_ = s47.uniform(3, 9); x_, y_ = Wl(u, v)
                        w_, d_ = s47.uniform(3, 8), s47.uniform(3, 7)
                        add_box(bKF, (x_, y_, zt + 0.6 + h_ / 2), (w_, d_, h_), rz)
                        add_box(bKN, (x_, y_, zt + 0.6 + h_ + 0.3), (w_ * 0.9, d_ * 0.9, 0.6), rz)
            if s47.random() < 0.6:                                    # 一根垂下来的断梁
                pa = Wl(*pts[0]); add_beam(bKF, (pa[0], pa[1], zt - 1), (pa[0] + s47.uniform(-10, 10), pa[1] + s47.uniform(-10, 10), zt - s47.uniform(15, 30)), 0.8)
        else:                                                         # poles：几根高矮不一的杆，个别挂着板
            for k in range(s47.randint(3, 5)):
                u, v = s47.uniform(-20, 20), s47.uniform(-20, 20); x_, y_ = Wl(u, v); top_ = zt + s47.uniform(-15, 25); z_ = _zcol(x_, y_, zs)
                add_box(bKF, (x_, y_, (z_ + top_) / 2), (1.2, 1.2, top_ - z_))
                if s47.random() < 0.5:
                    add_beam(bKF, (x_ - 6 * cs, y_ - 6 * sn, top_ - 3), (x_ + 6 * cs, y_ + 6 * sn, top_ - 3), 0.6, 0.8)
                if s47.random() < 0.4:
                    add_box(bKF, (x_ + 4, y_, top_ - 8), (8, 0.5, 6), rz + 0.4)
                    add_box(bKN, (x_ + 4, y_, top_ - 4.8), (8, 0.7, 0.4), rz + 0.4)
    print("47 骨架：%d 组" % n_ok)
    mk("47 云上骨架", bKF, c47, COL["truss"]); mk("47 云上骨架积雪", bKN, c47, COL["snow"])
# 主脚本“47 向外铺设的骨架”（占位 bmesh，场景模块之后才建物体）里的竖柱：柱脚按 spec 落在楼板上，可有几处正好是 refine() 的缺口，
# 会悬空。所以竖柱的底端向下打射线，延长到真正的面上（埋进去 0.3 m）。
if "47 向外铺设的骨架" in LM:
    _bmK = LM["47 向外铺设的骨架"][0]; _bmK.verts.ensure_lookup_table(); _bmK.verts.index_update(); _dgK = ray_dg(); n_ext = 0
    for isl in _islands(_bmK):
        xs = [v.co.x for v in isl]; ys = [v.co.y for v in isl]; zs = [v.co.z for v in isl]
        if max(xs) - min(xs) > 4 or max(ys) - min(ys) > 4 or max(zs) - min(zs) < 5:
            continue
        z0 = min(zs); h_ = ray_down(_dgK, (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, z0 + 0.5, 600)   # 从柱脚上面一点打（柱子还没进场景；从下面打会从楼板里面打到板底）
        if h_ and z0 - h_[0] > 0.3:
            for v in isl:
                if v.co.z < z0 + 0.1:
                    v.co.z = h_[0] - 0.3
            n_ext += 1
    print("47 向外铺设的骨架：延长柱脚 %d 根" % n_ext)
    # 云顶高度占位面（对照用）：单独的集合，默认不渲染、视口里也隐藏
    c96 = coll("96 云顶占位（对照用，不渲染）"); c96.hide_render = True; c96.hide_viewport = True
    bCl = bmesh.new(); bmesh.ops.create_circle(bCl, cap_ends=True, radius=7000, segments=64)
    bmesh.ops.translate(bCl, verts=bCl.verts, vec=(0, 800, TS["cloud_top_z"]))
    bCl.faces.ensure_lookup_table(); bCl.normal_update()
    if bCl.faces[0].normal.z < 0:
        bmesh.ops.reverse_faces(bCl, faces=bCl.faces[:])                 # 法线朝上（从上面看是亮的）
    mk("96 云顶高度占位", bCl, c96, (0.93, 0.94, 0.96, 1))
