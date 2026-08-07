# -*- coding: utf-8 -*-
"""egplate.core -- deterministic engineering-graphics plate engine.

Pure standard library.  No CAD kernel, no image model, no network.
Units are millimetres throughout; the SVG is emitted at 1 unit = 1 mm so the
sheet prints true 1:1 on A3.
"""
import math, os

# ------------------------------------------------------------------ 3D maths
def rad(d): return d * math.pi / 180.0
def deg(r): return r * 180.0 / math.pi

I3 = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

def rotX(a):
    c, s = math.cos(rad(a)), math.sin(rad(a))
    return ((1, 0, 0), (0, c, -s), (0, s, c))

def rotY(a):
    c, s = math.cos(rad(a)), math.sin(rad(a))
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))

def rotZ(a):
    c, s = math.cos(rad(a)), math.sin(rad(a))
    return ((c, -s, 0), (s, c, 0), (0, 0, 1))

def mmul(A, B):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3))
                 for i in range(3))

def mv(M, p):
    return tuple(sum(M[i][k] * p[k] for k in range(3)) for i in range(3))

def vadd(a, b):  return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def vsub(a, b):  return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def vmul(a, s):  return (a[0] * s, a[1] * s, a[2] * s)
def vdot(a, b):  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def vlen(a):     return math.sqrt(vdot(a, a))
def vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])
def vunit(a):
    L = vlen(a)
    return (a[0] / L, a[1] / L, a[2] / L) if L > 1e-15 else (0.0, 0.0, 0.0)

def d2(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])

def inclination_HP(u):
    """Angle a 3D direction makes with the horizontal plane, in degrees."""
    u = vunit(u)
    return deg(math.asin(min(1.0, abs(u[2]))))

def inclination_VP(u):
    """Angle a 3D direction makes with the vertical plane (the xz plane)."""
    u = vunit(u)
    return deg(math.asin(min(1.0, abs(u[1]))))

# ------------------------------------------------------- numeric 1-D solver
def roots_or_touch(fn, lo, hi, n=4000, tol=1e-9):
    """Like solve_scalar, but if the target is only just reachable the curve
    TOUCHES zero instead of crossing it (a double root).  That is exactly what
    happens when a question specifies θ + φ = 90°.  Falls back to locating the
    extremum of |fn| and accepting it if it is within `tol`.

    Returns (roots, touched) so the caller can flag the degenerate case."""
    r = solve_scalar(fn, lo, hi, n)
    if r:
        return r, False
    best, bx = None, lo
    for i in range(n + 1):
        x = lo + (hi - lo) * i / n
        v = abs(fn(x))
        if best is None or v < best: best, bx = v, x
    a, b = bx - (hi - lo) / n, bx + (hi - lo) / n
    for _ in range(200):                       # golden-section on |fn|
        m1 = a + 0.382 * (b - a); m2 = a + 0.618 * (b - a)
        if abs(fn(m1)) < abs(fn(m2)): b = m2
        else: a = m1
    x = 0.5 * (a + b)
    return ([x] if abs(fn(x)) < 1e-6 else []), True


def solve_scalar(fn, lo, hi, n=4000, tol=1e-13):
    """Every sign-change root of fn on [lo,hi], by scan + bisection.  Used so
    no tilt angle is ever derived by hand."""
    out, prev = [], fn(lo)
    for i in range(1, n + 1):
        x = lo + (hi - lo) * i / n
        cur = fn(x)
        if prev == 0.0:
            out.append(lo + (hi - lo) * (i - 1) / n)
        elif prev * cur < 0:
            a, b = lo + (hi - lo) * (i - 1) / n, x
            for _ in range(80):
                m = 0.5 * (a + b)
                if fn(a) * fn(m) <= 0: b = m
                else: a = m
                if b - a < tol: break
            out.append(0.5 * (a + b))
        prev = cur
    return out

# ------------------------------------------------------------ line geometry
def seg_x(p, q, y):
    """x where segment p-q crosses horizontal line y (2D).  None if it doesn't."""
    if abs(q[1] - p[1]) < 1e-12: return None
    t = (y - p[1]) / (q[1] - p[1])
    if t < -1e-9 or t > 1 + 1e-9: return None
    return p[0] + t * (q[0] - p[0])

