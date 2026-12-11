# -*- coding: utf-8 -*-
# 承重的最小修改（“看起来合理即可，不按真实受力，也不要粗到难看”）。A（按荷载适度加粗柱子）在主脚本里。
#   B 转换桁架：上层柱子落在下层楼板中间、正下方没有支撑时，在下层楼板底面、柱脚正下方朝两个最近的下层支撑各架一榀桁架（V 字形），
#     高度和原有桁架层一样（藏在桁架层里，不往下挂），弦杆粗一些，读作“对不齐的地方有转换桁架”；
#   C 长悬挑补撑：外缘离最近支撑超过 1.5 倍柱距的地方，挑最严重的 10 段：下面有楼板的加边柱，没有的从最近的柱身斜撑到板边；
#   D L1 基础：每根 L1 柱脚一块半埋的承台；上层叠得最高的中心区下方 7 道基础墙柱（避开截图画面）。
# 截图画面里看得见的构件不放。坐标哈希随机，不影响布局。文件名 sZU 排在 sZW（柱子破损）之前。
_dgu = bpy.context.evaluated_depsgraph_get()
_SHu = []
for c in S["cameras"]["list"]:
    o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
    _SHu.append((o, f, r_, u_, 18.0 / c["lens"] * 1.12))
def _seen_u(q, pad=0.0):
    for (o, f, r_, u_, tx) in _SHu:
        v = q - o; d = v.dot(f)
        if 0.5 < d < 3000 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < tx * 0.5625:
            qq = q - v.normalized() * pad; vv = qq - o
            if not SCENE.ray_cast(_dgu, o, vv.normalized(), distance=max(0.1, vv.length - 0.5))[0]:
                return True
    return False
_LIDS = [L["id"] for L in PLATES]
def _supports(lid):
    s = [(px, py, w / 2) for (l_, px, py, zb, tp, w) in PILLARS_LOG if l_ == lid]
    for (x, y) in TR["pos"]:
        if Z[lid] < TR["z_top"] and on_plate(x, y, lid):
            s.append((x, y, TOWER_HALF))
    for t in CT:
        if lid in (t["from"], t["to"]):
            s.append((t["pos"][0], t["pos"][1], t["r"]))
    return s
