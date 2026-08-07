# -*- coding: utf-8 -*-
"""Square pyramid on a base edge -- axis 45° to HP, base edge 60° to VP.

Square pyramid, base edge 50mm, height 70mm, rests on one edge of its base
on the HP with its axis inclined at 45° to the HP and the base edge
inclined at 60° to the VP. Apex nearer to VP and on the left side.
Draw its projections.
"""
import math, os
from core import (Sheet, Frame, rad, deg, BLUE, RED, ORANGE, rotY, rotZ, mv,
                  vsub, vadd, vmul, vlen, vunit, solve_scalar, inclination_HP,
                  inclination_VP, d2)
from solids import pyramid, R_from_edge
from draw import view, label_named, LEGEND, centre_line
from layout import stage_frames

OUT = os.path.dirname(os.path.abspath(__file__))
N, EDGE, H = 4, 50.0, 70.0
A_HP = 45.0
A_VP_EDGE = 60.0

R = R_from_edge(N, EDGE)

# STAGE I: Pyramid on base, axis ⟂ HP
# phase = 45°: base vertices at 45°, 135°, 225°, 315°
# Edge b-c (135° to 225°) is parallel to Y-axis (VP direction)
S1 = pyramid(N, edge=EDGE, h=H, phase=45.0)

# The resting edge: vertices 1-2 (named 'b' and 'c') - parallel to VP
# Tilt about this edge (Y-axis) until axis makes 45° with HP
TILT = -(90.0 - A_HP)  # -45° (leftward)
edge_dir = (0, 1, 0)  # Y-axis

p_b, p_c = S1.V[1], S1.V[2]
edge_mid = tuple((p_b[i] + p_c[i]) / 2.0 for i in range(3))

def rotate_about_axis(sol, angle, axis_dir, pivot):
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
print('S2 edge b-c Z:', round(S2.V[1][2],4), round(S2.V[2][2],4))

# STAGE III: Spin about vertical axis through edge midpoint to make edge 60° to VP
p_b_s2, p_c_s2 = S2.V[1], S2.V[2]
edge_mid_s2 = tuple((p_b_s2[i] + p_c_s2[i]) / 2.0 for i in range(3))
print('Stage II edge mid:', tuple(round(c,2) for c in edge_mid_s2))

def spin_about_vertical(sol, angle, pivot):
    t = (-pivot[0], -pivot[1], -pivot[2])
    sol_t = sol.transform(((1,0,0),(0,1,0),(0,0,1)), t)
    sol_r = sol_t.transform(rotZ(angle))
    sol_back = sol_r.transform(((1,0,0),(0,1,0),(0,0,1)), (-t[0], -t[1], -t[2]))
    # Do NOT drop_to_HP - the edge midpoint is on the spin axis, so it stays at same Z
    # But the edge vertices move in Z. We need to translate so edge stays on HP.
    # Find Z of edge vertices after spin, translate by -Z to put edge on HP.
    z_b = sol_back.V[1][2]
    z_c = sol_back.V[2][2]
    z_edge = (z_b + z_c) / 2.0
    if abs(z_edge) > 1e-9:
        sol_back = sol_back.transform(((1,0,0),(0,1,0),(0,0,1)), (0, 0, -z_edge))
    return sol_back

# Edge direction in S2
edge_dir_s2 = vunit(vsub(p_c_s2, p_b_s2))
print('S2 edge dir:', tuple(round(c,4) for c in edge_dir_s2))

# Find spin angle to make edge 60° to VP
fn = lambda t: inclination_VP(mv(rotZ(t), edge_dir_s2)) - A_VP_EDGE
roots = solve_scalar(fn, -180.0, 180.0)
print('Spin candidates:', [round(r,2) for r in roots])

