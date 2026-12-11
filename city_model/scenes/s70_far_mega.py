# -*- coding: utf-8 -*-
# 70 远景巨构：A、B 是本城破损的外延部分，不是“海对岸的城市”。
#   L0：沙地从主城脚下连续铺到 A、B 脚下（零星浅水洼），外圈仍是海。
#   L1：主城 L1 向西延续成一整块楼板（同板厚、同桁架做法、同支柱网格），整板挖出破损：离主城越远，大缺口越多，
#       有塌落到沙地上的斜板、只剩柱子和主梁的骨架。楼板上的“墓碑”楼块越远越稀、越矮。
#   L2 以上：A、B 各自独立、已经断开，只剩碎片；朝主城一侧有残段和断桥头；主城 L2/L3 西缘有少量对应的断梁。
# 参数在 spec 的 far_megastructures。全部用独立 rng（不碰 R），合并成少量物体，放进集合“70 远景巨构”。
# 变体（方案草图）：环境变量 GLT_FM_VAR=1|2，默认 spec 的 variant。
FM = S["far_megastructures"]
c70 = coll("70 远景巨构 Far megastructures")
FM_VAR = int(os.environ.get("GLT_FM_VAR") or FM.get("variant", 1))
fr = random.Random(7001)
bSand, bPl, bSt, bTw, bBd = (bmesh.new() for _ in range(5))     # 沙地 / A、B 楼板碎片 / 结构 / 基干塔 / A、B 楼块

# ------------------------------------------------------------------ L0：连续的沙地（盖住主城西侧的海滩，外缘是缓坡没入海里）
SAND_P = [tuple(p) for p in FM["sand"][0]]
_NS, _NP = VNoise(320, 7101), VNoise(170, 7102)
def _sand_z(x, y):
    if not pip(x, y, SAND_P):
        return -8.0
    d = poly_edge_dist(x, y, SAND_P)
    z = -5.0 + 8.5 * min(1.0, d / 350.0) + 5.0 * _NS(x, y) * min(1.0, d / 500.0)
    pn = _NP(x, y)
    if pn > 0.76 and d > 450:                                          # 浅水洼 / 潮滩
        z -= (pn - 0.76) / 0.24 * 9.0
    return z
def _ground(x, y):
    return max(_sand_z(x, y), sand_h(x, y)) if pip(x, y, L0P) else _sand_z(x, y)
_sx0, _sx1, _sy0, _sy1 = poly_bounds(SAND_P); _G = 60.0
_nx, _ny = int((_sx1 - _sx0) / _G) + 2, int((_sy1 - _sy0) / _G) + 2
_V = {}
for i in range(_nx):
    for j in range(_ny):
        x, y = _sx0 + i * _G, _sy0 + j * _G
        _V[(i, j)] = (x, y, _sand_z(x, y))
_VB = {}
def _sv(k):
    if k not in _VB:
        _VB[k] = bSand.verts.new(_V[k])
    return _VB[k]
for i in range(_nx - 1):
    for j in range(_ny - 1):
        ks = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        if all(_V[k][2] < -4.5 for k in ks):
            continue
        if all(pip_inset(_V[k][0], _V[k][1], L0P, 350) for k in ks):   # 主城沙地已经盖住的地方
            continue
        bSand.faces.new([_sv(k) for k in ks])

# ------------------------------------------------------------------ L1 延续板
E = FM["l1_extension"]; ZL1 = E["z"]; T1, TR1 = THICK["L1"]; DMAX = E["dmax"]; BAND = E["band"]
er = random.Random(7017)
_ML1 = LAY["L1"]["poly"]
def _dmain(x, y):
    if pip(x, y, _ML1):
        return 0.0
    return poly_edge_dist(x, y, _ML1)
def _tt(x, y):
    return max(0.0, min(1.0, _dmain(x, y) / DMAX))
