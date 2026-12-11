# -*- coding: utf-8 -*-
# 06 遭遇：深沟 + 炸倒后横跨沟壑的板楼（截图 06 俯视；第1卷 p103–118）
# p105：两侧高楼之间一条又深又窄、笔直的沟，“这个沟实在过不去啊……没有桥啊”；p108：沟边一组细高储罐（筒仓）；
# p109–111：金泽炸倒沟边一栋高板楼，楼体整个躺倒、横跨沟壑；p116–118：爬上瓦砾堆过沟。
# 截图 06：从东南高处俯视，沟从左下斜向右上，倒下的板楼立面朝上（窗格），两端是瓦砾；两侧是幕墙网格的高层板楼，地面平整积雪。
# 替换灰模占位“06 沟壑”（沟壁+沟底+占位横板）和“06 水面”。
PLACEHOLDER_OFF.add("06 沟壑"); PLACEHOLDER_OFF.add("06 水面")   # 原作没有沟底有水的证据，不做水面
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("trench", (0.46, 0.46, 0.45, 1))     # 沟壁（背光、潮湿，偏深）
COL.setdefault("rubble", (0.62, 0.60, 0.56, 1))
COL.setdefault("tower06", (0.80, 0.82, 0.84, 1))    # 幕墙板楼
rr = random.Random(606)
L1z = Z["L1"]
HW, DEP = 14.0, 44.0                                  # 沟半宽、深
bt, bw_, bwin, brub, bglass, bst6 = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ 沟壁、沟底（全段）：竖向肋、横向排水槽、壁上小排水口
# 沟头不切进 05 排水池的西南角（否则沟和水池连着、水却不进沟），而是从第一段 S0 m 处开始，
#   砌一道端墙；沟头以北的楼板洞补上（“06 沟头填板”），和水池之间留出一段地面；水池的水由两根明管翻过池沿、
#   跨过这段地面送进沟头（管子在沟头折下去，管口开在端墙上）。沟里不做水。
#   spec 的 canyon_path 保持完整（它参与布局和 06b 的避让），只在几何上截掉沟头；第一段的随机数照常消耗。
#   06 遭遇的镜头只看得见沟北段 S0≈76 m 以南的部分，所以不影响 06 的画面。
S0 = 74.0
for i_, (a_, b_) in enumerate(zip(canyon_path, canyon_path[1:])):
    A, B = Vector(a_), Vector(b_); L = (B - A).length; d = (B - A).normalized(); n = Vector((-d.y, d.x))
    s0 = S0 if i_ == 0 else 0.0; Ag = A + d * s0                    # 几何从 Ag 开始
    for s in (-1, 1):
        o = n * (HW + 1) * s
        add_beam(bt, (Ag.x + o.x, Ag.y + o.y, L1z - DEP / 2), (B.x + o.x, B.y + o.y, L1z - DEP / 2), 2, DEP)
        for k in range(int(L // 6)):
            if k * 6 + 3 < s0 + 1:
                continue
            p = A + d * (k * 6 + 3) + n * (HW - 0.3) * s
            add_box(bt, (p.x, p.y, L1z - DEP / 2 - 1), (0.8, 0.8, DEP - 2), math.atan2(d.y, d.x))
        for zz in (L1z - 16, L1z - 30):
            add_beam(bt, (Ag.x + n.x * (HW - 0.6) * s, Ag.y + n.y * (HW - 0.6) * s, zz), (B.x + n.x * (HW - 0.6) * s, B.y + n.y * (HW - 0.6) * s, zz), 1.2, 0.8)
        for k in range(int(L // 40)):
            t_ = k * 40 + rr.uniform(5, 35); p = A + d * t_ + n * (HW - 0.2) * s; z_ = L1z - rr.uniform(8, 25)
            if t_ > s0 + 2:
                add_cyl(bwin, (p.x, p.y, z_), (p.x - n.x * s * 0.5, p.y - n.y * s * 0.5, L1z - 20), 0.9, seg=10)
        for k in range(int(L // 3)):                                                  # 沟沿矮护栏
            if k * 3 < s0:
                continue
            p = A + d * (k * 3) + n * (HW + 2.2) * s
            add_beam(brub, (p.x, p.y, L1z), (p.x, p.y, L1z + 1.0), 0.08)
        add_beam(brub, (Ag.x + n.x * (HW + 2.2) * s, Ag.y + n.y * (HW + 2.2) * s, L1z + 1.0), (B.x + n.x * (HW + 2.2) * s, B.y + n.y * (HW + 2.2) * s, L1z + 1.0), 0.1)
    add_beam(bt, (Ag.x, Ag.y, L1z - DEP), (B.x, B.y, L1z - DEP), 2 * HW + 2, 4)
# 沟头：端墙（带竖肋）+ 沟沿护栏
A1_, B1_ = Vector(canyon_path[0]), Vector(canyon_path[1]); d1 = (B1_ - A1_).normalized(); n1 = Vector((-d1.y, d1.x)); H6 = A1_ + d1 * S0
add_beam(bt, (H6.x - d1.x * 1.0 + n1.x * (HW + 2), H6.y - d1.y * 1.0 + n1.y * (HW + 2), L1z - DEP / 2),
         (H6.x - d1.x * 1.0 - n1.x * (HW + 2), H6.y - d1.y * 1.0 - n1.y * (HW + 2), L1z - DEP / 2), 2, DEP)
for w_ in (-9, -3, 3, 9):
    q = H6 + n1 * w_ + d1 * 0.3
    add_box(bt, (q.x, q.y, L1z - DEP / 2 - 1), (0.8, 0.8, DEP - 2), math.atan2(d1.y, d1.x))
for w_ in range(-int(HW + 2), int(HW + 3), 3):
    if min(abs(w_ + 3.2), abs(w_ - 1.6)) < 2.0:
        continue                                                     # 让开排水管
    q = H6 + n1 * w_ - d1 * 2.2
    add_beam(brub, (q.x, q.y, L1z), (q.x, q.y, L1z + 1.0), 0.08)
add_beam(brub, tuple(H6 + n1 * (HW + 2.2) - d1 * 2.2) + (L1z + 1.0,), tuple(H6 - n1 * (HW + 2.2) - d1 * 2.2) + (L1z + 1.0,), 0.1)
# 补回的楼板：沟第一段 0..S0 的那一截洞（只补水池以外的部分，水池西墙 x=-560 就是填板的侧面）
_TH1 = THICK["L1"][0]
bfill = bmesh.new()
_q = [A1_ + n1 * (HW + 0.2), A1_ - n1 * (HW + 0.2), H6 - n1 * (HW + 0.2) - d1 * 1.0, H6 + n1 * (HW + 0.2) - d1 * 1.0]
_vb = [bfill.verts.new((q.x, q.y, L1z - _TH1)) for q in _q]; _vt = [bfill.verts.new((q.x, q.y, L1z)) for q in _q]
bfill.faces.new(_vb[::-1]); bfill.faces.new(_vt)
for i_ in range(4):
    j_ = (i_ + 1) % 4; bfill.faces.new((_vb[i_], _vb[j_], _vt[j_], _vt[i_]))
bmesh.ops.recalc_face_normals(bfill, faces=bfill.faces[:])
_r = bmesh.ops.bisect_plane(bfill, geom=bfill.verts[:] + bfill.edges[:] + bfill.faces[:], plane_co=Vector((poly_bounds(basin)[0], 0, 0)), plane_no=Vector((1, 0, 0)), clear_outer=True)
bmesh.ops.holes_fill(bfill, edges=[e for e in _r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)], sides=8)
# 排水明管：水池里的进水口（喇叭口、拦污格栅）→ 翻过池沿 → 管座上跨过地面 → 沟头端墙上折下去，管口开在墙上（干的）
bpipe = bmesh.new()
_bx0, _bx1, _by0, _by1 = poly_bounds(basin)
for (dw, rp) in ((-3.2, 1.25), (1.6, 0.75)):                      # 一粗一细两根
    P0 = Vector((_bx0 + 6 + dw * 0.6, _by0 + 5 - dw * 0.3, L1z - 7.0))   # 水下的进水口
    P1 = Vector((P0.x, P0.y, L1z + 2.4 + rp)); P2 = Vector((_bx0 - 3 + dw, _by0 + 3, P1.z))
    P3 = H6 + n1 * dw - d1 * 3.5; P3 = Vector((P3.x, P3.y, L1z + 1.6 + rp)); P4 = H6 + n1 * dw + d1 * (0.8 + rp); P4 = Vector((P4.x, P4.y, P3.z))
    P5 = Vector((P4.x, P4.y, L1z - 16 + dw))
    pts_ = [P0, P1, P2, P3, P4, P5]
    for a2, b2 in zip(pts_, pts_[1:]):
        add_cyl(bpipe, a2, b2, rp, seg=16)
        dv = b2 - a2; nf = int(dv.length // 6)
        for k in range(1, nf + 1):                                   # 法兰
            q = a2 + dv * (k / (nf + 1)); u_ = dv.normalized()
            add_cyl(bpipe, q - u_ * 0.15, q + u_ * 0.15, rp + 0.22, seg=16)
    for q in pts_[1:-1]:
        add_sphere(bpipe, q, rp * 1.08, 1.0)                         # 弯头
    add_cyl(bpipe, P0 - Vector((0, 0, 0.6)), P0 + Vector((0, 0, 0.4)), rp * 1.7, seg=16, r2=rp)   # 喇叭口
    add_cyl(bpipe, P5 - Vector((0, 0, 0.3)), P5, rp + 0.3, seg=16)   # 出水口的管口（干的，沟里不做水）
    gv = (P2 + P3) / 2                                               # 闸阀 + 手轮
    add_box(bpipe, (gv.x, gv.y, gv.z), (rp * 2.6, rp * 2.6, rp * 2.6), math.atan2((P3 - P2).y, (P3 - P2).x))
    add_cyl(bpipe, Vector((gv.x, gv.y, gv.z + rp * 1.3)), Vector((gv.x, gv.y, gv.z + rp * 1.3 + 1.2)), 0.08, seg=6)
    add_cyl(bpipe, Vector((gv.x, gv.y, gv.z + rp * 1.3 + 1.2)), Vector((gv.x, gv.y, gv.z + rp * 1.3 + 1.3)), 0.7, seg=12)
    for (a2, b2) in ((P2, P3),):                                      # 管座（立在地面上）
        dv = b2 - a2; nf = max(1, int(dv.length // 7))
        for k in range(nf + 1):
            q = a2 + dv * ((k + 0.5) / (nf + 1))
            add_box(bpipe, (q.x, q.y, (L1z + q.z - rp) / 2), (1.2, rp * 2 + 0.6, q.z - rp - L1z + 0.05), math.atan2(dv.y, dv.x))
    q = H6 + n1 * dw + d1 * ((0.8 + rp) / 2)                          # 竖管贴在端墙上的管卡（从墙面伸到管子）
    for zz in (L1z - 4, L1z - 10):
        add_box(bpipe, (q.x, q.y, zz), (0.8 + rp + 0.3, rp * 2 + 0.4, 0.4), math.atan2(d1.y, d1.x))
add_box(bpipe, (_bx0 + 5, _by0 + 4, L1z - 7.4), (6, 5, 0.3))           # 进水口前的拦污格栅板（水下）
mk("06 沟头填板", bfill, lc("L1", "精修"), COL["plate"]); mk("06 水池→沟 排水管", bpipe, lc("L1", "精修"), COL.get("pipe", COL["steel"]))

# ------------------------------------------------------------------ 倒下的板楼（原立于沟东侧，向西倒下横跨沟壑）
A, B = Vector(canyon_path[1]), Vector(canyon_path[2])
d = (B - A).normalized(); n = Vector((-d.y, d.x))                 # n 指向沟东侧
C = A + d * 45                                                     # 倒楼中心线与沟的交点
ang = math.atan2(-n.y, -n.x)                                      # 楼的长向：东 → 西
LEN, WID, THK = 82.0, 30.0, 15.0                                   # 原楼高 82（24 层）、面宽 30、进深 15
base = C + n * 36                                                  # 楼根（东）
def LP(u, v, z):                                                   # u：沿楼长向（从楼根向西），v：面宽方向
    p = base - n * u + d * v
    return (p.x, p.y, z)
# 整栋楼作为一个整体倒下（原作/动画里楼体完整，只有爆破的楼根和落地的楼顶端破碎）；中段只有玻璃碎裂和局部墙皮脱落。
Z0, Z1 = L1z + 3.0, L1z + 0.6                                      # 楼根一端压在爆破残桩上、楼顶端落在西侧地面
PITCH = math.atan2(Z0 - Z1, LEN)
MB = Matrix.Translation((base.x, base.y, Z0)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(PITCH, 4, "Y")   # 局部 x=沿楼长向(西)，y=面宽，z=进深(朝上)
def obox(bm_, c, s_):
    hx, hy, hz = s_[0] / 2, s_[1] / 2, s_[2] / 2
    vs = [bm_.verts.new(MB @ Vector((c[0] + dx, c[1] + dy, c[2] + dz))) for dz in (-hz, hz) for dx, dy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
    for q in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm_.faces.new([vs[i_] for i_ in q])
U0, U1 = 7.0, LEN - 3.0                                            # 完整楼体的范围（两端是破碎区）
obox(bw_, ((U0 + U1) / 2, 0, THK / 2), (U1 - U0, WID, THK))
FH, NB = 3.4, 8
for f in range(int((U1 - U0) // FH)):                              # 朝上立面：每层一排窗，约一成玻璃碎了（暗、内凹）
    for j_ in range(NB):
        broken = rr.random() < 0.12
        obox(bwin if broken else bglass, (U0 + 1.7 + f * FH, -WID / 2 + 2 + j_ * 3.7, THK + (0.0 if broken else 0.06)), (1.8 if broken else 1.6, 2.4 if broken else 2.2, 0.25))
    for sgn in (-1, 1):                                            # 两侧山墙面：楼层线 + 小窗
        obox(bw_, (U0 + f * FH, sgn * (WID / 2 + 0.12), THK / 2), (0.35, 0.3, THK))
        for j_ in range(3):
            broken = rr.random() < 0.15
            obox(bwin if broken else bglass, (U0 + 1.7 + f * FH, sgn * (WID / 2 + 0.06), 2.5 + j_ * 4.5), (1.4, 0.25, 2.0))
for _ in range(5):                                                 # 中段局部墙皮脱落：露出暗洞 + 掉在立面上的碎块
    uu, vv = rr.uniform(U0 + 10, U1 - 10), rr.uniform(-WID / 2 + 4, WID / 2 - 4)
    obox(bwin, (uu, vv, THK + 0.02), (rr.uniform(4, 8), rr.uniform(3, 7), 0.3))
    for k in range(4):
        obox(brub, (uu + rr.uniform(-5, 5), vv + rr.uniform(-4, 4), THK + 0.5), (rr.uniform(0.6, 1.8), rr.uniform(0.6, 1.5), 0.6))
obox(bwin, (LEN * 0.47, 0, THK + 0.03), (0.35, WID * 0.8, 0.2))         # 跨沟处立面上一道裂缝
# 楼根（爆破区，u<7）：楼板断开、柱子外露、钢筋，压在残桩上
for k in range(5):
    uu = rr.uniform(0.5, U0)
    obox(bw_, (uu, rr.uniform(-WID / 2 + 3, WID / 2 - 3), rr.uniform(2, THK - 2)), (rr.uniform(2, 5), rr.uniform(4, 9), rr.uniform(2, 5)))
for vv in (-WID / 2 + 1, -WID / 6, WID / 6, WID / 2 - 1):          # 外露柱子（楼倒下后，竖向柱变成横着）
    for zz in (1.0, THK - 1.0):
        obox(bst6, (U0 / 2 - 1, vv, zz), (U0 + 2, 0.8, 0.8))
for _ in range(22):
    p0 = MB @ Vector((U0, rr.uniform(-WID / 2, WID / 2), rr.uniform(0.5, THK)))
    add_beam(bst6, p0, p0 + Vector((n.x * rr.uniform(1, 5), n.y * rr.uniform(1, 5), rr.uniform(-3, 2))), 0.1)
add_box(bw_, LP(-3, 0, L1z + 1.8), (8, WID + 2, 3.6), ang)                 # 楼根残留的底层（爆破后剩的残桩）
# 楼顶端（落地撞击）：屋顶机房断落在旁边，女儿墙碎块
for k in range(4):
    obox(bw_, (U1 + rr.uniform(0, 3), rr.uniform(-WID / 2 + 3, WID / 2 - 3), rr.uniform(1, THK - 2)), (rr.uniform(2, 4), rr.uniform(4, 10), rr.uniform(3, 6)))
mr = LP(LEN + 6, 4, L1z + 2.5)
add_box(bw_, mr, (6, 9, 5), ang + 0.4)                                      # 断落的屋顶机房
for (u_, spread, nn, zlo) in ((-6, 14, 50, L1z), (LEN + 2, 14, 45, L1z), (LEN * 0.47, 8, 14, None)):   # 瓦砾：楼根、楼顶端、沟里
    for _ in range(nn):
        p = LP(u_ + rr.uniform(-spread / 2, spread / 2), rr.uniform(-WID / 2 - 4, WID / 2 + 4), 0)
        s_ = rr.uniform(1.0, 4.0)
        zb = zlo if zlo is not None else L1z - rr.uniform(5, DEP - 4)
        add_box(brub, (p[0], p[1], zb + s_ * 0.3 + rr.uniform(0, 2)), (s_ * rr.uniform(1, 2), s_, s_ * 0.6), rr.uniform(0, 3))

# ------------------------------------------------------------------ 两侧幕墙板楼 + 筒仓（先清掉落在这些位置上的散布楼块）
TOW = [  # (沿沟距离, 离沟中线（+东/-西）, 面宽, 进深, 高)
    (-42, 38, 44, 16, 64), (95, 40, 40, 16, 52), (-40, -46, 50, 18, 70), (35, -48, 44, 16, 58), (110, -44, 40, 16, 46), (-95, -40, 38, 14, 40)]
btw, btww = bmesh.new(), bmesh.new()
for (s_, o_, w_, dd, h_) in TOW:
    p = A + d * (45 + s_) + n * o_
    rz = math.atan2(d.y, d.x)
    fp = [(p.x + dx * math.cos(rz) - dy * math.sin(rz), p.y + dx * math.sin(rz) + dy * math.cos(rz)) for dx, dy in ((-w_ / 2 - 4, -dd / 2 - 4), (w_ / 2 + 4, -dd / 2 - 4), (w_ / 2 + 4, dd / 2 + 4), (-w_ / 2 - 4, dd / 2 + 4))]
    clear_scatter("L1", fp)
    if (s_, o_) == (-95, -40):
        h_ = 14.0                                                        # 压成 4 层，免得 05 洗衣左侧太满；这栋在 06 遭遇截图里只露出底部 8 m
    if (s_, o_) != (-42, 38):
        slab_tower(btw, btww, (p.x, p.y, L1z), w_, dd, h_, rz)
        continue
    # 这栋楼的底角被炸开了一条通道——sZZ 的东坡（瓦砾坡，从地面爬上倒楼背）从这里穿过去（p116–118“为了好爬一点才炸成这个样的”）。
    #      上半截完整（从 L1+26 起），底下 26 m 只留离坡道 12 m 以外的部分；坡道和路线按 spec。
    BH6 = 26.0; R6a, R6b = Vector((-540, -940)), Vector((-578.5, -972.5))
    slab_tower(btw, btww, (p.x, p.y, L1z + BH6), w_, dd, h_ - BH6, rz)
    cs6, sn6 = math.cos(rz), math.sin(rz); keep6 = []
    for k in range(int(w_ // 2)):
        u = -w_ / 2 + k * 2 + 1
        if all(seg_dist(p.x + u * cs6 - v * sn6, p.y + u * sn6 + v * cs6, R6a, R6b) > 12 for v in (-dd / 2, 0, dd / 2)):
            keep6.append(k)
    runs6, cur6 = [], []
    for k in keep6:
        if cur6 and k != cur6[-1] + 1:
            runs6.append(cur6); cur6 = []
        cur6.append(k)
    if cur6:
        runs6.append(cur6)
    for r6 in runs6:
        u0, u1 = -w_ / 2 + r6[0] * 2, -w_ / 2 + r6[-1] * 2 + 2; um = (u0 + u1) / 2
        slab_tower(btw, btww, (p.x + um * cs6, p.y + um * sn6, L1z), u1 - u0, dd, BH6 + 0.3, rz)
        add_box(btw, (p.x + (u0 + 0.6 if um > 0 else u1 - 0.6) * cs6, p.y + (u0 + 0.6 if um > 0 else u1 - 0.6) * sn6, L1z + BH6 / 2), (1.2, dd + 0.4, BH6), rz)   # 炸开的断面（外露的楼板头）
    print("   06 breach: lower pieces", [(round(-w_ / 2 + r[0] * 2), round(-w_ / 2 + r[-1] * 2 + 2)) for r in runs6])
SIL = A + d * 45 + n * 30 - d * 100                                 # 筒仓组（p108/p110：倒楼旁边的一组细高储罐）
# 罐子不能压在沟上（沟壁内侧 15 m，罐半径 3.6）：4 列都放在沟东侧，
#   列距 9 m；罐顶连梁跟着这四列走。高度的随机数抽取顺序不要改，否则罐子高度会变。
SILX = (23, 32, 5, 14)                                              # 第 0–3 列的 x 偏移（相对 SIL.x）
clear_scatter("L1", [(SIL.x - 22, SIL.y - 22), (SIL.x + 40, SIL.y - 22), (SIL.x + 40, SIL.y + 22), (SIL.x - 22, SIL.y + 22)])
bsil = bmesh.new()
for k in range(8):
    x_, y_ = SIL.x + SILX[k % 4], SIL.y + (k // 4) * 10 - 5
    h_ = rr.uniform(24, 36)
    add_cyl(bsil, (x_, y_, L1z), (x_, y_, L1z + h_), 3.6, seg=18)
    add_cyl(bsil, (x_, y_, L1z + h_), (x_, y_, L1z + h_ + 2), 3.6, seg=18, r2=1.0)
lattice_girder(bsil, (SIL.x + 5, SIL.y - 5, L1z + 30), (SIL.x + 32, SIL.y - 5, L1z + 30), h=1.5, wd=1.2)
reserve("06沟壑倒楼", "L1", [LP(-20, -WID, 0)[:2], LP(LEN + 10, -WID, 0)[:2], LP(LEN + 10, WID, 0)[:2], LP(-20, WID, 0)[:2]], 30)
mk("06 沟壁沟底", bt, lc("L1", "精修"), COL["trench"]); mk("06 倒楼", bw_, lc("L1", "精修"), COL["concrete"])
mk("06 倒楼_破窗与排水口", bwin, lc("L1", "精修"), COL["black"]); mk("06 倒楼_玻璃", bglass, lc("L1", "精修"), COL["win"]); mk("06 倒楼_外露柱与钢筋", bst6, lc("L1", "精修"), COL["steel"]); mk("06 瓦砾与护栏", brub, lc("L1", "精修"), COL["rubble"])
mk("06 幕墙板楼", btw, lc("L1", "精修"), COL["tower06"]); mk("06 幕墙板楼_窗", btww, lc("L1", "精修"), COL["win"])
mk("06 筒仓", bsil, lc("L1", "精修"), COL["tank"])
