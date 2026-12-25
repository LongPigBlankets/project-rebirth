"""The Basic Furnace (grade 1): the approved 19 m furnace in brick and iron, with the lift winding round it.

blender -b art_source/furnace/furnace_g2.blend --python-exit-code 1 --python tools/blender/grade_one_furnace_builder.py -- --output assets/buildings/furnace

Owner's rulings: 5 x 5 tiles, about 19 m tall, top two thirds of the base, slow taper, ribbed base 10% proud, a lift that
turns at each corner, no platforms, no studs on the shaft, and no process tanks beside it (no stoves, no dust catcher).
Blender's axes: X east, Y north, Z up. The origin is the middle of the plot. The iron runner that carries the tap out to
the port is a separate model (iron_runner_builder.py).
"""
import argparse, json, math, os, sys
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector as V

ROOT = Path(__file__).resolve().parents[2]
CON, REF, SHEET, IRON, WORK, SOOT, HOT, BRICK = 'Power_FineConcrete Furnace_Refractory Power_SheetGrey Power_ForgedIron Power_WorkingSteel Furnace_Soot Furnace_Hot Furnace_Brick'.split()
C = (1.22, -.40)      # the shaft
R, TAPER = 2.2, .667  # hearth radius, and the top's share of it
TOP, PEAK = 15.9, 18.55
Q = 3.17              # the lift's square round the shaft
DOCK = 5.             # the air port on the east side
UP = V((0, 0, 1))
# Smallest bar drawn, and the share of a circle's sides, at each distance.
DETAIL = {'near': (0., 1.), 'medium': (.056, .6), 'far': (.085, .36)}
LOD = 'near'
B = {}


def bm(m):
    if m not in B:
        B[m] = bmesh.new(); B[m].loops.layers.uv.new('Surface')
    return B[m]


def faces(m, pts, fs, smooth=False):
    b = bm(m); uv = b.loops.layers.uv.active; vs = [b.verts.new(p) for p in pts]
    for f in fs:
        try: q = b.faces.new([vs[i] for i in f])
        except ValueError: continue
        q.smooth = smooth; q.normal_update(); n = [abs(x) for x in q.normal]; k = n.index(max(n)); a = [i for i in range(3) if i != k]
        for l in q.loops: l[uv].uv = (l.vert.co[a[0]]*.4, l.vert.co[a[1]]*.4)


CUBE = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
SQUARE = ((-1,-1),(1,-1),(1,1),(-1,1))
def sides(n): return max(6, round(n*DETAIL[LOD][1]))
def hexa(m, p): faces(m, p, CUBE)
def box(m, c, s, rot=0.):
    r = Matrix.Rotation(rot, 3, 'Z'); hexa(m, [V(c)+r@V((x*s[0]/2, y*s[1]/2, z*s[2]/2)) for z in (-1,1) for x,y in SQUARE])
def frame(a, b):
    y = (V(b)-V(a)).normalized(); x = y.cross(UP); x = V((1,0,0)) if x.length < 1e-4 else x.normalized(); return x, y, x.cross(y)
def beam(m, a, b, w, h=None):
    h = h or w
    if max(w, h) < DETAIL[LOD][0]: return
    a, b = V(a), V(b); x, y, z = frame(a, b); hexa(m, [e+x*u*w/2+z*v*h/2 for e in (a,b) for u,v in SQUARE])
def lathe(m, c, rings, n=36, smooth=True):
    n = sides(n); pts = [(c[0]+r*math.cos(math.tau*i/n), c[1]+r*math.sin(math.tau*i/n), z) for z, r in rings for i in range(n)]
    faces(m, pts, [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i) for j in range(len(rings)-1) for i in range(n)], smooth)
def shell(m, c, rings, n=36):
    for a, b in zip(rings, rings[1:]): lathe(m, c, [a, b], n)
def disc(m, c, z, r, n=36):
    n = sides(n); faces(m, [(c[0]+r*math.cos(math.tau*i/n), c[1]+r*math.sin(math.tau*i/n), z) for i in range(n)], [tuple(range(n))])
