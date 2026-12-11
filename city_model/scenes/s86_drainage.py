# -*- coding: utf-8 -*-
# 排水链做成说得通的基础设施（替换主脚本“85 排水链路”里的蓝色示意物体）。spec drainage_r20。
#   上游：L4 地下水路（第33话，东→西）西端的跌水井 → 贴着 L4 柱子的竖管落到 L3 → L3 地面上的架空管（管架）→ 养鱼场北墙。
#   下游：养鱼场排水（第23–24话）→ 南墙外检查井 → 穿过 L3 楼板 → 吊在 L3 桁架下的干管（从 L2 抬头能看到天花板下的管子）
#         → 4 号基干塔东南面的竖管（管卡固定在塔身上）→ L2 消能池 → L2 明渠（混凝土槽，向东再向南）
#         → 渠尾集水井 → 05 南墙里的集水廊道（看不见，不建模）→ 05 截图那排圆排水口 → 05 排水池（第5话）→ 06 沟壑 → 海。
# 全程重力流、只降不升；走线由 drain_plan.py 在构建好的模型上寻路（管子连同支架的高度带里不碰任何东西）。
# 明渠的水面是单独的物体（DR 明渠水面），以后渲染时做流水材质。不用全局 R。
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
DS = S["drainage_r20"]
bP, bS, bC, bW, bK = (bmesh.new() for _ in range(5))      # 管 / 钢件（管卡、吊杆、管架、栏杆）/ 混凝土 / 水面 / 暗部
Z2, Z3, Z4 = Z["L2"], Z["L3"], Z["L4"]
_dgD = bpy.context.evaluated_depsgraph_get()
DR_KEEP = []                                               # 后面的模块（路边杂物）要避开的范围

def _pipe(pts, r, flange=12.0):
    """折线管：直段 + 转角处的球形弯头 + 每隔 flange m 一道法兰"""
    for a_, b_ in zip(pts, pts[1:]):
        A_, B_ = Vector(a_), Vector(b_); L_ = (B_ - A_).length
        add_cyl(bP, A_, B_, r, seg=16)
        d_ = (B_ - A_).normalized()
        u = flange
        while u < L_ - 1:
            q = A_ + d_ * u; add_cyl(bP, q - d_ * 0.2, q + d_ * 0.2, r * 1.12, seg=16); u += flange
    for q in pts[1:-1]:
        add_sphere(bP, q, r * 1.02)

