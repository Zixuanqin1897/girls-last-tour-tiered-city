# -*- coding: utf-8 -*-
# 基干塔的破损状态（文件名 sZT：排在 L0 工地、交通核、边缘加建之后，倒下的塔段能清掉它们压到的部分）：两座基干塔做成破损 / 未完工（spec trunk_towers.states_r20；2 号折断、3 号未完工，第六基干塔不动）。
#   2 号（东，(1250,450)）：在 z≈760–800 折断。塔桩的断口是参差的塔壁、外露的竖肋和钢筋、里面的暗色楼面和断梁；
#        掉下来的上段（约 310 m）向东偏南倒下：断口一端砸在 L1 东缘（楼板压出一道槽、E2 挡墙南段砸开缺口），
#        塔顶一端插进城外沙地上的工地骨架里。落点和压到的东西都按圆柱体积清理（射线 + 包围盒）。
#   3 号（中南，(500,-50)）：z=700 以上没有外壳，只有一圈竖柱、环梁、斜撑、核心筒格构、外挂脚手架和停工的塔吊。
# 两座塔穿过的最高一层楼板都是 L3（540），断口和未完工起点都在它之上，不会让楼板失去支撑。不用全局 R。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("rubble", (0.62, 0.60, 0.57, 1))
ST = TR.get("states_r20", {})
_rT = random.Random(8001)
_RR = TOWER_HALF
cTW = coll("80 基干塔 Trunk towers")
bTs, bTk, bTx = bmesh.new(), bmesh.new(), bmesh.new()           # 钢件（骨架、钢筋、脚手架、塔吊）/ 暗部 / 碎块

def _tower_part(bm_, x, y, z0, z1, rings=True, ribs=True):
    """基干塔塔身的一段（同主脚本：圆柱 + 每 70 m 一道检修环 + 8 根竖肋）"""
    add_cyl(bm_, (x, y, z0), (x, y, z1), _RR, seg=40)
    if rings:
        for zz in range(40, int(TR["z_top"]), 70):
            if z0 <= zz and zz + 4 <= z1:
                add_ring(bm_, (x, y), _RR - 1, _RR + 5, zz, zz + 4, seg=40)
    if ribs:
        for k in range(8):
            a = k * math.pi / 4
            add_box(bm_, (x + (_RR + 1.5) * math.cos(a), y + (_RR + 1.5) * math.sin(a), (z0 + z1) / 2), (3, 3, z1 - z0), a)

def _jagged_rim(bm_, bk_, bs_, x, y, zb, hmin, hmax, seed, up=1):
    rr_ = _RR
    """断口：一圈高低参差的塔壁（厚 4 m）+ 每段顶上挑出的钢筋；up=-1 时朝下（倒下那段的断口端，局部坐标）"""
    h_ = random.Random(seed); N = 40; tops = []
    for k in range(N):
        a0 = k / N * 6.283; am = a0 + 3.1416 / N
        t = h_.uniform(hmin, hmax) if h_.random() > 0.18 else h_.uniform(hmin, hmin + (hmax - hmin) * 0.25)
        tops.append(t)
        zc = zb + up * t / 2
        add_box(bm_, (x + (rr_ - 2) * math.cos(am), y + (rr_ - 2) * math.sin(am), zc), (2 * rr_ * math.sin(3.1416 / N) + 0.3, 4.0, t), am + 1.5708)
        for j in range(h_.randint(2, 4)):                                                       # 断口挑出的钢筋
            aj = a0 + h_.uniform(0.1, 0.9) * 6.283 / N; zt = zb + up * (t - 0.3)
            p = Vector((x + (rr_ - 2 + h_.uniform(-1.5, 1.5)) * math.cos(aj), y + (rr_ - 2 + h_.uniform(-1.5, 1.5)) * math.sin(aj), zt))
            q = p + Vector((math.cos(aj) * h_.uniform(0, 2.5), math.sin(aj) * h_.uniform(0, 2.5), up * h_.uniform(2, 7)))
            add_beam(bs_, p, q, 0.22)
    add_cyl(bk_, (x, y, zb), (x, y, zb + up * 1.0), rr_ - 3.9, seg=40)                         # 塔里的暗色楼面
    return tops

