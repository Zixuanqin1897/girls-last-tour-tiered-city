# -*- coding: utf-8 -*-
# 35 美术：复制美术史博物馆（精度要求低；第5卷 p045–063）。没有截图。
#   p046–048：雪原上一座又长又低的大建筑，立面是一道道横向的退台线脚，还有一段很大的弧墙；
#   p049–057：里面是陈列雕像和画的长廊、宽大的楼梯、玻璃方格天窗；p061–062：外面是圆形的广场，中间立着一块高高的黑色石板，路灯。
# 替换占位“35 复制美术史博物馆”：环形三层退台 + 方格天窗屋顶 + 东南和西两个入口；环内圆形广场 + 黑色石板。
PLACEHOLDER_OFF.add("35 复制美术史博物馆")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("museum", (0.84, 0.83, 0.80, 1))
r35 = random.Random(3501)
c35 = lc("L3", "精修")
bM, bK, bG, bS = (bmesh.new() for _ in range(4))                # 主体 / 暗部（门、石板） / 天窗格 / 广场与灯
x, y, z = P(35)
SEG = 64
DOORS = (math.radians(-40), math.radians(180))                    # 东南（34 那边过来）、西（往 36 去）
def ring_part(r0, r1, z0, z1, gap=0.0):
    for k in range(SEG):
        a0, a1 = k / SEG * 6.283, (k + 1) / SEG * 6.283; am = (a0 + a1) / 2
        if gap and any(abs(((am - d + 3.1416) % 6.283) - 3.1416) < gap for d in DOORS):
            continue
        vs = [(x + r_ * math.cos(a_), y + r_ * math.sin(a_)) for (r_, a_) in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
        extrude_poly(bM, vs[::-1], z0, z1)
ring_part(44, 72, z, z + 14, gap=0.13)                            # 一层（入口处断开）
ring_part(48, 69, z + 14, z + 23, gap=0.13)                       # 二层退台
ring_part(51, 66, z + 23, z + 29)                                 # 三层（门上方连起来）
for zz in (z + 4.5, z + 9, z + 14, z + 18.5, z + 23):              # 外立面的横向线脚
    rr_ = 72.4 if zz <= z + 14 else 69.4
    add_ring(bM, (x, y), rr_ - 0.4, rr_ + 0.4, zz - 0.3, zz + 0.3, seg=SEG)
for k in range(SEG):                                              # 屋顶的方格天窗（暗的格线）
    a = k / SEG * 6.283
    add_beam(bG, (x + 52 * math.cos(a), y + 52 * math.sin(a), z + 29.1), (x + 65 * math.cos(a), y + 65 * math.sin(a), z + 29.1), 0.25, 0.2)
for rr_ in (55, 58.5, 62):
    add_ring(bG, (x, y), rr_ - 0.12, rr_ + 0.12, z + 29.0, z + 29.2, seg=SEG)
for d in DOORS:                                                   # 入口：穿过环楼的门道（门道里是暗的门框，通道本身留空）
    for s_ in (-1, 1):
        q = Vector((x + 72.5 * math.cos(d + s_ * 0.12), y + 72.5 * math.sin(d + s_ * 0.12)))
        add_box(bK, (q.x, q.y, z + 7), (2.0, 2.0, 14), d)
# 环内的圆形广场（p061）：低矮的圆环矮墙 + 中间的黑色石板（p062）+ 路灯
add_ring(bS, (x, y), 22, 23.5, z, z + 1.2, seg=48)
add_box(bK, (x, y, z + 9), (2.4, 6, 18), 0.3)
for k in range(6):
    a = k / 6 * 6.283 + 0.25
    px, py = x + 34 * math.cos(a), y + 34 * math.sin(a)
    add_beam(bS, (px, py, z), (px, py, z + 7), 0.2); add_sphere(bS, (px, py, z + 7.4), 0.5)
mk("35 博物馆", bM, c35, COL["museum"]); mk("35 门洞与黑石板", bK, c35, COL["black"]); mk("35 天窗格", bG, c35, COL["dark"]); mk("35 广场与路灯", bS, c35, COL["concrete"])
