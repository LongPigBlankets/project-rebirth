"""Narrow manually driven spray cooler. Godot metres, shared baked materials.
Blender --background --python this.py -- --kind cooling --output DIR --project REPO
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/casting_builder.py').read_text()
exec(compile(source.split('\nreport=')[0],'casting_geometry','exec'))
blue.name='Cool_Blue'; refractory.name='Cool_Concrete'; iron.name='Cool_Iron'
dark.name='Cool_Dark'; ember.name='Cool_Hot'
spray=mat('Cool_Spray',(.7,.8,.83),1)
water=mat('Cool_Water',(.08,.14,.15),.22)
PIVOTS={'CoolingCrank':(-.87,1.02,.25),'PumpCrank':(1.25,.47,.25),
        'PumpLink':(0,0,0),'PumpPiston':(1.25,.47,.8),
        'CoolingBar':(0,.92,-2.1),'IncomingBar':(0,.92,-2.1),'CoolingSpray':(0,0,0)}
PARENTS={}

def pipe(b,name,pts,r=.038,m=iron):
    for i in range(len(pts)-1):
        p=Vector(pts[i]); q=Vector(pts[i+1]); mid=(p+q)/2
        ob=b.cyl(name,(0,0,0),r,(q-p).length,m,n={'near':12,'medium':8,'far':6}[b.lod])
        ob.location=xyz(mid)
        ob.rotation_euler=Vector(xyz(q-p)).to_track_quat('Z','Y').to_euler()
    if b.lod!='far':
        for p in pts[1:-1]: b.cyl(name+'_joint',p,r*1.3,.10,m,n=8)

def billet(b,p):
    x,y,z=p
    rounded(b,'Solid_ingot',x,z,[(y-.13,.55,1.50,.07),(y+.13,.69,1.68,.09),(y+.13,.001,.001,.0001),(y-.13,.001,.001,.0001),(y-.13,.55,1.50,.07)],ember)

def fan(b,start,end,side):
    axis=Vector(side)
    points=[Vector(start)-axis*.015,Vector(start)+axis*.015,Vector(end)+axis*.18,Vector(end)-axis*.18]
    ob=surface(b,'Spray_fan',[tuple(v) for v in points],[(0,1,2,3)],spray,False)
    uv=ob.data.uv_layers.active
    for li,coord in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[li].uv=coord

def build(b):
    # Roller crown .79m exactly supports Casting's .92m-centred, .26m billet.
    for x in [-.53,.53]:
        plate(b,'Long_chassis',(x,.72,0),(.14,.22,6),blue)
        for z in [-2.65,-.9,.9,2.65]:
            plate(b,'Foot',(x,.075,z),(.36,.15,.36),refractory)
            plate(b,'Leg_base',(x,.17,z),(.26,.05,.26))
            plate(b,'Leg',(x,.43,z),(.11,.51,.13),blue)
            if b.lod=='near':
                for dx in [-.08,.08]: b.cyl('Anchor',(x+dx,.205,z),.022,.035,n=6)
        for z in [-2.3,1.1]: b.beam('Diagonal_leg_brace',(x,.22,z-.25),(x,.62,z+.65),.06,blue)
    for z in [-2.6,-1.2,1.2,2.6]: plate(b,'Below_roller_cross_tie',(0,.57,z),(1.11,.08,.09),blue)
    count={'near':23,'medium':19,'far':15}[b.lod]
    for i in range(count):
        z=-2.87+5.74*i/(count-1)
        b.cyl('Roller',(0,.71,z),.08,.96,axis='x',n={'near':16,'medium':10,'far':8}[b.lod])
        if b.lod!='far':
            for x in [-.55,.55]:
                b.cyl('Roller_bearing',(x,.71,z),.107,.10,blue,axis='x',n=10 if b.lod=='near' else 6)
                if b.lod=='near': plate(b,'Bearing_shoe',(x,.69,z),(.18,.05,.22))
    for x in [-.54,.54]:
        plate(b,'Splash_guard',(x,.94,0),(.045,.30,2.50),blue)
        if b.lod=='near':
            for z in [-1.15,0,1.15]:
                b.cyl('Guard_fastener',(x+(.027 if x>0 else -.027),.98,z),.025,.028,axis='x',n=6)
    # Contained runoff, below the rollers, not through the ingot path.
    plate(b,'Catch_basin_bottom',(0,.48,0),(1.07,.045,2.7))
    for x in [-.5,.5]: plate(b,'Basin_edge',(x,.55,0),(.04,.13,2.7))
    for z in [-1.33,1.33]: plate(b,'Basin_end',(0,.55,z),(1.04,.13,.04))
    pipe(b,'Runoff_drain',[(0,.48,.8),(.25,.38,.8),(.25,.22,.8)],.065)
    plate(b,'Sump_floor',(.2,.05,.85),(.72,.065,.83),blue)
    for x in [-.16,.56]: plate(b,'Sump_wall',(x,.16,.85),(.035,.25,.83),blue)
    for z in [.45,1.25]: plate(b,'Sump_end',(.2,.16,z),(.72,.25,.035),blue)
    plate(b,'Sump_water',(.2,.13,.85),(.66,.018,.73),water)
    if b.lod=='near':
        for x in [-.05,.1,.25,.4]: plate(b,'Strainer_bar',(x,.24,.85),(.018,.025,.55))
    # Small supply reservoir on its own bolted service bracket.
    for z in [-.5,.5]:
        plate(b,'Tank_foot',(1.27,.075,z),(.38,.15,.30),refractory)
        b.beam('Tank_leg',(1.27,.14,z),(1.27,.94,z),.09,blue)
        b.beam('Tank_support',(.6,.61,z),(1.53,.94,z),.065)
    plate(b,'Tank_platform',(1.27,.94,0),(.88,.08,1.3),blue)
    b.cyl('Supply_tank',(1.27,1.37,-.16),.36,.78,blue,n={'near':40,'medium':20,'far':12}[b.lod])
    for y in [.99,1.75]: b.cyl('Tank_rolled_rim',(1.27,y,-.16),.375,.045,n=b.n)
    b.cyl('Refill_cap',(1.27,1.79,-.16),.12,.07,n=b.n)
    for x in [1.19,1.35]: b.beam('Cap_handle_leg',(x,1.82,-.16),(x,1.90,-.16),.028)
    b.beam('Cap_handle',(1.19,1.90,-.16),(1.35,1.90,-.16),.028)
    # Mechanical crank -> low cross-shaft -> pump eccentric + piston.
    plate(b,'Manual_gearbox',(-.70,1.0,.25),(.25,.32,.32),blue)
    plate(b,'Drive_guard',(-.70,.71,.25),(.13,.60,.28),blue)
    b.cyl('Cross_drive_shaft',(.24,.47,.25),.037,2.1,axis='x',n=12 if b.lod=='near' else 6)
    for x in [-.70,1.05]: b.cyl('Cross_shaft_bearing',(x,.47,.25),.085,.11,blue,axis='x',n=10)
    assembly(b,'CoolingCrank',lambda: wheel(b,'Manual_crank',PIVOTS['CoolingCrank'],.23))
    def eccentric():
        b.cyl('Pump_eccentric',PIVOTS['PumpCrank'],.12,.08,axis='x',n=b.n)
        b.cyl('Eccentric_pin',(1.25,.47,.35),.027,.13,axis='x',n=8)
    assembly(b,'PumpCrank',eccentric)
    assembly(b,'PumpLink',lambda: b.cyl('Connecting_rod',(0,.5,0),.023,1,n=8 if b.lod=='near' else 6))
    assembly(b,'PumpPiston',lambda: b.cyl('Piston_rod',(1.25,.47,.80),.032,.55,axis='z',n=8))
    b.cyl('Pump_cylinder',(1.25,.47,1.05),.115,.32,blue,axis='z',n=b.n)
    for z in [.90,1.20]: b.cyl('Pump_end_cap',(1.25,.47,z),.135,.06,axis='z',n=b.n)
    plate(b,'Pump_mount',(1.25,.30,.94),(.36,.14,.65),blue)
    pipe(b,'Tank_to_pump',[(1.27,1.0,-.16),(1.65,.9,-.16),(1.65,.55,1.12),(1.25,.55,1.12)],.035)
    pipe(b,'Pump_delivery',[(1.25,.58,1.0),(1.68,.58,1.0),(1.68,1.37,1.0),(.63,1.37,1.0),(.63,1.70,.85)],.035)
    wheel(b,'Water_flow_valve',(1.80,1.35,1.0),.12)
    b.cyl('Valve_body',(1.68,1.35,1.0),.07,.20,axis='x',n=b.n)
    for z in [-.85,.85]:
        pipe(b,'Spray_arch',[(-.63,.82,z),(-.63,1.65,z),(-.56,1.74,z),(.56,1.74,z),(.63,1.65,z),(.63,.82,z)],.038)
    for x in [-.20,.20]:
        pipe(b,'Top_manifold',[(x,1.74,-.85),(x,1.74,.85)],.031)
        for z in [-.62,0,.62]: b.cyl('Down_nozzle',(x,1.67,z),.035,.13,n=8)
    for x in [-.60,.60]:
        pipe(b,'Side_manifold',[(x,1.12,-.85),(x,1.12,.85)],.027)
        for z in [-.45,.45]: b.cyl('Side_nozzle',(x,1.12,z),.035,.13,axis='x',n=8)
    assembly(b,'CoolingBar',lambda: billet(b,PIVOTS['CoolingBar']))
    assembly(b,'IncomingBar',lambda: billet(b,PIVOTS['IncomingBar']))
    if b.lod=='near':
        def sprays():
            for x in [-.20,.20]:
                for z in [-.62,0,.62]: fan(b,(x,1.60,z),(x,1.05,z),(1,0,0)); fan(b,(x,1.60,z),(x,1.05,z),(0,0,1))
            for x in [-.59,.59]:
                for z in [-.45,.45]: fan(b,(x,1.12,z),(.30 if x>0 else -.30,1.04,z),(0,0,1))
        assembly(b,'CoolingSpray',sprays)

# Export all static surfaces merged per LOD, separately articulated small groups.
report={}; runtime=[]; cols=[]
for lod in ['near','medium','far']:
    random.seed(914); b=Build(lod); cols.append(b.col); build(b)
    from cooling_finishes import apply as apply_cooling_finishes
    apply_cooling_finishes(b,project,a.output)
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
for name,p0 in {'Port_casting':(0,.8,-3),'Port_steel':(0,.8,3),'CoolingRig':(0,0,0)}.items():
    ob=bpy.data.objects.new(name,None); scene.collection.objects.link(ob); ob.location=xyz(p0); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(Path(a.output,'cooling_spray.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering',export_all_vertex_colors=False)
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,'cooling_spray.blend')))
Path(a.output,'cooling_spray_metrics.json').write_text(json.dumps(report,indent=2))
print('COOLING_COMPLETE',json.dumps(report))