def hoop(c, z, r, b=.06, out=.07):
    if LOD == 'far': lathe(IRON, c, [(z-b,r+out),(z+b,r+out)], 44)
    else: lathe(IRON, c, [(z-b,r-.02),(z-b,r+out),(z+b,r+out),(z+b,r-.03)], 44, False)
def tube(m, pts, r, n=12, bend=None):
    if r < DETAIL[LOD][0]*.6: return
    n = sides(n); pts = [V(p) for p in pts]; bend = bend or r*2.2; path = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        d = min(bend, (a-b).length*.49, (c-b).length*.49); p, q = b+(a-b).normalized()*d, b+(c-b).normalized()*d
        path += [p*(1-t)**2+b*2*t*(1-t)+q*t*t for t in ((0,.2,.4,.6,.8,1) if LOD == 'near' else (0,.5,1))]
    path.append(pts[-1]); x, y, z = frame(path[0], path[1]); rings = []
    for i, p in enumerate(path):
        d = ((path[i]-path[i-1]).normalized() if i else V((0,0,0)))+((path[i+1]-path[i]).normalized() if i+1 < len(path) else V((0,0,0)))
        d.normalize(); x = (x-d*x.dot(d)).normalized(); w = d.cross(x); rings.append([p+(x*math.cos(math.tau*k/n)+w*math.sin(math.tau*k/n))*r for k in range(n)])
    faces(m, [p for q in rings for p in q], [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i) for j in range(len(rings)-1) for i in range(n)], True)
    faces(m, rings[0], [tuple(reversed(range(n)))]); faces(m, rings[-1], [tuple(range(n))])
def collar(a, b, t, r, w=.09):
    a, b = V(a), V(b); d = (b-a).normalized(); p = a+(b-a)*t; tube(IRON, [p-d*w/2, p+d*w/2], r, 16)
def torus(m, c, z, big, r, n=48, k=10):
    n, k = sides(n), sides(k); pts = [(c[0]+(big+r*math.cos(q))*math.cos(p), c[1]+(big+r*math.cos(q))*math.sin(p), z+r*math.sin(q)) for p in [math.tau*i/n for i in range(n)] for q in [math.tau*j/k for j in range(k)]]
    faces(m, pts, [(i*k+j, ((i+1)%n)*k+j, ((i+1)%n)*k+(j+1)%k, i*k+(j+1)%k) for i in range(n) for j in range(k)], True)
def round_the_shaft(n, shift=.5):
    """Evenly spaced directions round the shaft, leaving out the tap on the south side."""
    for i in range(n):
        t = math.tau*(i+shift)/n; yield t, V((math.cos(t), math.sin(t), 0)), abs((t+math.pi/2+math.pi)%math.tau-math.pi)


