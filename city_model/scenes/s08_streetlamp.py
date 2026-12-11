# -*- coding: utf-8 -*-
# 08 街灯：联络塔03 外挂电梯 → 塔顶圆形平台 → 拱券高架路、路灯（截图 08 ×2；第1卷 p141–160）
# p145–149：挂在塔外的开放吊笼，沿轨道上升，顶部有齿轮卷扬机；p154（PDF p146）：塔顶圆形平台，地上写着“停下”，旁边就是拱券高架路；
# p155–157：天黑后路灯成片亮起，拱券高架路通向“最亮的地方”；p160（PDF p152）：在高架路桥面上行驶，两侧路灯。
# 截图“08 街灯”：从高处俯看，拱券高架路从左下伸向画面中央，两侧密集的中高层楼；
# 截图“在电梯上向外看”：向西看夕阳，脚下是一望无际的低矮旧城，右侧是第二层楼板边缘的剪影（巨柱、垂挂结构）。
# 替换占位“08 拱券高架路”“08 路灯”。塔顶从 L2 齐平加高到 L2+24，与高架路桥面同高（原作平台和高架路相接）。
PLACEHOLDER_OFF.add("08 拱券高架路"); PLACEHOLDER_OFF.add("08 路灯")
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("arcade", (0.66, 0.64, 0.60, 1))
COL.setdefault("lamp", (0.30, 0.30, 0.32, 1))
rr = random.Random(808)
L2z = Z["L2"]
T3c = [t for t in CT if t.get("ch") == 8][0]
tx3, ty3 = T3c["pos"]; tr3 = T3c["r"]
DZ = L2z + 24                                                     # 高架路桥面 = 塔顶平台面
bt, bts, bar, bla = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()

# ------------------------------------------------------------------ 塔顶：塔身加高 + 圆形平台 + 栏杆 + “停下”标志 + 电梯头架
add_cyl(bt, (tx3, ty3, L2z + 6), (tx3, ty3, DZ - 2), tr3, seg=28)
add_cyl(bt, (tx3, ty3, DZ - 2), (tx3, ty3, DZ), tr3 + 14, seg=36)
_GAP = (math.pi / 2, 7.5 / (tr3 + 13.6))                                       # 朝北接拱券高架路的地方栏杆断开，才能上高架路
def _in_gap(a):
    return abs(((a - _GAP[0] + math.pi) % (2 * math.pi)) - math.pi) < _GAP[1]
for k in range(72):
    a = 2 * math.pi * k / 72
    if _in_gap(a):
        continue
    add_beam(bts, (tx3 + (tr3 + 13.6) * math.cos(a), ty3 + (tr3 + 13.6) * math.sin(a), DZ), (tx3 + (tr3 + 13.6) * math.cos(a), ty3 + (tr3 + 13.6) * math.sin(a), DZ + 1.1), 0.08)
    a1 = 2 * math.pi * (k + 1) / 72
    if not _in_gap(a1):
        add_beam(bts, (tx3 + (tr3 + 13.6) * math.cos(a), ty3 + (tr3 + 13.6) * math.sin(a), DZ + 1.1), (tx3 + (tr3 + 13.6) * math.cos(a1), ty3 + (tr3 + 13.6) * math.sin(a1), DZ + 1.1), 0.1)
add_ring(bla, (tx3, ty3), 10, 10.6, DZ, DZ + 0.06, seg=36)                     # 地面上的圆圈和“停下”字样位置（暗）
add_box(bla, (tx3 - 6, ty3 - 6, DZ + 0.03), (5, 1.4, 0.06), 0.78)
a = math.radians(225); ex, ey = tx3 + (tr3 + 4) * math.cos(a), ty3 + (tr3 + 4) * math.sin(a)
for s in (-1, 1):                                                              # 电梯导轨接到平台上方
    px, py = ex + s * 4 * math.cos(a + 1.57), ey + s * 4 * math.sin(a + 1.57)
    add_beam(bts, (px, py, L2z), (px, py, DZ + 26), 1.2)
lattice_col(bts, (ex, ey, DZ), 26, a=10, step=3, w=0.6, wd=0.25)               # 电梯头架
add_box(bt, (ex, ey, DZ + 27), (12, 12, 2.5), a)
for (gr, oz) in ((4.5, 4), (2.6, 7.5)):                                         # 卷扬齿轮（p146 顶部）
    cx_, cy_ = ex + 2 * math.cos(a + 1.57), ey + 2 * math.sin(a + 1.57)
    add_cyl(bts, (cx_, cy_, DZ + 28 + oz), (cx_ + 1.2 * math.cos(a + 1.57), cy_ + 1.2 * math.sin(a + 1.57), DZ + 28 + oz), gr, seg=24)
