# -*- coding: utf-8 -*-
# 25 电车（截图“25 电车”；第4卷 p004–022，考证 Q14）。列车大部分在“地下”跑，车站也在地下。
# 原作：站台在楼梯下面（p004–005，A-5 站牌），列车开进黑暗的隧道，中途钻出来一段、能看到上面高耸的设施（p007–008），
#       又变暗（p009）；中途停过一个不是终点的车站（p019–020），坐了很久（p025），下车后爬楼梯上去（第26话 p025）。
# 这里的“地下”= L3 楼板底下、L2 屋顶之上的夹层（和 16 起飞的夹层跑道是同一种空间）。
#   起点站：L3 西南缘、养鱼场正下方，挂在 5 号基干塔旁边；站台西端伸出 L2 边缘，向西望出去是残阳、下面几百米是 L1 西部旧城（截图 25）。
#   线路：封闭的箱形隧道，吊在 L3 底面，一路向东；穿过 L3 天井（墓地/月光上空）时变成露天的桁架桥（“钻出来一段”），
#         再进隧道，终点站在 L3 东侧夹层，楼梯上到 L3 地面，旁边就是 26 人型旧兵器仓库。
# 西北的旧车场位置补成低矮的旧街区；没有南北干线（地面钢轨）。
PLACEHOLDER_OFF.add("25 列车站与轨道")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("train", (0.55, 0.57, 0.58, 1))
r25 = random.Random(2501)
c25 = lc("L3", "精修")
Z2, Z3 = Z["L2"], Z["L3"]
ZB3 = plate_bottom("L3")                                          # L3 底面（桁架下沿）
ZP = 472.0                                                        # 站台面
ZR = ZP - 1.4                                                     # 轨面（股道在站台下的槽里）
bPf, bRl, bTr, bTw, bSt, bTu, bK = (bmesh.new() for _ in range(7))   # 站台/结构 / 轨道 / 电车 / 车窗 / 钢构 / 隧道 / 暗部
X_E, X_W = -830.0, -1345.0                                        # 站台东端（楼梯）→ 西端（伸出 L2 边缘，挂在 5 号基干塔旁）
YP = 440.0                                                        # 岛式站台中线
TRK = [YP - 9.5, YP + 9.5, YP + 21]
T5 = Vector(TR["pos"][4])                                         # 5 号基干塔 (-1250, 350)
# ------------------------------------------------------------------ 线路（隧道 / 露天桥 / 终点）
TUBE = [(X_E, YP), (-560, 470), (-330, 532), (-300, 535)]          # 西段隧道
BRIDGE = [(-300, 535), (350, 545)]                                # 天井上空的露天桁架桥
TUBE2 = [(350, 545), (560, 450), (780, 320), (800, 305)]           # 东段隧道
T_E0, T_E1, TY = 800.0, 975.0, 305.0                               # 终点站
# L2 上挡路的高楼删掉（只删顶到轨道附近的）
def _near_line(x, y, pts, w):
    return any(seg_dist(x, y, a, b) < w for a, b in zip(pts, pts[1:]))
LINE = [(X_W, YP)] + TUBE + BRIDGE[1:] + TUBE2[1:] + [(T_E1, TY)]
n_cut = thin_scatter("L2", lambda cx, cy, z0, z1: not (z1 > ZR - 6 and _near_line(cx, cy, LINE, 40)), (-1400, 1050, 230, 620))
# ------------------------------------------------------------------ 起点站：结构平台（东段立在 L2 上，西段挂在 L3 底面 + 5 号基干塔上）
DK = ZR - 0.3                                                     # 结构平台面
def deck(x0, x1, y0, y1):
    add_box(bPf, ((x0 + x1) / 2, (y0 + y1) / 2, DK - 1.5), (abs(x1 - x0), y1 - y0, 3.0))
