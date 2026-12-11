# -*- coding: utf-8 -*-
# 05 洗衣：下沉排水池 + 第二层南墙（截图 05；第1卷 p084–099）
# 截图：沿南墙向西看。墙下部是厚重的混凝土墙基，墙上一排大圆排水口在出水；墙基近端有外挂的格构楼梯塔；
# 墙基上方退台叠着一层层楼体，直顶到第二层楼板底。水面上有一道平行于墙、带栏杆的长堤，对岸一排变幅吊臂。
# p085：墙脚是平整的池底（网格分缝），墙边立着格构塔，近处是池沿栏杆。p096：池沿有格构塔和吊臂。
# 替换灰模占位“05 下沉排水池”“05 南墙（第二层支撑墙）”“05 水面”。
for _k in ("05 下沉排水池", "05 南墙（第二层支撑墙）", "05 水面"):
    PLACEHOLDER_OFF.add(_k)
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("wallc", (0.58, 0.58, 0.55, 1))      # 墙基混凝土（比楼板深一点）
rr = random.Random(505)
L1z = Z["L1"]
bx0, bx1, by0, by1 = poly_bounds(basin)          # -560..-240, -860..-705
FZ = L1z - 9                                     # 池底
WZ = L1z - 4.5                                   # 水面（雪融水灌进来，水深 4.5 m）
WY = by1                                         # 墙基南面
LB = plate_bottom("L2")
WX0, WX1 = bx0 - 60, bx1 + 60
PZ = L1z + 42                                    # 墙基顶
b, bw, bd, bwat, bs = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ 池底、池壁、水面
add_box(b, ((bx0 + bx1) / 2, (by0 + by1) / 2, FZ - 3), (bx1 - bx0, by1 - by0, 6))
for k in range(1, int((bx1 - bx0) // 20)):                                        # 池底分缝（凸起的伸缩缝条）
    add_box(b, (bx0 + k * 20, (by0 + by1) / 2, FZ + 0.1), (0.4, by1 - by0, 0.3))
add_box(bwat, ((bx0 + bx1) / 2, (by0 + by1) / 2, WZ - 0.5), (bx1 - bx0 - 0.4, by1 - by0 - 0.4, 1.0))
for k in range(12):                                                               # 东端下池台阶（第5话“台阶下去”）
    add_box(b, (bx1 - 3 - k * 2.0, by0 + 25, L1z - 0.4 - k * 0.75), (2.0, 14, 0.8))
for side_y in (by0,):                                                             # 南岸、东岸池沿栏杆
    for x_ in range(int(bx0), int(bx1) + 1, 3):
        add_beam(bs, (x_, side_y - 1, L1z), (x_, side_y - 1, L1z + 1.1), 0.08)
    add_beam(bs, (bx0, side_y - 1, L1z + 1.1), (bx1, side_y - 1, L1z + 1.1), 0.1)
    add_beam(bs, (bx0, side_y - 1, L1z + 0.6), (bx1, side_y - 1, L1z + 0.6), 0.06)
for y_ in range(int(by0), int(by1) - 10, 3):
    if abs(y_ - (by0 + 25)) > 8:
        add_beam(bs, (bx1 + 1, y_, L1z), (bx1 + 1, y_, L1z + 1.1), 0.08)
add_beam(bs, (bx1 + 1, by0, L1z + 1.1), (bx1 + 1, by0 + 17, L1z + 1.1), 0.1); add_beam(bs, (bx1 + 1, by0 + 33, L1z + 1.1), (bx1 + 1, by1 - 10, L1z + 1.1), 0.1)   # 台阶口的扶手断开

# ------------------------------------------------------------------ 水中长堤（平行于墙，带栏杆）
DY = by1 - 42
add_box(b, ((bx0 + bx1) / 2 - 10, DY, (FZ + WZ + 1.2) / 2), (bx1 - bx0 - 40, 3.0, WZ + 1.2 - FZ))
for x_ in range(int(bx0) + 12, int(bx1) - 30, 3):
    for s_ in (-1.3, 1.3):
        add_beam(bs, (x_, DY + s_, WZ + 1.2), (x_, DY + s_, WZ + 2.3), 0.07)
for s_ in (-1.3, 1.3):
    add_beam(bs, (bx0 + 12, DY + s_, WZ + 2.3), (bx1 - 30, DY + s_, WZ + 2.3), 0.09)
for x_ in (bx0 + 70, bx0 + 160, bx0 + 230):                                       # 堤上的小设备箱、灯杆
    add_box(b, (x_, DY, WZ + 2.0), (2.0, 1.6, 1.6)); add_beam(bs, (x_ + 3, DY + 1.2, WZ + 1.2), (x_ + 3, DY + 1.2, WZ + 7), 0.15)

# ------------------------------------------------------------------ 对岸一排变幅吊臂（浮台 + 机房 + 格构斜臂 + 拉索）
def lattice_arm(bm_, p0, p1, w=1.4):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; n = max(2, int(d.length / 2.5))
    side = Vector((-d.y, d.x, 0)).normalized() * w / 2; up = d.cross(side).normalized() * w / 2
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            add_beam(bm_, p0 + side * s1 + up * s2, p1 + side * s1 * 0.4 + up * s2 * 0.4, 0.14)
    for k in range(n):
        a_, b_ = p0 + d * (k / n), p0 + d * ((k + 1) / n)
        add_beam(bm_, a_ + side + up, b_ - side + up, 0.07); add_beam(bm_, a_ - side - up, b_ + side - up, 0.07)
for k in range(5):
    cx = bx0 + 30 + k * 62 + rr.uniform(-6, 6); cy = by1 - 90                      # 吊臂一排，平行于墙
    add_box(b, (cx, cy, WZ + 0.6), (12, 9, 2.4))                                  # 浮台
    add_box(b, (cx - 1, cy, WZ + 4.4), (6, 5, 5.2))                               # 机房
    a = math.radians(rr.uniform(30, 48)); yaw = math.radians(rr.uniform(55, 80)); L_ = rr.uniform(26, 34)
    p0 = (cx + 1, cy, WZ + 7); p1 = (cx + 1 + L_ * math.cos(a) * math.cos(yaw), cy + L_ * math.cos(a) * math.sin(yaw), WZ + 7 + L_ * math.sin(a))
    lattice_arm(bs, p0, p1)
    add_beam(bs, (cx - 3, cy, WZ + 7), (cx - 3, cy, WZ + 12), 0.5)                # A 字架
    add_beam(bs, (cx - 3, cy, WZ + 12), p1, 0.06); add_beam(bs, p1, (p1[0], p1[1], WZ + 2 + rr.uniform(0, 8)), 0.05)

# ------------------------------------------------------------------ 南墙：墙基（L1→L1+42）+ 退台楼体（→ L2 底）
add_box(bw, ((WX0 + WX1) / 2, WY + 12, (FZ + PZ) / 2), (WX1 - WX0, 24, PZ - FZ))
for x_ in range(int(WX0) + 10, int(WX1), 24):                                     # 扶壁
    add_box(bw, (x_, WY - 1.2, (FZ + PZ - 4) / 2), (4, 2.4, PZ - 4 - FZ))
for zz in (L1z + 14, L1z + 28, PZ - 1):                                           # 横向线脚
    add_box(bw, ((WX0 + WX1) / 2, WY - 0.6, zz), (WX1 - WX0, 1.2, 1.0))
for x_ in range(int(WX0) + 22, int(WX1) - 10, 24):                                # 墙基上的小窗、检修门
    for zz in (L1z + 20, L1z + 34):
        if rr.random() < 0.55:
            add_box(bd, (x_, WY - 0.1, zz), (2.4, 0.4, 2.0))
# 退台楼体：三段，向北逐级后退，直顶到 L2 底
for (y0_, z0_, z1_, step_) in ((WY + 6, PZ, PZ + 34, 0), (WY + 14, PZ + 34, PZ + 70, 1), (WY + 22, PZ + 70, LB, 2)):
    x_ = WX0 + 4
    while x_ < WX1 - 10:
        w_ = rr.uniform(26, 60); h_ = z1_ - z0_ - (rr.uniform(0, 8) if step_ < 2 else 0)
        w_ = min(w_, WX1 - 4 - x_)
        building(bw, bs, bd, (x_ + w_ / 2, y0_ + 12, z0_ + h_ / 2), (w_, 24, h_), 0, "slab" if rr.random() < .5 else "apt", 2)
        x_ += w_ + rr.uniform(0, 3)

# 排水口：5 个，口径 8 m，伸出墙面 6 m，带法兰。不建下落的水柱和落点水花（流水在渲染阶段用动画材质做）
PIPES = [bx0 + 10 + k * 60 for k in range(5)]
OZ = L1z + 14
for i, x_ in enumerate(PIPES):
    add_cyl(bw, (x_, WY + 2, OZ), (x_, WY - 6, OZ), 4.0, seg=24)
    add_cyl(bw, (x_, WY - 5.4, OZ), (x_, WY - 6.4, OZ), 4.9, seg=24)             # 法兰
    add_cyl(bd, (x_, WY - 6.45, OZ), (x_, WY - 6.5, OZ), 3.3, seg=20)             # 管口（暗）
    add_box(bw, (x_, WY - 3.5, OZ + 5.6), (11, 7, 1.0))                            # 管口上方的挑檐
# 外挂格构楼梯塔（墙基东段，截图右侧）：从水面到墙基顶，之字形梯段
SX, SYc = bx1 - 50, WY - 4
for (x_, y_) in [(SX - 4, SYc - 2.5), (SX + 4, SYc - 2.5), (SX - 4, SYc + 2.5), (SX + 4, SYc + 2.5)]:
    add_beam(bs, (x_, y_, FZ), (x_, y_, PZ + 3), 0.4)
zz, k = FZ + 2, 0
while zz < PZ:
    add_beam(bs, (SX - 4, SYc - 2.5, zz), (SX + 4, SYc - 2.5, zz + 3.5), 0.12); add_beam(bs, (SX + 4, SYc - 2.5, zz), (SX - 4, SYc - 2.5, zz + 3.5), 0.12)
    add_beam(bs, (SX - 4, SYc - 2.5, zz), (SX + 4, SYc - 2.5, zz), 0.15)
    sgn = 1 if k % 2 == 0 else -1                                                  # 梯段 + 平台
    add_beam(bs, (SX - 3.5 * sgn, SYc - 1, zz), (SX + 3.5 * sgn, SYc - 1, zz + 3.5), 1.2, 0.25)
    add_box(bs, (SX + 3.8 * sgn, SYc - 1, zz + 3.5), (1.6, 2.4, 0.25))
    zz += 3.5; k += 1
mk("05 池底与长堤", b, lc("L1", "精修"), COL["concrete"]); mk("05 水面", bwat, lc("L1", "精修"), COL["water"])
mk("05 南墙与退台楼体", bw, lc("L1", "精修"), COL["wallc"]); mk("05 南墙_窗与管口", bd, lc("L1", "精修"), COL["win"])
mk("05 钢构（吊臂/栏杆/楼梯塔）", bs, lc("L1", "精修"), COL["steel"])
