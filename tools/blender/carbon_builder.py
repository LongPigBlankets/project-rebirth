"""Carbon grinder, manually powered loader, and sealed short powder screw.
Blender --background --python carbon_builder.py -- --kind carbon_feeder --output DIR --project REPO
Godot metres, Y up. Retains catalogue footprint and 1.2m carbon port height.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/steel_builder.py').read_text()
exec(compile(source.split('\nBUILDERS=')[0],'steel_shared','exec'))
# Reuse geometry helpers, NOT the ventilation build or its baking side effects.
vent=Path(project,'tools/blender/ventilation_builder.py').read_text()
exec(compile(vent[vent.index('def surface('):vent.index('\ndef blower(')],'curved_geometry','exec'))
base_decorate=decorate
def decorate(ob,lod,tint=None,bevel=0):
    return base_decorate(ob,lod,tint,bevel if bevel>=.018 else 0)
def mapped(material,prefix):
    nodes=material.node_tree.nodes; links=material.node_tree.links; bs=nodes.get('Principled BSDF')
    for suffix in ['color','normal','roughness']:
        img=bpy.data.images.load(str(Path(project,'assets/buildings/steelworks',prefix+'_'+suffix+'.png'))); img.pack()
        img.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color'
        tex=nodes.new('ShaderNodeTexImage'); tex.image=img
        if suffix=='normal':
            nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.18
            links.new(tex.outputs[0],nm.inputs['Color']); links.new(nm.outputs[0],bs.inputs['Normal'])
        else: links.new(tex.outputs[0],bs.inputs['Base Color' if suffix=='color' else 'Roughness'])
mapped(iron,'ventilation/ventilation_salvaged_Pilot_Steelworks_Iron'); iron.name='Carbon_WornIron'
iron.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.35
mapped(brick,'octagonal/heat_source_octagonal_Pilot_Kiln_Brick'); brick.name='Carbon_Brick'
dark.name='Carbon_Coal'; dark.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.012,.013,.013,1)
accent.name='Carbon_Wood'; accent.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.12,.049,.018,1)
accent.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=0

def lathe(b,name,rings,m=iron):
    n={'near':48,'medium':24,'far':12}[b.lod]
    pts=[(r*math.cos(i*math.tau/n),y,r*math.sin(i*math.tau/n)) for y,r in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    ob=surface(b,name,pts,faces,m,True)
    # Cylindrical UVs prevent stretched triangular planar patches on the cone.
    for poly in ob.data.polygons:
        for li in poly.loop_indices:
            idx=ob.data.loops[li].vertex_index; i=idx%n; j=idx//n
            u=i/n
            if i==0 and any(ob.data.loops[k].vertex_index%n==n-1 for k in poly.loop_indices): u=1
            ob.data.uv_layers.active.data[li].uv=(u*3.8,rings[j][0]*.7)
    return ob
def mark(b,before,group):
    for ob in set(b.col.objects)-before: ob['assembly']=group
def pedestal(b,name,x,z,top=.44):
    b.box(name,(x,top/2,z),(.48,top,.48),brick,bevel=.022)
    b.box(name+'_plate',(x,top+.035,z),(.33,.07,.33))
    if b.lod=='near':
        for dx in [-.11,.11]:
            for dz in [-.11,.11]: b.cyl('Anchor',(x+dx,top+.092,z+dz),.025,.045,n=6)
def wheel(b,group,p,r=.26):
    before=set(b.col.objects); x,y,z=p
    ring_x(b,group+'_rim',x,y,z,r-.025,r,.05)
    for i in range(4):
        t=i*math.tau/4; b.beam('Spoke',p,(x,y+math.sin(t)*(r-.015),z+math.cos(t)*(r-.015)),.028)
    b.cyl('Hub',p,.06,.12,axis='x')
    b.cyl('Wood_grip',(x+.11,y,z+r-.04),.027,.20,accent,axis='x',n=10 if b.lod=='near' else 6)
    mark(b,before,group)

VAT_RISE=.85
LOADER_RISE=1.10

def carbon(b):
    # Raised hopper keeps the grinder above the sealed powder-feed throat.
    lathe(b,'Riveted_hopper',[(1.99,.24),(2.63,1.00),(3.35+VAT_RISE,1.00),(3.35+VAT_RISE,.955),(2.65,.955),(2.01,.20),(1.99,.24)])
    for y in [2.65,3.32+VAT_RISE]: lathe(b,'Reinforcing_band',[(y,1.008),(y+.055,1.008)])
    # Shallow drawdown depression, not a flat disc of coal.
    lathe(b,'Coal_fill',[(3.63,.001),(3.82,.25),(3.95,.72),(3.91,.93)],dark)
    rng=random.Random(926)
    for i in range({'near':70,'medium':28,'far':10}[b.lod]):
        t=rng.random()*math.tau; r=.30+math.sqrt(rng.random())*.36
        size=rng.uniform(.13,.23)
        b.lump('Coal_fragment',(math.cos(t)*r,3.94+rng.uniform(-.015,.045),math.sin(t)*r),(size,size*rng.uniform(.75,1.1),size*rng.uniform(.7,1.15)))
    for x in [-.86,.86]:
        for z in [-.80,.80]:
            pedestal(b,'Brick_pier',x,z)
            b.beam('Iron_leg',(x,.50,z),(x*.81,2.68,z*.86),.105)
        if x<0: b.beam('Diagonal_brace',(x,.55,-.8),(x*.81,2.36,.69),.045)
    if b.lod!='far':
        for k in range(8):
            t=k*math.tau/8
            b.beam('Panel_seam',(1.01*math.cos(t),2.67,1.01*math.sin(t)),(1.01*math.cos(t),3.30+VAT_RISE,1.01*math.sin(t)),.024)
            if b.lod=='near':
                for y in [2.71,3.39,4.07]:
                    tube(b,'Panel_rivet',[(1.014*math.cos(t),y,1.014*math.sin(t)),(1.04*math.cos(t),y,1.04*math.sin(t))],.021,.014)
        b.box('Repair_plate',(0,2.91,1.015),(.35,.23,.025))
    # Low loading tray; north edge is still the bulk-input port.
    b.box('Tray_floor',(0,.63,-2.45),(1.18,.09,1.08))
    for x in [-.59,.59]: b.box('Tray_cheek',(x,.80,-2.45),(.055,.38,1.08))
    b.box('Tray_front',(0,.80,-2.96),(1.18,.38,.05))
    b.box('Tray_bulk',(0,.70,-2.40),(1.0,.05,.70),dark)
    for x in [-.45,.45]:
        pedestal(b,'Tray_foot',x,-2.68,.18); b.beam('Tray_leg',(x,.22,-2.68),(x,.61,-2.68),.065)
    for i in range({'near':15,'medium':7,'far':3}[b.lod]):
        b.lump('Tray_coal',(rng.uniform(-.40,.40),.79,rng.uniform(-2.78,-2.23)),(.14,.13,.12))
    start=Vector((0,.87,-2.12)); end=Vector((0,3.46+LOADER_RISE,-.76)); axis=(end-start).normalized()
    tube(b,'Inclined_screw_casing',[tuple(start),tuple(end)],.18,.025)
    for f in [.13,.48,.86]:
        p=start.lerp(end,f); tube(b,'Loader_collar',[tuple(p-axis*.04),tuple(p+axis*.04)],.204,.04)
    # Boxed transfer hood encloses the screw end, with a genuinely open downward
    # discharge into the hopper. Avoid a too-tight self-intersecting tube elbow.
    b.box('Loader_head_cap',(0,3.67+LOADER_RISE,-.63),(.44,.045,.62))
    for x in [-.22,.22]: b.box('Loader_head_cheek',(x,3.48+LOADER_RISE,-.63),(.035,.38,.62))
    b.box('Loader_head_end',(0,3.48+LOADER_RISE,-.32),(.44,.38,.035))
    support_y=start.y+(end.y-start.y)*((-1.48-start.z)/(end.z-start.z))
    b.beam('Loader_trestle',(.38,.05,-1.53),(.20,support_y,-1.48),.065)
    # Gearbox surrounds the lower axial bearing. Handwheel drives it laterally.
    base=start-axis*.16
    tube(b,'Loader_axial_bearing',[tuple(base-axis*.12),tuple(start)],.12,.04)
    b.box('Loader_reduction_case',(.16,.88,-2.19),(.45,.37,.39),bevel=.03)
    b.cyl('Loader_input_shaft',(.62,1.10,-2.19),.044,.80,axis='x')
    b.box('Loader_input_bearing',(.38,1.03,-2.19),(.22,.28,.25),bevel=.025)
    pedestal(b,'Loader_drive_foot',.55,-2.19,.27)
    b.beam('Loader_drive_pedestal',(.55,.33,-2.19),(.55,1.10,-2.19),.10)
    wheel(b,'CarbonLoaderCrank',(1.03,1.10,-2.19),.25)
    # Grinder has a distinct rotor casing and service lid; no powder-through-gearbox.
    b.cyl('Grinder_body',(0,1.64,0),.33,.62,axis='x',n={'near':40,'medium':24,'far':12}[b.lod])
    b.cyl('Hopper_mill_neck',(0,1.98,0),.22,.16)
    b.cyl('Grinder_lid',(.34,1.64,0),.30,.07,axis='x')
    ring_x(b,'Mill_lid_rim',.38,1.64,0,.24,.31,.035)
    b.box('Mill_inspection',(.415,1.64,0),(.05,.22,.23),bevel=.02)
    if b.lod!='far':
        for i in range(10 if b.lod=='near' else 6):
            t=i*math.tau/(10 if b.lod=='near' else 6)
            b.cyl('Mill_lid_bolt',(.425,1.64+.265*math.sin(t),.265*math.cos(t)),.025,.04,axis='x',n=6)
    for x in [-.25,.25]:
        b.box('Mill_brick_foot',(x,.56,0),(.25,1.12,.38),brick,bevel=.02)
        b.box('Mill_mount',(x,1.24,0),(.19,.26,.32))
    # Offset throat bypasses rear drive bearing; gravity from grinder to feed screw.
    tube(b,'Powder_feed_throat',[(0,1.40,.20),(0,1.38,.39),(0,1.20,.39)],.115,.025)
    tube(b,'Powder_screw_barrel',[(0,1.20,.15),(0,1.20,3.0)],.065,.012)
    tube(b,'Powder_round_coupling',[(0,1.2,2.93),(0,1.2,3.0)],.095,.042)
    b.cyl('Powder_rear_bearing',(0,1.2,.10),.11,.15,axis='z')
    b.box('Powder_bevel_case',(0,1.2,-.12),(.28,.25,.29),bevel=.025)
    b.cyl('Powder_cross_shaft',(.38,1.2,-.12),.035,.66,axis='x')
    b.box('Drive_distribution_case',(.72,1.20,-.06),(.22,.29,.34),bevel=.025)
    # Actual gear axes are parallel X, 0.44m centres, 1:1 rotation opposite.
    b.cyl('Mill_axle',(.54,1.64,0),.05,.44,axis='x')
    before=set(b.col.objects)
    gear(b,'Mill_pinion',.74,1.64,0,.22,{'near':22,'medium':14,'far':10}[b.lod])
    mark(b,before,'CarbonMillPinion')
    before=set(b.col.objects)
    gear(b,'Mill_drive_gear',.74,1.20,0,.22,{'near':22,'medium':14,'far':10}[b.lod],math.pi/22)
    b.cyl('Mill_drive_shaft',(1.21,1.20,0),.045,1.04,axis='x')
    mark(b,before,'CarbonGrinderCrank')
    wheel(b,'CarbonGrinderCrank',(1.80,1.20,0),.27)
    pedestal(b,'Grinder_control_foot',1.48,0,.30)
    b.beam('Grinder_control_stand',(1.48,.36,0),(1.48,1.20,0),.10)
    b.cyl('Grinder_control_bearing',(1.48,1.20,0),.09,.17,axis='x')
    if b.lod!='far': b.box('Partial_gear_guard',(.66,1.47,-.27),(.08,.86,.055))
    pedestal(b,'Pipe_support',0,2.24,.25)
    b.beam('Pipe_stand',(0,.30,2.24),(0,1.13,2.24),.052)
    # Recessed terminal flight, not an exposed rotating blade or powder jet.
    n={'near':24,'medium':12,'far':6}[b.lod]
    pts=[]
    for i in range(n+1):
        t=i*math.tau/n; z=2.65+i*.22/n
        for r in [.016,.050]: pts.append((r*math.cos(t),1.2+r*math.sin(t),z))
    surface(b,'Recessed_terminal_flight',pts,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)])
    b.cyl('Terminal_axle',(0,1.20,2.74),.016,.32,axis='z',n=8)

def adapter(b):
    # Round opening in the chamber's existing rectangular inlet, no catalogue change.
    n={'near':32,'medium':16,'far':8}[b.lod]; pts=[]
    for z in [-4.995,-4.955]:
        for outer in [False,True]:
            for i in range(n):
                t=i*math.tau/n; c=math.cos(t); s=math.sin(t)
                r=min(.48/max(abs(c),1e-6),.38/max(abs(s),1e-6)) if outer else .054
                pts.append((r*c,1.2+r*s,z))
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,j,n+j,n+i),(2*n+i,3*n+i,3*n+j,2*n+j),(i,2*n+i,2*n+j,j),(n+i,n+j,3*n+j,3*n+i)])
    surface(b,'Carbon_adapter_plate',pts,faces)
    tube(b,'Chamber_powder_liner',[(0,1.2,-5),(0,1.2,-1.90)],.065,.012)

def export_model(name,build,pivots,anchors,bounds,budgets):
    report={}; runtime=[]; cols=[]
    for lod in ['near','medium','far']:
        random.seed(926); b=Build(lod); cols.append(b.col); build(b)
        for ob in b.col.objects:
            if any(m==brick for m in ob.data.materials):
                for uv in ob.data.uv_layers.active.data: uv.uv*=3.33
        import carbon_finishes
        carbon_finishes.apply(b,project,a.output,name)
        report[lod]={'triangles':0,'surfaces':0,'parts':len(b.col.objects),'assemblies':{}}
        for group in sorted(set(ob.get('assembly','Steel') for ob in b.col.objects)):
            bpy.ops.object.select_all(action='DESELECT'); copies=[]
            for original in b.col.objects:
                if original.get('assembly','Steel')!=group: continue
                ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
            bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join()
            ob=bpy.context.object; ob.name=(group if name=='carbon_grinder' else 'CarbonAdapter')+'_'+lod
            bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
            count=len(ob.data.loop_triangles); surfaces=len(ob.data.materials)
            report[lod]['triangles']+=count; report[lod]['surfaces']+=surfaces
            report[lod]['assemblies'][group]={'triangles':count,'surfaces':surfaces}
            assert all(abs(v.co.x)<=bounds+.001 and abs(v.co.y)<=bounds+.001 and -.001<=v.co.z<(4.8 if name=='carbon_grinder' else 4) for v in ob.data.vertices),(name,lod,group)
            if group!='Steel':
                parent=next((r for r in runtime if r.name==group),None)
                if parent is None:
                    parent=bpy.data.objects.new(group,None); scene.collection.objects.link(parent); parent.location=xyz(pivots[group]); runtime.append(parent)
                for v in ob.data.vertices: v.co-=parent.location
                ob.parent=parent
            runtime.append(ob)
        assert report[lod]['triangles']<budgets[lod],report[lod]
    for label,p in anchors.items():
        ob=bpy.data.objects.new(label,None); scene.collection.objects.link(ob); ob.location=xyz(p); runtime.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime: ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0]
    bpy.ops.export_scene.gltf(filepath=str(Path(a.output,name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering',export_all_vertex_colors=False)
    for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
    for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
    scene.view_settings.view_transform='AgX'
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,name+'.blend')))
    Path(a.output,name+'_metrics.json').write_text(json.dumps(report,indent=2))
    for col in cols:
        for ob in list(col.objects): bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.collections.remove(col)
    print('CARBON_COMPLETE',name,json.dumps(report))

export_model('carbon_grinder',carbon,{'CarbonLoaderCrank':(1.03,1.10,-2.19),'CarbonGrinderCrank':(1.80,1.20,0),'CarbonMillPinion':(.74,1.64,0)},
    {'Port_supply':(0,.8,-3),'Port_carbon':(0,1.2,3),'LoaderGearbox':(.16,.88,-2.19),'GrinderCenter':(0,1.64,0),'PowderFeed':(0,1.2,.39),'CoalFlowSurface':(0,3.94,0),'CoalDrop':(0,4.36,-.60)},3,{'near':16000,'medium':8000,'far':4000})
export_model('carbon_chamber_adapter',adapter,{}, {},5,{'near':1500,'medium':1000,'far':500})
