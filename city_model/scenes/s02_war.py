# -*- coding: utf-8 -*-
# 02 战争：战场空地上坠毁的大型轰炸机 + 坦克残骸（截图 02 俯视；第1卷 p024–042，p032–033 跨页）
# 原作 p032–033：机身直径约为人高的 6 倍（≈9 m），机身蒙皮大片剥落、露出框架；发动机舱前是两组 4 叶对转螺旋桨；
# 周围有长炮管的坦克、油桶、木箱、钢板碎片；远处还有一架较小的飞机残骸。
# 替换灰模占位“02 战争”（占位里对全局 R 的调用照常执行，只是不输出物体）。
PLACEHOLDER_OFF.add("02 战争")
COL.setdefault("wreck", (0.52, 0.53, 0.52, 1))      # 机体蒙皮
COL.setdefault("tankc", (0.42, 0.42, 0.38, 1))      # 坦克
COL.setdefault("debris", (0.58, 0.55, 0.50, 1))     # 杂物
rr = random.Random(202)
x0, y0, gz = P(2)
reserve("02战场(坠机+坦克)", "L1", [[120, -1260], [400, -1260], [400, -1030], [120, -1030]], 30)

def XF(cx, cy, cz, yaw, roll=0.0, pitch=0.0):
    return Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "Y") @ Matrix.Rotation(roll, 4, "X")

def hexa(bm, M, pts):
    """8 local corners (bottom ring then top ring) → closed hexahedron"""
    vs = [bm.verts.new(M @ Vector(p)) for p in pts]
    for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([vs[i] for i in q])

def lbox(bm, M, c, s):
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    hexa(bm, M, [(c[0] + dx, c[1] + dy, c[2] + dz) for dz in (-hz, hz) for dx, dy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))])

def lcyl(bm, M, p0, p1, r, seg=14, r2=None):
    add_cyl(bm, M @ Vector(p0), M @ Vector(p1), r, seg=seg, r2=r2)

def lbeam(bm, M, p0, p1, w, h=None):
    add_beam(bm, M @ Vector(p0), M @ Vector(p1), w, h)

def wing(bm, M, xr, yr, span, c0, c1, t0, t1, sweep, side, z):
    """tapered wing panel from root (chord c0 at x=xr) out to span; local x = forward is -x (nose at x=0)"""
    ys, ye = yr * side, (yr + span) * side
    xe = xr + sweep
    pts = [(xr, ys, z - t0 / 2), (xr + c0, ys, z - t0 / 2), (xe + c1, ye, z - t1 / 2), (xe, ye, z - t1 / 2),
           (xr, ys, z + t0 / 2), (xr + c0, ys, z + t0 / 2), (xe + c1, ye, z + t1 / 2), (xe, ye, z + t1 / 2)]
    if side < 0:
        pts = [pts[i] for i in (3, 2, 1, 0, 7, 6, 5, 4)]
    hexa(bm, M, pts)

def contra_prop(bm, M, hub, r, bent=0.0, rng=None):
    """两组 4 叶对转螺旋桨，hub=(x,y,z) 局部坐标，桨盘法向 = -x"""
    for k, dx in enumerate((-0.6, -1.8)):
        a0 = (math.pi / 4) * k + (rng.uniform(0, 0.4) if rng else 0)
        for i in range(4):
            a = a0 + i * math.pi / 2
            droop = bent * (rng.uniform(0.3, 1.0) if rng else 1.0)
            tip = (hub[0] + dx + droop * 1.5, hub[1] + math.cos(a) * r, hub[2] + math.sin(a) * r - droop * abs(math.sin(a)) * 1.5)
            lbeam(bm, M, (hub[0] + dx, hub[1], hub[2]), tip, 0.75, 0.22)
    lcyl(bm, M, (hub[0] + 0.2, hub[1], hub[2]), (hub[0] - 3.2, hub[1], hub[2]), 1.1, seg=12, r2=0.2)   # 整流罩

