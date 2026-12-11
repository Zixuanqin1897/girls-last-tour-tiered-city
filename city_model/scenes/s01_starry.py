# -*- coding: utf-8 -*-
# 01 星空：壳层西出口 → 铁路桁架高架桥 → 西端深色楼梯塔（截图 01；第1卷 p015–021）
# 原作 p018：桥是“下承 Warren 矮桁架 + 钢排架桥墩”的铁路高架桥，桥面在中高层楼顶附近；p019：桥面多股铁轨、枕木，
# 一侧立着带横担和绝缘子的电线杆；p017：桥边有深色高墙/高楼，墙上挂管、断挑梁。
# 替换灰模占位“01 城市基盘壳层”（壳体本身照搬，桥从 L1+118 降到 L1+60）。
PLACEHOLDER_OFF.add("01 城市基盘壳层")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))      # 生锈钢构
COL.setdefault("shell", (0.56, 0.56, 0.54, 1))      # 壳层外墙（旧混凝土色）
COL.setdefault("darkbld", (0.12, 0.12, 0.14, 1))    # 深色塔楼
rr = random.Random(101)
L1z = Z["L1"]
sh = [z_ for z_ in S["zones"] if z_["name"].startswith("城市基盘壳层")][0]["poly"]
sx0, sx1, sy0, sy1 = poly_bounds(sh); scy = (sy0 + sy1) / 2
SH_TOP = L1z + 140
DECK = L1z + 60                 # 桥面顶标高
BY = -945.0                     # 桥中线
BW = 16.0                       # 桥面宽（三股道）
TX, TY, TW, TH2 = 150.0, BY + BW / 2 + 12, 24.0, 115.0   # 西端深色楼梯塔（紧贴桥北侧，南墙开门接桥）
XE, XW = sx0, 118.0            # 桥东端（壳层西墙）/ 西端（车挡+断头）

# ------------------------------------------------------------------ 壳层（照搬灰模 + 西立面细化）
bs, bsd = bmesh.new(), bmesh.new()
HALL0, WT = L1z + 30, 5.0                                                        # 大厅地面（= 东门门槛）、外墙厚
add_box(bs, ((sx0 + sx1) / 2, scy, HALL0 / 2), (sx1 - sx0, sy1 - sy0, HALL0))   # 下部沉箱（实心，内部设备层不建模）
for (cx_, cy_, w_, d_) in (((sx0 + sx1) / 2, sy0 + WT / 2, sx1 - sx0, WT), ((sx0 + sx1) / 2, sy1 - WT / 2, sx1 - sx0, WT)):
    add_box(bs, (cx_, cy_, (HALL0 + SH_TOP) / 2), (w_, d_, SH_TOP - HALL0))     # 南、北外墙（内部大厅见 s01b）
ED0, ED1, EDH = -948.0, -932.0, 16.0                                            # 东门开洞，能进出
for (ya, yb, za, zb) in ((sy0 + WT, ED0, HALL0, SH_TOP), (ED1, sy1 - WT, HALL0, SH_TOP), (ED0, ED1, HALL0 + EDH, SH_TOP)):
    add_box(bs, (sx1 - WT / 2, (ya + yb) / 2, (za + zb) / 2), (WT, yb - ya, zb - za))
OY0, OY1, OZ0, OZ1 = BY - BW / 2 + 1, BY + BW / 2 - 1, DECK, DECK + 12           # 西墙出口洞口（风从这里灌进来）
for (ya, yb, za, zb) in ((sy0 + WT, OY0, HALL0, SH_TOP), (OY1, sy1 - WT, HALL0, SH_TOP), (OY0, OY1, HALL0, OZ0), (OY0, OY1, OZ1, SH_TOP)):
    add_box(bs, (sx0 + WT / 2, (ya + yb) / 2, (za + zb) / 2), (WT, yb - ya, zb - za))
add_box(bs, ((sx0 + sx1) / 2, scy, SH_TOP - 2), (sx1 - sx0, sy1 - sy0, 4))       # 屋面
for k in range(3):
    add_cyl(bs, (sx1 + 0.5, scy - 100 + k * 100, L1z + 95), (sx1 + 6, scy - 100 + k * 100, L1z + 95), 28, seg=24)   # 抬高，让出东门
add_beam(bs, (1000, -960, L1z + 1), (sx1 + 5, -940, L1z + 30), 18, 3)
for s_ in (-1, 1):                                                               # 门框（两侧壁柱 + 门楣），门洞本身留空
    add_box(bs, (sx1 + 1.5, -940 + s_ * 9.5, HALL0 + EDH / 2), (3, 3, EDH))
