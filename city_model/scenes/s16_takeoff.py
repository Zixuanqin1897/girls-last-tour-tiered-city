# -*- coding: utf-8 -*-
# 16 起飞（截图 ×2；第2卷 p145–160）。空军基地主体在 s14（停机坪露天，机库和长廊跑道在夹层里，跑道末段穿过 L2/L3 夹层，
# 开口在 L2 东缘）。本脚本补两张截图里看得到的东西：
#   “夹层开门后”：从跑道出口（L2 东缘）向外看——近处下方挂在东缘外侧的设备平台：两座带支脚的圆顶、管网、格构桅杆、短烟囱、小设备房；
#     右侧是出口所在大楼的格构外立面（p154 那座写着 04 05 06 07 的超大建筑）；远处是 L0 工地的骨架和海平线。
#   “空军基地俯瞰”：城区上空俯看，下方是 L3 南缘斜穿画面：上面是 L3 的楼群，下面是 L2 的密集楼群。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
COL.setdefault("plane", (0.92, 0.91, 0.88, 1))
r16 = random.Random(1601)
c16 = lc("L2", "精修")
bF, bS, bD, bPp, bAir = (bmesh.new() for _ in range(5))      # 平台楼板 / 钢构 / 圆顶与设备 / 管道 / 飞机
ZE = Z["L2"] - 50                                              # 东缘平台标高（比 L2 低 50 m，挂在 L2 东面）
PX0, PX1, PY0, PY1 = 1392, 1545, 10, 290

# ------------------------------------------------------------------ 东缘设备平台
add_box(bF, ((PX0 + PX1) / 2, (PY0 + PY1) / 2, ZE - 3), (PX1 - PX0, PY1 - PY0, 6))
for x_ in range(PX0 + 10, PX1, 36):                                                   # 平台下的桁架 + 落到 L1 的柱
    add_beam(bS, (x_, PY0, ZE - 10), (x_, PY1, ZE - 10), 1.6, 8)
    for y_ in range(PY0 + 20, PY1, 60):
        zb = surface_below(x_, y_, ZE - 20)
        add_beam(bS, (x_, y_, zb), (x_, y_, ZE - 14), 3.2)
for k in range(9):                                                                     # 斜撑回 L2 东墙
    y_ = PY0 + 10 + k * 32
    add_beam(bS, (PX0, y_, ZE + 40), (PX0 + 40, y_, ZE - 6), 1.2)
add_box(bF, (PX1 - 40, PY0 - 70, ZE - 30), (80, 110, 5))                                # 更低的一层平台（东南）
for (x_, y_) in ((PX1 - 70, PY0 - 110), (PX1 - 10, PY0 - 110), (PX1 - 70, PY0 - 30), (PX1 - 10, PY0 - 30)):
    add_beam(bS, (x_, y_, surface_below(x_, y_, ZE - 40)), (x_, y_, ZE - 32), 3)
DOMES = [(1452, 150, 14), (1500, 70, 11), (1505, 225, 9)]
for (x_, y_, r_) in DOMES:                                                            # 圆顶：支脚 + 裙边 + 半球
    zc = ZE + 7
    for k in range(8):
        a_ = k * 0.785
        add_beam(bS, (x_ + math.cos(a_) * r_ * .85, y_ + math.sin(a_) * r_ * .85, ZE), (x_ + math.cos(a_) * r_ * .75, y_ + math.sin(a_) * r_ * .75, zc), 0.8)
    add_cyl(bD, (x_, y_, zc - 0.6), (x_, y_, zc + 0.6), r_ * 1.15, seg=32)
    add_sphere(bD, (x_, y_, zc + 0.6), r_, squash=0.75)
    add_ring(bS, (x_, y_), r_ * 1.15, r_ * 1.3, zc - 0.3, zc + 0.3, seg=32)
