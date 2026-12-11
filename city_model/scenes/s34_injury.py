# -*- coding: utf-8 -*-
# 34 受伤（截图“34 受伤”是漫画分格；第5卷 p025–032，考证 Q8）：正在塌陷的工地——钢管脚手架、交叉斜撑、斜搭的格构梁、
# 半截楼板（局部塌落倾斜）、吊着的链条和吊钩；唯一通路是正在铺设的骨架梁道（主脚本的 path）。
# 替换占位“34 深坑骨架”“34 塌陷楼板”“34 坑底”（主脚本里它们的 R 调用照常跑，几何丢弃）。
# 按“工地真的在施工”的结构逻辑排布，同时保留杂乱感——
#   柱：不规则柱网（随机数的抽取顺序不要改，否则柱子位置会变），柱脚落在坑底；
#   主梁：只架在相邻两根柱子之间，或者从柱子单侧悬挑（不超过跨度的 1/3）；
#   楼板：两边都有梁的格子铺半截楼板；只有一边有梁的格子是塌落板——绕那根梁转下去，直到碰到下层的梁、板或坑底；
#   斜撑、格构梁：两端都在柱子上（X 撑在相邻两柱之间，格构梁跨 1–3 个开间、可以斜搭）；吊链从梁底面垂下；
#   坑底：夯土 / 碎石分块（块间留缝）、
#   材料堆、积雪，顶面比 L3 楼面高 0.15–0.4 m，底面埋进楼板 0.1 m，不共面；
#   塌陷楼板：动线走的那块（第 0 块）位置固定；另外三块贴在它下面一层层叠着，上端在 L4 断口，下端截在 L3 楼面上。
PLACEHOLDER_OFF.add("34 深坑骨架"); PLACEHOLDER_OFF.add("34 塌陷楼板"); PLACEHOLDER_OFF.add("34 坑底")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("timber", (0.55, 0.46, 0.36, 1))
COL.setdefault("snow", (0.98, 0.98, 1.0, 1))
r34 = random.Random(3401)
c34 = lc("L4", "精修")
bG, bSc, bW, bSl = (bmesh.new() for _ in range(4))               # 钢梁 / 脚手架钢管 / 木斜撑 / 楼板
bF1, bF2, bF3, bSn, bMat = (bmesh.new() for _ in range(5))       # 坑底：夯土 / 碎石 / 湿土 / 积雪 / 材料堆
pit = S["pit34"]["poly"]; px0, px1, py0, py1 = poly_bounds(pit)
Z3, Z4 = Z["L3"], Z["L4"]
LV = (Z3 + 30, Z3 + 75, Z3 + 115)
# 骨架梁道上方 3.5 m、两侧 4 m 以内不放杂乱构件，保证人和车能通过
path = [(px1 + 10, (py0 + py1) / 2, Z4), (px1 - 90, (py0 + py1) / 2 + 30, Z3 + 115), (px0 + 160, (py0 + py1) / 2 - 20, Z3 + 75), (px0 + 60, (py0 + py1) / 2 + 40, Z3 + 30), (-728, 1318, Z3)]   # 终点放在断裂带以外，避免落进裂缝
def _wz(x, y):
    best = None
    for a_, b_ in zip(path, path[1:]):
        A_, B_ = Vector(a_), Vector(b_); d_ = B_ - A_; L2 = d_.x * d_.x + d_.y * d_.y
        t = max(0.0, min(1.0, ((x - A_.x) * d_.x + (y - A_.y) * d_.y) / L2)) if L2 > 0 else 0.0
        q = A_ + d_ * t; dd = math.hypot(x - q.x, y - q.y)
        if best is None or dd < best[0]:
            best = (dd, q.z)
    return best
def _conflict(co):
    dd, zw = _wz(co.x, co.y)
    return dd < 4.0 and zw - 1.2 < co.z < zw + 3.5
def safe(target, fn, *a, **k):
    """在梁道净空里的整件不放；放了返回 True"""
    t = bmesh.new(); fn(t, *a, **k)
    bad = False
    for e in t.edges:
        p0, p1 = e.verts[0].co, e.verts[1].co; n = max(1, int((p1 - p0).length / 1.5))
        if any(_conflict(p0.lerp(p1, j / n)) for j in range(n + 1)):
            bad = True; break
    if not bad:
        me = bpy.data.meshes.new("_t"); t.to_mesh(me); target.from_mesh(me); bpy.data.meshes.remove(me)
    t.free()
    return not bad
