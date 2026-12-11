# -*- coding: utf-8 -*-
"""
通用细化：楼房的窗格 / 退台 / 屋顶杂物 / 外挂管道 / 阳台与外廊，楼板边缘破损，支柱变体，楼板底部管线。
所有随机数都由坐标哈希得到（hrng），不消耗主生成器 R —— 所以细化不会改变已经确认过的城市布局。

building(bm_main, bm_trim, bm_win, c, s, rz, style, lod)
  c/s/rz 与 add_box 相同（中心、尺寸、绕 z 旋转），可以直接替换 add_box。
  style: apt 住宅 / tower 高层(退台) / slab 板楼(外廊) / thin 细高“墓碑” / shed 厂房 / box 无细节
  lod  : 2 = 机位附近（逐窗），1 = 一般（带状窗），0 = 只有屋顶杂物
"""
import math, random
from glt_geom import add_box, add_cyl, add_beam


def hrng(x, y, salt=0):
    return random.Random((int(round(x * 7.3)) * 73856093) ^ (int(round(y * 3.1)) * 19349663) ^ (salt * 83492791))


def _W(cx, cy, rz):
    cs, sn = math.cos(rz), math.sin(rz)
    return lambda lx, ly, z: (cx + lx * cs - ly * sn, cy + lx * sn + ly * cs, z)


# ------------------------------------------------------------------ facades
def _faces(w, d):
    """(face id, length along facade, outward offset, is_x_facade)  0:+y 1:-y 2:+x 3:-x"""
    return ((0, w, d / 2, True), (1, w, -d / 2, True), (2, d, w / 2, False), (3, d, -w / 2, False))


def windows(bw, W, rz, w, d, z0, z1, lod, faces=(0, 1, 2, 3), fh=3.4, rr=None, ox=0.0, oy=0.0, skip=()):
    nfl = int((z1 - z0 - 1.0) / fh)
    if nfl < 1 or lod <= 0:
        return
    nfl = min(nfl, 26 if lod >= 2 else 40)
    for fid, L_, off, isx in _faces(w, d):
        if fid not in faces or fid in skip:
            continue
        if L_ < 4:
            continue
        for k in range(nfl):
            zc = z0 + 1.0 + k * fh + fh * 0.55
            if lod >= 2:
                ncol = max(1, int((L_ - 1.5) / 3.8))
                step = (L_ - 1.5) / ncol
                for j in range(ncol):
                    if rr is not None and rr.random() < 0.04:
                        continue                                   # a few missing / boarded windows
                    t = -L_ / 2 + 0.75 + step * (j + 0.5)
                    if isx:
                        add_box(bw, W(ox + t, oy + off, zc), (step * 0.55, 0.5, fh * 0.5), rz)
                    else:
                        add_box(bw, W(ox + off, oy + t, zc), (0.5, step * 0.55, fh * 0.5), rz)
            else:
                if isx:
                    add_box(bw, W(ox, oy + off, zc), (L_ - 2.0, 0.5, fh * 0.42), rz)
                else:
                    add_box(bw, W(ox + off, oy, zc), (0.5, L_ - 2.0, fh * 0.42), rz)


def balconies(bt, W, rz, w, d, z0, z1, face, fh=3.4, depth=1.6, gallery=False, ox=0.0, oy=0.0):
    nfl = min(int((z1 - z0 - 1.0) / fh), 40)
    for fid, L_, off, isx in _faces(w, d):
        if fid != face:
            continue
        sg = 1 if off > 0 else -1
        ln = L_ * (0.98 if gallery else 0.8)
        for k in range(1, nfl + 1):
            zc = z0 + k * fh
            if isx:
                add_box(bt, W(ox, oy + off + sg * depth / 2, zc), (ln, depth, 0.35), rz)
                add_box(bt, W(ox, oy + off + sg * (depth - 0.1), zc + 0.6), (ln, 0.15, 1.1), rz)
            else:
                add_box(bt, W(ox + off + sg * depth / 2, oy, zc), (depth, ln, 0.35), rz)
                add_box(bt, W(ox + off + sg * (depth - 0.1), oy, zc + 0.6), (0.15, ln, 1.1), rz)