# 管网：从 L2 东墙出来，沿平台走向圆顶，再拐向南北；两根管落到下层平台
def pipe_run(pts, r_):
    for a_, b_ in zip(pts, pts[1:]):
        add_cyl(bPp, a_, b_, r_, seg=12)
    for p_ in pts[1:-1]:
        add_sphere(bPp, p_, r_ * 1.05)
for k in range(6):
    y0_ = 60 + k * 30; zz = ZE + 2.5 + (k % 3) * 1.6; r_ = r16.uniform(0.8, 1.8)
    xd, yd, _ = DOMES[k % 3]
    pipe_run([(PX0, y0_, zz), (PX0 + 30 + k * 4, y0_, zz), (PX0 + 30 + k * 4, yd + (k - 3) * 3, zz), (xd - DOMES[k % 3][2] - 2, yd + (k - 3) * 3, zz)], r_)
pipe_run([(PX0 + 5, PY0 + 5, ZE + 3), (PX1 - 5, PY0 + 5, ZE + 3), (PX1 - 5, PY0 - 40, ZE - 26)], 2.2)
pipe_run([(PX0 + 5, PY1 - 8, ZE + 3), (PX1 - 8, PY1 - 8, ZE + 3), (PX1 - 8, PY0 + 40, ZE + 3)], 1.6)
for k in range(10):                                                                    # 管托
    x_ = PX0 + 12 + k * 14
    add_box(bS, (x_, PY0 + 5, ZE + 1.2), (0.6, 5, 2.4))
for (x_, y_, h_) in ((1418, 40, 46), (1530, 120, 34), (1470, 265, 40), (1540, 20, 28)):  # 格构桅杆
    lattice_col(bS, (x_, y_, ZE), h_, a=1.8, step=2.4, w=0.25, wd=0.1)
add_cyl(bD, (1480, 110, ZE), (1480, 110, ZE + 22), 4.5, seg=20)                        # 短烟囱（截图下方）
add_ring(bS, (1480, 110), 4.5, 5.2, ZE + 21, ZE + 22, seg=20)
for k in range(7):                                                                     # 小设备房
    x_, y_ = r16.uniform(PX0 + 15, PX1 - 15), r16.uniform(PY0 + 10, PY1 - 10)
    if any(math.hypot(x_ - d[0], y_ - d[1]) < d[2] + 8 for d in DOMES):
        continue
    w_, d_, h_ = r16.uniform(6, 14), r16.uniform(6, 12), r16.uniform(4, 9)
    add_box(bD, (x_, y_, ZE + h_ / 2), (w_, d_, h_))
# 错落的小平台（截图里近处一层层的台子）+ T 形格构桅杆 + 架空线
for (x_, y_, w_, d_, dz) in ((1430, 250, 50, 40, 14), (1525, 250, 40, 60, -18), (1530, -10, 30, 50, 10), (1440, -40, 60, 40, -22), (1560, 160, 30, 70, -40)):
    add_box(bF, (x_, y_, ZE + dz - 2), (w_, d_, 4))
    for (sx_, sy_) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        px, py = x_ + sx_ * (w_ / 2 - 3), y_ + sy_ * (d_ / 2 - 3)
        add_beam(bS, (px, py, surface_below(px, py, ZE + dz - 6)), (px, py, ZE + dz - 4), 1.6)
    for k in range(r16.randint(2, 4)):
        add_box(bD, (x_ + r16.uniform(-w_ / 3, w_ / 3), y_ + r16.uniform(-d_ / 3, d_ / 3), ZE + dz + 2.5), (r16.uniform(4, 10), r16.uniform(4, 9), r16.uniform(3, 7)))
MASTS = [(1425, 205, 52), (1510, 30, 44), (1545, 200, 38), (1470, -20, 48), (1560, 110, 30)]
for (x_, y_, h_) in MASTS:
    z0_ = surface_below(x_, y_, ZE + 30)
    lattice_col(bS, (x_, y_, z0_), ZE + h_ - z0_, a=1.6, step=2.4, w=0.22, wd=0.09)
    add_beam(bS, (x_, y_ - 7, ZE + h_ - 2), (x_, y_ + 7, ZE + h_ - 2), 0.5)
