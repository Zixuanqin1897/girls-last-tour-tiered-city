# -*- coding: utf-8 -*-
"""通用验收（穿模 + 悬空）。每次构建后跑一次。
用法：$B -b -P qa_check.py -- file.blend out_dir [--only A,B,C,D]
  A 线性设施（桥/高架/坡道/管道/明渠/轨道/走道/交通核/边缘加建）× 建筑（散布楼 + 场景楼）
  B 破损构件与碎片 × 建筑、线性设施、其他场景物体（不含楼板、桁架、沙地这类支撑面，也不含碎片之间）
  C 场景楼 × 散布楼
  E 新设施（排水链 DR、基干塔破损 TW）× 所有物体（包括楼板、桁架、柱子；设计上的穿板处在报告里单独说明）
  D 悬空（默认全查 + 支撑图，规则在 qa_graph.py）：除散布楼、窗、标记等以外的所有物体按连通块拆开，
    通过接触链连不到锚点（楼板、沙地、基干塔、联络塔塔身、支柱）的块按“团”报告
穿模按“连通块对”统计，深度 = 两块包围盒相交部分的最小边长；深度 < 0.5 m 的算擦边，不报。
输出 out_dir/qa_report.json 和 qa_report.md。"""
import bpy, sys, os, re, json, time, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[1] if len(argv) > 1 else "/tmp/qa"
ONLY = set(argv[argv.index("--only") + 1].split(",")) if "--only" in argv else set("ABCDE")
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
DEPTH_MIN = 0.5            # 穿插深度阈值（m）
GAP = 0.3                  # 悬空阈值（m）

# ------------------------------------------------------------------ 分类（按物体名，先匹配先得）
SKIP = re.compile(r"^(标记 |预留_|96 |排水管与明渠$)|_窗$|_窗格$|窗与管口|门窗|_玻璃$|水面$|光环$|发光体块$|^海 Sea$|暗部|暗洞|破口$|破洞$|冰棱")
SUPPORT = re.compile(r"积雪|_楼板 Plate$|_桁架 Truss$|^沙地|_碎片与台地$|_碎片支撑$|延续楼板$|_边缘破损 Broken edge$|_边缘护墙 Parapets$|_支柱 Pillars$|^ZU |_底部管线 Under-pipes$|^基干塔\d$|^联络塔0\d$|^70 L1 延续(支柱|桁架)|^70 支柱与桁架$|^L0工地_骨架$|坑底$|池底|沟壁沟底|广场$|跑道面$|台地$|^34 半截楼板$|^45 大斜坡$|^45 巨型台阶$|^L5U_巨型阶梯与大斜坡|楼板分缝|^20 斜塔与平台$|^05 南墙与退台楼体$|^43 图书馆外壳$|^46 竖井$")
DEBRIS = re.compile(r"^ZW |残骸|瓦砾|碎块|碎片$|^27 |塌落|断柱|散落构件|断梁|^28 战车$|坠毁|^44 (倾倒楼板|板底残余与钢筋|粗管|齿轮机械|履带摩托)|^45 残柱|^06 倒楼$|^06 倒楼_外露柱与钢筋$|^TW |塔残段|^13 杂物$|^20 杂物$|^02 战场杂物$|^04 台地断边钢筋$|^14 停机坪断钢柱$|^41 T形桩$|^41 斜柱林$|^L0工地_斜插柱与断柱$|^21 联络塔09 断塔残骸$")
LINEAR = re.compile(r"高架|桥|坡道|管道|管网|管廊|管架|明渠|渠|股道|轨道|隧道|走道|廊桥|交通核|边缘加建|^ZZ |搭板|^DR |吊杆|天桥|^08 拱券|^01 轨道")
BLDNAME = re.compile(r"(楼|楼2|楼房|楼房2|住宅|住宅_2|楼体|楼体_附属|楼_附属|聚落|聚落楼2)$|住宅（|旧城区|工厂（|建筑\d?$")
SCATTER = re.compile(r"^L(0|1|2|3|4|5|5U)_")
SCENE_BLD = re.compile(r"楼|住宅|加建|厂房|仓库|聚落|排屋|工厂|博物馆|发电所|机库|寺院$|养鱼场外墙|粮食生产基地$")
WHITE_FLOAT = re.compile(r"垂挂|挂着|冰棱|飞机|底部管线|云顶|吊|^70 对岸|^08 L2南缘|^E4|外挂楼|^16 |光环")   # 设计上悬挂/悬空的东西（D 项用 qa_graph 里的同一条规则）
# 悬空（D）的规则（锚点 / 白名单 / 排除 / 不单独报告）在 qa_graph.py 里，和构建末尾的 sZZb_qa_fix 共用

