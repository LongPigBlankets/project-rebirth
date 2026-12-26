"""Builds the Coolant Tanks and Liquid Storage. Run: blender -b --factory-startup --python tools/blender/tank_builder.py -- out.glb KIND
Coolant Tank (10 x 6 m) and Liquid Storage (8 x 6 m). x east, y north, origin mid-plot. Same ports at every grade, all at 0.65 m, with a second flange at 0.35 m for the Water Pipe:
Coolant Tank   in: east side, middle tile.   out: north side, fourth tile from the west (x=2).
Liquid Storage in: east side, middle tile.   out: west side, middle tile, so it plugs straight into a Coolant Tank beside it.
Usage: ... -- out.glb coolant_g1|g2|g3|g4 or liquid_g1|g2|g3|g4"""
import sys,os; sys.dont_write_bytecode=True; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tank_mesh import *
import tank_mesh as W
random.seed(7); OUT,KIND=sys.argv[sys.argv.index('--')+1:][:2]
if W.LEVEL is None:        # Draw the tank once for each distance, with less in it further off, and save all three together.
    source=compile(open(os.path.abspath(__file__)).read(),__file__,'exec'); drawn=[]
    for W.LEVEL in W.DETAIL: W.B.clear(); exec(source,{'__name__':'__main__','__file__':__file__}); drawn.append(W.LAST)
    for o in bpy.data.objects: o.select_set(o in drawn)
    bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True,export_apply=True); sys.exit()
for n in 'Timber0 Timber1 Timber2 Iron Plate Seam Steel Dome Pale PaleTrim Blue Green Yellow Stone Slab Brass Dark Black Band Teal Rope Frost Dial Deck White Glass Liquid Paint Porcelain Grey'.split(): own('T_'+n,'888888',0,.6)
g=globals(); [g.__setitem__(n.upper(),'Own_T_'+n) for n in 'Timber0 Timber1 Timber2 Iron Plate Seam Steel Dome Pale PaleTrim Blue Green Yellow Stone Slab Brass Dark Black Band Teal Rope Frost Dial Deck White Glass Liquid Paint Porcelain Grey'.split()]
W.IRON,W.WORK,W.BRASS=IRON,SEAM,BRASS; own('T_Brick','7a4a38',0,.9); BRK='Own_T_Brick'; PI=math.pi; L6=3.; COOL=KIND.startswith('coolant'); HX=5. if COOL else 4.; PH=.65; LOW=.35
def outline(L,Wd,r,n=14):
    """Rectangle, counter-clockwise. Coolant Tanks have round corners; Liquid Storage has them cut off straight."""
    if not COOL: c=.5858*max(.04,min(r,L/2-1e-3,Wd/2-1e-3)); a,b=L/2,Wd/2; return [(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c),(-a+c,-b),(a-c,-b)]
    n=max(3,W.sides(n)); r=max(.04,min(r,L/2-1e-3,Wd/2-1e-3)); q=[]
    for sx,sy,a0 in((1,1,0),(-1,1,PI/2),(-1,-1,PI),(1,-1,PI*1.5)):
        for i in range(n+1): a=a0+PI/2*i/n; q.append((sx*(L/2-r)+r*math.cos(a),sy*(Wd/2-r)+r*math.sin(a)))
    return q
def bays(q,step):
    """Equal bays round an outline: a list of functions t in 0..1 -> (point, outward normal)."""
    P=[V((*p,0)) for p in q]; k=len(P); ln=[(P[(i+1)%k]-P[i]).length for i in range(k)]; T=sum(ln); m=round(T/step)
    def at(s):
        s%=T
        for i in range(k):
            if s<=ln[i] and ln[i]>1e-6: d=(P[(i+1)%k]-P[i])/ln[i]; return P[i]+d*s,V((d.y,-d.x,0))
            s-=ln[i]
        return P[0],V((1,0,0))
    return [lambda t,e=e: at((e+t)*T/m) for e in range(m)]
def fit(q,step,ref=None):
    """Whole boards along every straight edge: a list of (start, end, outward normal)."""
    out=[]; ref=ref or q
    for i in range(len(q)):
        a,b=V((*q[i],0)),V((*q[(i+1)%len(q)],0)); l=(V(ref[(i+1)%len(q)])-V(ref[i])).length; k=max(1,round(l/step)); d=(b-a).normalized()
        out+=[(a.lerp(b,e/k),a.lerp(b,(e+1)/k),V((d.y,-d.x,0))) for e in range(k)]
    return out
def ring(m,c,L,Wd,r,prof,smooth=COOL):
    """Wall swept round the outline; prof is [(z, offset outward)], a hard edge at each entry."""
    for (z0,o0),(z1,o1) in zip(prof,prof[1:]):
        a=outline(L+2*o0,Wd+2*o0,r+o0); b=outline(L+2*o1,Wd+2*o1,r+o1); k=len(a); p=[(c[0]+x,c[1]+y,z0) for x,y in a]+[(c[0]+x,c[1]+y,z1) for x,y in b]
        faces(m,p,[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],smooth)
def lid(m,c,L,Wd,r,z,o=0.): q=outline(L+2*o,Wd+2*o,r+o); faces(m,[(c[0]+x,c[1]+y,z) for x,y in q],[tuple(range(len(q)))])
def hoop(m,c,L,Wd,r,z,h=.1,t=.04): ring(m,c,L,Wd,r,[(z,0),(z,t),(z+h,t),(z+h,0)])
def along(q,step):
    """Points every step metres round an outline, with the outward normal."""
    k=len(q); out=[]; carry=0.
    for i in range(k):
        a,b=V((*q[i],0)),V((*q[(i+1)%k],0)); l=(b-a).length
        if l<1e-6: continue
        d=(b-a)/l; s=carry
        while s<l: out.append((a+d*s,V((d.y,-d.x,0)))); s+=step
        carry=s-l
    return out
