# -*- coding: utf-8 -*-
# 41（路上）（截图是漫画分格；第6卷 p004–010，考证 Q7b）：电梯出口之后是露天、暴风雪的高处——雪原上林立的高柱（大多斜着、交叉），
# 柱顶之间挂着残骸和断板（仰看时像头顶压着一片），地上是一排排 T 形短桩；“还好有这些柱子，积雪没那么多”。
# 已确认的“41 高墙与塔吊”保留；这里在墙前面加斜柱林、挂着的残板、T 形桩。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
r41 = random.Random(4101)
c41 = lc("L5", "精修")
bP, bH, bT = (bmesh.new() for _ in range(3))                      # 斜柱 / 挂着的残板 / T 形桩
X41, Y41, Z5 = P(41)
TOPS = []
# 两侧“高墙”的占地（第6卷 p007 上格：“有种半成品的感觉”）：x = X41±70、厚 16、y = Y41+20…+220
WALLS = [(X41 + s_ * 70, Y41 + 120, 16.0, 200.0) for s_ in (-1, 1)]
def _in_wall(q, m=0.0):
    return any(abs(q.x - wx) < wd / 2 + m and abs(q.y - wy) < wl / 2 + m and q.z < Z5 + 185 for (wx, wy, wd, wl) in WALLS)
def _clip_to_walls(p0, p1, m):
    for k in range(1, 41):
        q = p0 + (p1 - p0) * (k / 40)
        if _in_wall(q, m):
            return p0 + (p1 - p0) * max(0.05, (k - 1) / 40)
    return p1
for k in range(70):
    x_, y_ = X41 + r41.uniform(-90, 90), Y41 + r41.uniform(-60, 150)
    if not on_plate(x_, y_, "L5") or (y_ > Y41 + 20 and abs(abs(x_ - X41) - 70) < 12):   # 别插进高墙
        continue
    a_ = r41.uniform(0, 6.283); t_ = math.radians(r41.uniform(5, 32)); L_ = r41.uniform(70, 150)
    top = Vector((x_, y_, Z5)) + Vector((math.sin(t_) * math.cos(a_), math.sin(t_) * math.sin(a_), math.cos(t_))) * L_
    rp_ = r41.uniform(1.0, 2.6)
    top = _clip_to_walls(Vector((x_, y_, Z5)), top, rp_ + 1.0)      # 碰到高墙就截在墙面上（斜靠着），不穿进去
    add_beam(bP, (x_, y_, Z5 - 1), top, rp_)
    TOPS.append(top)
for k in range(30):                                                # 柱顶之间挂着的残板、断梁、缆索
    a, b = r41.sample(TOPS, 2)
    if (a - b).length > 70:
        continue
    m = (a + b) / 2 - Vector((0, 0, r41.uniform(4, 18)))
    if r41.random() < 0.6:
        add_beam(bH, m, m + Vector((r41.uniform(-8, 8), r41.uniform(-8, 8), -r41.uniform(2, 10))), r41.uniform(8, 22), r41.uniform(0.8, 1.6))
    add_beam(bH, a, m, 0.25); add_beam(bH, m, b, 0.25)
    add_beam(bH, a, b - Vector((0, 0, r41.uniform(0, 6))), 1.0, 1.4)
for k in range(10):                                                # 垂下来的长残骸
    a = r41.choice(TOPS); L_ = r41.uniform(20, 60)
    add_beam(bH, a, a - Vector((r41.uniform(-6, 6), r41.uniform(-6, 6), L_)), r41.uniform(3, 9), 0.8)
for i in range(8):                                                 # 地上的 T 形短桩（一排排，部分歪倒）
    for j in range(5):
        x_, y_ = X41 - 60 + i * 16 + r41.uniform(-3, 3), Y41 - 40 + j * 22 + r41.uniform(-3, 3)
        if not on_plate(x_, y_, "L5") or r41.random() < 0.3:
            continue
        h_ = r41.uniform(3, 7); tl = Vector((r41.uniform(-1, 1), r41.uniform(-1, 1), 0)) * (r41.uniform(0, 2.5) if r41.random() < 0.3 else 0)
        top = Vector((x_, y_, Z5 + h_)) + tl
        add_beam(bT, (x_, y_, Z5), top, 0.7)
        add_beam(bT, top - Vector((2.5, 0, 0)), top + Vector((2.5, 0, 0)), 0.6, 0.8)
