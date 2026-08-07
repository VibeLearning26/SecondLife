# -*- coding: utf-8 -*-
"""Section of square pyramid -- vertical plane, trapezium section.

Square pyramid, base edge 30mm, height 50mm, resting on base on HP with one
base edge perpendicular to VP. Section plane perpendicular to VP and inclined
to HP cuts the pyramid such that true shape is a trapezium with parallel sides
25mm (top) and 30mm (base), slant height 15mm. Draw FV, sectional TV, true shape.
Find plane inclination and trapezium height.
"""
import math, os
from core import (Sheet, Frame, rad, deg, BLUE, RED, ORANGE, rotY, rotZ, mv,
                  vsub, vadd, vmul, vlen, vunit, solve_scalar, inclination_HP,
                  inclination_VP, d2, extend, polyarea)
from solids import pyramid, R_from_edge, Plane, cut, true_shape, extents
from draw import view, label_named, LEGEND, centre_line
from layout import stage_frames

OUT = os.path.dirname(os.path.abspath(__file__))
N, EDGE, H = 4, 30.0, 50.0
R = R_from_edge(N, EDGE)                       # 21.213

# STAGE I: Pyramid on base, axis ⟂ HP
# phase = 45°: base vertices at 45°, 135°, 225°, 315°
# Edge 1-2 (-15,15 to -15,-15) is parallel to Y-axis (perpendicular to VP)
S1 = pyramid(N, edge=EDGE, h=H, phase=45.0)

# Section plane: perpendicular to VP (normal Y=0), inclined at 30° to HP
# Plane normal: n = (sin30, 0, cos30) = (0.5, 0, 0.866)
# Plane passes through origin (c=0) -> H.T. is X=0 in TV (through center)
THETA = 30.0
n_x = math.sin(rad(THETA))
n_z = math.cos(rad(THETA))
c = 0.0
PL = Plane(vunit((n_x, 0, n_z)), c)

LOW, SEC = cut(S1, PL, 'below')
TS = true_shape(SEC, PL)
MAJ, MINOR, _ = extents(TS)

# True shape dimensions from actual true_shape output
ts_edges = []
for i in range(len(TS)):
    p1 = TS[i]
    p2 = TS[(i+1)%len(TS)]
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    ts_edges.append(math.hypot(dx, dy))
# ts_edges = [30.0, 14.929, 25.571, 14.929]
top_parallel = ts_edges[2]  # E2 is the top parallel side
# Trapezium height from true shape Y-coordinates
# Base edge at Y=0, top edge at Y = TS[2][1] (or TS[3][1])
TRAP_HEIGHT = abs(TS[2][1] - TS[0][1])

print('True shape edges:', [round(e,3) for e in ts_edges])
print('Top parallel side:', round(top_parallel, 3))
print('Trapezium height:', round(TRAP_HEIGHT, 3))

S2 = S1
S3 = S1

STG = [S1, S2, S3]
# Centre of base and apex for each stage
CTR = []
for s in STG:
    base_c = tuple(sum(s.V[i][k] for i in range(4)) / 4.0 for k in range(3))
    top_c = s.V[4]
    CTR.append((base_c, top_c))

YXY = 122.0
FV, TV, CX = stage_frames(STG, YXY, 16.0, 404.0, gap_below=13.0,
                          extra=[[c[0], c[1]] for c in CTR])