def roof(bt, W, rz, w, d, zt, rr, parapet=True, lod=1):
    if parapet and lod >= 1 and w > 6 and d > 6:
        for fid, L_, off, isx in _faces(w, d):
            if isx:
                add_box(bt, W(0, off - (0.25 if off > 0 else -0.25), zt + 0.6), (L_, 0.5, 1.2), rz)
            else:
                add_box(bt, W(off - (0.25 if off > 0 else -0.25), 0, zt + 0.6), (0.5, L_, 1.2), rz)
    n = rr.randint(1, 4) if w * d > 120 else rr.randint(0, 1)
    for _ in range(n):
        k = rr.random()
        lx, ly = rr.uniform(-w * .3, w * .3), rr.uniform(-d * .3, d * .3)
        if k < 0.3:                                                     # water tank on legs
            r_ = rr.uniform(1.2, 2.5); p = W(lx, ly, zt)
            for a in range(4):
                add_beam(bt, W(lx + r_ * .7 * math.cos(a * 1.57 + .78), ly + r_ * .7 * math.sin(a * 1.57 + .78), zt),
                         W(lx + r_ * .7 * math.cos(a * 1.57 + .78), ly + r_ * .7 * math.sin(a * 1.57 + .78), zt + 2.5), 0.25)
            add_cyl(bt, (p[0], p[1], zt + 2.5), (p[0], p[1], zt + 2.5 + r_ * 1.6), r_, seg=8)
        elif k < 0.6:                                                   # stair / lift hut
            add_box(bt, W(lx, ly, zt + 1.6), (min(w * .3, 5), min(d * .3, 4), 3.2), rz)
        elif k < 0.85:                                                  # AC / vent boxes
            for j in range(rr.randint(1, 4)):
                add_box(bt, W(lx + j * 1.6, ly, zt + 0.6), (1.2, 1.0, 1.2), rz)
        else:                                                           # antenna / mast
            p = W(lx, ly, zt); add_beam(bt, p, (p[0], p[1], zt + rr.uniform(5, 14)), 0.2)


def pipes(bt, W, rz, w, d, z0, z1, rr):
    sx, sy = rr.choice((-1, 1)), rr.choice((-1, 1))
    p0 = W(sx * (w / 2 + 0.5), sy * (d / 2 - 1.5), z0); p1 = W(sx * (w / 2 + 0.5), sy * (d / 2 - 1.5), z1 + 1.5)
    add_cyl(bt, p0, p1, rr.uniform(0.25, 0.5), seg=6, cap=False)
    if rr.random() < 0.5:
        zz = rr.uniform(z0 + 3, z1 - 1)
        add_cyl(bt, W(sx * (w / 2 + 0.5), sy * (d / 2 - 1.5), zz), W(sx * (w / 2 + 0.5), -sy * (d / 2 - 1.5), zz), 0.3, seg=6, cap=False)