# ------------------------------------------------------------------ 坑底（先建：后面的落点都以它为准）
FT = 20.0                                                         # 分块 20 m，块间 0.4 m 的缝
_ftop = {}
def _floor_z(x, y):
    i, j = int((x - px0) // FT), int((y - py0) // FT)
    return _ftop.get((i, j), Z3 + 0.15)
_fi = 0
for i in range(int(math.ceil((px1 - px0) / FT))):
    for j in range(int(math.ceil((py1 - py0) / FT))):
        x0_, y0_ = px0 + i * FT, py0 + j * FT; x1_, y1_ = min(px1, x0_ + FT), min(py1, y0_ + FT)
        cx_, cy_ = (x0_ + x1_) / 2, (y0_ + y1_) / 2
        f = math.sin(cx_ * 0.021 + 1.3) + math.sin(cy_ * 0.017 - 0.4) + math.sin((cx_ + cy_) * 0.011) + r34.uniform(-0.5, 0.5)
        top = Z3 + 0.15 + r34.uniform(0, 0.25); _ftop[(i, j)] = top
        add_box(bF1 if f > 0.3 else (bF2 if f > -1.1 else bF3), (cx_, cy_, (top + Z3 - 0.1) / 2), (x1_ - x0_ - 0.4, y1_ - y0_ - 0.4, top - Z3 + 0.1))
# ------------------------------------------------------------------ 柱：不规则网格，粗细不一，部分歪斜、部分断在半空（随机数的抽取顺序不要改，否则柱子位置会变）
COLS = {}
for gi, gx in enumerate(range(int(px0) + 12, int(px1), 44)):
    for gj, gy in enumerate(range(int(py0) + 12, int(py1), 44)):
        if r34.random() < 0.3:
            continue
        x_, y_ = gx + r34.uniform(-8, 8), gy + r34.uniform(-8, 8)
        top = Z4 - 10 if r34.random() > 0.25 else r34.choice(LV) + r34.uniform(0, 20)
        lean = Vector((r34.uniform(-1, 1), r34.uniform(-1, 1), 0)) * (r34.uniform(3, 12) if r34.random() < 0.25 else 0)
        w_ = r34.uniform(1.6, 3.2)
        if safe(bG, add_beam, (x_, y_, Z3), (x_ + lean.x, y_ + lean.y, top), w_):
            COLS[(gi, gj)] = (Vector((x_, y_, Z3)), Vector((x_ + lean.x, y_ + lean.y, top)), w_)
def col_at(c, z):
    """柱轴线在高度 z 处的点（柱子要高过 z + 1.5 才算）"""
    b_, t_, w_ = COLS[c]
    if not (Z3 + 1 <= z <= t_.z - 1.5):
        return None
    return b_.lerp(t_, (z - Z3) / (t_.z - Z3))
# ------------------------------------------------------------------ 解析支撑面：已放的梁顶、板顶、坑底（塌落板、吊链、材料堆找落点用）
SUP = []                                                          # ("beam", p0, p1, w, h) 或 ("quad", [4 个顶面角点])
def _seg_t(x, y, a_, b_):
    d_ = b_ - a_; L2 = d_.x * d_.x + d_.y * d_.y
    t = max(0.0, min(1.0, ((x - a_.x) * d_.x + (y - a_.y) * d_.y) / L2)) if L2 > 0 else 0.0
    return t, math.hypot(x - (a_.x + d_.x * t), y - (a_.y + d_.y * t))
def _quad_z(x, y, q):
    """点在四边形（顶面）的水平投影里时，返回顶面在该点的高度（两个三角形插值）"""
    for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
        (x1, y1, z1), (x2, y2, z2), (x3, y3, z3) = tri
        den = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if abs(den) < 1e-9:
            continue
        l1 = ((y2 - y3) * (x - x3) + (x3 - x2) * (y - y3)) / den; l2 = ((y3 - y1) * (x - x3) + (x1 - x3) * (y - y3)) / den; l3 = 1 - l1 - l2
        if min(l1, l2, l3) >= -1e-6:
            return l1 * z1 + l2 * z2 + l3 * z3
    return None
def sup_z(x, y, below):
    """(x,y) 处、低于 below 的最高支撑面"""
    best = _floor_z(x, y)
    for s_ in SUP:
        if s_[0] == "beam":
            _, a_, b_, w_, h_ = s_; t, dd = _seg_t(x, y, a_, b_)
            if dd <= w_ / 2:
                z_ = a_.z + (b_.z - a_.z) * t + h_ / 2
                if best < z_ < below:
                    best = z_
        else:
            z_ = _quad_z(x, y, s_[1])
            if z_ is not None and best < z_ < below:
                best = z_
    return best
def _slab(bm_t, q, th):
    """顶面四角 q（逆时针），向下 th 的板"""
    vs = [bm_t.verts.new(p) for p in q] + [bm_t.verts.new((p[0], p[1], p[2] - th)) for p in q]
    for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm_t.faces.new([vs[i] for i in f])
def _ccw(q):
    a_ = sum((q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1]) for i in range(4))
    return q if a_ > 0 else q[::-1]
