# -*- coding: utf-8 -*-
# 03 泡澡：雪原上的输电塔 → 旧发电所 → 管道堆场里的热水浴（没有截图；第1卷 p045–062）
# p045–046：开阔雪原上一列高大的格构输电塔；p050：设备老旧的发电所，墙上写着“第七十二发电所”，储罐、竖管；
# p052–053：管道堆场里成排的粗管，开枪打穿管子流出热水；p054–056：夜里在交错的巨大斜管下面，用方槽接热水泡澡。
# 替换灰模占位“03 旧发电所”。
PLACEHOLDER_OFF.add("03 旧发电所")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
rr = random.Random(303)
x0, y0, gz = P(3)                                          # (-120, -1190)
bm, bt, bw, bp, bs = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
PLANT = [(x0 - 75, y0 + 5), (x0 + 75, y0 + 5), (x0 + 75, y0 + 85), (x0 - 75, y0 + 85)]
YARD = [(x0 - 75, y0 - 60), (x0 + 60, y0 - 60), (x0 + 60, y0 + 5), (x0 - 75, y0 + 5)]
clear_scatter("L1", PLANT); clear_scatter("L1", YARD)
reserve("03旧发电所与管道浴场", "L1", [PLANT[3], PLANT[2], (x0 + 75, y0 - 60), (x0 - 75, y0 - 60)], 80)

