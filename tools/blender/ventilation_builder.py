"""Salvaged ventilation: curved cast housing, geared crank and engine docking bay.
Blender --background --python this.py -- --kind rudimentary_ventilation --output DIR --project REPO
Authored in Godot metres; immutable legacy geometry and gameplay catalogue.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
shared=Path(project,'tools/blender/heat_pilot_builder.py').read_text()
exec(compile(shared.split('\nbake_surface(brick,')[0],'ventilation_shared','exec'))

# Sub-centimetre bevels on repeated rods are invisible at game scale. Reserve
# chamfers for large support and engine forms; baked normals carry microdetail.
base_decorate=decorate
def decorate(ob,lod,tint=None,bevel=0):
    return base_decorate(ob,lod,tint,bevel if bevel>=.015 else 0)

# Only metal needs a new bake; reuse the approved masonry/stone maps in source.
def existing_maps(material,family):
    nodes=material.node_tree.nodes; links=material.node_tree.links; bs=nodes.get('Principled BSDF')
    for suffix in ['color','normal','roughness']:
        path=Path(a.project,'assets/buildings/steelworks/octagonal',f'heat_source_octagonal_Pilot_{family}_{suffix}.png')
        img=bpy.data.images.load(str(path)); img.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color'; img.pack()
        tex=nodes.new('ShaderNodeTexImage'); tex.image=img
        if suffix=='normal':
            n=nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value=.22; links.new(tex.outputs[0],n.inputs['Color']); links.new(n.outputs[0],bs.inputs['Normal'])
        else: links.new(tex.outputs[0],bs.inputs['Base Color' if suffix=='color' else 'Roughness'])

existing_maps(brick,'Kiln_Brick'); brick.name='Vent_Brick'
existing_maps(concrete,'Steelworks_Concrete'); concrete.name='Vent_Stone'
iron.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.35
def bake_cast_iron():
    # The albedo is authored separately. Procedural micro-relief remains subtle;
    # rust colour is not incorrectly interpreted as measured surface height.
    fn=shared[shared.index('def bake_surface('):shared.index('\nbake_surface(brick,')]
    fn=fn.replace("    color=ramp(nodes,links,mix.outputs[0],colors)","""    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(Path(a.project,'art_source/steelworks/ventilation/cast_iron_source.png'))); tex.image.pack()
    links.new(uv.outputs['UV'],tex.inputs['Vector']); color=tex.outputs['Color']""")
    scope=globals().copy(); exec(compile(fn,'cast_iron_bake','exec'),scope)
    scope['bake_surface'](iron,[],.82,.002)
    iron.name='Vent_CastIron'
bake_cast_iron()
dark.name='Vent_Grease'; dark.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.009,.011,.012,1)
accent.name='Vent_WornWood'; accent.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.11,.047,.016,1)
accent.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=0
CY=1.72

def surface(b,name,points,faces,m=iron,smooth=False):
    mesh=bpy.data.meshes.new(name); mesh.from_pydata([xyz(p) for p in points],[],faces); mesh.update()
    bm=bmesh.new(); bm.from_mesh(mesh); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(mesh); bm.free()
    ob=b.k.obj(name,mesh,m); decorate(ob,b.lod,tint=1)
    for poly in mesh.polygons: poly.use_smooth=smooth
    # One metre of metal retains detail without large fuzzy colour blotches.
    for poly in mesh.polygons:
        axes=[i for i in range(3) if i!=max(range(3),key=lambda j:abs(poly.normal[j]))]
        for li in poly.loop_indices:
            v=mesh.vertices[mesh.loops[li].vertex_index].co
            mesh.uv_layers.active.data[li].uv=(v[axes[0]]*.7,v[axes[1]]*.7)
    if smooth:
        from curved_shapes import smooth as smooth_surface
        smooth_surface(ob)
    return ob

def tube(b,name,points,radius,wall=.035,m=iron):
    # Arbitrary centreline, real open ends, smooth exterior and inward bore.
    n={'near':24,'medium':16,'far':8}[b.lod]; verts=[]; previous_u=None
    for j,p in enumerate(points):
        p=Vector(p); tangent=Vector(points[min(j+1,len(points)-1)])-Vector(points[max(0,j-1)])
        tangent.normalize()
        # Parallel-transport the cross-section: switching reference axes at a
        # vertical bend twists the tube and makes it pinch like an hourglass.
        u=previous_u-tangent*previous_u.dot(tangent) if previous_u is not None else tangent.cross(Vector((0,1,0)))
        if u.length<.01: u=tangent.cross(Vector((1,0,0)))
        u.normalize(); v=tangent.cross(u).normalized()
        previous_u=u.copy()
        for r in [radius,radius-wall]:
            for i in range(n): verts.append(tuple(p+(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))*r))
    faces=[]
    for j in range(len(points)-1):
        for k in [0,1]:
            for i in range(n):
                q=j*2*n+k*n; t=(j+1)*2*n+k*n
                faces.append((q+i,q+(i+1)%n,t+(i+1)%n,t+i))
    for j in [0,len(points)-1]:
        q=j*2*n
        for i in range(n): faces.append((q+i,q+n+i,q+n+(i+1)%n,q+(i+1)%n))
    return surface(b,name,verts,faces,m,True)

def ring_x(b,name,x,y,z,inner,outer,depth,m=iron,n=None):
    n=n or {'near':40,'medium':24,'far':12}[b.lod]
    verts=[(xx,y+r*math.sin(i*math.tau/n),z+r*math.cos(i*math.tau/n)) for xx in [x-depth/2,x+depth/2] for r in [inner,outer] for i in range(n)]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
    return surface(b,name,verts,faces,m)

def gear(b,name,x,y,z,pitch,teeth,phase=0):
    # One toothed extrusion, not a ring of overlapping box primitives.
    n=teeth*4; depth=.105; verts=[]
    for xx in [x-depth/2,x+depth/2]:
        for i in range(n):
            t=i*math.tau/n+phase; r=pitch+(.019 if i%4 in [1,2] else -.023)
            verts.append((xx,y+r*math.sin(t),z+r*math.cos(t)))
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return surface(b,name,verts,faces)

def blower(b):
    # Circular inlet with asymmetrical expanding scroll silhouette.
    n={'near':64,'medium':32,'far':20}[b.lod]
    def rad(t): return 1.13+.13*math.cos(t-.4)+.055*math.sin(2*t)
    verts=[]
    for x in [-1.08,.08]:
        for i in range(n):
            t=i*math.tau/n; r=rad(t); verts.append((x,CY+r*math.sin(t),r*math.cos(t)))
    surface(b,'Curved_scroll_shell',verts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],smooth=True)
    # Annular face on both sides, with the central intake actually recessed.
    for x in [-1.08,.08]:
        pts=[(x,CY+r*math.sin(i*math.tau/n),r*math.cos(i*math.tau/n)) for outer in [False,True] for i in range(n) for r in [.56 if not outer else rad(i*math.tau/n)]]
        surface(b,'Bolted_cast_face',pts,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
        for i in range(n):
            j=(i+1)%n; t=i*math.tau/n; tj=j*math.tau/n
            if b.lod=='near' or i%2==0:
                # Thin raised perimeter lip follows the scroll, not a cylinder.
                p=(x+.025,CY+rad(t)*math.sin(t),rad(t)*math.cos(t)); q=(x+.025,CY+rad(tj)*math.sin(tj),rad(tj)*math.cos(tj))
                if b.lod=='near': b.beam('Casing_seam',p,q,.045)
        if x>0:
            for i in range({'near':10,'medium':6,'far':4}[b.lod]):
                t=i*math.tau/{'near':10,'medium':6,'far':4}[b.lod]
                b.beam('Cast_radial_rib',(x+.045,CY+.64*math.sin(t),.64*math.cos(t)),(x+.045,CY+(rad(t)-.07)*math.sin(t),(rad(t)-.07)*math.cos(t)),.045)
            for i in range({'near':24,'medium':10,'far':0}[b.lod]):
                t=i*math.tau/({'near':24,'medium':10}[b.lod]); r=rad(t)-.07
                b.cyl('Casing_bolt',(x+.055,CY+r*math.sin(t),r*math.cos(t)),.034,.045,axis='x',n=6)
    ring_x(b,'Intake_lip',.12,CY,0,.54,.63,.13)
    tube(b,'Intake_throat',[(-.12,CY,0),(.16,CY,0)],.555,.025)
    b.cyl('Recessed_intake_shadow',(-.17,CY,0),.53,.02,dark,axis='x')
    count={'near':11,'medium':7,'far':4}[b.lod]
    for i in range(count):
        v=-.48+(i+.5)*.96/count; span=2*math.sqrt(.52**2-v*v)
        b.box('Intake_grille',(.19,CY+v,0),(.025,.014,span),iron,bevel=0)
        if b.lod!='far': b.box('Intake_grille',(.20,CY,v),(.025,span,.014),iron,bevel=0)
    for z in [-.82,.82]:
        b.box('Brick_pier',(-.52,.24,z),(1.62,.48,.42),brick,bevel=.015)
        b.box('Bearing_rail',(-.52,.52,z),(1.74,.08,.23),iron)
        for x in [-1.13,.06]:
            b.box('Cast_foot',(x,.60,z),(.30,.12,.31),iron)
            b.beam('Housing_foot',(x,.65,z),(x,.92,z*.88),.13)
            if b.lod=='near': b.cyl('Anchor_bolt',(x,.70,z),.033,.16,n=6)
    # Hollow air duct; final rectangular flange matches the existing chamber.
    tube(b,'Air_delivery_tube',[(-2.48,1.05,0),(-1.72,1.05,0),(-1.08,1.05,0)],.48,.045)
    b.duct('Air_out',(-3,0),(-1,0),.55,height=1.05)
    # Blend circular tube into the rectangle without capping either end.
    b.box('Air_support',(-2.08,.29,0),(.40,.58,.48),brick)
    for x in [-2.38,-1.38]: ring_x(b,'Duct_joint',x,1.05,0,.48,.515,.07)

def exhaust(b):
    # Continuous pipe rises behind the blower, ending at the authored port.
    points=[(-.65,1.3,-.88),(-.45,1.3,-1.52),(0,1.5,-2.05),(0,2.78,-2.05)]
    steps={'near':8,'medium':5,'far':3}[b.lod]
    for i in range(1,steps+1):
        t=i*math.pi/2/steps; points.append((0,2.78+.42*math.sin(t),-2.47+.42*math.cos(t)))
    points.append((0,3.2,-2.80))
    tube(b,'Riveted_exhaust',points,.28,.035)
    b.duct('Exhaust_out',(0,-3),(0,-1),.24,height=3.2,width=.54,depth=.52)
    for y in [1.62,2.15,2.67]:
        tube(b,'Stack_collar',[(0,y-.04,-2.05),(0,y+.04,-2.05)],.315,.055)
        if b.lod=='near':
            for i in range(8):
                t=i*math.tau/8; b.lump('Stack_rivet',(.318*math.cos(t),y,-2.05+.318*math.sin(t)),(.025,.025,.025),iron)
    b.box('Stack_foot',(0,.16,-2.05),(.70,.32,.68),brick)
    for x in [-.64,.64]: b.beam('Stack_brace',(x,.20,-2.25),(0,2.56,-2.05),.048)
    b.box('Inspection_hatch',(.283,1.78,-2.05),(.045,.34,.22),iron)
    b.beam('Hatch_latch',(.325,1.69,-2.10),(.325,1.87,-2.10),.022)

def mark_since(b,before,group):
    for ob in set(b.col.objects)-before: ob['assembly']=group

def drive(b):
    # Axes are parallel: 30/20 tooth pair at 0.5 m centres, 1.5x step-up.
    b.cyl('Fan_axle',(.56,CY,0),.070,1.08,axis='x')
    for y,x in [(CY,.72),(1.22,1.28),(1.22,2.20)]:
        pts=[(x+dx,yy,dz) for yy,w,d in [(.08,.21,.22),(y-.12,.095,.12)] for dx,dz in [(-w,-d),(w,-d),(w,d),(-w,d)]]
        surface(b,'Tapered_cast_pedestal',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        b.cyl('Greased_bearing',(x,y,0),.145,.23,iron,axis='x')
        if b.lod!='far': b.cyl('Grease_cap',(x,y+.17,0),.028,.07,iron,n=8)
    before=set(b.col.objects)
    gear(b,'Manual_drive_gear',1.04,1.22,0,.30,{'near':30,'medium':18,'far':12}[b.lod],math.pi/60)
    b.cyl('Manual_drive_shaft',(1.80,1.22,0),.055,1.65,axis='x')
    ring_x(b,'Manual_flywheel',2.52,1.22,0,.337,.38,.055)
    for i in range(5):
        t=i*math.tau/5; b.beam('Flywheel_spoke',(2.52,1.22,0),(2.52,1.22+.347*math.sin(t),.347*math.cos(t)),.034)
    b.cyl('Crank_hub',(2.52,1.22,0),.09,.15,axis='x')
    b.cyl('Wooden_hand_grip',(2.72,1.22,.35),.029,.25,accent,axis='x',n=12)
    mark_since(b,before,'VentilationCrank')
    before=set(b.col.objects)
    gear(b,'Fan_pinion',1.04,CY,0,.20,{'near':20,'medium':12,'far':8}[b.lod])
    b.cyl('Pinion_hub',(1.04,CY,0),.075,.16,axis='x')
    mark_since(b,before,'VentilationPinion')
    # A partial guard protects the top of the step-up pair but leaves it readable.
    if b.lod!='far':
        tube(b,'Gear_guard',[(.99,1.23,-.39),(.99,1.75,-.39)],.035,.01)
        b.box('Guard_backplate',(.925,1.45,-.01),(.035,.96,.82),iron)
    # Engine bay is south of the manual station, not in its entrance tile.
    for z in [1.20,2.14]:
        b.box('Engine_slot_lower_rail',(1.83,.16,z),(2.03,.20,.12),iron)
        # Twin strips and end ties make genuine longitudinal slots, not painted lines.
        for dz in [-.067,.067]: b.box('Engine_slot_lip',(1.83,.29,z+dz),(2.03,.07,.062),iron,bevel=.006)
        for x in [.87,2.79]: b.box('Slot_end',(x,.29,z),(.11,.07,.20),iron)
        for x in [1.19,2.47]:
            b.box('Adjustable_mount_shoe',(x,.35,z),(.20,.065,.26),iron)
            b.cyl('Mounting_stud',(x,.44,z),.025,.17,iron,n=8)
            b.cyl('Mounting_nut',(x,.43,z),.053,.058,iron,n=6)
    for x in [.87,2.79]: b.box('Engine_bay_crossmember',(x,.16,1.67),(.12,.20,1.13),iron)
    b.box('Coupling_pedestal',(.69,.48,1.67),(.23,.96,.30),iron)
    b.cyl('Coupling_bearing',(.69,1.06,1.67),.14,.30,iron,axis='x')
    before=set(b.col.objects)
    b.cyl('Docking_shaft',(.82,1.06,1.67),.055,.62,iron,axis='x')
    ring_x(b,'Engine_motor_coupling',1.10,1.06,1.67,.062,.20,.10)
    b.box('Shaft_key',(1.02,1.118,1.67),(.20,.025,.030),iron)
    if b.lod!='far':
        for i in range(6):
            t=i*math.tau/6; b.cyl('Coupling_bolt',(1.16,1.06+.147*math.sin(t),1.67+.147*math.cos(t)),.022,.038,iron,axis='x',n=6)
    mark_since(b,before,'VentilationCoupling')
    # Belt connects the docking shaft to the manual input (both on X axes).
    for y,z in [(1.06,1.67),(1.22,0)]: ring_x(b,'Power_pulley',.57,y,z,.07,.18,.10)
    dy,dz=1.22-1.06,-1.67; length=math.hypot(dy,dz)
    for s in [-1,1]:
        oy,oz=-dz/length*.18*s,dy/length*.18*s
        b.beam('Power_belt',(.57,1.06+oy,1.67+oz),(.57,1.22+oy,oz),.038,dark)
    b.box('Belt_safety_back',(.475,1.14,.85),(.035,.45,1.91),iron)
    # Existing car-engine upgrade fills the same bay and mates to its coupling.
    before=set(b.col.objects)
    b.box('Engine_sump',(1.92,.64,1.67),(1.12,.32,.64),iron,bevel=.035)
    b.box('Salvaged_engine_block',(1.92,1.03,1.67),(1.12,.57,.66),iron,bevel=.035)
    for z in [1.47,1.87]: b.box('Rocker_cover',(1.92,1.38,z),(1.18,.18,.25),iron,bevel=.032)
    b.cyl('Air_cleaner',(1.92,1.57,1.67),.23,.16,iron,n=24 if b.lod=='near' else 12)
    b.cyl('Output_shaft',(1.26,1.06,1.67),.061,.23,iron,axis='x')
    ring_x(b,'Engine_coupling_half',1.22,1.06,1.67,.062,.20,.10)
    for x in [1.40,2.42]:
        for z in [1.20,2.14]: b.beam('Engine_mount_leg',(x,.43,z),(x,.85,1.67+(z-1.67)*.58),.075,iron)
    if b.lod!='far':
        for i in range(4): tube(b,'Manifold_stub',[(1.52+i*.25,1.0,2.0),(1.52+i*.25,.93,2.17)],.039,.015)
        tube(b,'Engine_exhaust',[(1.54,.94,2.17),(2.48,.94,2.17),(2.60,.87,2.30)],.052,.015)
    b.box('Engine_oil_pan',(1.91,.43,1.67),(.89,.035,.58),dark,bevel=0)
    mark_since(b,before,'MountedEngine')

report={}; runtime=[]; cols=[]
pivots={'VentilationCrank':(2.52,1.22,0),'VentilationPinion':(1.04,CY,0),'VentilationCoupling':(1.10,1.06,1.67),'MountedEngine':(0,0,0)}
for lod in ['near','medium','far']:
    random.seed(912); b=Build(lod); cols.append(b.col)
    blower(b); exhaust(b); drive(b)
    for ob in b.col.objects:
        # Duct collars are iron, not the crank's wood material. This also keeps
        # the moving gear additions within the legacy overall surface budget.
        if ob.get('assembly','Steel')=='Steel':
            for index,m in enumerate(ob.data.materials):
                if m==accent: ob.data.materials[index]=iron
        if any(m==brick for m in ob.data.materials):
            for uv in ob.data.uv_layers.active.data: uv.uv*=3.33
    report[lod]={'triangles':0,'surfaces':0,'parts':len(b.col.objects),'assemblies':{}}
    for group in sorted(set(ob.get('assembly','Steel') for ob in b.col.objects)):
        bpy.ops.object.select_all(action='DESELECT'); copies=[]
        for original in b.col.objects:
            if original.get('assembly','Steel')!=group: continue
            ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join()
        ob=bpy.context.object; ob.name=group+'_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        ob.data.calc_loop_triangles(); count=len(ob.data.loop_triangles)
        report[lod]['triangles']+=count; report[lod]['surfaces']+=len(ob.data.materials)
        report[lod]['assemblies'][group]={'triangles':count,'surfaces':len(ob.data.materials)}
        assert all(abs(v.co.x)<=3.001 and abs(v.co.y)<=3.001 and -.001<=v.co.z<4 for v in ob.data.vertices),(lod,group)
        if group!='Steel':
            parent=next((r for r in runtime if r.name==group),None)
            if parent is None:
                parent=bpy.data.objects.new(group,None); scene.collection.objects.link(parent); parent.location=xyz(pivots[group]); runtime.append(parent)
            for v in ob.data.vertices: v.co-=parent.location
            ob.parent=parent
        runtime.append(ob)
    assert report[lod]['triangles']<{'near':16000,'medium':8000,'far':4000}[lod],report[lod]
for name,p in {'Port_air':(-3,1.05,0),'Port_exhaust':(0,3.2,-3),'EngineMount':(1.92,.43,1.67),'DriveCoupling':(1.16,1.06,1.67),'EngineOutput':(1.17,1.06,1.67),'ManualAccess':(3.28,0,0)}.items():
    ob=bpy.data.objects.new(name,None); scene.collection.objects.link(ob); ob.location=xyz(p); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,'ventilation_salvaged.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering',export_all_vertex_colors=False)
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'ventilation_salvaged.blend'))
with open(os.path.join(a.output,'ventilation_salvaged_metrics.json'),'w') as f: json.dump(report,f,indent=2)
print('VENTILATION_COMPLETE',json.dumps(report))