add_box(bs, (sx1 + 1.5, -940, HALL0 + EDH + 1.5), (3, 22, 3))
for yy in range(int(sy0) + 15, int(sy1), 30):                                   # 西立面壁柱
    add_box(bs, (sx0 - 1.5, yy, SH_TOP / 2 + L1z / 2), (3, 3, SH_TOP - L1z))
for zz in (L1z + 30, L1z + 95, L1z + 125):                                      # 横向檐板
    add_box(bs, (sx0 - 1.2, scy, zz), (2.4, sy1 - sy0, 1.2))
for k in range(6):                                                               # 竖管
    yy = sy0 + 30 + k * 57 + rr.uniform(-8, 8)
    if abs(yy - BY) < 14:
        continue
    r_ = rr.uniform(0.8, 1.6)
    add_cyl(bs, (sx0 - 3, yy, L1z), (sx0 - 3, yy, SH_TOP - rr.uniform(5, 40)), r_, seg=10)
    for zz in range(int(L1z) + 15, int(SH_TOP) - 10, 24):
        add_box(bs, (sx0 - 2, yy, zz), (2.4, r_ * 2.4, 0.5))
add_box(bs, (sx0 - 4, BY, DECK - 0.6), (8, BW + 8, 1.2))                        # 出口平台
for k in range(5):                                                               # 断挑梁
    yy = sy0 + 40 + k * 70
    if abs(yy - BY) > 20:
        add_beam(bs, (sx0, yy, L1z + 80 + k * 7), (sx0 - rr.uniform(6, 16), yy, L1z + 78 + k * 7), 1.4, 1.8)
mk("01 壳层", bs, lc("L1", "精修"), COL["shell"]); mk("01 壳层_门洞", bsd, lc("L1", "精修"), COL["black"])

# ------------------------------------------------------------------ 铁路桁架高架桥
bb, br = bmesh.new(), bmesh.new()
L = XE - XW
add_box(bb, ((XE + XW) / 2, BY, DECK - 0.6), (L, BW, 1.2))                      # 桥面板
for dy in (-BW / 2 + 1.5, -2.5, 2.5, BW / 2 - 1.5):                              # 纵梁
    add_box(bb, ((XE + XW) / 2, BY + dy, DECK - 2.2), (L, 0.8, 2.0))
