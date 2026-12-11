# -*- coding: utf-8 -*-
# 43 图书（截图“43 图书”是漫画分格：俯看一排排超高的书架墙；第6卷 p048–056，考证 Q7b）。
# 外观：露天场地上多根巨型斜管/立柱插向天空（p048）；入口是一道高墙上的黑门（p049）。内部：超高的书架墙、自动梯（p053–056）。
# 替换占位“43 巨型图书馆”“43 图书馆暗窗”。外壳是空心的（墙 + 屋顶），里面一排排书架墙，书架间有廊桥和自动梯。
PLACEHOLDER_OFF.add("43 巨型图书馆"); PLACEHOLDER_OFF.add("43 图书馆暗窗")
COL.setdefault("concrete", (0.70, 0.69, 0.66, 1))
COL.setdefault("steel", (0.34, 0.31, 0.30, 1))
COL.setdefault("shelf", (0.48, 0.44, 0.40, 1))
r43 = random.Random(4301)
c43 = lc("L5", "精修")
bW, bK, bS, bB, bE, bPp = (bmesh.new() for _ in range(6))      # 外壳 / 黑门、暗部 / 书架 / 书架隔板 / 自动梯与廊桥 / 斜管
X, Y, Z5 = P(43)
W2, D2, H = 130.0, 95.0, 120.0
# ------------------------------------------------------------------ 外壳：四面墙（南墙开黑门）+ 屋顶（中间留一道天窗缝）
WT = 4.0
add_box(bW, (X, Y + D2, Z5 + H / 2), (2 * W2, WT, H))
add_box(bW, (X - W2, Y, Z5 + H / 2), (WT, 2 * D2, H)); add_box(bW, (X + W2, Y, Z5 + H / 2), (WT, 2 * D2, H))
for s_ in (-1, 1):                                                # 南墙：中间留 16×44 的门洞
    add_box(bW, (X + s_ * (W2 + 8) / 2, Y - D2, Z5 + H / 2), (W2 - 8, WT, H))
add_box(bW, (X, Y - D2, Z5 + 44 + (H - 44) / 2), (16, WT, H - 44))
# 门洞里留空、可以进去，里面本来就是暗的
add_box(bW, (X, Y - D2 - 3, Z5 + H + 6), (2 * W2 + 8, 6, 12))       # 南面的高墙（比主体高出一截）
for s_ in (-1, 1):
    add_box(bW, (X + s_ * W2 / 2, Y, Z5 + H + 1.5), (W2 - 4, 2 * D2, 3))   # 屋顶（中间一道天窗缝）