def grain(m,fn,a,b):
    """Run a solid's texture along a to b, starting somewhere else in the picture each time."""
    k=len(bm(m).faces); fn(); q=bm(m); q.faces.ensure_lookup_table(); uv=q.loops.layers.uv.active; a,b=V(a),V(b); x,y,z=frame(a,b); u0,v0=random.random(),random.random()
    for f in q.faces[k:]:
        for l in f.loops: d=l.vert.co-a; l[uv].uv=(u0+(d.dot(x)+d.dot(z))*.55,v0+d.dot(y)*.45)
WOODS=[TIMBER0,TIMBER0,TIMBER1,TIMBER1,TIMBER2]
def wood(a,b,w,h=None,m=None): m=m or random.choice(WOODS); grain(m,lambda:beam(m,a,b,w,h),a,b)
def slab(m,p,a,b): grain(m,lambda:hexa(m,p),a,b)
def pipe(pts,r=.13,m=IRON,bend=.3): tube(m,pts,r,14,bend)
def flange(a,b,r=.21,m=IRON): rod(m,a,b,r,18)
def port(side,m=IRON,r=0.,valve=True,inner=.6):
    """Pipe stub, flange and the coloured band at the module's edge; returns the inner end. Below it is a second,
    smaller flange at the height of the Water Pipe."""
    r=.12 if side=='north' else .1
    p,d={'east':(V((HX,0,PH)),V((-1,0,0))),'west':(V((-HX,0,PH)),V((1,0,0))),'north':(V((2.,L6,PH)),V((0,-1,0)))}[side]
    rod(m,p,p+d*inner,r,16); rod(BAND,p+d*.0,p+d*.1,r*1.75,20); rod(m,p+d*.1,p+d*.16,r*1.6,18)
    q=V((p.x,p.y,LOW)); rod(BAND,q,q+d*.1,.12,18); rod(m,q+d*.1,q+d*.16,.11,18); rod(m,q+d*.1,q+d*.27,.07,14); rod(m,q+d*.21,p+d*.21,.07,14)
    return p+d*inner
def valve(p,ax=(0,0,1),r=.2,body=IRON): p=V(p); cbox(body,p,(.3,.3,.34),.06); handwheel(p+V(ax)*.42,ax,r); rod(body,p,p+V(ax)*.4,.045,8)
def rungs(x,y,z0,z1,m=IRON,wide=.42,cage=0,ax='y'):
    """Ladder whose rungs run along x, standing just south of y."""
    for s in(-1,1): beam(m,(x+s*wide/2,y,z0),(x+s*wide/2,y,z1+.9),.05,.05)
    z=z0+.25
    while z<z1+.05: beam(m,(x-wide/2,y,z),(x+wide/2,y,z),.032); z+=.29
def guard(pts,z,m=YELLOW,h=1.0):
    pts=[V((*p,z)) for p in pts]
    for a,b in zip(pts,pts[1:]):
        n=max(1,round((b-a).length/1.25))
        for i in range(n+1): p=a.lerp(b,i/n); beam(m,p,p+V((0,0,h)),.05)
        for k in(.5,1.): beam(m,a+V((0,0,h*k)),b+V((0,0,h*k)),.045)
def nuts(m,c,q,z,step,r=.032):
    if W.LEVEL!='near': return
    for p,n in along(q,step): box(m,(c[0]+p.x+n.x*.012,c[1]+p.y+n.y*.012,z),(r*2,r*2,r*2),math.atan2(n.y,n.x))
def capsule(c,L,R,body,dome,bands=(),head=.42,seams=(),n=40):
    """Lying vessel along x with dished ends."""
    n=W.sides(n); c=V(c); prof=[]; h=L/2-head
    for i in range(9): t=PI/2*i/8; prof.append((-h-head*math.cos(t),R*math.sin(t)))
    prof+=[(-h+.0,R),(h,R)]; prof+=[(-x,r) for x,r in prof[:9][::-1]]
    def sweep(m,pr):
        k=n; p=[c+V((x,r*math.cos(math.tau*i/k),r*math.sin(math.tau*i/k))) for x,r in pr for i in range(k)]; faces(m,p,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(pr)-1) for i in range(k)],True)
    sweep(dome,prof[:9]); sweep(body,[(-h,R),(h,R)]); sweep(dome,prof[-9:])
    for x in(-h,h): sweep(SEAM,[(x-.05,R),(x-.05,R+.022),(x+.05,R+.022),(x+.05,R)])
    for x in seams: sweep(SEAM,[(x-.018,R),(x-.018,R+.01),(x+.018,R+.01),(x+.018,R)])
    for x,w,m in bands: sweep(m,[(x-w/2,R),(x-w/2,R+.012),(x+w/2,R+.012),(x+w/2,R)])
def dial(p,n=(0,-1,0),r=.17): p,n=V(p),V(n); rod(BRASS,p,p+n*.07,r,20); rod(DIAL,p+n*.07,p+n*.08,r*.82,20); beam(BLACK,p+n*.085,p+n*.085+V((r*.4,0,r*.45)),.02)
def scale(x,y,z0,z1,board,mark,w=.3):
    cbox(board,(x,y,(z0+z1)/2),(w,.05,z1-z0),.01); k=int((z1-z0-.2)/.2)
    for i in range(k+1): box(mark,(x-w*.12 if i%5 else x,y-.03,z0+.1+i*.2),(w*(.42 if i%5 else .75),.015,.03))
def cold(x,y,z,n=1): cbox(YELLOW,(x,y,z),(.62,.03,.62),.01); [beam(BLACK,(x-.2*math.cos(a),y-.025*n,z-.2*math.sin(a)),(x+.2*math.cos(a),y-.025*n,z+.2*math.sin(a)),.035,.02) for a in(PI/2,PI/6,-PI/6)]

