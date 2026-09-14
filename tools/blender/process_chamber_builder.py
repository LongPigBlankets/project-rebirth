"""Durable steel-shell chamber, fixed service connections and independent exhaust.
Blender --background --python this.py -- --kind process_chamber --output DIR --project REPO
Godot metres, Y up. Editable source, baked materials, three merged shipping LODs.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
shared=Path(project,'tools/blender/heat_pilot_builder.py').read_text()
exec(compile(shared.split('\nbake_surface(brick,')[0],'chamber_shared','exec'))
vent=Path(project,'tools/blender/ventilation_builder.py').read_text()
exec(compile(vent[vent.index('def surface('):vent.index('\ndef blower(')],'curved_geometry','exec'))
base_decorate=decorate
def decorate(ob,lod,tint=None,bevel=0):
    return base_decorate(ob,lod,1 if tint is None else tint,bevel if bevel>=.018 else 0)

shell=mat('Chamber_BlueShell',(.10,.15,.18),.76,.3)
lining=mat('Chamber_Refractory',(.49,.44,.35),.97)
bake_surface(shell,[(.14,(.065,.092,.105)),(.37,(.11,.15,.17)),(.65,(.15,.19,.205))],.76,.003)
bake_surface(lining,[(.14,(.32,.29,.23)),(.37,(.47,.43,.35)),(.65,(.56,.51,.42))],.96,.008)
shell.name='Chamber_BlueShell'; lining.name='Chamber_Refractory'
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
mapped(iron,'ventilation/ventilation_salvaged_Pilot_Steelworks_Iron'); iron.name='Chamber_Iron'
mapped(brick,'octagonal/heat_source_octagonal_Pilot_Kiln_Brick'); brick.name='Chamber_Brick'
dark.name='Chamber_Dark'; ember.name='Chamber_Melt'
accent=iron
ember.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(1,.24,.018,1)
ember.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.9

def lathe(b,name,rings,m,segments=None):
    n=segments or {'near':64,'medium':32,'far':16}[b.lod]
    pts=[(r*math.cos(i*math.tau/n),y,r*math.sin(i*math.tau/n)) for y,r in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    ob=surface(b,name,pts,faces,m,True)
    for poly in ob.data.polygons:
        # Flat annular surfaces, smooth cylindrical faces.
        poly.use_smooth=abs(poly.normal.z)<.9
        for li in poly.loop_indices:
            if abs(poly.normal.z)>.8:
                v=ob.data.vertices[ob.data.loops[li].vertex_index].co
                ob.data.uv_layers.active.data[li].uv=(v.x*.7,v.y*.7)
                continue
            idx=ob.data.loops[li].vertex_index; i=idx%n; j=idx//n; u=i/n
            if i==0 and any(ob.data.loops[k].vertex_index%n==n-1 for k in poly.loop_indices): u=1
            ob.data.uv_layers.active.data[li].uv=(u*4,rings[j][0]*.8)
    return ob

def hole(b,ob,p,size):
    cutter=b.box('Temporary_port_cutter',p,size,bevel=0)
    cut_with(ob,cutter)
def cut_with(ob,cutter):
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('True_service_opening','BOOLEAN'); mod.operation='DIFFERENCE'; mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name); bpy.data.objects.remove(cutter,do_unlink=True)

def round_hole(b,ob,p,q,r):
    start=Vector(xyz(p)); end=Vector(xyz(q))
    cutter=b.cyl('Temporary_round_cutter',(0,0,0),r,(end-start).length,n={'near':24,'medium':16,'far':8}[b.lod])
    cutter.location=(start+end)/2; cutter.rotation_euler=(end-start).to_track_quat('Z','Y').to_euler()
    cut_with(ob,cutter)

def radial_panel(b,t,width,height,y,r):
    n={'near':6,'medium':3,'far':1}[b.lod]; pts=[]
    for rr in [r,r+.045]:
        for yy in [y-height/2,y+height/2]:
            for i in range(n+1):
                a0=t+(i/n-.5)*width/r; pts.append((rr*math.cos(a0),yy,rr*math.sin(a0)))
    k=n+1; faces=[]
    for i in range(n): faces.extend([(i,i+1,k+i+1,k+i),(2*k+i,3*k+i,3*k+i+1,2*k+i+1),(i,2*k+i,2*k+i+1,i+1),(k+i,k+i+1,3*k+i+1,3*k+i)])
    faces.extend([(0,k,3*k,2*k),(n,2*k-1,4*k-1,3*k-1)])
    surface(b,'Curved_access_panel',pts,faces,shell,True)
    if b.lod=='near':
        for dt in [-width/r*.4,width/r*.4]:
            for dy in [-height*.39,height*.39]:
                c,s=math.cos(t+dt),math.sin(t+dt)
                b.beam('Square_panel_nut',((r+.045)*c,y+dy,(r+.045)*s),((r+.075)*c,y+dy,(r+.075)*s),.043)

def mark(b,before,group):
    for ob in set(b.col.objects)-before: ob['assembly']=group

def chamber(b):
    # Replaceable liner and protective shell are genuine open vessels, not drums.
    body=lathe(b,'Rolled_steel_shell',[(.18,1.90),(.38,1.94),(2.22,2.12),(2.46,2.12),(2.46,2.02),(.30,1.83),(.18,1.90)],shell)
    liner=lathe(b,'Replaceable_refractory',[(.29,1.83),(2.44,2.02),(2.44,1.74),(.51,1.57),(.29,1.83)],lining)
    # Heat / air / carbon penetrate the shell above the shallow working bath.
    for ob in [body,liner]:
        for p0,s0 in [((0,.73,1.98),(.55,.30,1.0))]: hole(b,ob,p0,s0)
        round_hole(b,ob,(1.3,1.05,0),(2.5,1.05,0),.34)
        round_hole(b,ob,(0,1.2,-1.3),(0,1.2,-2.5),.066)
        round_hole(b,ob,(1.02,2.18,-1.02),(1.85,2.18,-1.85),.24)
        # Matching arched opening, not a rectangular gap around the vault.
        n={'near':16,'medium':10,'far':6}[b.lod]
        cross=[(.02,-.64),(.02,.64)]+[(1+.64*math.sin(i*math.pi/n),.64*math.cos(i*math.pi/n)) for i in range(n+1)]
        pts=[(x,y,z) for x in [-2.6,-1.25] for y,z in cross]; k=len(cross)
        faces=[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]+[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
        cut_with(ob,b.volume('Temporary_arch_cutter',pts,faces))
    b.cyl('Hearth_floor',(0,.47,0),1.61,.16,lining,n=b.n*2)
    lathe(b,'Lower_shell_band',[(.20,1.96),(.34,1.96),(.34,1.935),(.20,1.935),(.20,1.96)],iron)
    lathe(b,'Rim_ring',[(2.44,2.15),(2.53,2.15),(2.53,1.72),(2.44,1.72),(2.44,2.15)],iron)
    b.ring('Segmented_liner_rim',2.40,2.465,1.735,1.99,lining,count={'near':40,'medium':24,'far':12}[b.lod])
    for i in range(8):
        t=(i+.5)*math.tau/8; c,s=math.cos(t),math.sin(t)
        b.box('Foundation_shoe',(2.05*c,.09,2.05*s),(.54,.18,.54),lining,tint=.47,bevel=.02)
        b.beam('Shell_stiffener',(1.96*c,.25,1.96*s),(2.17*c,2.42,2.17*s),.095)
        if b.lod!='far': radial_panel(b,t,.74,.76,1.2,2.037)
        if b.lod=='near':
            b.cyl('Foot_anchor',(2.19*c,.22,2.19*s),.032,.065,n=6)
            b.beam('Lifting_eye_stem',(2.13*c,2.37,2.13*s),(2.13*c,2.65,2.13*s),.07)
    # Closed during smelting, lifted for idle maintenance. Pivot at northern rim.
    before=set(b.col.objects)
    lathe(b,'Insulated_lid_shell',[(2.55,2.13),(2.71,2.05),(2.71,.01),(2.67,.01),(2.55,2.00),(2.55,2.13)],shell)
    b.cyl('Lid_refractory_underside',(0,2.545,0),1.995,.05,lining,n={'near':64,'medium':32,'far':16}[b.lod])
    for x in [-.75,.75]: b.beam('Lid_stiffening_rib',(x,2.72,-1.77),(x,2.72,1.77),.055)
    for x in [-.45,.45]: b.box('Lid_lifting_lug',(x,2.80,-.4),(.075,.16,.24),iron,bevel=.02)
    b.beam('Lid_lift_arm',(0,2.72,-.4),(0,2.53,-1.94),.11)
    mark(b,before,'ChamberLid')
    # Hinges and enclosed geared lift stand. Lower handwheel reachable from ground.
    for x in [-.5,.5]:
        b.cyl('Lid_hinge',(x,2.53,-1.94),.115,.3,axis='x')
        b.beam('Hinge_pedestal',(x,.16,-2.40),(x,2.53,-1.94),.14)
    b.box('Lift_gear_column',(.68,1.49,-2.55),(.18,2.70,.18),iron,bevel=.02)
    b.box('Lift_gearbox',(.68,1.12,-2.56),(.38,.38,.38),shell,bevel=.035)
    b.beam('Upper_drive_case',(.68,2.53,-2.55),(.68,2.53,-1.94),.19)
    b.cyl('Geared_hinge_axle',(0,2.53,-1.94),.085,1.58,axis='x')
    b.box('Hinge_worm_case',(.68,2.53,-1.94),(.27,.30,.32),shell,bevel=.02)
    b.cyl('Ground_control_shaft',(.97,1.12,-2.56),.045,.52,axis='x')
    b.wheel('Lid_ground_handwheel',(1.20,1.12,-2.56),.25,axis='x')
    # Brick-only straight vaulted channel, matching heat source radius/spring.
    b.box('Heat_channel_floor',(-3.5,.02,0),(3,.04,1.62),brick,bevel=0)
    for side in [-1,1]: b.box('Heat_channel_wall',(-3.5,.52,side*.725),(3,1,.17),brick,bevel=0)
    n={'near':16,'medium':10,'far':6}[b.lod]
    for i in range(n):
        t0=i*math.pi/n; t1=(i+1)*math.pi/n
        pts=[(x,1+r*math.sin(t),r*math.cos(t)) for x in [-5,-1.72] for r in [.64,.81] for t in [t0,t1]]
        b.volume('Brick_heat_vault',pts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],brick)
    # Thin sealed powder pipe, exact old anchor; no rectangular carbon adapter.
    tube(b,'Powder_inlet',[(0,1.2,-5),(0,1.2,-1.62)],.065,.012)
    tube(b,'Powder_mating_coupling',[(0,1.2,-5),(0,1.2,-4.92)],.095,.042)
    tube(b,'Powder_shell_gland',[(0,1.2,-2.18),(0,1.2,-2.04)],.13,.075)
    for z in [-4.10,-2.95]:
        b.box('Powder_pipe_foot',(0,.09,z),(.36,.18,.34),lining,tint=.5)
        b.beam('Powder_pipe_support',(0,.18,z),(0,1.13,z),.05)
    # Round air duct transitions to existing rectangular ventilation terminal.
    tube(b,'Round_air_duct',[(1.68,1.05,0),(4.46,1.05,0)],.34,.045)
    for x in [2.25,3.25,4.42]: tube(b,'Air_flange',[(x,1.05,0),(x+.065,1.05,0)],.40,.09)
    b.duct('Air_mating',(5,0),(1,0),.32,height=1.05,width=.90,depth=.70,m=iron)
    # Hollow round-to-rectangular sheet-metal transition, no solid endcap.
    n={'near':24,'medium':16,'far':8}[b.lod]; pts=[]
    for x,rect in [(4.43,False),(4.73,True)]:
        for i in range(n):
            t=i*math.tau/n; c,s=math.cos(t),math.sin(t); r=min(.45/max(abs(c),1e-6),.35/max(abs(s),1e-6)) if rect else .34
            pts.append((x,1.05+r*s,r*c))
    surface(b,'Air_transition',pts,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],iron,True)
    for x in [3.1,4.5]: b.box('Air_duct_pedestal',(x,.38,0),(.42,.76,.55),lining,tint=.48)
    # Molten metal runner stays continuous to casting at z=5 and y=.8.
    b.trough('Molten_runner',(0,5),(0,1),3.35,height=.8,width=.9,hot=False)
    gate=b.box('Tap_surround',(0,.89,2.10),(.88,.65,.19),iron,bevel=.02)
    hole(b,gate,(0,.73,2.10),(.55,.30,.4))
    # Recessed dark tap and controlled emission sit in front of the gate plate.
    b.box('Tap_mouth',(0,.73,2.207),(.53,.28,.025),dark,bevel=0)
    b.beam('Stopper_link',(.23,.98,2.25),(1.05,1.12,2.25),.045)
    b.wheel('Tap_handwheel',(1.15,1.12,2.25),.23,axis='x')
    b.cyl('Tap_control_shaft',(.91,1.12,2.25),.04,.45,axis='x')
    for z in [3.1,4.4]: b.box('Runner_pier',(0,.31,z),(.65,.42,.45),lining,tint=.45)
    # Independent fixed exhaust: upper chamber -> flue -> genuinely open top.
    tube(b,'Exhaust_takeoff',[(1.12,2.18,-1.12),(1.78,2.18,-1.78),(2.05,2.45,-2.05),(2.05,3.88,-2.05)],.24,.045)
    for y in [2.72,3.70]: tube(b,'Exhaust_joint',[(2.05,y,-2.05),(2.05,y+.06,-2.05)],.28,.07)
    tube(b,'Exhaust_open_lip',[(2.05,3.81,-2.05),(2.05,3.91,-2.05)],.265,.07)
    b.beam('Flue_support',(2.60,.10,-2.05),(2.60,2.73,-2.05),.075)
    b.beam('Flue_bracket',(2.60,2.73,-2.05),(2.23,2.73,-2.05),.075)
    b.cyl('Exhaust_damper_spindle',(2.34,2.61,-2.05),.035,.40,axis='x')
    b.beam('Exhaust_damper_link',(2.51,2.61,-2.05),(2.51,1.12,-2.05),.03)
    b.wheel('Exhaust_ground_control',(2.59,1.12,-2.05),.20,axis='x')
    # Loading position on northwest edge and inclined, winched charge skip.
    b.box('Iron_loading_tray',(-4,.46,-4.4),(1.3,.09,1.16),iron)
    for x in [-4.65,-3.35]: b.box('Charge_tray_side',(x,.62,-4.4),(.055,.31,1.16),shell)
    b.box('Tray_end',(-4,.62,-4.97),(1.3,.31,.05),shell)
    for d in [-.36,.36]: b.beam('Skip_rail',(-4+d,.54,-4.28),(-1.27+d,2.80,-1.3),.075)
    for x,z in [(-3.0,-3.3),(-2.0,-2.2)]:
        b.beam('Skip_trestle',(x,.08,z),(x,1.65 if x==-3 else 2.40,z),.09)
    b.box('Iron_skip',(-3.7,.89,-4.0),(.85,.40,.70),shell,bevel=.025)
    b.box('Iron_in_skip',(-3.7,1.1,-4.0),(.7,.06,.57),dark)
    if b.lod!='far':
        for i in range(8 if b.lod=='near' else 3): b.lump('Iron_charge',(-3.95+random.random()*.48,1.14,-4.22+random.random()*.40),(.13,.07,.11),iron)
    b.beam('Winch_cable',(-3.7,1.13,-3.9),(-1.3,2.89,-1.4),.017)
    b.box('Winch_stand',(-4.85,.6,-3.55),(.18,1.20,.25),iron)
    b.cyl('Winch_drum',(-4.5,1.15,-3.55),.15,.65,axis='x')
    b.wheel('Charge_winch_handwheel',(-4.83,1.15,-3.55),.22,axis='x')
    # Hot geometry toggled from production snapshots, no extra light or particles.
    before=set(b.col.objects)
    b.cyl('Contained_molten_bath',(0,.63,0),1.58,.035,ember,n={'near':48,'medium':24,'far':12}[b.lod])
    b.box('Tap_hot_aperture',(0,.73,2.225),(.48,.23,.012),ember,bevel=0)
    b.box('Runner_hot_surface',(0,.70,3.59),(.68,.02,2.82),ember,bevel=0)
    mark(b,before,'ChamberHot')

report={}; runtime=[]; cols=[]
for lod in ['near','medium','far']:
    random.seed(912); b=Build(lod); cols.append(b.col); chamber(b)
    report[lod]={'triangles':0,'surfaces':0,'parts':len(b.col.objects),'assemblies':{}}
    for original in b.col.objects:
        if any(m==brick for m in original.data.materials):
            for uv in original.data.uv_layers.active.data: uv.uv*=3.33
    for group in ['Steel','ChamberLid','ChamberHot']:
        bpy.ops.object.select_all(action='DESELECT'); copies=[]
        for original in b.col.objects:
            if original.get('assembly','Steel')!=group: continue
            ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
        bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
        ob.name=group+'_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
        count=len(ob.data.loop_triangles); surfaces=len(ob.data.materials)
        report[lod]['triangles']+=count; report[lod]['surfaces']+=surfaces; report[lod]['assemblies'][group]={'triangles':count,'surfaces':surfaces}
        assert all(abs(v.co.x)<=5.001 and abs(v.co.y)<=5.001 and -.001<=v.co.z<4 for v in ob.data.vertices),(lod,group)
        if group!='Steel':
            parent=next((r for r in runtime if r.name==group),None)
            if parent is None:
                parent=bpy.data.objects.new(group,None); scene.collection.objects.link(parent); parent.location=xyz((0,2.53,-1.94) if group=='ChamberLid' else (0,0,0)); runtime.append(parent)
            for v in ob.data.vertices: v.co-=parent.location
            ob.parent=parent
        runtime.append(ob)
    assert report[lod]['triangles']<{'near':16000,'medium':8000,'far':4000}[lod],report[lod]
for name,p0 in {'Port_iron':(-4,.8,-5),'Port_heat':(-5,1.05,0),'Port_carbon':(0,1.2,-5),'Port_air':(5,1.05,0),'Port_molten':(0,.8,5),'ExhaustOutlet':(2.05,3.91,-2.05),'ExhaustControl':(2.59,1.12,-2.05),'LidControl':(1.2,1.12,-2.56),'CarbonRoundInlet':(0,1.2,-5)}.items():
    ob=bpy.data.objects.new(name,None); scene.collection.objects.link(ob); ob.location=xyz(p0); runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(Path(a.output,'process_chamber_industrial.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering',export_all_vertex_colors=False)
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.view_settings.view_transform='AgX'
bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,'process_chamber_industrial.blend')))
Path(a.output,'process_chamber_industrial_metrics.json').write_text(json.dumps(report,indent=2))
print('CHAMBER_COMPLETE',json.dumps(report))
