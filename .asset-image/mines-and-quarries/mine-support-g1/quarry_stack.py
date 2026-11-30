"""Assemble the quarry crib templates made by build.py into one configurable Blender asset."""
from mathutils import Vector as V

pitch = 1.84  # Four header/stretcher pairs. Each adjoining tier shares one stretcher.
foot_print_half = 3.13
pillar_arm = 1.27
parts = {int(c.name[:2]): c for c in asset.children}
for sc in (scene, clean):
    sc.collection.children.unlink(asset)
asset.asset_clear()

def instance(parent, template, pos=(0, 0, 0), angle=0):
    ob = bpy.data.objects.new(template.name, None)
    ob.empty_display_size = .12
    ob.instance_type = 'COLLECTION'
    ob.instance_collection = template
    ob.location = pos
    ob.rotation_euler.z = angle
    parent.objects.link(ob)
    return ob

def wall_template(tiers):
    template = collection(f'Crib wall | {tiers} tiers')
    for part in (1, 2, 6):
        instance(template, parts[part])
    for level in range(tiers):
        for part in (3, 5, 7):
            instance(template, parts[part], (0, 0, level*pitch))
    instance(template, parts[4], (0, 0, (tiers-1)*pitch))
    return template

walls = [wall_template(n) for n in range(1,4)]
turns = (0,45,90)
# The pillar has two flat receiving faces perpendicular to the respective wings.
# Their endpoints coincide with the full widths of the incoming and outgoing sills.
def pillar_outline(theta, half_width):
    t = V((math.cos(theta), math.sin(theta)))
    n = V((-t.y,t.x))
    corner = half_width*math.tan(theta/2)
    return [V((-pillar_arm,-half_width)), V((corner,-half_width)),
            t*pillar_arm-n*half_width, t*pillar_arm+n*half_width,
            V((-corner,half_width)), V((-pillar_arm,half_width))]

def prism(name, outline, bottom, top, mat, bevel=.003):
    return loft(name,[[(v.x,v.y,z) for v in outline] for z in (bottom,top)],mat,bevel)

def build_pillar(angle, tiers):
    global coll
    theta = math.radians(angle)
    coll = collection(f'Keyed stone corner | {angle} degrees | {tiers} tiers')
    base_ring = pillar_outline(theta,.81)
    ring = pillar_outline(theta,.76)
    centre = sum(ring,V((0,0)))/len(ring)
    prism('Corner pier foundation',base_ring,0,.305,cement,.009)
    crest = .305+.21+tiers*pitch
    inner = [centre+(v-centre)*.955 for v in ring]
    prism('Bedded masonry core',inner,.305,crest,mortar)
    # Bonded courses break joints on the four exposed faces. The stones turn around the arrises.
    courses = tiers*7+1
    rise = (crest-.305)/courses
    for course in range(courses):
        for face,a in enumerate(ring):
            b = ring[(face+1)%len(ring)]
            length=(b-a).length
            count=max(1,round(length/.47))
            cuts=[0]+[(j+(.47 if course%2 else 0))/count for j in range(1,count)]+[1]
            for u,v in zip(cuts,cuts[1:]):
                p=a.lerp(b,u+.004/length);q=a.lerp(b,v-.004/length)
                stone=[p,q,centre+(q-centre)*.944,centre+(p-centre)*.944]
                prism('Dressed corner stone',stone,.305+rise*course+.004,
                      .305+rise*(course+1)-.004,rng.choice(stones),.006)
    prism('Corner coping',pillar_outline(theta,.80),crest,crest+.12,cement,.018)
    # Each wall has a 55 mm timber setback at its sill end. Solid shoes bridge it.
    # The straps wrap onto each exposed pillar face and bolt to the adjacent wall timber.
    for direction in (math.pi,theta):
        t=V((math.cos(direction),math.sin(direction)))
        n=V((-t.y,t.x))
        for row in range(tiers*4+1):
            z=.305+.105+row*.46
            for side in (-1,1):
                at=t*(pillar_arm+.0275)+n*(side*.60)
                shoe=box('Timber end bearing shoe',(*at,z),(.055,.258,.21),iron,.002)
                shoe.rotation_euler.z=direction
                if row%2: continue
                # A small jog follows the change in width from the pier to the crib.
                path=[(pillar_arm-.21,.768),(pillar_arm,.768),
                      (pillar_arm+.055,.733),(pillar_arm+.39,.733)]
                for (d1,w1),(d2,w2) in zip(path,path[1:]):
                    a=t*d1+n*(side*w1);b=t*d2+n*(side*w2)
                    plate=box('Iron anchor across bearing joint',(*((a+b)/2),z),
                              ((b-a).length,.014,.095),iron,.002)
                    plate.rotation_euler.z=math.atan2(b.y-a.y,b.x-a.x)
                for d,w in ((pillar_arm-.16,.776),(pillar_arm+.31,.741)):
                    at=t*d+n*(side*w)
                    bolt((*at,z),(*(side*n),0),.024)
    return coll

