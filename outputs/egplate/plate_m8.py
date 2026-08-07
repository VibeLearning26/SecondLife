# -*- coding: utf-8 -*-
"""QUESTION 5 -- Isometric view of composite solids.

A square slab of 60 mm side and 15 mm height forms the base.  A second square
slab of 45 mm side and 24 mm height is centred on top of it.  A right circular
cone of base diameter 40 mm and height 60 mm is placed on top of the second slab.
All axes are coincident (same vertical centre line).  Draw the isometric view.

Layout matches the textbook: orthographic (FV + TV) on the LEFT, isometric on RIGHT.
"""
import math, os, sys
from core import (Sheet, rad, deg, BLUE, RED, ORANGE, vunit, vdot, d2, extend,
                  STYLE, f)
from solids import iso, ISO_M
from draw import LEGEND

OUT = os.path.dirname(os.path.abspath(__file__))

S1_side, S1_h = 60.0, 15.0
S2_side, S2_h = 45.0, 24.0
C_dia, C_h = 40.0, 60.0
C_R = C_dia / 2.0
TOTAL_H = S1_h + S2_h + C_h

FORESH = math.sqrt(2.0 / 3.0)

# --------------------------------------------------- fit isometric to right half
corners = []
for x in (-S1_side/2, S1_side/2):
    for y in (-S1_side/2, S1_side/2):
        for z in (0.0, S1_h, S1_h + S2_h):
            corners.append(iso((x, y, z)))
for k in range(48):
    th = 2 * math.pi * k / 48
    corners.append(iso((C_R*math.cos(th), C_R*math.sin(th), S1_h+S2_h)))
corners.append(iso((0, 0, TOTAL_H)))
xs = [q[0] for q in corners]; ys = [q[1] for q in corners]
bx0, bx1 = min(xs), max(xs); by0, by1 = min(ys), max(ys)
ccx, ccy = 0.5*(bx0+bx1), 0.5*(by0+by1)
# Isometric on the RIGHT half (x: 210..408)
CX, CY = 310.0, 115.0
S = min(185.0/(bx1-bx0), 155.0/(by1-by0))


def P(p):
    q = iso(p)
    return (CX + S*(q[0]-ccx), CY + S*(q[1]-ccy))


sh = Sheet(
    title='ISOMETRIC VIEW  \u2014  composite solids',
    sub='Square slab 60\u00d760\u00d715, square slab 45\u00d745\u00d724 (centred), '
        'right circular cone \u230040 \u00d7 60 (on top).  Axes coincident.  '
        'Isometric view, scale 1:1.',
    module='QUESTION 5', ref='egplate / KTU Engineering Graphics')
sh.frame()

# ============================================================  LEFT HALF: ORTHOGRAPHIC
# --- Front View (stacked rectangles + cone triangle)
FV_CX = 90.0
FV_CY = 118.0
YXY = 118.0
KS = 0.55                                         # orthographic scale
fw1 = S1_side * KS / 2
fh1 = S1_h * KS
fw2 = S2_side * KS / 2
fh2 = S2_h * KS
fc_r = C_R * KS
fc_h = C_h * KS

# Base of FV
fv_base = YXY
# Slab 1
sh.line((FV_CX-fw1, fv_base), (FV_CX+fw1, fv_base), 'outline')
sh.line((FV_CX-fw1, fv_base), (FV_CX-fw1, fv_base-fh1), 'outline')
sh.line((FV_CX+fw1, fv_base), (FV_CX+fw1, fv_base-fh1), 'outline')
sh.line((FV_CX-fw1, fv_base-fh1), (FV_CX+fw1, fv_base-fh1), 'outline')
# Slab 2 (centred)
sh.line((FV_CX-fw2, fv_base-fh1), (FV_CX+fw2, fv_base-fh1), 'outline')
sh.line((FV_CX-fw2, fv_base-fh1), (FV_CX-fw2, fv_base-fh1-fh2), 'outline')
sh.line((FV_CX+fw2, fv_base-fh1), (FV_CX+fw2, fv_base-fh1-fh2), 'outline')
sh.line((FV_CX-fw2, fv_base-fh1-fh2), (FV_CX+fw2, fv_base-fh1-fh2), 'outline')
# Cone (triangle)
cz_b = fv_base - fh1 - fh2
cz_t = cz_b - fc_h
sh.line((FV_CX-fc_r, cz_b), (FV_CX, cz_t), 'outline')
sh.line((FV_CX+fc_r, cz_b), (FV_CX, cz_t), 'outline')
sh.line((FV_CX-fc_r, cz_b), (FV_CX+fc_r, cz_b), 'outline')
sh.line((FV_CX, cz_b), (FV_CX, cz_t+4), 'centre')

