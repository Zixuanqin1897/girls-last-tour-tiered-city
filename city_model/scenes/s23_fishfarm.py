# -*- coding: utf-8 -*-
# 23–24 养鱼场（精度要求低；第3卷 p121–152，考证 Q3c）。没有截图。
#   有圆形天窗的巨大室内厂房（p122），里面一排排方形大水槽（p131），最大的水槽下面有可以步行的玻璃隧道（p129）；
#   “这座设施里一共有152个水槽，但正在使用的只有5个”（p130）。上层来的引水管进来，排水管出去（排水链路，洗衣那条鱼就是从这里来的）。
#   积水只做在洗衣排水池和养鱼场。这里的水槽里有水（水面单独成物体，以后单独渲染）。
# 替换占位“23-24 养鱼场”。西墙开门，出门往西就是地下车站（25）的楼梯厅。
PLACEHOLDER_OFF.add("23-24 养鱼场")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
COL.setdefault("glass", (0.55, 0.62, 0.66, 1))
r23 = random.Random(2301)
c23 = lc("L3", "精修")
bWl, bTk, bWa, bS, bK, bG = (bmesh.new() for _ in range(6))     # 墙体 / 水槽 / 水面 / 钢构与管 / 暗部 / 玻璃
z = Z["L3"]
FX0, FX1, FY0, FY1, FH = -955.0, -685.0, 282.0, 518.0, 42.0
WT = 3.0
# ------------------------------------------------------------------ 外墙：壁柱 + 西墙大门 + 东墙小门 + 沿墙的管
for (cx, cy, w_, d_) in (((FX0 + FX1) / 2, FY0 + WT / 2, FX1 - FX0, WT), ((FX0 + FX1) / 2, FY1 - WT / 2, FX1 - FX0, WT), (FX1 - WT / 2, (FY0 + FY1) / 2, WT, FY1 - FY0)):
    add_box(bWl, (cx, cy, z + FH / 2), (w_, d_, FH))
