# -*- coding: utf-8 -*-
"""MODULE 2 -- Projections of solids.

A pentagonal pyramid, base edge 40, height 60, rests on a CORNER of its base so
that the slant edge containing that corner makes 60 deg with the HP and
30 deg with the VP.  Draw its projections.
"""
import math, os
from core import (Sheet, rad, deg, BLUE, RED, ORANGE, rotY, rotZ, mv, vsub,
                  vlen, vunit, solve_scalar, roots_or_touch, inclination_HP,
                  inclination_VP, d2)
from solids import pyramid, R_from_edge
from draw import view, label_named, LEGEND, centre_line
from layout import stage_frames

OUT = os.path.dirname(os.path.abspath(__file__))
N, EDGE, H = 5, 40.0, 60.0
A_HP, A_VP = 60.0, 30.0

R = R_from_edge(N, EDGE)                       # 34.0260
SL = math.hypot(R, H)                          # 68.9766  true slant-edge length

# --------------------------------------------------------------- STAGE I
S1 = pyramid(N, edge=EDGE, h=H, phase=180.0)   # corner 'a' at (-R, 0, 0)

# --------------------------------------------------------------- STAGE II
u0 = S1.edge_dir('a', 'o')
roots = solve_scalar(lambda t: inclination_HP(mv(rotY(t), u0)) - A_HP, -180.0, 180.0)
cands = []
for t in roots:
    s = S1.transform(rotY(t)).drop_to_HP()
    za = s.pt('a')[2]
    others = [p[2] for i, p in enumerate(s.V) if i != s.vi('a')]
    if za < 1e-6 and min(others) > 0.5:        # corner 'a' is the ONLY contact
        cands.append((abs(t), t, s))
cands.sort()
TILT, S2 = cands[0][1], cands[0][2]

# -------------------------------------------------------------- STAGE III
u2 = S2.edge_dir('a', 'o')
proots, DEGEN = roots_or_touch(
    lambda t: inclination_VP(mv(rotZ(t), u2)) - A_VP, 0.0, 360.0)
proots.sort(key=lambda t: abs(((t + 180.0) % 360.0) - 180.0))
SPIN = proots[0]
S3 = S2.transform(rotZ(SPIN))

STG = [S1, S2, S3]
CTR = [tuple(sum(s.V[s.vi(c)][k] for c in 'abcde') / 5.0 for k in range(3))
       for s in STG]                            # base centre of each stage

YXY = 122.0
FV, TV, CX = stage_frames(STG, YXY, 16.0, 404.0, gap_below=13.0,
                          extra=[[c] for c in CTR])