deck(X_W, X_E, YP - 24, YP + 32)
deck(X_E - 210, X_E, YP + 32, YP + 62)                            # 北侧车站楼下面
x_ = X_E - 10
while x_ > X_W:
    for yy in (YP - 20, YP + 28):
        if on_plate(x_, yy, "L2"):                                # 立在 L2 上的柱
            add_beam(bPf, (x_, yy, Z2), (x_, yy, DK - 3), 3.2)
        elif int(x_) % 72 < 36:                                   # 吊杆：挂到 L3 底面（隔一跨一对）
            add_beam(bSt, (x_, yy - 2, DK - 1), (x_, yy - 2, ZB3 + 2), 1.4)
    add_beam(bSt, (x_, YP - 24, DK - 3.5), (x_, YP + 32, DK - 3.5), 1.6, 2.2)   # 横梁
    x_ -= 36
for dx in (-30, 0, 30):                                           # 5 号基干塔伸出来的斜撑托架
    a = Vector((T5.x + dx, T5.y + 44, DK - 40)); b = Vector((T5.x + dx, YP - 24, DK - 3))
    add_beam(bSt, a, b, 2.2); add_beam(bSt, a, Vector((a.x, a.y + 2, DK - 3)), 1.6)
    add_box(bSt, (T5.x + dx, T5.y + 47, DK - 3), (6, 8, 4))
# 岛式站台
xm, L_ = (X_E + X_W) / 2 + 10, abs(X_E - X_W) - 20
add_box(bPf, (xm, YP, (ZR + ZP) / 2), (L_, 12, ZP - ZR))
for s_ in (-1, 1):
    add_box(bPf, (xm, YP + s_ * 5.7, ZP + 0.05), (L_, 0.6, 0.1))
add_box(bPf, (xm + 40, YP + 27, (ZR + ZP) / 2), (L_ - 80, 8, ZP - ZR))   # 北侧的窄站台
for k in range(15):                                               # 灯柱 + 站牌
    x_ = X_E - 30 - k * 32
    add_beam(bSt, (x_, YP, ZP), (x_, YP, ZP + 5.3), 0.18)
    add_box(bSt, (x_, YP, ZP + 5.4), (0.4, 2.4, 0.3))
    if k % 4 == 1:
        add_box(bSt, (x_ - 4, YP, ZP + 2.3), (2.6, 0.15, 1.0))
# 西端：车挡 + 栏杆，站台外就是悬空
for ty in TRK:
    add_box(bSt, (X_W + 2, ty, ZR + 1.0), (1.2, 3.0, 2.0))
    add_beam(bSt, (X_W + 7, ty, ZR + 0.4), (X_W + 2.5, ty, ZR + 1.6), 0.25)
add_beam(bSt, (X_W - 1, YP - 24, DK + 1.1), (X_W - 1, YP + 32, DK + 1.1), 0.08)
for k in range(15):
    add_beam(bSt, (X_W - 1, YP - 24 + k * 4, DK), (X_W - 1, YP - 24 + k * 4, DK + 1.1), 0.08)
# 股道：钢轨 + 枕木
for ty in TRK:
    for s_ in (-0.75, 0.75):
        add_beam(bRl, (X_E + 25, ty + s_, ZR + 0.15), (X_W + 3, ty + s_, ZR + 0.15), 0.15, 0.2)
    x_ = X_E + 23
    while x_ > X_W + 3:
        add_box(bRl, (x_, ty, ZR - 0.08), (0.35, 2.6, 0.2)); x_ -= 1.9
# 电车：北股三节（截图中右），远处另一列两节
def car(xc, yc, zc, L_=19.0, rz=0.0):
    cs, sn = math.cos(rz), math.sin(rz)
    def W(lx, ly, z):
        return (xc + lx * cs - ly * sn, yc + lx * sn + ly * cs, zc + z)
    add_box(bTr, W(0, 0, 2.6), (L_, 3.0, 3.6), rz); add_box(bTr, W(0, 0, 4.55), (L_ - 1.0, 2.6, 0.3), rz)
    for s_ in (-1, 1):
        add_box(bTw, W(0, s_ * 1.52, 3.2), (L_ - 3.0, 0.08, 1.1), rz)
    for dx in (-L_ / 4, L_ / 4):
        add_box(bTw, W(dx, -1.53, 2.2), (1.3, 0.08, 2.6), rz); add_box(bSt, W(dx * 1.5, 0, 0.55), (2.4, 2.2, 0.9), rz)
    add_beam(bSt, W(-2, 0, 4.7), W(0, 0, 6.2), 0.08); add_beam(bSt, W(2, 0, 4.7), W(0, 0, 6.2), 0.08)
    add_box(bSt, W(0, 0, 6.25), (0.2, 1.8, 0.1), rz)
