# -*- coding: utf-8 -*-
# 层间交通核（spec cores_r19，共 34 处）：低精度的楼梯塔 / 货梯井 / 坡道塔 / 自动扶梯残段，全部不能用。
#   状态：坍塌（只剩下半截 + 大堆瓦砾）/ 中段缺失（下半截 + 挂在上层楼板下的上半截）/ 通到一半断掉（顶上露出楼梯）/ 被堵死（门口瓦砾）/
#         完好但入口堵死（门被钢板焊死）/ 明确断掉（离主线近：只剩很矮的一截，一眼就知道上不去）。
# 占地里的散布楼房先删掉（clear_scatter，不影响随机数）；落在截图画面里的跳过。坐标哈希随机，不影响布局。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1)); COL.setdefault("rubble", (0.62, 0.60, 0.57, 1))
_dgc = bpy.context.evaluated_depsgraph_get()
_SHc = []
for c in S["cameras"]["list"]:
    o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
    _SHc.append((o, f, r_, u_, 18.0 / c["lens"] * 1.12))
def _seen_c(q, pad=0.0):
    for (o, f, r_, u_, tx) in _SHc:
        v = q - o; d = v.dot(f)
        if 0.5 < d < 3000 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < tx * 0.5625:
            qq = q - v.normalized() * pad; vv = qq - o
            if not SCENE.ray_cast(_dgc, o, vv.normalized(), distance=max(0.1, vv.length - 0.5))[0]:
                return True
    return False
bCo, bCk, bCs, bCr = (bmesh.new() for _ in range(4))                 # 混凝土 / 暗部（门洞、窗缝）/ 钢件 / 瓦砾
def _rub(x, y, z, s, rr, n=8):
    for k in range(n):
        add_box(bCr, (x + rr.uniform(-s, s), y + rr.uniform(-s, s), z + rr.uniform(0.3, s * 0.4)), (rr.uniform(1, 4), rr.uniform(1, 4), rr.uniform(0.6, 2.5)), rr.uniform(0, 3))
def _jagtop(x, y, z, w, rr, up=True):
    for k in range(rr.randint(3, 6)):
        h_ = rr.uniform(1, 5)
        add_box(bCo, (x + rr.uniform(-w, w) * 0.35, y + rr.uniform(-w, w) * 0.35, z + (h_ / 2 if up else -h_ / 2)), (rr.uniform(2, w * 0.6), rr.uniform(2, w * 0.6), h_))
    for k in range(5):
        q = (x + rr.uniform(-w, w) * 0.45, y + rr.uniform(-w, w) * 0.45, z)
        add_beam(bCs, q, (q[0] + rr.uniform(-1, 1), q[1] + rr.uniform(-1, 1), z + rr.uniform(2, 6) * (1 if up else -1)), 0.15)
def _stairs_exposed(x, y, z, w, rr):
    for k in range(4):                                                  # 断口处露出的折跑楼梯
        zz = z - k * 3.2; s_ = 1 if k % 2 else -1
        add_beam(bCs, (x - w * 0.3, y + s_ * w * 0.2, zz - 3.2), (x + w * 0.3, y + s_ * w * 0.2, zz), 1.6, 0.4)
