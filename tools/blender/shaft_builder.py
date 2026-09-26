"""Shaft transmission family: a straight shaft plus corner, tee and cross bevel gearboxes.
Blender --background --python shaft_builder.py -- --kind shafts --output DIR --project REPO
Metres in Godot coordinates (Y up, +Z south). Every arm runs exactly along X or Z and meets
its neighbour at 1.05 m on the middle of a footprint side. Shafts and couplings spin as
pivot-local groups; cases, bearings and brick stay static.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/power_builder.py').read_text()
exec(compile(source.split('\ndef coking(b):')[0],'power_shared','exec'))
assert a.kind=='shafts'
sys.path.insert(0,str(Path(project,'tools/blender')))
from power_finishes import transmission as apply_transmission_finishes

H=1.05; EDGE=3.0
SIDES={'west':(-1,0),'east':(1,0),'north':(0,-1),'south':(0,1)}
KINDS={'piston_chamber':['west','east'],'shaft_corner':['west','south'],'shaft_tee':['west','east','south'],'shaft_cross':['west','east','north','south']}
# The drive gear sits on the west half of the east-west shaft. The south branch gear meshes
# on its near side and turns with it; the north branch gear meshes opposite and reverses.
ROTOR={'west':'DriveRotor','east':'DriveRotor','south':'BranchSouthRotor','north':'BranchNorthRotor'}

def along(side,distance,y=H,across=0.0):
    dx,dz=SIDES[side]
    return (dx*distance-dz*across,y,dz*distance+dx*across)
def axis(side): return 'x' if SIDES[side][0] else 'z'
def size(side,length,height,width): return (length,height,width) if SIDES[side][0] else (width,height,length)

def bed(b,sides):
    if sides==['west','east']:
        plate(b,'Brick_bed',(0,.16,0),(5.94,.32,1.16),brick)
        return
    # The brick bed follows the shafts, so the connection shape reads from above; the centre
    # pad is only as large as the gearbox plinth needs.
    pad=1.56 if len(sides)==4 else 1.40
    plate(b,'Brick_bed_centre',(0,.16,0),(pad,.32,pad),brick)
    for side in sides: plate(b,'Brick_bed_arm',along(side,pad/2+(2.97-pad/2)/2,.16),size(side,2.97-pad/2,.32,1.16),brick)

def pedestal(b,side,distance):
    plate(b,'Bearing_plinth',along(side,distance,.53),size(side,.50,.42,.66),brick)
    plate(b,'Bearing_sole',along(side,distance,.77),size(side,.40,.06,.76),iron)
    plate(b,'Bearing_pedestal',along(side,distance,.93),size(side,.30,.28,.50),iron)
    b.cyl('Bearing_housing',along(side,distance),.2,.32,iron,axis=axis(side))
    plate(b,'Bearing_cap',along(side,distance,1.2),size(side,.30,.10,.46),iron)
    if b.lod!='far': b.cyl('Oil_cup',along(side,distance,1.3),.045,.10,iron,n=8)
    if b.lod=='near':
        for across in [-.19,.19]:
            b.cyl('Cap_bolt',along(side,distance,1.27,across),.028,.07,iron,n=6)
            b.cyl('Sole_bolt',along(side,distance,.81,across*1.75),.032,.05,iron,n=6)

def half_coupling(b,side):
    # The flange face lies exactly on the footprint edge, where the neighbour's flange meets it.
    b.cyl('Half_coupling',along(side,EDGE-.1),.21,.2,iron,axis=axis(side))
    b.cyl('Coupling_hub',along(side,EDGE-.28),.14,.16,iron,axis=axis(side))
    if b.lod=='near':
        for i in range(8):
            t=i*math.tau/8
            b.cyl('Coupling_bolt',along(side,EDGE-.23,H+.155*math.sin(t),.155*math.cos(t)),.028,.06,iron,axis=axis(side),n=6)

def shaft_arm(b,side,start):
    shaft(b,'Shaft',along(side,start),along(side,EDGE-.2),.11)
    half_coupling(b,side)

def guard(b):
    # Half-round sheet guard over the running shaft, carried on straps from the brick bed.
    n={'near':14,'medium':8,'far':5}[b.lod]; inner,outer=.30,.33; x0,x1=-1.2,1.2
    points=[(x,H+r*math.sin(math.pi*i/n),r*math.cos(math.pi*i/n)) for i in range(n+1) for r in [outer,inner] for x in [x0,x1]]
    def v(i,layer,end): return 4*i+2*layer+end
    faces=[]
    for i in range(n):
        faces+=[(v(i,0,0),v(i,0,1),v(i+1,0,1),v(i+1,0,0)),(v(i,1,0),v(i+1,1,0),v(i+1,1,1),v(i,1,1)),
            (v(i,0,0),v(i+1,0,0),v(i+1,1,0),v(i,1,0)),(v(i,0,1),v(i,1,1),v(i+1,1,1),v(i+1,0,1))]
    for i in [0,n]: faces.append((v(i,0,0),v(i,1,0),v(i,1,1),v(i,0,1)))
    from curved_shapes import smooth
    smooth(b.volume('Shaft_guard',points,faces,iron))
    for x in [-1.0,1.0]:
        for z in [-.345,.345]:
            plate(b,'Guard_strap',(x,.69,z),(.08,.74,.04),iron)
            if b.lod=='near': b.cyl('Strap_bolt',(x,.95,z*1.07),.022,.04,iron,axis='z',n=6)

def straight(b):
    bed(b,KINDS['piston_chamber'])
    for side in ['west','east']: pedestal(b,side,1.7)
    def rotor():
        shaft(b,'Line_shaft',along('west',EDGE-.2),along('east',EDGE-.2),.11)
        for side in ['west','east']: half_coupling(b,side)
    moving(b,'DriveRotor',(0,H,0),rotor)
    guard(b)

def octagon(b,name,y0,y1,apothem,m=iron):
    # Flats face the four shaft axes, so every bearing boss sits square on the case.
    radius=apothem/math.cos(math.pi/8)
    ring=[(radius*math.cos((k+.5)*math.tau/8),radius*math.sin((k+.5)*math.tau/8)) for k in range(8)]
    points=[(x,y,z) for y in [y0,y1] for x,z in ring]
    faces=[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(k,(k+1)%8,8+(k+1)%8,8+k) for k in range(8)]
    return b.volume(name,points,faces,m)

def gearbox(b,sides):
    cross=len(sides)==4; half=.58 if cross else .49
    plate(b,'Gearbox_plinth',(0,.455,0),(2*half+.2,.27,2*half+.2),brick)
    if cross:
        octagon(b,'Gearbox_case',.59,1.51,half)
        octagon(b,'Split_flange',H-.035,H+.035,half+.045)
    else:
        plate(b,'Gearbox_case',(0,H,0),(2*half,.92,2*half),iron)
        plate(b,'Split_flange',(0,H,0),(2*half+.09,.07,2*half+.09),iron)
    for side in SIDES:
        if side in sides:
            b.cyl('Bearing_boss',along(side,half+.06),.23,.12,iron,axis=axis(side))
            if b.lod!='far': b.cyl('Boss_seal_cover',along(side,half+.135),.16,.03,iron,axis=axis(side))
        else:
            plate(b,'Blank_cover',along(side,half+.02),size(side,.04,.40,.40),iron)
            if b.lod=='near':
                for dy in [-.14,.14]:
                    for across in [-.14,.14]: b.cyl('Cover_bolt',along(side,half+.05,H+dy,across),.022,.03,iron,axis=axis(side),n=6)
    plate(b,'Inspection_cover',(0,1.535,0),(.46,.05,.46),iron)
    if b.lod!='far':
        b.cyl('Oil_filler',(-(half-.2),1.6,-(half-.2)),.05,.10,iron,n=8)
        b.cyl('Filler_cap',(-(half-.2),1.665,-(half-.2)),.07,.03,iron,n=8)
    if b.lod=='near':
        for x in [-.18,.18]:
            for z in [-.18,.18]: b.cyl('Cover_bolt',(x,1.575,z),.024,.04,iron,n=6)
    for x in [-1,1]:
        for z in [-1,1]:
            plate(b,'Cast_foot',(x*(half-.06),.62,z*(half-.06)),(.26,.06,.26),iron)
            if b.lod=='near': b.cyl('Foot_bolt',(x*(half+.04),.67,z*(half+.04)),.03,.05,iron,n=6)

def junction(kind):
    sides=KINDS[kind]
    def build(b):
        bed(b,sides); gearbox(b,sides)
        for side in sides: pedestal(b,side,1.85)
        through='west' in sides and 'east' in sides
        if through:
            def drive():
                shaft(b,'Through_shaft',along('west',EDGE-.2),along('east',EDGE-.2),.11)
                for side in ['west','east']: half_coupling(b,side)
            moving(b,'DriveRotor',(0,H,0),drive)
        for side in sides:
            if not (through and side in ['west','east']): moving(b,ROTOR[side],(0,H,0),lambda side=side: shaft_arm(b,side,.3))
    return build

BUILD={'piston_chamber':straight,'shaft_corner':junction('shaft_corner'),'shaft_tee':junction('shaft_tee'),'shaft_cross':junction('shaft_cross')}

def check(b,kind):
    # Transformed vertices, not constants: exact edge reach, closed sides, rotor swept radius.
    bpy.context.view_layer.update()
    sides=KINDS[kind]; reach={side:-9.0 for side in SIDES}; low=9.0; high=-9.0
    for ob in b.col.objects:
        group=ob.get('assembly','Static')
        for vertex in ob.data.vertices:
            p=ob.matrix_world@vertex.co; x,y,z=p.x,p.z,-p.y
            low=min(low,y); high=max(high,y)
            for side,(dx,dz) in SIDES.items(): reach[side]=max(reach[side],x*dx+z*dz)
            if group=='DriveRotor': assert math.hypot(y-H,z)<.216,(kind,ob.name,x,y,z)
            elif group!='Static': assert math.hypot(x,y-H)<.216,(kind,ob.name,x,y,z)
    assert low>-.001 and high<1.8,(kind,b.lod,low,high)
    for side in SIDES:
        if side in sides: assert abs(reach[side]-EDGE)<.001,(kind,b.lod,side,reach[side])
        else: assert reach[side]<.8,(kind,b.lod,side,reach[side])
    groups={ob.get('assembly','Static') for ob in b.col.objects}
    assert groups=={'Static'}|{ROTOR[side] for side in sides},(kind,groups)

def export(kind):
    a.kind=kind
    runtime=[]; cols=[]; report={}; roots={}
    for lod in ['near','medium','far']:
        random.seed(1405); b=Build(lod); cols.append(b.col); BUILD[kind](b); check(b,kind); apply_transmission_finishes(b,project)
        groups={}
        for ob in b.col.objects: groups.setdefault(ob.get('assembly','Static'),[]).append(ob)
        triangles=0; surfaces=0
        for group,objects in groups.items():
            bpy.ops.object.select_all(action='DESELECT'); copies=[]
            for original in objects:
                ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
            bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object
            ob.name=group+'_'+lod; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
            assert not ob.data.validate(),(kind,group,lod)
            ob.data.calc_loop_triangles(); triangles+=len(ob.data.loop_triangles); surfaces+=len(ob.data.materials)
            if group!='Static':
                if group not in roots:
                    root=bpy.data.objects.new(group,None); scene.collection.objects.link(root); root.location=xyz(PIVOTS[group]); roots[group]=root; runtime.append(root)
                pivot=Vector(xyz(PIVOTS[group]))
                for vertex in ob.data.vertices: vertex.co-=pivot
                ob.parent=roots[group]
            runtime.append(ob)
        report[lod]={'triangles':triangles,'surfaces':surfaces}
    assert 8000>report['near']['triangles']>report['medium']['triangles']>report['far']['triangles'],(kind,report)
    for side in KINDS[kind]:
        ob=bpy.data.objects.new('Port_shaft_'+side,None); scene.collection.objects.link(ob); ob.location=xyz(along(side,EDGE)); runtime.append(ob)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime: ob.select_set(True)
    bpy.context.view_layer.objects.active=runtime[0]
    bpy.ops.export_scene.gltf(filepath=str(Path(a.output,kind+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
    for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
    for col in cols: col.hide_render=True; col.hide_viewport=True
    cols[0].hide_render=False; cols[0].hide_viewport=False
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output,kind+'.blend')))
    Path(a.output,kind+'_metrics.json').write_text(json.dumps(report,indent=2))
    # Clear this piece's editable source before authoring the next one in the same session.
    for col in cols:
        for ob in list(col.objects): bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.collections.remove(col)
    for mesh in list(bpy.data.meshes):
        if mesh.users==0: bpy.data.meshes.remove(mesh)
    print('SHAFT_ASSET_COMPLETE',kind,json.dumps(report))

for kind in KINDS: export(kind)