if KIND=='coolant_g1':     # Tech Level 1: timber, rope, stone; iron only as straps and nails
    cbox(STONE,(0,0,.0),(9.94,5.94,.24),.06)
    L,Wd,r=9.3,5.4,2.7; zf=1.62; zt=4.3; X=(-3.9,-1.3,1.3,3.9); Y=(-2.05,0.,2.05)
    for x in X:
        for y in Y:
            if y==0. and abs(x)>3: continue
            cbox(STONE,(x,y,.24),(.72,.72,.34),.07); wood((x,y,.38),(x,y,1.1),.34,.34)
        wood((x,-2.55 if abs(x)<3 else -2.3,1.2),(x,2.55 if abs(x)<3 else 2.3,1.2),.3,.26)
    for y in Y: wood((-4.35,y,1.43),(4.35,y,1.43),.26,.22)
    for s in(-1,1):
        for a,b in((-3.9,-1.3),)+(((1.3,3.9),) if s<0 else ()): wood((a,s*2.05,.5),(b,s*2.05,1.1),.14,.1); wood((a,s*2.12,1.1),(b,s*2.12,.5),.14,.1)
    for i in range(33):        # floor boards poking out under the staves
        x=-4.5+i*.281; hw=2.86 if abs(x)<2 else 2.86*math.sqrt(max(.05,1-((abs(x)-2.)/2.88)**2)); wood((x,-hw,1.58),(x,hw,1.58),.26,.08)
    lo,hi=outline(L,Wd,r,22),outline(L-.16,Wd-.16,r-.08,22)
    pl=along(lo,.272); 
    for i,(p,n) in enumerate(pl):
        q,_=pl[(i+1)%len(pl)]
        if (q-p).length>.4 or (q-p).length<.05: continue
        d=(q-p).normalized(); a,b=p+d*.006,q-d*.006; o=n*random.uniform(-.008,.01); t=n*.09; f=1-.16/Wd; m=random.choice(WOODS); h=zt+random.uniform(-.015,.02)
        lowr=[a-t+o,a+o,b+o,b-t+o]; low=[V((k.x,k.y,zf)) for k in lowr]; up=[V((k.x-n.x*.08,k.y-n.y*.08,h)) for k in lowr]; slab(m,low+up,(p.x,p.y,zf),(p.x,p.y,zt))
    lid(TIMBER2,(0,0),L-.1,Wd-.1,r-.05,zf+.02)
    for z in(1.76,2.1,2.52,3.05,3.62,4.1): o=-.08*(z-zf)/(zt-zf); ring(IRON,(0,0),L,Wd,r,[(z,o),(z,o+.035),(z+.11,o+.033),(z+.11,o)]); [cbox(IRON,(x,-Wd/2-o-.05,z+.055),(.34,.09,.17),.02) for x in(-1.9,1.9)]
    rx=2.; zr=5.0; ev=outline(L+.36,Wd+.36,r+.18,22); pe=along(ev,.3)      # boarded roof, laid from the eaves to the ridge
    for i,(p,n) in enumerate(pe):
        q,_=pe[(i+1)%len(pe)]
        if (q-p).length>.45 or (q-p).length<.04: continue
        rp=lambda v:V((max(-rx,min(rx,v.x)),0,zr)); a0,b0=V((p.x,p.y,zt+.02)),V((q.x,q.y,zt+.02)); a1,b1=rp(p),rp(q); u=V((0,0,.05+.018*(i%2))); m=random.choice(WOODS); k0=.93
        if abs(p.x)>rx: a1=a0.lerp(rp(p),k0); b1=b0.lerp(rp(q),k0)
        slab(m,[a0,b0,b1,a1,a0+u,b0+u,b1+u,a1+u],(a0+b0)/2,(a1+b1)/2)
    wood((-2.25,0,zr+.06),(2.25,0,zr+.06),.24,.14); [cbox(IRON,(s*2.02,0,zr+.05),(.4,.5,.1),.03) for s in(-1,1)]
    cbox(TIMBER1,(.9,-1.3,4.84),(1.1,.95,.34),.03,0); wood((.35,-1.3,5.05),(1.45,-1.3,5.05),1.05,.07)     # filling hatch
    wood((-3.05,-2.86,.4),(-3.05,-2.86,4.9),.08,.08); wood((-2.55,-2.86,.4),(-2.55,-2.86,4.9),.08,.08); [wood((-3.08,-2.9,.65+i*.3),(-2.52,-2.9,.65+i*.3),.05,.06) for i in range(14)]
    cbox(TIMBER0,(0,-2.74,2.95),(.36,.06,2.3),.01); [box(IRON,(-.04 if i%4 else 0.,-2.78,2.0+i*.2),(.16 if i%4 else .28,.02,.035)) for i in range(10)]; beam(ROPE,(.13,-2.8,4.35),(.13,-2.8,2.9),.03); cbox(STONE,(.13,-2.84,2.8),(.14,.12,.24),.03)
    e=port('east',IRON); pipe([e+V((.05,0,0)),(3.3,0,PH),(3.3,0,1.6)]); valve((4.1,0,PH),(0,0,1),.18)
    e=port('north',IRON); pipe([e+V((0,.05,0)),(2.,1.0,PH),(2.,1.0,1.6)]); valve((2.,2.35,PH),(1,0,0),.18)
    for x,y in((-3.9,-2.05),(3.9,-2.05),(-1.3,-2.05),(1.3,-2.05),(-3.9,2.05),(3.9,2.05)): [ring(ROPE,(x,y),.36,.36,.05,[(z,0),(z+.02,.03),(z+.05,.03),(z+.07,0)]) for z in(.92,.99,1.06)]
    for x,y in((-.35,-2.3),(.35,-2.35)): shell(TIMBER1,(x,y),[(.12,.25),(.45,.31),(.78,.25)],14); disc(TIMBER2,(x,y),.76,.25,14); [shell(IRON,(x,y),[(z,.3),(z+.05,.305)],14) for z in(.28,.58)]
    FILL=(L,Wd,r)