# 开放吊笼（停在 L1 与 L2 之间，截图“电梯上向外看”的机位就在里面）
_ob = bpy.data.objects.get("联络塔03")                                         # 去掉塔模型里自带的实心吊笼方块（灰模占位）
if _ob is not None:
    _bm = bmesh.new(); _bm.from_mesh(_ob.data)
    _c0 = Vector((ex + 3 * math.cos(a), ey + 3 * math.sin(a), Z["L1"] + (L2z - Z["L1"]) * 0.6))
    _kill = [v for v in _bm.verts if abs(v.co.z - _c0.z) < 2.6 and (Vector((v.co.x, v.co.y)) - _c0.xy).length < 5.1]
    bmesh.ops.delete(_bm, geom=_kill, context="VERTS"); _bm.to_mesh(_ob.data); _ob.data.update(); _bm.free()
cz = Z["L1"] + (L2z - Z["L1"]) * 0.6
cx_, cy_ = ex + 3 * math.cos(a), ey + 3 * math.sin(a)
add_box(bts, (cx_, cy_, cz - 2.4), (7, 7, 0.3), a)
for (u, v) in ((-3.4, -3.4), (3.4, -3.4), (3.4, 3.4), (-3.4, 3.4)):
    px = cx_ + u * math.cos(a) - v * math.sin(a); py = cy_ + u * math.sin(a) + v * math.cos(a)
    add_beam(bts, (px, py, cz - 2.4), (px, py, cz + 3), 0.15)
for zz in (cz - 1.3, cz - 0.3):                                                 # 只有几道栏杆（“就凭这几条栏杆……”）
    for (u0, v0, u1, v1) in ((-3.4, -3.4, 3.4, -3.4), (3.4, -3.4, 3.4, 3.4), (-3.4, 3.4, -3.4, -3.4)):
        p0 = (cx_ + u0 * math.cos(a) - v0 * math.sin(a), cy_ + u0 * math.sin(a) + v0 * math.cos(a), zz)
        p1 = (cx_ + u1 * math.cos(a) - v1 * math.sin(a), cy_ + u1 * math.sin(a) + v1 * math.cos(a), zz)
        add_beam(bts, p0, p1, 0.08)
add_box(bts, (cx_, cy_, cz + 3.1), (7, 7, 0.3), a)
mk("08 联络塔03 塔顶加高与平台", bt, lc("L2", "精修"), COL["ctower"]); mk("08 塔顶栏杆/电梯头架/吊笼", bts, lc("L2", "精修"), COL["steel"])

