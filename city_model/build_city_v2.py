# -*- coding: utf-8 -*-
"""
少女终末旅行 · 阶层城市 灰模 v2
读取 city_spec_v2.json（与平面图共用），生成 city_greybox_v2.blend。

  blender -b -P build_city_v2.py                    # 只生成 .blend
  blender -b -P build_city_v2.py -- --render        # 同时渲染总览 + 每个截图机位的预览
  在 Blender 界面：Scripting → 打开本文件 → Run Script（glt_geom.py、city_spec_v2.json、fonts/ 需在同一目录）

集合结构：每层一个顶层集合（L0…TOP），里面再分 楼板/桁架/支柱/建筑/地标/连接/排水；
另有 基干塔、联络塔、路线与标记、精修预留、机位。所有“精修预留”是线框盒，不参与渲染，
用来标出以后要精细建模的空间，散布的楼房会自动避开它们。
"""
import bpy, bmesh, json, math, random, os, sys
from mathutils import Vector

def _here():
    try:
        return os.path.dirname(os.path.abspath(__file__))
    except NameError:
        return os.getcwd()
HERE = os.environ.get("GLT_CITY_DIR") or _here()
if not os.path.exists(os.path.join(HERE, "city_spec_v2.json")):
    HERE = bpy.path.abspath("//") or HERE
sys.path.insert(0, HERE)
import importlib, glt_geom
importlib.reload(glt_geom)
from glt_geom import *  # noqa
import glt_detail
importlib.reload(glt_detail)
from glt_detail import building, informal_box, pillar, plate_edge, underside_pipes

S = json.load(open(os.path.join(HERE, "city_spec_v2.json"), encoding="utf-8"))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DO_RENDER = "--render" in ARGS
OUTDIR = os.environ.get("GLT_OUT") or os.path.join(os.path.dirname(HERE), "build")   # default: <repo>/build (git-ignored)
R = random.Random(11)

LAY = {l["id"]: l for l in S["layers"]}
ORDER = [l["id"] for l in S["layers"]]
THICK = {"L1": (14, 22), "L2": (12, 26), "L3": (16, 18), "L4": (9, 30), "L5": (13, 12), "L5U": (7, 16), "TOP": (10, 0)}
Z = {k: v["z"] for k, v in LAY.items()}

# ------------------------------------------------------------------ colors / materials
COL = {
    "sea": (0.55, 0.64, 0.70, 1), "sand": (0.86, 0.80, 0.66, 1),
    "plate": (0.80, 0.79, 0.76, 1), "plate_top": (0.97, 0.97, 0.98, 1), "truss": (0.50, 0.50, 0.52, 1),
    "pillar": (0.60, 0.60, 0.62, 1), "bld": (0.93, 0.92, 0.89, 1), "bld2": (0.74, 0.74, 0.74, 1),
    "informal": (0.86, 0.78, 0.66, 1), "ind": (0.70, 0.72, 0.74, 1), "tank": (0.62, 0.64, 0.66, 1),
    "trunk": (0.32, 0.35, 0.40, 1), "trunk6": (0.20, 0.22, 0.26, 1), "ctower": (0.55, 0.53, 0.50, 1),
    "A": (0.93, 0.47, 0.18, 1), "B": (0.95, 0.75, 0.30, 1), "C": (0.70, 0.62, 0.50, 1),
    "water": (0.30, 0.50, 0.65, 1), "dark": (0.15, 0.15, 0.17, 1), "black": (0.05, 0.05, 0.06, 1),
    "route": (0.85, 0.10, 0.12, 1), "label": (0.10, 0.05, 0.05, 1), "scaffold": (0.55, 0.45, 0.35, 1),
    "statue": (0.66, 0.64, 0.60, 1), "snow": (0.98, 0.98, 1.0, 1),
    "win": (0.34, 0.35, 0.38, 1), "edge": (0.66, 0.66, 0.67, 1), "under": (0.42, 0.43, 0.45, 1),
}
_mats = {}
def mat_for(color):
    key = tuple(round(v, 3) for v in color)
    if key not in _mats:
        m = bpy.data.materials.new("M_%02x%02x%02x" % tuple(int(v * 255) for v in key[:3]))
        m.diffuse_color = color
        _mats[key] = m
    return _mats[key]

# ------------------------------------------------------------------ scene
if bpy.app.background:
    bpy.ops.wm.read_factory_settings(use_empty=True)
else:
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for c in list(bpy.data.collections):
        bpy.data.collections.remove(c)
SCENE = bpy.context.scene

def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or SCENE.collection).children.link(c)
    return c

TOPC = {}
def lc(lid, sub):
    name = "%s %s" % (lid, LAY[lid]["name"]) if lid in LAY else lid
    TOPC[lid] = coll(name)
    return coll("%s_%s" % (lid, sub), TOPC[lid])

def mk(name, bm, collection, color):
    if len(bm.verts) == 0:
        bm.free(); return None
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.color = color
    me.materials.append(mat_for(color))
    collection.objects.link(ob)
    return ob

def boolean_cut(ob, cutter_bm):
    """ob -= cutter (EXACT boolean, evaluated without bpy.ops)"""
    cme = bpy.data.meshes.new("cutter"); cutter_bm.to_mesh(cme); cutter_bm.free()
    cut = bpy.data.objects.new("cutter", cme); SCENE.collection.objects.link(cut)
    m = ob.modifiers.new("cut", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = cut
    try:
        m.solver = "MANIFOLD"
    except Exception:
        pass
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data
    ob.modifiers.clear(); ob.data = new
    new.materials.clear(); new.materials.append(old.materials[0])
    bpy.data.objects.remove(cut, do_unlink=True)
    bpy.data.meshes.remove(cme); bpy.data.meshes.remove(old)

# ------------------------------------------------------------------ lookup helpers
PLATES = [l for l in S["layers"] if l["id"] != "L0"]
def outline(lid):
    return LAY[lid]["poly"]
def holes(lid):
    return LAY[lid].get("holes", [])
EXTRA_HOLES = {"L1": [], "TOP": []}

def on_plate(x, y, lid):
    if not pip(x, y, outline(lid)):
        return False
    return not any(pip(x, y, h) for h in holes(lid) + EXTRA_HOLES.get(lid, []))

def plate_bottom(lid):
    t, tr = THICK[lid]
    return Z[lid] - t - tr

def surface_below(x, y, z):
    best = None
    for l in PLATES:
        if Z[l["id"]] < z - 1 and on_plate(x, y, l["id"]):
            if best is None or Z[l["id"]] > best:
                best = Z[l["id"]]
    return best if best is not None else sand_h(x, y)

def ceiling(x, y, z):
    best = 5000.0
    for l in PLATES:
        if Z[l["id"]] > z + 1 and on_plate(x, y, l["id"]):
            best = min(best, plate_bottom(l["id"]))
    return best

NOISE = VNoise(260, 3)
L0P = outline("L0")
def sand_h(x, y):
    if not pip(x, y, L0P):
        return -8.0
    if not pip_inset(x, y, L0P, 120):
        return -1.5
    base = 2 + 10 * NOISE(x, y)
    if not pip_inset(x, y, L0P, 300):
        base *= 0.4
    return base

# keep-out registry (circles + polygons) used by scatter / pillars
KEEP = []      # (layer or None, x, y, r)
KEEP_POLY = [] # (layer, poly)
def keep(lid, x, y, r):
    KEEP.append((lid, x, y, r))
KEEP_CAM = []  # (layer, x, y, r, step) sight corridors; structure (pillars) only respects the near part
def kept(lid, x, y, pad=0.0, struct=False):
    for l, kx, ky, r in KEEP:
        if (l is None or l == lid) and math.hypot(x - kx, y - ky) < r + pad:
            return True
    for l, kx, ky, r, st in KEEP_CAM:
        if l == lid and (not struct or st < 4) and math.hypot(x - kx, y - ky) < r + pad:
            return True
    for l, p in KEEP_POLY:
        if l == lid and pip(x, y, p):
            return True
    return False

ROUTE_SEG = {}
# "layout_pts" / "layout_pos": pre-refinement values kept so that moving a route or chapter point during refinement
# does not change the keep-out masks (and therefore the RNG stream / scatter layout). Display uses "pts" / "pos".
for r_ in S["route"]:
    pts = r_.get("layout_pts", r_["pts"])
    ROUTE_SEG.setdefault(r_["layer"], []).extend(zip(pts, pts[1:]))
def near_route(lid, x, y, w=22):
    return any(seg_dist(x, y, a, b) < w for a, b in ROUTE_SEG.get(lid, []))

CH = S["chapters"]
CHN = {c["ch"][0]: c for c in CH}
for c in CH:
    keep(c["layer"], c.get("layout_pos", c["pos"])[0], c.get("layout_pos", c["pos"])[1], {"A": 70, "B": 45, "C": 25}[c["pri"]])
TR = S["trunk_towers"]; TOWER_HALF = 48
for (x, y) in TR["pos"]:
    keep(None, x, y, 85)
CT = S["contact_towers"]["list"]
for t in CT:
    for l in (t["from"], t["to"]):
        keep(l, t["pos"][0], t["pos"][1], t["r"] + 30)
for z_ in S["zones"]:
    if z_["kind"] in ("special", "water"):
        KEEP_POLY.append((z_["layer"], z_.get("layout_poly", z_["poly"])))   # layout_poly: pre-refinement zone (keeps the scatter layout unchanged)

# keep a clear sight corridor in front of every shot camera (avoid random buildings blocking the view)
# A camera retuned during refinement keeps its old pose in "layout" so the scatter (and RNG stream) stays unchanged.
def cam_layout(c):
    return c.get("layout", c)
for cam_ in S["cameras"]["list"]:
    if cam_.get("no_keep"):          # shot cameras added after the layout was frozen do not cut sight corridors
        continue
    lx, ly, lz = cam_layout(cam_)["loc"]; tx_, ty_, tz_ = cam_layout(cam_)["look"]
    lay_ = [l["id"] for l in S["layers"] if l["id"] != "L0" and 0 <= lz - l["z"] < 60]
    if not lay_:
        continue
    dx_, dy_ = tx_ - lx, ty_ - ly; n_ = math.hypot(dx_, dy_) or 1
    for k in range(0, 9):
        KEEP_CAM.append((lay_[0], lx + dx_ / n_ * k * 25, ly + dy_ / n_ * k * 25, 18 + k * 3, k))

# ------------------------------------------------------------------ reserved volumes (精修预留)
RES = coll("95 精修预留 Reserved")
def reserve(name, lid, poly_or_c, h, r=None):
    bm = bmesh.new()
    if r is not None:
        add_cyl(bm, (poly_or_c[0], poly_or_c[1], Z[lid] if lid in Z else 0), (poly_or_c[0], poly_or_c[1], (Z[lid] if lid in Z else 0) + h), r, seg=24)
    else:
        extrude_poly(bm, poly_or_c, Z[lid], Z[lid] + h)
    ob = mk("预留_" + name, bm, RES, (0.2, 0.8, 0.4, 1))
    ob.display_type = "WIRE"; ob.hide_render = True

print("terrain ...")
# ================================================================== L0: sand, sea, ruins
c0 = lc("L0", "地形")
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, radius=16000, segments=128)   # 远景巨构在 10 km 外
mk("海 Sea", bm, c0, COL["sea"])
x0, x1, y0, y1 = poly_bounds(L0P); G = 50.0
nx, ny = int((x1 - x0) / G) + 2, int((y1 - y0) / G) + 2
bm = bmesh.new(); V = {}
for i in range(nx):
    for j in range(ny):
        x, y = x0 + i * G, y0 + j * G
        V[(i, j)] = bm.verts.new((x, y, sand_h(x, y)))
