# -*- coding: utf-8 -*-
# 45 睡眠：大斜坡与巨型阶梯（精度要求低；第6卷 p092–108，考证 Q7b）。没有截图。
#   p093、p098：两人背着行李，沿一道很长的积雪大斜坡往上走（履带摩托在第44话已经报废，从这里开始步行）；
#   p094：旁边是巨大的块状台阶，一级比人高得多；p100：斜坡上立着高大的残柱；p106：斜坡上散着残骸。
# 斜坡从 L5 南缘起步，向北一路爬到 L5U 南缘（升 80 m，长约 240 m，约 18°），
# 西侧是巨型块状台阶（上半段），东侧是平的雪坡。替换占位“45 大斜坡与巨型阶梯”。
PLACEHOLDER_OFF.add("45 大斜坡与巨型阶梯")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
r45 = random.Random(4501)
c45 = lc("L5", "精修")
bR, bB, bS = (bmesh.new() for _ in range(3))                    # 坡道 / 巨型台阶 / 残柱与残骸
Z5, Z5U = Z["L5"], Z["L5U"]
SX = -501.0; SY0, SY1 = 905.0, 1143.0                             # 坡道中线 x、起点 y（L5 南缘内侧）、终点 y（L5U 南缘）
clear_scatter("L5", [(SX - 60, SY0 - 10), (SX + 30, SY0 - 10), (SX + 30, SY1 + 5), (SX - 60, SY1 + 5)])
def zr(yy):
    return Z5 + (Z5U - Z5) * (yy - SY0) / (SY1 - SY0)
# 雪坡：一块斜板（下面用墙和柱撑着）
add_beam(bR, (SX + 6, SY0, Z5 - 1.0), (SX + 6, SY1, Z5U - 1.0), 32, 2.0)
for s_ in (-1, 1):                                                                          # 两侧挡墙（三角形侧墙，用一串竖墙片拼）
    yy = SY0 + 6
    while yy < SY1:
        h_ = zr(yy) - Z5
        add_box(bR, (SX + 6 + s_ * 16.5, yy, Z5 + h_ / 2 - 0.5), (1.2, 12.2, h_))
        yy += 12
for yy in range(int(SY0) + 30, int(SY1), 30):                                              # 坡面上横向的防滑棱
    add_box(bR, (SX + 6, yy, zr(yy) + 0.1), (30, 0.6, 0.3))
# 巨型块状台阶（西侧，上半段）：每级 8 m 高、12 m 深，一级级垒上去
yy, k = SY1, 0
while yy > SY0 + 60:
    top = zr(yy) + r45.uniform(-1.5, 1.5)
    add_box(bB, (SX - 26, yy - 6, (Z5 + top) / 2), (24 + r45.uniform(-3, 3), 12, top - Z5))
    yy -= 12; k += 1
# 坡顶接 L5U 的平台
add_box(bR, (SX + 6, SY1 + 6, Z5U - 1.0), (34, 14, 2.0))
# 斜坡上的残柱、倒伏的构件（p100、p106）
for k in range(14):
    yy = r45.uniform(SY0 + 20, SY1 - 10); xx = SX + r45.choice((-48, -44, 30, 34)) + r45.uniform(-4, 4)
    if not on_plate(xx, yy, "L5"):
        continue
    zb = Z5 if xx < SX - 38 or xx > SX + 24 else zr(yy)
    if r45.random() < 0.6:
        h_ = r45.uniform(15, 60)
        add_beam(bS, (xx, yy, zb), (xx + r45.uniform(-3, 3), yy + r45.uniform(-3, 3), zb + h_), r45.uniform(1.5, 3.5))
    else:
        a_ = r45.uniform(0, 3.14); L_ = r45.uniform(10, 25)
        add_beam(bS, (xx, yy, zb + 1), (xx + math.cos(a_) * L_, yy + math.sin(a_) * L_, zb + 2), 1.2)
mk("45 大斜坡", bR, c45, COL["snow"]); mk("45 巨型台阶", bB, c45, COL["concrete"]); mk("45 残柱与残骸", bS, c45, COL["steel"])

# ================================================================== 坡上的三处歇脚 / 避雪点（第6卷 PDF p092、p100–104、p106）
r45b = random.Random(4518)
bC, bK, bN, bM = (bmesh.new() for _ in range(4))                # 混凝土 / 暗部 / 积雪 / 钢管与杂物
# (1) p100–104：坡道东缘中段的巨型方柱，柱身一道又高又窄的裂口（朝西开向坡面，底和坡面齐平），两人钻进去过夜
_c45_CY = 1030.0; _c45_CW = 22.0; _c45_CX = SX + 6 + 16 + _c45_CW / 2 - 0.5               # 西面贴着坡道东缘
_c45_ZS = zr(_c45_CY); _c45_SW, _c45_SH, _c45_SD = 2.8, 26.0, 8.0                           # 裂口宽、高、深
def _c45_cbox(x0, x1, y0, y1, z0, z1, bm_=None):
    add_box(bm_ or bC, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0))
