# -*- coding: utf-8 -*-
"""阶层城市 v2 平面图 + 剖面示意图。读取 city_spec_v2.json，输出到 maps/。
用法: python3 plan_maps.py
"""
import json, os, math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Polygon, Circle, FancyArrowPatch, Rectangle
from matplotlib.path import Path
from matplotlib.patches import PathPatch

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "city_spec_v2.json"), encoding="utf-8"))
OUT = os.environ.get("GLT_MAP_OUT") or os.path.join(os.path.dirname(HERE), "build", "maps"); os.makedirs(OUT, exist_ok=True)

for f in ["/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
          "/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/STHeiti Medium.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc"]:
    if os.path.exists(f):
        font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = ["Noto Sans CJK SC", "Noto Sans CJK JP", "PingFang SC", "Heiti SC", "Hiragino Sans GB", "Arial Unicode MS", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False

LAY = {l["id"]: l for l in S["layers"]}
ORDER = [l["id"] for l in S["layers"]]
ABOVE = {"L0": ["L1"], "L1": ["L2"], "L2": ["L3"], "L3": ["L4", "L5"], "L4": ["L5"], "L5": ["L5U"], "L5U": ["TOP"], "TOP": []}
SHOW_WITH = {"L5": ["L5U"]}  # layers drawn together

ZCOL = {
    "residential": "#e9d9b8", "residential_dense": "#d9b98a", "residential_informal": "#c99a62", "residential_slab": "#e3cfa6",
    "industrial": "#cfd3d6", "special": "#f2b880", "empty": "#f4f1ea", "water": "#9cc4dd",
    "construction": "#e8c9a0", "avenue": "#efe2c4", "poles": "#d8d2c4", "pipes": "#c2c9cf",
    "dark": "#8e9196", "wind": "#d6e3d0",
}
ZHATCH = {"residential_informal": "xx", "construction": "///", "poles": "||", "pipes": "++", "dark": "..", "wind": "oo"}
PRI_COL = {"A": "#c4421a", "B": "#d98a1c", "C": "#7d6b55"}
ROUTE_COL = "#c8102e"
WATER_COL = "#1f6fb2"

def poly_patch(pts, holes=None, **kw):
    verts, codes = [], []
    for ring in [pts] + (holes or []):
        verts += list(ring) + [ring[0]]
        codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 1) + [Path.CLOSEPOLY]
    return PathPatch(Path(verts, codes), **kw)

def bounds():
    xs, ys = [], []
    for l in S["layers"]:
        for x, y in l["poly"]:
            xs.append(x); ys.append(y)
    return min(xs), max(xs), min(ys), max(ys)

def ch_tag(c):
    n = c["ch"]
    return ("%02d" % n[0]) if len(n) == 1 else ("%02d–%02d" % (n[0], n[-1]))

def draw_layer(ax, lid, main=True):
    L = LAY[lid]
    ax.add_patch(poly_patch(L["poly"], L.get("holes"), facecolor="#fbfaf6" if main else "none",
                            edgecolor="#333", lw=2.2 if main else 1.2, zorder=1))
    for z in S["zones"]:
        if z["layer"] != lid:
            continue
        ax.add_patch(Polygon(z["poly"], closed=True, facecolor=ZCOL.get(z["kind"], "#ddd"),
                             edgecolor="#8a7f70", lw=0.6, hatch=ZHATCH.get(z["kind"]), zorder=2, alpha=0.95))
        xs = [p[0] for p in z["poly"]]; ys = [p[1] for p in z["poly"]]
        ax.text(sum(xs) / len(xs), max(ys) - 22, z["name"], fontsize=7.2, ha="center", va="top",
                color="#4a4036", zorder=3, alpha=0.9)
    for h in L.get("holes", []):
        ax.add_patch(Polygon(h, closed=True, facecolor="none", edgecolor="#333", lw=1.5, ls="--", zorder=4))

def draw_cover(ax, lid):
    for up in ABOVE.get(lid, []):
        U = LAY[up]
        ax.add_patch(poly_patch(U["poly"], U.get("holes"), facecolor="#555", alpha=0.13, edgecolor="#555",
                                lw=1.4, ls=(0, (6, 4)), zorder=5))
        xs = [p[0] for p in U["poly"]]; ys = [p[1] for p in U["poly"]]
        ax.text(max(xs) - 20, max(ys) - 20, "↑ %s %s 覆盖（z=%d）" % (up, U["name"], U["z"]),
                fontsize=8, ha="right", va="top", color="#444", zorder=6, style="italic")

