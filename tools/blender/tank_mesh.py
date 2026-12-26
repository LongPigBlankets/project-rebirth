"""Mesh helpers for the grade 1 casting wheel and looping mill, in real metres. First half is furnace B's own set."""
import bpy, bmesh, math, sys, random
from mathutils import Vector as V, Matrix
UV={'Furnace_Brick':.2,'Power_FineConcrete':.16,'Power_ForgedIron':.3}
CON,REF,SHEET,ENAM,IRON,WORK,SOOT,HOT,BRICK,LAG = 'Power_FineConcrete Furnace_Refractory Power_SheetGrey Power_CleanEnamel Power_ForgedIron Power_WorkingSteel Furnace_Soot Furnace_Hot Furnace_Brick Power_InsulationLagging'.split()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
B = {}
# How much is drawn at each distance: the thinnest part kept, in metres, and the share of the sides round a curve.
DETAIL, LEVEL = {'near': (0., 1.), 'medium': (.05, .6), 'far': (.1, .38)}, None
def sides(n): return max(5, round(n*DETAIL[LEVEL or 'near'][1]))
def thin(*s): return sorted(s)[-2] < DETAIL[LEVEL or 'near'][0]
def bm(m):
    if m not in B: B[m] = (bmesh.new(),); B[m][0].loops.layers.uv.new('Surface')
    return B[m][0]
def faces(m, pts, fs, smooth=False):
    b = bm(m); uv = b.loops.layers.uv.active; vs = [b.verts.new(p) for p in pts]
    for f in fs:
        try: q = b.faces.new([vs[i] for i in f])
        except ValueError: continue
        q.smooth = smooth; q.normal_update(); n = [abs(x) for x in q.normal]; k = n.index(max(n)); a = [i for i in range(3) if i != k]
        for l in q.loops: l[uv].uv = (l.vert.co[a[0]]*UV.get(m,.3), l.vert.co[a[1]]*UV.get(m,.3))
CUBE = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def hexa(m, p): faces(m, p, CUBE)
def box(m, c, s, rot=0.):
    if thin(*s): return
    r = Matrix.Rotation(rot, 3, 'Z'); hexa(m, [V(c)+r@V((sx*s[0]/2, sy*s[1]/2, sz*s[2]/2)) for sz in (-1,1) for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1))])
def frame(a, b, up=V((0,0,1))):
    y = (V(b)-V(a)).normalized(); x = y.cross(up)
    x = V((1,0,0)) if x.length < 1e-4 else x.normalized(); return x, y, x.cross(y)
def beam(m, a, b, w, h=None, off=(0,0)):
    h = h or w
    if max(w, h) < DETAIL[LEVEL or 'near'][0]: return
    a, b = V(a), V(b); x, y, z = frame(a, b); o = x*off[0]+z*off[1]
    hexa(m, [e+o+x*sx*w/2+z*sz*h/2 for e in (a,b) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))])
def lathe(m, c, rings, n=36, lo=0., hi=math.tau, smooth=True):
    full = hi-lo > 6.28; k = n if full else n+1; pts = [(c[0]+r*math.cos(lo+(hi-lo)*i/n), c[1]+r*math.sin(lo+(hi-lo)*i/n), z) for z, r in rings for i in range(k)]
    faces(m, pts, [(j*k+i, j*k+(i+1)%k, (j+1)*k+(i+1)%k, (j+1)*k+i) for j in range(len(rings)-1) for i in range(n)], smooth)
def shell(m, c, rings, n=36):
    # Hard edge at every ring, smooth round.
    for a, b in zip(rings, rings[1:]): lathe(m, c, [a, b], n)
def disc(m, c, z, r, n=36): faces(m, [(c[0]+r*math.cos(math.tau*i/n), c[1]+r*math.sin(math.tau*i/n), z) for i in range(n)], [tuple(range(n))])
def tube(m, pts, r, n=12, bend=None, cap=True):
    if r*2 < DETAIL[LEVEL or 'near'][0]: return
    n = sides(n)
    pts = [V(p) for p in pts]; bend = bend or r*2.2; path = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        d = min(bend, (a-b).length*.49, (c-b).length*.49); p, q = b+(a-b).normalized()*d, b+(c-b).normalized()*d
        path += [p*(1-t)**2+b*2*t*(1-t)+q*t*t for t in ((0,.2,.4,.6,.8,1) if LEVEL in (None, 'near') else (0,.5,1))]
    path.append(pts[-1]); x, y, z = frame(path[0], path[1]); rings = []
    for i, p in enumerate(path):
        d = ((path[i]-path[i-1]).normalized() if i else V((0,0,0)))+((path[i+1]-path[i]).normalized() if i+1 < len(path) else V((0,0,0)))
        d.normalize(); x = (x-d*x.dot(d)).normalized(); w = d.cross(x); rings.append([p+(x*math.cos(math.tau*k/n)+w*math.sin(math.tau*k/n))*r for k in range(n)])
    flat = [p for q in rings for p in q]
    faces(m, flat, [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i) for j in range(len(rings)-1) for i in range(n)], True)
    if cap: faces(m, rings[0], [tuple(reversed(range(n)))]); faces(m, rings[-1], [tuple(range(n))])
