# -*- coding: utf-8 -*-
# 路线两侧的地面杂物：跟随主角的镜头里，路两旁大片空平地像桌面。
# 沿 spec 路线每 12 m 取一个点，用一个大尺度噪声决定这一段“有东西”还是“留白”（适度留白：大段空着，局部成簇）；
# 杂物放在路两侧 4–35 m：积雪堆、瓦砾堆、油桶、木箱、歪倒的杆子和牌子、检查井盖、楼板分缝、路缘石。
# 落点用射线找同一层的地面（不放到屋顶或别的层上）；落在任何截图机位画面里（视锥内且没被挡住）的不放；顶层保持空。
# 独立 rng（hrng / random.Random），不影响布局。文件名 sZY 排在 sZZ（动线修补）之前。
COL.setdefault("crate", (0.55, 0.46, 0.33, 1)); COL.setdefault("rubble", (0.62, 0.60, 0.57, 1))
_rdN = VNoise(380, 1901); _rdN2 = VNoise(90, 1902)
_dgr = bpy.context.evaluated_depsgraph_get()
_SHOTS = []
for c in S["cameras"]["list"]:
    o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
    _SHOTS.append((o, f, r_, u_, 18.0 / c["lens"] * 1.08))
def _in_shot(q):
    for (o, f, r_, u_, tx) in _SHOTS:
        v = q - o; d = v.dot(f)
        if d > 0.5 and d < 2500 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < tx * 0.5625:
            hit = SCENE.ray_cast(_dgr, o, v.normalized(), distance=v.length - 1.0)[0]
            if not hit:
                return True
    return False
def _floor(x, y, zr):
    hit, loc, nor, i_, ob_, mw_ = SCENE.ray_cast(_dgr, Vector((x, y, zr + 20)), Vector((0, 0, -1)), distance=26)
    if hit and abs(nor.z) > 0.7 and abs(loc.z - zr) < 2.5:
        return loc.z
    return None
_bd = {k: bmesh.new() for k in ("snow", "rubble", "steel", "crate", "black", "concrete")}
def _rubble_pile(rr, x, y, z, s):
    for k in range(rr.randint(3, 7)):
        add_box(_bd["rubble"], (x + rr.uniform(-s, s), y + rr.uniform(-s, s), z + rr.uniform(0.1, 0.6)),
                (rr.uniform(0.5, 2.2) * s / 2, rr.uniform(0.4, 1.8) * s / 2, rr.uniform(0.3, 1.2)), rr.uniform(0, 3))
    if rr.random() < 0.5:
        add_beam(_bd["steel"], (x, y, z + 0.4), (x + rr.uniform(-2, 2), y + rr.uniform(-2, 2), z + rr.uniform(1, 2.5)), 0.08)
    add_sphere(_bd["snow"], (x, y, z - 0.3), s * 0.9, 0.3)
