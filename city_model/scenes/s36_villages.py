# -*- coding: utf-8 -*-
# 36 衣服 / 37 烟草 / 38 爆炸（精度要求低；第5卷 p063–118）。没有截图。在 L3 西北角（断裂带以北），第六基干塔脚下。
#   36（p067–082）：几栋多层的旧楼，楼间搭着木平台、木棚、楼梯，拉着晾衣绳；
#   37（p086–103）：细高的楼挤成一条条窄巷，墙上伸出很多管子和箱子，外挂的脚手架楼梯；一座退台式的阶梯状大楼（p094、p097）；
#   38（p107–118）：基干塔脚下一座电线塔，许多电缆从它拉到塔上，两人用炸药把它炸倒了（p112–118）。
# 替换占位“36 聚落”“37 聚落”“38 电线塔”。沿路线留出通道。
for _k in ("36 聚落", "37 聚落", "38 电线塔"):
    PLACEHOLDER_OFF.add(_k)
COL.setdefault("timber", (0.55, 0.46, 0.36, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
COL.setdefault("cloth", (0.82, 0.80, 0.74, 1))
r36 = random.Random(3601)
c36 = lc("L3", "精修")
bB1, bB2, bBw, bTm, bP, bC, bS = (bmesh.new() for _ in range(7))   # 楼 / 楼2 / 窗 / 木构 / 管箱 / 晾晒的布 / 钢构（电线塔）
z = Z["L3"]
RT7 = [p_[:2] for p_ in [r_ for r_ in S["route"] if r_["layer"] == "L3"][-1].get("r14_pts", [])]   # 第35→39话的路线
def free_of_route(px, py, hm):
    return all(seg_dist(px, py, a, b) > hm + 9 for a, b in zip(RT7, RT7[1:]))
FP = scatter_footprints("L3", (-1300, -880, 1270, 1520))
PL = []
def place(px, py, w_, d_):
    hm = max(w_, d_) / 2 + 2
    if not on_plate(px, py, "L3") or not on_plate(px + hm, py + hm, "L3") or not on_plate(px - hm, py - hm, "L3") or not free_of_route(px, py, hm):
        return False
    if any(b[0] - hm < px < b[1] + hm and b[2] - hm < py < b[3] + hm for b in FP):
        return False
    if any(abs(px - qx) < (w_ + qw) / 2 + 4 and abs(py - qy) < (d_ + qd) / 2 + 4 for qx, qy, qw, qd in PL) or math.hypot(px - TR["pos"][5][0], py - TR["pos"][5][1]) < 110:
        return False
    PL.append((px, py, w_, d_)); return True
# ------------------------------------------------------------------ 36：多层旧楼 + 木平台、木棚、楼梯 + 晾衣绳
x, y, _ = P(36); B36 = []
for k in range(40):
    px, py = x + r36.uniform(-75, 75), y + r36.uniform(-65, 65); w_, d_ = r36.uniform(14, 22), r36.uniform(12, 18)
    if not place(px, py, w_, d_):
        continue
    h_ = r36.uniform(14, 26)
    building(bB1 if r36.random() < .6 else bB2, bB2, bBw, (px, py, z + h_ / 2), (w_, d_, h_), 0.0, "apt", LOD("L3", px, py)); B36.append((px, py, w_, d_, h_))
    s_ = r36.choice((-1, 1)); zz = z + r36.choice((4.0, 7.5, 11.0))                     # 木平台（挑在楼侧）+ 木柱 + 斜梯
    add_box(bTm, (px + s_ * (w_ / 2 + 4), py, zz), (8, d_ * 0.8, 0.4))
    for j in (-1, 1):
        add_beam(bTm, (px + s_ * (w_ / 2 + 7.5), py + j * d_ * 0.35, z), (px + s_ * (w_ / 2 + 7.5), py + j * d_ * 0.35, zz), 0.3)
    add_beam(bTm, (px + s_ * (w_ / 2 + 7), py - d_ * 0.4, z + 0.2), (px + s_ * (w_ / 2 + 7), py + d_ * 0.1, zz), 1.0, 0.2)
    if r36.random() < 0.5:
        add_gable(bTm, (px + s_ * (w_ / 2 + 4), py, zz + 0.2), 7, d_ * 0.5, 3.4)            # 平台上的木棚
for k in range(16):                                                                      # 晾衣绳 + 布
    if len(B36) < 2:
        break
    (ax, ay, aw, ad, ah), (bx, by, bw, bd, bh) = r36.sample(B36, 2)
    if math.hypot(ax - bx, ay - by) > 40:
        continue
    zz = z + r36.uniform(5, min(ah, bh) - 1); A_, B_ = Vector((ax, ay, zz)), Vector((bx, by, zz))
    add_beam(bS, A_, B_, 0.04)
    d_ = (B_ - A_); nn = d_.normalized()
    for j in range(int(d_.length // 3)):
        q = A_ + d_ * ((j + 0.5) / (d_.length // 3))
        if r36.random() < 0.6:
            add_beam(bC, q, q - Vector((0, 0, r36.uniform(1.0, 2.2))), 1.4, 0.08)
# ------------------------------------------------------------------ 37：细高楼窄巷 + 墙上伸出的管子和箱子 + 外挂脚手架楼梯 + 退台大楼
x, y, _ = P(37); B37 = []
for k in range(60):
    px, py = x + r36.uniform(-70, 70), y + r36.uniform(-70, 70); w_, d_ = r36.uniform(8, 13), r36.uniform(8, 12)
    if not place(px, py, w_, d_):
        continue
    h_ = r36.uniform(30, 64)
    building(bB1 if r36.random() < .5 else bB2, bB2, bBw, (px, py, z + h_ / 2), (w_, d_, h_), 0.0, "thin", LOD("L3", px, py)); B37.append((px, py, w_, d_, h_))
    for j in range(r36.randint(3, 7)):                                                     # 墙上伸出的管子、箱子
        s_ = r36.choice((-1, 1)); zz = z + r36.uniform(6, h_ - 3); oy = r36.uniform(-d_ / 2 + 1, d_ / 2 - 1)
        if r36.random() < 0.5:
            add_cyl(bP, (px + s_ * w_ / 2, py + oy, zz), (px + s_ * (w_ / 2 + r36.uniform(1.5, 4)), py + oy, zz), r36.uniform(0.4, 1.0), seg=8)
        else:
            add_box(bP, (px + s_ * (w_ / 2 + 1.2), py + oy, zz), (2.4, r36.uniform(1.5, 3), r36.uniform(1.5, 2.5)))
for (px, py, w_, d_, h_) in B37[:5]:                                                     # 外挂脚手架楼梯
    add_scaffold(bS, (px + w_ / 2 + 2.5, py, z), 4, d_ * 0.8, min(h_, 40), step=3.2, w=0.15)
TX, TY = x - 20, y + 75                                                                  # 退台大楼（梯田一样一级级往上收）
if place(TX, TY, 60, 44):
    for k in range(6):
        add_box(bB1, (TX, TY + k * 3.5, z + 4 + k * 8), (60 - k * 7, 44 - k * 6, 8))
        add_box(bBw, (TX, TY + k * 3.5 - (22 - k * 3) - 0.05, z + 5 + k * 8), (54 - k * 7, 0.2, 2.2))
# ------------------------------------------------------------------ 38：被炸倒的电线塔（倒向西），电缆从塔头一直拉到基干塔上
x, y, _ = P(38)
base = Vector((x + 40, y, z)); dirv = Vector((-0.92, -0.39, 0.0)).normalized(); H38 = 48.0
for k in range(4):                                                                       # 断掉的四根塔脚
    o = Vector(((k % 2) * 2 - 1, (k // 2) * 2 - 1, 0)) * 3.5
    add_beam(bS, base + o, base + o + Vector((0, 0, r36.uniform(1.5, 5))), 0.6)
nseg = 12
for i in range(nseg):                                                                    # 倒在地上的塔身（格构）
    t0, t1 = i / nseg, (i + 1) / nseg; w0, w1 = 7 - 5.5 * t0, 7 - 5.5 * t1
    for (sa, sb) in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        side = Vector((-dirv.y, dirv.x, 0))
        p0 = base + dirv * H38 * t0 + side * sa * w0 / 2 + Vector((0, 0, 1 + (sb + 1) * w0 / 2 * 0.6))
        p1 = base + dirv * H38 * t1 + side * sa * w1 / 2 + Vector((0, 0, 1 + (sb + 1) * w1 / 2 * 0.6))
        add_beam(bS, p0, p1, 0.35)
    q = base + dirv * H38 * t0
    add_beam(bS, q + Vector((-dirv.y, dirv.x, 0)) * w0 / 2 + Vector((0, 0, 1)), q - Vector((-dirv.y, dirv.x, 0)) * w0 / 2 + Vector((0, 0, 1 + w0 * 0.6)), 0.15)
tip = base + dirv * H38 + Vector((0, 0, 1.5))
add_beam(bS, tip - Vector((-dirv.y, dirv.x, 0)) * 9, tip + Vector((-dirv.y, dirv.x, 0)) * 9, 0.4)   # 横担
T6 = Vector((TR["pos"][5][0], TR["pos"][5][1], 0.0))
for k in range(7):                                                                       # 电缆：从横担拉到基干塔（下垂）
    a_ = tip + Vector((-dirv.y, dirv.x, 0)) * (k - 3) * 2.8
    b_ = Vector((T6.x, T6.y, 0)) + (Vector((a_.x, a_.y, 0)) - Vector((T6.x, T6.y, 0))).normalized() * (TOWER_HALF + 13) + Vector((0, 0, z + r36.uniform(60, 140)))
    m_ = (a_ + b_) / 2 - Vector((0, 0, 18))
    add_beam(bS, a_, m_, 0.12); add_beam(bS, m_, b_, 0.12)
mk("36-37 聚落楼", bB1, c36, COL["bld"]); mk("36-37 聚落楼2", bB2, c36, COL["bld2"]); mk("36-37 聚落楼_窗", bBw, c36, COL["win"])
mk("36 木平台与木棚", bTm, c36, COL["timber"]); mk("37 管子与箱子", bP, c36, COL["pipe"]); mk("36 晾晒的布", bC, c36, COL["cloth"])
mk("37-38 脚手架与电线塔", bS, c36, COL["steel"])
