"""Shared bootstrap, parts and export for candidate module builders.

Exec this file from a family builder, then call export_candidate():

    from pathlib import Path
    import sys
    project=sys.argv[sys.argv.index('--project')+1]
    exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

It runs the power helper chain (arguments, Build class, curved geometry, shared texture maps),
finds this --kind in tools/candidates/*.json (SPEC, FAMILY), renames the helper materials for the
family's game factory, and adds parts. export_candidate() checks port markers, bounds, moving-group
pivots and budgets before writing <id>.glb, <id>.blend and <id>_metrics.json.
Coordinates are Godot metres everywhere: X east, Y up, Z south; xyz() converts to Blender.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
_power_source=Path(project,'tools/blender/power_builder.py').read_text()
exec(compile(_power_source.split('\ndef coking(b):')[0],'power_shared','exec'))

TILE=2.0

def _find_spec(kind):
    for path in sorted(Path(project,'tools/candidates').glob('*.json')):
        family=json.loads(path.read_text())
        for entry in family['candidates']:
            if entry['id']==kind: return family,entry
    raise SystemExit('No candidate spec in tools/candidates for --kind '+kind)
FAMILY,SPEC=_find_spec(a.kind)
FACTORY=FAMILY['factory']
HALF_X=SPEC['footprint'][0]*TILE/2
HALF_Z=SPEC['footprint'][1]*TILE/2

# The game's factories bind shared maps by material name, so each family keeps its own names.
_SCHEMES={
    'power':{'iron':'Power_Iron','brick':'Power_Brick','refractory':'Power_Stone','blue':'Power_Blue','dark':'Power_Soot','wood':'Power_Timber','copper':'Power_Copper','concrete':'Power_Concrete','ember':'Power_Hot','brown':'Power_Brown'},
    'retort':{'iron':'Retort_Fittings','brick':'Retort_Brick','refractory':'Retort_Stone','blue':'Retort_Blue','dark':'Retort_Soot','wood':'Retort_Timber','copper':'Retort_Copper','concrete':'Retort_Concrete','ember':'Retort_Ember','brown':'Retort_Brown'},
    'workshop':{'iron':'Workshop_Iron','brick':'Workshop_Brick','refractory':'Workshop_Stone','blue':'Workshop_Paint','dark':'Workshop_Soot','wood':'Workshop_Timber','copper':'Workshop_Copper','concrete':'Workshop_Concrete','ember':'Workshop_Hot_Grate','brown':'Workshop_Brown'},
}
_PREFIX={'power':'Power','retort':'Retort','workshop':'Workshop'}[FACTORY]
for _var,_name in _SCHEMES[FACTORY].items(): globals()[_var].name=_name
roof=mat('Workshop_Reclaimed_Roof' if FACTORY=='workshop' else _PREFIX+'_Roof',(0.16,0.19,0.175),0.91,0.15)

def paint(name,rgb,roughness=.6,metallic=.3):
    """A new family material, e.g. paint('Cladding',(.42,.45,.44)). Unbound: no shared maps."""
    return mat(_PREFIX+'_'+name,rgb,roughness,metallic)

def glow(name,rgb,strength=3.0):
    """Emissive family material for lamps, beacons and screens."""
    m=mat(_PREFIX+'_'+name,rgb,.4,0); bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Emission Color'].default_value=(*rgb,1); bs.inputs['Emission Strength'].default_value=strength
    return m

# Grade accents (see .asset-image/batches/modules-1/GRADE-LANGUAGE.md). Each one used costs a surface.
safety_yellow=paint('SafetyYellow',(.90,.42,.0),.5,0)       # RAL 1003 signal yellow
signal_red=paint('SignalRed',(.26,.013,.010),.5,0)         # deep fire red (about sRGB .55/.12/.10), muted on purpose
cable_black=paint('CableBlack',(.02,.02,.022),.55,0)
brass=paint('Brass',(.78,.56,.22),.3,.9)
cabinet_grey=paint('CabinetGrey',(.15,.16,.16),.5,0)        # darker grey: lighter values render near-white in game light
beacon_green=glow('BeaconGreen',(.05,.9,.2))
beacon_amber=glow('BeaconAmber',(1.0,.45,.0))
beacon_red=glow('BeaconRed',(1.0,.05,.03))
led_teal=glow('LedTeal',(.0,.62,.58),1.1)                 # lower strength so it reads teal, not white
stainless=paint('Stainless',(.72,.73,.74),.22,.9)           # TL5 polished stainless; the factory keeps it silver
robot_orange=paint('RobotOrange',(.95,.30,.02),.45,0)       # TL5 robot arms and manipulators
glass=paint('Glass',(.62,.74,.76),.05,0)                    # the only transparent material the candidate test accepts
glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.25
if hasattr(glass,'surface_render_method'): glass.surface_render_method='BLENDED'
if hasattr(glass,'blend_method'): glass.blend_method='BLEND'

# ---------------------------------------------------------------- geometry helpers
AXES={'x':Vector((1,0,0)),'y':Vector((0,1,0)),'z':Vector((0,0,1))}

def lod_pick(b,near,medium,far):
    return {'near':near,'medium':medium,'far':far}[b.lod]

def circle_frame(axis):
    """Two unit vectors spanning the plane at right angles to an axis letter."""
    return {'x':(Vector((0,1,0)),Vector((0,0,1))),'y':(Vector((1,0,0)),Vector((0,0,1))),'z':(Vector((1,0,0)),Vector((0,1,0)))}[axis]

def rounded_path(points,radius,steps):
    """Polyline with quadratic fillets at every inner corner (no pinched elbows)."""
    out=[tuple(points[0])]
    for i in range(1,len(points)-1):
        p=Vector(points[i]); before=Vector(points[i-1]); after=Vector(points[i+1])
        distance=min(radius,(before-p).length*.45,(after-p).length*.45)
        start=p+(before-p).normalized()*distance; end=p+(after-p).normalized()*distance
        for j in range(steps+1):
            t=j/steps; out.append(tuple((1-t)**2*start+2*(1-t)*t*p+t*t*end))
    out.append(tuple(points[-1])); return out

def lean_tube(b,name,points,radius,sides,m=None,caps=True):
    """Solid tube (outer wall only, optional end caps) with a parallel-transported cross-section."""
    verts=[]; previous_u=None
    for j,point in enumerate(points):
        p=Vector(point); tangent=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(0,j-1)])).normalized()
        u=previous_u-tangent*previous_u.dot(tangent) if previous_u is not None else tangent.cross(Vector((0,1,0)))
        if u.length<.01: u=tangent.cross(Vector((1,0,0)))
        u.normalize(); v=tangent.cross(u).normalized(); previous_u=u.copy()
        for i in range(sides): verts.append(tuple(p+(u*math.cos(i*math.tau/sides)+v*math.sin(i*math.tau/sides))*radius))
    faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i) for j in range(len(points)-1) for i in range(sides)]
    if caps: faces+=[tuple(range(sides-1,-1,-1)),tuple((len(points)-1)*sides+i for i in range(sides))]
    return surface(b,name,verts,faces,m or iron,True)

def pipe(b,name,points,r,m=None,bend=None,wall=None,hollow=False,sides=None):
    """Pipe along a polyline with filleted bends (bend radius defaults to 2.5 r).

    Solid and lean by default; hollow=True only where an open bore is visible (a port mouth)."""
    bend=max(r*2.5,.10) if bend is None else bend
    path=rounded_path(points,bend,lod_pick(b,6,3,1))
    if hollow: return tube(b,name,path,r,wall or max(.012,min(.04,r*.18)),m or iron)
    sides=sides or (lod_pick(b,16,10,6) if r>=.12 else lod_pick(b,10,8,6))
    return lean_tube(b,name,path,r,sides,m)

def circle_points(center,axis,r,n,phase=0.0):
    u,v=circle_frame(axis); c=Vector(center)
    return [tuple(c+(u*math.cos(phase+i*math.tau/n)+v*math.sin(phase+i*math.tau/n))*r) for i in range(n)]

def bolt_circle(b,name,center,axis,r,count=8,bolt_r=.028,length=.06,m=None):
    if b.lod!='near': return
    for p in circle_points(center,axis,r,count,math.pi/count):
        b.cyl(name,p,bolt_r,length,m or iron,axis=axis,n=6)

def flange(b,name,center,axis,r,thickness=.06,bolts=8,m=None):
    """Bolted flange disc; bolts only at near LOD."""
    b.cyl(name,center,r,thickness,m or iron,axis=axis,n=lod_pick(b,16,12,8))
    if bolts: bolt_circle(b,name+'_bolt',center,axis,r*.78,bolts,max(.018,r*.09),thickness+.03,m)

def annulus(b,name,center,axis,inner,outer,depth,m=None,n=None):
    """Rectangular-section ring (flywheel rims, tyres, bands)."""
    n=n or lod_pick(b,40,24,12); u,v=circle_frame(axis); c=Vector(center); a_=AXES[axis]
    verts=[]
    for side in [-depth/2,depth/2]:
        for r in [inner,outer]:
            for i in range(n): verts.append(tuple(c+a_*side+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*r))
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
    return surface(b,name,verts,faces,m or iron)

def spoked_wheel(b,name,center,axis,r,rim_depth,rim_width,spokes=6,hub_r=None,spoke_w=None,m=None):
    """Flywheel or pulley: rim, hub and straight spokes in the plane at right angles to axis."""
    m=m or iron; hub_r=hub_r or max(.08,r*.16); spoke_w=spoke_w or max(.04,r*.08)
    annulus(b,name+'_rim',center,axis,r-rim_depth,r,rim_width,m)
    b.cyl(name+'_hub',center,hub_r,rim_width*1.15,m,axis=axis,n=lod_pick(b,20,12,8))
    for p in circle_points(center,axis,r-rim_depth*.5,spokes):
        b.beam(name+'_spoke',center,p,spoke_w,m)

def handwheel(b,name,center,axis,r=.16,m=None):
    """Valve handwheel with a rim ring, three spokes and a hub. axis 'x', 'y' or 'z'."""
    m=m or iron; n=lod_pick(b,12,8,6); pts=circle_points(center,axis,r,n)
    for i in range(n): b.beam(name+'_rim',pts[i],pts[(i+1)%n],.035,m)
    for p in circle_points(center,axis,r,3): b.beam(name+'_spoke',center,p,.028,m)
    b.cyl(name+'_hub',center,.05,.08,m,axis=axis,n=8)

def valve(b,name,center,pipe_axis,r,stem='y',stem_length=None,wheel_r=None,m=None):
    """Gate/globe valve body on a pipe run, with bonnet, stem and handwheel."""
    m=m or iron; c=Vector(center); s=AXES[stem]; stem_length=stem_length or max(.25,r*3.2)
    b.cyl(name+'_body',tuple(c),r*1.45,r*3.0,m,axis=pipe_axis,n=lod_pick(b,12,8,6))
    for side in [-1,1]: flange(b,name+'_end',tuple(c+AXES[pipe_axis]*side*r*1.55),pipe_axis,r*1.6,.05,6 if r>.05 else 0,m)
    b.cyl(name+'_bonnet',tuple(c+s*r*1.9),r*.9,r*1.6,m,axis=stem,n=lod_pick(b,12,8,6))
    b.cyl(name+'_stem',tuple(c+s*(r*1.9+stem_length/2)),.018,stem_length,m,axis=stem,n=6)
    handwheel(b,name+'_handwheel',tuple(c+s*(r*1.9+stem_length)),stem,wheel_r or max(.12,r*2.2),m)

def gauge(b,name,center,facing,r=.10,stem=.12,m=None,face=None):
    """Dial gauge facing +/- along an axis: facing is e.g. 'z', '-z', 'x' or '-x'."""
    m=m or iron; sign=-1 if facing.startswith('-') else 1; axis=facing[-1]; n=AXES[axis]*sign; c=Vector(center)
    pipe(b,name+'_siphon',[tuple(c-n*stem),tuple(c-n*.02)],.016,m)
    b.cyl(name+'_case',tuple(c),r,.06,m,axis=axis,n=lod_pick(b,12,8,6))
    b.cyl(name+'_face',tuple(c+n*.032),r*.84,.008,face or refractory,axis=axis,n=lod_pick(b,12,8,6))
    if b.lod=='near':
        u,v=circle_frame(axis); b.beam(name+'_needle',tuple(c+n*.04),tuple(c+n*.04+(u+v).normalized()*r*.6),.008,dark)

def column(b,name,x,z,y0,y1,size=.24,m=None,base=True):
    m=m or iron
    plate(b,name,(x,(y0+y1)/2,z),(size,y1-y0,size),m)
    if base:
        plate(b,name+'_base',(x,y0+.02,z),(size*1.8,.04,size*1.8),m)
        if b.lod=='near':
            for dx in [-size*.62,size*.62]:
                for dz in [-size*.62,size*.62]: b.cyl(name+'_anchor',(x+dx,y0+.06,z+dz),.018,.04,m,n=6)

def i_beam(b,name,p,q,depth=.30,width=.16,m=None):
    """Axis-aligned I-section between two points that differ along exactly one axis."""
    m=m or iron; p=Vector(p); q=Vector(q); d=q-p
    along=max(range(3),key=lambda i:abs(d[i])); length=abs(d[along]); mid=(p+q)/2
    if along==1:
        for off in [-width/2+.012,width/2-.012]: b.box(name+'_flange',(mid.x+off,mid.y,mid.z),(.024,length,depth),m,bevel=.004)
        b.box(name+'_web',tuple(mid),(width,length,.018),m,bevel=.004)
        return
    if along==0:
        for off in [-depth/2+.012,depth/2-.012]: b.box(name+'_flange',(mid.x,mid.y+off,mid.z),(length,.024,width),m,bevel=.004)
        b.box(name+'_web',tuple(mid),(length,depth,.018),m,bevel=.004)
    else:
        for off in [-depth/2+.012,depth/2-.012]: b.box(name+'_flange',(mid.x,mid.y+off,mid.z),(width,.024,length),m,bevel=.004)
        b.box(name+'_web',tuple(mid),(.018,depth,length),m,bevel=.004)

def ladder(b,name,x,z,y0,y1,facing='z',width=.46,m=None):
    """Fixed ladder; facing is the axis the climber faces ('x' or 'z'). Rungs every 0.28 m."""
    m=m or iron; side=AXES['x' if facing=='z' else 'z']
    for s in [-width/2,width/2]:
        base=Vector((x,y0,z))+side*s; top=Vector((x,y1+1.0,z))+side*s
        b.beam(name+'_stile',tuple(base),tuple(top),.05,m)
    if b.lod=='far': return
    y=y0+.28
    while y<y1+.9:
        p=Vector((x,y,z)); b.beam(name+'_rung',tuple(p-side*width/2),tuple(p+side*width/2),.028,m); y+=.28

def handrail(b,name,points,y,height=1.05,m=None,post_spacing=1.6):
    """Guard rail along a polyline at deck level y: posts, knee rail and top rail."""
    m=m or iron; pts=[Vector((p[0],y,p[1])) for p in points]
    for i in range(len(pts)-1):
        a_,c=pts[i],pts[i+1]; length=(c-a_).length; count=max(1,math.ceil(length/post_spacing))
        for k in range(count+1):
            p=a_+(c-a_)*(k/count); b.beam(name+'_post',tuple(p),tuple(p+Vector((0,height,0))),.045,m)
        for h in ([height,height*.5] if b.lod!='far' else [height]):
            b.beam(name+'_rail',tuple(a_+Vector((0,h,0))),tuple(c+Vector((0,h,0))),.04,m)

def platform(b,name,x0,x1,z0,z1,y,m=None,thickness=.06):
    m=m or iron
    plate(b,name+'_deck',((x0+x1)/2,y-thickness/2,(z0+z1)/2),(x1-x0,thickness,z1-z0),m)
    if b.lod=='near':
        for z in [z0,z1]: b.box(name+'_edge',((x0+x1)/2,y-.07,z),(x1-x0,.10,.02),m,bevel=.004)
        for x in [x0,x1]: b.box(name+'_edge',(x,y-.07,(z0+z1)/2),(.02,.10,z1-z0),m,bevel=.004)

def riveted_band(b,name,center,axis,r,width=.08,rivets=24,m=None):
    m=m or iron; c=Vector(center); a_=AXES[axis]
    tube(b,name,[tuple(c-a_*width/2),tuple(c+a_*width/2)],r,.02,m)
    if b.lod=='near':
        for p in circle_points(center,axis,r+.006,rivets): b.lump(name+'_rivet',p,(.022,.022,.022),m)

def pillow_block(b,name,center,axis,shaft_r,m=None,foot_to=None):
    """Split plain bearing around a shaft, with a cap, bolts and an oil cup; optional foot down to y."""
    m=m or iron; c=Vector(center); u,v=circle_frame(axis)
    b.cyl(name+'_housing',tuple(c),shaft_r*1.9,shaft_r*3.0,m,axis=axis,n=lod_pick(b,16,12,8))
    up=Vector((0,1,0))
    plate(b,name+'_cap',tuple(c+up*shaft_r*1.95),((shaft_r*3.0 if axis=='x' else shaft_r*5.2),shaft_r*.7,(shaft_r*5.2 if axis=='x' else shaft_r*3.0)),m)
    if b.lod!='far': b.cyl(name+'_oil_cup',tuple(c+up*shaft_r*2.6),.035,.08,m,n=8)
    if foot_to is not None:
        h=c.y-shaft_r*1.5-foot_to
        plate(b,name+'_pedestal',(c.x,foot_to+h/2,c.z),((shaft_r*2.6 if axis=='x' else shaft_r*4.4),h,(shaft_r*4.4 if axis=='x' else shaft_r*2.6)),m)

def belt(b,name,c1,r1,c2,r2,axis,width=.10,thickness=.012,m=None,segments=None):
    """Open flat belt around two parallel pulleys whose axes run along `axis`.

    segments: points per pulley arc (default 18/10/6 by LOD); lower it for small pulleys."""
    m=m or dark; u,v=circle_frame(axis); a_=AXES[axis]
    p1=Vector(c1); p2=Vector(c2)
    to2=Vector(((p2-p1).dot(u),(p2-p1).dot(v))); dist=to2.length; base=math.atan2(to2.y,to2.x)
    # External tangents: contact normals sit at base +/- (90deg - gamma), so the larger pulley wraps more.
    gamma=math.asin(max(-1,min(1,(r1-r2)/dist)))
    n=segments or lod_pick(b,18,10,6); loop=[]
    def pt(center,r,angle): return Vector(center)+(u*math.cos(angle)+v*math.sin(angle))*r
    a_start=base+math.pi/2-gamma; a_end=base+3*math.pi/2+gamma
    for i in range(n+1): loop.append((pt(p1,r1,a_start+(a_end-a_start)*i/n),a_start+(a_end-a_start)*i/n,p1))
    b_start=base-math.pi/2+gamma; b_end=base+math.pi/2-gamma
    for i in range(n+1): loop.append((pt(p2,r2,b_start+(b_end-b_start)*i/n),b_start+(b_end-b_start)*i/n,p2))
    verts=[]
    for point,angle,center in loop:
        outward=(u*math.cos(angle)+v*math.sin(angle))
        for off in [0,thickness]:
            for s in [-width/2,width/2]: verts.append(tuple(point+outward*off+a_*s))
    k=len(loop); faces=[]
    for i in range(k):
        j=(i+1)%k; q=i*4; t=j*4
        faces.extend([(q,q+1,t+1,t),(q+2,t+2,t+3,q+3),(q,t,t+2,q+2),(q+1,q+3,t+3,t+1)])
    return surface(b,name,verts,faces,m)

def brick_pier(b,name,x,z,y0,y1,sx,sz,m=None,coping=True):
    m=m or brick
    plate(b,name,(x,(y0+y1)/2,z),(sx,y1-y0,sz),m)
    if coping: plate(b,name+'_coping',(x,y1+.04,z),(sx+.08,.08,sz+.08),refractory)

def _up_frames(path):
    """Parallel-transported side vectors along a polyline, starting from the one pointing most upward."""
    frames=[]; previous=None
    for j,point in enumerate(path):
        t=(Vector(path[min(j+1,len(path)-1)])-Vector(path[max(0,j-1)])).normalized()
        if previous is None:
            u=t.cross(Vector((0,1,0)))
            if u.length<.01: u=t.cross(Vector((1,0,0)))
            u.normalize(); v=t.cross(u).normalized()
            n=v if v.y>=0 else -v
        else:
            n=previous-t*previous.dot(t); n.normalize()
        frames.append(n); previous=n
    return frames

def striped_cable(b,name,points,r=.03,tracer=True):
    """Black power cable with a yellow tracer line along its top (G4 accent). Drops the tracer at far LOD."""
    path=rounded_path(points,max(r*5,.10),lod_pick(b,4,2,1))
    lean_tube(b,name,path,r,lod_pick(b,8,6,4),cable_black)
    if tracer and b.lod!='far':
        frames=_up_frames(path)
        stripe=[tuple(Vector(p)+n*r*.82) for p,n in zip(path,frames)]
        lean_tube(b,name+'_tracer',stripe,r*.3,lod_pick(b,5,4,3),safety_yellow)

def hazard_band(b,name,center,axis,r,width,count=6):
    """Alternating yellow and black rings round a post, guard or drum (G4 accent)."""
    c=Vector(center); a_=AXES[axis]; step=width/count
    for i in range(count if b.lod!='far' else 2):
        s0=-width/2+step*(i+.5) if b.lod!='far' else -width/4+width/2*i
        b.cyl(name,tuple(c+a_*s0),r,step if b.lod!='far' else width/2,safety_yellow if i%2==0 else cable_black,axis=axis,n=lod_pick(b,12,8,6))

def stack_light(b,name,base,lamps=('green','amber','red'),pole=.45):
    """Signal tower: pole and stacked emissive lamps (G4/G5 accent)."""
    x,y,z=base; colours={'green':beacon_green,'amber':beacon_amber,'red':beacon_red,'teal':led_teal}
    b.cyl(name+'_pole',(x,y+pole/2,z),.018,pole,iron,n=6)
    for i,lamp in enumerate(lamps):
        b.cyl(name+'_lamp',(x,y+pole+.045+i*.085,z),.045,.075,colours[lamp],n=lod_pick(b,12,8,6))

def fire_point(b,name,base,facing='z',extinguishers=1):
    """Small, recognisable fire point (TL3+ accent): steel post, red sign plate and wall-bracket extinguishers.

    base is the post foot (Godot metres); facing is the axis the sign faces ('x', '-x', 'z' or '-z')."""
    x,y,z=base; sign=-1 if facing.startswith('-') else 1; ax=facing[-1]
    out=Vector((sign,0,0)) if ax=='x' else Vector((0,0,sign)); side=Vector((0,0,1)) if ax=='x' else Vector((1,0,0))
    b.box(name+'_post',(x,y+.60,z),(.06,1.20,.06),iron,bevel=.005)
    plate_size=(.03,.24,.34) if ax=='x' else (.34,.24,.03)
    c=Vector((x,y+1.08,z))+out*.05; b.box(name+'_sign',tuple(c),plate_size,signal_red,bevel=.004)
    if b.lod=='near':
        bar=(.035,.06,.20) if ax=='x' else (.20,.06,.035)
        b.box(name+'_sign_bar',tuple(c+out*.02),bar,cabinet_grey,bevel=.002)
    for i in range(extinguishers):
        e=Vector((x,y,z))+out*.14+side*(i-(extinguishers-1)/2)*.22
        b.cyl(name+'_extinguisher',(e.x,y+.52,e.z),.075,.46,signal_red,n=lod_pick(b,12,8,6))
        b.cyl(name+'_extinguisher_shoulder',(e.x,y+.78,e.z),.055,.06,signal_red,n=lod_pick(b,10,8,6))
        if b.lod!='far':
            b.cyl(name+'_extinguisher_valve',(e.x,y+.84,e.z),.028,.07,cable_black,n=6)
            b.box(name+'_extinguisher_bracket',(e.x-out.x*.08,y+.62,e.z-out.z*.08),(.16 if ax=='z' else .03,.04,.03 if ax=='z' else .16),iron,bevel=.003)

# ---------------------------------------------------------------- contract and export
_DIRECTION={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}

def port_position(port):
    """Godot position of a spec port's marker: middle of its edge tile, on the footprint edge."""
    w,h=SPEC['footprint']; i,j=port['offset']; dx,dz=_DIRECTION[port['direction']]
    return ((i+.5)*TILE-w+dx,float(port['height']),(j+.5)*TILE-h+dz)

