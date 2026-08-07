# -*- coding: utf-8 -*-
"""egplate.solids -- parametric solid library, rigid placement solver,
orthographic projection with correct visible/hidden classification,
plane sectioning, surface development and isometric transform.

Every solid is carried as a polyhedral mesh.  Curved solids are tessellated;
their tessellation edges are flagged 'tess' and are drawn only where they form
the silhouette, so a cylinder still looks like a cylinder and not like a
144-sided prism.
"""
import math
from core import (rad, deg, I3, rotX, rotY, rotZ, mmul, mv, vadd, vsub, vmul,
                  vdot, vlen, vcross, vunit, solve_scalar, inclination_HP,
                  inclination_VP, polyarea)

LET = 'abcdefghijklmnopqrstuvwxyz'


class Solid(object):
    def __init__(self, V, F, real=None, convex=True, names=None, kind=''):
        self.V = [tuple(map(float, p)) for p in V]
        self.F = [tuple(fa) for fa in F]
        self.convex = convex
        self.kind = kind
        self.names = dict(names or {})          # vertex index -> label
        self.real = set()                       # edges that are true model edges
        for e in (real or []):
            self.real.add((min(e), max(e)))
        self._build()

    def _build(self):
        adj = {}
        for fi, fa in enumerate(self.F):
            for k in range(len(fa)):
                a, b = fa[k], fa[(k + 1) % len(fa)]
                adj.setdefault((min(a, b), max(a, b)), []).append(fi)
        self.adj = adj
        self.E = list(adj.keys())

    # ---- geometry -----------------------------------------------------
    def normal(self, fi):
        fa = self.F[fi]
        n = (0.0, 0.0, 0.0)
        for k in range(len(fa)):
            p, q = self.V[fa[k]], self.V[fa[(k + 1) % len(fa)]]
            n = vadd(n, ((p[1] - q[1]) * (p[2] + q[2]),
                         (p[2] - q[2]) * (p[0] + q[0]),
                         (p[0] - q[0]) * (p[1] + q[1])))
        return vunit(n)

    def centroid(self):
        n = len(self.V)
        return (sum(p[0] for p in self.V) / n, sum(p[1] for p in self.V) / n,
                sum(p[2] for p in self.V) / n)

    def transform(self, M=I3, t=(0.0, 0.0, 0.0)):
        s = Solid([vadd(mv(M, p), t) for p in self.V], self.F, self.real,
                  self.convex, self.names, self.kind)
        return s

    def drop_to_HP(self):
        z = min(p[2] for p in self.V)
        return self.transform(I3, (0.0, 0.0, -z))

    def minz(self):  return min(p[2] for p in self.V)
    def bbox(self):
        return tuple((min(p[i] for p in self.V), max(p[i] for p in self.V))
                     for i in range(3))

    def vi(self, name):
        for i, n in self.names.items():
            if n == name: return i
        raise KeyError(name)

    def pt(self, name): return self.V[self.vi(name)]

    def edge_dir(self, n1, n2):
        return vunit(vsub(self.pt(n2), self.pt(n1)))

    # ---- visibility ---------------------------------------------------
    def edges_for(self, view_dir):
        """-> list of (P3, Q3, visible, is_silhouette).  Only the edges that
        actually have to be drawn are returned."""
        d = vunit(view_dir)
        front = [vdot(self.normal(fi), d) < -1e-9 for fi in range(len(self.F))]
        out = []
        for (a, b) in self.E:
            fv = [front[fi] for fi in self.adj[(a, b)]]
            sil = (len(fv) == 2 and fv[0] != fv[1])
            if not (sil or (a, b) in self.real):
                continue
            out.append((a, b, any(fv), sil))
        if self.convex:
            return [(self.V[a], self.V[b], v, s) for (a, b, v, s) in out]
        return self._raycast(out, d)

    def _raycast(self, edges, d, nsamp=15):
        """General hidden-line test for non-convex solids: sample each edge and
        shoot a ray towards the observer, counting blocking faces."""
        tris = []
        for fi, fa in enumerate(self.F):
            for k in range(1, len(fa) - 1):
                tris.append((self.V[fa[0]], self.V[fa[k]], self.V[fa[k + 1]]))
        res = []
        for (a, b, vis, sil) in edges:
            P, Q = self.V[a], self.V[b]
            runs, cur, cv = [], None, None
            for k in range(nsamp + 1):
                t = k / float(nsamp)
                p = (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t,
                     P[2] + (Q[2] - P[2]) * t)
                v = not _blocked(p, d, tris)
                if cv is None: cur, cv = [t], v
                elif v == cv: cur.append(t)
                else:
                    runs.append((cur[0], t, cv)); cur, cv = [t], v
            runs.append((cur[0], 1.0, cv))
            for (t0, t1, v) in runs:
                if t1 - t0 < 1e-6: continue
                res.append((_lerp3(P, Q, t0), _lerp3(P, Q, t1), v, sil))
        return res