def draw_towers(ax):
    r = S["trunk_towers"]["radius"]
    for i, (x, y) in enumerate(S["trunk_towers"]["pos"]):
        ax.add_patch(Circle((x, y), r, facecolor="#2f3a46" if i == 5 else "#56636f", edgecolor="k", lw=1, zorder=8))
        ax.text(x, y, str(i + 1), color="w", fontsize=8, ha="center", va="center", zorder=9, weight="bold")

R20_DRAIN = {"L4": ["inlet_top"], "L3": ["inlet", "drain"], "L2": ["channel"]}
def draw_drain(ax, lid):
    if "drainage_r20" in S and lid in R20_DRAIN:                       # 实体排水链（spec drainage_r20）
        D = S["drainage_r20"]
        if lid == "L4":
            wp = [d for d in S["drainage"] if d["kind"] == "waterway"][0]["pts"]
            xs = [p[0] for p in wp] + [D["inlet"]["manhole"][0]]; ys = [p[1] for p in wp] + [D["inlet"]["manhole"][1]]
            ax.plot(xs, ys, color=WATER_COL, lw=5, ls=(0, (2, 2)), alpha=0.75, zorder=7)
            ax.add_patch(Circle(D["inlet"]["manhole"], 18, facecolor=WATER_COL, edgecolor="k", zorder=9))
            ax.text(xs[2], ys[2] + 40, "地下水路（东→西，第33话）→ 跌水井", fontsize=7, color=WATER_COL, zorder=9, ha="center")
            return
        if lid == "L3":
            for key, lab, lw, ls in (("inlet", "引水架空管（管架，L3+6）", 2.5, "-"), ("drain", "排水干管（吊在 L3 楼板下）", 3.5, (0, (5, 2)))):
                pts = D[key]["rack" if key == "inlet" else "pts"]
                ax.plot([p[0] for p in pts], [p[1] for p in pts], color=WATER_COL, lw=lw, ls=ls, alpha=0.8, zorder=7)
                m = pts[len(pts) // 2]; ax.text(m[0] + 30, m[1], lab, fontsize=7, color=WATER_COL, zorder=9)
            ax.add_patch(Circle(D["inlet"]["manhole"], 14, facecolor=WATER_COL, edgecolor="k", zorder=9))
            ax.add_patch(Circle(D["drain"]["pts"][-1], 14, facecolor=WATER_COL, edgecolor="k", zorder=9))
            return
        if lid == "L2":
            pts = D["channel"]["pts"]
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color=WATER_COL, lw=6, alpha=0.75, zorder=7, solid_capstyle="round")
            ax.add_patch(Circle(D["drain"]["pts"][-1], 14, facecolor=WATER_COL, edgecolor="k", zorder=9))
            ax.add_patch(Circle(D["sump"]["c"], 14, facecolor=WATER_COL, edgecolor="k", zorder=9))
            ax.text(pts[2][0] + 25, (pts[2][1] + pts[3][1]) / 2, "L2 明渠（向南）", fontsize=7, color=WATER_COL, zorder=9)
            return
    for d in S["drainage"]:
        if d["layer"] != lid:
            continue
        xs = [p[0] for p in d["pts"]]; ys = [p[1] for p in d["pts"]]
        if d["kind"] == "downpipe":
            ax.add_patch(Circle(d["pts"][0], 22, facecolor=WATER_COL, edgecolor="k", zorder=9))
            ax.text(d["pts"][0][0] + 30, d["pts"][0][1] - 30, d["name"], fontsize=7, color=WATER_COL, zorder=9)
            continue
        lw = {"waterway": 5, "channel": 6, "pipe": 2.5}.get(d["kind"], 3)
        ls = (0, (2, 2)) if d["kind"] == "waterway" else "-"
        ax.plot(xs, ys, color=WATER_COL, lw=lw, ls=ls, alpha=0.75, zorder=7, solid_capstyle="round")
        for i in range(len(xs) - 1):
            mx, my = (xs[i] + xs[i + 1]) / 2, (ys[i] + ys[i + 1]) / 2
            ax.annotate("", xy=(mx + (xs[i + 1] - xs[i]) * 0.05, my + (ys[i + 1] - ys[i]) * 0.05), xytext=(mx, my),
                        arrowprops=dict(arrowstyle="-|>", color=WATER_COL, lw=1.2), zorder=7)
        ax.text(xs[len(xs) // 2], ys[len(ys) // 2] + 40, d["name"], fontsize=7, color=WATER_COL, zorder=9, ha="center")

def draw_route(ax, lid):
    for r in S["route"]:
        if r["layer"] != lid:
            continue
        xs = [p[0] for p in r["pts"]]; ys = [p[1] for p in r["pts"]]
        ax.plot(xs, ys, color=ROUTE_COL, lw=2.2, zorder=10, alpha=0.9)
        for i in range(len(xs) - 1):
            if math.hypot(xs[i + 1] - xs[i], ys[i + 1] - ys[i]) < 60:
                continue
            ax.annotate("", xy=(xs[i] * 0.4 + xs[i + 1] * 0.6, ys[i] * 0.4 + ys[i + 1] * 0.6),
                        xytext=(xs[i] * 0.55 + xs[i + 1] * 0.45, ys[i] * 0.55 + ys[i + 1] * 0.45),
                        arrowprops=dict(arrowstyle="-|>", color=ROUTE_COL, lw=1.6, mutation_scale=14), zorder=10)

CONN_STYLE = {"tower_elevator": ("s", "#6a1b9a"), "spiral": ("o", "#6a1b9a"), "shaft": ("o", "#000"),
              "ramp": (None, "#6a1b9a"), "collapse": (None, "#b23c17"), "rail": (None, "#444"), "shell": (None, "#555")}

def draw_connectors(ax, lid):
    for c in S["connectors"]:
        if lid not in (c["from"], c["to"]):
            continue
        mk, col = CONN_STYLE[c["kind"]]
        if "pos" in c:
            x, y = c["pos"]
            ax.add_patch(Circle((x, y), c.get("r", 30) + 14, facecolor="none", edgecolor=col, lw=2.4, zorder=11))
            arrow = "↑" if lid == c["from"] else "↓到达"
            other = c["to"] if lid == c["from"] else c["from"]
            ax.text(x + c.get("r", 30) + 25, y + 30, "%s %s %s" % (c["name"], arrow, other), fontsize=7.5,
                    color=col, zorder=12, weight="bold")
        else:
            xs = [p[0] for p in c["pts"]]; ys = [p[1] for p in c["pts"]]
            style = {"rail": dict(ls=(0, (8, 3)), lw=3), "shell": dict(ls=(0, (1, 2)), lw=3)}.get(c["kind"], dict(lw=7, alpha=0.5))
            ax.plot(xs, ys, color=col, zorder=9, solid_capstyle="butt", **style)
            ax.text(xs[-1] + 20, ys[-1] - 55, c["name"], fontsize=7.2, color=col, zorder=12)

def draw_chapters(ax, lid):
    for c in S["chapters"]:
        if c["layer"] != lid:
            continue
        x, y = c["pos"]
        col = PRI_COL[c["pri"]]
        ax.add_patch(Circle((x, y), 26 if c["pri"] == "A" else 20, facecolor=col, edgecolor="w", lw=1.2, zorder=13))
        ax.text(x, y, ch_tag(c)[:2], color="w", fontsize=7, ha="center", va="center", zorder=14, weight="bold")
        ax.text(x + 34, y + 8, "%s「%s」" % (ch_tag(c), c["t"]), fontsize=8.6, color="#222", zorder=14, weight="bold",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.75))
        ax.text(x + 34, y - 52, c["label"], fontsize=7.2, color="#444", zorder=14,
                bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.6))

