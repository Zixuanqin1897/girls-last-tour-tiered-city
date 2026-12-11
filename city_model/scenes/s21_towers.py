# -*- coding: utf-8 -*-
# 联络塔细化：
#  · 08 号（第21话「螺旋」，第3卷 p086–101，考证 Q5）：细塔，内部螺旋坡道 + 中心桁架，外挂电梯（坏），一段外侧悬挑坡道。
#    塔站在 L3 天井里，塔顶离天井西缘约 100 m。一条有顶的廊桥，从塔顶平台通进天井西缘的楼板下黑暗大厅
#    （p101：“走这里就是上层了吗……变为以往平坦的路了呢”，眼前是黑暗的立柱大厅）。塔脚加门洞。
#  · 07 号（L3→L4，细塔）：第29→30话上高台的路。塔顶平台加一段桥接到 L4 南缘。
#  · 09 号（L3→L5）：离车站和养鱼场不远，如果它好用，两人早就直接上去了。所以做成断塔：塔身在 L3 上方 120 m 处折断，上半截不见了，
#    外挂电梯井塌在 L3 上，塔脚的门被瓦砾堵着。
#  · 03、08 号用塔身的混凝土色。
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("rubble", (0.62, 0.60, 0.57, 1))
r21 = random.Random(2101)
from mathutils import Matrix
c21 = lc("L3", "精修")
bB, bK, bS, bR = (bmesh.new() for _ in range(4))                # 廊桥与门 / 暗部 / 钢构 / 瓦砾
CTN = {t["no"]: t for t in CT}
for no in ("03", "08"):
    ob = bpy.data.objects.get("联络塔%s" % no)
    if ob is not None:
        ob.color = COL["ctower"]
        if ob.data.materials:
            ob.data.materials[0] = mat_for(COL["ctower"])
def tower_door(x, y, z0, r, a, w=8, h=10):
    p = Vector((x + (r + 0.3) * math.cos(a), y + (r + 0.3) * math.sin(a), z0 + h / 2))
    add_box(bK, p, (w, 1.2, h), a + 1.5708)
    add_box(bB, p + Vector((math.cos(a), math.sin(a), 0)) * 1.6 + Vector((0, 0, h / 2 + 0.6)), (w + 3, 4, 1.2), a + 1.5708)   # 门楣/雨棚，贴着塔壁
# ------------------------------------------------------------------ 08：塔顶 → 天井西缘的有顶廊桥
t = CTN["08"]; x, y = t["pos"]; r = t["r"]; z1 = Z["L3"]
A_ = Vector((x - r - 10, y - 4, z1)); B_ = Vector((-312, y - 30, z1))
d_ = B_ - A_; nn = Vector((-d_.y, d_.x, 0)).normalized()
add_beam(bB, A_ - Vector((0, 0, 0.8)), B_ - Vector((0, 0, 0.8)), 9, 1.6)                       # 桥面
for s_ in (-1, 1):
    add_beam(bB, A_ + nn * s_ * 4.3 + Vector((0, 0, 3.0)), B_ + nn * s_ * 4.3 + Vector((0, 0, 3.0)), 0.6, 6.0)   # 两侧墙（下部实、上面开缝）
