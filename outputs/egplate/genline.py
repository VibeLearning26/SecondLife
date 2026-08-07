# -*- coding: utf-8 -*-
"""genline.py — generic solver + textbook-style renderer for KTU straight-line
problems (Module 1).

Give it whatever the question gives you (true length, inclinations, view
lengths, end heights/depths, on-HP / in-VP flags); it propagates the standard
relations until everything is known, draws the single superposed rotating-line
figure (textbook style, cf. Fig 11.94), locates the traces, dimensions the
answers, and self-checks the lot.

Used by qgen.py — see there for the command line.
"""
import math
from core import Sheet, rad, deg, BLUE, RED, ORANGE, d2

EPS = 1e-6


class Underdetermined(Exception):
    pass


class Inconsistent(Exception):
    pass


# ---------------------------------------------------------------- the solver
KEYS = ('TL', 'TH', 'PH', 'DX', 'DY', 'DZ', 'LFV', 'LTV',
        'AL', 'BE', 'ZA', 'ZB', 'YA', 'YB')


def _set(v, k, val, why):
    """Set v[k]=val, or verify it if already known."""
    if val is None or (isinstance(val, float) and (val != val)):
        return False
    if k in ('TL', 'LFV', 'LTV', 'DX', 'DY', 'DZ') and val < -1e-9:
        raise Inconsistent('%s came out negative (%s)' % (k, why))
    old = v.get(k)
    if old is None:
        v[k] = float(val)
        v.setdefault('_why', {})[k] = why
        return True
    if abs(old - val) > 0.05:
        raise Inconsistent('%s: %.4f (given/derived) vs %.4f from %s'
                           % (k, old, val, why))
    return False


def _sq(x):
    return None if x is None else x * x


def _root(x, why):
    if x is None:
        return None
    if x < -1e-6:
        raise Inconsistent('negative radicand in %s' % why)
    return math.sqrt(max(x, 0.0))