def _item(rr, lid, x, y, z, side_dir, fwd):
    snowy = lid in ("L4", "L5", "L5U")
    rz = math.atan2(fwd.y, fwd.x)
    kinds = ["rubble", "wall", "slab", "barrier", "fence", "wreck", "hedgehog", "barrel", "crate", "pole", "crack", "curb", "drift"]
    wts = [16, 12, 9, 7, 6, 4, 4, 6, 6, 7, 9, 6, (10 if snowy else 4)]
    k_ = rr.choices(kinds, wts)[0]
    if k_ == "rubble":                                                   # 瓦砾堆（大小不一）
        _rubble_pile(rr, x, y, z, rr.uniform(2, 5.5))
    elif k_ == "wall":                                                   # 断开的矮墙：顶部参差，墙脚碎块
        L_ = rr.uniform(4, 12); h_ = rr.uniform(1.2, 3.2); a_ = rz + rr.uniform(-0.5, 0.5)
        dv = Vector((math.cos(a_), math.sin(a_))); n_ = max(2, int(L_ // 1.5))
        for j in range(n_):
            q = Vector((x, y)) + dv * (-L_ / 2 + (j + 0.5) * L_ / n_); hh = h_ * rr.uniform(0.4, 1.0)
            add_box(_bd["concrete"], (q.x, q.y, z + hh / 2), (L_ / n_ + 0.02, 0.35, hh), a_)
        for j in range(4):
            add_box(_bd["rubble"], (x + rr.uniform(-L_ / 2, L_ / 2) * dv.x + rr.uniform(-1.5, 1.5), y + rr.uniform(-L_ / 2, L_ / 2) * dv.y + rr.uniform(-1.5, 1.5), z + 0.25),
                    (rr.uniform(0.4, 1.2), rr.uniform(0.3, 0.9), rr.uniform(0.3, 0.6)), rr.uniform(0, 3))
    elif k_ == "slab":                                                   # 倾倒的板块：一边着地，一边搭在碎块上，露钢筋
        L_, W_ = rr.uniform(4, 9), rr.uniform(3, 6); a_ = rr.uniform(0, 6.28); dv = Vector((math.cos(a_), math.sin(a_)))
        p0 = Vector((x, y, z + 0.2)) - dv.to_3d() * L_ / 2; p1 = Vector((x, y, z + rr.uniform(1.2, 3.0))) + dv.to_3d() * L_ / 2
        add_beam(_bd["concrete"], p0, p1, W_, 0.4)
        add_box(_bd["rubble"], (p1.x, p1.y, z + (p1.z - z) / 2 - 0.2), (1.4, 1.4, p1.z - z), rr.uniform(0, 3))
        for j in range(4):
            q = p1 + Vector((rr.uniform(-W_ / 2, W_ / 2), rr.uniform(-W_ / 2, W_ / 2), 0))
            add_beam(_bd["steel"], q, q + dv.to_3d() * rr.uniform(0.8, 2.0) + Vector((0, 0, rr.uniform(-0.6, 0.4))), 0.06)
    elif k_ == "barrier":                                                # 一排混凝土路障（有的歪了）
        n_ = rr.randint(3, 7); a_ = rz + rr.uniform(-0.3, 0.3); dv = Vector((math.cos(a_), math.sin(a_)))
        for j in range(n_):
            if rr.random() < 0.15:
                continue
            q = Vector((x, y)) + dv * (j - n_ / 2) * 2.2
            add_box(_bd["concrete"], (q.x, q.y, z + 0.5), (2.0, 0.6, 1.0), a_ + rr.uniform(-0.25, 0.25))
            add_box(_bd["concrete"], (q.x, q.y, z + 0.1), (2.0, 0.9, 0.2), a_)
    elif k_ == "fence":                                                  # 破栏杆：几根桩 + 横杆，个别倒了
        n_ = rr.randint(4, 9); a_ = rz + rr.uniform(-0.2, 0.2); dv = Vector((math.cos(a_), math.sin(a_))); prev = None
        for j in range(n_):
            q = Vector((x, y)) + dv * (j - n_ / 2) * 2.5
            if rr.random() < 0.2:
                add_beam(_bd["steel"], (q.x, q.y, z + 0.05), (q.x + rr.uniform(-1.2, 1.2), q.y + rr.uniform(-1.2, 1.2), z + 0.1), 0.06); prev = None; continue
            add_beam(_bd["steel"], (q.x, q.y, z), (q.x, q.y, z + 1.2), 0.07)
            if prev is not None:
                add_beam(_bd["steel"], (prev.x, prev.y, z + 1.1), (q.x, q.y, z + 1.1), 0.05); add_beam(_bd["steel"], (prev.x, prev.y, z + 0.6), (q.x, q.y, z + 0.6), 0.04)
            prev = q
    elif k_ == "wreck":                                                  # 小型车辆残骸（车身 + 驾驶室，掉了一个轮子，略歪）
        a_ = rr.uniform(0, 6.28); cs_, sn_ = math.cos(a_), math.sin(a_)
        add_box(_bd["steel"], (x, y, z + 0.9), (4.2, 1.8, 1.0), a_); add_box(_bd["steel"], (x + 0.9 * cs_, y + 0.9 * sn_, z + 1.8), (1.8, 1.7, 0.9), a_)
        for (u, v) in ((1.3, 0.95), (-1.3, 0.95), (1.3, -0.95), (-1.3, -0.95)):
            if rr.random() < 0.25:
                continue
            q = (x + u * cs_ - v * sn_, y + u * sn_ + v * cs_)
            add_cyl(_bd["black"], (q[0] - 0.15 * sn_, q[1] + 0.15 * cs_, z + 0.4), (q[0] + 0.15 * sn_, q[1] - 0.15 * cs_, z + 0.4), 0.42, seg=10)
    elif k_ == "hedgehog":                                               # 反坦克三角桩（三根交叉的工字钢）
        for j in range(rr.randint(1, 3)):
            qx, qy = x + rr.uniform(-3, 3), y + rr.uniform(-3, 3); s2 = rr.uniform(0.8, 1.2)
            for (ax_, ay_) in ((1, 0), (0, 1), (0.7, -0.7)):
                add_beam(_bd["steel"], (qx - ax_ * 1.1 * s2, qy - ay_ * 1.1 * s2, z + 0.05), (qx + ax_ * 1.1 * s2, qy + ay_ * 1.1 * s2, z + 1.6 * s2), 0.18)
    elif k_ == "barrel":                                                 # 油桶（立着 / 倒着）
        for j in range(rr.randint(2, 5)):
            qx, qy = x + rr.uniform(-1.8, 1.8), y + rr.uniform(-1.8, 1.8)
            if rr.random() < 0.65:
                add_cyl(_bd["steel"], (qx, qy, z), (qx, qy, z + 0.9), 0.3, seg=10)
            else:
                a_ = rr.uniform(0, 6.28); add_cyl(_bd["steel"], (qx, qy, z + 0.3), (qx + math.cos(a_) * 0.9, qy + math.sin(a_) * 0.9, z + 0.3), 0.3, seg=10)
    elif k_ == "crate":                                                  # 木箱堆
        for j in range(rr.randint(2, 5)):
            sz = rr.uniform(0.7, 1.4); add_box(_bd["crate"], (x + rr.uniform(-1.5, 1.5), y + rr.uniform(-1.5, 1.5), z + sz / 2 + (j // 3) * sz), (sz, sz * rr.uniform(0.8, 1.3), sz), rr.uniform(0, 1.5))
    elif k_ == "pole":                                                   # 歪倒的杆子 + 牌子
        h_ = rr.uniform(3.5, 8); tl = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0)) * rr.uniform(0, 2.2)
        top = Vector((x, y, z + h_)) + tl
        add_beam(_bd["steel"], (x, y, z), top, 0.2)
        if rr.random() < 0.7:
            add_box(_bd["steel"], (top.x, top.y, top.z - 0.7), (rr.uniform(1.0, 2.2), 0.08, rr.uniform(0.7, 1.3)), rz + rr.uniform(-0.4, 0.4))
    elif k_ == "crack":                                                  # 地面裂缝（贴地的折线，暗）
        q = Vector((x, y)); a_ = rr.uniform(0, 6.28)
        for j in range(rr.randint(4, 9)):
            a_ += rr.uniform(-0.7, 0.7); q2 = q + Vector((math.cos(a_), math.sin(a_))) * rr.uniform(1.5, 4)
            add_beam(_bd["black"], (q.x, q.y, z + 0.015), (q2.x, q2.y, z + 0.015), rr.uniform(0.08, 0.22), 0.03); q = q2
    elif k_ == "curb":                                                   # 路缘石 / 楼板分缝
        L_ = rr.uniform(8, 20); q0 = Vector((x, y)) - fwd * L_ / 2; q1 = Vector((x, y)) + fwd * L_ / 2
        if rr.random() < 0.5:
            add_beam(_bd["concrete"], (q0.x, q0.y, z + 0.15), (q1.x, q1.y, z + 0.15), 0.4, 0.3)
        else:
            add_beam(_bd["black"], (q0.x, q0.y, z + 0.01), (q1.x, q1.y, z + 0.01), 0.15, 0.04)
    else:                                                                # 吹积的雪（只做形体，少量）
        for j in range(rr.randint(1, 3)):
            q = Vector((x, y)) + fwd * rr.uniform(-4, 4)
            add_sphere(_bd["snow"], (q.x, q.y, z - 0.4), rr.uniform(1.5, 3.5), rr.uniform(0.2, 0.35))
_n_ok = _n_shot = 0
for ri, r_ in enumerate(S["route"]):
    lid = r_["layer"]
    if lid in ("TOP",):
        continue
    pts = r_["pts"]; conn = set(r_.get("conn", []))
    acc = 0.0
    for si in range(len(pts) - 1):
        if si in conn or len(pts[si]) < 3:
            continue
        a, b = Vector(pts[si]), Vector(pts[si + 1]); seg_ = Vector((b.x - a.x, b.y - a.y)); L_ = seg_.length
        if L_ < 1e-6:
            continue
        fwd = seg_.normalized(); side = Vector((-fwd.y, fwd.x)); t = 0.0
        while t < L_:
            t += 12.0
            if t > L_:
                break
            P_ = a + (b - a) * (t / L_)
            dens = _rdN(P_.x, P_.y) * 0.7 + _rdN2(P_.x, P_.y) * 0.3
            rr = glt_detail.hrng(P_.x, P_.y, 1903)
            if dens < 0.42:                                                   # 留白：这一段路边空着
                continue
            for k in range(1 + int((dens - 0.42) * 9 * rr.random())):
                s_ = rr.choice((-1, 1)); off = rr.uniform(4.0, 40.0)
                q = Vector((P_.x, P_.y)) + side * s_ * off + fwd * rr.uniform(-6, 6)
                if any(pip(q.x, q.y, k_) for k_ in globals().get("DR_KEEP", [])):          # 避开排水链
                    continue
                if any(seg_dist(q.x, q.y, pa[:2], pb[:2]) < 4.0 for pa, pb in zip(pts, pts[1:]) if len(pa) > 2 and len(pb) > 2 and abs(pa[2] - P_.z) < 6):   # 路线折返处，离另一折太近的不放
                    continue
                zf = _floor(q.x, q.y, P_.z)
                if zf is None:
                    continue
                _zc = [_floor(q.x + dx_, q.y + dy_, P_.z) for dx_, dy_ in ((5, 0), (-5, 0), (0, 5), (0, -5), (3.5, 3.5), (-3.5, -3.5))]
                if any(z_ is None or abs(z_ - zf) > 0.3 for z_ in _zc):                 # 周围 5 m 内要是同一块平地（不压到墙脚、楼里）
                    continue
                if _in_shot(Vector((q.x, q.y, zf + 0.8))):
                    _n_shot += 1; continue
                _item(rr, lid, q.x, q.y, zf, side * s_, fwd); _n_ok += 1
# 楼板分缝：路线 45 m 以内按 30 m 网格画浅缝（随机缺三成），给大平面一点尺度感
COL.setdefault("joint", (0.56, 0.56, 0.55, 1)); _bj = bmesh.new(); _done = set(); _nj = 0
for r_ in S["route"]:
    lid = r_["layer"]
    if lid in ("TOP",):
        continue
    for p_ in r_["pts"][::2]:
        if len(p_) < 3:
            continue
        gx0, gy0 = int(p_[0] // 30), int(p_[1] // 30)
        for gx in range(gx0 - 2, gx0 + 3):
            for gy in range(gy0 - 2, gy0 + 3):
                for (ax_, ay_) in ((1, 0), (0, 1)):
                    key = (lid, gx, gy, ax_)
                    if key in _done:
                        continue
                    _done.add(key)
                    x0, y0 = gx * 30.0, gy * 30.0; x1, y1 = x0 + 30 * ax_, y0 + 30 * ay_
                    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                    if (mx - p_[0]) ** 2 + (my - p_[1]) ** 2 > 45 ** 2 or glt_detail.hrng(mx, my, 1904 + ax_).random() < 0.3:
                        continue
                    zs = [_floor(x0, y0, p_[2]), _floor(mx, my, p_[2]), _floor(x1, y1, p_[2])]
                    if None in zs or max(zs) - min(zs) > 0.2 or _in_shot(Vector((mx, my, zs[1] + 0.3))):
                        continue
                    add_beam(_bj, (x0, y0, zs[1] + 0.012), (x1, y1, zs[1] + 0.012), 0.14, 0.02); _nj += 1
print("路边杂物：%d 处（%d 处在截图画面里，没放）；楼板分缝 %d 段" % (_n_ok, _n_shot, _nj))
_cD = coll("88 路边杂物 Route dressing")
mk("路边 积雪堆", _bd["snow"], _cD, COL["snow"]); mk("路边 瓦砾", _bd["rubble"], _cD, COL["rubble"])
mk("路边 油桶与杆子", _bd["steel"], _cD, COL["steel"]); mk("路边 木箱", _bd["crate"], _cD, COL["crate"])
mk("路边 井盖与裂缝", _bd["black"], _cD, COL["black"]); mk("路边 路缘石与矮墙", _bd["concrete"], _cD, COL["concrete"]); mk("路边 楼板分缝", _bj, _cD, COL["joint"])
