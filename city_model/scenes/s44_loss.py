# -*- coding: utf-8 -*-
# 44 丧失（截图“44 丧失”是漫画分格；第6卷 第44话：履带摩托报废）。画面：一块巨大的倾倒楼板斜压下来，板上积雪、前沿挂着冰柱；
# 板下压着一栋破楼（暗的窗洞、破开的墙），右下有台阶通到板下；地上积雪、碎块。履带摩托停在板下。
# 替换占位“44 丧失”（主脚本里它的 R 调用照常跑）。
PLACEHOLDER_OFF.add("44 丧失")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
r44 = random.Random(4401)
c44 = lc("L5", "精修")
bSl, bSn, bI, bB, bBw, bX = (bmesh.new() for _ in range(6))      # 楼板 / 积雪 / 冰柱 / 破楼 / 窗洞 / 杂物
X, Y, Z5 = P(44)
A_, B_ = Vector((X - 70, Y + 40, Z5 + 55)), Vector((X + 40, Y - 10, Z5 + 2))   # 同占位：大倾倒楼板
add_beam(bSl, A_, B_, 70, 8)
d_ = (B_ - A_).normalized(); n_ = Vector((-d_.y, d_.x, 0)).normalized(); up = d_.cross(n_).normalized()
if up.z < 0:
    up = -up
add_beam(bSn, A_ + up * 4.6, B_ + up * 4.6, 66, 1.2)               # 板上积雪
for k in range(10):                                                 # 积雪的波纹
    t = r44.uniform(0.1, 0.9); q = A_ + (B_ - A_) * t + n_ * r44.uniform(-28, 28) + up * 5.2
    add_box(bSn, q, (r44.uniform(4, 10), r44.uniform(2, 5), 0.8), r44.uniform(0, 3))
for k in range(90):                                                 # 冰柱：挂在楼板高的那一半的两条长边和高端边上
    e = r44.random()
    if e < 0.35:
        q = A_ + n_ * r44.uniform(-34, 34) - up * 4
    else:
        t = r44.uniform(0.0, 0.55); q = A_ + (B_ - A_) * t + n_ * (35 if e < 0.67 else -35) - up * 4
    L_ = r44.uniform(1.5, 7)
    add_cyl(bI, q, q - Vector((0, 0, L_)), r44.uniform(0.25, 0.6), seg=6, r2=0.05)
add_beam(bSl, (X - 60, Y - 30, Z5 + 30), (X + 10, Y + 50, Z5 + 1), 40, 6)   # 第二块斜板（同占位）
# 板下的破楼：带窗洞的立面、破开的一角
BX, BY = X - 40, Y + 5
add_box(bB, (BX, BY, Z5 + 14), (34, 20, 28))
for i in range(5):
    for j in range(5):
        if r44.random() < 0.85:
            add_box(bBw, (BX - 13 + i * 6.5, BY - 10.1, Z5 + 3 + j * 5.2), (3.4, 0.4, 3.2))
for k in range(10):                                                 # 墙脚的碎块和雪堆
    add_box(bX, (BX + r44.uniform(-25, 25), BY - r44.uniform(12, 25), Z5 + 1), (r44.uniform(2, 6), r44.uniform(2, 5), r44.uniform(1, 3)), r44.uniform(0, 3))
for k in range(8):                                                  # 右下通到板下的台阶
    add_box(bB, (X + 20 + k * 1.6, Y - 30, Z5 + 0.35 * (8 - k)), (1.6, 12, 0.7 * (8 - k)))
# 履带摩托（第44话，第6卷 p076–081）：原型 Kettenkrad（第1卷 p162“摩托履带车图解”），全长约 3 m、宽 1 m。
#   这里有意做成完好的车（与原作不同）：发动机盖盖着，地上不摆零件和工具，后斗放行李（小油桶、木箱、捆好的帆布卷）。
#   原作 p076–077：气缸裂了、转轴也不行了，发动机盖拆开，零件和油桶、罐子摆了一地；后斗被当成浴缸（“这么一看，确实很像浴缸”）。
#   p080–081 跨页（截图 44 是右页）：车停在倾倒楼板左前方的雪地上，后斗里两人泡澡冒着热气，车旁一个汽油桶、一只木箱、插在雪里的管子。
#   所以车放在 44 机位画面的左外侧（截图只截了右页），另加检查机位“44 丧失（履带摩托）”看整张跨页。
from mathutils import Matrix
COL.setdefault("ketten", (0.40, 0.42, 0.36, 1))
COL.setdefault("track", (0.16, 0.16, 0.15, 1))
COL.setdefault("water", (0.30, 0.42, 0.48, 1))
kH, kT, kM, kW = (bmesh.new() for _ in range(4))                    # 车体（局部坐标）/ 履带与轮 / 金属件 / 后斗里的水
KX, KY, KA = -670.6, 1164.3, math.radians(-135)                     # 车头朝西南：从跨页机位看是侧面、车头朝右（p080）
def kb(bm_, u, v, w, su, sv, sw):                                   # 局部坐标下的盒子：u 车头、v 左、w 上
    add_box(bm_, (u, v, w), (su, sv, sw))
