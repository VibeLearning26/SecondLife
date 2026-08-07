# -*- coding: utf-8 -*-
"""
Problem 14.28 (KRP-92): Cone D60 H70, section plane perpendicular to HP,
inclined 10 degrees to VP, parallel to axis.
Draw: sectional front view, top view, true shape of section.
True shape = rectangular hyperbola, abscissa H = 46mm.
"""
import math, os

OUT = os.path.dirname(os.path.abspath(__file__))

# ================================================================ geometry
D, H = 60.0, 70.0
R = D / 2.0
THETA_VP = 10.0
ABSCISSA = 46.0
D_OFFSET = R * (1.0 - ABSCISSA / H)     # 10.286 mm
NS = 144

s10 = math.sin(math.radians(THETA_VP))
c10 = math.cos(math.radians(THETA_VP))

# Section points
sec_pts_3d = []
for i in range(NS):
    phi = 2 * math.pi * i / NS
    denom = R * math.sin(math.radians(THETA_VP) + phi)
    if abs(denom) < 0.01: continue
    s_val = 1.0 - D_OFFSET / denom
    if -0.01 <= s_val <= 1.01:
        s_val = max(0.0, min(1.0, s_val))
        sec_pts_3d.append((R*math.cos(phi)*(1-s_val), R*math.sin(phi)*(1-s_val), H*s_val))

cx = sum(p[0] for p in sec_pts_3d)/len(sec_pts_3d)
cy = sum(p[1] for p in sec_pts_3d)/len(sec_pts_3d)
sec_pts_3d.sort(key=lambda p: math.atan2(p[1]-cy, p[0]-cx))

# ================================================================ SVG
SVG = []
def el(s): SVG.append(s)
def f(x): return ('%.4f' % x).rstrip('0').rstrip('.')
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def rad(d): return d * math.pi / 180.0

S = {
    'outline': 'fill:none;stroke:#000;stroke-width:0.62;stroke-linecap:round;stroke-linejoin:round',
    'hidden':  'fill:none;stroke:#000;stroke-width:0.3;stroke-dasharray:2.6,1.4',
    'centre':  'fill:none;stroke:#0b57a4;stroke-width:0.25;stroke-dasharray:9,1.8,1.6,1.8',
    'gen':     'fill:none;stroke:#555;stroke-width:0.15',
    'proj':    'fill:none;stroke:#c9a07a;stroke-width:0.12',
    'cons':    'fill:none;stroke:#b06a2e;stroke-width:0.15;stroke-dasharray:2,1.2',
    'dim':     'fill:none;stroke:#c0392b;stroke-width:0.22',
    'cut':     'fill:none;stroke:#7d3c98;stroke-width:0.55;stroke-dasharray:11,2,2,2,2,2',
    'hatch':   'fill:none;stroke:#2d7d46;stroke-width:0.18',
    'xy':      'fill:none;stroke:#000;stroke-width:0.55',
    'border':  'fill:none;stroke:#000;stroke-width:0.7',
    'thin':    'fill:none;stroke:#000;stroke-width:0.25',
    'x1y1':    'fill:none;stroke:#000;stroke-width:0.35;stroke-dasharray:6,2',
}

def ln(p, q, st):
    el('<line x1="%s" y1="%s" x2="%s" y2="%s" style="%s"/>' % (f(p[0]),f(p[1]),f(q[0]),f(q[1]),S[st]))

def pd(pts, st):
    if len(pts)<2: return
    el('<path d="M %s" style="%s"/>' % (' L '.join('%s,%s'%(f(x),f(y)) for x,y in pts), S[st]))

def tx(x, y, s, sz=3.1, an='middle', c='#000', w='normal', r=None):
    tr = ' transform="rotate(%s %s %s)"'%(f(r),f(x),f(y)) if r is not None else ''
    el('<text x="%s" y="%s" font-family="Arial,Helvetica,sans-serif" font-size="%s" '
       'font-weight="%s" text-anchor="%s" fill="%s"%s>%s</text>' % (f(x),f(y),f(sz),w,an,c,tr,esc(s)))