for i in range(nx - 1):
    for j in range(ny - 1):
        q = [V[(i, j)], V[(i + 1, j)], V[(i + 1, j + 1)], V[(i, j + 1)]]
        if any(v.co.z > -5 for v in q):
            bm.faces.new(q)
mk("沙地 Sand", bm, c0, COL["sand"])

# edge ruins: tilted / broken pillars in water + unfinished skeleton on the beach
cr = lc("L0", "边缘废墟")
bm = bmesh.new()
for lm in S["landmarks"]:
    if lm["layer"] != "L0":
        continue
    bx0, bx1, by0, by1 = poly_bounds(lm["poly"])
    if "骨架" in lm["name"]:
        # The geometry is generated by scenes/sL0_beach.py (own rng). This block still runs and
        # consumes R (into a throw-away bmesh) so the city layout does not change; L0_SITE hands the
        # frame footprints / column params over to the scene module.
        bm_keep, bm = bm, bmesh.new()
        L0_SITE = {"poly": lm["poly"], "frames": [], "cols": []}
        for (cx, cy, sx, sy, h) in ((1700, -380, 150, 110, 190), (1880, -80, 120, 160, 150), (1650, 150, 170, 90, 120), (2000, 250, 90, 90, 90)):
            L0_SITE["frames"].append((cx, cy, sx, sy, h, R.uniform(-.15, .15)))
        for (cx, cy, sx, sy, h) in ((1760, 620, 130, 100, 170), (1900, 900, 110, 120, 130), (1640, 820, 90, 140, 110)):
            L0_SITE["frames"].append((cx, cy, sx, sy, h, R.uniform(-.15, .15)))
        # contact-tower-sized columns driven into the sand at an angle (未完工工地的残骸；不是躺倒，而是斜插)
        for (bx, by, Lc, tilt, az, rc) in ((1640, -470, 420, 24, -50, 42), (1820, -260, 560, 14, 120, 50), (1990, -480, 300, 32, -70, 36),
                                           (1700, 40, 480, 20, 100, 45), (1950, 180, 350, 35, -40, 40), (1720, 520, 600, 10, 150, 48),
                                           (1880, 800, 380, 26, -20, 40), (1985, 1010, 250, 40, 60, 34)):
            t_, a_ = math.radians(tilt), math.radians(az)
            ax = Vector((math.sin(t_) * math.cos(a_), math.sin(t_) * math.sin(a_), math.cos(t_)))
            p0 = Vector((bx, by, -40)); p1 = p0 + ax * Lc
            add_cyl(bm, p0, p1, rc, seg=24)
            for s_ in range(60, int(Lc) - 10, 45):                  # ring beams like the standing contact towers
                c_ = p0 + ax * s_
                add_cyl(bm, c_, c_ + ax * 3, rc + 2.5, seg=24)
            q1 = ax.cross(Vector((0, 0, 1))).normalized(); q2 = ax.cross(q1).normalized()
            for k in range(7):                                      # broken top: exposed core members
                ang = k * 0.9 + R.uniform(0, .5); rr_ = rc * R.uniform(0.2, 0.8)
                s0 = p1 + (q1 * math.cos(ang) + q2 * math.sin(ang)) * rr_
                add_beam(bm, s0 - ax * 5, s0 + ax * R.uniform(8, 45) + (q1 * R.uniform(-6, 6)), R.uniform(1.5, 3.0))
            L0_SITE["cols"].append((bx, by, Lc, tilt, az, rc))
        bm.free(); bm = bm_keep
        reserve("L0东侧工地：骨架与斜插立柱", "L0", lm["poly"], 200)
    else:
        for k in range(45):
            cx, cy = R.uniform(bx0, bx1), R.uniform(by0, by1)
            if not pip(cx, cy, lm["poly"]):
                continue
            h = R.uniform(30, 160); tilt = R.uniform(0, 0.35); a = R.uniform(0, 6.28)
            top = (cx + h * math.sin(tilt) * math.cos(a), cy + h * math.sin(tilt) * math.sin(a), sand_h(cx, cy) + h * math.cos(tilt))
            add_beam(bm, (cx, cy, -10), top, R.uniform(8, 16))
mk("边缘废墟 Ruins", bm, cr, COL["pillar"])

# ================================================================== plates, trusses, pillars
print("plates ...")
# extra holes: sunken basin (ch5) + canyon (ch6) in L1, exit hole in TOP
basin = [z for z in S["zones"] if z["layer"] == "L1" and z["kind"] == "water"][0]["poly"]
canyon_path = [d for d in S["drainage"] if d["layer"] == "L1"][0]["pts"]
canyon_poly = buffer_path(canyon_path, 14)
EXTRA_HOLES["L1"] = [basin, canyon_poly]
shaft_c = [c for c in S["connectors"] if c["kind"] == "shaft"][0]["pos"]
EXTRA_HOLES["L4"] = [S["pit34"]["poly"]]
EXTRA_HOLES["TOP"] = [[(shaft_c[0] + 7 * math.cos(a / 8 * 6.283), shaft_c[1] + 7 * math.sin(a / 8 * 6.283)) for a in range(8)]]

PILLARS_LOG = []
for L in PLATES:
    lid = L["id"]
    t, tr = THICK[lid]
    pn = {"L1": 0.3, "L2": 0.3, "L3": 0.4, "L4": 0.5, "L5": 0.5, "L5U": 0.45, "TOP": 0.0}[lid]
    dp = (12, 35) if lid in ("L1", "L2") else (20, 70)
    ol = refine(L["poly"], seg=90 if lid not in ("L1", "L2") else 120, p_notch=pn, r=random.Random(sum(map(ord, lid))), depth=dp)
    L["outline_r"] = ol
    bm = bmesh.new(); extrude_poly(bm, ol, Z[lid] - t, Z[lid])
    ob = mk("%s_楼板 Plate" % lid, bm, lc(lid, "楼板"), COL["plate_top"] if lid == "TOP" else COL["plate"])
    hs = holes(lid) + EXTRA_HOLES.get(lid, [])
    if hs:
        cb = bmesh.new()
        for h in hs:
            extrude_poly(cb, h if area2(h) > 0 else h[::-1], Z[lid] - t - 5, Z[lid] + 5)
        boolean_cut(ob, cb)
    if tr <= 0:
        continue
    # trusses: grid ribs + perimeter V truss
    bm = bmesh.new(); g = 90.0
    bx0, bx1, by0, by1 = poly_bounds(ol); zt = Z[lid] - t - tr / 2
    x = math.floor(bx0 / g) * g
    while x < bx1:
        y = math.floor(by0 / g) * g
        while y < by1:
            if on_plate(x + g / 2, y, lid) and pip_inset(x + g / 2, y, ol, 25):
                add_box(bm, (x + g / 2, y, zt), (g, 2.5, tr))
            if on_plate(x, y + g / 2, lid) and pip_inset(x, y + g / 2, ol, 25):
                add_box(bm, (x, y + g / 2, zt), (2.5, g, tr))
            y += g
        x += g
    zb, zl = Z[lid] - t, Z[lid] - t - tr; flip = False
    for i in range(len(ol)):
        a, b = Vector(ol[i]), Vector(ol[(i + 1) % len(ol)])
        n = max(1, int((b - a).length / 30))
        for k in range(n):
            p, q = a + (b - a) * (k / n), a + (b - a) * ((k + 1) / n)
            add_beam(bm, (p.x, p.y, zb if flip else zl), (q.x, q.y, zl if flip else zb), 1.8)
            add_beam(bm, (p.x, p.y, zl), (q.x, q.y, zl), 2.0)
            flip = not flip
    mk("%s_桁架 Truss" % lid, bm, lc(lid, "桁架"), COL["truss"])
    bp, bd = bmesh.new(), bmesh.new()
    plate_edge(bp, bd, ol, Z[lid], t, sum(map(ord, lid)) * 31, lambda x_, y_, l_=lid: on_plate(x_, y_, l_),
               keep_fn=lambda x_, y_, l_=lid: kept(l_, x_, y_, 8) or near_route(l_, x_, y_, 15))
    mk("%s_边缘护墙 Parapets" % lid, bp, lc(lid, "楼板"), COL["edge"]); mk("%s_边缘破损 Broken edge" % lid, bd, lc(lid, "楼板"), COL["truss"])
    bu = bmesh.new()
    underside_pipes(bu, poly_bounds(ol), zl, g, lambda x_, y_, l_=lid, o_=ol: on_plate(x_, y_, l_) and pip_inset(x_, y_, o_, 30), sum(map(ord, lid)) * 17)
    mk("%s_底部管线 Under-pipes" % lid, bu, lc(lid, "桁架"), COL["under"])
    # pillars with mushroom capitals, down to whatever is below
    if lid in ("TOP",):
        continue
    bm = bmesh.new()
    sp = {"L1": 170, "L2": 210, "L3": 230, "L4": 200, "L5": 220, "L5U": 120}[lid]
    w = {"L1": 20, "L2": 16, "L3": 16, "L4": 12, "L5": 22, "L5U": 10}[lid]
    off = R.uniform(0, sp)
    x = math.floor(bx0 / sp) * sp + off
    while x < bx1:
        y = math.floor(by0 / sp) * sp + off * 0.6
        while y < by1:
            px, py = x + R.uniform(-20, 20), y + R.uniform(-20, 20)
            y += sp
            if R.random() > (0.92 if lid == "L5" else 0.8) or not on_plate(px, py, lid) or not pip_inset(px, py, ol, 40):
                continue
            zbot = surface_below(px, py, Z[lid])
            below = None
            for l2 in PLATES:
                if Z[l2["id"]] == zbot:
                    below = l2["id"]
            if kept(below or "L0", px, py, 20, struct=True) or (below and near_route(below, px, py, 30)):
                continue
            if any(pip(px, py, h) for h in EXTRA_HOLES["L1"]) and below == "L1":
                continue
            top = zl
            # 头顶压着几层就适度加粗（每层 +7%，最多 1.3 倍）——看起来合理即可，不按真实受力算；不碰 R
            n_up = sum(1 for l2 in PLATES if Z[l2["id"]] > Z[lid] and on_plate(px, py, l2["id"]))
            w_e = w * min(1.3, 1 + 0.07 * n_up)
            pillar(bm, px, py, zbot, top, w_e); PILLARS_LOG.append((lid, px, py, zbot, top, w_e))   # 给柱子破损 / 承重模块用
        x += sp
    for ep in S.get("extra_pillars", {}).get("list", []):
        if ep["layer"] != lid:
            continue
        px, py = ep["pos"]; we = ep.get("w", w); zbot = surface_below(px, py, Z[lid]); top = zl
        pillar(bm, px, py, zbot, top, we); PILLARS_LOG.append((lid, px, py, zbot, top, we))
        keep(None, px, py, we)
    mk("%s_支柱 Pillars" % lid, bm, lc(lid, "支柱"), COL["pillar"])

# ================================================================== irregularity: edge fragments, raised terraces, hanging debris
print("fragments ...")
FR = random.Random(5)
def far_from_story(x, y, d=170):
    if any(math.hypot(x - c.get("layout_pos", c["pos"])[0], y - c.get("layout_pos", c["pos"])[1]) < d for c in CH):
        return False
    if any(math.hypot(x - t["pos"][0], y - t["pos"][1]) < d for t in CT):
        return False
    return not any(math.hypot(x - cam_layout(c)["loc"][0], y - cam_layout(c)["loc"][1]) < d for c in S["cameras"]["list"])