def kc(bm_, p0, p1, r, seg=14):
    add_cyl(bm_, p0, p1, r, seg=seg)
# 车身：前部发动机罩（斜面）+ 驾驶座 + 后斗；两侧挡泥板，外挂储物箱（p162“安装在外面的收纳栏”）
kb(kH, -0.25, 0, 0.62, 2.1, 0.62, 0.52)                             # 下车体（夹在两条履带中间）
kb(kH, 0.62, 0, 0.88, 0.5, 0.62, 0.12)                              # 前甲板
for s_ in (-1, 1):                                                  # 挡泥板 + 外侧储物箱
    kb(kH, -0.25, s_ * 0.44, 0.93, 2.15, 0.26, 0.05)
    kb(kH, -0.45, s_ * 0.58, 0.78, 1.45, 0.16, 0.30)
    kb(kH, 0.85, s_ * 0.44, 0.78, 0.35, 0.26, 0.04)                 # 前挡泥板（斜下）
kb(kH, -0.95, 0, 0.98, 0.7, 0.62, 0.06)                             # 后斗底
for s_ in (-1, 1):                                                  # 后斗四壁（“浴缸”）
    kb(kH, -0.95, s_ * 0.32, 1.18, 0.7, 0.05, 0.40)
kb(kH, -1.31, 0, 1.18, 0.05, 0.68, 0.40); kb(kH, -0.59, 0, 1.18, 0.05, 0.68, 0.40)
# 后斗里放行李——竖着的小油桶、木箱、横放的帆布卷
kc(kM, (-1.08, 0.13, 1.01), (-1.08, 0.13, 1.50), 0.17, 14); kc(kM, (-1.08, 0.13, 1.50), (-1.08, 0.13, 1.53), 0.15, 14)
kb(kW, -0.80, -0.10, 1.20, 0.34, 0.36, 0.40); kb(kW, -0.80, -0.10, 1.40, 0.36, 0.38, 0.02)
kc(kH, (-0.95, -0.30, 1.52), (-0.95, 0.30, 1.52), 0.11, 10)
for v_ in (-0.18, 0.18):                                            # 捆帆布卷的绳
    kc(kM, (-0.95, v_ - 0.01, 1.52), (-0.95, v_ + 0.01, 1.52), 0.12, 10)
kb(kH, -0.25, 0, 1.12, 0.5, 0.45, 0.14); kb(kH, -0.42, 0, 1.30, 0.12, 0.42, 0.30)   # 驾驶座和靠背
kb(kH, 0.15, 0, 0.98, 0.50, 0.62, 0.16)                             # 发动机盖盖着
kb(kH, 0.43, 0, 0.95, 0.10, 0.58, 0.10)
for v_ in (-0.2, 0.0, 0.2):                                         # 盖上的散热百叶
    kb(kM, 0.15, v_, 1.065, 0.36, 0.05, 0.01)
kb(kH, -1.55, 0, 1.05, 0.40, 0.80, 0.06)                            # 尾部货架
for v_ in (-0.36, 0.36):                                            # 货架上的备用油罐（p162“储备汽油罐”）
    kb(kH, -1.58, v_, 1.30, 0.32, 0.18, 0.45)
for v_ in (-0.40, 0.40):                                            # 管架：从后斗两侧拱起
    kc(kM, (-1.30, v_, 1.0), (-1.20, v_, 1.75), 0.025, 6); kc(kM, (-1.20, v_, 1.75), (-0.75, v_, 1.80), 0.025, 6)
    kc(kM, (-0.75, v_, 1.80), (-0.62, v_, 1.0), 0.025, 6)
