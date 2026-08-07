# -*- coding: utf-8 -*-
"""MODULE 3 -- Section of solids.

A cylinder 30 dia, 80 long lies on the HP with its axis parallel to the HP and
inclined 30 deg to the VP.  It is cut by a section plane perpendicular to the
VP, inclined 40 deg to the HP, passing through the mid-point of the axis.
Draw the front view, the sectional top view and the true shape of the section.
"""
import math, os
from core import (Sheet, rad, deg, BLUE, RED, ORANGE, rotY, rotZ, mv, vsub,
                  vadd, vmul, vlen, vunit, vdot, polyarea, d2, extend,
                  inclination_HP, inclination_VP)
from solids import cylinder, Plane, cut, true_shape, extents
from draw import view, LEGEND, centre_line
from layout import stage_frames

OUT = os.path.dirname(os.path.abspath(__file__))
D, L = 30.0, 80.0
TO_VP, TO_HP = 30.0, 40.0
NS, NG = 180, 8                    # tessellation, number of labelled generators

C = cylinder(D, L, N=NS)
S1 = C                                             # axis perpendicular to HP
S2 = C.transform(rotY(90.0)).drop_to_HP()          # lying, axis ∥ HP and ∥ VP
S3 = S2.transform(rotZ(TO_VP)).drop_to_HP()        # plan turned 30° to the VP


def axis_of(s):
    b = tuple(sum(s.V[k][i] for k in range(NS)) / NS for i in range(3))
    t = tuple(sum(s.V[NS + k][i] for k in range(NS)) / NS for i in range(3))
    return b, t


AX = [axis_of(s) for s in (S1, S2, S3)]
MID = tuple((AX[2][0][i] + AX[2][1][i]) / 2.0 for i in range(3))
UAX = vunit(vsub(AX[2][1], AX[2][0]))

PL = Plane.perp_VP(TO_HP, MID, sign=+1.0)          # V.T. falls to the right
LOW, SEC = cut(S3, PL, 'below')                    # the retained bottom piece
TS = true_shape(SEC, PL)
MAJ, MINOR, _ = extents(TS)
PSI = deg(math.asin(abs(vdot(UAX, PL.n))))         # true angle plane / axis

# ---- the NG labelled generators and where the plane cuts each of them
GEN = []
for i in range(NG):
    k = int(round(i * NS / float(NG))) % NS
    P, Q = S3.V[k], S3.V[NS + k]
    sp, sq = PL.side(P), PL.side(Q)
    t = sp / (sp - sq) if abs(sp - sq) > 1e-12 else 0.5
    X = tuple(P[j] + (Q[j] - P[j]) * t for j in range(3))
    GEN.append((P, Q, X, str(i + 1)))

YXY = 140.0
STG = [S1, S2, S3]
FV, TV, CX = stage_frames(STG, YXY, 16.0, 280.0, gap_below=13.0,
                          extra=[[a[0], a[1]] for a in AX])

