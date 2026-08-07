# -*- coding: utf-8 -*-
"""MODULE 5 -- Isometric projection.

A hollow cylinder, inside diameter 40, outside diameter 60 and 80 long, is
resting on one of its generators on the ground with its axis parallel to the
VP.  Draw its orthographic views and its isometric view.
"""
import math, os, sys
from core import (Sheet, Frame, rad, deg, RED, BLUE, ORANGE, rotY, vsub, vadd,
                  vmul, vunit, vlen, d2, extend, inclination_HP, inclination_VP)
from solids import tube, iso, ISO_M
from draw import view, LEGEND

OUT = os.path.dirname(os.path.abspath(__file__))
ODIA, IDIA, LEN = 60.0, 40.0, 80.0
N = 48                                   # tessellation (7.5 deg facets)

T = tube(od=ODIA, idm=IDIA, h=LEN, N=N).transform(rotY(90.0)).drop_to_HP()

# axis end points recovered from the mesh (centroids of the outer end rings)
A0 = tuple(sum(T.V[k][i] for k in range(N)) / N for i in range(3))
A1 = tuple(sum(T.V[N + k][i] for k in range(N)) / N for i in range(3))
if A0[0] > A1[0]: A0, A1 = A1, A0
UAX = vunit(vsub(A1, A0))
RMAX = max(math.hypot(p[1], p[2] - A0[2]) for p in T.V)
RMIN = min(math.hypot(p[1], p[2] - A0[2]) for p in T.V)
G0, G1 = (A0[0], 0.0, 0.0), (A1[0], 0.0, 0.0)      # the resting generator

# ------------------------------------------------------------------ sheet
YXY = 142.0
fv = Frame('FV', 26.0, YXY)                 # 80 x 60 rectangle, sits ON XY
sv = Frame('SV', 26.0, YXY, dvp=122.0)      # end view (from the left), right of FV
tv = Frame('TV', 26.0, YXY, dvp=42.0)       # 80 x 60 rectangle, below XY

sh = Sheet(title='ISOMETRIC VIEW  —  hollow cylinder resting on a generator',
           sub='Hollow cylinder, outside ⌀60, bore ⌀40, 80 long, resting on one of its '
               'generators on the ground, axis parallel to the VP.   Orthographic views in '
               'first-angle projection and the isometric view, scale 1:1',
           module='MODULE 5', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY, x1=200.0)

# --------------------------------------------------------- FRONT VIEW (FV)
sh.line(fv((A0[0] - 6, 0, A0[2])), fv((A1[0] + 6, 0, A1[2])), 'centre')
view(sh, T, fv)
sh.line(fv(G0), fv(G1), 'rest')                       # resting generator on XY
sh.txt(66.0, 148.2, 'resting generator  (on the ground, in XY)', 2.4, 'middle', RED)
sh.txt(66.0, 76.6, 'FRONT VIEW', 2.9, 'middle', '#111', weight='bold')
sh.dim_v(YXY, fv(A0)[1], 111.0, '30', ext=((fv(A1)[0], fv(A1)[1]),))

# ------------------------------------------------------------ END VIEW (SV)
C = sv(A0)                                             # (148, 112)
sh.line((C[0] - 35, C[1]), (C[0] + 35, C[1]), 'centre')
sh.line((C[0], C[1] - 35), (C[0], C[1] + 35), 'centre')
view(sh, T, sv)
sh.dot((C[0], YXY), 0.7, RED)                          # resting generator, end-on
sh.txt(C[0], 76.6, 'END VIEW  (from the left)', 2.9, 'middle', '#111', weight='bold')


def diam_dim(Cp, r, ang, s, elen=9.0):
    u = (math.cos(rad(ang)), math.sin(rad(ang)))
    A = (Cp[0] + r * u[0], Cp[1] + r * u[1])
    B = (Cp[0] - r * u[0], Cp[1] - r * u[1])
    sh.line(A, B, 'dim'); sh._arrow(A, B); sh._arrow(B, A)
    E = (Cp[0] + (r + elen) * u[0], Cp[1] + (r + elen) * u[1])
    sh.line(A, E, 'dim')
    anc = 'start' if u[0] > 0 else 'end'
    sh.txt(E[0] + (1.2 if u[0] > 0 else -1.2), E[1] + 1.0, s, 2.75, anc, RED)


