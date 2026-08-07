# -*- coding: utf-8 -*-
"""
KTU Engineering Graphics - Universal Plate Generator (v3).

Generates textbook-quality SVG plates for ANY problem from the 5 modules:
  M1: Projections of Straight Lines
  M2: Projections of Solids
  M3: Section of Solids
  M4: Development of Surfaces
  M5: Isometric Projection

Usage:
  python plate.py problem.json          # from JSON file
  python plate.py --inline '{...}'      # inline JSON
  python plate.py                       # run demo (cone section)

Output: SVG file in same directory, then render.py converts to PNG/PDF.
"""
import math, os, sys, json

OUT = os.path.dirname(os.path.abspath(__file__))
YXY = 112.0  # XY line Y position (shared)

# =====================================================================
# 3D MATH PRIMITIVES
# =====================================================================
def rad(d): return d * math.pi / 180.0
def deg(r): return r * 180.0 / math.pi

I3 = ((1,0,0),(0,1,0),(0,0,1))

def rotX(a):
    c,s = math.cos(rad(a)), math.sin(rad(a))
    return ((1,0,0),(0,c,-s),(0,s,c))
def rotY(a):
    c,s = math.cos(rad(a)), math.sin(rad(a))
    return ((c,0,s),(0,1,0),(-s,0,c))
def rotZ(a):
    c,s = math.cos(rad(a)), math.sin(rad(a))
    return ((c,-s,0),(s,c,0),(0,0,1))
def mmul(A,B):
    return tuple(tuple(sum(A[i][k]*B[k][j] for k in range(3)) for j in range(3)) for i in range(3))
def mv(M,v):
    return tuple(sum(M[i][j]*v[j] for j in range(3)) for i in range(3))
def vadd(a,b): return (a[0]+b[0],a[1]+b[1],a[2]+b[2])
def vsub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def vmul(a,s): return (a[0]*s,a[1]*s,a[2]*s)
def vdot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def vlen(a): return math.sqrt(vdot(a,a))
def vcross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def vunit(a):
    L=vlen(a)
    return (a[0]/L,a[1]/L,a[2]/L) if L>1e-12 else (0,0,0)

# =====================================================================
# SOLID CONSTRUCTORS
# =====================================================================
def _ngon(n, R, phase=0.0):
    return [(R*math.cos(rad(phase)+2*math.pi*k/n), R*math.sin(rad(phase)+2*math.pi*k/n), 0.0) for k in range(n)]

def R_from_edge(n, edge):
    return edge / (2.0*math.sin(math.pi/n))

def make_pyramid(N, edge=None, R=None, h=30.0, phase=-90.0):
    R = R if R is not None else R_from_edge(N, edge)
    V = _ngon(N, R, phase) + [(0.0, 0.0, h)]
    F = [tuple(range(N-1,-1,-1))]
    for k in range(N): F.append((k,(k+1)%N,N))
    names = {k: chr(ord('a')+k) for k in range(N)}
    names[N] = 'o'
    real = [(k,(k+1)%N) for k in range(N)] + [(k,N) for k in range(N)]
    return {'V':V, 'F':F, 'names':names, 'real':real, 'kind':'pyramid', 'N':N, 'R':R, 'h':h}

def make_prism(N, edge=None, R=None, h=30.0, phase=-90.0):
    R = R if R is not None else R_from_edge(N, edge)
    b = _ngon(N, R, phase)
    V = b + [(p[0],p[1],h) for p in b]
    F = [tuple(range(N-1,-1,-1)), tuple(range(N,2*N))]
    for k in range(N): F.append((k,(k+1)%N,N+(k+1)%N,N+k))
    names = {k: chr(ord('a')+k) for k in range(N)}
    names.update({N+k: chr(ord('a')+k)+"'" for k in range(N)})
    real = [(k,(k+1)%N) for k in range(N)]+[(N+k,N+(k+1)%N) for k in range(N)]+[(k,N+k) for k in range(N)]
    return {'V':V, 'F':F, 'names':names, 'real':real, 'kind':'prism', 'N':N, 'R':R, 'h':h}

def make_cone(d, h, N=144, phase=-90.0):
    R = d/2.0
    V = _ngon(N, R, phase) + [(0.0, 0.0, h)]
    F = [tuple(range(N-1,-1,-1))]
    for k in range(N): F.append((k,(k+1)%N,N))
    names = {N: 'o'}
    real = [(k,(k+1)%N) for k in range(N)]
    return {'V':V, 'F':F, 'names':names, 'real':real, 'kind':'cone', 'N':N, 'R':R, 'h':h, 'd':d}

