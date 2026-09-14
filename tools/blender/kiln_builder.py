"""Small updraft brick kiln. Editable masonry, merged near/medium/far GLBs.
Blender -Y is the stoking face; glTF converts this to Godot +Z.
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
def material(name,color,rough=.95,metallic=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metallic
    return m
brick=material('Kiln_Brick',(.23,.115,.065)); iron=material('Kiln_Iron',(.045,.052,.057),.8,.5)
soot=material('Kiln_Soot',(.026,.020,.015),1); wood=material('Kiln_Firewood',(.105,.065,.030),1)
def decorate(ob,tint=1,bevel=0):
    mesh=ob.data; uv=mesh.uv_layers.new(name='Masonry'); attr=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
    off=(random.random(),random.random())
    for face in mesh.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i])); axes=[i for i in range(3) if i!=axis]
        for li in face.loop_indices:
            co=mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv=(co[axes[0]]*.8+off[0],co[axes[1]]*.8+off[1]); attr.data[li].color=(tint,tint,tint,1)
    if bevel:
        mod=ob.modifiers.new('Worn_edges','BEVEL'); mod.width=bevel; mod.segments=1
        bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=mod.name)
    return ob
def box(K,name,pos,size,lod,mat=brick,tint=None,bevel=.007):
    return decorate(K.box(name,*pos,*size,mat),random.uniform(.73,1.12) if tint is None else tint,bevel if lod=='near' else 0)
def wedge(K,name,r0,r1,top0,top1,z0,z1,start,end,lod,mat=brick,tint=1):
    # Annular trapezoid, radially tapered between courses. Outward winding.
    verts=[]
    for z,inner,outer in [(z0,r0,r1),(z1,top0,top1)]:
        for r in [inner,outer]:
            for angle in [start,end]: verts.append((r*math.cos(angle),r*math.sin(angle),z))
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    return decorate(K.obj(name,mesh,mat),tint,.003 if lod=='near' else 0)
def arch(K,start,end,lod):
    verts=[]
    for y in [-2.27,-1.48]:
        for r in [.50,.70]:
            for angle in [start,end]: verts.append((r*math.cos(angle),y,.50+r*math.sin(angle)))
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    mesh=bpy.data.meshes.new('Firebox_arch'); mesh.from_pydata(verts,[],[f[::-1] for f in faces]); mesh.update()
    return decorate(K.obj('Firebox_arch',mesh,brick),random.uniform(.65,.90),.004 if lod=='near' else 0)
def build(lod):
    random.seed(611); col=bpy.data.collections.new('Kiln_'+lod+'_editable'); scene.collection.children.link(col); K=Kit(col)
    B=lambda name,pos,size,**kw:box(K,name,pos,size,lod,**kw)
    segments={'near':32,'medium':20,'far':12}[lod]
    decorate(K.cyl('Masonry_plinth',0,0,.13,2.04,.26,brick,segments=segments,smooth=False),.59)
    # Twelve solid running-bond wall courses. Lower stoke opening is genuinely
    # absent from the shell, rather than a black rectangle on a closed wall.
    courses=12 if lod=='near' else 8 if lod=='medium' else 5
    for row in range(courses):
        z0=.26+row*2.04/courses; z1=.26+(row+1)*2.04/courses
        r0=1.87-(z0-.26)*.09; r1=1.87-(z1-.26)*.09
        shift=.5 if row%2 and lod!='far' else 0
        for i in range(segments):
            start=-math.pi/2+(i-segments/2-shift)*math.tau/segments
            end=start+math.tau/segments
            # Trim intersecting bricks to straight tunnel jambs. Omitting whole
            # wedges leaves sawtooth gaps beside the narrower stoking arch.
            intervals=[(start,end)]
            if z0<1.12:
                left=-math.pi/2-.36; right=-math.pi/2+.36
                intervals=[(start,min(end,left)),(max(start,right),end)]
            gap=.003 if lod!='far' else 0
            for lo,hi in intervals:
                if hi-lo>2*gap:
                    wedge(K,'Wall_brick',r0-.27,r0,r1-.27,r1,z0+.006,z1-.006,lo+gap,hi-gap,lod,tint=random.uniform(.73,1.10))
    # Corbelled crown tapers to a central updraft chimney (distinct from oven).
    profile=[(2.30,1.69),(2.46,1.57),(2.62,1.38),(2.78,1.12),(2.94,.80),(3.06,.39)]
    for row in range(len(profile)-1):
        z0,r0=profile[row]; z1,r1=profile[row+1]
        for i in range(segments):
            gap=.003 if lod!='far' else 0
            start=i*math.tau/segments; end=(i+1)*math.tau/segments
            wedge(K,'Crown_brick',max(.15,r0-.20),r0,max(.15,r1-.20),r1,z0+.004,z1-.004,start+gap,end-gap,lod,tint=random.uniform(.72,1.08))
    # Hollow chimney throat with terracotta lip and a simple metal rain cap.
    for row in range(4 if lod!='far' else 1):
        count=4 if lod!='far' else 1
        z0=3.04+row*.64/count; z1=3.04+(row+1)*.64/count
        for i in range(12 if lod!='far' else 8):
            n=12 if lod!='far' else 8
            wedge(K,'Chimney_brick',.23,.39,.23,.39,z0+.004,z1-.004,i*math.tau/n,(i+1)*math.tau/n,lod,tint=.79)
    for x in [-.30,.30]: B('Cap_support',(x,0,3.76),(.035,.035,.23),mat=iron,bevel=0)
    B('Chimney_cap',(0,0,3.92),(.97,.90,.06),mat=iron)
    # Arched stoking tunnel, ash shelf and recessed iron grate.
    for side in [-1,1]: B('Firebox_jamb',(side*.60,-1.87,.38),(.22,.81,.25),tint=.69)
    for i in range(11 if lod=='near' else 7):
        n=11 if lod=='near' else 7
        arch(K,i*math.pi/n+.004,(i+1)*math.pi/n-.004,lod)
    B('Ash_apron',(0,-2.22,.24),(1.65,.71,.14),tint=.55)
    B('Dark_firebed',(0,-1.48,.35),(.95,1.20,.08),mat=soot)
    for i in range(7 if lod!='far' else 3):
        n=7 if lod!='far' else 3
        B('Stoking_grate',(-.39+i*.78/(n-1),-1.83,.45),(.035,.70,.035),mat=iron,bevel=0)
    # Sealed loading plug above the firing mouth, held with simple iron straps.
    B('Loading_plug',(0,-1.68,1.70),(1.12,.18,.88),tint=.54)
    if lod!='far':
        for row in range(4):
            for i in range(3): B('Loading_plug_brick',(-.37+i*.37,-1.79,1.38+row*.215),(.34,.055,.19),tint=.72,bevel=.003)
    for x in [-.49,.49]: B('Loading_frame',(x,-1.84,1.71),(.065,.04,1.02),mat=iron)
    for z in [1.29,2.13]: B('Plug_strap',(0,-1.84,z),(1.20,.045,.065),mat=iron)
    B('Plug_handle',(0,-1.94,1.76),(.28,.065,.065),mat=iron)
    if lod!='far':
        # Small inspection bung and masonry repair patches.
        B('Inspection_bung',(1.72,-.42,1.50),(.13,.25,.20),mat=iron)
        for i in range(6): B('Unfired_brick',(2.27+(i%2)*.28,.22+(i//2)*.28,.34),(.25,.24,.16),tint=1.12)
    for i in range(4 if lod!='far' else 2):
        decorate(K.cyl('Fuel_log',2.20+(i%2)*.28,.94,.35+(i//2)*.23,.13,1.12,wood,axis='Y',segments=8 if lod=='near' else 6),.86)
    if lod!='far':
        decorate(K.cyl('Poker_shaft',1.85,-1.24,1.00,.027,1.48,iron,segments=8),.92)
        B('Poker_hook',(1.92,-1.24,.28),(.18,.04,.05),mat=iron)
    return col
report={}; cols=[]; runtime=[]
for lod in ['near','medium','far']:
    col=build(lod); cols.append(col); bpy.ops.object.select_all(action='DESELECT'); copies=[]
    for source in col.objects:
        ob=source.copy(); ob.data=source.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]; bpy.ops.object.join(); ob=bpy.context.object; ob.name='Kiln_'+lod
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
    report[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials),'parts':len(col.objects)}
    assert report[lod]['triangles']<{'near':35000,'medium':8000,'far':3000}[lod],report[lod]
    assert all(-3<v.co.x<3 and -3<v.co.y<3 and -.001<=v.co.z<4 for v in ob.data.vertices)
    runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,'rudimentary_kiln.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
# Packed source textures; Godot binds the existing oven texture set at runtime.
nodes=brick.node_tree.nodes; links=brick.node_tree.links; bs=nodes.get('Principled BSDF')
for suffix in ['Color','Roughness','Normal']:
    path=os.path.join(a.project,'assets/buildings/oven/brick_oven_Oven_Clay_'+suffix+'.png')
    img=bpy.data.images.load(path); img.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'; img.pack()
    tex=nodes.new('ShaderNodeTexImage'); tex.image=img
    if suffix=='Normal':
        nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=.30
        links.new(tex.outputs['Color'],nm.inputs['Color']); links.new(nm.outputs['Normal'],bs.inputs['Normal'])
    else: links.new(tex.outputs['Color'],bs.inputs['Base Color' if suffix=='Color' else 'Roughness'])
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=True; scene.view_settings.view_transform='AgX'
scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.40,.48,1); scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='AREA',location=(-4,-6,8)); key=bpy.context.object; key.data.energy=1400; key.data.size=5
key.rotation_euler=(Vector((0,0,1.5))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(7,-10,6)); scene.camera=bpy.context.object; scene.camera.rotation_euler=(Vector((0,0,1.6))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
with open(os.path.join(a.output,'kiln_metrics.json'),'w') as f: json.dump(report,f,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'rudimentary_kiln.blend'))
print('KILN_BUILD_COMPLETE',json.dumps(report))