# 外轮廓：第一条边贴主城（不动），其余边每 ~90 m 一个锯齿点
_EP = [Vector(p) for p in E["poly"]]
EXT_OL = []
for i in range(len(_EP)):
    a, b = _EP[i], _EP[(i + 1) % len(_EP)]
    EXT_OL.append((a.x, a.y))
    if i == 0:
        continue
    L_ = (b - a).length; k_ = max(1, int(L_ // 90)); nr = Vector((-(b - a).y, (b - a).x)).normalized()
    for s_ in range(1, k_):
        p = a + (b - a) * (s_ / k_) + nr * er.uniform(-28, 28)
        EXT_OL.append((p.x, p.y))
# 破损：不规则的洞（void = 板和梁都没了；skel = 板没了，主梁和柱子还在）
_NSK = VNoise(420, 7103)
def _blob(cx, cy, r):
    n = er.randint(7, 11); a0 = er.uniform(0, 6.283)
    return [(cx + math.cos(a0 + k * 6.283 / n) * r * er.uniform(0.6, 1.25), cy + math.sin(a0 + k * 6.283 / n) * r * er.uniform(0.6, 1.25)) for k in range(n)]
HOLES = []
_ex0, _ex1, _ey0, _ey1 = poly_bounds(EXT_OL); _HG = 120.0
gx = _ex0
while gx < _ex1:
    gy = _ey0
    while gy < _ey1:
        cx, cy = gx + er.uniform(-45, 45), gy + er.uniform(-45, 45)
        u1, u2, u3 = er.random(), er.random(), er.random()
        gy += _HG
        if not pip(cx, cy, EXT_OL):
            continue
        D = _dmain(cx, cy); t = min(1.0, D / DMAX)
        if D < 90:
            continue
        if FM_VAR == 2 and BAND[0] < D < BAND[1]:                       # 中段大片塌落：只剩骨架和斜板
            p_, r_ = 0.93, 70 + 55 * u2
            sk = u3 < 0.8
        elif FM_VAR == 2:
            p_ = (0.03 + 0.22 * t) if D < BAND[0] else (0.12 + 0.4 * t)
            r_ = 25 + 70 * t * u2 + 15 * u3
            sk = _NSK(cx, cy) > 0.62 - 0.25 * t
        else:
            p_ = 0.04 + 0.6 * t ** 1.3
            r_ = 25 + 85 * t * u2 + 15 * u3
            sk = _NSK(cx, cy) > 0.62 - 0.25 * t
        if u1 < p_:
            poly = _blob(cx, cy, r_)
            HOLES.append({"poly": poly, "c": (cx, cy), "r": r_, "rmax": r_ * 1.25, "kind": "skel" if sk else "void", "t": t})
    gx += _HG
_HB = {}
for hi, h in enumerate(HOLES):
    for bx in range(int((h["c"][0] - h["rmax"]) // 250), int((h["c"][0] + h["rmax"]) // 250) + 1):
        for by in range(int((h["c"][1] - h["rmax"]) // 250), int((h["c"][1] + h["rmax"]) // 250) + 1):
            _HB.setdefault((bx, by), []).append(hi)
def _hole_at(x, y):
    for hi in _HB.get((int(x // 250), int(y // 250)), ()):
        if pip(x, y, HOLES[hi]["poly"]):
            return HOLES[hi]
    return None
def on_ext(x, y, m=0.0):
    if not (pip_inset(x, y, EXT_OL, m) if m else pip(x, y, EXT_OL)):
        return False
    if m:
        return all(_hole_at(x + dx, y + dy) is None for dx, dy in ((0, 0), (m, 0), (-m, 0), (0, m), (0, -m)))
    return _hole_at(x, y) is None

bE = bmesh.new(); extrude_poly(bE, EXT_OL, ZL1 - T1, ZL1)
_ext_ob = mk("70 L1 延续楼板", bE, c70, COL["plate"])
_batches = []                                                         # 互不重叠的洞放进同一批，分批布尔
for h in HOLES:
    for bt_ in _batches:
        if all(math.hypot(h["c"][0] - o["c"][0], h["c"][1] - o["c"][1]) > h["rmax"] + o["rmax"] + 2 for o in bt_):
            bt_.append(h); break
    else:
        _batches.append([h])
for bt_ in _batches:
    cb = bmesh.new()
    for h in bt_:
        extrude_poly(cb, h["poly"] if area2(h["poly"]) > 0 else h["poly"][::-1], ZL1 - T1 - 5, ZL1 + 5)
    boolean_cut(_ext_ob, cb)
print("70: L1 延续板 %d 个破洞，%d 批布尔（变体 %d）" % (len(HOLES), len(_batches), FM_VAR))
# 主城 L1 西缘和延续板的接缝：去掉主城那一段护墙
_jA, _jB = Vector(_EP[0]), Vector(_EP[1]); _jd = (_jB - _jA).normalized(); _jn = Vector((-_jd.y, _jd.x)) * 45
del_islands(["L1_边缘护墙"], [tuple(_jA - _jd * 30 + _jn), tuple(_jB + _jd * 30 + _jn), tuple(_jB + _jd * 30 - _jn), tuple(_jA - _jd * 30 - _jn)])

# 桁架（和主城同一套 90 m 网格）+ 骨架区的主梁
bT, bFa, bPi, bEB = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()   # 桁架、塌落斜板与碎块、支柱、楼块
g = 90.0; zt = ZL1 - T1 - TR1 / 2
x = math.floor(_ex0 / g) * g
while x < _ex1:
    y = math.floor(_ey0 / g) * g
    while y < _ey1:
        for (mx, my, sx, sy) in ((x + g / 2, y, g, 2.5), (x, y + g / 2, 2.5, g)):
            if not pip_inset(mx, my, EXT_OL, 25):
                continue
            h = _hole_at(mx, my)
            if h is None:
                add_box(bT, (mx, my, zt), (sx, sy, TR1))
            elif h["kind"] == "skel":
                rr_ = glt_detail.hrng(mx, my, 701)
                if rr_.random() < 0.85:                                # 裸露的主梁（工字形：腹板 + 上下翼缘）
                    L_ = g * rr_.uniform(0.55, 1.0) if rr_.random() < 0.25 else g
                    lx, ly = (L_, 1.2) if sx > sy else (1.2, L_)
                    fx, fy = (L_, 3.5) if sx > sy else (3.5, L_)
                    add_box(bT, (mx, my, ZL1 - 6), (lx, ly, 10))
                    add_box(bT, (mx, my, ZL1 - 1), (fx, fy, 1.2)); add_box(bT, (mx, my, ZL1 - 11), (fx, fy, 1.2))
                    if rr_.random() < 0.35:
                        add_box(bT, (mx, my, zt), (sx, sy, TR1))
        y += g
    x += g
flip = False
for i in range(1, len(EXT_OL)):                                       # 外缘 V 形桁架（接缝那条边不做）
    a, b = Vector(EXT_OL[i]), Vector(EXT_OL[(i + 1) % len(EXT_OL)])
    n_ = max(1, int((b - a).length / 30))
    for k in range(n_):
        p, q = a + (b - a) * (k / n_), a + (b - a) * ((k + 1) / n_)
        if _hole_at((p.x + q.x) / 2, (p.y + q.y) / 2):
            continue
        zb_, zl_ = ZL1 - T1, ZL1 - T1 - TR1
        add_beam(bT, (p.x, p.y, zb_ if flip else zl_), (q.x, q.y, zl_ if flip else zb_), 1.8)
        add_beam(bT, (p.x, p.y, zl_), (q.x, q.y, zl_), 2.0)
        flip = not flip
# 支柱（170 m 网格，和主城 L1 同样的柱型）；破洞下面的柱子：骨架区完整，空洞区断在半空
ZBOT = ZL1 - T1 - TR1
x = math.floor(_ex0 / 170) * 170
while x < _ex1:
    y = math.floor(_ey0 / 170) * 170
    while y < _ey1:
        rr_ = glt_detail.hrng(x, y, 702)
        px, py = x + rr_.uniform(-20, 20), y + rr_.uniform(-20, 20)
        y += 170
        if rr_.random() > 0.8 or not pip_inset(px, py, EXT_OL, 40) or _dmain(px, py) < 40:
            continue
        z0 = _ground(px, py); h = _hole_at(px, py)
        if h is None or h["kind"] == "skel":
            pillar(bPi, px, py, z0, ZBOT, 20)
        elif rr_.random() < 0.7:
            zt_ = z0 + rr_.uniform(25, ZBOT - z0 - 15)
            add_box(bPi, (px, py, (z0 + zt_) / 2), (20, 20, zt_ - z0))
            for k in range(5):
                a_ = rr_.uniform(0, 6.28)
                add_beam(bPi, (px + math.cos(a_) * 7, py + math.sin(a_) * 7, zt_ - 2),
                         (px + math.cos(a_) * rr_.uniform(8, 14), py + math.sin(a_) * rr_.uniform(8, 14), zt_ + rr_.uniform(4, 16)), 0.6)
    x += 170
# 破洞边缘：钢筋、垂下来的板；大洞里：塌落到沙地上的斜板、地上的碎块
for h in HOLES:
    poly = h["poly"]; cx, cy = h["c"]; n_ = len(poly)
    for i in range(n_):
        a, b = Vector(poly[i]), Vector(poly[(i + 1) % n_]); L_ = (b - a).length
        for s_ in range(int(L_ // 16)):
            p = a + (b - a) * ((s_ + er.random()) * 16 / max(L_, 1))
            inw = (Vector((cx, cy)) - p).normalized()
            if not on_ext(p.x - inw.x * 4, p.y - inw.y * 4):
                continue
            for k in range(er.randint(1, 3)):
                ln = er.uniform(3, 10); zz = ZL1 - er.uniform(1, T1 - 1)
                add_beam(bT, (p.x - inw.x, p.y - inw.y, zz), (p.x + inw.x * ln + er.uniform(-2, 2), p.y + inw.y * ln, zz - er.uniform(0, ln * .7)), 0.45)
            if er.random() < 0.07:                                     # 垂下来的一片板
                ln = er.uniform(25, 60); dz = ln * er.uniform(0.5, 0.9)
                q = p + inw * math.sqrt(max(1, ln * ln - dz * dz))
                add_beam(bFa, (p.x, p.y, ZL1 - T1 / 2), (q.x, q.y, ZL1 - T1 / 2 - dz), er.uniform(18, 36), T1 * 0.8)
    pf = (0.75 if (FM_VAR == 2 and BAND[0] < _dmain(cx, cy) < BAND[1]) else 0.25 + 0.35 * h["t"])
    if h["r"] > 45 and er.random() < pf:                              # 塌落斜板：一端搭在洞沿，一端落在沙地上
        for k in range(1 if er.random() < 0.6 else 2):
            a_ = er.uniform(0, 6.283); dirv = Vector((math.cos(a_), math.sin(a_)))
            hin = Vector((cx, cy)) + dirv * h["r"] * 0.85
            foot = hin - dirv * h["r"] * er.uniform(0.7, 1.5)
            zf = _ground(foot.x, foot.y) + 3
            add_beam(bFa, (hin.x, hin.y, ZL1 - T1 / 2 - 2), (foot.x, foot.y, zf), er.uniform(30, 70), T1)
            for q in range(4):                                         # 断口的钢筋
                add_beam(bFa, (foot.x + er.uniform(-12, 12), foot.y + er.uniform(-12, 12), zf + 4),
                         (foot.x + er.uniform(-20, 20), foot.y + er.uniform(-20, 20), zf + er.uniform(8, 20)), 0.5)
    for k in range(er.randint(0, 2) + (1 if h["kind"] == "void" else 0)):   # 沙地上的碎块（略倾斜）
        p = Vector((cx + er.uniform(-h["r"], h["r"]) * .7, cy + er.uniform(-h["r"], h["r"]) * .7)); a_ = er.uniform(0, 6.28)
        ln = er.uniform(18, 50); d_ = Vector((math.cos(a_), math.sin(a_))) * ln / 2; z_ = _ground(p.x, p.y)
        add_beam(bFa, (p.x - d_.x, p.y - d_.y, z_ + er.uniform(1, 6)), (p.x + d_.x, p.y + d_.y, z_ + er.uniform(4, 16)), er.uniform(12, 40), er.uniform(6, 14))
# 楼板上的“墓碑”：越远越稀、越矮
_NB = VNoise(300, 7104)
x = _ex0
while x < _ex1:
    y = _ey0
    while y < _ey1:
        rr_ = glt_detail.hrng(x, y, 703)
        px, py = x + rr_.uniform(-12, 12), y + rr_.uniform(-12, 12)
        y += 38
        t = _tt(px, py)
        if rr_.random() > 0.2 * (1 - t) ** 1.6 * (0.3 + 0.7 * _NB(px, py)) or not on_ext(px, py, 14):   # 接缝处和主城西缘的密度一致
            continue
        h_ = (12 + 75 * (1 - t) ** 1.2) * rr_.uniform(0.35, 1.0)
        w_, d_ = rr_.uniform(10, 24), rr_.uniform(8, 16)
        rz_ = (rr_.random() < 0.5) * 1.5708 + rr_.uniform(-0.08, 0.08)
        if rr_.random() < 0.1:                                          # 歪斜的
            lean = Vector((rr_.uniform(-1, 1), rr_.uniform(-1, 1))).normalized() * h_ * rr_.uniform(0.05, 0.18)
            add_beam(bEB, (px, py, ZL1), (px + lean.x, py + lean.y, ZL1 + h_), w_, d_)
        else:
            add_box(bEB, (px, py, ZL1 + h_ / 2), (w_, d_, h_), rz_)
    x += 38
mk("70 L1 延续桁架与主梁", bT, c70, COL["truss"])
mk("70 L1 延续支柱", bPi, c70, COL["pillar"])
mk("70 塌落斜板与碎块", bFa, c70, COL["plate"])
mk("70 L1 延续楼块", bEB, c70, COL["bld2"])

# ------------------------------------------------------------------ 巨构的局部坐标
def _mw(m, u, v):
    cs, sn = math.cos(m["rz"]), math.sin(m["rz"])
    return (m["c"][0] + u * cs - v * sn, m["c"][1] + u * sn + v * cs)
# ------------------------------------------------------------------ A、B 的上层（L2 以上，各自独立）
for mi, m in enumerate(FM["list"]):
    mr = random.Random(7100 + mi)
    SX, SY = m["size"]; C = 120.0
    nu, nv = int(SX // C), int(SY // C)
    LZ = [ZL1] + m["layers"]
    _CELLS = {}                                                                       # 每层留下来的楼板格子（多边形）；目前只收集，没有用到
    for li, zl in enumerate(LZ):
        if li == 0:
            continue
        _CELLS[li] = []
        kc = set()
        for i in range(nu):
            for j in range(nv):
                if mr.random() < m["keep"][li - 1] * (1.15 - 0.3 * abs((i + .5) / nu - .5) * 2):
                    kc.add((i, j))
        th = 16 - li * 2
        for (i, j) in kc:
            u0, v0 = -SX / 2 + i * C, -SY / 2 + j * C
            shrink = mr.uniform(0, 20)
            cs_ = [_mw(m, u0 + shrink, v0 + shrink), _mw(m, u0 + C - mr.uniform(0, 20), v0 + shrink),
                   _mw(m, u0 + C - mr.uniform(0, 20), v0 + C - mr.uniform(0, 20)), _mw(m, u0 + shrink, v0 + C - mr.uniform(0, 20))]
            extrude_poly(bPl, cs_, zl - th, zl); _CELLS[li].append((cs_, zl, th))
            a, b = _mw(m, u0, v0 + C / 2), _mw(m, u0 + C, v0 + C / 2)                  # 桁架肋，顶面贴到楼板底
            add_beam(bSt, (a[0], a[1], zl - th - 6), (b[0], b[1], zl - th - 6), 3, 12)
            if mr.random() < FM["building_on_plates"]["p"]:                          # 楼板上的楼块（稀疏）
                for _ in range(mr.randint(*FM["building_on_plates"]["n"])):
                    p = _mw(m, u0 + mr.uniform(15, C - 15), v0 + mr.uniform(15, C - 15)); h_ = min(mr.uniform(12, 70), (LZ[li + 1] - zl - 30) if li + 1 < len(LZ) else 90)
                    add_box(bBd, (p[0], p[1], zl + h_ / 2), (mr.uniform(10, 26), mr.uniform(10, 26), h_), m["rz"])
        for i in range(nu):                                                           # 缺掉的格子：裸露的桁架 / 垂下来的残板
            for j in range(nv):
                if (i, j) in kc:
                    continue
                nb = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (i + di, j + dj) in kc]
                u0, v0 = -SX / 2 + i * C, -SY / 2 + j * C
                if mr.random() < 0.45:
                    for (ua, va, ub, vb) in ((0, 0, C, 0), (0, C, C, C), (0, 0, 0, C), (C, 0, C, C)):
                        if mr.random() < 0.6:
                            a, b = _mw(m, u0 + ua, v0 + va), _mw(m, u0 + ub, v0 + vb)
                            add_beam(bSt, (a[0], a[1], zl - 10), (b[0], b[1], zl - 10), 2.5, 10)
                            if mr.random() < 0.5:
                                add_beam(bSt, (a[0], a[1], zl - 18), (b[0], b[1], zl - 2), 1.2)
                if nb and mr.random() < 0.4:                                          # 悬挂的残板
                    ni, nj = nb[0]
                    eu = u0 + (C if ni > i else 0) if ni != i else u0 + C / 2
                    ev = v0 + (C if nj > j else 0) if nj != j else v0 + C / 2
                    e = _mw(m, eu, ev); cc = _mw(m, u0 + C / 2, v0 + C / 2)
                    _in = Vector((e[0] - cc[0], e[1] - cc[1])).normalized() * 24                # 上端伸进邻格楼板里 24 m（邻格的板往里缩了 0–20 m，短了搭不上）
                    e = (e[0] + _in.x, e[1] + _in.y)
                    L_ = mr.uniform(40, 90); dz_ = L_ * mr.uniform(0.6, 0.95)
                    dxy = Vector((cc[0] - e[0], cc[1] - e[1])).normalized() * math.sqrt(max(1, L_ * L_ - dz_ * dz_))
                    add_beam(bPl, (e[0], e[1], zl - 4), (e[0] + dxy.x, e[1] + dxy.y, zl - 4 - dz_), mr.uniform(40, 90), 5)
    # 支柱：120 m 网格，站在 L1 延续板上（板没了就落到沙地），高度到某一层（部分断在半空）
    for i in range(nu + 1):
        for j in range(nv + 1):
            if mr.random() < 0.35:
                continue
            p = _mw(m, -SX / 2 + i * C, -SY / 2 + j * C)
            zt_ = mr.choice(LZ[1:]) - 12
            if mr.random() < 0.2:
                zt_ = mr.uniform(ZL1 + 20, zt_)
            z0 = ZL1 if on_ext(p[0], p[1]) else _ground(p[0], p[1])
            add_beam(bSt, (p[0], p[1], z0), (p[0], p[1], zt_), mr.uniform(6, 12))
    # 外延上层的柱子只用上面那套 120 m 网格（不给每块楼板格子另补柱，否则远看太密、太“重”）。外延只追求视觉效果，悬空不管。
    # 基干塔（圆柱，样式同主城，细一些），部分断顶
    for k in range(m["towers"]):
        p = _mw(m, mr.uniform(-SX * .35, SX * .35), mr.uniform(-SY * .35, SY * .35)); r_ = mr.uniform(32, 44)
        top = m["top"] * mr.uniform(0.75, 1.0)
        add_cyl(bTw, (p[0], p[1], -10), (p[0], p[1], top), r_, seg=24)
        for zz in range(40, int(top) - 20, 70):                                       # 箍环（同主城基干塔）
            add_cyl(bTw, (p[0], p[1], zz), (p[0], p[1], zz + 3), r_ + 2, seg=24)
        for zz in LZ[1:]:
            add_cyl(bTw, (p[0], p[1], zz - 14), (p[0], p[1], zz), r_ + 8, seg=24)
        if mr.random() < 0.6:                                                         # 断顶：芯材外露
            for q in range(8):
                a_ = q * 0.785 + mr.uniform(0, .3)
                add_beam(bSt, (p[0] + math.cos(a_) * r_ * .7, p[1] + math.sin(a_) * r_ * .7, top - 5),
                         (p[0] + math.cos(a_) * r_ * .8, p[1] + math.sin(a_) * r_ * .8, top + mr.uniform(15, 70)), 3)
    # 朝主城一侧：伸出去的楼板残段和断桥头（只伸出一小段，和主城之间是一大段空缺）
    for k in range(m["bridges"]):
        zl = mr.choice(LZ[1:3]); v_ = mr.uniform(-SY * .35, SY * .35)
        a = Vector(_mw(m, SX / 2, v_)); tgt = Vector((-2750, mr.uniform(-1300, 300)))
        d_ = (tgt - a).normalized(); L_ = mr.uniform(150, 420)
        b = a + d_ * L_
        add_beam(bPl, (a.x, a.y, zl - 3), (b.x, b.y, zl - 3), mr.uniform(18, 40), 6)
        add_beam(bSt, (a.x, a.y, zl - 13), (b.x, b.y, zl - 13), 3, 14)                # 桁架顶贴到桥面底
        for q in range(1, int(L_ // 140) + 1):                                        # 桥墩：落在 L1 延续板上
            pp = a + d_ * (q * 140)
            if q * 140 < L_ - 20:
                add_beam(bSt, (pp.x, pp.y, ZL1 if on_ext(pp.x, pp.y) else _ground(pp.x, pp.y)), (pp.x, pp.y, zl - 14), 10)
        c_ = b + d_ * mr.uniform(30, 70)                                              # 断头：一段垂下来
        add_beam(bPl, (b.x, b.y, zl - 3), (c_.x, c_.y, zl - 3 - mr.uniform(30, 90)), mr.uniform(16, 30), 5)
        for q in range(4):
            add_beam(bSt, (b.x, b.y, zl - 10), (b.x + d_.x * mr.uniform(10, 40), b.y + d_.y * mr.uniform(10, 40), zl - mr.uniform(20, 60)), 1.5)

# ------------------------------------------------------------------ 主城 L2/L3 西缘：少量伸出去的断梁和残板（曾经和外延部分相连）
bMS = bmesh.new(); sr = random.Random(7020)
for st in FM.get("main_stubs", []):
    lid = st["layer"]; z_ = Z[lid]; t_, tr_ = THICK[lid]
    p0 = Vector(st["pos"]); d_ = Vector(st["dir"]).normalized(); nr = Vector((-d_.y, d_.x)); L_ = st["len"]
    for s_ in (-1, 1):                                                                # 一对主梁，长短不一，端头下垂
        o = nr * 9 * s_; Lk = L_ * sr.uniform(0.6, 1.0); e = p0 + o + d_ * Lk
        add_beam(bMS, (p0.x + o.x, p0.y + o.y, z_ - t_ - 5), (e.x, e.y, z_ - t_ - 5 - sr.uniform(2, 10)), 2.4, 9)
        for q in range(3):
            add_beam(bMS, (e.x, e.y, z_ - t_ - 4), (e.x + d_.x * sr.uniform(3, 9) + nr.x * sr.uniform(-3, 3), e.y + d_.y * sr.uniform(3, 9), z_ - t_ - sr.uniform(6, 16)), 0.4)
    e = p0 + d_ * L_ * 0.5                                                            # 残板：只剩靠楼板的一截，断口下垂
    add_beam(bMS, (p0.x, p0.y, z_ - t_ / 2), (e.x, e.y, z_ - t_ / 2 - sr.uniform(4, 12)), 20, t_)
    q = e + d_ * 3
    add_beam(bMS, (q.x, q.y, z_ - t_), (q.x + sr.uniform(-1, 1), q.y, z_ - t_ - sr.uniform(20, 45)), 0.3)   # 垂下来的电缆
mk("70 主城西缘断梁", bMS, c70, COL["truss"])

# ------------------------------------------------------------------ 真正的“对岸”：东北约 34 km 外的极低精度剪影
FS = FM.get("far_shore")
if FS:
    bFS = bmesh.new(); az = math.radians(FS["az"]); fx_, fy_ = FS["c"]
    ul, ud = Vector((-math.sin(az), math.cos(az))), Vector((math.cos(az), math.sin(az)))   # 横向 / 纵深
    for (o_, dpt, w_, h_) in FS["blocks"]:                                                 # 大体量：底部伸到海平面以下，被近处海面的边缘挡住
        q = Vector((fx_, fy_)) + ul * o_ + ud * dpt
        add_box(bFS, (q.x, q.y, (h_ - 700) / 2), (w_, 800, h_ + 700), az + math.pi / 2)
        add_box(bFS, (q.x + ul.x * w_ * 0.2, q.y + ul.y * w_ * 0.2, h_ + h_ * 0.15), (w_ * 0.35, 500, h_ * 0.3), az + math.pi / 2)   # 上面一块小体量
    for (o_, dpt, r_, h_) in FS["towers"]:                                                  # 塔
        q = Vector((fx_, fy_)) + ul * o_ + ud * dpt
        add_cyl(bFS, (q.x, q.y, -700), (q.x, q.y, h_), r_, seg=8)
    mk("70 对岸剪影", bFS, c70, tuple(FS["color"]))

mk("70 沙地延伸", bSand, c70, COL["sand"])
mk("70 楼板碎片", bPl, c70, COL["plate"])
mk("70 支柱与桁架", bSt, c70, COL["truss"])
mk("70 基干塔", bTw, c70, COL["trunk"])
mk("70 楼块", bBd, c70, COL["bld2"])
