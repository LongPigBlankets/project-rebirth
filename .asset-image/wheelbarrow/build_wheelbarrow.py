"""Build and render the metre-scale wheelbarrow review asset, front along -Y."""
import ast
import math
from math import sin, cos, pi, tau
from pathlib import Path
import random
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

base = Path(__file__).resolve().parent
for folder in ('builds','renders'):
    (base/folder).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system='METRIC'
coll = bpy.data.collections.new('Wheelbarrow | regular')
scene.collection.children.link(coll)
V=Vector
def helpers(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())
helpers(base.parent/'pickups/build_pickup.py',{'empty','setup','finish','mesh','box','rod','line','slab','loft','mat'})
root=group=empty('Wheelbarrow_Regular')
root['forward_blender']='-Y'
rng=random.Random(1442)
bright=mat('Fixings | rubbed zinc',(.34,.325,.27),.78,.43)
helpers(base.parent/'trailer-trucks/build_regular.py',{'rect','beam','bolt','rounded_ring'})
def palette(name,entries,metal,rough,freq,grain=.12):
    return mat(name,entries[len(entries)//2][1],metal,rough,entries,freq,grain)
iron=palette('Bent flat bar | iron and worn zinc',[(.2,(.064,.042,.031)),(.405,(.16,.080,.04)),(.445,(.24,.16,.092)),(.47,(.118,.129,.12)),(.82,(.25,.252,.22))],.61,.61,27,.23)
red=palette('Pressed wheel | worn red oxide',[(.2,(.061,.044,.033)),(.44,(.137,.094,.06)),(.474,(.252,.147,.071)),(.49,(.169,.039,.025)),(.8,(.286,.064,.033))],.48,.57,31,.23)
rubber=palette('Pneumatic casing | dusty rubber',[(.24,(.021,.021,.020)),(.48,(.042,.038,.033)),(.77,(.080,.071,.058))],.01,.84,70,.2)
tread=palette('Rubbed tread faces',[(.23,(.030,.030,.027)),(.50,(.060,.056,.049)),(.78,(.092,.080,.063))],.01,.77,75,.19)
wood=palette('Shafts | weathered ash',[(.15,(.047,.024,.011)),(.32,(.088,.043,.017)),(.47,(.17,.087,.038)),(.57,(.248,.148,.073)),(.74,(.34,.215,.112))],.015,.67,5,.22)
grip=wood.copy();grip.name='Shaft ends | hand polished ash'
grip.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.47
for m in (wood,grip):
    nt=m.node_tree
    for n in list(nt.nodes):
        if n.type=='TEX_NOISE':
            orig=n.inputs[0].links[0].from_socket
            sc=nt.nodes.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(29,1.1,26)
            nt.links.new(orig,sc.inputs[0]);nt.links.new(sc.outputs[0],n.inputs[0])
zinc=palette('Tray | mottled, aged galvanising',[(.16,(.080,.074,.058)),(.36,(.184,.171,.137)),(.45,(.244,.244,.215)),(.53,(.309,.317,.295)),(.67,(.417,.423,.385)),(.86,(.493,.492,.437))],.69,.52,13,.21)
tree=zinc.node_tree
shader=tree.nodes['Principled BSDF']
coord=next(n for n in tree.nodes if n.type=='TEX_COORD')
def tint(source,color,fac):
    mix=tree.nodes.new('ShaderNodeMixRGB')
    tree.links.new(source,mix.inputs[1]);mix.inputs[2].default_value=(*color,1)
    tree.links.new(fac,mix.inputs[0]);return mix.outputs[0]
vor=tree.nodes.new('ShaderNodeTexVoronoi');vor.inputs['Scale'].default_value=175
tree.links.new(coord.outputs['Object'],vor.inputs['Vector'])
mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.24
tree.links.new(shader.inputs['Base Color'].links[0].from_socket,mix.inputs[1])
bw=tree.nodes.new('ShaderNodeRGBToBW');tree.links.new(vor.outputs['Color'],bw.inputs[0])
tree.links.new(bw.outputs[0],mix.inputs[2])
# Patchy zinc loss and iron staining on the sheet.
noise=tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=42;noise.inputs['Detail'].default_value=5
tree.links.new(coord.outputs['Object'],noise.inputs[0])
ramp=tree.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.603;ramp.color_ramp.elements[1].position=.71
ramp.color_ramp.elements[1].color=(.68,.68,.68,1)
tree.links.new(noise.outputs['Fac'],ramp.inputs[0])
tree.links.new(tint(mix.outputs[0],(.230,.132,.059),ramp.outputs[0]),shader.inputs['Base Color'])
for node in tree.nodes:
    if node.type=='BUMP':node.inputs['Distance'].default_value=.0016
worn=zinc.copy();worn.name='Load floor | burnished galvanising'
worn.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.37
scuff=mat('Scoured zinc hairline',(.49,.49,.44),.76,.39)
rim=palette('Rolled hem | rubbed zinc',[(.20,(.126,.101,.064)),(.34,(.216,.192,.145)),(.45,(.32,.325,.298)),(.8,(.471,.475,.440))],.70,.44,45)
# Nested rounded rectangles are sections of one drawn sheet. The near corner
# has a shallow crease rather than a sharp or square sheet-metal fold.
def outline(half,nose,tail,ra,rb):
    pts=[]
    for cx,cy,r,a in ((half-rb,tail-rb,rb,0),(-half+rb,tail-rb,rb,pi/2),(-half+ra,nose+ra,ra,pi),(half-ra,nose+ra,ra,3*pi/2)):
        for j in range(13):
            angle=a+j*pi/24
            pts.append((cx+r*cos(angle),cy+r*sin(angle)))
    # Sample straight sides so dents can be localised to a hand-sized area.
    fine=[]
    for i,p in enumerate(pts):
        q=pts[(i+1)%len(pts)];n=max(1,math.ceil(math.dist(p,q)/.025))
        fine.extend((p[0]+(q[0]-p[0])*j/n,p[1]+(q[1]-p[1])*j/n) for j in range(n))
    return fine
# Resample each contour at equal fractions within the eight flats and corner arcs.
def contour(w,a,b,r,s):
    pts=outline(w,a,b,r,s)
    from bisect import bisect_right
    lengths=[0]
    for i,p in enumerate(pts):lengths.append(lengths[-1]+math.dist(p,pts[(i+1)%len(pts)]))
    out=[]
    for j in range(176):
        d=lengths[-1]*j/176;i=bisect_right(lengths,d)-1;frac=(d-lengths[i])/(lengths[i+1]-lengths[i])
        p,q=pts[i],pts[(i+1)%len(pts)]
        out.append((p[0]+frac*(q[0]-p[0]),p[1]+frac*(q[1]-p[1])))
    return out
def floor_z(y):return .404+.126*y
rings=[]
sections=[(0,.163,-.352,.146,.070,.048),(.023,.177,-.379,.169,.075,.052),(.092,.191,-.407,.193,.086,.061),(.20,.212,-.438,.222,.099,.074),(.38,.241,-.487,.261,.115,.086),(.58,.272,-.542,.300,.138,.097),(.80,.305,-.584,.342,.158,.111),(1,.33,-.638,.376,.177,.12)]
for h,w,a,b,r,s in sections:
    ring=[]
    for x,y in contour(w,a,b,r,s):
        z=floor_z(y)+h*(.700+.045*y-floor_z(y))
        dent=.012*math.exp(-((y+.21)/.078)**2-((h-.60)/.17)**2)+.006*math.exp(-((y-.054)/.091)**2-((h-.35)/.12)**2)
        x-=math.copysign(dent*(abs(x)/w)**5,x)
        z+=h*.0023*sin(29*y+9*x)
        ring.append((x,y,z))
    rings.append(ring)
n=len(rings[0])
faces=[tuple(range(n))]+[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(len(rings)-1) for i in range(n)]
tray=mesh('Drawn galvanised tub | open interior',[p for rr in rings for p in rr],faces,zinc)
for f in tray.data.polygons:f.use_smooth=(f.index!=0)
tray.data.materials.append(worn);tray.data.polygons[0].material_index=1
thick=tray.modifiers.new('Folded sheet gauge','SOLIDIFY');thick.thickness=.0022
line('Continuous rolled safety rim',rings[-1],.0064,rim,True)
bpy.context.view_layer.update()
surface=BVHTree.FromObject(tray,bpy.context.evaluated_depsgraph_get())
def outer_x(side,y,z):
    hit=surface.ray_cast(V((side*.9,y,z)),V((-side,0,0)),1.0)[0]
    return abs(hit.x) if hit is not None else None
straps=[]
for i in range(240):
    x=rng.gauss(.003,.062);y=rng.uniform(-.245,.099)
    if abs(x)>.145:continue
    length=min(rng.uniform(.011,.105),.132-y);wid=rng.uniform(.00018,.0008)
    dx=rng.uniform(-.010,.010)
    xy=[(x,y),(x+dx*.45+wid,y+length*.45),(x+dx,y+length),(x+dx*.45-wid,y+length*.45)]
    mesh('Interior shovel scrape',[(xx,yy,floor_z(yy)+.0003) for xx,yy in xy],[(0,1,2,3)],scuff)
# A continuous pair of carved shafts runs from the wheel journals to rounded hand grips.
axle_y=-.541; axle_z=.182
stations=[(-.638,.086,.174,.023,.031,.006),(-.627,.087,.176,.029,.034,.005),
          (-.541,.095,.184,.030,.035,.005),(-.38,.116,.240,.032,.036,.005),
          (-.24,.139,.300,.034,.038,.006),(.05,.180,.365,.034,.039,.006),
          (.25,.209,.416,.033,.038,.007),(.39,.226,.462,.030,.037,.010),
          (.468,.239,.497,.027,.033,.014),(.525,.250,.530,.022,.027,.016),
          (.575,.258,.548,.020,.022,.018),(.685,.271,.568,.020,.021,.018),
          (.715,.274,.573,.019,.020,.017),(.726,.275,.574,.013,.015,.012)]
def shaft(y):
    p,q=next((p,q) for p,q in zip(stations,stations[1:]) if p[0]<=y<=q[0])
    f=(y-p[0])/(q[0]-p[0]);return tuple(p[k]+(q[k]-p[k])*f for k in (1,2))
for side in (-1,1):
    sections=[]
    for y,x,z,w,h,r in stations:
        ring=[]
        for cx,cz,angle in ((w-r,h-r,0),(-w+r,h-r,pi/2),(-w+r,-h+r,pi),(w-r,-h+r,3*pi/2)):
            for i in range(5):
                a=angle+i*pi/8
                ring.append((side*x+cx+r*cos(a),y,z+cz+r*sin(a)))
        sections.append(ring)
    handle=loft('Carved ash shaft and grip',sections,wood)
    attr=handle.data.attributes.new('Carved timber coordinates','FLOAT_VECTOR','POINT')
    for i,station in enumerate(stations):
        y,x,z=station[:3]
        for j,pt in enumerate(sections[i]):
            attr.data[i*len(sections[i])+j].vector=(pt[0]-side*x,y,pt[2]-z)
    for i,m in enumerate((wood,grip)):
        m=m.copy()
        m.name=('Ash rails' if not i else 'Polished ash grips')+(' | port' if side<0 else ' | starboard')
        nt=m.node_tree;coords=nt.nodes.new('ShaderNodeAttribute')
        coords.attribute_name='Carved timber coordinates'
        for n in nt.nodes:
            if n.type=='VECT_MATH':
                n.inputs[1].default_value=(32,.48,36)
                nt.links.new(coords.outputs['Vector'],n.inputs[0])
        if i:handle.data.materials.append(m)
        else:handle.data.materials[0]=m
    for f in handle.data.polygons:
        f.use_smooth=len(f.vertices)==4
        if f.center.y>.52:f.material_index=1
    for y in (-.248,.128):
        x,z=shaft(y)
        # Shape the strap to the flaring tub, finishing at a through-bolt.
        width=.038
        heights=[z-.017,z+.027]+[z+.044+i*(.618-z-.044)/40 for i in range(41)]
        verts=[]
        for h in heights:
            for depth,dy in ((0,-width/2),(0,width/2),(.005,width/2),(.005,-width/2)):
                skin=max((outer_x(side,y+offset,h+.0015) or 0 for offset in (-width/2,0,width/2)))
                # Clear the belly through the bend between the shaft and the tub.
                inner=x+.034
                if h>z+.027:
                    shoulder=outer_x(side,y+dy,max(h,floor_z(y+dy)+.016))
                    if shoulder is not None:
                        t=min(1,(h-z-.027)/max(.015,floor_z(y+dy)+.016-z-.027))
                        inner+=(shoulder+.002-inner)*max(0,t)
                if skin:inner=max(inner,skin+.0025)
                verts.append((side*(inner+depth),y+dy,h))
        faces=[(3,2,1,0)]
        for i in range(len(heights)-1):
            faces.extend((4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for j in range(4))
        faces.append(tuple(range(len(verts)-4,len(verts))))
        straps.append(mesh('Formed external tray strap',verts,faces,iron,.001))
        bolt('Lower strap fixing',(side*(x+.039),y,z+.003),(side,0,0),.010,bright)
        h=.600
        bolt('Upper strap fixing',(side*(outer_x(side,y,h)+.0088),y,h),(side,0,0),.010,bright)
    # One-piece bent legs splay toward the ground, with broad flat feet.
    foot=(side*.227,.230,.006)
    x,z=shaft(.113)
    beam('Bent steel parking leg',foot,(side*x,.116,z+.014),.032,.013,iron)
    box('Pressed foot plate',(side*.227,.23,.0055),(.051,.075,.011),iron,.004)
    bolt('Parking leg mounting bolt',(side*(x+.034),.116,z),(side,0,0),.010,bright)
    x,z=shaft(-.112)
    beam('Parking leg diagonal stay',(side*x,-.112,z-.014),(side*.218,.207,.066),.020,.006,iron)
    bolt('Leg and stay rivet',(side*.222,.207,.066),(side,0,0),.008,bright)
    for y in (-.611,-.509):
        x,z=shaft(y)
        bolt('Axle hanger fixing',(side*(x+.031),y,z+.009),(side,0,0),.009,bright)
    box('Wheel journal cheek',(side*.120,axle_y,axle_z),(.017,.120,.043),iron,.006)
    rod('Zinc axle washer',(side*.129,axle_y,axle_z),(side*.14,axle_y,axle_z),.023,bright,32)
    rod('Axle keeper nut',(side*.138,axle_y,axle_z),(side*.152,axle_y,axle_z),.018,iron,6)
for y in (-.22,.104):
    x,z=shaft(y)
    # Cradles share a bearing surface with the underside of the drawn tub.
    bottom=floor_z(y)-.003
    box('Hardwood saddle',(0,y,(z+.03+bottom)/2),(2*x+.052,.054,bottom-z-.03),wood,.005)
beam('Leg cross tie',(-.221,.206,.081),(.221,.206,.081),.021,.008,iron)
rod('Wheel axle',(-.148,axle_y,axle_z),(.148,axle_y,axle_z),.0115,bright,32)
# Build the rotating wheel about its own journal, leaving the axle and nuts on the frame.
wheel=empty('Wheel_Front');wheel.parent=root;wheel.location=(0,axle_y,axle_z)
group=wheel
def surface_of_revolution(name,profile,material,segments=96):
    pts=[(x,r*cos(i*tau/segments),r*sin(i*tau/segments)) for x,r in profile for i in range(segments)]
    faces=[(j*segments+i,j*segments+(i+1)%segments,((j+1)%len(profile))*segments+(i+1)%segments,((j+1)%len(profile))*segments+i) for j in range(len(profile)) for i in range(segments)]
    ob=mesh(name,pts,faces,material)
    for f in ob.data.polygons:f.use_smooth=True
    return ob
profile=[(-.031,.101),(-.042,.105),(-.050,.12),(-.052,.142),(-.049,.156),(-.041,.169),(-.032,.175),(-.018,.178),(.018,.178),(.032,.175),(.041,.169),(.049,.156),(.052,.142),(.050,.12),(.042,.105),(.031,.101)]
tyre=surface_of_revolution('Single pneumatic tyre',profile,rubber)
vs=[];faces=[]
for i in range(66):
    for row in range(-2,3):
        k=len(vs); ang=(i+.35*(abs(row)%2))*tau/66
        for raised in (False,True):
            for dx,da in ((-.0075,-.039),(.0075,-.032),(.0075,.039),(-.0075,.035)):
                x=row*.016+dx
                a=ang+da+(1 if row>=0 else -1)*dx*1.02
                r=.182-5*x*x-(0 if raised else .0055)
                vs.append((x,r*cos(a),r*sin(a)))
        faces.extend(tuple(k+v for v in f) for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
blocks=mesh('Five staggered rows of tread blocks',vs,faces,tread,.00065)
for side in (-1,1):
    for r in (.116,.121,.148):rounded_ring('Raised sidewall mould line',side*.050,0,0,r,.0011,rubber)
    profile=[(.030,.014),(.038,.014),(.038,.026),(.030,.038),(.028,.075),(.034,.092),(.044,.097),(.044,.103),(.040,.105),(.034,.103),(.029,.099),(.023,.079),(.024,.038)]
    surface_of_revolution('Pressed oxide-red wheel dish',[(side*x,r) for x,r in profile],red)
    for r,x in ((.072,.028),(.095,.037)):
        rounded_ring('Concentric rim pressing',side*x,0,0,r,.0022,red)
    for j in range(5):
        a=tau*j/5+.18
        rod('Rim half fixing',(side*.027,.052*cos(a),.052*sin(a)),(side*.032,.052*cos(a),.052*sin(a)),.006,rim,6)
    rod('Hub sleeve',(side*.032,0,0),(side*.061,0,0),.0215,iron,36)
    rounded_ring('Hub bearing seal',side*.061,0,0,.015,.003,rubber)
line('Valve stem',[(.032,.049,.056),(.040,.052,.060),(.045,.052,.068)],.003,rubber)
group=root
# Body and tray may tip around the front axle independently of wheel spin.
pivot=empty('Frame | lift about axle');pivot.parent=root;pivot.location=wheel.location.copy()
bpy.context.view_layer.update()
for obj in list(root.children):
    if obj not in (wheel,pivot):
        obj.parent=pivot
        obj.matrix_parent_inverse=Matrix.Translation(-pivot.location)
bpy.context.view_layer.update()
graph=bpy.context.evaluated_depsgraph_get()
def world_geometry(obj):
    ev=obj.evaluated_get(graph);data=ev.to_mesh()
    try:return [ev.matrix_world@v.co for v in data.vertices],[tuple(f.vertices) for f in data.polygons]
    finally:ev.to_mesh_clear()
def tree_for(obj):
    return BVHTree.FromPolygons(*world_geometry(obj))
tray_bvh=tree_for(tray)
for strap in straps:
    assert not tray_bvh.overlap(tree_for(strap)), strap.name
for part in (tyre,blocks):
    assert not tray_bvh.overlap(tree_for(part)),'Tyre touches tub'
feet=[o for o in coll.objects if o.name.startswith('Pressed foot plate')]
assert len(feet)==2
for foot in feet:assert abs(min(v.z for v in world_geometry(foot)[0]))<.0002
assert abs(min(v.z for v in world_geometry(blocks)[0]))<.001
pivot.rotation_euler.x=.20
bpy.context.view_layer.update()
assert min(v.z for foot in feet for v in world_geometry(foot)[0])>.12
pivot.rotation_euler.x=0
bpy.context.view_layer.update()
verts=[o.matrix_world@V(c) for o in coll.objects if o.type in ('MESH','CURVE') for c in o.bound_box]
ext=[max(v[i] for v in verts)-min(v[i] for v in verts) for i in range(3)]
print('XYZ envelope in metres:',[round(d,3) for d in ext],flush=True)
assert .65<ext[0]<.69 and 1.43<ext[1]<1.47 and .69<ext[2]<.74
stage=bpy.data.collections.new('Review studio');scene.collection.children.link(stage)
coll=stage;group=None
ground=mat('Workshop floor',(.247,.219,.192),0,.91)
box('Studio floor',(0,0,-.016),(80,80,.0315),ground,.0)
def area(name,pos,power,size,tint):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=tint
    obj=bpy.data.objects.new(name,data);stage.objects.link(obj);obj.location=pos
    obj.rotation_euler=(V((0,0,.30))-obj.location).to_track_quat('-Z','Y').to_euler()
area('Broad daylight',(1.7,-1.9,3.0),133,2.8,(1,.94,.85))
area('Sky fill',(-2.1,-.35,2.2),96,2.5,(.84,.91,1))
area('Edge reflection',(.40,2.15,2.6),104,1.9,(1,.92,.83))
world=bpy.data.worlds.new('Workshop daylight');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.66,.68,.70,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.43
camdata=bpy.data.cameras.new('Review lens');cam=bpy.data.objects.new('Wheelbarrow review camera',camdata);stage.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=True
scene.render.resolution_x=1536;scene.render.resolution_y=960;scene.render.resolution_percentage=100
def view(offset):
    target=V((0,0,.37));cam.location=target+V(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    camdata.type='ORTHO';bpy.context.view_layer.update()
    inv=cam.matrix_world.inverted();pts=[inv@p for p in verts]
    xmin,xmax=min(p.x for p in pts),max(p.x for p in pts)
    ymin,ymax=min(p.y for p in pts),max(p.y for p in pts)
    camdata.ortho_scale=max((xmax-xmin)/.92,(ymax-ymin)*(1536/960)/.91)
    cam.location+=cam.rotation_euler.to_matrix()@V(((xmin+xmax)/2,(ymin+ymax)/2,0))
view((3.8,-2.01,2.19))
bpy.context.preferences.filepaths.save_version=0
scene.render.filepath='//../renders/wheelbarrow-v1.png'
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/wheelbarrow-v1.blend'),compress=True)
bpy.ops.render.render(write_still=True)
view((-2.25,2.45,2.44))
scene.render.filepath=str(base/'renders/wheelbarrow-v1-rear.png')
bpy.ops.render.render(write_still=True)
