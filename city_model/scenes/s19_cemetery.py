# -*- coding: utf-8 -*-
# 19 记忆：墓地（精度要求低；第3卷 p047–061，考证 Q2b）。没有截图。露天：在 L3 天井正下方。
#   一大片规则排列的黑色板状碑墙（极长的平行黑墙，间距规整），高耸的黑色网格高楼，指状石像；下雪。
#   “这些名字和东西，肯定是为了让别人记住他们而留下的标记”（p059）。
# 替换占位“19 墓地”。避开 20 斜塔塔基、21 联络塔08 和 25 列车桥的桥墩（y≈540）。
PLACEHOLDER_OFF.add("19 墓地")
COL.setdefault("darkbld", (0.20, 0.20, 0.22, 1))
r19 = random.Random(1901)
c19 = lc("L2", "精修")
bW, bN, bT, bTw, bS = (bmesh.new() for _ in range(5))           # 碑墙 / 名牌 / 黑楼 / 黑楼窗格 / 石像
x, y, z = P(19)
# 碑墙：南北向的长墙，东西向等距排开；每面墙两侧刻着一格格名牌（凸起的薄板）
WX0, WX1, WY0, WY1 = -160.0, 250.0, 578.0, 735.0
k = 0
xx = WX0
while xx <= WX1:
    L_ = WY1 - WY0 - (0 if k % 5 else 20)
    h_ = 15.0 if k % 4 else 19.0
    add_box(bW, (xx, (WY0 + WY1) / 2, z + h_ / 2), (1.6, L_, h_))
    add_box(bW, (xx, (WY0 + WY1) / 2, z + h_ + 0.4), (2.4, L_ + 1, 0.8))           # 压顶
    for s_ in (-1, 1):
        for j in range(int(L_ // 6)):
            if r19.random() < 0.85:
                add_box(bN, (xx + s_ * 0.85, WY0 + 3 + j * 6, z + 2.5 + r19.choice((0, 3.2, 6.4, 9.6))), (0.1, 4.6, 2.4))
    xx += 13.0; k += 1
for j in range(4):                                                                     # 横向的通道（每 40 m 断开一下，墙上留口）
    yy = WY0 + 30 + j * 38
    add_box(bW, ((WX0 + WX1) / 2, yy, z + 0.15), (WX1 - WX0, 4, 0.3))
# 黑色网格高楼（墓地两侧，伸向天井）
for (bx, by, w_, d_, h_) in ((-245, 640, 34, 26, 118), (300, 700, 30, 30, 104), (290, 600, 22, 26, 76)):
    slab_tower(bT, bTw, (bx, by, z), w_, d_, h_, fh=4.0, bay=3.0)
# 指状石像：墙阵的端头和通道口
for k in range(14):
    sx = r19.choice((WX0 - 14, WX1 + 14, r19.uniform(WX0, WX1)))
    sy = r19.uniform(WY0, WY1) if abs(sx - r19.uniform(WX0, WX1)) > 0 and sx in (WX0 - 14, WX1 + 14) else r19.choice((WY0 - 14, WY1 + 14))
    finger_statue(bS, sx, sy, z, r19.uniform(14, 30), r19.uniform(1.6, 2.6))
mk("19 碑墙", bW, c19, COL["black"]); mk("19 名牌", bN, c19, COL["dark"]); mk("19 黑色网格高楼", bT, c19, COL["darkbld"])
mk("19 黑色网格高楼_窗格", bTw, c19, COL["black"]); mk("19 石像", bS, c19, COL["statue"])