def isotank(y,z0,FL,FW,FH,bands,seams):
    """Framed round vessel, as wide and high as the frame; the rails run in the corners beside it."""
    R=min(FW,FH)/2-.015; zc=z0+FH/2; X=FL/2-.08; Y=FW/2-.075; capsule((0,y,zc),FL-.3,R,STEEL,DOME,bands,.5,seams)
    for sx in(-1,1):
        for sy in(-1,1):
            beam(PALETRIM,(sx*X,y+sy*Y,z0),(sx*X,y+sy*Y,z0+FH),.15,.15)
            for t in(-1,1):
                cbox(YELLOW,(sx*X,y+sy*Y,zc+t*(FH/2-.08)),(.19,.17,.17),.02)
                beam(PALETRIM,(sx*X,y+sy*Y,zc+t*(FH/2-.82)),(sx*X,y+sy*(FW/2-.82),zc+t*(FH/2-.08)),.1)
        for t in(-1,1): beam(PALETRIM,(sx*X,y-Y,zc+t*(FH/2-.075)),(sx*X,y+Y,zc+t*(FH/2-.075)),.13,.14)
        rod(SEAM,(sx*(FL/2-.15),y,zc),(sx*(FL/2-.09),y,zc),.4,28); rod(DOME,(sx*(FL/2-.09),y,zc),(sx*(FL/2-.06),y,zc),.3,28)
    for sy in(-1,1):
        for t in(-1,1):
            beam(PALETRIM,(-X,y+sy*Y,zc+t*(FH/2-.075)),(X,y+sy*Y,zc+t*(FH/2-.075)),.13,.14)
            for x in(-3.0,-1.0,1.0,3.0): a=V((x,y+sy*Y,zc+t*(FH/2-.075))); b=V((x,y+sy*R*.71,zc+t*R*.71)); beam(DARK,a,b,.34,.12); cbox(DARK,b,(.5,.16,.16),.03)
    return R,zc

if KIND=='coolant_g2':     # chilled brine in a bolted panel tank, Tech Level 2-3: brick, dark painted steel, brass, porcelain
    cbox(SLAB,(0,0,.02),(9.94,5.94,.24),.05); L,Wd,r=9.4,5.44,1.9; z0=1.1; H=1.32; z1=z0+2*H
    ring(BRK,(0,0),L-.1,Wd-.1,r,[(.12,.14),(.36,.14),(.36,.04),(z0-.1,.04)]); ring(STONE,(0,0),L,Wd,r,[(z0-.12,-.1),(z0-.12,.12),(z0,.12),(z0,-.1)])
    for x in(-3.0,-1.5,0.,1.5,3.0):
        for s in(-1,1):
            if s>0 and x==1.5: continue
            cbox(IRON,(x,s*(Wd/2-.02),.66),(.62,.08,.42),.02); [beam(BLACK,(x-.24+k*.12,s*(Wd/2+.03),.5),(x-.24+k*.12,s*(Wd/2+.03),.82),.05,.02) for k in range(5)]
    ring(PAINT,(0,0),L,Wd,r,[(z0,0),(z1,0)]); up=lambda v,z,o=V((0,0,0)):V((v.x+o.x,v.y+o.y,z))
    for f in bays(outline(L,Wd,r),1.3):      # pressed panels: a low pyramid in each, bolted flanges round it
        us=(.1,.22,.36,.5,.64,.78,.9); vs=(.1,.36,.64,.9)
        for k in range(2):
            p=[]
            for v in vs:
                for u in us: c,n=f(u); e=min(1.,(min(u,1-u)-.1)/.26,(min(v,1-v)-.1)/.26); c=c+n*(.004+.085*e); p.append((c.x,c.y,z0+(k+v)*H))
            w=len(us); faces(PAINT,p,[(b*w+a_,b*w+a_+1,(b+1)*w+a_+1,(b+1)*w+a_) for b in range(3) for a_ in range(w-1)])
        c,n=f(0.); an=math.atan2(n.y,n.x); box(IRON,(c.x+n.x*.03,c.y+n.y*.03,(z0+z1)/2),(.07,.19,z1-z0),an)
        for k in range(12):
            for t in(-.055,.055): b=c+n*.07+V((-n.y,n.x,0))*t; box(SEAM,(b.x,b.y,z0+.14+k*.215),(.04,.045,.045),an)
    for z in(z0,z0+H-.05,z1-.1): hoop(IRON,(0,0),L,Wd,r,z,.1,.065); nuts(SEAM,(0,0),outline(L+.13,Wd+.13,r+.065),z+.05,.22,.026)
    hoop(BLUE,(0,0),L,Wd,r,z1,.17,.09); ring(PLATE,(0,0),L,Wd,r,[(z1+.17,.09),(z1+.19,-.05),(z1+.34,-1.0)]); lid(PLATE,(0,0),L,Wd,r,z1+.34,-1.0); zd=z1+.34
    cbox(IRON,(-1.0,0,zd+.08),(5.3,3.1,.16),.03)         # the chiller: frosted coil in an iron tray
    for s in(-1,1):
        beam(IRON,(-3.6,s*1.5,zd+.25),(1.6,s*1.5,zd+.25),.08,.34); [beam(IRON,(x,s*1.5,zd+.1),(x,s*1.5,zd+1.0),.1) for x in(-3.6,-1.0,1.6)]; beam(IRON,(-3.6,s*1.5,zd+1.0),(1.6,s*1.5,zd+1.0),.08,.1)
    for x in(-3.6,1.6): beam(IRON,(x,-1.5,zd+.25),(x,1.5,zd+.25),.08,.34); beam(IRON,(x,-1.5,zd+1.0),(x,1.5,zd+1.0),.08,.1)
    for lv in(0,1):
        pts=[]; z=zd+.4+lv*.36
        for k in range(8): y=-1.2+k*.343; pts+=[(-3.35,y,z),(1.35,y,z)][::1 if k%2==0 else -1]
        tube(FROST,pts,.085,8,.17)
    pipe([(1.35,1.2,zd+.76),(2.5,1.2,zd+.76),(2.5,1.2,zd+.1)],.08,IRON,.2); pipe([(-3.35,-1.2,zd+.4),(-3.95,-1.2,zd+.4),(-3.95,-1.2,zd-.1)],.08,IRON,.2)
    cbox(IRON,(2.95,-.25,zd+.12),(1.7,1.5,.2),.04); rod(PAINT,(2.35,-.25,zd+.62),(3.25,-.25,zd+.62),.38,28); rod(BRASS,(2.28,-.25,zd+.62),(2.35,-.25,zd+.62),.3,16); rod(SEAM,(3.25,-.25,zd+.62),(3.5,-.25,zd+.62),.09,12); wheel(IRON,(3.55,-.25,zd+.62),(1,0,0),.42,.12,.09,5,.1,n=20)
    cbox(GREY,(2.0,-1.75,zd+.42),(.8,.45,.85),.03); [shell(PORCELAIN,(1.8+k*.2,-1.75),[(zd+.85,.05),(zd+.89,.075),(zd+.93,.05),(zd+.97,.075),(zd+1.01,.03),(zd+1.04,.001)],10) for k in range(3)]; tube(BLACK,[(2.4,-1.75,zd+.5),(2.75,-1.6,zd+.3),(2.9,-.8,zd+.35)],.035,8,.2); dial((2.0,-1.98,zd+.6),r=.1)
    guard([(-3.2,-2.25),(3.0,-2.25)],zd-.12,IRON,.95)
    rungs(3.1,-Wd/2-.18,.15,z1+.15); [beam(IRON,(3.1+q,-Wd/2,z),(3.1+q,-Wd/2-.18,z),.05) for q in(-.21,.21) for z in(1.05,2.4,3.7)]
    scale(-1.96,-Wd/2-.11,1.25,3.6,DIAL,BLACK,.26); [cbox(BRASS,(-1.96,-Wd/2-.12,z),(.34,.08,.07),.02) for z in(1.22,3.63)]
    for sd in('east','north'): e=port(sd,IRON,inner=.36)
    rod(IRON,(4.78,0,PH),(4.78,0,PH+.42),.045,8); handwheel((4.8,0,PH+.44),(0,0,1),.16); rod(IRON,(2.,2.83,PH),(2.,2.83,PH+.42),.045,8); handwheel((2.,2.82,PH+.44),(0,0,1),.15)
    FILL=(L,Wd,r)