def port_markers():
    return {'Port_'+p['id']:port_position(p) for p in SPEC['ports']}

def _check_markers(markers):
    expected=port_markers()
    extra=[name for name in markers if name.startswith('Port_') and name not in expected]
    assert not extra,'Port markers not in the spec: '+', '.join(extra)
    for name,point in expected.items():
        assert name in markers,'Missing port marker '+name
        assert (Vector(markers[name])-Vector(point)).length<.001,(name,markers[name],point)

def _check_bounds(objects,below_ground,tolerance):
    top=float(SPEC['height_max']); lo=[9e9,9e9,9e9]; hi=[-9e9,-9e9,-9e9]; problems=[]
    for ob in objects:
        rule=next((r for r in below_ground if ob.name.startswith(r[0]) or ob.get('assembly')==r[0]),None)
        matrix=ob.matrix_world
        for vertex in ob.data.vertices:
            p=matrix@vertex.co; x,y,z=p.x,p.z,-p.y
            lo=[min(lo[0],x),min(lo[1],y),min(lo[2],z)]; hi=[max(hi[0],x),max(hi[1],y),max(hi[2],z)]
            floor=-tolerance
            if rule and rule[2][0]<=x<=rule[2][1] and rule[3][0]<=z<=rule[3][1]: floor=rule[1]
            if abs(x)>HALF_X+tolerance or abs(z)>HALF_Z+tolerance or y<floor or y>top+tolerance:
                problems.append('%s at (%.3f, %.3f, %.3f)'%(ob.name,x,y,z)); break
    assert not problems,'Geometry outside the footprint/height envelope: '+'; '.join(problems[:12])
    return {'min':[round(v,3) for v in lo],'max':[round(v,3) for v in hi]}

