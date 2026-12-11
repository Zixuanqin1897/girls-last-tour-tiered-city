# -*- coding: utf-8 -*-
# 联络塔03 → 05 洗衣 → 06 遭遇 的过渡：塔脚加建住宅不能铺得太远、太密而压进 05 构图，沟两侧要有足够的楼。
# 1) 塔脚的加建住宅按离塔的距离逐步删减：塔周 180 m 内不动（含 07 的巷道、加油塔、塔下广场），往外渐稀，
#    05 视线锥里删得更多；沟两岸 90 m 内的散布楼全部清掉。只删主脚本散布的楼，不碰随机数。
# 2) 沟两岸沿沟排幕墙板楼（和 s06 的同一种）：贴着沟最密最高，离沟越远越稀越矮；离塔至少 250 m。
c6b = random.Random(1306)
L1z = Z["L1"]
TWX, TWY = CHN[8]["pos"]                                            # 联络塔03
cam05 = [c_ for c_ in S["cameras"]["list"] if c_["name"] == "05 洗衣"][0]
C5 = Vector(cam05["loc"][:2]); D5 = (Vector(cam05["look"][:2]) - C5).normalized()
FB = Vector(canyon_path[1]) + (Vector(canyon_path[2]) - Vector(canyon_path[1])).normalized() * 45   # 06 倒楼中段
def _dcan(x, y):
    return min(seg_dist(x, y, a_, b_) for a_, b_ in zip(canyon_path, canyon_path[1:]))
def _in05(x, y, ang=38):
    v = Vector((x, y)) - C5; L_ = v.length
    return L_ > 1 and L_ < 700 and v.normalized().dot(D5) > math.cos(math.radians(ang))
OIL = (-715, -878)                                                   # 07 加油塔
def _keep(cx, cy, z0, z1):
    d = math.hypot(cx - TWX, cy - TWY)
    if cx < TWX + 20 and cy > -950:
        return True                                                      # 塔西侧不动（08 夕阳近景、07 巷道）
    if _dcan(cx, cy) < 90 and cy < -820:
        return False
    if math.hypot(cx - OIL[0], cy - OIL[1]) < 60:
        return True                                                      # 07 加油塔周边不动
    if d > 110 and _in05(cx, cy, 22) and cx > TWX + 30:
        return glt_detail.hrng(cx, cy, 78).random() < 0.25 and z1 - z0 < 30   # 05 视线中轴：塔脚往东那一堆大部分清掉
    if d < 180:
        return True
    p = max(0.15, 1 - (d - 180) / 280)
    if z1 - z0 > 22:
        p *= 0.6                                                         # 高的先删，往外越来越矮
    if _in05(cx, cy) and cx > TWX + 60:
        p *= 0.25
    return glt_detail.hrng(cx, cy, 77).random() < p
n_thin = thin_scatter("L1", _keep, bbox=(-1110, -380, -1400, -600))

# ------------------------------------------------------------------ 沿沟板楼
AV = [(-580, -1100, -440, -962)]                                     # 04 仓库与台地（reserve）
R1 = [r_.get("r14_pts", r_["pts"]) for r_ in S["route"] if r_["layer"] == "L1"][0]
c07 = [c_["loc"] for c_ in S["cameras"]["check"] if c_["name"].startswith("07")]
btw6, btw6w, bb1, bb2, bbw = (bmesh.new() for _ in range(5))
PLACED = []
_A6, _B6 = Vector(canyon_path[1]), Vector(canyon_path[2]); _d6 = (_B6 - _A6).normalized(); _n6 = Vector((-_d6.y, _d6.x))
for (s_, o_, w_, dd_, h_) in TOW:                                    # s06 已有的 6 栋幕墙板楼
    p_ = _A6 + _d6 * (45 + s_) + _n6 * o_; PLACED.append((p_.x, p_.y, max(w_, dd_) / 2 + 2))
PLACED.append((SIL.x, SIL.y, 26))                                    # s06 筒仓组
def _ok(x, y, r_):
    if not on_plate(x, y, "L1") or math.hypot(x - TWX, y - TWY) < 250 or (Vector((x, y)) - FB).length < 60:
        return False
    if _dcan(x, y) < 14 + r_ or any(ax0 - r_ < x < ax1 + r_ and ay0 - r_ < y < ay1 + r_ for ax0, ay0, ax1, ay1 in AV):
        return False
    if any(seg_dist(x, y, a_, b_) < 10 + r_ for a_, b_ in zip(R1, R1[1:])) or any(math.hypot(x - c[0], y - c[1]) < 30 + r_ for c in c07):
        return False
    return all(math.hypot(x - px, y - py) > r_ + pr + 4 for px, py, pr in PLACED)
n_new = 0
for a_, b_ in zip(canyon_path, canyon_path[1:]):
    A_, B_ = Vector(a_), Vector(b_); L_ = (B_ - A_).length; dd = (B_ - A_).normalized(); nn = Vector((-dd.y, dd.x)); rz = math.atan2(dd.y, dd.x)
    for s_ in (-1, 1):
        for (o0, o1, hh, pk, kind) in ((30, 40, (48, 85), 0.9, "slab"), (68, 84, (30, 55), 0.75, "slab"), (108, 135, (14, 34), 0.5, "bld")):
            u = c6b.uniform(0, 20)
            while u < L_:
                w_ = c6b.uniform(26, 46) if kind == "slab" else c6b.uniform(14, 24)
                dp = c6b.uniform(14, 18) if kind == "slab" else c6b.uniform(12, 20)
                p = A_ + dd * (u + w_ / 2) + nn * s_ * c6b.uniform(o0, o1)
                u += w_ + c6b.uniform(6, 16)
                if c6b.random() > pk or p.y > -860 or not _ok(p.x, p.y, max(w_, dp) / 2):
                    continue
                h_ = c6b.uniform(*hh)
                if kind == "slab":
                    slab_tower(btw6, btw6w, (p.x, p.y, L1z), w_, dp, h_, rz)
                else:
                    building(bb1 if c6b.random() < .6 else bb2, bb2, bbw, (p.x, p.y, L1z + h_ / 2), (w_, dp, h_), rz, "apt", LOD("L1", p.x, p.y))
                PLACED.append((p.x, p.y, max(w_, dp) / 2)); n_new += 1
print("   06b: thinned", n_thin, "canyon buildings", n_new)
c6 = lc("L1", "精修")
mk("06b 沿沟板楼", btw6, c6, COL["tower06"]); mk("06b 沿沟板楼_窗", btw6w, c6, COL["win"])
mk("06b 沿沟外排楼", bb1, c6, COL["bld"]); mk("06b 沿沟外排楼2", bb2, c6, COL["bld2"]); mk("06b 沿沟外排楼_窗", bbw, c6, COL["win"])