def make_cylinder(d, h, N=144, phase=-90.0):
    R = d/2.0
    b = _ngon(N, R, phase)
    V = b + [(p[0],p[1],h) for p in b]
    F = [tuple(range(N-1,-1,-1)), tuple(range(N,2*N))]
    for k in range(N): F.append((k,(k+1)%N,N+(k+1)%N,N+k))
    names = {}
    real = [(k,(k+1)%N) for k in range(N)]+[(N+k,N+(k+1)%N) for k in range(N)]
    return {'V':V, 'F':F, 'names':names, 'real':real, 'kind':'cylinder', 'N':N, 'R':R, 'h':h, 'd':d}

# =====================================================================
# PLANE AND SECTION
# =====================================================================
class Plane:
    def __init__(self, n, c=0.0):
        self.n = vunit(n)
        self.c = float(c)
    def side(self, p):
        return vdot(self.n, p) - self.c
    def perp_VP(theta_HP, through):
        n = (math.sin(rad(theta_HP)), 0.0, math.cos(rad(theta_HP)))
        return Plane(n, vdot(vunit(n), through))

def cut_solid(sol, plane, keep='below'):
    sgn = 1.0 if keep=='below' else -1.0
    V, F, real = sol['V'], sol['F'], sol['real']
    NV, idx = [], {}
    def add(p):
        key = (round(p[0],6), round(p[1],6), round(p[2],6))
        if key not in idx: idx[key]=len(NV); NV.append(tuple(p))
        return idx[key]
    newF, cutsegs = [], []
    for fi,fa in enumerate(F):
        pts = [V[i] for i in fa]
        out, oncut = [], []
        for k in range(len(pts)):
            P,Q = pts[k], pts[(k+1)%len(pts)]
            sp,sq = sgn*plane.side(P), sgn*plane.side(Q)
            if sp<=1e-12:
                out.append(P)
                if abs(sp)<=1e-12: oncut.append(P)
            if sp*sq < -1e-12:
                t = sp/(sp-sq)
                X = (P[0]+(Q[0]-P[0])*t, P[1]+(Q[1]-P[1])*t, P[2]+(Q[2]-P[2])*t)
                out.append(X); oncut.append(X)
        if len(out)<3: continue
        ii = [add(p) for p in out]
        newF.append(tuple(ii))
        if len(oncut)>=2: cutsegs.append((oncut[0], oncut[-1]))
    # chain cut segments
    poly = _chain(cutsegs)
    if len(poly)>=3:
        pi = [add(p) for p in poly]
        newF.append(tuple(pi))
    return {'V':NV, 'F':newF, 'names':{}, 'real':set(), 'kind':sol['kind']+'_cut'}, poly

def _chain(segs, tol=1e-6):
    if not segs: return []
    segs = [s for s in segs if vlen(vsub(s[0],s[1]))>tol]
    if not segs: return []
    loop = [segs[0][0], segs[0][1]]
    used = {0}
    for _ in range(len(segs)*2):
        tail = loop[-1]; nxt = None
        for i,(A,B) in enumerate(segs):
            if i in used: continue
            if vlen(vsub(A,tail))<1e-4: nxt=(i,B); break
            if vlen(vsub(B,tail))<1e-4: nxt=(i,A); break
        if nxt is None: break
        used.add(nxt[0]); loop.append(nxt[1])
    if vlen(vsub(loop[0],loop[-1]))<1e-4: loop.pop()
    return loop

def true_shape_2d(poly3d, plane):
    u = vunit(vcross((0,0,1), plane.n))
    if vlen(u)<1e-9: u = (1,0,0)
    v = vunit(vcross(plane.n, u))
    o = poly3d[0]
    return [(vdot(vsub(p,o),u), -vdot(vsub(p,o),v)) for p in poly3d]

def polygon_area(pts):
    s = 0.0
    for i in range(len(pts)):
        a,b = pts[i], pts[(i+1)%len(pts)]
        s += a[0]*b[1] - b[0]*a[1]
    return abs(s)*0.5

# =====================================================================
# SVG PRIMITIVES
# =====================================================================
SVG = []
def el(s): SVG.append(s)
def f(x): return ('%.4f' % x).rstrip('0').rstrip('.')
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

