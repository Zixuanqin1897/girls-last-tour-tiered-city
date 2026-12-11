# -*- coding: utf-8 -*-
# L0 东侧工地（截图 “L0分镜（沙滩上的未完成城市骨架）”；机位 “L0 沙滩骨架”）—— 无序化
# 主脚本只把骨架/斜插柱的参数（L0_SITE）交过来，它那边的 R 调用照常消耗（保持布局）、几何丢弃；这里用独立 rng 重新生成：
#   骨架：粗细不一的竖杆、高低错落的横梁、随机缺件、各列完工高度不同、个别框架整体歪斜/局部塌落、挂着搭着的斜梁、沙地散落构件
#   斜插柱：半径按对数分布（联络塔级巨柱 → 细柱），环梁间距/有无随机；另加断柱、残桩、断落的上段
rr = random.Random(1201)
_cR = lc("L0", "边缘废墟")
bF = bmesh.new()      # 骨架（竖杆、横梁、斜梁）
bC = bmesh.new()      # 斜插柱、断柱、残桩
bD = bmesh.new()      # 掉落的构件、碎块

def _sz(x, y):
    return sand_h(x, y)

def _frame(cx, cy, sx, sy, h, rz, fr):
    step = fr.uniform(19, 30)
    nx, ny = max(2, round(sx / step)), max(2, round(sy / step))
    dx, dy = sx / nx, sy / ny
    cs, sn = math.cos(rz), math.sin(rz)
    lean = (0.0, 0.0)
    if fr.random() < 0.35:                                                    # 整体歪斜的框架
        a = fr.uniform(0, 6.283); t = math.tan(math.radians(fr.uniform(3, 8)))
        lean = (math.cos(a) * t, math.sin(a) * t)
    def W(i, j, z, ox=0.0, oy=0.0):
        lx = -sx / 2 + i * dx + ox + lean[0] * z; ly = -sy / 2 + j * dy + oy + lean[1] * z
        return Vector((cx + lx * cs - ly * sn, cy + lx * sn + ly * cs, z))
    levels = []; z = fr.uniform(12, 22)
    while z < h:
        levels.append(z); z += fr.uniform(11, 26)
    # 每列（i 线）各自的完工高度 → 顶部参差
    top, cw = {}, {}
    for i in range(nx + 1):
        line_h = h * fr.uniform(0.55, 1.0)
        for j in range(ny + 1):
            if fr.random() < 0.11:
                continue
            top[(i, j)] = min(h, line_h * fr.uniform(0.85, 1.08)) if fr.random() > 0.15 else h * fr.uniform(0.2, 0.6)
            v = fr.random()
            cw[(i, j)] = fr.uniform(2.2, 4.2) if v < 0.7 else (fr.uniform(5, 7.5) if v < 0.93 else fr.uniform(9, 12))
    # 局部塌落：一个角上的柱子只剩残桩
    col_zone = None
    if fr.random() < 0.55:
        col_zone = (fr.choice((0, nx)), fr.choice((0, ny)), fr.uniform(1.2, 2.6))
        for k in list(top):
            if math.hypot(k[0] - col_zone[0], k[1] - col_zone[1]) < col_zone[2]:
                top[k] = min(top[k], h * fr.uniform(0.04, 0.25))
    for (i, j), t in top.items():
        p0 = W(i, j, 0); g = _sz(p0.x, p0.y) - 3
        a = W(i, j, g); b = W(i, j, t)
        add_beam(bF, a, b, cw[(i, j)])
        if t < h * 0.3 and fr.random() < 0.6:                                 # 断口：几根钢筋
            for _ in range(fr.randint(2, 4)):
                add_beam(bF, b, b + Vector((fr.uniform(-3, 3), fr.uniform(-3, 3), fr.uniform(3, 9))), 0.35)
    # 横梁：沿轴线连续成段（分镜里贯通多跨的长梁），段与段之间断开；段端常伸出柱外；缺柱处梁照样跨过去
    for z in levels:
        bw_, bh_ = fr.uniform(1.0, 2.2), fr.uniform(1.4, 3.2)
        lines = [[(i, j) for i in range(nx + 1)] for j in range(ny + 1)] + [[(i, j) for j in range(ny + 1)] for i in range(nx + 1)]
        for ln in lines:
            if fr.random() < 0.18:
                continue                                                      # 整条缺失
            run = []
            for k_ in ln + [None]:
                alive = k_ is not None and top.get(k_, -1) >= z - 1 and fr.random() > 0.07
                if alive or (k_ is not None and run and k_ not in top and fr.random() < 0.6):
                    run.append(k_); continue
                sup = [q for q in run if top.get(q, -1) >= z - 1]
                if len(run) >= 2 and len(sup) >= 1:
                    e0, e1 = W(run[0][0], run[0][1], z), W(run[-1][0], run[-1][1], z)
                    d_ = (e1 - e0) / (len(run) - 1)
                    x0 = fr.uniform(0.15, 0.8) if fr.random() < 0.3 else 0
                    x1 = fr.uniform(0.15, 0.8) if fr.random() < 0.3 else 0
                    sag = Vector((0, 0, 0))
                    if len(sup) == 1 and fr.random() < 0.5:                  # 只剩一根柱撑着：另一头往下挂
                        sag = Vector((0, 0, -fr.uniform(3, min(z * .8, 25))))
                    add_beam(bF, e0 - d_ * x0, e1 + d_ * x1 + sag, bw_ * fr.uniform(.7, 1.4), bh_ * fr.uniform(.7, 1.3))
                elif len(run) == 1 and fr.random() < 0.3:                     # 单根悬挑的梁头
                    e0 = W(run[0][0], run[0][1], z); dd = (W(ln[-1][0], ln[-1][1], z) - W(ln[0][0], ln[0][1], z)).normalized()
                    add_beam(bF, e0, e0 + dd * fr.uniform(-1, 1) * fr.uniform(6, 18), bw_, bh_)
                run = []
        # 偶尔一片楼板碎片
        for _ in range(fr.randint(0, 2)):
            i, j = fr.randint(0, nx - 1), fr.randint(0, ny - 1)
            if top.get((i, j), -1) >= z and top.get((i + 1, j + 1), -1) >= z:
                c_ = (W(i, j, z) + W(i + 1, j + 1, z)) / 2
                add_box(bF, (c_.x, c_.y, c_.z + 1.2), (dx * fr.uniform(.4, 1.0), dy * fr.uniform(.4, 1.0), 0.8), rz + fr.uniform(-.1, .1))
    # 搭着的大斜梁：从某一层的柱头斜落到沙地上（分镜中间那根）
    ks = list(top)
    for _ in range(fr.randint(1, 3)):
        k = fr.choice(ks); zt = min(top[k], fr.choice(levels) if levels else top[k])
        a = W(k[0], k[1], zt); ang = fr.uniform(0, 6.283); run = zt * fr.uniform(0.5, 1.3)
        bx_, by_ = a.x + math.cos(ang) * run, a.y + math.sin(ang) * run
        add_beam(bF, a, (bx_, by_, _sz(bx_, by_) - 2), fr.uniform(3, 6), fr.uniform(3, 7))
    # 挂着的梁：一头还连着，一头垂下
    for _ in range(fr.randint(2, 6)):
        k = fr.choice(ks)
        if not levels:
            break
        z = fr.choice(levels)
        if top[k] < z:
            continue
        a = W(k[0], k[1], z); ang = fr.uniform(0, 6.283); L_ = fr.uniform(10, 32); el = math.radians(fr.uniform(45, 82))
        e = a + Vector((math.cos(ang) * math.cos(el), math.sin(ang) * math.cos(el), -math.sin(el))) * L_
        e.z = max(e.z, _sz(e.x, e.y))
        add_beam(bF, a, e, fr.uniform(0.8, 2.0), fr.uniform(1.2, 2.6))
    # 塌落区下面的残骸堆
    if col_zone:
        c0 = W(col_zone[0], col_zone[1], 0)
        for _ in range(fr.randint(8, 16)):
            px, py = c0.x + fr.uniform(-40, 40), c0.y + fr.uniform(-40, 40); pz = _sz(px, py)
            L_ = fr.uniform(8, 30); a_ = fr.uniform(0, 6.283); tl = fr.uniform(-.5, .5)
            add_beam(bD, (px, py, pz), (px + math.cos(a_) * L_, py + math.sin(a_) * L_, pz + L_ * tl), fr.uniform(1.2, 3), fr.uniform(1.2, 3))
    return [(W(0, 0, 0), W(nx, ny, 0))]