diam_dim(C, ODIA / 2.0, -38.0, '⌀ 60')
diam_dim(C, IDIA / 2.0, 32.0, '⌀ 40')

# carry lines FV -> SV at the bore levels (z = 10 and 50)
for z in (A0[2] - IDIA / 2.0, A0[2] + IDIA / 2.0):
    sh.line((fv((LEN, 0, z))[0], YXY - z), (C[0], YXY - z), 'proj', mark=False)

# --------------------------------------------------------------- TOP VIEW
sh.line(tv((A0[0] - 6, 0, 0)), tv((A1[0] + 6, 0, 0)), 'centre')
view(sh, T, tv)
for x in (0.0, LEN):                                   # projectors FV -> TV
    sh.line((26.0 + x, YXY), (26.0 + x, YXY + 12.0), 'proj', mark=False)
sh.txt(66.0, 230.4, 'TOP VIEW', 2.9, 'middle', '#111', weight='bold')
p0, p1 = tv((0, -30, 0)), tv((LEN, -30, 0))
q0, q1 = tv((0, 30, 0)), tv((LEN, 30, 0))
sh.dim_h(p0[0], p1[0], q0[1] + 8.0, '80', ext=((q0[0], q0[1]), (q1[0], q1[1])),
         above=False)
sh.dim_v(p0[1], q0[1], 18.0, '60', ext=((p0[0], p0[1]), (q0[0], q0[1])),
         right=False)

# ---------------------------------------------------------- ISOMETRIC VIEW
# Isometric VIEW: true lengths along the isometric axes  =>  overall x sqrt(3/2)
# against the true isometric projection.  Multiply by 0.8165 to get the latter.
SC = math.sqrt(1.5)
OX, OY = 268.0, 168.0
DIR = tuple(ISO_M[1])                        # the isometric sight direction


def ip(p):
    q = iso(p, SC)
    return (OX + q[0], OY + q[1])


# enclosing box 80 x 60 x 60 -- the textbook construction
BX = [(x, y, z) for x in (0.0, LEN) for y in (-30.0, 30.0) for z in (0.0, 60.0)]
BE = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7),
      (0, 4), (1, 5), (2, 6), (3, 7)]
for (a, b) in BE:
    sh.line(ip(BX[a]), ip(BX[b]), 'cons', mark=False)

# rhombus diagonals of the near end face (ellipse construction) + axis
sh.line(ip((0, -34, 30)), ip((0, 34, 30)), 'centre')
sh.line(ip((0, 0, -4)), ip((0, 0, 64)), 'centre')
sh.line(ip((A0[0] - 5, 0, 30)), ip((A1[0] + 5, 0, 30)), 'centre')

# the solid itself -- visible edges only (isometric convention).  Fragments
# shorter than 1 mm are grazing-ray speckle at the silhouette and are dropped.
for (P, Q, v, s) in T.edges_for(DIR):
    if not v: continue
    a, b = ip(P), ip(Q)
    if d2(a, b) < 1.0: continue
    sh.line(a, b, 'outline')

sh.dot(ip(G0), 0.7, RED)                     # near end of the resting generator
sh.line(ip(G0), (243.0, 208.0), 'dim')
sh.txt(242.0, 209.0, 'resting generator', 2.4, 'end', RED)
sh.txt(242.0, 212.4, 'touches the ground', 2.4, 'end', RED)

sh.dim_al(ip((0, -30, 0)), ip((LEN, -30, 0)), 8.0, '80')
# leaders for the two ellipses of the near face
P60 = ip((0, 21.2, 8.8))
sh.line(P60, (238.0, 158.0), 'dim')
sh.txt(237.0, 159.0, '⌀ 60', 2.75, 'end', RED)
P40 = ip((0, -14.1, 44.1))
sh.line(P40, (300.0, 90.0), 'dim')
sh.txt(301.2, 91.0, '⌀ 40 (bore)', 2.75, 'start', RED)