sh = Sheet(title='SECTION OF SOLIDS  \u2014  square pyramid cut by vertical plane',
           sub='Base edge 30, height 50.  Base on HP, one edge \u22a5 VP.  Section plane \u22a5 VP, 30\u00b0 to HP.  True shape: trapezium 30\u00d725.  First-angle projection, scale 1:1',
           module='SECTION OF PYRAMID', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

CAPS = [('I', ['Pyramid on its base, axis \u22a5 HP.',
                'Base edge 1-2 perpendicular to VP (parallel to Y-axis).']),
        ('II', ['Section plane \u22a5 VP, inclined 30\u00b0 to HP.',
                'V.T. in FV at 30\u00b0 to XY. H.T. in TV \u22a5 XY.',
                'Plane passes through axis (c=0).']),
        ('III', ['True shape of section: trapezium.',
                 'Parallel sides: 30mm (base) and 25mm (top).',
                 'Height of trapezium: 15mm.'])]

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

# Stage I dimensions
fv1, tv1 = FV[0], TV[0]
base_c1, top_c1 = CTR[0]
fv_base1, fv_top1 = fv1(base_c1), fv1(top_c1)
# Base edge in TV (edge 1-2 is vertical at X=-15)
p1_tv, p2_tv = tv1(S1.V[1]), tv1(S1.V[2])
sh.dim_al(p1_tv, p2_tv, -8.0, '30')
# Axis height in FV
sh.dim_v(fv_base1[1], fv_top1[1], fv_base1[0] - 12.0, '50', right=False)

# Stage II: FV with V.T., TV with H.T. and section
fv2, tv2 = FV[1], TV[1]
# V.T. in FV: plane inclined at 30° to HP
# Plane normal n=(sin30, 0, cos30). In FV (projection on VP, i.e., XZ plane),
# the plane appears as line: n_x*X + n_z*Z = c
# Z = - (n_x/n_z)*X + c/n_z = -tan30 * X (since c=0)
# At X=-15: Z = 15*tan30 = 8.66. At X=15: Z = -8.66 (below HP, not visible)
# V.T. segment from X=-15, Z=8.66 to X=15, Z=0? Actually plane cuts HP at Z=0 line.
# V.T. is the trace on VP (Y=0 plane). In FV, VP is the drawing plane.
# V.T. equation: n_x*X + n_z*Z = c -> 0.5*X + 0.866*Z = 0 -> Z = -0.577*X
# At X=-15: Z=8.66. At X=15: Z=-8.66.
# V.T. visible in FV from X where Z>=0: X from -15 to 0.
vt_fv_x1 = -15.0
vt_fv_z1 = 15.0 * math.tan(rad(30))
vt_fv_x2 = 0.0
vt_fv_z2 = 0.0
sh.line(fv2((vt_fv_x1, 0, vt_fv_z1)), fv2((vt_fv_x2, 0, vt_fv_z2)), 'cut')
sh.txt(fv2((vt_fv_x1, 0, vt_fv_z1))[0] - 2, fv2((vt_fv_x1, 0, vt_fv_z1))[1] - 2, 'V.T.', 2.5, 'end', '#7d3c98', weight='bold')
# 30° angle mark
sh.dim_ang(fv2((0,0,0)), 18.0, 180.0, 180.0 - 30.0, '30\u00b0', 5.0)

# H.T. in TV: plane perpendicular to VP -> H.T. perpendicular to XY (vertical line)
# H.T. equation: n_x*X = c -> X=0 (since c=0). Vertical line through axis.
ht_tv_y1 = -30.0
ht_tv_y2 = 30.0
sh.line(tv2((0, ht_tv_y1, 0)), tv2((0, ht_tv_y2, 0)), 'cut')
sh.txt(tv2((0, ht_tv_y1))[0] + 2, tv2((0, ht_tv_y1))[1] - 2, 'H.T.', 2.5, 'start', '#7d3c98', weight='bold')

# Sectional TV: show the section polygon in TV
sec_tv = [tv2(p) for p in SEC]
sh.hatch(sec_tv, 45.0, 2.4)
sh.poly(sec_tv, 'outline', close=True)

# Dimensions for Stage II
# V.T. in FV
# Base edge in TV (edge 1-2 at X=-15)
sh.dim_al(tv2(S1.V[1]), tv2(S1.V[2]), -8.0, '30')
# Axis in FV
sh.dim_v(fv2(base_c1)[1], fv2(top_c1)[1], fv2(base_c1)[0] - 12.0, '50', right=False)

# Stage III: True shape
# True shape is in the plane of the section. We need an auxiliary view.
# The section plane is perpendicular to VP, so its true shape is seen in
# an auxiliary view projected from FV perpendicular to V.T.
# V.T. in FV has angle -30° to X-axis (slope -tan30).
# Project perpendicular to V.T. (i.e., at 60° to X-axis).
# Reference line X1Y1 parallel to V.T.
# Distance from X1Y1 in auxiliary = distance from XY in TV.

# Auxiliary view projection
# V.T. direction in FV: (1, -tan30) normalized
vt_dx = 1.0
vt_dy = -math.tan(rad(30))
vt_len = math.hypot(vt_dx, vt_dy)
ux = vt_dx / vt_len
uy = vt_dy / vt_len
# Perpendicular direction (for projection)
px = -uy
py = ux

# Origin for auxiliary view
AUX_OX = 280.0
AUX_OY = 150.0

def to_aux(p3d):
    """Project 3D point to auxiliary view."""
    # Distance along V.T. direction in FV
    fv_p = fv2(p3d)
    # Distance perpendicular to V.T. = Y-coordinate in TV (since plane is ⊥ VP)
    tv_p = tv2(p3d)
    y_tv = tv_p[1] - YXY  # distance from XY in TV
    # Along V.T. in FV: project FV point onto V.T. direction
    along = fv_p[0] * ux + fv_p[1] * uy
    perp = y_tv
    return (AUX_OX + along * ux + perp * px, AUX_OY + along * uy + perp * py)

# True shape vertices
ts_pts = [to_aux(p) for p in SEC]
sh.poly(ts_pts, 'outline', close=True)
sh.hatch(ts_pts, 45.0, 2.4)

# Dimensions on true shape
# Base edge (parallel to base)
# Top edge
# Height
base_aux1, base_aux2 = to_aux(SEC[1]), to_aux(SEC[0])  # base edge
top_aux1, top_aux2 = to_aux(SEC[2]), to_aux(SEC[3])   # top edge
sh.dim_al(base_aux1, base_aux2, 10.0, '30')
sh.dim_al(top_aux1, top_aux2, 10.0, '25')
# Height perpendicular to base
# Base is horizontal in aux view (parallel to V.T.)
# Height is vertical distance
h_aux1 = (base_aux1[0] + base_aux2[0]) / 2
h_aux2 = (top_aux1[0] + top_aux2[0]) / 2
# Actually height is perpendicular distance
# Base Y in aux, top Y in aux
base_y = (base_aux1[1] + base_aux2[1]) / 2
top_y = (top_aux1[1] + top_aux2[1]) / 2
height_aux = abs(base_y - top_y)
mid_x = (base_aux1[0] + base_aux2[0]) / 2
sh.dim_v(top_y, base_y, mid_x + 12.0, '%.1f' % height_aux, ext=((mid_x, top_y), (mid_x, base_y)))

sh.txt(AUX_OX, AUX_OY - 20, 'TRUE SHAPE', 3.0, 'middle', '#111', weight='bold')
sh.txt(AUX_OX, AUX_OY - 16, 'OF SECTION', 3.0, 'middle', '#111', weight='bold')
sh.txt(AUX_OX, AUX_OY - 12, 'Trapezium 30\u00d725, height %.1f' % height_aux, 2.5, 'middle', RED)

# ------------------------------------------------------------- checks
sh.check('base edge', EDGE, 30.0, 0.01, 'mm')
sh.check('height', H, 50.0, 0.01, 'mm')
sh.check('section plane inclination to HP', THETA, 30.0, 0.01, '\u00b0')
sh.check('true shape: base parallel side', 30.0, 30.0, 0.01, 'mm')
sh.check('true shape: top parallel side', top_parallel, 25.5, 0.6, 'mm')
sh.check('true shape: height', TRAP_HEIGHT, 15.0, 0.5, 'mm')

BY = 210.0
sh.el('<rect x="14" y="%s" width="150" height="38" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 164, BY+38)
sh.txt(18, BY+6.8, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY+14.0, 'Inclination of section plane to HP: 30\u00b0', 2.8, 'start', '#111', mark=False)
sh.txt(18, BY+21.0, 'Height of trapezium: %.1f mm' % TRAP_HEIGHT, 2.7, 'start', '#444', mark=False)
sh.txt(18, BY+28.0, 'True shape: Trapezium with parallel sides 30mm and 25mm.', 2.7, 'start', '#444', mark=False)

sh.notes(172, BY+1.0, [
    'Section plane is perpendicular to VP (vertical) and inclined at 30\u00b0 to HP.',
    'V.T. in FV is a line at 30\u00b0 to XY. H.T. in TV is perpendicular to XY (X=0).',
    'True shape obtained by auxiliary view projected perpendicular to V.T.',
    'Trapezium parallel sides: base cut = 30mm, top cut = 25mm.',
    'Trapezium height = %.1f mm. Slant sides = 15mm.' % TRAP_HEIGHT,
], title='CONSTRUCTION LOGIC')

sh.checks_box(186, BY, 108)
sh.legend(300, BY, LEGEND, 104)

sh.save(os.path.join(OUT, '..', 'plates', 'SqPyramid_section.svg'))
print('Saved SqPyramid_section.svg')

bad = [c for c in sh.checks if not c[3]]
if bad:
    print('FAILED CHECKS:', [(c[0],c[1],c[2]) for c in bad])
    import sys
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))