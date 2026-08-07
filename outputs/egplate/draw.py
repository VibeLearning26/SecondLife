# -*- coding: utf-8 -*-
"""egplate.draw -- turns a placed Solid into a correctly line-typed view."""
import math
from core import (Sheet, Frame, rad, deg, STYLE, BLUE, RED, ORANGE, d2, extend,
                  line_isect)
from solids import Solid, vunit, vdot, vsub, vadd


def view(sheet, sol, fr, outline='outline', hidden='hidden', minlen=0.05,
         only_real=False):
    """Draw one orthographic view of a solid.  Visible edges get the thick
    outline weight, hidden edges the thin dashed weight."""
    segs = sol.edges_for(fr.dirn)
    vis, hid = [], []
    for (P, Q, v, sil) in segs:
        p, q = fr(P), fr(Q)
        if d2(p, q) < minlen: continue
        (vis if v else hid).append((p, q))
    for (p, q) in hid: sheet.line(p, q, hidden)
    for (p, q) in vis: sheet.line(p, q, outline)
    return vis, hid


def outline_pts(sol, fr):
    """All projected vertices of a solid in one view (for bounding boxes)."""
    return [fr(P) for P in sol.V]


def bbox(pts):
    return (min(p[0] for p in pts), min(p[1] for p in pts),
            max(p[0] for p in pts), max(p[1] for p in pts))


def label_named(sheet, sol, fr, only=None, prime='', size=2.85, skip=()):
    """Label the named vertices (a, b, c ... o) with the correct view suffix:
    plain in the TV, primed in the FV, double-primed in the SV."""
    suf = {'FV': "'", 'TV': '', 'SV': "''"}[fr.view] if prime == '' else prime
    for i, nm in sorted(sol.names.items()):
        if only is not None and nm not in only: continue
        if nm in skip: continue
        base = nm
        if base.endswith('1'):
            txt = base[0] + suf + '₁'
        else:
            txt = base + suf
        sheet.label(fr(sol.V[i]), txt, size=size)


def projectors(sheet, sol, frA, frB, cls='proj', step=1):
    """Vertical projectors joining corresponding points of two stacked views."""
    seen = set()
    for i, P in enumerate(sol.V):
        if i % step: continue
        a, b = frA(P), frB(P)
        k = (round(a[0], 2),)
        if k in seen: continue
        seen.add(k)
        sheet.line(a, b, cls, mark=False)


def carry(sheet, x0, x1, y, cls='proj'):
    sheet.line((x0, y), (x1, y), cls, mark=False)


def centre_line(sheet, p, q, ext=4.0, cls='centre'):
    a = extend(q, p, ext); b = extend(p, q, ext)
    sheet.line(a, b, cls)


def axis_line(sheet, sol, fr, n1, n2, ext=5.0):
    centre_line(sheet, fr(sol.pt(n1)), fr(sol.pt(n2)), ext)


def poly2(sheet, pts, cls='outline', close=True):
    sheet.poly(pts, cls, close=close)


def smooth(sheet, pts3, fr, cls='outline', close=True):
    sheet.poly([fr(p) for p in pts3], cls, close=close)


def stage_columns(widths, x_from, x_to, minpad=8.0):
    """Pack n stage columns across the sheet, centred, with equal gutters."""
    n = len(widths)
    total = sum(widths)
    gap = (x_to - x_from - total) / float(n + 1)
    gap = max(gap, minpad)
    xs, x = [], x_from + gap
    for w in widths:
        xs.append(x + w / 2.0)
        x += w + gap
    return xs


LEGEND = [('outline', 'visible outline  0.62'),
          ('hidden', 'hidden edge  0.30 dashed'),
          ('centre', 'centre / axis  0.25'),
          ('cons', 'construction  0.15'),
          ('proj', 'projector  0.10'),
          ('dim', 'dimension  0.20'),
          ('rest', 'feature named in the question')]