# ------------------------------------------------------------------ buildings
def _building_core(bm, bt, bw, c, s, rz=0.0, style="apt", lod=1):
    x, y = c[0], c[1]; w, d, h = s; z0 = c[2] - h / 2; zt = z0 + h
    rr = hrng(x, y, 1)
    W = _W(x, y, rz)
    if style == "box" or h < 5 or min(w, d) < 4:
        add_box(bm, c, s, rz)
        if h >= 5:
            roof(bt, W, rz, w, d, zt, rr, parapet=False, lod=lod)
        return
    if style == "shed":
        add_box(bm, c, s, rz)
        # clerestory roof monitor + high window strip + vents + external pipes
        if w * d > 300:
            long_x = w >= d
            add_box(bt, W(0, 0, zt + 1.5), ((w * .8, d * .2, 3) if long_x else (w * .2, d * .8, 3)), rz)
            if lod >= 1:
                add_box(bw, W(0, (d * .1 if long_x else 0), zt + 1.6), ((w * .78, 0.4, 1.5) if long_x else (0.4, d * .78, 1.5)), rz)
        if lod >= 1 and h > 6:
            windows(bw, W, rz, w, d, zt - 3.5, zt - 0.5, 1, fh=3.0)
            if rr.random() < 0.5:
                add_box(bw, W(0, d / 2, z0 + 3), (min(8, w * .4), 0.5, 6), rz)          # big shutter door
        for _ in range(rr.randint(1, 4)):
            p = W(rr.uniform(-w * .4, w * .4), rr.uniform(-d * .4, d * .4), zt)
            add_cyl(bt, p, (p[0], p[1], zt + rr.uniform(2, 6)), rr.uniform(0.6, 1.5), seg=8)
        if rr.random() < 0.15 and h > 10:                                                 # chimney
            p = W(w * .35, d * .35, zt); add_cyl(bt, p, (p[0], p[1], zt + rr.uniform(15, 35)), rr.uniform(1.2, 2.2), seg=10)
        if rr.random() < 0.6:
            pipes(bt, W, rz, w, d, z0, zt, rr)
        return

    # ---- massing: setbacks / broken top
    segs = []                                        # (ox, oy, w, d, zb, zt)
    if (style == "tower" and h > 30) or (style == "apt" and h > 45 and rr.random() < 0.5):
        zA = z0 + h * rr.uniform(.45, .65); zB = z0 + h * rr.uniform(.78, .9)
        f1, f2 = rr.uniform(.7, .88), rr.uniform(.5, .7)
        segs.append((0, 0, w, d, z0, zA))
        o1 = (rr.uniform(-1, 1) * w * (1 - f1) / 2, rr.uniform(-1, 1) * d * (1 - f1) / 2)
        segs.append((o1[0], o1[1], w * f1, d * f1, zA, zB))
        o2 = (o1[0] + rr.uniform(-1, 1) * w * (f1 - f2) / 2, o1[1] + rr.uniform(-1, 1) * d * (f1 - f2) / 2)
        segs.append((o2[0], o2[1], w * f2, d * f2, zB, zt))
    elif style == "apt" and h > 14 and w > 14 and d > 14 and rr.random() < 0.3:
        za = z0 + h * rr.uniform(.4, .7)              # main block + lower annex on one side
        fw = rr.uniform(.5, .7)
        segs.append((-w * (1 - fw) / 2, 0, w * fw, d, z0, zt))
        segs.append((w * fw / 2, 0, w * (1 - fw), d * rr.uniform(.6, .9), z0, za))
    else:
        segs.append((0, 0, w, d, z0, zt))
    broken = rr.random() < (0.22 if style == "thin" else 0.1) and h > 12
    for i, (ox, oy, sw, sd, zb, zt_) in enumerate(segs):
        top = i == len(segs) - 1 or style != "tower" and i == 0
        if broken and i == 0 and len(segs) == 1:
            zc = zb + (zt_ - zb) * rr.uniform(.72, .9)              # upper floors half collapsed
            add_box(bm, W(ox, oy, (zb + zc) / 2), (sw, sd, zc - zb), rz)
            fx = rr.uniform(.35, .6)
            add_box(bm, W(ox - sw * (1 - fx) / 2, oy, (zc + zt_) / 2), (sw * fx, sd, zt_ - zc), rz)
            for _ in range(rr.randint(2, 5)):                       # chunks + bent rebar on the broken floor
                add_box(bt, W(ox + rr.uniform(0, sw * .4), oy + rr.uniform(-sd * .4, sd * .4), zc + 0.8), (rr.uniform(1.5, 4), rr.uniform(1.5, 4), rr.uniform(0.8, 2)), rz + rr.uniform(-.6, .6))
            for _ in range(rr.randint(3, 8)):
                p = W(ox + sw * fx - sw / 2 + rr.uniform(0, sw * (1 - fx)), oy + rr.uniform(-sd / 2, sd / 2), zc)
                add_beam(bt, p, (p[0] + rr.uniform(-2, 2), p[1] + rr.uniform(-2, 2), zc + rr.uniform(1.5, 5)), 0.15)
            windows(bw, W, rz, sw, sd, zb, zc, lod, rr=rr, ox=ox, oy=oy)
            continue
        add_box(bm, W(ox, oy, (zb + zt_) / 2), (sw, sd, zt_ - zb), rz)
        skip = ()
        if style == "slab" and i == 0:
            skip = (2,)                                             # gallery side gets doors instead of windows
        windows(bw, W, rz, sw, sd, zb, zt_, lod, rr=rr, ox=ox, oy=oy, skip=skip,
                faces=((0, 1, 2, 3) if style != "thin" else ((0, 1) if sw >= sd else (2, 3))))
        if i == 0 and style == "apt" and rr.random() < 0.5 and lod >= 1:
            balconies(bt, W, rz, sw, sd, zb, zt_, rr.choice((0, 1, 2, 3)), ox=ox, oy=oy)
        if i == 0 and style == "slab":
            balconies(bt, W, rz, sw, sd, zb, zt_, 2, depth=2.2, gallery=True, ox=ox, oy=oy)
            for sg in (-1, 1):                                      # stair cores at both ends of the gallery
                add_box(bm, W(ox + sw / 2 + 2.5, oy + sg * (sd / 2 - 3), (zb + zt_ + 3) / 2), (5, 5, zt_ - zb + 3), rz)
        if top:
            roof(bt, W, rz, sw, sd, zt_, rr, parapet=style != "thin", lod=lod)
    if lod >= 1 and rr.random() < 0.35:
        pipes(bt, W, rz, segs[0][2], segs[0][3], z0, segs[0][5], rr)