def collar(m, a, b, t, r, w=.09, n=16):
    a, b = V(a), V(b); d = (b-a).normalized(); p = a+(b-a)*t; tube(m, [p-d*w/2, p+d*w/2], r, n)
def torus(m, c, z, R, r, n=48, k=10):
    pts = [(c[0]+(R+r*math.cos(q))*math.cos(p), c[1]+(R+r*math.cos(q))*math.sin(p), z+r*math.sin(q)) for p in [math.tau*i/n for i in range(n)] for q in [math.tau*j/k for j in range(k)]]
    faces(m, pts, [(i*k+j, ((i+1)%n)*k+j, ((i+1)%n)*k+(j+1)%k, i*k+(j+1)%k) for i in range(n) for j in range(k)], True)
def rail(pts, closed=False):
    pts = [V(p) for p in pts]; seg = list(zip(pts, pts[1:]+([pts[0]] if closed else [])))
    if not closed: seg = seg[:len(pts)-1]
    for a, b in seg:
        n = max(1, round((b-a).length/1.1))
        for i in range(n+1): p = a+(b-a)*i/n; beam(IRON, p, p+V((0,0,1.02)), .05)
        for h in (.55, 1.02): beam(IRON, a+V((0,0,h)), b+V((0,0,h)), .045)
        beam(IRON, a+V((0,0,.06)), b+V((0,0,.06)), .02, .12)
def ladder(p, z0, z1, n, cage=True):
    p, n = V((p[0],p[1],0)), V((n[0],n[1],0)).normalized(); s = V((-n.y,n.x,0))*.24
    for k in (-1,1): beam(WORK, p+s*k+V((0,0,z0)), p+s*k+V((0,0,z1+1.)), .045)
    for i in range(int((z1-z0)/.3)): beam(WORK, p-s+V((0,0,z0+.2+i*.3)), p+s+V((0,0,z0+.2+i*.3)), .03)
    if cage:
        z = z0+2.3
        while z < z1+.9:
            q = [p+(V((-n.y,n.x,0))*math.cos(t)*.36+n*math.sin(t)*.62)+V((0,0,z)) for t in [math.pi*i/6 for i in range(7)]]
            for a, b in zip(q, q[1:]): beam(IRON, a, b, .03)
            z += .9

