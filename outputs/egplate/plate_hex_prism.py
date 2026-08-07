# -*- coding: utf-8 -*-
"""Hexagonal prism on a base edge -- axis 35° to HP, ∥ VP.

Hexagonal prism, base side 20mm, axis 50mm, rests on one edge of its base
on the HP with its axis inclined at 35° to the HP and parallel to the VP.
Draw its projections.
"""
import math, os
from core import (Sheet, Frame, rad, deg, BLUE, RED, ORANGE, rotY, rotZ, rotX, mv,
                  vsub, vadd, vmul, vlen, vunit, solve_scalar, inclination_HP,
                  inclination_VP, d2)
from solids import prism, R_from_edge
from draw import view, label_named, LEGEND, centre_line
from layout import stage_frames

OUT = os.path.dirname(os.path.abspath(__file__))
N, EDGE, H = 6, 20.0, 50.0
A_HP = 35.0
R = R_from_edge(N, EDGE)

# FINAL POSITION: Axis at 35° to HP, parallel to VP (Y=0), base edge on HP parallel to VP
# Axis direction: (sin35, 0, cos35) = (0.574, 0, 0.819)
# Base edge is parallel to VP (Y-axis) and on HP (Z=0)
# Start with prism on base, rotate about Y by -55° (axis goes from Z to 35° from HP)
TILT = -(90.0 - A_HP)  # -55°
R_tilt = rotY(TILT)

# STAGE I: Prism on base, axis ⟂ HP
# phase = -30°: vertices at -30°, 30°, 90°, 150°, 210°, 270°
# Edge a-b (-30° to 30°) has midpoint at 0° (on X-axis), direction = Y-axis (parallel to VP)
S1 = prism(N, edge=EDGE, h=H, phase=-30.0)

# STAGE II: Tilt about edge a-b (Y-axis) by -55°
# The edge a-b is along Y-axis at X=R*cos30, Z=0. Rotate about this line.
p_a, p_b = S1.V[0], S1.V[1]
edge_mid = tuple((p_a[i] + p_b[i]) / 2.0 for i in range(3))
edge_dir = vunit(vsub(p_b, p_a))
print('Edge a-b dir:', tuple(round(c,4) for c in edge_dir))
print('Edge mid:', tuple(round(c,2) for c in edge_mid))

def rotate_about_axis(sol, angle, axis_dir, pivot):
    """Rotate solid about axis_dir through pivot. Keeps points on axis fixed."""
    t = (-pivot[0], -pivot[1], -pivot[2])
    sol_t = sol.transform(((1,0,0),(0,1,0),(0,0,1)), t)
    if abs(axis_dir[1]) > 0.99:
        R = rotY(angle)
    elif abs(axis_dir[0]) > 0.99:
        R = rotX(angle)
    elif abs(axis_dir[2]) > 0.99:
        R = rotZ(angle)
    else:
        raise ValueError("Axis must be X, Y, or Z")
    sol_r = sol_t.transform(R)
    sol_back = sol_r.transform(((1,0,0),(0,1,0),(0,0,1)), (-t[0], -t[1], -t[2]))
    return sol_back

S2 = rotate_about_axis(S1, TILT, edge_dir, edge_mid)
# Do NOT drop_to_HP - the edge stays on HP because we rotated about it
print('S2 edge a-b Z:', round(S2.V[0][2],4), round(S2.V[1][2],4))
print('S2 edge a-b Y:', round(S2.V[0][1],4), round(S2.V[1][1],4))

# STAGE III: Axis already parallel to VP (edge ∥ VP, tilted about it)
S3 = S2

# Verify
axis_base = tuple(sum(S3.V[i][k] for i in range(6)) / 6.0 for k in range(3))
top_c = tuple(sum(S3.V[6+i][k] for i in range(6)) / 6.0 for k in range(3))
axis_dir = vunit(vsub(top_c, axis_base))
print('Final axis dir:', tuple(round(c,4) for c in axis_dir))
print('incl HP:', inclination_HP(axis_dir))
print('incl VP:', inclination_VP(axis_dir))
print('edge a-b Z:', round(S3.V[0][2],4), round(S3.V[1][2],4))
print('edge a-b Y:', round(S3.V[0][1],4), round(S3.V[1][1],4))