def assembly(angle, tiers):
    if angle==0: return walls[tiers-1]
    root = collection(f'Wall and pillar | {angle} degrees | {tiers} tiers')
    theta=math.radians(angle)
    span=foot_print_half+pillar_arm
    instance(root,walls[tiers-1],(-span,0,0))
    instance(root,walls[tiers-1],(span*math.cos(theta),span*math.sin(theta),0),theta)
    instance(root,build_pillar(angle,tiers))
    return root

# One asset-browser object with two persistent modifier controls. Only the selected
# layout is realised for the viewport, rendering and mesh export.
geometry=bpy.data.node_groups.new('Mine Support G1 | wall assembly','GeometryNodeTree')
geometry.is_modifier=True
geometry.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
height_socket=geometry.interface.new_socket(name='Tiers',in_out='INPUT',socket_type='NodeSocketInt')
height_socket.default_value=1;height_socket.min_value=1;height_socket.max_value=3
height_socket.description='Full height of this single quarry wall unit, in crib tiers'
layout_socket=geometry.interface.new_socket(name='Wall layout',in_out='INPUT',socket_type='NodeSocketMenu')
layout_socket.description='Direction change between the two runs at the reinforced corner'
nodes=geometry.nodes
def node(kind,label,x,y):
    ob=nodes.new(kind);ob.label=label;ob.location=(x,y)
    return ob
def link(a,b):
    geometry.links.new(a,b)

inputs=node('NodeGroupInput','Wall controls',-800,520)
index=node('FunctionNodeIntegerMath','Tier index',-530,520);index.operation='SUBTRACT'
link(inputs.outputs['Tiers'],index.inputs[0]);index.inputs[1].default_value=1
choose=node('GeometryNodeMenuSwitch','Turn at the pillar',145,240);choose.data_type='GEOMETRY'
choose.enum_items.clear()
names=['Straight','45° corner','90° corner']
for name in names: choose.enum_items.new(name)
link(inputs.outputs['Wall layout'],choose.inputs['Menu'])
for layout,angle in enumerate(turns):
    pick=node('GeometryNodeIndexSwitch',names[layout],-85,340-440*layout)
    pick.data_type='GEOMETRY'
    while len(pick.index_switch_items)<3: pick.index_switch_items.new()
    link(index.outputs[0],pick.inputs['Index'])
    for i in range(3):
        src=node('GeometryNodeCollectionInfo',f'{names[layout]} · {i+1} tiers',-510,300-layout*650-i*210)
        src.inputs['Collection'].default_value=assembly(angle,i+1)
        link(src.outputs['Instances'],pick.inputs[i+1])
    link(pick.outputs[0],choose.inputs[names[layout]])
real=node('GeometryNodeRealizeInstances','One exportable mesh',400,240)
link(choose.outputs[0],real.inputs['Geometry'])
output=node('NodeGroupOutput','Finished wall',650,240)
link(real.outputs[0],output.inputs['Geometry'])
layout_socket.default_value=names[0]
wall=bpy.data.objects.new('Quarry Wall Support G1',bpy.data.meshes.new('Wall placement origin'))
addon=wall.modifiers.new('Quarry wall configuration','NODES');addon.node_group=geometry
wall.asset_mark()
wall.asset_data.description='Stone-filled timber cribbing. Choose 1–3 tiers and a straight, 45° or 90° reinforced corner in the modifier.'
actual=collection('Quarry Wall Support G1 | configurable unit',scene,clean)
actual.objects.link(wall)

