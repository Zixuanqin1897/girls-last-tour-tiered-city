# -*- coding: utf-8 -*-
# 20 月光（截图“20 月光”“20 月光2”；第3卷 印刷 p63–78）。两人“一直往高处走”，到了一座斜塔顶上的平台：积雪、碎瓶子、断栏杆，
# 四周伸出断掉的细杆；头顶是 L3 采光井（斜塔顶伸进 L3 的采光井），能看到满月。
# 截图 1：从下方仰看悬挑在夜空里的塔顶平台，下面是交错的断梁、斜柱和几层小挑台；截图 2：站在平台上，积雪的破损台面和栏杆。
# 替换占位“20 斜塔”（主脚本里它的 R 调用照常跑）。塔身是倾角约 24° 的格构塔，塔顶平台略高于 L3 楼面。
PLACEHOLDER_OFF.add("20 斜塔")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
r20 = random.Random(2001)
c20 = lc("L2", "精修")
b20, bS20, bN20, bX20 = (bmesh.new() for _ in range(4))      # 塔身/平台 / 钢杆 / 积雪 / 杂物
BASE = Vector((-45, 800, Z["L2"]))                                # 塔基在采光井西北（避开第19话墓碑墙）
ZT = Z["L3"] + 20                                              # 平台面
TOP = Vector((45, 780, ZT))
AX = (TOP - BASE).normalized(); H = (TOP - BASE).length
U = AX.cross(Vector((0, 0, 1))).normalized(); V = AX.cross(U).normalized()
HWT = 10.0
def TP(s, a, b):                                                # 塔身局部：沿轴 s，截面 (a, b)
    return BASE + AX * s + U * a + V * b
CORN = [(-HWT, -HWT), (HWT, -HWT), (HWT, HWT), (-HWT, HWT)]
for (a, b) in CORN:                                            # 四根主柱（伸出平台以上、断在不同高度）
    add_beam(b20, TP(-4, a, b), TP(H + r20.uniform(4, 16), a, b), 2.6)
s = 14.0
while s < H - 4:                                               # 每 14 m 一圈横梁 + 交叉斜撑，随机缺件
    for k in range(4):
        a0, b0 = CORN[k]; a1, b1 = CORN[(k + 1) % 4]
        if r20.random() < 0.85:
            add_beam(b20, TP(s, a0, b0), TP(s, a1, b1), 1.4, 1.8)
        if r20.random() < 0.55:
            add_beam(bS20, TP(s - 14, a0, b0), TP(s, a1, b1), 0.6)
        if r20.random() < 0.25:                                # 局部外墙板：沿倾斜的塔面贴在两根主柱外侧，不按世界坐标竖直摆，否则会离开塔面悬空
            nm_ = (U * ((a0 + a1) / 2) + V * ((b0 + b1) / 2)).normalized()
            q_ = [TP(s - 13, a0, b0), TP(s - 13, a1, b1), TP(s - 1, a1, b1), TP(s - 1, a0, b0)]
            vs_ = [b20.verts.new(p_ + nm_ * o_) for o_ in (1.6, 1.0) for p_ in q_]
            for f_ in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                b20.faces.new([vs_[i] for i in f_])
    s += 14.0
for k in range(3):                                             # 塔身上的几层小挑台（截图 1 平台下面那几层）
    zz = ZT - 12 - k * 13; sp = BASE + AX * ((zz - BASE.z) / AX.z)
    c_ = sp + Vector((14 + k * 3, r20.uniform(-6, 6), 0))
    add_box(b20, (c_.x, c_.y, zz), (16 + k * 4, 9, 1.2))
    add_beam(bS20, (c_.x + 8, c_.y, zz - 0.6), (sp.x, sp.y, zz - 9), 0.7)
# ------------------------------------------------------------------ 塔顶平台：向西悬挑，板下 3 根大梁 + 斜撑，挂着断杆
DC = TOP + Vector((16, -2, 0))                                  # 平台向东悬挑
DW, DD = 40.0, 24.0
add_box(b20, (DC.x, DC.y, ZT - 0.8), (DW, DD, 1.6))
for k in range(5):                                             # 板边参差（掉了几块）；每块至少搭进平台 0.5 m，避免悬空
    off_ = r20.uniform(1, 5); w_ = r20.uniform(2, 9); off_ = min(off_, w_ / 2 - 0.5)
    add_box(b20, (DC.x + DW / 2 + off_, DC.y - DD / 2 + 3 + k * 4.5, ZT - 0.8), (w_, 4, 1.6))
