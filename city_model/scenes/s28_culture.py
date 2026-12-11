# -*- coding: utf-8 -*-
# 28 文化：聚落与“谜之装置”（精度要求低；第4卷 p066–083）。没有截图。
#   p067、p071–072：细高的楼挤在一起，楼间和楼里撑着一根根斜的木支撑；p073：一座大棚里停着三辆战车；
#   p080：小广场，台阶，空中挂着方板和圆片（风筝/招牌）；封面 p066：一座圆筒形的笼架，挂满圆球和写着 WAR / POLITICS / ART / RELIGION 的牌子。
# 替换占位“28 文化聚落”。广场正中放谜之装置，四周细高楼 + 木支撑。
PLACEHOLDER_OFF.add("28 文化聚落")
COL.setdefault("timber", (0.55, 0.46, 0.36, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("tank", (0.42, 0.43, 0.38, 1))
r28 = random.Random(2801)
c28 = lc("L3", "精修")
bB1, bB2, bBw, bTm, bD, bS, bT = (bmesh.new() for _ in range(7))   # 楼 / 楼2 / 窗 / 木支撑 / 装置与挂件 / 钢构 / 战车
x, y, z = P(28)
PR = 42.0
clear_scatter("L3", [(x + PR * math.cos(a / 16 * 6.283), y + PR * math.sin(a / 16 * 6.283)) for a in range(16)])
FP = scatter_footprints("L3", (x - 150, x + 150, y - 140, y + 140))
# 细高楼：一圈围着广场，越靠广场越高越密；楼与楼之间斜撑着木杆
TOW = []
for k in range(60):
    a = r28.uniform(0, 6.283); rm = r28.uniform(PR + 10, 135)
    bx, by = x + rm * math.cos(a), y + rm * math.sin(a); w_, d_ = r28.uniform(8, 14), r28.uniform(8, 13); hm = max(w_, d_) / 2 + 2
    if not on_plate(bx, by, "L3") or any(b[0] - hm < bx < b[1] + hm and b[2] - hm < by < b[3] + hm for b in FP):
        continue
    if any(math.hypot(bx - tx, by - ty) < (tw + max(w_, d_)) / 2 + 3 for tx, ty, tw, th in TOW) or math.hypot(bx - 1150, by - 890) < 45:
        continue
    h_ = r28.uniform(30, 70) * (1.2 - (rm - PR) / 200)
    building(bB1 if r28.random() < .6 else bB2, bB2, bBw, (bx, by, z + h_ / 2), (w_, d_, h_), r28.uniform(-0.15, 0.15), "thin", LOD("L3", bx, by))
    TOW.append((bx, by, max(w_, d_), h_))
for k in range(70):                                                                      # 木支撑：楼与楼之间斜撑、交叉
    (ax, ay, aw, ah), (bx, by, bw, bh) = r28.sample(TOW, 2)
    if math.hypot(ax - bx, ay - by) > 45:
        continue
    za, zb = z + r28.uniform(4, ah * 0.7), z + r28.uniform(4, bh * 0.7)
    add_beam(bTm, (ax, ay, za), (bx, by, zb), r28.uniform(0.35, 0.7))
for (tx, ty, tw, th) in TOW[:30]:                                                        # 撑在楼脚的斜木杆
    for j in range(2):
        a = r28.uniform(0, 6.283)
        add_beam(bTm, (tx + (tw / 2 + 6) * math.cos(a), ty + (tw / 2 + 6) * math.sin(a), z), (tx + tw / 2 * math.cos(a), ty + tw / 2 * math.sin(a), z + r28.uniform(8, 18)), 0.45)
# 广场：台阶下沉一圈，空中拉着绳子挂方板和圆片
for k in range(4):
    add_ring(bS, (x, y), PR - 6 - k * 3, PR - 3 - k * 3, z - 0.1, z + 0.6 - k * 0.0, seg=40)
for k in range(10):
    (ax, ay, aw, ah), (bx, by, bw, bh) = r28.sample(TOW[:25], 2)
    zz = z + r28.uniform(18, 30); A_, B_ = Vector((ax, ay, zz)), Vector((bx, by, zz - 2))
    add_beam(bS, A_, B_, 0.06)
    for j in range(3):
        q = A_.lerp(B_, (j + 1) / 4)
        if r28.random() < 0.5:
            add_box(bD, q - Vector((0, 0, 2.2)), (2.8, 0.15, 2.8), r28.uniform(0, 3))
        else:
            add_cyl(bD, q - Vector((0, 0.1, 2.2)), q + Vector((0, 0.1, -2.2)), 1.4, seg=12)
# 谜之装置（p066 封面）：圆筒形笼架 + 挂满圆球 + 四块牌子
CR, CHt = 7.0, 26.0
for k in range(12):
    a = k / 12 * 6.283
    add_beam(bS, (x + CR * math.cos(a), y + CR * math.sin(a), z), (x + CR * math.cos(a), y + CR * math.sin(a), z + CHt), 0.25)
for zz in (6, 12, 18, 24, CHt):
    add_ring(bS, (x, y), CR - 0.2, CR + 0.2, z + zz - 0.2, z + zz, seg=24)
for k in range(26):
    a = r28.uniform(0, 6.283); zz = z + r28.uniform(3, CHt - 2); rr_ = r28.uniform(0.5, 1.6); rm = r28.uniform(0, CR - 1)
    add_sphere(bD, (x + rm * math.cos(a), y + rm * math.sin(a), zz), rr_)
for k in range(4):
    a = k * 1.5708 + 0.4
    add_box(bD, (x + (CR + 1.5) * math.cos(a), y + (CR + 1.5) * math.sin(a), z + 8 + k * 4), (6, 0.25, 2.4), a + 1.5708)
add_box(bD, (x, y, z + 1.2), (10, 6, 2.4))                                               # 底下的书台
# 战车大棚（p073）：广场东侧，三辆战车
GX, GY = x + 95, y - 40
if on_plate(GX, GY, "L3"):
    add_box(bB1, (GX, GY + 13, z + 6), (40, 2, 12)); add_box(bB1, (GX + 20, GY, z + 6), (2, 28, 12)); add_box(bB1, (GX - 20, GY, z + 6), (2, 28, 12))
    add_box(bB1, (GX, GY, z + 12.5), (42, 30, 1.0))
    for k in range(3):
        tx_ = GX - 12 + k * 12
        add_box(bT, (tx_, GY, z + 1.6), (4.2, 9, 2.2)); add_cyl(bT, (tx_, GY + 0.5, z + 2.7), (tx_, GY + 0.5, z + 4.0), 1.9, seg=12)
        add_cyl(bT, (tx_, GY - 1, z + 3.4), (tx_, GY - 8.5, z + 3.6), 0.25, seg=8)
mk("28 细高楼", bB1, c28, COL["bld"]); mk("28 细高楼2", bB2, c28, COL["bld2"]); mk("28 细高楼_窗", bBw, c28, COL["win"])
mk("28 木支撑", bTm, c28, COL["timber"]); mk("28 谜之装置与挂件", bD, c28, COL["concrete"]); mk("28 钢构与台阶", bS, c28, COL["steel"]); mk("28 战车", bT, c28, COL["tank"])
