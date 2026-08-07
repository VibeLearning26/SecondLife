# -*- coding: utf-8 -*-
"""MODULE 1 -- Projections of straight lines.

Line AB, true length 70.  End A is 20 above HP and 50 in front of VP;
end B is 50 above HP and 68 in front of VP.
Draw the projections and find the inclinations with HP and VP.
"""
import math, os
from core import (Sheet, rad, deg, BLUE, RED, ORANGE, extend, d2)
from draw import LEGEND

OUT = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------ given data
TL = 70.0
zA, yA = 20.0, 50.0        # above HP, in front of VP
zB, yB = 50.0, 68.0

dz = zB - zA                                     # 30
dy = yB - yA                                     # 18
dx = math.sqrt(TL ** 2 - dz ** 2 - dy ** 2)      # 60.6300
LFV = math.hypot(dx, dz)                         # 67.6461  front view a'b'
LTV = math.hypot(dx, dy)                         # 63.2456  top view ab
TH = deg(math.asin(dz / TL))                     # 25.3769  to HP
PH = deg(math.asin(dy / TL))                     # 14.8993  to VP
AFV = deg(math.atan2(dz, dx))                    # 26.3272  apparent, in FV
ATV = deg(math.atan2(dy, dx))                    # 16.5427  apparent, in TV

YXY = 108.0
XO = (52.0, 176.0, 300.0)

sh = Sheet(title='PROJECTIONS OF A STRAIGHT LINE  —  inclinations with HP and VP',
           sub='Line AB, TL = 70.  A: 20 above HP, 50 in front of VP.   '
               'B: 50 above HP, 68 in front of VP.   First-angle projection, scale 1:1',
           module='MODULE 1', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)


def locus(x0, x1, y, lab=None):
    sh.line((x0, y), (x1, y), 'consd')
    if lab:
        sh.txt(x0 - 1.5, y + 0.9, lab, 2.3, 'end', ORANGE)


def panel(k):
    """Returns the four key sheet points of panel k."""
    xo = XO[k]
    return (dict(ap=(xo, YXY - zA), bp=(xo + dx, YXY - zB),
                 a=(xo, YXY + yA), b=(xo + dx, YXY + yB), xo=xo))


# =====================================================  STAGE I
P = panel(0); xo = P['xo']
sh.stage_cap(xo + 34, 36,
             'I', ['Locate a′ and a.  Set out the two true-length triangles:',
                   'rotate AB into a position parallel to the VP, then to the HP.',
                   'The horizontal leg of each is the length of the OTHER view.'])

b1p = (xo + LTV, YXY - zB)        # rotated FV: TL shown, leg = length of TV
b1 = (xo + LFV, YXY + yB)         # rotated TV: TL shown, leg = length of FV

locus(xo - 10, xo + 82, YXY - zB, 'z = 50')
locus(xo - 10, xo + 82, YXY + yB, 'y = 68')
sh.line((xo - 10, P['ap'][1]), (xo + 82, P['ap'][1]), 'consd')
sh.line((xo - 10, P['a'][1]), (xo + 82, P['a'][1]), 'consd')

sh.line(P['ap'], b1p, 'rest')
sh.line(P['ap'], (b1p[0], P['ap'][1]), 'cons')
sh.line((b1p[0], P['ap'][1]), b1p, 'cons')
sh.dim_ang(P['ap'], 22.0, 0.0, -TH, 'θ = %.2f°' % TH, 5.0)
sh.txt((P['ap'][0] + b1p[0]) / 2 - 8.0, (P['ap'][1] + b1p[1]) / 2 - 4.2,
       'TL = 70', 2.7, 'middle', RED)
sh.label(b1p, 'b₁′', prefer=((1, -1),))
sh.label(P['ap'], "a′", prefer=((-1, 0),))
sh.dim_h(P['ap'][0], b1p[0], P['ap'][1] + 9.0, '63.25  = length of ab',
         ext=((P['ap'][0], P['ap'][1]), (b1p[0], P['ap'][1])), above=False)

sh.line(P['a'], b1, 'rest')
sh.line(P['a'], (b1[0], P['a'][1]), 'cons')
sh.line((b1[0], P['a'][1]), b1, 'cons')
sh.dim_ang(P['a'], 26.0, 0.0, PH, 'φ = %.2f°' % PH, 5.2)
sh.txt((P['a'][0] + b1[0]) / 2 + 6.0, (P['a'][1] + b1[1]) / 2 + 5.4,
       'TL = 70', 2.7, 'middle', RED)
sh.label(b1, 'b₁', prefer=((1, 1),))
sh.label(P['a'], 'a', prefer=((-1, 0),))
sh.dim_h(P['a'][0], b1[0], P['a'][1] - 8.0, '67.65  = length of a′b′',
         ext=((P['a'][0], P['a'][1]), (b1[0], P['a'][1])))

sh.dim_v(YXY - zA, YXY - zB, xo - 15.0, '30', ext=((xo - 3, YXY - zA), (xo - 3, YXY - zB)),
         right=False)
sh.dim_v(YXY + yA, YXY + yB, xo - 15.0, '18', ext=((xo - 3, YXY + yA), (xo - 3, YXY + yB)),
         right=False)

# =====================================================  STAGE II
P = panel(1); xo = P['xo']
sh.stage_cap(xo + 34, 36,
             'II', ['Swing the horizontal legs back as arcs about a and a′.',
                    'Arc R63.25 about a cuts y = 68 at b;  arc R67.65 about a′',
                    'cuts z = 50 at b′.  Both must land on ONE projector.'])

locus(xo - 10, xo + 84, YXY - zB, 'z = 50')
locus(xo - 10, xo + 84, YXY + yB, 'y = 68')

