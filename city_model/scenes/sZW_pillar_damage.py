# -*- coding: utf-8 -*-
# 支撑柱和联络塔的破损。
# 柱子：约 28% 做破损，只挑“断了也不会让上层悬空”的——同层 1.6 倍柱距内至少还有 3 根别的柱子；截图画面里看得见的不动。
#   四种：开裂掉角（柱身不动，加破口、钢筋、碎块）/ 整根倾斜（顶端仍顶着楼板，柱脚挪开、压碎）/ 中段折断（下半截残桩 + 上半截挂在楼板下，
#   中间露钢筋，断块倒在地上）/ 弯折（中段一个膝盖般的错位）。后三种先删掉原柱（按连通块），再按方柱重建。
# 联络塔：01、02、04、05、06 里挑截图看不到的最多 3 座（03 电梯、07/08 动线、09 已是断塔，不碰），加外壳破洞、露出内部骨架的缺口、断顶和塔脚碎块。
# 主脚本只记录柱子参数（PILLARS_LOG），这里全部用坐标哈希，不影响布局。文件名 sZW 排在 sZX/sZY/sZZ 之前。
_dgp = bpy.context.evaluated_depsgraph_get()
_SH = []
for c in S["cameras"]["list"]:
    o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
    _SH.append((o, f, r_, u_, 18.0 / c["lens"] * 1.12))
def _seen(q, pad=0.0):
    """q 在某个截图机位画面里、而且没被挡住（pad：往镜头方向挪一点，免得射线先打到物体自己）"""
    for (o, f, r_, u_, tx) in _SH:
        v = q - o; d = v.dot(f)
        if 0.5 < d < 3000 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < tx * 0.5625:
            qq = q - v.normalized() * pad; vv = qq - o
            if not SCENE.ray_cast(_dgp, o, vv.normalized(), distance=max(0.1, vv.length - 0.5))[0]:
                return True
    return False
