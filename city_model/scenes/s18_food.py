# -*- coding: utf-8 -*-
# 17–18 粮食生产基地（精度要求低；第3卷 p003–042，考证 Q4b/Q11）。没有截图。在 L3 楼板下（头顶是 L3 底面）。
#   p025：一座被大量管道和钢架包围的巨大封闭厂房；p026–032：里面是多层货架式种植/仓储、大型机器、压块生产线。
#   p003–021（第17话）：厂房外是极其密集的管廊丛林；钻进一根巨型输送管（直径几层楼高，内有梯子和灯）——“这应该就是路了”。
# 替换占位“18 粮食生产基地”。外围管廊区（散布楼型 pipes）不动，这里加：主厂房 + 筒仓 + 环绕的管架 + 两根通往东边（空军基地方向）的巨型输送管。
PLACEHOLDER_OFF.add("18 粮食生产基地")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
r18 = random.Random(1801)
c18 = lc("L2", "精修")
bF, bP, bS, bK = (bmesh.new() for _ in range(4))               # 厂房 / 管道 / 钢架 / 暗部
x, y, z = P(18)
CEIL = plate_bottom("L3")
W_, D_, H_ = 220.0, 150.0, 58.0
# 主厂房：锯齿形屋顶（一排排高侧窗），四角有楼梯塔，南面装卸口
add_box(bF, (x, y, z + H_ / 2), (W_, D_, H_))
for k in range(8):
    xx = x - W_ / 2 + 14 + k * (W_ - 28) / 7
    add_box(bF, (xx, y, z + H_ + 4.5), (14, D_ - 10, 9))
    add_box(bK, (xx + 7.1, y, z + H_ + 4.5), (0.3, D_ - 14, 6))                                    # 高侧窗（暗）
for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    add_box(bF, (x + sx * (W_ / 2 + 6), y + sy * (D_ / 2 - 12), z + (H_ + 14) / 2), (12, 12, H_ + 14))
for k in range(5):
    add_box(bK, (x - 80 + k * 40, y - D_ / 2 - 0.2, z + 7), (16, 0.6, 14))                         # 装卸口
    add_box(bF, (x - 80 + k * 40, y - D_ / 2 - 5, z + 14.5), (20, 10, 1.0))                        # 雨棚
# 筒仓群（西侧）
for i in range(4):
    for j in range(2):
        cx_, cy_ = x - W_ / 2 - 26 - j * 22, y - 45 + i * 30
        add_cyl(bF, (cx_, cy_, z), (cx_, cy_, z + 62), 10, seg=20)
        add_cyl(bF, (cx_, cy_, z + 62), (cx_, cy_, z + 68), 10, seg=20, r2=3)
add_beam(bS, (x - W_ / 2 - 70, y - 60, z + 70), (x - W_ / 2 - 70, y + 60, z + 70), 3, 4)        # 筒仓顶的输送廊
add_beam(bS, (x - W_ / 2 - 70, y, z + 70), (x - W_ / 2, y, z + H_ - 4), 3, 4)
# 环绕厂房的管架：两层管架沿四边走，若干管子爬上屋顶
RING = [(x - W_ / 2 - 12, y - D_ / 2 - 12), (x + W_ / 2 + 12, y - D_ / 2 - 12), (x + W_ / 2 + 12, y + D_ / 2 + 12), (x - W_ / 2 - 12, y + D_ / 2 + 12)]
for i in range(4):
    A_, B_ = Vector(RING[i]), Vector(RING[(i + 1) % 4]); d_ = B_ - A_; n_ = int(d_.length // 14)
    for k in range(n_ + 1):
        q = A_ + d_ * (k / n_)
        add_beam(bS, (q.x, q.y, z), (q.x, q.y, z + 24), 0.8)
    for zz, rr_ in ((12, 1.6), (12, 1.0), (24, 2.2), (24, 1.2)):
        off = Vector((-d_.y, d_.x)).normalized() * (rr_ * 2 if rr_ < 2 else -2)
        add_cyl(bP, (A_.x + off.x, A_.y + off.y, z + zz + rr_), (B_.x + off.x, B_.y + off.y, z + zz + rr_), rr_, seg=10)
for k in range(10):
    q = Vector(RING[r18.randint(0, 3)]).lerp(Vector(RING[(r18.randint(0, 3))]), r18.random())
    add_cyl(bP, (q.x, q.y, z + 24), (q.x * 0.9 + x * 0.1, q.y * 0.9 + y * 0.1, z + H_ + 10), 1.2, seg=8)
# 巨型输送管（第17话可以走进去的那根）：从厂房东墙出去，架在支架上，一直通到东边的管廊区 / 空军基地方向
for (yy, zz, rr_, x1_) in ((y - 30, z + 30, 7.0, 980.0), (y + 25, z + 22, 5.0, 900.0)):
    pts = [(x + W_ / 2, yy, zz), (x + W_ / 2 + 80, yy, zz), (x + W_ / 2 + 160, yy - 60, zz + 8), (x1_, yy - 120, zz + 8)]
    for a_, b_ in zip(pts, pts[1:]):
        add_cyl(bP, a_, b_, rr_, seg=18)
        A_, B_ = Vector(a_), Vector(b_); d_ = B_ - A_; n_ = max(1, int(d_.length // 24))
        for k in range(n_ + 1):
            q = A_ + d_ * (k / n_)
            add_beam(bS, (q.x, q.y, z), (q.x, q.y, q.z - rr_), 1.4)
            add_beam(bS, (q.x - 2, q.y, q.z - rr_ - 1), (q.x + 2, q.y, q.z - rr_ - 1), 0.8, 2)
    add_cyl(bK, (pts[-1][0] - 0.5, pts[-1][1], pts[-1][2]), (pts[-1][0] + 0.2, pts[-1][1], pts[-1][2]), rr_ - 0.6, seg=18)   # 管口（暗）
mk("18 粮食生产基地", bF, c18, COL["concrete"]); mk("18 管道", bP, c18, COL["pipe"]); mk("18 管架与钢构", bS, c18, COL["steel"]); mk("18 暗部", bK, c18, COL["black"])