# ------------------------------------------------------------------ 各层：主梁（柱到柱 / 单侧悬挑）、半截楼板、塌落板、X 撑
EDGE = {}                                                         # (c1, c2, 层) → (p0, p1, w, h)，只记平的满跨梁（楼板用）
nb = {"full": 0, "tilt": 0, "cant": 0, "slab": 0, "fall": 0, "x": 0, "knee": 0}
for li, zz in enumerate(LV):
    for c in sorted(COLS):
        for dn in ((1, 0), (0, 1)):
            c2 = (c[0] + dn[0], c[1] + dn[1])
            p0 = col_at(c, zz)
            if p0 is None:
                continue
            w_, h_ = r34.uniform(1.2, 2.2), r34.uniform(1.8, 3)
            p1 = col_at(c2, zz) if c2 in COLS else None
            u = r34.random()
            if p1 is not None and u < 0.72:                       # 满跨主梁
                tilt = r34.random() < 0.2
                q1 = col_at(c2, zz + r34.uniform(-3, 3)) if tilt else p1
                q1 = q1 or p1
                if safe(bG, add_beam, p0, q1, w_, h_):
                    SUP.append(("beam", p0, q1, w_, h_)); nb["tilt" if q1 is not p1 else "full"] += 1
                    if q1 is p1:
                        EDGE[(c, c2, li)] = (p0, p1, w_, h_)
            elif u < (0.85 if p1 is not None else 0.35):          # 单侧悬挑（不超过跨度的 1/3），从这头或那头伸出
                src, dst = (c, c2) if (p1 is None or r34.random() < 0.5) else (c2, c)
                a_ = col_at(src, zz)
                if a_ is None:
                    continue
                far = col_at(dst, zz) if dst in COLS else None
                tgt = far if far is not None else a_ + Vector((dn[0], dn[1], 0)) * (44 if src == c else -44)
                L_ = (tgt - a_).length * r34.uniform(0.15, 0.33)
                b_ = a_ + (tgt - a_).normalized() * L_
                if safe(bG, add_beam, a_, b_, w_, h_):
                    SUP.append(("beam", a_, b_, w_, h_)); nb["cant"] += 1
    # 楼板：一个开间两侧都有平梁 → 半截楼板；只有一侧 → 塌落板（绕这根梁转下去，碰到下面的东西为止）
    for c in sorted(COLS):
        for (dA, dB) in (((1, 0), (0, 1)), ((0, 1), (1, 0))):     # 梁的方向 dA，铺板的方向 dB
            cA2 = (c[0] + dA[0], c[1] + dA[1]); cB = (c[0] + dB[0], c[1] + dB[1]); cB2 = (cB[0] + dA[0], cB[1] + dA[1])
            eA, eB = EDGE.get((c, cA2, li)), EDGE.get((cB, cB2, li))
            if eA is None and eB is None:
                continue
            u = r34.random()
            if eA is not None and eB is not None and u < 0.8:
                t0, t1 = r34.uniform(0, 0.35), r34.uniform(0.65, 1.0)
                th = 0.7; zt = max(eA[0].z + eA[3] / 2, eB[0].z + eB[3] / 2) + th
                q = [eA[0].lerp(eA[1], t0), eA[0].lerp(eA[1], t1), eB[0].lerp(eB[1], t1), eB[0].lerp(eB[1], t0)]
                q = _ccw([(p.x, p.y, zt) for p in q])
                if safe(bSl, _slab, q, th):
                    SUP.append(("quad", q)); nb["slab"] += 1
            elif (eA is None) != (eB is None) and u < 0.6:
                e = eA or eB; far_dir = Vector((dB[0], dB[1], 0)) * (1 if eA is not None else -1)
                t0, t1 = r34.uniform(0, 0.3), r34.uniform(0.6, 1.0); D_ = r34.uniform(22, 40); th = 0.7
                H0, H1 = e[0].lerp(e[1], t0), e[0].lerp(e[1], t1); zh = e[0].z + e[3] / 2 + th
                ang = None
                for k in range(2, 60):                            # 2°…118°以内找第一次碰到的角度
                    a_ = math.radians(k * 1.5)
                    hit = False
                    for s_ in (0.35, 0.7, 1.0):
                        for hp in (H0, (H0 + H1) / 2, H1):
                            px_, py_ = hp.x + far_dir.x * D_ * s_ * math.cos(a_), hp.y + far_dir.y * D_ * s_ * math.cos(a_)
                            zb_ = zh - D_ * s_ * math.sin(a_) - th / max(0.2, math.cos(a_))
                            if zb_ <= sup_z(px_, py_, zh - 0.5):
                                hit = True; break
                        if hit:
                            break
                    if hit:
                        ang = a_; break
                if ang is None or math.degrees(ang) > 75:
                    continue
                fx, fy, fz = far_dir.x * D_ * math.cos(ang), far_dir.y * D_ * math.cos(ang), -D_ * math.sin(ang)
                q = [(H0.x, H0.y, zh), (H1.x, H1.y, zh), (H1.x + fx, H1.y + fy, zh + fz), (H0.x + fx, H0.y + fy, zh + fz)]
                q = _ccw(q)
                if safe(bSl, _slab, q, th):
                    SUP.append(("quad", q)); nb["fall"] += 1
    # X 撑（木架、钢管）：相邻两柱之间，从下一层到这一层
    z_lo = Z3 + 2 if li == 0 else LV[li - 1]
    for c in sorted(COLS):
        for dn in ((1, 0), (0, 1)):
            c2 = (c[0] + dn[0], c[1] + dn[1])
            if c2 not in COLS or r34.random() > 0.35:
                continue
            za, zb_ = z_lo + r34.uniform(0, 4), zz - r34.uniform(0, 4)
            a0, a1, b0, b1 = col_at(c, za), col_at(c, zb_), col_at(c2, za), col_at(c2, zb_)
            if None in (a0, a1, b0, b1):
                continue
            tgt = bW if r34.random() < 0.5 else bSc; wd_ = r34.uniform(0.3, 0.7)
            if safe(tgt, add_beam, a0, b1, wd_):
                nb["x"] += 1
                if r34.random() < 0.6:
                    safe(tgt, add_beam, a1, b0, wd_)
    # 隅撑：柱子到梁底，45° 左右
    for s_ in [s for s in SUP if s[0] == "beam" and abs(s[1].z - zz) < 0.1]:
        if r34.random() > 0.3:
            continue
        _, a_, b_, w_, h_ = s_; d_ = (b_ - a_)
        if d_.length < 10:
            continue
        L_ = r34.uniform(4, 7); q = a_ + d_.normalized() * L_ - Vector((0, 0, h_ / 2))
        if safe(bSc, add_beam, q, a_ - Vector((0, 0, L_)), 0.35):
            nb["knee"] += 1
