"""Shared bootstrap, parts and export for candidate module builders.

Exec this file from a family builder, then call export_candidate():

    from pathlib import Path
    import sys
    project=sys.argv[sys.argv.index('--project')+1]
    exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))

It runs the power helper chain (arguments, Build class, curved geometry, shared texture maps),
finds this --kind in tools/candidates/*.json (SPEC, FAMILY), takes every material from
data/catalog/style_tokens.json (named for the family's game factory), and adds parts.
export_candidate() emits the class fitting at every port, then checks port markers and fittings,
bounds, moving-group pivots, budgets, and the materials against the spec's tech_level before writing
<id>.glb, <id>.blend and <id>_metrics.json. A style problem fails the export. A family that was built
before the rules existed opts out with "style_enforcement": "report" in its spec file; its problems are
then recorded in the metrics instead.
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
sys.path.insert(0,str(Path(project,'tools')))
import asset_contract
sys.path.insert(0,str(Path(project,'tools/blender')))
import contract_checks
SOURCE_SPEC=SPEC
import asset_motion
_contract_errors=asset_contract.port_problems(SPEC,json.loads(Path(project,'data/catalog/style_tokens.json').read_text()))+asset_contract.contract_problems(SPEC,FAMILY)+asset_motion.problems(SPEC)
assert not _contract_errors,'; '.join(_contract_errors)
SPEC=dict(SPEC, ports=asset_contract.ports(SPEC, json.loads(Path(project,'data/catalog/style_tokens.json').read_text())))
ACCEPTANCE=asset_contract.acceptance(SOURCE_SPEC,FAMILY)
SWITCH_GROUPS=asset_contract.switch_groups(SOURCE_SPEC)   # optional pieces shown by state (switch_parts)
FACTORY=FAMILY['factory']
HALF_X=SPEC['footprint'][0]*TILE/2
HALF_Z=SPEC['footprint'][1]*TILE/2

# ---------------------------------------------------------------- materials from the style tokens
# Every material comes from data/catalog/style_tokens.json. The game's factories bind shared maps by
# material name, so the token table also carries each material's name per factory (factory_names).
sys.path.insert(0,str(Path(project,'tools/blender')))
import tokens as _token_module
TOKENS=_token_module.load(project)
TECH_LEVEL=SPEC.get('tech_level'); INDUSTRY=SPEC.get('industry')
STRICT=FAMILY.get('style_enforcement','strict')=='strict'   # strict unless the family file opts out with "report"
STYLE_PROBLEMS=[]   # rule breaks noticed while building; export_candidate() adds its own and fails on them when STRICT
_PREFIX=_token_module.PREFIXES[FACTORY]

def _apply_token(m,token):
    """Name, tag and colour a Blender material from its token. Texture nodes the helper chain wired stay."""
    entry=TOKENS.material(token); bs=m.node_tree.nodes.get('Principled BSDF')
    m.name=TOKENS.factory_name(token,FACTORY); m['token']=token
    bs.inputs['Base Color'].default_value=(*entry['albedo'],1)
    bs.inputs['Roughness'].default_value=entry['roughness']; bs.inputs['Metallic'].default_value=entry['metallic']
    if 'emission' in entry:
        bs.inputs['Emission Color'].default_value=(*entry['emission'],1); bs.inputs['Emission Strength'].default_value=entry['emission_strength']
    if 'alpha' in entry:
        bs.inputs['Alpha'].default_value=entry['alpha']
        if hasattr(m,'surface_render_method'): m.surface_render_method='BLENDED'
        if hasattr(m,'blend_method'): m.blend_method='BLEND'
    return m

# Shared library: adopt the helper chain's textured materials (iron, brick, ...) and create the rest,
# each under the kit variable the token names (safety_yellow, brass, led_teal, port_band, ...).
for _token,_entry in TOKENS.materials.items():
    _existing=globals().get(_entry['var'])
    globals()[_entry['var']]=_apply_token(_existing if isinstance(_existing,bpy.types.Material) else mat(_token,_entry['albedo'],_entry['roughness'],_entry['metallic']),_token)
# The band shows its class colour from the vertex colours in Blender too (the game multiplies them in).
_band_nodes=port_band.node_tree; _band_colour=_band_nodes.nodes.new('ShaderNodeVertexColor'); _band_colour.layer_name='Weathering'
_band_nodes.links.new(_band_colour.outputs['Color'],_band_nodes.nodes.get('Principled BSDF').inputs['Base Color'])

def _family_material(kind,name,values):
    """paint()/glow() resolve a family material from local_materials; a literal is built but reported."""
    token='Local_'+name; entry=TOKENS.local_materials.get(token)
    if entry is not None and FAMILY['family'] in entry.get('families',[FAMILY['family']]):
        listed=(tuple(entry['emission']),entry['emission_strength']) if kind=='glow' else (tuple(entry['albedo']),entry['roughness'],entry['metallic'])
        if values[0] is not None and any(abs(x-y)>.002 for x,y in zip([*values[0],*values[1:]],[*listed[0],*listed[1:]])):
            STYLE_PROBLEMS.append("%s('%s') passes values that differ from %s in style_tokens.json; drop the literal"%(kind,name,token))
        existing=bpy.data.materials.get(TOKENS.factory_name(token,FACTORY))
        return existing if existing is not None and existing.get('token')==token else _apply_token(mat(token,entry['albedo'],entry['roughness'],entry['metallic']),token)
    STYLE_PROBLEMS.append("%s('%s') is a literal colour: use a shared material or add %s to local_materials in style_tokens.json"%(kind,name,token))
    return None

def paint(name,rgb=None,roughness=.6,metallic=.3):
    """A family material from style_tokens.json local_materials, e.g. paint('Lagging'). Unbound: no shared maps."""
    m=_family_material('paint',name,(rgb,roughness,metallic))
    if m is None: m=bpy.data.materials.get(_PREFIX+'_'+name) or mat(_PREFIX+'_'+name,rgb,roughness,metallic); m['token']=''
    return m

def glow(name,rgb=None,strength=3.0):
    """Emissive family material for lamps, flares and screens, from local_materials."""
    m=_family_material('glow',name,(rgb,strength))
    if m is None:
        m=bpy.data.materials.get(_PREFIX+'_'+name) or mat(_PREFIX+'_'+name,rgb,.4,0); m['token']=''; bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Emission Color'].default_value=(*rgb,1); bs.inputs['Emission Strength'].default_value=strength
    return m

# ---------------------------------------------------------------- geometry helpers
AXES={'x':Vector((1,0,0)),'y':Vector((0,1,0)),'z':Vector((0,0,1))}

def lod_pick(b,near,medium,far):
    return {'near':near,'medium':medium,'far':far}[b.lod]

def switch(b,group,fn):
    """Author one optional piece of a switch_parts contract: everything fn() creates becomes that separate node,
    shown or hidden by the game from state (asset_contract.switch_visible), never joined into the static model."""
    assert group in SWITCH_GROUPS,'Undeclared switch part '+group
    before=set(b.col.objects); fn()
    for ob in set(b.col.objects)-before: ob['switch']=group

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

def smooth_by_angle(b,degrees=40.0):
    """Smooth-shade every mesh of this LOD, keeping edges sharper than `degrees` hard: cylinders, bends and scrolls
    read as curves at no triangle cost, while box corners, bevels and caps stay crisp. Opt-in: call it at the end of
    a builder's build(b). 40 degrees smooths ten or more sides to a circle and leaves eight-sided bolts faceted."""
    for ob in b.col.objects:
        if ob.type=='MESH':
            ob.data.shade_smooth(); ob.data.set_sharp_from_angle(angle=math.radians(degrees))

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

