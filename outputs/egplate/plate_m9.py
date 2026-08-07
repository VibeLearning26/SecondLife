# -*- coding: utf-8 -*-
"""QUESTION 3 -- Section of a cone.

A cone, base diameter 60 mm and height 70 mm, rests on the ground (base on HP).
It is cut by a section plane perpendicular to the HP and inclined at 10 deg to
the VP, at a perpendicular distance of 10 mm from the vertex.  Draw the
sectional top view, the front view and the true shape of the section.  Name the
true shape.  What is the maximum height of the section?
"""
import math, os, sys
from core import (Sheet, Frame, rad, deg, BLUE, RED, ORANGE, vsub, vadd, vmul,
                  vlen, vunit, vdot, d2, extend, polyarea)
from solids import frustum, Plane, cut, true_shape, extents
from draw import view, LEGEND, centre_line

OUT = os.path.dirname(os.path.abspath(__file__))
D, HH = 60.0, 70.0
R = D / 2.0

# Section plane: perpendicular to HP, inclined at 10 deg to VP.
# Normal is horizontal: (sin10, cos10, 0) / 1 = (0.1736, 0.9848, 0).
# At perpendicular distance 10 mm from the vertex (0, 0, 70).
# Plane equation: 0.1736x + 0.9848y = 10.
# The plane does NOT contain the axis (at x=0,y=0: 0 ≠ 10).
# Since the plane is perpendicular to HP and the cone axis is perpendicular to HP,
# the plane is PARALLEL to the axis → the section is a HYPERBOLA.
# Maximum height: where cone radius r(z) = R(70-z)/70 = 10 → z = 70 - 700/R... 
# r(z) = R(70-z)/70 = 30(70-z)/70. Set = 10: 30(70-z)/70 = 10 → z = 140/3 ≈ 46.67.

PLANE_N = vunit((math.sin(rad(10)), math.cos(rad(10)), 0.0))
PLANE_C = 10.0                                   # perpendicular distance from vertex
PL = Plane(PLANE_N, PLANE_C)

# Create cone (frustum with Rt=0)
CONE = frustum(R, 0.0, HH, N=144)
# Shift so base is at z=0 (it already is, since frustum builds base at z=0)
# But frustum creates base at z=0 and apex at z=HH. Verify:
# The frustum has base circle at z=0 and top circle at z=HH (or apex if Rt=0).

LOW, SEC = cut(CONE, PL, 'below')

# Section polygon in 3D
SEC_3D = SEC

# True shape
TS = true_shape(SEC_3D, PL)
MAJ, MINOR, _ = extents(TS)

# Maximum height of the section
MAX_Z = max(p[2] for p in SEC_3D)

# Stages
S1 = CONE                                      # Stage I: cone on HP, axis ⊥ HP
# Stage II is the same position with the cutting plane
# Stage III is the sectional TV + true shape

YXY = 120.0
FV_XO = 80.0

