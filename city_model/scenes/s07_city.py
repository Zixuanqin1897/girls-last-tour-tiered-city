# -*- coding: utf-8 -*-
# 07 城市：沟壑以西 → 联络塔03 塔脚（没有截图；第1卷 p122–139）
# p122–123：一座加油设施——层叠的圆筒罐体，外绕环形走道和螺旋梯，挂满管道和阀门，夹在中层楼之间。
# p127：“这些楼层型城市是更早的人们建的……公共设施”；p128、p132：窄巷两侧是层层叠叠、向巷子悬挑的加建楼，
# 阳台、外挂楼梯、天桥横跨头顶；p137–138：巷子尽头豁然开朗，是联络塔03 塔脚的开阔广场，塔身一侧贴满加建。
# 范围：路线两侧（near_route 本来就留了 ±22 m 的空带）+ 加油塔 + 塔脚广场。检查机位见 spec cameras.check。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("fuel", (0.66, 0.66, 0.62, 1))
rr = random.Random(707)
L1z = Z["L1"]
RT = S["route"][1].get("r14_pts", S["route"][1]["pts"])
i6 = RT.index([-750, -900])                             # 巷口
SEG_B = (Vector(RT[i6]), Vector(RT[i6 + 1]))            # 窄巷（巷口 → 第7话点）
clear_scatter("L1", buffer_path([tuple(RT[i6 - 1]), tuple(RT[i6])], 16))     # 路线从倒楼上过沟，这段路两侧清出通路
T3 = Vector([t for t in CT if t.get("ch") == 8][0]["pos"]); T3R = [t for t in CT if t.get("ch") == 8][0]["r"]

# ------------------------------------------------------------------ 加油塔（p122）：三段圆筒 + 环形走道 + 螺旋梯 + 管道
FX, FY = -715.0, -878.0
clear_scatter("L1", [(FX - 20, FY - 20), (FX + 20, FY - 20), (FX + 20, FY + 20), (FX - 20, FY + 20)])
bf, bfs = bmesh.new(), bmesh.new()
z = L1z
for (r_, h_) in ((7.0, 11.0), (5.6, 9.0), (4.2, 8.0), (2.6, 4.0)):
    add_cyl(bf, (FX, FY, z), (FX, FY, z + h_), r_, seg=28)
    for k in range(3):                                                    # 罐体环箍
        add_cyl(bf, (FX, FY, z + h_ * (k + 1) / 4), (FX, FY, z + h_ * (k + 1) / 4 + 0.35), r_ + 0.15, seg=28)
    if r_ > 3:
        add_ring(bfs, (FX, FY), r_, r_ + 1.4, z + h_ - 0.25, z + h_, seg=28)          # 环形走道
        for k in range(20):
            a = 2 * math.pi * k / 20
            add_beam(bfs, (FX + (r_ + 1.3) * math.cos(a), FY + (r_ + 1.3) * math.sin(a), z + h_), (FX + (r_ + 1.3) * math.cos(a), FY + (r_ + 1.3) * math.sin(a), z + h_ + 1.1), 0.06)
        add_ring(bfs, (FX, FY), r_ + 1.25, r_ + 1.35, z + h_ + 1.05, z + h_ + 1.15, seg=28)
    z += h_
add_sphere(bf, (FX, FY, z), 2.6, squash=0.5)
for k in range(3):                                                        # 顶部排气管
    a = k * 2.1
    add_cyl(bf, (FX + 1.4 * math.cos(a), FY + 1.4 * math.sin(a), z - 2), (FX + 1.4 * math.cos(a), FY + 1.4 * math.sin(a), z + 5 + k), 0.3, seg=8)
add_spiral_stair(bfs, (FX, FY), 7.2, 8.6, L1z, L1z + 11, 1.0, rise=1.0, a0=0.5)
add_spiral_stair(bfs, (FX, FY), 5.8, 7.2, L1z + 11, L1z + 20, 1.0, rise=1.0, a0=2.0)
for k in range(9):                                                        # 外挂竖管、阀门
    a = rr.uniform(0, 6.28); r_ = rr.uniform(0.3, 0.8); top = L1z + rr.uniform(8, 26)
    px, py = FX + (7.6 + r_) * math.cos(a), FY + (7.6 + r_) * math.sin(a)
    add_cyl(bf, (px, py, L1z), (px, py, top), r_, seg=10)
    add_cyl(bf, (px, py, top), (FX + 4 * math.cos(a), FY + 4 * math.sin(a), top), r_, seg=10)
    add_cyl(bf, (px - 0.6, py, L1z + 1.6), (px + 0.6, py, L1z + 1.6), r_ + 0.4, seg=10)