def _rebuild(name, bm_):
    ob = bpy.data.objects[name]; bm_.to_mesh(ob.data); ob.data.update(); bm_.free()

# ================================================================== 2 号：折断
S2 = ST.get("2")
if S2:
    x2, y2 = TR["pos"][1]; ZB = S2["z_break"]
    bm2 = bmesh.new()
    _tower_part(bm2, x2, y2, 0, ZB)
    tops = _jagged_rim(bm2, bTk, bTs, x2, y2, ZB, 4, 34, 8201)
    for k in range(8):                                                                          # 竖肋：比断口高出一截，上端弯折外翻
        a = k * math.pi / 4; p0 = Vector((x2 + (_RR + 1.5) * math.cos(a), y2 + (_RR + 1.5) * math.sin(a), ZB))
        h1 = _rT.uniform(18, 46); p1 = p0 + Vector((0, 0, h1))
        add_box(bm2, (p0.x, p0.y, ZB + h1 / 2), (3, 3, h1), a)
        p2 = p1 + Vector((math.cos(a) * _rT.uniform(3, 9), math.sin(a) * _rT.uniform(3, 9), _rT.uniform(4, 12)))
        add_beam(bTs, p1 - Vector((0, 0, 1)), p2, 1.6)
    for k in range(6):                                                                          # 楼面上的断梁（从塔壁伸向中心，断在半路）
        a = _rT.uniform(0, 6.283); L_ = _rT.uniform(14, 34)
        p0 = Vector((x2 + (_RR - 4.5) * math.cos(a), y2 + (_RR - 4.5) * math.sin(a), ZB + 2.2))
        add_beam(bTs, p0, p0 - Vector((math.cos(a), math.sin(a), 0)) * L_ + Vector((0, 0, _rT.uniform(-1, 1.5))), 1.2, 2.2)
    add_cyl(bm2, (x2, y2, ZB), (x2, y2, ZB + _rT.uniform(12, 20)), 7.0, seg=16)                 # 中心的电梯核心筒（断得更高）
    _rebuild("基干塔2", bm2)

    # ---------------------------------------------------------------- 掉下来的上段
    A = Vector(S2["fall_a"]); Bv = Vector(S2["fall_b"]); AX = (Bv - A); LF = AX.length; AX.normalize()
    Mf = Matrix.Translation(A) @ Vector((0, 0, 1)).rotation_difference(AX).to_matrix().to_4x4() @ Matrix.Rotation(_rT.uniform(0, 6.28), 4, "Z")
    bF_, bFk, bFs = bmesh.new(), bmesh.new(), bmesh.new()
    _tower_part(bF_, 0, 0, 20, LF - 18, rings=False)
    for zz in range(40, int(TR["z_top"]), 70):                                                  # 检修环（按塔立着时的世界高度换算到局部）
        lz = zz - (TR["z_top"] - (LF - 18))
        if 22 < lz < LF - 22:
            add_ring(bF_, (0, 0), _RR - 1, _RR + 5, lz, lz + 4, seg=40)
    add_cyl(bF_, (0, 0, LF - 18), (0, 0, LF), _RR - 12, seg=40)                                 # 塔顶
    _jagged_rim(bF_, bFk, bFs, 0, 0, 20, 4, 20, 8202, up=-1)
    for b_ in (bF_, bFk, bFs):
        bmesh.ops.transform(b_, matrix=Mf, verts=b_.verts)
    # 压到的东西：L1 楼板压出槽（布尔）、桁架和边缘构件、散布楼、工地骨架
    def _d_axis(p):
        v = Vector(p) - A; t = max(-8.0, min(LF, v.dot(AX))); return (v - AX * t).length
    cutter = bmesh.new(); add_cyl(cutter, A - AX * 8, Bv + AX * 4, _RR + 0.6, seg=40)
    bmesh.ops.recalc_face_normals(cutter, faces=cutter.faces)          # add_cyl 的圆柱法线朝里，不重算的话 MANIFOLD 求差集切不出槽
    boolean_cut(bpy.data.objects["L1_楼板 Plate"], cutter)
    foot = [tuple(A.xy + Vector((-AX.y, AX.x)).normalized() * s_ * (_RR + 6) + AX.xy.normalized() * t_) for (s_, t_) in ((-1, -12), (1, -12), (1, LF * AX.xy.length + 6), (-1, LF * AX.xy.length + 6))]
    FX0, FX1 = min(p[0] for p in foot), max(p[0] for p in foot); FY0, FY1 = min(p[1] for p in foot), max(p[1] for p in foot); FZ1 = max(A.z, Bv.z) + _RR + 2
    def _tw_clear():
        """删掉压在倒下塔段体积里的东西（大块只删压到的顶点）。sZZ 最后会再调一次，清掉之后才建的构件。"""
        n_k = 0
        for ob in list(bpy.data.objects):
            if ob.type != "MESH" or ob.name.startswith(("基干塔", "标记", "路线", "预留", "TW ", "沙地", "海 ")):
                continue
            bb = [ob.matrix_world @ Vector(c_) for c_ in ob.bound_box]
            if max(v.x for v in bb) < FX0 or min(v.x for v in bb) > FX1 or max(v.y for v in bb) < FY0 or min(v.y for v in bb) > FY1 or min(v.z for v in bb) > FZ1:
                continue
            bmo = bmesh.new(); bmo.from_mesh(ob.data); kill = []; kfaces = []
            for isl in _islands(bmo):
                xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]; zs = [p.co.z for p in isl]
                if max(xs) < FX0 or min(xs) > FX1 or max(ys) < FY0 or min(ys) > FY1 or min(zs) > FZ1:
                    continue
                near = [p for p in isl if _d_axis(p.co) < _RR + 1.0]
                if max(max(xs) - min(xs), max(ys) - min(ys)) > 120:                                # 大块（桁架、挡墙、骨架群）：只删压到的那部分
                    if ob.name.startswith("L1_楼板"):                                               # 楼板已经用布尔压出槽了；布尔漏掉的（贴在板边的重叠小块）按面删
                        kfaces.extend(f for f in {f for p in isl for f in p.link_faces} if _d_axis(f.calc_center_median()) < _RR - 0.5)
                    else:
                        kill.extend(p for p in isl if _d_axis(p.co) < _RR + 3.0)
                        fk = [f for f in {f for p in isl for f in p.link_faces} if _d_axis(f.calc_center_median()) < _RR + 1.0]
                        if fk:
                            kfaces.extend(fk)
                elif near or _d_axis(Vector((sum(xs) / len(xs), sum(ys) / len(ys), sum(zs) / len(zs)))) < _RR + 3:
                    kill.extend(isl)
            if kill or kfaces:
                n_k += 1
                ks = set(kill); kf = [f for f in set(kfaces) if not any(v in ks for v in f.verts)]
                if kf:
                    bmesh.ops.delete(bmo, geom=kf, context="FACES")
                if ks:
                    bmesh.ops.delete(bmo, geom=list(ks), context="VERTS")
                bmo.to_mesh(ob.data); ob.data.update()
            bmo.free()
        return n_k
    n_k = _tw_clear()
    # 散落的塔壳碎块：断口下方的 L3 楼面、L1 的冲击点附近、沙地上的冲击点附近（向下打射线找落点）
    _dgT = bpy.context.evaluated_depsgraph_get(); _dgT.update()
    def _drop(px, py, z0, w_, d_, h_, yaw):
        """碎块只落在楼板面或沙地上，四个角都要落在同一个面上（不搭在楼板边、骨架上）"""
        cs, sn = math.cos(yaw), math.sin(yaw); zs = []
        for (u, v) in ((0, 0), (w_ / 2, d_ / 2), (-w_ / 2, d_ / 2), (w_ / 2, -d_ / 2), (-w_ / 2, -d_ / 2)):
            hit, loc, n, i_, ob, mw = SCENE.ray_cast(_dgT, Vector((px + u * cs - v * sn, py + u * sn + v * cs, z0)), Vector((0, 0, -1)), distance=z0 + 50)
            if not hit or n.z < 0.75 or not ob.name.startswith(("沙地", "L1_楼板", "L2_楼板", "L3_楼板")):
                return False
            zs.append(loc.z)
        if max(zs) - min(zs) > 0.6:
            return False
        add_box(bTx, (px, py, min(zs) + h_ / 2 - 0.25), (w_, d_, h_), yaw); return True
    n_x = 0
    for (cx_, cy_, r0_, r1_, nn) in ((x2, y2, _RR + 6, _RR + 60, 26), (A.x, A.y, 20, 70, 22), (Bv.x, Bv.y, 20, 90, 30)):
        for k in range(nn):
            a = _rT.uniform(0, 6.283); r_ = _rT.uniform(r0_, r1_); px, py = cx_ + r_ * math.cos(a), cy_ + r_ * math.sin(a)
            if math.hypot(px - x2, py - y2) < _RR + 4 or _d_axis(Vector((px, py, 0))) < _RR + 6 and abs(px - x2) > 60:
                continue
            n_x += _drop(px, py, 1000, _rT.uniform(3, 9), _rT.uniform(0.8, 4), _rT.uniform(1, 4), _rT.uniform(0, 3))
    mk("TW 2号基干塔 倒下的上段", bF_, cTW, COL["trunk"]); mk("TW 2号基干塔 倒下段暗部", bFk, cTW, COL["black"]); mk("TW 2号基干塔 倒下段钢筋", bFs, cTW, COL["steel"])
    print("   80 trunk 2 broken at", ZB, "fallen", round(LF), "m; cleared islands in", n_k, "objects; shell chunks", n_x)