# ---- additions ----
OWN={'Brass':('b08a3e',.6,.4),'Ochre':('b07a22',.15,.7),'Timber':('6d553c',0,.9),'Sand':('8f7d60',0,1),'Water':('2f5a5c',0,.12),'Plate':('4a4742',.35,.7),'Dust':('6c665c',0,1),'Cloth':('3a4a5a',0,.9),'Shirt':('a39a88',0,.9),'Skin':('9a6f54',0,.8),'Slate':('3d4145',.05,.8),'Rust':('5d3b2b',.1,.9),'Finished':('7d868a',.55,.45),'Rope':('2a2826',.2,.8),'Pipe':('77797a',.3,.65)}
HOTS=['fff0b8','ffe08a','ffcf62','ffb844','ff9c30','ff8024','f5641c','dd4a18','b93613','8c2a12','5e2415','3a211a']
def lin(c): return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
def own(name,c,metal,rough,glow=0.):
    m=bpy.data.materials.get('Own_'+name) or bpy.data.materials.new('Own_'+name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*lin(c),1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    if glow: b.inputs['Emission Color'].default_value=(*lin(c),1); b.inputs['Emission Strength'].default_value=glow
for k,v in OWN.items(): own(k,*v)
def blend(t):
    t=max(0,min(1,t))*(len(HOTS)-1); i=min(int(t),len(HOTS)-2); f=t-i; a,b=HOTS[i],HOTS[i+1]
    return ''.join('%02x'%round(int(a[k:k+2],16)*(1-f)+int(b[k:k+2],16)*f) for k in(0,2,4))
STEPS=27
for i in range(STEPS+1): own('Hot%02d'%i,blend(i/STEPS),0,.7,max(0.,1.25-1.3*i/STEPS))
LAG='Own_Pipe'
BRASS,OCHRE,TIMBER,SAND,WATER,PLATE,DUST,SLATE,RUST,FIN,ROPE=['Own_'+k for k in ('Brass','Ochre','Timber','Sand','Water','Plate','Dust','Slate','Rust','Finished','Rope')]
def hot(t): return 'Own_Hot%02d'%max(0,min(STEPS,round(t*STEPS)))
def cbox(m,c,s,ch=.06,rot=0.,tilt=None):
    """Box with chamfered edges, sharp from further off."""
    if thin(*s): return
    if LEVEL=='far' and tilt is None: return box(m,c,s,rot)
    r=Matrix.Rotation(rot,3,'Z') if tilt is None else tilt; h=[q/2 for q in s]; ch=min(ch,*[q*.45 for q in h]); pts=[]
    for sx in (-1,1):
        for sy in (-1,1):
            for sz in (-1,1):
                for k in range(3): pts.append(V(c)+r@V([q*(h[i]-(0 if i==k else ch)) for i,q in enumerate((sx,sy,sz))]))
    hull(m,pts)
def hull(m,pts):
    t=bmesh.new(); vs=[t.verts.new(p) for p in pts]; g=bmesh.ops.convex_hull(t,input=vs)
    bmesh.ops.dissolve_limit(t,angle_limit=.01,verts=t.verts[:],edges=t.edges[:]); t.verts.index_update(); t.normal_update(); mid=sum((v.co for v in t.verts),V())/len(t.verts); fs=[]
    for f in t.faces:
        i=[v.index for v in f.verts]; fs.append(i if (f.calc_center_median()-mid).dot(f.normal)>0 else i[::-1])
    faces(m,[v.co.copy() for v in t.verts],fs); t.free()
def rod(m,a,b,r,n=12,r2=None):
    if max(r,r2 or 0)*2<DETAIL[LEVEL or 'near'][0]: return
    n=sides(n); a,b=V(a),V(b); x,y,z=frame(a,b); r2=r if r2 is None else r2
    p=[e+(x*math.cos(math.tau*k/n)+z*math.sin(math.tau*k/n))*q for e,q in((a,r),(b,r2)) for k in range(n)]
    faces(m,p,[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)],True); faces(m,p[:n],[tuple(range(n))]); faces(m,p[n:],[tuple(reversed(range(n)))])
def wheel(m,c,ax,R,wide,deep,spokes,hub,trim=None,n=56):
    """Spoked wheel about axis ax; rim `wide` along the axis and `deep` radially."""
    c=V(c); ax=V(ax).normalized(); u=ax.cross(V((0,0,1)) if abs(ax.z)<.9 else V((1,0,0))).normalized(); w=ax.cross(u); at=lambda r,t,o:c+(u*math.cos(t)+w*math.sin(t))*r+ax*o
    prof=[(R-deep,-wide*.36),(R-deep*.35,-wide*.36),(R-deep*.25,-wide/2),(R,-wide/2),(R,wide/2),(R-deep*.25,wide/2),(R-deep*.35,wide*.36),(R-deep,wide*.36)]; k=len(prof)
    for j in range(k):
        q=[at(*[prof[g][0],math.tau*i/n,prof[g][1]]) for i in range(n) for g in (j,(j+1)%k)]; faces(m,q,[(2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)) for i in range(n)],True)
    if trim:
        for o in (-1,1):
            q=[at(r,math.tau*i/n,o*(wide/2+.012)) for i in range(n) for r in (R-deep*.2,R-deep*.08)]; faces(trim,q,[(2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)) if o>0 else (2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],True)
    rod(m,c-ax*wide*.75,c+ax*wide*.75,hub,20); rod(WORK,c-ax*wide*.95,c+ax*wide*.95,hub*.45,14)
    for i in range(spokes):
        t=math.tau*(i+.5)/spokes; d=u*math.cos(t)+w*math.sin(t); s=w*math.cos(t)-u*math.sin(t); a,b=c+d*hub*.8,c+d*(R-deep*.8)
        hull(m,[p+s*i1*q+ax*i2*q*.7 for p,q in((a,hub*.42),(b,hub*.27)) for i1,i2 in((-1,-1),(1,-1),(1,1),(-1,1))])
