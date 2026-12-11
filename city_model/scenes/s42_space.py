# -*- coding: utf-8 -*-
# 42 宇宙：宇宙设施（精度要求低；第6卷 p025–043，考证 Q7b）。没有截图。
#   p025–026：爬上斜坡，穿过一条点着灯的长隧道；p027–028：一枚巨大的火箭立在高大的厂房里，屋顶有一个大圆形开口；
#   p029–031：一扇画着星图的门，里面是太阳系模型的天象厅；p033：有长窗和控制台的控制室；p034–039：发射架的楼梯和走道，后来塌了一段。
# 替换占位“42 宇宙设施”。
PLACEHOLDER_OFF.add("42 宇宙设施")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("rocket", (0.88, 0.87, 0.84, 1))
r42 = random.Random(4201)
c42 = lc("L5", "精修")
bH, bR, bS, bK, bD = (bmesh.new() for _ in range(5))            # 厂房与建筑 / 火箭 / 钢构 / 暗部 / 天象厅
x, y, z = P(42)
# ------------------------------------------------------------------ 火箭厂房：四面高墙（南面有大门）+ 屋顶大圆口；中间立着火箭和发射架
HX, HY, HW, HH = x + 20, y + 15, 56.0, 104.0
for (cx, cy, w_, d_) in ((HX, HY + HW / 2, HW, 3), (HX - HW / 2, HY, 3, HW), (HX + HW / 2, HY, 3, HW)):
    add_box(bH, (cx, cy, z + HH / 2), (w_, d_, HH))
for s_ in (-1, 1):                                                                        # 南面：两扇巨型推拉门拉开了，中间 34 m 宽的口一直开到顶
    add_box(bH, (HX + s_ * (HW / 2 - 5), HY - HW / 2, z + HH / 2), (10, 3, HH))
    add_box(bH, (HX + s_ * (HW / 2 + 9), HY - HW / 2 - 3, z + HH * 0.45), (18, 2, HH * 0.9))
add_ring(bH, (HX, HY), 17, HW / 2 * 1.41, z + HH, z + HH + 2.5, seg=40)                  # 屋顶：中间 r=17 的圆口
for zz in range(int(z) + 20, int(z + HH), 20):                                            # 墙上的横向走道
    add_box(bS, (HX, HY + HW / 2 - 3, zz), (HW - 6, 3, 0.4))
RX, RY = HX - 4, HY + 4
add_cyl(bR, (RX, RY, z + 8), (RX, RY, z + 78), 5.5, seg=24)                              # 火箭：箭体 + 整流罩 + 尾段 + 尾翼
add_cyl(bR, (RX, RY, z + 78), (RX, RY, z + 92), 5.5, seg=24, r2=0.6)
add_cyl(bR, (RX, RY, z + 2), (RX, RY, z + 8), 4.0, seg=24, r2=5.5)
for k in range(4):
    a = k * 1.5708 + 0.785
    add_box(bR, (RX + 6.5 * math.cos(a), RY + 6.5 * math.sin(a), z + 9), (5, 0.6, 9), a)
for k in range(5):                                                                        # 箭体上的分段环（暗）
    add_ring(bK, (RX, RY), 5.5, 5.62, z + 20 + k * 12, z + 20.6 + k * 12, seg=24)
lattice_col(bS, (RX + 14, RY, z), 96, a=7.0, step=4.0, w=0.5, wd=0.2)                    # 发射架
for zz in (z + 30, z + 52, z + 74):                                                       # 发射架伸出的摆臂 / 走道
    add_box(bS, (RX + 8.5, RY, zz), (5.5, 2.4, 0.5))
    add_beam(bS, (RX + 6, RY - 1.2, zz + 1.1), (RX + 11, RY - 1.2, zz + 1.1), 0.06)
add_box(bH, (RX, RY, z + 1), (20, 20, 2))                                                # 发射台
# ------------------------------------------------------------------ 天象厅（p029–031）：圆顶 + 画着星图的门
DX, DY = x - 55, y + 55
add_cyl(bD, (DX, DY, z), (DX, DY, z + 12), 22, seg=32); add_sphere(bD, (DX, DY, z + 12), 22, 0.75)
add_box(bK, (DX + 22.2, DY, z + 4), (0.6, 5, 8))
# 控制室（p033）：两层长楼，二层一整条长窗
CX, CY = x + 10, y - 50
add_box(bH, (CX, CY, z + 8), (70, 16, 16)); add_box(bK, (CX, CY - 8.05, z + 12), (64, 0.2, 3.2))
# 进场的隧道（p025–026）：从 41 那边过来的路上，一段有顶的隧道（中间可以通行），两侧堆着斜坡土方
TA, TB = Vector((x - 140, y + 58, z)), Vector((x - 95, y + 40, z))
d_ = TB - TA; nn = Vector((-d_.y, d_.x, 0)).normalized()
for s_ in (-1, 1):
    add_beam(bH, TA + nn * s_ * 7 + Vector((0, 0, 4.5)), TB + nn * s_ * 7 + Vector((0, 0, 4.5)), 2.0, 9)
    add_beam(bH, TA + nn * s_ * 18 + Vector((0, 0, 3)), TB + nn * s_ * 18 + Vector((0, 0, 3)), 20, 6)   # 两侧的坡（土方）
add_beam(bH, TA + Vector((0, 0, 9.5)), TB + Vector((0, 0, 9.5)), 16, 1.2)
n_ = int(d_.length // 8)
for k in range(n_ + 1):
    q = TA + d_ * (k / n_)
    add_box(bK, q + Vector((0, 0, 8.5)), (0.6, 0.6, 0.3))                                 # 隧道顶的灯
# 塌掉的一段走道（p038–039）：从发射架斜落到地上
add_beam(bS, (RX + 18, RY - 20, z + 50), (RX + 40, RY - 50, z + 1), 2.4, 0.5)
mk("42 火箭厂房与控制室", bH, c42, COL["concrete"]); mk("42 火箭", bR, c42, COL["rocket"]); mk("42 发射架与走道", bS, c42, COL["steel"])
mk("42 暗部", bK, c42, COL["black"]); mk("42 天象厅", bD, c42, COL["concrete"])
