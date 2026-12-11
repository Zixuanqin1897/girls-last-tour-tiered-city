# -*- coding: utf-8 -*-
# 27 抓获：爆炸中心大坑（精度要求低；第4卷 p045–063）。没有截图。
#   p046–048：一个巨大的坑（“好大的洞穴”“这里到底发生过什么”“估计是在战争的时候形成的”），坑壁是一层层断裂下垂的楼板，
#   中心是黑洞；四周是废墟、吊车、积雪的瓦砾；p049–056：两人走下坑去，坑里有战车残骸、炮管、成捆的大管子堆在一起（Nuko 从管子里钻出来）。
# 中心洞口打穿 L3 楼板（只改几何）。替换占位“27 爆炸中心大坑”“27 坑底”。
# 做法：
#   先做一个“瓦砾坑底”——碎楼板和瓦砾堆成的漏斗面，从坑口（楼板断口）缓缓下到中心，中心留一个小黑洞；
#   然后所有散放的东西都向下打射线找落点（楼板、坑底、碎板、先放下的管子和战车），按接触面倾斜；找不到落点的不放。
#   分批放：碎板 → 管子 → 战车 → 瓦砾、断楼、吊车，后放的可以压在先放的上面（原作里战车和管子是堆在一起的）。
PLACEHOLDER_OFF.add("27 爆炸中心大坑"); PLACEHOLDER_OFF.add("27 坑底")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("rubble", (0.62, 0.60, 0.57, 1))
COL.setdefault("tank", (0.42, 0.43, 0.38, 1))
COL.setdefault("pipe", (0.64, 0.62, 0.58, 1))
r27 = random.Random(2701)
c27 = lc("L3", "精修")
x, y, z = P(27)
RH, RC = 42.0, 125.0                                              # （旧）中心洞口半径 / 坑的外缘
RB, RF, DEP = 98.0, 16.0, 34.0                                    # 楼板开口半径 / 坑底中心黑洞半径 / 坑深
circ = lambda r_, n=28: [(x + r_ * math.cos(a / n * 6.283), y + r_ * math.sin(a / n * 6.283)) for a in range(n)]
clear_scatter("L3", circ(RC + 15))
cut_plate("L3", circ(RB, 40))

def _zf(r_, a):
    """坑底漏斗面的标高：坑口 z-0.6 → 中心 z-DEP，外缓内陡，带一点起伏"""
    t = min(1.0, max(0.0, (RB - r_) / (RB - RF)))
    h = glt_detail.hrng(round(a * 40), round(r_), 2702).uniform(-1.2, 1.2) if 0.05 < t < 0.95 else 0.0
    return z - 0.1 - DEP * (t ** 1.4) + h

# ------------------------------------------------------------------ 1. 瓦砾坑底：漏斗壳（顶面 + 底面 + 内外圈封边），中心黑洞衬一圈暗色喉管
bF, bK = bmesh.new(), bmesh.new()
NA, NR = 56, 12
RS = [RB + 1.0] + [RB - (RB - RF) * (i / (NR - 1)) for i in range(NR)]
grid_t, grid_b = [], []
for i, r_ in enumerate(RS):
    rt, rb_ = [], []
    for j in range(NA):
        a = j / NA * 6.283
        zt = _zf(min(r_, RB), a) if i > 0 else z - 0.05                               # 坑口一圈和楼板面齐平（车能开到坑沿）
        rt.append(bF.verts.new((x + r_ * math.cos(a), y + r_ * math.sin(a), zt)))
        rb_.append(bF.verts.new((x + r_ * math.cos(a), y + r_ * math.sin(a), zt - 2.5)))
    grid_t.append(rt); grid_b.append(rb_)
for i in range(len(RS) - 1):
    for j in range(NA):
        j1 = (j + 1) % NA
        bF.faces.new((grid_t[i][j], grid_t[i][j1], grid_t[i + 1][j1], grid_t[i + 1][j]))
        bF.faces.new((grid_b[i][j], grid_b[i + 1][j], grid_b[i + 1][j1], grid_b[i][j1]))