# ------------------------------------------------------------------ 发电所（按 p048–050）：山丘上一座巨大的封闭白色方块，
# 几乎没有窗、找不到入口（“这建筑好大……”“总之，先找入口吧”）；顶上和背后是参差的竖管林、断掉的钢架（p048 远看、p049 正面），
# 墙侧有沿墙的竖管和地面上的倒 U 形粗管；山坡上散着带通气管的小碉堡。招牌“第七十二发电所”在侧面入口处（p050）。
COL.setdefault("monolith", (0.85, 0.84, 0.81, 1))
bmo = bmesh.new()
def frustum(bm_, cx_, cy_, w0, d0, w1, d1, z0, z1):
    vs = [bm_.verts.new((cx_ + sx_ * w / 2, cy_ + sy_ * d / 2, z)) for (w, d, z) in ((w0, d0, z0), (w1, d1, z1))
          for (sx_, sy_) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm_.faces.new(vs[3::-1]); bm_.faces.new(vs[4:])
    for i in range(4):
        j = (i + 1) % 4; bm_.faces.new((vs[i], vs[j], vs[4 + j], vs[4 + i]))
cx, cy = x0, y0 + 45
MZ = gz + 9                                                                         # 山丘顶
clear_scatter("L1", [(cx - 110, cy - 10), (cx + 110, cy - 10), (cx + 110, cy + 80), (cx - 110, cy + 80)])
frustum(bmo, cx, cy + 12, 210, 120, 162, 92, gz - 0.5, MZ)                            # 缓坡山丘
add_box(bmo, (cx, cy, (gz + MZ + 38) / 2), (150, 80, MZ + 38 - gz))                                      # 封闭的巨大方块
for k in range(1, 6):                                                               # 极浅的分缝（远看几乎是一整面白墙）
    add_box(bmo, (cx - 75 + k * 25, cy - 40.05, MZ + 19), (0.25, 0.3, 38))
add_box(bmo, (cx, cy, MZ + 38.4), (151, 81, 0.8))                                   # 女儿墙顶
add_box(bw, (cx - 75.1, cy + 22, MZ + 3), (0.4, 5, 6))                               # 西侧不起眼的入口
add_box(bt, (cx - 75.4, cy + 22, MZ + 9), (0.3, 12, 2.4))                           # “第七十二发电所”招牌（入口上方）
hr = random.Random(304)
for k in range(46):                                                                 # 竖管林：从方块里穿出，顶部高低参差、斜切
    if k < 30:
        px, py = cx + hr.uniform(-72, 72), cy + hr.uniform(5, 40)                   # 主要在北半边 / 背后
    else:
        px, py = cx + hr.choice((-1, 1)) * hr.uniform(55, 74), cy + hr.uniform(-35, 40)
    r_ = math.exp(hr.uniform(math.log(1.2), math.log(4.5))); top = MZ + 38 + hr.uniform(6, 48)
    tl = Vector((hr.uniform(-1, 1), hr.uniform(-1, 1), 0)) * (hr.uniform(0, 6) if hr.random() < 0.3 else 0)
    add_cyl(bp, (px, py, MZ + 30), (px + tl.x, py + tl.y, top), r_, seg=12)
    if hr.random() < 0.35:                                                          # 弯头 + 一段横管
        a_ = hr.uniform(0, 6.283); L_ = hr.uniform(4, 14)
        e = (px + tl.x + math.cos(a_) * L_, py + tl.y + math.sin(a_) * L_, top - r_)
        add_cyl(bp, (px + tl.x, py + tl.y, top - r_), e, r_ * 0.8, seg=12)
    elif hr.random() < 0.5:                                                          # 斜断的管口
        add_cyl(bp, (px + tl.x, py + tl.y, top), (px + tl.x + hr.uniform(-1, 1), py + tl.y + hr.uniform(-1, 1), top + r_ * 1.4), r_ * 0.9, seg=12, r2=r_ * 0.3)
for k in range(14):                                                                 # 屋顶上断掉的钢架（p048 远景那片乱线）
    px, py = cx + hr.uniform(-60, 60), cy + hr.uniform(-10, 38)
    hh = hr.uniform(8, 26)
    add_box(bs, (px, py, MZ + 38 + hh / 2), (1.2, 1.2, hh))
    a_ = hr.uniform(0, 6.283); L_ = hr.uniform(8, 24); dz = hr.uniform(-6, 3)
    add_beam(bs, (px, py, MZ + 38 + hh * hr.uniform(.6, 1)), (px + math.cos(a_) * L_, py + math.sin(a_) * L_, MZ + 38 + hh + dz), 0.9, 1.2)
for sx_ in (-1, 1):                                                                  # 沿墙的竖管（东西两侧）
    for k in range(5):
        py = cy - 30 + k * 15 + hr.uniform(-3, 3); r_ = hr.uniform(1.0, 2.2)
        add_cyl(bp, (cx + sx_ * (75 + r_ + 0.5), py, MZ - 4), (cx + sx_ * (75 + r_ + 0.5), py, MZ + hr.uniform(30, 52)), r_, seg=12)
# 墙角的倒 U 形粗管（p049 右下）
ux, uy = cx + 70, cy - 52
add_cyl(bp, (ux, uy, MZ - 6), (ux, uy, MZ + 7), 2.6, seg=16); add_cyl(bp, (ux, uy, MZ + 7), (ux + 16, uy, MZ + 7), 2.6, seg=16)
add_cyl(bp, (ux + 16, uy, MZ + 7), (ux + 16, uy, gz - 1), 2.6, seg=16)
for (bx_, by_) in ((cx - 70, cy - 70), (cx - 20, cy - 66), (cx + 40, cy - 72), (cx + 95, cy - 40), (cx - 98, cy - 20)):   # 山坡上的小碉堡 + 通气管
    zb = surface_below(bx_, by_, gz + 30)
    add_box(bmo, (bx_, by_, gz + 2.2), (hr.uniform(6, 10), hr.uniform(5, 8), 4.4), hr.uniform(0, .5))
    add_cyl(bp, (bx_ + 1, by_, gz + 4), (bx_ + 1, by_, gz + 4 + hr.uniform(2, 6)), 0.5, seg=8)

# ------------------------------------------------------------------ 管道堆场：管架 + 成排水平粗管 + 交错斜管（p053、p055）
RY = [y0 - 8, y0 - 26, y0 - 44]                                                    # 三条东西向管架
for ry in RY:
    for xx in range(int(x0 - 70), int(x0 + 56), 12):
        add_box(bs, (xx, ry - 5, gz + 5), (0.8, 0.8, 10)); add_box(bs, (xx, ry + 5, gz + 5), (0.8, 0.8, 10))
        add_box(bs, (xx, ry, gz + 10.2), (1.0, 11, 0.8)); add_box(bs, (xx, ry, gz + 5), (0.6, 10, 0.5))
    for j, r_ in enumerate((2.2, 1.5, 1.0, 2.8)):
        yy = ry - 4 + j * 2.7
        add_cyl(bp, (x0 - 72, yy, gz + 11 + r_), (x0 + 58, yy, gz + 11 + r_), r_, seg=16)
        for xx in range(int(x0 - 66), int(x0 + 56), 24):                             # 法兰
            add_cyl(bp, (xx, yy, gz + 11 + r_), (xx + 0.6, yy, gz + 11 + r_), r_ + 0.35, seg=16)
for k in range(9):                                                                  # 交错的巨大斜管（夜里泡澡时头顶那片）
    xa = x0 - 60 + k * 13 + rr.uniform(-3, 3); r_ = rr.uniform(1.8, 3.2)
    ya, yb = y0 - 58, y0 + 2
    za, zb = gz + rr.uniform(2, 6), gz + rr.uniform(18, 30)
    if k % 2:
        za, zb = zb, za
    add_cyl(bp, (xa, ya, za), (xa + rr.uniform(-10, 10), yb, zb), r_, seg=16)
    add_box(bs, (xa, ya + 10, (gz + za) / 2), (1.0, 1.0, max(za - gz, 1)))
# 热水浴：打穿的管子 + 流下的水（实体）+ 方槽
BX, BY = x0 - 10, y0 - 17
add_box(bm, (BX, BY, gz + 0.6), (4.2, 3.0, 1.2))                                   # 方槽外壁
add_box(bp, (BX, BY, gz + 1.15), (3.6, 2.4, 0.1))                                  # 槽内水面（暗）
add_cyl(bw, (BX + 1.0, BY + 1.0, gz + 11.3), (BX + 1.0, BY + 0.6, gz + 1.2), 0.25, seg=8)   # 水流
add_box(bs, (BX - 3, BY - 2, gz + 0.4), (1.2, 0.8, 0.8))                            # 脱下的衣物、桶
mk("03 发电所", bmo, lc("L1", "精修"), COL["monolith"]); mk("03 杂项", bm, lc("L1", "精修"), COL["concrete"]); mk("03 发电所_窗", bw, lc("L1", "精修"), COL["black"])
mk("03 储罐与招牌", bt, lc("L1", "精修"), COL["tank"]); mk("03 管道", bp, lc("L1", "精修"), COL["pipe"])
mk("03 管架钢构", bs, lc("L1", "精修"), COL["steel"])

# ------------------------------------------------------------------ 雪原上的输电塔（p045：沿 02→03 的路线一列）
bpy_ = bmesh.new()
A_, B_ = Vector((118, -1168)), Vector((x0 + 70, y0 - 10))             # 战场西缘 → 发电所东侧
nT = 3
prev = None
for k in range(nT):
    p = A_ + (B_ - A_) * ((k + 0.5) / nT) + Vector((0, -28))
    h = 34.0; b0 = 4.5
    cs0 = [(p.x - b0, p.y - b0), (p.x + b0, p.y - b0), (p.x + b0, p.y + b0), (p.x - b0, p.y + b0)]
    cs1 = [(p.x - 1.2, p.y - 1.2), (p.x + 1.2, p.y - 1.2), (p.x + 1.2, p.y + 1.2), (p.x - 1.2, p.y + 1.2)]
    for (a0, a1) in zip(cs0, cs1):
        add_beam(bpy_, (a0[0], a0[1], gz), (a1[0], a1[1], gz + h), 0.35)
    for lv in range(6):                                                              # 交叉斜撑
        t0, t1 = lv / 6, (lv + 1) / 6
        q0 = [(a0[0] + (a1[0] - a0[0]) * t0, a0[1] + (a1[1] - a0[1]) * t0) for a0, a1 in zip(cs0, cs1)]
        q1 = [(a0[0] + (a1[0] - a0[0]) * t1, a0[1] + (a1[1] - a0[1]) * t1) for a0, a1 in zip(cs0, cs1)]
        for j in range(4):
            add_beam(bpy_, (q0[j][0], q0[j][1], gz + h * t0), (q1[(j + 1) % 4][0], q1[(j + 1) % 4][1], gz + h * t1), 0.12)
            add_beam(bpy_, (q0[(j + 1) % 4][0], q0[(j + 1) % 4][1], gz + h * t0), (q1[j][0], q1[j][1], gz + h * t1), 0.12)
    for zz, wd in ((gz + h - 1, 14), (gz + h - 8, 18)):                              # 横担
        add_beam(bpy_, (p.x, p.y - wd / 2, zz), (p.x, p.y + wd / 2, zz), 2 * (1.2 + (b0 - 1.2) * (gz + h - zz) / h) + 0.4, 0.5)   # 横担宽到压住塔身四根角柱，不会从角柱中间穿过
        for s_ in (-1, 1):
            add_beam(bpy_, (p.x, p.y + s_ * wd / 2, zz), (p.x, p.y + s_ * wd / 2, zz - 2.5), 0.15)
    if prev is not None:                                                             # 导线（下垂）
        for zz, wd in ((gz + h - 3.5, 14), (gz + h - 10.5, 18)):
            for s_ in (-1, 1):
                a = Vector((prev.x, prev.y + s_ * wd / 2, zz)); b_ = Vector((p.x, p.y + s_ * wd / 2, zz))
                pts = [a + (b_ - a) * f - Vector((0, 0, 4 * 4 * f * (1 - f))) for f in (0, .25, .5, .75, 1)]
                for q0, q1 in zip(pts, pts[1:]):
                    add_beam(bpy_, q0, q1, 0.08)
    prev = p
mk("03 输电塔", bpy_, lc("L1", "精修"), COL["steel"])