def nacelle(bm, M, x, y, z, ln=11.0, r=1.9):
    lcyl(bm, M, (x, y, z), (x + ln, y, z), r, seg=14, r2=r * 0.7)
    lcyl(bm, M, (x + ln, y, z), (x + ln + 3, y, z), r * 0.7, seg=10, r2=0.4)

def bomber(bm, bd, M, s=1.0, rng=None, broken=0):
    """大型四发对转桨轰炸机（坠毁）。局部：机头 x=0，向 +x 为机尾，y 向左翼为 -；机腹贴地 z=0"""
    R_ = 4.5 * s; L_ = 74 * s; zc = R_ * 0.9
    lcyl(bm, M, (10 * s, 0, zc), (44 * s, 0, zc), R_, seg=20)                                  # 前段机身
    lcyl(bm, M, (0, 0, zc - 0.6 * s), (10 * s, 0, zc), R_ * 0.45, seg=18, r2=R_)               # 机头
    lcyl(bm, M, (46 * s, 0.4 * s, zc + 0.3 * s), (L_ - 8 * s, 0.6 * s, zc + 1.2 * s), R_ * 0.95, seg=20, r2=R_ * 0.55)   # 后段（断开、微偏）
    lcyl(bm, M, (L_ - 8 * s, 0.6 * s, zc + 1.2 * s), (L_, 0.6 * s, zc + 2.2 * s), R_ * 0.55, seg=14, r2=R_ * 0.15)
    lcyl(bd, M, (0.5 * s, 0, zc - 0.4 * s), (6 * s, 0, zc + 0.6 * s), R_ * 0.5, seg=18, r2=R_ * 0.92)   # 机头玻璃罩（暗）
    for k in range(7):                                                                          # 断口处露出的机身框
        xx = 43 * s + k * 0.7 * s
        for i in range(10):
            a, b_ = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10
            if k % 2 == 0 and i not in (6, 7):
                lbeam(bm, M, (xx, math.cos(a) * R_ * .98, zc + math.sin(a) * R_ * .98), (xx, math.cos(b_) * R_ * .98, zc + math.sin(b_) * R_ * .98), 0.25 * s)
    for _ in range(int(16 * s)):                                                                 # 蒙皮破口（暗）
        xx = rng.uniform(12, 66) * s; a = rng.uniform(0.2, math.pi - 0.2)
        r_ = R_ * (1.0 if xx < 44 * s else 0.95 - (xx - 46 * s) / L_ * 0.4)
        pc = (xx, math.cos(a) * r_, zc + math.sin(a) * r_ + 0.05)
        lbox(bd, M @ Matrix.Translation(pc) @ Matrix.Rotation(a - math.pi / 2, 4, "X"), (0, 0, 0), (rng.uniform(1.5, 4) * s, rng.uniform(1, 2.5) * s, 0.3))
    # 主翼（中单翼）：根弦 13，梢弦 5，后掠约 44°（截图里右翼几乎横向、左翼伸出画面上方）
    SW_, WR_ = 44 * s, 32 * s           # 后掠量、翼根前缘位置
    wz = zc + R_ * 0.25
    for side in (+1, -1):
        if side == broken:
            wing(bm, M, WR_, R_ * 0.8, 17 * s, 13 * s, 10.3 * s, 1.6 * s, 1.2 * s, SW_ * 17 / 46, side, wz)   # 断翼只剩内段
        else:
            wing(bm, M, WR_, R_ * 0.8, 46 * s, 13 * s, 5 * s, 1.6 * s, 0.6 * s, SW_, side, wz)
    for side in (+1, -1):
        for yy in (14, 30):
            if side == broken and yy == 30:
                continue
            sx_ = WR_ + (yy - R_ * 0.8 / s) / 46 * SW_ - 8 * s                              # 发动机舱向前伸出前缘 8 m
            nacelle(bm, M, sx_, side * yy * s, wz - 0.4 * s, 15 * s, 1.9 * s)
            contra_prop(bm, M, (sx_ - 0.2 * s, side * yy * s, wz - 0.4 * s), 4.6 * s, bent=rng.uniform(0, 1.2) if rng.random() < 0.5 else 0, rng=rng)
    # 尾翼
    hexa(bm, M, [(L_ - 14 * s, -0.4 * s, zc + R_ * 0.4), (L_ - 3 * s, -0.4 * s, zc + R_ * 0.4), (L_ - 1 * s, -0.3 * s, zc + 13 * s), (L_ - 7 * s, -0.3 * s, zc + 13 * s),
                 (L_ - 14 * s, 0.4 * s, zc + R_ * 0.4), (L_ - 3 * s, 0.4 * s, zc + R_ * 0.4), (L_ - 1 * s, 0.3 * s, zc + 13 * s), (L_ - 7 * s, 0.3 * s, zc + 13 * s)])
    for side in (+1, -1):
        wing(bm, M, L_ - 12 * s, R_ * 0.4, 12 * s, 8 * s, 3.5 * s, 0.8 * s, 0.3 * s, 4 * s, side, zc + 1.6 * s)
    return wz