# Labels
sh.label((FV_CX-fw1, fv_base), "a", prefer=((-1,1),), size=2.4, col=BLUE, italic=True)
sh.label((FV_CX+fw1, fv_base), "b", prefer=((1,1),), size=2.4, col=BLUE, italic=True)
sh.label((FV_CX-fw2, fv_base-fh1), "e", prefer=((-1,0),), size=2.4, col=BLUE, italic=True)
sh.label((FV_CX+fw2, fv_base-fh1), "f", prefer=((1,0),), size=2.4, col=BLUE, italic=True)
sh.label((FV_CX, cz_t), "o\u2032", prefer=((0,-1),), size=2.4, col=BLUE, italic=True)
sh.label((FV_CX, cz_b), "k\u2032", prefer=((0,1),), size=2.4, col=BLUE, italic=True)

sh.txt(FV_CX, fv_base + 7.0, 'front view', 2.6, 'middle', '#555')

# Stage label
sh.stage_cap(FV_CX, 30, '',
             ['Orthographic views', 'showing the three stacked solids.'])

# --- Top View (concentric squares + circle)
TV_CX, TV_CY = FV_CX, fv_base + fh1 + 56.0
# Slab 1 (outer square)
sh.line((TV_CX-S1_side*KS/2, TV_CY-S1_side*KS/2),
        (TV_CX+S1_side*KS/2, TV_CY-S1_side*KS/2), 'outline')
sh.line((TV_CX-S1_side*KS/2, TV_CY+S1_side*KS/2),
        (TV_CX+S1_side*KS/2, TV_CY+S1_side*KS/2), 'outline')
sh.line((TV_CX-S1_side*KS/2, TV_CY-S1_side*KS/2),
        (TV_CX-S1_side*KS/2, TV_CY+S1_side*KS/2), 'outline')
sh.line((TV_CX+S1_side*KS/2, TV_CY-S1_side*KS/2),
        (TV_CX+S1_side*KS/2, TV_CY+S1_side*KS/2), 'outline')
# Slab 2 (inner square)
sh.line((TV_CX-S2_side*KS/2, TV_CY-S2_side*KS/2),
        (TV_CX+S2_side*KS/2, TV_CY-S2_side*KS/2), 'outline')
sh.line((TV_CX-S2_side*KS/2, TV_CY+S2_side*KS/2),
        (TV_CX+S2_side*KS/2, TV_CY+S2_side*KS/2), 'outline')
sh.line((TV_CX-S2_side*KS/2, TV_CY-S2_side*KS/2),
        (TV_CX-S2_side*KS/2, TV_CY+S2_side*KS/2), 'outline')
sh.line((TV_CX+S2_side*KS/2, TV_CY-S2_side*KS/2),
        (TV_CX+S2_side*KS/2, TV_CY+S2_side*KS/2), 'outline')
# Cone base circle
sh.circ((TV_CX, TV_CY), fc_r, 'outline')
sh.line((TV_CX-fc_r-4, TV_CY), (TV_CX+fc_r+4, TV_CY), 'centre')
sh.line((TV_CX, TV_CY-fc_r-4), (TV_CX, TV_CY+fc_r+4), 'centre')

# Labels
sh.label((TV_CX-S1_side*KS/2, TV_CY+S1_side*KS/2), "a", prefer=((-1,1),), size=2.4, col=BLUE, italic=True)
sh.label((TV_CX+S1_side*KS/2, TV_CY+S1_side*KS/2), "b", prefer=((1,1),), size=2.4, col=BLUE, italic=True)
sh.label((TV_CX, TV_CY), "o, k", prefer=((1,-1),), size=2.4, col=BLUE, italic=True)

sh.txt(TV_CX, TV_CY + S1_side*KS/2 + 7.0, 'top view', 2.6, 'middle', '#555')