for (a_, b_) in zip(MASTS, MASTS[1:]):
    A_, B_ = Vector((a_[0], a_[1] + 6, ZE + a_[2] - 2.5)), Vector((b_[0], b_[1] + 6, ZE + b_[2] - 2.5))
    pts = [A_ + (B_ - A_) * f - Vector((0, 0, 6 * 4 * f * (1 - f))) for f in (0, .25, .5, .75, 1)]
    for q0, q1 in zip(pts, pts[1:]):
        add_beam(bS, q0, q1, 0.12)
for k in range(3):                                                                     # 粗管束（截图右下）
    pipe_run([(PX0 + 2, 30 + k * 4.5, ZE + 2.4), (PX0 + 60, 30 + k * 4.5, ZE + 2.4), (PX0 + 75, 10 + k * 4.5, ZE - 12)], 2.0)
# ------------------------------------------------------------------ 出口大楼的格构外立面（右侧；p154）
FY0, FY1 = -150, 40
for y_ in range(FY0, FY1 + 1, 19):
    for x_ in (1394, 1406):
        add_beam(bS, (x_, y_, ZE - 20), (x_, y_, Z["L2"] + 150), 1.8)
for zz in range(int(ZE), int(Z["L2"] + 150), 16):
    for x_ in (1394, 1406):
        add_beam(bS, (x_, FY0, zz), (x_, FY1, zz), 1.4, 1.6)
    add_box(bF, (1400, (FY0 + FY1) / 2, zz), (14, FY1 - FY0, 0.8))
    for k in range(10):
        if r16.random() < 0.5:
            y_ = FY0 + k * 19
            add_beam(bS, (1406, y_, zz), (1406, y_ + 19, zz + 16), 0.6)
# 东南角的多层格构大楼（“夹层开门后”截图右侧）：钢框架 + 局部楼板 + 局部外墙板
GX0, GY0, GW, GD = 1440, -95, 60, 70
for i in range(4):
    for j in range(4):
        x_, y_ = GX0 + i * GW / 3, GY0 + j * GD / 3
        add_beam(bS, (x_, y_, surface_below(x_, y_, ZE)), (x_, y_, Z["L2"] + 110 - (i * 13 if j == 3 else 0)), 2.2)
zz = ZE - 20
while zz < Z["L2"] + 110:
    for i in range(4):
        add_beam(bS, (GX0 + i * GW / 3, GY0, zz), (GX0 + i * GW / 3, GY0 + GD, zz), 1.6, 2.0)
    for j in range(4):
        add_beam(bS, (GX0, GY0 + j * GD / 3, zz), (GX0 + GW, GY0 + j * GD / 3, zz), 1.6, 2.0)
    if r16.random() < 0.6:
        add_box(bF, (GX0 + GW / 2, GY0 + GD / 2, zz + 0.6), (GW * r16.uniform(.5, 1), GD * r16.uniform(.5, 1), 1.0))
    if r16.random() < 0.45:                                                            # 局部外墙板（带窗格）
        add_box(bD, (GX0 - 0.5, GY0 + GD / 2, zz + 6), (0.6, GD * r16.uniform(.4, .9), 10))
    zz += r16.uniform(12, 18)
for k, n in enumerate(("04", "05", "06", "07")):                                       # 外立面上的巨大编号牌（只做牌）
    add_box(bD, (1407.5, FY0 + 25 + k * 40, Z["L2"] + 120), (0.6, 22, 18))