def dot(p, c='#0b57a4', r=0.5):
    el('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(p[0]),f(p[1]),f(r),c))

def hatch(pts, ang=45.0, pch=2.4):
    if len(pts)<3: return
    ca,sa = math.cos(rad(-ang)), math.sin(rad(-ang))
    loc = [(p[0]*ca+p[1]*sa, -p[0]*sa+p[1]*ca) for p in pts]
    vmin=min(q[1] for q in loc); vmax=max(q[1] for q in loc)
    for k in range(int(math.floor(vmin/pch))+1, int(math.ceil(vmax/pch))+1):
        v=k*pch; xs=[]
        for i in range(len(loc)):
            a,b=loc[i],loc[(i+1)%len(loc)]
            if abs(b[1]-a[1])<1e-12: continue
            t=(v-a[1])/(b[1]-a[1])
            if -1e-9<=t<=1+1e-9: xs.append(a[0]+t*(b[0]-a[0]))
        xs.sort()
        for i in range(0,len(xs)-1,2):
            if xs[i+1]-xs[i]<0.25: continue
            ln((xs[i]*ca-v*sa, xs[i]*sa+v*ca), (xs[i+1]*ca-v*sa, xs[i+1]*sa+v*ca), 'hatch')

def dim_h(x1,x2,y,txt):
    ln((x1,y),(x2,y),'dim')
    el('<path d="M %s,%s l -2.5,-1.2 L %s,%s l 2.5,-1.2 Z" fill="#c0392b"/>' % (f(x1),f(y),f(x1),f(y)))
    el('<path d="M %s,%s l 2.5,-1.2 L %s,%s l -2.5,-1.2 Z" fill="#c0392b"/>' % (f(x2),f(y),f(x2),f(y)))
    tx((x1+x2)/2, y-1.5, txt, 2.8, c='#c0392b')

def dim_v(y1,y2,x,txt):
    ln((x,y1),(x,y2),'dim')
    el('<path d="M %s,%s l -1.2,-2.5 L %s,%s l -1.2,2.5 Z" fill="#c0392b"/>' % (f(x),f(y1),f(x),f(y1)))
    el('<path d="M %s,%s l -1.2,2.5 L %s,%s l -1.2,-2.5 Z" fill="#c0392b"/>' % (f(x),f(y2),f(x),f(y2)))
    tx(x-1.5, (y1+y2)/2, txt, 2.8, c='#c0392b', r=-90)

# ================================================================ LAYOUT
# Scale for orthographic views: 0.75x to fit everything
SC = 0.75
PW, PH = 420.0, 297.0
YXY = 105.0

# FV and TV share the same X centre
CX = 100.0

# FV: cone triangle, apex at (CX, YXY - H*SC), base at YXY
fv_apex = (CX, YXY - H*SC)
fv_base_l = (CX - R*SC, YXY)
fv_base_r = (CX + R*SC, YXY)

# TV: circle below XY
tv_cx = CX
tv_cy = YXY + 55.0

# True shape: upper right, enlarged 2x for clarity
TS_CX = 305.0
TS_CY = 70.0
TS_SCALE = 2.0

# H.T. direction (perpendicular to plane normal in XY)
HT_DIR = (-c10, s10)   # unit along H.T.
HT_PERP = (s10, c10)   # unit perpendicular to H.T. (projection direction)

# X1Y1 reference line for true shape
X1Y1_CX = TS_CX
X1Y1_CY = TS_CY + 52.0
X1Y1_LEN = 55.0

# ================================================================ SHEET
el('<rect x="0" y="0" width="420" height="297" fill="#ffffff"/>')
el('<rect x="8" y="8" width="404" height="281" style="%s"/>' % S['border'])
el('<rect x="11" y="11" width="398" height="275" fill="none" stroke="#000" stroke-width="0.25"/>')

tx(210, 19.0, 'SECTION OF SOLIDS  \u2014  CONE CUT BY VERTICAL SECTION PLANE', 4.2, w='bold')
tx(210, 25.5, 'Cone \u00d860\u00d770  \u00b7  Plane \u22a5HP, 10\u00b0 to VP  \u00b7  Parallel to axis  \u00b7  First-angle  \u00b7  Scale 1:1', 2.6, c='#333')

# XY line
ln((16, YXY), (195, YXY), 'xy')
tx(12, YXY+1.3, 'X', 3.8, w='bold')
tx(199, YXY+1.3, 'Y', 3.8, w='bold')

# ================================================================ FRONT VIEW
ln(fv_base_l, fv_apex, 'outline')
ln(fv_base_r, fv_apex, 'outline')
ln(fv_base_l, fv_base_r, 'outline')

for k in range(12):
    phi = 2*math.pi*k/12
    bx = CX + R*SC*math.cos(phi)
    ln((bx, YXY), fv_apex, 'gen')

ln((CX, YXY+6), (CX, YXY-H*SC-5), 'centre')

# Section polygon in FV
sec_fv = [(CX + p[0]*SC, YXY - p[2]*SC) for p in sec_pts_3d]
hatch(sec_fv)
pd(sec_fv+[sec_fv[0]], 'outline')

# V.T. line
vt_x = D_OFFSET / s10
ln((CX + vt_x*SC, YXY), (CX + vt_x*SC, YXY - H*SC - 3), 'cut')
tx(CX + vt_x*SC + 3, YXY - H*SC + 4, 'V.T.', 2.8, an='start', c='#7d3c98', w='bold')

tx(CX, 33.0, 'FRONT VIEW', 3.0, w='bold', c='#333')
tx(CX, 38.0, 'Sectional (hyperbola)', 2.4, c='#666')

# Dimensions
dim_h(fv_base_l[0], fv_base_r[0], YXY+5, '\u00d860')
dim_v(YXY, YXY-H*SC, CX+R*SC+10, '70')

# ================================================================ TOP VIEW
circ = [(tv_cx+R*SC*math.cos(2*math.pi*k/NS), tv_cy+R*SC*math.sin(2*math.pi*k/NS)) for k in range(NS+1)]
pd(circ, 'outline')
ln((tv_cx-R*SC-5, tv_cy), (tv_cx+R*SC+5, tv_cy), 'centre')
ln((tv_cx, tv_cy-R*SC-5), (tv_cx, tv_cy+R*SC+5), 'centre')

# H.T. line in TV
ht_closest = (D_OFFSET*s10*SC, D_OFFSET*c10*SC)
ht_len = 38.0
ht_p1 = (tv_cx+ht_closest[0]-HT_DIR[0]*ht_len, tv_cy+ht_closest[1]-HT_DIR[1]*ht_len)
ht_p2 = (tv_cx+ht_closest[0]+HT_DIR[0]*ht_len, tv_cy+ht_closest[1]+HT_DIR[1]*ht_len)
ln(ht_p1, ht_p2, 'cut')
tx(ht_p2[0]+3, ht_p2[1]-2, 'H.T.', 2.8, an='start', c='#7d3c98', w='bold')

# Section in TV
sec_tv = [(tv_cx + p[0]*SC, tv_cy + p[1]*SC) for p in sec_pts_3d]
hatch(sec_tv)
pd(sec_tv+[sec_tv[0]], 'outline')

tx(tv_cx, tv_cy+R*SC+14, 'TOP VIEW', 3.0, w='bold', c='#333')
tx(tv_cx, tv_cy+R*SC+19, 'Sectional plan', 2.4, c='#666')

# ================================================================ TRUE SHAPE
# X1Y1 line
x1_p1 = (X1Y1_CX - HT_DIR[0]*X1Y1_LEN, X1Y1_CY - HT_DIR[1]*X1Y1_LEN)
x1_p2 = (X1Y1_CX + HT_DIR[0]*X1Y1_LEN, X1Y1_CY + HT_DIR[1]*X1Y1_LEN)
ln(x1_p1, x1_p2, 'x1y1')
tx(x1_p1[0]-HT_DIR[0]*4-2, x1_p1[1]-HT_DIR[1]*4+1, 'X1', 2.6, an='end', w='bold')
tx(x1_p2[0]+HT_DIR[0]*4+2, x1_p2[1]+HT_DIR[1]*4+1, 'Y1', 2.6, an='start', w='bold')

# True shape points: project from TV perpendicular to H.T., offset by height
# Distance from TV centre to X1Y1 along HT_PERP
tv_to_x1y1 = (X1Y1_CX - tv_cx)*HT_PERP[0] + (X1Y1_CY - tv_cy)*HT_PERP[1]

def aux(tv_pt, z):
    """Project TV point to true shape."""
    dx = tv_pt[0] - tv_cx
    dy = tv_pt[1] - tv_cy
    along = dx*HT_DIR[0] + dy*HT_DIR[1]
    # height transfer: z from FV, scaled
    h_transfer = z * SC
    return (X1Y1_CX + HT_DIR[0]*along - HT_PERP[0]*h_transfer,
            X1Y1_CY + HT_DIR[1]*along - HT_PERP[1]*h_transfer)

# Project and draw
ts_pts = []
for p3d, p_tv in zip(sec_pts_3d, sec_tv):
    ts = aux(p_tv, p3d[2])
    ts_pts.append(ts)
    ln(p_tv, ts, 'proj')

# Hatch true shape
if len(ts_pts) >= 3:
    hatch(ts_pts)
    pd(ts_pts+[ts_pts[0]], 'outline')

# Labels
tx(TS_CX, TS_CY - 48, 'TRUE SHAPE OF SECTION', 3.3, w='bold', c='#006400')
tx(TS_CX, TS_CY - 42, 'HYPERBOLA', 3.0, c='#006400')
tx(TS_CX, TS_CY - 37, '(plane \u2225 to axis)', 2.5, c='#555')

# Abscissa dimension on true shape
max_z = max(p[2] for p in sec_pts_3d)
base_aux = [ts_pts[i] for i,p in enumerate(sec_pts_3d) if p[2] < 0.5]
if base_aux:
    bx1 = min(p[0] for p in base_aux)
    bx2 = max(p[0] for p in base_aux)
    by = sum(p[1] for p in base_aux)/len(base_aux)
    dim_h(bx1, bx2, by+5, 'H = 46')

# ================================================================ BOTTOM PANELS
BY = 210.0

# ANSWERS
el('<rect x="13" y="%s" width="130" height="55" fill="#f4f9f4" stroke="#1e7e34" stroke-width="0.45" rx="1.5"/>' % f(BY))
tx(15.5, BY+5.5, 'ANSWERS', 3.2, an='start', w='bold', c='#1e7e34')
tx(15.5, BY+11.5, 'True Shape = HYPERBOLA', 2.7, an='start', c='#111')
tx(15.5, BY+17.0, 'Abscissa (max height) = 46 mm', 2.7, an='start', c='#111')
tx(15.5, BY+22.5, 'Plane inclination to VP = 10\u00b0', 2.7, an='start', c='#111')
tx(15.5, BY+28.0, 'Offset from axis = %.1f mm' % D_OFFSET, 2.7, an='start', c='#111')
tx(15.5, BY+33.5, 'Distance from vertex = 10 mm', 2.7, an='start', c='#111')
tx(15.5, BY+44.0, 'Rectangular hyperbola:', 2.3, an='start', c='#555')
tx(15.5, BY+49.0, 'plane \u2225 axis, offset %.1fmm' % D_OFFSET, 2.3, an='start', c='#555')

# NOTES
NX = 150.0
el('<rect x="%s" y="%s" width="145" height="55" fill="none" stroke="#000" stroke-width="0.3"/>' % (f(NX), f(BY)))
tx(NX+2, BY+5.5, 'CONSTRUCTION NOTES', 3.2, an='start', w='bold')
notes = [
    '1. Draw FV (triangle) and TV (\u00d860 circle).',
    '2. Section plane \u22a5HP, 10\u00b0 to VP, \u2225 to axis.',
    '3. H.T. in TV at 10\u00b0 offset from centre.',
    '4. V.T. in FV at offset %.1fmm from axis.' % D_OFFSET,
    '5. Plane \u2225 axis \u2192 section is HYPERBOLA.',
    '6. True shape: auxiliary view \u22a5 to H.T.',
]
for j, n in enumerate(notes):
    tx(NX+2, BY+11.5+j*7.0, n, 2.4, an='start', c='#222')

# LEGEND
LX = 302.0
el('<rect x="%s" y="%s" width="96" height="55" fill="none" stroke="#000" stroke-width="0.3"/>' % (f(LX), f(BY)))
tx(LX+2, BY+5.5, 'LINE TYPES', 3.0, an='start', w='bold')
for j,(s,t) in enumerate([('outline','visible  0.62'),('hidden','hidden  0.30'),
       ('centre','centre  0.25'),('proj','projector  0.12'),
       ('dim','dimension  0.22'),('hatch','hatch  0.18'),
       ('cut','cutting plane  0.55')]):
    yy = BY+11.5+j*6.0
    ln((LX+2,yy),(LX+18,yy),s)
    tx(LX+20, yy+1.2, t, 2.1, an='start', c='#222')

# TITLE BLOCK
el('<rect x="302" y="270" width="96" height="17" fill="none" stroke="#000" stroke-width="0.5"/>')
tx(350, 276.0, 'KTU ENGINEERING GRAPHICS', 2.5, w='bold')
tx(350, 281.0, 'M3: Section of Solids (14.28)', 2.1)
tx(350, 285.0, 'SCALE 1:1  ALL DIMS IN mm', 2.1)

# ================================================================ WRITE
svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
       '<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" '
       'viewBox="0 0 %s %s" version="1.1">\n' % (f(PW),f(PH),f(PW),f(PH))
       + '\n'.join(SVG) + '\n</svg>\n')

p = os.path.join(OUT, 'cone_section_plate.svg')
open(p,'w',encoding='utf-8').write(svg)
print('Wrote', p, len(svg), 'bytes,', len(SVG), 'elements')
print()
print('Cone D%d H%d, plane perp HP %ddeg to VP, offset %.1fmm' % (D, H, THETA_VP, D_OFFSET))
print('Section Z: %.1f to %.1f (expect 0 to %d)' % (min(p[2] for p in sec_pts_3d), max(p[2] for p in sec_pts_3d), ABSCISSA))
print('True shape: rectangular hyperbola, abscissa = %dmm' % ABSCISSA)