FR_BOX = []
for n_, (cx, cy, sx, sy, h, rz) in enumerate(L0_SITE["frames"]):
    fr = random.Random(1210 + n_)
    _frame(cx, cy, sx, sy, h * fr.uniform(0.85, 1.15), rz + fr.uniform(-.08, .08), fr)
    FR_BOX.append((cx, cy, max(sx, sy) / 2 + 12))

# ---- 斜插柱：沿用 8 个位置/倾角，半径按对数分布重新分配（巨柱 → 细柱）
radii = [6.0 * (52.0 / 6.0) ** (k / 7) for k in range(8)]
rr.shuffle(radii)
def _broken_col(p0, ax, Lc, rc, cr):
    seg = max(8, min(24, int(rc * 0.6)))
    p1 = p0 + ax * Lc
    add_cyl(bC, p0, p1, rc, seg=seg)
    if rc > 9 and cr.random() < 0.8:                                          # 环梁：间距、有无都随机
        s_ = cr.uniform(25, 70)
        while s_ < Lc - 10:
            if cr.random() < 0.7:
                c_ = p0 + ax * s_; th = cr.uniform(1.5, 5)
                add_cyl(bC, c_, c_ + ax * th, rc + cr.uniform(1.2, 3.5), seg=seg)
            s_ += cr.uniform(22, 80)
    q1 = ax.cross(Vector((0, 0, 1)))
    q1 = q1.normalized() if q1.length > 1e-6 else Vector((1, 0, 0))
    q2 = ax.cross(q1).normalized()
    for k in range(max(3, int(rc / 3.5))):                                     # 断口：露出的芯材
        ang = k * 6.283 / max(3, int(rc / 3.5)) + cr.uniform(0, .5); r_ = rc * cr.uniform(0.3, 0.9)
        s0 = p1 + (q1 * math.cos(ang) + q2 * math.sin(ang)) * r_
        add_beam(bC, s0 - ax * 4, s0 + ax * cr.uniform(3, 6 + rc * 0.7) + (q1 * cr.uniform(-.15, .15) + q2 * cr.uniform(-.15, .15)) * rc, max(0.4, rc * cr.uniform(.04, .08)))
    return p1

