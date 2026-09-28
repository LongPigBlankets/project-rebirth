"""Three-mould foundry with travelling screw press and geared transfer jib.
Blender --background --python this.py -- --kind casting_mould --output DIR --project REPO
Metres, Godot Y-up. Shared baked materials; articulated groups, not frame copies.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/steel_builder.py').read_text()
exec(compile(source.split('\nBUILDERS=')[0],'casting_shared','exec'))
vent=Path(project,'tools/blender/ventilation_builder.py').read_text()
exec(compile(vent[vent.index('def surface('):vent.index('\ndef blower(')],'curved_geometry','exec'))
base_decorate=decorate
def decorate(ob,lod,tint=None,bevel=0):
    return base_decorate(ob,lod,1 if tint is None else tint,bevel if bevel>=.018 else 0)

blue=mat('Cast_Blue',(.10,.15,.17),.78,.3)
refractory=mat('Cast_Refractory',(.45,.42,.34),.97)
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
mapped(blue,'chamber/process_chamber_industrial_Pilot_Chamber_BlueShell')
mapped(refractory,'chamber/process_chamber_industrial_Pilot_Chamber_Refractory')
mapped(iron,'ventilation/ventilation_salvaged_Pilot_Steelworks_Iron'); iron.name='Cast_Iron'
dark.name='Cast_MouldCoating'; dark.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.022,.026,.025,1)
ember.name='Cast_Hot'; bs=ember.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.85,.14,.018,1); bs.inputs['Emission Color'].default_value=(1,.20,.015,1); bs.inputs['Emission Strength'].default_value=.8
accent=iron
PIVOTS={'PressCarriage':(0,0,0),'PressRam':(0,0,0),'CastingFill':(0,.31,.27),'CastingStream':(0,.40,-.59),'CastingBath':(0,0,0),'CastingBar':(0,.46,.27),'OutputBar':(0,.92,2.14),'CraneYaw':(2.48,0,1.55),'CraneTrolley':(0,3.39,0),'CraneChain':(0,0,0),'CraneGrab':(0,0,0)}
PARENTS={'PressRam':'PressCarriage','CraneTrolley':'CraneYaw','CraneChain':'CraneTrolley','CraneGrab':'CraneTrolley'}
for i,x in enumerate([-1.12,0,1.12]): PIVOTS['Stopper%d'%i]=(x,.61,-1.17)

def mark(b,before,group):
    for ob in set(b.col.objects)-before: ob['assembly']=group
def assembly(b,group,fn):
    before=set(b.col.objects); fn(); mark(b,before,group)
def ring_points(w,d,r,n):
    pts=[]
    for cx,cz,start in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
        for i in range(n+1):
            t=math.radians(start+i*90/n); pts.append((cx+r*math.cos(t),cz+r*math.sin(t)))
    return pts
def rounded(b,name,x,z,rings,m):
    # Rings: y, width, length, corner radius. Closed contours, true open cavities.
    n={'near':5,'medium':3,'far':1}[b.lod]; verts=[]
    for y,w,d,r in rings:
        verts.extend((x+px,y,z+pz) for px,pz in ring_points(w,d,r,n))
    k=len(verts)//len(rings)
    faces=[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(len(rings)-1) for i in range(k)]
    ob=surface(b,name,verts,faces,m,False)
    return ob
def plate(b,name,p,size,m=iron): return b.box(name,p,size,m,bevel=.022)
def footing(b,x,z):
    plate(b,'Foundation_foot',(x,.075,z),(.42,.15,.40),refractory)
    plate(b,'Base_plate',(x,.18,z),(.34,.06,.32))
    if b.lod=='near':
        for dx in [-.1,.1]: b.cyl('Anchor_nut',(x+dx,.237,z),.026,.045,n=6)
def wheel(b,name,p,r=.22):
    b.wheel(name,p,r,axis='x')
    b.cyl(name+'_grip',(p[0]+.09,p[1],p[2]+r-.035),.026,.18,axis='x',n=8)
def cut_slot(b,ob,x,z,r=.067):
    cutter=b.cyl('Temporary_nozzle',(x,.57,z),r,.6,n=12 if b.lod=='near' else 8)
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Nozzle_bore','BOOLEAN'); mod.operation='DIFFERENCE'; mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(cutter,do_unlink=True)

def build(b):
    # Low cast bed; mould floor .29, fill .31-.55, lip .64. Gravity inlet .8m.
    for x in [-1.75,1.75]:
        for z in [-1.65,1.18]: footing(b,x,z)
        plate(b,'Bed_stringer',(x,.25,-.25),(.15,.25,3.5),blue)
    for z in [-1.62,.1,1.2]: plate(b,'Bed_crossmember',(0,.25,z),(3.57,.20,.14),blue)
    for x in [-1.12,0,1.12]:
        rounded(b,'Tapered_ingot_mould',x,.27,[(.28,.73,1.69,.08),(.64,.98,1.98,.12),(.64,.78,1.78,.10),(.31,.56,1.53,.08),(.28,.73,1.69,.08)],iron)
        plate(b,'Mould_floor',(x,.30,.27),(.60,.04,1.56),dark)
        for side in [-1,1]:
            for z in [-.35,.45,1.0]:
                b.beam('Mould_cast_rib',(x+side*.385,.31,z),(x+side*.51,.62,z),.063)
            b.cyl('Mould_trunnion',(x+side*.54,.45,.30),.055,.16,axis='x',n=12 if b.lod=='near' else 8)
            plate(b,'Trunnion_bearing',(x+side*.54,.37,.30),(.15,.25,.19),blue)
        if b.lod!='far':
            for z in [-.65,1.17]:
                for dx in [-.32,.32]: b.cyl('Mould_lug',(x+dx,.70,z),.043,.11,n=8)
    # Rounded low tundish; front protrudes over rear end of moulds for short drop.
    rounded(b,'Tundish_shell',0,-1.34,[(.48,3.53,.74,.25),(.86,3.80,1.12,.33),(.86,3.64,.96,.28),(.50,3.38,.61,.20),(.48,3.53,.74,.25)],blue)
    rounded(b,'Replaceable_tundish_lining',0,-1.34,[(.51,3.38,.61,.20),(.84,3.64,.96,.28),(.84,3.45,.78,.23),(.59,3.12,.42,.15),(.51,3.38,.61,.20)],refractory)
    floor=plate(b,'Tundish_bottom',(0,.55,-1.27),(3.38,.10,.78),refractory)
    for i,x in enumerate([-1.12,0,1.12]):
        cut_slot(b,floor,x,-1.17)
        # Refractory spout carries the controlled stream downhill over mould rear.
        tube(b,'Nozzle_throat',[(x,.62,-1.17),(x,.53,-1.17)],.088,.023,refractory)
        plate(b,'Pour_spout_bed',(x,.48,-.86),(.20,.06,.65),refractory)
        for side in [-1,1]: plate(b,'Spout_cheek',(x+side*.10,.55,-.86),(.04,.13,.65),refractory)
        def stopper(x=x):
            b.cyl('Ceramic_stopper',(x,.88,-1.17),.043,.52,refractory,n=12 if b.lod=='near' else 8)
            b.cyl('Stopper_head',(x,.62,-1.17),.065,.07,refractory,n=12 if b.lod=='near' else 8)
        assembly(b,'Stopper%d'%i,stopper)
        b.beam('Stopper_link_guide',(x,1.18,-1.17),(x,1.18,-1.68),.032)
        b.beam('Stopper_guide',(x,.84,-1.77),(x,1.22,-1.77),.048)
    b.trough('Molten_inlet',(0,-3),(0,-1),1.15,height=.8,width=.9,hot=False)
    # Replace all inherited trough brick surfaces with the common refractory.
    for ob in b.col.objects:
        for j,m in enumerate(ob.data.materials):
            if m==brick: ob.data.materials[j]=refractory
    footing(b,0,-2.63)
    b.beam('Inlet_support',(0,.19,-2.63),(0,.62,-2.63),.15)
    # Two rails carry one press carriage across all three slots. End stands leave
    # the rear feed and front extraction path clear. No three giant duplicate rigs.
    for x in [-1.93,2.42]:
        for z in [-.72,1.20]:
            footing(b,x,z); plate(b,'Press_column',(x,1.16,z),(.13,1.95,.16),blue)
        plate(b,'Press_end_bridge',(x,2.10,.24),(.25,.18,2.20),blue)
    for z in [-.72,1.20]: plate(b,'Press_traverse_rail',(.245,2.12,z),(4.6,.15,.12))
    b.cyl('Traverse_leadscrew',(.245,2.27,-.88),.035,4.58,axis='x',n=12 if b.lod=='near' else 8)
    plate(b,'Traverse_gearbox',(2.48,1.12,-.88),(.25,.28,.30),blue)
    b.beam('Traverse_drive_shaft',(2.48,1.25,-.88),(2.48,2.27,-.88),.04)
    wheel(b,'Traverse_handwheel',(2.69,1.12,-.88),.21)
    def carriage():
        plate(b,'Sliding_crosshead',(0,2.20,.24),(.98,.19,2.18))
        for z in [-.72,1.20]:
            for x in [-.37,.37]: b.cyl('Carriage_roller',(x,2.14,z),.08,.13,axis='z',n=12 if b.lod=='near' else 8)
        plate(b,'Screw_nut_housing',(0,2.38,.27),(.33,.24,.34))
        for x in [-.34,.34]: b.cyl('Ram_guide',(x,1.78,.27),.035,1.0,n=12 if b.lod=='near' else 8)
        # Low crank turns the sleeve through an enclosed vertical gearbox.
        b.beam('Press_drive_column',(.49,1.12,.60),(.49,2.4,.60),.07)
        plate(b,'Press_reduction_case',(.40,2.38,.4),(.55,.22,.34))
        wheel(b,'Press_control',(.60,1.12,.60),.19)
    assembly(b,'PressCarriage',carriage)
    def ram():
        plate(b,'Full_length_press_platen',(0,1.48,.27),(.75,.16,1.74))
        b.cyl('Press_screw',(0,2.24,.27),.075,1.40,n={'near':20,'medium':12,'far':8}[b.lod])
        if b.lod!='far':
            # Low-poly thread crest: baked metal carries sub-pixel relief.
            for i in range(18 if b.lod=='near' else 8): b.cyl('Screw_thread',(0,1.59+i*1.24/(17 if b.lod=='near' else 7),.27),.090,.018,n=10 if b.lod=='near' else 6)
        for x in [-.31,.31]: plate(b,'Platen_guide_boss',(x,1.61,.27),(.14,.16,.17))
    assembly(b,'PressRam',ram)
    # Shared manually operated jib; beam extends west, with a movable trolley.
    # Ballasted anchored raft and triangulated load path. Fixed to the chassis,
    # not a swinging counterweight in the mould/worker clearance envelope.
    plate(b,'Crane_foundation_raft',(2.43,.12,1.80),(.94,.24,1.92),refractory)
    plate(b,'Crane_anchor_plate',(2.48,.28,1.55),(.58,.08,.58))
    if b.lod=='far':
        plate(b,'Crane_ballast_mass',(2.43,.48,2.24),(.84,.44,.88),refractory)
    else:
        for y in [.37,.59]:
            plate(b,'Stacked_ballast_block',(2.43,y,2.24),(.84,.20,.88),refractory)
        for x in [2.04,2.82]:
            plate(b,'Ballast_retaining_strap',(x,.71,2.24),(.065,.055,.94))
            for z in [1.80,2.68]:
                plate(b,'Ballast_tie_down',(x,.47,z),(.065,.51,.055))
        b.beam('Crane_backstay',(2.48,2.27,1.55),(2.48,.29,2.64),.11)
        b.beam('Crane_chassis_tie',(2.48,.80,1.55),(1.75,.27,1.15),.12,blue)
        for x in [2.26,2.70]:
            for z in [1.33,1.77]: b.cyl('Crane_anchor_nut',(x,.345,z),.038,.07,n=6)
    b.cyl('Crane_column',(2.48,1.785,1.55),.15,3.25,blue,n={'near':32,'medium':16,'far':10}[b.lod])
    for y in [.3,3.22]: tube(b,'Column_bearing',[(2.48,y,1.55),(2.48,y+.10,1.55)],.20,.05)
    for side in [-1,1]: b.beam('Column_gusset',(2.48+side*.25,.32,1.55),(2.48,1.04,1.55),.10)
    wheel(b,'Crane_slew_control',(2.72,1.1,1.55),.21)
    b.beam('Crane_geared_drive',(2.59,1.10,1.55),(2.59,3.22,1.55),.045)
    def jib():
        plate(b,'Jib_I_beam',(.48,3.49,1.55),(4.02,.17,.17))
        plate(b,'Jib_top_flange',(.48,3.59,1.55),(4.02,.04,.28))
        plate(b,'Jib_lower_flange',(.48,3.39,1.55),(4.02,.04,.27))
        b.beam('Jib_diagonal',(2.48,2.94,1.55),(.65,3.45,1.55),.08)
        b.cyl('Jib_slew_bearing',(2.48,3.35,1.55),.24,.3,n={'near':24,'medium':12,'far':8}[b.lod])
    assembly(b,'CraneYaw',jib)
    # Nested group geometry uses origin-local coordinates; export binds hierarchy.
    def trolley():
        plate(b,'Hoist_trolley',(0,3.37,0),(.27,.13,.37))
        for z in [-.16,.16]: b.cyl('Hoist_wheel',(0,3.48,z),.075,.08,axis='z',n=12 if b.lod=='near' else 8)
        b.cyl('Chain_block',(0,3.17,0),.15,.17,axis='z',n=16 if b.lod=='near' else 8)
    assembly(b,'CraneTrolley',trolley)
    def chain():
        # Long unbroken load chain; runtime stretches only this inexpensive group.
        b.cyl('Load_chain',(0,-.5,0),.018,1.0,n=8 if b.lod=='near' else 6)
        if b.lod=='near':
            for i in range(12): b.cyl('Chain_link',(0,-.04-i*.08,0),.026,.032,n=6)
    assembly(b,'CraneChain',chain)
    def grab():
        b.cyl('Tong_pin',(0,.22,0),.05,.16,axis='z',n=10 if b.lod=='near' else 6)
        for side in [-1,1]:
            b.beam('Tong_upper',(0,.25,0),(side*.34,.10,0),.035)
            b.beam('Tong_jaw',(side*.34,.10,0),(side*.32,-.13,0),.045)
            b.beam('Tong_grip',(side*.32,-.13,0),(side*.22,-.13,0),.045)
    assembly(b,'CraneGrab',grab)
    # Visible endless manual chain mounted on the post: no hidden electric motor.
    for z in [1.42,1.68]: b.beam('Manual_hoist_chain',(2.59,.8,z),(2.59,2.55,z),.023)
    b.beam('Hand_chain_loop',(2.59,.8,1.42),(2.59,.8,1.68),.023)
    plate(b,'Hand_chain_gear',(2.57,2.53,1.55),(.18,.24,.30))
    # Product interface identical to Cooling rollers, no cooling treatment here.
    for x in [-.46,.46]: plate(b,'Output_stringer',(x,.73,2.25),(.12,.2,1.50),blue)
    for z in [1.56,1.87,2.18,2.49,2.90]:
        b.cyl('Output_roller',(0,.71,z),.085,.83,axis='x',n=16 if b.lod=='near' else 8)
    for z in [1.7,2.65]:
        for x in [-.38,.38]: footing(b,x,z); b.beam('Output_leg',(x,.19,z),(x,.71,z),.08)
    plate(b,'Slag_pan',(0,.09,-.5),(.72,.08,.66),iron)
    # Articulated hot geometry uses a single opaque emissive material, no lights.
    assembly(b,'CastingFill',lambda: rounded(b,'Rising_liquid',0,.27,[(.31,.55,1.50,.07),(.53,.69,1.68,.09),(.53,.001,.001,.0001),(.31,.001,.001,.0001),(.31,.55,1.50,.07)],ember))
    def stream():
        b.cyl('Falling_stream',(0,.43,-.59),.029,.24,ember,n=10 if b.lod=='near' else 6)
        plate(b,'Spout_liquid',(0,.535,-.87),(.145,.025,.63),ember)
    assembly(b,'CastingStream',stream)
    def bath():
        rounded(b,'Tundish_melt',0,-1.30,[(.65,3.29,.58,.17),(.67,3.29,.58,.17),(.67,.001,.001,.0001),(.65,.001,.001,.0001),(.65,3.29,.58,.17)],ember)
        plate(b,'Inlet_melt',(0,.70,-2.43),(.68,.025,1.14),ember)
    assembly(b,'CastingBath',bath)
    def bar(p):
        x,y,z=p
        rounded(b,'Pressed_hot_bar',x,z,[(y-.13,.55,1.50,.07),(y+.13,.69,1.68,.09),(y+.13,.001,.001,.0001),(y-.13,.001,.001,.0001),(y-.13,.55,1.50,.07)],ember)
    assembly(b,'CastingBar',lambda: bar(PIVOTS['CastingBar']))
    # Shorter display billet on the fixed output tongue remains fully in footprint.
    assembly(b,'OutputBar',lambda: bar(PIVOTS['OutputBar']))

report={}; runtime=[]; cols=[]
for lod in ['near','medium','far']:
    random.seed(913); b=Build(lod); cols.append(b.col); build(b)
    import casting_finishes
    casting_finishes.apply(b,project,a.output)
    report[lod]={'triangles':0,'surfaces':0,'assemblies':{}}
    for group in ['Steel']+list(PIVOTS):
        originals=[o for o in b.col.objects if o.get('assembly','Steel')==group]
        if not originals: continue
        bpy.ops.object.select_all(action='DESELECT'); copies=[]
        for orig in originals:
            ob=orig.copy(); ob.data=orig.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0]
        if len(copies)>1: bpy.ops.object.join()
        ob=bpy.context.object; ob.name=group+'_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
        count=len(ob.data.loop_triangles); surfaces=len(ob.data.materials)
        report[lod]['triangles']+=count; report[lod]['surfaces']+=surfaces; report[lod]['assemblies'][group]={'triangles':count,'surfaces':surfaces}
        if group in PIVOTS:
            parent=next((r for r in runtime if r.name==group),None)
            if parent is None:
                parent=bpy.data.objects.new(group,None); scene.collection.objects.link(parent); parent.location=xyz(PIVOTS[group]); runtime.append(parent)
            for v in ob.data.vertices: v.co-=Vector(xyz(PIVOTS[group]))
            ob.parent=parent
        runtime.append(ob)
    assert report[lod]['triangles']<{'near':16000,'medium':8000,'far':4000}[lod],report[lod]
for name,parent_name in PARENTS.items():
    node=next(o for o in runtime if o.name==name); parent=next(o for o in runtime if o.name==parent_name); node.parent=parent
for name,p0 in {'Port_molten':(0,.8,-3),'Port_casting':(0,.8,3),'CastingRig':(0,0,0)}.items():
    ob=bpy.data.objects.new(name,None); scene.collection.objects.link(ob); ob.location=xyz(p0); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(Path(a.output,'casting_press.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering',export_all_vertex_colors=False)
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,'casting_press.blend')))
Path(a.output,'casting_press_metrics.json').write_text(json.dumps(report,indent=2))
print('CASTING_COMPLETE',json.dumps(report))