def legend(ax):
    items = [
        (Rectangle((0, 0), 1, 1, fc="#555", alpha=0.25, ec="#555", ls="--"), "上一层楼板覆盖（被遮挡、无日照）"),
        (plt.Line2D([0], [0], color=ROUTE_COL, lw=2.2), "旅程路线（箭头为方向）"),
        (plt.Line2D([0], [0], color=WATER_COL, lw=4, alpha=0.75), "排水链路（明渠/管道/水路）"),
        (plt.Line2D([0], [0], color="#6a1b9a", lw=6, alpha=0.5), "层间连接（塔/坡道/竖井）"),
        (Circle((0, 0), 1, fc=PRI_COL["A"]), "A 关键场景（以后精修）"),
        (Circle((0, 0), 1, fc=PRI_COL["B"]), "B 次要场景"),
        (Circle((0, 0), 1, fc=PRI_COL["C"]), "C 只放标记"),
        (Circle((0, 0), 1, fc="#56636f"), "基干塔 1–6（6=第六基干塔）"),
    ]
    ax.legend([i[0] for i in items], [i[1] for i in items], loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=9, framealpha=0.95)

def compass(ax, x0, x1, y0, y1):
    x, y = x1 - 120, y0 + 160
    ax.annotate("N", xy=(x, y + 120), xytext=(x, y), ha="center", fontsize=11, weight="bold",
                arrowprops=dict(arrowstyle="-|>", lw=2, color="k"))
    ax.plot([x0 + 150, x0 + 650], [y0 + 120, y0 + 120], color="k", lw=3)
    ax.text(x0 + 400, y0 + 140, "500 m", ha="center", fontsize=8)

