# -*- coding: utf-8 -*-
# 30 潜艇 / 风电场（截图 ×2；第4卷 p113–128，考证 Q10）。
# 风电场：穿过成片的风车“森林”（截图：密密麻麻的细杆，每根挂着长条形帆板，高低两三层，一直铺到雾里）。
# 潜艇：被高大的铁丝网围住的雪地平地上，潜艇直接躺在地上、略倾斜，艇首下有支架；艇旁两座脚手架塔；一根顶部损坏的信号杆；
#   地上一块钢格板。按已确认设计：被雪填平的旧干船坞（坑沿只露一圈矮墙）+ 龙骨墩。
# 替换占位“30-32 旧干船坞与潜艇”“30 围栏”（这两段占位不消耗 R）。
PLACEHOLDER_OFF.add("30-32 旧干船坞与潜艇"); PLACEHOLDER_OFF.add("30 围栏")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("sub", (0.22, 0.23, 0.25, 1))
COL.setdefault("sail", (0.86, 0.87, 0.88, 1))
r30 = random.Random(3001)
c30 = lc("L4", "精修")
X, Y, Z4 = P(30)
bSub, bSn, bSt, bCo, bFe = (bmesh.new() for _ in range(5))       # 潜艇 / 积雪 / 钢构 / 混凝土 / 围栏
# ------------------------------------------------------------------ 旧干船坞：坑沿矮墙 + 雪填平的坑面
DW, DL = 64.0, 230.0
for s_ in (-1, 1):
    add_box(bCo, (X, Y + s_ * DW / 2, Z4 + 0.6), (DL, 2.5, 1.2))
    add_box(bCo, (X + s_ * DL / 2, Y, Z4 + 0.6), (2.5, DW, 1.2))
add_box(bSn, (X, Y, Z4 + 0.3), (DL - 3, DW - 3, 0.6))
for k in range(6):                                                # 坑沿的系缆桩
    add_cyl(bCo, (X - 100 + k * 40, Y - DW / 2, Z4 + 1.2), (X - 100 + k * 40, Y - DW / 2, Z4 + 2.2), 0.6, seg=10)
# ------------------------------------------------------------------ 潜艇：艇身 + 艇首/艇尾收分 + 指挥塔 + 尾舵；艇首略抬、轻微横倾
HL, HR = 150.0, 7.5
ax = Vector((math.cos(math.radians(5)), math.sin(math.radians(5)), math.sin(math.radians(2.5)))).normalized()
C0 = Vector((X, Y + 2, Z4 + HR + 2.2))
bow, stern = C0 - ax * HL / 2, C0 + ax * HL / 2                   # 艇首朝西
add_cyl(bSub, bow + ax * 18, stern - ax * 25, HR, seg=28)
add_cyl(bSub, bow + ax * 18, bow + ax * 3, HR, seg=28, r2=HR * 0.55)
add_sphere(bSub, bow + ax * 3.2, HR * 0.55)
add_cyl(bSub, stern - ax * 25, stern, HR, seg=28, r2=1.2)
for (dv, dz) in ((0, 1), (0, -1), (1, 0), (-1, 0)):               # 十字尾舵
    side = Vector((-ax.y, ax.x, 0)).normalized()
    o = side * dv * 6.5 + Vector((0, 0, dz * 6.5))
    add_beam(bSub, stern - ax * 9 + o * 0.3, stern - ax * 4 + o, 0.5, 3)
add_cyl(bSub, stern, stern + ax * 2.5, 2.6, seg=12)               # 螺旋桨毂
SC = bow + ax * 52 + Vector((0, 0, HR))                            # 指挥塔
add_box(bSub, (SC.x, SC.y, SC.z + 5), (16, 4.8, 10), math.radians(5))
add_box(bSub, (SC.x - 2, SC.y, SC.z + 10.6), (10, 4.2, 1.2), math.radians(5))
for s_ in (-1, 1):                                                 # 指挥塔水平舵
    add_box(bSub, (SC.x, SC.y + s_ * 5, SC.z + 6), (4, 6, 0.5), math.radians(5))