def furnace():
    c, q = C, V((*C, 0)); h0, h1 = .3, 3.75; belt = h1+.55; rt = R*TAPER; ts = TOP-1.45; p, pt = R*1.1, 2.0
    lathe(CON, c, [(0,p+.3),(h0,p+.3)], 40); disc(CON, c, h0, p+.3, 40); lathe(BRICK, c, [(h0,R),(h1,R)], 44)
    # The reinforced base, 10% proud of the hearth, with hoops and tapered ribs.
    shell(BRICK, c, [(h0,p),(pt,p),(pt+.2,R)], 44)
    for z, b in ((h0+.17,.17),(1.0,.11),(pt-.13,.15)): hoop(c, z, p, b, .11)
    for t, d, tap in round_the_shaft(14):
        if tap < .42: continue
        e = V((-d.y,d.x,0))*.07; k = [q+d*(p-.03)+UP*h0, q+d*(p+.27)+UP*h0, q+d*(p+.13)+UP*pt, q+d*(p-.03)+UP*pt]
        hexa(IRON, [k[0]-e, k[1]-e, k[1]+e, k[0]+e, k[3]-e, k[2]-e, k[2]+e, k[3]+e])
    hoop(c, h1-.12, R, .09, .1)
    # The shaft: brick below, riveted iron above.
    shell(REF, c, [(h1,R+.02),(h1+.3,R-.02),(belt,R-.05)]); wall = lambda z: (R+.02)+(rt-R-.02)*max(0, (z-belt-.7)/(ts-belt-.7))
    zs = [belt+(ts-belt)*i/11 for i in range(12)]
    lathe(BRICK, c, [(z, wall(z)) for z in zs[:9]], 44); lathe(IRON, c, [(z, wall(z)) for z in zs[8:]], 44)
    for z in zs[:-1]: hoop(c, z, wall(z))
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        if i < 8: continue
        for t, d, _ in round_the_shaft(9, .5*(i%2)): beam(IRON, V((*c,a))+d*(wall(a)+.005), V((*c,b))+d*(wall(b)+.005), .035)
    # The blast ring and its nozzles.
    zb = h1-.65; torus(WORK, c, zb, R+.36, .18)
    for t, d, tap in round_the_shaft(16):
        if tap < .3: continue
        tube(WORK, [q+d*(R+.36)+UP*(zb-.15), q+d*(R+.34)+UP*(zb-.62), q+d*(R-.05)+UP*(zb-.85)], .085, 9, .12); box(IRON, q+d*(R+.06)+UP*(zb-.83), (.12,.34,.34), t)
    for t, d, _ in round_the_shaft(6, .25): beam(IRON, q+d*(R+.36)+UP*(zb+.2), q+d*(wall(belt)+.02)+UP*(belt+.35), .06)
    # Throat, hopper and bell.
    rh = rt+.3
    shell(REF, c, [(ts,rt),(ts+.28,rt)]); shell(SHEET, c, [(ts+.28,rt+.05),(ts+.75,rh),(TOP,rh)]); hoop(c, TOP-.05, rh, .05, .08)
    shell(SHEET, c, [(TOP,rh-.03),(TOP+.28,rh*.7),(TOP+.42,rh*.32)]); disc(IRON, c, TOP+.42, rh*.32); tube(WORK, [(*c,TOP+.3),(*c,TOP+.8)], .16)
    for s in (-.8,0,.8): t = -math.pi/2+s; d = V((math.cos(t), math.sin(t),0)); beam(IRON, V((*c,TOP+.72)), V((*c,TOP+.05))+d*(rh+.02), .07)
    # The tap hole, on the south side.
    x, y = c[0], c[1]-p
    box(REF, (x,y-.06,.95), (1.2,.5,1.3)); box(SOOT, (x,y-.32,.92), (.78,.05,.74)); box(HOT, (x,y-.345,.86), (.5,.03,.5)); box(IRON, (x,y-.31,1.56), (1.35,.12,.12))
    # Twin uptakes over the throat, and the downcomer that brings the gas to the ventilation's dock.
    r = .27
    for s in (-1, 1):
        d = V((s,0,0)); a = q+d*(rt-.05)+UP*(ts-.05); o = q+d*(rh+r+.14)
        tube(SHEET, [a, o+UP*(ts+.35), o+UP*(PEAK-.5), q+UP*PEAK], r, 14, .42)
        for z in (ts+.9, PEAK-.95): torus(IRON, (o.x,o.y), z, r+.01, .045, 16, 6)
        tube(WORK, [o+UP*(PEAK-.6), o+UP*(PEAK+.12)], .11, 10); lathe(IRON, (o.x,o.y), [(PEAK+.1,.05),(PEAK+.1,.2),(PEAK+.17,.2),(PEAK+.2,.03)], 14)
    back, low, side = 4.35, 2.05, 3.62; fall = V((-.6, back, 13.1)); start = q+UP*PEAK
    tube(SHEET, [start, fall, (fall.x,back,low), (side,back,low), (side,1.35,low), (4.45,.62,1.42), (4.45,.30,1.25)], .33 if LOD != 'far' else .33, 14, .55)
    for t in (.22,.45,.68,.88): collar(start, fall, t, .375)
    for z in (11.2, 8.6, 6.0, 3.6): collar((fall.x,back,z-.1), (fall.x,back,z+.1), .5, .375)
    for x in (.7, 2.6): # Saddles for the level run.
        box(CON, (x,back,.17), (.5,.5,.34)); beam(IRON, (x,back,.3), (x,back,low-.3), .14); beam(IRON, (x-.0,back-.38,low-.33), (x,back+.38,low-.33), .12); collar((x-.1,back,low), (x+.1,back,low), .5, .375)
    for z in (5.2, 9.4): # The lift's last tower steadies the tall pipe.
        for k in (.8, 1.7): beam(IRON, (k,C[1]+Q+.45,z), (fall.x,back,z), .09)
    return dict(rh=rh, ts=ts, zb=zb)