_nc = {"ok": 0, "seen": 0}
for c in S.get("cores_r19", {}).get("list", []):
    x, y = c["x"], c["y"]; lo, up = c["lower"], c["upper"]
    z0 = Z[lo]; zt = Z[up] - THICK[up][0] - THICK[up][1]; H = zt - z0
    rr = glt_detail.hrng(x, y, 1906); typ, st = c["type"], c["state"]
    w = {"楼梯塔": 11.0, "货梯井": 8.0, "坡道": 22.0, "自动扶梯残段": 9.0}[typ]
    R_ = w * 0.75 if typ != "自动扶梯残段" else 45.0                  # 四个角 × 六个高度，任何一点看得见就跳过（中心被挡住时边角可能露出来）
    if any(_seen_c(Vector((x + du * R_, y + dv_ * R_, z0 + H * f_)), pad=1.0) for f_ in (0.03, 0.2, 0.4, 0.6, 0.8, 0.97) for (du, dv_) in ((0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1))):
        _nc["seen"] += 1; continue
    clear_scatter(lo, [(x - w - 6, y - w - 6), (x + w + 6, y - w - 6), (x + w + 6, y + w + 6), (x - w - 6, y + w + 6)])
    if st.startswith("明确断掉"):
        segs = [(0.0, rr.uniform(0.12, 0.25))]
    elif st == "坍塌":
        segs = [(0.0, rr.uniform(0.3, 0.55))]
    elif st == "中段缺失":
        segs = [(0.0, rr.uniform(0.28, 0.45)), (rr.uniform(0.62, 0.8), 1.0)]
    elif st == "通到一半断掉":
        segs = [(0.0, rr.uniform(0.5, 0.8))]
    else:
        segs = [(0.0, 1.0)]
    rz = rr.uniform(0, 1.57); cs, sn = math.cos(rz), math.sin(rz)
    def Wc(u, v, z):
        return (x + u * cs - v * sn, y + u * sn + v * cs, z)
    for (f0, f1) in segs:
        za, zb = z0 + H * f0, z0 + H * f1
        if f0 > 0.001 and f1 > 0.999:                                    # 挂在上层楼板下的上半截，顶端伸进楼板底 0.3 m（桁架是 90 m 网格，只到桁架底的话大多数地方会悬空）
            zb = Z[up] - THICK[up][0] + 0.3
        if typ == "坡道":                                                # 坡道塔：圆筒芯 + 外圈螺旋坡道（只剩这一段）
            add_cyl(bCo, (x, y, za), (x, y, zb), w * 0.45, seg=16)
            turns = max(0.5, (zb - za) / 40.0)
            add_spiral_ramp(bCo, (x, y), w * 0.75, za + 2, zb, turns, 6.0, thick=1.2, a0=rz)
        elif typ == "货梯井" and rr.random() < 0.5 and zb - za > 40:      # 货梯井：中间一段只剩格构骨架
            zm0, zm1 = za + (zb - za) * 0.35, za + (zb - za) * 0.65
            add_box(bCo, Wc(0, 0, (za + zm0) / 2), (w, w, zm0 - za), rz); add_box(bCo, Wc(0, 0, (zm1 + zb) / 2), (w, w, zb - zm1), rz)
            add_lattice_cyl(bCs, (x, y), w * 0.6, zm0, zm1, posts=4, ring_dz=8, w=0.6)
        elif typ == "自动扶梯残段":                                       # 扶梯：一座矮塔 + 斜着往上伸、半路断掉的扶梯桁架
            th = min(zb - za, rr.uniform(25, 45)); add_box(bCo, Wc(0, 0, za + th / 2), (w, w, th), rz)
            L_ = rr.uniform(40, 80); a_ = math.radians(30)
            p0 = Vector(Wc(w / 2, 0, za + th)); d_ = Vector((cs * math.cos(a_), sn * math.cos(a_), math.sin(a_)))
            add_beam(bCs, p0, p0 + d_ * L_, 3.0, 2.0)
            for k in range(int(L_ // 10)):
                q = p0 + d_ * (k * 10); add_beam(bCs, q, q - Vector((0, 0, rr.uniform(4, 10))), 0.2)   # 垂下来的扶手、电缆
            _jagtop(*(p0 + d_ * L_), 2.5, rr)
            break
        else:
            add_box(bCo, Wc(0, 0, (za + zb) / 2), (w, w, zb - za), rz)
            for k in range(int((zb - za) // 4.5)):                       # 窗缝
                if rr.random() < 0.55:
                    add_box(bCk, Wc(w / 2 + 0.05, rr.uniform(-w / 3, w / 3), za + 2 + k * 4.5), (0.15, 0.7, 2.2), rz)
        if f1 < 0.999:
            _jagtop(x, y, zb, w, rr, True)
            if typ == "楼梯塔":
                _stairs_exposed(x, y, zb, w, rr)
        if f0 > 0.001:
            _jagtop(x, y, za, w, rr, False)
    add_box(bCk, Wc(w / 2 + 0.06, 0, z0 + 2.2), (0.2, 3.0, 4.4), rz)       # 底层门洞
    if st == "被堵死" or st.startswith("明确") or st == "坍塌":
        _rub(*Wc(w / 2 + 5, 0, z0), 6 if st != "被堵死" else 3.5, rr, 10 if st != "被堵死" else 6)
    if st == "完好但入口堵死":
        add_box(bCs, Wc(w / 2 + 0.25, 0, z0 + 2.2), (0.3, 3.6, 4.8), rz)   # 焊死的钢板
        add_beam(bCs, Wc(w / 2 + 0.5, -1.8, z0 + 0.2), Wc(w / 2 + 0.5, 1.8, z0 + 4.4), 0.25); add_beam(bCs, Wc(w / 2 + 0.5, 1.8, z0 + 0.2), Wc(w / 2 + 0.5, -1.8, z0 + 4.4), 0.25)
    if len(segs) == 1 and segs[0][1] < 0.6:                              # 倒下来的上半截
        Lf = H * rr.uniform(0.15, 0.3); a_ = rr.uniform(0, 6.28)
        q0 = Vector((x + math.cos(a_) * w, y + math.sin(a_) * w, z0 + w * 0.4))
        add_beam(bCo, q0, q0 + Vector((math.cos(a_), math.sin(a_), 0.05)) * Lf, w * 0.9, w * 0.9)
    _nc["ok"] += 1
print("交通核：建了 %d 处，截图里看得见跳过 %d 处" % (_nc["ok"], _nc["seen"]))
_cCo = coll("82 层间交通核 Cores")
mk("交通核 混凝土", bCo, _cCo, COL["concrete"]); mk("交通核 暗部", bCk, _cCo, COL["black"])
mk("交通核 钢件", bCs, _cCo, COL["steel"]); mk("交通核 瓦砾", bCr, _cCo, COL["rubble"])
