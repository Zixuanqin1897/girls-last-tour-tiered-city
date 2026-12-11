# -*- coding: utf-8 -*-
# 20 月光·新构图（截图“20 月光 新”）：巨大的满月旁边，一整片黑色剪影——加建的楼、脚手架、外挂楼梯、管线
# 沿对角线层层堆上去。做在 L3 采光井（天井，x -300..350、y 500..880）的西墙南段：楼群从南端（贴着 L2 地面）沿墙往北一路堆高，
# 越过 L3 楼面再高出约 150 m。从天井里往西仰看：左低右高，月亮在西南的天上（月亮只在渲染时加，不建模）。
# 位置的考虑：北墙上方 z≈671 压着 L4 楼板的边缘（剪影衬不出天空）；东墙在“20 月光2”的视线里；西墙南段背后是 L3 上方的开阔夜空。
# 要避开：采光井上空的列车桥和西端的隧道口（y≈527–552、z≈465–480）、联络塔08（x≥-236）和它的塔顶廊桥（y 770–800）、
#   20 斜塔、L3 楼板边缘和桁架。做法：一栋一栋从 L2 地面往上叠（每块都压在下面那块上，不悬空），每放一块先和周围已有的物体做
#   BVH 相交检查，碰到就这一栋停止往上长——不侵入已有建筑，也不会有悬空的块。附属件（阳台、脚手架、管子、楼梯、屋顶水箱和天线、
#   栋与栋之间的小天桥）都贴着楼身或搭在两栋上。边缘向天井地面渐变：越往东越矮越稀，散一些棚屋和杂物。独立随机数，不碰 R。
from mathutils.bvhtree import BVHTree
q21b = random.Random(2108)
c21b = lc("L2", "精修")
L2z = Z["L2"]
X0W, X1E, Y0S, Y1N = -297.0, -205.0, 505.0, 765.0                    # 楼群范围（西墙内侧 → 天井里；南 → 北）
REG = (-330, -140, 480, 800, L2z - 2, 780)
_hide = []
for c_ in bpy.data.collections:
    if c_.name.startswith(("85", "90", "95", "96", "98", "99")) and not c_.hide_viewport:
        c_.hide_viewport = True; _hide.append(c_)
_dg = ray_dg()
_bv, _bvs = [], []                                                    # 楼板/桁架/柱（可以贴着）、其他已有的楼塔桥（至少留 7 m）
for o in bpy.data.objects:
    if o.type != "MESH" or not o.visible_get():
        continue
    bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    if max(v.x for v in bb) < REG[0] or min(v.x for v in bb) > REG[1] or max(v.y for v in bb) < REG[2] or min(v.y for v in bb) > REG[3] \
            or max(v.z for v in bb) < REG[4] or min(v.z for v in bb) > REG[5]:
        continue
    if o.name.endswith("Plate") and o.name.startswith("L2"):
        continue                                                       # L2 楼面就是地面（楼压在上面，不算碰撞）
    oe = o.evaluated_get(_dg); me_ = oe.to_mesh(); mw_ = o.matrix_world
    if len(me_.polygons):
        t_ = BVHTree.FromPolygons([mw_ @ v.co for v in me_.vertices], [tuple(p_.vertices) for p_ in me_.polygons])   # 世界坐标
        (_bv if any(k in o.name for k in ("Plate", "Truss", "Pillars", "楼板", "桁架", "支柱")) else _bvs).append(t_)
    oe.to_mesh_clear()
for c_ in _hide:
    c_.hide_viewport = False
print("   21b moon massif: obstacles", len(_bv), "+", len(_bvs))


def _box(c, s, rz, hx, hy, hz):
    cs, sn = math.cos(rz), math.sin(rz)
    vs = [Vector((c[0] + dx * cs - dy * sn, c[1] + dx * sn + dy * cs, c[2] + dz)) for dz in (-hz, hz) for (dx, dy) in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
    return BVHTree.FromPolygons(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])