kc(kM, (-1.20, -0.40, 1.75), (-1.20, 0.40, 1.75), 0.025, 6)
# 履带：上下两段 + 前后弧（用短圆柱近似）+ 交错的大负重轮（每侧 4 个，内外交错）+ 前驱动轮 + 后诱导轮
for s_ in (-1, 1):
    v0 = s_ * 0.44
    kb(kT, -0.30, v0, 0.04, 1.55, 0.22, 0.06); kb(kT, -0.30, v0, 0.78, 1.70, 0.22, 0.05)
    for uc, rr, a0, a1 in ((0.50, 0.37, -1.5708, 1.5708), (-1.10, 0.37, 1.5708, 4.7124)):   # 前后两端绕轮的弧（一节一节的履带板）
        for j in range(8):
            a_ = a0 + (a1 - a0) * (j + 0.5) / 8
            q = Matrix.Translation((uc + rr * math.cos(a_), v0, 0.41 + rr * math.sin(a_))) @ Matrix.Rotation(-a_, 4, "Y")
            for vv in bmesh.ops.create_cube(kT, size=1.0)["verts"]:
                vv.co = q @ Vector((vv.co.x * 0.06, vv.co.y * 0.22, vv.co.z * 0.16))
    for j in range(14):                                                    # 下段履带的齿
        kb(kT, -1.0 + j * 0.11, v0, 0.085, 0.04, 0.22, 0.04)
    for k in range(4):
        u_ = 0.22 - k * 0.37; vo = v0 + (0.06 if k % 2 else -0.06) * s_
        kc(kM, (u_, vo - 0.05, 0.33), (u_, vo + 0.05, 0.33), 0.28, 16)
        kc(kT, (u_, vo - 0.07, 0.33), (u_, vo + 0.07, 0.33), 0.07, 8)    # 轮毂
        for j in range(5):                                                 # 轮辐孔（暗）
            a_ = j * 1.2566
            q = (u_ + 0.16 * math.cos(a_), vo + s_ * 0.055, 0.33 + 0.16 * math.sin(a_))
            add_box(kT, q, (0.07, 0.01, 0.07))
    kc(kM, (0.50, v0 - 0.08, 0.40), (0.50, v0 + 0.08, 0.40), 0.20, 12)     # 驱动轮
# 前叉 + 前轮 + 车把 + 车灯（p162 前视图）
kc(kM, (0.95, 0, 1.15), (1.32, 0, 0.32), 0.035, 8)
for s_ in (-1, 1):
    kc(kM, (1.00, s_ * 0.08, 1.05), (1.33, s_ * 0.08, 0.30), 0.025, 6)
kc(kT, (1.33, -0.06, 0.30), (1.33, 0.06, 0.30), 0.30, 18); kc(kM, (1.33, -0.07, 0.30), (1.33, 0.07, 0.30), 0.09, 10)
kb(kM, 1.22, 0, 0.62, 0.30, 0.16, 0.04)                              # 前挡泥板
kc(kM, (0.93, -0.38, 1.22), (0.93, 0.38, 1.22), 0.02, 6); kc(kM, (0.93, 0, 1.08), (0.93, 0, 1.22), 0.03, 6)
kc(kM, (1.02, 0, 1.02), (1.10, 0, 1.02), 0.08, 10)                   # 车灯
# 放到场景里：车头朝 KA，略向右后方陷进雪里（倾 2°、仰 1.5°），整体放大 1.0
Mk = Matrix.Translation((KX, KY, Z5 - 0.12)) @ Matrix.Rotation(KA, 4, "Z") @ Matrix.Rotation(math.radians(2.0), 4, "X") @ Matrix.Rotation(math.radians(-1.5), 4, "Y")
for bm_ in (kH, kT, kM, kW):
    bmesh.ops.transform(bm_, matrix=Mk, verts=bm_.verts)
def kw(u, v):                                                        # 局部 → 世界（地面上的散件用）
    q = Mk @ Vector((u, v, 0)); return q.x, q.y
# 车是完好的，地上不摆拆下的零件和工具。随机数流 r44 到此为止，后面没有用到。
mk("44 履带摩托 车体", kH, c44, COL["ketten"]); mk("44 履带摩托 履带", kT, c44, COL["track"])
mk("44 履带摩托 金属件", kM, c44, COL["steel"]); mk("44 履带摩托 行李木箱", kW, c44, (0.45, 0.36, 0.26, 1))
# 上面的简单楼板/破楼只用来保持随机数流 r44 的抽取顺序，几何丢弃，下面重做。
for bm_ in (bSl, bSn, bI, bB, bBw, bX):
    bm_.free()