def solve(given):
    """given: dict of KEYS (angles in degrees) -> solved dict (all present)."""
    v = {k: float(given[k]) for k in KEYS if given.get(k) is not None}
    v['_why'] = {k: 'given' for k in v}
    for _ in range(40):
        ch = False
        g = v.get
        # angle <-> component relations (magnitudes; first quadrant)
        if g('TL') is not None:
            if g('TH') is not None:
                ch |= _set(v, 'DZ', v['TL'] * math.sin(rad(v['TH'])), 'TL·sinθ')
                ch |= _set(v, 'LTV', v['TL'] * math.cos(rad(v['TH'])), 'TL·cosθ')
            if g('PH') is not None:
                ch |= _set(v, 'DY', v['TL'] * math.sin(rad(v['PH'])), 'TL·sinφ')
                ch |= _set(v, 'LFV', v['TL'] * math.cos(rad(v['PH'])), 'TL·cosφ')
            if g('DZ') is not None and v['TL'] > EPS:
                ch |= _set(v, 'TH', deg(math.asin(min(1.0, v['DZ'] / v['TL']))), 'asin(Δz/TL)')
            if g('DY') is not None and v['TL'] > EPS:
                ch |= _set(v, 'PH', deg(math.asin(min(1.0, v['DY'] / v['TL']))), 'asin(Δy/TL)')
        if g('TH') is not None and g('DZ') is not None and math.sin(rad(v['TH'])) > EPS:
            ch |= _set(v, 'TL', v['DZ'] / math.sin(rad(v['TH'])), 'Δz/sinθ')
        if g('PH') is not None and g('DY') is not None and math.sin(rad(v['PH'])) > EPS:
            ch |= _set(v, 'TL', v['DY'] / math.sin(rad(v['PH'])), 'Δy/sinφ')
        if g('TH') is not None and g('LTV') is not None and math.cos(rad(v['TH'])) > EPS:
            ch |= _set(v, 'TL', v['LTV'] / math.cos(rad(v['TH'])), 'ab/cosθ')
        if g('PH') is not None and g('LFV') is not None and math.cos(rad(v['PH'])) > EPS:
            ch |= _set(v, 'TL', v['LFV'] / math.cos(rad(v['PH'])), "a'b'/cosφ")
        # pythagorean relations
        for (r, p, q, why) in (('TL', 'LFV', 'DY', 'TL²=FV²+Δy²'),
                               ('TL', 'LTV', 'DZ', 'TL²=TV²+Δz²'),
                               ('LFV', 'DX', 'DZ', 'FV²=Δx²+Δz²'),
                               ('LTV', 'DX', 'DY', 'TV²=Δx²+Δy²')):
            a, b, c = g(r), g(p), g(q)
            if a is None and b is not None and c is not None:
                ch |= _set(v, r, _root(b * b + c * c, why), why)
            elif a is not None and b is None and c is not None:
                ch |= _set(v, p, _root(a * a - c * c, why), why)
            elif a is not None and b is not None and c is None:
                ch |= _set(v, q, _root(a * a - b * b, why), why)
        if g('TL') is None and g('DX') is not None and g('DY') is not None \
                and g('DZ') is not None:
            ch |= _set(v, 'TL', math.sqrt(v['DX']**2 + v['DY']**2 + v['DZ']**2),
                       'space diagonal')
        # apparent angles
        if g('DX') is not None and v.get('DX', 0) > EPS:
            if g('DZ') is not None:
                ch |= _set(v, 'AL', deg(math.atan2(v['DZ'], v['DX'])), 'atan(Δz/Δx)')
            if g('DY') is not None:
                ch |= _set(v, 'BE', deg(math.atan2(v['DY'], v['DX'])), 'atan(Δy/Δx)')
        if g('AL') is not None and g('DX') is not None:
            ch |= _set(v, 'DZ', v['DX'] * math.tan(rad(v['AL'])), 'Δx·tanα')
        if g('BE') is not None and g('DX') is not None:
            ch |= _set(v, 'DY', v['DX'] * math.tan(rad(v['BE'])), 'Δx·tanβ')
        if g('AL') is not None and g('LFV') is not None:
            ch |= _set(v, 'DZ', v['LFV'] * math.sin(rad(v['AL'])), "a'b'·sinα")
            ch |= _set(v, 'DX', v['LFV'] * math.cos(rad(v['AL'])), "a'b'·cosα")
        if g('BE') is not None and g('LTV') is not None:
            ch |= _set(v, 'DY', v['LTV'] * math.sin(rad(v['BE'])), 'ab·sinβ')
            ch |= _set(v, 'DX', v['LTV'] * math.cos(rad(v['BE'])), 'ab·cosβ')
        # end positions <-> deltas
        for (e0, e1, d) in (('ZA', 'ZB', 'DZ'), ('YB', 'YA', 'DY')):
            a, b, dd = g(e0), g(e1), g(d)
            if a is not None and b is not None:
                ch |= _set(v, d, abs(b - a), '|%s−%s|' % (e1, e0))
            elif dd is not None and a is not None and b is None:
                ch |= _set(v, e1, a + dd, '%s+%s' % (e0, d))
            elif dd is not None and b is not None and a is None:
                ch |= _set(v, e0, max(b - dd, 0.0) if b - dd > -1e-6 else b + dd,
                           '%s−%s' % (e1, d))
        if not ch:
            break
    # defaults for a drawable figure when only deltas are fixed
    assumed = []
    if v.get('DZ') is not None and v.get('ZA') is None and v.get('ZB') is None:
        v['ZA'] = 0.0
        v['ZB'] = v['DZ']
        assumed.append('A taken on the HP (height not given)')
    if v.get('DY') is not None and v.get('YB') is None and v.get('YA') is None:
        v['YB'] = 0.0
        v['YA'] = v['DY']
        assumed.append('B taken in the VP (depth not given)')
    # last resolution pass after defaults
    for (e0, e1, d) in (('ZA', 'ZB', 'DZ'), ('YB', 'YA', 'DY')):
        if v.get(e0) is not None and v.get(d) is not None and v.get(e1) is None:
            v[e1] = v[e0] + v[d]
        if v.get(e1) is not None and v.get(d) is not None and v.get(e0) is None:
            r = v[e1] - v[d]
            v[e0] = r if r > -1e-6 else v[e1] + v[d]
    missing = [k for k in KEYS if v.get(k) is None]
    if missing:
        raise Underdetermined(
            'cannot determine: %s — the question needs to supply more data '
            '(have: %s)' % (', '.join(missing),
                            ', '.join(k for k in KEYS if v.get(k) is not None)))
    if math.sin(rad(v['TH']))**2 + math.sin(rad(v['PH']))**2 > 1.0 + 1e-9:
        raise Inconsistent('sin²θ + sin²φ > 1 — no such line exists')
    v['_assumed'] = assumed
    return v