_RPTS = {}
for _r in S["route"]:
    for _p in _r["pts"]:
        _RPTS.setdefault((int(_p[0] // 50), int(_p[1] // 50)), []).append(_p)
def _near_route(x, y, d=8.0):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for p_ in _RPTS.get((int(x // 50) + dx, int(y // 50) + dy), ()):
                if (p_[0] - x) ** 2 + (p_[1] - y) ** 2 < d * d:
                    return True
    return False
SPC = {"L1": 170, "L2": 210, "L3": 230, "L4": 200, "L5": 220, "L5U": 120}
_byl = {}
for (lid, px, py, zb, tp, w) in PILLARS_LOG:
    _byl.setdefault(lid, []).append((px, py, zb, tp, w))
bPd, bPk, bPr = bmesh.new(), bmesh.new(), bmesh.new()                 # 重建的柱 + 碎块 / 破口（暗）/ 钢筋
_kill = {}                                                             # 物体名 -> [(x, y, r, z0, z1)]
_cnt = {"crack": 0, "lean": 0, "break": 0, "buckle": 0, "seen": 0, "noredund": 0, "fallback": 0, "chunk_skip": 0}
_OKP = ("楼板", "桁架", "底部管线", "边缘", "垂挂", "碎片", "支柱", "Pillars", "Plate", "Truss", "沙地", "海 Sea", "ZU ", "ZW ", "路线", "标签")
def _hits_other(p0, p1, r):
    """p0→p1 的轴线以及离轴 r 的四条平行线上，有没有打到楼板 / 柱子以外的东西"""
    d = p1 - p0; L_ = d.length
    if L_ < 0.1:
        return False
    dn = d.normalized(); s1 = dn.cross(Vector((0, 0, 1))).normalized(); s2 = dn.cross(s1).normalized()
    for off in (Vector((0, 0, 0)), s1 * r, -s1 * r, s2 * r, -s2 * r):
        h = SCENE.ray_cast(_dgp, p0 + off, dn, distance=L_)
        if h[0] and not any(k in h[4].name for k in _OKP):
            return True
    return False
def _blocked(px, py, zb, tp, w, dv, shift):
    """倾斜 / 弯折后的柱子会不会碰到别的东西：柱脚挪开 shift 后的新柱轴（下半段）"""
    b2 = Vector((px, py, zb + 4)) + dv * shift
    return _hits_other(b2, Vector((px, py, zb + (tp - zb) * 0.6)), w * 0.45)
def _rebar(p, d, n=5, rr=None):
    for k in range(n):
        q = p + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0)) * 0.4 * d
        add_beam(bPr, q, q + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(0.4, 1.0) * (1 if d > 0 else -1))) * rr.uniform(1, 3), 0.1)
def _jag(cx, cy, z, w, up, rr):
    """断口：几块参差的混凝土块"""
    for k in range(rr.randint(2, 4)):
        h_ = rr.uniform(0.6, 2.4)
        add_box(bPd, (cx + rr.uniform(-w, w) * 0.25, cy + rr.uniform(-w, w) * 0.25, z + (h_ / 2 if up else -h_ / 2)), (w * rr.uniform(0.3, 0.6), w * rr.uniform(0.3, 0.6), h_), rr.uniform(0, 1.5))
for lid, L_ in _byl.items():
    sp = SPC.get(lid, 200)
    for (px, py, zb, tp, w) in L_:
        rr = glt_detail.hrng(px, py, 2201)
        if rr.random() > 0.28:
            continue
        nb_ = sum(1 for (qx, qy, *_r) in L_ if 1.0 < math.hypot(qx - px, qy - py) < 1.6 * sp)
        if nb_ < 3:
            _cnt["noredund"] += 1; continue
        H = tp - zb
        if any(_seen(Vector((px, py, zb + H * f_)), pad=w) for f_ in (0.05, 0.3, 0.55, 0.8, 0.97)):
            _cnt["seen"] += 1; continue
        kind = rr.choices(("crack", "lean", "break", "buckle"), (35, 22, 25, 18))[0]
        if kind != "crack" and _near_route(px, py, w + 10):
            kind = "crack"                                             # 动线旁边的只开裂，不倒不歪
        a_ = rr.uniform(0, 6.28); dv = Vector((math.cos(a_), math.sin(a_), 0))
        if kind in ("lean", "buckle") and _blocked(px, py, zb, tp, w, dv, 3.5):
            kind = "crack"; _cnt["fallback"] += 1                       # 新柱轴会碰到楼 / 墙 → 退回开裂（只查这些特殊柱子，直立的不查）
        if kind == "crack":
            for k in range(rr.randint(2, 5)):                          # 破口（暗）+ 外露钢筋 + 柱脚碎块
                zz = zb + rr.uniform(0.05, 0.85) * H; f2 = rr.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
                q = Vector((px + f2[0] * (w / 2 + 0.05), py + f2[1] * (w / 2 + 0.05), zz))
                add_box(bPk, q, (abs(f2[1]) * rr.uniform(2, w * 0.6) + 0.15, abs(f2[0]) * rr.uniform(2, w * 0.6) + 0.15, rr.uniform(1.5, 5)), 0)
                _rebar(q, 1, 3, rr)
            for k in range(rr.randint(3, 7)):
                add_box(bPd, (px + rr.uniform(-1, 1) * (w + 3), py + rr.uniform(-1, 1) * (w + 3), zb + 0.4), (rr.uniform(0.6, 2.2), rr.uniform(0.6, 2.0), rr.uniform(0.4, 1.4)), rr.uniform(0, 3))
            _cnt["crack"] += 1; continue
        _kill.setdefault("%s_支柱 Pillars" % lid, []).append((px, py, w * 1.0, zb - 1, tp + 1))
        top_ = Vector((px, py, tp - 2)); base = Vector((px, py, zb))
        add_box(bPd, (px, py, tp - 1.5), (w * 1.6, w * 1.6, 3), 0)    # 柱头（还顶着楼板）
        if kind == "lean":                                             # 柱脚挪开 1.5–3.5 m，压碎
            b2 = base + dv * rr.uniform(1.5, 3.5)
            add_beam(bPd, b2, top_, w, w)
            for k in range(6):
                add_box(bPd, (b2.x + rr.uniform(-w, w), b2.y + rr.uniform(-w, w), zb + 0.5), (rr.uniform(1, 3), rr.uniform(1, 3), rr.uniform(0.5, 1.6)), rr.uniform(0, 3))
        elif kind == "break":                                          # 中段折断：残桩 + 挂着的上半截 + 倒地的断块
            h1 = zb + H * rr.uniform(0.2, 0.45); h2 = zb + H * rr.uniform(0.6, 0.8)
            add_box(bPd, (px, py, (zb + h1) / 2), (w, w, h1 - zb), 0); _jag(px, py, h1, w, True, rr); _rebar(Vector((px, py, h1)), 1, 6, rr)
            add_box(bPd, (px, py, (h2 + tp - 2) / 2), (w, w, tp - 2 - h2), 0); _jag(px, py, h2, w, False, rr); _rebar(Vector((px, py, h2)), -1, 6, rr)
            Lf = (h2 - h1) * rr.uniform(0.6, 0.95); q0 = Vector((px, py, zb)) + dv * (w * 0.8)
            if _hits_other(q0 + Vector((0, 0, w * 0.5)), q0 + dv * Lf + Vector((0, 0, w * 0.5)), w * 0.4):
                _cnt["chunk_skip"] += 1                                  # 倒地的断块会压进楼里 → 不放断块
            elif not _near_route(q0.x + dv.x * Lf / 2, q0.y + dv.y * Lf / 2, 8):
                add_beam(bPd, q0 + Vector((0, 0, w * 0.4)), q0 + dv * Lf + Vector((0, 0, w * 0.5 + rr.uniform(-0.5, 1.5))), w * 0.9, w * 0.9)
        else:                                                          # 弯折：中段错位 1.5–3 m
            km = base + Vector((0, 0, H * rr.uniform(0.35, 0.6))) + dv * rr.uniform(1.5, 3.0)
            add_beam(bPd, base, km, w, w); add_beam(bPd, km, top_, w, w)
            for k in range(5):
                add_box(bPd, (km.x + rr.uniform(-w, w) * 0.6, km.y + rr.uniform(-w, w) * 0.6, km.z + rr.uniform(-2, 2)), (rr.uniform(1, 2.5), rr.uniform(1, 2.5), rr.uniform(0.8, 2)), rr.uniform(0, 3))
            _rebar(km, 1, 6, rr)
        _cnt[kind] += 1
        if _cnt[kind] <= 2:
            print("  %s 柱：%s (%.0f, %.0f) z %.0f–%.0f" % (kind, lid, px, py, zb, tp))
for nm, L_ in _kill.items():                                          # 删掉原柱（按连通块）
    ob = bpy.data.objects.get(nm)
    if ob is None:
        continue
    bm_ = bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update(); kill = []
    for isl in _islands(bm_):
        n_ = len(isl); cx = sum(v.co.x for v in isl) / n_; cy = sum(v.co.y for v in isl) / n_; cz = sum(v.co.z for v in isl) / n_
        for (px, py, r_, z0, z1) in L_:
            if (cx - px) ** 2 + (cy - py) ** 2 < r_ * r_ and z0 <= cz <= z1:
                kill.extend(isl); break
    bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(ob.data); ob.data.update(); bm_.free()
ntot = len(PILLARS_LOG)
print("柱子破损：共 %d 根，开裂 %d / 倾斜 %d / 折断 %d / 弯折 %d；截图里看得见不动 %d，冗余不够不动 %d；会碰到东西退回开裂 %d，断块不放 %d" % (
    ntot, _cnt["crack"], _cnt["lean"], _cnt["break"], _cnt["buckle"], _cnt["seen"], _cnt["noredund"], _cnt["fallback"], _cnt["chunk_skip"]))
# ---------------------------------------------------------------- 联络塔
bTd, bTk = bmesh.new(), bmesh.new()
_picked = []
for t in sorted(CT, key=lambda t: glt_detail.hrng(t["pos"][0], t["pos"][1], 2210).random()):
    if t["no"] not in ("01", "02", "04", "05", "06") or len(_picked) >= 3:
        continue
    x, y = t["pos"]; r = t["r"]; z0, z1 = Z[t["from"]], Z[t["to"]]
    if any(_seen(Vector((x, y, z0 + (z1 - z0) * f_)), pad=r + 2) for f_ in (0.15, 0.4, 0.65, 0.9)):
        continue
    _picked.append(t["no"]); rr = glt_detail.hrng(x, y, 2211)
    for k in range(rr.randint(7, 12)):                                 # 外壳破洞（暗）
        a_ = rr.uniform(0, 6.28); zz = rr.uniform(z0 + 15, z1 - 10); hw = rr.uniform(5, 12); hh = rr.uniform(8, 22)
        q = (x + (r + 0.1) * math.cos(a_), y + (r + 0.1) * math.sin(a_), zz)
        add_box(bTk, q, (0.4, hw, hh), a_)
        for j in range(3):                                             # 破口边上外翻的钢筋
            add_beam(bTd, q, (q[0] + math.cos(a_) * rr.uniform(1, 3), q[1] + math.sin(a_) * rr.uniform(1, 3), zz + rr.uniform(-hh, hh) / 2), 0.12)
    a0 = rr.uniform(0, 6.28); zc = rr.uniform(z0 + 0.35 * (z1 - z0), z0 + 0.7 * (z1 - z0)); band = rr.uniform(22, 40)
    for k in range(14):                                                 # 一大段外壳缺掉：暗的内壁 + 露出的竖向骨架
        a_ = a0 + k * 0.17
        add_box(bTk, (x + (r + 0.15) * math.cos(a_), y + (r + 0.15) * math.sin(a_), zc), (0.4, r * 0.19, band), a_)
        if k % 2 == 0:
            add_beam(bTd, (x + (r + 0.6) * math.cos(a_), y + (r + 0.6) * math.sin(a_), zc - band / 2), (x + (r + 0.6) * math.cos(a_), y + (r + 0.6) * math.sin(a_), zc + band / 2), 0.6)
    for k in range(10):                                                # 断顶：参差的残块 + 弯掉的栏杆
        a_ = rr.uniform(0, 6.28); rr_ = r * rr.uniform(0.6, 1.0); h_ = rr.uniform(2, 9)
        add_box(bTd, (x + rr_ * math.cos(a_), y + rr_ * math.sin(a_), z1 + 6 + h_ / 2), (rr.uniform(2, 5), rr.uniform(2, 5), h_), a_)
    for k in range(14):                                                # 塔脚的碎块
        a_ = rr.uniform(0, 6.28); d_ = r + rr.uniform(2, 25)
        qx, qy = x + d_ * math.cos(a_), y + d_ * math.sin(a_)
        if not _near_route(qx, qy, 6):
            add_box(bTd, (qx, qy, z0 + 0.6), (rr.uniform(1, 4), rr.uniform(1, 4), rr.uniform(0.6, 2.2)), rr.uniform(0, 3))
print("联络塔破损：", _picked)
_cP = coll("81 联络塔 Contact towers")
mk("ZW 破损柱", bPd, lc("L1", "支柱"), COL["pillar"]); mk("ZW 破损柱_破口", bPk, lc("L1", "支柱"), COL["black"]); mk("ZW 破损柱_钢筋", bPr, lc("L1", "支柱"), COL["steel"] if "steel" in COL else COL["truss"])
mk("ZW 联络塔破损", bTd, _cP, COL["ctower"]); mk("ZW 联络塔破洞", bTk, _cP, COL["black"])
# ---------------------------------------------------------------- 承重检查用的数据：柱子、基干塔、联络塔、各层楼板轮廓，写到输出目录
try:
    _ld = {"pillars": [[lid, px, py, zb, tp, w] for (lid, px, py, zb, tp, w) in PILLARS_LOG],
           "extra_pillar_layers": sorted({ep["layer"] for ep in S.get("extra_pillars", {}).get("list", [])}),
           "trunk": [[x, y] for (x, y) in TR["pos"]], "trunk_top": TR["z_top"],
           "contact": [[t["no"], t["pos"][0], t["pos"][1], t["r"], t["from"], t["to"]] for t in CT],
           "plates": {L["id"]: {"z": Z[L["id"]], "thick": THICK[L["id"]], "outline": [list(p) for p in L.get("outline_r", L["poly"])],
                                "holes": [[list(p) for p in h] for h in holes(L["id"]) + EXTRA_HOLES.get(L["id"], [])]} for L in PLATES},
           "damaged": sorted(_kill.keys())}
    os.makedirs(OUTDIR, exist_ok=True)
    json.dump(_ld, open(os.path.join(OUTDIR, "load_data.json"), "w"), ensure_ascii=False)
    print("承重数据：写出 load_data.json")
except Exception as _e:
    print("承重数据导出失败：", _e)