def plan(lid, extra=None):
    if lid in ("L0",):
        x0, x1, y0, y1 = bounds()
        x0, x1, y0, y1 = x0 - 50, x1 + 50, y0 - 50, y1 + 50
    else:
        pts = [p for l in [lid] + list(extra or []) for p in LAY[l]["poly"]]
        x0 = min(p[0] for p in pts) - 330; x1 = max(p[0] for p in pts) + 330
        y0 = min(p[1] for p in pts) - 260; y1 = max(p[1] for p in pts) + 200
    w, h = x1 - x0, y1 - y0
    fig, ax = plt.subplots(figsize=(18, max(6, 15 * h / w + 1.2)))
    ax.set_facecolor("#cfe3ee")
    # ghost outlines of all layers
    for o in ORDER:
        if o not in (lid,) + tuple(extra or []):
            ax.add_patch(poly_patch(LAY[o]["poly"], LAY[o].get("holes"), facecolor="none", edgecolor="#9aa", lw=0.6,
                                    ls=":", zorder=0))
    if lid != "L0":
        ax.add_patch(Polygon(LAY["L0"]["poly"], closed=True, facecolor="#efe3c2", edgecolor="#b9a774", lw=1, zorder=0))
    draw_layer(ax, lid)
    for e in extra or []:
        draw_layer(ax, e, main=True)
    if lid == "L0":
        ax.add_patch(Polygon(LAY["L0"]["poly"], closed=True, facecolor="#efe3c2", edgecolor="#b9a774", lw=1.5, zorder=1))
        for l in S["landmarks"]:
            if l["layer"] == "L0" and "poly" in l:
                ax.add_patch(Polygon(l["poly"], closed=True, facecolor="#9cc4dd", alpha=0.5, hatch="xx", edgecolor="#56738a", zorder=2))
                xs = [p[0] for p in l["poly"]]; ys = [p[1] for p in l["poly"]]
                ax.text(sum(xs) / len(xs), sum(ys) / len(ys), l["name"], fontsize=9, ha="center", zorder=3)
        ax.text(0, -200, "起伏沙地：支柱立在沙上\n（第一层下方的阴影区）", ha="center", fontsize=11, color="#6b5a2e", zorder=3)
    shown = [lid] + list(extra or [])
    top_cover = [u for s in shown for u in ABOVE.get(s, []) if u not in shown]
    for u in top_cover:
        U = LAY[u]
        ax.add_patch(poly_patch(U["poly"], U.get("holes"), facecolor="#555", alpha=0.13, edgecolor="#555",
                                lw=1.4, ls=(0, (6, 4)), zorder=5))
        xs = [p[0] for p in U["poly"]]; ys = [p[1] for p in U["poly"]]
        ax.text(max(xs) - 20, max(ys) - 20, "↑ %s %s 覆盖（z=%d）" % (u, U["name"], U["z"]),
                fontsize=8, ha="right", va="top", color="#444", zorder=6, style="italic")
    draw_towers(ax)
    for s in shown:
        draw_drain(ax, s); draw_route(ax, s); draw_connectors(ax, s); draw_chapters(ax, s)
    L = LAY[lid]
    ttl = "%s %s（楼板顶面 z=%d m）" % (lid, L["name"], L["z"])
    for e in extra or []:
        ttl += " ＋ %s %s（z=%d m）" % (e, LAY[e]["name"], LAY[e]["z"])
    ax.set_title(ttl + ("    章节：" + L["chapters"] if "chapters" in L else ""), fontsize=14, loc="left")
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal")
    st = 250 if w < 2500 else 500
    ax.set_xticks([t for t in range(-2500, 2501, st) if x0 <= t <= x1]); ax.set_yticks([t for t in range(-2500, 2501, st) if y0 <= t <= y1])
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
    ax.grid(alpha=0.25)
    ax.text(x0 + 30, y1 - 40, "西", fontsize=12, va="top"); ax.text(x1 - 60, y1 - 40, "东", fontsize=12, va="top")
    compass(ax, x0, x1, y0, y1)
    legend(ax)
    fig.tight_layout()
    name = "plan_%s.png" % "_".join([lid] + list(extra or []))
    fig.savefig(os.path.join(OUT, name), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)

