"""Coal-fired hot-water boiler. Visual upgrade only, not a new steam system.
Godot metres/Y-up; shared baked surfaces, three joined opaque LODs.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
boiler_shared=Path(project,'tools/blender/power_builder.py').read_text()
exec(compile(boiler_shared.split('\nBUILD=')[0],'boiler_geometry','exec'))
assert a.kind=='boiler'
shell=iron.copy(); shell.name='Boiler_Shell'
dial=mat('Boiler_InstrumentFace',(.57,.50,.37),.80)
H=1.91

def vessel(b):
    n={'near':40,'medium':24,'far':16}[b.lod]
    profile=[(-1.78,.035),(-1.72,.32),(-1.57,.58),(-1.34,.76),(-1.16,.82),
             (1.16,.82),(1.34,.76),(1.57,.58),(1.72,.32),(1.78,.035)]
    points=[(x,H+r*math.sin(i*math.tau/n),r*math.cos(i*math.tau/n)) for x,r in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    faces += [tuple(reversed(range(n))),tuple((len(profile)-1)*n+i for i in range(n))]
    surface(b,'Riveted_dished_water_shell',points,faces,shell,True)
    for x in [-1.10,0,1.10]:
        tube(b,'Shell_joint_band',[(x-.045,H,0),(x+.045,H,0)],.85,.038,iron)
        if b.lod=='near':
            for i in range(18):
                t=i*math.tau/18
                b.lump('Band_rivet',(x,H+.858*math.sin(t),.858*math.cos(t)),(.025,.025,.025),iron)
    # Long seam strap follows the barrel, not an unattached strip above it.
    plate(b,'Longitudinal_shell_seam',(0,H+.818,0),(2.28,.045,.085),iron)

def pipe(b,name,points,r=.065,m=iron):
    # Quadratic elbows; avoid the disjoint sharp pipe ends of early prototypes.
    path=[Vector(points[0])]
    for i in range(1,len(points)-1):
        p=Vector(points[i]); before=Vector(points[i-1]); after=Vector(points[i+1])
        distance=min(.18,(before-p).length*.35,(after-p).length*.35)
        start=p+(before-p).normalized()*distance; end=p+(after-p).normalized()*distance
        steps=4 if b.lod=='near' else 2
        for j in range(steps+1):
            t=j/steps; path.append((1-t)**2*start+2*t*(1-t)*p+t*t*end)
    path.append(Vector(points[-1])); tube(b,name,[tuple(p) for p in path],r,r*.22,m)

def boiler(b):
    plate(b,'Stone_pad',(0,.10,0),(5.70,.20,3.66),refractory)
    # Closed coal furnace beneath the water shell, front feed door and separate ashpit.
    plate(b,'Brick_hearth',(-.13,.62,-.08),(3.85,.90,2.08),brick)
    plate(b,'Hearth_coping',(-.13,1.11,-.08),(4.04,.14,2.21),refractory)
    for x in [-1.06,1.06]:
        for z in [-.65,.65]:
            plate(b,'Tank_saddle_foot',(x,1.22,z),(.23,.23,.31),iron)
            b.beam('Tank_saddle_brace',(x,1.23,z),(x,1.57,z*.94),.10,iron)
    vessel(b)
    plate(b,'Stoke_door_frame',(-.48,.67,1.01),(1.20,.71,.14),iron)
    plate(b,'Closed_stoke_door',(-.48,.69,1.10),(1.05,.57,.08),shell)
    for x in [-.90,-.08]:
        plate(b,'Firedoor_hinge',(x,.69,1.16),(.09,.33,.10),iron)
    b.beam('Stoke_latch',(-.62,.68,1.22),(-.13,.68,1.22),.045,iron)
    b.cyl('Stoke_latch_grip',(-.13,.72,1.23),.034,.14,iron)
    plate(b,'Ashpit_frame',(-.48,.30,1.015),(1.15,.23,.12),iron)
    plate(b,'Ashpan_drawer',(-.48,.29,1.10),(.96,.14,.10),shell)
    b.beam('Ashpan_handle',(-.64,.30,1.20),(-.30,.30,1.20),.035,iron)
    plate(b,'Stoking_apron',(-.48,.22,1.42),(1.64,.10,.61),iron)
    # Flue joins the enclosed combustion chamber, kept separate from water piping.
    pipe(b,'Rear_flue_takeoff',[(-1.70,.88,-.57),(-2.19,.88,-.57),(-2.19,1.60,-.57)],.225,shell)
    tube(b,'Open_smokestack',[(-2.19,1.40,-.57),(-2.19,3.72,-.57)],.235,.035,shell)
    for y in [1.56,2.60,3.66]: tube(b,'Chimney_band',[(-2.19,y-.045,-.57),(-2.19,y+.045,-.57)],.26,.032,iron)
    for y in [1.62,2.32]:
        b.beam('Chimney_wall_bracket',(-2.18,y,-.57),(-1.34,y,-.57),.055,iron)
    # Raised open-sided cap leaves a genuine smoke exit.
    for x in [-2.36,-2.02]: b.beam('Raincap_stay',(x,3.64,-.57),(x,3.86,-.57),.024,iron)
    n=20 if b.lod=='near' else 12
    surface(b,'Chimney_raincap',[(-2.19,3.98,-.57)]+[(-2.19+.34*math.cos(i*math.tau/n),3.84,-.57+.34*math.sin(i*math.tau/n)) for i in range(n)],[(0,i+1,(i+1)%n+1) for i in range(n)],shell,True)
    tube(b,'Sooted_stack_mouth',[(-2.19,3.62,-.57),(-2.19,3.72,-.57)],.236,.035,dark)
    # Service manifold on the right, controls reachable from the ground.
    pipe(b,'Cold_feed_pipe',[(1.24,1.65,.51),(2.19,1.65,.51),(2.19,.67,.51),(2.52,.67,.51)],.065)
    pipe(b,'Hot_draw_pipe',[(.80,2.56,.38),(1.97,2.56,.38),(1.97,1.16,1.27),(1.97,.86,1.27)],.075)
    for x,y,z in [(2.19,1.27,.51),(1.97,1.34,1.27)]:
        b.cyl('Water_valve_body',(x,y,z),.11,.22,iron)
        shaft(b,'Water_valve_stem',(x,y,z),(x,y,z+.16),.034,iron)
        b.wheel('Handwheel',(x,y,z+.19),.14)
    for y in [.66,1.70]:
        b.beam('Water_pipe_bracket',(1.41,y,.71),(2.19,y,.51),.045,iron)
    # Protected vent / relief takeoff, no claim of a simulated steam outlet.
    pipe(b,'High_vent_riser',[(-.68,2.53,.24),(-.68,3.01,.24),(-.97,3.01,.24),(-.97,2.88,.24)],.045)
    b.cyl('Relief_body',(-.68,2.80,.24),.10,.20,iron)
    # Front instrument cluster: two supported gauges and a shielded water-level column.
    for x,y,r in [(-.63,2.13,.14),(-.22,2.05,.10)]:
        pipe(b,'Instrument_takeoff',[(x,y,.70),(x,y,1.00)],.025)
        b.cyl('Gauge_case',(x,y,1.01),r,.08,iron,axis='z')
        b.cyl('Gauge_face',(x,y,1.058),r*.85,.015,dial,axis='z')
        if b.lod=='near':
            b.beam('Gauge_needle',(x,y,1.071),(x+r*.44,y+r*.36,1.071),.012,dark)
            for i in range(7):
                t=.2+i*math.pi*.85/6
                b.beam('Gauge_tick',(x+r*.61*math.cos(t),y+r*.61*math.sin(t),1.074),(x+r*.72*math.cos(t),y+r*.72*math.sin(t),1.074),.007,dark)
    for y in [1.60,2.26]: pipe(b,'Level_column_connection',[(.65,y,.70),(.65,y,.96)],.028)
    shaft(b,'Opaque_level_window',(.65,1.60,.96),(.65,2.26,.96),.025,dial)
    for x in [.59,.71]: b.beam('Level_gauge_guard',(x,1.54,.99),(x,2.32,.99),.018,iron)
    for y in [1.57,2.29]: b.cyl('Level_column_stopcock',(.65,y,.96),.057,.07,iron)
    # Cold, closed cleanout and low drain, avoiding permanent fake glow when idle.
    pipe(b,'Bottom_drain',[(.97,1.16,-.37),(1.85,.45,-.37),(2.25,.45,-.37)],.045)
    b.wheel('Drain_control',(2.15,.46,-.24),.10)
    plate(b,'Shovel_rest',(-1.55,.24,1.33),(.34,.05,.40),iron)
    b.beam('Shovel_handle',(-1.55,.29,1.36),(-1.55,1.38,1.01),.035,wood)
    if b.lod=='near':
        for i in range(10): b.lump('Small_coal_spill',(-1.10+random.random()*1.30,.26,1.41+random.random()*.20),(.045,.035,.05),dark)

runtime=[]; cols=[]; report={}
for lod in ['near','medium','far']:
    random.seed(140926); b=Build(lod); boiler(b); cols.append(b.col)
    bpy.ops.object.select_all(action='DESELECT'); copies=[]
    for original in b.col.objects:
        ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
    ob.name='Boiler_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    assert not ob.data.validate(), 'Invalid boiler geometry'
    ob.data.calc_loop_triangles(); report[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
    assert report[lod]['triangles']<{'near':14000,'medium':8500,'far':5000}[lod],report
    runtime.append(ob)
for name,p in {'Stoke_handle':(-.13,.72,1.23),'Cold_control':(2.19,1.27,.70),'Hot_control':(1.97,1.34,1.46),'Chimney_tip':(-2.19,3.98,-.57)}.items():
    ob=bpy.data.objects.new(name,None); scene.collection.objects.link(ob); ob.location=xyz(p); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(Path(a.output,'coal_boiler.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols: col.hide_render=True; col.hide_viewport=True
cols[0].hide_render=False; cols[0].hide_viewport=False
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,'coal_boiler.blend')))
Path(a.output,'coal_boiler_metrics.json').write_text(json.dumps(report,indent=2))
print('BOILER_ASSET_COMPLETE',json.dumps(report))