add_box(bN20, (DC.x + 1, DC.y, ZT + 0.25), (DW - 6, DD - 5, 0.5))          # 积雪
for k in range(10):
    add_box(bN20, (DC.x + r20.uniform(-18, 18), DC.y + r20.uniform(-10, 10), ZT + 0.5), (r20.uniform(2, 6), r20.uniform(1.5, 4), r20.uniform(0.3, 0.9)), r20.uniform(0, 3))
for o in (-8, 0, 8):
    add_beam(b20, (TOP.x - 8, DC.y + o, ZT - 3), (DC.x + DW / 2 - 2, DC.y + o, ZT - 3), 1.2, 2.6)
    add_beam(bS20, (TOP.x + 2, DC.y + o, ZT - 22), (DC.x + DW / 2 - 6, DC.y + o, ZT - 4), 0.7)
for k in range(14):                                            # 板下挂着的断杆、钢筋
    x_, y_ = DC.x + r20.uniform(-DW / 2, DW / 2), DC.y + r20.uniform(-DD / 2, DD / 2)
    add_beam(bS20, (x_, y_, ZT - 1.3), (x_ + r20.uniform(-2, 2), y_ + r20.uniform(-2, 2), ZT - r20.uniform(4, 14)), 0.18)   # 上端伸进板底，不留缝
# 栏杆：北、西、南边，局部缺失、弯折
def rail(p0, p1):
    p0, p1 = Vector(p0), Vector(p1); n_ = int((p1 - p0).length // 2.2)
    for k in range(n_ + 1):
        q = p0 + (p1 - p0) * (k / max(n_, 1))
        add_beam(bS20, (q.x, q.y, ZT), (q.x, q.y, ZT + 1.1), 0.08)
    add_beam(bS20, (p0.x, p0.y, ZT + 1.1), (p1.x, p1.y, ZT + 1.1), 0.08); add_beam(bS20, (p0.x, p0.y, ZT + 0.55), (p1.x, p1.y, ZT + 0.55), 0.06)
x0_, x1_, y0_, y1_ = DC.x - DW / 2 + 1, DC.x + DW / 2 - 1, DC.y - DD / 2 + 1, DC.y + DD / 2 - 1
rail((x0_ + 4, y1_), (x0_ + 16, y1_)); rail((x0_ + 22, y1_), (x1_ - 4, y1_))
rail((x0_, y0_ + 3), (x0_, y0_ + 9)); rail((x0_, y0_ + 14), (x0_, y1_ - 2))
rail((x0_ + 6, y0_), (x0_ + 14, y0_)); rail((x0_ + 19, y0_), (x1_ - 3, y0_ + 1.5))
bent = Vector((x0_ + 16, y1_, ZT + 1.1)); add_beam(bS20, bent, bent + Vector((-1.5, 2.5, -0.8)), 0.08)   # 弯出去的一截
# 四周伸出的断杆（截图 1 平台上方那几根细长斜杆）
for k in range(11):
    x_, y_ = DC.x + r20.uniform(-DW / 2, DW / 2), DC.y + r20.uniform(-DD / 2, DD / 2)
    h1 = r20.uniform(5, 18); lean = Vector((r20.uniform(-1, 1), r20.uniform(-1, 1), 0)) * h1 * r20.uniform(0.05, 0.35)
    m = Vector((x_, y_, ZT)) + lean * 0.5 + Vector((0, 0, h1 * 0.6))
    add_beam(bS20, (x_, y_, ZT), m, r20.uniform(0.25, 0.7))
    add_beam(bS20, m, m + lean + Vector((0, 0, h1 * 0.4)), r20.uniform(0.15, 0.5))
# 平台上的杂物：箱子、碎瓶（第20话捡瓶子喝“月光”）
for k in range(8):
    add_box(bX20, (DC.x + r20.uniform(-15, 15), DC.y + r20.uniform(-8, 8), ZT + 0.6), (r20.uniform(0.6, 2), r20.uniform(0.6, 2), r20.uniform(0.5, 1.2)), r20.uniform(0, 3))
for k in range(9):
    x_, y_ = DC.x + r20.uniform(-6, 6), DC.y + r20.uniform(-5, 5)
    add_cyl(bX20, (x_, y_, ZT + 0.5), (x_, y_, ZT + 0.85), 0.09, seg=8)
mk("20 斜塔与平台", b20, c20, COL["concrete"]); mk("20 钢杆与栏杆", bS20, c20, COL["steel"])
mk("20 积雪", bN20, c20, COL["snow"]); mk("20 杂物", bX20, c20, COL["tank"])