add_beam(bB, A_ + Vector((0, 0, 6.6)), B_ + Vector((0, 0, 6.6)), 10, 0.8)                     # 顶
n_ = int(d_.length // 6)
for k in range(n_ + 1):
    q = A_ + d_ * (k / n_)
    for s_ in (-1, 1):
        add_beam(bS, q + nn * s_ * 4.6, q + nn * s_ * 4.6 + Vector((0, 0, 6.6)), 0.35)
    add_box(bK, q + Vector((0, 0, 5.2)), (0.2, 0.2, 0.2))
for k in range(1, 3):                                                                    # 斜拉吊杆挂到 L3 底面的边梁
    q = A_ + d_ * (k / 3)
    add_beam(bS, q + Vector((0, 0, 6.6)), Vector((B_.x + 4, q.y, plate_bottom("L3") + 30)), 0.5)
tower_door(x, y, Z["L2"], r, math.radians(200))                                          # 塔脚门（L2）
for k in range(36):                                                                      # 沿内部坡道螺旋上升的小窗
    a = k * 0.9; zz = Z["L2"] + 10 + k * (z1 - Z["L2"] - 20) / 36
    add_box(bK, (x + (r + 0.2) * math.cos(a), y + (r + 0.2) * math.sin(a), zz), (2.0, 0.6, 1.4), a + 1.5708)
# 外挂电梯（坏）：吊笼卡在中段、歪着
ez = Z["L2"] + (z1 - Z["L2"]) * 0.38
add_box(bS, (x + r + 3, y, ez), (5, 9, 5), 0.12)
add_beam(bS, (x + r + 3, y - 3, ez + 2.5), (x + r + 8, y - 6, ez - 12), 0.06)
# ------------------------------------------------------------------ 07：塔顶平台 → L4 南缘的短桥（第29→30话上高台）
t = CTN["07"]; x, y = t["pos"]; r = t["r"]; z1 = Z["L4"]
A_ = Vector((x, y + r + 10, z1)); B_ = Vector((x, y + r + 40, z1))
add_beam(bB, A_ - Vector((0, 0, 0.8)), B_ - Vector((0, 0, 0.8)), 10, 1.6)
for s_ in (-1, 1):
    add_beam(bS, A_ + Vector((s_ * 4.6, 0, 1.1)), B_ + Vector((s_ * 4.6, 0, 1.1)), 0.08)
    for k in range(9):
        q = A_.lerp(B_, k / 8)
        add_beam(bS, (q.x + s_ * 4.6, q.y, z1), (q.x + s_ * 4.6, q.y, z1 + 1.1), 0.06)
tower_door(x, y, Z["L3"], r, math.radians(250))
# ------------------------------------------------------------------ 09：断塔
# 用平面切开（bisect）而不是删顶点：塔壳是只有上下两圈顶点的圆柱，删顶点会把整圈侧壁一起删掉。
# 环梁、导轨切在断口，吊笼和塔顶平台随上半截一起去掉；
# 断口：一圈有厚度的墙顶，参差的残墙和钢筋立在墙顶上，塔里是暗的；掉下来的是弧形塔壳碎片和外挂电梯井，射线落在 L3 楼面上。
t = CTN["09"]; x, y = t["pos"]; r = t["r"]; zc = Z["L3"] + 120
ob = bpy.data.objects.get("联络塔09")
if ob is not None:
    bisect_keep_below(ob, (x, y, zc))
    bm_ = bmesh.new(); bm_.from_mesh(ob.data)
    add_ring(bm_, (x, y), r - 1.8, r - 0.05, zc - 14, zc, seg=28)                      # 断口的墙厚（贴在塔壳里面）
    bm_.to_mesh(ob.data); ob.data.update(); bm_.free()
add_cyl(bK, (x, y, zc - 12), (x, y, zc - 11.6), r - 1.9, seg=28)                        # 塔里是暗的
tw = 2 * math.pi * (r - 0.9) / 14
for k in range(14):                                                                     # 断口上参差的残墙和钢筋（立在墙顶上）
    a = k / 14 * 6.283; h_ = r21.uniform(-6, 14)
    if h_ < 1.0:
        continue
    q = Vector((x + (r - 0.92) * math.cos(a), y + (r - 0.92) * math.sin(a), zc))
    add_box(bR, q + Vector((0, 0, h_ / 2 - 0.25)), (tw * r21.uniform(0.55, 0.95), 1.7, h_ + 0.5), a + 1.5708)
    for j in range(2):
        q2 = q + Vector((0, 0, h_ - 0.3))
        add_beam(bS, q2, q2 + Vector((r21.uniform(-2, 2), r21.uniform(-2, 2), r21.uniform(3, 7))), 0.15)
def _arc_shell(bm_t, R_, span, L_, th=1.8, seg=10):
    """弧形塔壳碎片：沿 x 轴长 L_，截面是半径 R_、张角 span 的圆弧（凸面朝下），最低点在 z=0"""
    vv = []
    for xx in (-L_ / 2, L_ / 2):
        for rr in (R_, R_ - th):
            row = []
            for i in range(seg + 1):
                t_ = -math.pi / 2 - span / 2 + span * i / seg
                row.append(bm_t.verts.new((xx, rr * math.cos(t_), R_ + rr * math.sin(t_))))
            vv.append(row)
    o0, i0, o1, i1 = vv
    for i in range(seg):
        bm_t.faces.new((o0[i], o0[i + 1], o1[i + 1], o1[i])); bm_t.faces.new((i0[i + 1], i0[i], i1[i], i1[i + 1]))
    for (a_, b_) in ((o0, i0), (i1, o1)):
        for i in range(seg):
            bm_t.faces.new((a_[i + 1], a_[i], b_[i], b_[i + 1]))
    bm_t.faces.new((o0[0], o1[0], i1[0], i0[0])); bm_t.faces.new((o0[seg], i0[seg], i1[seg], o1[seg]))
def _put(target, build, px, py, yaw, hx, hy, z_ok):
    """build(bm) 在原点建好（底面 z=0，占地 ±hx×±hy），四角和中心向下打射线，都落在 L3 楼面上才放"""
    cs, sn = math.cos(yaw), math.sin(yaw)
    pts = [(px + u * cs - v * sn, py + u * sn + v * cs) for (u, v) in ((0, 0), (hx, hy), (-hx, hy), (hx, -hy), (-hx, -hy), (hx, 0), (-hx, 0), (0, hy), (0, -hy))]
    zz = drop_z(_dg21, pts, Z["L3"] + 90, ok=("L3_楼板",), flat=0.6)
    if zz is None or abs(zz - Z["L3"]) > z_ok:
        return False
    tb = bmesh.new(); build(tb)
    bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(yaw, 3, "Z"))
    bmesh.ops.translate(tb, verts=tb.verts, vec=(px, py, zz - 0.3))
    me = bpy.data.meshes.new("_t21"); tb.to_mesh(me); tb.free(); target.from_mesh(me); bpy.data.meshes.remove(me)
    return True
