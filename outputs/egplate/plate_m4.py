# -*- coding: utf-8 -*-
"""MODULE 4 -- Development of surfaces.

A pentagonal pyramid, side of base 30, axis 75, rests on its base on the HP
with one base edge inclined 30 deg to the VP.  It is cut by a section plane
perpendicular to the VP at 40 deg to the HP passing through the middle of the
axis.  Draw the development of the bottom portion of the pyramid.
"""
import math, os
from core import (Sheet, rad, deg, BLUE, RED, ORANGE, rotZ, mv, vsub, vadd,
                  vmul, vlen, vunit, vdot, d2, extend)
from solids import (pyramid, R_from_edge, spin_for_angle_to_VP, Plane, cut,
                    true_shape)
from draw import view, label_named, LEGEND, centre_line
from layout import stage_frames

OUT = os.path.dirname(os.path.abspath(__file__))
N, EDGE, H = 5, 30.0, 75.0
TO_VP, TO_HP = 30.0, 40.0

R = R_from_edge(N, EDGE)                       # 25.5195
L = math.hypot(R, H)                           # 79.2228  true slant edge
DTH = 2.0 * math.asin(EDGE / (2.0 * L))        # developed angle per sector
FAN = N * deg(DTH)                             # 109.14 deg

S0 = pyramid(N, edge=EDGE, h=H, phase=-90.0)
M, _, SPIN = spin_for_angle_to_VP(S0, 'a', 'b', TO_VP)
S = S0.transform(M)                            # edge ab now 30 deg to the VP

MID = (0.0, 0.0, H / 2.0)
PL = Plane.perp_VP(TO_HP, MID, sign=+1.0)
LOW, SEC = cut(S, PL, 'below')

# cut point on each slant edge: parameter t along o->corner, true dist = t*L
CUTP = {}
o = S.pt('o')
for nm in 'abcde':
    v = S.pt(nm)
    so, sv = PL.side(o), PL.side(v)
    t = so / (so - sv)
    CUTP[nm] = (tuple(o[i] + t * (v[i] - o[i]) for i in range(3)), t * L)

# ------------------------------------------------------------------ sheet
YXY = 122.0
FV, TV, CX = stage_frames([S], YXY, 16.0, 156.0, gap_below=13.0)
fv, tv = FV[0], TV[0]

sh = Sheet(title='DEVELOPMENT OF SURFACES  —  bottom portion of a cut pentagonal pyramid',
           sub='Pentagonal pyramid, base edge 30, axis 75, on its base on the HP, one base '
               'edge 30° to the VP.  Cut by a plane ⊥ VP at 40° to the HP through the middle '
               'of the axis.   First-angle projection, scale 1:1',
           module='MODULE 4', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY, x1=196.0)

# ------------------------------------------------------ FV + TV, sectioned
centre_line(sh, fv((0, 0, 0)), fv(o), 5.0)
for nm in 'abcde':
    sh.line(fv(o), fv(S.pt(nm)), 'gen', mark=False)
    sh.line(tv(o), tv(S.pt(nm)), 'gen', mark=False)
view(sh, S, fv)

# V.T. in the FV
W3 = (math.cos(rad(TO_HP)), 0.0, -math.sin(rad(TO_HP)))
vt0, vt1 = fv(vsub(MID, vmul(W3, 34.0))), fv(vadd(MID, vmul(W3, 34.0)))
sh.line(vt0, vt1, 'cut')
sh.txt(vt0[0] - 1.6, vt0[1] - 1.8, 'V.T.', 2.8, 'end', '#7d3c98', weight='bold')
sh.line((fv(MID)[0] - 26.0, fv(MID)[1]), (fv(MID)[0] + 12.0, fv(MID)[1]), 'consd')
sh.dim_ang(fv(MID), 18.0, 180.0 - TO_HP, 180.0, '40°', 5.8)

# sectional TV: the retained piece + hatched section
view(sh, LOW, tv)
secp = [tv(p) for p in SEC]
sh.hatch(secp, 45.0, 2.4)
sh.poly(secp, 'outline', close=True)

# base edge ab at 30 deg to XY, shown in the TV
pa, pb = tv(S.pt('a')), tv(S.pt('b'))
ref = extend(pb, pa, 16.0)
sh.line(pa, ref, 'consd')
sh.line(pa, (pa[0] - 26.0, pa[1]), 'consd')
bang = deg(math.atan2(ref[1] - pa[1], ref[0] - pa[0]))
if bang < 0: bang += 360.0                     # keep the sweep on the short side
sh.dim_ang(pa, 15.0, min(bang, 180.0), max(bang, 180.0), '30°', 5.4)

label_named(sh, S, fv)
label_named(sh, S, tv)
for i, nm in enumerate('abcde'):
    X = CUTP[nm][0]
    sh.label(fv(X), '%d′' % (i + 1), size=2.4, col='#7d3c98', italic=False)
    sh.label(tv(X), '%d' % (i + 1), size=2.4, col='#7d3c98', italic=False)

sh.dim_v(YXY, fv(o)[1], fv(o)[0] - R - 14.0, '75',
         ext=((fv(o)[0], fv(o)[1]),), right=False)
sh.dim_al(pa, pb, -8.0, '30')

# ------------------------------------------------------------ DEVELOPMENT
# Fan about the apex O: radius = TRUE slant edge L (every slant edge of a right
# regular pyramid has the same true length), chord = base edge 30.  The cut
# points go on each generator at their TRUE distance from the apex, t.L.
OD = (312.0, 132.0)
A0 = -90.0 - FAN / 2.0                          # fan opens straight up
SEQ = 'abcdea'                                  # split open along edge o-a