STYLE = {
    'outline': 'fill:none;stroke:#000;stroke-width:0.62;stroke-linecap:round;stroke-linejoin:round',
    'hidden':  'fill:none;stroke:#000;stroke-width:0.3;stroke-dasharray:2.6,1.4',
    'centre':  'fill:none;stroke:#0b57a4;stroke-width:0.25;stroke-dasharray:9,1.8,1.6,1.8',
    'gen':     'fill:none;stroke:#3a3a3a;stroke-width:0.16',
    'genh':    'fill:none;stroke:#7a7a7a;stroke-width:0.14;stroke-dasharray:1.8,1.4',
    'proj':    'fill:none;stroke:#c9a07a;stroke-width:0.1',
    'cons':    'fill:none;stroke:#b06a2e;stroke-width:0.15',
    'dim':     'fill:none;stroke:#c0392b;stroke-width:0.2',
    'rest':    'fill:none;stroke:#c0392b;stroke-width:1.35;stroke-linecap:round',
    'cut':     'fill:none;stroke:#7d3c98;stroke-width:0.55;stroke-dasharray:11,2,2,2,2,2',
    'hatch':   'fill:none;stroke:#2d7d46;stroke-width:0.18',
    'xy':      'fill:none;stroke:#000;stroke-width:0.55',
    'border':  'fill:none;stroke:#000;stroke-width:0.7',
    'thin':    'fill:none;stroke:#000;stroke-width:0.25',
}

def line(p, q, style):
    el('<line x1="%s" y1="%s" x2="%s" y2="%s" style="%s"/>' % (f(p[0]),f(p[1]),f(q[0]),f(q[1]),STYLE[style]))

def path_d(pts, style):
    if len(pts)<2: return
    el('<path d="M %s" style="%s"/>' % (' L '.join('%s,%s'%(f(x),f(y)) for x,y in pts), STYLE[style]))

def text(x, y, s, size=3.1, anchor='middle', col='#000', weight='normal', rot=None):
    tr = ' transform="rotate(%s %s %s)"'%(f(rot),f(x),f(y)) if rot is not None else ''
    el('<text x="%s" y="%s" font-family="Arial,Helvetica,sans-serif" font-size="%s" '
       'font-weight="%s" text-anchor="%s" fill="%s"%s>%s</text>'
       % (f(x),f(y),f(size),weight,anchor,col,tr,esc(s)))