# ------------------------------------------------------------------ 飞机（石井的试验机，p155–160）
# 原作里飞机从跑道出口飞出后，两人在基地里看着它飞远、坠毁。
# 这里不做坠毁，飞机放在跑道出口外东北方约 350 m 的空中：刚出跑道、爬升并向左转弯。从出口往外看得到（检查机位“16 起飞（飞走的飞机）”），
# 但不进“夹层开门后”截图的画面（截图里天空是空的）。
from mathutils import Matrix
AP = Vector((1640.0, 330.0, 430.0)); hd = math.radians(40)
def Pl(u, v, w, k=1.4):                                                                # 机体局部：u 机头方向、v 左翼、w 上（整体放大 1.4）
    return (u * k, v * k, w * k)
add_cyl(bAir, Pl(-11, 0, 0), Pl(9, 0, 0.3), 2.2 * 1.4, seg=16, r2=1.5 * 1.4)
add_sphere(bAir, Pl(9.5, 0, 0.3), 1.5 * 1.4)
add_cyl(bAir, Pl(-11, 0, 0), Pl(-16, 0, 0.8), 1.5 * 1.4, seg=12, r2=0.4 * 1.4)
add_box(bAir, Pl(1, 0, 0.9), (5.6 * 1.4, 36 * 1.4, 0.5 * 1.4))                          # 主翼
add_box(bAir, Pl(-14.5, 0, 1.0), (3.1 * 1.4, 11 * 1.4, 0.35 * 1.4))                     # 平尾
add_box(bAir, Pl(-14.8, 0, 2.6), (3.4 * 1.4, 0.35 * 1.4, 4.5 * 1.4))                    # 垂尾
# 原作是单发、机头一副螺旋桨（第2卷 p143、p149–150）：机头有整流罩和两叶螺旋桨，翼上没有发动机舱。
# 螺旋桨单独成物体“16 飞机螺旋桨”（原点在桨毂、局部 X 轴 = 机身轴线），方便做螺旋桨旋转的动画
add_cyl(bAir, Pl(10.4, 0, 0.3), Pl(12.0, 0, 0.3), 0.95 * 1.4, seg=14, r2=0.18 * 1.4)        # 桨毂整流罩
for s_ in (-1, 1):
    add_beam(bAir, Pl(-1, s_ * 2, -1.2), Pl(-1, s_ * 2, -3.0), 0.2 * 1.4)              # 起落架（还没收）
Ma = Matrix.Translation(AP) @ Matrix.Rotation(hd, 4, "Z") @ Matrix.Rotation(math.radians(-7), 4, "Y") @ Matrix.Rotation(math.radians(-14), 4, "X")   # 机头上仰 7°，向左压坡度 14°
bmesh.ops.transform(bAir, matrix=Ma, verts=bAir.verts)
bProp = bmesh.new(); HUB = Vector(Pl(11.0, 0, 0.3))
for s_ in (-1, 1):                                                                      # 两片桨叶（局部坐标：X 向前，叶片沿 Y，略带扭转的薄板）
    add_box(bProp, (0, s_ * 3.0 * 1.4, 0), (0.12 * 1.4, 4.6 * 1.4, 0.55 * 1.4), rz=0.0)
    add_box(bProp, (0.05, s_ * 5.0 * 1.4, 0), (0.1 * 1.4, 0.8 * 1.4, 0.4 * 1.4))
add_cyl(bProp, (-0.3, 0, 0), (0.4, 0, 0), 0.4 * 1.4, seg=10)                           # 桨毂

mk("16 东缘平台", bF, c16, COL["plate"]); mk("16 钢构", bS, c16, COL["steel"]); mk("16 圆顶与设备", bD, c16, COL["tank"])
mk("16 管网", bPp, c16, COL["pipe"]); mk("16 飞机", bAir, c16, COL["plane"])
_prop = mk("16 飞机螺旋桨", bProp, c16, COL["steel"])
_prop.matrix_world = Ma @ Matrix.Translation(HUB)                                        # 放到机头（和机身一起上仰、压坡度）
