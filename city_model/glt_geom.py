# -*- coding: utf-8 -*-
"""阶层城市 共用几何工具（build_city_v2.py 调用）。所有坐标为世界坐标，单位米。"""
import bmesh, math, random
from mathutils import Vector, Matrix
rng = random.Random(7)
# ------------------------------------------------------------------ geometry helpers (all world coords)
def add_box(bm, c, s, rz=0.0):
    """center c=(x,y,z), size s=(sx,sy,sz)"""
    hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
    cs, sn = math.cos(rz), math.sin(rz)
    vs = []
    for dz in (-hz, hz):
        for dx, dy in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
            vs.append(bm.verts.new((c[0] + dx * cs - dy * sn, c[1] + dx * sn + dy * cs, c[2] + dz)))
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for q in f:
        bm.faces.new([vs[i] for i in q])

def _frame(d):
    d = d.normalized()
    up = Vector((0, 0, 1)) if abs(d.z) < 0.95 else Vector((1, 0, 0))
    a = d.cross(up).normalized()
    b = a.cross(d).normalized()
    return d, a, b

def add_beam(bm, p0, p1, w, h=None):
    """square-ish beam from p0 to p1"""
    h = h or w
    p0, p1 = Vector(p0), Vector(p1)
    if (p1 - p0).length < 1e-6:
        return
    d, a, b = _frame(p1 - p0)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    vs = [bm.verts.new(p + a * (u * w / 2) + b * (v * h / 2)) for p in (p0, p1) for u, v in corners]
    for q in [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]:
        bm.faces.new([vs[i] for i in q])

def add_cyl(bm, p0, p1, r, seg=14, r2=None, cap=True):
    r2 = r if r2 is None else r2
    p0, p1 = Vector(p0), Vector(p1)
    d, a, b = _frame(p1 - p0)
    ring0, ring1 = [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        off = a * math.cos(t) + b * math.sin(t)
        ring0.append(bm.verts.new(p0 + off * r))
        ring1.append(bm.verts.new(p1 + off * r2))
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
    if cap:
        bm.faces.new(list(reversed(ring0)))
        if r2 > 1e-3:
            bm.faces.new(ring1)

def add_ring(bm, c, r_in, r_out, z0, z1, seg=48):
    """annulus wall (e.g. tank rim, museum)"""
    vv = []
    for z in (z0, z1):
        for r in (r_in, r_out):
            vv.append([bm.verts.new((c[0] + r * math.cos(2 * math.pi * i / seg), c[1] + r * math.sin(2 * math.pi * i / seg), z)) for i in range(seg)])
    bi, bo, ti, to = vv
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((to[i], to[j], ti[j], ti[i]))
        bm.faces.new((bi[i], bi[j], bo[j], bo[i]))
        bm.faces.new((bo[i], bo[j], to[j], to[i]))
        bm.faces.new((ti[i], ti[j], bi[j], bi[i]))

def add_sphere(bm, c, r, squash=1.0):
    m = Matrix.Translation(Vector(c)) @ Matrix.Diagonal((1, 1, squash, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r, matrix=m)

def add_gable(bm, c, w, d, h, rz=0.0):
    """simple gable-roof shed: box + prism roof along local x"""
    add_box(bm, (c[0], c[1], c[2] + h * 0.35), (w, d, h * 0.7), rz)
    cs, sn = math.cos(rz), math.sin(rz)
    def P(x, y, z):
        return bm.verts.new((c[0] + x * cs - y * sn, c[1] + x * sn + y * cs, c[2] + z))
    z0, z1 = h * 0.7, h
    a = [P(-w / 2, -d / 2, z0), P(w / 2, -d / 2, z0), P(w / 2, 0, z1), P(-w / 2, 0, z1), P(-w / 2, d / 2, z0), P(w / 2, d / 2, z0)]
    bm.faces.new((a[0], a[1], a[2], a[3]))
    bm.faces.new((a[3], a[2], a[5], a[4]))
    bm.faces.new((a[0], a[3], a[4]))
    bm.faces.new((a[1], a[5], a[2]))

def add_spiral_ramp(bm, c, r, z0, z1, turns, width, thick=2.5, a0=0.0, steps_per_turn=64):
    n = max(8, int(turns * steps_per_turn))
    inner, outer = [], []
    for i in range(n + 1):
        t = i / n
        ang = a0 + 2 * math.pi * turns * t
        z = z0 + (z1 - z0) * t
        ci, si = math.cos(ang), math.sin(ang)
        row = []
        for rr in (r - width / 2, r + width / 2):
            for zz in (z, z - thick):
                row.append(bm.verts.new((c[0] + rr * ci, c[1] + rr * si, zz)))
        inner.append(row)
    for i in range(n):
        A, B = inner[i], inner[i + 1]
        # row = [in_top, in_bot, out_top, out_bot]
        bm.faces.new((A[0], A[2], B[2], B[0]))
        bm.faces.new((A[1], B[1], B[3], A[3]))
        bm.faces.new((A[2], A[3], B[3], B[2]))
        bm.faces.new((A[0], B[0], B[1], A[1]))

def add_spiral_stair(bm, c, r_in, r_out, z0, z1, turns, rise=2.0, a0=0.0):
    n = max(4, int((z1 - z0) / rise))
    for i in range(n):
        t = i / n
        ang = a0 + 2 * math.pi * turns * t
        z = z0 + (z1 - z0) * t
        d = Vector((math.cos(ang), math.sin(ang), 0))
        cc = Vector((c[0], c[1], z))
        add_beam(bm, cc + d * r_in, cc + d * r_out, 2 * math.pi * r_out * turns / n * 1.1, rise * 0.6)

def add_lattice_cyl(bm, c, r, z0, z1, posts=10, ring_dz=15.0, w=1.2):
    for i in range(posts):
        a = 2 * math.pi * i / posts
        add_beam(bm, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z0), (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z1), w)
    z = z0
    while z <= z1:
        for i in range(posts):
            a, b = 2 * math.pi * i / posts, 2 * math.pi * (i + 1) / posts
            add_beam(bm, (c[0] + r * math.cos(a), c[1] + r * math.sin(a), z), (c[0] + r * math.cos(b), c[1] + r * math.sin(b), z), w)
        z += ring_dz

def add_scaffold(bm, c, sx, sy, h, step=7.0, w=0.6, rz=0.0):
    nx, ny, nz = max(1, int(sx / step)), max(1, int(sy / step)), max(1, int(h / step))
    cs, sn = math.cos(rz), math.sin(rz)
    def P(i, j, k):
        x, y = -sx / 2 + i * sx / nx, -sy / 2 + j * sy / ny
        return (c[0] + x * cs - y * sn, c[1] + x * sn + y * cs, c[2] + k * h / nz)
    for i in range(nx + 1):
        for j in range(ny + 1):
            if 0 < i < nx and 0 < j < ny:
                continue  # only perimeter posts
            add_beam(bm, P(i, j, 0), P(i, j, nz), w)
    for k in range(1, nz + 1):
        for i in range(nx):
            for j in (0, ny):
                add_beam(bm, P(i, j, k), P(i + 1, j, k), w)
        for j in range(ny):
            for i in (0, nx):
                add_beam(bm, P(i, j, k), P(i, j + 1, k), w)
        if k % 2 == 0:  # some diagonals
            add_beam(bm, P(0, 0, k - 1), P(1, 0, k), w)
            add_beam(bm, P(nx, ny, k - 1), P(nx - 1, ny, k), w)

# ------------------------------------------------------------------ 2D polygon helpers
def area2(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly)))