def _lerp3(P, Q, t):
    return (P[0] + (Q[0] - P[0]) * t, P[1] + (Q[1] - P[1]) * t,
            P[2] + (Q[2] - P[2]) * t)


def _blocked(p, d, tris, eps=0.35):
    """Is point p hidden from an observer in direction -d?  (view dir d)"""
    o = p
    r = (-d[0], -d[1], -d[2])
    for (A, B, C) in tris:
        e1, e2 = vsub(B, A), vsub(C, A)
        h = vcross(r, e2)
        a = vdot(e1, h)
        if abs(a) < 1e-12: continue
        s = vsub(o, A)
        u = vdot(s, h) / a
        if u < 1e-9 or u > 1 - 1e-9: continue
        q = vcross(s, e1)
        v = vdot(r, q) / a
        if v < 1e-9 or u + v > 1 - 1e-9: continue
        t = vdot(e2, q) / a
        if t > eps:
            return True
    return False


# ------------------------------------------------------------- constructors
def _ngon(n, R, phase=0.0):
    return [(R * math.cos(rad(phase) + 2 * math.pi * k / n),
             R * math.sin(rad(phase) + 2 * math.pi * k / n), 0.0) for k in range(n)]

def R_from_edge(n, edge):
    return edge / (2.0 * math.sin(math.pi / n))

def edge_from_R(n, R):
    return 2.0 * R * math.sin(math.pi / n)


def pyramid(n, edge=None, R=None, h=30.0, phase=-90.0):
    """Right pyramid, base on z=0, apex on the axis.  Base corners a,b,c...,
    apex 'o'."""
    R = R if R is not None else R_from_edge(n, edge)
    V = _ngon(n, R, phase) + [(0.0, 0.0, h)]
    F = [tuple(range(n - 1, -1, -1))]                   # base, normal -z
    for k in range(n):
        F.append((k, (k + 1) % n, n))
    names = {k: LET[k] for k in range(n)}
    names[n] = 'o'
    real = [(k, (k + 1) % n) for k in range(n)] + [(k, n) for k in range(n)]
    return Solid(V, F, real, True, names, 'pyramid%d' % n)


def prism(n, edge=None, R=None, h=30.0, phase=-90.0):
    R = R if R is not None else R_from_edge(n, edge)
    b = _ngon(n, R, phase)
    V = b + [(p[0], p[1], h) for p in b]
    F = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for k in range(n):
        F.append((k, (k + 1) % n, n + (k + 1) % n, n + k))
    names = {k: LET[k] for k in range(n)}
    names.update({n + k: LET[k] + '1' for k in range(n)})
    real = ([(k, (k + 1) % n) for k in range(n)] +
            [(n + k, n + (k + 1) % n) for k in range(n)] +
            [(k, n + k) for k in range(n)])
    return Solid(V, F, real, True, names, 'prism%d' % n)


def frustum(Rb, Rt, h, N=144, phase=-90.0):
    """Cone frustum (Rt=0 -> cone).  Tessellated; end circles are real."""
    b = _ngon(N, Rb, phase)
    if Rt <= 1e-9:
        V = b + [(0.0, 0.0, h)]
        F = [tuple(range(N - 1, -1, -1))] + [(k, (k + 1) % N, N) for k in range(N)]
        real = [(k, (k + 1) % N) for k in range(N)]
        names = {N: 'o'}
        return Solid(V, F, real, True, names, 'cone')
    t = [(Rt * math.cos(rad(phase) + 2 * math.pi * k / N),
          Rt * math.sin(rad(phase) + 2 * math.pi * k / N), h) for k in range(N)]
    V = b + t
    F = [tuple(range(N - 1, -1, -1)), tuple(range(N, 2 * N))]
    for k in range(N):
        F.append((k, (k + 1) % N, N + (k + 1) % N, N + k))
    real = ([(k, (k + 1) % N) for k in range(N)] +
            [(N + k, N + (k + 1) % N) for k in range(N)])
    return Solid(V, F, real, True, {}, 'frustum')


def cylinder(d=30.0, h=60.0, N=144, phase=-90.0):
    return frustum(d / 2.0, d / 2.0, h, N, phase)