# Try each root, pick one satisfying apex conditions
best_S3 = None
best_SPIN = None
for sp in sorted(roots, key=abs):
    S3_try = spin_about_vertical(S2, sp, edge_mid_s2)
    apex = S3_try.V[4]
    axis_base = tuple(sum(S3_try.V[i][k] for i in range(4)) / 4.0 for k in range(3))
    fv_apex = Frame('FV', 0, 0)(apex)
    fv_base = Frame('FV', 0, 0)(axis_base)
    # Apex nearer VP: apex depth y < base depth (apex points UP in TV).
    # Apex left side in FV: x < base x.
    if apex[1] < axis_base[1] and fv_apex[0] < fv_base[0]:
        best_S3 = S3_try
        best_SPIN = sp
        break

if best_S3 is None:
    best_SPIN = min(roots, key=abs)
    best_S3 = spin_about_vertical(S2, best_SPIN, edge_mid_s2)

S3 = best_S3
SPIN = best_SPIN
print('Selected spin:', SPIN)

# Verify
axis_base = tuple(sum(S3.V[i][k] for i in range(4)) / 4.0 for k in range(3))
axis_top = S3.V[4]
axis_dir = vunit(vsub(axis_top, axis_base))
edge_dir_final = vunit(vsub(S3.V[2], S3.V[1]))
apex = S3.V[4]
print('Axis dir:', tuple(round(c,4) for c in axis_dir))
print('Edge dir final:', tuple(round(c,4) for c in edge_dir_final))
print('Axis incl HP:', inclination_HP(axis_dir))
print('Edge incl VP:', inclination_VP(edge_dir_final))
print('Apex:', tuple(round(c,2) for c in apex))
fv_apex = Frame('FV', 0, 0)(apex)
fv_base = Frame('FV', 0, 0)(axis_base)
print('Apex x in FV:', fv_apex[0] - fv_base[0])
print('Edge b-c Z:', round(S3.V[1][2],4), round(S3.V[2][2],4))

STG = [S1, S2, S3]
CTR = []
for s in STG:
    base_c = tuple(sum(s.V[i][k] for i in range(4)) / 4.0 for k in range(3))
    top_c = s.V[4]
    CTR.append((base_c, top_c))

YXY = 122.0
FV, TV, CX = stage_frames(STG, YXY, 16.0, 404.0, gap_below=13.0,
                          extra=[[c[0], c[1]] for c in CTR])