# Orthographic dimensions
sh.dim_h(FV_CX-fw1, FV_CX+fw1, fv_base+10.0, '\u25a1 60',
         ext=((FV_CX-fw1, fv_base), (FV_CX+fw1, fv_base)))
sh.dim_v(fv_base, fv_base-fh1, FV_CX-fw1-12.0, '15',
         ext=((FV_CX-fw1, fv_base),), right=False)
sh.dim_h(FV_CX-fw2, FV_CX+fw2, fv_base-fh1-3.0, '\u25a1 45',
         ext=((FV_CX-fw2, fv_base-fh1), (FV_CX+fw2, fv_base-fh1)), above=False)
sh.dim_v(fv_base-fh1, fv_base-fh1-fh2, FV_CX+fw2+10.0, '24',
         ext=((FV_CX+fw2, fv_base-fh1),), right=True)
sh.txt(FV_CX+fc_r+4, (cz_b+cz_t)/2+1.0, '\u2300 40', 2.3, 'start', RED)
sh.dim_v(cz_b, cz_t, FV_CX+fc_r+20.0, '60',
         ext=((FV_CX+fc_r, cz_b), (FV_CX, cz_t)), right=True)

# ============================================================  RIGHT HALF: ISOMETRIC
axis_bot = P((0,0,0))
axis_top = P((0,0,TOTAL_H))
sh.line(extend(axis_top, axis_bot, 8.0), extend(axis_bot, axis_top, 5.0), 'centre')

# --- Slab 1 (60x60x15)
h = S1_side / 2.0
b1 = [P((-h,-h,0)),P((h,-h,0)),P((h,h,0)),P((-h,h,0))]
t1 = [P((-h,-h,S1_h)),P((h,-h,S1_h)),P((h,h,S1_h)),P((-h,h,S1_h))]
sh.poly(t1, 'outline', close=True)
sh.poly([b1[1],t1[1],t1[2],b1[2]], 'outline', close=True)
sh.poly([b1[0],t1[0],t1[3],b1[3]], 'outline', close=True)
sh.line(b1[0], b1[1], 'outline')
sh.line(b1[0], b1[3], 'outline')
sh.line(b1[1], b1[2], 'hidden')
sh.line(b1[2], b1[3], 'hidden')
sh.line(b1[2], t1[2], 'outline')

# --- Slab 2 (45x45x24, centred)
h2 = S2_side / 2.0
z2b, z2t = S1_h, S1_h + S2_h
b2 = [P((-h2,-h2,z2b)),P((h2,-h2,z2b)),P((h2,h2,z2b)),P((-h2,h2,z2b))]
t2 = [P((-h2,-h2,z2t)),P((h2,-h2,z2t)),P((h2,h2,z2t)),P((-h2,h2,z2t))]
sh.poly(t2, 'outline', close=True)
sh.poly([b2[1],t2[1],t2[2],b2[2]], 'outline', close=True)
sh.poly([b2[0],t2[0],t2[3],b2[3]], 'outline', close=True)
sh.line(b2[0], b2[1], 'outline')
sh.line(b2[0], b2[3], 'outline')
sh.line(b2[1], b2[2], 'hidden')
sh.line(b2[2], b2[3], 'hidden')
sh.line(b2[2], t2[2], 'outline')

# --- Cone
cone_bz = S1_h + S2_h
N_CONE = 96
cone_pts = [P((C_R*math.cos(2*math.pi*k/N_CONE),
               C_R*math.sin(2*math.pi*k/N_CONE), cone_bz)) for k in range(N_CONE)]
cone_ap = P((0, 0, TOTAL_H))
sh.poly(cone_pts, 'outline', close=True)
# Silhouette generators
base_xs = [p[0] for p in cone_pts]
li = base_xs.index(min(base_xs))
ri = base_xs.index(max(base_xs))
sh.line(cone_pts[li], cone_ap, 'outline')
sh.line(cone_pts[ri], cone_ap, 'outline')
# Some generators for texture
cx_c, cy_c = P((0,0,cone_bz))
vd = vunit(ISO_M[1])
for k in range(0, N_CONE, 12):
    phi = 2*math.pi*k/N_CONE
    if math.cos(phi)*vd[0] + math.sin(phi)*vd[1] < 0:
        sh.line(cone_pts[k], cone_ap, 'gen')