if KIND in('coolant_g3','coolant_g4'):     # framed vessels: nitrogen three, helium four
    G4=KIND=='coolant_g4'; cbox(SLAB,(0,0,.04),(9.94,5.94,.26),.05); FL,FW,FH=9.6,2.8,2.8; z0=.2; y0=1.55; zb=z0+FH+(.05 if G4 else .16); M=SEAM if G4 else FROST
    bd=((-3.35,.5,BLUE),(3.35,.5,BLUE)) if G4 else ((-2.9,.8,BLUE),(2.9,.8,BLUE)); se=(-1.7,0,1.7)
    for y,z in((-y0,z0),(y0,z0))+(((-y0,zb),(y0,zb)) if G4 else ((0.,zb),)): R,zc=isotank(y,z,FL,FW,FH,bd,se)
    e=port('east',M,inner=.35); pipe([e+V((.03,0,0)),(-4.2,0,PH)],.12,M); valve((4.3,0,PH),(0,0,1),.12,DARK); port('north',M,inner=.2)
    for x in(-3.,-.5,2.): pipe([(x,0,PH),(x,0,zb+.4)],.09,M); [pipe([(x,0,z),(x,s*.3,z)],.07,M) for z in(1.6,) for s in(-1,1)]
    cbox(PALE,(0,-2.72,.5),(1.3,.42,.5),.03); cbox(BLACK,(-.2,-2.935,.55),(.6,.02,.3),.01); box(TEAL if G4 else DIAL,(-.2,-2.95,.55),(.5,.012,.2)); [dial((.3+.22*k,-2.9,.55),r=.08) for k in range(2)] if not G4 else [box(TEAL,(.25+k*.12,-2.935,.55),(.06,.015,.06)) for k in range(3)]
    cbox(YELLOW,(1.7,-y0-R-.012,1.62),(.7,.02,.7),.005); [beam(BLACK,(1.7-.24*math.cos(a),-y0-R-.026,1.62-.24*math.sin(a)),(1.7+.24*math.cos(a),-y0-R-.026,1.62+.24*math.sin(a)),.012,.04) for a in(PI/2,PI/6,-PI/6)]
    zt=zb+FH
    if G4:
        cbox(DECK,(0,0,zt+.05),(FL-.3,.95,.07),.01)
        for s in(-1,1): beam(PALETRIM,(-FL/2+.15,s*.46,zt+.03),(FL/2-.15,s*.46,zt+.03),.07,.14); guard([(-4.5,s*.46),(4.5,s*.46)],zt+.08)
        rungs(4.1,-2.972,.2,zt,YELLOW,ax='y'); beam(DECK,(4.1,-2.9,zt+.06),(4.1,-.45,zt+.06),.62,.05); [guard([(4.1+q,-2.9),(4.1+q,-.5)],zt+.08) for q in(-.33,.33)]
        nz=[(x,y) for x in(-1.6,1.6) for y in(-y0,y0)]
    else:
        for x in(-4.72,-1.6,1.6,4.72): beam(DARK,(x,-2.9,z0+FH+.08),(x,2.9,z0+FH+.08),.2,.15)
        for s in(-1,1):            # frosted gas mains along the shoulders
            y,z=s*1.85,z0+FH+.42; pipe([(-4.45,y,z),(4.45,y,z)],.1,FROST); [cbox(DARK,(x,y,z-.16),(.16,.3,.26),.02) for x in(-4.72+.3,-1.6,1.6,4.42)]
            for x in(-3.0,0.,3.0): pipe([(x,y,z),(x,s*1.2,z),(x,s*1.2,zb+.4)],.065,FROST,.12); valve((x,y,z),(0,0,1),.12,DARK)
        rungs(4.5,-2.972,.2,z0+FH,YELLOW); nz=[(-1.,0),(.2,0),(1.4,0)]
    for x,y in nz: rod(SEAM,(x,y,zt-.1),(x,y,zt+.3),.08,12); cbox(BRASS,(x,y,zt+.38),(.18,.18,.2),.04)
    FILL=(FL,2*(y0+FW/2),.05)