def archwall(m,a,b,thick,z0,z1,bays,span,spring,ring=None,k=10):
    """Wall from a to b with round-headed openings right through."""
    a,b=V((*a,0)),V((*b,0)); d=(b-a).normalized(); n=V((-d.y,d.x,0))*thick/2; L=(b-a).length; p=L/bays; U=V((0,0,1))
    slab=lambda s0,s1,l0,l1,h,mm=m,o=1.:hexa(mm,[a+d*s+n*q*o+U*z for z in (0,1) for s,q,z in [(s0,-1,(l0,h)[z]),(s1,-1,(l1,h)[z]),(s1,1,(l1,h)[z]),(s0,1,(l0,h)[z])]])
    for i in range(bays):
        c=p*(i+.5); slab(p*i,c-span/2,z0,z0,z1); slab(c+span/2,p*(i+1),z0,z0,z1); R=span/2
        for j in range(k):
            t0,t1=math.pi*(1-j/k),math.pi*(1-(j+1)/k); s0,s1=c+R*math.cos(t0),c+R*math.cos(t1); h0,h1=spring+R*math.sin(t0),spring+R*math.sin(t1); slab(s0,s1,h0,h1,z1)
            if ring:
                e=.32; pts=[a+d*(c+q*math.cos(t))+U*(spring+q*math.sin(t))+n*o for o in (-1.12,1.12) for q,t in((R,t0),(R,t1),(R+e,t1),(R+e,t0))]; hull(ring,pts)
def truss(m,a,b,w,h,t=.12,n=None):
    a,b=V(a),V(b); x,y,z=frame(a,b); L=(b-a).length; n=n or max(2,round(L/max(w,h))); c=[x*i*w/2+z*j*h/2 for i,j in((1,1),(1,-1),(-1,-1),(-1,1))]
    for k in range(4):
        beam(m,a+c[k],b+c[k],t); 
        for i in range(n):
            p,q=(k,(k+1)%4) if i%2 else ((k+1)%4,k); beam(m,a+y*L*i/n+c[p],a+y*L*(i+1)/n+c[q],t*.55); 
            if w>.5: beam(m,a+y*L*i/n+c[k],a+y*L*i/n+c[(k+1)%4],t*.5)
def rivets(m,a,b,step,r=.05):
    a,b=V(a),V(b); n=max(1,round((b-a).length/step))
    for i in range(n+1): p=a+(b-a)*i/n; box(m,p,(r*2,r*2,r*2))
def sheave(c,ax,r): wheel(IRON,c,ax,r,.18,.12,4,r*.22,n=20)
def handwheel(c,ax,r=.28):
    c=V(c); ax=V(ax).normalized(); u=ax.cross(V((0,0,1)) if abs(ax.z)<.9 else V((1,0,0))).normalized(); w=ax.cross(u); q=[c+(u*math.cos(math.tau*i/14)+w*math.sin(math.tau*i/14))*r for i in range(15)]
    if LEVEL not in (None,'near'): q=q[::2]; [beam(BRASS,a,b,.05) for a,b in zip(q,q[1:])]; return
    for a,b in zip(q,q[1:]): beam(BRASS,a,b,.05)
    for i in range(0,14,4): beam(IRON,c,q[i],.04)
    rod(IRON,c-ax*.35,c+ax*.05,.04,8)
def rollers(a,b,y,wide,z,step=.75,r=.2,legs=True):
    for s in (-1,1):
        beam(IRON,(a,y+s*wide/2,z-.05),(b,y+s*wide/2,z-.05),.16,.46); beam(IRON,(a,y+s*wide/2,z+.2),(b,y+s*wide/2,z+.2),.26,.06)
        x=a+.4
        while x<b: cbox(IRON,(x,y+s*(wide/2+.13),z+.02),(.3,.16,.3),.04); x+=step
        x=a+.5
        while legs and x<b: cbox(IRON,(x,y+s*wide/2,(z+.0)/2),(.22,.22,z-.2),.03); cbox(CON,(x,y+s*wide/2,.42),(.6,.6,.3),.04); x+=2.6
    x=a+.4
    while x<b: rod(WORK,(x,y-wide/2,z+.05),(x,y+wide/2,z+.05),r,12); x+=step