# ================================================================== 精修（截图 44 = 第6卷 PDF p085；跨页左页 p084）
# 以截图机位为参照的局部坐标：d 向前（深度）、x 向画面右、z 绝对标高。
q44 = random.Random(4417)
_C = S["cameras"]["list"][[c["name"] for c in S["cameras"]["list"]].index("44 丧失")]
_C0 = Vector(_C["loc"]); _T0 = Vector(_C["look"])
_f = Vector((_T0.x - _C0.x, _T0.y - _C0.y, 0)).normalized(); _r = Vector((_f.y, -_f.x, 0))
def W(d, x, z):
    q = _C0 + _f * d + _r * x; return Vector((q.x, q.y, z))
cS, cC, cK, cB, cN, cI, cM, cP = (bmesh.new() for _ in range(8))   # 楼板（混凝土）/ 楼板下的残余（钢）/ 暗部 / 楼 / 雪 / 冰棱 / 机械 / 管子
def box_frame(bm_, o, ax, ay, az, sx, sy, sz):
    """以 o 为中心、轴 ax/ay/az（单位向量）的长方体"""
    vs = []
    for (i, j, k) in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
        vs.append(bm_.verts.new(o + ax * (i * sx / 2) + ay * (j * sy / 2) + az * (k * sz / 2)))
    for f_ in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        bm_.faces.new([vs[i] for i in f_])

# ---------------------------------------------------------------- 倒下的楼板：顶面朝镜头、向画面右上方斜着升起
#   下沿压在破楼上（雪檐 + 冰棱），上沿碎成梳齿（面板剥落，肋梁伸出，长短不一，带钢筋）；板厚约 6 m（面板 1.6 + 肋 4.4），板底有横梁、桁架和管线残余。
SL0 = W(56, 2, 901.0)                                                   # 下沿中点
SA = (_r + _f * 0.22).normalized()                                       # 沿下沿方向（画面左 → 右）
_h = (_f * 0.55 + _r * 0.55).normalized(); SS = (_h * 0.64 + Vector((0, 0, 0.77))).normalized()   # 上坡方向（约 50°）
SN = SA.cross(SS).normalized()
if SN.dot(_C0 - SL0) < 0:
    SN = -SN                                                             # 顶面朝镜头
HW_, BAY, TD, TR_ = 52.0, 4.2, 1.6, 4.4
nb_ = int(2 * HW_ / BAY)
for i in range(nb_):
    u = -HW_ + (i + 0.5) * BAY
    Ld = 22 + 5 * math.sin(i * 0.37) + q44.uniform(-4, 4)               # 面板长度（上沿参差）
    if abs(u) > HW_ - 8:
        Ld -= q44.uniform(8, 20)                                         # 两端缺角
    o = SL0 + SA * u + SS * (Ld / 2)
    box_frame(cS, o, SA, SS, SN, BAY + 0.02, Ld, TD)                     # 面板条
    Lr = Ld + (q44.uniform(2, 6) if q44.random() < 0.2 else q44.uniform(10, 32))   # 肋梁（梳齿）：比面板长
    if q44.random() < 0.1:
        Lr = Ld - 2                                                      # 个别肋断在面板里
    rb = SL0 + SA * (u + BAY / 2 - 1.1) - SN * (TD / 2 + TR_ / 2)
    SSi = (SS + SA * q44.uniform(-0.06, 0.06) + SN * q44.uniform(-0.05, 0.08)).normalized()   # 每根齿的方向略有散开
    bent = None
    if q44.random() < 0.3:                                               # 一部分齿压弯了：最后一段折向下
        k_ = Lr * q44.uniform(0.75, 0.9); box_frame(cS, rb + SS * (k_ / 2), SA, SS, SN, 2.2, k_, TR_)
        e0 = rb + SS * k_; dn = (SS * 0.5 - SN * 0.5 - Vector((0, 0, 0.6))).normalized(); l2 = Lr - k_ + 2
        box_frame(cS, e0 + dn * (l2 / 2), SA, dn, dn.cross(SA).normalized(), 2.2, l2, TR_)
        bent = (k_, e0, dn, l2)
    else:
        box_frame(cS, rb + SSi * (Lr / 2), SA, SSi, SSi.cross(SA).normalized() * (1 if SSi.cross(SA).dot(SN) > 0 else -1), 2.2, Lr, TR_)
    if Lr - Ld > 10 and q44.random() < 0.35:                            # 齿上还挂着一块没掉的面板
        t2 = q44.uniform(Ld + 3, Lr - 4); _du = q44.uniform(-0.8, 0.8); _bw = BAY * q44.uniform(0.8, 1.6); _bl = q44.uniform(2.5, 6)
        # 面板搭在这根齿上（沿齿的方向、压在齿的顶面上），齿略微散开时面板也不会悬空
        if bent is None or t2 < bent[0] - _bl:
            _ax = SS if bent is not None else SSi; _nn = _ax.cross(SA).normalized() * (1 if _ax.cross(SA).dot(SN) > 0 else -1)
            box_frame(cS, rb + _ax * t2 + SA * _du * 0.3 + _nn * (TR_ / 2 + TD / 2 - 0.2), SA, _ax, _nn, _bw, _bl, TD)
    tip = rb + SSi * Lr if bent is None else bent[1] + bent[2] * (bent[3] - 1.0)   # 压弯的齿：钢筋从折下去那段的端头伸出
    for k in range(q44.randint(2, 4)):                                   # 钢筋：从齿端和面板断口伸出
        a0_ = tip + SA * q44.uniform(-0.6, 0.6) + SN * q44.uniform(-2, 2)
        add_beam(cC, a0_, a0_ + SS * q44.uniform(1.5, 5) + SN * q44.uniform(-1.5, 1.0) + SA * q44.uniform(-1, 1), 0.12)
    for k in range(2):
        a0_ = SL0 + SA * (u + q44.uniform(-1.8, 1.8)) + SS * Ld + SN * q44.uniform(-0.6, 0.6)
        add_beam(cC, a0_, a0_ + SS * q44.uniform(1, 3.5) - SN * q44.uniform(0, 1.2), 0.1)
    # 雪：面板顶面一层（比面板短一些），齿顶一条
    box_frame(cN, o + SN * (TD / 2 + 0.35) - SS * q44.uniform(0, 3), SA, SS, SN, BAY - 0.2, Ld * q44.uniform(0.75, 0.95), 0.7)
    if Lr - Ld > 3:
        box_frame(cN, rb + SS * ((Ld + Lr) / 2) + SN * (TR_ / 2 + 0.25), SA, SS, SN, 2.0, (Lr - Ld) * 0.8, 0.6)
