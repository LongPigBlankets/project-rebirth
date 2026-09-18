"""Compressor ladder candidate builder (see .asset-image/batches/modules-1/BRIEF.md). One asset per run.

G1 (TL2): shaft-driven double-acting cast-iron blowing cylinder under a beam on a brick bob wall, spur
          reduction gear, iron valve boxes, cast-iron receiver and blast main.
G2 (TL3): belt-driven straight-line two-stage water-jacketed air compressor with intercooler, aftercooler,
          separator and receiver.
G3 (TL4): three-stage integrally geared centrifugal package with intercoolers, filter house, blow-off
          silencer, lube console and red receiver (black iron and stainless; mustard on base frame and end covers).
G4 (TL5): large four-stage integrally geared centrifugal (bull-gear case, horizontal intercoolers, blow-off silencer, HMI).
Designs: .asset-image/batches/modules-1/compressor_g1|g2|g3|g4/design.md. Godot metres (X east, Y up, Z south).
All three are static models; the mechanism relations are asserted analytically in check_*().
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

H=1.05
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
    mats=sorted({m.name for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith('Internal_') for m in ob.data.materials})
    print('TRIS',b.lod,sum(cost.values()),len(mats),mats,sorted(cost.items(),key=lambda kv:-kv[1])[:top])

def recolor(b,prefixes,m,only=None):
    """Reassign the material of parts by name prefix (optionally only those currently using `only`)."""
    for ob in b.col.objects:
        if ob.type!='MESH' or not ob.name.split('.')[0].startswith(tuple(prefixes)): continue
        for i,mm in enumerate(ob.data.materials):
            if only is None or mm==only: ob.data.materials[i]=m

def pipe_outlet(b,name,r,m=None,bolts=8):
    """Round flanged compressed-air outlet on the east edge at the air port: flange face on x = HALF_X."""
    m=m or iron; t=.05
    b.cyl(name+'_flange',(HALF_X-t/2,H,0),r*1.9,t,m,axis='x',n=lod_pick(b,20,14,10))
    b.cyl(name+'_mating_flange',(HALF_X-t-.03,H,0),r*1.9,.06,m,axis='x',n=lod_pick(b,20,14,10))
    b.cyl(name+'_bore',(HALF_X-.004,H,0),r*.80,.008,dark,axis='x',n=lod_pick(b,16,10,8))
    if near(b): bolt_circle(b,name+'_bolt',(HALF_X-t-.02,H,0),'x',r*1.55,bolts,max(.014,r*.14),.13,m)

def edge_collar(b,name,m=None,inner=.40):
    """Standard air-class duct collar (0.90 x 0.70) on the east edge, as the furnace and chamber inlets."""
    b.duct(name,(HALF_X,0),(1,0),inner,height=H,width=.90,depth=.70,m=m or iron)

# Connection rule (owner 2026-09-17): electricity is never a visible connection. Supply boxes and cabinets stand
# inboard, fed from below; any cable trench cover stops short of the footprint edge.
EDGE_BOX=.60; EDGE_CABLE=.25
def trench_cover(b,name,x0,x1,z0,z1,y=0.0,m=None):
    """Flush chequer-plate cover over a floor cable trench (the supply arrives underground)."""
    assert min(x0+HALF_X,HALF_X-x1,z0+HALF_Z,HALF_Z-z1)>=EDGE_CABLE,('trench cover reaches the edge',name)
    return box(b,name,x0,x1,y,y+.02,z0,z1,m or iron)
def check_electrics_inboard(b,boxes,cables):
    """Assert no electrical box within EDGE_BOX of the west (electricity_in) edge, and no electrical box, cable, tray or
    trench within EDGE_CABLE of any footprint edge."""
    for prefixes,west in ((boxes,EDGE_BOX),(cables,EDGE_CABLE)):
        for ob in b.col.objects:
            if ob.type!='MESH' or not ob.name.split('.')[0].startswith(tuple(prefixes)): continue
            (a0,a1)=obb(ob); d=min(HALF_X-a1[0],a0[2]+HALF_Z,HALF_Z-a1[2])
            assert a0[0]+HALF_X>=west-.001,('electrical part too near the west edge',ob.name,round(a0[0]+HALF_X,3),west)
            assert d>=EDGE_CABLE-.001,('electrical part too near an edge',ob.name,round(d,3))

# ================================================================ G1: shaft-driven cast-iron blowing engine (TL2)
G1=dict(XG=-2.40,NP=10,NW=50,RP=.19,XC=-.90,RHO=.4275,YP=4.00,AC=1.20,BORE=.45,STROKE=.90,LINK=1.45,
        YBASE=.35,XR0=.75,XR1=2.95,YR=1.05,RR=.55,PHI0=.35)
G1['RWH']=G1['RP']*G1['NW']/G1['NP']; G1['CD']=G1['RP']+G1['RWH']; G1['ZK']=-G1['CD']; G1['AR']=G1['CD']
G1['LR']=math.hypot(G1['YP']-H,G1['RHO'])
G1['BMAX']=math.asin(G1['RHO']/G1['AR'])   # beam half-swing; cylinder stroke = 2 AC sin(BMAX)
G1['ZCYL']=G1['AC']*(1+math.cos(G1['BMAX']))/2
enamel=paint('BlackEnamel',(.018,.02,.022),.30,.25)

def g1_beta(phi):
    g=G1; qy=H+g['RHO']*math.sin(phi); qz=g['ZK']+g['RHO']*math.cos(phi)
    f=lambda bt: math.hypot(g['YP']+g['AR']*math.sin(bt)-qy,-g['AR']*math.cos(bt)-qz)-g['LR']
    lo,hi=-.8,.8; assert f(lo)*f(hi)<0,('beam unsolvable',phi)
    for _ in range(60):
        mid=(lo+hi)/2
        if f(lo)*f(mid)<=0: hi=mid
        else: lo=mid
    return (lo+hi)/2
def g1_ends(beta):
    g=G1
    north=Vector((g['XC'],g['YP']+g['AR']*math.sin(beta),-g['AR']*math.cos(beta)))
    south=Vector((g['XC'],g['YP']-g['AC']*math.sin(beta),g['AC']*math.cos(beta)))
    return north,south
def g1_crosshead(beta):
    g=G1; _,end=g1_ends(beta); dz=end.z-g['ZCYL']
    return end.y-math.sqrt(g['LINK']**2-dz*dz),math.degrees(math.asin(abs(dz)/g['LINK']))
_CROSS=[g1_crosshead(g1_beta(i*math.tau/72))[0] for i in range(72)]
G1['XHEAD_MID']=(max(_CROSS)+min(_CROSS))/2
G1['TIE']=max(_CROSS)+.10+.03                                              # guide ties just above the crosshead's top dead centre
G1['BARREL']=(G1['YBASE']+.20,G1['YBASE']+.20+G1['STROKE']+.25)          # bore length = stroke + piston + clearances
G1['ROD']=G1['XHEAD_MID']-(G1['BARREL'][0]+G1['BARREL'][1])/2               # crosshead pin to piston centre

def g1_base(b):
    g=G1; yb=g['YBASE']
    # Brick engine bed with a gear pit for the spur wheel; stone coping.
    for x0,x1,z0,z1 in ((-3.70,-2.55,-2.35,.40),(-2.25,.25,-2.35,.40),(-2.55,-2.25,-.12,.40),(-3.70,.25,.40,2.05)):
        box(b,'Engine_bed',x0,x1,0,yb,z0,z1,brick,bevel=.012 if near(b) else 0)
    if not far(b):
        for x0,x1,z0,z1 in ((-3.72,.27,2.03,2.07),(.23,.27,-2.37,2.07),(-3.72,.27,-2.37,-2.33)):
            box(b,'Bed_coping',x0,x1,yb-.02,yb+.03,z0,z1,refractory)
    # Bob wall carrying the beam pedestal.
    box(b,'Bob_wall',-1.55,-.25,yb,3.40,-.34,.34,brick,bevel=.015 if near(b) else 0)
    box(b,'Wall_coping',-1.60,-.20,3.40,3.50,-.39,.39,refractory)
    box(b,'Beam_pedestal',g['XC']-.30,g['XC']+.30,3.50,3.60,-.26,.26,enamel)
    for dx in (-.16,.16):
        box(b,'Pedestal_cheek',g['XC']+dx-.05,g['XC']+dx+.05,3.60,g['YP']+.10,-.14,.14,enamel)
        if not far(b): b.cyl('Pedestal_oil_cup',(g['XC']+dx,g['YP']+.16,0),.03,.07,brass,n=8)
    if not far(b): box(b,'Nameplate',-1.20,-.60,2.55,2.85,.34,.355,brass)
    # Bearing piers for the input shaft and countershaft.
    for x,z0,z1 in ((-3.40,-.25,.25),(-2.80,-1.45,.25),(-1.35,-1.45,-.95)):
        box(b,'Bearing_pier',x-.20,x+.20,yb,H-.16,z0,z1,brick,bevel=.012 if near(b) else 0)
        box(b,'Pier_coping',x-.22,x+.22,H-.20,H-.14,z0-.02,z1+.02,refractory)
    for x,z in ((-3.40,0),(-2.80,0),(-2.80,g['ZK']),(-1.35,g['ZK'])):
        box(b,'Plummer_block',x-.10,x+.10,H-.14,H+.02,z-.20,z+.20,iron)
        box(b,'Plummer_cap',x-.09,x+.09,H+.02,H+.14,z-.16,z+.16,iron)
        if not far(b): b.cyl('Bearing_oil_cup',(x,H+.19,z),.03,.08,brass,n=8)

def g1_drive(b):
    g=G1
    b.cyl('Half_coupling',(-3.90,H,0),.21,.20,iron,axis='x',n=lod_pick(b,20,12,8))
    b.cyl('Coupling_hub',(-3.73,H,0),.13,.14,iron,axis='x',n=lod_pick(b,16,10,8))
    if near(b):
        for i in range(6):
            t=i*math.tau/6; b.cyl('Coupling_bolt',(-3.78,H+.16*math.sin(t),.16*math.cos(t)),.024,.06,iron,axis='x',n=6)
    b.cyl('Input_shaft',((-3.66-2.28)/2,H,0),.075,3.66-2.28,iron,axis='x',n=lod_pick(b,12,8,6))
    add=.035
    toothed_ring(b,'Pinion',(g['XG'],H,0),'x',g['RP']-add,g['RP']+add,.07,.20,g['NP'],iron)
    toothed_ring(b,'Spur_wheel_rim',(g['XG'],H,g['ZK']),'x',g['RWH']-add,g['RWH']+add,g['RWH']-.13,.20,g['NW'],iron)
    for i in range(6):
        t=i*math.tau/6+.26
        obox(b,'Spur_wheel_arm',(g['XG'],H+(g['RWH']-.13)/2*math.sin(t),g['ZK']+(g['RWH']-.13)/2*math.cos(t)),(0,math.sin(t),math.cos(t)),(1,0,0),(g['RWH']-.20,.08,.12),iron)
    b.cyl('Spur_wheel_hub',(g['XG'],H,g['ZK']),.17,.26,iron,axis='x',n=lod_pick(b,16,10,8))
    b.cyl('Countershaft',((-2.95-.75)/2,H,g['ZK']),.09,2.95-.75,iron,axis='x',n=lod_pick(b,12,8,6))
    # Overhung crank disc with balance weight and pin (black enamel, gold lining).
    phi=g['PHI0']; pin=Vector((g['XC'],H+g['RHO']*math.sin(phi),g['ZK']+g['RHO']*math.cos(phi)))
    b.cyl('Crank_disc',(g['XC']+.13,H,g['ZK']),.58,.08,enamel,axis='x',n=lod_pick(b,24,16,10))
    if not far(b): annulus(b,'Crank_lining',(g['XC']+.085,H,g['ZK']),'x',.49,.51,.01,brass,n=lod_pick(b,24,16,10))
    b.cyl('Crank_pin',(g['XC']+.03,pin.y,pin.z),.06,.20,iron,axis='x',n=lod_pick(b,12,8,6))
    return pin

def g1_beam(b,pin):
    g=G1; beta=g1_beta(g['PHI0']); north,south=g1_ends(beta); xc=g['XC']
    dirs=Vector((0,-math.sin(beta),math.cos(beta))); up=Vector((0,math.cos(beta),math.sin(beta)))
    piv=Vector((xc,g['YP'],0)); stations=[-1.36+2.72*i/8 for i in range(9)]
    depth=lambda s_: .11+.13*(1-(s_/1.36)**2)
    outline=[piv+dirs*s_+up*depth(s_) for s_ in stations]+[piv+dirs*s_-up*depth(s_) for s_ in reversed(stations)]
    prism(b,'Beam',[tuple(p_-Vector((.05,0,0))) for p_ in outline],(.10,0,0),enamel)
    if not far(b):
        for side in (-1,1):
            for sg in (-1,1):
                line=[piv+dirs*s_+up*sg*(depth(s_)-.05)+Vector((side*.052,0,0)) for s_ in stations[1:-1]]
                lean_tube(b,'Beam_lining',[tuple(p_) for p_ in line],.008,4,brass,caps=False)
    for c in (piv,north,south): b.cyl('Beam_gudgeon',tuple(c),.06,.22,iron,axis='x',n=lod_pick(b,10,8,6))
    # Connecting rod from the crank pin to the north end.
    b.beam('Connecting_rod',tuple(pin),tuple(north),.10,enamel)
    for c in (pin,north): box(b,'Rod_strap',c.x-.07,c.x+.07,c.y-.11,c.y+.11,c.z-.11,c.z+.11,iron)
    # Crosshead in slide bars on an iron guide frame; link to the south end.
    ycross,_=g1_crosshead(beta); zc=g['ZCYL']; top=g['BARREL'][1]+.10
    for dx in (-.30,.30):
        box(b,'Guide_column',xc+dx-.06,xc+dx+.06,top,g['TIE']+.06,zc-.06,zc+.06,enamel)
        if not far(b): box(b,'Column_lining',xc+dx-.062,xc+dx+.062,top+.15,g['TIE']-.10,zc+.061,zc+.066,brass)
    for dz in (-.15,.15): box(b,'Guide_tie',xc-.36,xc+.36,g['TIE'],g['TIE']+.06,zc+dz-.04,zc+dz+.04,enamel)
    for dx in (-.14,.14): box(b,'Slide_bar',xc+dx-.025,xc+dx+.025,top+.10,g['TIE'],zc-.05,zc+.05,iron)
    box(b,'Guide_foot',xc-.38,xc+.38,top-.02,top+.08,zc-.12,zc+.12,enamel)
    cross=Vector((xc,ycross,zc))
    box(b,'Crosshead',xc-.115,xc+.115,ycross-.10,ycross+.10,zc-.09,zc+.09,iron)
    b.beam('Link',tuple(cross),tuple(south),.08,iron)
    b.cyl('Piston_rod',(xc,(ycross+top-.10)/2,zc),.05,ycross-(top-.10),iron,n=lod_pick(b,10,8,6))
    return beta,north,south,cross

def g1_cylinder(b):
    g=G1; xc=g['XC']; zc=g['ZCYL']; y0,y1=g['BARREL']; r=g['BORE']+.06
    box(b,'Cylinder_plinth',xc-.62,xc+.62,g['YBASE'],g['YBASE']+.08,zc-.62,zc+.62,refractory)
    b.cyl('Blowing_cylinder',(xc,(y0+y1)/2,zc),r,y1-y0,enamel,n=lod_pick(b,28,18,12))
    for yy in (y0-.06,y1+.05): b.cyl('Cylinder_cover',(xc,yy,zc),r+.07,.10,enamel,n=lod_pick(b,28,18,12))
    if not far(b):
        for yy in (y0+.10,y1-.10): annulus(b,'Cylinder_lining',(xc,yy,zc),'y',r,r+.01,.02,brass,n=lod_pick(b,28,18,12))
    if near(b):
        for yy in (y0-.12,y1+.11): bolt_circle(b,'Cover_bolt',(xc,yy,zc),'y',r+.03,12,.02,.03)
    b.cyl('Stuffing_box',(xc,y1+.16,zc),.12,.12,iron,n=lod_pick(b,12,10,8))
    b.cyl('Internal_Piston',(xc,(y0+y1)/2,zc),g['BORE'],.20,iron,n=16)
    # Valve boxes (iron) on the east side: intake flap gratings on the south faces, discharge to the air main.
    boxes={}
    for tag,yy in (('Top',y1-.18),('Bottom',y0+.18)):
        box(b,tag+'_valve_box',xc+r-.05,xc+r+.32,yy-.20,yy+.20,zc-.34,zc+.34,iron,bevel=.012 if near(b) else 0)
        box(b,tag+'_valve_cover',xc+r+.32,xc+r+.36,yy-.17,yy+.17,zc-.30,zc+.30,iron)
        box(b,tag+'_intake_grating',xc+r+.02,xc+r+.28,yy-.14,yy+.14,zc+.34,zc+.36,enamel)
        if not far(b):
            for i in range(4): box(b,tag+'_grating_bar',xc+r+.02,xc+r+.28,yy-.105+i*.07-.012,yy-.105+i*.07+.012,zc+.36,zc+.38,iron)
        boxes[tag]=Vector((xc+r+.36,yy,zc))
    return boxes

def g1_receiver(b,boxes):
    g=G1; zc=g['ZCYL']; yr=g['YR']; rr=g['RR']; xm=.10
    rpipe(b,'Air_main',[(xm,boxes['Bottom'].y,zc),(xm,boxes['Top'].y,zc)],.14)
    for yy in (boxes['Bottom'].y-.02,boxes['Top'].y+.02): b.cyl('Main_blind_flange',(xm,yy,zc),.19,.05,iron,n=lod_pick(b,14,10,8))
    for tag in ('Top','Bottom'): rpipe(b,tag+'_discharge',[tuple(boxes[tag]),(xm-.10,boxes[tag].y,zc)],.12)
    rpipe(b,'Receiver_feed',[(xm,yr,zc),(g['XR0']-rr/2-.02,yr,zc)],.14)
    vessel(b,'Receiver',(g['XR0'],yr,zc),'x',rr,g['XR1']-g['XR0'],enamel,lod_pick(b,24,16,10))
    if not far(b):
        for x in (1.20,1.85,2.50): riveted_band(b,'Receiver_seam',(x,yr,zc),'x',rr+.005,.06,20 if near(b) else 0,iron)
    for x in (1.10,2.60): box(b,'Receiver_saddle',x-.18,x+.18,0,yr-rr+.10,zc-.42,zc+.42,brick,bevel=.012 if near(b) else 0)
    b.cyl('Safety_valve',(2.30,yr+rr+.10,zc),.05,.20,brass,n=lod_pick(b,10,8,6))
    if not far(b):
        b.beam('Safety_lever',(2.30,yr+rr+.21,zc),(2.62,yr+rr+.17,zc),.025,brass)
        b.cyl('Safety_weight',(2.62,yr+rr+.10,zc),.05,.10,iron,n=8)
    gauge(b,'Blast_gauge',(1.60,yr+.25,zc+rr+.13),'z',.11,.12,m=brass)
    b.cyl('Manhole',(2.00,yr,zc+rr+.03),.20,.07,iron,axis='z',n=lod_pick(b,16,10,8))
    b.cyl('Drain_cock',(1.60,yr-rr-.08,zc),.035,.10,brass,n=8)
    if not far(b):
        small(b,'Receiver_drain',[(1.60,yr-rr-.13,zc),(1.60,.08,zc),(1.60,.08,zc+.70)],.02)
        box(b,'Drain_gully',1.48,1.72,0,.10,zc+.66,zc+.84,refractory)
    # Cast-iron blast main (250 mm bore): flanged receiver nozzle, blast valve with handwheel, a flanged joint on a
    # brick pier, and the round flanged outlet on the east edge (connection rule: compressed air leaves by pipe).
    RB=.125
    b.cyl('Receiver_outlet_nozzle',(2.70,yr,zc-rr-.04),RB+.02,.10,iron,axis='z',n=lod_pick(b,14,10,8))
    flange(b,'Receiver_outlet_flange',(2.70,yr,zc-rr-.10),'z',RB*1.7,.05,8 if near(b) else 0)
    rpipe(b,'Blast_main',[(2.70,yr,zc-rr+.02),(2.70,yr,0),(HALF_X-.08,yr,0)],RB)
    lean_valve(b,'Blast_valve',(3.15,yr,0),'x',.10,'y',.30,.20)
    flange(b,'Main_joint',(3.40,yr,0),'x',RB*1.7,.06,8 if near(b) else 0)
    pipe_outlet(b,'Air_outlet',RB,iron)
    brick_pier(b,'Main_pier',2.70,.25,0,yr-RB-.08,.34,.34)
    brick_pier(b,'Outlet_pier',3.64,0,0,yr-RB-.08,.30,.30)

def check_g1(b,pin,beta,north,south,cross,boxes):
    g=G1
    assert abs(g['CD']-(g['RP']+g['RWH']))<1e-9 and abs(g['RWH']/g['RP']-g['NW']/g['NP'])<1e-9
    ratio=g['NW']/g['NP']; rpm=120/ratio
    assert abs(math.tau*g['RP']/g['NP']-math.tau*g['RWH']/g['NW'])<1e-9,'tooth pitch'
    assert H-g['RWH']-.035>=.03,('spur wheel to pit floor',H-g['RWH']-.035)
    plv=g['RWH']*rpm*math.tau/60
    assert abs((north-pin).length-g['LR'])<.001,('connecting rod length',(north-pin).length)
    assert abs((south-cross).length-g['LINK'])<.001,('link length',(south-cross).length)
    y0,y1=g['BARREL']; top=y1+.10; worst_link=0; betas=[]
    for i in range(72):
        phi=i*math.tau/72; bt=g1_beta(phi); betas.append(bt)
        q=Vector((g['XC'],H+g['RHO']*math.sin(phi),g['ZK']+g['RHO']*math.cos(phi)))
        n_,s_=g1_ends(bt); assert abs((n_-q).length-g['LR'])<1e-6
        yc,ang=g1_crosshead(bt); worst_link=max(worst_link,ang)
        assert top+.10+.10<=yc and yc+.10<=g['TIE']-.02,('crosshead leaves the slide bars',i,yc)
        piston=yc-g['ROD']; assert y0+.02<=piston-.10 and piston+.10<=y1-.02,('piston leaves the bore',i,piston)
        assert s_.y-.17>=g['TIE']+.06+.02 or abs(s_.z-g['ZCYL'])>.30,('beam end hits the guide ties',i,s_.y)
        assert n_.y-.25>=H+.20,('beam north end',i)
    assert worst_link<5,('link angle',worst_link)
    stroke=max(g1_crosshead(bt)[0] for bt in betas)-min(g1_crosshead(bt)[0] for bt in betas)
    assert abs(stroke-g['STROKE'])<.02,('stroke',stroke)
    # Beam clears the wall coping over its swing (belly depth .24 at the pivot, 1.36 half-length).
    depth=lambda s_: .11+.13*(1-(s_/1.36)**2)
    low=min(g['YP']-depth(s_)*math.cos(bt)-abs(s_*math.sin(bt)) for bt in betas for s_ in [k*.03 for k in range(-10,11)])
    assert low>=3.62,('beam belly to pedestal',low)
    area=math.pi*g['BORE']**2; swept=2*area*stroke*rpm; fad=swept*.80; p=20.0
    air=fad/60*p; iso=fad/60*101.3*math.log((101.3+p)/101.3); shaft=air/.60
    print('COMPRESSOR_G1 gear %d:%d -> %.0f rpm (spur pitch-line %.2f m/s); beam %.3f..%.3f rad; stroke %.3f m, link max %.1f deg; bore %.2f m double-acting; swept %.1f m3/min, FAD %.1f m3/min at %.0f kPa; air power %.1f kW, shaft %.1f kW; isothermal efficiency %.0f%%'%(
        g['NW'],g['NP'],rpm,plv,min(betas),max(betas),stroke,worst_link,2*g['BORE'],swept,fad,p,air,shaft,100*iso/shaft))
    clear(b,[('Spur_wheel_rim','Bearing_pier'),('Crank_disc','Bob_wall'),('Crank_disc','Bearing_pier'),('Blowing_cylinder','Bob_wall'),('Receiver','Top_valve_box'),
             ('Connecting_rod','Bob_wall'),('Blowing_cylinder','Receiver'),('Spur_wheel_rim','Engine_bed')],.02)

def compressor_g1(b):
    PIPES.clear()
    g1_base(b); pin=g1_drive(b); beta,north,south,cross=g1_beam(b,pin); boxes=g1_cylinder(b); g1_receiver(b,boxes)
    bpy.context.view_layer.update(); check_g1(b,pin,beta,north,south,cross,boxes)
    clear(b,[('Receiver_outlet_flange','Main_pier_coping'),('Main_joint','Outlet_pier_coping'),('Air_outlet_mating_flange','Outlet_pier_coping'),]+[('Blast_valve_flange','Main_joint')]*(not far(b)),.01)
    drop(b,medium=('Bearing_oil_cup','Pedestal_oil_cup','Nameplate','Coupling_bolt','Safety_weight','Receiver_drain'),
         far_=('Rod_strap','Plummer_cap','Pier_coping','Slide_bar','Guide_foot','Drain_cock','Manhole','Blast_gauge','Top_valve_cover','Bottom_valve_cover','Cylinder_plinth'))
    report_tris(b)

# ================================================================ G2: straight-line two-stage piston compressor (TL3)
G2=dict(ZL=-1.20,YC=1.00,XK=-1.45,R=.1525,L=.7625,PHI0=math.pi/2,
        LP=(0.0,.425,.178,.28),HP=(.75,1.175,.108,.17),     # barrel x0, x1, bore radius, jacket radius
        XM=-3.20,YM=.62,ZBELT=-.35,RM=.205,RF=.90,MOTOR_RPM=980,
        XI=.85,ZI=-.30,RI=.22,XA=2.05,YA=.60,RA=.16,XS=2.80,ZS=.10,XR=2.80,ZR=1.65,RR=.45,YR0=.50,YR1=2.85)
def g2_crosshead(phi):
    g=G2; return g['XK']+g['R']*math.cos(phi)+math.sqrt(g['L']**2-(g['R']*math.sin(phi))**2)

def g2_electrics(b):
    g=G2
    # Grey cast junction box on a post 0.6 m inboard of the west edge, fed from a floor trench below (nothing visible
    # reaches the edge); porcelain-cleated cables run on to the computer unit and the motor terminal box.
    box(b,'Junction_box',-3.40,-3.14,.55,1.05,.30,.90,cabinet_grey,bevel=.015 if near(b) else 0)
    if not far(b): box(b,'Junction_lid',-3.14,-3.10,.59,1.01,.34,.86,cabinet_grey)
    box(b,'Junction_post',-3.40,-3.32,0,.55,.56,.64,iron)
    trench_cover(b,'Trench_cover',-3.52,-3.29,.45,.80)
    # Cable on porcelain cleats: junction box -> computer unit (back) -> motor terminal box.
    runs=[[(-3.20,.55,.40),(-3.20,.08,.40),(-3.20,.08,1.40),(-3.20,1.10,1.40),(-3.20,1.10,1.53)],
          [(-2.90,.95,1.53),(-2.90,.95,1.40),(-2.90,.08,1.40),(-2.90,.08,1.30),(-3.62,.08,1.30),(-3.62,.08,-1.00),(-3.62,.50,-1.00)]]
    for pts in runs:
        lean_tube(b,'Cable',rounded_path(pts,.10,lod_pick(b,2,1,1)),.025,lod_pick(b,6,4,4),cable_black)
        if near(b):
            for p_,q_ in zip(pts,pts[1:]):
                if abs(p_[1]-.08)<.01 and abs(q_[1]-.08)<.01:
                    for t in (.3,.7): c=Vector(p_).lerp(Vector(q_),t); box(b,'Porcelain_cleat',c.x-.05,c.x+.05,0,.12,c.z-.05,c.z+.05,refractory)
    g2_station(b)

SW=dict(X0=-3.80,X1=-1.60,Z0=1.45,Z1=2.80,Y=.60)
def g2_station(b):
    s_=SW; y=s_['Y']
    # Raised steel operator station: chequer-plate deck on painted legs, two steps on the east, black guardrails.
    box(b,'Station_deck',s_['X0'],s_['X1'],y-.06,y,s_['Z0'],s_['Z1'],iron)
    box(b,'Station_skirt',s_['X0'],s_['X1'],y-.20,y-.06,s_['Z1']-.03,s_['Z1'],machine_paint)
    for x in (s_['X0']+.05,-2.70,s_['X1']-.05):
        for z in (s_['Z0']+.05,s_['Z1']-.05): box(b,'Station_leg',x-.04,x+.04,0,y-.06,z-.04,z+.04,machine_paint)
    for i,(xa,xb,yt) in enumerate(((s_['X1'],-1.38,.40),(-1.38,-1.16,.20))):
        box(b,'Station_step',xa,xb,yt-.04,yt,2.20,2.76,iron)
    for z in (2.18,2.78): b.beam('Step_stringer',(s_['X1'],y-.05,z),(-1.14,0,z),.05,machine_paint)
    rail=[(s_['X1']-.02,2.15),(s_['X1']-.02,s_['Z0']+.05)]
    handrail(b,'Station_rail',[(s_['X0']+.02,s_['Z0']+.05),(s_['X0']+.02,s_['Z1']-.02),(s_['X1']-.02,s_['Z1']-.02)],y,1.0,cable_black,post_spacing=1.1)
    handrail(b,'Station_rail',rail,y,1.0,cable_black,post_spacing=1.1)
    b.beam('Step_rail',(s_['X1']-.02,y+1.0,s_['Z1']-.02),(-1.16,1.20,s_['Z1']-.02),.04,cable_black)
    b.beam('Step_rail_post',(-1.16,0,s_['Z1']-.02),(-1.16,1.20,s_['Z1']-.02),.045,cable_black)
    fire_point(b,'Fire_point',(-1.95,y,2.55),'z',extinguishers=1)
    g2_computer(b)

CPU=dict(X0=-3.45,X1=-2.75,ZB=1.55,ZF=2.20,HF=.76,HT=1.00,ZT=1.90)
_violet=[]
def g2_computer(b):
    """Waist-high 1990s deskside supercomputer (after SGI Onyx / Challenge deskside and Cray J90 cabinets),
    an owner-requested anachronism: charcoal cabinet with a rounded, sloped console front, violet accent
    band and stripe, green/amber status LED grid and keypad on the slope, vent grille low on the front."""
    if not _violet: _violet.append(paint('ComputerViolet',(.30,.09,.55),.4,.15))
    violet=_violet[0]; c=CPU; y0=SW['Y']; x0,x1,zb,zf=c['X0'],c['X1'],c['ZB'],c['ZF']; yb=y0+.06
    # Side profile (z, y): plinth line, rounded front edge, console slope, rounded top edge, flat top.
    F=Vector((zf,y0+c['HF'])); T=Vector((c['ZT'],y0+c['HT'])); r=.07; steps=lod_pick(b,4,2,1)
    def arc(p_,a_,q_):
        d0=(a_-p_).normalized(); d1=(q_-p_).normalized(); s0=p_+d0*r; s1=p_+d1*r
        return [(1-t)**2*s0+2*(1-t)*t*p_+t*t*s1 for t in [k/steps for k in range(steps+1)]]
    prof=[Vector((zb,yb)),Vector((zf,yb))]+arc(F,Vector((zf,yb)),T)+arc(T,F,Vector((zb,y0+c['HT'])))+[Vector((zb,y0+c['HT']))]
    n=len(prof); pts=[(x,q.y,q.x) for x in (x0,x1) for q in prof]
    faces=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    b.volume('Computer_cabinet',pts,faces,cable_black)
    box(b,'Computer_plinth',x0+.04,x1-.04,y0,yb,zb+.04,zf-.06,iron)
    # Violet wrap band (front and both sides) and a vertical stripe on the front left.
    box(b,'Computer_band',x0-.008,x1+.008,y0+.44,y0+.50,zb+.04,zf+.008,violet)
    box(b,'Computer_stripe',x0+.05,x0+.15,y0+.10,y0+.70,zf,zf+.01,violet)
    # Vent grille: iron slats over the lower front.
    for i in range(lod_pick(b,5,3,2)):
        yy=y0+.12+i*(.26/max(1,lod_pick(b,5,3,2)-1))
        box(b,'Computer_vent_slat',x0+.22,x1-.06,yy,yy+.02,zf,zf+.014,iron)
    if near(b):
        for x in (x0+.20,x1-.04): box(b,'Computer_vent_frame',x-.01,x+.01,y0+.10,y0+.40,zf,zf+.016,iron)
    # Console slope: LED grid (left) and keypad (right) on the plane between the two rounded edges.
    u=Vector((1,0,0)); d=Vector((0,T.y-F.y,T.x-F.x)).normalized(); w=u.cross(d).normalized()
    mid=Vector((0,(F.y+T.y)/2,(F.x+T.x)/2))
    if far(b):
        for k,lamp in enumerate((beacon_green,beacon_amber)):
            obox(b,'Computer_led_strip',tuple(Vector((x0+.20,0,0))+mid+d*(.05-.07*k)+w*.006),u,d,(.22,.03,.012),lamp)
    else:
        for row in range(3):
            for col in range(5):
                lamp=beacon_amber if (row*5+col)%4==3 else beacon_green
                p_=Vector((x0+.10+col*.055,0,0))+mid+d*(.045-row*.045)+w*.006
                obox(b,'Computer_led',tuple(p_),u,d,(.034,.024,.012),lamp)
    obox(b,'Computer_keypad',tuple(Vector((x1-.16,0,0))+mid+w*.006),u,d,(.20,.14,.012),cabinet_grey)
    if near(b):
        for row in range(3):
            for col in range(4):
                p_=Vector((x1-.235+col*.05,0,0))+mid+d*(.04-row*.04)+w*.016
                obox(b,'Computer_key',tuple(p_),u,d,(.034,.028,.012),cable_black)
    # Cable glands on the back where the supply and motor cables enter and leave.
    for x,yy in ((-3.20,1.10),(-2.90,.95)): b.cyl('Computer_gland',(x,yy,zb-.02),.04,.04,iron,axis='z',n=8)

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
        # Feed lines from the lubricator to quills on each cylinder barrel.
        for x_,rj_,y_,zr_,dz_ in ((g['LP'][0]+.05,g['LP'][3],.98,.20,.20),(g['HP'][0]+.02,g['HP'][3],.94,.24,.12)):
            ys_=yc+math.sqrt(rj_**2-dz_**2); pts=[(-.50,y_,zl+zr_),(x_,y_,zl+zr_)]
            if abs(zr_-dz_)>1e-6: pts.append((x_,y_,zl+dz_))
            small(b,'Oil_feed',pts+[(x_,ys_+.04,zl+dz_)],.012)
            b.cyl('Oil_quill',(x_,ys_+.01,zl+dz_),.03,.06,iron,n=8)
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
    # Discharge: 150 mm main from the receiver top, stop valve, non-return valve, flanged outlet on the east edge.
    R150=.084
    out=[(g['XR'],top_y-.01,g['ZR']),(g['XR'],3.30,g['ZR']),(3.40,3.30,g['ZR']),(3.40,H,g['ZR']),(3.40,H,0.0),(HALF_X-.08,H,0.0)]
    rpipe(b,'Discharge',out,R150)
    lean_valve(b,'Stop_valve',(3.40,1.50,g['ZR']),'y',.07,'x',.22,.16)
    b.cyl('Check_valve_body',(3.72,H,0),.14,.26,iron,axis='x',n=lod_pick(b,14,10,8))
    box(b,'Check_valve_cover',3.62,3.82,H+.12,H+.20,-.09,.09,iron)
    if not far(b):
        for x_ in (3.585,3.855): b.cyl('Check_valve_flange',(x_,H,0),.165,.04,iron,axis='x',n=lod_pick(b,14,10,8))
    pipe_outlet(b,'Air_outlet',R150,iron)
    gauge(b,'Line_gauge',(3.40,1.45,.45),'-x',.08,.10)
    small(b,'Line_gauge_tap',[(3.40,H+R150,.45),(3.40,1.30,.45),(3.50,1.30,.45),(3.50,1.45,.45)],.012)
    column(b,'Discharge_post',3.40,.55,0,H-R150,size=.08,m=iron)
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
    # The fire point stands on the operator station (g2_station).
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
    # Surface budget: soot into black, concrete footings into stone (violet and two LED colours for the computer unit).
    recolor(b,('',),cable_black,only=dark); recolor(b,('',),refractory,only=concrete)
    bpy.context.view_layer.update(); check_g2(b,pin,cross,out)
    clear(b,[('Station_deck','Motor_frame'),('Station_deck','Belt_guard_post'),('Computer_cabinet','Junction_box'),('Computer_cabinet','Station_rail_post'),('Computer_cabinet','Fire_point_post'),('Fire_point_post','Station_rail_post'),
             ('Station_step','Supply')],.01)
    check_electrics_inboard(b,('Junction_',),('Cable','Porcelain_cleat','Trench_cover'))
    drop(b,medium=('Jacket_boss','Stop_valve_handwheel','Reducing_valve_handwheel','Supply_valve_handwheel','Unloader_pilot','Oil_feed','Line_gauge',
                   'Receiver_gauge_needle','Manhole_yoke','Drain_cock','Air_outlet_bore','IC_relief_lever','Safety_valve_lever','Intercooler_leg','Separator_leg','Header_stand',
                   'Dock_mouth','Bearing_oil_cup','Guide_window','Tension_screw','Frame_rib','Junction_lid',
                   'Step_stringer','Station_skirt',
                   'Porcelain_cleat','Pilot_clip','Separator_leg','Receiver_leg','Jacket_boss','Computer_gland'),
         far_=('Jacket_','IC_water','AC_water','IC_drain','Separator_drain','Receiver_drain','Unloader','Belt_guard','Hoist_chain','Chain_block',
               'Trolley','Jib_tie','Filter_post','Discharge_post','Lubricator','Step_rail','Station_leg','Motor_foot','Slide_rail','Rod_big_end','Terminal_box',
               'Receiver_nozzle_in','AC_nozzle','IC_air_in','IC_air_out','Safety_valve','Reducing_spring_case','Receiver_gauge','Crank_web','Crank_pin',
               'Stop_valve_bonnet','Reducing_valve_bonnet','Supply_valve','Manhole','Intercooler_base','Aftercooler_saddle','End_bell','IC_relief',
               'Line_gauge_tap','Tandem_lantern','Check_valve_cover','Porcelain','Computer_gland','Computer_plinth'))
    report_tris(b)

# ================================================================ G3: integrally geared three-stage centrifugal (TL4)
G3=dict(YA=1.05,MOTOR_RPM=1485,BULL_PD=1.43,
        PINION={'A':(1.55,-.551,.058),'B':(1.55,.541,.044)},            # y, z, pitch diameter
        STAGE={'S1':dict(x=-1.55,p='A',R0=.22,R1=.32,r0=.05,r1=.11,D=.20,face=-1),
               'S2':dict(x=-.47,p='A',R0=.18,R1=.26,r0=.04,r1=.09,D=.19,face=1),
               'S3':dict(x=-.47,p='B',R0=.15,R1=.21,r0=.035,r1=.075,D=.145,face=1)},
        COOLERS={'IC1':.20,'IC2':.95,'AC':1.70},ZC=1.90,RC=.26,XRV=3.05,ZRV=-1.75,RRV=.50)

def eye(tag):
    st=G3['STAGE'][tag]; return st['x']+st['face']*(st['r1']*.9+.12)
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
    box(b,'Plinth',-3.65,.95,0,.15,-1.30,1.30,refractory,bevel=.02 if near(b) else 0)
    for z in (-.90,.90): box(b,'Skid_rail',-3.60,-.40,.15,.35,z-.10,z+.10,blue)
    for x in (-3.50,-2.10,-1.00): box(b,'Skid_cross',x-.08,x+.08,.15,.33,-.80,.80,blue)
    # 330 kW 4-pole motor: ribbed frame, fan cowl, feet, terminal box.
    revolve(b,'Motor_frame',(-3.40,y,0),'x',[(0,.40),(.06,.50),(1.14,.50),(1.20,.40)],blue,lod_pick(b,24,16,10))
    revolve(b,'Fan_cowl',(-3.64,y,0),'x',[(0,.34),(.04,.44),(.24,.46)],blue,lod_pick(b,20,14,10))
    if not far(b):
        b.cyl('Cowl_grille',(-3.645,y,0),.30,.01,iron,axis='x',n=lod_pick(b,16,10,8))
        for i in range(lod_pick(b,9,5,0)):
            t=math.pi*(.12+.76*i/max(1,lod_pick(b,8,4,1)))
            b.box('Cooling_rib',(-2.80,y+.515*math.sin(t),.515*math.cos(t)),(1.04,.04,.04),blue,bevel=0)
    for x in (-3.15,-2.40):
        for z in (-.40,.40): box(b,'Motor_foot',x-.12,x+.12,.35,.62,z-.10,z+.10,blue)
    box(b,'Motor_terminal_box',-2.90,-2.55,.90,1.30,.50,.74,blue)
    b.cyl('Motor_shaft',(-2.09,y,0),.07,.22,iron,axis='x',n=10)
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
    rpipe(b,'Inlet_duct',[(-1.85,py,pz),(-2.00,py,pz),(-2.00,py,-1.35)],.17,blue)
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
    # Inlet filter house north of the motor on its own legs: hooded louvres face north, doors west.
    # Sized for ~1 m3/s at about 1 m/s through ~1.3 m2 of filter panels.
    y0,y1,z0,z1,xa,xb=.95,2.10,-2.35,-1.35,-3.00,-1.75; xm=(xa+xb)/2; w=xb-xa
    box(b,'Filter_house',xa,xb,y0,y1,z0,z1,blue,bevel=.02 if near(b) else 0)
    box(b,'Filter_duct_flange',-2.22,-1.78,1.33,1.77,z1,z1+.05,blue)
    obox(b,'Weather_hood',(xm,1.97,z0-.16),(1,0,0),(0,-.45,-1.0),(w,.38,.04),blue)
    for dx in (-w/2+.02,w/2-.02): box(b,'Hood_cheek',xm+dx-.02,xm+dx+.02,1.45,2.12,z0-.24,z0,blue)
    if not far(b):
        for i in range(lod_pick(b,4,3,0)):
            yy=1.25+i*.16; obox(b,'Louvre',(xm,yy,z0-.06),(1,0,0),(0,-.5,-1),(w-.10,.11,.012),iron)
        for dx in (-.30,.30): box(b,'Filter_door',xm+dx-.26,xm+dx+.26,1.05,2.00,z1,z1+.02,iron)
    for x in (xa+.07,-1.82):
        for z in (z0+.07,z1-.07): column(b,'Filter_leg',x,z,0,y0,size=.12,m=blue)
    gauge(b,'Filter_dp_gauge',(xa-.07,1.60,-1.85),'-x',.08,.06)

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
    box(b,'Cooler_pad',-.15,2.05,0,.10,1.55,2.25,refractory)
    box(b,'Drain_trough',-.10,2.00,0,.10,1.38,1.52,refractory)
    s1,s2,s3=ends['S1'],ends['S2'],ends['S3']
    runs={'S1_to_IC1':([tuple(s1),(s1.x,2.45,s1.z),(s1.x,2.45,zc),(xs['IC1'],2.45,zc),(xs['IC1'],2.30,zc)],.11),
          'S2_to_IC2':([tuple(s2),(s2.x,2.75,s2.z),(s2.x,2.75,1.70),(xs['IC2'],2.75,1.70),(xs['IC2'],2.75,zc),(xs['IC2'],2.30,zc)],.09),
          'S3_to_AC':([tuple(s3),(s3.x,2.45,s3.z),(xs['AC'],2.45,s3.z),(xs['AC'],2.45,zc),(xs['AC'],2.30,zc)],.075),
          'IC1_to_S2':([(xs['IC1'],.80,zc-rc-.06),(xs['IC1'],.80,-.551),(xs['IC1'],1.55,-.551),(eye('S2'),1.55,-.551)],.12),
          'IC2_to_S3':([(xs['IC2'],.80,zc-rc-.06),(xs['IC2'],.80,.541),(xs['IC2'],1.55,.541),(eye('S3'),1.55,.541)],.10)}
    for name,(pts,r) in runs.items(): rpipe(b,name,pts,r,iron)
    # Aftercooler outlet: blow-off tee, check valve, red receiver, isolating and reducing valves, collar.
    xrv,zrv,rrv=g['XRV'],g['ZRV'],g['RRV']
    rpipe(b,'AC_outlet',[(xs['AC'],.80,zc-rc-.06),(xs['AC'],.80,1.30),(2.30,.80,1.30),(2.30,.80,zrv),(xrv-rrv-.06,.80,zrv)],.075,iron)
    rpipe(b,'Blowoff_branch',[(2.30,.80,.60),(2.30,2.00,.60),(2.64,2.00,.60)],.06,iron)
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
    # 200 mm plant-air main: receiver side outlet, isolating valve, flanged outlet on the east edge.
    R200=.11
    rpipe(b,'Receiver_outlet',[(xrv,1.05,zrv+rrv),(xrv,1.05,0),(HALF_X-.08,1.05,0)],R200,iron)
    lean_valve(b,'Isolating_valve',(3.60,1.05,0),'x',.09,'y',.30,.18)
    pipe_outlet(b,'Air_outlet',R200,iron,bolts=12)
    column(b,'Outlet_post',3.20,.0,0,H-R200,size=.08,m=iron,base=False)
    # Air identification bands (ISO 14726 light blue) on the visible runs.
    if not far(b):
        for c_,axis_,r in [((-1.55,2.45,.60),'z',.11),((.60,2.75,1.70),'x',.09),((.80,2.45,.541),'x',.075),((2.30,.80,-.10),'z',.075),((xrv,1.05,-.60),'z',.11),((.20,.80,.40),'z',.12),((.95,.80,1.10),'z',.10)]:
            b.cyl('Air_band',c_,r+.012,.12,air_band,axis=axis_,n=lod_pick(b,12,8,6))
    return runs

def g3_water(b):
    g=G3; zc=g['ZC']; rc=g['RC']
    for x in (.84,1.16):
        b.cyl('Coolant_dock',(x,.65,2.91),.105,.18,iron,axis='z',n=lod_pick(b,16,10,6))
    box(b,'Dock_support',.64,1.36,0,.50,2.74,2.90,refractory)
    small(b,'Supply_header',[(-1.30,.25,2.40),(1.85,.25,2.40)],.05)
    small(b,'Return_header',[(-1.30,.45,2.55),(1.85,.45,2.55)],.05)
    for x_,y_,z_ in ((-1.32,.25,2.40),(1.87,.25,2.40),(-1.32,.45,2.55),(1.87,.45,2.55)): b.cyl('Header_end_cap',(x_,y_,z_),.075,.04,iron,axis='x',n=lod_pick(b,12,8,6))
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
    # Yellow incoming isolator beside the control panel (well inboard; the supply rises from a floor trench under it,
    # nothing visible reaches the edge); cable tray with black/yellow-tracer cable to the motor; stack light.
    box(b,'Isolator',-2.45,-2.15,.75,1.45,2.28,2.56,safety_yellow,bevel=.015 if near(b) else 0)
    box(b,'Isolator_post',-2.34,-2.26,0,.75,2.44,2.52,iron)
    b.beam('Isolator_handle',(-2.22,1.20,2.56),(-2.22,1.36,2.62),.04,iron)
    trench_cover(b,'Trench_cover',-2.50,-2.10,2.30,2.66)
    tray=[(-2.36,.35,2.14),(-2.36,.35,1.30),(-2.72,.35,1.30)]
    for p_,q_ in zip(tray,tray[1:]):
        x0,x1=sorted((p_[0],q_[0])); z0,z1=sorted((p_[2],q_[2]))
        box(b,'Cable_tray',x0-.11,x1+.11,.31,.33,z0-.11,z1+.11,iron)
        if not far(b):
            for sgn in (-1,1):
                if x1-x0>.01: box(b,'Tray_side',x0-.11,x1+.11,.33,.39,(z0+z1)/2+sgn*.10-.01,(z0+z1)/2+sgn*.10+.01,iron)
                else: box(b,'Tray_side',(x0+x1)/2+sgn*.10-.01,(x0+x1)/2+sgn*.10+.01,.33,.39,z0-.11,z1+.11,iron)
    for p_ in tray: column(b,'Tray_stand',p_[0],p_[2],0,.31,size=.06,m=iron,base=False)
    striped_cable(b,'Motor_cable',[(-2.36,.75,2.36),(-2.36,.40,2.12),(-2.36,.40,1.30),(-2.72,.40,1.30),(-2.72,.40,.90),(-2.72,.90,.62)],.035)
    striped_cable(b,'Panel_cable',[(-2.43,1.00,2.42),(-2.57,1.00,2.42)],.025)
    box(b,'Control_panel',-3.35,-2.55,.15,1.95,2.25,2.60,blue,bevel=.015 if near(b) else 0)
    box(b,'Panel_plinth',-3.40,-2.50,0,.15,2.20,2.65,refractory)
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
        assert abs(runs[run][0][-1][0]-eye_end)<.005,('inlet run to eye',run,runs[run][0][-1][0],eye_end)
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
             ('S2_volute','S3_volute'),('S1_to_IC1','Filter_house'),('Inlet_duct','Filter_leg'),('Receiver','Silencer'),('Lube_console','IC1'),('Control_panel','Lube_console'),
             ('Filter_leg','S1_volute'),('Motor_terminal_box','Filter_leg'),('Silencer','AC'),('Receiver','Check_valve')],.02)
    clear(b,[('Isolator','Control_panel'),('Isolator','Lube_console'),('Cable_tray','Panel_plinth'),('Isolator_post','Motor_cable'),('Cable_tray','Lube_console')],.02)
    check_electrics_inboard(b,('Isolator','Control_panel','Panel_plinth','Pushbutton_station'),('Motor_cable','Panel_cable','Cable_tray','Tray_','Trench_cover'))
    print('COMPRESSOR_G3 bull %.0f rpm PD %.2f m (pitch-line %.0f m/s); pinions A %.0f rpm, B %.0f rpm; stage ratio %.3f x3 = 8.5; stages %s; shaft %.0f kW, electrical %.0f kW, FAD %.0f m3/min at 7.5 bar g, %.2f kW per m3/min; isothermal efficiency %.0f%%; air/water min gap %.3f m'%(
        g['MOTOR_RPM'],g['BULL_PD'],plv,speeds['A'],speeds['B'],ratio,temps,shaft,elec,fad,elec/fad,100*iso/elec,worst))

G3_MUSTARD=('Skid_rail','Skid_cross','Bull_bearing_cover','Split_flange','S1_volute_casing','S2_volute_casing','S3_volute_casing')
def compressor_g3(b):
    PIPES.clear()
    g3_skid_motor(b); ends=g3_gearbox_stages(b); g3_filter_house(b); runs=g3_air(b,ends); g3_water(b); g3_electrics(b)
    # Owner: polished stainless motor frame, fins and end shields; terminal box stays painted.
    recolor(b,('Motor_frame','Fan_cowl','Cooling_rib'),stainless)
    # Owner CP3-A: generator paint treatment. Package body, enclosure, filter house and consoles black iron; the
    # three coolers stainless; power mustard only on the base frame and the end covers. The red receiver stays red.
    recolor(b,('',),iron,only=blue)
    for ob in b.col.objects:
        if ob.type=='MESH' and ob.name.split('.')[0] in ('IC1','IC2','AC'): ob.data.materials[0]=stainless
    recolor(b,G3_MUSTARD,blue,only=iron)
    recolor(b,('',),cable_black,only=dark)
    bpy.context.view_layer.update(); check_g3(b,ends,runs)
    drop(b,medium=('Supply_valve_handwheel','Isolating_valve_handwheel','Air_outlet_bore','Receiver_gauge_needle','Filter_dp_gauge','Tray_side',
                   'Dock_mouth','Breather','Check_valve_arm','Silencer_cap_stay','Isolator_handle','IGV_linkage','Pushbutton','Discharge_gauge'),
         far_=('Oil_','IC1_water','IC2_water','AC_water','Oil_cooler_water','Header_stand','Tray_stand','Receiver_gauge','Receiver_auto_drain',
               'Blowoff_actuator','Motor_foot','Cowl_grille','Split_flange','Guard_foot','IGV_actuator','Filter_duct_flange','Hood_cheek','Filter_door',
               'Silencer_leg','Receiver_leg','Outlet_post','Pushbutton_station','Isolating_valve_handwheel','Isolating_valve_stem','Supply_valve','Panel_plinth','Skid_cross','Air_outlet_bolt'))
    report_tris(b)

# ================================================================ G4: four-stage integrally geared centrifugal (TL5)
# Owner CP4-B (2026-09-17): a large plant-air machine, about 180 m3/min FAD at 10 bar g. Central bull-gear case with two
# pinions, four overhung stages in volutes, a 1.25 MW motor, a filter house, horizontal shell-and-tube intercoolers and
# aftercooler, blow-off valve with silencer, lube-oil console and a control cabinet with a small HMI.
G4=dict(YA=1.30,MOTOR_RPM=1490,BULL_PD=1.60,FAD=180.0,
        PINION={'A':(35.0,-1,.164),'B':(35.0,1,.111)},             # angle above the split (deg), side (-1 north), pitch diameter
        CASE=(-1.40,-.40),
        STAGE={'S1':dict(p='A',face=-1,R0=.34,R1=.48,r0=.07,r1=.17,D=.44,leg=.40,eye=.70),
               'S2':dict(p='A',face=1,R0=.28,R1=.40,r0=.06,r1=.14,D=.44,leg=.35,eye=.62),
               'S3':dict(p='B',face=1,R0=.22,R1=.32,r0=.05,r1=.11,D=.31,leg=.35,eye=.62),
               'S4':dict(p='B',face=-1,R0=.20,R1=.28,r0=.04,r1=.09,D=.31,leg=.35,eye=.62)},
        CY=.70,CR=.28,CX=(.50,2.50),CZ={'IC1':-2.30,'IC2':-1.45,'IC3':1.45,'AC':2.30},
        NOZ={'IC1':(2.20,.80),'IC2':(2.20,1.30),'IC3':(2.20,.80),'AC':(.80,2.20)})   # air in x, air out x
G4['YN']=G4['CY']+G4['CR']+.10

def g4_pinion(key):
    g=G4; ang,side,pd=g['PINION'][key]; cd=(g['BULL_PD']+pd)/2; a=math.radians(ang)
    return g['YA']+cd*math.sin(a),side*cd*math.cos(a)
def g4_stage(tag):
    """Volute plane x, pinion y and z, eye end x."""
    g=G4; st=g['STAGE'][tag]; y,z=g4_pinion(st['p']); f=st['face']
    xs=(g['CASE'][0] if f<0 else g['CASE'][1])+f*(st['r1']+.03)
    return xs,y,z,xs+f*(st['r1']*.9+.12)

def g4_base_drive(b):
    g=G4; y=g['YA']
    box(b,'Slab',-3.90,3.90,0,.15,-2.80,2.70,refractory,bevel=.02 if near(b) else 0)
    for z in (-.45,.45): box(b,'Skid_rail',-3.70,-.30,.15,.35,z-.08,z+.08,blue)
    for x in (-3.55,-2.20,-.90): box(b,'Skid_cross',x-.07,x+.07,.15,.33,-.45,.45,blue)
    # 1.25 MW 4-pole motor (stainless frame), fan cowl, feet; terminal box on its south side fed from a floor trench.
    revolve(b,'Motor_frame',(-3.75,y,0),'x',[(0,.46),(.08,.58),(1.47,.58),(1.55,.46)],stainless,lod_pick(b,28,18,12))
    revolve(b,'Fan_cowl',(-3.95,y,0),'x',[(0,.40),(.04,.50),(.20,.52)],stainless,lod_pick(b,24,16,10))
    if not far(b):
        b.cyl('Cowl_grille',(-3.955,y,0),.36,.01,iron,axis='x',n=lod_pick(b,20,12,8))
        for x in (-3.40,-3.00,-2.60): annulus(b,'Frame_band',(x,y,0),'x',.56,.60,.05,stainless,n=lod_pick(b,28,18,12))
    for x in (-3.45,-2.50):
        for z in (-.45,.45): box(b,'Motor_foot',x-.10,x+.10,.35,.80,z-.10,z+.10,iron)
    box(b,'Terminal_box',-3.10,-2.66,.80,1.15,.52,.80,cabinet_grey)
    box(b,'Terminal_pedestal',-3.00,-2.80,.17,.80,.60,.74,cabinet_grey)
    trench_cover(b,'Trench_cover',-3.05,-2.75,.56,1.79,y=.15)
    b.cyl('Motor_shaft',(-2.15,y,0),.09,.12,stainless,axis='x',n=10)
    b.cyl('Coupling_guard',(-1.95,y,0),.30,.30,safety_yellow,axis='x',n=lod_pick(b,20,14,10))
    hazard_band(b,'Guard_stripes',(-1.95,y,0),'x',.305,.18,4)
    box(b,'Guard_foot',-2.03,-1.87,.35,y-.30,-.20,.20,safety_yellow)
    b.cyl('Bull_shaft',(-1.60,y,0),.12,.40,stainless,axis='x',n=lod_pick(b,12,10,8))

def g4_gear_case_stages(b):
    g=G4; y=g['YA']; x0,x1=g['CASE']; ends={}
    box(b,'Gear_case_lower',x0,x1,.35,y,-1.05,1.05,iron,bevel=.02 if near(b) else 0)
    hat=[(y,-1.05),(y,1.05),(2.05,1.05),(2.40,.55),(2.40,-.55),(2.05,-1.05)]
    prism(b,'Gear_case_cover',[(x0,yy,zz) for yy,zz in hat],(x1-x0,0,0),iron)
    box(b,'Split_flange',x0-.04,x1+.04,y-.03,y+.03,-1.09,1.09,iron)
    for xx in (x0-.02,x1+.02): b.cyl('Bull_end_cover',(xx,y,0),.30,.04,blue,axis='x',n=lod_pick(b,20,12,8))
    if not far(b):
        box(b,'Inspection_cover',x0+.20,x1-.20,2.40,2.44,-.35,.35,iron)
        b.cyl('Breather',(x0+.25,2.50,.25),.04,.12,stainless,n=8)
        box(b,'Nameplate',x0+.20,x1-.20,.70,.95,-1.065,-1.05,brass)
    for tag,st in g['STAGE'].items():
        xs,py,pz,xe=g4_stage(tag); f=st['face']; face_x=x0 if f<0 else x1
        b.cyl(tag+'_bearing_housing',((face_x+xs)/2,py,pz),st['R0']*.55,abs(face_x-xs),iron,axis='x',n=lod_pick(b,16,10,8))
        ends[tag]=volute(b,tag+'_volute',(xs,py,pz),st['R0'],st['R1'],st['r0'],st['r1'],st['leg'])
        b.cyl(tag+'_eye',(xs+f*(st['r1']*.9+.06),py,pz),st['R0']*st['eye'],.12,iron,axis='x',n=lod_pick(b,16,12,8))
    # Stage 1 inlet: guide-vane housing and actuator, 500 mm duct from the filter house.
    xs,py,pz,xe=g4_stage('S1')
    b.cyl('IGV_housing',(xe-.06,py,pz),.28,.12,iron,axis='x',n=lod_pick(b,20,14,10))
    box(b,'IGV_actuator',xe-.12,xe,py+.28,py+.46,pz-.10,pz+.10,cabinet_grey)
    rpipe(b,'Inlet_duct',[(-2.70,py,-1.62),(-2.70,py,pz),(xe-.12,py,pz)],.24,stainless)
    return ends

def g4_filter_house(b):
    xa,xb,y0,y1,z0,z1=-3.75,-2.25,1.30,3.10,-2.58,-1.60; xm=(xa+xb)/2; w=xb-xa
    box(b,'Filter_house',xa,xb,y0,y1,z0,z1,iron,bevel=.02 if near(b) else 0)
    b.cyl('Filter_outlet_flange',(-2.70,G4['YA']+.506,z1+.025),.32,.05,iron,axis='z',n=lod_pick(b,20,14,10))
    obox(b,'Weather_hood',(xm,2.95,z0-.17),(1,0,0),(0,-.45,-1.0),(w,.42,.04),iron)
    for dx in (-w/2+.02,w/2-.02): box(b,'Hood_cheek',xm+dx-.02,xm+dx+.02,2.20,3.12,z0-.26,z0,iron)
    if not far(b):
        for i in range(lod_pick(b,5,3,0)):
            yy=2.22+i*.16; obox(b,'Louvre',(xm,yy,z0-.06),(1,0,0),(0,-.5,-1),(w-.10,.11,.012),stainless)
        for dz in (-.28,.28): box(b,'Filter_door',xa-.02,xa,1.45,2.90,(z0+z1)/2+dz-.26,(z0+z1)/2+dz+.26,stainless)
    for x in (xa+.07,xb-.07):
        for z in (z0+.07,z1-.07): column(b,'Filter_leg',x,z,.15,y0,size=.12,m=iron)

def g4_coolers(b):
    g=G4; y=g['CY']; r=g['CR']; xc0,xc1=g['CX']; noz={}
    for tag,zc in g['CZ'].items():
        b.cyl(tag,((xc0+xc1)/2,y,zc),r,xc1-xc0,iron,axis='x',n=lod_pick(b,24,16,10))
        for xx in (xc0-.06,xc1+.06):
            b.cyl(tag+'_channel_head',(xx,y,zc),r+.04,.12,blue,axis='x',n=lod_pick(b,24,16,10))
            if near(b): bolt_circle(b,tag+'_head_bolt',(xx,y,zc),'x',r+.01,12,.016,.14)
        for xx in (.90,2.10): box(b,tag+'_saddle',xx-.10,xx+.10,.15,y-r+.08,zc-.20,zc+.20,iron)
        xin,xout=g['NOZ'][tag]; rr={'IC1':.15,'IC2':.13,'IC3':.11,'AC':.09}[tag]
        for xx in (xin,xout):
            b.cyl(tag+'_air_nozzle',(xx,y+r+.06,zc),rr+.03,.12,stainless,n=lod_pick(b,14,10,8))
            if not far(b): b.cyl(tag+'_nozzle_flange',(xx,y+r+.115,zc),rr+.07,.03,stainless,n=lod_pick(b,14,10,8))
        noz[tag]=((xin,g['YN'],zc),(xout,g['YN'],zc))
        for yy,dz in ((.60,-.12),(.85,.12)): b.cyl(tag+'_water_nozzle',(xc0-.14,yy,zc+dz),.05,.06,stainless,axis='x',n=8)
        if not far(b):
            s=-1 if tag in ('IC1','IC3') else 1
            b.cyl(tag+'_drain_cock',(1.50,y-r-.04,zc),.035,.08,brass,n=8)
            small(b,tag+'_drain',[(1.50,y-r-.08,zc),(1.50,.23,zc),(1.50,.23,zc+s*.34)],.02,stainless)
            box(b,tag+'_floor_drain',1.42,1.58,.15,.20,zc+s*.34-.06,zc+s*.34+.06,iron)
    return noz

def g4_air(b,ends,noz):
    g=G4; runs={}
    xs1,y1,z1,_=g4_stage('S1'); xs2,_,_,xe2=g4_stage('S2'); xs3,y3,z3,xe3=g4_stage('S3'); xs4,_,_,xe4=g4_stage('S4')
    e1,e2,e3,e4=(tuple(ends[t]) for t in ('S1','S2','S3','S4'))
    runs['S1_to_IC1']=([e1,(xs1,3.00,e1[2]),(xs1,3.00,g['CZ']['IC1']),noz['IC1'][0][:1]+(3.00,g['CZ']['IC1']),noz['IC1'][0]],.15)
    runs['IC1_to_S2']=([noz['IC1'][1],(.80,2.40,g['CZ']['IC1']),(.80,2.40,z1),(.80,y1,z1),(xe2,y1,z1)],.15)
    runs['S2_to_IC2']=([e2,(xs2,2.75,e2[2]),(xs2,2.75,g['CZ']['IC2']),(noz['IC2'][0][0],2.75,g['CZ']['IC2']),noz['IC2'][0]],.13)
    runs['IC2_to_S3']=([noz['IC2'][1],(1.30,2.10,g['CZ']['IC2']),(1.30,2.10,z3),(1.30,y3,z3),(xe3,y3,z3)],.12)
    runs['S3_to_IC3']=([e3,(xs3,2.60,e3[2]),(noz['IC3'][0][0],2.60,e3[2]),(noz['IC3'][0][0],2.60,g['CZ']['IC3']),noz['IC3'][0]],.11)
    runs['IC3_to_S4']=([noz['IC3'][1],(.80,y3,g['CZ']['IC3']),(-2.00,y3,g['CZ']['IC3']),(-2.00,y3,z3),(xe4,y3,z3)],.10)
    runs['S4_to_AC']=([e4,(xs4,3.20,e4[2]),(xs4,3.20,g['CZ']['AC']),(noz['AC'][0][0],3.20,g['CZ']['AC']),noz['AC'][0]],.09)
    runs['AC_outlet']=([noz['AC'][1],(2.20,1.50,g['CZ']['AC']),(3.00,1.50,g['CZ']['AC']),(3.00,1.50,0),(3.00,H,0),(HALF_X-.08,H,0)],.10)
    for name,(pts,r) in runs.items(): rpipe(b,name,pts,r,stainless)
    for tag,run,r in (('S2','IC1_to_S2',.15),('S3','IC2_to_S3',.12),('S4','IC3_to_S4',.10)):
        p_=runs[run][0][-1]; b.cyl(tag+'_eye_flange',(p_[0],p_[1],p_[2]),r+.05,.04,stainless,axis='x',n=lod_pick(b,16,12,8))
    # Discharge: relief valve, check valve, blow-off (anti-surge) branch to the silencer, isolating valve, flanged outlet.
    b.cyl('Relief_valve',(2.60,1.71,g['CZ']['AC']),.05,.22,brass,n=lod_pick(b,10,8,6))
    b.cyl('Check_valve',(3.00,1.50,.70),.15,.26,stainless,axis='z',n=lod_pick(b,14,10,8))
    box(b,'Check_valve_cover',2.90,3.10,1.62,1.70,.60,.80,stainless)
    rpipe(b,'Blowoff_branch',[(3.00,1.50,1.30),(3.00,2.40,1.30),(3.36,2.40,1.30)],.08,stainless)
    b.cyl('Blowoff_tee',(3.00,1.50,1.30),.14,.30,stainless,axis='z',n=lod_pick(b,12,10,8))
    b.cyl('Blowoff_valve',(3.00,1.95,1.30),.13,.26,stainless,n=lod_pick(b,12,10,8))
    box(b,'Blowoff_actuator',2.62,2.86,1.85,2.10,1.18,1.42,cabinet_grey)
    revolve(b,'Silencer',(3.60,1.60,1.30),'y',[(0,.08),(.10,.26),(2.60,.26),(2.75,.12),(2.85,.12)],stainless,lod_pick(b,20,14,10))
    b.cyl('Silencer_inlet',(3.32,2.40,1.30),.11,.08,stainless,axis='x',n=lod_pick(b,12,10,8))
    if not far(b): small(b,'Silencer_drain',[(3.60,1.62,1.30),(3.60,.60,1.30),(3.36,.60,1.30),(3.36,.19,1.30)],.02,stainless)
    for dx,dz in ((-.18,-.18),(.18,-.18),(-.18,.18),(.18,.18)): box(b,'Silencer_leg',3.60+dx-.03,3.60+dx+.03,.15,1.75,1.30+dz-.03,1.30+dz+.03,iron)
    lean_valve(b,'Isolating_valve',(3.55,H,0),'x',.075,'y',.30,.15,stainless)
    pipe_outlet(b,'Air_outlet',.10,stainless,bolts=12)
    column(b,'Outlet_post',3.30,0,.15,H-.10,size=.08,m=iron,base=False)
    column(b,'Discharge_post',3.00,.35,.15,1.40,size=.08,m=iron,base=False)
    box(b,'Pressure_transmitter',2.95,3.05,1.60,1.72,.30,.40,cabinet_grey)
    return runs

def g4_water_services(b):
    g=G4
    for x in (.84,1.16):
        b.cyl('Coolant_dock',(x,.65,2.91),.105,.18,stainless,axis='z',n=lod_pick(b,16,10,6))
        column(b,'Dock_post',x,2.91,0,.545,size=.08,m=iron,base=False)
    small(b,'Supply_header',[(.84,.65,2.82),(.84,.65,2.72),(.84,.25,2.72),(.05,.25,2.72),(.05,.25,-2.42)],.05,stainless)
    small(b,'Return_header',[(.20,.45,-2.18),(.20,.45,2.58),(1.16,.45,2.58),(1.16,.65,2.58),(1.16,.65,2.82)],.05,stainless)
    lean_valve(b,'Supply_valve',(.45,.25,2.72),'x',.05,'y',.25,.10,stainless)
    for tag,zc in g['CZ'].items():
        small(b,tag+'_water_in',[(.05,.25,zc-.12),(.05,.60,zc-.12),(.35,.60,zc-.12)],.035,stainless)
        small(b,tag+'_water_out',[(.35,.85,zc+.12),(.20,.85,zc+.12),(.20,.45,zc+.12)],.035,stainless)
    for z in (-1.90,-.30,.90,2.00):
        box(b,'Header_stand',-.01,.26,.15,.20,z-.04,z+.04,iron); box(b,'Header_post',.17,.23,.20,.40,z-.03,z+.03,iron)
    # Lube-oil console: tank, pump set, duplex filters, water-cooled oil cooler; supply and drain to the gear case.
    box(b,'Lube_console',-1.70,-.60,.15,.85,1.75,2.55,cabinet_grey,bevel=.015 if near(b) else 0)
    b.cyl('Oil_pump_motor',(-1.40,1.00,2.30),.10,.30,stainless,axis='x',n=lod_pick(b,12,8,6))
    for dz in (0,.16): b.cyl('Oil_filter',(-.85,1.07,2.30+dz),.07,.40,stainless,n=lod_pick(b,10,8,6))
    b.cyl('Oil_cooler',(-.925,1.00,1.95),.10,.55,stainless,axis='x',n=lod_pick(b,12,8,6))
    small(b,'Oil_supply',[(-.90,.70,1.77),(-.90,.70,1.03)],.03,stainless)
    small(b,'Oil_drain',[(-1.25,.45,1.03),(-1.25,.45,1.77)],.04,stainless)
    small(b,'Oil_cooler_water_in',[(.05,.25,1.95),(-.45,.25,1.95),(-.45,1.00,1.95),(-.66,1.00,1.95)],.03,stainless)
    small(b,'Oil_cooler_water_out',[(-.80,1.08,1.95),(-.80,1.25,1.95),(-.80,1.25,1.80),(.20,1.25,1.80),(.20,.45,1.80)],.03,stainless)
    # Control cabinet with a small HMI, fed from the floor trench (nothing reaches the edge).
    box(b,'Control_cabinet',-3.40,-2.40,.15,2.20,1.77,2.17,cabinet_grey,bevel=.015 if near(b) else 0)
    box(b,'HMI_screen',-3.10,-2.70,1.30,1.60,2.17,2.18,led_teal)
    box(b,'Cabinet_status_strip',-3.38,-2.42,2.08,2.12,2.17,2.18,led_teal)
    if not far(b):
        box(b,'Cabinet_seam',-2.905,-2.895,.25,2.15,2.17,2.18,iron)
        for x in (-3.30,-2.50): box(b,'Cabinet_handle',x-.01,x+.01,1.00,1.20,2.17,2.20,stainless)
    recolor(b,('Isolating_valve_bonnet','Supply_valve_bonnet'),brass)
    recolor(b,('Isolating_valve_handwheel','Supply_valve_handwheel'),safety_yellow)

def g4_samples(pts,step=.05):
    res=[]
    for p_,q_ in zip(pts,pts[1:]):
        n=max(1,int((Vector(q_)-Vector(p_)).length/step)); res+=[Vector(p_).lerp(Vector(q_),t/n) for t in range(n+1)]
    return res

def check_g4(b,ends,noz,runs):
    g=G4; y=g['YA']
    for part in ('Motor_frame','Coupling_guard','Bull_shaft'):
        (a0,a1)=obb(members(b,part)[0]); assert abs((a0[1]+a1[1])/2-y)<.01 and abs((a0[2]+a1[2])/2)<.01,('drive axis',part)
    speeds={}
    for key in g['PINION']:
        py,pz=g4_pinion(key); pd=g['PINION'][key][2]
        assert abs(math.hypot(py-y,pz)-(g['BULL_PD']+pd)/2)<.002,('pinion mesh',key)
        speeds[key]=g['MOTOR_RPM']*g['BULL_PD']/pd
    plv=g['BULL_PD']/2*g['MOTOR_RPM']*math.tau/60; assert plv<=150,('bull gear pitch-line speed',plv)
    p_out=11.013; ratio=(p_out/1.013)**.25; k=1.4; eta=.82; mdot=g['FAD']/60*1.20; cp=1005.0; work=0; stages=[]
    for i,(tag,st) in enumerate(g['STAGE'].items()):
        assert st['D']/2<st['R0']-.02,('impeller inside volute',tag)
        t_in=293.0 if i==0 else 308.0; dh=cp*t_in*(ratio**((k-1)/k)-1)/eta
        u=math.pi*st['D']*speeds[st['p']]/60; mu=dh/u**2
        assert u<=420 and .50<=mu<=.70,('stage',tag,round(u),round(mu,3))
        work+=mdot*dh; stages.append((tag,round(u),round(mu,2),round(t_in+dh/cp-273.15)))
    shaft=work*1.03/1000; elec=shaft/.96; iso=g['FAD']/60*101.3*math.log(p_out/1.013)
    # Air path continuity: volute outlets, cooler nozzles, eyes.
    for tag,run in (('S1','S1_to_IC1'),('S2','S2_to_IC2'),('S3','S3_to_IC3'),('S4','S4_to_AC')): meets(runs[run][0][0],ends[tag],.001,run)
    for run,cool,k_ in (('S1_to_IC1','IC1',0),('S2_to_IC2','IC2',0),('S3_to_IC3','IC3',0),('S4_to_AC','AC',0),('IC1_to_S2','IC1',1),('IC2_to_S3','IC2',1),('IC3_to_S4','IC3',1),('AC_outlet','AC',1)):
        meets(runs[run][0][-1 if k_==0 else 0],noz[cool][k_],.001,run)
    for run,tag in (('IC1_to_S2','S2'),('IC2_to_S3','S3'),('IC3_to_S4','S4')): meets(runs[run][0][-1],(g4_stage(tag)[3],)+tuple(runs[run][0][-1][1:]),.001,run+' eye')
    assert abs(runs['AC_outlet'][0][-1][1]-H)<1e-6 and abs(runs['AC_outlet'][0][-1][2])<1e-6
    # Pipes keep apart: air runs from each other, air from water and oil.
    air=list(runs)+['Blowoff_branch','Inlet_duct']; worst=9
    wet=[k for k in PIPES if k not in air]
    for i,a_ in enumerate(air):
        pa,ra=PIPES[a_][0]; sa=g4_samples(pa)
        for c_ in air[i+1:]+wet:
            if {a_,c_}=={'AC_outlet','Blowoff_branch'}: continue
            pc,rc_=PIPES[c_][0]; d=min((p_-q_).length for p_ in sa for q_ in g4_samples(pc))-ra-rc_; worst=min(worst,d)
            assert d>=.02,('pipes touch',a_,c_,round(d,3))
    py,pz=g4_pinion('A'); assert math.hypot(py-y,pz)-.58-.24>=.03,('inlet duct to motor frame',math.hypot(py-y,pz))
    clear(b,[('Coupling_guard','S1_volute_casing'),('Coupling_guard','S4_volute_casing'),('Filter_leg','Motor_frame'),('Filter_house','S1_volute'),
             ('Gear_case_lower','S3_volute'),('Gear_case_lower','S2_volute'),('Lube_console','Gear_case_lower'),('Control_cabinet','Lube_console'),('Silencer','AC_channel_head'),
             ('Terminal_box','Motor_foot'),('IC1','IC2'),('IC3','AC'),('IC2','S2_volute'),('IC3','S3_volute'),('Silencer','Check_valve'),('Control_cabinet','Terminal_box')],.02)
    check_electrics_inboard(b,('Control_cabinet','HMI_screen','Cabinet_','Terminal_'),('Trench_cover',))
    print('COMPRESSOR_G4 bull %.0f rpm PD %.2f m (pitch-line %.0f m/s); pinions A %.0f rpm, B %.0f rpm; stage ratio %.3f x4 = %.1f; stages (tip m/s, head coeff, out C) %s; shaft %.0f kW, electrical %.0f kW, FAD %.0f m3/min at 10 bar g, %.2f kW per m3/min; isothermal efficiency %.0f%%; pipe min gap %.3f m'%(
        g['MOTOR_RPM'],g['BULL_PD'],plv,speeds['A'],speeds['B'],ratio,ratio**4,stages,shaft,elec,g['FAD'],elec/g['FAD'],100*iso/elec,worst))

def compressor_g4(b):
    PIPES.clear()
    g4_base_drive(b); ends=g4_gear_case_stages(b); g4_filter_house(b); noz=g4_coolers(b); runs=g4_air(b,ends,noz); g4_water_services(b)
    recolor(b,[t+'_volute' for t in G4['STAGE']],stainless,only=blue)
    recolor(b,('',),cable_black,only=dark)
    bpy.context.view_layer.update(); check_g4(b,ends,noz,runs)
    drop(b,medium=('Cowl_grille','Frame_band','Breather','Cabinet_handle','Cabinet_seam','Supply_valve_handwheel','Isolating_valve_handwheel','Air_outlet_bore',
                   'Header_post','Pressure_transmitter','Check_valve_cover','Silencer_inlet','Dock_post','IC1_drain','IC2_drain','IC3_drain','AC_drain'),
         far_=('Motor_foot','Guard_foot','Skid_cross','Hood_cheek','Filter_leg','IC1_saddle','IC2_saddle','IC3_saddle','AC_saddle','Header_stand','Oil_','Silencer_leg',
               'Outlet_post','Discharge_post','Blowoff_actuator','IGV_actuator','Terminal_pedestal','Relief_valve','Supply_valve','Cabinet_status_strip','IC1_water','IC2_water','IC3_water','AC_water',
               'S1_bearing_housing','S2_bearing_housing','S3_bearing_housing','S4_bearing_housing','Split_flange','Bull_end_cover','Filter_outlet_flange'))
    report_tris(b)

BUILD={'compressor_g1':compressor_g1,'compressor_g2':compressor_g2,'compressor_g3':compressor_g3,'compressor_g4':compressor_g4}
MARKERS={'compressor_g1':{'Beam_pivot':(G1['XC'],G1['YP'],0),'Blast_valve_wheel':(3.15,1.60,0)},
         'compressor_g2':{'Stop_valve_wheel':(3.62,1.42,G2['ZR']),'Computer_console':(-2.91,1.48,2.05),'Supply_valve_wheel':(.84,.98,2.60)},
         'compressor_g3':{'Stack_light':(-2.75,2.20,2.42),'Isolator_handle':(-2.22,1.36,2.62),'Blowoff_silencer_top':(2.90,4.17,.60)},
         'compressor_g4':{'HMI':(-2.90,1.45,2.19),'Bull_gear_case':(-.90,2.40,0),'Blowoff_silencer_top':(3.60,4.47,1.30)}}
export_candidate(BUILD[SPEC['id']],{**port_markers(),**MARKERS[SPEC['id']]})