add_cyl(bSt, (SC.x - 3, SC.y, SC.z + 11.2), (SC.x - 3, SC.y, SC.z + 11.6), 0.9, seg=12)        # 圆形舱口（p119）
for k in range(4):                                                 # 潜望镜、天线
    add_beam(bSt, (SC.x - 4 + k * 2, SC.y, SC.z + 11), (SC.x - 4 + k * 2, SC.y, SC.z + 13 + k), 0.2)
for k in range(12):                                                # 艇背导弹舱盖（p127 有发射筒竖井）
    p_ = bow + ax * (66 + (k // 2) * 6) + Vector((0, 0, HR - 0.2)) + Vector((-ax.y, ax.x, 0)).normalized() * (1.6 if k % 2 else -1.6)
    add_cyl(bSt, p_, p_ + Vector((0, 0, 0.3)), 1.1, seg=12)
add_box(bSn, ((bow.x + stern.x) / 2, (bow.y + stern.y) / 2, (bow.z + stern.z) / 2 + HR + 0.15), (HL - 40, 3.5, 0.3), math.atan2(ax.y, ax.x))   # 艇背积雪
for k in range(7):                                                 # 龙骨墩
    p_ = bow + ax * (22 + k * 18)
    add_box(bCo, (p_.x, p_.y, (Z4 + p_.z - HR) / 2 + 0.3), (3, 8, max(p_.z - HR - Z4, 1)), math.atan2(ax.y, ax.x))
add_beam(bSt, (bow.x + 6, bow.y, Z4), (bow.x + 6, bow.y, bow.z - HR * 0.4), 1.2)               # 艇首下的支架
add_beam(bSt, (bow.x + 2, bow.y - 3, Z4), (bow.x + 7, bow.y, bow.z - HR * 0.5), 0.6)
# ------------------------------------------------------------------ 脚手架塔 ×2（截图：指挥塔前后各一座，带梯子）
for u in (40, 72):
    p_ = bow + ax * u - Vector((-ax.y, ax.x, 0)).normalized() * (HR + 3.5)
    add_scaffold(bSt, (p_.x, p_.y, Z4), 5, 4, HR * 2 + 4, step=2.5, w=0.18)
    for k in range(int((HR * 2 + 4) // 2.5)):
        add_box(bSt, (p_.x, p_.y, Z4 + k * 2.5 + 2.4), (5, 4, 0.12))
    add_beam(bSt, (p_.x + 1.5, p_.y - 2.2, Z4), (p_.x + 1.5, p_.y - 2.2, Z4 + HR * 2 + 4), 0.1)
# ------------------------------------------------------------------ 信号杆（顶部损坏）、钢格板、倒下的龙门吊残骸
SP = Vector((X + 140, Y - 40, Z4))
lattice_col(bSt, (SP.x, SP.y, Z4), 26, a=1.4, step=1.8, w=0.18, wd=0.08)
add_beam(bSt, (SP.x - 4, SP.y, Z4 + 25), (SP.x + 3, SP.y, Z4 + 22.5), 0.25)
add_beam(bSt, (SP.x, SP.y, Z4 + 26), (SP.x + 2.5, SP.y + 1, Z4 + 30), 0.2)
add_box(bSt, (X - 40, Y - 48, Z4 + 0.15), (14, 10, 0.3), 0.2)
add_beam(bSt, (X + 60, Y + 52, Z4 + 1), (X + 135, Y + 24, Z4 + 3), 3.5, 3.5)
add_beam(bSt, (X + 60, Y + 52, Z4 + 1), (X + 62, Y + 52, Z4 + 26), 2.5)
# ------------------------------------------------------------------ 高铁丝网围栏（p114：“被围栏挡住”），东侧留一个出口
fx0, fy0, fw, fh = X - 170, Y - 115, 340, 230
for (a_, b_) in [((fx0, fy0), (fx0 + fw, fy0)), ((fx0 + fw, fy0), (fx0 + fw, fy0 + fh * 0.45)), ((fx0 + fw, fy0 + fh * 0.55), (fx0 + fw, fy0 + fh)),
                 ((fx0 + fw, fy0 + fh), (fx0, fy0 + fh)), ((fx0, fy0 + fh), (fx0, fy0))]:
    A_, B_ = Vector(a_), Vector(b_); n_ = int((B_ - A_).length // 4)
    for k in range(n_ + 1):
        q = A_ + (B_ - A_) * (k / max(n_, 1))
        add_beam(bFe, (q.x, q.y, Z4), (q.x, q.y, Z4 + 7), 0.15)
        add_beam(bFe, (q.x, q.y, Z4 + 7), (q.x + 0.6, q.y + 0.6, Z4 + 7.8), 0.08)
    for zz in (0.3, 3.5, 7.0):
        add_beam(bFe, (A_.x, A_.y, Z4 + zz), (B_.x, B_.y, Z4 + zz), 0.06)
# ------------------------------------------------------------------ 风电场加密：细杆 + 1–2 片长条帆板，高低错开
WZ = [(550, 940), (1240, 940), (1240, 1470), (550, 1470)]          # 风车“森林”铺满 L4 东北这一整片（截图里一直铺到雾里）
clear_scatter("L4", WZ)
wx0, wx1, wy0, wy1 = poly_bounds(WZ)
bWp, bWs = bmesh.new(), bmesh.new()
TOWERS30 = [tuple(p_) for p_ in TR["pos"]] + [tuple(t_["pos"]) for t_ in CT]            # 只避开基干塔、联络塔（不用 kept：其中的机位视线走廊会在风车里留出一条空带）
nw = 0
xx = wx0 + 4
while xx < wx1:
    yy = wy0 + 4
    while yy < wy1:
        px, py = xx + r30.uniform(-3.5, 3.5), yy + r30.uniform(-3.5, 3.5); yy += r30.uniform(6.5, 8.5)
        if not pip(px, py, WZ) or not on_plate(px, py, "L4") or not pip_inset(px, py, outline("L4"), 45) or any(math.hypot(px - tx_, py - ty_) < 60 for tx_, ty_ in TOWERS30) \
                or any(l_ == "L4" and pip(px, py, q_) for l_, q_ in KEEP_POLY) \
                or r30.random() > min(1.0, 0.12 + min(poly_edge_dist(px, py, WZ), poly_edge_dist(px, py, outline("L4")) - 45) / 110):   # 边缘 100 m 渐稀；避开高台
            continue
        h_ = r30.uniform(8, 22)
        add_beam(bWp, (px, py, Z4), (px, py, Z4 + h_), 0.22)
        az = r30.uniform(-0.5, 0.5)
        for k in range(1 if r30.random() < 0.55 else 2):
            zc = Z4 + h_ - 1.5 - k * r30.uniform(3, 6)
            L_ = r30.uniform(4, 10); Hh = r30.uniform(1.6, 3.2)
            # 帆板贴在杆子侧面（法向只偏 0.16 m，不悬空）；o_ 只取沿板长方向的分量
            u_ = Vector((-math.sin(az), math.cos(az))); n_ = Vector((math.cos(az), math.sin(az)))
            o_ = Vector((math.cos(az) * L_ / 2 * 0.2, math.sin(az) * L_ / 2))
            c_ = Vector((px, py)) + u_ * o_.dot(u_) + n_ * 0.16
            add_box(bWs, (c_.x, c_.y, zc), (0.12, L_, Hh), az)
        if r30.random() < 0.06:                                    # 坏掉的：帆板歪着挂下来（一端挂在杆子上）
            L2_ = r30.uniform(4, 8); a2_ = az + 0.9; u2 = Vector((-math.sin(a2_), math.cos(a2_)))
            c_ = Vector((px, py)) + u2 * (L2_ / 2 - 0.3)
            add_box(bWs, (c_.x, c_.y, Z4 + h_ * 0.5), (0.12, L2_, 2.5), a2_)
        nw += 1
    xx += r30.uniform(6.5, 8.5)
print("   30: wind poles", nw)
mk("30 潜艇", bSub, c30, COL["sub"]); mk("30 积雪", bSn, c30, COL["snow"]); mk("30 钢构", bSt, c30, COL["steel"])
mk("30 船坞矮墙与龙骨墩", bCo, c30, COL["concrete"]); mk("30 围栏", bFe, c30, COL["steel"])
mk("30 风电场_杆", bWp, c30, COL["pillar"]); mk("30 风电场_帆板", bWs, c30, COL["sail"])