# ---------------------------------------------------------------- section views
def section(axis):
    """axis='y': 南→北投影（看向西）；axis='x': 西→东投影（看向北）"""
    k = 1 if axis == "y" else 0
    fig, ax = plt.subplots(figsize=(20, 10.5))
    ax.set_facecolor("#eef3f6")
    ax.fill_between([-3400, 2300], -40, 0, color="#9cc4dd", zorder=0)
    ax.fill_between([-1900, 1950] if axis == "y" else [-3250, 2100], -10, 12, color="#e7d6a8", zorder=1)
    thick = {"L1": 30, "L2": 30, "L3": 34, "L4": 26, "L5": 30, "L5U": 20, "TOP": 14}
    for l in S["layers"]:
        if l["id"] == "L0":
            continue
        vals = [p[k] for p in l["poly"]]
        a, b = min(vals), max(vals)
        z = l["z"]
        ax.add_patch(Rectangle((a, z - thick[l["id"]]), b - a, thick[l["id"]], facecolor="#c9c6bd" if l["id"] != "TOP" else "#ffffff",
                               edgecolor="#333", lw=1.4, zorder=3))
        for h in l.get("holes", []):
            hv = [p[k] for p in h]
            ax.add_patch(Rectangle((min(hv), z - thick[l["id"]]), max(hv) - min(hv), thick[l["id"]], facecolor="#eef3f6",
                                   edgecolor="#333", lw=1, ls="--", zorder=4))
        ax.text(a - 30, z - thick[l["id"]] / 2, "%s %s  z=%d" % (l["id"], l["name"], z), ha="right", va="center", fontsize=9.5, weight="bold")
        # pillars under each plate (schematic)
        _z = {q["id"]: q["z"] for q in S["layers"]}; below = {"L1": 0, "L2": _z["L1"], "L3": _z["L2"], "L4": _z["L3"], "L5": _z["L3"], "L5U": _z["L5"], "TOP": _z["L5U"]}[l["id"]]
        step = 260
        t = a + 120
        while t < b - 60:
            ax.plot([t, t], [below + 2, z - thick[l["id"]]], color="#9a978f", lw=2.2, zorder=2)
            t += step
    r = S["trunk_towers"]["radius"]
    for i, p in enumerate(S["trunk_towers"]["pos"]):
        ax.add_patch(Rectangle((p[k] - r, 0), 2 * r, S["trunk_towers"]["z_top"], facecolor="#2f3a46" if i == 5 else "#56636f",
                               alpha=0.45 if i != 5 else 0.75, edgecolor="k", lw=0.8, zorder=2))
        ax.text(p[k], S["trunk_towers"]["z_top"] + 12, "塔%d" % (i + 1), ha="center", fontsize=8)
    # shell
    sh = [z for z in S["zones"] if z["name"].startswith("城市基盘壳层")][0]["poly"]
    sv = [p[k] for p in sh]
    ax.add_patch(Rectangle((min(sv), 0), max(sv) - min(sv), LAY["L1"]["z"] + 140, facecolor="#6d6a63", edgecolor="k", zorder=5))
    ax.text((min(sv) + max(sv)) / 2, 130, "城市基盘壳层", color="w", ha="center", fontsize=8, zorder=6)
    # connectors
    zl = {l["id"]: l["z"] for l in S["layers"]}
    for c in S["connectors"]:
        if "pos" in c:
            v = c["pos"][k]
            z0, z1 = zl[c["from"]], zl[c["to"]]
            col = "#6a1b9a" if c["kind"] != "shaft" else "#000"
            ax.plot([v, v], [z0, z1], color=col, lw=5, alpha=0.75, zorder=7)
            ax.text(v + 25, (z0 + z1) / 2, c["name"], fontsize=7.5, color=col, zorder=8, rotation=90, va="center")
        elif c["kind"] in ("ramp", "collapse") and c["from"] != c["to"]:
            (p0, p1) = c["pts"][0], c["pts"][-1]
            ax.plot([p0[k], p1[k]], [zl[c["from"]], zl[c["to"]]], color="#b23c17" if c["kind"] == "collapse" else "#6a1b9a",
                    lw=4, alpha=0.8, zorder=7)
            ax.text(p1[k] + 20, (zl[c["from"]] + zl[c["to"]]) / 2, c["name"], fontsize=7.5, zorder=8)
    # drainage vertical drops
    for d in S["drainage"]:
        if d["kind"] == "downpipe":
            pass
    drops = [("L4", "L3", -455), ("L3", "L2", -330), ("L2", "L1", -350)] if axis == "x" else [("L4", "L3", 1285), ("L3", "L2", -92), ("L2", "L1", -702)]
    for a_, b_, v in drops:
        ax.plot([v, v], [zl[a_], zl[b_]], color=WATER_COL, lw=3, ls=(0, (3, 2)), zorder=6)
    # chapters
    placed = []
    for c in S["chapters"]:
        v = c["pos"][k]; z = zl[c["layer"]]
        dy = 0
        while any(abs(v - pv) < 170 and abs(z + dy - pz) < 22 for pv, pz in placed):
            dy += 22
        placed.append((v, z + dy))
        col = PRI_COL[c["pri"]]
        ax.plot([v], [z + 2], "o", color=col, ms=6, zorder=9)
        ax.text(v + 12, z + 10 + dy, ch_tag(c), fontsize=7.5, color=col, weight="bold", zorder=9)
    ax.set_xlim(-2300 if axis == "y" else -3400, 2300); ax.set_ylim(-40, 1180)
    ax.set_aspect(1.8)
    ax.text(-2280 if axis == "y" else -3380, 1150, "竖向放大 1.8 倍", fontsize=9, color="#666", va="top")
    if axis == "y":
        ax.set_xlabel("← 南    （所有东西投影到一个南北剖面上，看向西）    北 →", fontsize=11)
        ax.set_title("剖面示意（南→北）：上层楼板向北错开，南侧日照、北侧被遮挡", fontsize=14, loc="left")
    else:
        ax.set_xlabel("← 西    （投影到东西剖面，看向北）    东 →", fontsize=11)
        ax.set_title("剖面示意（西→东）：蓝色虚线 = 排水竖管（养鱼场 → 第一层排水低地 → 海）", fontsize=14, loc="left")
    ax.set_ylabel("高度 z (m)")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    name = "section_%s.png" % ("南北" if axis == "y" else "东西")
    fig.savefig(os.path.join(OUT, name), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)

