# -*- coding: utf-8 -*-
# L0 海岸：主城沙地 + 外延沙地合成一块，岸线去掉人工切割感——海湾、沙嘴、潮沟、潮池、离岸沙洲，内部是平缓的沙丘。
# 主脚本的 sand_h() 和空地散布共用 NOISE，不能改；这里另建网格替换“沙地 Sand”和“70 沙地延伸”两个物体，独立噪声。
# 规则：有东西立在沙上的地方（L1 及其延续板下面、L0 东侧工地）只往上加（沙丘），不往下挖，柱脚不会悬空；
#       侵蚀（海湾、潮沟）只在这些地方以外的外圈。文件名 sL0b 排在 sL0_beach 之后、sZZ 之前执行。
cc = S.get("coast_r18", {})
_cL0 = lc("L0", "地形")
_NLo, _NMd, _NDu, _NDf, _NCh, _NPo, _NBa = (VNoise(c_, 1800 + k) for k, c_ in enumerate((720, 190, 260, 75, 340, 120, 160)))
_U = [tuple(p) for p in L0P], [tuple(p) for p in SAND_P]               # 两块沙地的原轮廓
def _sdist(x, y):
    """离两块沙地轮廓并集边界的有向距离（里面为正）"""
    din = [poly_edge_dist(x, y, P_) for P_ in _U if pip(x, y, P_)]
    if din:
        return max(din)
    return -min(poly_edge_dist(x, y, P_) for P_ in _U)
_PROT_POLYS = [LAY["L1"]["poly"], [tuple(p) for p in FM["l1_extension"]["poly"]]] + [lm["poly"] for lm in S["landmarks"] if lm["layer"] == "L0" and "骨架" in lm["name"]]
def _prot(x, y):
    """离 L1 / 延续板 / 东侧工地 90 m 以内：有东西立在沙上"""
    for P_ in _PROT_POLYS:
        if pip(x, y, P_) or poly_edge_dist(x, y, P_) < 90:
            return True
    return False
def _base_old(x, y):
    """主脚本里柱子、骨架所站的那层沙面"""
    zs = [sand_h(x, y)] if pip(x, y, L0P) else []
    if pip(x, y, SAND_P):
        zs.append(_sand_z(x, y))
    return max(zs) if zs else -8.0
def _sm(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a))); return t * t * (3 - 2 * t)
def _coast_z(x, y):
    d = _sdist(x, y)
    if d < -700:
        return -8.0, d, d
    dp = d + 210 * (_NLo(x, y) - 0.5) * 2 + 55 * (_NMd(x, y) - 0.5) * 2             # 岸线扰动：海湾 / 沙嘴
    prot = _prot(x, y)
    if prot:
        dp = max(dp, d)                                                               # 有东西的地方不往里侵蚀
    z = -7.0 + 6.4 * _sm(-220, 0, dp) + 3.2 * _sm(0, 170, dp)                          # 岸坡：-7 → -0.6（岸线）→ 2.6
    dune = 3.8 * _NDu(x, y) ** 2 + 1.3 * _NDf(x, y)
    z += dune * _sm(60, 380, dp)
    # 潮沟：从岸边往里蜿蜒的细沟，只在外圈
    r_ = abs(_NCh(x, y) - 0.5)
    if r_ < 0.035 and -60 < dp < 520 and not prot:
        k_ = (0.035 - r_) / 0.035 * (1 - _sm(300, 520, dp))
        z = z * (1 - k_) + (-1.6) * k_
    # 潮池：外圈的浅洼
    pn = _NPo(x, y)
    if pn > 0.78 and 20 < dp < 380 and not prot:
        z -= (pn - 0.78) / 0.22 * (z + 1.2) * 1.1
    # 离岸沙洲：刚露出水面
    bn = _NBa(x, y)
    if -300 < dp < -70 and bn > 0.68:
        z = max(z, -0.6 + (bn - 0.68) / 0.32 * 1.4 * _sm(-300, -200, dp) * (1 - _sm(-110, -70, dp)))
    # 内部：和主脚本里柱子站的沙面接上（原面 + 一点沙丘）
    w = _sm(260, 520, d)
    base = _base_old(x, y)
    z = z * (1 - w) + (base + 0.5 * dune) * w
    if prot:
        z = max(z, base)
    return z, d, dp

xs_ = [p[0] for P_ in _U for p in P_]; ys_ = [p[1] for P_ in _U for p in P_]
_gx0, _gx1, _gy0, _gy1 = min(xs_) - 450, max(xs_) + 450, min(ys_) - 450, max(ys_) + 450
GC = float(cc.get("grid", 30.0))
_nx, _ny = int((_gx1 - _gx0) / GC) + 2, int((_gy1 - _gy0) / GC) + 2
_ZZ = {}
for i in range(_nx):
    for j in range(_ny):
        x, y = _gx0 + i * GC, _gy0 + j * GC
        _ZZ[(i, j)] = _coast_z(x, y)[0]
bDry = bmesh.new(); _VD = {}
def _v(bm_, VV, k):
    if k not in VV:
        VV[k] = bm_.verts.new((_gx0 + k[0] * GC, _gy0 + k[1] * GC, _ZZ[k]))
    return VV[k]
for i in range(_nx - 1):
    for j in range(_ny - 1):
        ks = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
        zs = [_ZZ[k] for k in ks]
        if max(zs) < -4.5:
            continue
        bDry.faces.new([_v(bDry, _VD, k) for k in ks])        # 不按格分干/湿沙（30 m 格子的锯齿边显得人工），岸线由海面切出来
for nm in ("沙地 Sand", "70 沙地延伸"):                                 # 替换主脚本里的两块沙地
    ob = bpy.data.objects.get(nm)
    if ob is not None:
        me = ob.data; bpy.data.objects.remove(ob, do_unlink=True); bpy.data.meshes.remove(me)
mk("沙地 Sand", bDry, _cL0, COL["sand"])
print("L0 海岸：网格 %d×%d（%.0f m）" % (_nx, _ny, GC))