if KIND=='liquid_g1':      # riveted iron on brick, Tech Level 2
    cbox(SLAB,(0,0,.02),(7.94,5.94,.24),.05); L,Wd,r=7.36,5.4,1.55; z0,z1=.72,4.35
    ring(BRK,(0,0),L-.1,Wd-.1,r,[(.12,.16),(.42,.16),(.42,.06),(z0-.06,.06)]); ring(STONE,(0,0),L,Wd,r,[(z0-.08,-.1),(z0-.08,.14),(z0+.02,.14),(z0+.02,-.1)])
    ring(PLATE,(0,0),L,Wd,r,[(z0,0),(z1,0)]); q=outline(L,Wd,r,8); Zs=(z0+.02,1.92,3.1,z1-.12)
    for z in Zs: hoop(SEAM,(0,0),L,Wd,r,z,.13,.022); nuts(SEAM,(0,0),outline(L+.044,Wd+.044,r+.022,14),z+.065,.17)
    per=along(q,1.62)
    for k,(a,b) in enumerate(zip(Zs,Zs[1:])):      # upright straps: on the corners and between, staggered course by course
        for p,q,n in fit(outline(L,Wd,r),1.62):
            for p2 in((p,q) if k%2==0 else (p.lerp(q,.5),)):
                t=V((-n.y,n.x,0)); c=p2+n*.012; box(SEAM,(c.x,c.y,(a+b)/2+.06),(.03,.15,b-a-.1),math.atan2(n.y,n.x))
                for e in range(int((b-a)/.17)):
                    for w in(-.04,.04): d=p2+n*.03+t*w; box(SEAM,(d.x,d.y,a+.18+e*.17),(.045,.045,.045),math.atan2(n.y,n.x))
    hoop(GREEN,(0,0),L,Wd,r,z1+.01,.24,.07); ring(PLATE,(0,0),L,Wd,r,[(z1+.25,.07),(z1+.27,-.1),(z1+.62,-1.75)]); lid(PLATE,(0,0),L,Wd,r,z1+.62,-1.75)
    for p,n in along(outline(L,Wd,r,14),1.3): a=p-n*.1; b=p-n*1.75; b=V((b.x,b.y,0)); beam(SEAM,(a.x,a.y,z1+.3),(b.x,b.y,z1+.64),.09,.05)
    ring(PLATE,(0,0),1.24,1.24,.62,[(z1+.6,0),(z1+.95,0),(z1+1.12,-.2)]); lid(PLATE,(0,0),1.24,1.24,.62,z1+1.12,-.2); hoop(BRASS,(0,0),1.24,1.24,.62,z1+.84,.07,.03)
    pipe([(2.1,1.0,z1+.4),(2.1,1.0,z1+1.05),(2.1,.45,z1+1.05),(2.1,.45,z1+.8)],.12,IRON,.25)
    scale(-1.2,-Wd/2-.09,1.05,3.95,DIAL,BLACK,.32); [cbox(BRASS,(-1.2,-Wd/2-.1,z),(.4,.08,.08),.02) for z in(1.0,3.97)]; cbox(BRASS,(-1.2,-Wd/2-.14,3.0),(.42,.05,.12),.02)
    rod(SEAM,(1.1,-Wd/2,1.5),(1.1,-Wd/2-.07,1.5),.44,24); rod(PLATE,(1.1,-Wd/2-.07,1.5),(1.1,-Wd/2-.11,1.5),.34,24); [box(BRASS,(1.1+.39*math.cos(a),-Wd/2-.09,1.5+.39*math.sin(a)),(.06,.05,.06)) for a in[math.tau*i/10 for i in range(10)]]
    rungs(2.55,-Wd/2-.17,.15,z1+.1); [beam(IRON,(2.55+q,-Wd/2,z),(2.55+q,-Wd/2-.17,z),.05) for q in(-.21,.21) for z in(1.4,2.8,4.15)]
    for s in('east','west'): e=port(s,IRON,inner=.36); d=1 if s=='east' else -1; flange((d*(L/2+.02),0,PH),(d*(L/2+.09),0,PH),.26); valve((d*3.79,0,PH+.0),(0,0,1),.17,BRASS)
    FILL=(L,Wd,r)