# ------------------------------------------------------------------ 拱券高架路（三段，坐标同占位）：拱墩 + 半圆拱 + 桥面 + 女儿墙 + 路灯
x10, y10, _ = P(10)
SEGS = [((tx3, ty3 + 70), (x10 - 70, y10)), ((x10 + 70, y10), (200, -450)), ((x10, y10 + 70), (x10, y10 + 380))]
WD, SPAN, PIER = 10.0, 18.0, 3.5
_SUNSET = [c_["loc"] for c_ in S["cameras"]["list"] if "夕阳" in c_["name"]][0]
LAMP_HEADS = []
def lamp(p, side_dir, z0):
    """弯臂路灯：杆 + 弯臂 + 灯罩（p147 那种圆灯头）。约 1/4 随机损坏（歪斜 / 灯头掉了 / 折断倒地），夕阳机位近旁不动"""
    hr_ = glt_detail.hrng(p[0], p[1], 41); v = hr_.random()
    if math.hypot(p[0] - _SUNSET[0], p[1] - _SUNSET[1]) < 120:
        v = 1.0
    if 0.18 <= v < 0.25:                                    # 折断：残桩 + 倒在地上的灯杆
        hs = hr_.uniform(0.8, 3); add_cyl(bla, (p[0], p[1], z0), (p[0], p[1], z0 + hs), 0.18, seg=8)
        a_ = hr_.uniform(0, 6.283); add_cyl(bla, (p[0] + math.cos(a_) * .4, p[1] + math.sin(a_) * .4, z0 + 0.2),
                                            (p[0] + math.cos(a_) * 7, p[1] + math.sin(a_) * 7, z0 + 0.25), 0.18, seg=8)
        return
    top = Vector((p[0], p[1], z0 + 7.5))
    if v < 0.12:                                            # 歪斜
        a_ = hr_.uniform(0, 6.283); t_ = math.radians(hr_.uniform(6, 24))
        top = Vector((p[0], p[1], z0)) + Vector((math.sin(t_) * math.cos(a_), math.sin(t_) * math.sin(a_), math.cos(t_))) * 7.5
    add_cyl(bla, (p[0], p[1], z0), top, 0.18, seg=8)
    q = (top.x + side_dir[0] * 1.6, top.y + side_dir[1] * 1.6, top.z + 0.7)
    add_beam(bla, top, (top.x + side_dir[0] * 0.6, top.y + side_dir[1] * 0.6, top.z + 0.8), 0.12)
    if 0.12 <= v < 0.18:                                    # 灯头掉了：只剩弯掉的臂
        add_beam(bla, (top.x + side_dir[0] * 0.6, top.y + side_dir[1] * 0.6, top.z + 0.8), (q[0], q[1], q[2] - 1.2), 0.12)
        return
    add_beam(bla, (top.x + side_dir[0] * 0.6, top.y + side_dir[1] * 0.6, top.z + 0.8), q, 0.12)
    add_cyl(bla, (q[0], q[1], q[2] - 0.1), (q[0], q[1], q[2] - 0.6), 0.55, seg=12, r2=0.35)
    add_sphere(bla, (q[0], q[1], q[2] - 0.8), 0.4)
    LAMP_HEADS.append((round(q[0], 2), round(q[1], 2), round(q[2] - 0.8, 2)))   # 记下灯位，给渲染演示用