def pip(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside

def pip_inset(x, y, poly, m):
    return all(pip(x + dx, y + dy, poly) for dx, dy in ((0, 0), (m, 0), (-m, 0), (0, m), (0, -m), (m * .7, m * .7), (-m * .7, -m * .7), (m * .7, -m * .7), (-m * .7, m * .7)))

def refine(poly, seg=110.0, p_notch=0.35, r=None, depth=(12, 35)):
    """subdivide edges and add rectangular notches/bumps -> stepped megastructure edge"""
    r = r or rng
    poly = [tuple(p) for p in poly]
    if area2(poly) < 0:
        poly = poly[::-1]
    out = []
    for i in range(len(poly)):
        a, b = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)])
        L = (b - a).length
        n = max(1, int(round(L / seg)))
        d = (b - a) / n
        nrm = Vector((-d.y, d.x)).normalized()  # inward (CCW polygon)
        for k in range(n):
            p = a + d * k
            out.append((p.x, p.y))
            if r.random() < p_notch and d.length > 60:
                dep = r.uniform(*depth) * (1 if r.random() < 0.6 else -1)
                q1, q2 = p + d * r.uniform(0.2, 0.35), p + d * r.uniform(0.65, 0.8)
                for q in (q1, q1 + nrm * dep, q2 + nrm * dep, q2):
                    out.append((q.x, q.y))
    return out

def seg_dist(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

class VNoise:
    """smooth 2D value noise for empty lots (空地)"""
    def __init__(self, cell, seed):
        self.cell, self.r, self.cache = cell, random.Random(seed), {}
    def _v(self, i, j):
        if (i, j) not in self.cache:
            self.cache[(i, j)] = self.r.random()
        return self.cache[(i, j)]
    def __call__(self, x, y):
        gx, gy = x / self.cell, y / self.cell
        i, j = math.floor(gx), math.floor(gy)
        fx, fy = gx - i, gy - j
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = self._v(i, j) * (1 - fx) + self._v(i + 1, j) * fx
        b = self._v(i, j + 1) * (1 - fx) + self._v(i + 1, j + 1) * fx
        return a * (1 - fy) + b * fy


def extrude_poly(bm, poly, z0, z1):
    top = [bm.verts.new((x, y, z1)) for x, y in poly]
    bot = [bm.verts.new((x, y, z0)) for x, y in poly]
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))

def buffer_path(pts, w):
    """polyline -> simple polygon strip of half-width w (for channels/holes)"""
    L, R = [], []
    for i, p in enumerate(pts):
        a = Vector(pts[max(i - 1, 0)]); b = Vector(pts[min(i + 1, len(pts) - 1)])
        d = (b - a).normalized(); n = Vector((-d.y, d.x))
        P = Vector(p)
        L.append(tuple(P + n * w)); R.append(tuple(P - n * w))
    return L + R[::-1]

def poly_bounds(poly):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    return min(xs), max(xs), min(ys), max(ys)

def poly_centroid(poly):
    return sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly)
