# -*- coding: utf-8 -*-
# 动线通行修补：最后执行。原则：路线上至少有一条人/车能走的路；只补最少的东西（坡道、门、桥），不改已确认的构图。
# 由 route_plan.py（A* 寻路）和 route_check.py（沿线射线检查）找出断点，在这里逐个补上。
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("rubble", (0.62, 0.60, 0.57, 1))
rzz = random.Random(9901)
bRC, bRS, bRR, bRK = (bmesh.new() for _ in range(4))             # 坡道/桥（混凝土） / 栏杆与钢构 / 瓦砾 / 暗部（门）
def ramp(p0, p1, w=10.0, rails=True, cols=20.0, zground=None):
    """坡道：顶面从 p0 到 p1（含 z），下面立柱；两侧栏杆"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; nn = Vector((-d.y, d.x, 0)).normalized()
    add_beam(bRC, p0 - Vector((0, 0, 0.6)), p1 - Vector((0, 0, 0.6)), w, 1.2)
    n_ = max(1, int(Vector((d.x, d.y)).length / cols))
    for k in range(n_ + 1):
        q = p0 + d * (k / n_); zg = zground if zground is not None else surface_below(q.x, q.y, q.z + 1.5)   # 从 q.z + 1.5 往下找：坡道端点贴着楼板面时，从下方找会找到下一层，墩柱穿过本层楼板
        if q.z - 1.2 - zg > 1.0:
            for s_ in (-1, 1):
                add_beam(bRC, (q.x + nn.x * s_ * (w / 2 - 1), q.y + nn.y * s_ * (w / 2 - 1), zg), (q.x + nn.x * s_ * (w / 2 - 1), q.y + nn.y * s_ * (w / 2 - 1), q.z - 1.2), 0.9)
    if rails:
        for s_ in (-1, 1):
            o = nn * s_ * (w / 2 - 0.15)
            add_beam(bRS, p0 + o + Vector((0, 0, 1.1)), p1 + o + Vector((0, 0, 1.1)), 0.08)
            m = max(1, int(d.length / 2.5))
            for k in range(m + 1):
                q = p0 + d * (k / m) + o
                add_beam(bRS, q, q + Vector((0, 0, 1.1)), 0.06)
def rubble_ramp(p0, p1, w=14.0):
    """瓦砾坡：一块斜着的碎板 + 两侧和坡面上的碎块（第6话 p116–118“为了好爬一点才炸成这个样的”）"""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; nn = Vector((-d.y, d.x, 0)).normalized()
    add_beam(bRR, p0 - Vector((0, 0, 0.8)), p1 - Vector((0, 0, 0.8)), w, 1.6)
    _dgz = bpy.context.evaluated_depsgraph_get()
    for k in range(26):
        t = rzz.random(); q = p0 + d * t + nn * rzz.choice((-1, 1)) * rzz.uniform(w / 2 - 1, w / 2 + 6)
        zq, sz = q.z - rzz.uniform(0, 2), (rzz.uniform(2, 6), rzz.uniform(2, 5), rzz.uniform(1, 4)); rzq = rzz.uniform(0, 3)
        hit_ = SCENE.ray_cast(_dgz, Vector((q.x, q.y, zq + 30)), Vector((0, 0, -1)), distance=60)
        if hit_[0] and hit_[1].z > zq + 3 and not hit_[4].name.startswith(("06 倒楼", "ZZ ")):     # 落点是楼顶（楼里）就不放
            continue
        if hit_[0] and hit_[1].z < zq - sz[2] / 2 - 0.3:                                   # 下面是空的：落到落点上
            zq = hit_[1].z + sz[2] / 2 - 0.3
        add_box(bRR, (q.x, q.y, zq), sz, rzq)
    for k in range(10):
        t = rzz.random(); q = p0 + d * t + nn * rzz.uniform(-w / 3, w / 3)
        add_box(bRR, (q.x, q.y, q.z + 0.1), (rzz.uniform(0.6, 1.4), rzz.uniform(0.6, 1.4), 0.3), rzz.uniform(0, 3))

# ------------------------------------------------------------------ L1
# 01：西端深色楼梯塔的地面出口（南面，桥下），往南清出一条巷子到战场
TXs, TYs, TWs = 150.0, -945.0 + 8 + 12, 24.0
add_box(bRK, (TXs + 4, TYs - TWs / 2 - 0.15, Z["L1"] + 3.5), (6, 0.5, 7))
del_islands(("01 桥下楼房", "L1_壳层西侧密集住宅"), [(TXs - 6, TYs - TWs / 2 - 1), (TXs + 16, TYs - TWs / 2 - 1), (TXs + 22, -1012), (TXs - 2, -1012)])
# 01：东侧“越过斜坡”的坡道脚：原坡道下端比地面高 2.5 m，补一段楔形接地
ramp((1013, -962.6, Z["L1"] + 0.05), (1000, -960, Z["L1"] + 2.5), w=18, rails=False)
# 04：台地东缘的坡道（台地 42 m 高，四周没有别的上下的路）
ramp((-292, -1040, Z["L1"] + 0.1), (-446, -1040, Z["L1"] + 42.0), w=10)
# 01：东门口没有实心门块，坡道顶和门槛之间空着 5 m，补一块门槛板
add_box(bRC, (902.5, -940.0, Z["L1"] + 30.5), (8, 16, 1.0))
# 05：下池台阶的第一级离池沿还有 2 m 空当（掉下去就是 4.5 m 深的池子），补一块平台
add_box(bRC, (-242.0, -835.0, Z["L1"] - 0.4), (4.4, 14, 0.8))
# 06：倒楼两端的瓦砾坡（东：从地面爬上倒楼的背面；西：从倒楼顶端下到西岸地面）
_l = [(-536, -934), (-584, -975)]; _n = Vector((32, -38)).normalized() * 7                # 东坡：从台地西北角外的空地斜着爬上倒楼背（台地是实心的，不能从东边上）
del_islands(("06 瓦砾与护栏",), [(_l[0][0] + _n.x, _l[0][1] + _n.y), (_l[1][0] + _n.x, _l[1][1] + _n.y), (_l[1][0] - _n.x, _l[1][1] - _n.y), (_l[0][0] - _n.x, _l[0][1] - _n.y)], zmax=Z["L1"] + 16)
rubble_ramp((-540, -940, Z["L1"]), (-578.5, -972.5, Z["L1"] + 17.7))
rubble_ramp((-646.2, -971.8, Z["L1"] + 15.7), (-691.0, -968.4, Z["L1"]))

def flush(lid):
    """把当前这批构件建成该层的物体，然后换一批新的 bmesh"""
    global bRC, bRS, bRR, bRK
    mk("ZZ %s 动线坡道与桥" % lid, bRC, lc(lid, "精修"), COL["concrete"]); mk("ZZ %s 动线栏杆" % lid, bRS, lc(lid, "精修"), COL["steel"])
    mk("ZZ %s 动线瓦砾坡" % lid, bRR, lc(lid, "精修"), COL["rubble"]); mk("ZZ %s 动线门洞" % lid, bRK, lc(lid, "精修"), COL["black"])
    bRC, bRS, bRR, bRK = (bmesh.new() for _ in range(4))
flush("L1")
# ------------------------------------------------------------------ L2
# 寺院 → 11：L2 明渠（两道 3 m 高的渠墙）上没有桥，补一座跨渠小桥（两端短坡）
Z2_ = Z["L2"]
ramp((-366, -440, Z2_ + 0.05), (-352, -440, Z2_ + 3.4), w=8)
ramp((-352, -440, Z2_ + 3.4), (-314, -440, Z2_ + 3.4), w=8, cols=100)                  # 明渠（s86）从桥下 x=-333.5 穿过，中间不立墩
ramp((-314, -440, Z2_ + 3.4), (-300, -440, Z2_ + 0.05), w=8)
# 联络塔03 塔顶平台（多边形，边上是弦）和拱券高架路起点之间有 1.6 m 的空当，补一块搭板
add_box(bRC, (-800, -650.5, Z2_ + 23.5), (11, 5, 1.0))
# 寺院：高架路从西墙的门接进来（L2+24），里面没有楼面（门里直接是 24 m 落差）。补一圈沿西墙、南墙的楼廊 + 沿南墙下到大厅的楼梯。
TXt, TYt, _ = P(10); HWt, WTt = 55.0, 3.0; DZt = Z2_ + 24
xw = TXt - HWt + WTt / 2 + 0.6                                                           # 内衬里侧
add_box(bRC, (xw + 2.2, (TYt + 6 + TYt - HWt + 6.5) / 2, DZt - 0.5), (4.4, (TYt + 6) - (TYt - HWt + 6.5), 1.0))   # 西墙楼廊
# 沿南墙的楼梯（0.75 m 一级）和西南角平台车过不去，删掉，换成人车共用的两折坡道：
#   西门进来右转上第一折（沿楼廊东侧向南，374 → 364.4，约 14°），南端 18×12.5 m 的平台调头，第二折向北下到大厅（364.4 → 350.9，约 20°）。
del_islands(("10 石像",), [(xw, TYt - HWt + 1), (xw + 24, TYt - HWt + 1), (xw + 24, TYt + 9), (xw, TYt + 9)])
_x1, _x2 = xw + 4.4 + 3.0, xw + 4.4 + 15.0                                               # 两折坡道的中线
_yN, _yS = TYt - 2.0, TYt - 40.0
ramp((_x1, _yN, DZt), (_x1, _yS, DZt - 9.6), w=6, cols=12)
add_box(bRC, ((_x1 + _x2) / 2, (_yS + TYt - HWt + 2.2) / 2, DZt - 9.6 - 0.5), (18, _yS - (TYt - HWt + 2.2), 1.0))   # 调头平台
for (cx_, cy_) in ((_x1 - 2, _yS - 4), (_x2 + 2, _yS - 4), (_x1 - 2, TYt - HWt + 4), (_x2 + 2, TYt - HWt + 4)):
    add_beam(bRC, (cx_, cy_, Z2_ + 0.9), (cx_, cy_, DZt - 10.6), 0.9)
def _hand(a_, b_):
    """扶手连同立柱（每 2.5 m 一根，落到 1.1 m 下面的楼面）"""
    a_, b_ = Vector(a_), Vector(b_); add_beam(bRS, a_, b_, 0.08)
    m_ = max(1, int((b_ - a_).length / 2.5))
    for k in range(m_ + 1):
        q = a_.lerp(b_, k / m_); add_beam(bRS, q - Vector((0, 0, 1.15)), q, 0.06)
_hand((_x1 - 3, TYt - HWt + 2.4, DZt - 8.5), (_x2 + 3, TYt - HWt + 2.4, DZt - 8.5))   # 平台外沿扶手
ramp((_x2, _yS, DZt - 9.6), (_x2, _yN, Z2_ + 0.9), w=6, cols=12)
_hand((xw + 4.3, TYt - 6, DZt + 1.1), (xw + 4.3, TYt - HWt + 6.5, DZt + 1.1))   # 楼廊东沿扶手（门口一段留空，车从这里拐上坡道）
_hand((xw + 4.3, TYt + 6, DZt + 1.1), (xw + 4.3, TYt + 2, DZt + 1.1))
flush("L2")

# ------------------------------------------------------------------ 履带摩托通行标准下的小修补（spec route_fixes_r17）
def _lid_of(z):
    return max((l for l in Z if l not in ("TOP",) and Z[l] <= z + 2), key=lambda l: Z[l])
_FX = S.get("route_fixes_r17", {})
for lid_ in ("L1", "L2", "L3", "L4"):
    for wd in _FX.get("wedge", []):
        if _lid_of(wd["p_low"][2]) == lid_:
            pl, ph = Vector(wd["p_low"]), Vector(wd["p_high"]); dh = (ph - pl); dh.z = 0; dh.normalize()
            ramp(pl, ph + dh * 0.6, w=wd["w"], rails=False, cols=100)                    # 高端多伸 0.6 m 搭在上面
    for pt in _FX.get("plate", []):
        if _lid_of(pt["top"]) == lid_:
            add_box(bRC, (pt["c"][0], pt["c"][1], pt["top"] - 0.5), (pt["size"][0], pt["size"][1], 1.0), pt["rz"])
    mk("ZZ %s r17 车辆搭板" % lid_, bRC, lc(lid_, "精修"), COL["concrete"]); bRS.free(); bRR.free(); bRK.free()
    bRC, bRS, bRR, bRK = (bmesh.new() for _ in range(4))

if "_tw_clear" in globals():                                          # 倒下的 2 号基干塔上段，再清一遍 sZU–sZY 后建的构件
    print("   ZZ: fallen trunk re-clear", _tw_clear())
RES.hide_viewport = False                                            # 恢复预留线框的视口显示（构建期间为了射线判断隐藏了，见 s00_util）