def _seg_pts(pts, z0, z1):
    """平面折线 + 起止标高 → 按长度线性降坡的三维点"""
    Ls = [0.0]
    for a_, b_ in zip(pts, pts[1:]):
        Ls.append(Ls[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    return [Vector((p[0], p[1], z0 + (z1 - z0) * (l / Ls[-1]))) for p, l in zip(pts, Ls)], Ls[-1]

def _walk(P3, step):
    """沿三维折线每隔 step 取点：(点, 方向)"""
    out = []
    for A_, B_ in zip(P3, P3[1:]):
        L_ = (B_ - A_).length; d_ = (B_ - A_).normalized(); u = step / 2
        while u < L_ - 1.5:
            out.append((A_ + d_ * u, d_)); u += step
    return out

def _ray(o, d, dist):
    hit, loc, n, i_, ob, mw = SCENE.ray_cast(_dgD, o, d, distance=dist)
    return (loc, ob) if hit else (None, None)

def _clamp_v(c, r, z, toward):
    """竖管的管卡：抱箍 + 一根伸到支撑面的撑杆。toward = 支撑面上的点（同高）"""
    add_ring(bS, (c[0], c[1]), r + 0.05, r + 0.35, z - 0.25, z + 0.25, seg=16)
    t = Vector((toward[0], toward[1], z)); p = Vector((c[0], c[1], z)); d_ = (t - p); d_.z = 0; L_ = d_.length; d_.normalize()
    add_beam(bS, p + d_ * (r + 0.3), t, 0.45, 0.6)
    add_box(bS, (t.x + d_.x * 0.4, t.y + d_.y * 0.4, z), (1.6, 1.6, 1.6), math.atan2(d_.y, d_.x))   # 锚板（贴在支撑面上）

# ------------------------------------------------------------------ 上游：L4 跌水井 → 竖管 → L3 架空管 → 养鱼场
IN = DS["inlet"]; rI = IN["r"]; mx_, my_ = IN["manhole"]
WPu = [d for d in S["drainage"] if d["kind"] == "waterway"][0]["pts"]
add_beam(bC, (WPu[-1][0], WPu[-1][1], Z4 + 0.05), (mx_, my_, Z4 + 0.05), 6, 0.1)                 # 暗渠顶板延到跌水井
add_ring(bC, (mx_, my_), 2.4, 3.6, Z4, Z4 + 0.8, seg=20); add_cyl(bS, (mx_, my_, Z4 + 0.6), (mx_, my_, Z4 + 0.8), 2.5, seg=20)
ZB4 = plate_bottom("L4"); zr0, zr1 = IN["z_rack"]
_pipe([(mx_, my_, ZB4 + 0.5), (mx_, my_, zr0)], rI, flange=10)
px_, py_, pw_ = IN["pillar"]
zz = zr0 + 8
while zz < 628:                                                                                 # 柱帽（631–641）以下
    if not (566 < zz < 574 or 610 < zz < 621):                                                   # 让开 34 的钢梁
        _clamp_v((mx_, my_), rI, zz, (mx_, py_ + pw_ / 2))
    zz += 12
P3u, Lu = _seg_pts(IN["rack"], zr0, zr1)
_pipe([Vector(p) for p in P3u], rI)
_RT3 = [Vector(p) for r_ in S["route"] if r_["layer"] == "L3" for p in r_["pts"] if len(p) >= 2]
def _near_route3(x, y, m=5.0):
    return any(abs(q.x - x) < m and abs(q.y - y) < m for q in _RT3)
for (q, d_) in _walk(P3u, 11.0):                                                                  # 管架：T 形支座（路上不立柱）
    if not on_plate(q.x, q.y, "L3") or _near_route3(q.x, q.y):
        continue
    n_ = Vector((-d_.y, d_.x, 0)).normalized()
    add_beam(bS, (q.x, q.y, Z3), (q.x, q.y, q.z - rI - 0.6), 0.5)
    add_beam(bS, q - n_ * 1.4 + Vector((0, 0, -rI - 0.45)), q + n_ * 1.4 + Vector((0, 0, -rI - 0.45)), 0.35, 0.3)
    add_box(bC, (q.x, q.y, Z3 + 0.3), (1.6, 1.6, 0.6))
e_ = P3u[-1]; add_cyl(bP, (e_.x, e_.y - 0.6, e_.z), (e_.x, e_.y + 0.4, e_.z), rI * 1.3, seg=16)    # 进墙的法兰
DR_KEEP.append(buffer_path([tuple(p) for p in IN["rack"]], 3.0))

# ------------------------------------------------------------------ 养鱼场排水：南墙出口 → 检查井 → 穿板 → L3 楼板下的干管
DRn = DS["drain"]; rD = DRn["r"]; zd0, zd1 = DRn["z"]
ex_, ey_ = DRn["exit"]; dx_, dy_ = DRn["pts"][0]
_pipe([(ex_, ey_ + 0.5, Z3 + 1.6), (dx_, dy_ + 2.5, Z3 + 1.6)], 1.0)                           # 出墙的短管（落进检查井）
add_box(bC, (dx_, dy_, Z3 + 1.0), (6, 6, 2.0)); add_box(bK, (dx_, dy_, Z3 + 2.02), (4.2, 4.2, 0.06))   # 检查井（顶上盖板缝）
for k in range(-2, 3):
    add_beam(bS, (dx_ - 2.4, dy_ + k * 0.9, Z3 + 2.1), (dx_ + 2.4, dy_ + k * 0.9, Z3 + 2.1), 0.12)
P3d, Ld = _seg_pts(DRn["pts"], zd0, zd1)
_pipe([Vector((dx_, dy_, Z3 - 0.5))] + [Vector(p) for p in P3d], rD)                           # 第一段是穿过 L3 楼板的竖管
ZB3 = plate_bottom("L3")
for (q, d_) in _walk(P3d, 12.0):                                                                  # 吊架：两根吊杆 + 托梁，吊到上面第一个碰到的构件
    n_ = Vector((-d_.y, d_.x, 0)).normalized()
    tops = []
    for s_ in (-1, 1):
        o = q + n_ * s_ * (rD + 0.5) + Vector((0, 0, 0.0))
        loc, ob = _ray(o, Vector((0, 0, 1)), ZB3 + 4 - o.z)
        tops.append(loc.z if loc is not None else None)
    if None in tops:
        continue
    for s_, zt in zip((-1, 1), tops):
        o = q + n_ * s_ * (rD + 0.5)
        add_beam(bS, (o.x, o.y, q.z - rD - 0.4), (o.x, o.y, zt), 0.18)
    add_beam(bS, q - n_ * (rD + 0.7) + Vector((0, 0, -rD - 0.35)), q + n_ * (rD + 0.7) + Vector((0, 0, -rD - 0.35)), 0.4, 0.4)
DR_KEEP.append(buffer_path([tuple(p) for p in DRn["pts"]], 4.0))

# ------------------------------------------------------------------ 4 号基干塔上的竖管 → L2 消能池
T4c = Vector(TR["pos"][3]); BA = DS["basin"]; bcx, bcy = BA["c"]; bsx, bsy = BA["size"]; bh = BA["h"]
tp = P3d[-1]; zbot = Z2 + bh + 1.0
_pipe([tp, Vector((tp.x, tp.y, zbot))], rD, flange=8)
_tw = (Vector((tp.x, tp.y)) - T4c).normalized() * (TOWER_HALF + 1.2) + T4c                     # 锚板中心离塔面 0.8（塔身半径 TOWER_HALF=48）
zz = zbot + 6
while zz < tp.z - 4:
    if all(abs(zz - (40 + 70 * k + 2)) > 5 for k in range(15)):                                 # 让开塔身的检修环（每 70 m 一道，4 m 高）
        _clamp_v((tp.x, tp.y), rD, zz, (_tw.x, _tw.y))
    zz += 11
add_box(bC, (bcx, bcy, Z2 + 0.25), (bsx, bsy, 0.5))                                             # 消能池：底板 + 四壁（南壁开口接明渠）
_CHN = DS["channel"]; wi, wt, wh = _CHN["w_in"], _CHN["wall"], _CHN["h"]
for s_ in (-1, 1):
    add_box(bC, (bcx + s_ * (bsx / 2 - wt / 2), bcy, Z2 + bh / 2), (wt, bsy, bh))
add_box(bC, (bcx, bcy + bsy / 2 - wt / 2, Z2 + bh / 2), (bsx, wt, bh))
for s_ in (-1, 1):
    w_ = (bsx - wi) / 2 - wt
    add_box(bC, (bcx + s_ * (wi / 2 + wt + w_ / 2), bcy - bsy / 2 + wt / 2, Z2 + bh / 2), (w_ + wt, wt, bh))
add_box(bW, (bcx, bcy, Z2 + bh - 0.9), (bsx - 2 * wt - 0.1, bsy - 2 * wt - 0.1, 0.1))
for k in range(int(bsx // 1.5) + 1):                                                            # 池边栏杆
    x_ = bcx - bsx / 2 + k * 1.5
    add_beam(bS, (x_, bcy + bsy / 2 - 0.3, Z2 + bh), (x_, bcy + bsy / 2 - 0.3, Z2 + bh + 1.1), 0.06)
add_beam(bS, (bcx - bsx / 2, bcy + bsy / 2 - 0.3, Z2 + bh + 1.1), (bcx + bsx / 2, bcy + bsy / 2 - 0.3, Z2 + bh + 1.1), 0.08)
for s_ in (-1, 1):                                                                              # 竖管落进池里的支架
    add_beam(bS, (tp.x + s_ * (rD + 0.6), tp.y, Z2 + bh), (tp.x + s_ * (rD + 0.6), tp.y, zbot + 0.6), 0.3)
add_beam(bS, (tp.x - rD - 1.0, tp.y, zbot + 0.6), (tp.x + rD + 1.0, tp.y, zbot + 0.6), 0.4)
DR_KEEP.append([(bcx - bsx / 2 - 3, bcy - bsy / 2 - 3), (bcx + bsx / 2 + 3, bcy - bsy / 2 - 3), (bcx + bsx / 2 + 3, bcy + bsy / 2 + 3), (bcx - bsx / 2 - 3, bcy + bsy / 2 + 3)])

# ------------------------------------------------------------------ L2 明渠：底板 + 两侧渠壁 + 窄水面，转角做实心角墩
P3c, Lc = _seg_pts(_CHN["pts"], _CHN["bed"][0], _CHN["bed"][1])
for A_, B_ in zip(P3c, P3c[1:]):
    d_ = Vector((B_.x - A_.x, B_.y - A_.y, 0)); L_ = d_.length; d_.normalize(); n_ = Vector((-d_.y, d_.x, 0))
    rz = math.atan2(d_.y, d_.x); m_ = (A_ + B_) / 2; bed = (A_.z + B_.z) / 2
    add_box(bC, (m_.x, m_.y, Z2 + bed / 2), (L_ + wi + 2 * wt, wi + 2 * wt, bed), rz)          # 底板
    for s_ in (-1, 1):
        o = n_ * s_ * (wi / 2 + wt / 2)
        add_box(bC, (m_.x + o.x, m_.y + o.y, Z2 + wh / 2), (L_ + (wi + 2 * wt if s_ else 0), wt, wh), rz)
        k = 0.0
        while k < L_:                                                                             # 渠壁顶的伸缩缝
            q = A_ + d_ * k + o; add_box(bK, (q.x, q.y, Z2 + wh + 0.01), (0.25, wt + 0.02, 0.02), rz); k += 8.0
    add_box(bW, (m_.x, m_.y, Z2 + _CHN["water"]), (L_, wi - 0.1, 0.08), rz)                     # 水面（窄窄一道）
DR_KEEP.append(buffer_path([tuple(p) for p in _CHN["pts"]], wi / 2 + wt + 2.5))
del_islands(("10 石像", "10 石像光环"), buffer_path([tuple(p) for p in _CHN["pts"]], wi / 2 + wt + 3.0))   # 删掉渠线上的石像
for (fx, fy) in DS["footbridges"]:                                                              # 人行小桥（街道跨渠的地方）
    hz = any(abs(fy - p[1]) < 1 for p in _CHN["pts"][1:3]) and fx < -340
    w_, l_ = 3.0, wi + 2 * wt + 1.6
    add_box(bC, (fx, fy, Z2 + wh + 0.2), ((w_, l_, 0.4) if hz else (l_, w_, 0.4)))
    for s_ in (-1, 1):
        if hz:
            add_beam(bS, (fx + s_ * 1.4, fy - l_ / 2, Z2 + wh + 1.4), (fx + s_ * 1.4, fy + l_ / 2, Z2 + wh + 1.4), 0.06)
        else:
            add_beam(bS, (fx - l_ / 2, fy + s_ * 1.4, Z2 + wh + 1.4), (fx + l_ / 2, fy + s_ * 1.4, Z2 + wh + 1.4), 0.06)
        for t_ in (-1, 0, 1):
            q = (fx + s_ * 1.4, fy + t_ * l_ / 2.2) if hz else (fx + t_ * l_ / 2.2, fy + s_ * 1.4)
            add_beam(bS, (q[0], q[1], Z2 + wh + 0.4), (q[0], q[1], Z2 + wh + 1.4), 0.05)
    for s_ in (-1, 1):                                                                          # 两端的斜坡小台阶（从地面上到渠壁顶）
        for k in range(3):
            zt = Z2 + (k + 1) * (wh + 0.4) / 3; off = l_ / 2 + 0.5 + (2 - k) * 0.6
            add_box(bC, ((fx, fy + s_ * off, (Z2 + zt) / 2) if hz else (fx + s_ * off, fy, (Z2 + zt) / 2)), ((w_, 0.6, zt - Z2) if hz else (0.6, w_, zt - Z2)))

# ------------------------------------------------------------------ 渠尾集水井（L2 南缘）：方井 + 格栅 + 暗洞 + 栏杆
SU = DS["sump"]; sx_, sy_ = SU["c"]; ssx, ssy = SU["size"]
for s_ in (-1, 1):
    add_box(bC, (sx_ + s_ * (ssx / 2 - wt / 2), sy_, Z2 + wh / 2), (wt, ssy, wh))
add_box(bC, (sx_, sy_ - ssy / 2 + wt / 2, Z2 + wh / 2), (ssx, wt, wh))
for s_ in (-1, 1):
    w_ = (ssx - wi) / 2 - wt
    add_box(bC, (sx_ + s_ * (wi / 2 + wt + w_ / 2), sy_ + ssy / 2 - wt / 2, Z2 + wh / 2), (w_ + wt, wt, wh))
add_box(bK, (sx_, sy_, Z2 + 0.05), (ssx - 2 * wt - 0.2, ssy - 2 * wt - 0.2, 0.1))               # 井口（黑）：往下是墙里的竖井
for k in range(int((ssx - 2 * wt) // 0.8)):                                                     # 格栅
    x_ = sx_ - ssx / 2 + wt + 0.4 + k * 0.8
    add_beam(bS, (x_, sy_ - ssy / 2 + wt, Z2 + 0.9), (x_, sy_ + ssy / 2 - wt, Z2 + 0.9), 0.12, 0.25)
for k in range(int(ssx // 1.5) + 1):
    x_ = sx_ - ssx / 2 + k * 1.5
    add_beam(bS, (x_, sy_ - ssy / 2 + 0.3, Z2 + wh), (x_, sy_ - ssy / 2 + 0.3, Z2 + wh + 1.1), 0.06)
add_beam(bS, (sx_ - ssx / 2, sy_ - ssy / 2 + 0.3, Z2 + wh + 1.1), (sx_ + ssx / 2, sy_ - ssy / 2 + 0.3, Z2 + wh + 1.1), 0.08)
DR_KEEP.append([(sx_ - ssx / 2 - 3, sy_ - ssy / 2 - 3), (sx_ + ssx / 2 + 3, sy_ - ssy / 2 - 3), (sx_ + ssx / 2 + 3, sy_ + ssy / 2 + 3), (sx_ - ssx / 2 - 3, sy_ + ssy / 2 + 3)])

for lid_, nm_, bm_, col_ in (("L2", "DR 排水管", bP, "pipe"), ("L2", "DR 管卡吊架与栏杆", bS, "steel"), ("L2", "DR 明渠与井", bC, "concrete"),
                             ("L2", "DR 明渠水面", bW, "water"), ("L2", "DR 暗部", bK, "black")):
    mk(nm_, bm_, lc(lid_, "精修"), COL[col_])
print("   86 drainage: inlet %.0f m, drain %.0f m, channel %.0f m" % (Lu, Ld, Lc))