# There is no fire point helper: fire suppression will be its own amenity module (owner, 2026-09-18), so modules
# carry no fire signs or extinguishers. Signal red is left for real TL4 pressure vessels and receivers.

# ---------------------------------------------------------------- port fittings
# One port language for every module (docs/asset-roadmap/08-ports-and-enclosures.md section 8.3): the class
# decides the fitting archetype and the band colour, the kind decides its shape (out: male, in: female,
# two-way: plain), and a chevron plate points along the flow. Sizes and colours come from the tokens, so
# mating fittings line up. Everything stays inside the footprint; the outer face sits on the edge.
_DIRECTION={'north':(0,-1),'east':(1,0),'south':(0,1),'west':(-1,0)}
_FITTING_SUFFIX={'in':'in','out':'out','two_way':'two','utility':'two'}
_ROUND_FITTINGS=('flange','flange_lagged','flange_pair','duct_flange','duct_flange_soot','penstock_thimble','half_coupling')
PORT_FITTINGS={}   # lod -> {port id: fitting node name}
OWN_BODY_PORTS=set()   # ports whose builder models the fitting body itself
OWN_BODY_WIDTHS={}     # and, for launders, hoppers and roller tables, the width of that body

def port_position(port):
    """Godot position of a spec port's marker: middle of its edge tile, on the footprint edge."""
    return tuple(asset_contract.position(port,SPEC['footprint']))