def settings(ob,tiers,layout):
    mod=ob.modifiers[0]
    props=mod.properties.inputs
    getattr(props,height_socket.identifier).value=tiers
    setting=getattr(props,layout_socket.identifier)
    setting.value=names[layout]
    ob.update_tag()

settings(wall,1,0)
def stage(name,slug):
    sc=bpy.data.scenes.new(name)
    sc.use_fake_user=True;sc.world=world
    sc.render.engine='CYCLES';sc.cycles.samples=16;sc.cycles.use_denoising=True
    sc.view_settings.look=scene.view_settings.look;sc.view_settings.exposure=-1.0
    sc.render.resolution_x=1440;sc.render.resolution_y=960;sc.render.resolution_percentage=100
    sc.render.filepath='//renders/quarry-wall-support-g1-'+slug+'.png'
    sc.unit_settings.system='METRIC'
    global coll
    coll=collection('Review studio | '+slug,sc)
    box('Quarry fines',(0,0,-.103),(130,130,.20),earth)
    light('Warm daylight',(-8,-10,14),6200,8,(1,.87,.73),(0,0,2.7))
    light('Sky fill',(9,-5,10),3200,7,(.76,.88,1),(0,0,2.5))
    light('Raking light',(-4,9,13),4800,6,(1,.92,.76),(0,0,3))
    return sc

def place(sc,tiers,layout,x=0):
    ob=wall.copy();ob.asset_clear();ob.name=f'{names[layout]} | {tiers} tier'
    sc.collection.objects.link(ob);ob.location.x=x;settings(ob,tiers,layout)
    return ob

steps=stage('03 | One to three tiers','tier-progression')
for level,x in enumerate((-7.1,0,7.1),1): place(steps,level,0,x)
steps.camera=camera('One, two and three tiers',(0,0,2.85),(5,-29,11),23.2)
steps.render.resolution_y=730
render_scenes.append(steps)

for layout,angle in enumerate(turns[1:],1):
    sc=stage(f'0{layout+3} | {angle} degree corner',f'corner-{angle}')
    ob=place(sc,3,layout)
    # View the convex side of the pier with both wings visible.
    heading=math.radians(angle/2)
    normal=V((math.sin(heading),-math.cos(heading)))
    target=(-3.75+3.75*math.cos(2*heading),3.75*math.sin(2*heading),2.10 if angle==90 else 2.75)
    sc.camera=camera(f'{angle} degree return',target,(normal.x*18,normal.y*18,12),16.8 if angle==90 else 16.2)
    render_scenes.append(sc)

# Evaluate all nine settings on the same object in the source scene.
bpy.context.window.scene=scene
for layout in range(3):
    previous=None
    for tiers in range(1,4):
        settings(wall,tiers,layout)
        bpy.context.view_layer.update()
        evaluated=wall.evaluated_get(bpy.context.evaluated_depsgraph_get())
        bounds=list(evaluated.bound_box)
        low=[min(v[a] for v in bounds) for a in range(3)]
        high=[max(v[a] for v in bounds) for a in range(3)]
        assert len(evaluated.data.vertices)>1000, (layout,tiers,'empty output')
        assert abs(low[2])<.001, (layout,tiers,low)
        assert abs(high[2]-(.305+.21+tiers*pitch+(.033 if layout==0 else .12)))<.06, (layout,tiers,high)
        if previous:
            assert abs(high[2]-previous[2]-pitch)<.002, (layout,tiers,'height')
            assert all(abs(high[a]-previous[a])<.002 for a in (0,1)), (layout,tiers,'footprint')
        if layout==0: assert high[0]-low[0]<6.27
        elif layout==1: assert high[1]-low[1]>6
        else: assert high[1]-low[1]>8
        print('Verified',names[layout],tiers,'tiers',low,high,flush=True)
        previous=high
settings(wall,1,0)
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
wall.select_set(True);bpy.context.view_layer.objects.active=wall