devB, devC = [], []                             # base points, cut points
for i, nm in enumerate(SEQ):
    a = rad(A0 + i * deg(DTH))
    u = (math.cos(a), math.sin(a))
    devB.append((OD[0] + L * u[0], OD[1] + L * u[1]))
    devC.append((OD[0] + CUTP[nm][1] * u[0], OD[1] + CUTP[nm][1] * u[1]))

# full fan, construction: rays + base arc
for i in range(N + 1):
    sh.line(OD, devB[i], 'gen', mark=False)
sh.arcp(OD, L, A0, A0 + FAN, 'cons', mark=True)

# the DEVELOPMENT OF THE BOTTOM PORTION -- the required outline
for i in range(N):                              # base chords
    sh.line(devB[i], devB[i + 1], 'outline')
for i in range(N + 1):                          # generator runs cut..base
    sh.line(devC[i], devB[i], 'outline')
sh.poly(devC, 'rest')                           # the developed cut line

# labels
sh.label(OD, 'O', prefer=((0, -1),), col='#111', italic=False)
DEVN = ['A', 'B', 'C', 'D', 'E', 'A']
for i in range(N + 1):
    sh.label(devB[i], DEVN[i], prefer=((0, 1),), col='#111', italic=False)
    sh.label(devC[i], '%d' % ((i % N) + 1), size=2.4, col='#7d3c98', italic=False)

# dimensions on the development
sh.dim_al(OD, devB[0], 9.0, 'L = %.2f' % L, flip=True)   # outside the fan
sh.dim_al(devB[2], devB[3], -8.0, '30')
sh.dim_ang(OD, 40.0, A0 + FAN - deg(DTH), A0 + FAN, 'Δθ = %.2f°' % deg(DTH), 8.0)
sh.txt(OD[0], 40.0, 'DEVELOPMENT  (bottom portion)', 3.2, 'middle', '#111',
       weight='bold')
sh.txt(OD[0], 44.4, 'fan radius L, sector angle 5 × Δθ = %.2f°' % FAN, 2.5,
       'middle', '#666')

# transfer projectors: cut point in FV --> its developed position (2 samples)
sh.line(fv(CUTP['a'][0]), devC[0], 'proj', mark=False)
sh.line(fv(CUTP['c'][0]), devC[2], 'proj', mark=False)

# ------------------------------------------------------------------ checks
per3d = sum(vlen(vsub(SEC[(i + 1) % len(SEC)], SEC[i])) for i in range(len(SEC)))
perdev = sum(d2(devC[i], devC[i + 1]) for i in range(N))
sh.check('true slant edge  L = √(R²+h²)', L, math.hypot(R, H), 0.01, 'mm')
sh.check('developed chord = base edge', d2(devB[0], devB[1]), 30.0, 0.01, 'mm')
sh.check('sector angle  Δθ = 2·asin(e/2L)', deg(DTH), 21.8285, 0.01, '°')
sh.check('base edge ab: angle with the VP',
         deg(math.asin(abs(vunit(vsub(S.pt('b'), S.pt('a')))[1]))), 30.0, 0.01, '°')
sh.check('plane through the middle of the axis', PL.side(MID), 0.0, 1e-6, 'mm')
sh.check('all 5 slant edges are cut',
         sum(1 for nm in 'abcde' if 0.0 < CUTP[nm][1] / L < 1.0), 5, 0.5, '')
sh.check('cut line: developed = true length', perdev, per3d, 0.05, 'mm')
sh.check('section has 5 corners', len(SEC), 5, 0.5, '')

BY = 236.0
sh.el('<rect x="14" y="%s" width="168" height="48" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 182, BY + 48)
sh.txt(18, BY + 6.6, 'ANSWER  —  development of the bottom portion', 3.0,
       'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY + 13.4, 'Fan about O:  radius L = %.2f,  5 sectors of %.2f° '
       '(total %.2f°).' % (L, deg(DTH), FAN), 2.65, 'start', '#111', mark=False)
sh.txt(18, BY + 19.6, 'True distances of the cut points from the apex, set off '
       'along each generator:', 2.6, 'start', '#111', mark=False)
sh.txt(24, BY + 25.8, 'O–1 (on OA) = %.2f      O–2 (OB) = %.2f      O–3 (OC) = %.2f'
       % (CUTP['a'][1], CUTP['b'][1], CUTP['c'][1]), 2.6, 'start', '#333', mark=False)
sh.txt(24, BY + 31.6, 'O–4 (OD) = %.2f      O–5 (OE) = %.2f'
       % (CUTP['d'][1], CUTP['e'][1]), 2.6, 'start', '#333', mark=False)
sh.txt(18, BY + 38.4, 'Join A–B–C–D–E–A along the base and 1–2–3–4–5–1 along the '
       'cut: length of the cut line = %.2f mm.' % perdev, 2.6, 'start', '#111',
       mark=False)

sh.notes(190, BY + 3.0, [
    'Every slant edge of a right regular pyramid has the same true length L, so',
    'the whole lateral surface unrolls into a fan of radius L about the apex.',
    'The V.T. cuts the five slant edges at 1′…5′ in the FV; their TRUE distances',
    'from o′ are t·L (t read off along each edge), and those distances are',
    'stepped off along the corresponding generators of the fan.',
    'The cut line is straight within each face, kinked at the generators.',
], title='CONSTRUCTION LOGIC')

sh.checks_box(302, BY - 20.0, 106)
sh.legend(190, BY + 27.0, LEGEND, 100)

sh.save(os.path.join(OUT, '..', 'plates', 'M4_pyramid_development.svg'))
print('L %.4f dth %.4f fan %.4f spin %.1f' % (L, deg(DTH), FAN, SPIN))
print('cuts', {nm: round(CUTP[nm][1], 3) for nm in 'abcde'})
print('per3d %.4f perdev %.4f' % (per3d, perdev))