def damage(bt, bw, c, s, rz=0.0, salt=31, p=1.0):
    """全城无序化：随机破损（独立哈希 salt，不改动楼本身的 rr 序列，也不碰主随机数 R）。
    约 1/5 的楼：外墙炸开的暗洞、烧毁的一整层暗带、墙脚的瓦砾堆、靠在墙上的断板。"""
    x, y = c[0], c[1]; w, d, h = s; z0 = c[2] - h / 2
    if h < 8 or min(w, d) < 5:
        return
    rd = hrng(x, y, salt); v = rd.random() / p
    if v > 0.22:
        return
    W = _W(x, y, rz)
    fid, L, off, isx = _faces(w, d)[rd.randint(0, 3)]
    sg = 1 if off > 0 else -1
    def F(u, z, o=0.0):                                     # point on the chosen facade (u along it, o outward)
        return W(u, off + sg * o, z) if isx else W(off + sg * o, u, z)
    def FS(lu, lo, lz):
        return (lu, lo, lz) if isx else (lo, lu, lz)
    if v < 0.10:                                            # 炸开的洞（1–3 处）
        for _ in range(rd.randint(1, 3)):
            u = rd.uniform(-L * .35, L * .35); zc = z0 + rd.uniform(.15, .85) * h
            hw, hh = rd.uniform(3, max(3.5, L * .35)), rd.uniform(3, max(3.5, h * .25))
            add_box(bw, F(u, zc, 0.3), FS(hw, 0.6, hh), rz)
            for _ in range(rd.randint(2, 4)):               # 洞口下挂的钢筋 / 碎块
                q = F(u + rd.uniform(-hw / 2, hw / 2), zc - hh / 2, 0.4)
                add_beam(bt, q, (q[0] + rd.uniform(-1, 1), q[1] + rd.uniform(-1, 1), q[2] - rd.uniform(1.5, 4)), 0.15)
    elif v < 0.15:                                          # 烧毁的一整层：横向暗带
        zc = z0 + rd.uniform(.2, .8) * h
        add_box(bw, F(0, zc, 0.3), FS(L * rd.uniform(.6, 1.0), 0.6, rd.uniform(2.6, 3.4)), rz)
    else:                                                   # 墙脚瓦砾 + 靠在墙上的断板
        u = rd.uniform(-L * .3, L * .3)
        q = F(u, z0, 2.5)
        add_box(bt, q, FS(rd.uniform(3, 7), rd.uniform(2.5, 5), rd.uniform(1.0, 2.5)), rz + rd.uniform(-.4, .4))
        top = F(u, z0 + rd.uniform(4, min(12, h * .6)), 0.3); foot = F(u + rd.uniform(-2, 2), z0, rd.uniform(3, 6))
        add_beam(bt, foot, top, rd.uniform(2, 4), 0.4)
    for _ in range(rd.randint(3, 7)):                       # 碎块
        q = F(rd.uniform(-L / 2, L / 2), z0, rd.uniform(1, 8))
        add_box(bt, (q[0], q[1], q[2] + 0.4), (rd.uniform(.6, 2), rd.uniform(.6, 2), rd.uniform(.4, 1.2)), rd.uniform(0, 3))


