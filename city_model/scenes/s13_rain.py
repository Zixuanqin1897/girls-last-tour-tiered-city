# -*- coding: utf-8 -*-
# 13 雨声（截图“13 雨声”；第2卷 p081–088）：露天的细高立柱林，下雨；两人躲到一座倾倒的方块残骸下面（侧面两个圆窗，p084 上），
# 在它挑出的板下面躲雨、敲空罐子听雨声（p085–088）。截图：近处几根粗柱框住画面，中间是带两个圆洞的残骸，脚下碎块（地面积水不做，以后单独渲染水）。
# 替换“立柱林（第13话）”分区里的散布立柱（clear_scatter），柱林重新生成：粗细按对数分布、更高、个别倾斜/断掉。
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
from mathutils import Matrix
r13 = random.Random(1301)
c13 = lc("L2", "精修")
ZG = Z["L2"]
ZONE13 = [z_ for z_ in S["zones"] if z_["layer"] == "L2" and z_["kind"] == "poles"][0]["poly"]
cam13 = [c_ for c_ in S["cameras"]["list"] if c_["name"] == "13 雨声"][0]
CX, CY = cam13["loc"][0], cam13["loc"][1]
dv = Vector((cam13["look"][0] - CX, cam13["look"][1] - CY)).normalized()
RU = Vector((CX, CY)) + dv * 62                                   # 残骸中心（截图里画面正中、约 60 m 外）
AZ = math.atan2(dv.y, dv.x)
clear_scatter("L2", ZONE13)
bP, bR, bK, bWt, bX = (bmesh.new() for _ in range(5))            # 立柱 / 残骸 / 暗部 / 积水 / 杂物（罐、管）

def tf(bm_, M, fn):
    """在 bm_ 里执行 fn() 加几何，再把新加的顶点乘以矩阵 M（局部 → 世界）"""
    n0 = len(bm_.verts); fn(); bm_.verts.ensure_lookup_table()
    for i in range(n0, len(bm_.verts)):
        bm_.verts[i].co = M @ bm_.verts[i].co

# ------------------------------------------------------------------ 残骸：倾倒的方块（局部坐标：u 横向、w 远离相机、z 向上）
#   前缘被碎块垫高、整体向后仰 ~12°，前面挑出一块板 = 躲雨的地方；正面上部两个圆窗
M0 = Matrix.Translation((RU.x, RU.y, ZG)) @ Matrix.Rotation(AZ - math.pi / 2, 4, "Z")      # 局部 +y = 远离相机
MT = M0 @ Matrix.Translation((0, 4, 3.5)) @ Matrix.Rotation(math.radians(-13), 4, "X") @ Matrix.Rotation(math.radians(-9), 4, "Y")
tf(bR, MT, lambda: add_box(bR, (0, 11, 9), (44, 22, 18)))                                  # 主体
def _top():
    for k in range(9):                                                                      # 断裂的顶部：碎块参差
        add_box(bR, (-20 + k * 5 + r13.uniform(-1, 1), r13.uniform(3, 19), 18 + r13.uniform(0, 4)), (r13.uniform(3, 7), r13.uniform(4, 9), r13.uniform(2, 7)))
    for k in range(14):
        x_ = r13.uniform(-21, 21); y_ = r13.uniform(2, 20)
        add_beam(bR, (x_, y_, 18), (x_ + r13.uniform(-1.5, 1.5), y_ + r13.uniform(-1.5, 1.5), 18 + r13.uniform(3, 8)), 0.25)
tf(bR, MT, _top)
def _holes():
    for xh in (-9, 7):                                                                     # 正面两个圆窗（暗）
        add_cyl(bK, (xh, -0.3, 12), (xh, 0.6, 12), 3.4, seg=24)
    add_box(bK, (-2, 0.2, 3.2), (24, 0.8, 5.5))                                            # 下部的黑洞（躲雨的空腔入口）
tf(bK, MT, _holes)
tf(bR, MT, lambda: add_box(bR, (-2, -4.5, 6.4), (30, 10, 1.2)))                            # 挑出来的板（屋檐）
for (u_, w_) in ((-15, -8), (11, -8.5)):                                                   # 斜撑着屋檐的断梁
    tf(bR, M0, lambda u_=u_, w_=w_: add_beam(bR, (u_, w_, 0), (u_ + 1.5, w_ + 3, 9.0), 0.9))
for k in range(26):                                                                        # 脚下的碎块
    u_, w_ = r13.uniform(-28, 28), r13.uniform(-12, 26)
    s_ = r13.uniform(1.5, 5.5)
    tf(bR, M0, lambda u_=u_, w_=w_, s_=s_: add_box(bR, (u_, w_, s_ * 0.3), (s_, s_ * r13.uniform(.6, 1.4), s_ * r13.uniform(.4, .9)), r13.uniform(0, 3)))
for k in range(5):                                                                         # 垫在前缘下的大块
    tf(bR, M0, lambda k=k: add_box(bR, (-18 + k * 9, 4.5, 2.0), (6, 6, 4.2), r13.uniform(-.3, .3)))
def _cans():                                                                               # 屋檐下：空罐、桶、挂下来的管子（p086–088）
    for k in range(10):
        x_, y_ = r13.uniform(-12, 8), r13.uniform(-7, -1)
        hh = r13.uniform(0.3, 1.1); add_cyl(bX, (x_, y_, 0), (x_, y_, hh), r13.uniform(0.15, 0.45), seg=10)
    for k in range(5):
        x_ = -14 + k * 5.5
        add_beam(bX, (x_, -6, 5.7), (x_ + r13.uniform(-.5, .5), -6, r13.uniform(1.5, 3.5)), 0.12)