def blob(cx, cy, rx, ry, rot, n=7):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n + FR.uniform(-0.25, 0.25); rr = FR.uniform(0.7, 1.0)
        px, py = rx * rr * math.cos(a), ry * rr * math.sin(a)
        pts.append((cx + px * math.cos(rot) - py * math.sin(rot), cy + px * math.sin(rot) + py * math.cos(rot)))
    return pts
for lid, nfrag, nterr in (("L2", 4, 0), ("L3", 7, 2), ("L4", 6, 3), ("L5", 7, 3), ("L5U", 3, 1)):
    ol = LAY[lid]["outline_r"]; t, tr = THICK[lid]
    bm, bt, bh = bmesh.new(), bmesh.new(), bmesh.new()
    tries = 0; made = 0
    while made < nfrag and tries < 200:
        tries += 1
        i = FR.randrange(len(ol)); A, B = Vector(ol[i]), Vector(ol[(i + 1) % len(ol)])
        if (B - A).length < 30:
            continue
        P_ = A + (B - A) * FR.uniform(0.2, 0.8); d = (B - A).normalized(); nout = Vector((d.y, -d.x))
        if pip(P_.x + nout.x * 20, P_.y + nout.y * 20, LAY[lid]["poly"]):
            nout = -nout
        c = P_ + nout * FR.uniform(20, 70)
        if not far_from_story(c.x, c.y):
            continue
        rx, ry = FR.uniform(40, 120), FR.uniform(25, 70)
        dz = FR.choice([-1, 1]) * FR.uniform(10, 45)
        poly = blob(c.x, c.y, rx, ry, math.atan2(d.y, d.x))
        zt = Z[lid] + dz
        extrude_poly(bm, poly, zt - t * FR.uniform(0.6, 1.2), zt)
        for k in range(3):                                         # struts back to the main plate / down
            q = poly[FR.randrange(len(poly))]
            add_beam(bt, (q[0], q[1], zt - t), (P_.x, P_.y, Z[lid] - t - tr * FR.random()), FR.uniform(2, 5))
        if dz > 0 and FR.random() < 0.7:
            for k in range(FR.randint(2, 6)):                       # a few buildings on raised fragments
                q = poly[FR.randrange(len(poly))]; qx, qy = (q[0] + c.x) / 2, (q[1] + c.y) / 2
                h = FR.uniform(8, 30); add_box(bm, (qx, qy, zt + h / 2), (FR.uniform(10, 25), FR.uniform(10, 25), h))
        made += 1
    for k in range(int(len(ol) * 0.25)):                             # broken slabs hanging below the edge
        i = FR.randrange(len(ol)); A, B = Vector(ol[i]), Vector(ol[(i + 1) % len(ol)])
        P_ = A + (B - A) * FR.random()
        if not far_from_story(P_.x, P_.y, 120):
            continue
        L_ = FR.uniform(20, 60)
        add_beam(bh, (P_.x, P_.y, Z[lid] - t), (P_.x + FR.uniform(-15, 15), P_.y + FR.uniform(-15, 15), Z[lid] - t - L_), FR.uniform(8, 25), FR.uniform(2, 5))
    made = 0; tries = 0
    while made < nterr and tries < 300:                              # raised terraces inside the layer (高低差)
        tries += 1
        bx0, bx1, by0, by1 = poly_bounds(LAY[lid]["poly"])
        cx_, cy_ = FR.uniform(bx0, bx1), FR.uniform(by0, by1)
        if not pip_inset(cx_, cy_, ol, 120) or not far_from_story(cx_, cy_, 200) or near_route(lid, cx_, cy_, 120):
            continue
        poly = blob(cx_, cy_, FR.uniform(70, 140), FR.uniform(50, 100), FR.uniform(0, 3))
        h = FR.uniform(12, 35)
        if Z[lid] + h > ceiling(cx_, cy_, Z[lid]) - 20:
            continue
        extrude_poly(bm, poly, Z[lid] + h - 6, Z[lid] + h)
        for q in poly:
            add_box(bt, (q[0], q[1], Z[lid] + (h - 6) / 2), (4, 4, h - 6))
        KEEP_POLY.append((lid, poly)); made += 1
    mk("%s_碎片与台地" % lid, bm, lc(lid, "楼板"), COL["plate"])
    mk("%s_碎片支撑" % lid, bt, lc(lid, "桁架"), COL["truss"])
    mk("%s_垂挂残板" % lid, bh, lc(lid, "桁架"), COL["pillar"])

# ================================================================== trunk towers (square, 1–6)
print("towers ...")
ctr = coll("80 基干塔 Trunk towers")
for i, (x, y) in enumerate(TR["pos"]):
    bm = bmesh.new()
    rr = TOWER_HALF + (12 if i == 5 else 0)
    add_cyl(bm, (x, y, 0), (x, y, TR["z_top"]), rr, seg=40)
    for zz in range(40, int(TR["z_top"]), 70):
        add_ring(bm, (x, y), rr - 1, rr + 5, zz, zz + 4, seg=40)
    for k in range(8):                                   # vertical ribs
        a = k * math.pi / 4
        add_box(bm, (x + (rr + 1.5) * math.cos(a), y + (rr + 1.5) * math.sin(a), TR["z_top"] / 2), (3, 3, TR["z_top"]), a)
    add_cyl(bm, (x, y, TR["z_top"]), (x, y, TR["z_top"] + 18), rr - 12, seg=40)
    mk("基干塔%d" % (i + 1), bm, ctr, COL["trunk6"] if i == 5 else COL["trunk"])
t6 = TR["pos"][5]
reserve("第六基干塔_塔脚与电梯厅(第39话)", "L3", (t6[0], t6[1]), 60, r=110)

# ================================================================== contact towers (联络塔 01–09)
cct = coll("81 联络塔 Contact towers")
for t in CT:
    x, y = t["pos"]; r = t["r"]; z0, z1 = Z[t["from"]], Z[t["to"]]
    bm = bmesh.new()
    add_cyl(bm, (x, y, z0), (x, y, z1 + 6), r, seg=28)
    add_cyl(bm, (x, y, z1), (x, y, z1 + 2), r + 14, seg=28)          # top platform (第8话 p154)
    for zz in range(int(z0) + 25, int(z1), 40):
        add_ring(bm, (x, y), r - 0.5, r + 2.5, zz, zz + 2, seg=28)
    if t["kind"] == "big":
        # external elevator rails + cage on the south-west face
        a = math.radians(225); ex, ey = x + (r + 4) * math.cos(a), y + (r + 4) * math.sin(a)
        for s in (-1, 1):
            px, py = ex + s * 4 * math.cos(a + 1.57), ey + s * 4 * math.sin(a + 1.57)
            add_beam(bm, (px, py, z0), (px, py, z1), 1.2)
        add_box(bm, (ex + 3 * math.cos(a), ey + 3 * math.sin(a), z0 + (z1 - z0) * 0.6), (7, 7, 5), a)
    else:
        # thin: inner spiral is hidden; show a stretch of external cantilever ramp (第21话 p093–098) + broken lift frame
        add_spiral_ramp(bm, (x, y), r + 6, z0 + (z1 - z0) * 0.45, z0 + (z1 - z0) * 0.75, 0.9, 8, a0=1.0)
        for s in (-1, 1):
            add_beam(bm, (x + r + 3, y + s * 4, z0), (x + r + 3, y + s * 4, z1), 1.0)
        bmi = bm
        add_spiral_ramp(bmi, (x, y), r * 0.55, z0, z1, 6, r * 0.5, a0=0.0)  # inner ramp (inside the shell)
        add_lattice_cyl(bmi, (x, y), 3, z0, z1, posts=4, ring_dz=12, w=0.8)
    ob = mk("联络塔%s" % t["no"], bm, cct, COL["A"] if "ch" in t else COL["ctower"])
    if "ch" in t:
        reserve("联络塔%s(第%d话)" % (t["no"], t["ch"]), t["from"], (x, y), z1 - z0 + 20, r=r + 40)

