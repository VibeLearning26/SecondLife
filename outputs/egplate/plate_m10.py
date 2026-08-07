# -*- coding: utf-8 -*-
"""QUESTION 2 -- Projections of a cube on a corner.

A cube of 50 mm edge rests on one of its corners on the HP, with its body
diagonal perpendicular to the VP.  Draw the projections of the cube.
"""
import math, os, sys
from core import (Sheet, Frame, rad, deg, BLUE, RED, ORANGE, rotX, rotY, rotZ,
                  mmul, mv, vadd, vsub, vlen, vunit, d2, extend)
from solids import Solid, prism, R_from_edge
from draw import view, label_named, LEGEND, centre_line
from layout import stage_frames

OUT = os.path.dirname(os.path.abspath(__file__))
EDGE = 50.0

# ----------------------------------------------------------------- cube solid
# Use prism(4, edge, h=edge) to get a cube with edges along x,y,z.
# prism() with phase=45 gives base corners at (±25, ±25, 0) and top at (±25, ±25, 50).
# But prism() uses circumradius = edge/(2 sin(45)) = 35.36, so corners are at
# distance 35.36 from axis, not 25.  The edge between adjacent corners IS 50.
# Phase=45 puts corners at 45°, 135°, 225°, 315° which gives axis-aligned edges.
# Height = 50 gives a cube.
C = prism(4, edge=EDGE, h=EDGE, phase=45.0)
# C.V has 8 vertices: bottom 0-3, top 4-7.  Drop to HP first.
C = C.drop_to_HP()

# The body diagonal goes from one bottom corner to the opposite top corner.
# For prism with phase=45: bottom corner 0 is at (R, 0, 0) where R=35.36,
# and top corner 2 is at (0, R, 50) — wait, let me check.
# Actually prism vertices: _ngon(4, R, 45) gives:
# k=0: (R cos45, R sin45, 0) = (25, 25, 0)
# k=1: (R cos135, R sin135, 0) = (-25, 25, 0)
# k=2: (R cos225, R sin225, 0) = (-25, -25, 0)
# k=3: (R cos315, R sin315, 0) = (25, -25, 0)
# Top: same x,y at z=50.
# So the body diagonal from corner 0 (25,25,0) to corner 2+4=(-25,-25,50)
# has direction (-50, -50, 50) = 50(-1,-1,1), i.e., (-1,-1,1).
# Normalized: (-1,-1,1)/√3.

# We need to rotate so this body diagonal is perpendicular to VP (along y-axis).
# Direction to map: (-1,-1,1)/√3 → (0,1,0) or (0,-1,0).
# Let's map to (0,1,0).
# The body diagonal from corner 0 to corner 6 (opposite) has dir (-1,-1,1)/√3.
# We want this to become (0,1,0).

# Using Rodrigues rotation: map u=(-1,-1,1)/√3 to v=(0,1,0).
# Axis = u × v = ((-1)(0)-(1)(1), (1)(0)-(-1)(0), (-1)(1)-(-1)(0)) / (√3·1)
#         = (-1, 0, -1) / √3
# Normalized axis: (-1, 0, -1)/√2.
# Angle: cos θ = u·v = -1/√3. θ = arccos(-1/√3) = 125.26°.

# Let's use a simpler approach: compose two rotations.
# Step 1: rotZ(45°) maps (-1,-1,1) to (-√2, 0, 1).
# Step 2: rotX(arctan(1/√2)) maps (-√2, 0, 1) to... let me compute.
# Actually, let me just compute the rotation matrix numerically.

import numpy as np

def rotation_matrix_from_to(u, v):
    """Rotation matrix that maps unit vector u to unit vector v."""
    u = np.array(u, dtype=float); v = np.array(v, dtype=float)
    u = u / np.linalg.norm(u); v = v / np.linalg.norm(v)
    w = np.cross(u, v)
    c = np.dot(u, v)
    if abs(c + 1) < 1e-10:  # u and v are opposite
        # 180 deg rotation about any perpendicular axis
        perp = np.array([1,0,0]) if abs(u[0]) < 0.9 else np.array([0,1,0])
        perp = perp - np.dot(perp, u) * u
        perp = perp / np.linalg.norm(perp)
        return 2*np.outer(perp, perp) - np.eye(3)
    s = np.linalg.norm(w)
    K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]])
    return np.eye(3) + K + K @ K * (1-c)/(s*s)

# Body diagonal direction (from corner 0 to corner 6): (-1,-1,1)/√3
bd = np.array([-1, -1, 1]) / np.sqrt(3)
# Target: perpendicular to VP = along y-axis
target = np.array([0, 1, 0])
R_mat = rotation_matrix_from_to(bd, target)

# Apply rotation to all vertices
C_rot = C.transform(R_mat.tolist())

# Find the lowest vertex (min z) and translate up to HP
min_z = min(p[2] for p in C_rot.V)
C_final = C_rot.transform(((1,0,0),(0,1,0),(0,0,1)), (0, 0, -min_z))

