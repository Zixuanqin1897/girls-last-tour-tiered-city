# -*- coding: utf-8 -*-
# 楼板边缘加建（spec edges_r19，E1–E6 六处；其余边缘保持干净，形成对比）。
#   E1 L1 南缘：托架挂出去的加建住宅、晾台、往外伸的半截楼板     E2 L1 东缘北段：贴边高挡墙 + 外挂储罐和管廊
#   E3 L2 南缘东段：悬挑平台、半截加建、伸出去的工地骨架         E4 L3 南缘东段：挂在楼板下的外挂楼 + 残段
#   E5 L1 北缘：一段段防风高墙 + 一处往外伸出的未完工骨架        E6 L4 南缘：几根伸出去的半截梁 + 一座挂着的小平台
# 每个构件落在截图画面里就不放。坐标哈希随机，不影响布局。
_dge = bpy.context.evaluated_depsgraph_get()
_SHe = []
for c in S["cameras"]["list"]:
    o = Vector(c["loc"]); f = (Vector(c["look"]) - o).normalized(); r_ = f.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(f)
    _SHe.append((o, f, r_, u_, 18.0 / c["lens"] * 1.12))
def _seen_e(q):
    for (o, f, r_, u_, tx) in _SHe:
        v = q - o; d = v.dot(f)
        if 0.5 < d < 3000 and abs(v.dot(r_) / d) < tx and abs(v.dot(u_) / d) < tx * 0.5625:
            if not SCENE.ray_cast(_dge, o, v.normalized(), distance=max(0.1, v.length - 1.0))[0]:
                return True
    return False
bEc, bEs, bEk, bEb, bEbt, bEbw, bEn = (bmesh.new() for _ in range(7))   # 混凝土 / 钢件 / 暗部 / 楼（主体、附属、窗）/ 积雪
_ne = {}
def _half_slab(P0, n2, t2, z, L_, W_, th, rr):
    """往外伸出去的半截楼板：断头下垂 + 钢筋"""
    e = P0 + n2 * L_
    add_beam(bEc, (P0.x, P0.y, z - th / 2), (e.x, e.y, z - th / 2 - rr.uniform(1, 4)), W_, th)
    for k in range(6):
        q = e + t2 * rr.uniform(-W_ / 2, W_ / 2)
        add_beam(bEs, (q.x, q.y, z - th / 2), (q.x + n2.x * rr.uniform(1, 4), q.y + n2.y * rr.uniform(1, 4), z - rr.uniform(2, 6)), 0.12)