sh = Sheet(title='PROJECTIONS OF SOLIDS  —  pentagonal pyramid resting on a base corner',
           sub='Base edge 40, height 60.  Slant edge through the resting corner: '
               '60° to the HP and 30° to the VP.   First-angle projection, scale 1:1',
           module='MODULE 2', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

CAPS = [('I', ['Pyramid on its base, axis ⊥ HP.',
               'Slant edge o–a is set parallel to the VP,',
               'so a′o′ shows its TRUE LENGTH 68.98.']),
        ('II', ['Tilt about a horizontal axis through a by %.2f° until' % abs(TILT),
                'a′o′ makes 60° with XY.  Only corner a now touches the HP.',
                'The top view is redrawn from this front view.']),
        ('III', ['Turn the STAGE II top view about the vertical axis so that',
                 'o–a makes 30° with the VP.  Heights are carried across',
                 'unchanged from stage II — that is the whole trick.'])]

for k, sol in enumerate(STG):
    fv, tv = FV[k], TV[k]
    # --- centre line / axis
    centre_line(sh, fv(CTR[k]), fv(sol.pt('o')), 5.0)
    centre_line(sh, tv(CTR[k]), tv(sol.pt('o')), 5.0)
    # --- projectors FV <-> TV
    for p in sol.V:
        sh.line(fv(p), tv(p), 'proj', mark=False)
    # --- the views
    view(sh, sol, fv)
    view(sh, sol, tv)
    # --- the named slant edge, drawn last so nothing paints over it
    sh.line(fv(sol.pt('a')), fv(sol.pt('o')), 'rest')
    sh.line(tv(sol.pt('a')), tv(sol.pt('o')), 'rest')
    label_named(sh, sol, fv)
    label_named(sh, sol, tv)
    sh.stage_cap(CX[k], 36, CAPS[k][0], CAPS[k][1])

# ---------------------------------------------------- stage I dimensions
fv, tv, sol = FV[0], TV[0], STG[0]
sh.dim_v(YXY, fv(sol.pt('o'))[1], fv(sol.pt('o'))[0] - 30.0, '60  (axis)',
         ext=((fv(sol.pt('o'))[0], fv(sol.pt('o'))[1]),), right=False)
pa, pb = tv(sol.pt('a')), tv(sol.pt('b'))
sh.dim_al(pa, pb, -8.0, '40')

# --------------------------------------------------- stage II  60° to HP
fv, sol = FV[1], STG[1]
ap, op = fv(sol.pt('a')), fv(sol.pt('o'))
left = op[0] < ap[0]                       # put the reference ray on the side
ref = -1.0 if left else 1.0                # the edge actually leans towards
sh.line(ap, (ap[0] + ref * 32.0, ap[1]), 'consd')
ang = deg(math.atan2(op[1] - ap[1], op[0] - ap[0]))
a0 = 180.0 if left else 0.0
if left and ang < 0: ang += 360.0
sh.dim_ang(ap, 24.0, a0, ang, '60°', 6.2)
sh.dim_al(ap, op, -10.0, 'TL 68.98')

# carry the heights across from stage II  (drawn before the auxiliary triangle
# so that the free-space search sees them)
for nm in 'abcdeo':
    y = FV[1](STG[1].pt(nm))[1]
    sh.line((FV[1](STG[1].pt(nm))[0], y), (FV[2](STG[2].pt(nm))[0], y), 'proj', mark=False)

# ---------------- stage III  true-angle-with-VP triangle, built ON the FV
# Textbook construction: use the front view a′o′ as the base, set off Δy (the
# difference of distances from the VP) perpendicular at o′, and join back to
# a′.  The hypotenuse comes out as the true length and the angle at a′ is φ.
BY = 208.0
sh.mark_box(10.0, BY - 4.0, 410.0, 292.0)      # reserve the annotation band

sol = STG[2]
a3, o3 = sol.pt('a'), sol.pt('o')
LFV3 = abs(a3[2] - o3[2])            # front-view length of o′a′
DY3 = abs(a3[1] - o3[1])             # difference of distances from the VP
p0, p1 = FV[2](a3), FV[2](o3)

def _side_ok(sg):
    x1, x2 = p1[0], p1[0] + sg * (DY3 + 15.0)
    return sh.box_free(min(x1, x2), p1[1] - 10.0, max(x1, x2), p1[1] + 8.0, 0.5)

SG = 1.0 if _side_ok(1.0) else (-1.0 if _side_ok(-1.0) else 1.0)
p2 = (p1[0] + SG * DY3, p1[1])
sh.line(p1, p2, 'cons')
sh.line(p0, p2, 'cons')
a2 = deg(math.atan2(p2[1] - p0[1], p2[0] - p0[0]))
sh.dim_ang(p0, 26.0, min(-90.0, a2), max(-90.0, a2), 'φ = %.2f°' % A_VP, 6.6)
sh.dim_h(min(p1[0], p2[0]), max(p1[0], p2[0]), p1[1] - 7.0, 'Δy = %.2f' % DY3)
sh.txt(p2[0] + SG * 3.0, (p0[1] + p2[1]) / 2 - 3.0, 'TL = %.2f' % SL, 2.5,
       'start' if SG > 0 else 'end', RED)
sh.txt(p2[0] + SG * 3.0, (p0[1] + p2[1]) / 2 + 0.6, 'so φ = 30° ✓', 2.4,
       'start' if SG > 0 else 'end', '#666')

# ------------------------------------------------------------- checks
sh.check('slant edge true length', vlen(vsub(S3.pt('o'), S3.pt('a'))), SL, 0.01, 'mm')
sh.check('slant edge o–a : angle with HP',
         inclination_HP(S3.edge_dir('a', 'o')), 60.0, 0.01, '°')
sh.check('slant edge o–a : angle with VP',
         inclination_VP(S3.edge_dir('a', 'o')), 30.0, 0.01, '°')
sh.check('resting corner a on the HP', S3.pt('a')[2], 0.0, 0.005, 'mm')
sh.check('next lowest vertex (must be > 0)',
         min(p[2] for i, p in enumerate(S3.V) if i != S3.vi('a')), 20.0, 20.0, 'mm')
sh.check('base edge ab', vlen(vsub(S3.pt('b'), S3.pt('a'))), 40.0, 0.01, 'mm')
sh.check('axis length', vlen(vsub(S3.pt('o'), CTR[2])), 60.0, 0.01, 'mm')

sh.notes(16, BY, [
    'Slant edge  ℓ = √(R² + h²) = √(34.026² + 60²) = %.2f' % SL,
    'Standing on its base the slant edge is already %.2f° to the HP, so the'
    % deg(math.atan2(H, R)),
    'pyramid must be tilted %.2f° for a to become the only point on the HP.' % abs(TILT),
    '',
    'NOTE ON THIS QUESTION:  60° + 30° = 90° exactly.  A line can satisfy',
    'θ + φ = 90° only if it is parallel to the profile plane, so o–a comes out',
    'perpendicular to XY in BOTH views.  That is not a drawing error — it is the',
    'unique solution, and the true-angle triangle at stage III proves φ = 30°.',
], title='CONSTRUCTION LOGIC')

sh.checks_box(186, BY, 108)
sh.legend(300, BY, LEGEND, 104)

sh.save(os.path.join(OUT, '..', 'plates', 'M2_pentagonal_pyramid.svg'))
print('R %.4f  slant %.4f  tilt %.4f  spin %.4f' % (R, SL, TILT, SPIN))
print('roots HP', ['%.3f' % r for r in roots])
print('a z', S3.pt('a')[2], 'min other',
      min(p[2] for i, p in enumerate(S3.V) if i != S3.vi('a')))
print('angles', inclination_HP(S3.edge_dir('a', 'o')), inclination_VP(S3.edge_dir('a', 'o')))
