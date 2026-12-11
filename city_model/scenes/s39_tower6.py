# -*- coding: utf-8 -*-
# 39–40 第六基干塔门（精度要求低；第5卷 p119–160，考证 Q7a）。没有截图。
#   p119–124：夜里“塔里有光”，塔脚的大门；“可能是因为外面的灯塔抢走了电力，所以入口无法打开”；进去是桁架交错的黑暗大厅，
#   圆形电梯厅中央是圆盘升降台（p133），“这台电梯可以去到最上层附近”；p160：到达后出口是一扇大门。
# 替换占位“39-40 第六基干塔门”：L3 塔脚的门楼（朝东，对着第38话那边过来的路）+ 塔外的灯塔；L5 的出口门楼（朝东南）。
PLACEHOLDER_OFF.add("39-40 第六基干塔门")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
r39 = random.Random(3901)
c39 = lc("L3", "精修")
bG, bK, bS, bL = (bmesh.new() for _ in range(4))                # 门楼 / 门洞（暗） / 钢构 / 灯
T6 = Vector((TR["pos"][5][0], TR["pos"][5][1], 0.0)); RT = TOWER_HALF + 12
def portal(a, z0, w=34.0, h=44.0, dw=16.0, dh=26.0, dep=16.0):
    """贴在圆塔上的门楼：两侧墩 + 门楣 + 挑檐，门洞留空、里面是暗的"""
    u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-u.y, u.x, 0))
    c = T6 + u * (RT + dep / 2 - 4)
    for s_ in (-1, 1):
        q = c + v * s_ * (dw / 2 + (w - dw) / 4)
        add_box(bG, (q.x, q.y, z0 + h / 2), ((w - dw) / 2, dep, h), a + 1.5708)
    add_box(bG, (c.x, c.y, z0 + dh + (h - dh) / 2), (dw, dep, h - dh), a + 1.5708)
    q = c + u * (dep / 2 + 3)
    add_box(bG, (q.x, q.y, z0 + h + 1), (w + 6, 8, 2), a + 1.5708)
    q = T6 + u * (RT - 1.0)
    add_box(bK, (q.x, q.y, z0 + dh / 2), (dw - 1, 3.0, dh), a + 1.5708)                     # 门里（塔身上的暗面）
    for j in range(3):                                                                    # 门前三级台阶
        q = c + u * (dep / 2 + 2 + j * 1.6)
        add_box(bG, (q.x, q.y, z0 + 0.25 - j * 0.0), (dw + 4, 1.6, 0.5), a + 1.5708)
    for s_ in (-1, 1):                                                                     # 门两边的灯
        q = c + u * (dep / 2 + 0.3) + v * s_ * (dw / 2 + 2)
        add_box(bL, (q.x, q.y, z0 + dh + 2), (1.2, 0.6, 1.2), a + 1.5708)
portal(math.radians(25), Z["L3"])                                                         # L3 塔脚（入口）
portal(math.radians(-55), Z["L5"], w=30, h=36, dw=14, dh=20, dep=12)                       # L5 出口（第40话末 p160）
# 塔外的灯塔（“外面的灯塔抢走了电力”）：细高的格构塔 + 灯室
LX, LY = T6.x - 50, T6.y - 80
if on_plate(LX, LY, "L3"):
    lattice_col(bS, (LX, LY, Z["L3"]), 52, a=4.0, step=4.0, w=0.35, wd=0.15)
    add_cyl(bG, (LX, LY, Z["L3"] + 52), (LX, LY, Z["L3"] + 54), 4.5, seg=16)
    add_cyl(bL, (LX, LY, Z["L3"] + 54), (LX, LY, Z["L3"] + 58), 2.2, seg=16)
    add_cyl(bG, (LX, LY, Z["L3"] + 58), (LX, LY, Z["L3"] + 61), 3.2, seg=16, r2=0.5)
mk("39 基干塔门楼", bG, c39, COL["concrete"]); mk("39 门洞", bK, c39, COL["black"]); mk("39 钢构", bS, c39, COL["steel"]); mk("39 灯", bL, c39, COL["win"])