_dg21 = ray_dg(); _fp = []                                                              # 已放的占地圆（互相不压）
def _free(px, py, rr):
    return all((px - a_) ** 2 + (py - b_) ** 2 > (rr + c_) ** 2 for (a_, b_, c_) in _fp) and math.hypot(px - x, py - y) > r + rr + 2
n_seg = 0
for k in range(40):                                                                     # 掉下来的塔壳碎片（弧形，凸面朝下），躺在 L3 上
    if n_seg >= 5:
        break
    a = r21.uniform(0, 6.283); dd = r21.uniform(r + 25, r + 95); L_ = r21.uniform(16, 34); span = r21.uniform(0.9, 1.7); yaw = a + r21.uniform(0.6, 1.8)
    px, py = x + dd * math.cos(a), y + dd * math.sin(a); hw = r * math.sin(span / 2)
    if not _free(px, py, math.hypot(L_ / 2, hw)):
        continue
    if _put(bR, lambda b_, L_=L_, span=span: _arc_shell(b_, r, span, L_), px, py, yaw, L_ / 2, hw, 1.0):
        _fp.append((px, py, math.hypot(L_ / 2, hw))); n_seg += 1
# 外挂电梯井（西南面）塌在 L3 上：两根导轨、横撑和压扁的吊笼，从塔脚向外躺倒
a = math.radians(225)
for k in range(12):
    yaw = a + r21.uniform(-0.25, 0.25); L_ = r21.uniform(70, 95)
    cx_, cy_ = x + (r + 6 + L_ / 2) * math.cos(yaw), y + (r + 6 + L_ / 2) * math.sin(yaw)
    def _shaft(b_, L_=L_):
        for s_ in (-1, 1):
            add_beam(b_, (-L_ / 2, s_ * 4, 0.6), (L_ / 2, s_ * 4, 0.6), 1.2)
        for i in range(int(L_ // 6)):
            u = -L_ / 2 + 3 + i * 6
            add_beam(b_, (u, -4, 0.6), (u, 4, 0.6), 0.5)
        add_box(b_, (L_ * 0.18, 0, 1.4), (7, 7.5, 2.8), 0.2)
    if _free(cx_, cy_, L_ / 2 - 8) and _put(bS, _shaft, cx_, cy_, yaw, L_ / 2, 4.6, 1.0):
        _fp.append((cx_, cy_, L_ / 2)); break
for k in range(40):                                                                     # 瓦砾堆（堵住塔脚的门）：落在 L3 楼面上
    a = r21.uniform(0, 6.283); dd = r21.uniform(r, r + 45)
    w_, d_, h_ = r21.uniform(2, 8), r21.uniform(2, 6), r21.uniform(1, 5); yaw = r21.uniform(0, 3)
    px, py = x + dd * math.cos(a), y + dd * math.sin(a)
    if any((px - a_) ** 2 + (py - b_) ** 2 < c_ ** 2 for (a_, b_, c_) in _fp):
        continue
    _put(bR, lambda b_, w_=w_, d_=d_, h_=h_: add_box(b_, (0, 0, h_ / 2), (w_, d_, h_)), px, py, yaw, w_ / 2, d_ / 2, 1.0)
print("09 断塔：塔壳碎片 %d 块，电梯井 %s" % (n_seg, "已放" if len(_fp) > n_seg else "没放下"))
mk("21 联络塔廊桥与门", bB, c21, COL["concrete"]); mk("21 联络塔暗部", bK, c21, COL["black"])
mk("21 联络塔钢构", bS, c21, COL["steel"]); mk("21 联络塔09 断塔残骸", bR, c21, COL["rubble"])