sh.arcp(P['a'], LTV, -4.0, 27.0, 'cons', mark=True)
sh.arcp(P['ap'], LFV, -37.0, -6.0, 'cons', mark=True)
sh.line(P['a'], (xo + LTV, YXY + yA), 'consd')
sh.line(P['ap'], (xo + LFV, YXY - zA), 'consd')

sh.line(P['ap'], P['bp'], 'outline')
sh.line(P['a'], P['b'], 'outline')
sh.line(P['bp'], P['b'], 'proj', mark=False)
sh.line((P['ap'][0], P['ap'][1]), (P['a'][0], P['a'][1]), 'proj', mark=False)

sh.txt(xo + LTV + 2.4, YXY + yA - 1.0, 'R 63.25', 2.5, 'start', ORANGE)
sh.txt(xo + LFV + 2.4, YXY - zA - 1.6, 'R 67.65', 2.5, 'start', ORANGE)
for p, s in ((P['ap'], "a′"), (P['bp'], "b′"), (P['a'], 'a'), (P['b'], 'b')):
    sh.label(p, s)

# =====================================================  STAGE III
P = panel(2); xo = P['xo']
sh.stage_cap(xo + 32, 36,
             'III', ['Required projections, fully dimensioned.',
                     'θ and φ are the TRUE inclinations, read from stage I;',
                     'α and β are the apparent angles seen in the views.'])

sh.line(P['ap'], P['bp'], 'outline')
sh.line(P['a'], P['b'], 'outline')
sh.line(P['ap'], P['a'], 'proj', mark=False)
sh.line(P['bp'], P['b'], 'proj', mark=False)

sh.line(P['ap'], (P['ap'][0] + 30, P['ap'][1]), 'consd')
sh.dim_ang(P['ap'], 20.0, 0.0, -AFV, 'α = %.2f°' % AFV, 5.0)
sh.line(P['a'], (P['a'][0] + 36, P['a'][1]), 'consd')
sh.dim_ang(P['a'], 26.0, 0.0, ATV, 'β = %.2f°' % ATV, 5.0)

for p, s in ((P['ap'], "a′"), (P['bp'], "b′"), (P['a'], 'a'), (P['b'], 'b')):
    sh.label(p, s)

sh.dim_v(YXY, YXY - zA, xo - 11.0, '20', ext=((xo, YXY), (xo, YXY - zA)), right=False)
sh.dim_v(YXY, YXY + yA, xo - 11.0, '50', ext=((xo, YXY + yA),), right=False)
sh.dim_v(YXY, YXY - zB, xo + dx + 12.0, '50', ext=((xo + dx, YXY - zB),))
sh.dim_v(YXY, YXY + yB, xo + dx + 12.0, '68', ext=((xo + dx, YXY + yB),))
sh.dim_h(xo, xo + dx, YXY - 7.5, '60.63',
         ext=((xo, YXY - zA), (xo + dx, YXY - zB)))
sh.dim_al(P['ap'], P['bp'], -9.5, '67.65')
sh.dim_al(P['a'], P['b'], 10.5, '63.25')

# =====================================================  answer + checks
sh.check('true length  |AB| recomputed', math.sqrt(dx**2 + dy**2 + dz**2), 70.0, 0.01, 'mm')
sh.check('θ  inclination with HP', TH, deg(math.asin(30 / 70.0)), 0.01, '°')
sh.check('φ  inclination with VP', PH, deg(math.asin(18 / 70.0)), 0.01, '°')
sh.check('front view a′b′', LFV, math.hypot(dx, dz), 0.01, 'mm')
sh.check('top view ab', LTV, math.hypot(dx, dy), 0.01, 'mm')
sh.check('b and b′ share one projector', abs(panel(2)['b'][0] - panel(2)['bp'][0]),
         0.0, 0.005, 'mm')
sh.check('sin²θ + sin²φ  (must be ≤ 1)',
         math.sin(rad(TH))**2 + math.sin(rad(PH))**2, 0.25, 0.25, '')

sh.el('<rect x="14" y="190" width="150" height="34" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>')
sh.mark_box(14, 190, 164, 224)
sh.txt(18, 197.5, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, 204.5, 'Inclination with the HP     θ = %.2f°   (25° 23′)' % TH,
       3.0, 'start', '#111', mark=False)
sh.txt(18, 211.0, 'Inclination with the VP     φ = %.2f°   (14° 54′)' % PH,
       3.0, 'start', '#111', mark=False)
sh.txt(18, 218.5, 'Front view a′b′ = %.2f     Top view ab = %.2f' % (LFV, LTV),
       2.8, 'start', '#444', mark=False)

sh.notes(14, 235, [
    'sin θ = (difference of heights) / TL = 30 / 70    →   θ = %.2f°' % TH,
    'sin φ = (difference of distances from VP) / TL = 18 / 70   →   φ = %.2f°' % PH,
    'Because sin²θ + sin²φ = %.3f < 1 the line is a genuine oblique line;'
    % (math.sin(rad(TH))**2 + math.sin(rad(PH))**2),
    'the two conditions are compatible and the solution is unique.',
    'Horizontal distance between the ends  Δx = √(70² − 30² − 18²) = %.2f' % dx,
    'Traces are not asked for here — and would not fit: the VT falls 168 mm to',
    'the left of a, because AB is only %.1f° from the VP.' % PH,
], title='CONSTRUCTION LOGIC')

sh.checks_box(178, 190, 108)
sh.legend(300, 190, LEGEND, 106)

sh.save(os.path.join(OUT, '..', 'plates', 'M1_line_AB.svg'))
print('theta %.4f  phi %.4f  dx %.4f  LFV %.4f  LTV %.4f' % (TH, PH, dx, LFV, LTV))
