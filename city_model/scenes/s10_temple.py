# -*- coding: utf-8 -*-
# 10 寺院（第2卷 p017–019、p025–042；没有截图，用检查机位）——放在夜景机位视线远处 (-615,-160)，
# 正好在 L3 南缘（y≈-100）之外，头顶露天：p019“应该很快就能到达那个大大的会发光的建筑物了吧”——从联络塔03 看是远处的一团光。
# p025：俯视是被高楼、高架包围的巨大立方体，顶部一圈暗带；正门是高耸的黑色拱门，门旁倒着一尊石像。
# p026–028：门里漆黑、宽阔；中轴一条长走道，两侧林立巨大的指状石像；走道尽头长阶梯向上。
# p029–031：阶梯前一块刻满文字的大石板（“建于约400年前，供奉着三位神灵”）；上层是祭坛。
# p040–041：莲花水池，中轴走道通向三尊带光环的神像，神像间挂着灯串。p042：从高处的窗口俯瞰夜里亮灯的城区。
# 旧的灰模（主脚本里消耗 R 的石像循环）仍按旧坐标跑，几何丢弃；旧寺院街区空出来的地方用中高层楼补满。
PLACEHOLDER_OFF.add("10 寺院"); PLACEHOLDER_OFF.add("09 石像")
COL.setdefault("temple", (0.82, 0.80, 0.76, 1))
COL.setdefault("glow", (1.0, 0.90, 0.62, 1))
COL.setdefault("lotus", (0.46, 0.56, 0.44, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
rt = random.Random(1001)
TX, TY, _ = P(10)
HW, HH = 55.0, 100.0                                     # 半宽、高
T0 = L2z
bT, bTi, bK, bG, bS, bH, bWa, bLo, bPz = (bmesh.new() for _ in range(9))   # 外墙 / 内衬(暗) / 黑(门洞暗带) / 发光体块 / 石像 / 光环 / 水 / 莲叶 / 广场

def wall_x(bm_, yc, x0, x1, z0, z1, t, holes_):
    """沿 x 方向的墙（厚 t，中心 y=yc），holes_ = [(xa, xb, za, zb)] 开洞"""
    us = sorted({x0, x1} | {min(max(v, x0), x1) for h in holes_ for v in h[:2]})
    for ua, ub in zip(us, us[1:]):
        cov = sorted((h[2], h[3]) for h in holes_ if h[0] <= ua + 1e-6 and h[1] >= ub - 1e-6)
        z = z0
        for za, zb in cov + [(z1, z1)]:
            if za > z + 0.05:
                add_box(bm_, ((ua + ub) / 2, yc, (z + za) / 2), (ub - ua, t, za - z))
            z = max(z, zb)
def wall_y(bm_, xc, y0, y1, z0, z1, t, holes_):
    us = sorted({y0, y1} | {min(max(v, y0), y1) for h in holes_ for v in h[:2]})
    for ua, ub in zip(us, us[1:]):
        cov = sorted((h[2], h[3]) for h in holes_ if h[0] <= ua + 1e-6 and h[1] >= ub - 1e-6)
        z = z0
        for za, zb in cov + [(z1, z1)]:
            if za > z + 0.05:
                add_box(bm_, (xc, (ua + ub) / 2, (z + za) / 2), (t, ub - ua, za - z))
            z = max(z, zb)

def finger(x, y, z0, h, r, halo=True):
    """指状石像：略收分的柱身 + 圆头；头顶悬一圈光环"""
    add_cyl(bS, (x, y, z0), (x, y, z0 + h - r), r, seg=14, r2=r * 0.85)
    add_sphere(bS, (x, y, z0 + h - r), r * 0.85)
    if halo:
        add_ring(bH, (x, y), r * 1.6, r * 1.9, z0 + h + r * 0.6, z0 + h + r * 0.75, seg=24)

# ------------------------------------------------------------------ 广场
clear_scatter("L2", [(TX - 125, TY - 145), (TX + 125, TY - 145), (TX + 125, TY + 70), (TX - 125, TY + 70)])
add_box(bPz, (TX, TY - 30, T0 + 0.25), (230, 200, 0.5))
# ------------------------------------------------------------------ 立方体：外墙（门、高窗、高架路入口）+ 顶部暗带 + 屋顶
WT = 3.0; ZB = T0 + HH - 12                               # 暗带下沿
DOOR = (TX - 7, TX + 7, T0, T0 + 36)
VIEW = (TX - 30, TX + 30, T0 + 72, T0 + 80)                # p042 俯瞰城区的高窗（南面）
DZv = DZ                                                  # 高架路桥面高度（s08）
holes_S = [DOOR, VIEW]
holes_EW = [(TY - 5, TY + 5, DZv - 1, DZv + 8)]            # 东、西面：高架路接进来的门
holes_N = [(TX - 5, TX + 5, DZv - 1, DZv + 8)]
for bm_, t_, o_ in ((bT, WT, 0.0), (bTi, 0.3, WT / 2 + 0.2)):
    wall_x(bm_, TY - HW + o_, TX - HW, TX + HW, T0, ZB, t_, holes_S)
    wall_x(bm_, TY + HW - o_, TX - HW, TX + HW, T0, ZB, t_, holes_N)
    wall_y(bm_, TX - HW + o_, TY - HW, TY + HW, T0, ZB, t_, holes_EW)
    wall_y(bm_, TX + HW - o_, TY - HW, TY + HW, T0, ZB, t_, holes_EW)
add_box(bK, (TX, TY, ZB + 4), (2 * HW - 2, 2 * HW - 2, 8))                                   # 顶部一圈暗带（p025）
for s_ in (-1, 1):                                                                            # 暗带里的亮色窗格（以后做发光）
    for k in range(9):
        u = -44 + k * 11
        add_box(bG, (TX + u, TY + s_ * (HW - 0.6), ZB + 4), (6, 0.4, 5)); add_box(bG, (TX + s_ * (HW - 0.6), TY + u, ZB + 4), (0.4, 6, 5))
add_box(bT, (TX, TY, ZB + 10), (2 * HW + 3, 2 * HW + 3, 4))                                  # 屋顶（出挑）
add_box(bT, (TX, TY, ZB + 12.6), (2 * HW + 3, 2 * HW + 3, 1.2))
for s_ in (-1, 1):                                                                            # 南立面壁柱（远看是一面巨墙）
    for k in range(1, 4):
        add_box(bT, (TX + s_ * (7 + k * 12), TY - HW - 0.8, (T0 + ZB) / 2), (2.0, 1.6, ZB - T0))
# 拱形黑门：门洞上沿做半圆拱（填角），门框外凸，门里一段黑色门厅
for k in range(14):
    u0, u1 = -7 + k, -6 + k; uc = (u0 + u1) / 2
    zc = T0 + 29 + math.sqrt(max(0.0, 49 - uc * uc))
    add_box(bT, (TX + uc, TY - HW, (zc + T0 + 36) / 2), (1.0, WT, T0 + 36 - zc))
for s_ in (-1, 1):
    add_box(bT, (TX + s_ * 9, TY - HW - 1.2, T0 + 18), (3, 2.4, 36))
for j in range(16):                                                                           # 拱圈
    a0, a1 = j / 16 * math.pi, (j + 1) / 16 * math.pi
    p0 = (TX + 9 * math.cos(a0), TY - HW - 1.2, T0 + 29 + 9 * math.sin(a0)); p1 = (TX + 9 * math.cos(a1), TY - HW - 1.2, T0 + 29 + 9 * math.sin(a1))
    add_beam(bT, p0, p1, 2.4, 3)
add_box(bK, (TX, TY - HW + 0.2, T0 + 76), (60, 0.4, 8))                                       # 高窗里侧（暗）
for k in range(5):
    zt_ = T0 + 0.5 + 0.18 * (5 - k)                                                          # 台阶缓缓升到门槛，避免门口出现大落差
    add_box(bT, (TX, TY - HW - 3 - k * 1.2, (T0 + zt_) / 2), (22, 1.2, zt_ - T0))
# 门旁倒下的石像（p025 下）
add_cyl(bS, (TX + 14, TY - HW - 10, T0 + 2.6), (TX + 44, TY - HW - 30, T0 + 2.4), 2.6, seg=14, r2=2.2)
add_sphere(bS, (TX + 45.5, TY - HW - 31, T0 + 2.3), 2.2)
add_box(bS, (TX + 12, TY - HW - 8, T0 + 1.5), (5, 5, 3), 0.4)                                # 断下来的底座
# 高架路接到墙上的短桥（东、西、北）
for (p_, q_) in (((TX - 70, TY), (TX - HW, TY)), ((TX + 70, TY), (TX + HW, TY)), ((TX, TY + 70), (TX, TY + HW))):
    add_beam(bT, (p_[0], p_[1], DZv - 1), (q_[0], q_[1], DZv - 1), 10, 2)

# ------------------------------------------------------------------ 内部：黑暗大厅
add_box(bK, (TX, TY, T0 + 0.6), (2 * HW - 6, 2 * HW - 6, 0.6))                              # 黑色地面
add_box(bT, (TX, TY - 28, T0 + 1.2), (5, 52, 0.6))                                            # 中轴长走道（p026）
for gx in range(-5, 6):                                                                       # 走道两侧的石像林
    for gy in range(5):
        x_ = TX + gx * 9 + rt.uniform(-1.5, 1.5); y_ = TY - 48 + gy * 8.5 + rt.uniform(-1.5, 1.5)
        if abs(gx) < 1 or (abs(gx) < 2 and gy < 1):
            continue
        finger(x_, y_, T0 + 0.9, rt.uniform(30, 62), rt.uniform(2.0, 3.2), halo=False)
add_box(bLo, (TX, TY - 5, T0 + 1.25), (18, 8, 0.5))                                           # 刻字大石板（p029–031）
for k in range(24):                                                                           # 长阶梯（p028）：0.75 m 一级，升到祭坛层 +18
    zt = T0 + 0.75 * (k + 1); yy = TY + 0.2 + k * 0.75
    add_box(bT, (TX, yy + 0.375, (T0 + zt) / 2), (10, 0.75, zt - T0))
for s_ in (-1, 1):
    add_beam(bT, (TX + s_ * 5.6, TY, T0 + 1.5), (TX + s_ * 5.6, TY + 18, T0 + 19.5), 1.2, 1.4)
ZP = T0 + 18
add_box(bT, (TX, TY + 18 + 17, (T0 + ZP) / 2), (2 * HW - 6, 34, ZP - T0))                     # 祭坛层（实心台座）
add_box(bWa, (TX, TY + 35, ZP + 0.2), (70, 28, 0.4))                                          # 莲花水池（p040）
for k in range(140):
    x_, y_ = TX + rt.uniform(-34, 34), TY + 35 + rt.uniform(-13, 13)
    if abs(x_ - TX) < 3:
        continue
    add_cyl(bLo, (x_, y_, ZP + 0.4), (x_, y_, ZP + 0.5), rt.uniform(0.6, 1.5), seg=10)
    if rt.random() < 0.15:
        add_beam(bLo, (x_, y_, ZP + 0.4), (x_, y_, ZP + rt.uniform(1, 2.2)), 0.1); add_sphere(bG, (x_, y_, ZP + 2.3), 0.3)
add_box(bT, (TX, TY + 32, ZP + 0.6), (3, 26, 0.4))                                            # 水池中的走道
GODS = [(TX - 14, TY + 46), (TX, TY + 48), (TX + 14, TY + 46)]                                # 三位神灵
for (gx_, gy_) in GODS:
    add_cyl(bT, (gx_, gy_, ZP), (gx_, gy_, ZP + 1.5), 5, seg=20)
    finger(gx_, gy_, ZP + 1.5, 58, 3.6)
for (a_, b_) in zip(GODS, GODS[1:]) :                                                        # 神像间的灯串（下垂）
    for zz in (ZP + 36, ZP + 46):
        A_, B_ = Vector((a_[0], a_[1], zz)), Vector((b_[0], b_[1], zz))
        pts = [A_ + (B_ - A_) * f - Vector((0, 0, 3 * 4 * f * (1 - f))) for f in (0, .2, .4, .6, .8, 1)]
        for q0, q1 in zip(pts, pts[1:]):
            add_beam(bS, q0, q1, 0.08); add_sphere(bG, q1, 0.35)
for k in range(10):                                                                           # 水池边的灯
    x_ = TX - 36 + k * 8
    for y_ in (TY + 21, TY + 49.5):
        add_beam(bS, (x_, y_, ZP), (x_, y_, ZP + 2.5), 0.15); add_sphere(bG, (x_, y_, ZP + 2.8), 0.45)
# 南墙内侧的高处回廊（p042：从高窗俯瞰城区），一部爬梯通上去
add_box(bT, (TX, TY - HW + 6, T0 + 71.5), (64, 9, 1.0))
add_box(bT, (TX, TY - HW + 10.3, T0 + 72.6), (64, 0.3, 1.2))
lattice_col(bS, (TX + 34, TY - HW + 5, T0 + 0.9), 70.6, a=2.0, step=2.2, w=0.2, wd=0.08)

# ------------------------------------------------------------------ 外部石像：沿高架路和寺院前的街，越近寺院越密
STAT = []
def statue_line(A, B, off, n0=34.0, n1=11.0):
    """A 远端 → B 寺院端；间距从 n0 渐变到 n1，两侧交错"""
    A, B = Vector(A), Vector(B); L_ = (B - A).length; d_ = (B - A).normalized(); nn = Vector((-d_.y, d_.x))
    u, k = 0.0, 0
    while u < L_:
        f = u / L_; side = 1 if k % 2 == 0 else -1
        p = A + d_ * u + nn * side * (off + rt.uniform(0, 5))
        if on_plate(p.x, p.y, "L2") and max(abs(p.x - TX), abs(p.y - TY)) > HW + 12:
            h = rt.uniform(16, 34) * (0.8 + 0.4 * f)
            finger(p.x, p.y, T0, h, rt.uniform(1.6, 2.4)); STAT.append((p.x, p.y))
        u += n0 + (n1 - n0) * f ** 1.5; k += 1
statue_line(SEGS[0][0], SEGS[0][1], WD / 2 + 9)
statue_line(SEGS[1][1], SEGS[1][0], WD / 2 + 9)
statue_line(SEGS[2][1], SEGS[2][0], WD / 2 + 9)
_r2 = [r_.get("r14_pts", r_["pts"]) for r_ in S["route"] if r_["layer"] == "L2"][0]
statue_line(_r2[1], _r2[2], 11, 26, 9)                                                        # 第9话的街 → 寺院正门

# ------------------------------------------------------------------ 新高架路走廊：清掉压在上面的散布楼
for (a_, b_) in SEGS:
    clear_scatter("L2", buffer_path([a_, b_], 14))

# ------------------------------------------------------------------ 寺院四周的高楼（p025：高楼环绕）
bR1, bR2, bRw = bmesh.new(), bmesh.new(), bmesh.new()
def _clear_of_paths(x, y, m):
    for (a_, b_) in SEGS:
        if seg_dist(x, y, a_, b_) < WD / 2 + m:
            return False
    for a_, b_ in zip(_r2, _r2[1:]):
        if seg_dist(x, y, a_, b_) < 12 + m:
            return False
    return all(math.hypot(x - sx_, y - sy_) > 4 + m for sx_, sy_ in STAT)
for k in range(28):
    a_ = k / 28 * 6.283 + rt.uniform(-.05, .05); rad = rt.uniform(92, 118)
    x_, y_ = TX + math.cos(a_) * rad, TY + math.sin(a_) * rad
    w_, d_ = rt.uniform(14, 22), rt.uniform(14, 22)
    if not on_plate(x_, y_, "L2") or not _clear_of_paths(x_, y_, max(w_, d_) / 2 + 2):
        continue
    ceil_ = ceiling(x_, y_, T0) - 10 - T0
    south = y_ < TY - 40
    h_ = min(ceil_, rt.uniform(40, 62) if south else rt.uniform(60, 105))
    building(bR1 if rt.random() < .6 else bR2, bR2, bRw, (x_, y_, T0 + h_ / 2), (w_, d_, h_), 0.0, "tower" if h_ > 70 else "apt", LOD("L2", x_, y_))

# ------------------------------------------------------------------ 旧寺院街区：补满中高层板楼（截图 08 夜景近处密集的楼群）
OLDZ = [z_ for z_ in S["zones"] if z_["name"].startswith("寺院街区")][0]["layout_poly"]
NEWZ = [z_ for z_ in S["zones"] if z_["name"].startswith("寺院街区")][0]["poly"]
ox0, ox1, oy0, oy1 = poly_bounds(OLDZ)
fr_ = random.Random(1002); nfill = 0
xx = ox0 + 16
while xx < ox1 - 10:
    yy = oy0 + 16
    while yy < oy1 - 10:
        px, py = xx + fr_.uniform(-4, 4), yy + fr_.uniform(-4, 4); yy += fr_.uniform(28, 36)
        w_, d_ = fr_.uniform(14, 22), fr_.uniform(14, 26)
        hm = max(w_, d_) / 2 + 2
        de_ = poly_edge_dist(px, py, OLDZ)                                  # 离旧街区边界越近越稀、越矮（过渡）
        if fr_.random() > 0.88 * min(1.0, 0.3 + de_ / 90) or pip(px, py, NEWZ) or not on_plate(px, py, "L2") or not pip_inset(px, py, OLDZ, 0):
            continue
        if seg_dist(px, py, SEGS[0][0], SEGS[0][1]) < 64 or not _clear_of_paths(px, py, hm):
            continue
        if math.hypot(px - tx3, py - ty3) < tr3 + 45 or math.hypot(px - CHN[9]["pos"][0], py - CHN[9]["pos"][1]) < 30:
            continue
        h_ = fr_.uniform(28, 62) * min(1.0, 0.5 + de_ / 120)
        building(bR1 if fr_.random() < .6 else bR2, bR2, bRw, (px, py, T0 + h_ / 2), (w_, d_, h_), 0.0, "slab" if fr_.random() < .3 else "apt", LOD("L2", px, py))
        nfill += 1
    xx += fr_.uniform(28, 36)
print("   10 temple: fill buildings", nfill, "statues", len(STAT))

c10 = lc("L2", "精修")
mk("10 寺院", bT, c10, COL["temple"]); mk("10 寺院_内衬", bTi, c10, COL["dark"]); mk("10 寺院_暗部", bK, c10, COL["black"])
mk("10 寺院_发光体块", bG, c10, COL["glow"]); mk("10 石像", bS, c10, COL["statue"]); mk("10 石像光环", bH, c10, COL["glow"])
mk("10 莲池水面", bWa, c10, COL["water"]); mk("10 莲叶与石板", bLo, c10, COL["lotus"]); mk("10 寺院广场", bPz, c10, COL["concrete"])
mk("10 周边楼", bR1, c10, COL["bld"]); mk("10 周边楼2", bR2, c10, COL["bld2"]); mk("10 周边楼_窗", bRw, c10, COL["win"])
