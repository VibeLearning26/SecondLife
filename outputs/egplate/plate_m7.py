# -*- coding: utf-8 -*-
"""QUESTION 4 -- Development of a truncated cylinder.

A vertical cylinder, 75 mm diameter and 95 mm height, is cut by a section plane
perpendicular to the VP and inclined at 45 deg to the axis, passing through the
left end of the horizontal diameter of the top face.  Develop the lateral surface
of the truncated cylinder.

Layout matches the textbook: FV + TV on the left half, development on the right.
"""
import math, os, sys
from core import (Sheet, rad, deg, BLUE, RED, ORANGE, vdot, vlen, vunit,
                  d2, extend, polyarea, STYLE, f)
from draw import LEGEND

OUT = os.path.dirname(os.path.abspath(__file__))
D, HH = 75.0, 95.0
R = D / 2.0
CIRC = math.pi * D
PLANE_C = 57.5                                   # x + z = 57.5

NG = 12                                          # generators for development
YXY = 118.0

sh = Sheet(
    title='DEVELOPMENT OF SURFACES  \u2014  truncated cylinder',
    sub='Cylinder \u230075 \u00d7 95, cut by plane \u22a5 VP at 45\u00b0 to axis, '
        'through the left end of the top diameter.   First-angle projection, scale 1:1',
    module='QUESTION 4', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

# ============================================================  LEFT HALF: FV + TV
# FV: cylinder rectangle with V.T. line
FV_X = 80.0                                       # FV centre x
x0, x1 = FV_X - R, FV_X + R
z0, z1 = YXY, YXY - HH

# Cylinder outline
sh.line((x0, z0), (x1, z0), 'outline')          # base
sh.line((x0, z1), (x1, z1), 'outline')          # top
sh.line((x0, z0), (x0, z1), 'outline')          # left
sh.line((x1, z0), (x1, z1), 'outline')          # right
sh.line((FV_X, z0 - 4), (FV_X, z1 + 4), 'centre')

# V.T. line: from left end of top (-R, 95) down to right at 45 deg
vt_l = (x0, z1)                                  # left end of top = (-R, yxy-95)
vt_r = (x1, YXY - (PLANE_C - R))                # right end at z = 57.5 - 37.5 = 20
vt_ext_l = (vt_l[0] - 10, vt_l[1] + 10)
vt_ext_r = (vt_r[0] + 10, vt_r[1] - 10)
sh.line(vt_ext_l, vt_ext_r, 'cut')
sh.txt(vt_ext_l[0] - 1.6, vt_ext_l[1] + 1.6, 'V.T.', 2.8, 'end', '#7d3c98', weight='bold')

# 45 deg angle mark
sh.line((FV_X, YXY - PLANE_C), (FV_X + 22, YXY - PLANE_C), 'consd')
sh.dim_ang((FV_X, YXY - PLANE_C), 18.0, 0.0, -45.0, '45\u00b0', 6.0)

# Label the left and right ends
sh.label(vt_l, "a\u2032", prefer=((-1, -1),), size=2.5, col=BLUE, italic=True)
sh.label(vt_r, "b\u2032", prefer=((1, 1),), size=2.5, col=BLUE, italic=True)

# Stage label
sh.stage_cap(FV_X, 32, 'I',
             ['Cylinder standing on HP, axis \u22a5 HP.',
              'The section plane \u22a5 VP appears in the FV as V.T.',
              'at 45\u00b0 to the axis, through the left end of the',
              'top diameter.  The top view is SECTIONAL.'])

# TV: circle (sectional, hatched)
TV_Y = YXY + 24.0
sh.circ((FV_X, TV_Y), R, 'outline')
sh.line((FV_X - R - 4, TV_Y), (FV_X + R + 4, TV_Y), 'centre')
sh.line((FV_X, TV_Y - R - 4), (FV_X, TV_Y + R + 4), 'centre')
sh.label((FV_X, TV_Y), "o", prefer=((1, -1),), size=2.5, col=BLUE, italic=True)
sh.label((FV_X - R, TV_Y), "a", prefer=((-1, 0),), size=2.5, col=BLUE, italic=True)
sh.label((FV_X + R, TV_Y), "b", prefer=((1, 0),), size=2.5, col=BLUE, italic=True)

# Stage I dimensions
sh.dim_h(x0, x1, z1 - 9.0, '\u2300 75', ext=((x0, z1), (x1, z1)))
sh.dim_v(z0, z1, x0 - 13.0, '95', ext=((x0, z0),), right=False)

# ============================================================  RIGHT HALF: DEVELOPMENT
DEV_X = 240.0                                     # development left edge
DEV_W = CIRC                                      # 235.62
DEV_H = HH

sh.stage_cap(DEV_X + DEV_W / 2, 32, 'II',
             ['DEVELOPMENT.  Unroll the lateral surface:',
              'stretchout length = \u03c0D = \u03c0 \u00d7 75 = %.2f mm.' % CIRC,
              'Divide into 12 equal parts (generators A\u2013L).',
              'Set off cut heights from the FV and join 1\u201312.'])

# Development: rectangle with sinusoidal top edge
dev_base = YXY
gen_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'A']

