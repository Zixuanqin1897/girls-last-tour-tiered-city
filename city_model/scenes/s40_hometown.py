# -*- coding: utf-8 -*-
# 故乡（第40话回忆；L1 东侧，路线起点）：大型工厂 + 网格排布的排屋聚落 + 长条仓库（没有截图；第5卷 p144、p153–159）
# p144：巨大的工厂，筒形塔、粗管交错；p158–159 俯视：右边是被管道包围的工厂主厂房，左边是几栋长条仓库和
# 排成网格的小排屋、道路，路边电线杆、栅栏，前景一道斜坡（两人从这里逃出去）；p153–155：聚落里的窄巷、台阶、栅栏。
# 爷爷：“能从东之「废管放置场」逃出去的人……往西边逃，然后越过斜坡，通过那边的塔向上走”（p156）。
# 范围：spec 分区“故乡（排屋聚落+工厂）”[950..1400]×[-1300..-900]（先清空该分区的随机楼块再重建）+ 东侧废管放置场的一角。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("roofh", (0.55, 0.50, 0.46, 1))      # 排屋屋顶
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
rr = random.Random(4040)
L1z = Z["L1"]
HZ = [z_ for z_ in S["zones"] if z_["name"].startswith("故乡")][0]["poly"]
hx0, hx1, hy0, hy1 = poly_bounds(HZ)
clear_scatter("L1", HZ)
reserve("40故乡（排屋聚落+工厂）", "L1", HZ, 70)
RT0 = S["route"][0].get("r14_pts", S["route"][0]["pts"])                                       # 故乡 → 往西逃 → 越过斜坡 → 壳层
def near_rt(x, y, w):
    return any(seg_dist(x, y, a, b) < w for a, b in zip(RT0, RT0[1:]))