bm, bd = bmesh.new(), bmesh.new()
# 主机：机头朝西南，机身 ≈ 东北—西南斜贯截图画面
YAW = math.radians(34)                # 局部 +x(机尾) 指向东北
Mb = XF(x0 - 26, y0 - 26, gz, YAW, roll=math.radians(4))
wz = bomber(bm, bd, Mb, 1.0, rr, broken=+1)
# 断落的左翼外段 + 发动机：翻到机头左前方（截图左上角那组桨）
Mw = XF(x0 - 26, y0 - 26, gz, YAW) @ XF(30, 17, 0.8, math.radians(30), roll=math.radians(8))
wing(bm, Mw, 0, 0, 28, 10, 5, 1.2, 0.6, 4, +1, 0.6)
nacelle(bm, Mw, -3, 11, 2.2, 12, 1.9); contra_prop(bm, Mw, (-3.2, 11, 2.2), 4.6, bent=1.6, rng=rr)

# 第二架：较小的飞机残骸（p032 左后方），机尾翘起
M2 = XF(x0 + 95, y0 + 55, gz, math.radians(160), pitch=math.radians(-6))
bomber(bm, bd, M2, 0.55, rr, broken=0)

# ------------------------------------------------------------------ 坦克
bt, btd = bmesh.new(), bmesh.new()
def tank(bm_, M, rng, turret=True, gun=6.5):
    lbox(bm_, M, (0, 0, 1.2), (7.0, 3.0, 1.4))                                    # 车体
    lbox(bm_, M, (3.9, 0, 1.0), (1.0, 3.0, 1.0))                                  # 车首斜甲（简化）
    for side in (-1, 1):
        lbox(bm_, M, (0, side * 1.75, 0.7), (7.6, 0.8, 1.4))                       # 履带
        lbox(bm_, M, (0, side * 1.75, 1.45), (7.2, 1.0, 0.12))                     # 挡泥板
    if turret:
        lcyl(bm_, M, (0.3, 0, 1.9), (0.3, 0, 2.9), 1.5, seg=14, r2=1.3)
        lbox(bm_, M, (0.9, 0, 2.4), (1.6, 1.8, 0.9))
        a = rng.uniform(-0.5, 0.5)
        lcyl(bm_, M, (1.6, 0, 2.4), (1.6 + gun * math.cos(a), gun * math.sin(a), 2.4 + rng.uniform(-0.3, 0.6)), 0.18, seg=8)
        lcyl(bm_, M, (1.6 + gun * math.cos(a), gun * math.sin(a), 2.45), (1.6 + (gun + 0.7) * math.cos(a), (gun + 0.7) * math.sin(a), 2.45), 0.3, seg=8)
    lbox(bm_, M, (-3.3, 0, 1.95), (0.5, 2.6, 0.3))                                # 后部
    for k in range(rng.randint(0, 2)):
        lcyl(bm_, M, (-3.6, -1 + k * 1.2, 1.4), (-3.6, -1 + k * 1.2 + 0.01, 2.2), 0.35, seg=8)   # 外挂油桶