for k in range(5):                                                       # 横梁（板底，跨过肋）
    t_ = 3 + k * 7.0
    box_frame(cS, SL0 + SS * t_ - SN * (TD / 2 + TR_ * 0.6), SA, SS, SN, 2 * HW_ - q44.uniform(4, 16), 1.6, TR_ * 1.2)
box_frame(cS, SL0 - SN * (TD / 2 + 1.0) + SS * 0.8, SA, SS, SN, 2 * HW_, 2.0, TD + 2.4)   # 下沿边梁（厚度露在镜头前）
for k in range(4):                                                       # 板底桁架残余 + 管线（有的断了垂下来）
    t_ = 5 + k * 6; b0 = SL0 + SS * t_ - SN * (TD / 2 + TR_ + 1.2)
    L_ = 2 * HW_ * q44.uniform(0.4, 0.8); u0 = q44.uniform(-HW_, HW_ - L_)
    add_beam(cC, b0 + SA * u0, b0 + SA * (u0 + L_), 0.5)
    for j in range(int(L_ // 5)):
        p_ = b0 + SA * (u0 + j * 5)
        add_beam(cC, p_, p_ + SA * 5 + SN * 1.8 * (1 if j % 2 else -1) * 0.5 - SN * 0.9, 0.3)
    pp = SL0 + SS * (t_ + 4) - SN * (TD / 2 + TR_ + 2.5)
    add_cyl(cP, pp + SA * q44.uniform(-HW_, -10), pp + SA * q44.uniform(0, HW_), q44.uniform(0.5, 1.1), seg=10)
    if q44.random() < 0.6:
        e_ = pp + SA * q44.uniform(-20, 20); add_cyl(cP, e_, e_ - Vector((0, 0, q44.uniform(6, 16))) + SA * q44.uniform(-3, 3), 0.6, seg=8)
for k in range(110):                                                     # 冰棱：下沿和齿端
    if k < 70:
        q = SL0 + SA * q44.uniform(-HW_, HW_) - SN * q44.uniform(0, TD + 2) - SS * 0.2
    else:
        u = -HW_ + (q44.randrange(nb_) + 0.5) * BAY; q = SL0 + SA * u + SS * q44.uniform(26, 55) - SN * (TD / 2 + TR_)
    L_ = q44.uniform(1.5, 9) if k < 70 else q44.uniform(1, 4)
    add_cyl(cI, q, q - Vector((0, 0, L_)), q44.uniform(0.25, 0.7), seg=6, r2=0.05)
box_frame(cN, SL0 + SN * (TD / 2 + 0.6) - SS * 0.6, SA, SS, SN, 2 * HW_ - 2, 2.4, 1.6)  # 下沿雪檐（鼓出来一圈）


# ---------------------------------------------------------------- 压在下面的楼
ZG = Z5
def facade_bld(cx, d, w, dep, h, lean, rz_extra, kind):
    """面朝镜头的楼：后墙实体 + 立面（窗格/百叶），整体向画面右（lean>0）或左歪；kind = 'grid' 或 'louver'"""
    ax = (SA * math.cos(rz_extra) + _f * math.sin(rz_extra)).normalized(); ay = ax.cross(Vector((0, 0, 1))).normalized()
    if ay.dot(_f) < 0:
        ay = -ay                                                         # ay 指向远离镜头
    up = (Vector((0, 0, 1)) * math.cos(lean) + ax * math.sin(lean)).normalized()
    base = W(d, cx, ZG - 1)
    box_frame(cB, base + up * (h / 2) + ay * (dep / 2 + 0.4), ax, ay, up, w, dep, h)          # 楼身
    fz = base - ay * 0.1                                                  # 立面在前表面
    box_frame(cK, fz + up * (h / 2) + ay * 0.15, ax, ay, up, w - 1.0, 0.3, h - 1)            # 暗的底（窗洞、洞口）
    if kind == "grid":
        nc, fh_ = 5, 3.6; cw = (w - 1.2) / nc
        crush = (q44.randint(2, 4), )                                     # 塌掉的楼层带
        for j in range(int(h // fh_)):
            zc_ = (j + 0.5) * fh_
            if j in (crush[0], crush[0] + 1):
                box_frame(cB, fz + up * zc_ - ay * 0.4 + ax * q44.uniform(-2, 2), ax, ay, up, w * q44.uniform(0.5, 0.9), 1.4, 1.2)   # 压扁的楼板
                continue
            box_frame(cB, fz + up * (j * fh_), ax, ay, up, w, 0.9, 0.6)   # 楼层线
            for i in range(nc + 1):
                box_frame(cB, fz + up * zc_ + ax * (-w / 2 + 0.6 + i * cw), ax, ay, up, 0.55, 0.8, fh_)   # 竖梃
            for i in range(nc):
                v_ = q44.random(); c_ = fz + up * zc_ + ax * (-w / 2 + 0.6 + (i + 0.5) * cw) + ay * 0.1
                if v_ < 0.3:
                    box_frame(cB, c_, ax, ay, up, cw - 0.6, 0.3, fh_ - 0.7)                        # 封死的板
                elif v_ < 0.55:
                    for k in range(3):                                                             # 白色百叶板
                        box_frame(cN, c_ + up * (-1.0 + k * 1.0) - ay * 0.2, ax, ay, (up - ay * 0.6).normalized(), cw - 0.8, 0.2, 0.75)
                # 其余：黑洞（暗底露出来）
    else:
        nb2 = int(h // 4.4)
        for j in range(nb2):                                              # 横向百叶板带：每条板带下面一道黑缝，边缘锯齿
            zc_ = 1.5 + j * 4.4
            tilt = (up - ay * 0.35).normalized()
            box_frame(cB, fz + up * (zc_ + 1.4) - ay * 0.6, ax, ay, tilt, w - 1.0, 0.5, 2.6)
            for k in range(int(w // 1.6)):
                if q44.random() < 0.5:
                    box_frame(cB, fz + up * (zc_ + 0.05) + ax * (-w / 2 + 1 + k * 1.6) - ay * 0.8, ax, ay, up, 0.5, 0.4, q44.uniform(0.3, 0.9))
    for k in range(10):                                                   # 墙体碎块
        q = base + ax * q44.uniform(-w / 2, w / 2) - ay * q44.uniform(0.5, 6) + Vector((0, 0, 0.5))
        add_box(cB, q, (q44.uniform(1, 4), q44.uniform(1, 3), q44.uniform(0.6, 2.5)), q44.uniform(0, 3))
    return base, up, ax, ay
facade_bld(-19, 46, 20, 18, 30, math.radians(7), -0.12, "grid")          # 左：带窗格的楼，向右歪
facade_bld(20, 52, 20, 16, 24, math.radians(-10), 0.18, "louver")        # 右：横百叶的楼，向左歪
facade_bld(4, 72, 20, 14, 18, math.radians(3), 0.05, "grid")             # 中后：板下的第三栋，大半被压住
# 中间的巨大斜墩（积雪）：从地面斜着顶到板下
p0_, p1_ = W(48, -6, ZG - 2), W(62, 6, 912)
add_beam(cB, p0_, p1_, 9, 9)
dd_ = (p1_ - p0_).normalized(); sd_ = dd_.cross(Vector((0, 0, 1))).normalized(); upn = sd_.cross(dd_).normalized()
if upn.z < 0:
    upn = -upn
add_beam(cN, p0_ + upn * 4.8 + dd_ * 2, p1_ + upn * 4.8 - dd_ * 4, 9.4, 1.0)   # 墩顶的雪
add_sphere(cN, W(48, -5, ZG), 5, 0.4)                                    # 墩脚雪堆

# ---------------------------------------------------------------- 左页（p084）：齿轮机械、粗管、斜插的梳齿板、乱梁
gc = W(84, -78, 912); gax = _f                                           # 竖立的大齿轮（轮面朝镜头）
gu, gv = SA, Vector((0, 0, 1))
add_cyl(cM, gc - gax * 1.2, gc + gax * 1.2, 14, seg=32)
for k in range(40):                                                      # 轮齿
    a_ = k * 2 * math.pi / 40
    box_frame(cM, gc + gu * (14.8 * math.cos(a_)) + gv * (14.8 * math.sin(a_)), gu * math.cos(a_) + gv * math.sin(a_), gax, (gv * math.cos(a_) - gu * math.sin(a_)), 2.0, 2.4, 1.4)
add_cyl(cM, gc - gax * 4, gc + gax * 4, 2.2, seg=12)                      # 轴
add_cyl(cM, gc + gu * 9 - gv * 9 - gax * 1.5, gc + gu * 9 - gv * 9 + gax * 1.5, 5, seg=20)   # 啮合的小齿轮
for s_ in (-1, 1):                                                       # 机架
    add_beam(cM, gc + gu * s_ * 16 - Vector((0, 0, 32)), gc + gu * s_ * 12 + Vector((0, 0, 18)), 1.6)
add_beam(cM, gc + gu * -16 + Vector((0, 0, 18)), gc + gu * 16 + Vector((0, 0, 18)), 1.8)
rk = W(70, -58, ZG)                                                      # 竖向齿条（p084 上方中间那根）
add_box(cM, (rk.x, rk.y, ZG + 26), (2.5, 2.5, 52))
for k in range(26):
    add_box(cM, (rk.x + _r.x * 1.6, rk.y + _r.y * 1.6, ZG + 2 + k * 2), (1.2, 1.2, 1.0))
for (a_, b_, rp) in (((96, -130, 920), (58, -46, 909), 2.4), ((62, -118, 899), (82, -50, 905), 1.9), ((40, -90, 894), (50, -50, 892), 1.4)):   # 粗管（积雪）
    A2, B2 = W(*a_), W(*b_)
    add_cyl(cP, A2, B2, rp, seg=14)
    add_beam(cN, A2 + Vector((0, 0, rp + 0.2)), B2 + Vector((0, 0, rp + 0.2)), rp * 1.4, 0.6)
    for k in range(3):                                                   # 管卡 / 法兰
        q = A2 + (B2 - A2) * (0.2 + 0.3 * k); add_cyl(cP, q - (B2 - A2).normalized() * 0.4, q + (B2 - A2).normalized() * 0.4, rp + 0.5, seg=14)
    _dg44 = ray_dg(); sd_ = Vector((-(B2 - A2).y, (B2 - A2).x, 0)).normalized()
    for t_ in (0.2, 0.8):                                                # 人字形支架落到地上，柱脚向下打射线找地面
        q = A2.lerp(B2, t_) - Vector((0, 0, rp + 0.3))
        for s_ in (-1, 1):
            f_ = q + sd_ * s_ * (rp + 4); h_ = ray_down(_dg44, f_.x, f_.y, q.z - 1, 200)
            if h_:
                add_beam(cM, q + sd_ * s_ * 0.6, Vector((f_.x, f_.y, h_[0] - 0.3)), 0.8)
        add_beam(cM, q - sd_ * (rp + 0.8), q + sd_ * (rp + 0.8), 0.8, 0.6)
cb0 = W(38, -88, ZG)                                                     # 斜插的梳齿板堆（左页左侧）
for k in range(9):
    lean = math.radians(q44.uniform(50, 66)); L_ = q44.uniform(18, 32)
    o = cb0 + SA * (k * 2.8)
    tip = o + (SA * 0.35 + _f * 0.25).normalized() * L_ * math.cos(lean) + Vector((0, 0, L_ * math.sin(lean)))
    add_beam(cS, o, tip, 2.3, 0.9)
    add_beam(cN, o + Vector((0, 0, 0.7)), tip + Vector((0, 0, 0.7)), 2.0, 0.35)
for k in range(16):                                                      # 横七竖八的梁和板
    a2 = W(q44.uniform(30, 95), q44.uniform(-120, -40), ZG + q44.uniform(0, 30))
    b2 = a2 + Vector((q44.uniform(-25, 25), q44.uniform(-25, 25), q44.uniform(-12, 12)))
    if b2.z < ZG - 1:
        b2.z = ZG - 1
    # 梁躺在雪地上（一端略垫高，像搭在别的构件上）；随机数照常消耗，抽取顺序不变
    _lift = min(3.0, abs(b2.z - a2.z) * 0.15)
    a2 = Vector((a2.x, a2.y, ZG + 0.6)); b2 = Vector((b2.x, b2.y, ZG + 0.6 + _lift))
    if any(seg_dist(q_[0], q_[1], (a2.x, a2.y), (b2.x, b2.y)) < 4.0 for r_ in S["route"] if r_["layer"] in ("L5", "L5U") for q_ in r_["pts"]):
        continue                                                         # 躺下来会横在路线上的不放（随机数已经取过了）
    if k < 10:
        add_beam(cC, a2, b2, q44.uniform(0.8, 1.8), q44.uniform(1.2, 2.5))
    else:
        add_beam(cS, a2, b2, q44.uniform(4, 9), 0.8)
for k in range(5):                                                       # 压弯的构件：两段折线
    a2 = W(q44.uniform(25, 70), q44.uniform(-100, -10), ZG); m2 = a2 + Vector((q44.uniform(-6, 6), q44.uniform(-6, 6), q44.uniform(8, 18)))
    b2 = m2 + Vector((q44.uniform(-10, 10), q44.uniform(-10, 10), q44.uniform(-14, -4)))
    add_beam(cC, a2, m2, 1.0, 1.4); add_beam(cC, m2, b2, 1.0, 1.4)
for k in range(40):                                                      # 近处的小件（半埋在雪里）
    q = W(q44.uniform(12, 45), q44.uniform(-55, 40), ZG - 0.3)
    if (Vector((q.x, q.y)) - Vector((KX, KY))).length < 6:
        continue
    add_box(cB if k % 3 else cC, q, (q44.uniform(0.4, 2.2), q44.uniform(0.3, 1.6), q44.uniform(0.3, 1.4)), q44.uniform(0, 3))
for k in range(6):                                                       # 插在雪里的杆子
    q = W(q44.uniform(15, 50), q44.uniform(-30, 35), ZG - 0.5)
    add_beam(cC, q, q + Vector((q44.uniform(-0.3, 0.3), q44.uniform(-0.3, 0.3), q44.uniform(1.5, 4))), 0.15)
# ---------------------------------------------------------------- 地面积雪：楼脚和构件脚下的雪堆
for (d, x, r_) in ((46, -38, 5), (44, -16, 3.5), (52, 20, 4.5), (52, 44, 5), (62, -60, 6), (72, -100, 7), (42, -95, 5), (66, 26, 4)):
    add_sphere(cN, W(d, x, ZG - 0.6), r_, 0.28)
for k in range(24):
    q = W(q44.uniform(20, 90), q44.uniform(-110, 50), ZG - 0.4)
    if (Vector((q.x, q.y)) - Vector((KX, KY))).length > 8:
        add_sphere(cN, q, q44.uniform(1.2, 3.5), 0.3)
mk("44 倾倒楼板", cS, c44, COL["concrete"]); mk("44 板底残余与钢筋", cC, c44, COL["steel"]); mk("44 暗部", cK, c44, COL["black"])
mk("44 压在下面的楼", cB, c44, COL["concrete"]); mk("44 积雪", cN, c44, COL["snow"]); mk("44 冰棱", cI, c44, COL["snow"])
mk("44 齿轮机械", cM, c44, COL["steel"]); mk("44 粗管", cP, c44, COL.get("pipe", COL["steel"]))