_c45_X0, _c45_X1, _c45_Y0, _c45_Y1 = _c45_CX - _c45_CW / 2, _c45_CX + _c45_CW / 2, _c45_CY - _c45_CW / 2, _c45_CY + _c45_CW / 2
_c45_CT = Z5 + 128
_c45_cbox(_c45_X0, _c45_X1, _c45_Y0, _c45_Y1, Z5, _c45_ZS)                                           # 裂口以下
_c45_cbox(_c45_X0, _c45_X1, _c45_Y0, _c45_Y1, _c45_ZS + _c45_SH, _c45_CT)                                     # 裂口以上
_c45_cbox(_c45_X0, _c45_X1, _c45_Y0, _c45_CY - _c45_SW / 2, _c45_ZS, _c45_ZS + _c45_SH); _c45_cbox(_c45_X0, _c45_X1, _c45_CY + _c45_SW / 2, _c45_Y1, _c45_ZS, _c45_ZS + _c45_SH)   # 裂口两侧
_c45_cbox(_c45_X0 + _c45_SD, _c45_X1, _c45_CY - _c45_SW / 2, _c45_CY + _c45_SW / 2, _c45_ZS, _c45_ZS + _c45_SH)           # 裂口后壁
_c45_cbox(_c45_X0 + _c45_SD - 0.2, _c45_X0 + _c45_SD, _c45_CY - _c45_SW / 2, _c45_CY + _c45_SW / 2, _c45_ZS, _c45_ZS + _c45_SH, bK)                 # 里面是暗的
for s_ in (-1, 1):
    _c45_cbox(_c45_X0 + 0.5, _c45_X0 + _c45_SD, _c45_CY + s_ * (_c45_SW / 2) - (0.2 if s_ > 0 else 0), _c45_CY + s_ * (_c45_SW / 2) + (0.2 if s_ < 0 else 0), _c45_ZS + 2.5, _c45_ZS + _c45_SH, bK)
for k in range(6):                                                     # 裂口往上延伸的细裂缝（暗）、柱面上的竖向裂纹
    zz = _c45_ZS + _c45_SH + k * 9
    _c45_cbox(_c45_X0 - 0.15, _c45_X0 + 0.1, _c45_CY - 0.4 + r45b.uniform(-0.6, 0.6), _c45_CY + 0.4 + r45b.uniform(-0.6, 0.6), zz, zz + 8, bK)
for k in range(8):
    yy = r45b.uniform(_c45_Y0 + 2, _c45_Y1 - 2); zz = r45b.uniform(Z5 + 10, _c45_CT - 20)
    _c45_cbox(_c45_X0 - 0.15, _c45_X0 + 0.1, yy - 0.25, yy + 0.25, zz, zz + r45b.uniform(6, 18), bK)
for k in range(10):                                                    # 断顶：参差的混凝土块 + 外露钢筋
    x_, y_ = r45b.uniform(_c45_X0 + 1, _c45_X1 - 1), r45b.uniform(_c45_Y0 + 1, _c45_Y1 - 1)
    h_ = r45b.uniform(2, 9); add_box(bC, (x_, y_, _c45_CT + h_ / 2), (r45b.uniform(3, 7), r45b.uniform(3, 7), h_))
    add_beam(bM, (x_, y_, _c45_CT), (x_ + r45b.uniform(-2, 2), y_ + r45b.uniform(-2, 2), _c45_CT + h_ + r45b.uniform(3, 10)), 0.3)
add_box(bN, (_c45_CX, _c45_CY, _c45_CT + 0.4), (_c45_CW - 1, _c45_CW - 1, 0.8))
add_box(bN, (_c45_X0 + _c45_SD / 2, _c45_CY, _c45_ZS + 0.25), (_c45_SD, _c45_SW - 0.1, 0.5))       # 裂口里吹进来的一层雪
for (dx, dy, r_) in ((-2, -8, 4), (-2, 9, 4.5), (_c45_CW / 2, -_c45_CW / 2 - 2, 6), (_c45_CW, 3, 5)):
    add_sphere(bN, (_c45_X0 + dx, _c45_CY + dy, (_c45_ZS if dx <= 0 else Z5) - 0.6), r_, 0.35)
# (2) p092：坡脚西侧半埋在雪里的粗管口（两人睡在管子里），旁边一个小圆洞
_c45_PX, _c45_PY = SX - 52, SY0 + 22
add_cyl(bC, (_c45_PX - 26, _c45_PY, Z5 + 2.5), (_c45_PX, _c45_PY, Z5 + 2.5), 4.8, seg=24)
add_cyl(bK, (_c45_PX - 24, _c45_PY, Z5 + 2.5), (_c45_PX + 0.1, _c45_PY, Z5 + 2.5), 4.2, seg=24)              # 管里（暗）
add_box(bN, (_c45_PX - 10, _c45_PY, Z5 - 0.2), (22, 7.8, 1.6))                                     # 管底的积雪（可以躺）
for k in range(3):
    add_cyl(bC, (_c45_PX - 6 - k * 8, _c45_PY, Z5 + 2.5), (_c45_PX - 5.4 - k * 8, _c45_PY, Z5 + 2.5), 5.2, seg=24)   # 管箍