for k, (bx, by, Lc, tilt, az, rc0) in enumerate(L0_SITE["cols"]):
    cr = random.Random(1230 + k)
    rc = radii[k]
    Lc2 = Lc * (0.35 + 0.65 * rc / 52) * cr.uniform(0.75, 1.15)
    t_, a_ = math.radians(tilt), math.radians(az)
    ax = Vector((math.sin(t_) * math.cos(a_), math.sin(t_) * math.sin(a_), math.cos(t_)))
    _broken_col(Vector((bx, by, -40)), ax, Lc2, rc, cr)

# ---- 中小号断柱、残桩（断口高度各不相同）；部分断下来的上段倒在旁边
site = L0_SITE["poly"]; sx0, sx1, sy0, sy1 = poly_bounds(site)
n_ok, tries = 0, 0
while n_ok < 16 and tries < 400:
    tries += 1
    px, py = rr.uniform(sx0, sx1), rr.uniform(sy0, sy1)
    if not pip(px, py, site) or any(math.hypot(px - fx, py - fy) < fr_ for fx, fy, fr_ in FR_BOX):
        continue
    n_ok += 1
    cr = random.Random(1250 + n_ok)
    rc = math.exp(cr.uniform(math.log(2.5), math.log(22)))
    tilt = cr.choice((cr.uniform(0, 6), cr.uniform(8, 38))); az = cr.uniform(0, 6.283)
    t_ = math.radians(tilt)
    ax = Vector((math.sin(t_) * math.cos(az), math.sin(t_) * math.sin(az), math.cos(t_)))
    Lc = rc * cr.uniform(1.5, 9) if cr.random() < 0.5 else cr.uniform(6, 40)
    p1 = _broken_col(Vector((px, py, _sz(px, py) - 8)), ax, Lc, rc, cr)
    if cr.random() < 0.45:                                                    # 断下来的上段，躺在沙上（部分埋住）
        a2 = az + cr.uniform(-.8, .8); L2 = rc * cr.uniform(3, 10)
        q0 = Vector((p1.x + math.cos(a2) * rc * 1.5, p1.y + math.sin(a2) * rc * 1.5, 0))
        q0.z = _sz(q0.x, q0.y) + rc * 0.4
        q1_ = q0 + Vector((math.cos(a2) * L2, math.sin(a2) * L2, -rc * cr.uniform(0, .6)))
        add_cyl(bC, q0, q1_, rc, seg=max(8, min(20, int(rc * 0.6))))