sh = Sheet(title='SECTION OF SOLIDS  —  cylinder cut by a plane inclined to the HP',
           sub='Cylinder ⌀30 × 80 lying on the HP, axis ∥ HP and 30° to the VP.  '
               'Section plane ⊥ VP, 40° to the HP, through the mid-point of the axis.'
               '   First-angle projection, scale 1:1',
           module='MODULE 3', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

CY = 29.0
CAPS = [('I', ['Cylinder standing on its base,', 'axis ⊥ HP.  Top view is a circle ⌀30.']),
        ('II', ['Tipped through 90°: it now lies on a generator', 'with the axis parallel to BOTH the HP and the VP.']),
        ('III', ['Top view turned until the axis is 30° to the VP.  V.T. drawn',
                 'at 40° to XY in the FV; the top view is made SECTIONAL.'])]

for k in (0, 1):
    fv, tv, sol = FV[k], TV[k], STG[k]
    centre_line(sh, fv(AX[k][0]), fv(AX[k][1]), 6.0)
    centre_line(sh, tv(AX[k][0]), tv(AX[k][1]), 6.0)
    view(sh, sol, fv)
    view(sh, sol, tv)
    sh.stage_cap(CX[k], CY, CAPS[k][0], CAPS[k][1])

# ------------------------------------------------------- STAGE III  FV + VT
fv, tv = FV[2], TV[2]
sh.stage_cap(CX[2], CY, CAPS[2][0], CAPS[2][1])
centre_line(sh, fv(AX[2][0]), fv(AX[2][1]), 6.0)
centre_line(sh, tv(AX[2][0]), tv(MID), 6.0)   # clipped: the rest is cut away

# generators first, so the outline paints over them
for (P, Q, X, nm) in GEN:
    sh.line(fv(P), fv(Q), 'gen', mark=False)      # FV shows the whole cylinder
    sh.line(tv(P), tv(X), 'gen', mark=False)      # TV keeps only the retained run
view(sh, S3, fv)                                   # FV shows the whole cylinder

W3 = (math.cos(rad(TO_HP)), 0.0, -math.sin(rad(TO_HP)))   # in-plane, seen in FV
vt0 = fv(vsub(MID, vmul(W3, 36.0)))
vt1 = fv(vadd(MID, vmul(W3, 36.0)))
sh.line(vt0, vt1, 'cut')
sh.txt(vt0[0] - 1.6, vt0[1] - 1.8, 'V.T.', 2.8, 'end', '#7d3c98', weight='bold')
sh.line((fv(MID)[0] - 30.0, fv(MID)[1]), (fv(MID)[0] + 14.0, fv(MID)[1]), 'consd')
sh.dim_ang(fv(MID), 22.0, 180.0 - TO_HP, 180.0, '40°', 6.4)

# ------------------------------------------------- STAGE III  sectional TV
view(sh, LOW, tv)
secp = [tv(p) for p in SEC]
sh.hatch(secp, 45.0, 2.4)
sh.poly(secp, 'outline', close=True)

# 30 deg in plan, set out clear of the solid by running the axis back past its end
A0 = vsub(AX[2][0], vmul(UAX, 26.0))
q0 = tv(A0)
sh.line(q0, tv(AX[2][0]), 'consd')
sh.line(q0, (q0[0] + 34.0, q0[1]), 'consd')
aang = deg(math.atan2(tv(AX[2][1])[1] - q0[1], tv(AX[2][1])[0] - q0[0]))
sh.dim_ang(q0, 20.0, 0.0, aang, '30°', 6.2)

# ---------------------------------------------------------- TRUE SHAPE
# Auxiliary view on a plane parallel to the cutting plane.  Each point is
# measured ALONG the V.T. in the FV and SQUARE to it by its distance from the
# VP taken from the TV -- so the view is a genuine projection off the V.T.
uw = (math.cos(rad(TO_HP)), math.sin(rad(TO_HP)))          # screen dir of V.T.
un = (math.sin(rad(TO_HP)), -math.cos(rad(TO_HP)))         # square to it, up-right
OFF = 74.0
DVP3 = TV[2].dvp
o3 = fv(MID)
ORG = (o3[0] + un[0] * OFF, o3[1] + un[1] * OFF)


def aux(p):
    w = vdot(vsub(p, MID), W3)
    y = p[1] - MID[1]
    return (ORG[0] + w * uw[0] + y * un[0], ORG[1] + w * uw[1] + y * un[1])


# Reference line X1-Y1, parallel to the V.T.  Its offset is chosen so that the
# distance of every point from X1Y1 in the auxiliary view is EXACTLY its
# distance from XY in the top view -- the transfer the construction relies on.
rl = OFF - MID[1] - DVP3
r0 = (o3[0] + un[0] * rl - uw[0] * 34.0, o3[1] + un[1] * rl - uw[1] * 34.0)
r1 = (o3[0] + un[0] * rl + uw[0] * 34.0, o3[1] + un[1] * rl + uw[1] * 34.0)
sh.line(r0, r1, 'thin')
sh.txt(r0[0] - 1.4, r0[1] - 1.2, 'X1', 2.6, 'end', '#333', weight='bold')
sh.txt(r1[0] + 1.4, r1[1] + 2.8, 'Y1', 2.6, 'start', '#333', weight='bold')

for (P, Q, X, nm) in GEN:                          # the projectors that build it
    sh.line(fv(X), aux(X), 'proj', mark=False)
tsp = [aux(p) for p in SEC]
sh.poly(tsp, 'outline', close=True)
sh.hatch(tsp, 45.0, 2.4)

# the eight construction points, in all three places
for (P, Q, X, nm) in GEN:
    sh.dot(tv(X), 0.55, '#7d3c98')
    sh.label(fv(X), nm + "'", size=2.4, col='#7d3c98', italic=False, dot=True)
    sh.label(aux(X), nm, size=2.5, col='#7d3c98', italic=False, dot=True)

# true-shape dimensions
pmaj, nmaj = (ORG[0] + uw[0] * MAJ / 2, ORG[1] + uw[1] * MAJ / 2), \
             (ORG[0] - uw[0] * MAJ / 2, ORG[1] - uw[1] * MAJ / 2)
pmin, nmin = (ORG[0] + un[0] * MINOR / 2, ORG[1] + un[1] * MINOR / 2), \
             (ORG[0] - un[0] * MINOR / 2, ORG[1] - un[1] * MINOR / 2)
sh.line(extend(pmaj, nmaj, 5), extend(nmaj, pmaj, 5), 'centre')
sh.line(extend(pmin, nmin, 5), extend(nmin, pmin, 5), 'centre')
sh.dim_al(nmaj, pmaj, -25.0, '%.2f  major' % MAJ)
sh.dim_al(pmin, nmin, 37.0, '%.2f  minor' % MINOR)
sh.txt(302.0, 54.0, 'TRUE SHAPE OF', 3.1, 'start', '#111', weight='bold')
sh.txt(302.0, 58.6, 'THE SECTION', 3.1, 'start', '#111', weight='bold')
sh.txt(302.0, 64.4, 'Auxiliary view projected square to', 2.45, 'start', '#666')
sh.txt(302.0, 68.0, 'the V.T., on the reference line X1Y1.', 2.45, 'start', '#666')
sh.txt(302.0, 74.6, 'Ellipse  %.2f × %.2f' % (MAJ, MINOR), 2.9, 'start', RED,
       weight='bold')

# ------------------------------------------------------- stage dimensions
x0 = FV[0]((-D / 2, 0, 0))[0]
x1 = FV[0]((D / 2, 0, 0))[0]
sh.dim_h(x0, x1, YXY - L - 9.0, '⌀ 30', ext=((x0, YXY - L), (x1, YXY - L)))
sh.dim_v(YXY, YXY - L, x0 - 13.0, '80', ext=((x0, YXY - L),), right=False)
p0, p1 = TV[1](AX[1][0]), TV[1](AX[1][1])
sh.dim_h(p0[0], p1[0], p1[1] + 22.0, '80', ext=((p0[0], p0[1]), (p1[0], p1[1])),
         above=False)

# ------------------------------------------------------------------ checks
sh.check('axis: inclination with the HP', inclination_HP(UAX), 0.0, 0.01, '°')
sh.check('axis: inclination with the VP', inclination_VP(UAX), 30.0, 0.01, '°')
sh.check('cylinder rests on the HP (min z)', S3.minz(), 0.0, 0.005, 'mm')
sh.check('plane passes through the axis mid-point', PL.side(MID), 0.0, 1e-6, 'mm')
sh.check('retained piece is the lower one',
         max(PL.side(p) for p in LOW.V), 0.0, 1e-6, 'mm')
sh.check('all 8 generators are cut',
         sum(1 for g in GEN if PL.side(g[0]) * PL.side(g[1]) < 0), 8, 0.5, '')
_p = GEN[2][2]
_daux = (aux(_p)[0] - r0[0]) * un[0] + (aux(_p)[1] - r0[1]) * un[1]
_dtv = tv(_p)[1] - YXY
sh.check('aux: dist from X1Y1 = dist from XY', _daux, _dtv, 0.01, 'mm')
sh.check('minor axis = cylinder diameter', MINOR, 30.0, 0.02, 'mm')
sh.check('major axis vs  D / sin ψ', MAJ, D / math.sin(rad(PSI)), 0.05, 'mm')
sh.check('area: shoelace vs π·a·b/4', polyarea(TS),
         math.pi * MAJ * MINOR / 4.0, 0.5, 'mm²')

BY = 210.0
sh.el('<rect x="14" y="%s" width="152" height="41" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 166, BY + 41)
sh.txt(18, BY + 6.8, 'ANSWER  —  dimensions of the true shape', 3.0, 'start',
       '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY + 14.0, 'The section is an ELLIPSE.', 2.9, 'start', '#111', mark=False)
sh.txt(18, BY + 21.0, 'Major axis  =  %.2f mm        Minor axis  =  %.2f mm'
       % (MAJ, MINOR), 3.0, 'start', '#111', mark=False)
sh.txt(18, BY + 28.0, 'Area of the section  =  %.1f mm²' % polyarea(TS),
       2.7, 'start', '#444', mark=False)
sh.txt(18, BY + 35.0, 'minor = ⌀ of the cylinder;   major = ⌀ / sin ψ,  ψ = %.2f°'
       % PSI, 2.6, 'start', '#444', mark=False)

sh.notes(174, BY + 3.0, [
    'The cutting plane is ⊥ VP, so in the FRONT VIEW it collapses to the single',
    'straight line V.T. at 40° to XY — the FV therefore needs no hatching.',
    'It is the TOP VIEW that is made sectional.',
    'ψ is NOT 40°.  The axis is itself swung 30° in plan, so the true angle',
    'between the plane and the axis is  ψ = sin⁻¹|û·n̂| = %.2f°,' % PSI,
    'and the major axis is ⌀/sin ψ = 30/sin %.2f° = %.2f.' % (PSI, MAJ),
    'X1Y1 is set parallel to the V.T.  Each point 1…8 is projected square to the',
    'V.T. and its distance from X1Y1 is made equal to its distance from XY in',
    'the top view — the self-check confirms the transfer is exact.',
], title='WHY  ψ ≠ 40°   /   HOW THE TRUE SHAPE IS OBTAINED')

sh.checks_box(292, BY - 2.0, 114)
sh.legend(174, BY + 41.0, LEGEND, 106)

sh.save(os.path.join(OUT, '..', 'plates', 'M3_cylinder_section.svg'))
print('psi %.4f major %.4f minor %.4f area %.3f' % (PSI, MAJ, MINOR, polyarea(TS)))
print('LOW bbox', LOW.bbox())