sh.label(cone_ap, 'o', prefer=((0,-1),), size=2.5, col=BLUE, italic=True)
sh.label(cone_pts[li], 'E', prefer=((-1,0),), size=2.4, col=BLUE, italic=True)
sh.label(cone_pts[ri], 'F', prefer=((1,0),), size=2.4, col=BLUE, italic=True)

# Isometric dimensions
pa, pb = P((-h,-h,0)), P((h,-h,0))
sh.dim_al(pa, pb, -10.0, '\u25a1 60')
sh.dim_v(P((h,-h,0))[1], P((h,-h,S1_h))[1], P((h,-h,0))[0]+12.0, '15',
         ext=((P((h,-h,0))[0], P((h,-h,0))[1]),), right=True)
p2a, p2b = P((-h2,-h2,z2b)), P((h2,-h2,z2b))
sh.dim_al(p2a, p2b, -10.0, '\u25a1 45')
sh.dim_v(P((h2,-h2,z2b))[1], P((h2,-h2,z2t))[1], P((h2,-h2,z2b))[0]+12.0, '24',
         ext=((P((h2,-h2,z2b))[0], P((h2,-h2,z2b))[1]),), right=True)
lp = P((C_R*0.7, -C_R*0.7, cone_bz))
le = (cx_c + max(base_xs)*0.9 + 18, cy_c - 20)
sh.line(lp, le, 'dim'); sh._arrow(lp, le)
sh.txt(le[0]+1.4, le[1]-1.0, '\u2300 40', 2.7, 'start', RED)
sh.dim_v(cone_ap[1], cy_c, cone_ap[0]+14.0, '60',
         ext=((cone_ap[0], cone_ap[1]), (cx_c, cy_c)), right=True)

# FV arrow showing viewing direction
sh.line((FV_CX+50, fv_base+18), (FV_CX+38, fv_base+8), 'dim')
sh.txt(FV_CX+52, fv_base+20, 'FV', 2.8, 'start', RED, weight='bold')

# ================================================================  checks
sh.check('slab 1 side', S1_side, 60.0, 1e-6, 'mm')
sh.check('slab 1 height', S1_h, 15.0, 1e-6, 'mm')
sh.check('slab 2 side', S2_side, 45.0, 1e-6, 'mm')
sh.check('slab 2 height', S2_h, 24.0, 1e-6, 'mm')
sh.check('cone diameter', C_dia, 40.0, 1e-6, 'mm')
sh.check('cone height', C_h, 60.0, 1e-6, 'mm')
sh.check('total height', TOTAL_H, 99.0, 1e-6, 'mm')

BY = 212.0
sh.el('<rect x="14" y="%s" width="150" height="38" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 164, BY+38)
sh.txt(18, BY+6.8, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY+14.0, 'Three stacked solids, axes coincident.', 2.8, 'start', '#111', mark=False)
sh.txt(18, BY+21.0, 'Bottom: \u25a1 60\u00d760\u00d715.  Middle: \u25a1 45\u00d745\u00d724.',
       2.7, 'start', '#444', mark=False)
sh.txt(18, BY+28.0, 'Top: right circular cone \u230040\u00d760.', 2.7, 'start', '#444', mark=False)
sh.txt(18, BY+35.0, 'Total height = 99 mm.', 2.6, 'start', '#444', mark=False)

sh.notes(172, BY+1.0, [
    'Isometric axes at 30\u00b0 to the horizontal.',
    'All three axes foreshorten by \u221a(2/3) = 0.816.',
    'The base slab shows three visible faces (top + two sides).',
    'The cone is drawn with its base ellipse and two silhouette generators.',
    'Hidden edges of the base slabs are shown dashed.',
], title='ISOMETRIC  CONSTRUCTION')

sh.checks_box(178, BY+40.0, 108)
sh.legend(298, BY+40.0, LEGEND, 108)

sh.save(os.path.join(OUT, '..', 'plates', 'M8_composite_isometric.svg'))

bad = [c for c in sh.checks if not c[3]]
if bad:
    print('FAILED CHECKS:', [(c[0],c[1],c[2]) for c in bad])
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))