TANKS = [((-40, 4, 0.3), 0.0, 0, True), ((-34, 26, 2.1), 0.0, 0, True), ((-30, -44, -2.4), 0.0, 0, True), ((18, -36, 1.2), math.radians(178), 0, False),
         ((40, 22, -0.8), 0.0, math.radians(14), True), ((-70, -30, 0.9), 0.0, 0, True), ((60, -60, 2.8), 0.0, 0, True)]
for (dx, dy, yaw), roll, pitch, tur in TANKS:
    tank(bt, XF(x0 + dx, y0 + dy, gz + (2.0 if roll > 1 else 0), yaw, roll=roll, pitch=pitch), rr, turret=tur)
# 脱落的炮塔（p032 前景的长炮管）
Mt = XF(x0 - 8, y0 - 52, gz - 1.5, 0.7, roll=0.2)
lcyl(bt, Mt, (0, 0, 1.5), (0, 0, 2.6), 1.5, seg=14, r2=1.3); lcyl(bt, Mt, (1.5, 0, 2.1), (9.5, 0, 1.4), 0.2, seg=8); lcyl(bt, Mt, (9.5, 0, 1.4), (10.3, 0, 1.33), 0.32, seg=8)

# ------------------------------------------------------------------ 杂物：油桶、木箱、钢板、碎片堆
bx_ = bmesh.new()
for _ in range(16):                                                                # 碎片堆（截图里的雪包）
    cx, cy = x0 + rr.uniform(-110, 110), y0 + rr.uniform(-90, 90)
    for k in range(rr.randint(4, 9)):
        add_box(bx_, (cx + rr.uniform(-3, 3), cy + rr.uniform(-3, 3), gz + rr.uniform(0.3, 1.6)), (rr.uniform(0.8, 3), rr.uniform(0.8, 2.5), rr.uniform(0.4, 1.6)), rr.uniform(0, 3))
    for k in range(rr.randint(1, 4)):
        add_beam(bx_, (cx + rr.uniform(-2, 2), cy + rr.uniform(-2, 2), gz), (cx + rr.uniform(-5, 5), cy + rr.uniform(-5, 5), gz + rr.uniform(1, 5)), 0.25)
for _ in range(60):                                                                # 油桶
    cx, cy = x0 + rr.uniform(-80, 80), y0 + rr.uniform(-70, 70)
    if rr.random() < 0.6:
        add_cyl(bx_, (cx, cy, gz), (cx, cy, gz + 0.9), 0.32, seg=10)
    else:
        a = rr.uniform(0, 6.3); add_cyl(bx_, (cx, cy, gz + 0.32), (cx + 0.9 * math.cos(a), cy + 0.9 * math.sin(a), gz + 0.32), 0.32, seg=10)
for _ in range(40):                                                                # 木箱、钢板
    cx, cy = x0 + rr.uniform(-100, 100), y0 + rr.uniform(-90, 90)
    if rr.random() < 0.5:
        s_ = rr.uniform(0.7, 1.4); add_box(bx_, (cx, cy, gz + s_ / 2), (s_ * 1.4, s_, s_), rr.uniform(0, 3))
    else:
        add_box(bx_, (cx, cy, gz + 0.1), (rr.uniform(2, 6), rr.uniform(1, 3), 0.15), rr.uniform(0, 3))
for _ in range(6):                                                                 # 大油罐（p032 横倒的筒）
    cx, cy = x0 + rr.uniform(-60, 40), y0 + rr.uniform(-70, -20); a = rr.uniform(0, 3.14)
    add_cyl(bx_, (cx, cy, gz + 1.5), (cx + 6 * math.cos(a), cy + 6 * math.sin(a), gz + 1.5), 1.5, seg=16)
mk("02 坠毁轰炸机", bm, lc("L1", "精修"), COL["wreck"]); mk("02 坠毁轰炸机_破口", bd, lc("L1", "精修"), COL["black"])
mk("02 坦克残骸", bt, lc("L1", "精修"), COL["tankc"]); mk("02 战场杂物", bx_, lc("L1", "精修"), COL["debris"])