# ---------------------------------------------------------------- 总平面（含西侧外延部分 A、B 和东北方向的对岸）
def overall():
    FM = S["far_megastructures"]; E = FM["l1_extension"]
    fig, ax = plt.subplots(figsize=(18, 10))
    ax.set_facecolor("#cfe3ee")
    for sp in FM["sand"]:
        ax.add_patch(Polygon(sp, closed=True, facecolor="#efe3c2", edgecolor="#b9a774", lw=1, zorder=0))
    ax.add_patch(Polygon(LAY["L0"]["poly"], closed=True, facecolor="#efe3c2", edgecolor="#b9a774", lw=1, zorder=0))
    ax.add_patch(Polygon(E["poly"], closed=True, facecolor="#d8d4c8", edgecolor="#8a8370", lw=1.2, zorder=1))
    # 变体 2 的塌落带：离主城 L1 band[0]–band[1] m
    from matplotlib.path import Path as _P
    import numpy as np
    l1 = LAY["L1"]["poly"]
    def dmain(x, y):
        if _P(l1).contains_point((x, y)):
            return 0.0
        best = 1e9
        for i in range(len(l1)):
            ax_, ay_ = l1[i]; bx_, by_ = l1[(i + 1) % len(l1)]; dx, dy = bx_ - ax_, by_ - ay_
            t = max(0, min(1, ((x - ax_) * dx + (y - ay_) * dy) / (dx * dx + dy * dy)))
            best = min(best, math.hypot(x - ax_ - t * dx, y - ay_ - t * dy))
        return best
    xs = np.arange(-8200, -2600, 40); ys = np.arange(-2300, 2000, 40)
    ep = _P(E["poly"]); D = np.full((len(ys), len(xs)), np.nan)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            if ep.contains_point((x, y)):
                D[j, i] = dmain(x, y)
    b0, b1 = E["band"]
    ax.contourf(xs, ys, D, levels=[b0, b1], colors=["#a89a86"], alpha=0.8, zorder=2)
    ax.text(-3900, -700, "塌落带（斜板 + 骨架）\n离主城 %d–%d m" % (b0, b1), fontsize=9, ha="center", zorder=6)
    ax.text(-4300, 300, "L1 延续板（z=%d）\n破损随距离递增" % E["z"], fontsize=10, ha="center", zorder=6, color="#4a4436")
    for o in ORDER:
        if o == "L0":
            continue
        ax.add_patch(poly_patch(LAY[o]["poly"], LAY[o].get("holes"), facecolor="#999" if o == "L1" else "none", alpha=0.35 if o == "L1" else 1,
                                edgecolor="#555", lw=0.8, zorder=3))
    ax.text(-400, -200, "主城\n（L1–TOP）", fontsize=12, ha="center", zorder=6)
    for m in FM["list"]:
        cs, sn = math.cos(m["rz"]), math.sin(m["rz"]); SX, SY = m["size"]
        pts = [(m["c"][0] + u * cs - v * sn, m["c"][1] + u * sn + v * cs) for u, v in ((-SX / 2, -SY / 2), (SX / 2, -SY / 2), (SX / 2, SY / 2), (-SX / 2, SY / 2))]
        ax.add_patch(Polygon(pts, closed=True, facecolor="none", edgecolor="#6b4f9e", lw=1.6, ls="--", zorder=4))
        ax.text(m["c"][0], m["c"][1], "%s：上层独立、已断开\n层 %s；塔顶 ≈%d" % (m["name"], "/".join(str(z) for z in m["layers"]), m["top"]),
                fontsize=9, ha="center", color="#4b2f7e", zorder=6)
    for (x, y) in S["trunk_towers"]["pos"]:
        ax.add_patch(Circle((x, y), 60, color="#333", zorder=5))
    fs = FM.get("far_shore")
    if fs:
        ax.annotate("对岸剪影（约 34 km 外，方位 %d°）" % fs["az"], xy=(2550, 2300), xytext=(300, 1750), fontsize=10, color="#335",
                    arrowprops=dict(arrowstyle="->", color="#335", lw=1.5), zorder=6)
    ax.set_xlim(-8400, 2600); ax.set_ylim(-2900, 2400); ax.set_aspect("equal"); ax.grid(alpha=0.25)
    ax.set_title("总平面：主城 + 西侧外延部分（A、B 共享 L0/L1，上层独立且断开）", fontsize=14, loc="left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "plan_00_总平面（含外延）.png"), dpi=120, bbox_inches="tight"); plt.close(fig)
    print("wrote plan_00")

def drain_chain():
    """排水链平面图（L4 → L3 → L2 → L1），带纵断面。spec drainage_r20"""
    D = S["drainage_r20"]; Zs = {l["id"]: l["z"] for l in S["layers"]}
    fig = plt.figure(figsize=(13, 11)); ax = fig.add_axes([0.05, 0.25, 0.6, 0.72]); ap = fig.add_axes([0.05, 0.05, 0.9, 0.15])
    for lid, col, lw in (("L2", "#999", 1.2), ("L3", "#555", 1.6), ("L4", "#222", 2.0)):
        L = LAY[lid]; ax.add_patch(poly_patch(L["poly"], L.get("holes"), facecolor="none", edgecolor=col, lw=lw, zorder=1))
        x_, y_ = L["poly"][0]; ax.text(x_ + 10, y_ + 10, lid, color=col, fontsize=9)
    ax.add_patch(Circle(S["trunk_towers"]["pos"][3], 47, facecolor="#56636f", zorder=3)); ax.text(S["trunk_towers"]["pos"][3][0] - 60, S["trunk_towers"]["pos"][3][1] + 50, "4号基干塔", fontsize=8)
    ax.add_patch(Rectangle((-955, 282), 270, 236, facecolor="#cfe0ea", edgecolor="#333", zorder=2)); ax.text(-940, 400, "养鱼场（L3）", fontsize=9, zorder=3)
    ax.add_patch(Rectangle((-560, -860), 320, 155, facecolor="#9cc4dd", edgecolor="#333", zorder=2)); ax.text(-540, -800, "05 排水池（L1）", fontsize=9, zorder=3)
    ax.plot([-620, -180], [-693, -693], color="#7d6b55", lw=5, zorder=3); ax.text(-180, -680, "05 南墙（墙里是集水廊道，接 5 个圆排水口）", fontsize=7.5, ha="right")
    wp = [d for d in S["drainage"] if d["kind"] == "waterway"][0]["pts"]
    segs = [("L4 地下水路（东→西）", wp + [D["inlet"]["manhole"]], "#1f6fb2", (0, (2, 2)), 4),
            ("引水架空管 DN1.8（L3+6，管架）", D["inlet"]["rack"], "#3b8ed0", "-", 2.5),
            ("排水干管 DN2.8（L3 楼板下 z≈490）", D["drain"]["pts"], "#0b4f8a", (0, (6, 2)), 3.5),
            ("L2 明渠（宽 4 m）", D["channel"]["pts"], "#1f6fb2", "-", 6)]
    for lab, pts, col, ls, lw in segs:
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=col, ls=ls, lw=lw, label=lab, zorder=6)
        for a_, b_ in zip(pts, pts[1:]):
            m = ((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2)
            ax.annotate("", xy=(m[0] + (b_[0] - a_[0]) * 0.04, m[1] + (b_[1] - a_[1]) * 0.04), xytext=m, arrowprops=dict(arrowstyle="-|>", color=col, lw=1.2), zorder=7)
    for p, lab in ((D["inlet"]["manhole"], "跌水井 + 竖管 L4→L3（贴 L4 柱子）"), (D["drain"]["pts"][0], "检查井 + 穿板竖管"), (D["drain"]["pts"][-1], "竖管 L3→L2（管卡固定在塔身上）+ 消能池"),
                   (D["sump"]["c"], "渠尾集水井"), ((-333.5, -440), "跨渠小桥（路线）"), ((-333.5, -242), "从高架路两墩之间穿过")):
        ax.plot(*p, "o", color="#c8102e", ms=6, zorder=8); ax.text(p[0] + 20, p[1] + 12, lab, fontsize=7.5, zorder=9)
    ax.set_xlim(-1050, -150); ax.set_ylim(-900, 1450); ax.set_aspect("equal"); ax.legend(loc="upper left", bbox_to_anchor=(1.02, 0.55), fontsize=8.5); ax.set_title("排水链：L4 水路 → 养鱼场 → L2 明渠 → 05 排水池", fontsize=12)
    ax2 = fig.add_axes([0.68, 0.25, 0.3, 0.72]); ax2.axis("off")
    ax2.text(0, 1, "\n".join(["全程重力流、只降不升（标高 m）：", "", "L4 地下水路  ≈678", "跌水井 → 竖管  641 → 546", "架空管  546 → 545（1017 m）", "养鱼场（L3=540）", "检查井 → 穿板竖管  541 → 490",
                               "干管  490 → 487.5（493 m）", "竖管（4号基干塔） 487.5 → 354", "消能池  L2+3（353）", "明渠  渠底 L2+0.5 → +0.3（716 m）", "集水井 → 墙内竖井  350 → 164",
                               "05 圆排水口  164 → 池面 145.5", "05 排水池 → 06 沟壑 → 海"]), va="top", fontsize=9.5, family=plt.rcParams["font.family"])
    xs, zs = [0], [678]
    for d, z in ((0, 641), (95, 546), (1017, 545), (60, 541), (0, 490), (493, 487.5), (0, 354), (20, 351), (716, 350.3), (0, 164), (10, 145.5)):
        xs.append(xs[-1] + d); zs.append(z)
    ap.plot(xs, zs, "-o", color=WATER_COL, ms=3); ap.set_ylabel("z (m)"); ap.set_xlabel("沿线距离 (m)"); ap.set_title("纵断面（示意，竖向段的水平距离按 0 画）", fontsize=9)
    for lid in ("L1", "L2", "L3", "L4"):
        ap.axhline(Zs[lid], color="#bbb", lw=0.8); ap.text(xs[-1] + 20, Zs[lid], lid, fontsize=8, va="center")
    fig.savefig(os.path.join(OUT, "plan_排水链.png"), dpi=110, bbox_inches="tight"); plt.close(fig)

if __name__ == "__main__":
    if "drainage_r20" in S:
        drain_chain()
    overall()
    plan("L0")
    plan("L1")
    plan("L2")
    plan("L3")
    plan("L4")
    plan("L5", extra=["L5U", "TOP"])
    section("y")
    section("x")
