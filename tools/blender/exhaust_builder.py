"""Reusable passive exhaust stack and Cooling steam-collection attachment.
Blender --background --python this.py -- --kind exhaust_tower --output DIR --project REPO
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/casting_builder.py').read_text()
exec(compile(source.split('\nreport=')[0],'exhaust_geometry','exec'))
blue.name='Exhaust_Blue'; refractory.name='Exhaust_Concrete'; iron.name='Exhaust_Iron'
dark.name='Exhaust_Soot'
mapped(brick,'octagonal/heat_source_octagonal_Pilot_Kiln_Brick'); brick.name='Exhaust_Brick'
brown=iron.copy(); brown.name='Exhaust_Brown'

def bore(b,body,point,radius,length,axis):
    cutter=b.cyl('Temporary_bore',point,radius,length,axis=axis,n=16 if b.lod=='near' else 8)
    bpy.context.view_layer.objects.active=body
    mod=body.modifiers.new('Open_pipe_connection','BOOLEAN'); mod.operation='DIFFERENCE'; mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(cutter,do_unlink=True)

def tower(b):
    # Heavy masonry foundation: no elevated skeletal tower or thin support legs.
    plate(b,'Foundation',(0,.12,0),(4.15,.24,3.0),refractory)
    masonry=plate(b,'Brick_service_base',(0,1.94,-.12),(3.70,3.40,2.45),brick)
    plate(b,'Brick_base_plinth',(0,.40,-.12),(3.94,.34,2.65),brick)
    coping=plate(b,'Masonry_coping',(0,3.65,-.12),(3.94,.18,2.65),refractory)
    for x in [-1.12,0,1.12]:
        bore(b,masonry,(x,3.5,-.45),.385,1.0,'y')
        bore(b,coping,(x,3.65,-.45),.385,.5,'y')
    bore(b,masonry,(0,3.2,1.0),.25,1.0,'z')
    for x in [-1.12,0,1.12]:
        plate(b,'Cleanout_frame',(x,.91,1.13),(.72,.93,.12),brown)
        plate(b,'Cleanout_door',(x,.91,1.22),(.61,.81,.08),iron)
        for y in [.66,1.17]: plate(b,'Door_hinge',(x-.26,y,1.28),(.08,.17,.06),brown)
        b.beam('Door_handle',(x+.15,.89,1.29),(x+.15,1.04,1.29),.033)
    # One ventilation-only connection. Distribution is inside the brick mass.
    tube(b,'South_intake',[(0,3.2,1.10),(0,3.2,2.72)],.27,.035,brown)
    for dx,dz in [(0,1)]:
        b.duct('Exhaust_flange',(dx*3,dz*3),(dx,dz),.40,height=3.2,width=.54,depth=.52,m=brown)
        for distance in [1.70,2.35]: tube(b,'Coupling',[(dx*(distance-.045),3.2,dz*(distance-.045)),(dx*(distance+.045),3.2,dz*(distance+.045))],.32,.055,brown)
        plate(b,'Pipe_pier',(dx*2.36,1.47,dz*2.36),(.42,2.94,.42),brick)
        plate(b,'Pier_coping',(dx*2.36,2.94,dz*2.36),(.51,.12,.51),refractory)
    # Three aligned stacks, central stack lower; two outer stacks slightly taller.
    n={'near':32,'medium':20,'far':12}[b.lod]
    for index,(x,top) in enumerate([(-1.12,7.20),(0,6.65),(1.12,7.40)]):
        tube(b,'Upright_stack_%d'%index,[(x,3.60,-.45),(x,top,-.45)],.44,.055,brown)
        # The lower sleeve is embedded in the coping: stacks rise from masonry.
        tube(b,'Stack_socket_band',[(x,3.62,-.45),(x,3.87,-.45)],.49,.06,brown)
        for y in [4.40,5.55,top-.10]:
            tube(b,'Riveted_stack_band',[(x,y-.055,-.45),(x,y+.055,-.45)],.48,.045,brown)
            if b.lod=='near':
                for i in range(10):
                    t=i*math.tau/10
                    b.lump('Collar_rivet',(x+.49*math.cos(t),y,-.45+.49*math.sin(t)),(.025,.025,.025),iron)
        # Open mouths with rain hoods, not solid plugs in the gas path.
        for dx,dz in [(.36,0),(-.36,0),(0,.36),(0,-.36)]: b.beam('Cap_standoff',(x+dx,top-.12,-.45+dz),(x+dx,top+.28,-.45+dz),.034,brown)
        pts=[(x,top+.43,-.45)]+[(x+.53*math.cos(i*math.tau/n),top+.26,-.45+.53*math.sin(i*math.tau/n)) for i in range(n)]
        surface(b,'Rain_hood',pts,[(0,i+1,(i+1)%n+1) for i in range(n)],brown,True)
        # Reachable service controls and a lower drain from each masonry socket.
        tube(b,'Condensate_drop',[(x,2.98,1.08),(x+.38,2.45,1.38),(x+.38,.45,1.38)],.055,.012,iron)
        tube(b,'Drain_valve_body',[(x+.38,.96,1.38),(x+.38,1.14,1.38)],.095,.035,brown)
        b.wheel('Drain_handwheel',(x+.38,1.12,1.53),.13,axis='z')
        b.beam('Damper_link',(x-.37,3.58,.10),(x-.37,1.55,1.43),.027,brown)
        b.wheel('Damper_handwheel',(x-.37,1.55,1.53),.17,axis='z')
    # Dense but coherent lower pipe runs: collection header, drains and gauges.
    tube(b,'Condensate_header',[(-1.6,.45,1.38),(1.7,.45,1.38),(1.98,.35,1.67)],.085,.016,brown)
    plate(b,'Drain_box',(1.97,.18,1.72),(.50,.35,.54),iron)
    tube(b,'Instrument_header',[(-1.7,1.96,1.39),(1.7,1.96,1.39)],.045,.010,iron)
    for x in [-1.12,0,1.12]:
        tube(b,'Gauge_takeoff',[(x,1.96,1.39),(x,2.18,1.39)],.03,.008,iron)
        b.cyl('Pressure_gauge',(x,2.20,1.45),.10,.07,brown,axis='z',n=b.n)
        b.cyl('Gauge_face',(x,2.20,1.49),.08,.008,refractory,axis='z',n=b.n)
        b.beam('Gauge_needle',(x,2.20,1.50),(x+.04,2.24,1.50),.01,brown)
    # Rear access ladder is supported by brick and stack straps.
    for x in [-.23,.23]: b.beam('Service_ladder',(x,.22,-1.52),(x,4.38,-1.52),.048,brown)
    for i in range(14): b.beam('Ladder_rung',(-.23,.40+i*.28,-1.52),(.23,.40+i*.28,-1.52),.03,iron)
    for y in [1.1,2.2,3.8]:
        for x in [-.23,.23]: b.beam('Ladder_bracket',(x,y,-1.52),(x,y,-1.18 if y<3 else -.8),.04,brown)
    if b.lod!='near':
        omitted=['Drain_handwheel','Gauge_needle']
        if b.lod=='far': omitted+=['Damper_handwheel','Pressure_gauge','Gauge_face','Gauge_takeoff','Door_hinge','Door_handle','Ladder_rung','Ladder_bracket','Drain_valve_body','Coupling']
        for ob in list(b.col.objects):
            if any(ob.name.startswith(prefix) for prefix in omitted): bpy.data.objects.remove(ob,do_unlink=True)
def export_asset(name,fn,markers,budget=None):
    budget=budget or {'near':16000,'medium':8000,'far':4000}
    report={}; runtime=[]; cols=[]
    for lod in ['near','medium','far']:
        random.seed(925); b=Build(lod); cols.append(b.col); fn(b)
        bpy.ops.object.select_all(action='DESELECT'); copies=[]
        for orig in b.col.objects:
            ob=orig.copy(); ob.data=orig.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join()
        ob=bpy.context.object; ob.name='Steel_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        ob.data.calc_loop_triangles(); report[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
        assert report[lod]['triangles']<budget[lod],report
        runtime.append(ob)
    for name0,point in markers.items():
        ob=bpy.data.objects.new(name0,None); scene.collection.objects.link(ob); ob.location=xyz(point); runtime.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime: ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0]
    bpy.ops.export_scene.gltf(filepath=str(Path(a.output,name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering',export_all_vertex_colors=False)
    for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
    for col in cols: col.hide_render=True; col.hide_viewport=True
    cols[0].hide_render=False; cols[0].hide_viewport=False
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,name+'.blend')))
    Path(a.output,name+'_metrics.json').write_text(json.dumps(report,indent=2))
    for col in cols: col.hide_render=True; col.hide_viewport=True
    print('EXHAUST_COMPLETE',name,json.dumps(report))

export_asset('exhaust_tower',tower,{'Port_exhaust_in':(0,3.2,3),'ExhaustOutlet':(0,6.65,-.45),'StackMouth_left':(-1.12,7.2,-.45),'StackMouth_center':(0,6.65,-.45),'StackMouth_right':(1.12,7.4,-.45)})