for (a_, b_) in SEGS:
    A, B = Vector(a_), Vector(b_); L = (B - A).length; d = (B - A).normalized(); n = Vector((-d.y, d.x))
    rz = math.atan2(d.y, d.x)
    add_box(bar, ((A.x + B.x) / 2, (A.y + B.y) / 2, DZ - 1.0), (L, WD, 2.0), rz)                    # 桥面
    for s in (-1, 1):                                                                              # 女儿墙 + 栏杆
        o = n * (WD / 2 - 0.3) * s
        add_box(bar, ((A.x + B.x) / 2 + o.x, (A.y + B.y) / 2 + o.y, DZ + 0.5), (L, 0.5, 1.0), rz)
    nb = max(1, int(L // (SPAN + PIER)))
    step = L / nb
    for k in range(nb + 1):
        c = A + d * (k * step)
        if not on_plate(c.x, c.y, "L2"):
            continue
        add_box(bar, (c.x, c.y, L2z + (DZ - 2 - L2z - 9) / 2), (PIER, WD, DZ - 2 - L2z - 9), rz)     # 拱墩
        add_box(bar, (c.x, c.y, L2z + 0.5), (PIER + 1.2, WD + 1.2, 1.0), rz)
        if k < nb:                                                                                  # 半圆拱（分段）
            c0 = c + d * (PIER / 2); span = step - PIER; rr_ = span / 2; zc = DZ - 2 - 9
            for j in range(12):
                t0, t1 = j / 12 * math.pi, (j + 1) / 12 * math.pi
                pa = c0 + d * (rr_ - rr_ * math.cos(t0)); pb = c0 + d * (rr_ - rr_ * math.cos(t1))
                za, zb = zc + rr_ * math.sin(t0) * 0.95, zc + rr_ * math.sin(t1) * 0.95
                top = DZ - 2
                mid = (pa + pb) / 2; zm = (za + zb) / 2
                add_box(bar, (mid.x, mid.y, (zm + top) / 2), ((pb - pa).length + 0.05, WD, max(top - zm, 0.3)), rz)
            for s in (-1, 1):                                                                       # 每跨两侧各一盏灯
                p = c + d * (step / 2) + n * (WD / 2 - 0.6) * s
                lamp((p.x, p.y), (-n.x * s, -n.y * s), DZ)
mk("08 拱券高架路", bar, lc("L2", "精修"), COL["arcade"])
# 高架路两侧补楼：旧机位视线走廊在这里清出了一条空带，截图里高架路两侧是密集的中高层楼（只在空地上补，避开寺院预留）
bf1, bf2, bfw = bmesh.new(), bmesh.new(), bmesh.new()
A, B = Vector(SEGS[0][0]), Vector(SEGS[0][1]); L = (B - A).length; d = (B - A).normalized(); n = Vector((-d.y, d.x)); rz = math.atan2(d.y, d.x)
u = 40.0
while u < L - 60:
    w_ = rr.uniform(16, 26)
    for s in (-1, 1):
        for o_ in (rr.uniform(16, 20), rr.uniform(44, 52)):
            p = A + d * (u + w_ / 2) + n * o_ * s
            dd = rr.uniform(14, 20); h_ = rr.uniform(26, 52)
            if not on_plate(p.x, p.y, "L2") or math.hypot(p.x - x10, p.y - y10) < 110 or math.hypot(p.x - tx3, p.y - ty3) < tr3 + 30:
                continue
            building(bf1 if rr.random() < .6 else bf2, bf2, bfw, (p.x, p.y, L2z + h_ / 2), (w_, dd, h_), rz, "apt", 2)
    u += w_ + rr.uniform(4, 9)
mk("08 高架路两侧楼", bf1, lc("L2", "精修"), COL["bld"]); mk("08 高架路两侧楼2", bf2, lc("L2", "精修"), COL["bld2"]); mk("08 高架路两侧楼_窗", bfw, lc("L2", "精修"), COL["win"])

# ------------------------------------------------------------------ L2 路线两侧的路灯（替换占位：同样的位置，用弯臂灯）
_r2 = [r_.get("r14_pts", r_["pts"]) for r_ in S["route"] if r_["layer"] == "L2"][0]   # 显示用路线（ROUTE_SEG 是固定的布局路线）
for a_, b_ in list(zip(_r2, _r2[1:]))[:6]:
    A, B = Vector(a_), Vector(b_); nn = max(1, int((B - A).length / 30))
    d = (B - A).normalized(); n = Vector((-d.y, d.x))
    for k in range(nn):
        P_ = A + (B - A) * (k / nn) + n * 8
        if on_plate(P_.x, P_.y, "L2"):
            lamp((P_.x, P_.y), (-n.x, -n.y), L2z)
_ob = mk("08 路灯", bla, lc("L2", "精修"), COL["lamp"]); _ob["lamp_heads"] = json.dumps(LAMP_HEADS)

# ------------------------------------------------------------------ L2 南缘（联络塔03 以西）：巨柱 + 垂挂结构（夕阳截图右侧的剪影；也是截图 04 上方那片）
bh, bhs = bmesh.new(), bmesh.new()
LB2 = plate_bottom("L2")
for k, x_ in enumerate(range(-1080, -700, 38)):
    y_ = -706 + rr.uniform(-4, 4)
    if math.hypot(x_ - tx3, y_ - ty3) < tr3 + 20:
        continue
    if k % 3 == 0:                                                                  # 巨柱（落到 L1）
        add_cyl(bh, (x_, y_ + 14, Z["L1"]), (x_, y_ + 14, LB2), 6.5, seg=16)
        add_cyl(bh, (x_, y_ + 14, LB2 - 10), (x_, y_ + 14, LB2), 9, seg=16, r2=6.5)
    hz = rr.uniform(18, 45)                                                         # 垂挂的格构框架/残板
    if rr.random() < 0.6:
        lattice_col(bhs, (x_ + rr.uniform(-8, 8), y_ + 6, LB2 - hz), hz, a=rr.uniform(4, 7), step=3.5, w=0.5, wd=0.2)
    else:
        add_box(bh, (x_ + rr.uniform(-6, 6), y_ + 4, LB2 - hz / 2), (rr.uniform(10, 24), 2.0, hz), rr.uniform(-0.3, 0.3))
    if rr.random() < 0.5:                                                           # 悬挑出来的楼板残段
        add_box(bh, (x_ + 10, y_ - 6, LB2 - rr.uniform(4, 14)), (rr.uniform(12, 22), 12, 2.0), rr.uniform(-0.1, 0.1))
    for j in range(rr.randint(1, 3)):                                               # 吊索/垂下的管
        px = x_ + rr.uniform(-15, 15)
        add_beam(bhs, (px, y_ + 3, LB2), (px + rr.uniform(-2, 2), y_ + 3, LB2 - rr.uniform(15, 60)), 0.25)
mk("08 L2南缘巨柱与垂挂结构", bh, lc("L2", "精修"), COL["pillar"]); mk("08 L2南缘垂挂钢构", bhs, lc("L2", "精修"), COL["steel"])