def classify(n):
    if SKIP.search(n):
        return None
    if DEBRIS.search(n):
        return "debris"
    if SUPPORT.search(n):
        return "support"
    if SCATTER.search(n) and not re.search(r"管廊", n):
        return "scatter"
    if BLDNAME.search(n) and not re.search(r"楼板|楼梯", n):
        return "scene_bld"
    if LINEAR.search(n):
        return "linear"
    if SCATTER.search(n):
        return "scatter"
    if SCENE_BLD.search(n) and not re.search(r"楼板|楼梯", n):
        return "scene_bld"
    return "other"

def module_of(n):
    if re.match(r"^基干塔\d$", n):
        return "TW"                                     # 基干塔本体和塔骨架/断口（TW）一起算一个模块
    m = re.match(r"^(L0|L1|L2|L3|L4|L5U|L5|TOP)_", n)
    if m:
        return "散布 " + m.group(1)
    return n.split(" ")[0].split("_")[0]

# ------------------------------------------------------------------ 几何缓存
for c in bpy.data.collections:
    if c.name.startswith(("95", "96", "98", "99", "90")):
        c.hide_viewport = True
dg = bpy.context.evaluated_depsgraph_get(); dg.update()
SC = bpy.context.scene

class G:
    pass
GEO = {}
def geo(ob):
    if ob.name in GEO:
        return GEO[ob.name]
    ev = ob.evaluated_get(dg); me = ev.to_mesh()
    me.calc_loop_triangles()
    nv, nt = len(me.vertices), len(me.loop_triangles)
    g = G(); g.name = ob.name
    co = np.empty(nv * 3, np.float64); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    M = np.array(ob.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    tri = np.empty(nt * 3, np.int64); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
    ev.to_mesh_clear()
    g.co, g.tri = co, tri
    # 连通块（按三角形共享顶点）
    lab = np.arange(nv)
    if nt:
        for _ in range(200):
            old = lab.copy()
            m = np.minimum(np.minimum(lab[tri[:, 0]], lab[tri[:, 1]]), lab[tri[:, 2]])
            for k in range(3):
                np.minimum.at(lab, tri[:, k], m)
            lab = lab[lab]
            if np.array_equal(lab, old):
                break
    u, inv = np.unique(lab, return_inverse=True)
    g.vis = inv                                         # 顶点 → 连通块
    g.nis = len(u)
    g.tis = inv[tri[:, 0]] if nt else np.zeros(0, np.int64)
    bmin = np.full((g.nis, 3), np.inf); bmax = np.full((g.nis, 3), -np.inf)
    np.minimum.at(bmin, inv, co); np.maximum.at(bmax, inv, co)
    g.bmin, g.bmax = bmin, bmax
    g.omin = co.min(0) if nv else np.zeros(3); g.omax = co.max(0) if nv else np.zeros(3)
    g.bvh = BVHTree.FromPolygons([tuple(v) for v in co], [tuple(t) for t in tri], all_triangles=True) if nt else None
    GEO[ob.name] = g
    return g

def bb_hit(a0, a1, b0, b1, pad=0.0):
    return np.all(a0 - pad <= b1) and np.all(b0 - pad <= a1)

OBS = {}
for ob in bpy.data.objects:
    if ob.type != "MESH" or not ob.visible_get():
        continue
    k = classify(ob.name)
    if k:
        OBS.setdefault(k, []).append(ob)
print("QA classes:", {k: len(v) for k, v in OBS.items()})

def clip_pairs(As, Bs, tag):
    """As × Bs 物体两两查三角相交，按连通块对汇总"""
    out = []
    gB = [geo(b) for b in Bs]
    for a in As:
        ga = geo(a)
        if ga.bvh is None:
            continue
        for b, gb in zip(Bs, gB):
            if b == a or gb.bvh is None or not bb_hit(ga.omin, ga.omax, gb.omin, gb.omax):
                continue
            prs = ga.bvh.overlap(gb.bvh)
            if not prs:
                continue
            seen = {}
            for i, j in prs:
                key = (int(ga.tis[i]), int(gb.tis[j])); seen[key] = seen.get(key, 0) + 1
            for (ia, ib), n in seen.items():
                lo = np.maximum(ga.bmin[ia], gb.bmin[ib]); hi = np.minimum(ga.bmax[ia], gb.bmax[ib])
                d = hi - lo; depth = float(max(0.0, d.min()))
                if depth < DEPTH_MIN:
                    continue
                c = (lo + hi) / 2
                out.append({"same": module_of(a.name) == module_of(b.name) and not module_of(a.name).startswith("散布"), "check": tag, "a": a.name, "b": b.name, "a_mod": module_of(a.name), "b_mod": module_of(b.name),
                            "pos": [round(float(v), 1) for v in c], "depth": round(depth, 2), "size": [round(float(v), 1) for v in d], "tris": n,
                            "a_box": [round(float(v), 1) for v in list(ga.bmin[ia]) + list(ga.bmax[ia])],
                            "b_box": [round(float(v), 1) for v in list(gb.bmin[ib]) + list(gb.bmax[ib])]})
    return out

R = {"clip": [], "float": [], "white": [], "meta": {}}
BLD = OBS.get("scatter", []) + OBS.get("scene_bld", [])
if "A" in ONLY:
    R["clip"] += clip_pairs(OBS.get("linear", []), BLD, "A 线性×建筑"); print("A done", len(R["clip"]), round(time.time() - T0))
if "B" in ONLY:
    R["clip"] += clip_pairs(OBS.get("debris", []), BLD + OBS.get("linear", []) + OBS.get("other", []), "B 碎片×物体"); print("B done", len(R["clip"]), round(time.time() - T0))
if "C" in ONLY:
    R["clip"] += clip_pairs(OBS.get("scene_bld", []), OBS.get("scatter", []), "C 场景楼×散布楼"); print("C done", len(R["clip"]), round(time.time() - T0))

if "E" in ONLY:
    NEW = [o for k in OBS for o in OBS[k] if o.name.startswith(("DR ", "TW "))]
    REST = [o for k in OBS for o in OBS[k] if not o.name.startswith(("DR ", "TW ", "沙地"))]   # 沙地：插进沙里是设计
    R["clip"] += clip_pairs(NEW, REST, "E 新设施×全部"); print("E done", len(R["clip"]), round(time.time() - T0))
if "D" in ONLY:
    # 悬空用“默认全查 + 支撑图”（只查名字白名单里的碎片、碰到任何东西就算有支撑的话，一团互相穿插的梁会互相“支撑”）。
    #   判断写在 qa_graph.py 里（构建末尾的 sZZb_qa_fix 用同一份）：锚点 = 楼板、沙地、基干塔、联络塔塔身、支柱、水面 + 散布楼 + 白名单；
    #   接触 = 三角面相交 / 往下挪 GAP 后相交 / 顶点距离 ≤GAP / 嵌在里面；连不到锚点的连通块按“团”报告（整团的尺寸、所在模块）。
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import qa_graph
    SG = qa_graph.SupportGraph(bpy.data.objects, dg, GAP, log=lambda m: print(m, round(time.time() - T0)))
    D_OBJ, kind = SG.objs, SG.kind
    for cl in SG.clusters():
        lo, hi, objs = cl["lo"], cl["hi"], cl["objs"]
        cz = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] - 0.05))
        hit, loc, nrm, idx, hob, _ = SC.ray_cast(dg, cz, Vector((0, 0, -1)))
        nr_ = SG.nearest(cl, 2.0)
        R["float"].append({"obj": objs[0] if len(objs) == 1 else " + ".join(objs[:4]) + (" …" if len(objs) > 4 else ""), "objs": objs,
                           "mod": module_of(objs[0]), "mods": sorted({module_of(n) for n in objs}), "n_isl": len(cl["members"]),
                           "pos": [round(float(v), 1) for v in (lo + hi) / 2], "zmin": round(float(lo[2]), 1),
                           "gap": round(float(lo[2] - loc.z), 1) if hit else 9999.0, "below": hob.name if hit else None,
                           "size": [round(float(v), 1) for v in hi - lo], "near": round(nr_[0], 2) if nr_ else 99.0})
    R["white"] = [{"obj": ob.name} for ob in D_OBJ if kind[ob.name] == "white"]
    R["meta"]["d_kinds"] = {k_: sorted(n for n in kind if kind[n] == k_) for k_ in ("anchor", "white")}
    R["meta"]["d_rules"] = {"anchor": qa_graph.D_ANCHOR.pattern, "white": qa_graph.WHITE_FLOAT.pattern, "exclude": qa_graph.D_EXCLUDE.pattern, "silent": qa_graph.D_SILENT.pattern}
    R["meta"]["d_excluded"] = sorted({ob.name for ob in bpy.data.objects if ob.type == "MESH" and qa_graph.D_EXCLUDE.search(ob.name)})
    R["meta"]["d_silent"] = sorted(n for n in kind if kind[n] == "silent")
    R["meta"]["d_scatter_n"] = sum(1 for n in kind if kind[n] == "scatter")
    print("D done", len(R["float"]), round(time.time() - T0))