_SUP = {lid: _supports(lid) for lid in _LIDS}
bU, bUs = bmesh.new(), bmesh.new()                                     # 混凝土（承台、墙柱、边柱）/ 钢（桁架、斜撑）
_nu = {"B": 0, "B_seen": 0, "C": 0, "D_foot": 0, "D_wall": 0}
def _truss(p0, p1, ztop, depth, rr):
    """Warren 桁架：上下弦 + 斜腹杆"""
    zb_ = ztop - depth
    add_beam(bUs, (p0.x, p0.y, ztop - 1.2), (p1.x, p1.y, ztop - 1.2), 2.4, 2.4)
    add_beam(bUs, (p0.x, p0.y, zb_ + 1.2), (p1.x, p1.y, zb_ + 1.2), 2.4, 2.4)
    L_ = (p1 - p0).length; n_ = max(2, int(L_ // 14))
    for k in range(n_):
        a = p0 + (p1 - p0) * (k / n_); b = p0 + (p1 - p0) * ((k + 1) / n_)
        za, zb2 = (ztop - 1.2, zb_ + 1.2) if k % 2 == 0 else (zb_ + 1.2, ztop - 1.2)
        add_beam(bUs, (a.x, a.y, za), (b.x, b.y, zb2), 1.0)
        add_beam(bUs, (a.x, a.y, ztop - 1.2), (a.x, a.y, zb_ + 1.2), 0.8)
# ---------------------------------------------------------------- B
for (lid, px, py, zb, tp, w) in PILLARS_LOG:
    lo = [l for l in _LIDS if abs(Z[l] - zb) < 1.0]
    if not lo:
        continue
    lo = lo[0]; sup = _SUP[lo]
    if any(math.hypot(px - sx, py - sy) < 25 + sr for (sx, sy, sr) in sup):
        continue
    near = sorted(sup, key=lambda s_: math.hypot(px - s_[0], py - s_[1]))[:6]
    if not near:
        continue
    pick = [near[0]]
    d0 = Vector((near[0][0] - px, near[0][1] - py)).normalized()
    for s_ in near[1:]:
        if Vector((s_[0] - px, s_[1] - py)).normalized().dot(d0) < 0.3:       # 第二个支撑尽量在另一侧
            pick.append(s_); break
    t_, tr_ = THICK[lo]; ztop = Z[lo] - t_
    P0 = Vector((px, py))
    for (sx, sy, sr) in pick:
        P1 = Vector((sx, sy)); dv = (P1 - P0).normalized(); P1 = P1 - dv * sr
        if (P1 - P0).length > 260:
            continue
        mid = (P0 + P1) / 2
        if _seen_u(Vector((mid.x, mid.y, ztop - tr_ / 2)), pad=3) or _seen_u(Vector((px, py, ztop - tr_ / 2)), pad=3):
            _nu["B_seen"] += 1; continue
        _truss(P0, P1, ztop, tr_, glt_detail.hrng(px, py, 1908)); _nu["B"] += 1
    add_box(bUs, (px, py, ztop - 1.5), (w * 1.4, w * 1.4, 3.0))           # 柱脚下的转换节点板
# ---------------------------------------------------------------- C
SPCu = {"L1": 170, "L2": 210, "L3": 230, "L4": 200, "L5": 220, "L5U": 120, "TOP": 120}
cand = []
for L in PLATES:
    lid = L["id"]
    if lid == "TOP":
        continue
    ol = L.get("outline_r", L["poly"]); sup = _SUP[lid]
    for i in range(len(ol)):
        a, b = Vector(ol[i]), Vector(ol[(i + 1) % len(ol)]); n_ = max(1, int((b - a).length // 20))
        for k in range(n_):
            q = a + (b - a) * (k / n_)
            d = min((math.hypot(q.x - sx, q.y - sy) - sr for (sx, sy, sr) in sup), default=1e9)
            if d > 1.5 * SPCu[lid]:
                inw = Vector((-(b - a).y, (b - a).x)).normalized()
                if not on_plate(q.x + inw.x * 10, q.y + inw.y * 10, lid):
                    inw = -inw
                cand.append((d, lid, q, inw))
cand.sort(key=lambda c_: -c_[0]); chosen = []
for (d, lid, q, inw) in cand:
    if len(chosen) >= 10:
        break
    if any((q - q2).length < 250 for (_d, _l, q2, _i) in chosen):
        continue
    t_, tr_ = THICK[lid]; zbt = Z[lid] - t_ - tr_
    qq = q + inw * 8
    if _seen_u(Vector((qq.x, qq.y, zbt - 20)), pad=4):
        continue
    zs = surface_below(qq.x, qq.y, Z[lid])
    tang = Vector((inw.y, -inw.x))
    if any(_seen_u(Vector((c_.x, c_.y, max(zs, zbt - 260) + (zbt - max(zs, zbt - 260)) * f_)), pad=1.0)
           for c_ in (qq + tang * 8, qq - tang * 8, qq) for f_ in (0.05, 0.3, 0.55, 0.8, 1.0)):
        continue                                                        # 整根边柱 / 斜撑沿高度都查一遍
    if zs > -5 and zbt - zs < 260:                                     # 下面有楼板 / 地面：两根边柱
        for s_ in (-8, 8):
            c_ = qq + tang * s_
            pillar(bU, c_.x, c_.y, surface_below(c_.x, c_.y, Z[lid]), zbt + 10, 12)
    else:                                                              # 没有：从最近的本层柱身斜撑到板边
        ps = min(((px, py, zb, tp) for (l_, px, py, zb, tp, w) in PILLARS_LOG if l_ == lid), key=lambda p_: math.hypot(p_[0] - qq.x, p_[1] - qq.y), default=None)
        if ps is None:
            continue
        for s_ in (-6, 6):
            c_ = qq + tang * s_
            add_beam(bUs, (ps[0], ps[1], ps[2] + (ps[3] - ps[2]) * 0.45), (c_.x, c_.y, zbt), 1.6, 1.6)
    chosen.append((d, lid, q, inw)); _nu["C"] += 1
# ---------------------------------------------------------------- D
for (lid, px, py, zb, tp, w) in PILLARS_LOG:
    if lid != "L1":
        continue
    rr = glt_detail.hrng(px, py, 1909)
    add_box(bU, (px, py, zb + 0.5), (w * 2.0, w * 2.0, 4.0), rr.uniform(-0.05, 0.05))   # 半埋的承台：大部分在沙里，露 2–3 m
    _nu["D_foot"] += 1
core = sorted(((sum(1 for l2 in _LIDS if Z[l2] > Z["L1"] and on_plate(px, py, l2)), px, py, zb, tp, w) for (lid, px, py, zb, tp, w) in PILLARS_LOG if lid == "L1"), reverse=True)
walls = []
for (n_up, px, py, zb, tp, w) in core:
    if len(walls) >= 7 or n_up < 3:
        break
    if any(math.hypot(px - x2, py - y2) < 300 for (x2, y2) in walls):
        continue
    rr = glt_detail.hrng(px, py, 1910); ax_ = rr.choice(((1, 0), (0, 1))); L_ = rr.uniform(40, 60)
    zt_ = Z["L1"] - THICK["L1"][0] - THICK["L1"][1]
    if _seen_u(Vector((px, py, (zb + zt_) / 2)), pad=L_ / 2):
        continue
    add_box(bU, (px, py, (zb + zt_) / 2), (L_ if ax_[0] else 7, 7 if ax_[0] else L_, zt_ - zb))
    for s_ in (-1, 1):                                                 # 墙上的几道检修门洞（暗）用承台色压一道勒脚
        add_box(bU, (px + s_ * ax_[0] * (L_ / 2 - 3), py + s_ * ax_[1] * (L_ / 2 - 3), zb + 2), (6 if ax_[0] else 9, 9 if ax_[0] else 6, 4))
    walls.append((px, py)); _nu["D_wall"] += 1
print("承重修改：转换桁架 %d 榀（截图里跳过 %d），长悬挑补撑 %d 处，L1 承台 %d 个，基础墙柱 %d 道" % (_nu["B"], _nu["B_seen"], _nu["C"], _nu["D_foot"], _nu["D_wall"]))
mk("ZU 承台与墙柱", bU, lc("L1", "支柱"), COL["pillar"]); mk("ZU 转换桁架与斜撑", bUs, lc("L1", "桁架"), COL["truss"])
