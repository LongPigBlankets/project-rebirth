"""Editable stone/log campfire and five distinct, looping 3D flame frames."""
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
def material(name,color,rough=.95):
    m=bpy.data.materials.new(name); m.use_nodes=True; bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Roughness'].default_value=rough
    return m
rock=material('Campfire_Stone',(.25,.27,.25)); wood=material('Campfire_Wood',(.13,.075,.035))
ash=material('Campfire_Ash',(.055,.048,.040)); flame=material('Campfire_Flame',(1,1,1))
def decorate(ob,tint=1):
    uv=ob.data.uv_layers.new(name='Grain'); attr=ob.data.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
    off=(random.random(),random.random())
    for face in ob.data.polygons:
        axis=max(range(3),key=lambda i:abs(face.normal[i])); axes=[i for i in range(3) if i!=axis]
        for li in face.loop_indices:
            co=ob.data.vertices[ob.data.loops[li].vertex_index].co
            uv.data[li].uv=(co[axes[0]]*1.2+off[0],co[axes[1]]*.5+off[1]); attr.data[li].color=(tint,tint,tint,1)
    return ob
def pebble(K,name,pos,size,sub,mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1)
    ob=bpy.context.object; ob.name=name
    for col in list(ob.users_collection): col.objects.unlink(ob)
    K.col.objects.link(ob); ob.data.materials.append(mat)
    for v in ob.data.vertices:
        v.co.x*=size[0]*(1+random.uniform(-.10,.10)); v.co.y*=size[1]*(1+random.uniform(-.10,.10)); v.co.z*=size[2]
    ob.location=pos; ob.rotation_euler.z=random.uniform(-.3,.3); ob.data.update()
    return decorate(ob,random.uniform(.65,1.10))
def base(lod):
    random.seed(384); col=bpy.data.collections.new('Campfire_'+lod+'_editable'); scene.collection.children.link(col); K=Kit(col)
    decorate(K.cyl('Ash_bed',0,0,.025,.67,.05,ash,segments=24 if lod=='near' else 12),.78)
    for i in range(12):
        angle=i*math.tau/12; x=.77*math.cos(angle); y=.77*math.sin(angle)
        ob=pebble(K,'Fire_ring_stone',(x,y,.13),(.19,.14,.13),2 if lod=='near' else 1,rock)
        ob.rotation_euler.z=angle+math.pi/2
    for i in range(5):
        angle=i*math.pi/2.5+.2; start=Vector((-.46*math.cos(angle),-.46*math.sin(angle),.16+i*.031)); end=Vector((.46*math.cos(angle),.46*math.sin(angle),.21+i*.031))
        ob=K.cyl('Charred_log',0,0,0,.105,(end-start).length,wood,segments=12 if lod=='near' else 8)
        decorate(ob,random.uniform(.46,.78)); ob.location=(start+end)/2; ob.rotation_euler=(end-start).to_track_quat('Z','Y').to_euler()
        if lod!='far':
            for sign in [-1,1]:
                cap=K.cyl('Split_log_end',0,0,0,.099,.01,wood,segments=12 if lod=='near' else 8)
                decorate(cap,.95); cap.location=start if sign<0 else end; cap.rotation_euler=ob.rotation_euler
            for j in range(3 if lod=='near' else 1):
                chip=pebble(K,'Charcoal_chunk',(.36*math.cos(angle+j),.36*math.sin(angle+j),.09),(.065,.085,.05),1,ash)
    if lod=='near':
        for i in range(16):
            t=i*math.tau/16
            pebble(K,'Ash_fragment',(.57*math.cos(t),.57*math.sin(t),.055),(.04,.05,.024),1,ash)
    return col