# ------------------------------------------------------------------ 书架墙：沿 y 向的长条，高度不一
# 做成一眼能看出的巨大书架：黑色背板、每 8 m 一根立柱、每 4 m 一层层板，
# 层板之间是凹进去的格子，格里排着高矮不一的“书块”（偶尔空格、倒下的书），墙顶有压顶板；每面墙在 14 m 高处有一条导轨，挂着几架长梯。
# 每面墙沿长度分成 1–3 段、段与段高低不一（顶上看是台阶状）。书架细节用单独的 r43b；r43 的抽取顺序不要改，否则廊桥、自动梯、斜管的位置会变。
r43b = random.Random(4302)
bBk = [bmesh.new() for _ in range(3)]                             # 书块（三种颜色）
DEPTH, BOARD, BAY_ = 1.8, 0.3, 8.0
def shelf_wall(x_, yc, L_, h_):
    ys = sorted([yc - L_ / 2, yc + L_ / 2] + [yc - L_ / 2 + L_ * r43b.uniform(0.25, 0.75) for _ in range(r43b.randint(0, 2))])
    for ya, yb in zip(ys, ys[1:]):
        if yb - ya < BAY_:
            continue
        hs = max(70.0, h_ - r43b.choice((0, 0, 8, 16, 24))); nb = int((yb - ya) // BAY_); y0 = (ya + yb - nb * BAY_) / 2
        add_box(bK, (x_, (ya + yb) / 2, Z5 + hs / 2), (1.0, yb - ya, hs))                     # 背板（暗）
        add_box(bS, (x_, (ya + yb) / 2, Z5 + hs + 0.3), (1.0 + 2 * DEPTH + 0.8, yb - ya + 0.4, 0.6))   # 压顶板
        for k in range(nb + 1):                                                                # 立柱
            add_box(bS, (x_, y0 + k * BAY_, Z5 + hs / 2), (1.0 + 2 * DEPTH + 0.4, 0.6, hs))
        nz = int(hs // 4)
        for j in range(nz + 1):                                                                # 层板
            add_box(bB, (x_, (ya + yb) / 2, Z5 + j * 4), (1.0 + 2 * DEPTH + 0.4, yb - ya, BOARD))
        for s_ in (-1, 1):
            add_beam(bE, (x_ + s_ * (0.5 + DEPTH + 0.28), ya + 1, Z5 + 14), (x_ + s_ * (0.5 + DEPTH + 0.28), yb - 1, Z5 + 14), 0.18)   # 导轨（贴在立柱外皮上）
            for k in range(r43b.randint(1, 2)):                                                # 挂在导轨上的长梯
                yl = r43b.uniform(ya + 6, yb - 6); xt = x_ + s_ * (0.5 + DEPTH + 0.42); xb = xt + s_ * 3.2
                for d_ in (-0.4, 0.4):
                    add_beam(bE, (xb, yl + d_, Z5), (xt, yl + d_, Z5 + 14.2), 0.08)
                for r_ in range(1, 28):
                    t_ = r_ / 28; add_beam(bE, (xb + (xt - xb) * t_, yl - 0.4, Z5 + 14.2 * t_), (xb + (xt - xb) * t_, yl + 0.4, Z5 + 14.2 * t_), 0.04)
            for k in range(nb):                                                                # 书：每格两三组，高矮、宽窄不一
                for j in range(nz):
                    if r43b.random() < 0.06:
                        continue                                                               # 空格
                    yy, ye = y0 + k * BAY_ + 0.5, y0 + (k + 1) * BAY_ - 0.5; zb = Z5 + j * 4 + BOARD / 2
                    while yy < ye - 0.8:
                        wl = min(r43b.uniform(1.0, 3.8), ye - yy); bh = r43b.uniform(2.0, 3.55)
                        if r43b.random() < 0.07:
                            bh, wl = r43b.uniform(0.4, 0.8), min(wl, 2.5)                      # 倒下平放的一摞
                        add_box(bBk[r43b.randrange(3)], (x_ + s_ * (0.5 + DEPTH * 0.45), yy + wl / 2, zb + bh / 2), (DEPTH * 0.86, wl, bh))
                        yy += wl + r43b.uniform(0.05, 0.6)
NS = 9
for i in range(NS):
    x_ = X - W2 + 18 + i * (2 * W2 - 36) / (NS - 1)
    h_ = r43.uniform(70, 112); L_ = 2 * D2 - r43.uniform(30, 50); yc = Y + r43.uniform(-6, 6) + 8
    shelf_wall(x_, yc, L_, h_)
    if i < NS - 1 and r43.random() < 0.8:                           # 书架之间的廊桥
        x2 = X - W2 + 18 + (i + 1) * (2 * W2 - 36) / (NS - 1)
        for k in range(r43.randint(1, 3)):
            zz = Z5 + r43.uniform(20, 65); yy = yc + r43.uniform(-L_ / 3, L_ / 3)
            add_box(bE, ((x_ + x2) / 2, yy, zz), (x2 - x_ - 4, 3, 0.5))
            for s_ in (-1, 1):
                add_beam(bE, (x_ + 2, yy + s_ * 1.4, zz + 1.1), (x2 - 2, yy + s_ * 1.4, zz + 1.1), 0.06)
                for k2 in range(int((x2 - x_ - 4) // 2) + 1):          # 栏杆立柱
                    add_beam(bE, (x_ + 2 + k2 * 2, yy + s_ * 1.4, zz + 0.25), (x_ + 2 + k2 * 2, yy + s_ * 1.4, zz + 1.1), 0.05)
    if i % 3 == 1:                                                  # 自动梯（斜着上到廊桥）
        x2 = x_ + (2 * W2 - 36) / (NS - 1) / 2
        add_beam(bE, (x2, Y - D2 + 30, Z5 + 1), (x2, Y - D2 + 75, Z5 + 30), 2.6, 1.2)
        for s_ in (-1, 1):
            add_beam(bE, (x2 + s_ * 1.4, Y - D2 + 30, Z5 + 2), (x2 + s_ * 1.4, Y - D2 + 75, Z5 + 31), 0.2, 1.0)
add_box(bK, (X, Y, Z5 + 0.3), (2 * W2 - 6, 2 * D2 - 6, 0.6))         # 地面（暗）
# ------------------------------------------------------------------ 外面：插向天空的巨型斜管（p048）
_c44 = [c for c in S["cameras"]["list"] if c["name"] == "44 丧失"][0]
def _in_cam44(q, half=math.radians(48), far=170.0):
    o = Vector(_c44["loc"]); f = (Vector(_c44["look"]) - o); f.z = 0; f.normalize(); v = Vector((q.x - o.x, q.y - o.y, 0))
    return 0 < v.length < far and v.normalized().dot(f) > math.cos(half)
for k in range(6):
    x_, y_ = X + r43.uniform(-200, 200), Y - D2 - r43.uniform(40, 160)
    if not on_plate(x_, y_, "L5"):
        continue
    a_ = r43.uniform(0, 6.283); t_ = math.radians(r43.uniform(15, 40)); L_ = r43.uniform(90, 170)
    top = Vector((x_, y_, Z5)) + Vector((math.sin(t_) * math.cos(a_), math.sin(t_) * math.sin(a_), math.cos(t_))) * L_
    r_ = r43.uniform(4, 9)
    if _in_cam44(Vector((x_, y_, Z5))) or _in_cam44((Vector((x_, y_, Z5)) + top) / 2) or _in_cam44(top):
        continue                                                      # 落在 44 丧失机位视锥里的那根不建（截图 44 里没有），随机数照常消耗
    add_cyl(bPp, (x_, y_, Z5 - 5), top, r_, seg=16)
mk("43 图书馆外壳", bW, c43, COL["concrete"]); mk("43 黑门与暗部", bK, c43, COL["black"]); mk("43 书架墙", bS, c43, COL["shelf"])
mk("43 书架隔板", bB, c43, COL["dark"])
for i_, c_ in enumerate(((0.36, 0.24, 0.18, 1), (0.30, 0.30, 0.34, 1), (0.48, 0.40, 0.30, 1))):
    mk("43 书块" + ("" if i_ == 0 else str(i_ + 1)), bBk[i_], c43, c_)
mk("43 廊桥与自动梯", bE, c43, COL["steel"]); mk("43 巨型斜管", bPp, c43, COL["pillar"])