# ------------------------------------------------------------------ 工厂（东半部）：主厂房 + 筒形塔 + 交错粗管 + 烟囱
bfa, bfp, bfs, bfw = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
FX0 = 1200.0
halls = [(1250, -1180, 90, 50, 26), (1330, -1100, 60, 70, 34), (1265, -1010, 80, 46, 22)]
for (cx, cy, w_, d_, h_) in halls:
    add_box(bfa, (cx, cy, L1z + h_ / 2), (w_, d_, h_))
    add_box(bfa, (cx, cy, L1z + h_ + 1.5), (w_ * 0.85, 6, 3))                     # 屋顶天窗
    for k in range(int(w_ // 7)):
        add_box(bfw, (cx - w_ / 2 + 3.5 + k * 7, cy - d_ / 2 - 0.1, L1z + h_ - 5), (4, 0.3, 3))
TOWERS = [(1225, -1110, 11, 58), (1250, -1080, 8, 46), (1300, -1240, 9, 52), (1370, -1180, 12, 64), (1215, -1240, 7, 40)]
for (cx, cy, r_, h_) in TOWERS:
    add_cyl(bfa, (cx, cy, L1z), (cx, cy, L1z + h_), r_, seg=28)
    add_cyl(bfa, (cx, cy, L1z + h_), (cx, cy, L1z + h_ + 4), r_ * 0.8, seg=28, r2=r_ * 0.4)
    for zz in range(12, int(h_), 12):
        add_cyl(bfs, (cx, cy, L1z + zz), (cx, cy, L1z + zz + 0.6), r_ + 0.25, seg=28)
        add_ring(bfs, (cx, cy), r_, r_ + 1.4, L1z + zz - 0.2, L1z + zz, seg=28)
for i in range(len(TOWERS)):                                                        # 塔与塔、塔与厂房之间的粗管（带弯头感：折线）
    for j in range(i + 1, len(TOWERS)):
        (ax, ay, ar, ah), (bx_, by_, br, bh) = TOWERS[i], TOWERS[j]
        if math.hypot(bx_ - ax, by_ - ay) < 110 and rr.random() < 0.8:
            z_ = L1z + min(ah, bh) * rr.uniform(0.4, 0.8); r_ = rr.uniform(1.6, 3.2)
            mid = (ax + (bx_ - ax) * 0.5, ay + (by_ - ay) * 0.5, z_ + rr.uniform(4, 12))
            add_cyl(bfp, (ax, ay, z_), mid, r_, seg=14); add_cyl(bfp, mid, (bx_, by_, z_), r_, seg=14)
            add_sphere(bfp, mid, r_ * 1.05)
for row in (-1142, -1050):                                                          # 两条管架
    for xx in range(int(FX0) - 10, 1395, 10):
        add_box(bfs, (xx, row, L1z + 5), (0.7, 0.7, 10)); add_box(bfs, (xx, row, L1z + 10.3), (0.8, 8, 0.6))
    for j, r_ in enumerate((1.6, 1.0, 2.2)):
        add_cyl(bfp, (FX0 - 12, row - 3 + j * 3, L1z + 11 + r_), (1395, row - 3 + j * 3, L1z + 11 + r_), r_, seg=14)
for (cx, cy) in ((1390, -1260), (1395, -1020)):                                     # 烟囱
    add_cyl(bfa, (cx, cy, L1z), (cx, cy, L1z + 85), 5.5, seg=20, r2=3.5)
mk("40 故乡_工厂", bfa, lc("L1", "精修"), COL["ind"]); mk("40 故乡_工厂管道", bfp, lc("L1", "精修"), COL["pipe"])
mk("40 故乡_工厂钢构", bfs, lc("L1", "精修"), COL["steel"]); mk("40 故乡_工厂窗", bfw, lc("L1", "精修"), COL["win"])

# ------------------------------------------------------------------ 排屋聚落（西半部）：网格街道 + 排屋（双坡顶）+ 栅栏 + 电线杆
bh, bhr, bhw, bhs = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
RX0, RX1, RY0, RY1 = hx0 + 20, FX0 - 30, hy0 + 25, hy1 - 70                       # 聚落范围（北侧留给长条仓库）
STREET, LANE = 10.0, 5.0
y_ = RY0
blk = 0
while y_ < RY1 - 10:
    x_ = RX0
    while x_ < RX1 - 20:
        bw_ = min(rr.uniform(44, 64), RX1 - x_)
        for side in (0, 1):                                                         # 一个街区两排背靠背的排屋，中间窄巷
            ry = y_ + 4 + side * (8 + LANE)
            if near_rt(x_ + bw_ / 2, ry, 14):
                continue
            n_ = int(bw_ // 6.5)
            for u in range(n_):
                if rr.random() < 0.08:
                    continue                                                        # 空地（拆掉的一户）
                cx = x_ + 3.25 + u * 6.5; h_ = rr.choice((5.5, 5.5, 8.5))
                add_box(bh, (cx, ry, L1z + h_ / 2), (6.2, 8, h_))
                vs = [bhr.verts.new(v) for v in ((cx - 3.3, ry - 4.4, L1z + h_), (cx + 3.3, ry - 4.4, L1z + h_), (cx + 3.3, ry, L1z + h_ + 2.2), (cx - 3.3, ry, L1z + h_ + 2.2),
                                                   (cx - 3.3, ry + 4.4, L1z + h_), (cx + 3.3, ry + 4.4, L1z + h_))]
                bhr.faces.new((vs[0], vs[1], vs[2], vs[3])); bhr.faces.new((vs[3], vs[2], vs[5], vs[4]))
                fy = ry - 4.05 if side == 0 else ry + 4.05
                add_box(bhw, (cx - 1.4, fy, L1z + 1.1), (0.9, 0.2, 2.1)); add_box(bhw, (cx + 1.2, fy, L1z + 2.6), (1.4, 0.2, 1.1))
                if h_ > 6:
                    add_box(bhw, (cx, fy, L1z + 6.4), (1.4, 0.2, 1.1))
                if rr.random() < 0.3:
                    add_box(bh, (cx + 2, ry, L1z + h_ + 2.6), (0.6, 0.6, 1.8))     # 烟囱
            fy = ry - 7 if side == 0 else ry + 7                                    # 门前栅栏
            for k in range(int(bw_ // 2)):
                add_beam(bhs, (x_ + k * 2, fy, L1z), (x_ + k * 2, fy, L1z + 1.2), 0.08)
            add_beam(bhs, (x_, fy, L1z + 1.1), (x_ + bw_, fy, L1z + 1.1), 0.06)
        x_ += bw_ + STREET
    y_ += 2 * 8 + LANE + 8 + STREET
for k in range(14):                                                                 # 电线杆 + 电线（沿主街）
    x_ = RX0 + k * (RX1 - RX0) / 13
    for yy in (RY0 - 3, (RY0 + RY1) / 2):
        add_beam(bhs, (x_, yy, L1z), (x_, yy, L1z + 9), 0.22); add_beam(bhs, (x_, yy - 1.2, L1z + 8.4), (x_, yy + 1.2, L1z + 8.4), 0.1)
        if k:
            xp = RX0 + (k - 1) * (RX1 - RX0) / 13
            add_beam(bhs, (xp, yy, L1z + 8.6), ((xp + x_) / 2, yy, L1z + 7.6), 0.05); add_beam(bhs, ((xp + x_) / 2, yy, L1z + 7.6), (x_, yy, L1z + 8.6), 0.05)
# 长条仓库（北侧，p158 左上）
for k in range(3):
    add_gable(bh, (hx0 + 50 + k * 70, hy1 - 35, L1z), 60, 22, 12)
mk("40 故乡_排屋", bh, lc("L1", "精修"), COL["bld"]); mk("40 故乡_排屋屋顶", bhr, lc("L1", "精修"), COL["roofh"])
mk("40 故乡_门窗", bhw, lc("L1", "精修"), COL["win"]); mk("40 故乡_栅栏电线杆", bhs, lc("L1", "精修"), COL["steel"])

# ------------------------------------------------------------------ 东之「废管放置场」（东侧分区的南端一角）：堆成山的废管
FP = [(1405, -1050), (1525, -1050), (1525, -960), (1405, -960)]
clear_scatter("L1", FP)
bpp = bmesh.new()
for k in range(70):
    cx, cy = rr.uniform(1412, 1518), rr.uniform(-1044, -966)
    r_ = rr.uniform(0.8, 3.0); L_ = rr.uniform(10, 30); a = rr.uniform(0, 3.14)
    z_ = L1z + r_ + rr.uniform(0, 6)
    add_cyl(bpp, (cx - L_ / 2 * math.cos(a), cy - L_ / 2 * math.sin(a), z_), (cx + L_ / 2 * math.cos(a), cy + L_ / 2 * math.sin(a), z_ + rr.uniform(-1, 1)), r_, seg=12)
mk("40 废管放置场", bpp, lc("L1", "精修"), COL["pipe"])

# ------------------------------------------------------------------ 聚落外围 100 m 的过渡带——零散的小排屋、棚屋，越往外越稀
r40t = random.Random(4014)
hx0_, hx1_, hy0_, hy1_ = poly_bounds(HZ)
FP40 = scatter_footprints("L1", (hx0_ - 110, hx1_ + 110, hy0_ - 110, hy1_ + 110))
bt1, bt2 = bmesh.new(), bmesh.new()
for k in range(260):
    px, py = r40t.uniform(hx0_ - 100, hx1_ + 100), r40t.uniform(hy0_ - 100, hy1_ + 100)
    if pip(px, py, HZ):
        continue
    d_ = poly_edge_dist(px, py, HZ)
    if d_ > 100 or r40t.random() > (1 - d_ / 100) ** 1.5 or not on_plate(px, py, "L1") or kept("L1", px, py, 4) or near_rt(px, py, 10):
        continue
    if any(f[0] - 4 < px < f[1] + 4 and f[2] - 4 < py < f[3] + 4 for f in FP40):
        continue
    n_ = r40t.randint(1, 4); h_ = r40t.choice((4.5, 5.5, 5.5, 8.5))
    for u in range(n_):
        cx = px + u * 6.5
        add_box(bt1, (cx, py, L1z + h_ / 2), (6.2, 8, h_))
        add_gable(bt2, (cx, py, L1z + h_), 6.6, 8.8, 2.2)
    FP40.append((px - 4, px + n_ * 6.5, py - 5, py + 5))
mk("40 故乡_外围过渡", bt1, lc("L1", "精修"), COL["bld"]); mk("40 故乡_外围过渡屋顶", bt2, lc("L1", "精修"), COL["roofh"])