def flame_frame(frame):
    col=bpy.data.collections.new('Flame_'+str(frame)+'_editable'); scene.collection.children.link(col); K=Kit(col)
    verts=[]; colors=[]; faces=[]; phase=frame*math.tau/5
    def tongue(cx,cy,height,width,seed,inner=False):
        first=len(verts); rings=6; sides=7
        for r in range(rings):
            t=r/(rings-1); profile=[.64,1,.72,.48,.23,.006][r]
            lean=.15*math.sin(phase+seed+t*2.8)*t
            bend=.10*math.cos(phase+seed*1.7+t*3)*t
            shade=(1,.66,.12) if inner else (1,.23+.15*(1-t),.015)
            alpha=(.85 if inner else .56)*[.35,.85,1,.85,.60,.05][r]
            for side in range(sides):
                angle=side*math.tau/sides
                verts.append((cx+lean+width*profile*math.cos(angle),cy+bend+width*profile*math.sin(angle),.23+t*height))
                colors.append((*shade,alpha))
        for r in range(rings-1):
            for j in range(sides):
                k=(j+1)%sides; lo=first+r*sides; hi=lo+sides
                faces.append((lo+j,lo+k,hi+k,hi+j))
    for i in range(5):
        t=i*math.tau/5
        tongue(.22*math.cos(t),.22*math.sin(t),.62+.23*(.5+.5*math.sin(phase+t)),.105,t)
    tongue(0,0,1.02+.14*math.sin(phase),.145,.7)
    for i in range(3):
        t=i*math.tau/3
        tongue(.10*math.cos(t),.10*math.sin(t),.44+.10*math.sin(phase+t),.085,t,True)
    # Ember triangles belong to the same frame/material and turn off with it.
    for i in range(18):
        angle=i*2.4; radius=.12+.32*((i*7)%17)/17; x=radius*math.cos(angle); y=radius*math.sin(angle)
        j=len(verts); z=.14+(i%3)*.038
        verts.extend([(x-.025,y-.035,z),(x+.04,y-.022,z),(x+.018,y+.05,z)])
        glow=.50+.25*math.sin(phase+i)
        colors.extend([(1,.14,.004,glow)]*3); faces.append((j,j+1,j+2))
    mesh=bpy.data.meshes.new('Flame_frame_'+str(frame)); mesh.from_pydata(verts,[],faces); mesh.update()
    ob=K.obj('Editable_tongues_'+str(frame),mesh,flame,smooth=True)
    attr=mesh.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
    for li,loop in enumerate(mesh.loops): attr.data[li].color=colors[loop.vertex_index]
    return col
report={}; cols=[]; runtime=[]
for name,col in [('Campfire_'+lod,base(lod)) for lod in ['near','medium','far']]+[('Flame_frame_'+str(i),flame_frame(i)) for i in range(5)]:
    cols.append(col); bpy.ops.object.select_all(action='DESELECT'); copies=[]
    for source in col.objects:
        ob=source.copy(); ob.data=source.data.copy(); scene.collection.objects.link(ob); ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]
    if len(copies)>1: bpy.ops.object.join()
    ob=bpy.context.object; ob.name=name
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); ob.data.calc_loop_triangles()
    report[name]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)}
    assert all(-1<v.co.x<1 and -1<v.co.y<1 and -.002<=v.co.z<1.5 for v in ob.data.vertices),name
    runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,'campfire.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime: bpy.data.objects.remove(ob,do_unlink=True)
for col in cols:
    if col.name not in ['Campfire_near_editable','Flame_0_editable']: col.hide_render=True; col.hide_viewport=True
# Packed shared textures and emission for the editable Blender review source.
for mat,path in [(rock,'assets/terrain/rock_color.png'),(wood,'assets/buildings/storage/timber_storage_Storage_Timber_Color.png')]:
    image=bpy.data.images.load(os.path.join(a.project,path)); image.pack(); nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage'); tex.image=image
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
nodes=flame.node_tree.nodes; bs=nodes.get('Principled BSDF'); color=nodes.new('ShaderNodeVertexColor'); color.layer_name='Weathering'
flame.node_tree.links.new(color.outputs['Color'],bs.inputs['Base Color']); flame.node_tree.links.new(color.outputs['Color'],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=1
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=True; scene.view_settings.view_transform='AgX'
bpy.ops.object.light_add(type='AREA',location=(-3,-4,5)); key=bpy.context.object; key.data.energy=700; key.data.size=4
key.rotation_euler=(Vector((0,0,.3))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(3,-4,2.7)); scene.camera=bpy.context.object; scene.camera.rotation_euler=(Vector((0,0,.45))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
with open(os.path.join(a.output,'campfire_metrics.json'),'w') as f: json.dump(report,f,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'campfire.blend'))
print('CAMPFIRE_BUILD_COMPLETE',json.dumps(report))