for k in range(3):
    car(X_E - 60 - k * 20, TRK[1], ZR)
car(X_E - 210, TRK[2], ZR); car(X_E - 230, TRK[2], ZR)
for k in range(17):                                               # 架空线
    x_ = X_E - 10 - k * 30
    for ty in (TRK[1], TRK[2]):
        add_beam(bSt, (x_, ty + 2.2, ZR), (x_, ty + 2.2, ZR + 7.5), 0.25)
        add_beam(bSt, (x_, ty + 2.2, ZR + 7.2), (x_, ty - 1.0, ZR + 7.2), 0.15)
for ty in (TRK[1], TRK[2]):
    add_beam(bSt, (X_E - 10, ty, ZR + 6.6), (X_W + 10, ty, ZR + 6.6), 0.05)
# 站台框架（截图中右的格子状小构筑物）
FX, FY = X_E - 125, TRK[1] + 5
for i in range(3):
    for j in range(2):
        add_beam(bSt, (FX + i * 5, FY + j * 4, ZR), (FX + i * 5, FY + j * 4, ZR + 9), 0.35)
for zz in (3.0, 6.0, 9.0):
    add_box(bSt, (FX + 5, FY + 2, ZR + zz), (10.6, 4.6, 0.3 if zz == 9.0 else 0.15))
# 右前方的车站楼（暗）= 楼梯厅：从站台一直通到 L3 底面，穿过楼板，地面上是入口亭（A-5），出门往东 45 m 就是养鱼场的西门
SBx, SBy = -1000.0, YP + 46
add_box(bPf, (SBx, SBy, (DK + ZB3 + 4) / 2), (34, 18, ZB3 + 4 - DK)); add_box(bPf, (SBx, SBy - 10, DK + 5.2), (30, 3, 0.4))
for k in range(6):
    add_box(bTw, (SBx - 13 + k * 5.2, SBy - 9.05, DK + 11), (3, 0.1, 2.2))
add_box(bK, (SBx + 6, SBy - 9.1, DK + 3.2), (6, 0.3, 6.4))                              # 站台层的门（暗）
add_box(bPf, (SBx, SBy, Z3 + 3.5), (20, 16, 7)); add_box(bPf, (SBx, SBy, Z3 + 7.3), (23, 18, 0.6))
add_box(bK, (SBx + 10.05, SBy, Z3 + 2.6), (0.2, 6, 5.0))                                 # 地面入口（朝东）
# ------------------------------------------------------------------ 站场地面（减轻白模感）
# 结构平台上铺一层矩形铺装块：按段（30–70 m）整体抬高 0.15–1.1 m，块与块之间留缝，个别块缺失（露出下面的平台）、碎裂、翘起；
# 股道铺碎石道床（比两边的铺装低，股道像在槽里）；岛式站台面铺方砖，站台边加沿口；零星几样杂物。用独立随机数，不影响 r25 的序列。
p25 = random.Random(2503)
bPv, bPv2, bBl, bPx = (bmesh.new() for _ in range(4))             # 铺装块 / 深色铺装块 / 碎石道床 / 杂物
for ty in TRK:                                                    # 碎石道床：两条坡肩 + 中间的道床面，带零星的石堆
    add_box(bBl, ((X_E + 25 + X_W + 3) / 2, ty, DK + 0.08), (abs(X_E + 22 - X_W), 3.6, 0.16))
    for s_ in (-1, 1):
        add_beam(bBl, (X_E + 25, ty + s_ * 2.0, DK + 0.03), (X_W + 3, ty + s_ * 2.0, DK + 0.03), 0.6, 0.08)
    x_ = X_E + 20
    while x_ > X_W + 6:
        add_box(bBl, (x_, ty + p25.uniform(-1.8, 1.8), DK + 0.12), (p25.uniform(0.6, 1.6), p25.uniform(0.4, 1.0), p25.uniform(0.08, 0.2)), p25.uniform(0, 3))
        x_ -= p25.uniform(3, 9)