def fitting_name(port):
    return 'PortFitting_%s_%s'%(port['id'],_FITTING_SUFFIX[port['kind']])

class _PortFrame:
    """Local frame at a port: t metres inboard from the edge, l along the edge, u up."""
    def __init__(self,b,port):
        self.b=b; self.port=port; self.origin=Vector(port_position(port)); dx,dz=_DIRECTION[port['direction']]
        self.out=Vector((dx,0,dz)); self.side=Vector((-dz,0,dx)); self.up=Vector((0,1,0))
        self.axis='x' if dx else 'z'; self.colour=TOKENS.port_color_linear(port['transport_class'])
        self.name=fitting_name(port); self.objects=[]
    def at(self,t,l=0.0,u=0.0): return tuple(self.origin-self.out*t+self.side*l+self.up*u)
    def keep(self,ob,part,band=False):
        for item in (ob if isinstance(ob,(list,tuple)) else [ob]):
            if item is None: continue
            item['port_fitting']=self.port['id']; item['port_part']=part; self.objects.append(item)
            if band:
                for corner in item.data.color_attributes['Weathering'].data: corner.color=(*self.colour,1)
        return ob
    def box(self,part,t0,t1,l0,l1,u0,u1,m,band=False):
        pts=[self.at(t,l,u) for t in (t0,t1) for l in (l0,l1) for u in (u0,u1)]
        return self.keep(surface(self.b,self.name+'_'+part,pts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m),part,band)
    def disc(self,part,t0,t1,r,m,band=False,u=0.0,n=None):
        return self.keep(self.b.cyl(self.name+'_'+part,self.at((t0+t1)/2,0,u),r,abs(t1-t0),m,axis=self.axis,n=n or lod_pick(self.b,12,10,6)),part,band)
    def ring(self,part,t0,t1,inner,outer,m,band=False,u=0.0):
        return self.keep(annulus(self.b,self.name+'_'+part,self.at((t0+t1)/2,0,u),self.axis,inner,outer,abs(t1-t0),m,n=lod_pick(self.b,12,10,6)),part,band)
    def prism(self,part,outline,u0,u1,m,band=False):
        """Flat plate from a (t, l) outline, between heights u0 and u1 relative to the port."""
        k=len(outline); pts=[self.at(t,l,u0) for t,l in outline]+[self.at(t,l,u1) for t,l in outline]
        faces=[tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
        return self.keep(surface(self.b,self.name+'_'+part,pts,faces,m),part,band)

def _chevron(f,below,width,start=.02,centre=0.0):
    """Three class-coloured arrowheads lying flat under the fitting, pointing along the flow; a diamond for two-way.

    below: how far under the port height the plate lies (negative: above it). centre: offset along the edge."""
    size=TOKENS.port_fitting['chevron_m']; u0=-below-.03; u1=-below; half=width/2; kind=f.port['kind']; c=centre
    if kind not in ('in','out'):
        f.prism('chevron',[(start,c),(start+size,c+half),(start+2*size,c),(start+size,c-half)],u0,u1,port_band,True); return
    for i in range(3 if f.b.lod!='far' else 1):
        near_edge=start+i*size*1.15; far_edge=near_edge+size
        tip,base=(near_edge,far_edge) if kind=='out' else (far_edge,near_edge)   # out points at the edge, in points inboard
        f.prism('chevron',[(tip,c),(base,c+half),(base,c-half)],u0,u1,port_band,True)

def _own_body_marks(f,width,band_u):
    """Band and chevrons for a fitting whose body the builder models (a launder, a hopper, a roller table): a
    class-coloured strap across the body's top at the edge, and a row of arrowheads along each side of that top,
    where both game cameras see them. width: the body's width along the edge; band_u: its top above the port height."""
    band_w=TOKENS.port_fitting['band_width_m']
    f.box('band',0,band_w,-width/2,width/2,band_u,band_u+.03,port_band,True)
    for side in (-1,1): _chevron(f,-(band_u+.03),.10,band_w+.03,side*(width/2-.05))

def _round_sizes(cls):
    r=cls['radius_m']; flange_r=r+max(.04,r*.25)
    return r,flange_r,flange_r+.045

def fitting_depth(port):
    """How far inboard of the edge the fitting reaches; a builder's pipe, duct or shaft run stops there."""
    if isinstance(port,str): port=next(p for p in SPEC['ports'] if p['id']==port)
    cls=asset_contract.fitting(port,TOKENS.data); style=cls['fitting']; sizes=TOKENS.port_fitting
    if style in _ROUND_FITTINGS:
        body=.10 if style=='half_coupling' else sizes['spigot_m']+.04 if port['kind']=='out' else sizes['socket_depth_m'] if port['kind']=='in' else .04
        return body+sizes['band_width_m']+(.10 if style in ('flange_lagged','duct_flange_soot') else 0)
    return {'square_throat':.12,'chute_mouth':max(.30,cls.get('aperture_m',0)),'roller_end':.50,'launder':.50,'none_inboard_box':.26}[style]

def port_back(port,extra=0.0):
    """Godot point on the port axis at the back of its fitting: start the run to the port here, not on the edge."""
    if isinstance(port,str): port=next(p for p in SPEC['ports'] if p['id']==port)
    dx,dz=_DIRECTION[port['direction']]; x,y,z=port_position(port); depth=fitting_depth(port)+extra
    return (x-dx*depth,y,z-dz*depth)

def port_fitting(b,port,own_body=False,width=None,band_u=0.0):
    """Emit the class fitting for one spec port (a dict from SPEC['ports'] or its id). export_candidate() calls
    this for every port a builder has not already fitted, so call it yourself only to say own_body=True:
    the builder models the body (a hero heat throat, a conveyor that is the machine) and the kit adds the
    class band and the chevrons only. For a launder, hopper or roller table of the builder's own, also give
    width (the body's width along the edge) and band_u (its top above the port height): the band then straps
    that top and the chevrons run along its two sides."""
    if isinstance(port,str): port=next(p for p in SPEC['ports'] if p['id']==port)
    done=PORT_FITTINGS.setdefault(b.lod,{})
    if port['id'] in done: return done[port['id']]
    f=_PortFrame(b,port); cls=asset_contract.fitting(port,TOKENS.data); kind=port['kind']; style=cls['fitting']
    # Fittings must not cost the builder a surface: soot, ember and refractory only where the model has them already.
    in_use={}
    for ob in b.col.objects:
        if ob.type=='MESH' and 'port_fitting' not in ob:
            for slot in ob.material_slots: in_use[slot.material]=in_use.get(slot.material,0)+1
    # The body is black iron where the model has it, else whatever the model is mostly made of (a stainless skid).
    iron=globals()['iron'] if globals()['iron'] in in_use or not in_use else max(in_use,key=in_use.get)
    dark,ember,refractory,cabinet_grey=[m if m in in_use else iron for m in (globals()['dark'],globals()['ember'],globals()['refractory'],globals()['cabinet_grey'])]
    band_w=TOKENS.port_fitting['band_width_m']; spigot=TOKENS.port_fitting['spigot_m']; socket=TOKENS.port_fitting['socket_depth_m']
    if style in _ROUND_FITTINGS:
        r,flange_r,band_r=_round_sizes(cls); back=fitting_depth(port)-(.10 if style in ('flange_lagged','duct_flange_soot') else 0)
        f.ring('band',back-band_w,back,r*.6,band_r,port_band,True)
        if not own_body:
            if b.lod=='far':      # one disc reads the same from 100 m
                f.disc('body',0,back-band_w,flange_r if style!='half_coupling' else r,iron)
            elif style=='half_coupling':
                f.disc('coupling',0,.10,r,iron)
            elif kind=='out':     # male: a spigot stands proud of the flange face
                f.ring('spigot',0,spigot,r*.72,r,iron); f.disc('bore',spigot-.01,spigot,r*.72,dark); f.disc('flange',spigot,spigot+.04,flange_r,iron)
            elif kind=='in':      # female: a lipped socket with a dark recess
                f.ring('lip',0,.04,r,flange_r,iron); f.ring('socket',.04,socket,r,r*1.25,iron); f.disc('bore',socket-.01,socket,r,dark)
            else:
                f.disc('flange',0,.04,flange_r,iron)
            if style in ('flange_lagged','duct_flange_soot'):
                f.ring('collar',back,back+.10,r*.6,r*1.3,refractory if style=='flange_lagged' else dark)
            if b.lod=='near' and style!='half_coupling':
                for p in circle_points(f.at(spigot if kind=='out' else 0,0,0),f.axis,(r+flange_r)/2,6,math.pi/6):
                    f.keep(b.cyl(f.name+'_bolt',tuple(Vector(p)-f.out*.02),max(.012,r*.09),.05,iron,axis=f.axis,n=5),'bolt')
        _chevron(f,band_r+.05,min(.50,max(band_r*2.2,.30)))
    elif style=='square_throat':
        a_=cls['aperture_m']/2; bar=.09; inner=a_+band_w
        # The class band frames the throat on the outer face, where both game cameras see it.
        for l0,l1,u0,u1 in [(-inner,inner,a_,inner),(-inner,inner,-inner,-a_),(-inner,-a_,-a_,a_),(a_,inner,-a_,a_)]:
            f.box('band',0,.03,l0,l1,u0,u1,port_band,True)
        if not own_body:
            for l0,l1,u0,u1 in [(-inner-bar,inner+bar,inner,inner+bar),(-inner-bar,inner+bar,-inner-bar,-inner),(-inner-bar,-inner,-inner,inner),(inner,inner+bar,-inner,inner)]:
                f.box('frame',0,.12,l0,l1,u0,u1,iron)
            # Out glows; in is a dark throat under a heavy lintel.
            f.box('throat',.10,.12,-a_,a_,-a_,a_,ember if kind=='out' else dark)
            if kind=='in': f.box('lintel',0,.16,-inner-bar,inner+bar,inner+bar,inner+bar+.10,refractory)
        _chevron(f,-(inner+bar+(.10 if kind=='in' else 0)+.04),cls['aperture_m']*.5)     # on top of the frame: the throat reaches near the ground
    elif own_body and width is not None and style in ('chute_mouth','roller_end','launder'):
        _own_body_marks(f,width,band_u)
    elif style=='chute_mouth':
        a_=cls['aperture_m']/2; depth=fitting_depth(port)
        if kind=='out':       # lip pointing outward and down, open
            if not own_body:
                f.prism('lip',[(0,-a_),(depth,-a_),(depth,a_),(0,a_)],-.03,0,iron)
                for side in (-1,1): f.box('cheek',0,depth,side*a_-.015,side*a_+.015,0,.14,iron)
            f.box('band',0,band_w,-a_-.015,a_+.015,.14,.17,port_band,True)
        else:                 # hopper mouth, open upward; its rim is the port height
            if not own_body:
                for side in (-1,1): f.box('hopper',0,depth,side*a_-.015,side*a_+.015,-.32,0,iron)
                f.box('hopper',0,.03,-a_,a_,-.32,0,iron); f.box('hopper',depth-.03,depth,-a_,a_,-.32,0,iron)
            f.box('band',0,depth,-a_-.015,a_+.015,0,.03,port_band,True)
        _chevron(f,.16,max(cls['aperture_m']*1.4,.30))
    elif style=='roller_end':
        w=cls['width_m']/2; roller_r=.05
        if not own_body:
            for side in (-1,1): f.box('rail',0,.50,side*w,side*(w+.05),-.10,.02,iron)
        for i,t in enumerate([.08,.24,.40]):
            painted=kind=='out' and i==0     # the last roller before the edge is painted
            if painted or not own_body:
                f.keep(b.cyl(f.name+'_roller',f.at(t,0,-.03),roller_r,w*2,port_band if painted else iron,axis='z' if f.axis=='x' else 'x',n=lod_pick(b,10,8,6)),'band' if painted else 'roller',painted)
        if kind=='in': f.box('band',0,.05,-w,w,.02,.09,port_band,True)   # stop bar
        elif kind!='out': f.box('band',0,.05,-w-.05,w+.05,-.13,-.10,port_band,True)
        _chevron(f,.18,w*1.2)
    elif style=='launder':
        w=cls['width_m']/2
        if not own_body:
            f.box('bed',0,.50,-w,w,-.12,-.06,refractory)
            for side in (-1,1): f.box('cheek',0,.50,side*w,side*(w+.06),-.12,.10,iron)
            if kind=='out': f.prism('spout',[(0,-w*.5),(.14,-w),(.14,w),(0,w*.5)],-.06,-.03,ember)
            else: f.box('basin',0,.30,-w-.10,w+.10,-.16,-.12,refractory)
        f.box('band',0,band_w,-w-.06,w+.06,.10,.13,port_band,True)
        _chevron(f,.20,max(w*2.2,.30))
    elif style=='none_inboard_box':
        # Electricity never shows on the edge (owner rule): an inboard junction box carries a small class plate.
        if not own_body:
            f.box('box',.10,.26,-.16,.16,-.20,.20,cabinet_grey)
            if b.lod!='far': f.box('post',.15,.21,-.03,.03,-float(port['height']),-.20,iron)
        f.box('band',.085,.10,-.07,.07,.02,.12,port_band,True)
    else:
        raise AssertionError('No port_fitting() archetype for fitting %r (class %s)'%(style,port['transport_class']))
    done[port['id']]=f.name
    if own_body: OWN_BODY_PORTS.add(port['id']); OWN_BODY_WIDTHS[port['id']]=width
    return f.name

# ---------------------------------------------------------------- contract and export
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


def _world_points(ob):
    matrix=ob.matrix_world
    for vertex in ob.data.vertices:
        p=matrix@vertex.co; yield Vector((p.x,p.z,-p.y))

def _used_materials(objects):
    """Materials that polygons of these objects really use (slots left empty by a join do not count)."""
    used={}
    for ob in objects:
        for index in {poly.material_index for poly in ob.data.polygons}:
            m=ob.data.materials[index] if index<len(ob.data.materials) else None
            if m is not None: used[m.name]=m
    return used

def _check_style(materials):
    """Technology-level and token rules for the materials the runtime model uses."""
    problems=[]; tokens_used=[]
    for name,m in sorted(materials.items()):
        token=m.get('token')
        if not token:
            borrowed=TOKENS.token_for_name(name)
            problems.append('Material %s is not from style_tokens.json (a literal colour%s)'%(name,' under the name of '+borrowed if borrowed else ''))
            continue
        tokens_used.append(token)
        # A token name proves nothing: the values on the material have to be the token's values.
        entry=TOKENS.material(token); bs=m.node_tree.nodes.get('Principled BSDF')
        found={'albedo':list(bs.inputs['Base Color'].default_value[:3]),'roughness':[bs.inputs['Roughness'].default_value],'metallic':[bs.inputs['Metallic'].default_value]}
        if 'emission' in entry: found['emission']=list(bs.inputs['Emission Color'].default_value[:3]); found['emission_strength']=[bs.inputs['Emission Strength'].default_value]
        if 'alpha' in entry: found['alpha']=[bs.inputs['Alpha'].default_value]
        for key,values in found.items():
            wanted=entry[key] if isinstance(entry[key],list) else [entry[key]]
            if any(abs(a-b)>.004 for a,b in zip(values,wanted)):
                problems.append('Material %s (%s) has %s %s, the token says %s'%(name,token,key,[round(v,3) for v in values],wanted))
    waived=[w['accent'] for w in SPEC.get('accent_waivers',[])]
    if TECH_LEVEL is None: problems.append('The spec has no tech_level, so its materials cannot be checked')
    else: problems+=TOKENS.material_problems(tokens_used,TECH_LEVEL,waived,FAMILY['family'],[w['material'] for w in SPEC.get('material_waivers',[])])
    return tokens_used,problems

def _check_fittings(b,objects):
    """Every port has its fitting, nothing stands in front of its mouth, and no safety yellow crowds it."""
    from mathutils.bvhtree import BVHTree
    problems=[]; depsgraph=bpy.context.evaluated_depsgraph_get()
    fitted=PORT_FITTINGS.get(b.lod,{})
    trees=[(ob,BVHTree.FromObject(ob,depsgraph)) for ob in objects]
    clearance=TOKENS.coverage['yellow_clearance_m']
    yellow=[ob for ob in objects if any(m is safety_yellow for m in _used_materials([ob]).values()) and 'port_fitting' not in ob]
    for port in SPEC['ports']:
        pid=port['id']
        if pid not in fitted: problems.append('Port %s has no fitting'%pid); continue
        expected=fitting_name(port)
        if fitted[pid]!=expected: problems.append('Port %s fitting is %s, the spec needs %s'%(pid,fitted[pid],expected))
        frame=_PortFrame(b,port); cls=asset_contract.fitting(port,TOKENS.data)
        reach=(cls.get('radius_m') or cls.get('aperture_m',cls.get('width_m',.3))/2)*.6
        if cls['fitting']!='none_inboard_box' and pid not in OWN_BODY_PORTS:
            # Rollers, launders and chutes are low: rays above them would fly over the fitting and blame what is behind.
            low=cls['fitting'] in ('roller_end','launder','chute_mouth')
            for l,u in ([(0,-.03),(reach,-.03),(-reach,-.03)] if low else [(0,0),(reach,0),(-reach,0),(0,reach),(0,-reach)]):
                origin=Vector(frame.at(-1.0,l,u)); best=None
                for ob,tree in trees:
                    inverse=ob.matrix_world.inverted()
                    start=inverse@Vector(xyz(origin)); aim=(inverse.to_3x3()@Vector(xyz(-frame.out))).normalized()
                    hit=tree.ray_cast(start,aim,1.0+TOKENS.port_fitting['clearance_depth_m'])
                    if hit[0] is not None and (best is None or hit[3]<best[0]-.004): best=(hit[3],ob)
                if best is not None and best[1].get('port_fitting')!=pid:
                    problems.append('Port %s: %s stands in front of the fitting (%.2f m inside the edge)'%(pid,best[1].name,best[0]-1.0)); break
        anchor=Vector(port_position(port))
        for ob in yellow:
            if min((point-anchor).length for point in _world_points(ob))<clearance:
                problems.append('Port %s: safety yellow (%s) within %.1f m of the port'%(pid,ob.name,clearance)); break
    return problems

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
    runtime=[]; editable=[]; report={}; roots={}; used={}; style_problems=[]
    for lod in ['near','medium','far']:
        random.seed(1509); b=Build(lod); editable.append(b.col); build(b)
        for port in SPEC['ports']: port_fitting(b,port)     # any port the builder did not fit itself
        bpy.context.view_layer.update()
        objects=[ob for ob in b.col.objects if ob.type=='MESH' and not ob.name.startswith(tuple(omit_prefixes))]
        bounds=_check_bounds(objects,below_ground,edge_tolerance)
        used.update(_used_materials(objects))
        if lod=='near': design_metrics=contract_checks.design_metrics(SOURCE_SPEC,objects)
        fitting_triangles=0
        for ob in objects:
            if 'port_fitting' in ob: ob.data.calc_loop_triangles(); fitting_triangles+=len(ob.data.loop_triangles)
        if lod=='near': style_problems.extend(_check_fittings(b,objects))
        groups={}
        for ob in objects: groups.setdefault(ob.get('switch') or ob.get('assembly','Static'),[]).append(ob)
        moving_groups=[g for g in groups if g!='Static' and g not in SWITCH_GROUPS]
        for group in moving_groups: assert group in pivots,'Moving group without a pivot: '+group
        missing=[g for g in SWITCH_GROUPS if g not in groups]
        assert not missing,'%s LOD lacks switch parts: %s'%(lod,', '.join(missing))
        triangles=0; surfaces=0; group_report={}; switch_tris={}; switch_surfaces={}
        for group,members in groups.items():
            bpy.ops.object.select_all(action='DESELECT'); copies=[]
            for original in members:
                ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
            bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
            ob.name=(static if group=='Static' else group)+'_'+lod
            bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
            assert not ob.data.validate(),'Invalid mesh %s %s'%(group,lod)
            ob.data.calc_loop_triangles(); tris=len(ob.data.loop_triangles)
            # The kit's one shared port-band surface rides on top of the builder's surface budget.
            counted_surfaces=len([m for m in ob.data.materials if not (ACCEPTANCE['exclude_port_band_surface'] and m is port_band)]); group_report[group]=tris
            if group in SWITCH_GROUPS:
                # A switch part is its own node at the model origin; only the pieces one state shows count (below).
                switch_tris[group]=tris; switch_surfaces[group]=counted_surfaces
                if group not in roots:
                    root=bpy.data.objects.new(group,None); scene.collection.objects.link(root); roots[group]=root; runtime.append(root)
                ob.parent=roots[group]; runtime.append(ob); continue
            triangles+=tris; surfaces+=counted_surfaces
            if group!='Static':
                if group not in roots:
                    root=bpy.data.objects.new(group,None); scene.collection.objects.link(root)
                    root.location=xyz(pivots[group]); roots[group]=root; runtime.append(root)
                pivot=Vector(xyz(pivots[group]))
                for vertex in ob.data.vertices: vertex.co-=pivot
                ob.parent=roots[group]
            runtime.append(ob)
        worst_config=[]
        if SWITCH_GROUPS:
            worst_tris,worst_config=asset_contract.switch_worst(SOURCE_SPEC,switch_tris)
            triangles+=worst_tris; surfaces+=asset_contract.switch_worst(SOURCE_SPEC,switch_surfaces)[0]
        report[lod]={'triangles':triangles,'fitting_triangles':fitting_triangles,'surfaces':surfaces,'groups':group_report,'bounds':bounds}
        if SWITCH_GROUPS: report[lod]['switch']={'worst_config':worst_config,'all_parts_triangles':sum(switch_tris.values())}
    for child,parent in parents.items():
        assert child in roots and parent in roots,'Nested group missing: %s -> %s'%(child,parent)
        roots[child].parent=roots[parent]
        roots[child].location=Vector(xyz(pivots[child]))-Vector(xyz(pivots[parent]))
    for lod in ['near','medium','far']:
        # Explicit acceptance limits govern every build; no implicit overshoot.
        # A family that is not strict yet still carries its own port collars under the kit's fittings: there the
        # fittings ride on top of the budget and the overshoot is reported, so the old builders keep building.
        cap=int(budget[lod]*ACCEPTANCE['triangle_multiplier']); counted=report[lod]['triangles']-(0 if STRICT else report[lod]['fitting_triangles'])
        assert counted<=cap,'%s LOD over budget: %d > %d'%(lod,counted,cap)
        if report[lod]['triangles']>cap: style_problems.append('%s LOD is over budget with the port fittings (%d > %d): remove the builder\'s own port collars'%(lod,report[lod]['triangles'],cap))
        assert report[lod]['surfaces']<=budget['surfaces'],'%s LOD has %d surfaces > %d'%(lod,report[lod]['surfaces'],budget['surfaces'])
    assert report['near']['triangles']>report['medium']['triangles']>report['far']['triangles'],'LOD triangles must strictly decrease: %s'%report
    tokens_used,material_problems=_check_style(used)
    style_problems=list(dict.fromkeys(STYLE_PROBLEMS+style_problems+material_problems))   # builders call paint() inside build(), once per LOD
    for problem in style_problems: print('STYLE_PROBLEM',name,problem)
    assert not (STRICT and style_problems),'Style rules (style_tokens.json, TL%s): '%TECH_LEVEL+'; '.join(style_problems)
    for marker,point in markers.items():
        ob=bpy.data.objects.new(marker,None); scene.collection.objects.link(ob); ob.location=xyz(point); runtime.append(ob)
    # One empty per fitting, at its port: the game test reads the kind from the name and the class from the band.
    for port in SPEC['ports']:
        ob=bpy.data.objects.new(fitting_name(port),None); scene.collection.objects.link(ob); ob.location=xyz(port_position(port)); runtime.append(ob)
    assert set(roots)-set(SWITCH_GROUPS)==set(SOURCE_SPEC.get('moving_groups',[])),'Authored moving groups differ from their contract'
    contract_checks.anchors(SOURCE_SPEC,runtime)
    motion_report=contract_checks.motion_check(SOURCE_SPEC,runtime,{k:v for k,v in roots.items() if k not in SWITCH_GROUPS},below_ground,edge_tolerance)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime: ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0]
    # Blender 5.2's glTF exporter writes real vertex colours for one primitive of a multi-material mesh and
    # white for the rest (checked with a two-cube scene). MATERIAL mode gives that one slot to the port band,
    # the only material that wires the Weathering attribute, so class colours reach the game. The per-object
    # weathering tint, which only ever reached the first surface, is no longer exported.
    bpy.ops.export_scene.gltf(filepath=str(Path(a.output,name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='MATERIAL')
    for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
    for col in editable: col.hide_render=col!=editable[0]; col.hide_viewport=col!=editable[0]
    scene['asset_contract']=json.dumps(SOURCE_SPEC)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,name+'.blend')))
    metrics={'id':name,'family':FAMILY['family'],'factory':FACTORY,'footprint':SPEC['footprint'],'height_max':SPEC['height_max'],
             'style':{'tech_level':TECH_LEVEL,'industry':INDUSTRY,'enforcement':'strict' if STRICT else 'report',
                      'materials':{n:(m.get('token') or TOKENS.token_for_name(n) or '') for n,m in sorted(used.items())},
                      'accents':sorted({TOKENS.accent_id(t) for t in tokens_used if TOKENS.accent_id(t)}),'problems':style_problems},
             'port_fittings':{p['id']:{'node':fitting_name(p),'class':p['transport_class'],'kind':p['kind'],'fitting':asset_contract.fitting(p,TOKENS.data)['fitting'],'own_body':p['id'] in OWN_BODY_PORTS,'own_body_width':OWN_BODY_WIDTHS.get(p['id'])} for p in SPEC['ports']},
             'design':design_metrics,'motion_check':motion_report,'animation':SOURCE_SPEC.get('animation',{}),'mount':SOURCE_SPEC.get('mount'),'sockets':SOURCE_SPEC.get('sockets',[]),'acceptance':ACCEPTANCE,'kind':SOURCE_SPEC.get('kind','module'),'motion':SOURCE_SPEC.get('motion','articulated' if SOURCE_SPEC.get('moving_groups') else 'static'),'port_areas':SOURCE_SPEC.get('port_areas',[]),'budget':budget,'markers':{k:[round(c,4) for c in v] for k,v in markers.items()},'pivots':{k:[round(c,4) for c in v] for k,v in pivots.items() if k in roots},'switch_parts':SOURCE_SPEC.get('switch_parts'),**report}
    Path(a.output,name+'_metrics.json').write_text(json.dumps(metrics,indent=2))
    print('CANDIDATE_ASSET_COMPLETE',name,json.dumps({lod:{'triangles':report[lod]['triangles'],'surfaces':report[lod]['surfaces']} for lod in ['near','medium','far']}))