def gallery(a, b, w, h, ribs):
    """An enclosed stretch of the lift: sheet walls, iron ribs, side panels and an under-truss."""
    a, b = V(a), V(b); L = (b-a).length; x, y, z = frame(a, b); at = lambda s, u, v: a+y*s+x*u+z*v; beam(SHEET, a, b, w, h); n = max(1, round(L/ribs))
    for i in range(n+1):
        s = L*i/n; e = .035
        for u in (-w/2-e, w/2+e): beam(IRON, at(s,u,-h/2-.04), at(s,u,h/2+.06), .075)
        beam(IRON, at(s,-w/2-.07,h/2+e), at(s,w/2+.07,h/2+e), .075); beam(IRON, at(s,-w/2-.07,-h/2-.4), at(s,w/2+.07,-h/2-.4), .06)
        for u in (-w/2, w/2):
            beam(IRON, at(s,u,-h/2), at(s,u,-h/2-.4), .055)
            if i < n: beam(IRON, at(s,u,-h/2-.02 if i%2 else -h/2-.4), at(L*(i+1)/n,u,-h/2-.4 if i%2 else -h/2-.02), .045)
    for u in (-w/2,w/2): beam(IRON, at(0,u,-h/2-.4), at(L,u,-h/2-.4), .08); beam(IRON, at(0,u,-h/2), at(L,u,-h/2), .09)


def turn(p, z, w=1.10, h=1.15):
    """The box where the lift changes direction, on its lattice tower."""
    box(SHEET, (*p,z), (w,w,h))
    for x, y in SQUARE: beam(IRON, (p[0]+x*w/2,p[1]+y*w/2,z-h/2-.05), (p[0]+x*w/2,p[1]+y*w/2,z+h/2+.05), .1)
    for k in (-1,1): box(IRON, (*p,z+k*h/2), (w+.05,w+.05,.1))
    box(IRON, (*p,z+h/2+.14), (.45,.45,.16)); tube(WORK, [(p[0]-.3,p[1],z+h/2+.25),(p[0]+.3,p[1],z+h/2+.25)], .14, 10)
    top = z-.6; m = int(top/1.6)+1
    for x, y in SQUARE: beam(IRON, (p[0]+x*.45,p[1]+y*.45,.1), (p[0]+x*.45,p[1]+y*.45,top), .12); box(CON, (p[0]+x*.45,p[1]+y*.45,.12), (.25,.25,.24))
    for k in range(m):
        z0 = top*k/m; sq = [V((p[0]+x*.45,p[1]+y*.45,z0)) for x,y in SQUARE]
        for j in range(4):
            if k: beam(IRON, sq[j], sq[(j+1)%4], .07)
            if k or top < 2: beam(IRON, sq[j], sq[(j+1)%4]+UP*(top/m), .057)