NPX = xm + 40 - (L_ - 80) / 2                                     # 北侧窄站台的西端
BANDS = [(YP - 23.5, TRK[0] - 2.4, X_W + 1, X_E), (TRK[1] + 2.7, TRK[2] - 2.4, X_W + 1, X_E),
         (TRK[2] + 2.6, YP + 31.6, X_W + 1, NPX - 1), (YP + 32.4, YP + 61.5, X_E - 209, X_E)]
AVOID = [(FX - 1.5, FX + 11.5, FY - 1.5, FY + 5.5), (SBx - 18, SBx + 18, SBy - 10, SBy + 10)]   # 站台框架、车站楼
def pave(x0, x1, y0, y1, z0, bm_):
    if any(not (x1 < a0 or x0 > a1 or y1 < b0 or y0 > b1) for a0, a1, b0, b1 in AVOID):
        return
    r_ = p25.random()
    if r_ < 0.06:
        return                                                    # 缺块：露出下面的平台
    xc, yc, w_, d_ = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if r_ < 0.13 and w_ > 4:                                      # 碎成几块，略有高低和歪斜
        n_ = p25.randint(2, 4); xs = sorted([x0] + [p25.uniform(x0 + 1, x1 - 1) for _ in range(n_ - 1)] + [x1])
        for a_, b_ in zip(xs, xs[1:]):
            dz = p25.uniform(-0.12, 0.1); h_ = z0 - DK + dz
            if h_ > 0.05 and b_ - a_ > 0.6:
                add_box(bm_, ((a_ + b_) / 2, yc + p25.uniform(-0.2, 0.2), DK + h_ / 2), (b_ - a_ - 0.25, d_ - p25.uniform(0, 0.6), h_), p25.uniform(-0.05, 0.05))
        return
    h_ = z0 - DK + p25.uniform(-0.04, 0.05)
    if r_ < 0.17:                                                 # 一角翘起的块
        v_ = []
        for (sx_, sy_) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            for zz in (DK, DK + h_ + (0.35 if (sx_, sy_) == (1, 1) else 0.0)):
                v_.append(bm_.verts.new((xc + sx_ * w_ / 2, yc + sy_ * d_ / 2, zz)))
        for f_ in ((0, 6, 4, 2), (1, 3, 5, 7), (0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (6, 0, 1, 7)):
            bm_.faces.new([v_[i] for i in f_])
        return
    add_box(bm_, (xc, yc, DK + h_ / 2), (w_, d_, h_))
for (y0, y1, xa, xb) in BANDS:
    if y1 - y0 < 2:
        continue
    rows = 1 if y1 - y0 < 9 else 2
    x_ = xa
    while x_ < xb - 1:
        seg = min(p25.uniform(30, 70), xb - x_); lvl = DK + p25.choice((0.15, 0.25, 0.4, 0.6, 0.85, 1.1))   # 这一段整体的高度
        dark = p25.random() < 0.3
        xe = x_ + seg
        while x_ < xe - 0.5:
            bw = min(p25.uniform(6, 16), xe - x_)
            ycuts = [y0] + ([p25.uniform(y0 + 3, y1 - 3)] if rows == 2 else []) + [y1]
            for ya, yb in zip(ycuts, ycuts[1:]):
                pave(x_ + 0.15, x_ + bw - 0.15, ya + 0.15, yb - 0.15, lvl, bPv2 if (dark or p25.random() < 0.12) else bPv)
            x_ += bw
        if lvl > DK + 0.5 and xe < xb - 1:                            # 高差大的段落，端头补两级台阶
            for k in range(2):
                add_box(bPv, (xe + 0.6 + k * 1.0, (y0 + y1) / 2, DK + (lvl - DK) * (2 - k) / 6), (1.0, y1 - y0 - 0.6, (lvl - DK) * (2 - k) / 3))
# 岛式站台：方砖（4×3 m，缝 0.12 m，零星高低、缺砖）+ 站台沿口
x_ = X_E - 2
while x_ > xm - L_ / 2 + 2:
    for yy in (YP - 4.5, YP - 1.5, YP + 1.5, YP + 4.5):
        if p25.random() < 0.03:
            continue
        add_box(bPv if p25.random() < 0.8 else bPv2, (x_ - 2, yy, ZP + 0.03 + p25.uniform(-0.02, 0.03)), (3.88, 2.88, 0.08))
    x_ -= 4
for s_ in (-1, 1):
    add_box(bPf, (xm, YP + s_ * 6.05, ZP - 0.08), (L_, 0.5, 0.3))                    # 沿口：比站台面略宽，挑出一点
    add_box(bPf, (xm + 40, YP + 27 + s_ * 4.05, ZP - 0.08), (L_ - 80, 0.5, 0.3))
# 杂物：长椅残骸、纸箱、垃圾桶、倒下的站牌、散落的纸
for k in range(14):
    x_ = X_E - p25.uniform(15, 260); yy = YP + p25.uniform(-4.5, 4.5); kind = k % 5
    if kind == 0:                                                 # 长椅（一条腿断了，斜着）
        tl = p25.uniform(-0.15, 0.15)
        add_box(bPx, (x_, yy, ZP + 0.45), (1.8, 0.45, 0.06), tl); add_box(bPx, (x_, yy + 0.2, ZP + 0.75), (1.8, 0.05, 0.45), tl)
        add_box(bPx, (x_ - 0.8, yy, ZP + 0.22), (0.06, 0.4, 0.45)); add_box(bPx, (x_ + 0.85, yy - 0.3, ZP + 0.04), (0.06, 0.45, 0.08), 1.2)
    elif kind == 1:                                               # 纸箱堆
        for j in range(p25.randint(1, 3)):
            add_box(bPx, (x_ + p25.uniform(-0.4, 0.4), yy + p25.uniform(-0.3, 0.3), ZP + 0.2 + j * 0.38), (0.6, 0.45, 0.38), p25.uniform(0, 1.5))
    elif kind == 2:                                               # 垃圾桶
        add_cyl(bPx, (x_, yy, ZP), (x_, yy, ZP + 0.85), 0.3, seg=12)
    elif kind == 3:                                               # 倒下的站牌
        add_box(bPx, (x_, yy, ZP + 0.1), (2.4, 0.9, 0.08), p25.uniform(0, 3)); add_beam(bPx, (x_ + 1.2, yy, ZP + 0.05), (x_ + 2.6, yy + 0.4, ZP + 0.05), 0.08)
    else:                                                         # 散落的纸
        for j in range(5):
            add_box(bPx, (x_ + p25.uniform(-1.5, 1.5), yy + p25.uniform(-1, 1), ZP + 0.09), (0.3, 0.21, 0.01), p25.uniform(0, 3))
COL.setdefault("pave25", (0.60, 0.59, 0.56, 1)); COL.setdefault("pave25b", (0.47, 0.46, 0.44, 1))
mk("25 站场铺装", bPv, c25, COL["pave25"]); mk("25 站场铺装（深）", bPv2, c25, COL["pave25b"])
mk("25 道床碎石", bBl, c25, (0.40, 0.38, 0.36, 1)); mk("25 站台杂物", bPx, c25, (0.42, 0.40, 0.37, 1))
# ------------------------------------------------------------------ 隧道：吊在 L3 底面的封闭箱形隧道（“地下”）
TW, TH = 13.0, 11.0
def tube(pts):
    for a_, b_ in zip(pts, pts[1:]):
        A_, B_ = Vector((a_[0], a_[1], ZR + TH / 2 - 1.2)), Vector((b_[0], b_[1], ZR + TH / 2 - 1.2))
        add_beam(bTu, A_, B_, TW, TH)
        d_ = (B_ - A_); n_ = int(d_.length // 40)
        for k in range(1, n_ + 1):                                # 吊杆 + 外加劲肋
            q = A_ + d_ * (k / (n_ + 1)); nn = Vector((-d_.y, d_.x, 0)).normalized()
            add_beam(bTu, q - d_.normalized() * 0.6, q + d_.normalized() * 0.6, TW + 1.2, TH + 1.2)
            for s_ in (-1, 1):
                p_ = q + nn * s_ * (TW / 2 - 1)
                add_beam(bSt, (p_.x, p_.y, q.z + TH / 2), (p_.x, p_.y, ZB3 + 1), 0.7)
tube(TUBE); tube(TUBE2)
# ------------------------------------------------------------------ 天井上空：露天的下承式桁架桥（钻出来的那一段），桥墩立在 L2 上
A_, B_ = Vector((BRIDGE[0][0], BRIDGE[0][1], ZR)), Vector((BRIDGE[1][0], BRIDGE[1][1], ZR))
d_ = (B_ - A_); dn = d_.normalized(); nn = Vector((-dn.y, dn.x, 0))
add_beam(bPf, A_ - Vector((0, 0, 1.0)), B_ - Vector((0, 0, 1.0)), 11, 1.8)                 # 桥面
for s_ in (-1, 1):
    lattice_girder(bSt, A_ + nn * s_ * 5.8, B_ + nn * s_ * 5.8, h=7.0, wd=0.8, w=0.45, wb=0.25)
    for g in (-0.75, 0.75):
        add_beam(bRl, A_ + nn * (s_ * 2.3 + g) + Vector((0, 0, 0.15)), B_ + nn * (s_ * 2.3 + g) + Vector((0, 0, 0.15)), 0.15, 0.2)
n_ = int(d_.length // 12)
for k in range(n_ + 1):                                           # 上弦横撑
    q = A_ + d_ * (k / n_)
    add_beam(bSt, q - nn * 5.8 + Vector((0, 0, 7)), q + nn * 5.8 + Vector((0, 0, 7)), 0.3)
n_ = int(d_.length // 110)
for k in range(1, n_ + 1):                                        # 桥墩（立在 L2 上，避开墓地的黑墙）
    q = A_ + d_ * (k / (n_ + 1))
    for s_ in (-1, 1):
        add_beam(bPf, (q.x + nn.x * s_ * 4, q.y + nn.y * s_ * 4, Z2), (q.x + nn.x * s_ * 4, q.y + nn.y * s_ * 4, ZR - 2), 3.0)
    add_beam(bPf, q - nn * 7 + Vector((0, 0, -3)), q + nn * 7 + Vector((0, 0, -3)), 2.5, 2.5)
n_ = int(d_.length // 40)
for k in range(n_ + 1):                                           # 沿桥的信号灯（“看到灯光”）
    q = A_ + d_ * (k / n_) + nn * 6.6
    add_beam(bSt, q, q + Vector((0, 0, 4.5)), 0.15); add_box(bK, q + Vector((0, 0, 4.7)), (0.5, 0.5, 0.9))
for P_ in (A_, B_):                                               # 隧道口的门框
    add_beam(bPf, P_ - nn * 7.5 + Vector((0, 0, TH - 1.2)), P_ + nn * 7.5 + Vector((0, 0, TH - 1.2)), 2.0, 2.0)
    for s_ in (-1, 1):
        add_beam(bPf, P_ + nn * s_ * 7.5 + Vector((0, 0, -1)), P_ + nn * s_ * 7.5 + Vector((0, 0, ZB3 - ZR + 1)), 2.0)
# ------------------------------------------------------------------ 终点站（东）：短站台 + 楼梯塔上到 L3 地面（第26话开头爬楼梯）
add_box(bPf, ((T_E0 + T_E1) / 2, TY, DK - 1.5), (T_E1 - T_E0, 40, 3.0))
add_box(bPf, ((T_E0 + T_E1) / 2 + 5, TY, (ZR + ZP) / 2), (T_E1 - T_E0 - 30, 9, ZP - ZR))
for x_ in range(int(T_E0) + 10, int(T_E1), 36):
    for yy in (TY - 16, TY + 16):
        add_beam(bPf, (x_, yy, Z2), (x_, yy, DK - 3), 3.0)
for ty in (TY - 7.5, TY + 7.5):
    for s_ in (-0.75, 0.75):
        add_beam(bRl, (T_E0, ty + s_, ZR + 0.15), (T_E1 - 18, ty + s_, ZR + 0.15), 0.15, 0.2)
    add_box(bSt, (T_E1 - 17, ty, ZR + 1.0), (1.2, 3.0, 2.0))
def freight_car(xc, yc, zc, L_=19.0):
    """货车厢（第4卷 p006：车从大门开进车厢）：内宽 2.9 m，两侧各两扇 4 m 推拉门（站台一侧开着），履带摩托能开进去顺着车厢停"""
    add_box(bTr, (xc, yc, zc + 2.6), (L_, 3.2, 3.6)); add_box(bTr, (xc, yc, zc + 4.55), (L_ - 1.0, 2.8, 0.3))
    for s_ in (-1, 1):
        add_box(bTw, (xc, yc + s_ * 1.62, zc + 2.4), (4.0, 0.08, 2.9))                        # 门洞（暗）
        add_box(bTr, (xc + (4.1 if s_ < 0 else 0), yc + s_ * 1.7, zc + 2.4), (4.0, 0.1, 3.0))  # 门扇：站台一侧推开
    for dx in (-L_ / 3, L_ / 3):
        add_box(bSt, (xc + dx, yc, zc + 0.55), (2.4, 2.2, 0.9))
freight_car(T_E1 - 60, TY + 7.5, ZR); car(T_E1 - 80, TY + 7.5, ZR)              # 它们坐来的那列车（前一节是货车厢）
# ------------------------------------------------------------------ 西北旧车场的位置：补成低矮的旧街区，边缘渐稀
OLDY = [z_ for z_ in S["zones"] if z_["name"].startswith("基底列车站")][0]
OLDP = OLDY.get("layout_poly", OLDY["poly"])
ox0, ox1, oy0, oy1 = poly_bounds(OLDP)
FBOX = (min(ox0, -1500), max(ox1, -860), min(oy0, 1040), max(oy1, 1140))     # 旧车场股道带一起补
FP = scatter_footprints("L3", FBOX)
bF1, bF2, bFw = bmesh.new(), bmesh.new(), bmesh.new()
fr_ = random.Random(2502); nf = 0
xx = FBOX[0] + 14
while xx < FBOX[1] - 8:
    yy = FBOX[2] + 14
    while yy < FBOX[3] - 8:
        px, py = xx + fr_.uniform(-4, 4), yy + fr_.uniform(-4, 4); yy += fr_.uniform(24, 32)
        w_, d_ = fr_.uniform(10, 20), fr_.uniform(10, 18); hm = max(w_, d_) / 2 + 3
        if not on_plate(px, py, "L3") or not on_plate(px + hm, py + hm, "L3") or not on_plate(px - hm, py - hm, "L3"):
            continue
        if any(b[0] - hm < px < b[1] + hm and b[2] - hm < py < b[3] + hm for b in FP):
            continue
        if any(math.hypot(px - CHN[n]["pos"][0], py - CHN[n]["pos"][1]) < 40 for n in (35, 36, 37, 38, 39)):
            continue
        if any(math.hypot(px - p_["pos"][0], py - p_["pos"][1]) < p_["w"] + 12 for p_ in S["extra_pillars"]["list"]):
            continue
        if fr_.random() < 0.25:
            continue
        h_ = fr_.uniform(9, 30)
        building(bF1 if fr_.random() < .6 else bF2, bF2, bFw, (px, py, Z3 + h_ / 2), (w_, d_, h_), fr_.uniform(-0.1, 0.1), "apt" if h_ > 14 else "shed", LOD("L3", px, py))
        nf += 1
    xx += fr_.uniform(24, 32)
print("   25 train: scatter cut", n_cut, "old yard fill", nf)
mk("25 车站与桥墩", bPf, c25, COL["concrete"]); mk("25 股道", bRl, c25, COL["steel"]); mk("25 电车", bTr, c25, COL["train"])
mk("25 车窗与暗部", bTw, c25, COL["black"]); mk("25 钢构与吊杆", bSt, c25, COL["steel"]); mk("25 地下隧道", bTu, c25, COL["under"])
mk("25 门洞与信号灯", bK, c25, COL["black"])
mk("25 旧车场补楼", bF1, lc("L3", "精修"), COL["bld"]); mk("25 旧车场补楼2", bF2, lc("L3", "精修"), COL["bld2"]); mk("25 旧车场补楼_窗", bFw, lc("L3", "精修"), COL["win"])