# ================================================================== 3 号：未完工
S3 = ST.get("3")
if S3:
    x3, y3 = TR["pos"][2]; ZU = S3["z_shell"]; ZK = S3["z_skel"]
    bm3 = bmesh.new()
    _tower_part(bm3, x3, y3, 0, ZU)
    add_ring(bm3, (x3, y3), _RR - 3, _RR + 1.5, ZU, ZU + 1.2, seg=40)                           # 停工面的圈梁
    NC = 16; heights = []
    for k in range(NC):                                                                        # 竖柱：一半到顶，其余停在不同高度
        a = k / NC * 6.283; f = 1.0 if k % 2 == 0 else _rT.choice((0.45, 0.6, 0.75, 1.0))
        hk = ZU + (ZK - ZU) * f + _rT.uniform(-6, 6); heights.append(hk)
        cx_, cy_ = x3 + (_RR - 2) * math.cos(a), y3 + (_RR - 2) * math.sin(a)
        add_box(bTs, (cx_, cy_, (ZU + hk) / 2), (2.4, 2.4, hk - ZU), a)
    zz = ZU + 35
    while zz < ZK:                                                                             # 环梁：相邻两根柱都到了这个高度才有
        for k in range(NC):
            k1 = (k + 1) % NC
            if heights[k] >= zz and heights[k1] >= zz and _rT.random() > 0.06:
                a0, a1 = k / NC * 6.283, k1 / NC * 6.283
                add_beam(bTs, (x3 + (_RR - 2) * math.cos(a0), y3 + (_RR - 2) * math.sin(a0), zz), (x3 + (_RR - 2) * math.cos(a1), y3 + (_RR - 2) * math.sin(a1), zz), 1.4, 1.8)
                if (k + int(zz)) % 3 == 0 and heights[k] >= zz + 35 and heights[k1] >= zz + 35:     # 斜撑
                    add_beam(bTs, (x3 + (_RR - 2) * math.cos(a0), y3 + (_RR - 2) * math.sin(a0), zz), (x3 + (_RR - 2) * math.cos(a1), y3 + (_RR - 2) * math.sin(a1), zz + 35), 0.8)
        zz += 35
    for k in range(NC):                                                                        # 已经装上的几块外壳板（停在半路，参差）
        if _rT.random() < 0.55:
            a = (k + 0.5) / NC * 6.283; ht = _rT.uniform(6, 48)
            add_box(bm3, (x3 + (_RR - 0.6) * math.cos(a), y3 + (_RR - 0.6) * math.sin(a), ZU + ht / 2), (2 * _RR * math.sin(3.1416 / NC) - 2.6, 1.2, ht), a + 1.5708)
    lattice_col(bTs, (x3, y3, ZU + 1.2), ZK + 25 - ZU, a=9.0, step=6.0, w=0.9, wd=0.35)          # 核心筒格构（塔吊立在它上面）
    for k in range(4):                                                                         # 核心筒和外圈之间的水平撑（每 70 m；只撑到已经立起来的柱子）
        kc_ = 1 + k * 4; a = kc_ / NC * 6.283
        for zz in range(int(ZU) + 70, int(ZK), 70):
            if heights[kc_] < zz + 1:
                continue
            add_beam(bTs, (x3 + 4.0 * math.cos(a), y3 + 4.0 * math.sin(a), zz), (x3 + (_RR - 2.6) * math.cos(a), y3 + (_RR - 2.6) * math.sin(a), zz), 0.9)
    for (a, hs) in ((0.9, 150), (3.6, 220), (5.2, 95)):                                         # 外挂脚手架（立在停工面的圈梁上，贴着骨架往上）
        cx_, cy_ = x3 + (_RR + 3.5) * math.cos(a), y3 + (_RR + 3.5) * math.sin(a)
        add_box(bTs, (cx_, cy_, ZU + 0.6), (6, 6, 1.2))
        lattice_col(bTs, (cx_, cy_, ZU + 1.2), hs, a=4.0, step=2.0, w=0.25, wd=0.1)
        kc_ = int(round(a / 6.283 * NC)) % NC; ac_ = kc_ / NC * 6.283                          # 拉结杆：从脚手架靠塔的角柱拉到最近的一根竖柱
        corner = (cx_ - 2 * (1 if math.cos(a) > 0 else -1), cy_ - 2 * (1 if math.sin(a) > 0 else -1))
        for zz in range(int(ZU) + 36, int(min(ZU + hs, heights[kc_] - 1)), 35):
            add_beam(bTs, (corner[0], corner[1], zz), (x3 + (_RR - 2) * math.cos(ac_), y3 + (_RR - 2) * math.sin(ac_), zz), 0.3)
    # 停工的塔吊：格构塔身 + 回转台 + 起重臂 + 平衡臂 + 配重 + 司机室，吊钩悬在半空（钢索吊着）
    zt = ZK + 25 + 1.2; ja = math.radians(S3.get("crane_yaw", 205)); dj = Vector((math.cos(ja), math.sin(ja), 0))
    add_box(bTs, (x3, y3, zt + 1.5), (10.5, 10.5, 3))                                  # 回转台盖住核心筒格构的四根角柱，不会落在角柱之间悬空
    lattice_girder(bTs, Vector((x3, y3, zt + 3)) - dj * 2, Vector((x3, y3, zt + 3)) + dj * 70, h=4.0, wd=3.0, w=0.4, wb=0.18)
    lattice_girder(bTs, Vector((x3, y3, zt + 3)) - dj * 2, Vector((x3, y3, zt + 3)) - dj * 24, h=2.5, wd=3.0, w=0.4, wb=0.18)
    add_box(bTs, (x3 - dj.x * 21, y3 - dj.y * 21, zt + 1.5), (5, 4, 4), ja)
    add_box(bTs, (x3 + dj.x * 4 + dj.y * 3, y3 + dj.y * 4 - dj.x * 3, zt + 1.0), (3.5, 3, 3), ja)
    lattice_col(bTs, (x3, y3, zt + 3), 14, a=3.0, step=3.5, w=0.3, wd=0.12)
    tipc = Vector((x3, y3, zt + 3)) + dj * 52
    add_beam(bTs, (x3, y3, zt + 17), tipc + Vector((0, 0, 4)), 0.12); add_beam(bTs, (x3, y3, zt + 17), Vector((x3, y3, zt + 3)) - dj * 22 + Vector((0, 0, 2.5)), 0.12)
    add_box(bTs, tipc + Vector((0, 0, 0.2)), (2.0, 3.4, 0.8), ja)                       # 小车（跨在起重臂两片下弦上），钢索挂在小车上
    add_beam(bTs, tipc - Vector((0, 0, 0.2)), tipc - Vector((0, 0, 60)), 0.08); add_box(bTs, tipc - Vector((0, 0, 61)), (1.6, 1.0, 2.0))
    _rebuild("基干塔3", bm3)
    print("   80 trunk 3 unfinished above", ZU, "skeleton to", ZK)

mk("TW 基干塔骨架与钢件", bTs, cTW, COL["steel"]); mk("TW 基干塔暗部", bTk, cTW, COL["black"]); mk("TW 塔壳碎块", bTx, lc("L1", "精修"), COL["rubble"])