def lift(rh):
    w, h, e = .82, .8, .5; W, S, E, N = C[0]-Q, C[1]-Q, C[0]+Q, C[1]+Q; z0, z1 = .95, TOP-.45
    legs = [((W,N),(W,S)),((W,S),(E,S)),((E,S),(E,N)),((E,N),(C[0],N)),((C[0],N),(C[0],C[1]+rh-.15))]
    run = sum((V(b)-V(a)).length-e*(1 if i in (0,4) else 2) for i,(a,b) in enumerate(legs)); m = (z1-z0)/run; z = z0; path = [V((W,N,z0))]
    for i, (a, b) in enumerate(legs):
        a, b = V((*a,0)), V((*b,0)); u = (b-a).normalized(); s = a+u*(0 if i == 0 else e); t = b-u*(0 if i == 4 else e); L = (t-s).length
        gallery(s+UP*z, t+UP*(z+L*m), w, h, .8); mid = (s+t)/2; under = z+L*m/2-.85
        if L > 4 and under > 1.: # Posts half way along the long stretches; on the south side they stand clear of the iron runner.
            across = V((-u.y,u.x,0)); posts = [mid+u*k*1.5 for k in (-1,1)] if i == 1 else [mid]
            for p in posts:
                lift_at = under+(p-mid).dot(u)*m
                for k in (-1,1): beam(IRON, p+across*k*.35+UP*.1, p+across*k*.35+UP*lift_at, .12); box(CON, p+across*k*.35+UP*.12, (.3,.3,.24))
                for j in range(1, int(lift_at/1.5)+1): zz = lift_at*j/(int(lift_at/1.5)+1); beam(IRON, p-across*.35+UP*zz, p+across*.35+UP*zz, .07)
        z += L*m
        if i < 4: turn((b.x,b.y), z+.05)
        path.append(V((t.x,t.y,z)))
    box(IRON, (W,N,.5), (1.1,1.1,.8)); return path, math.degrees(math.atan(m))