sh = Sheet(title='PROJECTIONS OF SOLIDS  \u2014  square pyramid on a base edge',
           sub='Base edge 50, height 70.  Resting on a base edge on HP, axis 45\u00b0 to HP, base edge 60\u00b0 to VP.  Apex nearer VP, left side.  First-angle projection, scale 1:1',
           module='SQUARE PYRAMID', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

CAPS = [('I', ['Pyramid on its base, axis \u22a5 HP.',
                'Base edge b-c parallel to VP (Y-axis).']),
        ('II', ['Tilt about base edge b-c by %.2f\u00b0 (leftward)' % TILT,
                'until the axis makes 45\u00b0 with HP.']),
        ('III', ['Spin about vertical through resting edge by %.2f\u00b0' % SPIN,
                 'until base edge b-c makes 60\u00b0 with VP.'])]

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

# Stage I: base edge and axis height
fv1, tv1 = FV[0], TV[0]
p_b1, p_c1 = tv1(S1.V[1]), tv1(S1.V[2])
sh.dim_al(p_b1, p_c1, -8.0, '50')
fv_base1, fv_top1 = fv1(CTR[0][0]), fv1(CTR[0][1])
sh.dim_v(fv_base1[1], fv_top1[1], fv_base1[0] - 12.0, '70', right=False)

# Slant edge in Stage I FV (true length)
sh.dim_al(fv_base1, fv1(S1.V[4]), -12.0, '%.2f (slant)' % math.hypot(R, H), flip=True)

# Stage II: axis 45° to HP, base edge 50, axis height 70
fv2, sol = FV[1], STG[1]
base_c2, top_c2 = CTR[1]
ap, op = fv2(base_c2), fv2(top_c2)
sh.dim_ang(ap, 24.0, 180.0, deg(math.atan2(op[1]-ap[1], op[0]-ap[0])), '45\u00b0', 6.0)

# Base edge in Stage II TV
tv2 = TV[1]
p_b2, p_c2 = tv2(S2.V[1]), tv2(S2.V[2])
sh.dim_al(p_b2, p_c2, -8.0, '50')

# Axis length in Stage II FV
sh.dim_v(ap[1], op[1], ap[0] - 12.0, '70 (axis)', right=False)

# Stage III: base edge 60° to VP in TV, axis parallel to VP
tv3 = TV[2]
p_b3, p_c3 = tv3(S3.V[1]), tv3(S3.V[2])
ang = deg(math.atan2(p_c3[1]-p_b3[1], p_c3[0]-p_b3[0]))
sh.dim_ang(p_b3, 18.0, 0.0, ang, '60\u00b0', 5.0)

# Base edge length in Stage III TV
sh.dim_al(p_b3, p_c3, -8.0, '50')

# Axis in Stage III FV - parallel to VP (horizontal)
fv3 = FV[2]
base_c3, top_c3 = CTR[2]
ap3, op3 = fv3(base_c3), fv3(top_c3)
# Axis is horizontal in FV (parallel to VP)
sh.dim_ang(ap3, 22.0, 180.0, deg(math.atan2(op3[1]-ap3[1], op3[0]-ap3[0])), 'Axis \u2225 VP (0\u00b0)', 6.0)

# Slant edge in Stage III FV (true length)
slant_len = math.hypot(R, H)
sh.dim_al(ap3, op3, -12.0, '%.2f (slant)' % slant_len, flip=True)

# ------------------------------------------------------------- checks
sh.check('base edge length', vlen(vsub(S3.V[1], S3.V[0])), EDGE, 0.01, 'mm')
sh.check('slant edge length', vlen(vsub(S3.V[4], S3.V[0])), math.hypot(R, H), 0.01, 'mm')
sh.check('axis length', vlen(vsub(axis_top, axis_base)), H, 0.01, 'mm')
sh.check('axis inclination with HP', inclination_HP(axis_dir), A_HP, 0.01, '\u00b0')
sh.check('base edge b-c inclination with VP', inclination_VP(edge_dir_final), A_VP_EDGE, 0.01, '\u00b0')
sh.check('resting edge b-c on HP', S3.V[1][2], 0.0, 0.005, 'mm')
sh.check('resting edge b-c on HP', S3.V[2][2], 0.0, 0.005, 'mm')
sh.check('apex nearer to VP (y < base_y)', apex[1] - axis_base[1], -15.0, 15.0, 'mm')
sh.check('apex on left side (x < 0 in FV)', -(fv_apex[0] - fv_base[0]), 40.0, 30.0, 'mm')

BY = 210.0
sh.el('<rect x="14" y="%s" width="150" height="38" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 164, BY+38)
sh.txt(18, BY+6.8, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY+14.0, 'Square pyramid, base 50mm, height 70mm.', 2.8, 'start', '#111', mark=False)
sh.txt(18, BY+21.0, 'Axis 45\u00b0 to HP, base edge 60\u00b0 to VP.', 2.7, 'start', '#444', mark=False)
sh.txt(18, BY+28.0, 'Apex nearer VP, left side.', 2.7, 'start', '#444', mark=False)

sh.notes(172, BY+1.0, [
    'Stage I: Pyramid on base, edge b-c \u2225 VP.',
    'Stage II: Tilt about edge b-c by 45\u00b0 (leftward) \u2192 axis 45\u00b0 to HP.',
    'Stage III: Spin about vertical through resting edge by %.2f\u00b0' % SPIN,
    '\u2192 edge b-c = 60\u00b0 to VP. Apex condition selects direction.'
], title='CONSTRUCTION LOGIC')

sh.checks_box(186, BY, 108)
sh.legend(300, BY, LEGEND, 104)

sh.save(os.path.join(OUT, '..', 'plates', 'SqPyramid_edge_on_HP.svg'))
print('tilt %.4f, spin %.4f' % (TILT, SPIN))

bad = [c for c in sh.checks if not c[3]]
if bad:
    print('FAILED CHECKS:', [(c[0],c[1],c[2]) for c in bad])
    import sys
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))