for j in range(NA):
    j1 = (j + 1) % NA
    for i in (0, len(RS) - 1):
        bF.faces.new((grid_t[i][j], grid_b[i][j], grid_b[i][j1], grid_t[i][j1]) if i == 0 else (grid_t[i][j1], grid_b[i][j1], grid_b[i][j], grid_t[i][j]))
add_ring(bK, (x, y), RF - 0.4, RF + 0.2, _zf(RF, 0) - 10, _zf(RF, 0) - 1.5, seg=32)           # 黑洞喉管（暗）
oF = mk("27 坑底", bF, c27, COL["rubble"]); mk("27 黑洞", bK, c27, COL["black"])
_dg27 = bpy.context.evaluated_depsgraph_get(); _dg27.update()

_RT27 = [Vector((p[0], p[1])) for r_ in S["route"] if r_["layer"] == "L3" for p in r_["pts"] if math.hypot(p[0] - x, p[1] - y) < RC + 60]
def _on_route(px, py, m=12.0):
    """动线（26 → 27 坑沿 → 28）经过坑口东侧，路两边 12 m 内不放翘起的碎板、瓦砾、断楼"""
    return any((q - Vector((px, py))).length < m for q in _RT27)
def _hit(px, py, z0=None, zmin=None):
    """从 z0 向下打射线，返回 (落点, 法线, 物体名)；没打到或打到 zmin 以下返回 None"""
    o = Vector((px, py, (z + 60) if z0 is None else z0))
    hit, loc, n, i_, ob, mw = SCENE.ray_cast(_dg27, o, Vector((0, 0, -1)), distance=200)
    if not hit or (zmin is not None and loc.z < zmin) or ob.name.startswith(("标记", "路线")):
        return None
    if n.z < 0:
        n = -n
    return loc, n, ob.name

def _frame(n, yaw):
    """以法线 n 为 z 轴、yaw 为朝向的旋转矩阵"""
    n = n.normalized(); f = Vector((math.cos(yaw), math.sin(yaw), 0)); f = (f - n * f.dot(n))
    if f.length < 1e-4:
        f = Vector((1, 0, 0))
    f.normalize(); s_ = n.cross(f)
    return Matrix((f, s_, n)).transposed()

def _place(target, build, loc, n, yaw, sink=0.3, max_tilt=40):
    """build(bm) 在原点、底面 z=0 建好，按 (落点, 法线, 朝向) 摆到 target 里；太陡的面不放"""
    if math.degrees(math.acos(max(-1, min(1, n.normalized().z)))) > max_tilt:
        return False
    tb = bmesh.new(); build(tb)
    M = Matrix.Translation(loc - n.normalized() * sink) @ _frame(n, yaw).to_4x4()
    bmesh.ops.transform(tb, matrix=M, verts=tb.verts)
    me = bpy.data.meshes.new("_tmp27"); tb.to_mesh(me); tb.free(); target.from_mesh(me); bpy.data.meshes.remove(me)
    return True

# ------------------------------------------------------------------ 2. 坑壁：一圈圈断裂、顺着坑底下垂的楼板碎块（内圈的伸出黑洞口），外缘一圈翘起的碎板；断口挑出钢筋
bSl, bS = bmesh.new(), bmesh.new()
n_sl = 0
for ring_, (r0, r1, n_) in enumerate(((RF + 4, RF + 26, 22), (RF + 24, RB - 12, 30), (RB - 8, RB + 6, 36))):
    for k in range(n_):
        a = k / n_ * 6.283 + r27.uniform(-0.08, 0.08); rm = r27.uniform(r0, r1)
        L_ = r27.uniform(16, 30); W_ = 6.283 * rm / n_ * r27.uniform(0.9, 1.25)
        rd = Vector((math.cos(a), math.sin(a), 0))
        ro, ri = rm + L_ / 2, max(RF - 6, rm - L_ / 2)
        po = Vector((x, y, 0)) + rd * ro; pi_ = Vector((x, y, 0)) + rd * ri
        ho = _hit(po.x, po.y)
        if ho is None or (ring_ == 2 and (_on_route(po.x, po.y) or _on_route(pi_.x, pi_.y))):
            continue
        if ring_ == 2:                                                             # 外缘：内端搭在坑口里，外端翘起
            hi = _hit(pi_.x, pi_.y)
            if hi is None:
                continue
            zi = hi[0].z + 0.8; zo = ho[0].z + 0.8 + L_ * math.sin(math.radians(r27.uniform(4, 14)))
        else:
            zo = ho[0].z + 0.8
            hi = _hit(pi_.x, pi_.y) if ri > RF + 0.5 else None
            zi = (hi[0].z + 0.8) if hi is not None else zo - (ro - ri) * 0.55       # 伸出黑洞口的那段：顺着坡继续往下，悬挑
            if hi is None and ri < RF - 2:
                pi_ = Vector((x, y, 0)) + rd * (RF - 2)
        add_beam(bSl, (po.x, po.y, zo), (pi_.x, pi_.y, zi), W_, 1.6); n_sl += 1
        for j in range(3):
            q = Vector((pi_.x, pi_.y, zi)) + Vector((-rd.y, rd.x, 0)) * r27.uniform(-W_ / 2, W_ / 2)
            add_beam(bS, q, q - rd * r27.uniform(2, 6) - Vector((0, 0, r27.uniform(1, 3))), 0.15)