def bins():
    """Ore, coke and limestone over the belt that feeds the foot of the lift. It starts at the plot's edge, where a conveyor can bring ore."""
    x, W, N = -3.85, C[0]-Q, C[1]+Q; h = .75
    for i in range(3):
        p = V((x, N-5.35+1.72*i, 0)); q = lambda u, v, z: p+V((u,v,z))
        for u, v in SQUARE: beam(IRON, q(u*h,v*h,.1), q(u*h,v*h,3.1), .12); box(CON, q(u*h,v*h,.12), (.3,.3,.24))
        o, b = [q(u*h,v*h,2.15) for u,v in SQUARE], [q(u*.2,v*.2,1.25) for u,v in SQUARE]; t = [k+UP*.95 for k in o]
        faces(SHEET, o+t, CUBE[2:]); faces(SHEET, b+o, CUBE[2:]); inner = lambda z: [V((p.x+(k.x-p.x)*.94,p.y+(k.y-p.y)*.94,z)) for k in o]
        faces(SHEET, t+inner(3.1)+inner(2.2), [(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,9,8),(5,6,10,9),(6,7,11,10),(7,4,8,11)])
        faces((REF,SOOT,BRICK)[i], [q(u*h*.93,v*h*.93,2.72) for u,v in SQUARE]+[p+V((.05,.03,3.12))], [(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
        for k in range(4): beam(IRON, t[k], t[(k+1)%4], .1); beam(IRON, o[k], o[(k+1)%4], .08)
        box(IRON, p+UP*1.12, (.46,.46,.26))
    a, b = V((x,-4.95,.72)), V((x,N+.35,.72)); beam(SOOT, a, b, .62, .07); beam(SOOT, (x,N,.75), (W,N,.75), .62, .07)
    for k in (-.36,.36): beam(IRON, a+V((k,0,.02)), b+V((k,0,.02)), .07, .2); beam(IRON, (x-.36,N+k,.77), (W-.5,N+k,.77), .07, .2)
    for i in range(10):
        for k in (-.36,.36): p = a+(b-a)*i/9; beam(IRON, (p.x+k,p.y,.05), (p.x+k,p.y,.72), .07)


def dock(zb):
    """The ventilation's dock: blast goes up into the ring, the furnace gas comes down into its north side."""
    x = DOCK
    box(SHEET, (x-.55,0,1.12), (.6,.85,.95)); box(IRON, (x-.03,0,1.05), (.06,1.1,.92)); box(SOOT, (x+.002-.01,0,1.05), (.012,.86,.66)); [box(CON, (x-.55,k*.3,.33), (.35,.22,.62)) for k in (-1,1)]
    ring = (C[0]+math.sqrt((R+.36)**2-(0-C[1]-.3)**2), -.1); tube(WORK, [(x-.58,-.1,1.5), (x-.58,-.1,zb), (ring[0],ring[1],zb)], .17, 12, .35); collar((x-.58,-.1,1.9), (x-.58,-.1,2.1), .5, .215)


def build(lod):
    global LOD, B
    LOD, B = lod, {}
    box(CON, (0,0,.05), (9.98,9.98,.1)); f = furnace(); path, angle = lift(f['rh']); bins(); dock(f['zb'])
    me = bpy.data.meshes.new('Steel_'+lod); whole = bmesh.new(); whole.loops.layers.uv.new('Surface')
    for i, (m, b) in enumerate(B.items()):
        me.materials.append(bpy.data.materials[m])
        for face in b.faces: face.material_index = i
        bmesh.ops.recalc_face_normals(b, faces=[k for k in b.faces if not k.smooth and len(k.edges) == 4 and all(len(e.link_faces) == 2 for e in k.edges)])
        t = bpy.data.meshes.new('part'); b.to_mesh(t); whole.from_mesh(t)
    bmesh.ops.triangulate(whole, faces=whole.faces[:]); whole.to_mesh(me); o = bpy.data.objects.new('Steel_'+lod, me); bpy.context.scene.collection.objects.link(o)
    for v in me.vertices: assert abs(v.co.x) <= 5.001 and abs(v.co.y) <= 5.001 and -.001 <= v.co.z < 19, (lod, tuple(v.co))
    return o, path, angle


def share_textures(path):
    """Point every picture at the file grade 2 already uses, by the picture's name."""
    sys.path.insert(0, str(ROOT/'tools')); import dedupe_textures as D
    known = {i['name']: i['uri'] for i in D.read_glb(ROOT/'assets/buildings/furnace/furnace_g2.glb')[0]['images']}
    document, binary = D.read_glb(path); base = ROOT/'assets/buildings/furnace'
    uris = {i: Path(os.path.relpath((base/known[name]).resolve(), path.parent.resolve())).as_posix() for i, name, _ in D.embedded_images(document, binary)}
    D.write_glb(path, *D.externalise(document, binary, uris))


def main(out):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    report = {}; parts = []
    for lod in DETAIL:
        o, path, angle = build(lod); parts.append(o); report[lod] = len(o.data.polygons); report['height'] = round(max(v.co.z for v in o.data.vertices), 2)
    marks = {'Port_air': (DOCK,0,1.05), 'Port_molten_iron': (2,-5,.8), 'Port_ore': (-4,-5,.8), 'TapOutlet': (C[0],C[1]-R*1.1-.35,.8), 'ChargingThroat': (*C,TOP), 'LiftFoot': path[0], 'LiftDischarge': path[-1], 'ExhaustTakeoff': (*C,PEAK), 'ExhaustReturn': (4.45,.3,1.25), 'ReceivingBin': (-3.85,C[1]+Q-5.35+1.72,2.7)}
    for name, at in marks.items():
        e = bpy.data.objects.new(name, None); e.location = at; bpy.context.scene.collection.objects.link(e); parts.append(e)
    for o in parts: o.select_set(True)
    path = out/'furnace_g1.glb'; bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_animations=False)
    share_textures(path); report['lift_degrees'] = round(angle, 1); print('GRADE_ONE_FURNACE', json.dumps(report))


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True)
    main(Path(p.parse_args(sys.argv[sys.argv.index('--')+1:]).output).resolve())