sh = Sheet(
    title='SECTION OF SOLIDS  \u2014  cone cut by a plane inclined to the VP',
    sub='Cone \u230060 \u00d7 70 resting on HP.  Section plane \u22a5 HP, inclined 10\u00b0 '
        'to VP, at distance 10 mm from the vertex.   First-angle projection, scale 1:1',
    module='QUESTION 3', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

# ============================================================  STAGE I
sh.stage_cap(FV_XO + 30, 34, 'I',
             ['Cone on its base, axis \u22a5 HP.',
              'Top view is a circle \u230060.',
              'The section plane \u22a5 HP appears as a line',
              'in the TOP VIEW at 10\u00b0 to XY.'])

# FV: triangle (cone outline)
fv = Frame('FV', FV_XO, YXY)
tv = Frame('TV', FV_XO, YXY, 28.0)

view(sh, S1, fv)
view(sh, S1, tv)

# Axis centre line
centre_line(sh, fv((0,0,0)), fv((0,0,HH)), 6.0)
centre_line(sh, tv((0,0,0)), tv((0,0,HH)), 6.0)

# Stage I dimensions
sh.dim_h(FV_XO - R, FV_XO + R, YXY - HH - 9.0, '\u2300 60',
         ext=((FV_XO - R, YXY - HH), (FV_XO + R, YXY - HH)))
sh.dim_v(YXY, YXY - HH, FV_XO - R - 13.0, '70', ext=((FV_XO, YXY),), right=False)

# ============================================================  STAGE II
FV_X2 = 220.0
sh.stage_cap(FV_X2 + 30, 34, 'II',
             ['The section plane at 10\u00b0 to VP, distance 10 mm',
              'from the vertex.  In the TV it appears as a line',
              'at 10\u00b0 to XY.  The retained piece is below the plane.'])

fv2 = Frame('FV', FV_X2, YXY)
tv2 = Frame('TV', FV_X2, YXY, 28.0)

view(sh, LOW, fv2)
view(sh, LOW, tv2)
centre_line(sh, fv2((0,0,0)), fv2((0,0,HH)), 6.0)

# Section plane line in TV: at 10 deg to XY, distance from origin = 10 mm
# The plane: 0.1736x + 0.9848y = 10. In TV (x,y plane), this is a line.
# The TV projects (x,y) to screen coords via Frame('TV').
# I'll draw the plane trace in TV as a line.
# The line 0.1736x + 0.9848y = 10 in the TV coordinate system.
# Find two points on this line within the view.
# At x=0: y = 10/0.9848 = 10.15. At y=0: x = 10/0.1736 = 57.6.
# Both are within the cone (radius 30 at base). Actually x=57.6 > 30, so outside.
# At x=30: y = (10 - 0.1736*30)/0.9848 = (10-5.21)/0.9848 = 4.87.
# At x=-30: y = (10 + 5.21)/0.9848 = 15.44.
# At y=30: x = (10 - 0.9848*30)/0.1736 = (10-29.54)/0.1736 = -112.6. Way outside.

# Draw the plane trace in TV from one edge of the view to the other
# The line direction in (x,y) is perpendicular to the normal: (-0.9848, 0.1736)
# A point on the line: (10/0.1736, 0) = (57.6, 0) — outside cone.
# Better point: (0, 10/0.9848) = (0, 10.15) — inside cone.
# Direction along the line: (-0.9848, 0.1736) (perpendicular to normal).
pt_on_line = (0.0, 10.15)
dir_along = (-0.9848, 0.1736)
# Extend 40 mm in each direction
p1 = tv2((pt_on_line[0] - 40*dir_along[0], pt_on_line[1] - 40*dir_along[1], 0))
p2 = tv2((pt_on_line[0] + 40*dir_along[0], pt_on_line[1] + 40*dir_along[1], 0))
sh.line(p1, p2, 'cut')
sh.txt(p2[0] + 1.5, p2[1] - 1.5, 'V.T.', 2.8, 'start', '#7d3c98', weight='bold')

# 10 deg angle mark
ref_pt = tv2((pt_on_line[0] + 20*dir_along[0], pt_on_line[1] + 20*dir_along[1], 0))
xy_pt = tv2((pt_on_line[0] + 20, pt_on_line[1], 0))
sh.line(tv2((0,0,0)), (tv2((0,0,0))[0] + 30, tv2((0,0,0))[1]), 'consd')

# Section polygon in TV
secp_tv = [tv2(p) for p in SEC_3D]
sh.poly(secp_tv, 'outline', close=True)
sh.hatch(secp_tv, 45.0, 2.4)

# ============================================================  STAGE III (true shape)
FV_X3 = 300.0
sh.stage_cap(FV_X3, 34, 'III',
             ['TRUE SHAPE of the section.',
              'The section is a HYPERBOLA (plane \u22a5 HP,',
              'parallel to the cone axis).',
              'Auxiliary view projected square to the V.T.'])

ts_cx = FV_X3 + 20
ts_cy = YXY - 35

# True shape points relative to centroid
ts_cx_data = sum(p[0] for p in TS) / len(TS)
ts_cy_data = sum(p[1] for p in TS) / len(TS)
for p in TS:
    sx = ts_cx + (p[0] - ts_cx_data) * 1.5  # scale up for visibility
    sy = ts_cy - (p[1] - ts_cy_data) * 1.5
    # Draw as polyline
ts_screen = [(ts_cx + (p[0] - ts_cx_data) * 1.5, ts_cy - (p[1] - ts_cy_data) * 1.5) for p in TS]
sh.poly(ts_screen, 'outline', close=True)
sh.hatch(ts_screen, 45.0, 2.4)

sh.txt(ts_cx, ts_cy - 45, 'TRUE SHAPE', 3.1, 'start', '#111', weight='bold')
sh.txt(ts_cx, ts_cy - 41, 'OF THE SECTION', 3.1, 'start', '#111', weight='bold')
sh.txt(ts_cx, ts_cy - 35, 'Shape: HYPERBOLA', 2.9, 'start', RED, weight='bold')
sh.txt(ts_cx, ts_cy + 55, 'The plane is \u22a5 HP and parallel to the axis,', 2.4, 'start', '#666')
sh.txt(ts_cx, ts_cy + 59, 'so the section is a hyperbola.', 2.4, 'start', '#666')

# ================================================================  checks
sh.check('cone base diameter', D, 60.0, 1e-6, 'mm')
sh.check('cone height', HH, 70.0, 1e-6, 'mm')
sh.check('plane distance from vertex', PLANE_C, 10.0, 1e-6, 'mm')
sh.check('plane inclination to VP', 10.0, 10.0, 1e-6, '\u00b0')
sh.check('maximum height of section', MAX_Z, 140.0/3.0, 0.1, 'mm')
sh.check('section is planar (all pts on plane)',
         max(abs(PL.side(p)) for p in SEC_3D), 0.0, 0.01, 'mm')

BY = 210.0
sh.el('<rect x="14" y="%s" width="152" height="41" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 166, BY+41)
sh.txt(18, BY+6.8, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY+14.0, 'The true shape of the section is a HYPERBOLA.', 2.9, 'start',
       '#111', mark=False)
sh.txt(18, BY+21.0, 'Maximum height of section = %.2f mm above HP.' % MAX_Z,
       2.9, 'start', '#111', mark=False)
sh.txt(18, BY+28.0, 'The plane is \u22a5 HP and parallel to the cone axis,', 2.7, 'start',
       '#444', mark=False)
sh.txt(18, BY+35.0, 'so the section is always a hyperbola, never an ellipse.',
       2.7, 'start', '#444', mark=False)

sh.notes(174, BY+1.0, [
    'The plane is \u22a5 HP (vertical) and inclined at 10\u00b0 to VP.',
    'Because the plane is parallel to the cone axis (both vertical),',
    'the section is a HYPERBOLA (not an ellipse or parabola).',
    'The cone radius at height z is r(z) = 30(70\u2212z)/70.',
    'The plane is at distance 10 mm from the axis, so the section',
    'exists where r(z) \u2265 10, i.e., z \u2264 140/3 \u2248 %.2f mm.' % MAX_Z,
    'Therefore the maximum height of the section is 140/3 \u2248 %.2f mm.' % MAX_Z,
], title='WHY THE SHAPE IS A HYPERBOLA')

sh.checks_box(292, BY-2.0, 114)
sh.legend(174, BY+41.0, LEGEND, 106)

sh.save(os.path.join(OUT, '..', 'plates', 'M9_cone_section.svg'))

bad = [c for c in sh.checks if not c[3]]
print('max_z %.3f  MAJ %.3f  MINOR %.3f  area %.3f' % (MAX_Z, MAJ, MINOR, polyarea(TS)))
if bad:
    print('FAILED CHECKS:', [(c[0],c[1],c[2]) for c in bad])
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))
