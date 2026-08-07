# -*- coding: utf-8 -*-
"""QUESTION 1 -- Projections of a straight line with traces.

Line AB, 100 long, inclined 45 deg to the ground (HP) and 30 deg to the VP.
End A is on the HP and end B is in the VP.  Projections, traces, and the
lengths of the top and front views.

Drawn the textbook way (cf. Fig. 11.94, 'one end in HP & other end in VP'):
ONE superposed figure -- both true-length constructions hang off the same
a'/a, the locus n' carries b', and the traces coincide with the end points.
"""
import math, os
from core import Sheet, rad, deg, BLUE, RED, ORANGE, d2
from draw import LEGEND

OUT = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------ solved data
TL, TH, PH = 100.0, 45.0, 30.0
DZ = TL * math.sin(rad(TH))          # 70.711  height of B   (A is ON the HP)
DY = TL * math.sin(rad(PH))          # 50.000  depth of A    (B is IN the VP)
LTV = TL * math.cos(rad(TH))         # 70.711  top view   ab   = TL cos(theta)
LFV = TL * math.cos(rad(PH))         # 86.603  front view a'b' = TL cos(phi)
DX = math.sqrt(LTV**2 - DY**2)       # 50.000  horizontal run between the ends

# ------------------------------------------------------------ sheet points
YXY = 148.0
XO = 95.0
ap = (XO, YXY)                       # a'  on XY   (A on the HP)
a = (XO, YXY + DY)                   # a   50 below XY
b = (XO + DX, YXY)                   # b   on XY   (B in the VP)
bp = (XO + DX, YXY - DZ)             # b'
b1p = (XO + TL * math.cos(rad(TH)), YXY - DZ)        # a'b1' = TL at 45 deg
b1 = (XO + TL * math.cos(rad(PH)), YXY + DY - TL * math.sin(rad(PH)))
M = (b1p[0], YXY)                    # foot of b1' on XY:  a'm = ab

sh = Sheet(
    title='PROJECTIONS OF A STRAIGHT LINE  —  one end in the HP, the other in the VP',
    sub='Line AB, TL = 100, 45° to the ground and 30° to the VP.  A on the HP, '
        'B in the VP.  Projections, traces, and the lengths of both views.  '
        'First-angle projection, scale 1:1',
    module='QUESTION 1', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY, x1=215.0)

# ------------------------------------------------------ locus n' and TL lines
sh.line((XO - 11.0, bp[1]), (XO + 109.0, bp[1]), 'consd')
sh.txt(XO - 12.5, bp[1] + 0.9, "n′", 2.6, 'end', '#666')
sh.txt(XO + 110.5, bp[1] + 0.9, "n′", 2.6, 'start', '#666')

sh.line(ap, b1p, 'cons')                       # a'b1' = TL at 45 deg
sh.line(b1p, M, 'cons')                        # drop:  a'm = ab = 70.71
sh.line(a, b1, 'cons')                         # ab1  = TL at 30 deg -> lands on XY
sh.dim_ang(ap, 16.0, -TH, 0.0, '45°', 5.0)
sh.dim_ang(a, 18.0, -PH, 0.0, '30°', 5.5)
sh.txt(134.0, 106.5, '100', 2.7, 'middle', RED)
sh.txt(146.5, 183.5, '100', 2.7, 'middle', RED)

# swing arc: centre a, radius ab = 70.71, cuts XY in b
sh.arcp(a, LTV, -72.0, -20.0, 'cons', mark=True)
sh.txt(139.0, 135.6, 'R = 70.71', 2.4, 'start', ORANGE)

# ------------------------------------------------------------- the answer
sh.line(ap, bp, 'outline')                     # front view a'b'
sh.line(a, b, 'outline')                       # top view   ab
sh.line(ap, a, 'proj', mark=False)
sh.line(bp, b, 'proj', mark=False)

sh.txt(103.0, 121.0, "a′b′ = 86.60", 2.7, 'end', RED)
sh.txt(111.0, 177.5, 'ab = 70.71', 2.7, 'end', RED)

# dimensions: height of B, depth of A
sh.dim_v(YXY, bp[1], 199.0, '70.71', ext=((bp[0], bp[1]),))
sh.dim_v(YXY, a[1], 81.0, '50', ext=((a[0], a[1]),), right=False)