mk("41 斜柱林", bP, c41, COL["pillar"]); mk("41 挂着的残骸", bH, c41, COL["steel"]); mk("41 T形桩", bT, c41, COL["concrete"])

# ================================================================== 两侧的高墙（粗糙的实墙 + 外侧楼体）
if "41 高墙与塔吊" in LM:                                                     # 从占位 bmesh 里删掉两块墙（地标物体在场景模块之后才建）；只删整块落在墙体范围里的连通块，塔吊不动
    _bm = LM["41 高墙与塔吊"][0]; _bm.verts.index_update(); _kill = []
    for isl in _islands(_bm):
        if all(_in_wall(v.co, 0.6) for v in isl):
            _kill.extend(isl)
    bmesh.ops.delete(_bm, geom=_kill, context="VERTS")
    print("41：删掉占位高墙 %d 个顶点" % len(_kill))
w41 = random.Random(4119)
# 实墙（截图 41 右边是一整面厚重的墙，开敞的骨架表现不出这种厚重感），但：
#   墙面粗糙——墙板按层按开间高低凹凸、少量暗洞、每两层一道挑出的楼层线（上面积雪、下面冰棱）、挂着的小房间和残板、竖管、墙顶参差；
#   不突兀——墙外侧接上逐级降低的楼体（读作两栋巨楼朝街的外墙），两端是断开的楼体（柱头、钢筋外露），墙脚有斜撑、瓦砾、雪堆。
bWs, bWp, bWk, bWc, bWn = (bmesh.new() for _ in range(5))      # 墙体 / 墙板凹凸 / 暗洞 / 钢件挂件 / 积雪与冰棱
bWo, bWot, bWow = bmesh.new(), bmesh.new(), bmesh.new()         # 外侧楼体（主体 / 附属件 / 窗）
FH, BAYW = 6.0, 8.0
for (wx, wy, wd, wl) in WALLS:
    side = 1 if wx > X41 else -1                                              # 走廊在 X41 一侧：内立面 x = wx - side*wd/2
    xin = wx - side * wd / 2
    nb = int(wl // BAYW); y0 = wy - wl / 2
    segH = []; hw_ = w41.uniform(105, 130)
    for g in range(0, nb, 4):                                                 # 每 4 开间一段，高度随机游走（缓慢起伏，不是垛口）；两端逐渐降低
        t_ = (g + 2.0) / nb; endf = min(1.0, min(t_, 1 - t_) / 0.2)
        hw_ = max(90, min(140, hw_ + w41.uniform(-12, 12)))
        segH.append(Z5 + 45 + endf * hw_)
    def topz(i):
        return segH[min(i // 4, len(segH) - 1)]
    for i in range(nb):                                                       # 墙体：实心，按段高低
        yc = y0 + (i + 0.5) * BAYW; zt_ = topz(i)
        add_box(bWs, (wx, yc, (Z5 + zt_) / 2), (wd, BAYW + 0.02, zt_ - Z5))
        if w41.random() < 0.5:                                                # 墙顶参差：断块、外露钢筋
            h_ = w41.uniform(1.5, 7); add_box(bWs, (wx + w41.uniform(-3, 3), yc + w41.uniform(-2, 2), zt_ + h_ / 2), (w41.uniform(3, 9), w41.uniform(2, 6), h_))
            for k in range(3):
                q = (wx + w41.uniform(-wd / 2, wd / 2), yc + w41.uniform(-3, 3), zt_)
                add_beam(bWc, q, (q[0] + w41.uniform(-1, 1), q[1] + w41.uniform(-1, 1), zt_ + w41.uniform(3, 9)), 0.2)
        add_box(bWn, (wx, yc, zt_ + 0.35), (wd - 1, BAYW - 0.5, 0.7))
        nl = int((zt_ - Z5) // FH)
        for k in range(nl):                                                   # 内立面：墙板凹凸 / 暗洞
            zc = Z5 + (k + 0.5) * FH; hf = (zc - Z5) / 180.0
            v_ = w41.random()
            if v_ < 0.12 + 0.06 * hf:
                add_box(bWk, (xin - side * 0.05, yc, zc), (0.2, BAYW * w41.uniform(0.4, 0.8), FH * w41.uniform(0.4, 0.8)))
            elif v_ < 0.75:
                dep = w41.uniform(0.2, 1.1)
                add_box(bWp, (xin - side * dep / 2, yc + w41.uniform(-0.6, 0.6), zc + w41.uniform(-0.4, 0.4)), (dep, BAYW * w41.uniform(0.55, 0.95), FH * w41.uniform(0.6, 0.95)))
            if k % 2 == 1 and w41.random() < 0.8:                             # 楼层线：挑出 1.4 m，上面积雪，下面冰棱
                zl = Z5 + (k + 1) * FH
                add_box(bWs, (xin - side * 0.7, yc, zl - 0.3), (1.4, BAYW + 0.02, 0.6))
                if w41.random() < 0.6:
                    add_box(bWn, (xin - side * 0.7, yc, zl + 0.15), (1.3, BAYW * w41.uniform(0.4, 1.0), 0.3))
                for j in range(w41.randint(0, 3)):
                    q = (xin - side * w41.uniform(0.2, 1.3), yc + w41.uniform(-BAYW / 2, BAYW / 2), zl - 0.6)
                    add_cyl(bWn, q, (q[0], q[1], q[2] - w41.uniform(1, 4)), w41.uniform(0.12, 0.3), seg=5, r2=0.03)
    # 外侧：逐级降低的楼体（3–4 级台阶状），让墙读作巨楼朝街的外墙
    for i in range(0, nb, 3):
        yc = y0 + (i + 1.5) * BAYW; zt_ = topz(i); x_ = wx + side * wd / 2; L_ = 3 * BAYW
        for st in range(w41.randint(2, 4)):
            dpt = w41.uniform(14, 26); zt_ = Z5 + (zt_ - Z5) * w41.uniform(0.5, 0.75)
            if zt_ - Z5 < 12:
                break
            cx_ = x_ + side * dpt / 2
            if not on_plate(cx_, yc, "L5"):
                break
            building(bWo, bWot, bWow, (cx_, yc, (Z5 + zt_) / 2), (dpt, L_ * w41.uniform(0.85, 1.0), zt_ - Z5), 0.0, "slab" if st == 0 else "apt", 2)   # 带窗和屋顶杂物
            add_box(bWn, (cx_, yc, zt_ + 0.3), (dpt - 1, L_ * 0.7, 0.6))
            x_ += side * dpt
    for k in range(12):                                                       # 内立面挂着的小房间（带托架）和残板（截图 41 右边那面墙）
        yc = y0 + w41.uniform(10, wl - 10); zz = Z5 + w41.uniform(20, topz(int((yc - y0) // BAYW)) - Z5 - 10)
        xo = xin - side * 3.5
        if w41.random() < 0.55:
            add_box(bWs, (xo, yc, zz), (6, w41.uniform(7, 14), w41.uniform(3.5, 6)))
            add_box(bWn, (xo, yc, zz + 3.2), (5.6, 6, 0.4))
            for s2 in (-1, 1):
                add_beam(bWc, (xin, yc + s2 * 3, zz - 2.5), (xo - side * 2.5, yc + s2 * 3, zz - 2.0), 0.3)
        else:
            add_beam(bWc, (xin, yc, zz), (xo - side * 2, yc, zz - 2), 0.5)
            add_beam(bWc, (xo - side * 2, yc, zz - 2), (xo - side * 2, yc, zz - w41.uniform(6, 16)), 0.15)
            q = (xo - side * 2, yc, zz - w41.uniform(14, 22)); add_box(bWp, q, (w41.uniform(4, 8), w41.uniform(8, 14), 2.5), w41.uniform(-0.3, 0.3))
    for k in range(5):                                                        # 竖管
        yc = y0 + w41.uniform(5, wl - 5); zt_ = topz(int((yc - y0) // BAYW))
        add_cyl(bWc, (xin - side * 1.0, yc, Z5), (xin - side * 1.0, yc, zt_ - w41.uniform(5, 40)), w41.uniform(0.4, 0.9), seg=8)
    for k in range(3):                                                        # 墙顶局部的脚手架
        i = w41.randrange(nb); yc = y0 + (i + 0.5) * BAYW; zt_ = topz(i)
        for (dy, dx) in ((-4, -wd / 2), (4, -wd / 2), (-4, wd / 2), (4, wd / 2)):
            add_beam(bWc, (wx + dx, yc + dy, zt_), (wx + dx, yc + dy, zt_ + 14), 0.25)
        for hz in (5, 10, 14):
            add_beam(bWc, (wx - wd / 2, yc - 4, zt_ + hz), (wx - wd / 2, yc + 4, zt_ + hz), 0.2); add_beam(bWc, (wx + wd / 2, yc - 4, zt_ + hz), (wx + wd / 2, yc + 4, zt_ + hz), 0.2)
    for e_ in (y0, y0 + wl):                                                  # 两端：断开的楼体，柱头和钢筋外露，楼板头垂下
        sg = 1 if e_ > wy else -1
        for k in range(6):
            zz = Z5 + w41.uniform(10, 70)
            add_box(bWs, (wx + w41.uniform(-wd / 2, wd / 2), e_ + sg * w41.uniform(0.5, 3), zz), (w41.uniform(2, 6), w41.uniform(1, 5), w41.uniform(2, 8)))
            q = (wx + w41.uniform(-wd / 2, wd / 2), e_, zz + w41.uniform(-5, 5))
            add_beam(bWc, q, (q[0], q[1] + sg * w41.uniform(1.5, 5), q[2] + w41.uniform(-2, 2)), 0.2)
        for k in range(3):
            add_beam(bWs, (wx + w41.uniform(-6, 6), e_, Z5 + w41.uniform(15, 50)), (wx + w41.uniform(-10, 10), e_ + sg * w41.uniform(5, 15), Z5), w41.uniform(2, 5), 0.8)
    for k in range(8):                                                        # 墙脚的斜撑
        yc = y0 + w41.uniform(8, wl - 8); h_ = w41.uniform(12, 35)
        add_beam(bWs, (xin - side * h_ * 0.45, yc, Z5), (xin - side * 0.3, yc, Z5 + h_), 1.2, 1.2)
    for k in range(30):                                                       # 墙脚的瓦砾和雪堆
        yc = y0 + w41.uniform(-10, wl + 10); f_ = w41.choice((-1, 1)); xc = wx + f_ * (wd / 2 + w41.uniform(1, 9))
        if k % 2:
            add_box(bWs, (xc, yc, Z5 + 0.6), (w41.uniform(1.5, 5), w41.uniform(1.5, 6), w41.uniform(0.8, 2.5)), w41.uniform(0, 3))
        else:
            add_sphere(bWn, (xc, yc, Z5 - 0.5), w41.uniform(3, 7), 0.35)
mk("41 高墙 墙体", bWs, c41, COL["concrete"]); mk("41 高墙 墙板凹凸", bWp, c41, COL.get("bld2", COL["concrete"]))
mk("41 高墙外侧楼体", bWo, c41, COL["bld2"]); mk("41 高墙外侧楼体_附属", bWot, c41, COL["concrete"]); mk("41 高墙外侧楼体_窗", bWow, c41, COL["win"])
mk("41 高墙 暗洞", bWk, c41, COL["black"]); mk("41 高墙 钢件与挂件", bWc, c41, COL["steel"]); mk("41 高墙 积雪与冰棱", bWn, c41, COL["snow"])