# ------------------------------------------------------------------ 斜搭的格构梁（截图里横穿画面的那几根）：两端都在柱子上，跨 1–3 个开间
_ck = sorted(COLS); n_g = 0
for k in range(90):
    if n_g >= 12:
        break
    c1, c2 = r34.choice(_ck), r34.choice(_ck)
    di, dj = abs(c1[0] - c2[0]), abs(c1[1] - c2[1])
    if not (1 <= max(di, dj) <= 3 and di + dj >= 1):
        continue
    za = r34.uniform(Z3 + 20, Z4 - 20); zb_ = za + r34.uniform(-35, 35)
    a_, b_ = col_at(c1, za), col_at(c2, zb_)
    if a_ is None or b_ is None:
        continue
    if safe(bG, lattice_girder, a_, b_, h=3.0, wd=2.0, w=0.35, wb=0.18):
        n_g += 1
# ------------------------------------------------------------------ 脚手架塔（钢管），立在坑底
SCF = []
for k in range(9):
    x_, y_ = r34.uniform(px0 + 20, px1 - 20), r34.uniform(py0 + 20, py1 - 20)
    sx_, sy_, h_, rz_ = r34.uniform(6, 12), r34.uniform(4, 8), r34.uniform(40, 120), r34.uniform(0, 1.57)
    if safe(bSc, add_scaffold, (x_, y_, Z3), sx_, sy_, h_, step=3.2, w=0.18, rz=rz_):
        SCF.append((x_, y_, math.hypot(sx_, sy_) / 2))