# ------------------------------------------------------------------ 截图机位里看不看得见（透视 + 遮挡射线；测包围盒中心和 8 个角）
from bpy_extras.object_utils import world_to_camera_view
SPEC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "city_spec_v2.json")))
SHOTS = [o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("机位 ") and o.name[3:] in {c["name"] for c in SPEC["cameras"]["list"]}]
print("QA shots:", len(SHOTS))
def shots_seeing(box):
    lo, hi = Vector(box[:3]), Vector(box[3:])
    pts = [(lo + hi) / 2] + [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    out = []
    for cam in SHOTS:
        cp = cam.matrix_world.translation
        for p in pts:
            v = world_to_camera_view(SC, cam, p)
            if not (0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0) or v.z > cam.data.clip_end:
                continue
            d = p - cp; L_ = d.length
            hit, loc, *_ = SC.ray_cast(dg, cp, d.normalized(), distance=L_ + 1)
            if not hit or (loc - p).length < max(3.0, L_ * 0.01):
                out.append(cam.name[3:]); break
    return out
for c in R["clip"]:
    if not c.get("same"):
        c["shots"] = shots_seeing([c["pos"][i] - c["size"][i] / 2 for i in range(3)] + [c["pos"][i] + c["size"][i] / 2 for i in range(3)])
        c["b_shots"] = shots_seeing(c["b_box"])                      # B（通常是要删/要挪的那栋楼）整块在哪些截图里
_RP = np.array([p for seg in SPEC["route"] for p in seg.get("pts", []) if len(p) == 3], float)
def route_dist(box):
    """包围盒到路线点的最近距离（m）"""
    lo, hi = np.array(box[:3]), np.array(box[3:])
    d = np.maximum(np.maximum(lo - _RP, _RP - hi), 0)
    return float(np.sqrt((d * d).sum(1)).min()) if len(_RP) else 9999.0
for f in R["float"]:
    f["route_d"] = round(route_dist([f["pos"][i] - f["size"][i] / 2 for i in range(3)] + [f["pos"][i] + f["size"][i] / 2 for i in range(3)]), 1)
    f["shots"] = shots_seeing([f["pos"][i] - f["size"][i] / 2 for i in range(3)] + [f["pos"][i] + f["size"][i] / 2 for i in range(3)])
R["meta"].update({"classes": {k: [o.name for o in v] for k, v in OBS.items()}, "secs": round(time.time() - T0),
                  "white_rule": WHITE_FLOAT.pattern, "depth_min": DEPTH_MIN, "gap": GAP})
json.dump(R, open(os.path.join(OUT, "qa_report.json"), "w"), ensure_ascii=False, indent=1)

# ------------------------------------------------------------------ markdown 报告
L = ["# 验收报告（qa_check.py）", "", "- 穿模：%d 处（深度 ≥ %.1f m，不含同模块内部）；悬空：%d 块；白名单悬空：%d 块；耗时 %d 秒" % (sum(1 for c in R["clip"] if not c.get("same")), DEPTH_MIN, len(R["float"]), len(R["white"]), R["meta"]["secs"]), ""]
from collections import Counter
SAME = [c for c in R["clip"] if c.get("same")]
for tag in sorted({c["check"] for c in R["clip"]}):
    cs = [c for c in R["clip"] if c["check"] == tag and not c.get("same")]
    L += ["## %s：%d 处" % (tag, len(cs)), "", "| 模块对 | 数量 | 最大深度 |", "|---|---|---|"]
    cnt = Counter((c["a_mod"], c["b_mod"]) for c in cs)
    for (am, bm), n in cnt.most_common():
        L.append("| %s × %s | %d | %.1f |" % (am, bm, n, max(c["depth"] for c in cs if (c["a_mod"], c["b_mod"]) == (am, bm))))
    L += ["", "<details><summary>明细（按深度）</summary>", "", "| A | B | 位置 | 深度 | 相交尺寸 | 相交处在截图里可见 | B 整块在截图里可见 |", "|---|---|---|---|---|---|---|"]
    for c in sorted(cs, key=lambda c: -c["depth"]):
        L.append("| %s | %s | %s | %.1f | %s | %s | %s |" % (c["a"], c["b"], c["pos"], c["depth"], c["size"], "、".join(c.get("shots", [])), "、".join(c.get("b_shots", []))))
    L += ["", "</details>", ""]
L += ["## 同一场景模块内部的相交（设计时一起摆的：管子接进楼、阳台挂在楼上等）：%d 处，只列统计，人工抽查" % len(SAME), "", "| 模块 | 物体对 | 数量 | 最大深度 |", "|---|---|---|---|"]
for (am, a, b), n in Counter((c["a_mod"], c["a"], c["b"]) for c in SAME).most_common():
    L.append("| %s | %s × %s | %d | %.1f |" % (am, a, b, n, max(c["depth"] for c in SAME if (c["a"], c["b"]) == (a, b))))
L += [""]
L += ["## D 悬空（支撑图）：%d 团、%d 个连通块" % (len(R["float"]), sum(f["n_isl"] for f in R["float"])), "",
      "规则：每个连通块要通过接触链（三角面相交 / 往下挪 %.1f m 后相交 / 顶点距离 ≤%.1f m / 嵌在里面）连到锚点。" % (GAP, GAP), "",
      "| 模块 | 团数 | 连通块 | 截图里可见的团 | 离路线 ≤20 m 的团 | 最大团尺寸 |", "|---|---|---|---|---|---|"]
for m, n in Counter(f["mod"] for f in R["float"]).most_common():
    fs = [f for f in R["float"] if f["mod"] == m]
    big = max(fs, key=lambda f: max(f["size"]))
    L.append("| %s | %d | %d | %d | %d | %s |" % (m, n, sum(f["n_isl"] for f in fs), sum(1 for f in fs if f.get("shots")), sum(1 for f in fs if f.get("route_d", 9999) <= 20), big["size"]))
L += ["", "<details><summary>明细（按团的尺寸）</summary>", "", "| 物体 | 连通块 | 位置 | 尺寸 | 离最近的东西 | 离下方 | 下方是 | 离路线 | 截图里可见 |", "|---|---|---|---|---|---|---|---|---|"]
for f in sorted(R["float"], key=lambda f: -max(f["size"])):
    L.append("| %s | %d | %s | %s | %s | %.1f | %s | %.0f | %s |" % (f["obj"], f["n_isl"], f["pos"], f["size"], ("%.2f" % f["near"]) if f.get("near", 99) < 2 else ">2", f["gap"], f["below"], f.get("route_d", 9999), "、".join(f.get("shots", []))))
L += ["", "</details>", "", "## 白名单（设计上悬挂/悬空，当锚点用）：%d 个物体" % len(R["white"]), "", "规则：`%s`" % qa_graph.WHITE_FLOAT.pattern, "",
      "、".join(f["obj"] for f in R["white"]), "",
      "## 锚点物体", "", "规则：`%s`；另有散布楼 %d 个物体（立在楼板上，不查，可以当支撑）" % (qa_graph.D_ANCHOR.pattern, R["meta"].get("d_scatter_n", 0)), "",
      "、".join(R["meta"].get("d_kinds", {}).get("anchor", [])), "",
      "## 排除名单（不进支撑图）", "", "规则：`%s`" % qa_graph.D_EXCLUDE.pattern, "", "、".join(R["meta"].get("d_excluded", [])), "",
      "## 不单独报告（暗部贴片等；照样进支撑图、可以传导支撑）", "", "规则：`%s`" % qa_graph.D_SILENT.pattern, "", "、".join(R["meta"].get("d_silent", [])), ""]
open(os.path.join(OUT, "qa_report.md"), "w").write("\n".join(L) + "\n")
print("QA DONE clip=%d float=%d white=%d secs=%d" % (sum(1 for c in R["clip"] if not c.get("same")), len(R["float"]), len(R["white"]), time.time() - T0))