if KIND=='liquid_g2':      # floating roof, pale painted steel
    cbox(SLAB,(0,0,.04),(7.94,5.94,.28),.05); L,Wd,r=7.56,5.56,2.72; z0,z1=.18,5.2
    ring(DARK,(0,0),L,Wd,r,[(z0,.1),(z0+.12,.1),(z0+.12,0)]); ring(PALE,(0,0),L,Wd,r,[(z0,0),(z1,0)]); ring(PALE,(0,0),L,Wd,r,[(z1,-.03),(3.8,-.03)]); ring(PALE,(0,0),L,Wd,r,[(z1,0),(z1,-.03)])
    for z in(1.4,2.6): hoop(PALETRIM,(0,0),L,Wd,r,z,.035,.012)
    for k,(a,b) in enumerate(((z0+.12,1.4),(1.43,2.6),(2.63,3.95))):
        for i,(p,n) in enumerate(along(outline(L,Wd,r,14),2.3)):
            if (i+k)%2: continue
            box(PALETRIM,(p.x+n.x*.004,p.y+n.y*.004,(a+b)/2),(.02,.035,b-a),math.atan2(n.y,n.x))
    hoop(GREEN,(0,0),L,Wd,r,3.95,.62,.008); hoop(PALETRIM,(0,0),L,Wd,r,4.75,.1,.19); hoop(PALETRIM,(0,0),L,Wd,r,z1-.05,.08,.07)
    for p,n in along(outline(L,Wd,r,14),1.1): beam(PALETRIM,(p.x,p.y,4.45),(p.x+n.x*.17,p.y+n.y*.17,4.75),.05)
    zr=4.2; ring(DECK,(0,0),L,Wd,r,[(zr,-.09),(zr+.16,-.09),(zr+.16,-.85),(zr+.04,-.85)]); lid(DECK,(0,0),L,Wd,r,zr+.05,-.85); ring(BLACK,(0,0),L,Wd,r,[(zr+.12,-.03),(zr+.19,-.03),(zr+.19,-.1)][::1])
    for p,n in along(outline(L,Wd,r,14),1.25): a=p-n*.12; b=p-n*.84; beam(SEAM,(a.x,a.y,zr+.17),(b.x,b.y,zr+.17),.04,.03)
    for x,y in((-1.6,.6),(0,-.7),(1.7,.5)): rod(PALETRIM,(x,y,zr+.05),(x,y,zr+.28),.26,20)
    a,b=V((3.2,0,z1+.12)),V((-.6,0,zr+.2))
    for s in(-1,1): beam(PALETRIM,a+V((0,s*.36,0)),b+V((0,s*.36,0)),.06,.16); beam(YELLOW,a+V((0,s*.36,.85)),b+V((0,s*.36,.75)),.045); [beam(YELLOW,a.lerp(b,t)+V((0,s*.36,0)),a.lerp(b,t)+V((0,s*.36,.8)),.04) for t in(0,.33,.66,1)]
    for i in range(13): p=a.lerp(b,i/12); beam(PALETRIM,p-V((0,.34,0)),p+V((0,.34,0)),.16,.03)
    cbox(DECK,(3.3,0,z1+.1),(.95,1.5,.07),.01); guard([(2.85,.74),(3.76,.74),(3.76,-.74),(2.85,-.74)],z1+.13)
    X=1.35; rungs(X,-Wd/2-.17,.2,4.8,YELLOW); 
    for z in(2.6,3.4,4.2): q=[(X+.36*math.cos(t),-Wd/2-.17-.02*math.sin(t),z) for t in[PI*i/8 for i in range(9)]]; [beam(YELLOW,a_,b_,.035,.05) for a_,b_ in zip(q,q[1:])]
    scale(-1.3,-Wd/2-.03,.9,3.7,DIAL,BLACK,.26); cbox(PALETRIM,(0,-Wd/2-.05,1.35),(.62,.14,.85),.03); dial((-.13,-Wd/2-.12,1.55),r=.1); dial((.14,-Wd/2-.12,1.55),r=.1); pipe([(0,-Wd/2-.06,.95),(0,-Wd/2-.06,.24)],.03,BLACK)
    for s in('east','west'): e=port(s,PALETRIM,inner=.24); d=1 if s=='east' else -1; flange((d*(L/2-.02),0,PH),(d*(L/2+.05),0,PH),.25,DARK); rod(DARK,(d*3.85,0,PH),(d*3.85,0,PH+.42),.045,8); handwheel((d*3.85,0,PH+.42),(0,0,1),.11)
    FILL=(L,Wd,r)

if KIND=='liquid_g3':      # automated twin tanks, squared up to use the plot
    cbox(SLAB,(0,0,.04),(7.94,5.94,.28),.05); L,Wd,r=3.72,5.6,1.3; z0,z1=.18,5.7
    for cx in(-1.93,1.93):
        c=(cx,0); ring(DARK,c,L,Wd,r,[(z0,.05),(z0+.14,.05),(z0+.14,0)]); ring(STEEL,c,L,Wd,r,[(z0,0),(z1,0)])
        for z in(1.55,2.95,4.3): hoop(SEAM,c,L,Wd,r,z,.04,.012)
        hoop(GREEN,c,L,Wd,r,4.98,.42,.01); hoop(PALETRIM,c,L,Wd,r,z1-.05,.1,.05)
        ring(DOME,c,L,Wd,r,[(z1+.05,.05),(z1+.1,-.05),(z1+.38,-.8),(z1+.5,-1.5)]); lid(DOME,c,L,Wd,r,z1+.5,-1.5)
        for s in(-1,1): rod(SEAM,(cx,s*1.55,z1+.2),(cx,s*1.55,z1+.7),.12,16); cbox(PALETRIM,(cx,s*1.55,z1+.8),(.3,.3,.24),.04)
        rod(PALETRIM,(cx+.0,-Wd/2,1.2),(cx,-Wd/2-.05,1.2),.4,26); rod(PALE,(cx,-Wd/2-.05,1.2),(cx,-Wd/2-.08,1.2),.32,26)
        cbox(BLACK,(cx-.95,-Wd/2-.04,3.1),(.16,.08,2.9),.02); box(TEAL,(cx-.95,-Wd/2-.085,2.6),(.07,.01,1.7))
    zg=z1+.62; cbox(DECK,(0,0,zg),(7.3,.95,.07),.01)
    for s in(-1,1): beam(PALETRIM,(-3.65,s*.46,zg-.04),(3.65,s*.46,zg-.04),.07,.16); guard([(-3.65,s*.46),(3.65,s*.46)],zg+.04)
    for x in(-3.2,-.7,.7,3.2): [beam(PALETRIM,(x,s*.4,z1+.3),(x,s*.4,zg-.1),.09) for s in(-1,1)]
    rungs(0.,-2.62,.2,zg-.1,YELLOW); beam(DECK,(0,-2.55,zg),(0,-.45,zg),.62,.06); [guard([(q,-2.55),(q,-.5)],zg+.04) for q in(-.33,.33)]
    cbox(PALE,(0,2.66,.95),(.6,.26,1.4),.03); box(TEAL,(0,2.795,1.35),(.34,.01,.2)); 
    pipe([(-.35,-2.35,.6),(.35,-2.35,.6)],.12,SEAM)
    for x,m in((3.55,YELLOW),(-3.55,BLUE)): 
        pass
    for s in('east','west'): e=port(s,SEAM,inner=.24); d=1 if s=='east' else -1; flange((d*3.77,0,PH),(d*3.83,0,PH),.25,DARK); cbox(DARK,(d*3.86,0,PH+.3),(.12,.2,.22),.02); box(TEAL,(d*3.925,0,PH+.32),(.01,.1,.08))
    FILL=(2*L,Wd,r)