mk("27 下垂楼板", bSl, c27, COL["concrete"]); _dg27.update()

# ------------------------------------------------------------------ 3. 坑底的东西：成捆的大管子（p055–056）和战车（p049–054）堆在一起
bP, bT = bmesh.new(), bmesh.new()
def pipe_bundle(bm_):
    for i in range(3):
        for j in range(2 if i < 2 else 1):
            add_cyl(bm_, (-11, (i - 1) * 2.4 + j * 1.2, 1.1 + j * 2.0), (11, (i - 1) * 2.4 + j * 1.2, 1.1 + j * 2.0), 1.1, seg=12)
    for s_ in (-8, 8):                                                             # 捆扎的钢带
        add_beam(bm_, (s_, -4, 0.2), (s_, 4, 0.2), 0.3, 0.3)
def tank(bm_):
    add_box(bm_, (0, 0, 1.7), (9.5, 4.2, 2.2))
    for s_ in (-1, 1):
        add_box(bm_, (0, s_ * 2.0, 0.9), (10, 1.0, 1.8))
    add_cyl(bm_, (-0.5, 0, 2.8), (-0.5, 0, 4.2), 1.9, seg=12)
    add_cyl(bm_, (1.2, 0, 3.5), (8.5, 0, 3.7), 0.25, seg=8)
n_p = n_t = 0
PILE = (x + 30 * math.cos(2.2), y + 30 * math.sin(2.2))                            # 坑底一侧的堆
for k in range(5):
    for _try in range(6):
        a = r27.uniform(0, 6.283); rr_ = r27.uniform(0, 22) if k < 3 else r27.uniform(RF + 8, 60)
        px, py = (PILE[0] + rr_ * math.cos(a), PILE[1] + rr_ * math.sin(a)) if k < 3 else (x + rr_ * math.cos(a), y + rr_ * math.sin(a))
        h = _hit(px, py)
        if h and math.hypot(px - x, py - y) > RF + 9 and _place(bP, pipe_bundle, h[0], h[1], r27.uniform(0, 6.283), 0.4, 32):
            n_p += 1; break
mk("27 大管子", bP, c27, COL["pipe"]); _dg27.update()
for k in range(6):
    for _try in range(6):
        a = r27.uniform(0, 6.283)
        if k < 3:
            rr_ = r27.uniform(0, 24); px, py = PILE[0] + rr_ * math.cos(a), PILE[1] + rr_ * math.sin(a)
        else:
            rr_ = r27.uniform(RF + 12, RB + 20); px, py = x + rr_ * math.cos(a), y + rr_ * math.sin(a)
        h = _hit(px, py)
        if h and math.hypot(px - x, py - y) > RF + 8 and not _on_route(px, py, 15.0) and _place(bT, tank, h[0], h[1], r27.uniform(0, 6.283), 0.35, 35):
            n_t += 1; break
mk("27 战车残骸", bT, c27, COL["tank"]); _dg27.update()