# Bottom line (base)
sh.line((DEV_X, dev_base), (DEV_X + DEV_W, dev_base), 'outline')
# Left seam (full height)
sh.line((DEV_X, dev_base), (DEV_X, dev_base - HH), 'outline')
# Right seam (full height)
sh.line((DEV_X + DEV_W, dev_base), (DEV_X + DEV_W, dev_base - HH), 'outline')

# Sinusoidal top edge with generators
pts_top = []
for i in range(NG + 1):
    phi = 2 * math.pi * i / NG
    x_gen = DEV_X + CIRC * i / NG
    z_cut = PLANE_C - R * math.cos(phi)
    z_cut = max(0.0, min(HH, z_cut))
    pts_top.append((x_gen, dev_base - z_cut))

# Draw the top edge as a smooth curve
sh.poly(pts_top, 'outline', close=False)

# Draw generators and labels
for i in range(NG + 1):
    phi = 2 * math.pi * i / NG
    x_gen = DEV_X + CIRC * i / NG
    z_cut = PLANE_C - R * math.cos(phi)
    z_cut = max(0.0, min(HH, z_cut))
    # Generator line from base to cut point
    sh.line((x_gen, dev_base), (x_gen, dev_base - z_cut), 'gen', mark=False)
    # Label at top
    sh.txt(x_gen, dev_base - z_cut - 3.5, gen_labels[i], 2.4, 'middle', BLUE)
    # Number at cut point
    if i < NG:
        sh.txt(x_gen + 4, dev_base - z_cut + 3.5, str(i + 1), 2.2, 'start', RED)

# Centre line
sh.line((DEV_X + DEV_W / 2, dev_base + 4),
        (DEV_X + DEV_W / 2, dev_base - DEV_H - 4), 'centre')

# Dimensions on development
sh.dim_h(DEV_X, DEV_X + DEV_W, dev_base + 12.0,
         'STRETCHOUT LENGTH = \u03c0 \u00d7 75 = %.2f' % CIRC)
sh.dim_v(dev_base, dev_base - HH, DEV_X - 12.0, '95',
         ext=((DEV_X, dev_base),), right=False)
sh.dim_v(dev_base, dev_base - (PLANE_C - R), DEV_X + DEV_W + 12.0,
         '%.1f' % (PLANE_C - R), ext=((DEV_X + DEV_W, dev_base),))

# ================================================================  checks
sh.check('cylinder diameter', D, 75.0, 1e-6, 'mm')
sh.check('cylinder height', HH, 95.0, 1e-6, 'mm')
sh.check('circumference', CIRC, math.pi * D, 0.01, 'mm')
sh.check('cut height at left end (\u03c6=\u03c0)', PLANE_C + R, 95.0, 0.01, 'mm')
sh.check('cut height at right end (\u03c6=0)', PLANE_C - R, 20.0, 0.01, 'mm')
sh.check('cut height at front/back (\u03c6=\u03c0/2)', PLANE_C, 57.5, 0.01, 'mm')
sh.check('plane passes through left end of top diameter',
         abs(PLANE_C + R - HH), 0.0, 0.001, 'mm')

BY = 210.0
sh.el('<rect x="14" y="%s" width="150" height="38" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 164, BY + 38)
sh.txt(18, BY + 6.8, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY + 14.0, 'Development = rectangle \u03c0D \u00d7 95 with', 2.8, 'start',
       '#111', mark=False)
sh.txt(18, BY + 21.0, 'sinusoidal top edge, min height 20 mm, max 95 mm.',
       2.8, 'start', '#111', mark=False)
sh.txt(18, BY + 28.0, 'Seam along the left generator (\u03c6 = 0).',
       2.6, 'start', '#444', mark=False)
sh.txt(18, BY + 35.0, 'Cut heights: z = 57.5 \u2212 R cos \u03c6.',
       2.6, 'start', '#444', mark=False)

sh.notes(172, BY + 1.0, [
    'The section plane is \u22a5 VP and inclined at 45\u00b0 to the axis.',
    'In the FV it appears as the line V.T. from (\u2013R, 95) to (R, 20).',
    'At angle \u03c6 on the base circle, the cut height is z = 57.5 \u2212 R cos \u03c6.',
    'Minimum cut = 20 mm (right side, \u03c6 = 0).  Maximum = 95 mm (left, \u03c6 = \u03c0).',
    'Unrolling the circumference gives a sinusoidal top edge.',
], title='CONSTRUCTION LOGIC')

sh.checks_box(178, BY + 40.0, 108)
sh.legend(298, BY + 40.0, LEGEND, 108)

sh.save(os.path.join(OUT, '..', 'plates', 'M7_cylinder_development.svg'))

bad = [c for c in sh.checks if not c[3]]
print('circumference %.2f  min_cut %.1f  max_cut %.1f' % (CIRC, PLANE_C - R, PLANE_C + R))
if bad:
    print('FAILED CHECKS:', [(c[0],c[1],c[2]) for c in bad])
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))
