"""Four early-industry buildings. Metres, Y-up design, articulated three-LOD GLBs.
Blender --background --python power_builder.py -- --kind water_wheel --output DIR --project REPO
Reuses the game's existing baked timber, brick and metal maps (no new 4K textures).
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/exhaust_builder.py').read_text()
exec(compile(source.split('\nexport_asset(')[0],'power_shared','exec'))
iron.name='Power_Iron'; brick.name='Power_Brick'; refractory.name='Power_Stone'; blue.name='Power_Blue'; dark.name='Power_Soot'
wood=mat('Power_Timber',(.17,.10,.048),.92)
for suffix in ['Color','Normal','Roughness']:
    img=bpy.data.images.load(str(Path(project,'assets/buildings/storage/timber_storage_Storage_Timber_'+suffix+'.png'))); img.pack()
    img.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
    nodes=wood.node_tree.nodes; links=wood.node_tree.links; bs=nodes.get('Principled BSDF'); tex=nodes.new('ShaderNodeTexImage'); tex.image=img
    if suffix=='Normal':
        normal=nodes.new('ShaderNodeNormalMap'); normal.inputs['Strength'].default_value=.16
        links.new(tex.outputs[0],normal.inputs['Color']); links.new(normal.outputs[0],bs.inputs['Normal'])
    else: links.new(tex.outputs[0],bs.inputs['Base Color' if suffix=='Color' else 'Roughness'])
copper=mat('Power_Copper',(.30,.13,.052),.46,.7)
PIVOTS={}
def moving(b,group,pivot,fn):
    PIVOTS[group]=pivot; before=set(b.col.objects); fn()
    for ob in set(b.col.objects)-before: ob['assembly']=group
def shaft(b,name,start,end,r=.12,m=iron):
    p=Vector(start); q=Vector(end); ob=b.cyl(name,(0,0,0),r,(q-p).length,m)
    ob.location=xyz((p+q)/2)
    ob.rotation_euler=(Vector(xyz(q))-Vector(xyz(p))).to_track_quat('Z','Y').to_euler()
    return ob
def ring_x(b,name,x,y,z,r,width,m=iron):
    tube(b,name,[(x-width/2,y,z),(x+width/2,y,z)],r,.065,m)
def bolts(b,x,y,z,r,axis='x'):
    if b.lod!='near': return
    for i in range(8):
        t=i*math.tau/8
        b.cyl('Flange_bolt',(x,y+r*math.sin(t),z+r*math.cos(t)) if axis=='x' else (x+r*math.cos(t),y+r*math.sin(t),z),.032,.06,iron,axis=axis,n=6)
def bearing(b,x,y,z):
    plate(b,'Bearing_plinth',(x,y*.5,z),(.48,y,.66),brick)
    plate(b,'Bearing_foot',(x,y-.18,z),(.54,.12,.65),iron)
    b.cyl('Split_bearing',(x,y,z),.25,.40,iron,axis='x')
    for dz in [-.25,.25]: b.cyl('Bearing_nut',(x,y-.07,z+dz),.047,.10,iron,n=6)
def coupling(b,x,y=1.05):
    b.cyl('Shaft_coupling',(x,y,0),.21,.20,iron,axis='x'); bolts(b,x,y,0,.15)
def coking(b):
    plate(b,'Brick_foundation',(0,.13,0),(7.7,.26,5.5),refractory)
    plate(b,'Retort_bank',(0,1.37,-.10),(6.5,2.35,3.45),brick)
    plate(b,'Sooted_coping',(0,2.61,-.10),(6.7,.18,3.65),dark)
    for x in [-2.2,0,2.2]:
        # Recessed, sealed coking retorts: arched brickwork, bolted iron doors.
        plate(b,'Door_recess',(x,1.22,1.64),(1.68,1.83,.10),dark)
        plate(b,'Retort_door',(x,1.18,1.73),(1.37,1.61,.13),iron)
        for dz in [-.64,.64]: plate(b,'Door_stiffener',(x+dz,1.2,1.83),(.075,1.50,.07),iron)
        for y in [.54,1.78]:
            plate(b,'Door_lock_bar',(x,y,1.88),(1.66,.10,.12),iron)
            b.wheel('Door_lock_wheel',(x+.50,y,2.01),.14,axis='z')
        for i in range(9 if b.lod!='far' else 5):
            n=9 if b.lod!='far' else 5; t=(i+.5)*math.pi/n
            ob=plate(b,'Arch_voussoir',(0,0,0),(.28,.28,.25),brick)
            ob.location=xyz((x+.88*math.cos(t),1.56+.83*math.sin(t),1.78))
            ob.rotation_euler.y=math.pi/2-t
        plate(b,'Coal_loading_apron',(x,.31,2.12),(1.66,.16,1.04),iron)
        b.cyl('Roof_charge_neck',(x,2.80,-.18),.48,.30,iron)
        b.cyl('Sealed_charge_lid',(x,2.98,-.18),.55,.11,iron)
        b.beam('Lid_handle',(x-.2,3.08,-.18),(x+.2,3.08,-.18),.055,iron)
        for dx in [-.2,.2]: b.beam('Handle_foot',(x+dx,3.0,-.18),(x+dx,3.08,-.18),.055,iron)
    for x in [-2.7,2.7]:
        plate(b,'Brick_flue',(x,3.70,-1.05),(.72,2.6,.72),brick)
        tip=plate(b,'Blackened_stack_tip',(x,4.96,-1.05),(.78,.22,.78),dark)
        # Open mouth with inner soot rather than a plugged solid chimney.
        bore(b,tip,(x,5.03,-1.05),.24,.7,'y')
    for x in [-3.34,3.34]:
        for z in [-1.65,1.58]: plate(b,'Retaining_strap',(x,1.40,z),(.10,2.43,.12),iron)
    for x in [-3.45,3.45]:
        b.beam('Stoking_rail',(x,.65,1.15),(x,.65,2.55),.05,iron)
        for z in [1.2,2.5]: b.beam('Rail_leg',(x,.2,z),(x,.65,z),.05,iron)
    if b.lod!='far':
        for i in range(18): b.lump('Coal_spill',(-2.8+random.random()*5.6,.30,2.0+random.random()*.55),(.09,.07,.08),dark)
    PIVOTS.clear()
def waterwheel(b):
    # Wet strip occupies the western two metres; gearing and access stay on land.
    for x in [-2.85,-.82]:
        for z in [-1.35,1.35]:
            plate(b,'Pier_foot',(x,.05,z),(.48,.38,.70),refractory)
            b.beam('Timber_wheel_post',(x,.0,z),(x,3.28,z),.23,wood)
        b.beam('Axle_crosshead',(x,2.77,-1.52),(x,2.77,1.52),.25,wood)
        for z in [-1.35,1.35]: b.beam('Knee_brace',(x,1.75,z),(x,2.76,z*.4),.16,wood)
    center=(-1.86,2.68,0)
    def rotor():
        shaft(b,'Timber_axle',(-2.95,2.68,0),(.20,2.68,0),.21,wood)
        for x in [-2.65,-1.08]:
            ring_x(b,'Iron_tyre',x,2.68,0,2.42,.11,iron)
            ring_x(b,'Timber_felly',x,2.68,0,2.29,.19,wood)
            b.cyl('Axle_hub',(x,2.68,0),.34,.3,iron,axis='x')
            for i in range(10):
                t=i*math.tau/10
                b.beam('Wheel_spoke',(x,2.68,0),(x,2.68+2.23*math.cos(t),2.23*math.sin(t)),.14,wood)
        for i in range(28 if b.lod!='far' else 20):
            n=28 if b.lod!='far' else 20; t=i*math.tau/n
            ob=plate(b,'Paddle',(0,0,0),(1.53,.36,.12),wood)
            ob.location=xyz((-1.86,2.68+2.27*math.cos(t),2.27*math.sin(t)))
            ob.rotation_euler.x=t
    moving(b,'WheelRotor',center,rotor)
    for x in [-2.85,-.82]: b.cyl('Axle_bearing',(x,2.68,0),.31,.24,iron,axis='x')
    # Covered two-stage gearing brings the high wheel axle to standard shaft height.
    plate(b,'Gear_pedestal',(.48,.60,0),(1.25,1.0,1.1),brick)
    for x in [-.1,.92]:
        plate(b,'Gear_case_side',(x,1.99,0),(.13,2.14,.96),iron)
    for y,r in [(2.68,.48),(1.91,.33),(1.05,.55)]:
        moving(b,'GearRotor'+str(int(y*100)),(.48,y,0),lambda y=y,r=r: b.cyl('Gear_wheel',(.48,y,0),r,.57,iron,axis='x'))
    plate(b,'Gear_case_cap',(.40,3.04,0),(1.26,.12,1.10),blue)
    bearing(b,1.8,1.05,0); shaft(b,'Output_shaft',(.35,1.05,0),(3,1.05,0)); coupling(b,2.90)
    for z in [-.9,.9]:
        b.beam('Service_rail',(.0,1.1,z),(2.3,1.1,z),.05,wood)
        for x in [0,2.3]: b.beam('Rail_upright',(x,.1,z),(x,1.1,z),.075,wood)
def piston(b):
    plate(b,'Masonry_bed',(0,.16,0),(5.6,.32,3.7),brick)
    for x in [-2.05,1.95]: bearing(b,x,1.05,0)
    moving(b,'DriveRotor',(0,1.05,0),lambda: shaft(b,'Through_shaft',(-3,1.05,0),(3,1.05,0)))
    coupling(b,-2.90); coupling(b,2.90)
    def crank():
        ring_x(b,'Flywheel_rim',-.85,1.05,0,.89,.21,iron)
        for i in range(6):
            t=i*math.tau/6; b.beam('Flywheel_spoke',(-.85,1.05,0),(-.85,1.05+.82*math.sin(t),.82*math.cos(t)),.09,iron)
        b.cyl('Crank_disc',(-.45,1.05,0),.35,.10,iron,axis='x')
        b.cyl('Crank_pin',(-.15,1.05,.30),.085,.60,iron,axis='x')
    moving(b,'CrankRotor',(0,1.05,0),crank)
    for x in [-.35,.35]:
        b.beam('Crosshead_slide',(x,1.05,.48),(x,1.05,1.62),.07,iron)
        plate(b,'Slide_support',(x,.71,1.48),(.17,.62,.23),brick)
    moving(b,'PistonSlider',(0,1.05,1.15),lambda: plate(b,'Crosshead',(0,1.05,1.15),(.67,.22,.31),iron))
    moving(b,'PistonRod',(0,1.05,.30),lambda: b.beam('Connecting_rod',(0,1.05,.30),(0,1.05,1.15),.09,iron))
    # Slatted safety guard gives the connector a legible chamber silhouette.
    for x in [-1.36,1.1]:
        for z in [-.74,.73]: b.beam('Guard_post',(x,.32,z),(x,2.25,z),.07,iron)
        b.beam('Guard_top',(x,2.25,-.74),(x,2.25,.73),.07,iron)
    for z in [-.74,.73]:
        for y in [.75,1.40,2.25]: b.beam('Guard_rail',(-1.36,y,z),(1.1,y,z),.035,iron)
    plate(b,'Oil_reservoir',(1.32,1.5,-.42),(.38,.48,.35),blue)
    tube(b,'Lubrication_line',[(1.32,1.3,-.42),(1.32,1.05,-.42),(.1,1.05,-.42)],.025,.008,copper)
def turbine(b):
    plate(b,'Generator_foundation',(0,.15,0),(5.7,.30,3.7),refractory)
    for x in [-1.45,1.45]:
        plate(b,'Machine_foot',(x,.43,0),(.68,.30,1.78),iron)
        plate(b,'Saddle',(x,.70,0),(.38,.53,1.28),blue)
    # Open-framed salvaged alternator. The name is a game abstraction, not a steam turbine.
    for x in [-1.55,1.55]:
        ring_x(b,'Cast_end_frame',x,1.25,0,.94,.23,blue)
        b.cyl('Rotor_bearing',(x,1.25,0),.25,.35,iron,axis='x')
        for i in range(6):
            t=i*math.tau/6; b.beam('End_frame_spoke',(x,1.25,0),(x,1.25+.87*math.sin(t),.87*math.cos(t)),.065,blue)
    for i in range(8 if b.lod!='far' else 6):
        n=8 if b.lod!='far' else 6; t=i*math.tau/n
        y=1.25+.73*math.sin(t); z=.73*math.cos(t)
        shaft(b,'Field_coil_core',(-1.3,y,z),(1.3,y,z),.15,iron)
        for x in [-.83,.83]:
            b.cyl('Copper_field_winding',(x,y,z),.21,.65,copper,axis='x')
            if b.lod=='near':
                for j in range(6): b.cyl('Winding_turn',(x-.25+j*.10,y,z),.217,.012,copper,axis='x',n=12)
    def rotor():
        shaft(b,'Generator_shaft',(-2.6,1.25,0),(2,1.25,0),.12,iron)
        b.cyl('Armature',(0,1.25,0),.46,2.5,iron,axis='x')
        for i in range(10):
            t=i*math.tau/10
            b.beam('Armature_copper',(-1.18,1.25+.47*math.sin(t),.47*math.cos(t)),(1.18,1.25+.47*math.sin(t),.47*math.cos(t)),.05,copper)
        ring_x(b,'Cooling_fan',1.83,1.25,0,.66,.06,iron)
        for i in range(8):
            t=i*math.tau/8; b.beam('Fan_blade',(1.83,1.25,0),(1.83,1.25+.61*math.sin(t),.61*math.cos(t)),.10,iron)
    moving(b,'GeneratorRotor',(0,1.25,0),rotor)
    # Short coaxial adapter from standard low shaft through a supported gearbox.
    plate(b,'Input_gearbox',(-2.42,1.14,0),(.40,.69,.65),iron)
    shaft(b,'Mechanical_inlet',(-3,1.05,0),(-2.42,1.05,0)); coupling(b,-2.9)
    plate(b,'Terminal_box',(1.02,2.38,0),(.85,.35,.62),blue)
    for x in [.8,1.23]:
        b.cyl('Ceramic_insulator',(x,2.71,0),.12,.34,refractory)
        tube(b,'Output_cable',[(x,2.88,0),(2.12,2.88,.2),(2.42,1.1,.2),(3,1.05,0)],.035,.012,copper)
    plate(b,'Electrical_dock',(2.80,1.05,0),(.30,.49,.53),blue)
    if b.lod!='far':
        for z in [-1.12,1.12]:
            for x in [-1.7,1.7]: b.beam('Safety_rail_post',(x,.30,z),(x,1.30,z),.045,iron)
            b.beam('Safety_rail',(-1.7,1.30,z),(1.7,1.30,z),.045,iron)

BUILD={'coking_furnace':coking,'water_wheel':waterwheel,'piston_chamber':piston,'electric_turbine':turbine}
markers={'coking_furnace':{},'water_wheel':{'Port_mechanical_out':(3,1.05,0)},'piston_chamber':{'Port_mechanical_in':(-3,1.05,0),'Port_mechanical_out':(3,1.05,0)},'electric_turbine':{'Port_mechanical_in':(-3,1.05,0),'Port_electricity_out':(3,1.05,0)}}
runtime=[]; cols=[]; report={}; roots={}
for lod in ['near','medium','far']:
    random.seed(941); b=Build(lod); cols.append(b.col); BUILD[a.kind](b)
    groups={}
    for ob in b.col.objects: groups.setdefault(ob.get('assembly','Static'),[]).append(ob)
    triangles=0; surfaces=0
    for group,objects in groups.items():
        bpy.ops.object.select_all(action='DESELECT'); copies=[]
        for original in objects:
            ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
        ob.name=group+'_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        ob.data.calc_loop_triangles(); triangles+=len(ob.data.loop_triangles); surfaces+=len(ob.data.materials)
        if group!='Static':
            if group not in roots:
                root=bpy.data.objects.new(group,None); scene.collection.objects.link(root); root.location=xyz(PIVOTS[group]); roots[group]=root; runtime.append(root)
            pivot=Vector(xyz(PIVOTS[group]))
            for v in ob.data.vertices: v.co-=pivot
            ob.parent=roots[group]
        runtime.append(ob)
    report[lod]={'triangles':triangles,'surfaces':surfaces}
    assert triangles<{'near':24000,'medium':14000,'far':8000}[lod],report
for name,point in markers[a.kind].items():
    ob=bpy.data.objects.new(name,None); scene.collection.objects.link(ob); ob.location=xyz(point); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(Path(a.output,a.kind+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols: col.hide_render=True; col.hide_viewport=True
cols[0].hide_render=False; cols[0].hide_viewport=False
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,a.kind+'.blend')))
Path(a.output,a.kind+'_metrics.json').write_text(json.dumps(report,indent=2))
print('POWER_ASSET_COMPLETE',a.kind,json.dumps(report))
