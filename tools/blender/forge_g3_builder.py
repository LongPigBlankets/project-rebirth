"""TL5 Forge G3, using the approved editable G2 as the fixed spatial contract."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from pipe_shapes import rounded_path
from contract_checks import anchors
from fabricated_ducts import ring
from forge_chimney import metal_top
from curved_shapes import smooth
import industrial_finishes as finishes

p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/forge-g3/scoped-contract.json').read_text());source=root/spec['base_source']
assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.hide_viewport=False
m={n:finishes.bind(finishes.material(root,n,'workshop','workshops',5),root,n) for n in ['FineConcrete','SatinSteel','SheetGrey','WorkingSteel','PolishedMetal','DarkAlloy']}
concrete=m['FineConcrete'];satin=m['SatinSteel'];sheet=m['SheetGrey'];steel=m['WorkingSteel'];polished=m['PolishedMetal'];panel=sheet;dark=m['DarkAlloy']
blue=bpy.data.materials['Forge_MetallurgyBlue'];iron=next(x for x in bpy.data.materials if x.get('token')=='Local_ForgedIron')
ceramic=bpy.data.materials['Workshop_Stone']
display=bpy.data.materials.new('Forge_ControlDisplay');display.use_nodes=True
bs=display.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.012,.027,.038,1);bs.inputs['Roughness'].default_value=.24
light=bpy.data.materials.new('Forge_LED');light.use_nodes=True;bs=light.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.60,.80,.88,1);bs.inputs['Emission Color'].default_value=(.45,.70,.90,1);bs.inputs['Emission Strength'].default_value=.4

def coords(o):return [(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices]
def bounds(o):
    pts=coords(o);return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
def signature(obs):
    return hashlib.sha256(json.dumps([(o.name,coords(o),[list(f.vertices) for f in o.data.polygons],[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in obs]).encode()).hexdigest()
def cut(ob,cutter):
    mod=ob.modifiers.new('Actual_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
def neutral(ob):
    for d in ob.data.color_attributes['Weathering'].data:d.color=(1,1,1,1)
def rematerial(ob,mat):
    ob.data.materials.clear();ob.data.materials.append(mat);neutral(ob)

def build(lod):
    random.seed(290930);col=bpy.data.collections['forge_g2_'+lod+'_editable'];col.name='forge_g3_'+lod+'_editable';b=Build(lod,col,steel,concrete);B=b.box
    protected=[o for o in col.objects if o.name.startswith(('Independent_concrete_raft','Stack_foundation','Press_foundation','Anvil_','Quench_'))];before=signature(protected)
    # Remove masonry, fossil-fuel hardware and hand lever. Foundations remain shared concrete.
    for ob in list(col.objects):
        brick=any(mat.get('token')=='Shared_Brick' for mat in ob.data.materials)
        stack=ob.get('assembly')=='ForgeStack' and not ob.name.startswith('Stack_foundation')
        obsolete=ob.name.startswith(('Burner_','Furnace_burner','Gas_','Host_gas','Control_pivot','Control_lever','Lever_grip','Side_brick_coping','Side_panel_rib'))
        if brick or stack or obsolete:bpy.data.objects.remove(ob,do_unlink=True);continue
        if ob.name.startswith(('Rear_infill_panel','Side_infill_panel','Furnace_steel_shell','Hydraulic_reservoir')):rematerial(ob,panel)
        if ob.name.startswith(('Roof_sheet','Standing_seam')):rematerial(ob,sheet)
    # Floor-borne metal posts carry the existing upper frame; clad panels fill between.
    for x in [-1.84,1.84]:
        for z in [.23,3.72]:
            B('Chassis_floor_plate',(x,.325,z),(.24,.05,.24),steel)
            B('Chassis_lower_post',(x,.6875,z),(.16,.675,.16),satin)
        for z0,z1 in [(.34,1.45),(1.47,2.56),(2.58,3.61)]:
            B('Wall_lower_panel',(x,.69,(z0+z1)/2),(.065,.66,z1-z0),panel)
        for y in [.345,1.025]:B('Wall_side_rail',(x,y,1.98),(.11,.05,3.80),satin)
        # Flush exterior category strip is attached to the lower cladding.
        B('Wall_blue_trim',(x+(-.038 if x<0 else .038),.90,1.98),(.016,.12,3.25),blue)
    for x in [-1.43,1.43]:
        B('Wall_rear_lower',(x,.68,.10),(.96,.70,.07),panel)
        B('Wall_rear_rail',(x,.335,.10),(.96,.07,.11),satin)
    # Electric chamber: former burner apertures are sealed with cast ceramic plugs and caps.
    for z in [1.96,2.38]:
        b.cyl('Electric_heater_ceramic_plug',(-1.47,1.93,z),.060,.18,ceramic)
        b.cyl('Electric_heater_service_cap',(-1.47,2.035,z),.10,.035,steel)
    for y in [1.40,1.64]:
        for z in [1.88,2.46]:
            b.cyl('Electric_heating_element',(-1.06,y,z),.014,.84,dark,axis='x')
            for x in [-1.47,-.67]:
                b.cyl('Heater_ceramic_support',(x,y,z),.028,.045,ceramic,axis='x')
                B('Heater_wall_seat',(x,y,z+(-.030 if z<2.17 else .030)),(.05,.05,.06),ceramic)
    # Raised insulated sliding door leaves the mouth fully open. Guides are outside the bore.
    for z in [1.64,2.70]:
        B('Door_guide',(-.59,2.035,z),(.095,1.68,.07),steel)
        for y in [1.30,1.92]:B('Door_guide_mount',(-.635,y,z),(.17,.08,.08),satin)
    B('Door_guide_bridge',(-.59,2.895,2.17),(.13,.04,1.13),satin)
    b.group='FurnaceDoor'
    B('Lift_door_shell',(-.535,2.47,2.17),(.08,.78,.98),panel)
    B('Lift_door_lining',(-.605,2.47,2.17),(.055,.72,.89),ceramic)
    B('Lift_door_blue_face',(-.489,2.47,2.17),(.012,.33,.91),blue)
    for z in [1.68,2.66]:B('Lift_door_slide',(-.59,2.47,z),(.10,.54,.04),dark)
    for z in [1.67,2.67]:B('Lift_door_actuator_clevis',(-.645,2.825,z),(.10,.05,.13),steel)
    b.group='Static'
    for z in [1.64,2.70]:
        b.cyl('Door_lift_actuator',(-.66,2.34,z),.045,.73,satin)
        b.cyl('Door_lift_rod',(-.66,2.76,z),.024,.18,polished)
        B('Door_actuator_lower_mount',(-.64,1.985,z),(.15,.055,.10),steel)
    # Electronic controls replace the gas train; conduit ends terminate at the cabinet/heater.
    B('Electric_furnace_control',(-1.44,1.35,.39),(.60,.70,.30),panel)
    for x in [-1.65,-1.23]:B('Electric_control_bracket',(x,1.35,.18),(.045,.42,.12),steel)
    B('Electric_control_screen',(-1.44,1.46,.55),(.30,.22,.022),display)
    for y in [1.41,1.46,1.51]:B('Furnace_screen_readout',(-1.44,y,.565),(.21,.009,.005),light)
    def pipe(name,pts,r=.022,mat=dark):return b.tube(name,rounded_path(pts,.075,5 if lod=='near' else 3),r,mat)
    pipe('Electric_supply',[(-1.44,.69,.19),(-1.44,.69,.39),(-1.44,1.0,.39)],.03)
    pipe('Heater_power_conduit',[(-1.14,1.17,.39),(-1.04,1.17,.39),(-1.04,.75,.39),(-1.04,.75,1.60),(-1.04,1.32,1.60),(-1.04,1.32,1.66)],.03)
    # Press side covers protect services while the front tooling stays visible.
    for x in [.565,1.715]:
        B('Press_side_guard',(x,1.48,2.05),(.03,1.72,.58),panel)
        B('Press_guard_blue_stripe',(x+(-.018 if x<1 else .018),1.66,2.05),(.009,.65,.53),blue)
    B('Press_front_header',(1.14,2.49,2.388),(1.12,.18,.025),panel)
    for x in [.80,1.48]:
        B('Press_light_curtain',(x,1.68,2.338),(.034,.72,.035),dark)
        if lod!='far':
            for i in range(7):b.cyl('Press_optical_sensor',(x,1.40+i*.09,2.36),.010,.01,light,axis='z')
    B('Servo_valve_actuator',(.62,1.39,2.71),(.12,.16,.12),dark)
    B('Console_floor_plate',(.75,.33,2.74),(.30,.06,.18),steel)
    B('Console_post',(.75,1.02,2.78),(.065,1.32,.065),satin)
    B('Console_head',(.75,1.85,2.82),(.49,.34,.12),panel)
    B('Console_screen',(.75,1.885,2.889),(.36,.19,.02),display)
    for y in [1.83,1.88,1.93]:B('Console_status_line',(.74,y,2.902),(.25,.01,.005),light)
    pipe('Console_cable',[(.75,.71,2.80),(.70,.71,2.80),(.70,.71,2.52),(.62,.71,2.52),(.62,1.31,2.66)],.015)
    # Functional machine lighting sits below the existing roof and is fixed to purlins.
    for x in [-.75,.75]:
        b.beam('Task_light_body',(x,3.17,.70),(x,2.91,2.70),.075,panel,depth=.06)
        b.beam('Task_light_diffuser',(x,3.13,.70),(x,2.87,2.70),.048,light,depth=.015)
        for z in [1.5,2.7]:B('Task_light_bracket',(x,3.40-z*.13-.12,z),(.05,.09,.05),steel)
    # All-metal chimney replaces every masonry wall. Cut a real side-entry socket.
    b.group='ForgeStack'
    metal_top(b,(-1.35,3.25),.48,8.4,satin,steel,polished,iron)
    flue=next(o for o in col.objects if o.name.startswith('Metal_stack_flue'))
    cutter=B('Temporary_stack_inlet',(-1.35,2.49,2.95),(.422,.182,.46),steel);cut(flue,cutter);bpy.data.objects.remove(cutter,do_unlink=True);smooth(flue)
    for y in [2.0,3.85,4.95]:
        def surface(builder,name,verts,faces,mat,curved):
            ob=builder.mesh(name,verts,faces,mat)
            if curved:smooth(ob)
            return ob
        ring(b,surface,'Lower_flue_band',(-1.35,y,3.25),(0,1,0),.30,.325,.055,steel)
    # Collar bridges the unchanged roof aperture; hole follows the vertical metal tube.
    b.group='Roof'
    pts=[(x,3.40-z*.13+dy,z) for dy in [-.01,.01] for x,z in [(-1.80,2.80),(-.90,2.80),(-.90,3.70),(-1.80,3.70)]]
    flashing=b.mesh('Roof_stack_flashing',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],sheet)
    cutter=b.cyl('Temporary_roof_bore',(-1.35,3.0,3.25),.318,.8,steel);cut(flashing,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
    ring(b,surface,'Roof_stack_weather_collar',(-1.35,2.99,3.25),(0,1,0),.302,.337,.20,steel)
    b.group='Static'
    from forge_extraction import build as extraction
    b.extraction=extraction(b,satin,sheet,steel,polished,dark,blue)
    # Advanced Workshop-style vaulted rooflight beside the shared wall (Z=0).
    # Purlins at Z=.30/1.50 flank the aperture; side trimmers carry its ends.
    from vaulted_rooflight import build as rooflight, workshop_glass
    b.group='Roof'
    cutter=B('Temporary_rooflight_opening',(0,3.45,.85),(2.8,1.0,.84),steel)
    for ob in list(col.objects):
        if ob.name.startswith(('Roof_sheet','Standing_seam')):cut(ob,cutter)
    bpy.data.objects.remove(cutter,do_unlink=True)
    for x in [-1.44,1.44]:
        b.beam('Rooflight_trimmer',(x,3.40-.30*.13-.075,.30),(x,3.40-1.50*.13-.075,1.50),.09,steel)
    rooflight(b,-1.40,1.40,.85,.42,.40,3.40-.85*.13,-.13,satin,workshop_glass())
    b.group='Static'
    for ob in col.objects:
        assert not any(mat.get('token')=='Shared_Brick' or 'brick' in mat.name.lower() for mat in ob.data.materials),ob.name
    bpy.context.view_layer.update();assert signature(protected)==before,'Approved foundation or retained finishing stations changed'
    return b,{'protected_objects':len(protected),'geometry_uv_weathering_material_hash':before,'unchanged':True,'brick_materials':0}

def check(b):
    errors=[];count=0
    def tree(o):
        o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
    cache={o.name:tree(o) for o in b.col.objects}
    def overlap(a,d,lo,hi):return all(min(d[i],hi[i])-max(a[i],lo[i])>.004 for i in range(3))
    av=[Vector((x,-z,y)) for x,y,z in [(-.45,.315,0),(.45,.315,0),(.45,2.44,0),(-.45,2.44,0),(-.45,.315,3.70),(.45,.315,3.70),(.45,2.44,3.70),(-.45,2.44,3.70)]]
    aisle=BVHTree.FromPolygons(av,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for ob in b.col.objects:
        lo,hi=bounds(ob);count+=1
        if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>8.401:errors.append(ob.name+' outside plot')
        if ob.get('assembly')=='ForgeStack':
            if lo[0]<-1.84 or hi[0]>-.86 or lo[2]<2.76 or hi[2]>3.74:errors.append(ob.name+' outside stack allowance')
        elif hi[1]>6.301:errors.append(ob.name+' outside normal height')
        if not ob.name.startswith('Independent_concrete_raft') and overlap(lo,hi,[-.45,.315,0],[.45,2.44,3.70]):
            if cache[ob.name].overlap(aisle) or any(-.45<x<.45 and .315<y<2.44 and 0<z<3.70 for x,y,z in coords(ob)):errors.append(ob.name+' blocks aisle')
        count+=1
        if any(mat.get('token')=='Shared_Brick' or 'brick' in mat.name.lower() for mat in ob.data.materials):errors.append('Brick remains: '+ob.name)
    def collision(prefixes,barriers):
        nonlocal count
        for ob in b.col.objects:
            if not ob.name.startswith(prefixes):continue
            for other in b.col.objects:
                if other==ob or not other.name.startswith(barriers):continue
                count+=1
                mating=(ob.name.startswith('Extraction_press_hood') and other.name.startswith('Press_hood_bracket')) or (ob.name.startswith('Extraction_quench_hood') and other.name.startswith('Quench_hood_bracket'))
                contact=bool(cache[ob.name].overlap(cache[other.name]))
                if mating:
                    if not contact:errors.append(ob.name+' disconnected from support '+other.name)
                elif contact:errors.append(ob.name+' intersects '+other.name)
    collision(('Door_','Lift_door','Furnace_','Heater_'),('Roof_','Press_','Quench_','Anvil_','Task_light','Console_'))
    collision(('Press_side_guard','Press_front_header','Console_','Task_light'),('Polished_ram','Guided_crosshead','Upper_die','Lower_die','Pump_pressure','Pump_return','Cylinder_pressure','Cylinder_return','Quench_','Anvil_'))
    collision(('Pump_pressure','Pump_return','Cylinder_pressure','Cylinder_return'),('Press_upright','Crown_','Roof_','Polished_ram','Guided_crosshead','Upper_die','Lower_die'))
    def clear(objects,p,q,label):
        nonlocal count
        start=Vector((p[0],-p[2],p[1]));end=Vector((q[0],-q[2],q[1]));delta=end-start
        for ob in objects:
            count+=1
            if cache[ob.name].ray_cast(start,delta.normalized(),delta.length)[0] is not None:errors.append(label+' blocked by '+ob.name)
    stacks=[o for o in b.col.objects if o.get('assembly')=='ForgeStack']
    for dx,dz in [(0,0),(.12,0),(-.12,0),(0,.12),(0,-.12)]:clear(stacks,(-1.35+dx,2.65,3.25+dz),(-1.35+dx,8.08,3.25+dz),'Chimney bore')
    clear(stacks,(-1.35,8.12,3.25),(-.89,8.12,3.25),'Rain cap gap')
    mouth=[o for o in b.col.objects if o.name.startswith(('Furnace_','Lift_door','Door_'))]
    for y in [1.32,1.52,1.72]:
        for z in [1.98,2.17,2.36]:clear(mouth,(-.46,y,z),(-1.51,y,z),'Furnace opening')
    collision(('Extraction_branch_',),('Roof_sheet','Standing_seam','Roof_purlin','Eave_beam','Front_tie','Door_','Lift_door','Task_light','Hydraulic_','Cylinder_','Pump_','Press_side_guard','Extraction_portal','Header_support'))
    collision(('Extraction_furnace_adapter','Extraction_press_hood','Extraction_quench_hood'),('Door_','Lift_door','Task_light','Press_','Hydraulic_','Cylinder_','Pump_','Quench_','Anvil_','Console_','Wall_','Front_tie','Eave_beam'))
    branches=[o for o in b.col.objects if o.name.startswith(('Extraction_branch_furnace','Extraction_branch_press','Extraction_branch_quench'))]
    for i,ob in enumerate(branches):
        for other in branches[i+1:]:
            count+=1
            if cache[ob.name].overlap(cache[other.name]):errors.append(ob.name+' intersects '+other.name)
    ducts=[o for o in b.col.objects if o.name.startswith(('Extraction_branch_','Extraction_header','Collector_chamber','Extraction_stack_','Collector_lower_','Collector_upper_'))]
    for route in b.extraction:
        x,y,z=route['roof_center']
        clear(list(b.col.objects),(x,y-.14,z),(x,y+.14,z),'Open roof duct '+route['source'])
        px,py,pz=route['header_port']
        clear(ducts,(px,py-.24,pz),(px,py+.10,pz),'Header junction '+route['source'])
        points=route['centerline']
        for start,end in zip(points,points[1:]):clear(ducts,start,end,'Continuous duct '+route['source'])
    clear(ducts,(-1.35,4.40,3.25),(1.65,4.40,3.25),'Common header bore')
    collision(('Rooflight_',),('Extraction_','Header_','Door_','Lift_door','Task_light','Wall_','Furnace_','Press_'))
    roof_deck=[o for o in b.col.objects if o.name.startswith(('Roof_sheet','Standing_seam','Roof_purlin','Rooflight_curb','Rooflight_trimmer'))]
    for x in [-1.20,-.60,0,.60,1.20]:
        for z in [.55,.85,1.15]:clear(roof_deck,(x,3.20,z),(x,3.60,z),'Open rooflight aperture')
    assert not errors,errors
    return {'checks':count,'failures':errors,'extraction_routes':b.extraction,'scope':'Three-source duct/roof/header connectivity; brick exclusion, plot/stack/aisle, equipment/guards/door/roof and hoses, furnace and chimney openings; static pose only'}

metrics={};checks={};guards={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,guards[lod]=build(lod);checks[lod]=check(b);sources.append(b.col);totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects)}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src.get('assembly','Static')!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(spec,runtime);bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_forge_g3.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('G3_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_forge_g3.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('FORGE_G3_BUILD_COMPLETE',json.dumps(metrics))