# ------------------------------------------------------------------ 4. 瓦砾（坑口内外一圈、坑底零星）、断楼桩、吊车
bR = bmesh.new()
n_r = 0
for k in range(150):
    a = r27.uniform(0, 6.283); rm = r27.uniform(RC - 25, RC + 20) if k < 110 else r27.uniform(RF + 6, RB)
    w_, d_, h_ = r27.uniform(3, 12) if k < 110 else r27.uniform(2, 6), r27.uniform(3, 8) if k < 110 else r27.uniform(2, 5), r27.uniform(1, 6) if k < 110 else r27.uniform(1, 3)
    px, py = x + rm * math.cos(a), y + rm * math.sin(a); yaw = r27.uniform(0, 3)
    h = _hit(px, py)
    if _on_route(px, py, 12.0 + max(w_, d_) / 2):
        continue
    if h and not h[2].startswith(("L3_楼板", "27 ")):                                 # 只落在楼板、坑底和碎板上（不落到楼顶）
        continue
    if h and _place(bR, lambda bm_, w_=w_, d_=d_, h_=h_: add_box(bm_, (0, 0, h_ / 2), (w_, d_, h_)), h[0], h[1], yaw, min(0.6, h_ * 0.25), 38):
        n_r += 1
for k in range(9):                                                                 # 断楼桩（立在坑外的楼板上）
    a = r27.uniform(0, 6.283); rm = r27.uniform(RC + 5, RC + 30)
    h_ = r27.uniform(8, 26); bx, by = x + rm * math.cos(a), y + rm * math.sin(a); w_, d_ = r27.uniform(10, 18), r27.uniform(8, 14)
    if _on_route(bx, by, 14.0 + max(w_, d_) / 2):
        continue
    hs = [_hit(bx + sx * w_ / 2, by + sy * d_ / 2) for sx in (-1, 1) for sy in (-1, 1)]
    if None in hs or max(q[0].z for q in hs) - min(q[0].z for q in hs) > 1.0:
        continue
    zb = min(q[0].z for q in hs)
    add_box(bR, (bx, by, zb + h_ / 2 - 0.3), (w_, d_, h_), a)
    for j in range(4):
        add_beam(bS, (bx + r27.uniform(-4, 4), by + r27.uniform(-3, 3), zb + h_ - 0.3), (bx + r27.uniform(-7, 7), by + r27.uniform(-6, 6), zb + h_ + r27.uniform(3, 8)), 0.4)
for (a, h_) in ((0.6, 52), (3.9, 40)):                                             # 吊车（p047）：立在坑外，吊臂伸向坑心，吊钩垂进坑里
    bx, by = x + (RC + 12) * math.cos(a), y + (RC + 12) * math.sin(a)
    hb = _hit(bx, by)
    if hb is None:
        continue
    zb = hb[0].z
    add_box(bS, (bx, by, zb + 0.4), (5, 5, 0.8))
    lattice_col(bS, (bx, by, zb + 0.8), h_, a=3.0, step=3.0, w=0.35, wd=0.15)
    tip = Vector((x + (RH + 10) * math.cos(a), y + (RH + 10) * math.sin(a), zb + h_ + 6))
    lattice_girder(bS, (bx, by, zb + 0.8 + h_), tip, h=2.4, wd=1.6, w=0.25, wb=0.12)
    add_beam(bS, (bx, by, zb + 0.8 + h_), (bx, by, zb + h_ + 9), 0.4)                   # 塔顶小桅杆 + 拉索
    add_beam(bS, (bx, by, zb + h_ + 9), tip, 0.06)
    hh = _hit(tip.x, tip.y)
    hook_z = (hh[0].z + 6) if hh else tip.z - 40
    add_beam(bS, tip, (tip.x, tip.y, hook_z + 0.5), 0.08); add_box(bS, (tip.x, tip.y, hook_z), (1.6, 0.8, 1.8))   # 吊钩（离坑底几米，挂在绳上）
mk("27 瓦砾与断楼", bR, c27, COL["rubble"]); mk("27 钢筋与吊车", bS, c27, COL["steel"])
print("   27 crater: slabs %d, pipe bundles %d, tanks %d, rubble %d" % (n_sl, n_p, n_t, n_r))