for k in range(4):                                                        # 脚下的小罐、加油机
    a = 0.6 + k * 0.5
    px, py = FX + 13 * math.cos(a), FY + 13 * math.sin(a)
    if k < 2:
        add_cyl(bf, (px, py, L1z + 1.5), (px + 6, py, L1z + 1.5), 1.5, seg=16)
    else:
        add_box(bf, (px, py, L1z + 1.0), (1.0, 0.7, 2.0)); add_beam(bfs, (px, py + 0.4, L1z + 1.6), (px + 0.8, py + 1.6, L1z + 0.2), 0.08)
mk("07 加油塔", bf, lc("L1", "精修"), COL["fuel"]); mk("07 加油塔_走道楼梯", bfs, lc("L1", "精修"), COL["steel"])

# ------------------------------------------------------------------ 窄巷两侧的层叠加建楼（向巷子悬挑，阳台、外挂楼梯、天桥、电线）
bk, bk2, bkw, bks = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
A, B = SEG_B; L = (B - A).length; d = (B - A).normalized(); n = Vector((-d.y, d.x))
rz = math.atan2(d.y, d.x)
clear_scatter("L1", buffer_path([tuple(A[:2]), tuple(B[:2])], 30))           # 先清掉巷子两侧 30 m 内的随机楼块，再按巷道重新排
tops = {-1: [], 1: []}
u = 6.0
while u < L - 30:                                                         # 最后 30 m 让给塔脚广场
    w_ = rr.uniform(8, 14)
    for s in (-1, 1):
        off = rr.uniform(12.5, 15)                                        # 楼面离路线中线（巷宽约 20–25 m）
        zc = L1z; depth = rr.uniform(9, 13); out = 0.0
        nst = rr.randint(3, 6)
        for k in range(nst):                                              # 每层体块往巷子里多挑一点
            h_ = rr.uniform(6, 13)
            out = min(out + rr.uniform(-0.5, 1.6), 4.0) if k else 0.0
            cx = A + d * (u + w_ / 2 + rr.uniform(-1, 1)) + n * s * (off - out + depth / 2)
            ww = w_ * rr.uniform(0.75, 1.0)
            building(bk if rr.random() < .6 else bk2, bks, bkw, (cx.x, cx.y, zc + h_ / 2), (ww, depth, h_), rz, "apt", 2)
            face = A + d * (u + w_ / 2) + n * s * (off - out)
            if rr.random() < 0.5:                                         # 阳台 + 栏杆
                bz = zc + h_ * rr.uniform(0.3, 0.7)
                add_box(bks, (face.x - n.x * s * 0.8, face.y - n.y * s * 0.8, bz), (ww * 0.6, 1.6, 0.25), rz)
                add_box(bks, (face.x - n.x * s * 1.55, face.y - n.y * s * 1.55, bz + 0.55), (ww * 0.6, 0.08, 1.0), rz)
            if rr.random() < 0.6:                                         # 空调外机、招牌
                add_box(bks, (face.x - n.x * s * 0.5, face.y - n.y * s * 0.5, zc + rr.uniform(2, h_ - 1)), (0.9, 1.0, 0.7), rz)
            zc += h_
        tops[s].append((u + w_ / 2, zc, off))
        if rr.random() < 0.35:                                            # 外挂之字楼梯（贴楼面）
            f0 = A + d * (u + 1) + n * s * (off - 0.8)
            zz = L1z; k = 0
            while zz < min(zc - 3, L1z + 30):
                p0 = f0 + d * (0 if k % 2 == 0 else 4); p1 = f0 + d * (4 if k % 2 == 0 else 0)
                add_beam(bks, (p0.x, p0.y, zz), (p1.x, p1.y, zz + 3), 1.0, 0.2)
                zz += 3; k += 1
        if rr.random() < 0.5:                                             # 底层卷帘门/店面
            f0 = A + d * (u + w_ / 2) + n * s * (off - 0.05)
            add_box(bkw, (f0.x, f0.y, L1z + 1.6), (w_ * 0.6, 0.3, 3.2), rz)
    u += w_ + rr.uniform(0, 2.5)
