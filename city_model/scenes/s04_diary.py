# -*- coding: utf-8 -*-
# 04 日记（出仓库后）：雪地台地上的单层仓库 + 格构龙门架；台地西缘就是第6话沟壑的东沿（截图 04；第1卷 p064–081）
# 原作 p065：低坡双坡顶仓库，半埋在雪里，侧墙上有一排高窗、山墙上有卷帘门；四角立格构柱，柱顶格构梁跨过屋顶（行车/龙门架）。
# p077：雪原上的仓库，背后是中高层楼群，右上方是上一层楼板的底面和落下来的巨柱。
# 仓库在 [-540,-990]（放在更东边的 [-100,-930] 向西北看会正对 05 南墙，拍不出截图里“左边天空、右边楼板悬挑”的构图）。
PLACEHOLDER_OFF.add("04 仓库")
COL.setdefault("whouse", (0.78, 0.72, 0.56, 1))     # 仓库墙（截图里是土黄色）
COL.setdefault("roof", (0.86, 0.86, 0.86, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
rr = random.Random(404)
L1z = Z["L1"]
WX, WY = P(4)[0], P(4)[1]
TZ = L1z + 42.0                      # 台地顶标高（压在旧城上的人工地盘，比周边加建楼块略高）
YAWW = math.radians(50)              # 仓库长轴方向（卷帘门山墙朝西南，机位能同时看到山墙和长边）
reserve("04仓库与台地", "L1", [[-580, -1100], [-440, -1100], [-440, -962], [-580, -962]], 40)

def W(lx, ly, z):
    c, s = math.cos(YAWW), math.sin(YAWW)
    return (WX + lx * c - ly * s, WY + lx * s + ly * c, z)

# ------------------------------------------------------------------ 台地（1.5 m 楼板 + 柱；西缘断裂，露出梁头和钢筋，下面是旧城地面）
bt, bs = bmesh.new(), bmesh.new()
EDGE = [(-560, -962), (-548, -990), (-553, -1020), (-536, -1045), (-515, -1068), (-500, -1088), (-494, -1100)]   # 西缘（北→南）
tp = [(-446, -1100), (-446, -962)] + EDGE
extrude_poly(bt, tp, TZ - 1.5, TZ)
extrude_poly(bt, [(-446, -1100), (-446, -962)] + [(x_ + 12, y_) for x_, y_ in EDGE], L1z, TZ - 1.5)          # 内部实心（退 12 m）
for (ax, ay), (bx, by) in zip(EDGE, EDGE[1:]):
    n = max(2, int(math.hypot(bx - ax, by - ay) / 4))
    for k in range(n):
        t = k / n; x_, y_ = ax + (bx - ax) * t, ay + (by - ay) * t
        ln = rr.uniform(1.5, 6)
        add_beam(bs, (x_ + 1, y_, TZ - 1.2), (x_ - ln, y_ + rr.uniform(-1, 1), TZ - 1.2 - rr.uniform(0, ln * 0.7)), 0.5, 0.8)
        for j in range(2):
            add_beam(bs, (x_, y_ + j - 0.5, TZ - 0.4), (x_ - rr.uniform(1, 3), y_ + j - 0.5 + rr.uniform(-.5, .5), TZ - rr.uniform(1, 4)), 0.07)
    for k in range(n // 2):                                               # 边缘下的柱（个别歪斜）
        t = (k + 0.5) / (n // 2 or 1); x_, y_ = ax + (bx - ax) * t + 4, ay + (by - ay) * t
        add_beam(bt, (x_ + rr.uniform(-1.5, 1.5), y_, L1z), (x_, y_, TZ - 1.5), 0.9)
for k in range(7):                                                       # 断落在下面的楼板块
    x_, y_ = -560 + k * 5 - rr.uniform(4, 14), -975 - k * 18
    add_box(bt, (x_, y_, L1z + rr.uniform(0.5, 2.5)), (rr.uniform(4, 9), rr.uniform(4, 8), 1.3), rr.uniform(0, 3))
mk("04 台地", bt, lc("L1", "精修"), COL["concrete"]); mk("04 台地断边钢筋", bs, lc("L1", "精修"), COL["steel"])

# ------------------------------------------------------------------ 仓库：长 44（局部 x）、宽 24、檐高 9、脊高 12.5
bw, bk, br_, bwin = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
LN, WD, EH, RH = 44.0, 24.0, 9.0, 12.5
z0 = TZ
add_box(bw, W(0, 0, z0 + EH / 2), (LN, WD, EH), YAWW)
for sx in (-1, 1):                                                       # 山墙三角
    x_ = sx * LN / 2
    vs = [bw.verts.new(W(x_, -WD / 2, z0 + EH)), bw.verts.new(W(x_, WD / 2, z0 + EH)), bw.verts.new(W(x_, 0, z0 + RH))]
    bw.faces.new(vs if sx > 0 else vs[::-1])
for sy in (-1, 1):                                                       # 屋面（两坡，带挑檐）
    p = [W(-LN / 2 - 0.8, sy * (WD / 2 + 0.8), z0 + EH - 0.3), W(LN / 2 + 0.8, sy * (WD / 2 + 0.8), z0 + EH - 0.3),
         W(LN / 2 + 0.8, 0, z0 + RH), W(-LN / 2 - 0.8, 0, z0 + RH)]
    vs = [br_.verts.new(v) for v in p] + [br_.verts.new((v[0], v[1], v[2] + 0.35)) for v in p]
    for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        br_.faces.new([vs[i] for i in q])
add_box(br_, W(6, 0, z0 + RH + 0.6), (3, 3, 1.2), YAWW)                  # 屋顶通风口（p065 屋面上的黑方块）
for sy in (-1, 1):                                                       # 侧墙高窗带
    for k in range(9):
        add_box(bwin, W(-LN / 2 + 5 + k * 4.2, sy * (WD / 2 + 0.05), z0 + EH - 2.0), (2.6, 0.3, 1.4), YAWW)
add_box(bwin, W(-LN / 2 - 0.05, -2, z0 + 3), (0.3, 7, 6), YAWW)          # 山墙卷帘门（西南面）
add_box(bk, W(-LN / 2 - 0.3, -2, z0 + 6.4), (0.4, 7.6, 0.6), YAWW)        # 卷帘箱
add_box(bk, W(-LN / 2 - 0.15, -1, z0 + EH + 1.2), (0.2, 6, 1.2), YAWW)    # 山墙招牌
add_box(bwin, W(-LN / 2 - 0.05, 7, z0 + 1.2), (0.3, 1.2, 2.2), YAWW)      # 小门
for sx in (-1, 1):                                                       # 墙面竖肋
    for k in range(12):
        add_box(bk, W(-LN / 2 + 2 + k * 3.6, sx * (WD / 2 + 0.12), z0 + EH / 2), (0.2, 0.25, EH), YAWW)

# 龙门架：四角格构柱（1.4 m 方，高 17）+ 两端横跨屋顶的格构梁 + 两侧纵向轨道梁
# 格构柱/格构梁用 s00_util 里的 lattice_col / lattice_girder
bg = bmesh.new()
GH = 17.0
cols = [(sx * (LN / 2 + 2.5), sy * (WD / 2 + 2.5)) for sx in (-1, 1) for sy in (-1, 1)]
for lx, ly in cols:
    lattice_col(bg, W(lx, ly, z0), GH)
for sx in (-1, 1):
    lattice_girder(bg, W(sx * (LN / 2 + 2.5), -(WD / 2 + 2.5), z0 + GH), W(sx * (LN / 2 + 2.5), WD / 2 + 2.5, z0 + GH))
for sy in (-1, 1):
    lattice_girder(bg, W(-(LN / 2 + 2.5), sy * (WD / 2 + 2.5), z0 + GH - 2.2), W(LN / 2 + 2.5, sy * (WD / 2 + 2.5), z0 + GH - 2.2), h=1.2, wd=0.8)
add_box(bg, W(10, 0, z0 + GH - 0.8), (3, WD + 5, 1.6), YAWW)              # 行车桥架（停在中段）
add_box(bg, W(10, 4, z0 + GH - 2.4), (2.4, 2.4, 1.8), YAWW)               # 小车
add_beam(bg, W(10, 4, z0 + GH - 3.3), W(10, 4, z0 + EH + 6), 0.06)        # 吊钩钢索

# ------------------------------------------------------------------ 前景小棚（截图下方）+ 台地上的杂物
bh = bmesh.new()
for (cx, cy, w_, d_, h_, a_) in ((-488, -1062, 7, 5, 3.2, 0.9), (-470, -1050, 4, 3, 2.6, 0.5)):   # 截图下方的小棚（世界坐标，机位前方）
    add_box(bh, (cx, cy, z0 + h_ / 2), (w_, d_, h_), a_)
    add_gable(bh, (cx, cy, z0 + h_), w_ + 0.6, d_ + 0.6, 1.2, a_)
    add_box(bwin, (cx - (w_ / 2 + 0.05) * math.cos(a_), cy - (w_ / 2 + 0.05) * math.sin(a_), z0 + 1), (0.2, 1, 2), a_)
for _ in range(16):
    cx, cy = rr.uniform(-520, -455), rr.uniform(-1080, -1020)
    add_box(bh, (cx, cy, z0 + 0.5), (rr.uniform(0.8, 3), rr.uniform(0.8, 2), rr.uniform(0.6, 1.4)), rr.uniform(0, 3))
for k in range(5):                                                       # 一排路灯杆/电线杆
    x_, y_, _ = W(-20 + k * 16, -WD / 2 - 14, 0)
    add_beam(bh, (x_, y_, z0), (x_, y_, z0 + 8), 0.25); add_beam(bh, (x_, y_ - 1, z0 + 7.6), (x_, y_ + 1, z0 + 7.6), 0.12)
mk("04 仓库", bw, lc("L1", "精修"), COL["whouse"]); mk("04 仓库_屋面", br_, lc("L1", "精修"), COL["roof"])
mk("04 仓库_门窗", bwin, lc("L1", "精修"), COL["black"]); mk("04 仓库_墙肋招牌", bk, lc("L1", "精修"), COL["bld2"])
mk("04 龙门架", bg, lc("L1", "精修"), COL["steel"]); mk("04 小棚与杂物", bh, lc("L1", "精修"), COL["bld"])