def line_isect(p1, p2, p3, p4):
    """Infinite-line intersection of two 2D lines."""
    d1 = (p2[0] - p1[0], p2[1] - p1[1])
    d2 = (p4[0] - p3[0], p4[1] - p3[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-12: return None
    t = ((p3[0] - p1[0]) * d2[1] - (p3[1] - p1[1]) * d2[0]) / den
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])

def extend(p, q, L):
    """Point L mm beyond q along p->q."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return (q[0] + dx / n * L, q[1] + dy / n * L)

def polyarea(pts):
    s = 0.0
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        s += a[0] * b[1] - b[0] * a[1]
    return abs(s) * 0.5

# ------------------------------------------------------------------- styles
# NOTE: keep this a single family.  librsvg drops glyphs missing from the
# FIRST fallback (e.g. Arial lacks U+2081 subscript one) instead of falling
# through, so a comma list silently loses subscripts like b-one.
FONT = "DejaVu Sans"
BLUE, RED, ORANGE, GREY = '#0b57a4', '#c0392b', '#b06a2e', '#5a5a5a'

def _st(**kw):
    m = {'stroke': '#000', 'width': 0.5, 'dash': None, 'fill': 'none',
         'cap': 'round', 'op': None}
    m.update(kw)
    s = 'fill:%s;stroke:%s;stroke-width:%s;stroke-linecap:%s;stroke-linejoin:round' % (
        m['fill'], m['stroke'], m['width'], m['cap'])
    if m['dash']: s += ';stroke-dasharray:' + m['dash']
    if m['op'] is not None: s += ';stroke-opacity:%s' % m['op']
    return s

STYLE = {
    # --- ISO / IS 10714 line groups -----------------------------------
    'outline': _st(width=0.62),                                  # visible edge
    'hidden':  _st(width=0.30, dash='2.6,1.4', cap='butt'),      # hidden edge
    'centre':  _st(stroke=BLUE, width=0.25, dash='9,1.8,1.6,1.8', cap='butt'),
    'gen':     _st(stroke='#3a3a3a', width=0.16),                # generators
    'genh':    _st(stroke='#8a8a8a', width=0.14, dash='1.8,1.4', cap='butt'),
    'cons':    _st(stroke=ORANGE, width=0.15),                   # construction
    'consd':   _st(stroke=ORANGE, width=0.15, dash='3,1.6', cap='butt'),
    'proj':    _st(stroke='#c9a07a', width=0.10, cap='butt'),     # projectors
    'dim':     _st(stroke=RED, width=0.20),                      # dimensions
    'rest':    _st(stroke=RED, width=1.30),                      # key feature
    'cut':     _st(stroke='#7d3c98', width=0.55, dash='11,2,2,2,2,2', cap='butt'),
    'hatch':   _st(stroke='#2d7d46', width=0.18),
    'xy':      _st(width=0.55, cap='butt'),
    'border':  _st(width=0.70, cap='butt'),
    'thin':    _st(width=0.25, cap='butt'),
    'box':     _st(stroke='#9aa0a6', width=0.25, cap='butt'),
    'trace':   _st(stroke='#7d3c98', width=0.55, dash='5,1.5,1,1.5,1,1.5', cap='butt'),  # traces
}

def f(v):
    """Compact number formatting for SVG."""
    if isinstance(v, str): return v
    s = '%.3f' % v
    s = s.rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'

def esc(s):
    return (str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))

# --------------------------------------------------------------------- Sheet
class Sheet(object):
    """An A3 landscape drawing sheet with an ink-occupancy grid, so every text
    item can be placed automatically without colliding with geometry."""

    def __init__(self, w=420.0, h=297.0, title='', sub='', module='', ref=''):
        self.w, self.h = w, h
        self.body, self.late = [], []
        self.labels = []           # deferred, collision-aware
        self.checks = []
        self.title, self.sub, self.module, self.ref = title, sub, module, ref
        self.gw, self.gh = int(w), int(h)
        self.grid = bytearray(self.gw * self.gh)

    # ---- ink grid -----------------------------------------------------
    def _ink(self, x, y):
        i, j = int(x), int(y)
        if 0 <= i < self.gw and 0 <= j < self.gh:
            self.grid[j * self.gw + i] = 1

    def mark_seg(self, p, q):
        n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1])) * 2) + 2
        for k in range(n + 1):
            t = k / float(n)
            self._ink(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

    def mark_box(self, x0, y0, x1, y1):
        for j in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            for i in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
                self._ink(i, j)

    def box_free(self, x0, y0, x1, y1, pad=0.6):
        x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
        if x0 < 3 or y0 < 3 or x1 > self.w - 3 or y1 > self.h - 3:
            return False
        for j in range(int(math.floor(y0)), int(math.ceil(y1)) + 1):
            if not (0 <= j < self.gh): continue
            row = j * self.gw
            for i in range(int(math.floor(x0)), int(math.ceil(x1)) + 1):
                if 0 <= i < self.gw and self.grid[row + i]:
                    return False
        return True

    def find_free(self, w, h, near=None, region=None, step=2.0):
        """Locate an empty w x h rectangle on the sheet.  Returns (x0, y0) of
        its top-left corner, or None.  This is what lets auxiliary
        constructions place themselves instead of being positioned by hand."""
        rx0, ry0, rx1, ry1 = region or (10.0, 26.0, self.w - 10.0, self.h - 10.0)
        best, bd = None, None
        y = ry0
        while y + h <= ry1:
            x = rx0
            while x + w <= rx1:
                if self.box_free(x, y, x + w, y + h, 1.0):
                    if near is None:
                        return (x, y)
                    d = math.hypot(x + w / 2 - near[0], y + h / 2 - near[1])
                    if bd is None or d < bd:
                        bd, best = d, (x, y)
                x += step
            y += step
        return best

    # ---- primitives ---------------------------------------------------
    def el(self, s):  self.body.append(s)
    def lel(self, s): self.late.append(s)

    def line(self, p, q, cls='outline', mark=True):
        self.el('<line x1="%s" y1="%s" x2="%s" y2="%s" style="%s"/>'
                % (f(p[0]), f(p[1]), f(q[0]), f(q[1]), STYLE[cls]))
        if mark: self.mark_seg(p, q)

    def poly(self, pts, cls='outline', close=False, mark=True):
        if len(pts) < 2: return
        d = 'M %s %s ' % (f(pts[0][0]), f(pts[0][1]))
        d += ' '.join('L %s %s' % (f(p[0]), f(p[1])) for p in pts[1:])
        if close: d += ' Z'
        self.el('<path d="%s" style="%s"/>' % (d, STYLE[cls]))
        if mark:
            for i in range(len(pts) - 1): self.mark_seg(pts[i], pts[i + 1])
            if close: self.mark_seg(pts[-1], pts[0])

    def circ(self, c, r, cls='outline', mark=True):
        self.el('<circle cx="%s" cy="%s" r="%s" style="%s"/>'
                % (f(c[0]), f(c[1]), f(r), STYLE[cls]))
        if mark:
            n = max(16, int(r * 3))
            pv = None
            for k in range(n + 1):
                a = 2 * math.pi * k / n
                p = (c[0] + r * math.cos(a), c[1] + r * math.sin(a))
                if pv: self.mark_seg(pv, p)
                pv = p

    def arcp(self, c, r, a1, a2, cls='cons', mark=False):
        """Arc from angle a1 to a2 (degrees, SVG screen frame, y down)."""
        pts = []
        n = max(8, int(abs(a2 - a1) / 3) + 4)
        for k in range(n + 1):
            a = rad(a1 + (a2 - a1) * k / n)
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
        self.poly(pts, cls, mark=mark)

    def dot(self, p, r=0.62, col='#000'):
        self.el('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="none"/>'
                % (f(p[0]), f(p[1]), f(r), col))
        self.mark_box(p[0] - r, p[1] - r, p[0] + r, p[1] + r)

    def txt(self, x, y, s, size=3.1, anchor='middle', col='#000',
            italic=False, rot=None, weight='normal', late=False, mark=True):
        tr = ' transform="rotate(%s %s %s)"' % (f(rot), f(x), f(y)) if rot is not None else ''
        e = ('<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s" '
             'text-anchor="%s" font-style="%s" font-weight="%s"%s>%s</text>'
             % (f(x), f(y), FONT, f(size), col, anchor,
                'italic' if italic else 'normal', weight, tr, esc(s)))
        (self.lel if late else self.el)(e)
        if mark and rot is None:
            w = len(str(s)) * 0.56 * size
            x0 = x - w / 2 if anchor == 'middle' else (x if anchor == 'start' else x - w)
            self.mark_box(x0, y - size * 0.82, x0 + w, y + size * 0.26)

    # ---- deferred, collision-aware point labels -----------------------
    def label(self, p, s, prefer=(), size=2.9, col=BLUE, italic=True, dot=True):
        self.labels.append((p, str(s), tuple(prefer), size, col, italic, dot))

    def _flush_labels(self):
        DIRS = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1),
                (0.7, -1.3), (-0.7, -1.3), (1.3, 0.7), (-1.3, 0.7)]
        for (p, s, prefer, size, col, italic, dd) in self.labels:
            if dd: self.dot(p)
            w = len(s) * 0.60 * size + 0.5
            h = size * 1.06
            order = list(prefer) + [d for d in DIRS if d not in prefer]
            placed = None
            for r in (3.4, 4.4, 5.6, 7.2, 9.0, 11.5, 14.5):
                for d in order:
                    n = math.hypot(d[0], d[1]) or 1.0
                    cx = p[0] + d[0] / n * r
                    cy = p[1] + d[1] / n * r
                    if self.box_free(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 0.45):
                        placed = (cx, cy); break
                if placed: break
            if placed is None:
                placed = (p[0] + 4.0, p[1] - 4.0)
            cx, cy = placed
            self.mark_box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
            self.txt(cx, cy + size * 0.36, s, size, 'middle', col, italic,
                     late=True, mark=False)

    # ---- dimensions ---------------------------------------------------
    def _arrow(self, tip, frm, L=1.9, W=0.72):
        dx, dy = tip[0] - frm[0], tip[1] - frm[1]
        n = math.hypot(dx, dy) or 1.0
        ux, uy = dx / n, dy / n
        b = (tip[0] - ux * L, tip[1] - uy * L)
        self.el('<path d="M %s %s L %s %s L %s %s Z" fill="%s" stroke="none"/>'
                % (f(tip[0]), f(tip[1]), f(b[0] - uy * W), f(b[1] + ux * W),
                   f(b[0] + uy * W), f(b[1] - ux * W), RED))

    def dim_h(self, x1, x2, y, s, ext=(), size=2.75, above=True):
        self.line((x1, y), (x2, y), 'dim')
        self._arrow((x1, y), (x1 + 3, y)); self._arrow((x2, y), (x2 - 3, y))
        for xe, ye in ext: self.line((xe, ye), (xe, y), 'dim')
        self.txt((x1 + x2) / 2, y - 1.15 if above else y + 2.5, s, size, 'middle', RED)

    def dim_v(self, y1, y2, x, s, ext=(), size=2.75, right=True):
        self.line((x, y1), (x, y2), 'dim')
        self._arrow((x, y1), (x, y1 + 3)); self._arrow((x, y2), (x, y2 - 3))
        for xe, ye in ext: self.line((xe, ye), (x, ye), 'dim')
        a = 'start' if right else 'end'
        self.txt(x + (1.4 if right else -1.4), (y1 + y2) / 2 + 1.0, s, size, a, RED)

    def dim_al(self, p, q, off, s, size=2.75, flip=False):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / n, dx / n
        if flip: nx, ny = -nx, -ny
        a = (p[0] + nx * off, p[1] + ny * off)
        b = (q[0] + nx * off, q[1] + ny * off)
        self.line(p, a, 'dim'); self.line(q, b, 'dim')
        self.line(a, b, 'dim')
        self._arrow(a, b); self._arrow(b, a)
        # unidirectional (horizontal) text -- ISO-preferred and renderer-safe
        m = ((a[0] + b[0]) / 2 + nx * 2.6, (a[1] + b[1]) / 2 + ny * 2.6 + 1.0)
        w = len(str(s)) * 0.6 * size
        self.el('<rect x="%s" y="%s" width="%s" height="%s" fill="#ffffff" '
                'stroke="none"/>' % (f(m[0] - w / 2 - 0.4), f(m[1] - size * 0.85),
                                     f(w + 0.8), f(size * 1.1)))
        self.txt(m[0], m[1], s, size, 'middle', RED)

    def dim_ang(self, c, r, a1, a2, s, toff=6.0, size=2.75):
        """Angular dimension; a1,a2 in SVG screen degrees."""
        self.arcp(c, r, a1, a2, 'dim', mark=True)
        for a, sgn in ((a1, 1), (a2, -1)):
            t = (c[0] + r * math.cos(rad(a)), c[1] + r * math.sin(rad(a)))
            b = (c[0] + r * math.cos(rad(a + sgn * 5)), c[1] + r * math.sin(rad(a + sgn * 5)))
            self._arrow(t, b)
        am = rad((a1 + a2) / 2)
        self.txt(c[0] + (r + toff) * math.cos(am), c[1] + (r + toff) * math.sin(am) + 1.0,
                 s, size, 'middle', RED)

    # ---- hatching -----------------------------------------------------
    def hatch(self, pts, ang=45.0, pitch=2.6, cls='hatch'):
        """45-degree section hatching clipped to a closed polygon."""
        if len(pts) < 3: return
        ca, sa = math.cos(rad(-ang)), math.sin(rad(-ang))
        loc = [(p[0] * ca + p[1] * sa, -p[0] * sa + p[1] * ca) for p in pts]
        vmin = min(q[1] for q in loc); vmax = max(q[1] for q in loc)
        k0 = int(math.floor(vmin / pitch)) + 1
        k1 = int(math.ceil(vmax / pitch))
        for k in range(k0, k1):
            v = k * pitch
            xs = []
            for i in range(len(loc)):
                a, b = loc[i], loc[(i + 1) % len(loc)]
                x = seg_x(a, b, v)
                if x is not None: xs.append(x)
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                if xs[i + 1] - xs[i] < 0.25: continue
                p = (xs[i] * ca - v * sa, xs[i] * sa + v * ca)
                q = (xs[i + 1] * ca - v * sa, xs[i + 1] * sa + v * ca)
                self.line(p, q, cls, mark=False)

    # ---- self-verification -------------------------------------------
    def check(self, name, got, want, tol=0.02, unit=''):
        ok = abs(got - want) <= tol
        self.checks.append((name, got, want, ok, unit))
        return ok

    def checks_box(self, x, y, w=96.0, title='SELF-CHECK (recomputed from geometry)'):
        n = len(self.checks)
        h = 6.4 + n * 4.1
        self.el('<rect x="%s" y="%s" width="%s" height="%s" rx="1.2" '
                'fill="#fbfcfd" style="%s"/>' % (f(x), f(y), f(w), f(h), STYLE['box']))
        self.mark_box(x, y, x + w, y + h)
        self.txt(x + 2.4, y + 4.3, title, 2.55, 'start', '#333', weight='bold', mark=False)
        for i, (nm, got, want, ok, unit) in enumerate(self.checks):
            yy = y + 8.9 + i * 4.1
            self.txt(x + 2.4, yy, nm, 2.45, 'start', '#333', mark=False)
            self.txt(x + w - 8.0, yy, '%.2f %s' % (got, unit), 2.45, 'end', '#333', mark=False)
            self.txt(x + w - 3.2, yy, 'OK' if ok else 'X', 2.5, 'middle',
                     '#1e7e34' if ok else '#c0392b', weight='bold', mark=False)
        return h

    def notes(self, x, y, lines, w=None, size=2.5, lead=3.5, title=None):
        yy = y
        if title:
            self.txt(x, yy, title, 2.6, 'start', '#333', weight='bold', mark=False)
            yy += lead + 0.8
        for ln in lines:
            self.txt(x, yy, ln, size, 'start', '#333', mark=False)
            yy += lead
        return yy - y

    def legend(self, x, y, items, w=88.0):
        h = 6.2 + len(items) * 4.0
        self.el('<rect x="%s" y="%s" width="%s" height="%s" rx="1.2" '
                'fill="#fbfcfd" style="%s"/>' % (f(x), f(y), f(w), f(h), STYLE['box']))
        self.mark_box(x, y, x + w, y + h)
        self.txt(x + 2.4, y + 4.2, 'LINE  CONVENTIONS', 2.55, 'start', '#333',
                 weight='bold', mark=False)
        for i, (cls, lab) in enumerate(items):
            yy = y + 8.6 + i * 4.0
            self.line((x + 2.6, yy - 0.8), (x + 17.0, yy - 0.8), cls, mark=False)
            self.txt(x + 19.4, yy, lab, 2.4, 'start', '#333', mark=False)
        return h

    # ---- frame & title block -----------------------------------------
    def frame(self):
        self.el('<rect x="0" y="0" width="%s" height="%s" fill="#ffffff"/>'
                % (f(self.w), f(self.h)))
        self.el('<rect x="6" y="6" width="%s" height="%s" style="%s"/>'
                % (f(self.w - 12), f(self.h - 12), STYLE['border']))
        self.mark_box(0, 0, self.w, 9.5)
        self.mark_box(0, self.h - 9.5, self.w, self.h)
        self.mark_box(0, 0, 9.5, self.h)
        self.mark_box(self.w - 9.5, 0, self.w, self.h)
        self.txt(12, 15.0, self.title, 4.5, 'start', '#111', weight='bold')
        if self.sub:
            self.txt(12, 20.6, self.sub, 2.75, 'start', '#444')
        if self.module:
            self.txt(self.w - 12, 15.0, self.module, 3.2, 'end', BLUE, weight='bold')
        if self.ref:
            self.txt(self.w - 12, 20.4, self.ref, 2.5, 'end', '#666')
        self.line((12, 23.2), (self.w - 12, 23.2), 'thin')
        self.mark_box(10, 8, self.w - 10, 25.5)

    def xyline(self, y, x0=None, x1=None, lab='XY'):
        x0 = 14.0 if x0 is None else x0
        x1 = self.w - 14.0 if x1 is None else x1
        self.line((x0, y), (x1, y), 'xy')
        self.txt(x0 - 1.0, y - 1.4, 'X', 3.0, 'end', '#000', weight='bold')
        self.txt(x1 + 1.0, y - 1.4, 'Y', 3.0, 'start', '#000', weight='bold')
        self.txt(x0 + 5.0, y - 1.6, 'VP', 2.4, 'start', '#666')
        self.txt(x0 + 5.0, y + 3.4, 'HP', 2.4, 'start', '#666')

    def stage_cap(self, x, y, n, text, size=2.9):
        self.txt(x, y, 'STAGE %s' % n, size + 0.35, 'middle', '#111', weight='bold')
        for i, ln in enumerate(text):
            self.txt(x, y + 4.0 + i * 3.4, ln, size - 0.35, 'middle', '#555')

    # ---- output -------------------------------------------------------
    def save(self, path):
        self._flush_labels()
        svg = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" '
               'viewBox="0 0 %s %s">' % (f(self.w), f(self.h), f(self.w), f(self.h))]
        svg += self.body
        svg += self.late
        svg.append('</svg>')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write('\n'.join(svg))
        return path


# ------------------------------------------------------------------- Frame
class Frame(object):
    """Places one orthographic view on the sheet.

    First-angle projection:
        FV  sheet = (x0 + X ,  yxy - Z)      -- above XY
        TV  sheet = (x0 + X ,  yxy + Y)      -- below XY, Y = distance in front of VP
        SV  sheet = (xs + Y  ,  yxy - Z)     -- left/right of FV
    """
    def __init__(self, view, x0, yxy, dvp=0.0):
        self.view, self.x0, self.yxy, self.dvp = view, x0, yxy, dvp

    def __call__(self, p):
        if self.view == 'FV': return (self.x0 + p[0], self.yxy - p[2])
        if self.view == 'TV': return (self.x0 + p[0], self.yxy + self.dvp + p[1])
        if self.view == 'SV': return (self.x0 + self.dvp + p[1], self.yxy - p[2])
        raise ValueError(self.view)

    @property
    def dirn(self):
        return {'FV': (0.0, 1.0, 0.0), 'TV': (0.0, 0.0, -1.0),
                'SV': (1.0, 0.0, 0.0)}[self.view]