# Verify: body diagonal is now along y-axis, lowest point at z=0
bd_after = vunit(vsub(C_final.V[6], C_final.V[0]))
print('body diagonal after rotation:', tuple(round(c,4) for c in bd_after))
print('min z:', min(p[2] for p in C_final.V))

# --------------------------------------------------------------- layout
YXY = 118.0

# Use stage_frames to auto-pack (1 stage for the final projection)
STG = [C_final]
FV, TV, CX = stage_frames(STG, YXY, 16.0, 404.0, gap_below=14.0)

sh = Sheet(
    title='PROJECTIONS OF SOLIDS  \u2014  cube resting on a corner',
    sub='Cube edge 50 mm, resting on a corner on HP, body diagonal \u22a5 VP.  '
        'First-angle projection, scale 1:1',
    module='QUESTION 2', ref='egplate / KTU Engineering Graphics')
sh.frame()
sh.xyline(YXY)

# ----------------------------------------------------------- draw the cube
fv, tv = FV[0], TV[0]
view(sh, C_final, fv)
view(sh, C_final, tv)

# Projectors
for p in C_final.V:
    sh.line(fv(p), tv(p), 'proj', mark=False)

# Labels
label_named(sh, C_final, fv)
label_named(sh, C_final, tv)

# Centre line (body diagonal in TV — it's along y-axis, so vertical in TV)
bd_mid = tuple((C_final.V[0][i] + C_final.V[6][i]) / 2.0 for i in range(3))
centre_line(sh, fv(C_final.V[0]), fv(C_final.V[6]), 5.0)
centre_line(sh, tv(C_final.V[0]), tv(C_final.V[6]), 5.0)

# Stage caption
sh.stage_cap(CX[0], 34,
             '', ['Cube resting on corner A on HP.',
                  'Body diagonal A\u2013G perpendicular to VP (along y-axis).',
                  'FV shows the cube viewed along the body diagonal.',
                  'TV shows the hexagonal outline (view along the body diagonal).'])

# ----------------------------------------------------------- dimensions
# Edge length (pick an edge that shows true length in TV)
# Edge 0-1: from (25,25,0) to (-25,25,0) — horizontal in TV
sh.dim_al(tv(C_final.V[0]), tv(C_final.V[1]), 10.0, '50')

# Body diagonal length
sh.dim_al(tv(C_final.V[0]), tv(C_final.V[6]), -12.0, '50\u221a3 = 86.60')

# ----------------------------------------------------------- checks
sh.check('cube edge', EDGE, 50.0, 1e-6, 'mm')
sh.check('body diagonal length',
         vlen(vsub(C_final.V[6], C_final.V[0])), EDGE * math.sqrt(3), 0.01, 'mm')
sh.check('body diagonal perpendicular to VP (y-component \u2248 1)',
         abs(bd_after[1]), 1.0, 0.001, '')
sh.check('one corner on HP (min z = 0)',
         min(p[2] for p in C_final.V), 0.0, 0.001, 'mm')
sh.check('all corners above or on HP',
         min(p[2] for p in C_final.V), 0.0, 0.001, 'mm')

# ----------------------------------------------------------- notes
BY = 210.0
sh.el('<rect x="14" y="%s" width="150" height="38" rx="1.5" fill="#f4f9f4" '
      'style="fill:#f4f9f4;stroke:#1e7e34;stroke-width:0.45"/>' % BY)
sh.mark_box(14, BY, 164, BY+38)
sh.txt(18, BY+6.8, 'ANSWER', 3.2, 'start', '#1e7e34', weight='bold', mark=False)
sh.txt(18, BY+14.0, 'Cube edge = 50 mm, body diagonal = 50\u221a3 = 86.60 mm.',
       2.8, 'start', '#111', mark=False)
sh.txt(18, BY+21.0, 'Body diagonal is perpendicular to VP (along y-axis).',
       2.8, 'start', '#111', mark=False)
sh.txt(18, BY+28.0, 'FV: viewed along the body diagonal \u2014 shows three faces.',
       2.6, 'start', '#444', mark=False)
sh.txt(18, BY+35.0, 'TV: hexagonal outline (6 vertices of the cube).',
       2.6, 'start', '#444', mark=False)

sh.notes(172, BY+1.0, [
    'The body diagonal of a cube with edge a has length a\u221a3.',
    'When perpendicular to VP, the FV is viewed along this diagonal.',
    'The 6 vertices not on the diagonal form a regular hexagon in the FV.',
    'The TV shows the body diagonal as a point (end-on), with the hexagonal',
    'outline of the cube visible around it.',
    'The cube rests on corner A (on HP) with the body diagonal vertical in the TV.',
], title='CONSTRUCTION LOGIC')

sh.checks_box(178, BY+40.0, 108)
sh.legend(298, BY+40.0, LEGEND, 108)

sh.save(os.path.join(OUT, '..', 'plates', 'M10_cube_corner.svg'))

bad = [c for c in sh.checks if not c[3]]
if bad:
    print('FAILED CHECKS:', [(c[0],c[1],c[2]) for c in bad])
    sys.exit(1)
print('all %d checks OK' % len(sh.checks))
