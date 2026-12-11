# -*- coding: utf-8 -*-
# 01 壳层内部：从东门进入的机械大厅 → 长坡道 → 架空走道 → 西侧出口接桁架桥（没有截图；第1卷 p008–016）
# p008：头顶是密密的桁架屋架；p009/p011：成排的高大立式储罐，地面黑暗，有检修口；p014：墙上巨大的齿轮，
# 立在柱子上的架空钢走道，带栏杆；p015：长长的走道/栈桥，旁边一座格构升降架（带平台），远处巨大的齿轮。
# 两人“迎着风走”找出口：风从西侧出口灌进来，所以出口在走道尽头、比入口高。
# 壳体外墙和屋面在 s01_starry.py（入口层以上掏空）；这里只放大厅内部。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("machine", (0.45, 0.46, 0.48, 1))
rr = random.Random(111)
X0, X1, Y0, Y1 = sx0 + WT, sx1 - WT, sy0 + WT, sy1 - WT        # 大厅内净空
F, CEIL = HALL0, SH_TOP - 4                                       # 地面 L1+30，屋面底 L1+136
RY = -905.0                                                       # 坡道与架空走道所在的纵线（入口线 y=-940 北侧）
bst, bmc, btk, bdk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ 屋架：南北向格构大梁，每 24 m 一榀 + 柱网
for x_ in range(int(X0) + 12, int(X1), 24):
    lattice_girder(bst, (x_, Y0, CEIL - 9), (x_, Y1, CEIL - 9), h=8, wd=2.0, w=0.6, wb=0.3)
for y_ in (Y0 + 60, scy, Y1 - 60):                                 # 纵向系杆
    add_beam(bst, (X0, y_, CEIL - 1), (X1, y_, CEIL - 1), 0.8)
for x_ in range(int(X0) + 36, int(X1) - 20, 72):
    for y_ in (Y0 + 70, Y1 - 70):
        add_box(bst, (x_, y_, (F + CEIL - 9) / 2), (3, 3, CEIL - 9 - F))

# ------------------------------------------------------------------ 立式储罐：南侧两排、北侧一排（p009）
TANKS = [(x_, y_) for x_ in range(int(X0) + 60, int(X1) - 40, 44) for y_ in (-1010, -1062)] + \
        [(x_, -820) for x_ in range(int(X0) + 80, int(X1) - 40, 52)]