def dot(p, col='#0b57a4', r=0.55):
    el('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(p[0]),f(p[1]),f(r),col))

def arrow(tip, ang, col='#c0392b', L=2.5, W=0.8):
    a = math.radians(ang)
    bx,by = tip[0]-L*math.cos(a), tip[1]-L*math.sin(a)
    px,py = -math.sin(a)*W, math.cos(a)*W
    el('<path d="M %s,%s L %s,%s L %s,%s Z" fill="%s"/>' %
       (f(tip[0]),f(tip[1]),f(bx+px),f(by+py),f(bx-px),f(by-py),col))

def hatch_poly(pts, ang=45.0, pitch=2.6):
    if len(pts)<3: return
    ca,sa = math.cos(rad(-ang)), math.sin(rad(-ang))
    loc = [(p[0]*ca+p[1]*sa, -p[0]*sa+p[1]*ca) for p in pts]
    vmin = min(q[1] for q in loc); vmax = max(q[1] for q in loc)
    k0 = int(math.floor(vmin/pitch))+1; k1 = int(math.ceil(vmax/pitch))
    for k in range(k0,k1):
        v = k*pitch
        xs = []
        for i in range(len(loc)):
            a,b = loc[i], loc[(i+1)%len(loc)]
            if abs(b[1]-a[1])<1e-12: continue
            t = (v-a[1])/(b[1]-a[1])
            if -1e-9<=t<=1+1e-9: xs.append(a[0]+t*(b[0]-a[0]))
        xs.sort()
        for i in range(0,len(xs)-1,2):
            if xs[i+1]-xs[i]<0.25: continue
            p = (xs[i]*ca-v*sa, xs[i]*sa+v*ca)
            q = (xs[i+1]*ca-v*sa, xs[i+1]*sa+v*ca)
            line(p, q, 'hatch')

def dim_h(x1, x2, y, txt, exta=None, extb=None):
    if exta is not None: line((x1,exta),(x1,y+1.8),'dim')
    if extb is not None: line((x2,extb),(x2,y+1.8),'dim')
    line((x1,y),(x2,y),'dim'); arrow((x1,y),180); arrow((x2,y),0)
    text((x1+x2)/2, y-1.4, txt, 2.8, col='#c0392b')

def dim_v(y1, y2, x, txt, exta=None, extb=None):
    if exta is not None: line((exta,y1),(x+1.8,y1),'dim')
    if extb is not None: line((extb,y2),(x+1.8,y2),'dim')
    line((x,y1),(x,y2),'dim'); arrow((x,y1),-90); arrow((x,y2),90)
    text(x-1.5,(y1+y2)/2, txt, 2.8, col='#c0392b', rot=-90)

def dim_aligned(p, q, off, txt):
    dx,dy = q[0]-p[0], q[1]-p[1]
    L = math.hypot(dx,dy); ux,uy = dx/L, dy/L
    nx,ny = -uy, ux
    P = (p[0]+nx*off, p[1]+ny*off)
    Q = (q[0]+nx*off, q[1]+ny*off)
    line(p,(p[0]+nx*(off+1.8*(1 if off>0 else -1)),p[1]+ny*(off+1.8*(1 if off>0 else -1))),'dim')
    line(q,(q[0]+nx*(off+1.8*(1 if off>0 else -1)),q[1]+ny*(off+1.8*(1 if off>0 else -1))),'dim')
    line(P,Q,'dim')
    ang = math.degrees(math.atan2(uy,ux))
    arrow(P,ang+180); arrow(Q,ang)
    if ang>90 or ang<-90: ang+=180
    mx,my = (P[0]+Q[0])/2-nx*1.5,(P[1]+Q[1])/2-ny*1.5
    text(mx,my,txt,2.8,col='#c0392b',rot=ang)

def dim_ang(cx,cy,r,a1,a2,txt,tro=6.0):
    n=60
    pts=[(cx+r*math.cos(rad(a1+(a2-a1)*i/n)), cy+r*math.sin(rad(a1+(a2-a1)*i/n))) for i in range(n+1)]
    path_d(pts,'dim'); s=1 if a2>a1 else -1
    arrow(pts[0],a1+90*s+180); arrow(pts[-1],a2+90*s)
    am=rad((a1+a2)/2)
    text(cx+(tro)*math.cos(am),cy+(tro)*math.sin(am)+1.0,txt,2.8,col='#c0392b')

# =====================================================================
# PROJECTION (First-Angle)
# =====================================================================
def proj_FV(p, x0, yxy):
    return (x0+p[0], yxy-p[2])

def proj_TV(p, x0, yxy, dvp=0):
    return (x0+p[0], yxy+dvp+p[1])

# =====================================================================
# SOLID DRAWING
# =====================================================================
def draw_solid_outline(sol, proj_fn, view='FV', NS=72):
    V = sol['V']
    # draw edges
    for (a,b) in sol.get('real',[]):
        if a < len(V) and b < len(V):
            line(proj_fn(V[a]), proj_fn(V[b]), 'outline')
    # draw generators for cone/cylinder
    if sol['kind'] in ('cone','cone_cut'):
        N = sol.get('N',144)
        apex = V[-1]
        for k in range(0,N,N//12):
            phi = 2*math.pi*k/N
            R = sol.get('R',30)
            base_p = (R*math.cos(phi), R*math.sin(phi), 0.0)
            line(proj_fn(base_p), proj_fn(apex), 'gen')

def draw_section_hatch(poly2d):
    if len(poly2d)>=3:
        hatch_poly(poly2d, 45.0, 2.4)
        path_d(poly2d+[poly2d[0]], 'outline')

# =====================================================================
# MAIN PLATE GENERATOR
# =====================================================================
def generate_plate(problem, out_path=None):
    """
    Generate an SVG plate for any engineering graphics problem.
    
    Layout: 
      Top 2/3:  FV (left) | TV (center) | True Shape (right)
      Bottom:   Answers | Construction Notes | Legend | Title block
    """
    PW, PH = 420.0, 297.0
    title = problem.get('title', 'ENGINEERING GRAPHICS')
    subtitle = problem.get('subtitle', 'First-Angle Projection · Scale 1:1')
    module = problem.get('module', '')
    
    stages = problem.get('stages', [])
    true_shape_data = problem.get('true_shape', None)
    
    # --- Fixed layout positions ---
    # FV center
    fv_x = 120.0
    # TV center  
    tv_x = 120.0
    tv_y_off = 70.0  # TV below XY line
    # True Shape center
    ts_x = 290.0
    ts_y = 70.0  # same vertical band as FV
    
    YXY = 112.0  # XY line Y position
    
    # sheet
    el('<rect x="0" y="0" width="420" height="297" fill="#ffffff"/>')
    el('<rect x="8" y="8" width="404" height="281" style="%s"/>' % STYLE['border'])
    el('<rect x="11" y="11" width="398" height="275" fill="none" stroke="#000" stroke-width="0.25"/>')
    
    # title - single line, centered, with room
    text(210, 20.0, title, 4.5, weight='bold')
    text(210, 26.0, subtitle, 2.8, col='#333')
    
    # XY line
    line((20, YXY), (200, YXY), 'xy')
    text(16, YXY+1.3, 'X', 3.8, weight='bold')
    text(204, YXY+1.3, 'Y', 3.8, weight='bold')
    
    # ==================== DRAW FV ====================
    if stages:
        stage = stages[0]
        sol = stage.get('solid')
        if sol:
            def fv(p): return proj_FV(p, fv_x, YXY)
            def tv(p): return proj_TV(p, tv_x, YXY, tv_y_off)
            
            # Draw cone
            draw_solid_outline(sol, fv, 'FV')
            draw_solid_outline(sol, tv, 'TV')
            
            # Axis centre lines
            if sol['kind'] in ('cone','cone_cut','cylinder'):
                if sol['kind'] in ('cone','cone_cut'):
                    top = sol['V'][-1]
                    base_c = (0,0,0)
                else:
                    top = (0,0,sol['h'])
                    base_c = (0,0,0)
                line(fv(base_c), fv(top), 'centre')
                line(tv(base_c), tv(top), 'centre')
            
            # Section hatching in FV
            section = stage.get('section')
            if section:
                poly2d_fv = section.get('poly2d_fv')
                if poly2d_fv and len(poly2d_fv) >= 3:
                    fv_pts = [(fv_x + p[0], YXY - p[1]) for p in poly2d_fv]
                    hatch_poly(fv_pts, 45.0, 2.4)
                    path_d(fv_pts + [fv_pts[0]], 'outline')
                
                poly2d_tv = section.get('poly2d_tv')
                if poly2d_tv and len(poly2d_tv) >= 3:
                    tv_pts = [(tv_x + p[0], YXY + tv_y_off + p[1]) for p in poly2d_tv]
                    hatch_poly(tv_pts, 45.0, 2.4)
                    path_d(tv_pts + [tv_pts[0]], 'outline')
            
            # Section plane traces
            sec_notes = stage.get('section_notes', {})
            vt_info = sec_notes.get('vt_fv')
            if vt_info:
                x_vt = fv_x + vt_info.get('x', 0)
                line((x_vt, YXY), (x_vt, YXY - vt_info.get('h', 70)), 'cut')
                text(x_vt + 3, YXY - vt_info.get('h', 70) + 5, 'V.T.', 3.0, anchor='start', col='#7d3c98', weight='bold')
            
            ht_info = sec_notes.get('ht_tv')
            if ht_info:
                cx_ht = tv_x + ht_info.get('x', 0)
                cy_ht = YXY + tv_y_off + ht_info.get('y', 0)
                angle = ht_info.get('angle', 10)
                length = ht_info.get('length', 45)
                dx = length * math.cos(rad(angle))
                dy = length * math.sin(rad(angle))
                line((cx_ht - dx, cy_ht - dy), (cx_ht + dx, cy_ht + dy), 'cut')
                text(cx_ht + dx + 3, cy_ht + dy - 2, 'H.T.', 3.0, anchor='start', col='#7d3c98', weight='bold')
        
        # View labels
        text(fv_x, 33.0, 'FRONT VIEW', 3.2, weight='bold', col='#333')
        text(tv_x, YXY + tv_y_off + 45, 'TOP VIEW', 3.2, weight='bold', col='#333')
    
    # ==================== DRAW TRUE SHAPE ====================
    if true_shape_data:
        ts_pts = true_shape_data.get('points', [])
        ts_label = true_shape_data.get('label', 'TRUE SHAPE OF SECTION')
        ts_type = true_shape_data.get('type', '')
        ts_dims = true_shape_data.get('dims', [])
        
        if ts_pts and len(ts_pts) >= 3:
            # Center the true shape in its panel
            xs = [p[0] for p in ts_pts]
            ys = [p[1] for p in ts_pts]
            cx = (min(xs) + max(xs)) / 2
            cy = (min(ys) + max(ys)) / 2
            scale = true_shape_data.get('scale', 1.0)
            
            # Draw border
            el('<rect x="%s" y="%s" width="120" height="100" fill="none" stroke="#000" stroke-width="0.2" stroke-dasharray="3,2"/>' % (f(ts_x - 60), f(ts_y - 50)))
            
            # Draw true shape polygon
            ts_draw = [(ts_x + (p[0] - cx) * scale, ts_y + (p[1] - cy) * scale) for p in ts_pts]
            hatch_poly(ts_draw, 45.0, 2.4)
            path_d(ts_draw + [ts_draw[0]], 'outline')
            
            # Dimension the true shape
            for d in ts_dims:
                if d.get('type') == 'h':
                    x1 = ts_x + (d['x1'] - cx) * scale
                    x2 = ts_x + (d['x2'] - cx) * scale
                    y = ts_y + (d['y'] - cy) * scale
                    dim_h(x1, x2, y + 5, d['text'])
                elif d.get('type') == 'v':
                    y1 = ts_y + (d['y1'] - cy) * scale
                    y2 = ts_y + (d['y2'] - cy) * scale
                    x = ts_x + (d['x'] - cx) * scale
                    dim_v(y1, y2, x + 5, d['text'])
        
        # True shape label
        text(ts_x, ts_y - 58, ts_label, 3.5, weight='bold', col='#006400')
        if ts_type:
            text(ts_x, ts_y - 53, ts_type, 3.0, col='#333')
    
    # ==================== DIMENSIONS ====================
    dims = problem.get('dimensions', [])
    for d in dims:
        kind = d.get('type','h')
        if kind == 'h':
            dim_h(d['x1']+fv_x, d['x2']+fv_x, d['y'], d['text'])
        elif kind == 'v':
            dim_v(d['y1'], d['y2'], d['x']+fv_x, d['text'])
    
    # ==================== ANSWERS BOX ====================
    answers = problem.get('answers', {})
    if answers:
        BY = 210.0
        BW = 130.0
        bh = 12 + len(answers) * 5.5
        el('<rect x="13" y="%s" width="%s" height="%s" fill="#f4f9f4" stroke="#1e7e34" stroke-width="0.45" rx="1.5"/>' % (f(BY), f(BW), f(bh)))
        text(15.5, BY + 5.5, 'ANSWERS', 3.2, anchor='start', weight='bold', col='#1e7e34')
        for j, (k, v) in enumerate(answers.items()):
            text(15.5, BY + 11.5 + j * 5.5, '%s = %s' % (k, v), 2.6, anchor='start', col='#222')
    
    # ==================== CONSTRUCTION NOTES ====================
    cnotes = problem.get('construction_notes', [])
    if cnotes:
        BY = 210.0
        NX = 150.0
        bh = 12 + len(cnotes) * 4.5
        el('<rect x="%s" y="%s" width="155" height="%s" fill="none" stroke="#000" stroke-width="0.3"/>' % (f(NX), f(BY), f(bh)))
        text(NX + 2, BY + 5.5, 'CONSTRUCTION NOTES', 3.2, anchor='start', weight='bold')
        for j, n in enumerate(cnotes[:6]):
            text(NX + 2, BY + 11.0 + j * 4.5, n, 2.4, anchor='start', col='#222')
    
    # ==================== LEGEND ====================
    BY = 210.0
    LX = 315.0
    el('<rect x="%s" y="%s" width="92" height="55" fill="none" stroke="#000" stroke-width="0.3"/>' % (f(LX), f(BY)))
    text(LX + 2, BY + 5.5, 'LINE TYPES', 3.0, anchor='start', weight='bold')
    leg = [('outline', 'visible  0.62'), ('hidden', 'hidden  0.30'),
           ('centre', 'centre  0.25'), ('proj', 'projector  0.10'),
           ('dim', 'dimension  0.20'), ('hatch', 'hatch  0.18'),
           ('cut', 'cutting plane  0.55')]
    for j, (s, t) in enumerate(leg):
        yy = BY + 11.0 + j * 6.0
        line((LX + 2, yy), (LX + 18, yy), s)
        text(LX + 20, yy + 1.2, t, 2.2, anchor='start', col='#222')
    
    # ==================== TITLE BLOCK ====================
    el('<rect x="315" y="270" width="92" height="17" fill="none" stroke="#000" stroke-width="0.5"/>')
    text(361, 276.0, 'KTU ENGINEERING GRAPHICS', 2.5, weight='bold')
    text(361, 281.0, module, 2.2)
    text(361, 285.0, 'SCALE 1:1  ALL DIMS IN mm', 2.2)
    
    # write SVG
    svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" '
           'viewBox="0 0 %s %s" version="1.1">\n' % (f(PW), f(PH), f(PW), f(PH))
           + '\n'.join(SVG) + '\n</svg>\n')
    
    if out_path is None:
        out_path = os.path.join(OUT, 'plate_output.svg')
    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(svg)
    print('Wrote', out_path, len(svg), 'bytes,', len(SVG), 'elements')
    return out_path

# =====================================================================
# BUILT-IN PROBLEM DEMOS
# =====================================================================
def demo_cone_section():
    """Problem 14.28: Cone D60 H70, section plane ⊥HP inclined 10° to VP, 
    passes through point 10mm from vertex. True shape = hyperbola, max height = 46mm.
    
    Plane is parallel to axis, offset d from axis, inclined 10° to VP.
    d = R*(1 - abscissa/H) = 30*(1 - 46/70) = 10.286mm
    """
    R = 30.0; H = 70.0; d_cone = 60.0
    
    cone = make_cone(d_cone, H)
    
    # Section plane: perpendicular to HP, inclined 10° to VP, parallel to axis
    # Offset from axis: d = R*(1 - abscissa/H) = 30*(1-46/70) = 10.286
    d_offset = R * (1.0 - 46.0/H)  # 10.286mm from axis
    
    # Plane equation: sin(10)*X + cos(10)*Y = d_offset
    # Intersect with cone generators: P(t) = (R*cos(phi)*(1-t), R*sin(phi)*(1-t), H*t)
    # t = 1 - d_offset / (R * sin(10 + phi))
    
    NSEC = 72
    sec_pts_3d = []
    for i in range(NSEC):
        phi = 2 * math.pi * i / NSEC
        denom = R * math.sin(rad(10) + phi)
        if abs(denom) < 0.01:
            continue
        t_val = 1.0 - d_offset / denom
        if -0.01 <= t_val <= 1.01:
            t_val = max(0.0, min(1.0, t_val))
            x = R * math.cos(phi) * (1.0 - t_val)
            y = R * math.sin(phi) * (1.0 - t_val)
            z = H * t_val
            sec_pts_3d.append((x, y, z))
    
    # Sort by angle for proper polygon
    if sec_pts_3d:
        cx = sum(p[0] for p in sec_pts_3d) / len(sec_pts_3d)
        cy = sum(p[1] for p in sec_pts_3d) / len(sec_pts_3d)
        sec_pts_3d.sort(key=lambda p: math.atan2(p[1]-cy, p[0]-cx))
    
    # Compute true shape
    plane_n = vunit((math.sin(rad(10)), math.cos(rad(10)), 0.0))
    plane_obj = Plane(plane_n, d_offset)
    ts = true_shape_2d(sec_pts_3d, plane_obj) if len(sec_pts_3d) >= 3 else []
    area = polygon_area(ts) if ts else 0.0
    
    # FV projection: (X, Z)
    sec_fv = [(p[0], p[2]) for p in sec_pts_3d]
    # TV projection: (X, Y)
    sec_tv = [(p[0], p[1]) for p in sec_pts_3d]
    
    # Section plane trace in FV: the plane is vertical, so in FV it appears as a line
    # The plane equation: sin(10)*X + cos(10)*Y = d_offset
    # In FV (looking along Y), the plane appears at X = d_offset/sin(10) when Y=0
    # But since the plane is inclined, it appears at different X for different Y
    # The visible trace in FV is a vertical line at the average X position
    vt_x = d_offset / math.sin(rad(10))  # X intercept at Y=0
    
    problem = {
        'title': 'SECTION OF SOLIDS — CONE CUT BY VERTICAL SECTION PLANE',
        'subtitle': 'Cone D60 H70 · Plane ⊥HP, 10° to VP · Parallel to axis · First-angle · Scale 1:1',
        'module': 'M3: Section of Solids (Problem 14.28, KRP-92)',
        'stages': [
            {
                'solid': cone,
                'label': 'FRONT VIEW + SECTIONAL TOP VIEW',
                'notes': [
                    'Cone: base D60mm, height 70mm.',
                    'Section plane ⊥HP, 10° to VP, parallel to axis.',
                    'Offset from axis = %.1fmm.' % d_offset,
                    'Section is a HYPERBOLA.',
                ],
                'section': {
                    'poly2d_fv': sec_fv,
                    'poly2d_tv': sec_tv,
                },
                'section_notes': {
                    'vt_fv': {'x': round(vt_x, 1), 'h': 70},
                    'ht_tv': {'x': 0, 'y': 0, 'angle': 10, 'length': 40},
                }
            }
        ],
        'answers': {
            'True Shape': 'HYPERBOLA',
            'Max Height (Abscissa H)': '46 mm',
            'Section Area': '%.1f mm\u00b2' % area,
            'Plane Inclination to VP': '10\u00b0',
            'Distance from Vertex': '10 mm',
            'Offset from Axis': '%.1f mm' % d_offset,
        },
        'true_shape': {
            'points': ts,
            'label': 'TRUE SHAPE OF SECTION',
            'type': 'HYPERBOLA  (plane \u2225 to axis)',
            'scale': 2.0,
            'dims': [
                {'type':'h', 'x1': min(p[0] for p in ts) if ts else -20,
                 'x2': max(p[0] for p in ts) if ts else 20,
                 'y': max(p[1] for p in ts) + 3 if ts else -5, 'text': 'H = 46'},
            ],
        },
        'dimensions': [
            {'type':'h', 'x1':-30, 'x2':30, 'y':YXY+5, 'text':'\u00d860'},
            {'type':'v', 'y1':YXY, 'y2':YXY-70, 'x':38, 'text':'70'},
        ],
        'construction_notes': [
            '1. Draw FV (triangle) and TV (circle D60).',
            '2. Section plane ⊥HP, 10\u00b0 to VP, ∥ to axis.',
            '3. Section plane offset %.1fmm from axis.' % d_offset,
            '4. Plane ∥ axis \u2192 section is HYPERBOLA.',
            '5. Abscissa (max height) = 46mm.',
            '6. True shape by auxiliary view ⊥ H.T.',
        ],
    }
    return problem

def demo_line():
    """M1: Line TL=80, θ=30°, φ=45°, end A at (0,40,20)."""
    TL = 80.0; TH = 30.0; PH = 45.0
    FV = TL*math.cos(rad(PH))  # 56.57
    TV = TL*math.cos(rad(TH))  # 69.28
    
    # Line endpoints in 3D
    A = (0.0, 40.0, 20.0)
    DX = TL*math.cos(rad(TH))*math.cos(rad(PH))
    DZ = TL*math.sin(rad(TH))
    DY = TL*math.sin(rad(PH))
    B = (A[0]+DX, A[1]+DY, A[2]+DZ)
    
    # Simple line representation
    line_pts = {'V':[A,B], 'F':[], 'names':{'a':0,'b':1}, 'real':{(0,1)}, 'kind':'line'}
    
    problem = {
        'title': 'PROJECTIONS OF STRAIGHT LINES',
        'subtitle': 'TL=80mm, θ=30° to HP, φ=45° to VP · First-angle projection · Scale 1:1',
        'module': 'M1: Projections of Straight Lines',
        'stages': [{
            'solid': line_pts,
            'label': 'Line AB',
            'notes': [
                'True Length = 80mm',
                'θ (HP) = 30°, φ (VP) = 45°',
                'FV = %.1fmm, TV = %.1fmm' % (FV, TV),
            ]
        }],
        'answers': {
            'True Length': '80.0 mm',
            'θ (inclination to HP)': '30.0°',
            'φ (inclination to VP)': '45.0°',
            'Front View Length': '%.2f mm' % FV,
            'Top View Length': '%.2f mm' % TV,
        },
        'construction_notes': [
            '1. TL = 80mm, θ = 30°, φ = 45°.',
            '2. FV = TL×cosφ = 80×cos45° = 56.57mm.',
            '3. TV = TL×cosθ = 80×cos30° = 69.28mm.',
            '4. DX = TL×cosθ×cosφ = 40mm.',
        ],
    }
    return problem

def demo_prism():
    """M2: Hexagonal prism, base 20mm, axis 50mm, on HP."""
    prism = make_prism(6, edge=20.0, h=50.0)
    problem = {
        'title': 'PROJECTIONS OF SOLIDS — HEXAGONAL PRISM',
        'subtitle': 'Base edge 20mm, axis 50mm · Resting on HP · First-angle projection · Scale 1:1',
        'module': 'M2: Projections of Solids',
        'stages': [{
            'solid': prism,
            'label': 'STAGE I — Prism on HP, axis ⊥ HP',
            'notes': ['Hexagonal prism: base edge 20mm, height 50mm.']
        }],
        'answers': {'Base Edge': '20 mm', 'Height': '50 mm'},
        'construction_notes': [
            '1. Draw hexagonal base in TV (true shape).',
            '2. Project FV: rectangular outline.',
            '3. Hidden edges shown as dashed lines.',
        ],
    }
    return problem

# =====================================================================
# CLI
# =====================================================================
def main():
    import argparse
    parser = argparse.ArgumentParser(description='Universal Engineering Graphics Plate Generator')
    parser.add_argument('spec_file', nargs='?', help='JSON problem spec file')
    parser.add_argument('--inline', type=str, help='Inline JSON spec')
    parser.add_argument('--demo', type=str, default='cone_section',
                       choices=['cone_section','line','prism'],
                       help='Built-in demo problem')
    parser.add_argument('-o', '--output', type=str, help='Output SVG path')
    args = parser.parse_args()
    
    if args.spec_file:
        with open(args.spec_file, 'r', encoding='utf-8') as fh:
            problem = json.load(fh)
    elif args.inline:
        problem = json.loads(args.inline.replace("'",'"'))
    elif args.demo == 'line':
        problem = demo_line()
    elif args.demo == 'prism':
        problem = demo_prism()
    else:
        problem = demo_cone_section()
    
    out = args.output or os.path.join(OUT, 'plate_output.svg')
    generate_plate(problem, out)

if __name__ == '__main__':
    main()