def stack(m,c,s,nx,nz,rot=0.,gap=.06,alt=None):
    """Tidy stack of bars, long side along y before turning, on timber."""
    R=Matrix.Rotation(rot,3,'Z'); c=V(c)
    for z in range(nz):
        for i in range(nx-(z if alt=='pyramid' else 0)):
            o=V(((i-(nx-(z if alt=='pyramid' else 0)-1)/2)*(s[0]+gap)+random.uniform(-.02,.02),random.uniform(-.08,.08),.2+s[2]/2+z*(s[2]+(.02 if alt=='pyramid' else .1)))); cbox(m if (i*7+z*3)%5 else RUST,c+R@o,s,.04,rot)
        if alt!='pyramid' or z==0:
            for k in (-.33,.33): box(TIMBER,c+R@V((0,s[1]*k,.1 if z==0 else .15+z*(s[2]+.1))),(nx*(s[0]+gap)+.2,.16,.2 if z==0 else .1),rot)
def ingot(m,c,s=(2.05,1.0,.62),rot=0.):
    """Cast ingot lying on its wide face: tapered sides and ends, soft edges."""
    M=Matrix.Rotation(rot,3,'Z'); l,w,h=s[0]/2,s[1]/2,s[2]; t=h*.3; e=.06
    pts=[V(c)+M@V((x*(l-t*k-(e if a else 0)),y*(w-t*k-(0 if a else e)),h*k)) for k in (0,1) for x in(-1,1) for y in(-1,1) for a in(0,1)]
    hull(m,pts)
def ingots(c,nx,nz,rot=0.,s=(1.4,.62,.42),hot_=0,cross=True):
    """Stacked ingots, each layer crossing the last."""
    M=Matrix.Rotation(rot,3,'Z')
    for z in range(nz):
        a=math.pi/2*(z%2) if cross else 0.; n=nx if a==0 else max(2,round(nx*s[1]*1.1/s[1]/1.0)); span=nx*(s[1]+.08)
        for i in range(nx):
            o=(i-(nx-1)/2)*(s[1]+.05); p=V((0,o,0)) if a==0 else V((o,0,0)); L=(max(s[0],span),s[1],s[2]) if 0 else s
            ingot(FIN if (i*5+z*3)%4 else RUST,V(c)+M@p+V((0,0,.12+z*(s[2]+.02))),L,rot+a+random.uniform(-.012,.012))
    for k in(-.45,.45): box(TIMBER,V(c)+M@V((k,0,.06)),(.16,nx*(s[1]+.08),.12),rot)
def barrel(x,y,z=.3): shell(TIMBER,(x,y),[(z,.26),(z+.22,.32),(z+.62,.32),(z+.85,.26)],12); disc(TIMBER,(x,y),z+.84,.26,12); [shell(IRON,(x,y),[(z+h,.325),(z+h+.05,.325)],12) for h in (.2,.58)]
def crate(x,y,s=(1.2,.8,.7),rot=0.,fill=None):
    R=Matrix.Rotation(rot,3,'Z'); c=V((x,y,.3+s[2]/2))
    for q in (-1,1): box(TIMBER,c+R@V((0,q*s[1]/2,0)),(s[0],.05,s[2]),rot); box(TIMBER,c+R@V((q*s[0]/2,0,0)),(.05,s[1],s[2]),rot)
    box(fill or IRON,c-V((0,0,s[2]*.15)),(s[0]*.95,s[1]*.95,s[2]*.6),rot)
    for i in range(6): box(IRON if fill is None else fill,c+R@V((random.uniform(-.4,.4)*s[0],random.uniform(-.3,.3)*s[1],s[2]*.22)),(.3,.12,.14),random.random()*3)
def bench(x,y,rot=0.,w=2.2):
    R=Matrix.Rotation(rot,3,'Z'); c=V((x,y,.3)); box(TIMBER,c+V((0,0,.88)),(w,.8,.08),rot); box(TIMBER,c+V((0,0,.3)),(w*.9,.6,.05),rot)
    for i in (-1,1):
        for j in (-1,1): box(TIMBER,c+R@V((i*w*.45,j*.33,.43)),(.1,.1,.86),rot)
    for i in range(5): box((IRON,WORK,RUST)[i%3],c+R@V((-w*.4+i*w*.2,random.uniform(-.2,.2),.98)),(.34,.12,.12),rot+random.random())
def tongs(x,y,rot=0.,w=2.4):
    R=Matrix.Rotation(rot,3,'Z'); c=V((x,y,.3))
    for i in (-1,1): beam(TIMBER,c+R@V((i*w/2,0,0)),c+R@V((i*w/2,0,1.7)),.12)
    beam(TIMBER,c+R@V((-w/2,0,1.5)),c+R@V((w/2,0,1.5)),.1)
    for i in range(7): beam(IRON if i%2 else RUST,c+R@V((-w*.42+i*w*.14,-.45,.02)),c+R@V((-w*.42+i*w*.14,.06,1.9+.2*(i%3))),.045)
