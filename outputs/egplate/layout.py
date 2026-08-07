# -*- coding: utf-8 -*-
"""egplate.layout -- automatic stage packing.

Each stage owns one column.  The column is as wide as the widest of its two
views, and the columns are spread with equal gutters, so plates never have to
be positioned by hand.
"""
from core import Frame


def stage_frames(solids, yxy, x_from=16.0, x_to=404.0, gap_below=12.0,
                 pad=10.0, extra=None):
    """solids: list of placed Solid, one per stage (in stage order).

    Returns (frames_fv, frames_tv, widths) where each frame already carries the
    right x-offset and the right distance-in-front-of-VP.
    """
    extra = extra or [[] for _ in solids]
    spans, dvps = [], []
    for sol, ex in zip(solids, extra):
        P = list(sol.V) + list(ex)
        xs = [p[0] for p in P]
        ys = [p[1] for p in P]
        spans.append((min(xs), max(xs)))
        dvps.append(gap_below - min(ys))
    widths = [b - a for (a, b) in spans]
    total = sum(widths)
    g = (x_to - x_from - total) / float(len(solids) + 1)
    g = max(g, pad)
    fvs, tvs, cx = [], [], []
    x = x_from + g
    for (a, b), dv in zip(spans, dvps):
        x0 = x - a
        fvs.append(Frame('FV', x0, yxy))
        tvs.append(Frame('TV', x0, yxy, dv))
        cx.append(x + (b - a) / 2.0)
        x += (b - a) + g
    return fvs, tvs, cx


def span_of(frames, solids, extra=None):
    extra = extra or [[] for _ in solids]
    out = []
    for fr, sol, ex in zip(frames, solids, extra):
        pts = [fr(p) for p in list(sol.V) + list(ex)]
        out.append((min(p[0] for p in pts), min(p[1] for p in pts),
                    max(p[0] for p in pts), max(p[1] for p in pts)))
    return out