def building(bm, bt, bw, c, s, rz=0.0, style="apt", lod=1):
    _building_core(bm, bt, bw, c, s, rz, style, lod)
    damage(bt, bw, c, s, rz, p=(0.5 if style == "shed" else 1.0))


def informal_box(bm, bt, bw, c, s, rz=0.0):
    """stacked self-built box: one window/door patch + sometimes an awning or ladder"""
    add_box(bm, c, s, rz)
    rr = hrng(c[0], c[1], int(c[2] * 10)); W = _W(c[0], c[1], rz); w, d, h = s
    f = rr.randrange(4)
    lx, ly = ((0, d / 2), (0, -d / 2), (w / 2, 0), (-w / 2, 0))[f]
    add_box(bw, W(lx, ly, c[2] - h * 0.05), ((w * .4, 0.4, h * .45) if f < 2 else (0.4, d * .4, h * .45)), rz)
    if rr.random() < 0.25:
        add_box(bt, W(lx * 1.15, ly * 1.15, c[2] + h * .3), ((w * .6, 1.4, 0.15) if f < 2 else (1.4, d * .6, 0.15)), rz)


# ------------------------------------------------------------------ structure
def pillar(bm, px, py, zbot, top, w):
    """structural column with variants; top = underside of the truss of the plate above"""
    rr = hrng(px, py, 7); v = rr.random(); H = top - 10 - zbot
    if v < 0.5:                                                         # square shaft (original)
        add_box(bm, (px, py, zbot + H / 2), (w, w, H))
        if H > 60:
            for zz in range(int(zbot + 40), int(top - 30), 80):        # inspection rings
                add_box(bm, (px, py, zz), (w + 2, w + 2, 2.5))
    elif v < 0.7:                                                       # round shaft with bands
        add_cyl(bm, (px, py, zbot), (px, py, top - 10), w * 0.6, seg=12)
        for zz in range(int(zbot + 30), int(top - 20), 30):
            add_cyl(bm, (px, py, zz), (px, py, zz + 2), w * 0.6 + 1, seg=12)
    elif v < 0.85:                                                      # twin columns with ties and X bracing
        a = rr.choice((0, math.pi / 2)); dx, dy = math.cos(a) * w * .5, math.sin(a) * w * .5
        for sg in (-1, 1):
            add_box(bm, (px + sg * dx, py + sg * dy, zbot + H / 2), (w * .45, w * .45, H))
        n = max(1, int(H / 40))
        for k in range(n + 1):
            zz = zbot + H * k / n
            add_beam(bm, (px - dx, py - dy, zz), (px + dx, py + dy, zz), w * .25)
            if k < n:
                z2 = zbot + H * (k + 1) / n
                add_beam(bm, (px - dx, py - dy, zz), (px + dx, py + dy, z2), w * .12)
                add_beam(bm, (px + dx, py + dy, zz), (px - dx, py - dy, z2), w * .12)
    else:                                                               # shaft on a plinth with corner fins
        add_box(bm, (px, py, zbot + H / 2), (w, w, H))
        add_box(bm, (px, py, zbot + 4), (w * 1.7, w * 1.7, 8))
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            add_box(bm, (px + sx * w * .5, py + sy * w * .5, zbot + H / 2), (w * .2, w * .2, H))
    add_cyl(bm, (px, py, top - 10), (px, py, top), w * 0.6, seg=8, r2=w * 1.6)


