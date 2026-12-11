# -*- coding: utf-8 -*-
# 穿模修正（明显的穿模要改，比如柱子穿过不该穿过的墙）。由 clip_check.py 找出，按类处理：
#   1. 散布楼房 / 场景模块里的楼被柱子或塔穿过：删掉那栋楼（窗和附属件跟着删；不影响随机数）。
#      例外：柱子整根落在大厅里面、离外墙还有余量（厅的占地 > 4 倍柱截面）——读作“厅里的柱子”，保留。
#   2. 柱子穿过 01 城市基盘壳层：从壳层顶面起柱（壳层外面看不出变化）。
#   3. 柱子穿过 25 地下隧道：柱子有冗余就删掉这根。
#   4. 13 立柱林的细柱插进结构柱：截图 13 画面里看不到的就删掉那根细柱。
# 文件名 sZV 排在 sZU（承重）之后、sZW（柱子破损）之前。
_dgv = bpy.context.evaluated_depsgraph_get()
_SHv = []
for c in S["cameras"]["list"]:
    o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
    _SHv.append((o, f, r_, u_, 18.0 / c["lens"] * 1.12))
def _seen_v(q):
    for (o, f, r_, u_, tx) in _SHv:
        v = q - o; d = v.dot(f)
        if 0.5 < d < 3000 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < tx * 0.5625:
            if not SCENE.ray_cast(_dgv, o, v.normalized(), distance=max(0.1, v.length - 1.0))[0]:
                return True
    return False
# 所有“竖向承重体”：柱子 + 基干塔 + 联络塔（x, y, 半径, z0, z1）
_VERT = [(px, py, w / 2, zb, tp) for (lid, px, py, zb, tp, w) in PILLARS_LOG]
_VERT += [(x, y, TOWER_HALF, 0, TR["z_top"]) for (x, y) in TR["pos"]]
_VERT += [(t["pos"][0], t["pos"][1], t["r"], Z[t["from"]], Z[t["to"]]) for t in CT]
def _bad(bb, zmin, zmax):
    """楼的占地框 bb=(x0,x1,y0,y1) 被某根柱子 / 塔明显穿过"""
    x0, x1, y0, y1 = bb
    for (px, py, r, z0, z1) in _VERT:
        if z1 < zmin + 1 or z0 > zmax - 1:
            continue
        if min(z1, zmax) - max(z0, zmin) < 3:
            continue
        if not (x0 - r * 0.5 < px < x1 + r * 0.5 and y0 - r * 0.5 < py < y1 + r * 0.5):
            continue                                                  # 只算明显插进去的（插入深度超过半径的一半），擦边不算
        hall = (x1 - x0) * (y1 - y0) > 2 * (2 * r) ** 2
        inside = x0 + r + 2 < px < x1 - r - 2 and y0 + r + 2 < py < y1 - r - 2
        if hall and inside:
            continue                                                  # 厅里的柱子
        return True
    return False
_nv = {"scatter": 0, "scene_bld": 0, "shell": 0, "tunnel": 0, "forest": 0}
for L in PLATES:
    _nv["scatter"] += thin_scatter(L["id"], lambda cx, cy, z0, z1, bb: not _bad(bb, z0, z1) or _seen_v(Vector((cx, cy, (z0 + z1) / 2))), with_bbox=True)   # 截图画面里的楼不动
def _declip_objs(main_names, win_names):
    dead = []; n_ = 0
    for nm in main_names:
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        bm_ = bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update(); kill = []
        for isl in _islands(bm_):
            xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]; zs = [p.co.z for p in isl]
            if max(zs) - min(zs) < 4:
                continue
            bb = (min(xs), max(xs), min(ys), max(ys))
            if _bad(bb, min(zs), max(zs)):
                kill.extend(isl); dead.append((bb[0] - 2, bb[1] + 2, bb[2] - 2, bb[3] + 2, min(zs), max(zs))); n_ += 1
        if kill:
            bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(ob.data); ob.data.update()
        bm_.free()
    for nm in main_names + win_names:                                   # 窗、附属件跟着删
        ob = bpy.data.objects.get(nm)
        if ob is None or not dead:
            continue
        bm_ = bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update(); kill = []
        for isl in _islands(bm_):
            cx = sum(p.co.x for p in isl) / len(isl); cy = sum(p.co.y for p in isl) / len(isl); cz = sum(p.co.z for p in isl) / len(isl)
            if any(d[0] <= cx <= d[1] and d[2] <= cy <= d[3] and d[4] - 1 <= cz <= d[5] + 3 for d in dead):
                kill.append(isl)
        kill = [v for isl in kill for v in isl]
        if kill:
            bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(ob.data); ob.data.update()
        bm_.free()
    return n_
