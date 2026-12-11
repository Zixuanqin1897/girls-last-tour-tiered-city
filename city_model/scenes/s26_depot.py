# -*- coding: utf-8 -*-
# 26 波长：人型旧兵器仓库（精度要求低；第4卷 p025–044）。没有截图。
#   p025：下车后爬楼梯；p034–038：“突然出现一条斜坡”——一面很陡的斜墙上装着升降机，“应该是升降机吧”，载着履带摩托一路往上，
#   “估计我们已经很接近地面了”；p040–041：出来是露天的平台，夕阳，远处一根巨大的深色塔柱（这里是 2 号基干塔），近处一座大门敞开的仓库。
# 终点站（s25，L3 楼板下夹层）东端 → 斜坡升降机穿过 L3 楼板 → L3 地面 → 仓库。替换占位“26 人型旧兵器仓库”。
PLACEHOLDER_OFF.add("26 人型旧兵器仓库")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("mecha", (0.46, 0.47, 0.44, 1))
r26 = random.Random(2601)
c26 = lc("L3", "精修")
bL, bW, bM, bK = (bmesh.new() for _ in range(4))                # 升降机与斜墙 / 仓库 / 人型兵器 / 暗部
Z3 = Z["L3"]
# ------------------------------------------------------------------ 斜坡升降机：终点站东端（夹层，z≈471）→ L3 地面
LP0 = (980.0, 305.0, 470.6); LP1 = (1052.0, 305.0, Z3 + 0.4)
cut_plate("L3", rect(1018, 305, 76, 26))
incline_lift(bL, bK, LP0, LP1, w=12)
for s_ in (-1, 1):                                                                       # 斜井两侧的挡墙（从夹层一直到 L3 地面）
    add_beam(bL, (LP0[0] - 4, 305 + s_ * 12.5, LP0[2] - 6), (LP1[0] + 2, 305 + s_ * 12.5, LP1[2] + 1.2), 1.0, 8)
add_box(bL, (LP1[0] + 8, 305, Z3 + 0.3), (16, 24, 0.6))                                   # 上端平台
for s_ in (-1, 1):
    add_beam(bL, (LP1[0] - 34, 305 + s_ * 13.5, Z3 + 1.1), (LP1[0] + 16, 305 + s_ * 13.5, Z3 + 1.1), 0.08)
# ------------------------------------------------------------------ 仓库：大跨双坡顶，西面大门敞开（p040），里面一排排人型兵器
x, y = 1165.0, 315.0
W_, D_, H_ = 96.0, 56.0, 26.0
for (cx, cy, w_, d_) in ((x, y - D_ / 2, W_, 2), (x, y + D_ / 2, W_, 2), (x + W_ / 2, y, 2, D_)):
    add_box(bW, (cx, cy, Z3 + H_ / 2), (w_, d_, H_))
for s_ in (-1, 1):                                                                       # 西山墙：中间 26×20 的大门
    add_box(bW, (x - W_ / 2, y + s_ * (D_ / 4 + 6.5), Z3 + H_ / 2), (2, D_ / 2 - 13, H_))
add_box(bW, (x - W_ / 2, y, Z3 + 20 + (H_ - 20) / 2), (2, 26, H_ - 20))
add_box(bW, (x - W_ / 2 - 1.5, y + 18, Z3 + 10), (1.0, 14, 20), 0.05)                     # 半开的卷帘门
add_gable(bW, (x, y, Z3 + H_), W_ + 2, D_ + 2, 10)
add_box(bK, (x - W_ / 2 + 4, y, Z3 + 10), (2, 24, 19.5))                                  # 门里黑
for k in range(6):
    add_box(bK, (x - W_ / 2 + 12 + k * 15, y - D_ / 2 - 0.2, Z3 + H_ - 4), (8, 0.4, 3))   # 高侧窗
def mecha(cx, cy, cz, h, a=0.0, lying=False):
    """人型旧兵器：方腿、桶形躯干、方头、垂着的长臂（极简）"""
    if lying:                                                                            # 倒在雪里
        add_beam(bM, (cx, cy, cz + 2), (cx + h * 0.6 * math.cos(a), cy + h * 0.6 * math.sin(a), cz + 2.5), h * 0.22, h * 0.18)
        add_box(bM, (cx + h * 0.68 * math.cos(a), cy + h * 0.68 * math.sin(a), cz + 2.2), (h * 0.14, h * 0.14, h * 0.14), a)
        return
    for s_ in (-1, 1):
        add_box(bM, (cx + s_ * h * 0.09 * math.cos(a + 1.57), cy + s_ * h * 0.09 * math.sin(a + 1.57), cz + h * 0.22), (h * 0.1, h * 0.12, h * 0.44), a)
        add_beam(bM, (cx + s_ * h * 0.2 * math.cos(a + 1.57), cy + s_ * h * 0.2 * math.sin(a + 1.57), cz + h * 0.78),
                 (cx + s_ * h * 0.23 * math.cos(a + 1.57), cy + s_ * h * 0.23 * math.sin(a + 1.57), cz + h * 0.35), h * 0.06)
    add_cyl(bM, (cx, cy, cz + h * 0.44), (cx, cy, cz + h * 0.82), h * 0.16, seg=10)
    add_box(bM, (cx, cy, cz + h * 0.9), (h * 0.14, h * 0.14, h * 0.14), a)
for i in range(5):
    for s_ in (-1, 1):
        mecha(x - W_ / 2 + 18 + i * 16, y + s_ * 14, Z3, r26.uniform(13, 16), a=(0 if s_ > 0 else 3.14))
for k in range(4):
    mecha(x - W_ / 2 - r26.uniform(15, 45), y + r26.uniform(-30, 30), Z3, 14, a=r26.uniform(0, 6.28), lying=True)
# 仓库前的露天平台：几根断柱、雪下的方箱（坐着听收音机的地方）
for k in range(8):
    add_box(bW, (x - W_ / 2 - r26.uniform(8, 60), y + r26.uniform(-40, 40), Z3 + 0.8), (r26.uniform(2, 5), r26.uniform(2, 4), 1.6), r26.uniform(0, 3))
mk("26 斜坡升降机", bL, c26, COL["steel"]); mk("26 仓库", bW, c26, COL["concrete"]); mk("26 人型旧兵器", bM, c26, COL["mecha"]); mk("26 暗部", bK, c26, COL["black"])
