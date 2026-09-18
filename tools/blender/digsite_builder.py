"""Editable hand-powered digsite station; Blender -Y faces the entrance.
Exports three merged opaque LODs. The excavated terrain stays simulation-owned.
"""
import argparse, json, math, os, random, sys
import bpy
from mathutils import Vector
p=argparse.ArgumentParser(); p.add_argument('--output',required=True); p.add_argument('--project',required=True)
p.add_argument('--kit',default='/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]); os.makedirs(a.output,exist_ok=True)
scope={}
with open(a.kit) as f: exec(compile(f.read(),a.kit,'exec'),scope)
Kit=scope['Kit']; bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
def material(name,color,rough=.9,metallic=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metallic
    return m
wood=material('Digsite_Timber',(.23,.18,.12)); iron=material('Digsite_Iron',(.060,.069,.066),.78,.45)
rope=material('Digsite_Rope',(.28,.235,.16),1)
def decorate(ob,bevel=0,grain=2,tint=None):
    tint=random.uniform(.78,1.08) if tint is None else tint
    mesh=ob.data; uv=mesh.uv_layers.new(name='Grain'); colors=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
    off=(random.random(),random.random())
    for face in mesh.polygons:
        cross=(grain+1)%3
        if abs(face.normal[cross])>.9: cross=(grain+2)%3
        along=grain
        if abs(face.normal[along])>.9: along=next(i for i in range(3) if i!=cross and abs(face.normal[i])<.9)
        for li in face.loop_indices:
            co=mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv=(co[cross]*.8+off[0],co[along]*.32+off[1]); colors.data[li].color=(tint,tint,tint,1)
    if bevel:
        mod=ob.modifiers.new('Worn_edges','BEVEL'); mod.width=bevel; mod.segments=1
        bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob
def box(K,name,pos,size,lod,mat=wood,rot=None,bevel=.006):
    ob=K.box(name,0,0,0,*size,mat); decorate(ob,bevel if lod=='near' else 0,max(range(3),key=lambda i:size[i]))
    ob.location=pos
    if rot: ob.rotation_euler=rot
    return ob
def beam(K,name,start,end,width,lod,mat=wood):
    start,end=Vector(start),Vector(end)
    ob=box(K,name,(start+end)/2,(width,width,(end-start).length),lod,mat)
    ob.rotation_euler=(end-start).to_track_quat('Z','Y').to_euler(); return ob
def cyl(K,name,pos,radius,depth,lod,mat=iron,axis='Z'):
    return decorate(K.cyl(name,*pos,radius,depth,mat,axis=axis,segments=12 if lod=='near' else 8),grain={'X':0,'Y':1,'Z':2}[axis])
def line(K,name,points,radius,lod,mat=rope):
    # Curves are converted once at build time: no runtime curve tessellation.
    curve=bpy.data.curves.new(name,'CURVE'); curve.dimensions='3D'; curve.bevel_depth=radius; curve.bevel_resolution=0; curve.resolution_u=1
    spline=curve.splines.new('POLY'); spline.points.add(len(points)-1)
    for dest,point in zip(spline.points,points): dest.co=(*point,1)
    ob=bpy.data.objects.new(name,curve); K.col.objects.link(ob); curve.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.convert(target='MESH'); ob=bpy.context.object; ob.select_set(False); return decorate(ob)
def build(lod):
    random.seed(1237); col=bpy.data.collections.new('Digsite_'+lod+'_editable'); scene.collection.children.link(col); K=Kit(col)
    B=lambda n,p,s,**kw:box(K,n,p,s,lod,**kw)
    # Two full-length sleepers ground the frame; the centre stays bare earth.
    for x in [-1.13,1.13]:
        B('Ground_runner',(x,.50,.09),(.31,2.15,.18))
        B('Hoist_post',(x,.50,1.47),(.20,.20,2.76))
        for y in [-.37,1.37]: beam(K,'Raking_brace',(x,y,.18),(x,.5,2.04),.105,lod)
        if lod!='far':
            for z in [.35,1.70,2.62]:
                B('Post_iron_strap',(x,.50,z),(.215,.215,.065),mat=iron,bevel=.002)
                cyl(K,'Joint_pin',(x,.375,z),.025,.05,lod,axis='Y')
    B('Crown_beam',(0,.50,2.87),(2.70,.26,.24))
    for side in [-1,1]: beam(K,'Knee_brace',(side*1.13,.50,2.12),(side*.50,.50,2.74),.11,lod)
    # Hand windlass, iron cheeks and crank. Rope leads up and over a sheave.
    cyl(K,'Windlass_axle',(0,.50,1.75),.06,2.62,lod,axis='X')
    cyl(K,'Wooden_drum',(0,.50,1.75),.16,.72,lod,wood,axis='X')
    for x in [-.40,.40]: cyl(K,'Drum_flange',(x,.50,1.75),.215,.07,lod,wood,axis='X')
    for x in [-.08,.08]: B('Pulley_cheek',(x,.24,2.60),(.035,.28,.43),mat=iron)
    cyl(K,'Head_sheave',(0,.24,2.59),.16,.095,lod,axis='X')
    beam(K,'Crank_arm',(1.38,.50,1.75),(1.38,.50,1.40),.065,lod,iron)
    cyl(K,'Crank_grip',(1.53,.50,1.40),.05,.30,lod,wood,axis='X')
    line(K,'Hoisting_rope',[(0,.34,1.75),(0,.08,2.55),(0,.11,2.69),(0,.24,2.75),(0,.37,2.65),(0,.38,2.52),(0,-.18,1.02)],.022,lod)
    if lod!='far':
        for i in range(10 if lod=='near' else 5):
            count=10 if lod=='near' else 5
            x=-.29+i*.58/(count-1)
            line(K,'Drum_rope_wrap',[(x,.50+.17*math.cos(t*math.tau/12),1.75+.17*math.sin(t*math.tau/12)) for t in range(13)],.018,lod)
    # Open slatted lifting bucket on the ground; no decorative resource stock.
    n=12 if lod!='far' else 8
    cyl(K,'Bucket_bottom',(0,-.18,.13),.30,.08,lod,wood)
    for i in range(n):
        t=i*math.tau/n
        B('Bucket_stave',(.29*math.cos(t),-.18+.29*math.sin(t),.36),(.065,.29*math.tau/n*.94,.48),rot=(0,0,t),bevel=.003)
    for z in [.20,.52]:
        line(K,'Bucket_band',[(.33*math.cos(i*math.tau/n),-.18+.33*math.sin(i*math.tau/n),z) for i in range(n+1)],.024,lod,iron)
    line(K,'Bucket_bail',[(-.31,-.18,.51),(-.31,-.18,.78),(0,-.18,1.02),(.31,-.18,.78),(.31,-.18,.51)],.022,lod,iron)
    # Rear tool rack: shovel blades, handles, picks and wooden supports.
    for x in [-.80,.80]: B('Rack_post',(x,1.44,.90),(.075,.075,1.80))
    for z in [.35,1.32]: B('Rack_crossbar',(0,1.44,z),(1.80,.09,.095))
    for i,x in enumerate([-.63,-.22,.22,.63] if lod!='far' else [-.52,.52]):
        beam(K,'Tool_handle',(x,1.33,.35),(x+.06,1.33,1.63),.044,lod)
        if i%2==0:
            blade=B('Shovel_blade',(x,1.33,.25),(.24,.045,.31),mat=iron)
            for v in blade.data.vertices:
                if v.co.z<0: v.co.x*=.66
        else:
            beam(K,'Pick_left',(x-.26,1.33,1.40),(x+.06,1.33,1.53),.058,lod,iron)
            beam(K,'Pick_right',(x+.06,1.33,1.53),(x+.35,1.33,1.41),.048,lod,iron)
    # Single-wheel wooden barrow, empty plank tray and two long handles.
    x,y=1.05,-1.10
    cyl(K,'Barrow_wheel',(x,y-.42,.28),.27,.12,lod,wood,axis='X')
    cyl(K,'Wheel_hub',(x,y-.42,.28),.065,.28,lod,axis='X')
    for side in [-1,1]:
        beam(K,'Barrow_handle',(x+side*.30,y-.54,.33),(x+side*.30,y+.83,.77),.075,lod)
        beam(K,'Barrow_leg',(x+side*.30,y+.28,.055),(x+side*.30,y+.28,.56),.075,lod)
        B('Tray_side',(x+side*.36,y,.74),(.06,.93,.30))
    B('Tray_base',(x,y,.59),(.73,.92,.055))
    for dy in [-.45,.45]: B('Tray_end',(x,y+dy,.74),(.73,.055,.30))
    if lod=='near':
        for i in range(4): B('Tray_floorboard',(x-.27+i*.18,y,.625),(.173,.85,.035),bevel=.002)
    # Sorting tray on trestles, intentionally left empty so it cannot read as
    # deposited goods. Sparse metal mesh is geometry only at close range.
    for dx in [-.30,.30]:
        for dy in [-.26,.26]: beam(K,'Sorting_leg',(-1.12+dx,-1.08+dy,.03),(-1.12+dx*.8,-1.08+dy*.8,.78),.065,lod)
    for dx in [-.43,.43]: B('Sieve_side',(-1.12+dx,-1.08,.82),(.06,.76,.16))
    for dy in [-.35,.35]: B('Sieve_end',(-1.12,-1.08+dy,.82),(.88,.06,.16))
    if lod!='far':
        n=9 if lod=='near' else 4
        for i in range(n):
            B('Sieve_wire',(-1.49+i*.74/(n-1),-1.08,.77),(.009,.67,.009),mat=iron,bevel=0)
            B('Sieve_wire',(-1.12,-1.39+i*.62/(n-1),.77),(.80,.009,.009),mat=iron,bevel=0)
        for i in range(3): B('Spare_shoring_plank',(-1.63+i*.13,.48,.12),(.115,1.65,.11),bevel=.003)
    return col
report={}; cols=[]; runtime=[]
for lod in ['near','medium','far']:
    col=build(lod); cols.append(col); bpy.ops.object.select_all(action='DESELECT'); copies=[]
    for source in col.objects:
        ob=source.copy(); ob.data=source.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object; ob.name='Digsite_'+lod
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
    report[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials),'parts':len(col.objects)}
    assert report[lod]['triangles']<{'near':20000,'medium':6000,'far':3000}[lod],report[lod]
    assert all(-2<v.co.x<2 and -2<v.co.y<2 and -.001<=v.co.z<4 for v in ob.data.vertices)
    runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,'rudimentary_digsite.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
# Shared storage timber is bound at runtime; pack it for editing in Blender.
nodes=wood.node_tree.nodes; links=wood.node_tree.links; bs=nodes.get('Principled BSDF')
for suffix in ['Color','Roughness','Normal']:
    path=os.path.join(a.project,'assets/buildings/storage/timber_storage_Storage_Timber_'+suffix+'.png')
    img=bpy.data.images.load(path); img.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'; img.pack()
    tex=nodes.new('ShaderNodeTexImage'); tex.image=img
    if suffix=='Normal':
        nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.4
        links.new(tex.outputs['Color'],nm.inputs['Color']); links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    elif suffix=='Color':
        vc=nodes.new('ShaderNodeVertexColor'); vc.layer_name='Weathering'
        mix=nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1
        links.new(tex.outputs['Color'],mix.inputs[1]); links.new(vc.outputs['Color'],mix.inputs[2])
        tint=nodes.new('ShaderNodeMixRGB'); tint.blend_type='MULTIPLY'; tint.inputs[0].default_value=1; tint.inputs[2].default_value=(.76,.735,.70,1)
        links.new(mix.outputs[0],tint.inputs[1]); links.new(tint.outputs[0],bs.inputs['Base Color'])
    else: links.new(tex.outputs['Color'],bs.inputs['Roughness'])
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=True; scene.view_settings.view_transform='AgX'
scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.40,.48,1); scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='AREA',location=(-4,-6,8)); key=bpy.context.object; key.data.energy=1400; key.data.size=5
key.rotation_euler=(Vector((0,0,1.5))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(6,-8,5)); scene.camera=bpy.context.object; scene.camera.rotation_euler=(Vector((0,0,1.2))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
with open(os.path.join(a.output,'digsite_metrics.json'),'w') as f: json.dump(report,f,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'rudimentary_digsite.blend'))
print('DIGSITE_BUILD_COMPLETE',json.dumps(report))
