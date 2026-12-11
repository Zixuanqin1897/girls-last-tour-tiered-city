# -*- coding: utf-8 -*-
# 33 水路：地下水路的检查井（精度要求低；第5卷 p005–021，考证 Q3d）。没有截图。
#   p009：雪原上一个巨大的、斜着的圆形进水口；p011–014：垂直的深竖井，两人用绳子吊桶下去打水；
#   p021：水路在地面以下笔直地穿过雪原，上面每隔一段一个圆形检查井，沿途有路灯；石碑上写着“从这里往西走，城市西北尽头有一台电梯”（p020）。
# 替换占位“33 水路检查井”。水路走向用 spec drainage 里的 waterway（东→西）。
PLACEHOLDER_OFF.add("33 水路检查井")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("stone", (0.50, 0.49, 0.47, 1))
r33 = random.Random(3301)
c33 = lc("L4", "精修")
bC, bK, bS, bL = (bmesh.new() for _ in range(4))                # 混凝土 / 暗部 / 钢构 / 灯
Z4 = Z["L4"]
WP = [d for d in S["drainage"] if d["kind"] == "waterway"][0]["pts"]
x33, y33, _ = P(33)
for a_, b_ in zip(WP, WP[1:]):
    A_, B_ = Vector(a_), Vector(b_); d_ = B_ - A_; n_ = max(1, int(d_.length / 90)); nn = Vector((-d_.y, d_.x)).normalized()
    for k in range(n_):
        q = A_ + d_ * (k / n_)
        if not on_plate(q.x, q.y, "L4") or math.hypot(q.x - x33, q.y - y33) < 40:
            continue
        add_ring(bC, (q.x, q.y), 2.2, 3.3, Z4, Z4 + 0.7, seg=20)                            # 井圈
        if r33.random() < 0.8:
            add_cyl(bS, (q.x, q.y, Z4 + 0.55), (q.x, q.y, Z4 + 0.75), 2.3, seg=20)          # 井盖
        else:
            add_cyl(bK, (q.x, q.y, Z4 + 0.05), (q.x, q.y, Z4 + 0.1), 2.2, seg=20)           # 掀开的（黑）
            add_cyl(bS, (q.x + 3.6, q.y + 0.5, Z4 + 0.1), (q.x + 3.6, q.y + 0.5, Z4 + 0.3), 2.3, seg=20)
        p_ = q + nn * 9                                                                      # 路灯（沿水路一侧）
        add_beam(bL, (p_.x, p_.y, Z4), (p_.x, p_.y, Z4 + 8), 0.25)
        add_beam(bL, (p_.x, p_.y, Z4 + 8), (p_.x - nn.x * 2.5, p_.y - nn.y * 2.5, Z4 + 8.3), 0.15)
        add_box(bK, (p_.x - nn.x * 2.7, p_.y - nn.y * 2.7, Z4 + 7.9), (0.9, 0.9, 0.5))
    add_beam(bC, (A_.x, A_.y, Z4 + 0.05), (B_.x, B_.y, Z4 + 0.05), 6, 0.1)                   # 地面上隐约的一道（暗渠顶板）
# 巨大的斜进水口（p009）：倾斜的圆筒口 + 格栅
P0 = Vector((x33 - 6, y33, Z4 - 10)); P1 = Vector((x33 + 10, y33 + 4, Z4 + 7))
add_cyl(bC, P0, P1, 15, seg=28)
add_cyl(bK, P1 - (P1 - P0).normalized() * 0.4, P1 + (P1 - P0).normalized() * 0.1, 13.2, seg=28)
for k in range(-4, 5):
    o = Vector((0, k * 2.8, 0))
    add_beam(bS, P1 + o + Vector((-6, 0, 3)), P1 + o + Vector((6, 0, -3)), 0.25)
# 竖井（p011–014）：井圈 + 绞车架
SX, SY = x33 - 40, y33 + 18
add_ring(bC, (SX, SY), 4, 5.5, Z4, Z4 + 1.0, seg=24); add_cyl(bK, (SX, SY, Z4 + 0.05), (SX, SY, Z4 + 0.1), 4, seg=24)
for s_ in (-1, 1):
    add_beam(bS, (SX + s_ * 5, SY - 3, Z4), (SX + s_ * 1, SY, Z4 + 6), 0.2); add_beam(bS, (SX + s_ * 5, SY + 3, Z4), (SX + s_ * 1, SY, Z4 + 6), 0.2)
add_beam(bS, (SX - 1, SY, Z4 + 6), (SX + 1, SY, Z4 + 6), 0.3)
# 石碑（p020）
add_box(bC, (x33 - 20, y33 - 22, Z4 + 1.8), (3.2, 0.8, 3.6), 0.2)
mk("33 检查井与暗渠", bC, c33, COL["concrete"]); mk("33 暗部", bK, c33, COL["black"]); mk("33 井盖与钢构", bS, c33, COL["steel"]); mk("33 路灯", bL, c33, COL["steel"])