_nv["scene_bld"] += _declip_objs(["10 周边楼", "10 周边楼2"], ["10 周边楼_窗"])
_nv["scene_bld"] += _declip_objs(["25 旧车场补楼", "25 旧车场补楼2"], ["25 旧车场补楼_窗"])
# 2–3：需要删掉 / 重建的柱子
_shell = [z_ for z_ in S["zones"] if z_["name"].startswith("城市基盘壳层")][0]["poly"]
_SH_TOP = Z["L1"] + 140
_tun = bpy.data.objects.get("25 地下隧道")
_rebuild, _drop = [], []
for (lid, px, py, zb, tp, w) in PILLARS_LOG:
    if lid == "L1" and (pip(px, py, _shell) or poly_edge_dist(px, py, _shell) < w / 2):
        _drop.append((lid, px, py, zb, tp, w))                          # 壳层里的 L1 柱子：壳层本身承托头顶这块 L1，删掉
    elif zb < _SH_TOP < tp and (pip(px, py, _shell) or poly_edge_dist(px, py, _shell) < w / 2):
        _rebuild.append((lid, px, py, _SH_TOP, tp, w))
    elif _tun is not None:
        zc_, found = tp - 14, False
        while zc_ > zb + 6:                                             # 往下找，跳过柱子自己（检修环、柱头）
            hit = SCENE.ray_cast(_dgv, Vector((px, py, zc_)), Vector((0, 0, -1)), distance=zc_ - zb - 6)
            if not hit[0]:
                break
            if hit[4].name == "25 地下隧道":
                found = True; break
            zc_ = hit[1].z - 0.05
        if found:
            nb_ = sum(1 for (l2, qx, qy, *_r) in PILLARS_LOG if l2 == lid and 1 < math.hypot(qx - px, qy - py) < 350)
            if nb_ >= 3:
                _drop.append((lid, px, py, zb, tp, w))
_kv = {}
for (lid, px, py, zb, tp, w) in _rebuild + _drop:
    _kv.setdefault("%s_支柱 Pillars" % lid, []).append((px, py, w, zb - 1 if (lid, px, py, zb, tp, w) in _drop else zb - 200, tp + 1))
for nm, L_ in _kv.items():
    ob = bpy.data.objects.get(nm)
    if ob is None:
        continue
    bm_ = bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update(); kill = []
    for isl in _islands(bm_):
        n_ = len(isl); cx = sum(v.co.x for v in isl) / n_; cy = sum(v.co.y for v in isl) / n_; cz = sum(v.co.z for v in isl) / n_
        if any((cx - px) ** 2 + (cy - py) ** 2 < r_ * r_ and z0 <= cz <= z1 for (px, py, r_, z0, z1) in L_):
            kill.extend(isl)
    bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(ob.data); ob.data.update(); bm_.free()
bVr = bmesh.new()
for (lid, px, py, zb, tp, w) in _rebuild:
    t_, tr_ = THICK[lid]; pillar(bVr, px, py, zb, Z[lid] - t_ - tr_, w)
_nv["shell"] = len(_rebuild); _nv["tunnel"] = len(_drop)
_rb = {(l_, round(px, 2), round(py, 2)): zb for (l_, px, py, zb, tp, w) in _rebuild}            # 同步 PILLARS_LOG（后面的破损模块、承重数据用）
_dp = {(l_, round(px, 2), round(py, 2)) for (l_, px, py, zb, tp, w) in _drop}
PILLARS_LOG[:] = [(l_, px, py, _rb.get((l_, round(px, 2), round(py, 2)), zb), tp, w) for (l_, px, py, zb, tp, w) in PILLARS_LOG if (l_, round(px, 2), round(py, 2)) not in _dp]
if _rebuild:
    mk("ZV 壳层顶上起柱", bVr, lc("L2", "支柱"), COL["pillar"])
else:
    bVr.free()
# 4：13 立柱林里插进结构柱的细柱
_fo = bpy.data.objects.get("13 立柱林")
if _fo is not None:
    bm_ = bmesh.new(); bm_.from_mesh(_fo.data); bm_.verts.ensure_lookup_table(); bm_.verts.index_update(); kill = []
    for isl in _islands(bm_):
        xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]; zs = [p.co.z for p in isl]
        bb = (min(xs), max(xs), min(ys), max(ys)); c3 = Vector((sum(xs) / len(xs), sum(ys) / len(ys), sum(zs) / len(zs)))
        hit_ = any((px - min(max(px, bb[0]), bb[1])) ** 2 + (py - min(max(py, bb[2]), bb[3])) ** 2 < (r - 0.5) ** 2 and not (z1 < min(zs) or z0 > max(zs))
                   for (px, py, r, z0, z1) in _VERT[:len(PILLARS_LOG)])
        if hit_ and not _seen_v(c3):
            kill.extend(isl); _nv["forest"] += 1
    if kill:
        bmesh.ops.delete(bm_, geom=kill, context="VERTS"); bm_.to_mesh(_fo.data); _fo.data.update()
    bm_.free()
print("穿模修正：散布楼房删 %d 块，场景楼删 %d 栋，壳层顶上起柱 %d 根，壳层里 / 隧道处删柱 %d 根，立柱林删 %d 根" % (
    _nv["scatter"], _nv["scene_bld"], _nv["shell"], _nv["tunnel"], _nv["forest"]))