add_cyl(bC, (_c45_PX - 2, _c45_PY + 9, Z5 + 1.4), (_c45_PX + 0.2, _c45_PY + 9, Z5 + 1.4), 1.5, seg=16)
add_cyl(bK, (_c45_PX - 1.5, _c45_PY + 9, Z5 + 1.4), (_c45_PX + 0.25, _c45_PY + 9, Z5 + 1.4), 1.1, seg=16)    # 小圆洞
add_sphere(bN, (_c45_PX - 13, _c45_PY, Z5 + 6.6), 7, 0.25); add_sphere(bN, (_c45_PX - 30, _c45_PY - 2, Z5), 6, 0.4)
# (3) p106：坡道下段东侧的一片断墙，墙上几个圆形风管口（坐在其中一个里生火）
_c45_WY0, _c45_WY1 = 940.0, 978.0; _c45_WX = SX + 6 + 16 + 3.5
_c45_ZW = zr((_c45_WY0 + _c45_WY1) / 2)
add_box(bC, (_c45_WX, (_c45_WY0 + _c45_WY1) / 2, (Z5 + _c45_ZW + 18) / 2), (5, _c45_WY1 - _c45_WY0, _c45_ZW + 18 - Z5))
for k in range(5):                                                     # 墙顶参差断开
    yy = _c45_WY0 + 4 + k * 7.5; h_ = r45b.uniform(2, 10)
    add_box(bC, (_c45_WX, yy, _c45_ZW + 18 + h_ / 2), (5, r45b.uniform(3, 6), h_))
for (yy, zz, rr_) in ((952, _c45_ZW + 1.6, 1.7), (963, _c45_ZW + 7, 2.4), (946, _c45_ZW + 11, 1.3), (971, _c45_ZW + 3, 1.2)):
    add_cyl(bC, (_c45_WX - 3.4, yy, zz), (_c45_WX + 2.6, yy, zz), rr_ + 0.35, seg=18)               # 风管口（伸出墙面一截）
    add_cyl(bK, (_c45_WX - 3.5, yy, zz), (_c45_WX + 2.7, yy, zz), rr_, seg=18)
add_box(bC, (_c45_WX - 4.5, 952, _c45_ZW + 0.3), (4, 3.4, 0.6))                    # 从坡面搭到管口的一块碎板
for k in range(8):
    add_box(bC, (_c45_WX - r45b.uniform(1, 6), r45b.uniform(_c45_WY0, _c45_WY1), zr(r45b.uniform(_c45_WY0, _c45_WY1)) + 0.5), (r45b.uniform(1, 3), r45b.uniform(1, 3), r45b.uniform(0.5, 1.5)), r45b.uniform(0, 3))
# 坡道两旁：稀疏的高杆（挂着破布）、斜插的薄板、雪堆（p097–p100）
for k in range(9):
    yy = r45b.uniform(SY0 + 15, SY1 - 10); xx = SX + 6 + r45b.choice((-1, 1)) * r45b.uniform(19, 30)
    if _c45_CY - 16 < yy < _c45_CY + 16 and xx > SX:
        continue
    zb = Z5; h_ = r45b.uniform(25, 60)
    add_beam(bM, (xx, yy, zb), (xx + r45b.uniform(-1.5, 1.5), yy + r45b.uniform(-1.5, 1.5), zb + h_), 0.35)
    for j in range(r45b.randint(1, 3)):
        zz = zb + h_ * r45b.uniform(0.5, 0.95)
        add_box(bM, (xx + 0.8, yy, zz), (1.4, 0.05, r45b.uniform(0.8, 1.6)), r45b.uniform(0, 3))
for k in range(7):
    yy = r45b.uniform(SY0 + 20, SY1 - 20); xx = SX + 6 + r45b.choice((-1, 1)) * r45b.uniform(18, 26)
    if _c45_CY - 16 < yy < _c45_CY + 16 and xx > SX:
        continue
    lean = r45b.uniform(0.3, 0.8) * r45b.choice((-1, 1)); h_ = r45b.uniform(8, 20)
    add_beam(bC, (xx, yy, Z5), (xx + lean * h_ * 0.6, yy + r45b.uniform(-3, 3), Z5 + h_), r45b.uniform(6, 14), 0.6)
mk("45 避雪柱与断墙", bC, c45, COL["concrete"]); mk("45 避雪处暗部", bK, c45, COL["black"])
mk("45 坡旁积雪", bN, c45, COL["snow"]); mk("45 坡旁杆子与杂物", bM, c45, COL["steel"])