def plate_edge(bm_p, bm_d, ol, z_top, thick, seed, on_plate, keep_fn=None, poly_ok=None):
    """parapets on intact stretches, exposed rebar + chunks on broken stretches, dangling cables"""
    rr = random.Random(seed)
    n = len(ol); state = rr.random() < 0.5; run = 0
    for i in range(n):
        A, B = ol[i], ol[(i + 1) % n]
        L_ = math.hypot(B[0] - A[0], B[1] - A[1])
        if L_ < 1:
            continue
        ux, uy = (B[0] - A[0]) / L_, (B[1] - A[1]) / L_
        nx, ny = uy, -ux
        mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
        if on_plate(mx + nx * 3, my + ny * 3):
            nx, ny = -nx, -ny                                            # n points outward
        rz = math.atan2(uy, ux)
        t = 0.0
        while t < L_:
            seg = min(rr.uniform(10, 30), L_ - t)
            px, py = A[0] + ux * (t + seg / 2), A[1] + uy * (t + seg / 2)
            run -= 1
            if run <= 0:
                state = not state; run = rr.randint(2, 8)
            if keep_fn and keep_fn(px, py):
                t += seg; continue
            if state:                                                    # intact: parapet wall
                add_box(bm_p, (px - nx * 0.8, py - ny * 0.8, z_top + 0.6), (seg, 0.6, 1.2), rz)
            else:                                                        # broken lip: rebar + chunks
                for _ in range(rr.randint(2, 6)):
                    s_ = rr.uniform(-seg / 2, seg / 2); zz = z_top - rr.uniform(0.5, thick - 0.5)
                    qx, qy = px + ux * s_, py + uy * s_
                    ln = rr.uniform(1.5, 7)
                    add_beam(bm_d, (qx - nx * 0.5, qy - ny * 0.5, zz), (qx + nx * ln, qy + ny * ln, zz - rr.uniform(0, ln * .6)), 0.18)
                if rr.random() < 0.6:
                    s_ = rr.uniform(-seg / 2, seg / 2)
                    add_box(bm_d, (px + ux * s_ - nx * 2, py + uy * s_ - ny * 2, z_top + 0.8),
                            (rr.uniform(2, 6), rr.uniform(2, 5), rr.uniform(1, 2.5)), rz + rr.uniform(-.5, .5))
                if rr.random() < 0.25:                                    # cable hanging from the lip
                    s_ = rr.uniform(-seg / 2, seg / 2); hl = rr.uniform(8, 40)
                    qx, qy = px + ux * s_ + nx * 0.6, py + uy * s_ + ny * 0.6
                    add_beam(bm_d, (qx, qy, z_top - thick), (qx + rr.uniform(-1, 1), qy + rr.uniform(-1, 1), z_top - thick - hl), 0.3)
            t += seg


def underside_pipes(bm, bounds, zl, g, on_plate_inset, seed):
    """utility mains hung below the truss grid (visible from the level below, e.g. 第25话)"""
    rr = random.Random(seed); x0, x1, y0, y1 = bounds
    lines = []
    y = math.floor(y0 / g) * g
    while y < y1:
        if rr.random() < 0.3:
            lines.append(("x", y + rr.choice((-6, 6))))
        y += g
    x = math.floor(x0 / g) * g
    while x < x1:
        if rr.random() < 0.2:
            lines.append(("y", x + rr.choice((-6, 6))))
        x += g
    for ax, v in lines:
        npipe = rr.randint(1, 3); rad = [rr.uniform(0.8, 2.4) for _ in range(npipe)]
        lo, hi = (x0, x1) if ax == "x" else (y0, y1)
        s = lo; run0 = None; st = 20.0
        while s <= hi + st:
            p = (s, v) if ax == "x" else (v, s)
            ok = s <= hi and on_plate_inset(p[0], p[1])
            if ok and run0 is None:
                run0 = s
            if (not ok) and run0 is not None:
                if s - st - run0 > 40:
                    for k, r_ in enumerate(rad):
                        off = (k - (npipe - 1) / 2) * 5.5; zz = zl - 3 - r_
                        a = (run0, v + off) if ax == "x" else (v + off, run0)
                        b = (s - st, v + off) if ax == "x" else (v + off, s - st)
                        add_cyl(bm, (a[0], a[1], zz), (b[0], b[1], zz), r_, seg=8)
                    hs = run0
                    while hs < s - st:                                   # hangers
                        hp = (hs, v) if ax == "x" else (v, hs)
                        add_beam(bm, (hp[0], hp[1], zl), (hp[0], hp[1], zl - 4 - max(rad) * 2), 0.4)
                        hs += 30
                run0 = None
            s += st