if KIND=='liquid_g4':      # Tech Level 5+: composite hull, stainless skirt, glass, teal light
    cbox(SLAB,(0,0,.02),(7.94,5.94,.24),.05); L,Wd,r=7.64,5.64,1.75; z0,z1=.36,6.8; e_=z1-4.95; q=outline(L,Wd,r)
    ring(BLACK,(0,0),L-.3,Wd-.3,r,[(.1,0),(z0+.02,0)]); hoop(TEAL,(0,0),L-.28,Wd-.28,r,.2,.07,.02)
    ring(STEEL,(0,0),L,Wd,r,[(z0,-.2),(z0,0),(1.62,0)]); ring(BLACK,(0,0),L,Wd,r,[(1.62,0),(1.62,-.04),(1.7,-.04),(1.7,0)]); ring(WHITE,(0,0),L,Wd,r,[(1.7,0),(4.2,0)]); ring(BLACK,(0,0),L,Wd,r,[(4.2,0),(4.2,-.03),(4.26,-.03),(4.26,0)]); ring(WHITE,(0,0),L,Wd,r,[(4.26,0),(z1,0),(z1+.5,-.5)]); lid(WHITE,(0,0),L,Wd,r,z1+.5,-.5); zt=z1+.5
    up=lambda v,z:V((v.x,v.y,z))
    for k in range(8):             # green cut corners, black joints elsewhere
        a,b=V((*q[k],0)),V((*q[(k+1)%8],0)); d=(b-a).normalized(); n=V((d.y,-d.x,0)); l=(b-a).length
        if abs(n.x)>.1 and abs(n.y)>.1:
            hexa(GREEN,[up(v,z)+n*o for z in(1.78,z1-.08) for v,o in((a+d*.08,.0),(b-d*.08,.0),(b-d*.08,.02),(a+d*.08,.02))][0:4][::1]+[up(v,z)+n*o for z in(z1-.08,) for v,o in((a+d*.08,.0),(b-d*.08,.0),(b-d*.08,.02),(a+d*.08,.02))]) if 0 else faces(GREEN,[up(a+d*.08,1.78)+n*.015,up(b-d*.08,1.78)+n*.015,up(b-d*.08,z1-.08)+n*.015,up(a+d*.08,z1-.08)+n*.015],[(0,1,2,3)])
            c=(a+b)/2+n*.02; box(TEAL,(c.x,c.y,3.35+e_/2),(.02,.06,2.4+e_),math.atan2(n.y,n.x)); w=(a+b)/2+n*.01; box(BLACK,(w.x,w.y,3.35+e_/2),(.02,.14,2.6+e_),math.atan2(n.y,n.x))
        else:
            m=max(1,round(l/1.5))
            for e in range(1,m): c=a.lerp(b,e/m); box(BLACK,(c.x,c.y,(1.7+z1)/2),(.012,.03,z1-1.7),math.atan2(n.y,n.x)); box(SEAM,(c.x,c.y,1.0),(.012,.03,1.25),math.atan2(n.y,n.x))
    for s in(-1,1):                # sight column behind glass, front and back
        y=s*(Wd/2+.0); cbox(BLACK,(0,y,2.75+e_/2),(1.5,.08,4.1+e_),.02); [cbox(STEEL,(x,y+s*.06,2.75+e_/2),(.08,.14,4.2+e_),.01) for x in(-.78,.78)]; [cbox(STEEL,(0,y+s*.06,z),(1.64,.14,.09),.01) for z in(.68,4.82+e_)]
        box(LIQUID,(-.32,y+s*.055,2.1+e_*.35),(.52,.03,2.7+e_*.7)); box(WHITE,(-.32,y+s*.06,3.47+e_*.7),(.56,.03,.03)); [box(WHITE,(-.02,y+s*.06,.95+k*.3),(.09 if k%4 else .18,.02,.02)) for k in range(18)]
        for x in(.22,.42,.6): rod(STEEL,(x,y+s*.07,.75),(x,y+s*.07,4.75+e_),.045,10); [cbox(SEAM,(x,y+s*.07,z),(.13,.1,.16),.02) for z in(1.6+x,3.4+x*.5,5.0+x)]
        faces(GLASS,[(-.74,y+s*.125,.72),(.74,y+s*.125,.72),(.74,y+s*.125,4.78+e_),(-.74,y+s*.125,4.78+e_)],[(0,1,2,3)] if s<0 else [(3,2,1,0)])
    g_=outline(L-1.5,Wd-1.5,r-.75); 
    for k in range(8):             # glass guard round the roof
        a,b=V((*g_[k],zt)),V((*g_[(k+1)%8],zt)); m=max(1,round((b-a).length/1.5)); d=(b-a).normalized()
        for e in range(m): p,w=a.lerp(b,e/m),a.lerp(b,(e+1)/m); beam(STEEL,p,p+V((0,0,1.0)),.06); t=V((0,0,1)); faces(GLASS,[p+d*.06+t*.1,w-d*.06+t*.1,w-d*.06+t*.92,p+d*.06+t*.92],[(0,1,2,3)]); beam(STEEL,p+t*.98,w+t*.98,.05)
    ring(STEEL,(1.35,0),1.7,1.7,.85,[(zt,0),(zt+.5,0),(zt+.68,-.25)]); lid(STEEL,(1.35,0),1.7,1.7,.85,zt+.68,-.25); hoop(TEAL,(1.35,0),1.7,1.7,.85,zt+.26,.06,.012)
    for x,y in((-1.7,-.75),(-1.7,.75)): cbox(STEEL,(x,y,zt+.09),(1.1,1.1,.18),.04); cbox(BLACK,(x,y,zt+.185),(.8,.8,.02),.005); box(TEAL,(x,y-.45,zt+.2),(.3,.05,.012))
    cbox(DECK,(-.3,0,zt+.02),(1.2,3.2,.04),.005)
    for sd in('east','west'): e=port(sd,STEEL,inner=.24); d=1 if sd=='east' else -1; cbox(STEEL,(d*(L/2+.03),0,PH),(.08,.7,.7),.02); cbox(BLACK,(d*(L/2+.02),0,PH+.52),(.06,.5,.14),.01); box(TEAL,(d*(L/2+.055),0,PH+.52),(.01,.3,.05))
    FILL=(L,Wd,r)
P=[v.co for (b,) in B.values() for v in b.verts]; lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
print('BOX',KIND,[round(v,2) for v in lo+hi],'INSIDE' if lo[0]>=-HX-.01 and hi[0]<=HX+.01 and lo[1]>=-3.01 and hi[1]<=3.01 else '*** OUTSIDE ***')
W.LAST=finish(OUT,'Tank_'+W.LEVEL)