def tube(od=60.0, idm=40.0, h=80.0, N=96, phase=-90.0):
    """Hollow cylinder -- deliberately NON-convex, so hidden lines come from the
    general ray-cast test."""
    Ro, Ri = od / 2.0, idm / 2.0
    o0 = _ngon(N, Ro, phase); i0 = _ngon(N, Ri, phase)
    V = (o0 + [(p[0], p[1], h) for p in o0] + i0 + [(p[0], p[1], h) for p in i0])
    O0, O1, I0, I1 = 0, N, 2 * N, 3 * N
    F = []
    for k in range(N):                       # outer wall (normal outward)
        F.append((O0 + k, O0 + (k + 1) % N, O1 + (k + 1) % N, O1 + k))
    for k in range(N):                       # bore wall (normal inward = outward of solid)
        F.append((I0 + (k + 1) % N, I0 + k, I1 + k, I1 + (k + 1) % N))
    for k in range(N):                       # bottom annulus, normal -z
        F.append((O0 + k, I0 + k, I0 + (k + 1) % N, O0 + (k + 1) % N))
    for k in range(N):                       # top annulus, normal +z
        F.append((O1 + (k + 1) % N, I1 + (k + 1) % N, I1 + k, O1 + k))
    real = ([(O0 + k, O0 + (k + 1) % N) for k in range(N)] +
            [(O1 + k, O1 + (k + 1) % N) for k in range(N)] +
            [(I0 + k, I0 + (k + 1) % N) for k in range(N)] +
            [(I1 + k, I1 + (k + 1) % N) for k in range(N)])
    return Solid(V, F, real, False, {}, 'tube')


# ---------------------------------------------------------------- placement
def tilt_for_angle_to_HP(sol, n1, n2, target, about='Y'):
    """Rotate the solid about a horizontal axis until edge n1->n2 makes exactly
    `target` degrees with the HP.  Solved numerically -- no hand derivation.
    Returns (matrix, achieved_angle)."""
    R = {'X': rotX, 'Y': rotY}[about]
    u0 = sol.edge_dir(n1, n2)
    fn = lambda a: inclination_HP(mv(R(a), u0)) - target
    roots = solve_scalar(fn, -180.0, 180.0)
    if not roots:
        raise ValueError('no tilt gives %s deg to HP' % target)
    roots.sort(key=lambda a: abs(a))
    a = roots[0]
    return R(a), inclination_HP(mv(R(a), u0)), a


def spin_for_angle_to_VP(sol, n1, n2, target):
    """Rotate about the vertical axis until edge n1->n2 makes `target` degrees
    with the VP.  Heights are untouched, which is exactly why stage III of the
    textbook method re-projects the FV from stage II."""
    u0 = sol.edge_dir(n1, n2)
    fn = lambda a: inclination_VP(mv(rotZ(a), u0)) - target
    roots = solve_scalar(fn, 0.0, 360.0)
    if not roots:
        raise ValueError('no spin gives %s deg to VP' % target)
    roots.sort(key=lambda a: abs(((a + 180) % 360) - 180))
    a = roots[0]
    return rotZ(a), inclination_VP(mv(rotZ(a), u0)), a


# ----------------------------------------------------------------- sections
class Plane(object):
    """n . x = c ; 'above' means n.x > c."""
    def __init__(self, n, c):
        self.n = vunit(n); self.c = float(c)

    @staticmethod
    def perp_VP(theta_HP, through, sign=-1.0):
        """Plane perpendicular to the VP, inclined `theta_HP` deg to the HP.
        It appears in the FV as a straight line at that angle to XY."""
        n = (sign * math.sin(rad(theta_HP)), 0.0, math.cos(rad(theta_HP)))
        return Plane(n, vdot(vunit(n), through))

    def side(self, p): return vdot(self.n, p) - self.c

    def basis(self):
        """(u, v) in-plane orthonormal axes; u is horizontal (the 'along XY'
        direction), so the true shape comes out in the textbook orientation."""
        u = vunit(vcross((0.0, 0.0, 1.0), self.n))
        if vlen(u) < 1e-9: u = (1.0, 0.0, 0.0)
        v = vunit(vcross(self.n, u))
        return u, v