STG = [S1, S2, S3]
CTR = [(axis_base, top_c) for _ in STG]

YXY = 122.0
FV, TV, CX = stage_frames(STG, YXY, 16.0, 404.0, gap_below=13.0,
                          extra=[[c[0], c[1]] for c in CTR])

sh = Sheet(title='PROJECTIONS OF SOLIDS  \u2014  hexagonal prism on a base edge',
           sub='Base side 20, axis 50.  Resting on a base edge on HP, axis 35\u00b0 to HP and \u2225 VP.  First-angle projection, scale 1:1',
           module='HEXAGONAL PRISM', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

CAPS = [('I', ['Prism on its base, axis \u22a5 HP.',
                'Base edge a-b parallel to VP (Y-axis).']),
        ('II', ['Tilt about base edge a-b by %.2f\u00b0 (leftward)' % TILT,
                'until the axis makes 35\u00b0 with HP.']),
        ('III', ['Axis already parallel to VP (edge \u2225 VP).',
                 'Projections carried from stage II.'])]

for k, sol in enumerate(STG):
    fv, tv = FV[k], TV[k]
    centre_line(sh, fv(CTR[k][0]), fv(CTR[k][1]), 5.0)
    centre_line(sh, tv(CTR[k][0]), tv(CTR[k][1]), 5.0)
    for p in sol.V:
        sh.line(fv(p), tv(p), 'proj', mark=False)
    view(sh, sol, fv)
    view(sh, sol, tv)
    label_named(sh, sol, fv)
    label_named(sh, sol, tv)
    sh.stage_cap(CX[k], 36, CAPS[k][0], CAPS[k][1])

# Stage II: axis 35° to HP
fv, sol = FV[1], STG[1]
base_c1, top_c1 = CTR[1]
ap, op = fv(base_c1), fv(top_c1)
sh.dim_ang(ap, 24.0, 180.0, deg(math.atan2(op[1]-ap[1], op[0]-ap[0])), '35\u00b0', 6.0)

# ------------------------------------------------------------- checks
sh.check('base edge length', vlen(vsub(S3.V[1], S3.V[0])), EDGE, 0.01, 'mm')
sh.check('axis length', vlen(vsub(top_c, axis_base)), H, 0.01, 'mm')
sh.check('axis inclination with HP', inclination_HP(axis_dir), A_HP, 0.01, '\u00b0')
sh.check('axis inclination with VP (parallel)', inclination_VP(axis_dir), 0.0, 0.01, '\u00b0')
sh.check('resting edge a-b on HP', S3.V[0][2], 0.0, 0.005, 'mm')
sh.check('resting edge a-b on HP', S3.V[1][2], 0.0, 0.005, 'mm')

BY = 210.0
sh.el('<rect x="14" y="%s" width="150" height="38" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 164, BY+38)
sh.txt(18, BY+6.8, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY+14.0, 'Hexagonal prism, side 20mm, axis 50mm.', 2.8, 'start', '#111', mark=False)
sh.txt(18, BY+21.0, 'Axis inclined 35\u00b0 to HP and parallel to VP.', 2.7, 'start', '#444', mark=False)
sh.txt(18, BY+28.0, 'Resting on one base edge on HP.', 2.7, 'start', '#444', mark=False)

sh.notes(172, BY+1.0, [
    'Stage I: Prism on base, edge a-b \u2225 VP (parallel to Y).',
    'Stage II: Tilt about edge a-b by %.2f\u00b0 (leftward) \u2192 axis 35\u00b0 to HP.' % TILT,
    'Stage III: Axis already \u2225 VP, no further rotation needed.',
], title='CONSTRUCTION LOGIC')

sh.checks_box(186, BY, 108)
sh.legend(300, BY, LEGEND, 104)

sh.save(os.path.join(OUT, '..', 'plates', 'HexPrism_edge_on_HP.svg'))
print('tilt %.4f' % TILT)

bad = [c for c in sh.checks if not c[3]]
if bad:
    print('FAILED CHECKS:', [(c[0],c[1],c[2]) for c in bad])
    import sys
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))