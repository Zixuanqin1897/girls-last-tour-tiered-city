# -*- coding: utf-8 -*-
# 01 壳层外立面：让壳层像城市里一座用了几百年的巨型设施，而不是灰盒子（没有截图；第1卷 p017 右侧的深色高墙：壁柱、挂管、断挑梁、小窗）。
# 做法：立面分格（壁柱 + 设备层横带 + 小窗/百叶）、外挂检修走廊和消防梯、屋顶设备和加建小屋，
# 墙脚贴建一圈居民楼和棚屋（城市长到了它身上）。避开东门坡道、东侧风扇、西侧桥口。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("shellband", (0.42, 0.42, 0.42, 1))
rr = random.Random(113)
bf, bfd, bfs = bmesh.new(), bmesh.new(), bmesh.new()
BANDS = [L1z + 38, L1z + 74, L1z + 108]              # 设备层横带
FACES = [  # (名称, 沿墙方向起点, 终点, 外法线, 要避开的区间(沿墙坐标))
    ("S", (sx0, sy0), (sx1, sy0), (0, -1), []),
    ("N", (sx0, sy1), (sx1, sy1), (0, 1), []),
    ("W", (sx0, sy0), (sx0, sy1), (-1, 0), [(BY - 30, BY + 30)]),
    ("E", (sx1, sy0), (sx1, sy1), (1, 0), [(-975, -905), (scy - 140, scy - 60), (scy - 40, scy + 40), (scy + 60, scy + 140)]),
]
def on_face(a, b, t, nrm, out, z):
    return (a[0] + (b[0] - a[0]) * t + nrm[0] * out, a[1] + (b[1] - a[1]) * t + nrm[1] * out, z)