DY = 486.0                                                                               # 西墙大门（对着车站楼梯厅）
add_box(bWl, (FX0 + WT / 2, (FY0 + DY - 9) / 2, z + FH / 2), (WT, DY - 9 - FY0, FH))
add_box(bWl, (FX0 + WT / 2, (DY + 9 + FY1) / 2, z + FH / 2), (WT, FY1 - DY - 9, FH))
add_box(bWl, (FX0 + WT / 2, DY, z + 12 + (FH - 12) / 2), (WT, 18, FH - 12))
add_box(bWl, (FX0 - 5, DY, z + 12.6), (10, 22, 1.0))                                     # 门口雨棚
for k in range(int((FX1 - FX0) // 18) + 1):
    for yy in (FY0 - 1, FY1 + 1):
        add_box(bWl, (FX0 + k * 18, yy, z + FH / 2), (2.4, 2.4, FH))
for yy in range(int(FY0) + 10, int(FY1), 18):
    for xx in (FX0 - 1, FX1 + 1):
        add_box(bWl, (xx, yy, z + FH / 2), (2.4, 2.4, FH))
add_box(bK, (FX1 + 0.2, 330, z + 4), (0.5, 6, 8))                                        # 东墙小门
for k in range(4):                                                                       # 沿南墙的粗管
    add_cyl(bS, (FX0, FY0 - 4 - k * 2.6, z + 6 + k * 3), (FX1, FY0 - 4 - k * 2.6, z + 6 + k * 3), 1.0, seg=10)
for xx in range(int(FX0) + 8, int(FX1), 16):                                            # 粗管的墙上托架（悬臂），管子不悬空
    if abs(xx - (-760)) < 6:                                                             # 让开排水出口（DR）
        continue
    for k in range(4):
        zk = z + 6 + k * 3 - 1.15
        add_beam(bS, (xx, FY0 + 0.6, zk), (xx, FY0 - 4 - k * 2.6 - 1.0, zk), 0.35)
# ------------------------------------------------------------------ 屋顶：带圆形天窗（真开洞，布尔），天窗边一圈矮沿
bRf = bmesh.new()
add_box(bRf, ((FX0 + FX1) / 2, (FY0 + FY1) / 2, z + FH + 1), (FX1 - FX0, FY1 - FY0, 2))
roof = mk("23 养鱼场屋顶", bRf, c23, COL["concrete"])
bCut = bmesh.new(); SKY = []
for i in range(5):
    for j in range(3):
        sx, sy = FX0 + 30 + i * (FX1 - FX0 - 60) / 4, FY0 + 45 + j * (FY1 - FY0 - 90) / 2
        SKY.append((sx, sy)); add_cyl(bCut, (sx, sy, z + FH - 3), (sx, sy, z + FH + 5), 11, seg=28)
        add_ring(bWl, (sx, sy), 11, 12.5, z + FH + 2, z + FH + 3.4, seg=28)
bmesh.ops.recalc_face_normals(bCut, faces=bCut.faces)                                   # add_cyl 的圆柱法线朝里（体积为负），不重算法线的话 MANIFOLD 求差集切不出天窗的洞
boolean_cut(roof, bCut)
for k in range(6):                                                                       # 屋顶上的通风机、检修梯
    vx, vy = r23.uniform(FX0 + 15, FX1 - 15), r23.uniform(FY0 + 15, FY1 - 15)
    for (sx, sy) in SKY:                                                                 # 通风机不能压在天窗洞上——沿径向挪到洞外（不多抽随机数）
        dd = math.hypot(vx - sx, vy - sy)
        if dd < 17.0:
            ux, uy = ((vx - sx) / dd, (vy - sy) / dd) if dd > 0.1 else (1.0, 0.0)
            vx, vy = sx + ux * 17.0, sy + uy * 17.0
    add_box(bS, (vx, vy, z + FH + 4), (5, 5, 4))
# 屋架：主梁跨南北
for k in range(1, 15):
    xx = FX0 + k * (FX1 - FX0) / 15
    add_beam(bS, (xx, FY0 + 2, z + FH - 2), (xx, FY1 - 2, z + FH - 2), 1.0, 3.0)
# ------------------------------------------------------------------ 水槽阵列（大部分空着、少数有水），最大的水槽下有玻璃隧道
TK, GAP = 16.0, 5.0
nx_, ny_ = int((FX1 - FX0 - 30) // (TK + GAP)), int((FY1 - FY0 - 30) // (TK + GAP))
x0_, y0_ = FX0 + 15 + TK / 2, FY0 + 15 + TK / 2
BIGI = (nx_ // 2 - 1, ny_ // 2 - 1)
full = set(r23.sample([(i, j) for i in range(nx_) for j in range(ny_)], 5))
for i in range(nx_):
    for j in range(ny_):
        if (i, j) in ((BIGI[0] + 1, BIGI[1]), (BIGI[0], BIGI[1] + 1), (BIGI[0] + 1, BIGI[1] + 1)):
            continue
        cx, cy = x0_ + i * (TK + GAP), y0_ + j * (TK + GAP)
        if (i, j) == BIGI:                                                               # 大水槽：占 2×2 格，架高，下面是隧道
            cx += (TK + GAP) / 2; cy += (TK + GAP) / 2; w_ = 2 * TK + GAP; h0 = 6.0
            for (px, py) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                add_box(bTk, (cx + px * (w_ / 2 - 2), cy + py * (w_ / 2 - 2), z + h0 / 2), (3, 3, h0))
            add_box(bG, (cx, cy, z + h0 + 0.3), (w_ - 1, 4.2, 0.6))                       # 隧道顶的玻璃
            for s_ in (-1, 1):
                add_box(bG, (cx, cy + s_ * 2.1, z + h0 / 2), (w_ - 1, 0.3, h0))
            add_box(bTk, (cx, cy, z + h0 + 5), (w_, w_, 10)); add_box(bWa, (cx, cy, z + h0 + 9.6), (w_ - 1.2, w_ - 1.2, 0.2))
            continue
        hh = 6.0
        add_box(bTk, (cx, cy, z + hh / 2), (TK, TK, hh))
        if (i, j) in full:
            add_box(bWa, (cx, cy, z + hh + 0.05), (TK - 1.2, TK - 1.2, 0.2))
        else:
            add_box(bK, (cx, cy, z + hh + 0.05), (TK - 1.2, TK - 1.2, 0.12))                # 空槽（暗）
        if i % 2 == 0:                                                                   # 槽间的走道和栏杆：搭在两边槽顶上的走道板 + 栏杆立柱
            xw_ = cx + TK / 2 + GAP / 2
            add_box(bS, (xw_, cy, z + hh + 0.15), (GAP + 1.0, TK, 0.3))
            add_beam(bS, (xw_ + GAP / 2 - 0.2, cy - TK / 2, z + hh + 1.1), (xw_ + GAP / 2 - 0.2, cy + TK / 2, z + hh + 1.1), 0.06)
            for q_ in range(5):
                yq_ = cy - TK / 2 + 0.3 + q_ * (TK - 0.6) / 4
                add_beam(bS, (xw_ + GAP / 2 - 0.2, yq_, z + hh + 0.3), (xw_ + GAP / 2 - 0.2, yq_, z + hh + 1.1), 0.06)
for j in range(ny_ + 1):                                                                 # 水槽上方的进水管
    yy = y0_ - (TK + GAP) / 2 + j * (TK + GAP)
    add_cyl(bS, (FX0 + 10, yy, z + 18), (FX1 - 10, yy, z + 18), 0.5, seg=8)
    for k in range(1, 15):                                                               # 吊杆挂到屋架主梁上
        xx = FX0 + k * (FX1 - FX0) / 15
        if FX0 + 10 < xx < FX1 - 10:
            add_beam(bS, (xx, yy, z + 18.3), (xx, yy, z + FH - 3.3), 0.12)
mk("23 养鱼场外墙", bWl, c23, COL["concrete"]); mk("23 水槽", bTk, c23, COL["concrete"]); mk("23 水槽水面", bWa, c23, COL["water"])
mk("23 钢构与管", bS, c23, COL["steel"]); mk("23 暗部", bK, c23, COL["black"]); mk("23 玻璃隧道", bG, c23, COL["glass"])
