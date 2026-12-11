# -*- coding: utf-8 -*-
# 14–16 空军基地主体（精度要求低；第2卷 p113–160，考证 Q4）。没有截图。
#   p113–116：露天的大片平地上林立着断掉的钢柱（停机坪）；“这里以前据说是空军基地”。
#   p129–132、p148–149：飞机在带钢屋架的大跨度机库里组装。机库在 L3 楼板下。
#   p152–156：有顶的黑暗长廊跑道（两侧灯）；两人在有大窗的观察室里看起飞。
# 替换占位“14-16 空军基地”（停机坪、机库、跑道长廊）；“16 夹层杂物”（跑道末段的夹层）不动。
PLACEHOLDER_OFF.add("14-16 空军基地")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
r14 = random.Random(1401)
c14 = lc("L2", "精修")
bA, bC, bH, bS, bK, bG = (bmesh.new() for _ in range(6))      # 停机坪 / 断钢柱 / 机库与长廊 / 钢构 / 暗部 / 窗（玻璃）
AB = S["airbase"]
x, y, z = P(14)
hx0, hx1, hy0, hy1 = AB["hangar"]; ry = AB["runway_y"]; cx0, cx1 = AB["corridor_x"]; ix0, ix1 = AB["interlayer_x"]
ceil_ = plate_bottom("L3")
# ------------------------------------------------------------------ 停机坪：混凝土面 + 分格缝 + 标线
AX0, AX1, AY0, AY1 = x - 210, x + 90, y - 190, y + 190
add_box(bA, ((AX0 + AX1) / 2, (AY0 + AY1) / 2, z + 0.5), (AX1 - AX0, AY1 - AY0, 1.0))
for k in range(int((AX1 - AX0) // 25) + 1):
    add_box(bK, (AX0 + k * 25, (AY0 + AY1) / 2, z + 1.02), (0.3, AY1 - AY0, 0.05))
for k in range(int((AY1 - AY0) // 25) + 1):
    add_box(bK, ((AX0 + AX1) / 2, AY0 + k * 25, z + 1.02), (AX1 - AX0, 0.3, 0.05))
for k in range(5):                                                                     # 滑行道中线（断续）
    add_box(bS, (x - 40, AY0 + 30 + k * 70, z + 1.04), (2.0, 40, 0.05))
# 断钢柱林（p113–116）：规则柱网，大多断在不同高度，个别歪斜、带着残梁头；中间留出一条滑行道
for gx in range(int(AX0) + 15, int(AX1), 30):
    for gy in range(int(AY0) + 15, int(AY1), 30):
        if abs(gx - (x - 40)) < 26 or r14.random() < 0.18:
            continue
        h_ = r14.choice((r14.uniform(3, 12), r14.uniform(12, 30), r14.uniform(30, 55)))
        lean = Vector((r14.uniform(-1, 1), r14.uniform(-1, 1), 0)) * (r14.uniform(2, 8) if r14.random() < 0.15 else 0)
        top = Vector((gx, gy, z + h_)) + lean
        add_beam(bC, (gx, gy, z + 1), top, r14.uniform(1.2, 2.2))
        if h_ > 20 and r14.random() < 0.5:                                             # 残梁头
            a_ = r14.choice((0, 1.5708)); L_ = r14.uniform(3, 9)
            add_beam(bC, top - Vector((0, 0, 1.5)), top - Vector((0, 0, 1.5)) + Vector((math.cos(a_), math.sin(a_), 0)) * L_, 0.9, 1.4)
for k in range(10):                                                                    # 散落的钢梁、油桶
    q = Vector((r14.uniform(AX0, AX1), r14.uniform(AY0, AY1), z + 1.4)); a_ = r14.uniform(0, 3.14)
    if r14.random() < 0.6:
        add_beam(bC, q, q + Vector((math.cos(a_), math.sin(a_), 0)) * r14.uniform(6, 18), 0.9, 1.2)
    else:
        for j in range(r14.randint(2, 5)):
            add_cyl(bS, (q.x + j * 1.3, q.y, z + 1), (q.x + j * 1.3, q.y, z + 2.3), 0.5, seg=10)
# ------------------------------------------------------------------ 机库（L3 楼板下）：四面墙 + 南面大门 + 钢屋架
HH = min(110, ceil_ - z - 10)
hxm, hym = (hx0 + hx1) / 2, (hy0 + hy1) / 2
WT = 3.0
add_box(bH, (hxm, hy1 - WT / 2, z + HH / 2), (hx1 - hx0, WT, HH))                       # 北墙
for xx in (hx0 + WT / 2, hx1 - WT / 2):
    add_box(bH, (xx, hym, z + HH / 2), (WT, hy1 - hy0, HH))
DOOR_H = 34
add_box(bH, (hxm, hy0 + WT / 2, z + DOOR_H + (HH - DOOR_H) / 2), (hx1 - hx0, WT, HH - DOOR_H))   # 南面门楣
for k in range(5):                                                                     # 门之间的门垛
    add_box(bH, (hx0 + k * (hx1 - hx0) / 4, hy0 + WT / 2, z + DOOR_H / 2), (6, WT + 1, DOOR_H))
for k in range(4):                                                                     # 推拉门：一扇半开、其余关着（暗）
    if k != 1:
        add_box(bK, (hx0 + (k + 0.5) * (hx1 - hx0) / 4, hy0 + 1, z + DOOR_H / 2), ((hx1 - hx0) / 4 - 6, 1.0, DOOR_H))
add_box(bH, (hxm, hym, z + HH + 1), (hx1 - hx0, hy1 - hy0, 2))                         # 屋面
for k in range(1, 8):                                                                  # 钢屋架（Warren 桁架，跨南北）
    xx = hx0 + k * (hx1 - hx0) / 8
    lattice_girder(bS, (xx, hy0 + 3, z + HH - 14), (xx, hy1 - 3, z + HH - 14), h=12, wd=1.0, w=0.6, wb=0.35)
for k in range(1, 6):                                                                  # 檩条
    yy = hy0 + k * (hy1 - hy0) / 6
    add_beam(bS, (hx0 + 3, yy, z + HH - 2.5), (hx1 - 3, yy, z + HH - 2.5), 0.6, 1.0)
for k in range(3):                                                                     # 吊车梁 + 吊钩
    yy = hy0 + 40 + k * 45
    add_beam(bS, (hx0 + 3, yy, z + HH - 22), (hx1 - 3, yy, z + HH - 22), 1.2, 2.0)
    add_beam(bS, (hxm - 30 + k * 30, yy, z + HH - 22), (hxm - 30 + k * 30, yy, z + HH - 40), 0.08)
# 机库里：组装架、零件箱（石井的飞机已经飞走了，只剩架子）
add_scaffold(bS, (hxm, hym, z), 30, 16, 12, step=3, w=0.25)
for k in range(8):
    add_box(bS, (r14.uniform(hx0 + 15, hx1 - 15), r14.uniform(hy0 + 20, hy1 - 15), z + 1.2), (r14.uniform(3, 8), r14.uniform(2, 5), 2.4), r14.uniform(0, 3))
# ------------------------------------------------------------------ 跑道长廊：有顶、两侧墙带壁柱，顶上隔一段留天窗缝；墙内侧一排灯
cl = cx1 - cx0
for s_ in (-1, 1):
    add_box(bH, ((cx0 + cx1) / 2, ry + s_ * 18, z + 9), (cl, 2, 18))
    for xx in range(int(cx0), int(cx1) + 1, 15):
        add_box(bH, (xx, ry + s_ * 19.5, z + 9), (2.5, 2.5, 18))
x_ = cx0
while x_ < cx1:
    L_ = min(36, cx1 - x_)
    add_box(bH, (x_ + L_ / 2 - 2, ry, z + 18.5), (L_ - 4, 40, 1.4)); x_ += 40
add_box(bA, ((cx0 + ix1) / 2, ry, z + 0.6), (ix1 - cx0, 32, 1.2))                       # 跑道面（通到东缘）
for xx in range(int(cx0) + 10, int(ix1), 18):
    for s_ in (-1, 1):
        add_box(bG, (xx, ry + s_ * 14, z + 1.5), (1.5, 1.5, 1.5))                          # 跑道灯
        if xx <= cx1 - 2:                                                               # 墙上的灯只在长廊里（长廊外面没有墙）
            add_box(bG, (xx, ry + s_ * 16.8, z + 12), (1.0, 0.4, 0.8))                     # 墙上的灯
# 观察室（p156、p160）：长廊北侧、机库南面的两层小楼，朝跑道一面是大玻璃窗
OX, OY = cx0 + 120, ry + 32
add_box(bH, (OX, OY, z + 11), (40, 18, 22))
add_box(bG, (OX, OY - 9.1, z + 15), (34, 0.3, 7))
add_box(bH, (OX, OY - 9.6, z + 11.2), (36, 1.2, 0.6))
add_beam(bS, (OX - 20, OY - 10, z + 18.5), (OX + 20, OY - 10, z + 18.5), 0.3, 1.0)
# 长廊西口外：拖车、加油车残骸
for k in range(3):
    add_box(bS, (cx0 - 25 - k * 14, ry + r14.uniform(-10, 10), z + 2.2), (9, 3.4, 3.2), r14.uniform(-0.3, 0.3))
mk("14 停机坪与跑道面", bA, c14, COL["concrete"]); mk("14 停机坪断钢柱", bC, c14, COL["steel"]); mk("14 机库与跑道长廊", bH, c14, COL["concrete"])
mk("14 机库钢屋架与杂物", bS, c14, COL["steel"]); mk("14 暗部与标线", bK, c14, COL["black"]); mk("14 灯与观察窗", bG, c14, COL["win"])
