# -*- coding: utf-8 -*-
# 05 洗衣左侧拆稀：左侧被楼房填满会显得压抑，没有截图里的开阔感。
# 05 画面左侧（sx<0.6）、离 05 镜头 760 m 内的楼，只要别的截图机位（加上 07 的三个检查机位）都看不见，就拆稀：
#   散布楼（L1 联络塔周边的加建住宅）和 06b 沿沟板楼 / 外排楼整栋删。高的大多删掉，矮的留一半，越远、越靠画面左边缘留得越多（边缘渐变）。
# 06 幕墙板楼在 06、04、01 里整栋看得见，不动（其中 05 左侧最矮的一栋在 s06 里压成 4 层，它在别的截图里只露出底部）。
# 放在所有场景模块之后（sZZ_route 之后、sZZb 验收修复之前）：遮挡判断要用最终的场景——
#   若放得更早，后面的模块还会删掉一些楼，被它们“挡住”的楼会被误判成看不见而删掉。
# 只删楼，不碰随机数；路线、截图画面不变。
_hid = []
for c_ in bpy.data.collections:                                       # 预留线框、路线标记、占位、相机：射线判断时先隐藏
    if c_.name.startswith(("85", "90", "95", "96", "98", "99")) and not c_.hide_viewport:
        c_.hide_viewport = True; _hid.append(c_)
_dg5 = ray_dg()
_c05 = [c_ for c_ in S["cameras"]["list"] if c_["name"] == "05 洗衣"][0]
_C5 = Vector(_c05["loc"][:2]); _D5 = (Vector(_c05["look"][:2]) - _C5).normalized(); _U5 = Vector((_D5.y, -_D5.x))   # _U5：05 画面右方
def _sx05(x, y):
    v = Vector((x, y)) - _C5; d = v.dot(_D5)
    return None if d < 1 else 0.5 + v.dot(_U5) / d / (18.0 / _c05["lens"]) / 2
def _cand(cx, cy):
    sx = _sx05(cx, cy)
    return sx is not None and -0.03 < sx < 0.6 and (Vector((cx, cy)) - _C5).length <= 760
# 候选楼（05 左侧的连通块）的范围，用来确定每个机位要打射线的那一块画面
_L1o = [o for c_ in TOPC["L1"].children if c_.name.endswith("_建筑") for o in c_.objects if o.type == "MESH"]
_o6b = [o for o in bpy.data.objects if o.name.startswith("06b 沿沟") and o.type == "MESH"]
_TG = {o.name for o in _L1o + _o6b}
_box = []
for o in _L1o + _o6b:
    if o.name.endswith("_窗"):
        continue
    bm_ = bmesh.new(); bm_.from_mesh(o.data)
    for isl in _islands(bm_):
        xs = [p.co.x for p in isl]; ys = [p.co.y for p in isl]; zs = [p.co.z for p in isl]
        if _cand(sum(xs) / len(xs), sum(ys) / len(ys)):
            _box.append((min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)))
    bm_.free()
# 反向判断：别的截图机位（加 07 的三个检查机位）按约 1000 像素宽的密度打射线，只打候选楼投影到的那块画面；
# 打中目标物体（散布楼、06b 楼及它们的窗）的点记下来。楼的占地范围（±1 m）里任何高度有被打中的点 = 看得见，不动
# （塔 03 上一路叠上去的加建，110 m 高处的小块在 04 里看得见，而 thin_scatter 删楼时会把占地范围里的小块一起删掉）。
_HIT = {}
_nray = 0
for c_ in [c_ for c_ in S["cameras"]["list"] if c_["name"] != "05 洗衣"] + [c_ for c_ in S["cameras"]["check"] if c_["name"].startswith("07")]:
    o_ = Vector(c_["loc"]); f_ = (Vector(c_["look"]) - o_).normalized(); r_ = f_.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f_)
    tx = 18.0 / c_["lens"] * 1.04; ty = tx * 0.6
    sxs, sys_ = [], []
    for (x0, x1, y0, y1, z0, z1) in _box:
        for q in ((x0, y0, z0), (x1, y0, z0), (x0, y1, z0), (x1, y1, z0), (x0, y0, z1), (x1, y0, z1), (x0, y1, z1), (x1, y1, z1)):
            v = Vector(q) - o_; d = v.dot(f_)
            if d > 0.5:
                sxs.append(v.dot(r_) / d); sys_.append(v.dot(u_) / d)
    if not sxs:
        continue
    a0, a1, b0, b1 = max(-tx, min(sxs)), min(tx, max(sxs)), max(-ty, min(sys_)), min(ty, max(sys_))
    if a0 >= a1 or b0 >= b1:
        continue
    st = 2 * tx / 1000.0
    a_ = a0
    while a_ <= a1:
        b_ = b0
        while b_ <= b1:
            ok, p, n_, i_, ob_, mw_ = SCENE.ray_cast(_dg5, o_, (f_ + r_ * a_ + u_ * b_).normalized(), distance=6000)
            _nray += 1
            if ok and ob_.name in _TG:
                _HIT.setdefault((int(p.x // 10), int(p.y // 10)), []).append((p.x, p.y, p.z))
            b_ += st
        a_ += st
def _seen5(x0, x1, y0, y1, z0, z1):
    for gx in range(int((x0 - 1) // 10), int((x1 + 1) // 10) + 1):
        for gy in range(int((y0 - 1) // 10), int((y1 + 1) // 10) + 1):
            for (px, py, pz) in _HIT.get((gx, gy), ()):
                if x0 - 1 <= px <= x1 + 1 and y0 - 1 <= py <= y1 + 1:     # 不看高度：删楼时占地范围里的小附属件会一起删（thin_scatter 不分高低）
                    return True
    return False
_n5 = {"seen": 0, "cut": 0, "kept": 0}
def _keep05(cx, cy, z0, z1, bb):
    if not _cand(cx, cy):
        return True
    sx = _sx05(cx, cy); dist = (Vector((cx, cy)) - _C5).length
    if _seen5(bb[0], bb[1], bb[2], bb[3], z0, z1):
        _n5["seen"] += 1; return True
    p = (0.12 if z1 - z0 > 18 else 0.5) + max(0.0, (dist - 560) / 200) + max(0.0, (0.08 - sx) * 4)
    k = glt_detail.hrng(cx, cy, 205).random() < p
    _n5["kept" if k else "cut"] += 1
    return k
_n5s = thin_scatter("L1", _keep05, bbox=(-1100, -300, -1300, -600), with_bbox=True)
_n5b = thin_scatter(None, _keep05, with_bbox=True, obs=_o6b)
for c_ in _hid:
    c_.hide_viewport = False
print("   05 open: candidates", len(_box), "rays", _nray, "| scatter cut", _n5s, "| 06b cut", _n5b, "|", _n5)