def cut(sol, plane, keep='below'):
    """Split a convex-faced polyhedron by a plane.

    Returns (kept_solid, section_polygon_3d).  Faces are clipped with
    Sutherland-Hodgman; the section face closes the solid."""
    sgn = 1.0 if keep == 'below' else -1.0
    NV, idx = [], {}

    def add(p):
        key = (round(p[0], 6), round(p[1], 6), round(p[2], 6))
        if key not in idx:
            idx[key] = len(NV); NV.append(tuple(p))
        return idx[key]

    newF, cutsegs, newreal = [], [], set()
    for fa in sol.F:
        pts = [sol.V[i] for i in fa]
        keys = [(min(fa[k], fa[(k + 1) % len(fa)]),
                 max(fa[k], fa[(k + 1) % len(fa)])) for k in range(len(fa))]
        out, oncut = [], []
        for k in range(len(pts)):
            P, Q = pts[k], pts[(k + 1) % len(pts)]
            sp, sq = sgn * plane.side(P), sgn * plane.side(Q)
            wasreal = keys[k] in sol.real
            if sp <= 1e-12:
                out.append((P, wasreal))
                if abs(sp) <= 1e-12: oncut.append(P)
            if sp * sq < -1e-12:
                t = sp / (sp - sq)
                X = _lerp3(P, Q, t)
                out.append((X, wasreal)); oncut.append(X)
        if len(out) < 3: continue
        ii = [add(p) for (p, _) in out]
        for k in range(len(out)):
            a, b = ii[k], ii[(k + 1) % len(out)]
            if out[k][1] and a != b:
                newreal.add((min(a, b), max(a, b)))
        newF.append(tuple(ii))
        if len(oncut) >= 2:
            cutsegs.append((oncut[0], oncut[-1]))

    # chain the cut segments into one closed loop
    poly = _chain(cutsegs)
    if len(poly) >= 3:
        pi = [add(p) for p in poly]
        nn = Solid(NV, newF + [tuple(pi)], [], True, {}, sol.kind + '_cut').normal(len(newF))
        face = tuple(pi) if vdot(nn, plane.n) * sgn > 0 else tuple(reversed(pi))
        newF.append(face)
        for k in range(len(pi)):
            a, b = pi[k], pi[(k + 1) % len(pi)]
            if a != b: newreal.add((min(a, b), max(a, b)))
    return Solid(NV, newF, newreal, sol.convex, {}, sol.kind + '_cut'), poly


def _chain(segs, tol=1e-6):
    if not segs: return []
    segs = [s for s in segs if vlen(vsub(s[0], s[1])) > tol]
    if not segs: return []
    loop = [segs[0][0], segs[0][1]]
    used = {0}
    for _ in range(len(segs) * 2):
        tail = loop[-1]
        nxt = None
        for i, (A, B) in enumerate(segs):
            if i in used: continue
            if vlen(vsub(A, tail)) < 1e-4: nxt = (i, B); break
            if vlen(vsub(B, tail)) < 1e-4: nxt = (i, A); break
        if nxt is None: break
        used.add(nxt[0]); loop.append(nxt[1])
    if vlen(vsub(loop[0], loop[-1])) < 1e-4: loop.pop()
    return loop


def true_shape(poly, plane):
    """2D true shape of a planar 3D polygon, in the plane's own axes."""
    u, v = plane.basis()
    o = poly[0]
    return [(vdot(vsub(p, o), u), -vdot(vsub(p, o), v)) for p in poly]


def extents(pts2):
    """(major, minor, major_dir_deg) of a planar point set by principal axes."""
    n = len(pts2)
    cx = sum(p[0] for p in pts2) / n
    cy = sum(p[1] for p in pts2) / n
    sxx = sum((p[0] - cx) ** 2 for p in pts2) / n
    syy = sum((p[1] - cy) ** 2 for p in pts2) / n
    sxy = sum((p[0] - cx) * (p[1] - cy) for p in pts2) / n
    th = 0.5 * math.atan2(2 * sxy, sxx - syy)
    best = []
    for a in (th, th + math.pi / 2):
        ca, sa = math.cos(a), math.sin(a)
        pr = [(p[0] - cx) * ca + (p[1] - cy) * sa for p in pts2]
        best.append((max(pr) - min(pr), deg(a)))
    best.sort(reverse=True)
    return best[0][0], best[1][0], best[0][1]


# ------------------------------------------------------------- development
def develop_pyramid(n, edge, h, cut_frac=None):
    """Lateral development of an n-gon right pyramid.

    Returns (true slant-edge length, sector angle per face).  The sector angle
    follows from the chord, which is what keeps the development isometric with
    the real surface."""
    R = edge / (2.0 * math.sin(math.pi / n))
    L = math.hypot(R, h)                          # true slant EDGE length
    dth = 2.0 * math.asin(min(1.0, (edge / 2.0) / L))
    return L, dth


def unroll_points(L, dth, n, start=0.0):
    """Positions of the n+1 radial lines of a development laid out about an
    apex at the origin, opening symmetrically about straight-down."""
    total = n * dth
    a0 = start - total / 2.0
    return [a0 + k * dth for k in range(n + 1)]


# --------------------------------------------------------------- isometric
ISO_M = mmul(rotX(35.26438968275465), rotZ(45.0))

def iso(p, scale=1.0):
    """Isometric *view* (scale 1.0) or isometric *projection* (0.81650)."""
    q = mv(ISO_M, p)
    return (q[0] * scale, -q[2] * scale)


def iso_depth(p):
    q = mv(ISO_M, p)
    return q[1]