# --------------------------------------------------------------- the drawing
def render(v, out_svg, qtext='', module='QUESTION'):
    TL, TH, PH = v['TL'], v['TH'], v['PH']
    DX, DY, DZ = v['DX'], v['DY'], v['DZ']
    LFV, LTV = v['LFV'], v['LTV']
    ZA, ZB, YA, YB = v['ZA'], v['ZB'], v['YA'], v['YB']
    sgnZ = 1.0 if ZB >= ZA else -1.0        # does the FV construction rise?
    sgnY = 1.0 if YA >= YB else -1.0        # does the TV construction rise?

    # trace parameters along A->B (t=0 at A, 1 at B)
    tH = None if abs(ZB - ZA) < EPS else ZA / (ZA - ZB)
    tV = None if abs(YB - YA) < EPS else YA / (YA - YB)

    def at(t):
        return (t * DX, YA + t * (YB - YA), ZA + t * (ZB - ZA))

    # ---- fit: collect true-mm extents, choose scale + origin
    xs = [0.0, DX, TL * math.cos(rad(TH)), TL * math.cos(rad(PH))]
    if tH is not None:
        xs.append(tH * DX)
    if tV is not None:
        xs.append(tV * DX)
    zmax = max(ZA, ZB)
    ymax = max(YA, YB)
    S = 1.0
    span = max(xs) - min(xs)
    while S * span > 180.0 or S * (zmax + ymax) > 190.0:
        S *= 0.75
    XF = 40.0 - S * min(xs)
    YXY = 52.0 + S * zmax
    if YXY + S * ymax > 262.0:
        YXY = 262.0 - S * ymax

    def up(x, z):
        return (XF + S * x, YXY - S * z)

    def dn(x, y):
        return (XF + S * x, YXY + S * y)

    ap, bp = up(0, ZA), up(DX, ZB)
    a, b = dn(0, YA), dn(DX, YB)
    b1p = (ap[0] + S * TL * math.cos(rad(TH)), ap[1] - sgnZ * S * DZ)
    b1 = (a[0] + S * TL * math.cos(rad(PH)), a[1] - sgnY * S * DY)
    M = (b1p[0], ap[1])          # foot of the θ-triangle at the level of a′

    fmt = lambda x: ('%.2f' % x).rstrip('0').rstrip('.')
    sub = qtext or ('Line AB, TL = %s, %s° to the HP and %s° to the VP.' %
                    (fmt(TL), fmt(TH), fmt(PH)))
    sh = Sheet(title='PROJECTIONS OF A STRAIGHT LINE — with traces',
               sub=sub + '  First-angle projection, scale %s'
                   % ('1:1' if abs(S - 1) < EPS else '%.2g:1' % S),
               module=module, ref='egplate / qgen line')
    sh.frame()
    sh.xyline(YXY, x1=215.0)

    # loci of b' and b
    if DZ > EPS:
        sh.line((ap[0] - 11, bp[1]), (max(bp[0], b1p[0]) + 12, bp[1]), 'consd')
        sh.txt(ap[0] - 12.5, bp[1] + 0.9, "n′", 2.6, 'end', '#666')
    if abs(bp[1] - (YXY - S * ZA)) > 0.5 and ZA > EPS:
        sh.line((ap[0] - 11, ap[1]), (bp[0] + 12, ap[1]), 'consd')
    if YB > EPS:
        sh.line((a[0] - 11, b[1]), (max(b[0], b1[0]) + 12, b[1]), 'consd')
    if YA > EPS:
        sh.line((a[0] - 11, a[1]), (b1[0] + 12, a[1]), 'consd')

    # TL construction lines + angle dims
    sh.line(ap, b1p, 'cons')
    sh.line(b1p, M, 'cons')
    sh.line(a, b1, 'cons')
    if TH > 2:
        sh.dim_ang(ap, 14.0, -sgnZ * TH, 0.0, '%s°' % fmt(TH), 5.0)
    if PH > 2:
        sh.dim_ang(a, 16.0, -sgnY * PH, 0.0, '%s°' % fmt(PH), 5.5)
    mid1 = ((ap[0] + b1p[0]) / 2, (ap[1] + b1p[1]) / 2)
    mid2 = ((a[0] + b1[0]) / 2, (a[1] + b1[1]) / 2)
    sh.txt(mid1[0] + 3.5, mid1[1] + 3.2, fmt(TL), 2.6, 'middle', RED)
    sh.txt(mid2[0] + 3.0, mid2[1] + 3.4, fmt(TL), 2.6, 'middle', RED)

    # swing arc centre a, radius ab, from b1-direction to b-direction (exact sweep + padding)
    a1d = deg(math.atan2(b1[1] - a[1], b1[0] - a[0]))
    a2d = deg(math.atan2(b[1] - a[1], b[0] - a[0]))
    # normalize and choose the shorter sweep direction
    diff = (a2d - a1d + 360.0) % 360.0
    if diff > 180.0:
        a1d, a2d = a2d, a1d
        diff = (a2d - a1d + 360.0) % 360.0
    # add 8° padding on each side for visual clarity (textbook style)
    a1d -= 8.0
    a2d += 8.0
    diff += 16.0
    if diff > 1.0:
        sh.arcp(a, S * LTV, a1d, a2d, 'cons', mark=True)
        sh.txt(a[0] + S * LTV * 0.72 + 2, a[1] - S * LTV * 0.35,
               'R = %s' % fmt(LTV), 2.4, 'start', ORANGE)

    # final views + projectors
    sh.line(ap, bp, 'outline')
    sh.line(a, b, 'outline')
    sh.line(ap, a, 'proj', mark=False)
    sh.line(bp, b, 'proj', mark=False)

    sh.txt((ap[0] + bp[0]) / 2 - 9, (ap[1] + bp[1]) / 2 - 2,
           "a′b′ = %.2f" % LFV, 2.7, 'end', RED)
    sh.txt((a[0] + b[0]) / 2 - 8, (a[1] + b[1]) / 2 + 4,
           'ab = %.2f' % LTV, 2.7, 'end', RED)

    # end-position dimensions (whichever are non-zero)
    if ZB > EPS:
        sh.dim_v(YXY, bp[1], bp[0] + 18.0, fmt(ZB), ext=((bp[0], bp[1]),))
    if ZA > EPS:
        sh.dim_v(YXY, ap[1], ap[0] - 12.0, fmt(ZA), ext=((ap[0], ap[1]),), right=False)
    if YA > EPS:
        sh.dim_v(YXY, a[1], a[0] - 12.0, fmt(YA), ext=((a[0], a[1]),), right=False)
    if YB > EPS:
        sh.dim_v(YXY, b[1], b[0] + 18.0, fmt(YB), ext=((b[0], b[1]),))

    # ---- traces
    trace_notes = []
    if tH is None:
        trace_notes.append('Line is parallel to the HP — it has NO horizontal trace.')
        HT = None
    else:
        x, y, _ = at(tH)
        HT = dn(x, y)
        if abs(tH) < 1e-6:
            sh.label(a, 'a, HT', prefer=((-1, 1),), col='#111', italic=False)
            trace_notes.append('A is on the HP, so HT coincides with a (h′ ≡ a′).')
        else:
            if tH < 0 or tH > 1:
                sh.line(a if tH < 0 else b, HT, 'consd')
                sh.line(ap if tH < 0 else bp, (HT[0], YXY), 'consd')
            sh.label(HT, 'HT', prefer=((-1, 1),), col='#111', italic=False)
            sh.label((HT[0], YXY), "h′", prefer=((-1, -1),), col=RED, italic=False, size=2.6)
            trace_notes.append('HT: produce the FV to meet XY in h′; the projector '
                               'through h′ meets the TV (produced) in HT.')
        sh.dot(HT, 1.0, RED)
    if tV is None:
        trace_notes.append('Line is parallel to the VP — it has NO vertical trace.')
        VT = None
    else:
        x, _, z = at(tV)
        VT = up(x, z)
        if abs(tV - 1) < 1e-6:
            sh.label(bp, "b′, VT", prefer=((1, -1),), col='#111', italic=False)
            sh.label(b, 'b, v', prefer=((-1, 1),), col='#111', italic=False)
            trace_notes.append('B is in the VP, so VT coincides with b′ (v ≡ b).')
        else:
            if tV < 0 or tV > 1:
                sh.line(ap if tV < 0 else bp, VT, 'consd')
                sh.line(a if tV < 0 else b, (VT[0], YXY), 'consd')
            sh.label(VT, 'VT', prefer=((1, -1),), col='#111', italic=False)
            sh.label((VT[0], YXY), 'v', prefer=((1, 1),), col=RED, italic=False, size=2.6)
            trace_notes.append('VT: produce the TV to meet XY in v; the projector '
                               'through v meets the FV (produced) in VT.')
        sh.dot(VT, 1.0, RED)

    # remaining labels
    if abs(ZA) < EPS:
        pass  # a' on XY
    sh.label(ap, "a′", prefer=((-1, -1),))
    if not (VT is not None and abs(tV - 1) < 1e-6):
        sh.label(bp, "b′", prefer=((1, -1),))
        sh.label(b, 'b', prefer=((1, 1),))
    if not (HT is not None and abs(tH) < 1e-6):
        sh.label(a, 'a', prefer=((-1, 1),))
    sh.label(b1p, "b₁′", prefer=((1, -1),))
    sh.label(b1, "b₁", prefer=((1, 1),))
    sh.label(M, 'm', prefer=((1, 1),), size=2.4, col=ORANGE, italic=False)

    # ------------------------------------------------------------- checks
    sh.check('TL from the three deltas', math.sqrt(DX**2 + DY**2 + DZ**2), TL, 0.02, 'mm')
    sh.check('θ = asin(Δz/TL)', deg(math.asin(min(1, DZ / TL))), TH, 0.02, '°')
    sh.check('φ = asin(Δy/TL)', deg(math.asin(min(1, DY / TL))), PH, 0.02, '°')
    sh.check("a′b′ = √(Δx²+Δz²)", math.hypot(DX, DZ), LFV, 0.02, 'mm')
    sh.check('ab = √(Δx²+Δy²)', math.hypot(DX, DY), LTV, 0.02, 'mm')
    sh.check("a′m = ab (45°-triangle leg)", d2(ap, M) / S, LTV, 0.05, 'mm')
    sh.check('sin²θ + sin²φ ≤ 1',
             math.sin(rad(TH))**2 + math.sin(rad(PH))**2, min(
                 math.sin(rad(TH))**2 + math.sin(rad(PH))**2, 1.0), 0.001, '')
    if tH is not None:
        sh.check('HT lies on the HP (z)', at(tH)[2], 0.0, 0.01, 'mm')
    if tV is not None:
        sh.check('VT lies in the VP (y)', at(tV)[1], 0.0, 0.01, 'mm')
    sh.check("b, b′ on one projector", bp[0] - b[0], 0.0, 0.001, 'mm')

    # ------------------------------------------------------- right column
    steps = [
        '1.  Mark a′ (%s above XY) and a (%s below XY).' % (fmt(ZA), fmt(YA)),
        '2.  From a′ set out a′b₁′ = %s at θ = %s°: it fixes the' % (fmt(TL), fmt(TH)),
        '     locus n′ of b′ and the TOP-view length a′m = %s.' % fmt(LTV),
        '3.  From a set out ab₁ = %s at φ = %s°: it fixes the' % (fmt(TL), fmt(PH)),
        '     locus of b and the FRONT-view length %s.' % fmt(LFV),
        '4.  Arc, centre a, radius %s, cuts the locus of b in b.' % fmt(LTV),
        '5.  The projector through b meets the locus n′ in b′.',
        '6.  Join a′b′ and ab — the required projections.',
    ] + trace_notes + (['Assumed: ' + '; '.join(v['_assumed'])] if v.get('_assumed') else [])
    sh.notes(224, 38.0, steps, title='CONSTRUCTION (rotating-line method)')

    BY = 104.0
    sh.el('<rect x="224" y="%s" width="182" height="40" rx="1.5" '
          'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
    sh.mark_box(224, BY, 406, BY + 40)
    sh.txt(228, BY + 6.6, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
    sh.txt(228, BY + 14.0, 'True length TL = %.2f    θ (HP) = %.2f°    φ (VP) = %.2f°'
           % (TL, TH, PH), 2.8, 'start', '#111', mark=False)
    sh.txt(228, BY + 21.2, 'Front view a′b′ = %.2f mm      Top view ab = %.2f mm'
           % (LFV, LTV), 2.8, 'start', '#111', mark=False)
    sh.txt(228, BY + 28.4, 'Apparent angles  α = %.2f°   β = %.2f°'
           % (v['AL'], v['BE']), 2.65, 'start', '#444', mark=False)
    sh.txt(228, BY + 35.0,
           'HT: %s    VT: %s' % ('—' if tH is None else 't=%.2f on AB' % tH,
                                 '—' if tV is None else 't=%.2f on AB' % tV),
           2.65, 'start', '#444', mark=False)

    sh.checks_box(224, 152.0, 118)
    from draw import LEGEND
    sh.legend(348, 152.0, LEGEND, 58)
    sh.save(out_svg)
    return v