# ------------------------------------------------------------------ 吊链和吊钩：从梁的底面垂下，下端离下面的东西至少 3 m
_bm_ = [s for s in SUP if s[0] == "beam"]; n_h = 0
for k in range(40):
    if n_h >= 12 or not _bm_:
        break
    _, a_, b_, w_, h_ = r34.choice(_bm_); t = r34.uniform(0.2, 0.8)
    top = a_.lerp(b_, t) - Vector((0, 0, h_ / 2)); L_ = r34.uniform(8, 30)
    L_ = min(L_, top.z - sup_z(top.x, top.y, top.z - 0.5) - 4.6)
    if L_ < 4:
        continue
    if safe(bSc, add_beam, top, top + Vector((r34.uniform(-0.6, 0.6), 0, -L_)), 0.12):
        safe(bG, add_box, top + Vector((0, 0, -L_ - 0.8)), (1.4, 0.6, 1.6)); n_h += 1
# ------------------------------------------------------------------ 骨架梁道（唯一通路，同主脚本的 path），两侧临时栏杆；中间的节点下面各立一根柱
for a_, b_ in zip(path, path[1:]):
    A_, B_ = Vector(a_), Vector(b_); d_ = (B_ - A_); n_ = Vector((-d_.y, d_.x, 0)).normalized()
    add_beam(bG, A_, B_, 5, 1.2)
    for s_ in (-1, 1):
        add_beam(bSc, A_ + n_ * 2.6 * s_ + Vector((0, 0, 1.1)), B_ + n_ * 2.6 * s_ + Vector((0, 0, 1.1)), 0.06)
        for k in range(int(d_.length // 3)):
            q = A_ + d_ * (k / (d_.length // 3)) + n_ * 2.6 * s_
            add_beam(bSc, q, q + Vector((0, 0, 1.1)), 0.06)
for p_ in path[1:-1]:                                             # 梁道的转折点下面补一根柱子 + 柱头托梁，避免悬空
    add_beam(bG, (p_[0], p_[1], Z3), (p_[0], p_[1], p_[2] - 0.6), 2.4)
    add_box(bG, (p_[0], p_[1], p_[2] - 1.1), (7, 7, 1.0))
    SUP.append(("beam", Vector((p_[0] - 3.5, p_[1], p_[2] - 0.6)), Vector((p_[0] + 3.5, p_[1], p_[2] - 0.6)), 7, 0.0))
# ------------------------------------------------------------------ 坑底的材料堆和积雪（避开柱子、脚手架，头顶 6 m 内没有塌下来的板）
def _clear(x, y, r_):
    if any(math.hypot(x - b_.x, y - b_.y) < r_ + w_ / 2 + 1.5 for (b_, t_, w_) in COLS.values()):
        return False
    if any(math.hypot(x - a_, y - b_) < r_ + c_ + 1 for (a_, b_, c_) in SCF):
        return False
    if _wz(x, y)[0] < r_ + 4 and _wz(x, y)[1] < Z3 + 8:
        return False
    return all(sup_z(x + u, y + v, Z3 + 6) <= _floor_z(x + u, y + v) + 0.01 for (u, v) in ((0, 0), (r_, 0), (-r_, 0), (0, r_), (0, -r_)))
HEAP = []; n_m = 0
for k in range(80):
    if n_m >= 16:
        break
    x_, y_ = r34.uniform(px0 + 10, px1 - 10), r34.uniform(py0 + 10, py1 - 10); kind = r34.choice(("gravel", "gravel", "beams", "panels"))
    r_ = r34.uniform(4, 9) if kind == "gravel" else 9
    if not _clear(x_, y_, r_) or any(math.hypot(x_ - a_, y_ - b_) < r_ + c_ + 2 for (a_, b_, c_) in HEAP):
        continue
    zf = max(_floor_z(x_ + u, y_ + v) for (u, v) in ((0, 0), (r_, 0), (-r_, 0), (0, r_), (0, -r_))) - 0.05
    if kind == "gravel":                                          # 碎石堆
        add_cyl(bMat, (x_, y_, zf), (x_, y_, zf + r34.uniform(1.8, 3.6)), r_, seg=12, r2=r_ * 0.15)
    elif kind == "beams":                                         # 成捆的钢梁：两根垫木上叠几层
        yaw = r34.uniform(0, 3.14); dv = Vector((math.cos(yaw), math.sin(yaw), 0)); nv = Vector((-dv.y, dv.x, 0)); L_ = r34.uniform(12, 17)
        for s_ in (-0.3, 0.3):
            add_beam(bW, Vector((x_, y_, zf + 0.2)) + dv * L_ * s_ - nv * 2.4, Vector((x_, y_, zf + 0.2)) + dv * L_ * s_ + nv * 2.4, 0.4)
        for lay in range(r34.randint(2, 4)):
            for m in range(4 - lay % 2):
                o = Vector((x_, y_, zf + 0.4 + 0.35 + lay * 0.7)) + nv * (m - 1.5 + 0.5 * (lay % 2)) * 1.0
                add_beam(bG, o - dv * L_ / 2, o + dv * L_ / 2, 0.6, 0.7)
    else:                                                         # 叠放的预制板
        yaw = r34.uniform(0, 3.14)
        for lay in range(r34.randint(3, 9)):
            add_box(bSl, (x_ + r34.uniform(-0.3, 0.3), y_ + r34.uniform(-0.3, 0.3), zf + 0.2 + lay * 0.36), (8, 3.2, 0.32), yaw + r34.uniform(-0.05, 0.05))
    HEAP.append((x_, y_, r_)); n_m += 1
n_s = 0
for k in range(60):                                               # 积雪：坑底露天处的几片
    x_, y_ = r34.uniform(px0 + 8, px1 - 8), r34.uniform(py0 + 8, py1 - 8); r_ = r34.uniform(5, 14)
    if not _clear(x_, y_, r_ * 0.6) or any(math.hypot(x_ - a_, y_ - b_) < r_ + c_ for (a_, b_, c_) in HEAP):
        continue
    zf = max(_floor_z(x_ + u, y_ + v) for (u, v) in ((0, 0), (r_, 0), (-r_, 0), (0, r_), (0, -r_)))
    add_cyl(bSn, (x_, y_, zf - 0.05), (x_, y_, zf + 0.12), r_, seg=9, r2=r_ * 0.8); n_s += 1
for s_ in SUP:                                                    # 顶层的平板上也积一层雪
    if s_[0] == "quad" and abs(s_[1][0][2] - s_[1][2][2]) < 0.05 and s_[1][0][2] > LV[2]:
        q = s_[1]; c_ = Vector((sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4, q[0][2]))
        qq = [(c_.x + (p[0] - c_.x) * 0.85, c_.y + (p[1] - c_.y) * 0.85, q[0][2] + 0.15) for p in q]
        _slab(bSn, qq, 0.17)
print("34：柱 %d，梁 满跨 %d / 斜 %d / 悬挑 %d，半截楼板 %d，塌落板 %d，X 撑 %d，隅撑 %d，格构梁 %d，脚手架 %d，吊钩 %d，材料堆 %d，积雪 %d" % (
    len(COLS), nb["full"], nb["tilt"], nb["cant"], nb["slab"], nb["fall"], nb["x"], nb["knee"], n_g, len(SCF), n_h, n_m, n_s))
# ------------------------------------------------------------------ 塌陷楼板（第34话：从 L4 西缘斜塌到 L3）
# 第 0 块（宽 60 m）是动线（L4-d）走的那块，端点坐标写死。下面三块按同一轴线一层层叠在它下面（每块往下错一个板厚、
# 往两侧错开几米，露出参差的板边），上端在 L4 断口的板厚和桁架里，下端截在 L3 楼面上（射线确认落在楼板上，不落进断裂带）。
col_ = [c for c in S["connectors"] if c["kind"] == "collapse"][0]["pts"]
A, B = Vector(col_[0]), Vector(col_[1])
P0, P1 = Vector((-585.2, 1264.4, Z4 - 5)), Vector((-755.2, 1369.4, Z3 + 2))   # 第 0 块的固定端点（写死，不从 r34 序列取）
d0 = (P1 - P0).normalized(); up = Vector((0, 0, 1)); a0 = d0.cross(up).normalized(); n0 = a0.cross(d0).normalized()
if n0.z < 0:
    n0 = -n0
add_beam(bSl, P0, P1, 60, 6)
for j in range(6):                                               # 断口钢筋
    q = P0 + Vector((r34.uniform(-25, 25), r34.uniform(-25, 25), 0))
    add_beam(bSc, q, q + Vector((r34.uniform(-3, 3), r34.uniform(-3, 3), r34.uniform(2, 7))), 0.15)
_dg34 = ray_dg(); n_c = 0
for k, (wd_, lat) in enumerate(((50, 9.0), (42, -7.0), (34, 4.0)), start=1):
    off = -n0 * (6.0 * k) + a0 * lat
    Q0, Q1 = P0 + off, P1 + off
    # 下端截到板底碰到 L3 楼面（Z3）的位置
    zb0, zb1 = Q0.z - 3 * n0.z, Q1.z - 3 * n0.z
    t_end = (zb0 - Z3) / (zb0 - zb1) if zb0 > zb1 else 1.0
    Q1t = Q0.lerp(Q1, min(1.0, t_end) + 0.004)
    foot = [(Q1t + a0 * (wd_ / 2 * s_) - d0 * 2).xy for s_ in (-0.9, 0, 0.9)]
    zz_ = drop_z(_dg34, foot, Z3 + 30, flat=0.6)
    hit_ok = all((h := ray_down(_dg34, p.x, p.y, Z3 + 30)) is not None and h[2].startswith(("L3_楼板", "34 ")) for p in foot)
    if zz_ is None or abs(zz_ - Z3) > 0.8 or not hit_ok:
        print("34 塌陷楼板 %d：下端不在 L3 楼面上，不放" % k); continue
    add_beam(bSl, Q0, Q1t, wd_, 6); n_c += 1
    for j in range(4):
        q = Q0 + a0 * r34.uniform(-wd_ / 2.5, wd_ / 2.5) + n0 * 3
        add_beam(bSc, q, q + Vector((r34.uniform(-3, 3), r34.uniform(-3, 3), r34.uniform(2, 6))), 0.15)
print("34 塌陷楼板：第 0 块 + 叠在下面 %d 块" % n_c)
mk("34 钢梁与柱", bG, c34, COL["steel"]); mk("34 脚手架", bSc, c34, COL["scaffold"]); mk("34 木斜撑", bW, c34, COL["timber"])
mk("34 半截楼板", bSl, c34, COL["concrete"])
mk("34 坑底 夯土", bF1, c34, (0.55, 0.50, 0.43, 1)); mk("34 坑底 碎石", bF2, c34, (0.63, 0.61, 0.57, 1)); mk("34 坑底 湿土", bF3, c34, (0.45, 0.42, 0.38, 1))
mk("34 坑底积雪", bSn, c34, COL["snow"]); mk("34 材料堆", bMat, c34, (0.58, 0.56, 0.53, 1))