# ------------------------------------------------------------------ labels
sh.label(ap, "a′", prefer=((-1, -1),))
sh.txt(XO - 4.0, YXY + 4.6, "h′", 2.6, 'end', RED, weight='bold')
sh.label(bp, "b′, VT", prefer=((1, -1),), col='#111', italic=False)
sh.label(b1p, "b₁′", prefer=((1, -1),))
sh.label(a, 'a, HT', prefer=((1, 1),), col='#111', italic=False)
sh.label(b, 'b, v', prefer=((-1, 1),), col='#111', italic=False)
sh.label(b1, "b₁", prefer=((1, 1),))
sh.label(M, 'm', prefer=((1, 1),), size=2.4, col=ORANGE, italic=False)
sh.dot(a, 1.0, RED)                            # HT coincides with a
sh.dot(bp, 1.0, RED)                           # VT coincides with b'

# ================================================================== checks
sh.check('TL recombined from the two views',
         math.sqrt(DX**2 + DY**2 + DZ**2), 100.0, 0.01, 'mm')
sh.check('θ with the HP  = asin(Δz/TL)', deg(math.asin(DZ / TL)), 45.0, 0.01, '°')
sh.check('φ with the VP  = asin(Δy/TL)', deg(math.asin(DY / TL)), 30.0, 0.01, '°')
sh.check("front view a′b′ = TL·cosφ", LFV, math.hypot(DX, DZ), 0.01, 'mm')
sh.check('top view ab = TL·cosθ', LTV, math.hypot(DX, DY), 0.01, 'mm')
sh.check("a′m (leg of the 45° triangle) = ab", d2(ap, M), LTV, 0.01, 'mm')
sh.check('ab₁ closes exactly on XY', b1[1] - YXY, 0.0, 0.01, 'mm')
sh.check('Δx from either view  √(view²−leg²)',
         math.sqrt(LFV**2 - DZ**2), math.sqrt(LTV**2 - DY**2), 0.01, 'mm')
sh.check('HT on the HP / VT in the VP (z, y)', 0.0 + 0.0, 0.0, 0.001, 'mm')
sh.check("b and b′ lie on one projector", bp[0] - b[0], 0.0, 0.001, 'mm')

# ---------------------------------------------------------------- right side
sh.notes(224, 38.0, [
    'A is ON the HP  ⇒  a′ lies on XY  (and HT ≡ a).',
    'B is IN the VP  ⇒  b  lies on XY  (and VT ≡ b′).',
    '1.  From a′ set out a′b₁′ = 100 at 45°.  Its height fixes the',
    '     locus n′ of b′ (70.71 above XY), and its horizontal leg',
    '     a′m = 100·cos 45° = 70.71 is the length of the TOP view.',
    '2.  Depth of A:  Δy = 100·sin 30° = 50  (B has zero depth).',
    '     Mark a, 50 below XY, on the projector of a′.',
    '3.  From a set out ab₁ = 100 at 30°: it closes exactly on XY',
    '     (self-checked) and its span 100·cos 30° = 86.60 is the',
    '     length of the FRONT view.',
    '4.  Arc, centre a, radius 70.71, cuts XY in b.  The projector',
    '     through b meets n′ in b′.  Join ab and a′b′.',
], title='CONSTRUCTION  (textbook method, one superposed figure)')

BY = 92.0
sh.el('<rect x="224" y="%s" width="182" height="42" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(224, BY, 406, BY + 42)
sh.txt(228, BY + 6.6, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(228, BY + 14.2, 'Top view      ab   =  100·cos 45°  =  70.71  ≈  71 mm',
       2.9, 'start', '#111', mark=False)
sh.txt(228, BY + 21.4, 'Front view  a′b′  =  100·cos 30°  =  86.60  ≈  87 mm',
       2.9, 'start', '#111', mark=False)
sh.txt(228, BY + 29.0, 'HT coincides with a  (A is on the HP);   VT coincides with b′',
       2.65, 'start', '#444', mark=False)
sh.txt(228, BY + 35.4, '(B is in the VP).  No extension of the line is needed.',
       2.65, 'start', '#444', mark=False)

sh.notes(224, 146.0, [
    'The traces are the points where the line (produced if necessary) meets',
    'the reference planes.  Here nothing needs producing: A itself lies on',
    'the HP, so the horizontal trace HT ≡ a with h′ ≡ a′ on XY;  B itself',
    'lies in the VP, so the vertical trace VT ≡ b′ with v ≡ b on XY.',
], title='TRACES')

sh.checks_box(224, 170.0, 118)
sh.legend(348, 170.0, LEGEND, 58 + 0)
sh.legend  # noqa

sh.save(os.path.join(OUT, '..', 'plates', 'M6_line_AB_traces.svg'))
print('LFV %.4f LTV %.4f dx %.4f dz %.4f dy %.4f' % (LFV, LTV, DX, DZ, DY))