def _hits(c, s, rz=0.0, pad=0.25, clear=7.0):
    """中心 c、尺寸 s 的盒子和周围已有物体相交吗：楼板、桁架、柱子允许贴着（略缩小 pad），别的楼、塔、桥要留 clear 的空隙（水平方向放大）"""
    if any(_box(c, s, rz, s[0] / 2 + clear, s[1] / 2 + clear, s[2] / 2 - pad).overlap(b) for b in _bvs):
        return True
    hx, hy, hz = s[0] / 2 - pad, s[1] / 2 - pad, s[2] / 2 - pad
    cs, sn = math.cos(rz), math.sin(rz)
    vs = [Vector((c[0] + dx * cs - dy * sn, c[1] + dx * sn + dy * cs, c[2] + dz)) for dz in (-hz, hz) for (dx, dy) in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
    t = BVHTree.FromPolygons(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    return any(t.overlap(b) for b in _bv)


def ridge(x, y):
    """目标高度：沿 y 从南往北升（南端贴地，北端高出 L3 约 150 m），离西墙越远越矮（朝天井那面是台阶状）"""
    t = max(0.0, min(1.0, (y - Y0S) / (Y1N - Y0S)))
    top = L2z + 12 + (Z["L3"] + 150 - L2z - 12) * (t ** 1.15)
    d = (x - X0W) / (X1E - X0W)                                        # 0 = 贴墙，1 = 朝天井的前沿
    return top - d * (55 + 110 * t) + (glt_detail.hrng(x, y, 2108).random() - 0.5) * 10


bU, bW, bA, bS, bK = (bmesh.new() for _ in range(5))                  # 楼块 / 窗 / 阳台与杂物 / 钢构（脚手架、楼梯、管、天线、天桥）/ 暗部
TOPS = {}                                                              # (i,j) -> [(z0, z1, cx, cy, w, d)]  每栋的楼块（天桥用）
n_unit = n_stop = 0
xs, x_ = [], X0W
while x_ < X1E:
    w_ = q21b.uniform(10, 16); xs.append((x_ + w_ / 2, w_)); x_ += w_ + q21b.uniform(0.0, 0.8)
ys, y_ = [], Y0S
while y_ < Y1N:
    d_ = q21b.uniform(10, 16); ys.append((y_ + d_ / 2, d_)); y_ += d_ + q21b.uniform(0.0, 0.8)
# 北段最前两排（FIX 区）的楼块朝天井那面几乎对齐，会连成一整面 100–160 m 的平墙，加上脚手架横杆，逆光下读成一栋突兀的黑色网格楼。
# 所以这两排照常消耗随机数（其余楼群一块不变），几何扔进 _DUMP，后面另起一遍细碎的填充。
FIX = (-233.0, -195.0, 676.0, 768.0)
def _fix(x, y):
    return FIX[0] < x < FIX[1] and FIX[2] < y < FIX[3]
_KEEP = (bU, bW, bA, bS); _DUMP = tuple(bmesh.new() for _ in range(4)); FIXC = set(); KEPT = []
for i, (cx0, w0) in enumerate(xs):
    for j, (cy0, d0) in enumerate(ys):
        bU, bW, bA, bS = _DUMP if _fix(cx0, cy0) else _KEEP
        if _fix(cx0, cy0):
            FIXC.add((i, j))
        H = ridge(cx0, cy0)
        if (cx0 - X0W) / (X1E - X0W) > 0.6 and q21b.random() < 0.25:
            continue                                                   # 前沿稀一些（空地、小院）
        z, cx, cy, w, d = L2z, cx0, cy0, w0 * q21b.uniform(0.85, 1.0), d0 * q21b.uniform(0.85, 1.0)
        col = []
        while z < H:
            h = q21b.uniform(3.6, 8.0)
            nx, ny = cx + q21b.uniform(-1.2, 1.2), cy + q21b.uniform(-1.2, 1.2)
            nw, nd = max(4.0, min(w0 * 1.15, w + q21b.uniform(-2.0, 1.6))), max(4.0, min(d0 * 1.15, d + q21b.uniform(-2.0, 1.6)))
            nx = max(cx - (w - nw) / 2 - 1.5, min(cx + (w - nw) / 2 + 1.5, nx)); ny = max(cy - (d - nd) / 2 - 1.5, min(cy + (d - nd) / 2 + 1.5, ny))   # 压在下面那块上（错开不超过 1.5 m）
            if _hits((nx, ny, z + h / 2), (nw, nd, h)):
                n_stop += 1; break
            add_box(bU, (nx, ny, z + h / 2), (nw, nd, h)); n_unit += 1
            if bU is _KEEP[0]:
                KEPT.append(((nx, ny, z + h / 2), (nw, nd, h)))
            col.append((z, z + h, nx, ny, nw, nd))
            # 朝东（天井）、朝南两面的窗：每层 1–3 个小窗（暗），偶尔一道横向长窗
            for (fx, fy, along) in ((nx + nw / 2 + 0.05, ny, "y"), (nx, ny - nd / 2 - 0.05, "x")):
                for k in range(q21b.randint(1, 3)):
                    u = q21b.uniform(-0.35, 0.35) * (nd if along == "y" else nw); zz = z + h * q21b.uniform(0.35, 0.65)
                    sz = (0.12, q21b.uniform(1.0, 2.4), q21b.uniform(1.0, 1.8)) if along == "y" else (q21b.uniform(1.0, 2.4), 0.12, q21b.uniform(1.0, 1.8))
                    add_box(bW, (fx, fy + u, zz) if along == "y" else (fx + u, fy, zz), sz)
            if q21b.random() < 0.3:                                    # 阳台（挑板 + 栏杆），贴在东面
                bz = z + 0.2; add_box(bA, (nx + nw / 2 + 0.9, ny, bz), (1.8, nd * 0.6, 0.25))
                add_box(bA, (nx + nw / 2 + 1.75, ny, bz + 0.55), (0.08, nd * 0.6, 0.9))
            if q21b.random() < 0.12 and h > 4:                         # 外挂的小房间（挑出去的加建），压在阳台板上
                add_box(bA, (nx + nw / 2 + 1.4, ny + q21b.uniform(-1, 1), z + 0.25 + 1.4), (2.6, min(nd * 0.5, 3.5), 2.6))
                add_box(bA, (nx + nw / 2 + 1.4, ny, z + 0.12), (2.8, min(nd * 0.55, 3.8), 0.25))
            z += h; cx, cy, w, d = nx, ny, nw, nd
        if not col:
            continue
        TOPS[(i, j)] = col
        z0t, z1t, tx, ty, tw, td = col[-1]
        r_ = q21b.random()                                             # 屋顶：水箱 / 天线 / 小棚（剪影上的细线要多，天线比例偏高）
        if r_ < 0.2:
            add_cyl(bA, (tx, ty, z1t), (tx, ty, z1t + 2.2), min(tw, td) * 0.22, seg=10)
        elif r_ < 0.75:
            for k in range(q21b.randint(2, 5)):
                ax, ay = tx + q21b.uniform(-tw / 3, tw / 3), ty + q21b.uniform(-td / 3, td / 3)
                add_beam(bS, (ax, ay, z1t), (ax + q21b.uniform(-0.4, 0.4), ay + q21b.uniform(-0.4, 0.4), z1t + q21b.uniform(4, 11)), 0.12)
        else:
            add_box(bA, (tx + q21b.uniform(-1, 1), ty, z1t + 1.3), (tw * 0.5, td * 0.5, 2.6))
        if q21b.random() < 0.35:                                       # 屋顶栏杆（剪影上的细线）
            for (dx_, dy_, lx_, ly_) in ((0, -td / 2 + 0.2, tw - 0.4, 0.08), (0, td / 2 - 0.2, tw - 0.4, 0.08), (-tw / 2 + 0.2, 0, 0.08, td - 0.4), (tw / 2 - 0.2, 0, 0.08, td - 0.4)):
                add_box(bS, (tx + dx_, ty + dy_, z1t + 1.0), (lx_, ly_, 0.08))          # 横杆
            for sx_ in (-1, 1):
                for sy_ in (-1, 1):
                    add_box(bS, (tx + sx_ * (tw / 2 - 0.2), ty + sy_ * (td / 2 - 0.2), z1t + 0.5), (0.08, 0.08, 1.04))   # 角柱（立在屋顶上）
        if z1t > Z["L3"] + 40 and q21b.random() < 0.25:                 # 最高处的格构桅杆（细高的骨架，像截图里伸出来的塔架）
            hm = q21b.uniform(12, 30); lattice_col(bS, (tx, ty, z1t), hm, a=1.6, step=2.0)
        if len(col) > 3 and q21b.random() < 0.45:                      # 脚手架：贴在东面，从某一层搭到某一层
            a_, b_ = sorted(q21b.sample(range(len(col)), 2))
            za, zb_ = col[a_][0], col[b_][1]
            mu = max(col[a_:b_ + 1], key=lambda c_: c_[2] + c_[4] / 2)    # 贴在最凸出的那块上：南北位置按它定（各层楼块南北有错位）
            fx = mu[2] + mu[4] / 2 + 0.2; sy_, sd_ = mu[3], mu[5]
            for dy in (-sd_ / 2 + 0.6, 0.0, sd_ / 2 - 0.6):
                add_beam(bS, (fx, sy_ + dy, za), (fx, sy_ + dy, zb_), 0.16)
            zz = za + 2.0
            while zz < zb_:
                add_beam(bS, (fx, sy_ - sd_ / 2 + 0.6, zz), (fx, sy_ + sd_ / 2 - 0.6, zz), 0.1); zz += 2.0
        if len(col) > 3 and q21b.random() < 0.35:                      # 竖向管子（贴南面）
            px_ = tx + q21b.uniform(-tw / 3, tw / 3); py_ = min(c_[3] - c_[5] / 2 for c_ in col) - 0.3
            add_cyl(bS, (px_, py_, L2z), (px_, py_, z1t - 0.5), 0.28, seg=8)
        if len(col) > 3 and q21b.random() < 0.2:                       # 外挂之字楼梯（东面）
            fx = max(c_[2] + c_[4] / 2 for c_ in col) + 0.5
            for k, c_ in enumerate(col[:-1]):
                s_ = 1 if k % 2 else -1
                add_beam(bS, (fx, ty - s_ * td * 0.35, c_[0]), (fx, ty + s_ * td * 0.35, c_[1]), 1.0, 0.15)
bU, bW, bA, bS = _KEEP
n_bridge = 0
for (i, j), col in TOPS.items():                                       # 栋与栋之间的小天桥（两端都搭在楼块上）
    for (di, dj) in ((1, 0), (0, 1)):
        o_ = TOPS.get((i + di, j + dj))
        bS = _DUMP[3] if ((i, j) in FIXC or (i + di, j + dj) in FIXC) else _KEEP[3]
        if not o_ or q21b.random() > 0.12:
            continue
        zz = q21b.uniform(L2z + 15, min(col[-1][1], o_[-1][1]) - 3)
        a_ = [c_ for c_ in col if c_[0] < zz < c_[1]]; b_ = [c_ for c_ in o_ if c_[0] < zz < c_[1]]
        if not a_ or not b_:
            continue
        a_, b_ = a_[0], b_[0]
        p0 = Vector((a_[2], a_[3], zz)); p1 = Vector((b_[2], b_[3], zz))
        add_beam(bS, p0, p1, 1.6, 0.3); n_bridge += 1
        nn_ = (p1 - p0).cross(Vector((0, 0, 1))).normalized()
        for s_ in (-0.7, 0.7):                                          # 扶手 + 立柱（立在桥面上，扶手不靠两端插进楼里也有支撑）
            add_beam(bS, p0 + Vector((0, 0, 1.0)) + nn_ * s_, p1 + Vector((0, 0, 1.0)) + nn_ * s_, 0.06)
            for k in range(int((p1 - p0).length // 2) + 1):
                q_ = p0 + (p1 - p0) * (k / max(1, int((p1 - p0).length // 2))) + nn_ * s_
                add_beam(bS, q_ + Vector((0, 0, 0.1)), q_ + Vector((0, 0, 1.0)), 0.05)
bU, bW, bA, bS = _KEEP
for b_ in _DUMP:
    b_.free()
# ---- FIX 区的填充：换成层层退台的细碎楼栋（截图“20 月光 新”的剪影边缘是脚手架、外挂楼梯、栏杆、管子、天线，不是大方块）
#   规则同上：一栋一栋从 L2 地面往上叠、每块先做碰撞检查（已有物体同上；保留下来的楼群楼块可以贴着），不悬空。
#   和上面的楼群相比：格子更窄（5–9 m）；每往上一块，东沿往墙那边退、整体收窄（朝天井那面是台阶，不是平墙）；
#   目标高度在同一个山脊上再随机压低（前排压得多）；楼顶多是空的钢框架层、格构桅杆、天线、栏杆；东面多挂脚手架、之字楼梯，南面竖管。
q21c = random.Random(2109)
_kb = None
if KEPT:
    _kv, _kf = [], []
    for (c_, s_) in KEPT:
        n0 = len(_kv); hx, hy, hz = s_[0] / 2 - 0.25, s_[1] / 2 - 0.25, s_[2] / 2 - 0.25
        _kv += [Vector((c_[0] + dx, c_[1] + dy, c_[2] + dz)) for dz in (-hz, hz) for (dx, dy) in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
        _kf += [tuple(n0 + k for k in f_) for f_ in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    _kb = BVHTree.FromPolygons(_kv, _kf)


def _hitf(c, s):
    return _hits(c, s) or (_kb is not None and _box(c, s, 0.0, s[0] / 2 - 0.25, s[1] / 2 - 0.25, s[2] / 2 - 0.25).overlap(_kb))


def _frame_lv(x0, x1, y0, y1, z, h, slab):
    """空的钢框架一层：四角柱 + 顶部一圈梁（+ 半截楼板 / 栏杆），立在下面的楼顶或框架上"""
    for (px, py) in ((x0 + 0.2, y0 + 0.2), (x1 - 0.2, y0 + 0.2), (x1 - 0.2, y1 - 0.2), (x0 + 0.2, y1 - 0.2)):
        add_beam(bS, (px, py, z), (px, py, z + h), 0.26)
    for (a_, b_) in (((x0, y0 + 0.2), (x1, y0 + 0.2)), ((x0, y1 - 0.2), (x1, y1 - 0.2)), ((x0 + 0.2, y0), (x0 + 0.2, y1)), ((x1 - 0.2, y0), (x1 - 0.2, y1))):
        add_beam(bS, (a_[0], a_[1], z + h - 0.15), (b_[0], b_[1], z + h - 0.15), 0.22)
    if slab > 0:
        add_box(bA, (x0 + (x1 - x0) * slab / 2, (y0 + y1) / 2, z + h - 0.15), ((x1 - x0) * slab, y1 - y0 - 0.4, 0.22))
    if q21c.random() < 0.4:                                            # 中间一道斜撑
        add_beam(bS, (x0 + 0.2, y0 + 0.2, z), (x1 - 0.2, y0 + 0.2, z + h - 0.15), 0.1)


fx_, x_ = [], FIX[0]
while x_ < FIX[1] - 3:
    w_ = q21c.uniform(5.0, 9.0); fx_.append((x_, min(FIX[1], x_ + w_))); x_ += w_ + q21c.uniform(0.3, 1.2)
fy_, y_ = [], FIX[2]
while y_ < FIX[3] - 3:
    d_ = q21c.uniform(5.0, 9.0); fy_.append((y_, min(FIX[3], y_ + d_))); y_ += d_ + q21c.uniform(0.3, 1.2)
n_fill = n_frame = n_mast = 0
FTOP = {}
for ii, (cx0_, cx1_) in enumerate(fx_):
    for jj, (cy0_, cy1_) in enumerate(fy_):
        dl = (cx0_ - FIX[0]) / (FIX[1] - FIX[0])                        # 0 = 后排，1 = 最前沿
        if dl > 0.55 and q21c.random() < 0.22:
            continue                                                   # 小院、空地
        H = ridge((cx0_ + cx1_) / 2, (cy0_ + cy1_) / 2) - q21c.uniform(0, 70) * (0.3 + dl) - q21c.uniform(0, 12)
        x0, x1, y0, y1, z = cx0_ + 0.3, cx1_ - 0.3, cy0_ + 0.3, cy1_ - 0.3, L2z
        col = []
        while z < H:
            h = q21c.uniform(3.4, 7.0)
            if col:                                                    # 往上收：东沿往墙退，南北随机收一点（台阶）
                x1 -= q21c.uniform(0.3, 1.6) if q21c.random() < 0.6 else 0.0
                y0 += q21c.uniform(0.0, 0.5) if q21c.random() < 0.3 else 0.0
                y1 -= q21c.uniform(0.0, 0.5) if q21c.random() < 0.3 else 0.0
            if x1 - x0 < 3.2 or y1 - y0 < 3.2:
                break
            c_ = ((x0 + x1) / 2, (y0 + y1) / 2, z + h / 2); s_ = (x1 - x0, y1 - y0, h)
            if _hitf(c_, s_):
                n_stop += 1; break
            add_box(bU, c_, s_); n_fill += 1; col.append((z, z + h, x0, x1, y0, y1))
            for k in range(q21c.randint(0, 2)):                        # 东面小窗
                add_box(bW, (x1 + 0.05, q21c.uniform(y0 + 1, y1 - 1), z + h * q21c.uniform(0.35, 0.65)), (0.12, q21c.uniform(0.8, 2.0), q21c.uniform(0.9, 1.6)))
            if q21c.random() < 0.35:                                   # 阳台：挑板 + 栏杆（立杆 + 扶手）
                add_box(bA, (x1 + 0.8, (y0 + y1) / 2, z + 0.15), (1.6, (y1 - y0) * 0.7, 0.22))
                for t_ in (-0.33, 0.0, 0.33):
                    add_beam(bS, (x1 + 1.5, (y0 + y1) / 2 + t_ * (y1 - y0), z + 0.26), (x1 + 1.5, (y0 + y1) / 2 + t_ * (y1 - y0), z + 1.2), 0.06)
                add_beam(bS, (x1 + 1.5, (y0 + y1) / 2 - 0.35 * (y1 - y0), z + 1.2), (x1 + 1.5, (y0 + y1) / 2 + 0.35 * (y1 - y0), z + 1.2), 0.07)
            z += h
        if not col:
            continue
        FTOP[(ii, jj)] = col
        zt, (z0t, z1t, tx0, tx1, ty0, ty1) = col[-1][1], col[-1]
        # 楼顶：空钢框架 1–3 层（未完工的加建）
        if q21c.random() < 0.7:
            nl = q21c.randint(1, 4); fx0, fx1 = tx0 + q21c.uniform(0, 0.6), tx1 - q21c.uniform(0, 0.8); fy0, fy1 = ty0 + 0.2, ty1 - 0.2
            if fx1 - fx0 > 2.4:
                for k in range(nl):
                    hh = q21c.uniform(3.2, 4.2)
                    if _hitf(((fx0 + fx1) / 2, (fy0 + fy1) / 2, zt + hh / 2), (fx1 - fx0, fy1 - fy0, hh)):
                        break
                    _frame_lv(fx0, fx1, fy0, fy1, zt, hh, q21c.choice((0, 0, 0.5, 1.0)) if k < nl - 1 else q21c.choice((0, 0.6))); zt += hh; n_frame += 1
        # 格构桅杆 / 天线 / 水箱
        r_ = q21c.random()
        cx_, cy_ = (tx0 + tx1) / 2, (ty0 + ty1) / 2
        if z1t > L2z + 60 and r_ < 0.3 and not _hitf((cx_, cy_, z1t + 15), (2.0, 2.0, 30)):      # 桅杆立在楼顶上（有框架层时从框架中间穿上去）
            lattice_col(bS, (cx_, cy_, z1t), (zt - z1t) + q21c.uniform(10, 26), a=1.4, step=1.8); n_mast += 1
        elif r_ < 0.75:
            for k in range(q21c.randint(2, 5)):
                ax, ay = q21c.uniform(tx0 + 0.5, tx1 - 0.5), q21c.uniform(ty0 + 0.5, ty1 - 0.5)
                add_beam(bS, (ax, ay, z1t), (ax + q21c.uniform(-0.3, 0.3), ay + q21c.uniform(-0.3, 0.3), z1t + q21c.uniform(3, 10)), 0.1)
        else:
            add_cyl(bA, (cx_, cy_, z1t), (cx_, cy_, z1t + 2.0), min(tx1 - tx0, ty1 - ty0) * 0.25, seg=10)
        if q21c.random() < 0.5:                                        # 屋顶栏杆
            for (a_, b_) in (((tx0 + 0.2, ty0 + 0.2), (tx1 - 0.2, ty0 + 0.2)), ((tx1 - 0.2, ty0 + 0.2), (tx1 - 0.2, ty1 - 0.2)), ((tx0 + 0.2, ty1 - 0.2), (tx1 - 0.2, ty1 - 0.2))):
                add_beam(bS, (a_[0], a_[1], z1t + 1.0), (b_[0], b_[1], z1t + 1.0), 0.07)
                add_beam(bS, (a_[0], a_[1], z1t), (a_[0], a_[1], z1t + 1.05), 0.07); add_beam(bS, (b_[0], b_[1], z1t), (b_[0], b_[1], z1t + 1.05), 0.07)
        # 每一级台阶的边上：栏杆（退台处露出来的楼顶）
        for k in range(len(col) - 1):
            if col[k][3] - col[k + 1][3] > 0.6 and q21c.random() < 0.6:
                xe = col[k][3] - 0.2; zz = col[k][1]
                add_beam(bS, (xe, col[k][4] + 0.3, zz + 1.0), (xe, col[k][5] - 0.3, zz + 1.0), 0.06)
                for yy in (col[k][4] + 0.3, (col[k][4] + col[k][5]) / 2, col[k][5] - 0.3):
                    add_beam(bS, (xe, yy, zz), (xe, yy, zz + 1.05), 0.06)
        if len(col) > 3 and q21c.random() < 0.55:                      # 脚手架：贴在东面最凸出的那块上
            a_, b_ = sorted(q21c.sample(range(len(col)), 2))
            mu = max(col[a_:b_ + 1], key=lambda c_: c_[3])
            fxs = mu[3] + 0.2; za, zb_ = col[a_][0], col[b_][1]
            if all(c_[3] < fxs for c_ in col[a_:b_ + 1]):
                for yy in (mu[4] + 0.5, (mu[4] + mu[5]) / 2, mu[5] - 0.5):
                    add_beam(bS, (fxs, yy, za), (fxs, yy, zb_), 0.14)
                zz = za + 2.0
                while zz < zb_:
                    add_beam(bS, (fxs, mu[4] + 0.5, zz), (fxs, mu[5] - 0.5, zz), 0.09); zz += q21c.choice((2.0, 2.0, 4.0))
        if len(col) > 3 and q21c.random() < 0.35:                      # 外挂之字楼梯（东面，每段搭在当前楼块的东沿上）
            for k, c_ in enumerate(col[:-1]):
                s_ = 1 if k % 2 else -1; yc = (c_[4] + c_[5]) / 2; dy = (c_[5] - c_[4]) * 0.35
                add_beam(bS, (c_[3] + 0.5, yc - s_ * dy, c_[0]), (c_[3] + 0.5, yc + s_ * dy, c_[1]), 0.9, 0.12)
        if len(col) > 2 and q21c.random() < 0.45:                      # 南面竖管（落地）
            px_ = q21c.uniform(col[-1][2] + 0.5, col[-1][3] - 0.5); py_ = min(c_[4] for c_ in col) - 0.3
            add_cyl(bS, (px_, py_, L2z), (px_, py_, col[-1][1] - 0.3), q21c.uniform(0.15, 0.3), seg=8)
for (ii, jj), col in FTOP.items():                                     # 相邻两栋之间的小天桥
    o_ = FTOP.get((ii, jj + 1))
    if not o_ or q21c.random() > 0.15:
        continue
    zz = q21c.uniform(L2z + 15, min(col[-1][1], o_[-1][1]) - 3)
    a_ = [c_ for c_ in col if c_[0] < zz < c_[1]]; b_ = [c_ for c_ in o_ if c_[0] < zz < c_[1]]
    if a_ and b_:
        xm = (max(a_[0][2], b_[0][2]) + min(a_[0][3], b_[0][3])) / 2
        add_beam(bS, (xm, a_[0][5] - 0.5, zz), (xm, b_[0][4] + 0.5, zz), 1.4, 0.25); n_bridge += 1
print("   21b fill: units", n_fill, "frame levels", n_frame, "masts", n_mast)
# 前沿过渡：天井地面上散一些棚屋、杂物，往东越来越稀（压在 L2 地面上；碰到东西就不放）
n_shed = 0
for k in range(70):
    x_ = X1E + q21b.uniform(-4, 70) * (q21b.random() ** 1.6); y_ = q21b.uniform(Y0S + 50, Y1N - 30)
    if q21b.random() > 1.0 - (x_ - X1E) / 75:
        s_ = (q21b.uniform(3, 8), q21b.uniform(3, 7), q21b.uniform(2.2, 5.0))
        if not _hits((x_, y_, L2z + s_[2] / 2), s_):
            add_box(bU, (x_, y_, L2z + s_[2] / 2), s_); n_shed += 1
print("   21b moon massif: units", n_unit, "stopped by obstacles", n_stop, "bridges", n_bridge, "sheds", n_shed)
COL.setdefault("informal", (0.86, 0.78, 0.66, 1))
mk("20b 月光坡楼群", bU, c21b, COL["informal"]); mk("20b 月光坡楼群_窗", bW, c21b, COL["win"])
mk("20b 阳台与屋顶杂物", bA, c21b, COL["informal"]); mk("20b 脚手架楼梯与管线", bS, c21b, COL["steel"])
bK.free()