# ---- 浅水里的残桩（分镜左侧）：沿工地东缘外侧的浅水
for k in range(40):
    t = rr.random()
    if t < 0.5:
        A, B = Vector((2150, -600)), Vector((2050, 1150))
    else:
        A, B = Vector((1900, -1900)), Vector((2150, -600))
    f = rr.uniform(0.0, 1.0) if t < 0.5 else rr.uniform(0.6, 1.0)
    p = A + (B - A) * f; nrm = Vector((B.y - A.y, -(B.x - A.x))).normalized()
    p = p + nrm * rr.uniform(5, 90)
    w = math.exp(rr.uniform(math.log(1.5), math.log(9)))
    hgt = rr.uniform(2, 14) if rr.random() < 0.6 else rr.uniform(15, 55)
    lean_ = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0)) * hgt * rr.uniform(0, .25)
    add_beam(bC, (p.x, p.y, -12), (p.x + lean_.x, p.y + lean_.y, hgt), w)
    if hgt > 15 and rr.random() < 0.4:
        z_ = hgt * rr.uniform(.5, .9); a2 = rr.uniform(0, 6.283); L_ = rr.uniform(8, 25)
        add_beam(bC, (p.x, p.y, z_), (p.x + math.cos(a2) * L_, p.y + math.sin(a2) * L_, z_ - rr.uniform(0, 8)), 1.2, 1.8)

# ---- 沙地上散落的构件
for k in range(160):
    px, py = rr.uniform(sx0 - 40, sx1 + 40), rr.uniform(sy0, sy1)
    if not pip(px, py, L0P):
        continue
    pz = _sz(px, py); a_ = rr.uniform(0, 6.283)
    if rr.random() < 0.75:
        L_ = math.exp(rr.uniform(math.log(4), math.log(45))); tl = rr.uniform(-.25, .35)
        w = rr.uniform(0.8, 3.2)
        add_beam(bD, (px, py, pz - w * 0.3), (px + math.cos(a_) * L_, py + math.sin(a_) * L_, pz + L_ * tl), w, w * rr.uniform(.8, 1.6))
    else:
        s_ = rr.uniform(2, 9)
        add_box(bD, (px, py, pz + s_ * 0.25), (s_, s_ * rr.uniform(.5, 1.2), s_ * rr.uniform(.3, .8)), a_)

mk("L0工地_骨架", bF, _cR, COL["truss"])
mk("L0工地_斜插柱与断柱", bC, _cR, COL["pillar"])
mk("L0工地_散落构件", bD, _cR, COL["truss"])
