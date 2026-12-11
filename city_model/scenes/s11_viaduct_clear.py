# -*- coding: utf-8 -*-
# 寺院 → 11 住所途中，拱券高架路（s08 的 SEGS）从第11话的平行板楼中间穿过去，本脚本清掉挡路的楼。
# 背景：s10 用 clear_scatter() 清高架路走廊，只看楼的中心点；长 120–260 m 的南北向板楼中心在走廊外，楼身却横在桥上。
# 做法（桥保留，改楼）：按占地（包围盒与走廊多边形相交）删掉压在桥上的散布楼，再把每栋长板楼在桥的两侧各补回一段
# （同宽、同高、同楼型，离桥边至少 CLR m），街区密度和样子不变。不用全局 R。
COL.setdefault("bld", (0.80, 0.80, 0.80, 1))
CLR = 6.0                                                      # 楼和桥边的净距
_HW = WD / 2 + CLR
_COR = [buffer_path([a_, b_], _HW) for (a_, b_) in SEGS]

def _sat(P_, Q_):
    """两个凸多边形是否相交（分离轴）"""
    for poly_ in (P_, Q_):
        for i in range(len(poly_)):
            x0_, y0_ = poly_[i]; x1_, y1_ = poly_[(i + 1) % len(poly_)]
            nx_, ny_ = y1_ - y0_, x0_ - x1_
            a_ = [nx_ * x + ny_ * y for x, y in P_]; b_ = [nx_ * x + ny_ * y for x, y in Q_]
            if max(a_) < min(b_) or max(b_) < min(a_):
                return False
    return True

def _box(b_):
    return [(b_[0], b_[2]), (b_[1], b_[2]), (b_[1], b_[3]), (b_[0], b_[3])]

def _clip_strip(poly_, lo, hi, axis):
    """凸多边形裁到 axis 方向 [lo, hi] 的条带里，返回另一方向的取值范围（没有交集返回 None）"""
    def cut(pts, k, sgn, v):
        out = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            fp, fq = sgn * (p[k] - v), sgn * (q[k] - v)
            if fp >= 0:
                out.append(p)
            if (fp >= 0) != (fq >= 0):
                t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        return out
    pts = cut(cut(list(poly_), axis, 1, lo), axis, -1, hi)
    if not pts:
        return None
    o = 1 - axis
    return min(p[o] for p in pts), max(p[o] for p in pts)

_DEAD = []
def _keep(cx, cy, z0, z1, bb):
    if any(_sat(_box(bb), c_) for c_ in _COR):
        _DEAD.append((bb, z0, z1)); return False
    return True
n_dead = thin_scatter("L2", _keep, bbox=(-950, 400, -760, 320), with_bbox=True)

b11, b11b, b11w = bmesh.new(), bmesh.new(), bmesh.new()
n_new = 0
for (bb, z0, z1) in _DEAD:
    w_, d_ = bb[1] - bb[0], bb[3] - bb[2]; h_ = z1 - z0
    if h_ < 8 or min(w_, d_) < 6:                               # 阳台、外墙条带这类附件：楼重建时会重新生成
        continue
    axis = 1 if d_ >= w_ else 0                                 # 沿长边切
    lo_, hi_ = (bb[2], bb[3]) if axis == 1 else (bb[0], bb[1])
    cut_ = [_clip_strip(c_, *(bb[0:2] if axis == 1 else bb[2:4]), 0 if axis == 1 else 1) for c_ in _COR]
    cut_ = sorted(c for c in cut_ if c)
    pieces, s_ = [], lo_
    for a_, b_ in cut_:
        if a_ > s_:
            pieces.append((s_, min(a_ - 0.5, hi_)))
        s_ = max(s_, b_ + 0.5)
    if s_ < hi_:
        pieces.append((s_, hi_))
    for a_, b_ in pieces:
        L_ = b_ - a_
        if L_ < 22:                                             # 太短的不补（留成街口）
            continue
        if axis == 1:
            c_ = ((bb[0] + bb[1]) / 2, (a_ + b_) / 2); s3 = (w_, L_, h_)
        else:
            c_ = ((a_ + b_) / 2, (bb[2] + bb[3]) / 2); s3 = (L_, d_, h_)
        if any(_sat(_box((c_[0] - s3[0] / 2, c_[0] + s3[0] / 2, c_[1] - s3[1] / 2, c_[1] + s3[1] / 2)), k_) for k_ in _COR):
            continue
        building(b11, b11b, b11w, (c_[0], c_[1], z0 + h_ / 2), s3, 0.0, "slab" if max(s3[0], s3[1]) > 2.5 * min(s3[0], s3[1]) else "apt", LOD("L2", c_[0], c_[1]))
        n_new += 1
c11 = lc("L2", "精修")
mk("11 板楼（高架路两侧补建）", b11, c11, COL["bld"]); mk("11 板楼（高架路两侧补建）2", b11b, c11, COL["bld2"]); mk("11 板楼（高架路两侧补建）_窗", b11w, c11, COL["win"])
print("   11 viaduct clear: removed", n_dead, "rebuilt pieces", n_new)