for k in range(9):                                                        # 头顶天桥（两侧楼之间）
    uu = rr.uniform(8, L - 8); zz = L1z + rr.uniform(12, 36)
    p0 = A + d * uu + n * 11; p1 = A + d * uu - n * 11
    add_beam(bks, (p0.x, p0.y, zz), (p1.x, p1.y, zz), 2.2, 0.5)
    for s in (-1, 1):
        q0 = p0 + (p1 - p0) * 0.0 + d * (s * 1.1); q1 = p1 + d * (s * 1.1)
        add_beam(bks, (q0.x, q0.y, zz + 1.1), (q1.x, q1.y, zz + 1.1), 0.06)
for k in range(16):                                                       # 横跨巷子的电线（略下垂）
    uu = rr.uniform(0, L); zz = L1z + rr.uniform(7, 20)
    p0 = A + d * uu + n * 12.5; p1 = A + d * (uu + rr.uniform(-6, 6)) - n * 12.5
    m = (p0 + p1) / 2
    add_beam(bks, (p0.x, p0.y, zz), (m.x, m.y, zz - 1.2), 0.05); add_beam(bks, (m.x, m.y, zz - 1.2), (p1.x, p1.y, zz), 0.05)
mk("07 巷道加建楼", bk, lc("L1", "精修"), COL["informal"]); mk("07 巷道加建楼2", bk2, lc("L1", "精修"), COL["bld2"])
mk("07 巷道加建楼_窗", bkw, lc("L1", "精修"), COL["win"]); mk("07 巷道钢构（阳台/楼梯/天桥/电线）", bks, lc("L1", "精修"), COL["steel"])

# ------------------------------------------------------------------ 塔脚广场（p137–138）：联络塔03 西南面，铺地分格 + 路灯 + 车挡 + 少量杂物
PC = T3 + (Vector(RT[i6 + 1]) - T3).normalized() * (T3R + 48)          # 塔边 → 巷口之间
PR = 42.0
pl = [(PC.x + PR * math.cos(a / 16 * 6.283), PC.y + PR * math.sin(a / 16 * 6.283)) for a in range(16)]
clear_scatter("L1", pl)
bp, bpl = bmesh.new(), bmesh.new()
add_cyl(bp, (PC.x, PC.y, L1z), (PC.x, PC.y, L1z + 0.15), PR, seg=32)
for k in range(-4, 5):                                                    # 铺地分缝
    add_box(bp, (PC.x + k * 9, PC.y, L1z + 0.2), (0.3, 2 * math.sqrt(max(PR * PR - (k * 9) ** 2, 1)), 0.1))
    add_box(bp, (PC.x, PC.y + k * 9, L1z + 0.2), (2 * math.sqrt(max(PR * PR - (k * 9) ** 2, 1)), 0.3, 0.1))
for k in range(10):                                                       # 环形路灯
    a = k / 10 * 6.283
    px, py = PC.x + (PR - 3) * math.cos(a), PC.y + (PR - 3) * math.sin(a)
    add_beam(bpl, (px, py, L1z), (px, py, L1z + 7), 0.2); add_beam(bpl, (px, py, L1z + 7), (px - 1.2 * math.cos(a), py - 1.2 * math.sin(a), L1z + 7.3), 0.12)
    add_box(bpl, (px - 1.4 * math.cos(a), py - 1.4 * math.sin(a), L1z + 7.1), (0.6, 0.6, 0.3))
for k in range(18):                                                       # 车挡、杂物、废车
    px, py = PC.x + rr.uniform(-PR * .7, PR * .7), PC.y + rr.uniform(-PR * .7, PR * .7)
    if rr.random() < 0.3:
        add_box(bpl, (px, py, L1z + 0.9), (4.2, 1.8, 1.5), rr.uniform(0, 3)); add_box(bpl, (px, py, L1z + 2.0), (2.2, 1.6, 0.8), rr.uniform(0, 3))
    else:
        add_box(bpl, (px, py, L1z + 0.4), (rr.uniform(0.5, 2), rr.uniform(0.5, 1.5), rr.uniform(0.5, 1.2)), rr.uniform(0, 3))
reserve("07塔脚广场", "L1", pl, 20)
mk("07 塔脚广场", bp, lc("L1", "精修"), COL["concrete"]); mk("07 广场路灯与杂物", bpl, lc("L1", "精修"), COL["steel"])