tf(bX, M0, _cans)

# ------------------------------------------------------------------ 立柱林（边缘向外 130 m 渐稀、渐矮、渐细，混入断柱；个别长柱倾倒）
bx0, bx1, by0, by1 = poly_bounds(ZONE13)
R2 = [r_.get("r14_pts", r_["pts"]) for r_ in S["route"] if r_["layer"] == "L2"][0]
TRW = 130.0
FP13 = scatter_footprints("L2", (bx0 - TRW, bx1 + TRW, by0 - TRW, by1 + TRW))
pole_n = 0
xx = bx0 - TRW + 5
while xx < bx1 + TRW:
    yy = by0 - TRW + 5
    while yy < by1 + TRW:
        px, py = xx + r13.uniform(-6, 6), yy + r13.uniform(-6, 6); yy += r13.uniform(14, 22)
        inside = pip(px, py, ZONE13)
        dz_ = 0.0 if inside else poly_edge_dist(px, py, ZONE13)
        if dz_ > TRW or (not inside and (r13.random() > (1 - dz_ / TRW) ** 1.4 or not on_plate(px, py, "L2") or kept("L2", px, py, 4)
                                          or any(f[0] - 3 < px < f[1] + 3 and f[2] - 3 < py < f[3] + 3 for f in FP13))):
            continue
        if math.hypot(px - CX, py - CY) < 7 or (Vector((px, py)) - RU).length < 34:
            continue
        rel = Vector((px - CX, py - CY)); dd = rel.length; ang = abs(math.atan2(dv.x * rel.y - dv.y * rel.x, dv.dot(rel)))
        if dd < 62 and ang < math.radians(22) and not (ang > math.radians(12) and r13.random() < 0.35):
            continue                                                                       # 视线锥里留空，只在两侧放几根近柱
        if any(seg_dist(px, py, a_, b_) < 5 for a_, b_ in zip(R2, R2[1:])):
            continue
        fo = 1 - dz_ / TRW                                                                 # 1 林内 → 0 过渡带外缘
        r_ = math.exp(r13.uniform(math.log(0.45), math.log(2.0))) * (0.6 + 0.4 * fo)
        h_ = r13.uniform(70, 170) * (0.6 + 0.4 * r_ / 2.0) * (0.35 + 0.65 * fo)
        top_ = min(ceiling(px, py, ZG) - 2, ZG + h_)
        lean = Vector((r13.uniform(-1, 1), r13.uniform(-1, 1), 0)) * (r13.uniform(2, 9) if r13.random() < 0.12 else 0)
        v = r13.random()
        if v < 0.08 + 0.25 * (1 - fo):                                                     # 断柱（越往外越多）
            top_ = ZG + r13.uniform(4, 25)
        elif v < 0.12 + 0.25 * (1 - fo) and h_ > 60:                                        # 倾倒：长柱斜着，搭在别的柱子上
            a_ = r13.uniform(0, 6.283); t_ = math.radians(r13.uniform(18, 42))
            top_v = Vector((px, py, ZG)) + Vector((math.sin(t_) * math.cos(a_), math.sin(t_) * math.sin(a_), math.cos(t_))) * h_
            add_cyl(bP, (px, py, ZG - 0.5), top_v, r_, seg=10 if r_ > 1 else 7)
            pole_n += 1; continue
        elif v < 0.145 + 0.25 * (1 - fo) and h_ > 50:                                       # 倒在地上：残桩 + 躺着的柱身
            hs = r13.uniform(3, 12); a_ = r13.uniform(0, 6.283)
            add_cyl(bP, (px, py, ZG - 0.5), (px, py, ZG + hs), r_, seg=8)
            p0 = Vector((px + math.cos(a_) * 3, py + math.sin(a_) * 3, ZG + r_)); p1 = p0 + Vector((math.cos(a_), math.sin(a_), 0)) * (h_ - hs)
            add_cyl(bP, p0, p1, r_, seg=8)
            pole_n += 1; continue
        add_cyl(bP, (px, py, ZG - 0.5), (px + lean.x, py + lean.y, top_), r_, seg=10 if r_ > 1 else 7)
        pole_n += 1
    xx += r13.uniform(14, 22)

for (ang_d, dist_, r_) in ((36, 15, 1.9), (27, 34, 1.6), (15, 50, 1.2), (-34, 18, 2.0), (-27, 42, 1.6)):   # 截图前景框住画面的几根粗柱
    a_ = AZ + math.radians(ang_d); px, py = CX + math.cos(a_) * dist_, CY + math.sin(a_) * dist_
    add_cyl(bP, (px, py, ZG - 0.5), (px, py, ZG + 150), r_, seg=12)
# ------------------------------------------------------------------ 地面碎块（不做积水，水单独渲染）
for k in range(30):
    px, py = r13.uniform(bx0, bx1), r13.uniform(by0, by1)
    add_box(bX, (px, py, ZG + 0.2), (r13.uniform(4, 14), r13.uniform(3, 10), 0.4), r13.uniform(0, 3))
print("   13 rain: poles", pole_n)
mk("13 立柱林", bP, c13, COL["pillar"]); mk("13 残骸", bR, c13, COL["concrete"]); mk("13 残骸_暗部", bK, c13, COL["black"])
mk("13 杂物", bX, c13, COL["steel"])