TRIANGLE_ALLOWANCE=1.2

def export_candidate(build,markers,pivots=None,parents=None,below_ground=(),omit_prefixes=('Internal_',),edge_tolerance=.02,review_views=None):
    """Build three LODs, check them, and write <id>.glb/.blend/_metrics.json into --output.

    build(b): authors one LOD. Tag moving parts with moving(b,group,pivot,fn).
    markers: every spec port (use port_markers()) plus optional named anchors.
    pivots: group -> Godot pivot; defaults to the pivots recorded by moving().
    parents: optional child group -> parent group for nested moving groups.
    below_ground: (object-name prefix or group, lowest y, (xmin,xmax), (zmin,zmax)) allowances.
    omit_prefixes: editable objects left out of the runtime model (hidden internals).
    """
    name=SPEC['id']; static=FAMILY['static_group']; budget=SPEC['budget']
    # moving() records pivots while each LOD is built, so read them after building.
    pivots=PIVOTS if pivots is None else pivots; parents=parents or {}
    _check_markers(markers)
    runtime=[]; editable=[]; report={}; roots={}
    for lod in ['near','medium','far']:
        random.seed(1509); b=Build(lod); editable.append(b.col); build(b)
        bpy.context.view_layer.update()
        objects=[ob for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith(tuple(omit_prefixes))]
        bounds=_check_bounds(objects,below_ground,edge_tolerance)
        groups={}
        for ob in objects: groups.setdefault(ob.get('assembly','Static'),[]).append(ob)
        moving_groups=[g for g in groups if g!='Static']
        assert not (FACTORY=='retort' and moving_groups),'The retort factory cannot animate moving groups: '+', '.join(moving_groups)
        for group in moving_groups: assert group in pivots,'Moving group without a pivot: '+group
        triangles=0; surfaces=0; group_report={}
        for group,members in groups.items():
            bpy.ops.object.select_all(action='DESELECT'); copies=[]
            for original in members:
                ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
            bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
            ob.name=(static if group=='Static' else group)+'_'+lod
            bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
            assert not ob.data.validate(),'Invalid mesh %s %s'%(group,lod)
            ob.data.calc_loop_triangles(); tris=len(ob.data.loop_triangles)
            triangles+=tris; surfaces+=len(ob.data.materials); group_report[group]=tris
            if group!='Static':
                if group not in roots:
                    root=bpy.data.objects.new(group,None); scene.collection.objects.link(root)
                    root.location=xyz(pivots[group]); roots[group]=root; runtime.append(root)
                pivot=Vector(xyz(pivots[group]))
                for vertex in ob.data.vertices: vertex.co-=pivot
                ob.parent=roots[group]
            runtime.append(ob)
        report[lod]={'triangles':triangles,'surfaces':surfaces,'groups':group_report,'bounds':bounds}
    for child,parent in parents.items():
        assert child in roots and parent in roots,'Nested group missing: %s -> %s'%(child,parent)
        roots[child].parent=roots[parent]
        roots[child].location=Vector(xyz(pivots[child]))-Vector(xyz(pivots[parent]))
    for lod in ['near','medium','far']:
        # Triangle budgets may run up to 20 % over: textures are baked later. Surface limits are strict.
        assert report[lod]['triangles']<=int(budget[lod]*TRIANGLE_ALLOWANCE),'%s LOD over budget: %d > %d'%(lod,report[lod]['triangles'],int(budget[lod]*TRIANGLE_ALLOWANCE))
        assert report[lod]['surfaces']<=budget['surfaces'],'%s LOD has %d surfaces > %d'%(lod,report[lod]['surfaces'],budget['surfaces'])
    assert report['near']['triangles']>report['medium']['triangles']>report['far']['triangles'],'LOD triangles must strictly decrease: %s'%report
    for marker,point in markers.items():
        ob=bpy.data.objects.new(marker,None); scene.collection.objects.link(ob); ob.location=xyz(point); runtime.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime: ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0]
    bpy.ops.export_scene.gltf(filepath=str(Path(a.output,name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
    for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
    for col in editable: col.hide_render=col!=editable[0]; col.hide_viewport=col!=editable[0]
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,name+'.blend')))
    metrics={'id':name,'family':FAMILY['family'],'factory':FACTORY,'footprint':SPEC['footprint'],'height_max':SPEC['height_max'],
             'budget':budget,'markers':{k:[round(c,4) for c in v] for k,v in markers.items()},'pivots':{k:[round(c,4) for c in v] for k,v in pivots.items() if k in roots},**report}
    Path(a.output,name+'_metrics.json').write_text(json.dumps(metrics,indent=2))
    print('CANDIDATE_ASSET_COMPLETE',name,json.dumps({lod:{'triangles':report[lod]['triangles'],'surfaces':report[lod]['surfaces']} for lod in ['near','medium','far']}))