for name, a, b, nrm, avoid in FACES:
    L = math.hypot(b[0] - a[0], b[1] - a[1]); along_x = abs(b[0] - a[0]) > 1
    def coord(t):
        return (a[0] + (b[0] - a[0]) * t) if along_x else (a[1] + (b[1] - a[1]) * t)
    def free(t, pad=0):
        c = coord(t); return not any(lo - pad < c < hi + pad for lo, hi in avoid)
    # 壁柱（每 18 m）
    for k in range(1, int(L // 18)):
        t = k * 18 / L
        if free(t, 3) and name != "W":                                               # 西立面 s01 已有壁柱
            add_box(bf, on_face(a, b, t, nrm, 1.2, (L1z + SH_TOP) / 2), (2.4 if along_x else 2.4, 2.4, SH_TOP - L1z))
    # 设备层横带 + 带下一排小窗/百叶
    for zb in BANDS:
        add_box(bfd, on_face(a, b, 0.5, nrm, 0.6, zb), ((L + 2) if along_x else 1.2, 1.2 if along_x else (L + 2), 3.0))
        for k in range(int(L // 6)):
            t = (k + 0.5) * 6 / L
            if free(t, 2) and rr.random() < 0.7:
                add_box(bfd, on_face(a, b, t, nrm, 0.15, zb - 4.5), (3.0 if along_x else 0.4, 0.4 if along_x else 3.0, 1.6))
    # 大百叶通风口（暗格栅，上部）
    for k in range(int(L // 60)):
        t = (k + 0.5) * 60 / L
        if free(t, 12):
            c = on_face(a, b, t, nrm, 0.2, L1z + 92)
            add_box(bfd, c, (16 if along_x else 0.4, 0.4 if along_x else 16, 10))
            for j in range(6):
                add_box(bf, (c[0] + nrm[0] * 0.3, c[1] + nrm[1] * 0.3, c[2] - 4.2 + j * 1.6), (16 if along_x else 0.5, 0.5 if along_x else 16, 0.25))
    # 外挂检修走廊（中间那道横带上，带栏杆，局部断掉）
    if name in ("S", "N", "W"):
        zc = BANDS[1] + 1.6
        t = 0.02
        while t < 0.98:
            t1 = min(t + rr.uniform(0.08, 0.2), 0.98)
            if free(t, 2) and free(t1, 2):
                p0, p1 = on_face(a, b, t, nrm, 1.8, zc), on_face(a, b, t1, nrm, 1.8, zc)
                add_beam(bfs, p0, p1, 3.0 if True else 0, 0.3)
                q0, q1 = on_face(a, b, t, nrm, 3.2, zc + 1.1), on_face(a, b, t1, nrm, 3.2, zc + 1.1)
                add_beam(bfs, q0, q1, 0.08)
                for k in range(int((t1 - t) * L / 6)):
                    tt = t + k * 6 / L
                    add_beam(bfs, on_face(a, b, tt, nrm, 0.3, zc - 0.2), on_face(a, b, tt, nrm, 3.0, zc - 2.4), 0.15)
            t = t1 + rr.uniform(0.0, 0.05)
    # 外挂消防梯（之字形，从 L1 到屋面），每面 1–2 部
    for t in ([0.23, 0.71] if name in ("S", "N") else [0.3]):
        if not free(t, 10):
            continue
        zz, k = L1z, 0
        while zz < SH_TOP - 4:
            s_ = 1 if k % 2 == 0 else -1
            p0 = on_face(a, b, t - s_ * 4 / L, nrm, 2.0, zz); p1 = on_face(a, b, t + s_ * 4 / L, nrm, 2.0, zz + 4)
            add_beam(bfs, p0, p1, 1.4, 0.2)
            add_box(bfs, on_face(a, b, t + s_ * 5 / L, nrm, 2.0, zz + 4), (2.2, 2.2, 0.2))
            zz += 4; k += 1
        for o_ in (-5, 5):
            add_beam(bfs, on_face(a, b, t + o_ / L, nrm, 3.0, L1z), on_face(a, b, t + o_ / L, nrm, 3.0, SH_TOP), 0.25)
    # 墙上斜挂的竖管
    for k in range(3):
        t = rr.uniform(0.05, 0.95)
        if free(t, 6) and name != "W":
            r_ = rr.uniform(0.8, 1.6)
            add_cyl(bf, on_face(a, b, t, nrm, 2.5, L1z), on_face(a, b, t, nrm, 2.5, SH_TOP - rr.uniform(10, 50)), r_, seg=10)

# ------------------------------------------------------------------ 屋顶：通风塔、水箱、天线、加建小屋
for k in range(6):
    x_, y_ = sx0 + 50 + (k % 3) * 160 + rr.uniform(-20, 20), sy0 + 90 + (k // 3) * 180 + rr.uniform(-20, 20)
    add_box(bf, (x_, y_, SH_TOP + 7), (16, 16, 14))
    add_box(bfd, (x_, y_ - 8.1, SH_TOP + 9), (12, 0.3, 6))
for k in range(4):
    x_, y_ = sx0 + 120 + k * 70, sy1 - 40
    add_cyl(bf, (x_, y_, SH_TOP + 6), (x_, y_, SH_TOP + 16), 6, seg=20)
    for dx_ in (-4, 4):
        add_beam(bfs, (x_ + dx_, y_, SH_TOP), (x_ + dx_, y_, SH_TOP + 6), 0.4)
for k in range(5):
    x_, y_ = rr.uniform(sx0 + 30, sx1 - 30), rr.uniform(sy0 + 30, sy1 - 30)
    add_beam(bfs, (x_, y_, SH_TOP), (x_, y_, SH_TOP + rr.uniform(15, 30)), 0.5)
bh1, bh2, bhw = bmesh.new(), bmesh.new(), bmesh.new()
for k in range(14):                                                               # 屋顶加建小屋（有人住在上面）
    x_, y_ = sx0 + 250 + rr.uniform(-60, 60), sy0 + 60 + rr.uniform(-30, 40)
    w_, d_, h_ = rr.uniform(6, 12), rr.uniform(5, 9), rr.uniform(3, 7)
    informal_box(bh1, bh2, bhw, (x_, y_, SH_TOP + h_ / 2), (w_, d_, h_), rr.uniform(-0.2, 0.2))

# ------------------------------------------------------------------ 墙脚贴建：一圈居民楼、棚屋（先清掉紧贴壳层的随机楼块）
RING = 26
clear_scatter("L1", [(sx0 - RING, sy0 - RING), (sx1 + RING, sy0 - RING), (sx1 + RING, sy1 + RING), (sx0 - RING, sy1 + RING)])
for name, a, b, nrm, avoid in FACES:
    if name == "E":
        avoid = [(-990, -890)]                                                     # 东侧只避开坡道和门
    L = math.hypot(b[0] - a[0], b[1] - a[1]); along_x = abs(b[0] - a[0]) > 1
    u = 4.0
    while u < L - 6:
        w_ = rr.uniform(14, 30)
        t0, t1 = u / L, min((u + w_) / L, 1)
        c0 = (a[0] + (b[0] - a[0]) * (t0 + t1) / 2) if along_x else (a[1] + (b[1] - a[1]) * (t0 + t1) / 2)
        if not any(lo - w_ / 2 < c0 < hi + w_ / 2 for lo, hi in avoid) and rr.random() < 0.85:
            dep = rr.uniform(10, 20); h_ = rr.uniform(14, 48) if rr.random() < 0.7 else rr.uniform(5, 10)
            c = on_face(a, b, (t0 + t1) / 2, nrm, dep / 2 + 0.5, L1z + h_ / 2)
            sz = (w_ - 2, dep, h_) if along_x else (dep, w_ - 2, h_)
            if h_ > 12:
                building(bh1 if rr.random() < .6 else bh2, bfs, bhw, c, sz, 0, "apt", 2)
            else:
                informal_box(bh1, bh2, bhw, c, sz, 0)
        u += w_ + rr.uniform(0, 4)
mk("01 壳层立面", bf, lc("L1", "精修"), COL["shell"]); mk("01 壳层立面_横带与窗", bfd, lc("L1", "精修"), COL["shellband"])
mk("01 壳层立面_外挂钢构", bfs, lc("L1", "精修"), COL["steel"])
mk("01 壳层贴建", bh1, lc("L1", "精修"), COL["informal"]); mk("01 壳层贴建2", bh2, lc("L1", "精修"), COL["bld2"]); mk("01 壳层贴建_窗", bhw, lc("L1", "精修"), COL["win"])