for (tx, ty) in TANKS:
    h_ = rr.uniform(36, 52); r_ = rr.uniform(8, 10)
    add_cyl(btk, (tx, ty, F), (tx, ty, F + h_), r_, seg=24); add_sphere(btk, (tx, ty, F + h_), r_, squash=0.25)
    for k in range(1, int(h_ // 9)):
        add_cyl(bst, (tx, ty, F + k * 9), (tx, ty, F + k * 9 + 0.5), r_ + 0.2, seg=24)
    a = rr.uniform(0, 6.28)
    add_beam(bst, (tx + (r_ + 0.8) * math.cos(a), ty + (r_ + 0.8) * math.sin(a), F), (tx + (r_ + 0.8) * math.cos(a), ty + (r_ + 0.8) * math.sin(a), F + h_), 0.6, 0.2)   # 爬梯
    add_cyl(bmc, (tx, ty, F + h_ + r_ * 0.25), (tx, ty, CEIL - 9), 0.9, seg=10)          # 罐顶到屋架的管
for k in range(len(TANKS) - 1):                                                        # 罐间连接管
    (ax, ay), (bx_, by_) = TANKS[k], TANKS[k + 1]
    if abs(ay - by_) < 1:
        add_cyl(bmc, (ax, ay, F + 6), (bx_, by_, F + 6), 1.4, seg=12)

# ------------------------------------------------------------------ 入口层地面：检修口（暗）、地面轨道
for k in range(14):
    hx, hy = rr.uniform(X0 + 30, X1 - 30), rr.uniform(-990, -870)
    if abs(hy - (-940)) > 8:
        add_box(bdk, (hx, hy, F + 0.05), (rr.choice((4, 6, 8)), rr.choice((4, 6)), 0.12))
for g in (-0.7, 0.7):
    add_box(bst, ((X0 + X1) / 2, -940 + g, F + 0.15), (X1 - X0, 0.15, 0.3))

# ------------------------------------------------------------------ 东墙内侧：进风风扇的风筒
for k in range(3):
    fy = scy - 100 + k * 100
    add_cyl(bmc, (X1, fy, L1z + 95), (X1 - 24, fy, L1z + 95), 28, seg=32)
    add_cyl(bdk, (X1 - 24, fy, L1z + 95), (X1 - 24.3, fy, L1z + 95), 25, seg=32)
    for j in range(6):                                                                  # 风扇叶片
        a = j / 6 * 6.283
        add_beam(bst, (X1 - 25, fy, L1z + 95), (X1 - 25, fy + 22 * math.cos(a), L1z + 95 + 22 * math.sin(a)), 5, 0.6)

# ------------------------------------------------------------------ 北墙上的大齿轮组（p014–015）
def gear(bm_, c, r, axis_y=True, teeth=None, t=2.5):
    teeth = teeth or max(12, int(r * 2.2))
    p0 = Vector(c); dv = Vector((0, -t, 0)) if axis_y else Vector((t, 0, 0))        # 北墙齿轮朝 -y、西墙齿轮朝 +x（都朝向大厅内）
    add_cyl(bm_, p0, p0 + dv, r, seg=max(24, teeth * 2))
    add_cyl(bm_, p0 + dv, p0 + dv * 1.6, r * 0.18, seg=16)
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        o = Vector((math.cos(a), 0, math.sin(a))) if axis_y else Vector((0, math.cos(a), math.sin(a)))
        add_box(bm_, tuple(p0 + dv * 0.5 + o * (r + 0.9)), (2.0, 2.0, 2.0) if axis_y else (2.0, 2.0, 2.0), 0)
    for k in range(6):                                                                  # 轮辐（暗槽）
        a = 2 * math.pi * k / 6
        o = Vector((math.cos(a), 0, math.sin(a))) if axis_y else Vector((0, math.cos(a), math.sin(a)))
        add_beam(bdk, p0 + dv * 1.05 + o * r * 0.3, p0 + dv * 1.05 + o * r * 0.8, r * 0.25, 0.3)
for (gx, gz, r_) in ((600, F + 52, 22), (636, F + 72, 12), (655, F + 40, 9), (720, F + 60, 16), (520, F + 30, 10)):
    gear(bmc, (gx, Y1, gz), r_)
gear(bmc, (X0, -1000, F + 50), 18, axis_y=False)                                        # 西墙上的一组
gear(bmc, (X0, -975, F + 70), 10, axis_y=False)

# ------------------------------------------------------------------ 路线：东门 → 地面 → 长坡道（+30 m）→ 架空走道 → 西出口
R0, R1 = 790.0, 580.0                                                                  # 坡道起止 x
def deck(p0, p1, w=4.0, rail=True, cols=12.0):
    p0, p1 = Vector(p0), Vector(p1)
    add_beam(bst, p0 - Vector((0, 0, 0.3)), p1 - Vector((0, 0, 0.3)), w, 0.6)
    d = (p1 - p0); n = Vector((-d.y, d.x, 0)).normalized()
    if rail:
        for s_ in (-1, 1):
            o = n * (w / 2 - 0.1) * s_
            add_beam(bst, p0 + o + Vector((0, 0, 1.1)), p1 + o + Vector((0, 0, 1.1)), 0.08)
            m = max(1, int(d.length / 2))
            for k in range(m + 1):
                q = p0 + d * (k / m) + o
                add_beam(bst, q, q + Vector((0, 0, 1.1)), 0.06)
    m = max(1, int(Vector((d.x, d.y)).length / cols))
    for k in range(m + 1):
        q = p0 + d * (k / m)
        if q.z - F > 1.5:
            add_beam(bst, (q.x, q.y, F), (q.x, q.y, q.z - 0.6), 0.6)
deck((X1 - 2, -940, F + 0.3), (R0 + 10, -940, F + 0.3), w=8, rail=False)                # 地面通道（入口线）
deck((R0 + 10, -940, F + 0.3), (R0, RY, F + 0.3), w=6, rail=False)
deck((R0, RY, F + 0.3), (R1, RY, DECK), w=5)                                            # 长坡道
deck((R1, RY, DECK), (R1 - 30, RY, DECK), w=5)                                         # 平台
deck((R1 - 30, RY, DECK), (X0 + 40, -945, DECK), w=4)                                  # 架空走道
deck((X0 + 40, -945, DECK), (X0 - WT, -945, DECK), w=BW - 2, rail=True)                # 出口前平台（接桥面）
for k in range(int((R0 - R1) // 6)):                                                   # 坡道上的防滑横条
    x_ = R0 - 3 - k * 6; z_ = F + 0.3 + (DECK - F - 0.3) * (R0 - x_) / (R0 - R1)
    add_box(bst, (x_, RY, z_ + 0.1), (0.3, 4.6, 0.15))
# 升降架（p015）：格构塔 + 升降平台，立在坡道旁
LX, LY = R1 + 40, RY - 16
lattice_col(bst, (LX, LY, F), DECK + 30 - F, a=6, step=4, w=0.5, wd=0.2)
add_box(bmc, (LX, LY, DECK - 8), (5.2, 5.2, 0.6))
for s_ in (-1, 1):
    add_beam(bst, (LX - 2.6, LY + s_ * 2.6, DECK - 8), (LX + 2.6, LY + s_ * 2.6, DECK - 8 + 1.1), 0.08)
add_box(bmc, (LX, LY, DECK + 31), (8, 8, 3))                                           # 顶部卷扬机房
# ------------------------------------------------------------------ 迷路——多层走道网、岔路和断头路（原作两人在里面找不到出口，最后“迎着风走”）
# 正确路线：东门 → 长坡道 → 架空走道 → 西出口（上面那几段）。下面这些都是岔路：有的绕一圈接回来，有的走到头是断口或封死的门。
LA, LC = F + 14, F + 60                                            # 低层走道、高层走道（高于罐顶）
def stair(p0, p1, w=2.4):
    p0, p1 = Vector(p0), Vector(p1); d_ = p1 - p0; L_ = d_.length
    add_beam(bst, p0 - Vector((0, 0, 0.4)), p1 - Vector((0, 0, 0.4)), w, 0.4)
    n_ = max(2, int(abs(d_.z) / 0.5))
    for k in range(n_):
        q = p0 + d_ * ((k + 0.5) / n_)
        hz = Vector((d_.x, d_.y, 0)).normalized()
        add_beam(bst, q - hz * 0.3, q + hz * 0.3 + Vector((0, 0, 0.0)), w, 0.25)
    side = Vector((-d_.y, d_.x, 0)).normalized() * (w / 2)
    for s_ in (-1, 1):
        add_beam(bst, p0 + side * s_ + Vector((0, 0, 1.0)), p1 + side * s_ + Vector((0, 0, 1.0)), 0.07)
def broken_end(p, d_dir, z):
    """断口：走道板翘起/下垂一截 + 吊着的残杆"""
    p = Vector((p[0], p[1], z)); d_dir = Vector((d_dir[0], d_dir[1], 0)).normalized()
    add_beam(bst, p, p + d_dir * 6 + Vector((0, 0, -4)), 3.2, 0.5)
    add_beam(bst, p + d_dir * 3, p + d_dir * 4 + Vector((0, 0, -12)), 0.25)
# 1) 低层走道（南侧，入口线和罐区之间）：地面楼梯上去，一路向西，西端断掉
stair((850, -958, F + 0.3), (850 - 42, -958, LA))
deck((808, -968, LA), (540, -968, LA), w=3)
broken_end((540, -968), (-1, 0), LA)
#    1a) 向南穿过罐间缝隙，走到南墙一扇封死的门
deck((625, -968, LA), (625, Y0 + 2, LA), w=2.5)
add_box(bdk, (625, Y0 + 0.2, LA + 2.5), (3, 0.4, 5))
add_box(bmc, (625, Y0 + 0.6, LA + 2.5), (3.6, 0.4, 5.6))                       # 门框（门是封死的）
#    1b) 从坡道中段岔出来、接到低层走道（绕一圈又回到原处）
zr = F + 0.3 + (DECK - F - 0.3) * (R0 - 700) / (R0 - R1)
deck((700, RY, zr), (700, -955, zr), w=2.5)
stair((700, -955, zr), (700, -966, LA))
# 2) 平台向北的岔路：走到北墙齿轮跟前，再上楼梯到更高处，向东走到一半断掉
deck((R1 - 18, RY, DECK), (R1 - 18, Y1 + 18, DECK), w=3)
stair((R1 - 18, Y1 + 18, DECK), (R1 - 18 + 60, Y1 + 18, F + 44))
deck((R1 + 42, Y1 + 18, F + 44), (760, Y1 + 18, F + 44), w=3)
broken_end((760, Y1 + 18), (1, 0), F + 44)
# 3) 高层走道：从升降架顶部出发，越过南侧两排罐顶，东西向，两端都是死路（东端只剩一架爬梯下到罐顶）
deck((LX, LY, LC), (LX, -1036, LC), w=3)
deck((520, -1036, LC), (845, -1036, LC), w=3, cols=200)
for x_ in range(530, 845, 48):                                                   # 吊杆（挂在屋架下）
    add_beam(bst, (x_, -1036, LC + 0.3), (x_, -1036, CEIL - 9), 0.3)
broken_end((520, -1036), (-1, 0), LC)
add_beam(bst, (845, -1034, LC), (845, -1030, F + 50), 0.6, 0.2)
# 4) 正确路线上的一段：走道塌了一节，旁边搭了临时跳板（只能侧身过去）
add_beam(bst, (R1 - 75, -941, DECK - 0.6), (R1 - 80, -944, DECK - 9), 4, 0.5)    # 塌下去挂着的走道板
add_beam(bst, (R1 - 70, -936, DECK + 0.1), (R1 - 86, -942, DECK + 0.1), 0.8, 0.12)
# 路标/指示牌（p014 箭头）
for (x_, y_, z_) in ((805, -936, F + 4), (R1 - 22, RY + 3, DECK + 2.5), (625, -962, LA + 2.5)):
    add_beam(bst, (x_, y_, z_ - 2), (x_, y_, z_), 0.12); add_box(bdk, (x_, y_, z_ + 0.4), (1.6, 0.1, 0.8))
mk("01 壳层内部_钢构（屋架/走道/升降架）", bst, lc("L1", "精修"), COL["steel"])
mk("01 壳层内部_机械（齿轮/风筒/管）", bmc, lc("L1", "精修"), COL["machine"])
mk("01 壳层内部_储罐", btk, lc("L1", "精修"), COL["tank"]); mk("01 壳层内部_暗部", bdk, lc("L1", "精修"), COL["black"])