for _E9 in S.get("edges_r19", {}).get("list", []):
    eid, lid = _E9["id"], _E9["layer"]; A2, B2 = Vector(_E9["seg"][0]), Vector(_E9["seg"][1])
    t2 = (B2 - A2).normalized(); n2 = Vector((-t2.y, t2.x)); M = (A2 + B2) / 2
    if on_plate(M.x + n2.x * 30, M.y + n2.y * 30, lid):
        n2 = -n2                                                         # n2 指向楼板外
    z = Z[lid]; th = THICK[lid][0]; L = (B2 - A2).length; rr = glt_detail.hrng(M.x, M.y, 1907); n_ok = 0
    def _Pe(s, off=0.0):
        return A2 + t2 * s + n2 * off
    if eid in ("E1", "E3"):
        s = rr.uniform(10, 40)
        while s < L - 15:
            q = _Pe(s); cl = rr.uniform(14, 32) if eid == "E3" else rr.uniform(22, 40); dep = rr.uniform(8, 18) if eid == "E3" else rr.uniform(14, 28)
            if _seen_e(Vector((q.x + n2.x * dep / 2, q.y + n2.y * dep / 2, z + 5))):
                s += cl + rr.uniform(30, 70); continue
            pc = _Pe(s + cl / 2, dep / 2)
            add_box(bEc, (pc.x, pc.y, z - 0.6), (cl if abs(t2.x) > 0.5 else dep, dep if abs(t2.x) > 0.5 else cl, 1.2))   # 悬挑平台
            for k in range(int(cl // 8) + 1):                            # 托架（斜撑回楼板侧面）
                qq = _Pe(s + k * 8, dep - 1)
                add_beam(bEs, (qq.x, qq.y, z - 1.2), (_Pe(s + k * 8).x, _Pe(s + k * 8).y, z - th - rr.uniform(6, 12)), 0.5)
            if eid == "E1":                                              # 加建小楼（带窗）+ 晾台
                for k in range(rr.randint(2, 4)):
                    hc = _Pe(s + rr.uniform(6, cl - 6), rr.uniform(5, dep - 5)); h_ = rr.uniform(8, 22); w_, d_ = rr.uniform(8, 16), rr.uniform(6, 10)
                    building(bEb, bEbt, bEbw, (hc.x, hc.y, z + h_ / 2), (w_, d_, h_), math.atan2(t2.y, t2.x) + rr.uniform(-0.1, 0.1), "apt", 2)
                rail = _Pe(s, dep - 0.3); rail2 = _Pe(s + cl, dep - 0.3)
                add_beam(bEs, (rail.x, rail.y, z + 1.1), (rail2.x, rail2.y, z + 1.1), 0.08)
            else:                                                        # E3：半截加建的骨架（2–3 层柱梁）
                nf = rr.randint(2, 3); fh = 4.0
                for i in range(3):
                    for j in range(2):
                        qq = _Pe(s + 2 + i * (cl - 4) / 2, 2 + j * (dep - 4))
                        hh = fh * nf * (rr.uniform(0.5, 1.0) if rr.random() < 0.3 else 1.0)
                        add_beam(bEs, (qq.x, qq.y, z), (qq.x, qq.y, z + hh), 0.5)
                for k in range(1, nf + 1):
                    if rr.random() < 0.7:
                        pc2 = _Pe(s + cl / 2, dep / 2)
                        add_box(bEc, (pc2.x, pc2.y, z + k * fh), ((cl - 3) if abs(t2.x) > 0.5 else (dep - 3), (dep - 3) if abs(t2.x) > 0.5 else (cl - 3), 0.35))
            n_ok += 1; s += cl + rr.uniform(35, 80)
        for k in range(2):                                               # 往外伸的半截楼板
            s = rr.uniform(0.15, 0.85) * L; q = _Pe(s)
            if not _seen_e(Vector((q.x + n2.x * 15, q.y + n2.y * 15, z))):
                _half_slab(q, n2, t2, z, rr.uniform(22, 40), rr.uniform(12, 22), th * 0.6, rr); n_ok += 1
    elif eid in ("E2", "E5"):
        s = 0.0
        while s < L:
            seg_ = rr.uniform(18, 40); gap = rr.uniform(4, 25) if eid == "E5" else rr.uniform(0, 6)
            q0, q1 = _Pe(s, -2.5), _Pe(min(L, s + seg_), -2.5); h_ = rr.uniform(14, 26) if eid == "E2" else rr.uniform(9, 17)
            mid = (q0 + q1) / 2
            if not _seen_e(Vector((mid.x, mid.y, z + h_ / 2))):
                clear_scatter(lid, [tuple(_Pe(s, -8)), tuple(_Pe(min(L, s + seg_), -8)), tuple(_Pe(min(L, s + seg_), 1)), tuple(_Pe(s, 1))])
                add_beam(bEc, (q0.x, q0.y, z + h_ / 2), (q1.x, q1.y, z + h_ / 2), 1.6, h_)
                for k in range(int(seg_ // 9) + 1):                       # 扶壁（朝里）
                    b0 = q0 + t2 * min(seg_, k * 9)
                    add_beam(bEc, (b0.x, b0.y, z + h_ * 0.85), (b0.x - n2.x * h_ * 0.4, b0.y - n2.y * h_ * 0.4, z), 1.0, 1.2)
                if rr.random() < 0.5:                                    # 墙顶参差 + 积雪
                    add_box(bEc, (mid.x, mid.y, z + h_ + 1.5), (4, 4, 3))
                add_beam(bEn, (q0.x, q0.y, z + h_ + 0.25), (q1.x, q1.y, z + h_ + 0.25), 1.4, 0.4)
                n_ok += 1
            s += seg_ + gap
        if eid == "E2":                                                  # 外挂储罐 + 管廊
            for k in range(rr.randint(3, 5)):
                q = _Pe(rr.uniform(20, L - 20), rr.uniform(6, 10)); r_ = rr.uniform(4, 7); hh = rr.uniform(10, 18)
                if _seen_e(Vector((q.x, q.y, z - hh / 2))):
                    continue
                add_cyl(bEs, (q.x, q.y, z - hh + 2), (q.x, q.y, z + 2), r_, seg=16)
                for j in range(3):
                    add_beam(bEs, (q.x - n2.x * r_, q.y - n2.y * r_, z - hh * (0.3 + 0.3 * j)), (_Pe(0).x + t2.x * (q - A2).dot(t2), _Pe(0).y + t2.y * (q - A2).dot(t2), z - th), 0.4)
                n_ok += 1
            for j in range(3):
                a0, b0 = _Pe(5, 3 + j * 1.6), _Pe(L - 5, 3 + j * 1.6)
                add_cyl(bEs, (a0.x, a0.y, z - th - 3 - j * 0.6), (b0.x, b0.y, z - th - 3 - j * 0.6), 0.6 + j * 0.2, seg=10)
        else:                                                            # E5：往外伸出的未完工骨架
            s0 = rr.uniform(0.3, 0.7) * L; q = _Pe(s0)
            if not _seen_e(Vector((q.x + n2.x * 30, q.y + n2.y * 30, z + 10))):
                for j in range(3):
                    b0 = _Pe(s0 + (j - 1) * 12); L2 = rr.uniform(40, 65)
                    for hz in (4.0, 16.0):
                        add_beam(bEs, (b0.x, b0.y, z + hz), (b0.x + n2.x * L2 * (0.7 if hz > 10 else 1.0), b0.y + n2.y * L2 * (0.7 if hz > 10 else 1.0), z + hz - rr.uniform(0, 3)), 1.2, 1.6)
                    add_beam(bEs, (b0.x, b0.y, z), (b0.x, b0.y, z + 18), 1.4)
                for k in range(4):                                       # 横梁、斜拉
                    d_ = 10 + k * 12; a0, b0 = _Pe(s0 - 12, d_), _Pe(s0 + 12, d_)
                    add_beam(bEs, (a0.x, a0.y, z + 4), (b0.x, b0.y, z + 4), 0.8)
                    add_beam(bEs, (_Pe(s0, 0).x, _Pe(s0, 0).y, z + 18), (_Pe(s0, d_).x, _Pe(s0, d_).y, z + 4), 0.25)
                n_ok += 1
    elif eid == "E4":                                                    # 挂在 L3 楼板下的外挂楼 + 残段
        zb_ = z - th - THICK[lid][1]
        s = rr.uniform(10, 50)
        while s < L - 15:
            q = _Pe(s, rr.uniform(4, 9)); h_ = rr.uniform(14, 34); w_ = rr.uniform(10, 22); d_ = rr.uniform(8, 12)
            if _seen_e(Vector((q.x, q.y, zb_ - h_ / 2))):
                s += rr.uniform(60, 110); continue
            building(bEb, bEbt, bEbw, (q.x, q.y, zb_ - h_ / 2 + 2), (w_, d_, h_), math.atan2(t2.y, t2.x), "apt", 2)
            for j in (-1, 1):                                            # 吊挂的钢索 / 托架
                qq = q + t2 * j * w_ * 0.4
                add_beam(bEs, (qq.x, qq.y, zb_ + 2), (qq.x - n2.x * 8, qq.y - n2.y * 8, z - th / 2), 0.4)
            n_ok += 1; s += w_ + rr.uniform(50, 110)
        for k in range(3):                                               # 挂着的残板
            q = _Pe(rr.uniform(0.1, 0.9) * L, 1)
            if not _seen_e(Vector((q.x, q.y, z - 30))):
                add_beam(bEc, (q.x, q.y, z - th), (q.x + n2.x * rr.uniform(5, 12), q.y + n2.y * rr.uniform(5, 12), z - th - rr.uniform(20, 40)), rr.uniform(8, 18), 1.0); n_ok += 1
    elif eid == "E6":                                                    # 伸出去的半截梁 + 挂着的小平台
        for k in range(4):
            q = _Pe(rr.uniform(0.1, 0.9) * L); L2 = rr.uniform(20, 35)
            if _seen_e(Vector((q.x + n2.x * L2 / 2, q.y + n2.y * L2 / 2, z))):
                continue
            add_beam(bEs, (q.x, q.y, z - 2), (q.x + n2.x * L2, q.y + n2.y * L2, z - 2 - rr.uniform(0, 2)), 1.2, 2.0); n_ok += 1
        q = _Pe(L * 0.5, 14)
        if not _seen_e(Vector((q.x, q.y, z - 10))):
            add_box(bEc, (q.x, q.y, z - 12), (9, 9, 0.6))
            for (du, dv) in ((-4, -4), (4, -4), (4, 4), (-4, 4)):
                add_beam(bEs, (q.x + du, q.y + dv, z - 12), (q.x + du * 0.6 - n2.x * 10, q.y + dv * 0.6 - n2.y * 10, z - 2), 0.1)
            n_ok += 1
    _ne[eid] = n_ok
print("边缘加建：", _ne)
_cEd = coll("83 边缘加建 Edge additions")
mk("边缘加建 混凝土", bEc, _cEd, COL["concrete"]); mk("边缘加建 钢件", bEs, _cEd, COL["steel"]); mk("边缘加建 暗部", bEk, _cEd, COL["black"])
mk("边缘加建 楼", bEb, _cEd, COL["bld"]); mk("边缘加建 楼_附属", bEbt, _cEd, COL["bld2"]); mk("边缘加建 楼_窗", bEbw, _cEd, COL["win"]); mk("边缘加建 积雪", bEn, _cEd, COL["snow"])
