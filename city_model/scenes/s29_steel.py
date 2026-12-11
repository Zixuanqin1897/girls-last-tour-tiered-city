# -*- coding: utf-8 -*-
# 29 破坏：制铁厂（精度要求低；第4卷 p085–103）。没有截图。
#   p087：格构塔架之间架着管廊天桥；p089：高炉、成排的烟囱、斜着伸上去的输送带；p091：俯瞰是密密麻麻的厂房和管道；
#   p092–096：一辆巨大的导弹发射车（LAUNCH 按钮），导弹飞出去把远处一片城区炸掉了（p098–099）。
# 替换占位“29 制铁厂”。之后从东边的联络塔 07（细塔，内部螺旋坡道）上 L4（第30话）。
PLACEHOLDER_OFF.add("29 制铁厂")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("rust", (0.48, 0.38, 0.32, 1))
COL.setdefault("tank", (0.42, 0.43, 0.38, 1))
r29 = random.Random(2901)
c29 = lc("L3", "精修")
bH, bF, bS, bP, bV = (bmesh.new() for _ in range(5))            # 厂房 / 高炉与烟囱 / 钢构 / 管道 / 导弹车
x, y, z = P(29)
CORE = [(x - 150, y - 75), (x + 150, y - 75), (x + 150, y + 75), (x - 150, y + 75)]
clear_scatter("L3", CORE)
# 长条厂房（双坡顶）
for (hx, hy, w_, d_, h_) in ((x - 70, y - 40, 120, 34, 26), (x + 60, y - 45, 90, 30, 22), (x + 85, y + 40, 70, 40, 30)):
    add_gable(bH, (hx, hy, z), w_, d_, h_)
    for k in range(int(w_ // 9)):
        add_box(bH, (hx - w_ / 2 + 4.5 + k * 9, hy - d_ / 2 - 0.6, z + h_ * 0.35), (1.2, 1.2, h_ * 0.7))
# 高炉 ×2：炉身 + 锥顶 + 上升管 + 热风炉
for (bx, by) in ((x - 30, y + 35), (x + 20, y + 30)):
    add_cyl(bF, (bx, by, z), (bx, by, z + 40), 11, seg=20, r2=8)
    add_cyl(bF, (bx, by, z + 40), (bx, by, z + 52), 8, seg=20, r2=4)
    for k in range(4):
        a = k * 1.5708 + 0.4
        add_cyl(bP, (bx + 4 * math.cos(a), by + 4 * math.sin(a), z + 50), (bx + 4 * math.cos(a), by + 4 * math.sin(a), z + 70), 1.0, seg=8)
    add_cyl(bP, (bx - 3, by, z + 70), (bx + 3, by, z + 70), 1.0, seg=8)
    add_ring(bS, (bx, by), 11.5, 13, z + 16, z + 17, seg=24)                                  # 环形平台
    for k in range(3):
        add_cyl(bF, (bx - 30, by - 14 + k * 14, z), (bx - 30, by - 14 + k * 14, z + 38), 5, seg=16)   # 热风炉
        add_sphere(bF, (bx - 30, by - 14 + k * 14, z + 38), 5)
# 烟囱（一排，高低不一）
for k in range(6):
    cx_, cy_ = x - 120 + k * 16 + r29.uniform(-3, 3), y + 62
    add_cyl(bF, (cx_, cy_, z), (cx_, cy_, z + r29.uniform(60, 95)), r29.uniform(2.6, 4.0), seg=14, r2=2.0)
# 斜输送带：从原料场斜着伸到高炉顶
for (a_, b_) in (((x - 140, y - 70, z + 2), (x - 30, y + 35, z + 52)), ((x + 140, y - 60, z + 2), (x + 20, y + 30, z + 52))):
    add_beam(bS, a_, b_, 3.5, 3.0)
    A_, B_ = Vector(a_), Vector(b_)
    for k in range(1, 6):
        q = A_.lerp(B_, k / 6)
        add_beam(bS, (q.x, q.y, z), (q.x, q.y, q.z - 1.5), 0.8)
    add_box(bH, (a_[0], a_[1], z + 4), (14, 14, 8))                                          # 原料堆
# 格构塔架 + 管廊天桥（p087）
TW = [(x - 140, y + 10), (x - 90, y - 75), (x + 10, y - 80), (x + 120, y - 5), (x + 140, y + 70)]
for (tx, ty) in TW:
    lattice_col(bS, (tx, ty, z), 46, a=4.0, step=4.0, w=0.4, wd=0.18)
for i in range(len(TW) - 1):
    (ax, ay), (bx, by) = TW[i], TW[i + 1]
    lattice_girder(bS, (ax, ay, z + 40), (bx, by, z + 40), h=3.0, wd=3.0, w=0.3, wb=0.15)
    for j, rr_ in enumerate((1.4, 0.9, 0.9)):
        add_cyl(bP, (ax, ay + j * 1.2 - 1.2, z + 43.5 + rr_), (bx, by + j * 1.2 - 1.2, z + 43.5 + rr_), rr_, seg=10)
for k in range(14):                                                                         # 低处的管道
    a_ = Vector((r29.uniform(x - 150, x + 150), r29.uniform(y - 75, y + 75), z + r29.uniform(3, 14)))
    b_ = a_ + Vector((r29.choice((-1, 1)) * r29.uniform(20, 60), 0, 0)) if r29.random() < 0.5 else a_ + Vector((0, r29.choice((-1, 1)) * r29.uniform(20, 50), 0))
    rp_ = r29.uniform(0.6, 1.6); add_cyl(bP, a_, b_, rp_, seg=10)
    L_ = (b_ - a_).length; n_ = max(2, int(L_ // 12) + 1)                                   # 管架（门形支架，每 12 m 一副），管子不悬空
    for j in range(n_):
        q_ = a_.lerp(b_, (0.04 + 0.92 * j / (n_ - 1))); side = Vector((-(b_ - a_).y, (b_ - a_).x, 0)).normalized() * (rp_ + 0.4)
        for s_ in (-1, 1):
            add_beam(bS, (q_.x + side.x * s_, q_.y + side.y * s_, z - 0.2), (q_.x + side.x * s_, q_.y + side.y * s_, q_.z - rp_ + 0.1), 0.3)
        add_beam(bS, q_ - side - Vector((0, 0, rp_ + 0.15)), q_ + side - Vector((0, 0, rp_ + 0.15)), 0.4, 0.3)
# 导弹发射车（p092–096）：厂区南边空地上
VX, VY = x + 60, y - 88
if on_plate(VX, VY, "L3"):
    add_box(bV, (VX, VY, z + 2.4), (26, 6, 3.4))
    for k in range(6):
        for s_ in (-1, 1):
            add_cyl(bV, (VX - 10 + k * 4, VY + s_ * 3.2, z + 1.4), (VX - 10 + k * 4, VY + s_ * 3.6, z + 1.4), 1.4, seg=12)
    add_box(bV, (VX + 11, VY, z + 5.2), (5, 5.6, 3.2))                                        # 驾驶室
    add_beam(bV, (VX - 9, VY, z + 4.6), (VX + 6, VY, z + 14), 2.6, 2.6)                       # 立起来的发射架（导弹已经打出去了）
    add_beam(bS, (VX - 5, VY, z + 4.2), (VX - 1, VY, z + 9.5), 0.6)
mk("29 厂房", bH, c29, COL["concrete"]); mk("29 高炉与烟囱", bF, c29, COL["rust"]); mk("29 格构塔与天桥", bS, c29, COL["steel"])
mk("29 管道", bP, c29, COL["pipe"]); mk("29 导弹发射车", bV, c29, COL["tank"])