# ================================================================== zone scatter
print("zones ...")
CAMS_XYZ = [c["loc"] for c in S["cameras"]["list"]] + [c["layout"]["loc"] for c in S["cameras"]["list"] if "layout" in c]   # LOD only (no RNG)
# 路线两侧也用逐窗细节（跟随主角的镜头会贴着这些楼走）。路线点按 80 m 网格分桶；窗户的随机数按楼坐标哈希，不碰 R。
ROUTE_LOD_R = 110.0
_RB = {}
for _r in S["route"]:
    for _p in _r["pts"]:
        _RB.setdefault((_r["layer"], int(_p[0] // 80), int(_p[1] // 80)), []).append((_p[0], _p[1]))
ROUTE_LOD_N = [0]
def _near_route_lod(lid, x, y):
    ix, iy = int(x // 80), int(y // 80)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for (px, py) in _RB.get((lid, ix + dx, iy + dy), ()):
                if (px - x) ** 2 + (py - y) ** 2 < ROUTE_LOD_R ** 2:
                    return True
    return False
def LOD(lid, x, y):
    z = Z.get(lid, 0)
    for cx, cy, cz in CAMS_XYZ:
        if abs(cz - z) < 150 and abs(cx - x) < 320 and abs(cy - y) < 320 and math.hypot(cx - x, cy - y) < 320:
            return 2
    if _near_route_lod(lid, x, y):
        ROUTE_LOD_N[0] += 1
        return 2
    return 1
CUR = {}
BLD_LOG = []   # layout fingerprint: every scattered building's center/size, hashed before the scene modules run
def BLD(target, c, s, rz=0.0, style="apt"):
    BLD_LOG.append((round(c[0], 2), round(c[1], 2), round(c[2], 2), round(s[0], 2), round(s[1], 2), round(s[2], 2)))
    trim = CUR["bm2"] if target is CUR["bm"] else CUR["bm"]
    building(target, trim, CUR["bw"], c, s, rz, style, LOD(CUR["lid"], c[0], c[1]))
def IBX(target, c, s, rz=0.0):
    informal_box(target, CUR["bm2"] if target is CUR["bm"] else CUR["bm"], CUR["bw"], c, s, rz)

def zone_ok(lid, x, y, pad=0):
    return on_plate(x, y, lid) and not kept(lid, x, y, pad) and not near_route(lid, x, y)

def gen_boxes(lid, poly, cell, p, w_rng, h_rng, bm, bm2=None, slab=False, cap_frac=1.0, style="apt"):
    bx0, bx1, by0, by1 = poly_bounds(poly); n = 0
    x = bx0 + cell / 2
    while x < bx1:
        y = by0 + cell / 2
        while y < by1:
            px, py = x + R.uniform(-cell * .15, cell * .15), y + R.uniform(-cell * .15, cell * .15)
            y += cell
            if R.random() > p or not pip(px, py, poly) or not zone_ok(lid, px, py, 10):
                continue
            ceil = (ceiling(px, py, Z[lid]) - 8 - Z[lid]) * cap_frac
            h = min(R.uniform(*h_rng), ceil)
            if h < 5:
                continue
            w, d = R.uniform(*w_rng), R.uniform(*w_rng)
            if slab:
                w, d = R.uniform(12, 18), R.uniform(cell * 0.9, cell * 1.6)
            w, d = min(w, cell * 0.9), min(d, cell * 1.7)
            tgt = bm2 if (bm2 is not None and R.random() < 0.2) else bm
            BLD(tgt, (px, py, Z[lid] + h / 2), (w, d, h), 0.0, style)
            n += 1
        x += cell
    return n

ZONE_COUNT = 0
for zn in S["zones"]:
    lid, kind, poly = zn["layer"], zn["kind"], zn.get("layout_poly", zn["poly"])
    col = lc(lid, "建筑")
    bm, bm2 = bmesh.new(), bmesh.new()
    CUR.update(bm=bm, bm2=bm2, bw=bmesh.new(), lid=lid)
    if kind == "residential":
        hr = (10, 40) if lid != "L2" else (20, 70)
        ZONE_COUNT += gen_boxes(lid, poly, 38, 0.6, (12, 28), hr, bm, bm2)
    elif kind == "residential_fade":
        # density & height fall off with distance from contact tower 03 → far away: sparse thin "tombstones"
        fd = zn["fade"]; fcx, fcy = fd["center"]
        bx0, bx1, by0, by1 = poly_bounds(poly); cell = 34
        xx = bx0 + cell / 2
        while xx < bx1:
            yy = by0 + cell / 2
            while yy < by1:
                px, py = xx + R.uniform(-8, 8), yy + R.uniform(-8, 8); yy += cell
                if not pip(px, py, poly) or not zone_ok(lid, px, py, 6):
                    continue
                dd = max(0.0, math.hypot(px - fcx, py - fcy) - fd["r0"])
                f = math.exp(-dd / fd["falloff"])
                if R.random() > 0.08 + 0.82 * f:
                    continue
                if f > 0.35:
                    h = R.uniform(10, 25 + 35 * f); w, dpt = R.uniform(12, 26), R.uniform(12, 26)
                else:   # far: thin standing slabs / towers, like grave markers in the low sun
                    h = R.uniform(18, 60); w, dpt = R.uniform(6, 12), R.uniform(10, 22)
                h = min(h, ceiling(px, py, Z[lid]) - 8 - Z[lid])
                BLD(bm if R.random() < .8 else bm2, (px, py, Z[lid] + h / 2), (w, dpt, h), R.choice([0, 0, 0, R.uniform(-.2, .2)]), "apt" if f > 0.35 else "thin")
                ZONE_COUNT += 1
            xx += cell
    elif kind == "residential_dense":
        ZONE_COUNT += gen_boxes(lid, poly, 26, 0.85, (10, 22), (15, 70), bm, bm2, style="tower")
    elif kind == "residential_slab":
        bx0, bx1, by0, by1 = poly_bounds(poly)
        for xx in range(int(bx0) + 30, int(bx1) - 10, 55):
            yy = by0 + 20
            while yy < by1 - 40:
                L_ = R.uniform(120, 260); cy = yy + L_ / 2
                if pip(xx, cy, poly) and zone_ok(lid, xx, cy, 5) and zone_ok(lid, xx, yy + 10) and zone_ok(lid, xx, yy + L_ - 10):
                    h = min(R.uniform(45, 75), ceiling(xx, cy, Z[lid]) - 8 - Z[lid])
                    BLD(bm, (xx, cy, Z[lid] + h / 2), (16, L_, h), 0.0, "slab"); ZONE_COUNT += 1
                yy += L_ + 25
    elif kind == "residential_informal":
        # dense stacked boxes, plus "barnacles" on contact tower 03
        bx0, bx1, by0, by1 = poly_bounds(poly)
        for k in range(1600):
            px, py = R.uniform(bx0, bx1), R.uniform(by0, by1)
            if not pip(px, py, poly) or not zone_ok(lid, px, py):
                continue
            t3p = [t for t in CT if t.get("ch") == 8][0]["pos"]
            ang = math.degrees(math.atan2(py - t3p[1], px - t3p[0]))
            if math.hypot(px - t3p[0], py - t3p[1]) < 140 and abs(((ang - 225) + 180) % 360 - 180) < 25:
                continue
            hz = Z[lid]; cap = min(ceiling(px, py, Z[lid]) - 10, Z[lid] + 110)
            for s in range(R.randint(1, 7)):
                sz = R.uniform(6, 14)
                if hz + sz > cap:
                    break
                IBX(bm if R.random() < .8 else bm2, (px + R.uniform(-3, 3), py + R.uniform(-3, 3), hz + sz / 2), (sz * R.uniform(.8, 1.4), sz, sz), R.choice([0, 0, .1, -.1]))
                hz += sz
            ZONE_COUNT += 1
        t3 = [t for t in CT if t.get("ch") == 8][0]; tx, ty = t3["pos"]; tr_ = t3["r"]
        for k in range(700):
            a = R.uniform(0, 6.283); zz = R.uniform(Z["L1"], Z["L1"] + 120 * R.random() ** 0.6)
            if abs(((math.degrees(a) - 225) + 180) % 360 - 180) < 28:
                continue  # keep the external elevator path (SW face) clear — 第8话电梯镜头
            sz = R.uniform(4, 12); dist = tr_ + sz / 2 + R.uniform(0, 6)
            add_box(bm, (tx + dist * math.cos(a), ty + dist * math.sin(a), zz), (sz, sz * R.uniform(.7, 1.5), sz * R.uniform(.6, 1.2)), a)
            if R.random() < 0.15:
                add_beam(bm2, (tx + (tr_ + 1) * math.cos(a), ty + (tr_ + 1) * math.sin(a), zz - sz), (tx + dist * math.cos(a), ty + dist * math.sin(a), zz - sz / 2), 0.6)
        # transition ring (150 m) outside the informal block: density / height taper down
        ix0, ix1, iy0, iy1 = poly_bounds(poly)
        for k in range(900):
            px, py = R.uniform(ix0 - 150, ix1 + 150), R.uniform(iy0 - 150, iy1 + 150)
            if pip(px, py, poly) or not zone_ok(lid, px, py, 6):
                continue
            dx = max(ix0 - px, 0, px - ix1); dy = max(iy0 - py, 0, py - iy1); dd = math.hypot(dx, dy)
            if dd > 150 or R.random() > 0.9 * (1 - dd / 150):
                continue
            hz = Z[lid]; cap = min(ceiling(px, py, Z[lid]) - 10, Z[lid] + 110 * (1 - dd / 150) + 15)
            for st_ in range(R.randint(1, max(1, int(5 * (1 - dd / 150)) + 1))):
                sz = R.uniform(6, 14)
                if hz + sz > cap:
                    break
                IBX(bm2 if R.random() < .5 else bm, (px, py, hz + sz / 2), (sz * R.uniform(.8, 1.4), sz, sz))
                hz += sz
        reserve("联络塔03周边加建住宅(第7话)", lid, poly, 120)
    elif kind in ("industrial", "dark"):
        bx0, bx1, by0, by1 = poly_bounds(poly)
        dens = 0.35 if lid in ("L1", "L2") else 0.25
        ZONE_COUNT += gen_boxes(lid, poly, 60, dens, (20, 55), (8, 34), bm, bm2, style="shed")
        for k in range(int((bx1 - bx0) * (by1 - by0) / 60000)):
            px, py = R.uniform(bx0, bx1), R.uniform(by0, by1)
            if pip(px, py, poly) and zone_ok(lid, px, py, 15):
                rr = R.uniform(6, 14); h = min(R.uniform(12, 30), ceiling(px, py, Z[lid]) - 10 - Z[lid])
                if h > 5:
                    add_cyl(bm2, (px, py, Z[lid]), (px, py, Z[lid] + h), rr, seg=14)
        if kind == "dark":
            for xx in range(int(bx0) + 20, int(bx1), 40):
                for yy in range(int(by0) + 20, int(by1), 40):
                    if pip(xx, yy, poly):
                        add_box(bm2, (xx, yy, Z[lid] + 15), (4, 4, 30))
            add_box(bm2, ((bx0 + bx1) / 2, (by0 + by1) / 2, Z[lid] + 31), (bx1 - bx0, by1 - by0, 2))
    elif kind == "construction":
        bx0, bx1, by0, by1 = poly_bounds(poly)
        for xx in range(int(bx0) + 30, int(bx1), 65):
            for yy in range(int(by0) + 30, int(by1), 65):
                px, py = xx + R.uniform(-15, 15), yy + R.uniform(-15, 15)
                if R.random() < 0.55 and pip(px, py, poly) and zone_ok(lid, px, py, 10):
                    h = min(R.uniform(20, 80), ceiling(px, py, Z[lid]) - 10 - Z[lid])
                    if h < 8:
                        continue
                    sx, sy = R.uniform(18, 40), R.uniform(18, 40); rz = R.choice([0, 1.57, R.uniform(0, 3)])
                    add_scaffold(bm, (px, py, Z[lid]), sx, sy, h, step=8, rz=rz)
                    add_box(bm2, (px, py, Z[lid] + h * .3), (sx * .45, sy * .45, h * .6), rz)
                    ZONE_COUNT += 1
        if lid in ("L5",) and "塔吊" in zn["name"]:
            for k in range(6):
                px, py = R.uniform(bx0, bx1), R.uniform(by0, by1)
                if zone_ok(lid, px, py, 10):
                    h = R.uniform(90, 160); a = R.uniform(0, 6.28)
                    add_lattice_cyl(bm, (px, py), 3, Z[lid], Z[lid] + h, posts=4, ring_dz=6, w=0.7)
                    add_beam(bm, (px - 30 * math.cos(a), py - 30 * math.sin(a), Z[lid] + h), (px + 70 * math.cos(a), py + 70 * math.sin(a), Z[lid] + h), 2)
    elif kind == "poles":
        bx0, bx1, by0, by1 = poly_bounds(poly)
        for xx in range(int(bx0) + 6, int(bx1), 14):
            for yy in range(int(by0) + 6, int(by1), 14):
                px, py = xx + R.uniform(-4, 4), yy + R.uniform(-4, 4)
                if R.random() < .7 and pip(px, py, poly) and zone_ok(lid, px, py):
                    add_beam(bm, (px, py, Z[lid]), (px, py, min(Z[lid] + R.uniform(30, 80), ceiling(px, py, Z[lid]) - 2)), 1.3)
    elif kind == "pipes":
        bx0, bx1, by0, by1 = poly_bounds(poly)
        for k in range(40):
            h = Z[lid] + R.choice([6, 10, 15, 22, 30]); rr = R.choice([2, 3, 4.5])
            if R.random() < .6:
                yy = R.uniform(by0, by1); add_cyl(bm, (bx0, yy, h), (bx1, yy, h), rr, seg=10)
            else:
                xx = R.uniform(bx0, bx1); add_cyl(bm, (xx, by0, h), (xx, by1, h), rr, seg=10)
        for xx in range(int(bx0) + 10, int(bx1), 35):
            for yy in range(int(by0) + 10, int(by1), 35):
                add_beam(bm2, (xx, yy, Z[lid]), (xx, yy, Z[lid] + 32), 1.2)
        add_cyl(bm, (bx0, (by0 + by1) / 2, Z[lid] + 9), (bx1, (by0 + by1) / 2, Z[lid] + 9), 8, seg=16)  # walkable giant pipe
    elif kind == "wind":
        bx0, bx1, by0, by1 = poly_bounds(poly)
        for xx in range(int(bx0) + 10, int(bx1), 26):
            for yy in range(int(by0) + 10, int(by1), 26):
                px, py = xx + R.uniform(-6, 6), yy + R.uniform(-6, 6)
                if pip(px, py, poly) and zone_ok(lid, px, py, 5):
                    add_beam(bm2, (px, py, Z[lid]), (px, py, Z[lid] + 16), 0.5)
                    add_box(bm, (px + 3, py, Z[lid] + 11), (0.3, R.uniform(6, 9), 6), R.uniform(-.6, .6))   # sail panel (截图 30 风电场)
    elif kind == "avenue":
        pass  # statues placed with the temple below
    elif kind == "empty":
        bx0, bx1, by0, by1 = poly_bounds(poly)
        for k in range(30):
            px, py = R.uniform(bx0, bx1), R.uniform(by0, by1)
            if pip(px, py, poly) and zone_ok(lid, px, py):
                add_box(bm2, (px, py, Z[lid] + 1.5), (R.uniform(3, 12), R.uniform(3, 8), R.uniform(2, 5)), R.uniform(0, 3))
    mk("%s_%s" % (lid, zn["name"][:14]), bm, col, COL["informal"] if kind == "residential_informal" else (COL["ind"] if kind in ("industrial", "pipes", "dark") else (COL["scaffold"] if kind == "construction" else COL["bld"])))
    mk("%s_%s_2" % (lid, zn["name"][:14]), bm2, col, COL["bld2"] if kind != "wind" else COL["pillar"])
    mk("%s_%s_窗" % (lid, zn["name"][:14]), CUR["bw"], col, COL["win"])
print("   scattered buildings:", ZONE_COUNT)

# filler for plates/areas with no zone
FILL = {"L3": (70, 0.22, (20, 50), (8, 30)), "L4": (80, 0.15, (15, 40), (6, 25))}
for lid, (cell, p, wr, hr) in FILL.items():
    zpolys = [z.get("layout_poly", z["poly"]) for z in S["zones"] if z["layer"] == lid]
    bm, bm2 = bmesh.new(), bmesh.new()
    CUR.update(bm=bm, bm2=bm2, bw=bmesh.new(), lid=lid)
    ol = outline(lid); bx0, bx1, by0, by1 = poly_bounds(ol)
    x = bx0 + cell / 2
    while x < bx1:
        y = by0 + cell / 2
        while y < by1:
            if R.random() < p and on_plate(x, y, lid) and pip_inset(x, y, ol, 30) and not any(pip(x, y, zp) for zp in zpolys) and zone_ok(lid, x, y, 15):
                h = min(R.uniform(*hr), ceiling(x, y, Z[lid]) - 10 - Z[lid])
                if h > 5:
                    BLD(bm if R.random() < .8 else bm2, (x, y, Z[lid] + h / 2), (R.uniform(*wr), R.uniform(*wr), h))
            y += cell
        x += cell
    mk("%s_填充建筑" % lid, bm, lc(lid, "建筑"), COL["bld"]); mk("%s_填充建筑2" % lid, bm2, lc(lid, "建筑"), COL["bld2"])
    mk("%s_填充建筑_窗" % lid, CUR["bw"], lc(lid, "建筑"), COL["win"])

# ================================================================== chapter landmarks (placeholder massing)
print("landmarks ...")
def P(n):
    c = CHN[n]; return c["pos"][0], c["pos"][1], Z[c["layer"]]
LM = {}
def lmb(key, lid):
    if key not in LM:
        LM[key] = (bmesh.new(), lid)
    return LM[key][0]

# 01 shell (城市基盘壳层): caisson from sand through L1; east slope + door; west high truss bridge + stair tower
sh = [z for z in S["zones"] if z["name"].startswith("城市基盘壳层")][0]["poly"]
sx0, sx1, sy0, sy1 = poly_bounds(sh); scy = (sy0 + sy1) / 2
b = lmb("01 城市基盘壳层", "L1")
SH_TOP = Z["L1"] + 140
add_box(b, ((sx0 + sx1) / 2, scy, SH_TOP / 2), (sx1 - sx0, sy1 - sy0, SH_TOP))
for k in range(3):
    add_cyl(b, (sx1 + 0.5, scy - 100 + k * 100, Z["L1"] + 60), (sx1 + 6, scy - 100 + k * 100, Z["L1"] + 60), 28, seg=24)   # intake fans (east face)
add_beam(b, (1000, -960, Z["L1"] + 1), (sx1 + 5, -940, Z["L1"] + 30), 18, 3)                          # 越过斜坡
add_box(b, (sx1 + 2, -940, Z["L1"] + 38), (6, 16, 16))                                              # east door
bz = Z["L1"] + 118
add_box(b, (sx0 - 150, -945, bz), (300, 10, 3))                                                     # truss bridge deck
for k in range(16):
    xx = sx0 - k * 19
    add_beam(b, (xx, -950, bz), (xx - 19, -950, bz + 9) if k % 2 == 0 else (xx - 19, -950, bz), 1.2)
    add_beam(b, (xx, -940, bz), (xx - 19, -940, bz + 9) if k % 2 == 0 else (xx - 19, -940, bz), 1.2)
    add_beam(b, (xx, -950, bz + 9), (xx - 19, -950, bz + 9), 1.0); add_beam(b, (xx, -940, bz + 9), (xx - 19, -940, bz + 9), 1.0)
add_lattice_cyl(b, (sx0 - 305, -945), 7, Z["L1"], bz, posts=6, ring_dz=10, w=0.9)                   # stair tower down to L1
add_spiral_stair(b, (sx0 - 305, -945), 1, 6, Z["L1"], bz, 7, rise=3)
reserve("01壳层内部与出口桁架桥", "L1", [[sx0 - 330, -1000], [sx1 + 20, -1000], [sx1 + 20, -890], [sx0 - 330, -890]], 145)

# 02 battlefield: tanks + crashed large aircraft (截图02)
x, y, z = P(2); b = lmb("02 战争", "L1")
for k in range(6):
    tx, ty, rz = x + R.uniform(-130, 130), y + R.uniform(-100, 100), R.uniform(0, 3)
    add_box(b, (tx, ty, z + 2), (9, 4, 3), rz); add_box(b, (tx, ty, z + 4.5), (4, 3, 2), rz)
add_cyl(b, (x - 60, y - 40, z + 4), (x + 40, y + 30, z + 6), 5, seg=12)
add_box(b, (x - 5, y - 2, z + 5), (8, 70, 1.5), 0.6)

# 03 old power plant + bath
x, y, z = P(3); b = lmb("03 旧发电所", "L1")
add_box(b, (x, y + 40, z + 20), (110, 70, 40))
for k in range(3):
    add_cyl(b, (x - 30 + k * 30, y + 80, z), (x - 30 + k * 30, y + 80, z + 75), 6, r2=4)
for k in range(5):
    add_cyl(b, (x - 80, y - 10 + k * 8, z + 8 + k * 3), (x + 70, y - 10 + k * 8, z + 8 + k * 3), 2.5, seg=10)
add_box(b, (x + 50, y - 30, z + 1), (14, 10, 2))

# 04 warehouses
x, y, z = P(4); b = lmb("04 仓库", "L1")
for k in range(3):
    add_gable(b, (x - 90 + k * 55, y + 20, z), 40, 60, 20, 1.57)

# 05 sunken basin + stairs + L2 south wall with outfall pipes (截图05)
bx0, bx1, by0, by1 = poly_bounds(basin); b = lmb("05 下沉排水池", "L1")
fz = Z["L1"] - 9
add_box(b, ((bx0 + bx1) / 2, (by0 + by1) / 2, fz - 3), (bx1 - bx0, by1 - by0, 6))
for k in range(9):
    add_box(b, (bx1 - 4 - k * 2.2, by0 + 25, Z["L1"] - 1 - k), (2.2, 14, 2))                      # stairs from east end
for xx in range(int(bx0) + 40, int(bx1), 90):
    add_beam(b, (xx, (by0 + by1) / 2, fz), (xx, (by0 + by1) / 2, fz + 30), 1.5)
    add_beam(b, (xx, (by0 + by1) / 2, fz + 30), (xx + 25, (by0 + by1) / 2 - 20, fz + 22), 1.0)        # crane arms
bw = lmb("05 南墙（第二层支撑墙）", "L1")
wy = by1 + 6
add_box(bw, ((bx0 + bx1) / 2, wy, (Z["L1"] + plate_bottom("L2")) / 2), (bx1 - bx0 + 120, 12, plate_bottom("L2") - Z["L1"]))
for k in range(5):
    add_cyl(bw, (bx0 + 40 + k * 60, wy, Z["L1"] + 40), (bx0 + 40 + k * 60, wy - 8, Z["L1"] + 40), 4.5, seg=16)
bwat = lmb("05 水面", "L1")
add_box(bwat, ((bx0 + bx1) / 2, (by0 + by1) / 2, fz + 1), (bx1 - bx0 - 2, by1 - by0 - 2, 1))
reserve("05排水池与南墙", "L1", [[bx0 - 20, by0 - 20], [bx1 + 20, by0 - 20], [bx1 + 20, by1 + 20], [bx0 - 20, by1 + 20]], 175)

# 06 canyon walls + floor + toppled slab across
b = lmb("06 沟壑", "L1")
for a_, b_ in zip(canyon_path, canyon_path[1:]):
    A, B = Vector(a_), Vector(b_); d = (B - A).normalized(); n = Vector((-d.y, d.x))
    for s in (-1, 1):
        add_beam(b, (A.x + n.x * 14 * s, A.y + n.y * 14 * s, Z["L1"] - 22), (B.x + n.x * 14 * s, B.y + n.y * 14 * s, Z["L1"] - 22), 2, 44)
    add_beam(b, (A.x, A.y, Z["L1"] - 44), (B.x, B.y, Z["L1"] - 44), 28, 4)
x, y, z = P(6)
add_beam(b, (x - 70, y + 10, z + 4), (x + 70, y - 5, z + 10), 22, 14)
bwat = lmb("06 水面", "L1")
for a_, b_ in zip(canyon_path, canyon_path[1:]):
    add_beam(bwat, (a_[0], a_[1], Z["L1"] - 40), (b_[0], b_[1], Z["L1"] - 40), 26, 1)

# 09/10 statues + temple + arcade viaducts
# The temple itself is built by scenes/s10_temple.py. These placeholders consume R, so they use layout_pos (pre-refinement position).
x, y = CHN[10].get("layout_pos", CHN[10]["pos"]); z = Z["L2"]; b = lmb("10 寺院", "L2")
add_box(b, (x, y, z + 55), (130, 130, 110))
add_box(b, (x, y - 66, z + 25), (24, 4, 50))
st = lmb("09 石像", "L2")
t3 = [t for t in CT if t.get("ch") == 8][0]["pos"]
for k in range(26):
    f = (k / 26) ** 0.6
    px = t3[0] + (x - t3[0]) * f + R.uniform(-60, 60); py = t3[1] + (y - t3[1]) * f + R.uniform(-60, 60)
    if on_plate(px, py, "L2") and not kept("L2", px, py, 5):
        h = R.uniform(18, 35); add_cyl(st, (px, py, z), (px, py, z + h), 2.2, seg=10, r2=1.4)
        add_ring(st, (px, py), 3, 4, z + h + 2, z + h + 2.6, seg=16)
arc = lmb("08 拱券高架路", "L2")
for (a_, b_) in [((t3[0], t3[1] + 70), (x - 70, y)), ((x + 70, y), (200, -450)), ((x, y + 70), (x, y + 380))]:
    A, B = Vector(a_), Vector(b_); n = max(1, int((B - A).length / 22))
    add_beam(arc, (A.x, A.y, z + 24), (B.x, B.y, z + 24), 10, 3)
    for k in range(n + 1):
        P_ = A + (B - A) * (k / n); add_box(arc, (P_.x, P_.y, z + 11), (3, 3, 22))
lamps = lmb("08 路灯", "L2")
for a_, b_ in ROUTE_SEG.get("L2", [])[:6]:
    A, B = Vector(a_), Vector(b_); n = max(1, int((B - A).length / 30))
    for k in range(n):
        P_ = A + (B - A) * (k / n); add_beam(lamps, (P_.x + 8, P_.y, z), (P_.x + 8, P_.y, z + 9), 0.4); add_sphere(lamps, (P_.x + 8, P_.y, z + 9.5), 0.9)
x, y, z = P(10)
reserve("10寺院", "L2", [[x - 120, y - 140], [x + 120, y - 140], [x + 120, y + 60], [x - 120, y + 60]], 130)

# 14–16 airbase: open apron; hangar under L3; runway = enclosed corridor, last stretch runs inside the L2/L3 interlayer
AB = S["airbase"]
x, y, z = P(14); b = lmb("14-16 空军基地", "L2"); bi = lmb("16 夹层杂物", "L2")
add_box(b, (x - 60, y, z + 0.5), (300, 380, 1))                                                    # apron
hx0, hx1, hy0, hy1 = AB["hangar"]; ry = AB["runway_y"]; cx0, cx1 = AB["corridor_x"]; ix0, ix1 = AB["interlayer_x"]
ceil_ = plate_bottom("L3"); hh = min(110, ceil_ - z - 10)
add_box(b, ((hx0 + hx1) / 2, (hy0 + hy1) / 2 + 30, z + hh / 2), (hx1 - hx0, hy1 - hy0 - 60, hh))     # hangar hall (under L3)
add_box(b, ((hx0 + hx1) / 2, hy0 + 15, z + hh * 0.75), (hx1 - hx0, 30, hh * 0.5))                    # hangar front lintel
for k in range(4):
    add_box(b, (hx0 + 30 + k * 60, hy0 + 2, z + 8), (40, 2, 16))                                   # hangar doors
cl = cx1 - cx0
add_box(b, ((cx0 + cx1) / 2, ry, z + 16), (cl, 36, 2)); add_box(b, ((cx0 + cx1) / 2, ry - 18, z + 8), (cl, 2, 16)); add_box(b, ((cx0 + cx1) / 2, ry + 18, z + 8), (cl, 2, 16))
add_box(b, ((cx0 + ix1) / 2, ry, z + 0.6), (ix1 - cx0, 32, 1.2))                                   # runway deck to the edge
for xx in range(int(cx0) + 10, int(ix1), 18):
    add_box(b, (xx, ry - 14, z + 1.5), (1.5, 1.5, 1.5)); add_box(b, (xx, ry + 14, z + 1.5), (1.5, 1.5, 1.5))   # runway lights
# interlayer clutter (上下左右都有东西): gantries hanging from L3, tanks / domes on L2, mid-height platforms, pipes
for k in range(5):
    gx = ix0 + 10 + k * 26
    add_beam(bi, (gx, ry - 60, ceil_), (gx, ry - 60, ceil_ - 45), 2); add_beam(bi, (gx, ry + 60, ceil_), (gx, ry + 60, ceil_ - 45), 2)
    add_beam(bi, (gx, ry - 60, ceil_ - 45), (gx, ry + 60, ceil_ - 45), 3)                          # hanging gantry beams
for (dx, dy) in ((ix0 + 20, ry - 75), (ix0 + 75, ry + 80), (ix0 + 110, ry - 90)):
    add_cyl(bi, (dx, dy, z), (dx, dy, z + 12), 16, seg=24); add_sphere(bi, (dx, dy, z + 12), 16, 0.6)   # domed tanks (截图16)
for (px, py, pz) in ((ix0 + 40, ry + 45, z + 55), (ix0 + 90, ry - 50, z + 80), (ix0 + 60, ry + 110, z + 30)):
    add_box(bi, (px, py, pz), (50, 30, 3)); add_beam(bi, (px, py, pz), (px, py, z), 2)               # mid-height platforms
for k in range(6):
    hz = z + 20 + k * 14
    add_cyl(bi, (ix0, ry - 120 + k * 8, hz), (ix1, ry - 120 + k * 8, hz + R.uniform(-4, 4)), 2.5, seg=10)
for k in range(8):
    px = R.uniform(ix0, ix1); py = R.uniform(ry - 140, ry + 140)
    if abs(py - ry) > 25:
        add_beam(bi, (px, py, z), (px + R.uniform(-8, 8), py, ceil_), R.uniform(3, 7))               # columns of the interlayer
add_box(bi, (ix1 - 5, ry - 40, (z + ceil_) / 2), (6, 40, ceil_ - z))                                # edge wall left of the opening
add_box(bi, (ix1 - 5, ry + 40, (z + ceil_) / 2), (6, 40, ceil_ - z))                                # edge wall right of the opening
add_box(bi, (ix1 - 5, ry, (z + 40 + ceil_) / 2), (6, 40, ceil_ - z - 40))                           # lintel above the 40m opening
reserve("14-16空军基地(机库+夹层跑道)", "L2", [[950, -560], [1390, -560], [1390, 330], [950, 330]], ceil_ - z)

# 18 food plant
x, y, z = P(18); b = lmb("18 粮食生产基地", "L2")
add_box(b, (x, y, z + 22), (240, 160, 44))
for k in range(6):
    add_cyl(b, (x - 120, y - 60 + k * 24, z + 48), (x + 300, y - 60 + k * 24, z + 48), 4, seg=10)

# 19 cemetery walls, 20 leaning tower to the L3 hole edge
x, y, z = P(19); b = lmb("19 墓地", "L2")
for i in range(12):
    add_box(b, (x - 110 + i * 20, y, z + 9), (2, 120, 18))
x, y, z = P(20); b = lmb("20 斜塔", "L2")
top20 = (60, 700, Z["L3"] - 10)   # top sits in the middle of the L3 light well → open sky above
add_beam(b, (x + 40, y - 20, z), top20, 18)
add_box(b, (top20[0] + 4, top20[1] + 6, top20[2] + 1), (34, 18, 2))                               # cantilevered platform (截图20)
for k in range(9):
    add_beam(b, (top20[0] - 13 + k * 4, top20[1] + 15, top20[2] + 2), (top20[0] - 13 + k * 4, top20[1] + 15, top20[2] + 3.2), 0.15)
add_beam(b, (top20[0] - 13, top20[1] + 15, top20[2] + 3.2), (top20[0] + 21, top20[1] + 15, top20[2] + 3.2), 0.15)
for k in range(4):
    add_beam(b, (top20[0] + R.uniform(-15, 15), top20[1] - 5, top20[2]), (top20[0] + R.uniform(-25, 25), top20[1] + R.uniform(-30, 30), top20[2] + R.uniform(15, 40)), 1.0)   # broken beams

# 22 dark hall, 23–24 fish farm (round skylights), 25 station + rails
x, y, z = P(23); b = lmb("23-24 养鱼场", "L3")
add_box(b, (x, y, z + 20), (300, 260, 40))
for i in range(3):
    for j in range(3):
        add_cyl(b, (x - 90 + i * 90, y - 80 + j * 80, z + 40), (x - 90 + i * 90, y - 80 + j * 80, z + 40.6), 12, seg=20)
rail = [c for c in S["connectors"] if c["kind"] == "rail"][0]["pts"]
b = lmb("25 列车站与轨道", "L3")
for a_, b_ in zip(rail, rail[1:]):
    A, B = Vector(a_), Vector(b_); d = (B - A).normalized(); n = Vector((-d.y, d.x))
    for s in (-2, 2):
        add_beam(b, (A.x + n.x * s, A.y + n.y * s, Z["L3"] + 0.6), (B.x + n.x * s, B.y + n.y * s, Z["L3"] + 0.6), 0.6)
x, y, z = P(25)
add_box(b, (x - 20, y, z + 1.5), (10, 260, 3))                                                    # long low platform along the rails
add_box(b, (x - 70, y + 75, z + 14), (90, 30, 28))                                                # station building with railings (截图25 右侧 = 北侧)
for k in range(8):
    add_beam(b, (x - 110 + k * 11, y + 59, z + 28), (x - 110 + k * 11, y + 59, z + 29.2), 0.15)
add_beam(b, (x - 110, y + 59, z + 29.2), (x - 30, y + 59, z + 29.2), 0.15)
reserve("25基底列车站(第五层楼板下远眺)", "L3", [[x - 140, y - 140], [x + 140, y - 140], [x + 140, y + 140], [x - 140, y + 140]], plate_bottom("L5") - Z["L3"])

# 26 depot, 27 crater, 28 village + device, 29 steelworks
x, y, z = P(26); b = lmb("26 人型旧兵器仓库", "L3"); add_box(b, (x, y, z + 16), (220, 120, 32))
x, y, z = P(27); b = lmb("27 爆炸中心大坑", "L3")
for k in range(70):
    a = 6.283 * k / 70; r_ = R.uniform(100, 130)
    add_box(b, (x + r_ * math.cos(a), y + r_ * math.sin(a), z + 3), (R.uniform(8, 20), 10, R.uniform(3, 9)), a)
add_cyl(lmb("27 坑底", "L3"), (x, y, z), (x, y, z + 0.3), 100, seg=40)
x, y, z = P(28); b = lmb("28 文化聚落", "L3")
for k in range(14):
    add_gable(b, (x + R.uniform(-110, 110), y + R.uniform(-90, 90), z), R.uniform(8, 14), R.uniform(8, 12), R.uniform(6, 10), R.uniform(0, 3))
add_scaffold(b, (x, y, z), 10, 10, 34, step=5); add_sphere(b, (x, y, z + 40), 7)
x, y, z = P(29); b = lmb("29 制铁厂", "L3"); add_gable(b, (x, y, z), 160, 80, 40)
for k in range(3):
    add_cyl(b, (x - 60 + k * 60, y + 70, z), (x - 60 + k * 60, y + 70, z + 60), 11, r2=7)

# 30–32 dry dock (被雪填平的旧干船坞) + submarine on keel blocks + scaffolds + fallen gantry + fence
x, y, z = P(30); b = lmb("30-32 旧干船坞与潜艇", "L4")
dw, dl = 60, 220
for s in (-1, 1):
    add_box(b, (x, y + s * dw / 2, z + 1.2), (dl, 3, 2.4))
add_box(b, (x - dl / 2, y, z + 1.2), (3, dw, 2.4)); add_box(b, (x + dl / 2, y, z + 1.2), (3, dw, 2.4))
a = math.radians(4)
add_cyl(b, (x - 75, y, z + 9), (x + 75, y + 4, z + 9 + 150 * math.sin(a) / 3), 8, seg=20)
add_sphere(b, (x - 75, y, z + 9), 8); add_box(b, (x - 20, y + 1, z + 21), (16, 5, 10))
for k in range(6):
    add_box(b, (x - 60 + k * 24, y, z + 1), (4, 10, 2))
for k in range(2):
    add_scaffold(b, (x - 30 + k * 60, y - 12, z), 6, 4, 20, step=4)
add_beam(b, (x + 40, y + 50, z + 1), (x + 120, y + 20, z + 3), 4, 4)
fence = lmb("30 围栏", "L4")
fx0, fy0 = x - 160, y - 110
for (a_, b_) in [((fx0, fy0), (fx0 + 320, fy0)), ((fx0 + 320, fy0), (fx0 + 320, fy0 + 220)), ((fx0 + 320, fy0 + 220), (fx0, fy0 + 220)), ((fx0, fy0 + 220), (fx0, fy0))]:
    add_beam(fence, (a_[0], a_[1], z + 3), (b_[0], b_[1], z + 3), 0.3, 6)
reserve("30-32潜艇区", "L4", [[fx0, fy0], [fx0 + 320, fy0], [fx0 + 320, fy0 + 220], [fx0, fy0 + 220]], 40)

# 33 waterway: inspection wells + inlet
wpts = [d for d in S["drainage"] if d["kind"] == "waterway"][0]["pts"]
b = lmb("33 水路检查井", "L4")
for a_, b_ in zip(wpts, wpts[1:]):
    A, B = Vector(a_), Vector(b_); n = max(1, int((B - A).length / 110))
    for k in range(n):
        P_ = A + (B - A) * (k / n); add_cyl(b, (P_.x, P_.y, Z["L4"]), (P_.x, P_.y, Z["L4"] + 1.5), 4, seg=12)
x, y, z = P(33); add_cyl(b, (x, y, z - 8), (x + 8, y, z + 6), 14, seg=24)

# 34 pit: deep construction pit (L4 → L3); the only way through is the skeleton being laid
pit = S["pit34"]["poly"]; px0, px1, py0, py1 = poly_bounds(pit)
bp = lmb("34 深坑骨架", "L4")
for lvl, zz in enumerate((Z["L3"] + 30, Z["L3"] + 75, Z["L3"] + 115)):
    stepg = 28
    for gx in range(int(px0) + 10, int(px1), stepg):
        if R.random() < 0.75:
            ya, yb = py0 + R.uniform(0, 60), py1 - R.uniform(0, 60)
            add_beam(bp, (gx, ya, zz), (gx, yb, zz), 2.2, 2.8)
    for gy in range(int(py0) + 10, int(py1), stepg):
        if R.random() < 0.6:
            xa, xb = px0 + R.uniform(0, 80), px1 - R.uniform(0, 80)
            add_beam(bp, (xa, gy, zz), (xb, gy, zz), 2.2, 2.8)
    for k in range(6):                                                                             # partial decks
        cx_, cy_ = R.uniform(px0 + 40, px1 - 40), R.uniform(py0 + 40, py1 - 40)
        add_box(bp, (cx_, cy_, zz + 1.6), (R.uniform(20, 50), R.uniform(15, 40), 0.6), R.choice([0, 1.57]))
for gx in range(int(px0) + 10, int(px1), 56):                                                     # columns from L3 up to L4
    for gy in range(int(py0) + 10, int(py1), 56):
        if R.random() < 0.7:
            add_beam(bp, (gx, gy, Z["L3"]), (gx, gy, Z["L4"] - 10), 2.5)
for k in range(30):                                                                                # diagonal braces
    a_ = (R.uniform(px0, px1), R.uniform(py0, py1), R.uniform(Z["L3"], Z["L4"]))
    add_beam(bp, a_, (a_[0] + R.uniform(-40, 40), a_[1] + R.uniform(-40, 40), a_[2] + R.uniform(-40, 40)), 1.2)
# the walkway: a beam-path descending across the pit from the east rim to the west side
path = [(px1 + 10, (py0 + py1) / 2, Z["L4"]), (px1 - 90, (py0 + py1) / 2 + 30, Z["L3"] + 115), (px0 + 160, (py0 + py1) / 2 - 20, Z["L3"] + 75), (px0 + 60, (py0 + py1) / 2 + 40, Z["L3"] + 30), (-700, 1300, Z["L3"])]   # ends across the L3 crack, in the tower-6 sector
for a_, b_ in zip(path, path[1:]):
    add_beam(bp, a_, b_, 5, 1.2)
add_box(lmb("34 坑底", "L4"), ((px0 + px1) / 2, (py0 + py1) / 2, Z["L3"] + 0.4), (px1 - px0, py1 - py0, 0.8))
reserve("34深坑工地", "L4", [[px0 - 30, py0 - 30], [px1 + 30, py0 - 30], [px1 + 30, py1 + 30], [px0 - 30, py1 + 30]], 20)

# 34 collapse: tilted broken slabs from L4 west edge down to L3
col_ = [c for c in S["connectors"] if c["kind"] == "collapse"][0]["pts"]
b = lmb("34 塌陷楼板", "L4")
A, B = Vector(col_[0]), Vector(col_[1])
for k in range(4):
    off = Vector((R.uniform(-40, 40), R.uniform(-40, 40)))
    add_beam(b, (A.x + off.x, A.y + off.y, Z["L4"] - 5 - k * 10), (B.x + off.x, B.y + off.y, Z["L3"] + 2 + k * 6), 60 - k * 10, 6)

# 35 museum ring, 36–37 villages, 38 toppled pylon
x, y, z = P(35); add_ring(lmb("35 复制美术史博物馆", "L3"), (x, y), 45, 70, z, z + 18, seg=64)
for n in (36, 37):
    x, y, z = P(n); b = lmb("%d 聚落" % n, "L3")
    for k in range(10):
        gx_, gy_ = x + R.uniform(-55, 55), y + R.uniform(-45, 45)
        gw_, gd_, gh_, gr_ = R.uniform(8, 14), R.uniform(8, 12), R.uniform(6, 10), R.uniform(0, 3)
        if on_plate(gx_, gy_, "L3"):
            add_gable(b, (gx_, gy_, z), gw_, gd_, gh_, gr_)
x, y, z = P(38); b = lmb("38 电线塔", "L3"); add_lattice_cyl(b, (x + 40, y), 4, z, z + 40, posts=4, ring_dz=6, w=0.8)
add_beam(b, (x, y, z + 1), (x + 50, y - 30, z + 4), 3)

# 39/40 tower 6 doors (L3 bottom hall, L5 exit)
b = lmb("39-40 第六基干塔门", "L3")
for lid in ("L3", "L5"):
    add_box(b, (t6[0] + 60, t6[1] - 20, Z[lid] + 15), (6, 30, 30))

# 42 space facility + slope tunnel, 43 library, 44 wreck
x, y, z = P(42); b = lmb("42 宇宙设施", "L5")
add_sphere(b, (x - 30, y, z), 36); add_cyl(b, (x + 40, y, z), (x + 40, y, z + 60), 5, seg=16); add_cyl(b, (x + 40, y, z + 60), (x + 40, y, z + 78), 5, seg=16, r2=0.1)
add_scaffold(b, (x + 52, y, z), 8, 8, 66, step=6)
add_box(b, (x + 30, y - 80, z + 6), (40, 14, 12))
x, y, z = P(43); b = lmb("43 巨型图书馆", "L5"); add_box(b, (x, y, z + 65), (260, 190, 130))
for k in range(9):
    add_box(lmb("43 图书馆暗窗", "L5"), (x - 110 + k * 27, y - 95.5, z + 60), (6, 1.5, 100))
reserve("43图书馆", "L5", [[x - 140, y - 110], [x + 140, y - 110], [x + 140, y + 110], [x - 140, y + 110]], 140)
x, y, z = P(41); b = lmb("41 高墙与塔吊", "L5")
for s_ in (-1, 1):
    add_box(b, (x + s_ * 70, y + 120, z + 90), (16, 200, 180))                                     # flanking tall walls
for k in range(3):
    cx_, cy_ = x + R.uniform(-40, 40), y + 80 + k * 50; h = R.uniform(130, 170); a = R.uniform(0, 6.28)
    add_lattice_cyl(b, (cx_, cy_), 3, z, z + h, posts=4, ring_dz=6, w=0.7)
    tip = (cx_ + 60 * math.cos(a), cy_ + 60 * math.sin(a), z + h)
    add_beam(b, (cx_ - 20 * math.cos(a), cy_ - 20 * math.sin(a), z + h), tip, 2)
    L_ = R.uniform(40, 90)
    add_beam(b, tip, (tip[0], tip[1], tip[2] - L_), 0.3)
    add_box(b, (tip[0], tip[1], tip[2] - L_ - 6), (R.uniform(14, 26), R.uniform(8, 14), 10), R.uniform(0, 3))   # hanging slab
x, y, z = P(44); b = lmb("44 丧失", "L5")
add_beam(b, (x - 70, y + 40, z + 55), (x + 40, y - 10, z + 2), 70, 8)                              # big tilted collapsed slab (截图44)
add_beam(b, (x - 60, y - 30, z + 30), (x + 10, y + 50, z + 1), 40, 6)
for k in range(8):
    add_box(b, (x + R.uniform(-30, 30), y + R.uniform(-30, 30), z + R.uniform(2, 8)), (R.uniform(10, 30), R.uniform(4, 10), R.uniform(3, 10)), R.uniform(0, 3))

# 45 giant stairs/slope L5 -> L5U
sl = [c for c in S["connectors"] if c["kind"] == "ramp" and "大斜坡" in c["name"]][0]["pts"]
b = lmb("45 大斜坡与巨型阶梯", "L5")
A, B = Vector(sl[0]), Vector(sl[1]); n = 16
for k in range(n):
    P_ = A + (B - A) * ((k + .5) / n); zz = Z["L5"] + (Z["L5U"] - Z["L5"]) * (k + 1) / n
    add_box(b, (P_.x, P_.y, (Z["L5"] + zz) / 2), (70, (B - A).length / n + 1, zz - Z["L5"]), math.atan2(B.y - A.y, B.x - A.x) + 1.57)

# 46 shaft (hollow, with door) + spiral stair inside; 47 exit stub above TOP
x, y = shaft_c; b = lmb("46 螺旋楼梯竖井", "L5U"); z0, z1 = Z["L5U"], Z["TOP"] - THICK["TOP"][0]
hw, wt = 18, 6
add_box(b, (x, y + hw, (z0 + z1) / 2), (2 * hw, wt, z1 - z0)); add_box(b, (x + hw, y, (z0 + z1) / 2), (wt, 2 * hw + wt, z1 - z0)); add_box(b, (x - hw, y, (z0 + z1) / 2), (wt, 2 * hw + wt, z1 - z0))
add_box(b, (x - (hw + 4) / 2, y - hw, (z0 + z1) / 2), (hw - 4, wt, z1 - z0)); add_box(b, (x + (hw + 4) / 2, y - hw, (z0 + z1) / 2), (hw - 4, wt, z1 - z0))
add_box(b, (x, y - hw, (z0 + 30 + z1) / 2), (8, wt, z1 - z0 - 30))   # door gap 8x30 at the bottom
st = lmb("46-47 螺旋楼梯", "L5U")
add_cyl(st, (x, y, z0), (x, y, Z["TOP"] + 6), 0.6, seg=8)
add_spiral_stair(st, (x, y), 0.8, 6, z0, Z["TOP"] + 6, 10, rise=2.2)
reserve("46-47竖井与顶层出口", "L5U", (x, y), Z["TOP"] - Z["L5U"] + 20, r=30)
# thin columns under the TOP plate + dense tall blocks (p150–152)
tp = outline("TOP"); tx0, tx1, ty0, ty1 = poly_bounds(tp); bc = lmb("47 顶层支撑", "L5U")
for gx in range(int(tx0) + 15, int(tx1), 36):
    for gy in range(int(ty0) + 15, int(ty1), 36):
        if pip(gx, gy, tp) and math.hypot(gx - x, gy - y) > 30:
            zb = surface_below(gx, gy, Z["TOP"] - 20)
            add_beam(bc, (gx, gy, zb), (gx, gy, Z["TOP"] - THICK["TOP"][0]), 1.6)
            if R.random() < 0.15:
                hh = R.uniform(30, Z["TOP"] - zb - 15)
                add_box(bc, (gx + 8, gy + 8, zb + hh / 2), (R.uniform(8, 16), R.uniform(8, 16), hh))
# unfinished city skeleton being laid outward from the top plate edges (截图47 俯瞰)
# physically consistent: every column stands on a plate below; beams only span between supported nodes
# (or cantilever one bay from a supported node). The frontier is ragged: columns further out are lower / missing.
sk = lmb("47 向外铺设的骨架", "TOP"); SKR = random.Random(47)
ZT = Z["TOP"]; LV = (ZT - 5, ZT - 35, ZT - 65); BAY = 24.0
for i in range(len(tp)):
    A, B = Vector(tp[i]), Vector(tp[(i + 1) % len(tp)]); d = (B - A).normalized(); nout = Vector((d.y, -d.x))
    if pip(((A + B) / 2 + nout * 10).x, ((A + B) / 2 + nout * 10).y, tp):
        nout = -nout
    L_ = (B - A).length; ncol = int(L_ / BAY)
    if ncol < 2:
        continue
    depth = [max(0, int(SKR.gauss(3.5, 1.8))) for _ in range(ncol + 1)]
    for j in range(1, ncol):                       # smooth the ragged frontier a little
        depth[j] = min(depth[j], max(depth[j - 1], depth[j + 1]) + 1)
    node = {}                                      # (j,k) -> (x, y, ztop)  k=0 is the plate edge
    for j in range(ncol + 1):
        for k in range(0, depth[j] + 1):
            P_ = A + d * (j * L_ / ncol) + nout * (k * BAY + 1.0)
            if k > 0 and any(pip(P_.x + ox, P_.y + oy, tp) for ox, oy in ((0, 0), (6, 0), (-6, 0), (0, 6), (0, -6))):
                continue
            zb = surface_below(P_.x, P_.y, ZT - 20)
            if ZT - zb > 430:
                continue
            if k == 0:
                zt = ZT - THICK["TOP"][0]
            else:
                f = k / (depth[j] + 0.5)
                zt = LV[0] if SKR.random() > f * 0.8 else SKR.choice(LV[1:] + (LV[2] - SKR.uniform(10, 60),))
            node[(j, k)] = (P_.x, P_.y, zt)
            if k > 0 or SKR.random() < 0.6:
                add_box(sk, (P_.x, P_.y, (zb + zt) / 2), (2.2 + (zt - zb) / 140, 2.2 + (zt - zb) / 140, zt - zb), math.atan2(d.y, d.x))
    for (j, k), (x_, y_, zt) in node.items():
        for (dj, dk) in ((1, 0), (0, 1)):
            nb = node.get((j + dj, k + dk))
            for zz in LV:
                if zz > zt + 0.1:
                    continue
                if nb and zz <= nb[2] + 0.1:
                    if SKR.random() < 0.8:
                        add_beam(sk, (x_, y_, zz), (nb[0], nb[1], zz), 2.2, 2.6)
                elif dk == 1 and nb is None and zz == LV[0] and SKR.random() < 0.3:
                    add_beam(sk, (x_, y_, zz), (x_ + nout.x * BAY * 0.8, y_ + nout.y * BAY * 0.8, zz), 2.2, 2.6)   # short cantilever
            if dk == 1 and nb and k > 0 and SKR.random() < 0.15:          # occasional diagonal brace in the bay
                add_beam(sk, (x_, y_, LV[2]), (nb[0], nb[1], min(LV[0], nb[2])), 1.4)

# ------------------------------------------------------------------ scene refinements (精修场景模块)
# scenes/sNN_*.py are exec'd here in name order with this module's globals (Z, P, lmb, mk, lc, add_*, building, keep, R is NOT to be used —
# use their own random.Random(seed)). Each module may set PLACEHOLDER_OFF.add("<LM key>") to drop the greybox placeholder it replaces.
PLACEHOLDER_OFF = set()
import hashlib as _hl
print("ROUTE LOD buildings:", ROUTE_LOD_N[0]); print("LAYOUT FINGERPRINT: scattered=%d bld_log=%d bld_md5=%s rng_md5=%s" % (ZONE_COUNT, len(BLD_LOG),
      _hl.md5(repr(BLD_LOG).encode()).hexdigest()[:12], _hl.md5(repr(R.getstate()).encode()).hexdigest()[:12]))
import glob as _glob
for _f in sorted(_glob.glob(os.path.join(HERE, "scenes", "s*.py"))):
    print("scene", os.path.basename(_f))
    exec(compile(open(_f, encoding="utf-8").read(), _f, "exec"), globals())
for _k in PLACEHOLDER_OFF:
    if _k in LM:
        LM[_k][0].free(); del LM[_k]

for key, (bm_, lid) in LM.items():
    n = int(key.split()[0].split("-")[0]) if key[0].isdigit() else 0
    c = CHN.get(n)
    color = COL["water"] if "水面" in key else (COL["black"] if ("暗窗" in key or "坑底" in key or "竖井" in key) else (COL["statue"] if "石像" in key else COL[c["pri"]] if c else COL["C"]))
    if "南墙" in key or "高架路" in key or "夹层杂物" in key or "骨架" in key or "支撑" in key or "高墙" in key:
        color = COL["plate"]
    mk(key, bm_, lc(lid, "地标"), color)

# ================================================================== drainage
# 排水系统的实体由 scenes/s86_drainage.py 建（spec drainage_r20）。

# ================================================================== route, markers, labels
print("route ...")
rc = coll("90 路线与标记 Route & labels")
FONT = None
for fn in ("labels.otf", "labels.ttf"):
    fp = os.path.join(HERE, "fonts", fn)
    if os.path.exists(fp):
        FONT = bpy.data.fonts.load(fp)
        try:
            FONT.pack()          # embed into the .blend so labels render on any machine
        except Exception as e:
            print("font pack failed", e)
        break
target = bpy.data.objects.new("LabelTarget", None); rc.objects.link(target)
for r_ in S["route"]:
    lid = r_["layer"]
    cu = bpy.data.curves.new("Route_" + lid, "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("POLY"); sp.points.add(len(r_["pts"]) - 1)
    for i, p in enumerate(r_["pts"]):
        sp.points[i].co = (p[0], p[1], (p[2] + 3) if len(p) > 2 else r_.get("z", Z[lid] + 3), 1)   # 路线点可带高度（桥面、坡道、夹层）
    cu.bevel_depth = 2.5
    ob = bpy.data.objects.new("路线_" + lid, cu); ob.color = COL["route"]; cu.materials.append(mat_for(COL["route"])); rc.objects.link(ob)
def label(text, loc, size, color):
    cu = bpy.data.curves.new("T", "FONT"); cu.body = text; cu.size = size; cu.align_x = "CENTER"; cu.extrude = 0.4
    if FONT:
        cu.font = FONT
    ob = bpy.data.objects.new("标签 " + text, cu); ob.location = loc; ob.color = color; cu.materials.append(mat_for(color))
    con = ob.constraints.new("TRACK_TO"); con.target = target; con.track_axis = "TRACK_Z"; con.up_axis = "UP_Y"
    rc.objects.link(ob)
for c in CH:
    x, y = c["pos"]; z = Z[c["layer"]]
    bm = bmesh.new(); add_beam(bm, (x, y, z), (x, y, z + 70), 1.8); add_sphere(bm, (x, y, z + 73), 5)
    mk("标记 ch%02d" % c["ch"][0], bm, rc, COL["route"])
    tag = ("%02d" % c["ch"][0]) if len(c["ch"]) == 1 else ("%02d-%02d" % (c["ch"][0], c["ch"][-1]))
    label("%s %s" % (tag, c["t"]), (x, y, z + 85), {"A": 40, "B": 32, "C": 26}[c["pri"]], COL["label"])
for t in CT:
    label("联络塔%s" % t["no"], (t["pos"][0], t["pos"][1], Z[t["to"]] + 30), 30, (0.35, 0.1, 0.45, 1))

# ================================================================== cameras
def look_at(ob, tgt):
    d = Vector(tgt) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def mk_cam(name, loc, look, lens=35, ortho=None, clip=(0.5, 30000), coll_name="99 机位 Cameras"):
    cd_ = bpy.data.cameras.new(name); cd_.lens = lens; cd_.clip_start, cd_.clip_end = clip
    if ortho:
        cd_.type = "ORTHO"; cd_.ortho_scale = ortho
    ob = bpy.data.objects.new(name, cd_); ob.location = loc; look_at(ob, look); coll(coll_name).objects.link(ob)
    return ob
# cameras.check: 精修用的检查机位（没有对应截图）。只建相机、可按名字渲染，不参与避让/LOD，所以加减不影响布局。
CAMLIST = S["cameras"]["list"] + S["cameras"].get("check", [])
SHOTS = [mk_cam("机位 " + c["name"], c["loc"], c["look"], c["lens"], clip=(0.5, c.get("clip_end", 30000))) for c in CAMLIST]   # clip_end 只给看对岸的检查机位用
OV = {
    "01_鸟瞰_西南": mk_cam("总览 鸟瞰西南", (-4200, -4300, 2600), (-300, 100, 380), 30, coll_name="98 总览相机"),
    "02_鸟瞰_东南": mk_cam("总览 鸟瞰东南", (3600, -3900, 2300), (-200, 150, 380), 30, coll_name="98 总览相机"),
    "03_鸟瞰_西北": mk_cam("总览 鸟瞰西北", (-4300, 3800, 2300), (-300, 400, 420), 30, coll_name="98 总览相机"),
    "05_鸟瞰_西南远": mk_cam("总览 鸟瞰西南远（含外延）", (-2300, -6000, 3000), (-2900, -500, 100), 22, coll_name="98 总览相机"),
    "04_剖面_东西": mk_cam("总览 剖面东西(看北)", (-400, -5000, 520), (-400, 0, 520), ortho=4800, clip=(4500, 30000), coll_name="98 总览相机"),
}
SCENE.camera = OV["01_鸟瞰_西南"]

sc = SCENE; sc.render.engine = "BLENDER_WORKBENCH"
sh_ = sc.display.shading
for attr, val in (("light", "STUDIO"), ("color_type", "OBJECT"), ("show_shadows", True), ("shadow_intensity", 0.45),
                  ("show_cavity", True), ("cavity_type", "BOTH"), ("show_object_outline", True)):
    try:
        setattr(sh_, attr, val)
    except Exception:
        pass
try:
    sc.display.light_direction = (0.45, -0.35, 0.82); sc.display.render_aa = "8"; sc.view_settings.view_transform = "Standard"
except Exception:
    pass
if sc.world is None:
    sc.world = bpy.data.worlds.new("World")
sc.world.color = (0.86, 0.89, 0.92)

os.makedirs(OUTDIR, exist_ok=True)
out = os.path.join(OUTDIR, "city_greybox_v2.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("saved", out)

# ================================================================== renders
def set_vis(hidden):
    for c in SCENE.collection.children:
        c.hide_render = c.name in hidden or c.name.startswith("96")      # 96 云顶占位永远不进正式渲染
def render(cam, path, res):
    SCENE.camera = cam; target.location = cam.location
    SCENE.render.resolution_x, SCENE.render.resolution_y = res; SCENE.render.resolution_percentage = 100
    SCENE.render.filepath = path; bpy.ops.render.render(write_still=True); print("rendered", os.path.basename(path))
if DO_RENDER:
    rd = os.path.join(OUTDIR, "renders"); os.makedirs(os.path.join(rd, "机位预览"), exist_ok=True)
    set_vis({"95 精修预留 Reserved"})
    _sh = os.environ.get("GLT_SHOTS")
    for k in (() if (_sh and _sh != "-") else ("01_鸟瞰_西南", "02_鸟瞰_东南", "03_鸟瞰_西北", "05_鸟瞰_西南远")):
        render(OV[k], os.path.join(rd, k + ".png"), (1920, 1200))
    if not _sh or _sh == "-":
        render(OV["04_剖面_东西"], os.path.join(rd, "04_剖面_东西.png"), (2200, 1000))
    set_vis({"95 精修预留 Reserved", "90 路线与标记 Route & labels"})
    only = os.environ.get("GLT_SHOTS")
    for cam, c in zip(SHOTS, CAMLIST):
        if (only and c["name"] not in only.split("|")) or (not only and c in S["cameras"].get("check", [])):
            continue
        render(cam, os.path.join(rd, "机位预览", c["name"] + ".png"), (800, 450))
    set_vis(set())
    SCENE.camera = OV["01_鸟瞰_西南"]
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("done")