sh.txt(300.0, 40.0, 'ISOMETRIC VIEW', 3.3, 'middle', '#111', weight='bold')
sh.txt(300.0, 44.6, 'true lengths along the isometric axes;', 2.45, 'middle', '#666')
sh.txt(300.0, 48.0, '× 0.8165 gives the isometric projection', 2.45, 'middle', '#666')
sh.txt(300.0, 52.4, 'enclosing box 80 × 60 × 60 (thin lines)', 2.45, 'middle', '#666')

# ------------------------------------------------------------------ checks
LISO = d2(ip(A0), ip(A1))
sh.check('rests on the ground (min z)', T.minz(), 0.0, 0.005, 'mm')
sh.check('axis: inclination with the HP', inclination_HP(UAX), 0.0, 0.01, '°')
sh.check('axis: inclination with the VP', inclination_VP(UAX), 0.0, 0.01, '°')
sh.check('axis height above the ground', A0[2], ODIA / 2.0, 0.01, 'mm')
sh.check('outside ⌀ recomputed from the mesh', 2.0 * RMAX, ODIA, 0.02, 'mm')
sh.check('bore ⌀ recomputed from the mesh', 2.0 * RMIN, IDIA, 0.02, 'mm')
sh.check('length recomputed from the mesh', A1[0] - A0[0], LEN, 0.01, 'mm')
sh.check('wall thickness', RMAX - RMIN, (ODIA - IDIA) / 2.0, 0.02, 'mm')
sh.check('iso: the 80 axis is drawn true length', LISO, LEN, 0.02, 'mm')

BY = 238.0
sh.el('<rect x="14" y="%s" width="152" height="44" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 166, BY + 44)
sh.txt(18, BY + 6.4, 'ANSWER  —  isometric view of the hollow cylinder', 3.0,
       'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY + 13.0, 'Axis horizontal and ∥ VP, 30 above the ground; the tube',
       2.65, 'start', '#111', mark=False)
sh.txt(18, BY + 18.4, 'touches the ground along ONE generator (marked red).',
       2.65, 'start', '#111', mark=False)
sh.txt(18, BY + 24.8, 'Isometric: box 80 × 60 × 60 on the isometric axes; each',
       2.65, 'start', '#111', mark=False)
sh.txt(18, BY + 30.2, 'end becomes ellipses ⌀60 and ⌀40 in a 60 × 60 rhombus.',
       2.65, 'start', '#111', mark=False)
sh.txt(18, BY + 36.8, 'Isometric VIEW: true lengths on the axes  (× 0.8165 ⇒ projection).',
       2.5, 'start', '#444', mark=False)

sh.notes(174, BY + 2.0, [
    'Axis ∥ VP resting on the ground  ⇒  the FV is an 80 × 60 rectangle sitting',
    'ON XY with the bore as two hidden lines 20 above / below the axis; the end',
    'view is two concentric circles ⌀60 / ⌀40; the TV is a sectional-free plan.',
    'The isometric is built in an enclosing box: 80 along the axis, 60 × 60 ends.',
    'Each circle becomes an isometric ellipse (four-centre method in the rhombus',
    'face on the drawing board).  Hidden lines are omitted in an isometric view,',
    'as is conventional; part of the bore wall is seen inside the near ellipse.',
], title='CONSTRUCTION LOGIC')

sh.checks_box(296, BY - 6.0, 110)
sh.legend(14, 30.0, LEGEND, 92)

sh.save(os.path.join(OUT, '..', 'plates', 'M5_hollow_cylinder_isometric.svg'))
print('axis %s -> %s  Rmax %.3f Rmin %.3f  Liso %.4f'
      % (tuple(round(c, 2) for c in A0), tuple(round(c, 2) for c in A1),
         RMAX, RMIN, LISO))
bad = [c for c in sh.checks if not c[3]]
if bad:
    print('FAILED CHECKS:', [(c[0], c[1], c[2]) for c in bad])
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))