for k in range(int(L // 6)):                                                     # 横梁
    add_box(bb, (XE - 3 - k * 6, BY, DECK - 2.0), (0.6, BW, 1.4))
# 桥墩：钢排架（两柱 + 横撑 + 交叉斜撑），每 32 m 一榀
for xx in [XE - 20 - k * 32 for k in range(int((L - 20) // 32) + 1)]:
    ya, yb = BY - BW / 2 + 1, BY + BW / 2 - 1
    for y_ in (ya, yb):
        add_box(bb, (xx, y_, (L1z + DECK - 3) / 2), (1.4, 1.4, DECK - 3 - L1z))
        add_box(bb, (xx, y_, L1z + 0.6), (3.5, 3.5, 1.2))                       # 柱脚
    zz = L1z
    while zz < DECK - 10:
        add_beam(bb, (xx, ya, zz + 12), (xx, yb, zz + 12), 0.7)
        add_beam(bb, (xx, ya, zz), (xx, yb, zz + 12), 0.45); add_beam(bb, (xx, yb, zz), (xx, ya, zz + 12), 0.45)
        zz += 12
# 下承矮桁架（Warren），两侧，节间 8 m，高 5.5 m；个别杆件缺失或弯折
TH, PN = 6.0, 8.0
for side in (-1, 1):
    y_ = BY + side * (BW / 2 - 0.4)
    n = int(L // PN)
    add_box(bb, ((XE + XW) / 2, y_, DECK + 0.6), (L, 0.9, 1.2))                  # 下弦
    for k in range(n):
        x0_, x1_ = XE - k * PN, XE - (k + 1) * PN
        broken = rr.random() < 0.06
        if not broken:
            add_beam(bb, (x0_, y_, DECK + TH), (x1_, y_, DECK + TH), 1.0, 1.1)   # 上弦
        else:
            add_beam(bb, (x0_, y_, DECK + TH), (x0_ - PN * 0.45, y_ + side * 1.5, DECK + TH - 1.6), 0.8, 0.9)
        if k % 2 == 0:
            add_beam(bb, (x0_, y_, DECK + 1), (x1_, y_, DECK + TH), 0.8, 0.9)
        else:
            add_beam(bb, (x0_, y_, DECK + TH), (x1_, y_, DECK + 1), 0.8, 0.9)
        add_beam(bb, (x0_, y_, DECK + 1), (x0_, y_, DECK + TH), 0.35, 0.5)      # 竖杆
        add_box(bb, (x0_, y_, DECK + TH), (1.4, 1.0, 1.2))                       # 节点板
        if rr.random() < 0.12:                                                    # 悬挂的断杆
            add_beam(bb, (x0_ - 3, y_, DECK + TH), (x0_ - 5, y_ + side * 2, DECK + TH - 3.5), 0.3)
# 轨道：三股，枕木 + 钢轨；西端车挡
for dy in (-5.0, 0.0, 5.0):
    yc = BY + dy
    x_ = XE - 2
    while x_ > XW + 2:
        add_box(br, (x_, yc, DECK + 0.1), (0.3, 2.6, 0.2)); x_ -= 1.2
    for g in (-0.72, 0.72):
        add_box(br, ((XE + XW) / 2, yc + g, DECK + 0.32), (L - 4, 0.12, 0.25))
    add_box(bb, (XW + 3, yc, DECK + 0.8), (0.8, 3.0, 1.6))
# 电线杆（南侧，每 40 m）：杆 + 两道横担 + 绝缘子 + 下垂电线
poles = [XE - 18 - k * 40 for k in range(int((L - 18) // 40) + 1)]
yp = BY - BW / 2 + 1.6
for i, xx in enumerate(poles):
    lean = rr.uniform(-0.4, 0.4)
    top = (xx + lean, yp, DECK + 11)
    add_beam(br, (xx, yp, DECK), top, 0.35)
    for zz, wd in ((DECK + 10.3, 3.2), (DECK + 8.6, 2.4)):
        add_beam(br, (xx + lean, yp - wd / 2, zz), (xx + lean, yp + wd / 2, zz + (0.15 if i % 2 else -0.1)), 0.18)
        for t in (-1, 1):
            add_cyl(br, (xx + lean, yp + t * wd * 0.4, zz + 0.1), (xx + lean, yp + t * wd * 0.4, zz + 0.55), 0.12, seg=6)
    add_box(br, (xx + lean + 0.3, yp, DECK + 6.4), (0.6, 0.6, 1.4))              # 变压器箱
    if i + 1 < len(poles) and rr.random() < 0.7:                                 # 电线（三段折线下垂）
        xn = poles[i + 1]
        for t in (-1, 1):
            a = Vector((xx, yp + t * 1.3, DECK + 10.8)); b_ = Vector((xn, yp + t * 1.3, DECK + 10.8))
            pts = [a + (b_ - a) * f - Vector((0, 0, 1.8 * 4 * f * (1 - f))) for f in (0, .25, .5, .75, 1)]
            for p0, p1 in zip(pts, pts[1:]):
                add_beam(br, p0, p1, 0.07)
    elif rr.random() < 0.6:                                                       # 断线垂下
        add_beam(br, (xx, yp + 1.3, DECK + 10.8), (xx - 2, yp + 1.6, DECK + 3), 0.07)
mk("01 桁架高架桥", bb, lc("L1", "精修"), COL["steel"]); mk("01 轨道与电线杆", br, lc("L1", "精修"), COL["truss"])

# ------------------------------------------------------------------ 西端深色楼梯塔（桥北侧，南墙开门；内有螺旋楼梯下到 L1）
bt_, btd = bmesh.new(), bmesh.new()
add_box(bt_, (TX, TY, L1z + TH2 / 2), (TW, TW, TH2))
add_box(bt_, (TX + 3, TY + 2, L1z + TH2 + 6), (14, 12, 12))                     # 机房
for k in range(3):                                                                # 竖向线脚
    add_box(bt_, (TX - TW / 2 - 0.5, TY - TW / 2 + 4 + k * 8, L1z + TH2 / 2), (1.0, 1.5, TH2))
add_cyl(bt_, (TX - TW / 2 - 2, TY + 3, L1z + 20), (TX - TW / 2 - 2, TY + 3, L1z + TH2 - 6), 1.1, seg=10)   # 西立面竖管
add_cyl(bt_, (TX - TW / 2 - 2, TY + 3, L1z + TH2 - 6), (TX - TW / 2 - 6, TY + 3, L1z + TH2 - 6), 1.4, seg=10)
add_cyl(bt_, (TX + TW / 2 + 2, TY + 6, L1z + 10), (TX + TW / 2 + 2, TY + 6, L1z + TH2 - 20), 0.9, seg=10)  # 东立面竖管
add_cyl(bt_, (TX + TW / 2, TY + 1, DECK + 16), (TX + TW / 2 + 2.5, TY + 1, DECK + 16), 1.6, seg=14)       # 圆形排气口
for zz in (L1z + 40, L1z + 72, L1z + 98):                                         # 断挑梁
    add_beam(bt_, (TX + TW / 2, TY - 2, zz), (TX + TW / 2 + rr.uniform(5, 12), TY - 3, zz - 1), 1.2, 1.6)
for k in range(int(TH2 // 10)):                                                   # 稀疏小窗
    for j in range(3):
        if rr.random() < 0.35:
            add_box(btd, (TX + TW / 2 + 0.1, TY - 8 + j * 8, L1z + 8 + k * 10), (0.4, 2.2, 3))
            add_box(btd, (TX - 7 + j * 7, TY - TW / 2 - 0.1, L1z + 8 + k * 10), (2.2, 0.4, 3))
add_box(btd, (TX + 4, TY - TW / 2 - 0.1, DECK + 4.5), (8, 0.6, 9))               # 通桥的门（暗）
bb = bmesh.new()
# 塔内是车能走的螺旋坡道（第1卷 p019→p020 履带摩托从桥上下到地面；塔外观不变，截图 01 不变）。
# 中线半径 7 m、宽 6 m、6 圈、每圈升 10 m：中线坡度 12.8°，内缘（r=4 m）21.7°，净空 9.2 m —— 满足车辆标准（≤25°、≥1.3 m、≥2.0 m）。
_a0 = math.atan2(-TW / 2, 4.0)                                                    # 两扇门（桥面层、地面层）都在南墙 x=TX+4 处
add_spiral_ramp(bb, (TX, TY), 7.0, DECK, L1z, 6, 6.0, thick=0.8, a0=_a0)
add_cyl(bb, (TX, TY, L1z), (TX, TY, DECK + 3), 3.5, seg=16)                       # 中心筒
for _z in (DECK, L1z + 0.05):                                                     # 门口平台：坡道外缘接到南墙的门
    add_box(bb, (TX + 4, TY - TW / 2 + 1.6, _z - 0.4), (7, 3.2, 0.8))
mk("01 深色楼梯塔", bt_, lc("L1", "精修"), COL["darkbld"]); mk("01 深色楼梯塔_窗", btd, lc("L1", "精修"), COL["black"])
mk("01 塔内螺旋坡道", bb, lc("L1", "精修"), COL["steel"])

# ------------------------------------------------------------------ 桥下与两侧的旧城楼房（楼顶低于桥面；预留带里原本是空的）
bm1, bm2, bw1 = bmesh.new(), bmesh.new(), bmesh.new()
for strip in ((-998, BY - BW / 2 - 4), (BY + BW / 2 + 4, -892)):
    x_ = XE - 12
    while x_ > XW + 8:
        w_ = rr.uniform(14, 28); d_ = min(rr.uniform(14, 30), strip[1] - strip[0] - 2)
        yc = rr.uniform(strip[0] + d_ / 2, strip[1] - d_ / 2)
        if strip[0] > BY and x_ - w_ / 2 < TX + TW / 2 + 90:                    # 塔前留空（截图里塔身一直落到画面底）
            x_ -= w_ + 4; continue
        h_ = rr.uniform(18, 52)
        if rr.random() < 0.85:
            building(bm1 if rr.random() < .7 else bm2, bm2, bw1, (x_ - w_ / 2, yc, L1z + h_ / 2), (w_, d_, h_), rr.uniform(-.05, .05), "apt", 2)
        x_ -= w_ + rr.uniform(3, 10)
x_ = XE - 30                                                                      # 桥正下方的矮棚
while x_ > XW + 10:
    if rr.random() < 0.6:
        building(bm2, bm1, bw1, (x_, BY + rr.uniform(-3, 3), L1z + 6), (rr.uniform(12, 20), 10, 12), 0, "shed", 2)
    x_ -= 26
mk("01 桥下楼房", bm1, lc("L1", "精修"), COL["bld"]); mk("01 桥下楼房2", bm2, lc("L1", "精修"), COL["bld2"])
mk("01 桥下楼房_窗", bw1, lc("L1", "精修"), COL["win"])