def mound(m,x,y,rx,ry,h,seed=1):
    r=random.Random(seed); n,k=18,5; pts=[(x,y,.3+h)]
    for j in range(1,k+1):
        q=j/k
        for i in range(n): t=math.tau*i/n; e=q*(1+r.uniform(-.07,.07)); pts.append((x+rx*e*math.cos(t),y+ry*e*math.sin(t),.28+h*(1-q)**.85*(1+r.uniform(-.1,.1))))
    faces(m,pts,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n) for j in range(1,k) for i in range(n)],True)
def man(x,y,z=.3,rot=0.,reach=.5):
    R=Matrix.Rotation(rot,3,'Z'); c=V((x,y,z)); p=lambda *q:c+R@V(q)
    for s in (-1,1): beam('Own_Cloth',p(.1*s,-.04*s,0),p(.09*s,0,.86),.15); beam('Own_Shirt',p(.24*s,0,1.42),p(.2*s,reach,1.12),.1)
    cbox('Own_Shirt',p(0,0,1.16),(.42,.25,.62),.07,rot); cbox('Own_Cloth',p(0,.02,.98),(.4,.27,.3),.05,rot); shell('Own_Skin',p(0,0)[:2] if 0 else (c.x,c.y),[(z+1.46,.06),(z+1.54,.105),(z+1.7,.11)],8); shell('Own_Cloth',(c.x,c.y),[(z+1.68,.13),(z+1.77,.1),(z+1.79,.0)],8)
def stairs(a,b,wide,step=.24):
    """Straight iron stair from a (foot) to b (head)."""
    a,b=V(a),V(b); f=V((b.x-a.x,b.y-a.y,0)).normalized(); s=V((-f.y,f.x,0))*wide/2; n=round((b.z-a.z)/step)
    for k in (-1,1):
        beam(IRON,a+s*k,b+s*k,.06,.26)
        for i in range(0,n+1,4): p=a+(b-a)*i/n+s*k; beam(IRON,p,p+V((0,0,1.)),.045)
        beam(IRON,a+s*k+V((0,0,1.)),b+s*k+V((0,0,1.)),.05)
    for i in range(n): p=a+(b-a)*(i+.7)/n; hexa(WORK,[p+s*i1+f*i2*.14+V((0,0,i3)) for i3 in(-.02,.02) for i1,i2 in((-1,-1),(-1,1),(1,1),(1,-1))])
def sweep(m,pts,wide,thick,lift=0.):
    """Flat strip along a path; m(t) gives the material, wide(t)/thick(t) the section."""
    pts=[V(p) for p in pts]; L=[0.]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+(b-a).length)
    side=[]
    for i in range(len(pts)):
        d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d=V((d.x,d.y,0)); side.append(V((d.y,-d.x,0)).normalized() if d.length>1e-6 else side[-1])
    for i in range(len(pts)-1):
        q=[]
        for j in (i,i+1):
            t=L[j]/L[-1]; w,h=wide(t)/2,thick(t); e=.12
            q+=[pts[j]+side[j]*x+V((0,0,z+lift)) for x,z in((-w,h*.2),(-w,h*.75),(-w+e,h),(w-e,h),(w,h*.75),(w,h*.2),(w-e,0),(-w+e,0))]
        faces(m((L[i]+L[i+1])/2/L[-1]),q,[(k,(k+1)%8,(k+1)%8+8,k+8) for k in range(8)])
    return L[-1]
def finish(path,name):
    me=bpy.data.meshes.new(name); al=bmesh.new(); al.loops.layers.uv.new('Surface')
    for i,(m,(b,)) in enumerate(B.items()):
        me.materials.append(bpy.data.materials[m])
        for f in b.faces: f.material_index=i
        t=bpy.data.meshes.new('t'); b.to_mesh(t); al.from_mesh(t)
    bmesh.ops.triangulate(al,faces=al.faces[:]); al.to_mesh(me); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    xs=[v.co for v in me.vertices]; print('SIZE',name,len(me.polygons),[round(min(p[i] for p in xs),2) for i in range(3)],[round(max(p[i] for p in xs),2) for i in range(3)],len(B),'materials')
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True)
    if LEVEL: return o
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_apply=True); return o
