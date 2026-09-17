"""Compressor ladder candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.

G1 (TL1): paired great leather bellows on an overhead rocking beam, crank from a lantern-and-cog gear,
          leather clack valves into a weighted equalizing box.
G2 (TL3): belt-driven straight-line two-stage water-jacketed air compressor with intercooler, aftercooler,
          separator and receiver.
G3 (TL4): three-stage integrally geared centrifugal package with intercoolers, filter house, blow-off
          silencer, lube console and red receiver.
Designs: .asset-image/batches/modules-1/compressor_g1|g2|g3/design.md. Godot metres (X east, Y up, Z south).
All three are static models; the mechanism relations are asserted analytically in check_*().
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

H=1.05
leather=paint('Leather',(.15,.08,.038),.72,0)
machine_paint=paint('MachinePaint',(.055,.068,.066),.55,.25)
air_band=paint('AirBand',(.42,.66,.86),.5,0)

# ---------------------------------------------------------------- geometry helpers
def near(b): return b.lod=='near'
def far(b): return b.lod=='far'
def box(b,name,x0,x1,y0,y1,z0,z1,m=None,bevel=0.0):
    return b.box(name,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),m or iron,bevel=bevel)
def obox(b,name,c,u,v,size,m=None):
    """Box on local axes u, v (w = u x v); size along (u, v, w)."""
    c=Vector(c); u=Vector(u).normalized(); v=Vector(v).normalized(); w=u.cross(v).normalized()
    pts=[tuple(c+u*size[0]*(sx-.5)+v*size[1]*(sy-.5)+w*size[2]*(sz-.5)) for sx in (0,1) for sy in (0,1) for sz in (0,1)]
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return surface(b,name,pts,faces,m or iron)
def prism(b,name,pts,offset,m=None):
    n=len(pts); off=Vector(offset)
    verts=[tuple(p) for p in pts]+[tuple(Vector(p)+off) for p in pts]
    faces=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return surface(b,name,verts,faces,m or iron)
def loft(b,name,rings,m=None,cap0=True,cap1=True,smooth=False):
    k=len(rings[0]); verts=[tuple(p) for r in rings for p in r]
    faces=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(rings)-1) for i in range(k)]
    if cap0: faces.append(tuple(range(k)))
    if cap1: faces.append(tuple(range((len(rings)-1)*k,len(rings)*k)))
    return surface(b,name,verts,faces,m or iron,smooth)
def revolve(b,name,base,axis,profile,m=None,n=None,smooth=True):
    """Solid of revolution: profile [(s, r)] measured from base along axis 'x'|'y'|'z' (negative s allowed)."""
    n=n or lod_pick(b,20,12,8); u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(base)
    rings=[[tuple(c+a_*s+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*max(r,.004)) for i in range(n)] for s,r in profile]
    return loft(b,name,rings,m,True,True,smooth)
def head_profile(s0,r,sign,steps):
    """2:1 ellipsoidal head: (s, r) points from the tangent line outward (sign +1 or -1)."""
    return [(s0+sign*(r/2)*math.sin(t),r*math.cos(t)) for t in [k*math.pi/2*.92/steps for k in range(1,steps+1)]]
def vessel(b,name,base,axis,r,length,m=None,n=None,steps=None):
    """Cylindrical shell with 2:1 ellipsoidal heads; base is the lower tangent-line centre."""
    steps=steps or lod_pick(b,4,3,2)
    prof=list(reversed(head_profile(0,r,-1,steps)))+[(0,r),(length,r)]+head_profile(length,r,1,steps)
    return revolve(b,name,base,axis,prof,m,n)
def vtube(b,name,path,radii,sides,m=None,caps=True):
    verts=[]; previous_u=None
    for j,point in enumerate(path):
        p=Vector(point); t=(Vector(path[min(j+1,len(path)-1)])-Vector(path[max(0,j-1)])).normalized()
        u=previous_u-t*previous_u.dot(t) if previous_u is not None else t.cross(Vector((0,1,0)))
        if u.length<.01: u=t.cross(Vector((1,0,0)))
        u.normalize(); v=t.cross(u).normalized(); previous_u=u.copy()
        for i in range(sides): verts.append(tuple(p+(u*math.cos(i*math.tau/sides)+v*math.sin(i*math.tau/sides))*radii[j]))
    k=len(path); faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i) for j in range(k-1) for i in range(sides)]
    if caps: faces+=[tuple(range(sides-1,-1,-1)),tuple((k-1)*sides+i for i in range(sides))]
    return surface(b,name,verts,faces,m or iron,True)
def toothed_ring(b,name,centre,axis,r_root,r_tip,r_in,width,teeth,m=None):
    """Spur wheel rim with rectangular teeth (cogs) and a bore; plain rim at far LOD."""
    u,v=circle_frame(axis); a_=AXES[axis]; c=Vector(centre)
    if far(b): return annulus(b,name,centre,axis,r_in,r_tip-.02,width,m,n=16)
    n=teeth*4; outer=[]; inner=[]
    for i in range(n):
        t=(i+.5)*math.tau/n; r=r_tip if i%4 in (1,2) else r_root
        outer.append((u*math.cos(t)+v*math.sin(t))*r); inner.append((u*math.cos(t)+v*math.sin(t))*r_in)
    verts=[]
    for side in (-width/2,width/2):
        verts+=[tuple(c+a_*side+p) for p in outer]+[tuple(c+a_*side+p) for p in inner]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces+=[(i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j),(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i)]
    return surface(b,name,verts,faces,m or iron)
def rpipe(b,name,points,r,m=None):
    """Registered process pipe (endpoints are checked against nozzles)."""
    PIPES.setdefault(name,[]).append((points,r))
    path=rounded_path(points,max(r*2.5,.10),lod_pick(b,3,2,1))
    return lean_tube(b,name,path,r,lod_pick(b,10,6,5) if r>=.05 else lod_pick(b,8,6,4),m or iron)
def small(b,name,points,r=.018,m=None):
    PIPES.setdefault(name,[]).append((points,r))
    return lean_tube(b,name,rounded_path(points,max(r*3,.05),lod_pick(b,2,1,1)),r,lod_pick(b,6,4,4),m or iron)
def lean_valve(b,name,center,pipe_axis,r,stem,stem_length,wheel_r,m=None):
    """Valve body, bonnet, stem and handwheel; far LOD keeps body and bonnet only."""
    m=m or iron; c=Vector(center); s_=AXES[stem]
    b.cyl(name+'_body',tuple(c),r*1.5,r*3.0,m,axis=pipe_axis,n=lod_pick(b,10,8,6))
    b.cyl(name+'_bonnet',tuple(c+s_*r*1.9),r*.9,r*1.6,m,axis=stem,n=lod_pick(b,8,6,6))
    if far(b): return
    for side in (-1,1): b.cyl(name+'_flange',tuple(c+AXES[pipe_axis]*side*r*1.55),r*1.65,.04,m,axis=pipe_axis,n=lod_pick(b,10,8,6))
    b.cyl(name+'_stem',tuple(c+s_*(r*1.9+stem_length/2)),.016,stem_length,m,axis=stem,n=6)
    handwheel(b,name+'_handwheel',tuple(c+s_*(r*1.9+stem_length)),stem,wheel_r,m)
def band(b,name,centre,axis,r,width=.03,m=None):
    return b.cyl(name,centre,r,width,m or iron,axis=axis,n=lod_pick(b,16,10,8))
def timber_normal(b):
    """Timber keeps its natural tone in game: no vertex darkening."""
    for ob in b.col.objects:
        if ob.type!='MESH' or not ob.data.materials or ob.data.materials[0]!=wood: continue
        attr=ob.data.color_attributes.get('Weathering')
        if attr:
            for d in attr.data: d.color=(1,1,1,1)
def godot(v): return (v.x,v.z,-v.y)
def members(b,prefix): return [ob for ob in b.col.objects if ob.type=='MESH' and ob.name.split('.')[0]==prefix]
def obb(ob):
    pts=[godot(ob.matrix_world@v.co) for v in ob.data.vertices]
    return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
def gap(b,p,q):
    """Smallest separation between any member of part p and any member of part q, by object AABBs
    (the largest per-axis separation of each pair; negative means the boxes overlap)."""
    A=[obb(ob) for ob in members(b,p)]; B=[obb(ob) for ob in members(b,q)]
    assert A and B,('missing part',p if not A else q)
    return min(max(b0[i]-a1[i] if b0[i]>a1[i] else a0[i]-b1[i] for i in range(3)) for a0,a1 in A for b0,b1 in B)
def clear(b,pairs,need=.01):
    for p,q in pairs:
        g=gap(b,p,q); assert g>=need,('clearance %s / %s'%(p,q),round(g,4))
def meets(point,target,tol=.002,label=''):
    assert (Vector(point)-Vector(target)).length<=tol,('connection',label,point,target)
PIPES={}
def drop(b,medium=(),far_=()):
    """Remove small parts by name prefix at medium and far LOD (after the checks have run on them)."""
    names=tuple(medium)+(tuple(far_) if far(b) else ()) if b.lod!='near' else ()
    for ob in list(b.col.objects):
        if names and ob.name.split('.')[0].startswith(names): bpy.data.objects.remove(ob,do_unlink=True)
def report_tris(b,top=18):
    """Triangle cost per part name in this LOD (build.log), to keep the budget honest."""
    cost={}
    for ob in b.col.objects:
        if ob.type!='MESH' or ob.name.startswith('Internal_'): continue
        ob.data.calc_loop_triangles(); k=ob.name.split('.')[0]; cost[k]=cost.get(k,0)+len(ob.data.loop_triangles)
    print('TRIS',b.lod,sum(cost.values()),sorted(cost.items(),key=lambda kv:-kv[1])[:top])

def edge_collar(b,name,m=None,inner=.40):
    """Standard air-class duct collar (0.90 x 0.70) on the east edge, as the furnace and chamber inlets."""
    b.duct(name,(HALF_X,0),(1,0),inner,height=H,width=.90,depth=.70,m=m or iron)

# ================================================================ G1: bellows blowing house (TL1)
G1=dict(XG=-2.45,RL=.14,NL=6,NW=30,XC=-1.72,RHO=.16,YP=2.90,AH=1.20,ZB=1.20,XH=1.00,YH=.88,LB=2.40,LUG=.10,
        W_BOT=.62,XBOX0=2.40,XBOX1=3.60,YBOX0=.25,YBOX1=1.45,FLOAT=1.10,YFLOAT=1.85,PHI0=math.pi/2)
G1['PITCH']=math.tau*G1['RL']/G1['NL']; G1['RW']=G1['NW']*G1['PITCH']/math.tau; G1['CD']=G1['RL']+G1['RW']
G1['LR']=math.hypot(G1['YP']-H,G1['RHO'])
# Lug radius chosen so the lug sits under the beam tip at mid-swing (theta 0.119 rad): hanger tilt stays small.
G1['LL']=(G1['XH']-G1['XC']+G1['LUG']*math.sin(.119))/math.cos(.119)
OUTLINE=[(0,-.21),(1.85,-.50),(2.24,-.50),(2.40,-.34),(2.40,.34),(2.24,.50),(1.85,.50),(0,.21)]

def g1_beta(phi):
    g=G1; qy=H+g['RHO']*math.sin(phi); qz=-g['CD']+g['RHO']*math.cos(phi)
    f=lambda bt: math.hypot(g['YP']+g['CD']*math.sin(bt)-qy,-g['CD']*math.cos(bt)-qz)-g['LR']
    lo,hi=-.6,.6; assert f(lo)*f(hi)<0,('beam unsolvable',phi)
    for _ in range(60):
        mid=(lo+hi)/2
        if f(lo)*f(mid)<=0: hi=mid
        else: lo=mid
    return (lo+hi)/2
def g1_tip(beta,side):
    """Hanger eye at the beam tip; side -1 north, +1 south."""
    g=G1; return Vector((g['XC'],g['YP']-side*g['AH']*math.sin(beta),side*g['AH']*math.cos(beta)))
def g1_frame(theta,side):
    g=G1; hinge=Vector((g['XH'],g['YH'],side*g['ZB'])); d=Vector((-math.cos(theta),math.sin(theta),0)); n=Vector((math.sin(theta),math.cos(theta),0))
    return hinge,d,n
def g1_lug(theta,side):
    hinge,d,n=g1_frame(theta,side); return hinge+d*G1['LL']+n*G1['LUG']
def g1_theta(tip,side,length):
    f=lambda th: (tip-g1_lug(th,side)).length-length
    lo,hi=-.05,.40; assert f(lo)*f(hi)<0,('board unsolvable',tip)
    for _ in range(60):
        mid=(lo+hi)/2
        if f(lo)*f(mid)<=0: hi=mid
        else: lo=mid
    return (lo+hi)/2
def g1_hanger_length():
    betas=[g1_beta(i*math.tau/72) for i in range(72)]
    low=min(g1_tip(bt,-1).y for bt in betas)
    tip=next(g1_tip(bt,-1) for bt in betas if abs(g1_tip(bt,-1).y-low)<1e-9)
    return (tip-g1_lug(math.asin(.035),-1)).length
G1['LH']=g1_hanger_length()

def g1_foundations(b):
    g=G1
    # Stone pads under every post and trestle leg; box plinth.
    pads=[(-3.40,0),(-2.80,0),(-2.80,-.84),(-2.20,-.84),(g['XC']-.25,0),(g['XC']+.25,0)]
    for side in (-1,1):
        pads+=[(g['XC']-.25,side*1.0),(g['XC']+.25,side*1.0)]
        for x in (1.20,.10,-1.00): pads+=[(x,side*(g['ZB']-.38)),(x,side*(g['ZB']+.38))]
    for x,z in pads: box(b,'Stone_pad',x-.15,x+.15,0,.12,z-.15,z+.15,refractory,bevel=.01 if near(b) else 0)
    box(b,'Box_plinth',g['XBOX0']-.12,g['XBOX1']+.10,0,g['YBOX0'],-.72,.72,refractory,bevel=.015 if near(b) else 0)

def g1_drive(b):
    g=G1; tl=b.lod
    # Network half-coupling and gudgeon (iron), then the octagonal timber shaft.
    b.cyl('Half_coupling',(-3.90,H,0),.21,.20,iron,axis='x',n=lod_pick(b,20,12,8))
    b.cyl('Coupling_hub',(-3.73,H,0),.13,.14,iron,axis='x',n=lod_pick(b,16,10,8))
    if near(b):
        for i in range(6):
            t=i*math.tau/6; b.cyl('Coupling_bolt',(-3.78,H+.16*math.sin(t),.16*math.cos(t)),.024,.06,iron,axis='x',n=6)
    b.cyl('Input_shaft',((-3.66-2.57)/2,H,0),.11,3.66-2.57,wood,axis='x',n=8)
    for x in (-3.60,-3.18,-2.62): band(b,'Shaft_hoop',(x,H,0),'x',.118,.035)
    # Timber trestles with split plummer blocks (input shaft at z 0, countershaft at z -CD).
    for x,z in ((-3.40,0),(-2.80,0),(-2.80,-g['CD']),(-2.20,-g['CD'])):
        box(b,'Trestle_post',x-.08,x+.08,.12,H-.17,z-.08,z+.08,wood)
        box(b,'Plummer_block',x-.09,x+.09,H-.17,H+.02,z-.19,z+.19,wood)
        box(b,'Plummer_cap',x-.09,x+.09,H+.02,H+.15,z-.19,z+.19,wood)
        if not far(b):
            for dz in (-.14,.14): box(b,'Cap_strap',x-.095,x+.095,H-.10,H+.16,z+dz-.02,z+dz+.02,iron)
    box(b,'Trestle_tie',-2.88,-2.72,.30,.42,-g['CD']-.08,.08,wood)
    box(b,'Trestle_tie',-3.32,-2.88,.30,.42,-.06,.06,wood)
    # Lantern pinion: two discs, six staves, iron spindle.
    for x in (g['XG']-.12,g['XG']+.12): b.cyl('Lantern_disc',(x,H,0),.20,.045,wood,axis='x',n=lod_pick(b,16,12,8))
    b.cyl('Lantern_spindle',(g['XG'],H,0),.045,.30,iron,axis='x',n=lod_pick(b,10,8,6))
    for i in range(g['NL']):
        t=(i+.5)*math.tau/g['NL']
        b.cyl('Lantern_stave',(g['XG'],H+g['RL']*math.sin(t),g['RL']*math.cos(t)),.028,.21,wood,axis='x',n=lod_pick(b,8,6,4))
    if not far(b):
        for x in (g['XG']-.12,g['XG']+.12): band(b,'Lantern_hoop',(x,H,0),'x',.205,.02)
    # Cog wheel: toothed rim, four arms, hub on the timber countershaft.
    cz=-g['CD']; rw=g['RW']
    toothed_ring(b,'Cog_wheel_rim',(g['XG'],H,cz),'x',rw-.055,rw+.055,rw-.17,.14,g['NW'],wood)
    for t in (0,math.pi/2):
        obox(b,'Cog_wheel_arm',(g['XG'],H,cz),(0,math.cos(t),math.sin(t)),(1,0,0),(2*(rw-.15),.09,.07),wood)
    b.cyl('Cog_wheel_hub',(g['XG'],H,cz),.16,.20,wood,axis='x',n=lod_pick(b,12,8,6))
    if not far(b):
        for dx in (-.09,.09): band(b,'Hub_hoop',(g['XG']+dx,H,cz),'x',.165,.025)
    b.cyl('Countershaft',((-2.90-1.66)/2,H,cz),.09,2.90-1.66,wood,axis='x',n=8)
    # Overhung timber crank arm with an iron strap and pin.
    phi=g['PHI0']; pin=(g['XC'],H+g['RHO']*math.sin(phi),cz+g['RHO']*math.cos(phi))
    arm_dir=Vector((0,math.sin(phi),math.cos(phi)))
    obox(b,'Crank_arm',(-1.63,H+arm_dir.y*g['RHO']/2,cz+arm_dir.z*g['RHO']/2),(0,arm_dir.y,arm_dir.z),(1,0,0),(g['RHO']+.20,.13,.06),wood)
    if not far(b): obox(b,'Crank_strap',(-1.594,H+arm_dir.y*g['RHO']/2,cz+arm_dir.z*g['RHO']/2),(0,arm_dir.y,arm_dir.z),(1,0,0),(g['RHO']+.16,.06,.012),iron)
    b.cyl('Crank_pin',(-1.69,pin[1],pin[2]),.03,.16,iron,axis='x',n=lod_pick(b,8,6,4))
    return Vector(pin)

def g1_beam(b,pin):
    g=G1; beta=g1_beta(g['PHI0']); xc=g['XC']
    # Gallows: two posts either side of the beam, cap, knee braces and raking struts.
    for x in (xc-.25,xc+.25):
        box(b,'Gallows_post',x-.10,x+.10,.12,3.30,-.10,.10,wood)
        for side in (-1,1):
            obox(b,'Raking_strut',(x,(2.25+.12)/2,side*.50),(0,2.25-.12,-side*1.0),(1,0,0),(math.hypot(2.13,1.0),.12,.12),wood)
    box(b,'Gallows_cap',xc-.40,xc+.40,3.30,3.45,-.12,.12,wood)
    if not far(b):
        for x,s in ((xc-.25,-1),(xc+.25,1)):
            obox(b,'Knee_brace',(x+s*.14,3.12,0),(s*.28,.36,0),(0,0,1),(.40,.08,.08),wood)
    b.cyl('Beam_gudgeon',(xc,g['YP'],0),.035,.62,iron,axis='x',n=8)
    # Rocking beam through the pivot, iron-strapped tips.
    ends=[g['YP']-math.sin(beta)*1.32*s for s in (-1,1)]
    p=(xc,g['YP']+math.sin(beta)*1.32,-math.cos(beta)*1.32); q=(xc,g['YP']-math.sin(beta)*1.32,math.cos(beta)*1.32)
    obox(b,'Rocking_beam',(xc,g['YP'],0),(0,-math.sin(beta),math.cos(beta)),(1,0,0),(2.64,.24,.20),wood)
    for s in (-1,0,1):
        c=(xc,g['YP']-s*math.sin(beta)*(1.12 if s else 0),s*math.cos(beta)*(1.12 if s else 0))
        if not far(b) or s==0: obox(b,'Beam_strap',c,(0,-math.sin(beta),math.cos(beta)),(1,0,0),(.08,.25,.21),iron)
    # Pitman from crank pin to the beam at CD from the pivot.
    attach=Vector((xc,g['YP']+g['CD']*math.sin(beta),-g['CD']*math.cos(beta)))
    b.beam('Pitman_rod',tuple(pin),tuple(attach),.09,wood)
    for c in (pin,attach): b.cyl('Pitman_eye',tuple(c),.055,.11,iron,axis='x',n=lod_pick(b,10,8,6))
    return beta,attach

def g1_bellows(b,beta):
    g=G1; tips={}
    for side in (-1,1):
        tip=g1_tip(beta,side); theta=g1_theta(tip,side,g['LH']); tips[side]=(tip,theta)
        hinge,d,n=g1_frame(theta,side); zc=side*g['ZB']
        def top(u,v,t=0.0): return hinge+d*u+Vector((0,0,v))+n*t
        # Bottom board and head block, on three trestles.
        bot=[(g['XH']-u,g['W_BOT'],zc+v) for u,v in [(-.42,-.23)]+OUTLINE[1:-1]+[(-.42,.23)]]
        prism(b,'Bottom_board',bot,(0,-.06,0),wood)
        for x in (1.20,.10,-1.00):
            box(b,'Trestle_beam',x-.07,x+.07,g['W_BOT']-.18,g['W_BOT']-.06,zc-.50,zc+.50,wood)
            for dz in (-.40,.40): box(b,'Trestle_leg',x-.06,x+.06,.12,g['W_BOT']-.18,zc+dz-.06,zc+dz+.06,wood)
        box(b,'Head_block',g['XH'],g['XH']+.42,g['W_BOT'],1.08,zc-.26,zc+.26,wood)
        if not far(b):
            for x in (g['XH']+.10,g['XH']+.32): box(b,'Head_band',x-.02,x+.02,g['W_BOT']-.005,1.085,zc-.265,zc+.265,iron)
            b.cyl('Hinge_pin',(g['XH']+.01,g['YH'],zc),.025,.58,iron,axis='z',n=6)
        # Top board with tail bar, straps and stone weights.
        tb=[tuple(top(u,v)) for u,v in OUTLINE]
        prism(b,'Top_board',tb,tuple(n*.05),wood)
        obox(b,'Tail_bar',tuple(top((g['LB']-.55+g['LL']+.05)/2,0,.09)),tuple(d),(0,0,1),(g['LL']+.05-(g['LB']-.55),.08,.08),wood)
        if not far(b):
            for u in (.6,1.5,2.2): obox(b,'Board_strap',tuple(top(u,0,.052)),(0,0,1),tuple(d),(.9 if u>1 else .5,.05,.008),iron)
        for v in (-.27,.27): obox(b,'Stone_weight',tuple(top(2.0,v,.05+.125)),tuple(d),(0,0,1),(.50,.40,.25),refractory)
        # Leather wedge: bottom outline, bulging folds, top-board outline.
        ring_b=[Vector((g['XH']-u,g['W_BOT'],zc+v)) for u,v in OUTLINE]
        ring_t=[top(u,v) for u,v in OUTLINE]
        def fold(t,out):
            return [p.lerp(q,t)+Vector((-(u-1.2)*out,0,v*out*2.2)) for (u,v),p,q in zip(OUTLINE,ring_b,ring_t)]
        folds=[(.25,.075),(.5,-.01),(.75,.075)] if not far(b) else [(.5,.06)]
        loft(b,'Leather_wedge',[ring_b]+[fold(t,o) for t,o in folds]+[ring_t],leather,False,False)
        if not far(b):
            for t,o in folds[::2]:
                ring=fold(t,o+.012); lean_tube(b,'Leather_rib',[tuple(p) for p in ring+[ring[0]]],.02,lod_pick(b,6,4,4),wood,caps=False)
        # Intake clack in the bottom board: leather flap hanging open.
        if not far(b):
            box(b,'Intake_frame',-.05,.35,g['W_BOT']-.075,g['W_BOT']-.055,zc-.18,zc+.18,wood)
            obox(b,'Intake_flap',(.30,g['W_BOT']-.20,zc),(-.10,-.28,0),(0,0,1),(.30,.34,.02),leather)
        # Hanger rod from the beam tip to the tail-bar lug.
        lug=g1_lug(theta,side)
        b.beam('Hanger_rod',tuple(tip),tuple(lug),.07,wood)
        for c in (tip,lug): b.cyl('Hanger_eye',tuple(c),.045,.10,iron,axis='x',n=lod_pick(b,8,6,6))
        # Nozzle: iron-shod timber cone bending to its clack box on the equalizing box.
        start=Vector((g['XH']+.42,.80,zc)); end=Vector((g['XBOX0']-.34,.78,side*.40))
        path=rounded_path([tuple(start),(g['XH']+.70,.80,zc),tuple(end)],.30,lod_pick(b,4,2,1))
        k=len(path); vtube(b,'Nozzle',path,[.15-.06*i/(k-1) for i in range(k)],lod_pick(b,10,8,6),wood)
        band(b,'Nozzle_ferrule',(g['XH']+.47,.80,zc),'x',.155,.06)
        box(b,'Clack_box',g['XBOX0']-.34,g['XBOX0'],.56,1.00,side*.40-.19,side*.40+.19,wood)
        if not far(b):
            box(b,'Clack_lid',g['XBOX0']-.33,g['XBOX0']-.01,1.00,1.04,side*.40-.17,side*.40+.17,wood)
            box(b,'Clack_lid_strap',g['XBOX0']-.32,g['XBOX0']-.02,1.04,1.05,side*.40-.03,side*.40+.03,iron)
        tips[side]=(tip,theta,lug,end)
    return tips

def g1_equalizer(b):
    g=G1; x0,x1=g['XBOX0'],g['XBOX1']; y0,y1=g['YBOX0'],g['YBOX1']
    box(b,'Equalizing_box',x0,x1,y0,y1,-.60,.60,wood)
    if not far(b):
        for y in (.55,1.20): box(b,'Box_band',x0-.012,x1+.012,y-.03,y+.03,-.612,.612,iron)
        if near(b):
            for x in (x0+.30,x0+.60,x0+.90): box(b,'Plank_joint',x-.004,x+.004,y0+.02,y1-.02,-.605,.605,wood)
    # Leather gusset to the floating board, guide posts, stops and stones.
    half=g['FLOAT']/2; yf=g['YFLOAT']; cx=(x0+x1)/2
    def ring(hx,hz,y): return [Vector((cx+sx*hx,y,sz*hz)) for sx,sz in ((-1,-1),(1,-1),(1,1),(-1,1))]
    loft(b,'Regulator_gusset',[ring(.60,.60,y1),ring(.68,.68,y1+(yf-y1)*.3),ring(.57,.57,y1+(yf-y1)*.55),ring(.66,.66,y1+(yf-y1)*.8),ring(half,half,yf)],leather,False,False)
    box(b,'Float_board',cx-half,cx+half,yf,yf+.08,-half,half,wood)
    if not far(b):
        for dz in (-.30,.30): box(b,'Float_strap',cx-half-.01,cx+half+.01,yf+.08,yf+.095,dz-.03,dz+.03,iron)
    for sx in (-1,1):
        for sz in (-1,1):
            box(b,'Guide_post',cx+sx*.66-.06,cx+sx*.66+.06,y0,2.55,sz*.66-.06,sz*.66+.06,wood)
            if not far(b):
                a_,c=sorted((cx+sx*half,cx+sx*.59)); box(b,'Float_guide_lug',a_,c,yf+.01,yf+.07,sz*(half-.10)-.04,sz*(half-.10)+.04,iron)
    for sz in (-1,1): box(b,'Stop_rail',cx-.72,cx+.72,2.45,2.55,sz*.66-.06,sz*.66+.06,wood)
    for sx in (-1,1): box(b,'Stop_rail',cx+sx*.66-.06,cx+sx*.66+.06,2.45,2.55,-.60,.60,wood)
    STONES=[(-.30,-.25),(.30,-.25),(0,.28)]
    for dx,dz in STONES: box(b,'Float_stone',cx+dx-.20,cx+dx+.20,yf+.08,yf+.28,dz-.15,dz+.15,refractory,bevel=.02 if near(b) else 0)
    edge_collar(b,'Blast_collar',wood,inner=HALF_X-x1)
    # Blast gate: a board sliding in guides across the outlet, raised by a hand lever (handle 1.25 m, south).
    for dz in (-.52,.52): box(b,'Gate_guide',x1+.02,x1+.12,.62,1.95,dz-.05,dz+.05,wood)
    box(b,'Gate_head',x1+.02,x1+.12,1.95,2.05,-.57,.57,wood)
    box(b,'Blast_gate',x1+.045,x1+.095,1.20,1.70,-.47,.47,wood)
    b.beam('Gate_link',(x1+.07,1.70,0),(x1+.07,2.20,.10),.04,iron)
    b.beam('Gate_lever',(x1+.07,2.28,-.45),(x1+.07,1.25,1.05),.06,wood)
    b.cyl('Gate_lever_pivot',(x1+.07,2.28,-.45),.03,.16,iron,axis='x',n=6)
    box(b,'Lever_post',x1+.01,x1+.13,.12,2.30,-.66,-.54,wood)
    return len(STONES)

def check_g1(b,pin,beta,attach,tips,stones):
    g=G1
    # Gear: pitch geometry, ratio and clearances.
    assert abs(g['CD']-(g['RL']+g['RW']))<1e-9 and g['NW']%g['NL']==0
    ratio=g['NW']/g['NL']; rpm=120/ratio; plv=g['RL']*120*math.tau/60
    assert abs(ratio-5)<1e-9 and plv<2.5
    assert g['CD']-(g['RW']+.055)>=.045+.03,('cog tips reach the spindle',g['CD']-(g['RW']+.055))
    assert H-(g['RW']+.055)>=.25,('cog wheel to ground',H-g['RW']-.055)
    # Closure of the pitman, beam and hangers at 72 crank angles on the authored rest geometry.
    assert abs((attach-pin).length-g['LR'])<.001,('pitman length',(attach-pin).length,g['LR'])
    thetas={-1:[],1:[]}; betas=[]
    for i in range(72):
        phi=i*math.tau/72; bt=g1_beta(phi); betas.append(bt)
        q=Vector((g['XC'],H+g['RHO']*math.sin(phi),-g['CD']+g['RHO']*math.cos(phi)))
        a_=Vector((g['XC'],g['YP']+g['CD']*math.sin(bt),-g['CD']*math.cos(bt)))
        assert abs((a_-q).length-g['LR'])<1e-6
        for side in (-1,1):
            tip=g1_tip(bt,side); th=g1_theta(tip,side,g['LH']); lug=g1_lug(th,side)
            assert abs((tip-lug).length-g['LH'])<1e-6
            assert .02<=math.sin(th)<=.26,('board angle',side,i,math.sin(th))
            assert abs(lug.x-g['XC'])<.06 and math.degrees(math.asin(abs(lug.x-tip.x)/g['LH']))<3,('hanger tilt',i)
            thetas[side].append(th)
    mn=sum(thetas[-1])/72; ms=sum(thetas[1])/72
    corr=sum((a_-mn)*(c-ms) for a_,c in zip(thetas[-1],thetas[1]))/math.sqrt(sum((a_-mn)**2 for a_ in thetas[-1])*sum((c-ms)**2 for c in thetas[1]))
    assert corr<-.95,('bellows must alternate',corr)
    for side in (-1,1):
        tip,th,lug,end=tips[side]; meets(tip,g1_tip(beta,side),.001,'beam tip'); assert abs((tip-lug).length-g['LH'])<.001
    assert max(betas)<.30 and min(betas)>-.30
    assert g['YP']+.12+.13*math.sin(max(abs(x) for x in betas))<3.30-.05,('beam under the cap')
    # Crank circle clears the tail bars and the leather body.
    assert g['CD']-g['RHO']-.03>0 and (g['ZB']-.05)-(g['CD']+g['RHO']+.03)>=.08,('crank pin to tail bar')
    assert (g['XH']-g['LB'])-(-1.60)>=.15,('crank arm to bellows back')
    # Swept volume, pressure from the modelled loads, and rating.
    area=0.0; first=0.0
    for (u0,v0),(u1,v1) in zip(OUTLINE,OUTLINE[1:]+OUTLINE[:1]):
        cr=u0*v1-u1*v0; area+=cr/2; first+=(u0+u1)*cr/6
    area=abs(area); first=abs(first)
    sw={s:max(thetas[s])-min(thetas[s]) for s in (-1,1)}
    swept=first*(sw[-1]+sw[1])/2
    stone=.50*.40*.25*2600*2; board=area*.05*600; tail=.08*.08*(g['LL']+.60)*600
    moment=9.81*(stone*2.0+board*1.25+tail*(g['LL']+g['LB']-.55)/2)
    p_bellows=moment/first
    float_area=g['FLOAT']**2; load=stones*.40*.30*.20*2600+float_area*.08*600
    p_reg=load*9.81/float_area
    assert 1900<=p_reg<=2100,('regulator pressure',p_reg)
    assert p_bellows>=1.05*p_reg,('bellows load must lift the regulator',p_bellows,p_reg)
    eta_v=.67; fad=2*swept*eta_v*rpm
    shaft=(p_bellows*swept*2*rpm/60)/.80
    print('COMPRESSOR_G1 gear %d:%d -> %.0f rpm, pitch-line %.2f m/s; beam %.3f..%.3f rad; board swing %.3f/%.3f rad; swept %.3f m3/stroke; FAD %.1f m3/min at %.0f Pa (bellows load %.0f Pa); shaft %.2f kW; air power %.2f kW'%(
        g['NW'],g['NL'],rpm,plv,min(betas),max(betas),sw[-1],sw[1],swept,fad,p_reg,p_bellows,shaft/1000,fad/60*p_reg/1000))
    # Static clearances.
    clear(b,[('Cog_wheel_rim','Trestle_post'),('Crank_arm','Gallows_post'),('Cog_wheel_rim','Raking_strut'),('Clack_box','Leather_wedge')],.01)

def compressor_g1(b):
    PIPES.clear()
    g1_foundations(b); pin=g1_drive(b); beta,attach=g1_beam(b,pin); tips=g1_bellows(b,beta); stones=g1_equalizer(b)
    timber_normal(b); bpy.context.view_layer.update()
    check_g1(b,pin,beta,attach,tips,stones); report_tris(b)

# ================================================================ G2: straight-line two-stage piston compressor (TL3)
G2=dict(ZL=-1.20,YC=1.00,XK=-1.45,R=.1525,L=.7625,PHI0=math.pi/2,
        LP=(0.0,.425,.178,.28),HP=(.75,1.175,.108,.17),     # barrel x0, x1, bore radius, jacket radius
        XM=-3.20,YM=.62,ZBELT=-.35,RM=.205,RF=.90,MOTOR_RPM=980,
        XI=.85,ZI=-.30,RI=.22,XA=2.05,YA=.60,RA=.16,XS=2.80,ZS=.10,XR=2.80,ZR=1.65,RR=.45,YR0=.50,YR1=2.85)
def g2_crosshead(phi):
    g=G2; return g['XK']+g['R']*math.cos(phi)+math.sqrt(g['L']**2-(g['R']*math.sin(phi))**2)

def g2_electrics(b):
    g=G2
    # Incoming cable tails into a grey cast junction box on the port edge; porcelain-cleated cables.
    box(b,'Junction_box',-3.96,-3.70,.80,1.30,-.30,.30,cabinet_grey,bevel=.015 if near(b) else 0)
    if not far(b):
        box(b,'Junction_lid',-3.70,-3.66,.84,1.26,-.26,.26,cabinet_grey)
        for z in (-.20,0,.20): b.cyl('Cable_gland',(-3.975,H,z),.045,.05,iron,axis='x',n=8)
    for z in (-.20,0,.20): b.cyl('Cable_tail',(-3.99,H,z),.03,.02,cable_black,axis='x',n=6)
    box(b,'Junction_post',-3.87,-3.79,0,.80,-.04,.04,iron)
    # Drum starter on its own pedestal, handle toward the operator aisle.
    box(b,'Starter_pedestal',-3.74,-3.64,0,1.00,.80,.90,iron)
    box(b,'Starter',-3.86,-3.52,1.00,1.62,.66,1.04,cabinet_grey,bevel=.015 if near(b) else 0)
    b.beam('Starter_handle',(-3.69,1.40,1.06),(-3.55,1.62,1.16),.035,iron)
    if not far(b): b.cyl('Ammeter',(-3.69,1.50,1.045),.06,.02,refractory,axis='z',n=lod_pick(b,12,8,6))
    runs=[[(-3.83,.80,.10),(-3.83,.08,.10),(-3.83,.08,.72),(-3.80,.08,.85),(-3.80,1.00,.85)],
          [(-3.62,1.00,.72),(-3.62,.08,.72),(-3.62,.08,-.40),(-3.62,.08,-1.00),(-3.62,.50,-1.00)]]
    for pts in runs:
        lean_tube(b,'Cable',rounded_path(pts,.10,lod_pick(b,2,1,1)),.025,lod_pick(b,6,4,4),cable_black)
        if near(b):
            for p_,q_ in zip(pts,pts[1:]):
                if abs(p_[1]-.08)<.01 and abs(q_[1]-.08)<.01:
                    for t in (.3,.7): c=Vector(p_).lerp(Vector(q_),t); box(b,'Porcelain_cleat',c.x-.05,c.x+.05,0,.12,c.z-.05,c.z+.05,refractory)

def g2_motor_and_belt(b):
    g=G2; xm,ym,zb=g['XM'],g['YM'],g['ZBELT']
    box(b,'Motor_pad',-3.66,-2.74,0,.10,-1.62,-.40,concrete)
    for x in (-3.50,-2.90): box(b,'Slide_rail',x-.05,x+.05,.10,.18,-1.56,-.44,iron)
    for x in (-3.50,-2.90):
        for z in (-1.30,-.70): box(b,'Motor_foot',x-.07,x+.07,.18,.30,z-.10,z+.10,machine_paint)
    revolve(b,'Motor_frame',(xm,ym,-1.46),'z',[(0,.26),(.05,.33),(.10,.36),(.80,.36),(.85,.33),(.90,.26)],machine_paint,lod_pick(b,20,14,10))
    for z in (-1.46,-.56): b.cyl('End_bell',(xm,ym,z),.24,.06,machine_paint,axis='z',n=lod_pick(b,16,10,8))
    if not far(b):
        for i in range(8):
            t=i*math.tau/8+.2
            if math.sin(t)<-.5: continue
            b.box('Frame_rib',(xm+.365*math.cos(t),ym+.365*math.sin(t),-1.01),(.03,.03,.70),machine_paint,bevel=0)
    b.cyl('Motor_shaft',(xm,ym,(-.52-.20)/2),.045,.32,iron,axis='z',n=8)
    b.cyl('Motor_pulley',(xm,ym,zb),g['RM'],.28,iron,axis='z',n=lod_pick(b,20,12,8))
    box(b,'Terminal_box',-3.70,-3.55,.50,.80,-1.14,-.86,cabinet_grey)
    if near(b): b.beam('Tension_screw',(xm,.14,-1.60),(xm,.14,-1.30),.03,iron)
    belt(b,'Belt',(xm,ym,zb),g['RM'],(g['XK'],g['YC'],zb),g['RF'],'z',width=.25,thickness=.014,m=cable_black,segments=lod_pick(b,16,10,6))
    # Guard rail on the aisle side of the belt.
    handrail(b,'Belt_guard',[(-3.55,.10),(-.55,.10)],0,1.05,iron,post_spacing=1.5)

def g2_frame_and_cylinders(b):
    g=G2; zl=g['ZL']; yc=g['YC']; xk=g['XK']
    box(b,'Foundation',-2.00,1.45,0,.30,zl-.55,zl+.55,concrete,bevel=.02 if near(b) else 0)
    box(b,'Outboard_pier',xk-.30,xk+.30,0,.30,-.18,.22,concrete)
    # Cast frame: sole, crank cheeks with main bearings, girder to the guide barrel.
    box(b,'Frame_sole',-1.85,-.08,.30,.42,zl-.40,zl+.40,machine_paint)
    for dz in (-.34,.34):
        box(b,'Crank_cheek',-1.80,-1.10,.42,yc-.08,zl+dz-.05,zl+dz+.05,machine_paint)
        b.cyl('Main_bearing',(xk,yc,zl+dz),.14,.16,machine_paint,axis='z',n=lod_pick(b,16,12,8))
        box(b,'Bearing_cap',xk-.15,xk+.15,yc+.10,yc+.17,zl+dz-.08,zl+dz+.08,iron)
        if not far(b): b.cyl('Bearing_oil_cup',(xk,yc+.23,zl+dz),.03,.08,iron,n=8)
    box(b,'Frame_girder',-1.12,-.30,.42,.82,zl-.26,zl+.26,machine_paint)
    b.cyl('Guide_barrel',((-1.06-.36)/2,yc,zl),.20,.70,machine_paint,axis='x',n=lod_pick(b,20,14,10))
    if not far(b): box(b,'Guide_window',-.95,-.47,yc-.05,yc+.05,zl+.195,zl+.215,dark)
    b.cyl('Distance_piece',((-.36-.08)/2,yc,zl),.14,.28,machine_paint,axis='x',n=lod_pick(b,16,12,8))
    # Crankshaft with disc webs and pin; flywheel pulley; outboard bearing.
    b.cyl('Crankshaft',(xk,yc,((zl-.46)+.14)/2),.075,.14-(zl-.46),iron,axis='z',n=lod_pick(b,12,10,8))
    phi=g['PHI0']; pin=Vector((xk+g['R']*math.cos(phi),yc+g['R']*math.sin(phi),zl))
    for dz in (-.13,.13): b.cyl('Crank_web',(xk,yc,zl+dz),.24,.07,iron,axis='z',n=lod_pick(b,20,12,8))
    b.cyl('Crank_pin',tuple(pin),.06,.19,iron,axis='z',n=lod_pick(b,12,8,6))
    cross=Vector((g2_crosshead(phi),yc,zl))
    b.beam('Connecting_rod',tuple(pin),tuple(cross),.075,iron)
    box(b,'Rod_big_end',pin.x-.07,pin.x+.07,pin.y-.09,pin.y+.09,zl-.06,zl+.06,iron)
    b.cyl('Internal_Crosshead',tuple(cross),.18,.22,iron,axis='x',n=12)
    b.cyl('Piston_rod',((-.36+.08)/2+.02,yc,zl),.035,.50,iron,axis='x',n=lod_pick(b,10,8,6))
    spoked_wheel(b,'Flywheel_pulley',(xk,yc,g['ZBELT']),'z',g['RF'],.10,.30,6,hub_r=.16,spoke_w=.07,m=machine_paint)
    pillow_block(b,'Outboard_bearing',(xk,yc,.02),'z',.075,m=machine_paint,foot_to=.30)
    # Water-jacketed cylinders: LP then HP in tandem on one rod.
    for tag,(x0,x1,rb,rj) in (('LP',g['LP']),('HP',g['HP'])):
        xm=(x0+x1)/2
        b.cyl(tag+'_cylinder',(xm,yc,zl),rj,x1-x0,machine_paint,axis='x',n=lod_pick(b,24,16,10))
        for xc in (x0-.04,x1+.04): b.cyl(tag+'_cover',(xc,yc,zl),rj+.03,.08,machine_paint,axis='x',n=lod_pick(b,24,16,10))
        for xv in (x0+.07,x1-.07):
            b.cyl(tag+'_suction_bonnet',(xv,yc+rj+.05,zl),.075*rj/.28+.02,.10,machine_paint,n=lod_pick(b,12,8,6))
            b.cyl(tag+'_discharge_bonnet',(xv,yc-rj-.05,zl),.075*rj/.28+.02,.10,machine_paint,n=lod_pick(b,12,8,6))
        box(b,tag+'_cylinder_foot',xm-.14,xm+.14,.30,yc-rj+.02,zl-.20,zl+.20,machine_paint)
        b.cyl('Internal_'+tag+'_piston',(xm,yc,zl),rb,.10,iron,axis='x',n=16)
    b.cyl('Tandem_lantern',((g['LP'][1]+.08+g['HP'][0]-.08)/2,yc,zl),.10,g['HP'][0]-.08-(g['LP'][1]+.08),machine_paint,axis='x',n=lod_pick(b,12,10,8))
    # Force-feed lubricator on the girder, feeding both cylinders.
    box(b,'Lubricator',-.72,-.48,.82,1.02,zl+.12,zl+.28,machine_paint)
    if not far(b):
        small(b,'Oil_feed',[(-.50,.98,zl+.20),(g['LP'][0]+.05,.98,zl+.20),(g['LP'][0]+.05,yc+.27,zl+.20)],.012)
        small(b,'Oil_feed',[(-.50,.94,zl+.24),(g['HP'][0]+.02,.94,zl+.24),(g['HP'][0]+.02,yc+.16,zl+.24)],.012)
    return pin,cross

def g2_air(b):
    g=G2; zl=g['ZL']; yc=g['YC']; lp=g['LP']; hp=g['HP']
    NOZ={}
    # Intake: manifold over the LP suction valves, riser with the unloader, filter hood on the north.
    xs=[lp[0]+.07,lp[1]-.07]; top=yc+lp[3]+.10
    rpipe(b,'Intake_manifold',[(xs[0],top,zl),(xs[0],top+.14,zl),(xs[1],top+.14,zl),(xs[1],top,zl)],.07)
    xr=(xs[0]+xs[1])/2
    rpipe(b,'Intake_riser',[(xr,top+.14,zl),(xr,1.75,zl),(xr,1.75,-2.25),(xr,2.25,-2.25)],.08)
    box(b,'Unloader',xr-.10,xr+.10,1.50,1.68,zl-.24,zl-.09,iron)
    b.cyl('Unloader_diaphragm',(xr,1.59,zl-.27),.10,.05,iron,axis='z',n=lod_pick(b,12,8,6))
    revolve(b,'Intake_filter',(xr,2.25,-2.25),'y',[(0,.10),(.04,.24),(.42,.24),(.46,.30),(.62,.05)],machine_paint,lod_pick(b,16,12,8))
    column(b,'Filter_post',xr,-2.25,.0,2.20,size=.08,m=iron)
    # LP discharge collector to the vertical intercooler.
    bot=yc-lp[3]-.10
    rpipe(b,'LP_discharge',[(xs[0],bot,zl),(xs[0],bot-.06,zl),(xs[1],bot-.06,zl),(xs[1],bot-.06,g['ZI']),(g['XI']-g['RI'],bot-.06,g['ZI'])],.065)
    vessel(b,'Intercooler',(g['XI'],.50,g['ZI']),'y',g['RI'],1.40,machine_paint,lod_pick(b,16,12,8))
    for dx,dz in ((-.15,-.15),(.15,-.15),(-.15,.15),(.15,.15)): box(b,'Intercooler_leg',g['XI']+dx-.03,g['XI']+dx+.03,.30,.52,g['ZI']+dz-.03,g['ZI']+dz+.03,iron)
    box(b,'Intercooler_base',g['XI']-.24,g['XI']+.24,.25,.30,g['ZI']-.24,g['ZI']+.24,concrete)
    b.cyl('IC_air_in',(g['XI']-g['RI']-.03,bot-.06,g['ZI']),.09,.06,iron,axis='x',n=lod_pick(b,12,8,6))
    ic_out=(g['XI'],1.78,g['ZI']-g['RI'])
    b.cyl('IC_air_out',(ic_out[0],ic_out[1],ic_out[2]-.03),.08,.06,iron,axis='z',n=lod_pick(b,12,8,6))
    rpipe(b,'IC_to_HP',[ic_out,(ic_out[0],ic_out[1],zl),(ic_out[0],yc+hp[3]+.10,zl)],.06)
    b.cyl('IC_relief_valve',(g['XI'],2.12,g['ZI']),.035,.14,iron,n=8)
    if not far(b): b.beam('IC_relief_lever',(g['XI'],2.17,g['ZI']),(g['XI']+.16,2.14,g['ZI']),.02,iron)
    # HP discharge to the aftercooler, separator and receiver.
    xh=hp[1]-.07; hb=yc-hp[3]-.10
    rpipe(b,'HP_discharge',[(xh,hb,zl),(xh,.42,zl),(1.70,.42,zl),(1.70,.92,zl),(g['XA'],.92,zl),(g['XA'],g['YA']+g['RA']+.04,zl)],.055)
    vessel(b,'Aftercooler',(g['XA'],g['YA'],-1.30),'z',g['RA'],1.40,machine_paint,lod_pick(b,16,12,8),steps=lod_pick(b,3,2,1))
    for z in (-1.10,0.0):
        box(b,'Aftercooler_saddle',g['XA']-.16,g['XA']+.16,0,g['YA']-.10,z-.06,z+.06,concrete)
    for z in (zl,.0): b.cyl('AC_nozzle',(g['XA'],g['YA']+g['RA']+.02,z),.07,.06,iron,n=lod_pick(b,12,8,6))
    rpipe(b,'AC_to_separator',[(g['XA'],g['YA']+g['RA']+.04,.0),(g['XA'],.92,.0),(g['XA'],.92,g['ZS']),(g['XS']-.14,.92,g['ZS'])],.055)
    vessel(b,'Separator',(g['XS'],.35,g['ZS']),'y',.14,.55,machine_paint,lod_pick(b,14,10,8),steps=lod_pick(b,3,2,1))
    for dx in (-.10,.10): box(b,'Separator_leg',g['XS']+dx-.02,g['XS']+dx+.02,0,.30,g['ZS']-.02,g['ZS']+.02,iron)
    rpipe(b,'Separator_to_receiver',[(g['XS'],.70,g['ZS']+.13),(g['XS'],.70,g['ZR']-g['RR'])],.055)
    # Receiver: dished heads, legs, manhole, safety valve, gauge, drain.
    vessel(b,'Receiver',(g['XR'],g['YR0'],g['ZR']),'y',g['RR'],g['YR1']-g['YR0'],machine_paint,lod_pick(b,20,14,10))
    for i in range(4):
        t=i*math.tau/4+math.pi/4; lx=g['XR']+.36*math.cos(t); lz=g['ZR']+.36*math.sin(t)
        box(b,'Receiver_leg',lx-.05,lx+.05,0,g['YR0']+.05,lz-.05,lz+.05,iron)
    b.cyl('Receiver_nozzle_in',(g['XR'],.70,g['ZR']-g['RR']-.02),.08,.06,iron,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Manhole',(g['XR'],1.25,g['ZR']+g['RR']+.03),.18,.08,machine_paint,axis='z',n=lod_pick(b,16,10,8))
    if not far(b):
        for s_ in (-1,1): box(b,'Manhole_yoke',g['XR']+s_*.12-.02,g['XR']+s_*.12+.02,1.10,1.40,g['ZR']+g['RR']+.07,g['ZR']+g['RR']+.10,iron)
    top_y=g['YR1']+g['RR']/2
    b.cyl('Safety_valve',(g['XR']-.18,g['YR1']+.28,g['ZR']),.045,.22,iron,n=lod_pick(b,10,8,6))
    b.beam('Safety_valve_lever',(g['XR']-.18,g['YR1']+.38,g['ZR']),(g['XR']-.40,g['YR1']+.34,g['ZR']),.025,iron)
    gauge(b,'Receiver_gauge',(g['XR']-g['RR']-.13,1.55,g['ZR']),'-x',.10,.12)
    small(b,'Receiver_drain',[(g['XR'],g['YR0']-g['RR']/2-.02,g['ZR']),(g['XR'],.05,g['ZR']),(g['XR'],.05,.80)],.022)
    b.cyl('Drain_cock',(g['XR'],.22,g['ZR']),.04,.06,iron,n=8)
    # Discharge: top outlet, stop valve, reducing valve, cone into the air collar.
    out=[(g['XR'],top_y-.01,g['ZR']),(g['XR'],3.30,g['ZR']),(3.40,3.30,g['ZR']),(3.40,H,g['ZR']),(3.40,H,.14),(3.52,H,0.0)]
    rpipe(b,'Discharge',out[:5],.06)
    rpipe(b,'Discharge_elbow',[(3.40,H,.30),(3.40,H,0.0),(3.52,H,0.0)],.06)
    lean_valve(b,'Stop_valve',(3.40,1.42,g['ZR']),'y',.05,'x',.22,.14)
    lean_valve(b,'Reducing_valve',(3.40,H,.80),'z',.05,'y',.25,.10)
    b.cyl('Reducing_spring_case',(3.40,H+.34,.80),.07,.20,iron,n=lod_pick(b,10,8,6))
    gauge(b,'Line_gauge',(3.40,1.45,.45),'-x',.08,.10)
    small(b,'Line_gauge_tap',[(3.40,H+.06,.45),(3.40,1.35,.45)],.012)
    ring_c=[(3.52,H+.065*math.sin(i*math.tau/16),.065*math.cos(i*math.tau/16)) for i in range(16)]
    def rect_pt(i,hx,hy):
        t=i*math.tau/16; c,s_=math.cos(t),math.sin(t); k=1/max(abs(c)/hx,abs(s_)/hy); return (3.605,H+s_*k,c*k)
    loft(b,'Transition_cone',[ring_c,[rect_pt(i,.40,.30) for i in range(16)]],iron,True,False)
    edge_collar(b,'Air_collar',iron,inner=.40)
    column(b,'Discharge_post',3.40,1.20,0,.99,size=.08,m=iron)
    # Pilot line from the receiver to the inlet unloader.
    if not far(b):
        pilot=[(g['XR']-g['RR']-.01,.95,g['ZR']),(2.25,.95,g['ZR']),(2.25,.10,g['ZR']),(2.25,.10,-1.85),(xr,.10,-1.85),(xr,1.59,-1.85),(xr,1.59,zl-.30)]
        small(b,'Unloader_pilot',pilot,.014)
        if near(b):
            for c_ in ((2.25,.05,1.0),(2.25,.05,-.40),(1.30,.05,-1.85),(xr,.05,-1.85)): box(b,'Pilot_clip',c_[0]-.04,c_[0]+.04,0,.10,c_[2]-.04,c_[2]+.04,iron)
    return out

def g2_water(b):
    g=G2; zl=g['ZL']; yc=g['YC']; lp=g['LP']; hp=g['HP']
    # Dock: flow and return stubs as the Coolant Valve's, on a support.
    for x in (.84,1.16):
        b.cyl('Coolant_dock',(x,.65,2.91),.105,.18,iron,axis='z',n=lod_pick(b,16,10,6))
        if not far(b): b.cyl('Dock_mouth',(x,.65,2.995),.07,.012,dark,axis='z',n=lod_pick(b,12,8,6))
    box(b,'Dock_support',.64,1.36,0,.50,2.74,2.90,concrete)
    SUP=.84; RET=1.16; XS_,XR_=1.40,1.55; ys,yr=.20,.35
    small(b,'Supply',[(SUP,.65,2.82),(SUP,.65,2.40),(SUP,ys,2.40),(XS_,ys,2.40),(XS_,ys,-.84)],.04)
    lean_valve(b,'Supply_valve',(SUP,.65,2.60),'z',.04,'y',.28,.11)
    # Branches: intercooler, LP jacket then HP jacket in series, aftercooler.
    ice=g['XI']+g['RI']
    small(b,'IC_water_in',[(XS_,ys,g['ZI']),(XS_,.62,g['ZI']),(ice,.62,g['ZI'])],.035)
    small(b,'IC_water_out',[(ice,1.70,g['ZI']),(XR_,1.70,g['ZI']),(XR_,yr,g['ZI'])],.035)
    lpz=zl+lp[3]; hpz=zl+hp[3]; xl=lp[0]+.10; xh=hp[0]+.12
    small(b,'Jacket_in',[(XS_,ys,-.84),(XS_,.78,-.84),(xl,.78,-.84),(xl,.78,lpz)],.035)
    small(b,'Jacket_jumper',[(xl+.18,1.22,lpz),(xl+.18,1.22,-.84),(xh,1.22,-.84),(xh,.90,-.84),(xh,.90,hpz)],.03)
    small(b,'Jacket_out',[(hp[1]-.10,1.12,hpz),(hp[1]-.10,1.12,-.70),(XR_,1.12,-.70),(XR_,yr,-.70)],.03)
    for c in ((xl,.78,lpz),(xl+.18,1.22,lpz),(xh,.90,hpz),(hp[1]-.10,1.12,hpz)) if not far(b) else (): b.cyl('Jacket_boss',(c[0],c[1],c[2]-.01),.05,.05,machine_paint,axis='z',n=8)
    acx=g['XA']-g['RA']
    small(b,'AC_water_in',[(XS_,ys,.20),(XS_,.56,.20),(acx,.56,.20)],.035)
    small(b,'AC_water_out',[(acx,.70,-.15),(XR_,.70,-.15),(XR_,yr,-.15)],.035)
    small(b,'Return',[(XR_,yr,-.70),(XR_,yr,2.55),(XR_,1.30,2.55),(RET+.04,1.30,2.55),(RET+.04,1.22,2.55)],.04)
    revolve(b,'Sight_tundish',(RET,1.00,2.55),'y',[(0,.05),(.10,.07),(.20,.14)],iron,lod_pick(b,12,8,6))
    small(b,'Return_drop',[(RET,1.00,2.55),(RET,.65,2.55),(RET,.65,2.82)],.04)
    for z in (-.50,1.20): box(b,'Header_stand',XS_-.05,XR_+.05,0,ys-.04,z-.04,z+.04,iron)
    # Condensate drains to a floor channel.
    box(b,'Drain_channel',.60,3.05,0,.04,.70,.90,concrete)
    if not far(b):
        small(b,'IC_drain',[(g['XI'],.36,g['ZI']),(g['XI'],.08,g['ZI']),(g['XI'],.08,.80)],.018)
        small(b,'Separator_drain',[(g['XS'],.22,g['ZS']),(g['XS'],.08,g['ZS']),(g['XS']-.10,.08,.80)],.018)

def g2_accents(b):
    g=G2
    # Signal-red fire point on the aisle (compressor discharge-line fires), visible from the south-west.
    fx,fz=-2.40,2.62
    for dx in (-.55,.55): box(b,'Fire_post',fx+dx-.04,fx+dx+.04,0,1.70,fz-.04,fz+.04,iron)
    box(b,'Fire_board',fx-.60,fx+.60,.95,1.65,fz-.02,fz+.02,signal_red)
    for dx in ((-.35,0,.35) if not far(b) else ()): revolve(b,'Fire_bucket',(fx+dx,1.02,fz-.18),'y',[(0,.05),(.06,.11),(.28,.14),(.30,.14)],signal_red,lod_pick(b,12,8,6))
    b.cyl('Extinguisher',(fx+.75,1.05,fz-.10),.08,.55,signal_red,n=lod_pick(b,12,8,6))
    # Jib crane over the cylinders with a yellow hook (valve and cover lifts).
    cx,cz=1.00,-2.45
    box(b,'Crane_base',cx-.30,cx+.30,0,.10,cz-.30,cz+.30,concrete)
    b.cyl('Crane_column',(cx,1.90,cz),.10,3.60,iron,n=lod_pick(b,16,10,8))
    i_beam(b,'Jib',(cx,3.40,cz+.05),(cx,3.40,-.90),.20,.12,iron)
    b.beam('Jib_tie',(cx,3.68,cz),(cx,3.52,-1.00),.035,iron)
    box(b,'Trolley',cx-.10,cx+.10,3.20,3.28,-1.30,-1.10,iron)
    b.cyl('Chain_block',(cx,3.02,g['ZL']),.09,.14,iron,axis='z',n=lod_pick(b,12,8,6))
    b.cyl('Hoist_chain',(cx,2.62,g['ZL']),.012,.66,iron,n=6)
    box(b,'Hook_block',cx-.07,cx+.07,2.17,2.30,g['ZL']-.05,g['ZL']+.05,safety_yellow)
    hook=[(cx,2.17,g['ZL'])]+[(cx,2.03+.08*math.cos(t),g['ZL']+.08*math.sin(t)) for t in [k*math.pi*1.4/6 for k in range(7)]]
    lean_tube(b,'Crane_hook',hook,.022,lod_pick(b,8,6,4),safety_yellow)

def check_g2(b,pin,cross,out):
    g=G2; zl=g['ZL']; yc=g['YC']
    # Crank, rod and pistons.
    assert abs((cross-pin).length-g['L'])<.001,('rod length',(cross-pin).length)
    assert abs(g['L']/g['R']-5)<1e-9
    d_lp=(g['LP'][0]+g['LP'][1])/2-(g['XK']+g['L']); d_hp=(g['HP'][0]+g['HP'][1])/2-(g['XK']+g['L'])
    for i in range(72):
        phi=i*math.tau/72; xc=g2_crosshead(phi)
        for (x0,x1,rb,rj),dd in ((g['LP'],d_lp),(g['HP'],d_hp)):
            assert x0+.009<=xc+dd-.05 and xc+dd+.05<=x1-.009,('piston leaves its barrel',i,xc+dd)
        assert -1.06+.02<=xc-.11 and xc+.11<=-.36-.02,('crosshead leaves the guide',i,xc)
    assert abs((g['HP'][1]-g['HP'][0])-(g['LP'][1]-g['LP'][0]))<1e-9
    # Belt drive: coplanar pulleys, ratio, wrap.
    ratio=g['RF']/g['RM']; rpm=g['MOTOR_RPM']/ratio
    c=math.hypot(g['XK']-g['XM'],g['YC']-g['YM']); wrap=180-2*math.degrees(math.asin((g['RF']-g['RM'])/c))
    assert wrap>=120 and abs(rpm-225)<3,('belt',wrap,rpm)
    assert g['YC']-g['RF']>=.08,('flywheel to ground',g['YC']-g['RF'])
    belt_speed=g['RF']*rpm*math.tau/60; assert belt_speed<=25
    # Air and water pipes do not touch.
    def samples(pts,step=.05):
        res=[]
        for p_,q_ in zip(pts,pts[1:]):
            n=max(1,int((Vector(q_)-Vector(p_)).length/step)); res+=[Vector(p_).lerp(Vector(q_),t/n) for t in range(n+1)]
        return res
    AIR=['Intake_riser','LP_discharge','IC_to_HP','HP_discharge','AC_to_separator','Separator_to_receiver','Discharge']
    WATER=['Supply','IC_water_in','IC_water_out','Jacket_in','Jacket_jumper','Jacket_out','AC_water_in','AC_water_out','Return','Return_drop']
    worst=9
    for a_ in AIR:
        for pa,ra in PIPES[a_][:1]:
            sa=samples(pa)
            for w in WATER:
                for pw,rw in PIPES[w][:1]:
                    d=min((x-y).length for x in sa for y in samples(pw))-ra-rw; worst=min(worst,d)
                    assert d>=.02,('air/water pipes touch',a_,w,round(d,3))
    # Circuit continuity: consecutive air runs share end points.
    meets(PIPES['LP_discharge'][0][0][-1],(g['XI']-g['RI'],PIPES['LP_discharge'][0][0][-1][1],g['ZI']),.001,'LP discharge at intercooler')
    meets(PIPES['Separator_to_receiver'][0][0][-1],(g['XR'],.70,g['ZR']-g['RR']),.001,'separator at receiver')
    meets(PIPES['AC_to_separator'][0][0][-1],(g['XS']-.14,.92,g['ZS']),.001,'aftercooler at separator')
    # Stage thermodynamics (n = 1.35) and rating.
    p1=1.013; p2=8.01; pi_=math.sqrt(p2/p1); t1=293.0; n_=1.35
    t2=t1*pi_**((n_-1)/n_)
    swept=2*math.pi*g['LP'][2]**2*(2*g['R'])*rpm-math.pi*.035**2*(2*g['R'])*rpm
    fad=swept*.84; shaft=fad/2.832*19/100*.7457*100
    elec=shaft/.96/.89; iso=fad/60*101.3*math.log(p2/p1)
    print('COMPRESSOR_G2 %.0f rpm (motor %d, belt %.1f m/s, wrap %.0f deg); swept %.1f m3/min, FAD %.1f m3/min at 7.0 bar g; interstage %.2f bar g, stage discharge %.0f C; shaft %.0f kW, electrical %.0f kW, %.2f kW per m3/min; isothermal efficiency %.0f%%; air/water min gap %.3f m'%(
        rpm,g['MOTOR_RPM'],belt_speed,wrap,swept,fad,pi_*p1-p1,t2-273.15,shaft,elec,elec/fad,100*iso/elec,worst))
    clear(b,[('Flywheel_pulley_rim','Frame_sole'),('Flywheel_pulley_rim','Crank_cheek'),('Motor_frame','Junction_box'),('Crane_hook','HP_cylinder'),('Intake_filter','Crane_column'),
             ('Receiver','Separator'),('Receiver','Aftercooler'),('Intercooler','LP_cylinder'),('Intercooler','HP_cylinder'),('Stop_valve_body','Receiver')],.02)

def compressor_g2(b):
    PIPES.clear()
    g2_electrics(b); g2_motor_and_belt(b); pin,cross=g2_frame_and_cylinders(b); out=g2_air(b); g2_water(b); g2_accents(b)
    bpy.context.view_layer.update(); check_g2(b,pin,cross,out)
    drop(b,medium=('Jacket_boss','Stop_valve_handwheel','Reducing_valve_handwheel','Supply_valve_handwheel','Unloader_pilot','Oil_feed','Line_gauge',
                   'Receiver_gauge_needle','Manhole_yoke','Drain_cock','IC_relief_lever','Safety_valve_lever','Intercooler_leg','Separator_leg','Header_stand',
                   'Dock_mouth','Bearing_oil_cup','Guide_window','Tension_screw','Frame_rib','Junction_lid','Cable_gland','Ammeter'),
         far_=('Cable_tail','Jacket_','IC_water','AC_water','IC_drain','Separator_drain','Receiver_drain','Unloader','Belt_guard','Hoist_chain','Chain_block',
               'Trolley','Jib_tie','Filter_post','Discharge_post','Lubricator','Starter_handle','Motor_foot','Slide_rail','Rod_big_end','Terminal_box',
               'Receiver_nozzle_in','AC_nozzle','IC_air_in','IC_air_out','Safety_valve','Reducing_spring_case','Receiver_gauge','Crank_web','Crank_pin',
               'Stop_valve_bonnet','Reducing_valve_bonnet','Supply_valve','Manhole','Intercooler_base','Aftercooler_saddle','End_bell','IC_relief',
               'Transition_cone','Line_gauge_tap','Tandem_lantern','Extinguisher','Fire_post','Porcelain'))
    report_tris(b)

# ================================================================ G3: integrally geared three-stage centrifugal (TL4)
G3=dict(YA=1.05,MOTOR_RPM=1485,BULL_PD=1.43,
        PINION={'A':(1.55,-.551,.058),'B':(1.55,.541,.044)},            # y, z, pitch diameter
        STAGE={'S1':dict(x=-1.55,p='A',R0=.22,R1=.32,r0=.05,r1=.11,D=.20,face=-1),
               'S2':dict(x=-.47,p='A',R0=.18,R1=.26,r0=.04,r1=.09,D=.19,face=1),
               'S3':dict(x=-.47,p='B',R0=.15,R1=.21,r0=.035,r1=.075,D=.145,face=1)},
        COOLERS={'IC1':.20,'IC2':.95,'AC':1.70},ZC=1.90,RC=.26,XRV=3.05,ZRV=-1.75,RRV=.50)

def volute(b,name,c,R0,R1,r0,r1,leg):
    """Spiral volute in the plane x = c.x; discharge leg rises tangentially from the north side."""
    c=Vector(c); steps=lod_pick(b,16,10,6); t1=1.5*math.pi; t0=t1-math.tau*.92; path=[]; radii=[]
    for k in range(steps+1):
        f=k/steps; t=t0+(t1-t0)*f; R=R0+(R1-R0)*f
        path.append((c.x,c.y+R*math.cos(t),c.z+R*math.sin(t))); radii.append(r0+(r1-r0)*f)
    end=Vector(path[-1])+Vector((0,leg,0)); path.append(tuple(end)); radii.append(r1)
    vtube(b,name,path,radii,lod_pick(b,10,8,6),blue)
    b.cyl(name+'_casing',tuple(c),R0+r0*.4,2*r1*.9,blue,axis='x',n=lod_pick(b,20,12,8))
    b.cyl(name+'_outlet_flange',tuple(end-Vector((0,.02,0))),r1+.035,.04,iron,n=lod_pick(b,12,10,6))
    return end

def g3_skid_motor(b):
    g=G3; y=g['YA']
    box(b,'Plinth',-3.65,.95,0,.15,-1.30,1.30,concrete,bevel=.02 if near(b) else 0)
    for z in (-.90,.90): box(b,'Skid_rail',-3.60,-.40,.15,.35,z-.10,z+.10,blue)
    for x in (-3.50,-2.10,-1.00): box(b,'Skid_cross',x-.08,x+.08,.15,.33,-.80,.80,blue)
    # 330 kW 4-pole motor: ribbed frame, fan cowl, feet, terminal box.
    revolve(b,'Motor_frame',(-3.40,y,0),'x',[(0,.40),(.06,.50),(1.34,.50),(1.40,.40)],blue,lod_pick(b,24,16,10))
    revolve(b,'Fan_cowl',(-3.64,y,0),'x',[(0,.34),(.04,.44),(.24,.46)],blue,lod_pick(b,20,14,10))
    if not far(b):
        b.cyl('Cowl_grille',(-3.645,y,0),.30,.01,iron,axis='x',n=lod_pick(b,16,10,8))
        for i in range(lod_pick(b,9,5,0)):
            t=math.pi*(.12+.76*i/max(1,lod_pick(b,8,4,1)))
            b.box('Cooling_rib',(-2.70,y+.515*math.sin(t),.515*math.cos(t)),(1.24,.04,.04),blue,bevel=0)
    for x in (-3.20,-2.20):
        for z in (-.40,.40): box(b,'Motor_foot',x-.12,x+.12,.35,.62,z-.10,z+.10,blue)
    box(b,'Motor_terminal_box',-2.90,-2.55,.90,1.30,.50,.74,blue)
    b.cyl('Motor_shaft',(-1.98,y,0),.07,.12,iron,axis='x',n=10)
    # Coupling guard: safety yellow with hazard stripes.
    b.cyl('Coupling_guard',(-1.87,y,0),.26,.22,safety_yellow,axis='x',n=lod_pick(b,16,12,8))
    hazard_band(b,'Guard_stripes',(-1.87,y,0),'x',.265,.14,4)
    box(b,'Guard_foot',-1.95,-1.79,.35,.80,-.20,.20,safety_yellow)

def g3_gearbox_stages(b):
    g=G3; y=g['YA']; ends={}
    box(b,'Gearbox_lower',-1.40,-.60,.35,y,-.85,.85,blue,bevel=.02 if near(b) else 0)
    hat=[(y,-.85),(y,.85),(1.70,.85),(1.95,.55),(1.95,-.55),(1.70,-.85)]
    prism(b,'Gearbox_cover',[(-1.40,yy,zz) for yy,zz in hat],(.80,0,0),blue)
    box(b,'Split_flange',-1.44,-.56,y-.03,y+.03,-.89,.89,blue)
    if not far(b):
        box(b,'Inspection_cover',-1.20,-.80,1.95,1.99,-.35,.35,blue)
        b.cyl('Breather',(-1.00,2.05,.20),.04,.12,iron,n=8)
        b.cyl('Bull_bearing_cover',(-.58,y,0),.22,.05,blue,axis='x',n=lod_pick(b,16,10,8))
    for tag,st in g['STAGE'].items():
        py,pz,_=g['PINION'][st['p']]
        face_x=-1.40 if st['face']<0 else -.60
        c=(st['x'],py,pz)
        b.cyl(tag+'_bearing_housing',((face_x+st['x'])/2,py,pz),st['R0']*.55,abs(face_x-st['x']),blue,axis='x',n=lod_pick(b,14,10,8))
        ends[tag]=volute(b,tag+'_volute',c,st['R0'],st['R1'],st['r0'],st['r1'],.35 if tag=='S3' else .30)
        eye_len=.12; ex=st['x']+st['face']*(st['r1']*.9+eye_len/2)
        b.cyl(tag+'_eye',(ex,py,pz),st['R0']*.62,eye_len,blue,axis='x',n=lod_pick(b,14,10,8))
    # Stage 1 inlet: inlet guide vane housing, actuator, elbow up into the filter house.
    s1=g['STAGE']['S1']; py,pz,_=g['PINION']['A']
    b.cyl('IGV_housing',(-1.80,py,pz),.19,.10,blue,axis='x',n=lod_pick(b,16,12,8))
    box(b,'IGV_actuator',-1.86,-1.74,py+.19,py+.36,pz-.10,pz+.10,blue)
    if not far(b): b.beam('IGV_linkage',(-1.80,py+.36,pz+.06),(-1.80,py+.10,pz+.20),.02,iron)
    rpipe(b,'Inlet_duct',[(-1.85,py,pz),(-1.97,py,pz),(-1.97,2.60,pz)],.17,blue)
    # Lube-oil console on the aisle side: tank, pump set, duplex filters, water-cooled oil cooler.
    box(b,'Lube_console',-1.55,-.45,.15,.85,1.25,2.15,blue,bevel=.015 if near(b) else 0)
    b.cyl('Oil_pump_motor',(-1.25,.98,1.50),.10,.26,blue,axis='x',n=lod_pick(b,12,8,6))
    for dz in (-.12,.12): b.cyl('Oil_filter',(-.65,1.05,1.55+dz),.07,.40,blue,n=lod_pick(b,10,8,6))
    b.cyl('Oil_cooler',(-1.00,1.05,2.03),.10,.80,blue,axis='x',n=lod_pick(b,12,8,6))
    if not far(b):
        small(b,'Oil_supply',[(-.90,.85,1.25),(-.90,1.20,1.25),(-.90,1.20,.85)],.025)
        small(b,'Oil_drain',[(-1.15,.42,.85),(-1.15,.42,1.25)],.03)
    return ends

def g3_filter_house(b):
    g=G3
    box(b,'Filter_house',-3.35,-1.75,2.60,3.60,-1.05,.70,blue,bevel=.02 if near(b) else 0)
    box(b,'Filter_hopper',-2.15,-1.79,2.45,2.60,-.75,-.35,blue)
    # Weather hood with louvres on the north face.
    obox(b,'Weather_hood',(-2.55,3.40,-1.22),(1,0,0),(0,-.45,-1.0),(1.60,.42,.04),blue)
    for dx in (-.78,.78): box(b,'Hood_cheek',-2.55+dx-.02,-2.55+dx+.02,2.95,3.62,-1.30,-1.05,blue)
    if not far(b):
        for i in range(lod_pick(b,5,3,0)):
            yy=2.72+i*.14; obox(b,'Louvre',(-2.55,yy,-1.10),(1,0,0),(0,-.5,-1),(1.50,.10,.012),iron)
        for dz in (-.40,.30): box(b,'Filter_door',-3.37,-3.35,2.70,3.50,dz-.30,dz+.30,iron)
    for x in (-3.30,-1.85):
        for z in (-.95,.62): column(b,'Filter_leg',x,z,.35 if abs(z)<.95 else .15,2.60,size=.12,m=blue,base=False)
    # Differential-pressure gauge for the filter elements.
    gauge(b,'Filter_dp_gauge',(-3.42,2.95,.40),'-x',.08,.06)

def g3_air(b,ends):
    g=G3; zc=g['ZC']; rc=g['RC']; xs=g['COOLERS']
    for tag,x in xs.items():
        vessel(b,tag,(x,.55,zc),'y',rc,1.50,blue,lod_pick(b,18,12,8),steps=lod_pick(b,3,2,1))
        for i in range(3):
            t=i*math.tau/3+.5; box(b,tag+'_leg',x+.20*math.cos(t)-.04,x+.20*math.cos(t)+.04,.10,.50,zc+.20*math.sin(t)-.04,zc+.20*math.sin(t)+.04,iron)
        b.cyl(tag+'_air_in',(x,2.24,zc),.10,.10,iron,n=lod_pick(b,12,8,6))
        b.cyl(tag+'_air_out',(x,.80,zc-rc-.03),.09,.06,iron,axis='z',n=lod_pick(b,12,8,6))
        if not far(b):
            b.cyl(tag+'_flange_ring',(x,.60,zc),rc+.03,.05,iron,n=lod_pick(b,16,10,8))
            small(b,tag+'_drain',[(x,.40,zc),(x,.14,zc),(x,.14,zc-.45)],.018)
    box(b,'Cooler_pad',-.15,2.05,0,.10,1.55,2.25,concrete)
    s1,s2,s3=ends['S1'],ends['S2'],ends['S3']
    runs={'S1_to_IC1':([tuple(s1),(s1.x,2.45,s1.z),(s1.x,2.45,zc),(xs['IC1'],2.45,zc),(xs['IC1'],2.30,zc)],.11),
          'S2_to_IC2':([tuple(s2),(s2.x,2.75,s2.z),(s2.x,2.75,1.70),(xs['IC2'],2.75,1.70),(xs['IC2'],2.75,zc),(xs['IC2'],2.30,zc)],.09),
          'S3_to_AC':([tuple(s3),(s3.x,2.45,s3.z),(xs['AC'],2.45,s3.z),(xs['AC'],2.45,zc),(xs['AC'],2.30,zc)],.075),
          'IC1_to_S2':([(xs['IC1'],.80,zc-rc-.06),(xs['IC1'],.80,-.551),(xs['IC1'],1.55,-.551),(-.30,1.55,-.551)],.12),
          'IC2_to_S3':([(xs['IC2'],.80,zc-rc-.06),(xs['IC2'],.80,.541),(xs['IC2'],1.55,.541),(-.32,1.55,.541)],.10)}
    for name,(pts,r) in runs.items(): rpipe(b,name,pts,r,blue)
    # Aftercooler outlet: blow-off tee, check valve, red receiver, isolating and reducing valves, collar.
    xrv,zrv,rrv=g['XRV'],g['ZRV'],g['RRV']
    rpipe(b,'AC_outlet',[(xs['AC'],.80,zc-rc-.06),(xs['AC'],.80,1.30),(2.30,.80,1.30),(2.30,.80,zrv),(xrv-rrv-.06,.80,zrv)],.075,blue)
    rpipe(b,'Blowoff_branch',[(2.30,.80,.60),(2.30,2.00,.60),(2.64,2.00,.60)],.06,blue)
    b.cyl('Blowoff_tee',(2.30,.80,.60),.10,.24,blue,n=lod_pick(b,12,8,6))
    b.cyl('Blowoff_valve',(2.30,1.40,.60),.11,.22,blue,n=lod_pick(b,12,8,6))
    box(b,'Blowoff_actuator',2.18,2.42,1.55,1.80,.48,.72,blue)
    revolve(b,'Silencer',(2.90,1.40,.60),'y',[(0,.10),(.12,.26),(2.40,.26),(2.55,.14),(2.62,.14)],blue,lod_pick(b,16,12,8))
    for dx,dz in ((-.18,-.18),(.18,-.18),(-.18,.18),(.18,.18)): box(b,'Silencer_leg',2.90+dx-.03,2.90+dx+.03,0,1.50,.60+dz-.03,.60+dz+.03,iron)
    b.cyl('Silencer_cap',(2.90,4.15,.60),.24,.03,blue,n=lod_pick(b,12,8,6))
    for dx in (-.12,.12): b.beam('Silencer_cap_stay',(2.90+dx,4.02,.60),(2.90+dx,4.14,.60),.03,iron)
    box(b,'Check_valve',2.20,2.40,.68,.95,-.60,-.30,blue)
    if not far(b): b.beam('Check_valve_arm',(2.40,.92,-.45),(2.52,.80,-.38),.03,iron)
    vessel(b,'Receiver',(xrv,.55,zrv),'y',rrv,2.70,signal_red,lod_pick(b,20,14,10))
    for i in range(4):
        t=i*math.tau/4+math.pi/4; box(b,'Receiver_leg',xrv+.40*math.cos(t)-.05,xrv+.40*math.cos(t)+.05,0,.55,zrv+.40*math.sin(t)-.05,zrv+.40*math.sin(t)+.05,iron)
    b.cyl('Receiver_safety_valve',(xrv+.18,3.58,zrv),.05,.24,iron,n=lod_pick(b,10,8,6))
    gauge(b,'Receiver_gauge',(xrv-rrv-.13,1.55,zrv),'-x',.10,.12)
    b.cyl('Receiver_auto_drain',(xrv,.25,zrv),.08,.12,iron,n=lod_pick(b,10,8,6))
    rpipe(b,'Receiver_outlet',[(xrv,1.05,zrv+rrv),(xrv,1.05,0),(3.52,1.05,0)],.075,blue)
    lean_valve(b,'Isolating_valve',(xrv,1.05,-.80),'z',.06,'y',.24,.13)
    lean_valve(b,'Reducing_valve',(xrv,1.05,-.35),'z',.06,'y',.30,.10)
    ring_c=[(3.52,H+.075*math.sin(i*math.tau/16),.075*math.cos(i*math.tau/16)) for i in range(16)]
    def rect_pt(i,hx,hy):
        t=i*math.tau/16; c_,s_=math.cos(t),math.sin(t); k=1/max(abs(c_)/hx,abs(s_)/hy); return (3.605,H+s_*k,c_*k)
    loft(b,'Transition_cone',[ring_c,[rect_pt(i,.40,.30) for i in range(16)]],blue,True,False)
    edge_collar(b,'Air_collar',iron,inner=.40)
    column(b,'Outlet_post',3.30,.0,0,.97,size=.08,m=iron,base=False)
    # Air identification bands (ISO 14726 light blue) on the visible runs.
    if not far(b):
        for c_,axis_,r in [((-1.55,2.45,.60),'z',.11),((.60,2.75,1.70),'x',.09),((.80,2.45,.541),'x',.075),((2.30,.80,-.10),'z',.075),((xrv,1.05,-.60+.35),'z',.075),((.20,.80,.40),'z',.12),((.95,.80,1.10),'z',.10)]:
            b.cyl('Air_band',c_,r+.012,.12,air_band,axis=axis_,n=lod_pick(b,12,8,6))
    return runs

def g3_water(b):
    g=G3; zc=g['ZC']; rc=g['RC']
    for x in (.84,1.16):
        b.cyl('Coolant_dock',(x,.65,2.91),.105,.18,iron,axis='z',n=lod_pick(b,16,10,6))
        if not far(b): b.cyl('Dock_mouth',(x,.65,2.995),.07,.012,dark,axis='z',n=lod_pick(b,12,8,6))
    box(b,'Dock_support',.64,1.36,0,.50,2.74,2.90,concrete)
    small(b,'Supply_header',[(-1.30,.25,2.40),(1.85,.25,2.40)],.05)
    small(b,'Return_header',[(-1.30,.45,2.55),(1.85,.45,2.55)],.05)
    small(b,'Supply',[(.84,.65,2.82),(.84,.65,2.68),(.84,.25,2.68),(.84,.25,2.40)],.05)
    small(b,'Return',[(1.16,.45,2.55),(1.16,.65,2.55),(1.16,.65,2.82)],.05)
    lean_valve(b,'Supply_valve',(.84,.65,2.76),'z',.05,'y',.30,.11)
    for tag,x in g['COOLERS'].items():
        small(b,tag+'_water_in',[(x-.07,.25,2.40),(x-.07,.70,2.40),(x-.07,.70,zc+rc-.02)],.035)
        small(b,tag+'_water_out',[(x+.07,1.90,zc+rc-.02),(x+.07,1.90,2.55),(x+.07,.45,2.55)],.035)
    small(b,'Oil_cooler_water_in',[(-.75,.25,2.40),(-.75,1.00,2.40),(-.75,1.00,2.12)],.03)
    small(b,'Oil_cooler_water_out',[(-1.25,1.10,2.12),(-1.25,1.10,2.55),(-1.25,.45,2.55)],.03)
    for x in (-1.10,.55,1.50): box(b,'Header_stand',x-.04,x+.04,0,.20,2.36,2.60,iron)

def g3_electrics(b):
    # Yellow incoming isolator on the port edge, cable tray with black/yellow-tracer cable, control panel, stack light.
    box(b,'Isolator',-3.98,-3.70,.75,1.45,-.35,.35,safety_yellow,bevel=.015 if near(b) else 0)
    box(b,'Isolator_post',-3.88,-3.80,0,.75,-.04,.04,iron)
    b.beam('Isolator_handle',(-3.66,1.20,.20),(-3.60,1.36,.20),.04,iron)
    for z in (-.20,0,.20): b.cyl('Cable_tail',(-3.99,H,z),.03,.02,cable_black,axis='x',n=6)
    tray=[(-3.84,.35,.40),(-3.84,.35,1.25),(-2.72,.35,1.25)]
    tray2=[(-3.84,.35,1.25),(-3.84,.35,2.30),(-3.35,.35,2.30)]
    for pts in (tray,tray2):
        for p_,q_ in zip(pts,pts[1:]):
            x0,x1=sorted((p_[0],q_[0])); z0,z1=sorted((p_[2],q_[2]))
            box(b,'Cable_tray',x0-.11,x1+.11,.31,.33,z0-.11,z1+.11,iron)
            if not far(b):
                for sgn in (-1,1):
                    if x1-x0>.01: box(b,'Tray_side',x0-.11,x1+.11,.33,.39,(z0+z1)/2+sgn*.10-.01,(z0+z1)/2+sgn*.10+.01,iron)
                    else: box(b,'Tray_side',(x0+x1)/2+sgn*.10-.01,(x0+x1)/2+sgn*.10+.01,.33,.39,z0-.11,z1+.11,iron)
        for p_ in pts[1:]: column(b,'Tray_stand',p_[0],p_[2],0,.31,size=.06,m=iron,base=False)
    striped_cable(b,'Motor_cable',[(-3.84,.75,.10),(-3.84,.40,.40),(-3.84,.40,1.25),(-2.72,.40,1.25),(-2.72,.40,.90),(-2.72,.90,.62)],.035)
    striped_cable(b,'Panel_cable',[(-3.78,.40,1.35),(-3.78,.40,2.30),(-3.35,.40,2.30),(-3.10,.40,2.35),(-3.10,.60,2.35)],.025)
    box(b,'Control_panel',-3.35,-2.55,.15,1.95,2.25,2.60,blue,bevel=.015 if near(b) else 0)
    box(b,'Panel_plinth',-3.40,-2.50,0,.15,2.20,2.65,concrete)
    box(b,'Pushbutton_station',-3.10,-2.80,1.10,1.50,2.60,2.68,safety_yellow)
    if not far(b):
        for i,dx in enumerate((-.08,0,.08)): b.cyl('Pushbutton',(-2.95+dx,1.30,2.69),.025,.02,(beacon_green,signal_red,beacon_amber)[i],axis='z',n=8)
        gauge(b,'Discharge_gauge',(-2.72,1.55,2.62),'z',.07,.03)
    stack_light(b,'Stack_light',(-2.75,1.95,2.42),lamps=('green','amber'))
    # Walkway barrier between the aisle and the coupling.
    handrail(b,'Barrier',[(-3.30,1.12),(-1.60,1.12)],0,1.05,safety_yellow,post_spacing=1.7)

def check_g3(b,ends,runs):
    g=G3; y=g['YA']
    # Drive train: motor, coupling and bull gear share one axis; pinion centre distances and speeds.
    for part in ('Motor_frame','Coupling_guard','Bull_bearing_cover' if near(b) else 'Motor_frame'):
        (a0,a1)=obb(members(b,part)[0]); assert abs((a0[1]+a1[1])/2-y)<.01 and abs((a0[2]+a1[2])/2)<.01,('axis',part)
    speeds={}
    for key,(py,pz,pd) in g['PINION'].items():
        cd=math.hypot(py-y,pz); assert abs(cd-(g['BULL_PD']+pd)/2)<.003,('pinion centre distance',key,cd)
        speeds[key]=g['MOTOR_RPM']*g['BULL_PD']/pd
    plv=g['BULL_PD']/2*g['MOTOR_RPM']*math.tau/60; assert plv<=150,('bull gear pitch-line speed',plv)
    # Stages: pressure ratio, head coefficient, tip speed; intercooling to 35 C.
    ratio=(8.5)**(1/3); k=1.4; eta=.80; mdot=60/60*1.20; cp=1005.0; work=0; temps=[]
    for i,(tag,st) in enumerate(g['STAGE'].items()):
        t_in=293.0 if i==0 else 308.0; dh=cp*t_in*(ratio**((k-1)/k)-1)/eta
        u=math.pi*st['D']*speeds[st['p']]/60; mu=dh/u**2
        assert u<=450 and .50<=mu<=.70,('stage',tag,round(u),round(mu,3))
        work+=mdot*dh; temps.append((tag,round(t_in+dh/cp-273.15),round(u),round(mu,2)))
    shaft=work*1.035/1000; elec=shaft/.955; iso=1.0*101.3*math.log(8.5); fad=60.0
    # Air path: every run starts at a volute outlet or cooler nozzle and ends at the next one.
    meets(runs['S1_to_IC1'][0][0],ends['S1'],.001,'S1'); meets(runs['S2_to_IC2'][0][0],ends['S2'],.001,'S2'); meets(runs['S3_to_AC'][0][0],ends['S3'],.001,'S3')
    for run,cooler in (('S1_to_IC1','IC1'),('S2_to_IC2','IC2'),('S3_to_AC','AC')):
        meets(runs[run][0][-1],(g['COOLERS'][cooler],2.30,g['ZC']),.001,run)
    for run,tag in (('IC1_to_S2','S2'),('IC2_to_S3','S3')):
        st=g['STAGE'][tag]; eye_end=st['x']+st['face']*(st['r1']*.9+.12)
        assert abs(runs[run][0][-1][0]-eye_end)<.03,('inlet run to eye',run,runs[run][0][-1][0],eye_end)
    # Air and water runs keep apart.
    def samples(pts,step=.05):
        res=[]
        for p_,q_ in zip(pts,pts[1:]):
            n=max(1,int((Vector(q_)-Vector(p_)).length/step)); res+=[Vector(p_).lerp(Vector(q_),t/n) for t in range(n+1)]
        return res
    worst=9
    air=[k for k in PIPES if k in runs or k in ('AC_outlet','Blowoff_branch','Receiver_outlet','Inlet_duct')]
    water=[k for k in PIPES if 'water' in k or k in ('Supply_header','Return_header','Supply','Return')]
    for a_ in air:
        for pa,ra in PIPES[a_]:
            sa=samples(pa)
            for w in water:
                for pw,rw in PIPES[w]:
                    d=min((p_-q_).length for p_ in sa for q_ in samples(pw))-ra-rw; worst=min(worst,d)
                    assert d>=.02,('air/water pipes touch',a_,w,round(d,3))
    # Air runs do not cross each other.
    names=list(runs)+['AC_outlet','Blowoff_branch','Receiver_outlet']
    for i,a_ in enumerate(names):
        for c_ in names[i+1:]:
            pa,ra=PIPES[a_][0]; pc,rcc=PIPES[c_][0]
            if (a_,c_)==('AC_outlet','Blowoff_branch'): continue
            d=min((p_-q_).length for p_ in samples(pa) for q_ in samples(pc))-ra-rcc
            assert d>=.02 or (a_,c_)==('AC_outlet','Receiver_outlet'),('air runs touch',a_,c_,round(d,3))
    clear(b,[('Coupling_guard','S1_volute'),('Coupling_guard','Inlet_duct'),('Motor_frame','Inlet_duct'),('Filter_leg','Motor_frame'),('Filter_leg','Coupling_guard'),
             ('S2_volute','S3_volute'),('S1_to_IC1','Filter_house'),('Receiver','Silencer'),('Lube_console','IC1'),('Control_panel','Lube_console'),
             ('Filter_leg','S1_volute'),('Motor_terminal_box','Filter_leg'),('Silencer','AC'),('Receiver','Check_valve')],.02)
    print('COMPRESSOR_G3 bull %.0f rpm PD %.2f m (pitch-line %.0f m/s); pinions A %.0f rpm, B %.0f rpm; stage ratio %.3f x3 = 8.5; stages %s; shaft %.0f kW, electrical %.0f kW, FAD %.0f m3/min at 7.5 bar g, %.2f kW per m3/min; isothermal efficiency %.0f%%; air/water min gap %.3f m'%(
        g['MOTOR_RPM'],g['BULL_PD'],plv,speeds['A'],speeds['B'],ratio,temps,shaft,elec,fad,elec/fad,100*iso/elec,worst))

def compressor_g3(b):
    PIPES.clear()
    g3_skid_motor(b); ends=g3_gearbox_stages(b); g3_filter_house(b); runs=g3_air(b,ends); g3_water(b); g3_electrics(b)
    bpy.context.view_layer.update(); check_g3(b,ends,runs)
    drop(b,medium=('Supply_valve_handwheel','Isolating_valve_handwheel','Reducing_valve_handwheel','Receiver_gauge_needle','Filter_dp_gauge','Tray_side',
                   'Dock_mouth','Breather','Check_valve_arm','Silencer_cap_stay','Isolator_handle','IGV_linkage','Pushbutton','Discharge_gauge'),
         far_=('Oil_','IC1_water','IC2_water','AC_water','Oil_cooler_water','Header_stand','Tray_stand','Cable_tail','Receiver_gauge','Receiver_auto_drain',
               'Blowoff_actuator','Motor_foot','Cowl_grille','Split_flange','Guard_foot','IGV_actuator','Filter_hopper','Hood_cheek','Filter_door',
               'Silencer_leg','Receiver_leg','Outlet_post','Pushbutton_station','Isolating_valve','Reducing_valve','Supply_valve','Panel_plinth','Skid_cross'))
    report_tris(b)

BUILD={'compressor_g1':compressor_g1,'compressor_g2':compressor_g2,'compressor_g3':compressor_g3}
MARKERS={'compressor_g1':{'Beam_pivot':(G1['XC'],G1['YP'],0),'Equalizing_float':((G1['XBOX0']+G1['XBOX1'])/2,G1['YFLOAT'],0)},
         'compressor_g2':{'Stop_valve_wheel':(3.62,1.42,G2['ZR']),'Starter_handle':(-3.55,1.62,1.16),'Supply_valve_wheel':(.84,.98,2.60)},
         'compressor_g3':{'Stack_light':(-2.75,2.20,2.42),'Isolator_handle':(-3.60,1.36,.20),'Blowoff_silencer_top':(2.90,4.17,.60)}}
export_candidate(BUILD[SPEC['id']],{**port_markers(),**MARKERS[SPEC['id']]})
