"""Reproducible real-time tent asset. Run with Blender --background --factory-startup.
Uses the owner's building skill's Kit primitives; no edits to its shared asset scene.
Blender Z up / entrance -Y exports to Godot Y up / entrance +Z.
"""
import argparse
import json
import math
import os
import sys
import bpy
import numpy as np
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True)
parser.add_argument('--kit', default='/Users/crisu/Price of Everything/blender-assets/sprite_kit.py')
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
OUT = os.path.abspath(args.output)
os.makedirs(OUT, exist_ok=True)
kit_scope = {}
with open(args.kit) as source:
    exec(compile(source.read(), args.kit, 'exec'), kit_scope)
Kit = kit_scope['Kit']
PI = math.pi

# Only this fresh background process's default scene is cleared.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 1500
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
scene.render.film_transparent = False
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.30, 0.36, 0.43, 1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.45

def image(name, pixels, noncolor=False):
    h, w = pixels.shape[:2]
    im = bpy.data.images.new(name, width=w, height=h, alpha=False)
    im.colorspace_settings.name = 'Non-Color' if noncolor else 'sRGB'
    rgba = np.ones((h,w,4), dtype=np.float32)
    rgba[:,:,:3] = pixels
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = os.path.join(OUT, name + '.png')
    im.file_format = 'PNG'
    im.save()
    return im

# Periodic woven-polyethylene microrelief, weathering and variable roughness.
# All high-frequency information lives in mipmapped textures, not extra polygons.
n = 1024
y, x = np.mgrid[0:n,0:n].astype(np.float32) / n
warp = np.sin(2*PI*x*128)
weft = np.sin(2*PI*y*128)
grain = 0.5 + 0.26*warp + 0.24*weft
# Seeded periodic spectral noise avoids diagonal/checkerboard weathering bands.
freq = np.fft.fftfreq(n)*n
radius2 = freq[:,None]**2 + freq[None,:]**2
spectrum = np.exp(-radius2/36.0) - np.exp(-radius2/2.0)
cloud = np.fft.ifft2(np.fft.fft2(np.random.default_rng(71).standard_normal((n,n)))*spectrum).real
cloud = np.clip(cloud/(3*cloud.std()),-1,1).astype(np.float32)
creases = np.power(np.maximum(0,1-np.abs(cloud)*3),12)
height = 0.0007*grain + 0.0007*cloud + 0.001*creases
dx = (np.roll(height,-1,1)-np.roll(height,1,1))*n/2
dy = (np.roll(height,-1,0)-np.roll(height,1,0))*n/2
normal = np.stack([-dx*0.7,-dy*0.7,np.ones_like(x)],axis=-1)
normal /= np.linalg.norm(normal,axis=-1,keepdims=True)
normal = image('tent_plastic_normal',normal*0.5+0.5,True)
rough = np.clip(0.75 + 0.06*cloud + 0.045*grain - 0.075*creases,0.58,0.9)
rough = image('tent_plastic_roughness',np.repeat(rough[:,:,None],3,axis=2),True)
color = np.array([0.34,0.35,0.245],np.float32)[None,None,:]*(1+cloud[:,:,None]*0.035+grain[:,:,None]*0.008)
color = image('tent_plastic_color',color)

def material(name, rgb, roughness=0.75, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb,1)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*rgb,1)
    p.inputs['Roughness'].default_value = roughness
    p.inputs['Metallic'].default_value = metallic
    return mat

fabric = material('Tent_Plastic',(0.36,0.37,0.25))
nodes, links = fabric.node_tree.nodes, fabric.node_tree.links
p = nodes.get('Principled BSDF')
p.inputs['Specular IOR Level'].default_value = 0.34
for img, socket in [(color,'Base Color'),(rough,'Roughness')]:
    node = nodes.new('ShaderNodeTexImage'); node.image=img
    links.new(node.outputs['Color'],p.inputs[socket])
node=nodes.new('ShaderNodeTexImage'); node.image=normal
bump=nodes.new('ShaderNodeNormalMap'); bump.inputs['Strength'].default_value=0.36
links.new(node.outputs['Color'],bump.inputs['Color']); links.new(bump.outputs['Normal'],p.inputs['Normal'])
trim=material('Tent_Reinforcement',(0.19,0.205,0.12),0.82)
thread=material('Tent_Stitching',(0.46,0.43,0.30),0.9)
wood=material('Tent_Poles',(0.19,0.115,0.060),0.73)
rope=material('Tent_Rope',(0.33,0.28,0.175),0.95)
metal=material('Tent_Hardware',(0.23,0.25,0.24),0.48,0.75)
floor=material('Tent_Groundsheet',(0.065,0.075,0.063),0.9)
bed=material('Tent_Bedroll',(0.20,0.235,0.18),0.98)

def roof(u,v,side):
    yy=-2.78+5.56*v
    ridge=4.16-0.40*math.sin(PI*v)
    z=ridge*(1-u)+1.78*u-0.20*math.sin(PI*u)
    z-=0.10*math.sin(PI*v)*u
    z+=0.026*math.sin(8*PI*u+math.sin(4*PI*v))*math.sin(PI*u)*math.sin(PI*v)
    return (side*4.65*u,yy,z)

def mesh_grid(K,name,nu,nv,fn,mat,uvscale=(1,1),reverse=False):
    verts=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    faces=[]
    for j in range(nv):
        for i in range(nu):
            a=j*(nu+1)+i
            face=(a,a+1,a+nu+2,a+nu+1)
            faces.append(tuple(reversed(face)) if reverse else face)
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    uv=mesh.uv_layers.new(name='UVMap')
    for poly in mesh.polygons:
        for loop in poly.loop_indices:
            idx=mesh.loops[loop].vertex_index
            uv.data[loop].uv=((idx%(nu+1))/nu*uvscale[0],(idx//(nu+1))/nv*uvscale[1])
    ob=K.obj(name,mesh,mat,smooth=True)
    return ob

def tubes(K,name,paths,radius,mat,sides=5):
    verts=[]; faces=[]
    for path in paths:
        points=[Vector(p) for p in path]
        offset=len(verts)
        for i,point in enumerate(points):
            tangent=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
            axis=tangent.cross(Vector((0,0,1)))
            if axis.length<0.01: axis=tangent.cross(Vector((1,0,0)))
            axis.normalize(); second=tangent.cross(axis).normalized()
            for k in range(sides):
                verts.append(point+radius*(axis*math.cos(k*2*PI/sides)+second*math.sin(k*2*PI/sides)))
        for i in range(len(points)-1):
            for k in range(sides):
                a=offset+i*sides+k; b=offset+i*sides+(k+1)%sides
                faces.append((a,b,b+sides,a+sides))
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(verts,[],faces); mesh.update()
    return K.obj(name,mesh,mat,smooth=True)

def build(lod):
    col=bpy.data.collections.new('TENT_'+lod.upper()); scene.collection.children.link(col)
    K=Kit(col)
    nu,nv={'near':(30,40),'medium':(14,20),'far':(6,10)}[lod]
    seams=[]; stitches=[]
    for side in [-1,1]:
        mesh_grid(K,'Slacking_roof_'+str(side),nu,nv,lambda u,v: roof(u,v,side),fabric,(4.7,5.6),side<0)
        # Side walls have anchored ends and slightly bowed, wrinkled fabric.
        def wall(u,v):
            yy=-2.72+5.44*u
            z=0.11+v*(1.67-0.10*math.sin(PI*u))
            xx=side*(4.59-0.095*math.sin(PI*u)*math.sin(PI*v)+0.022*math.sin(u*PI*20)*math.sin(PI*v))
            return (xx,yy,z)
        mesh_grid(K,'Side_wall_'+str(side),nv,max(3,nu//3),wall,fabric,(5.5,1.7),side<0)
        for v in [0,0.25,0.5,0.75,1]:
            seam=[tuple(Vector(roof(i/nu,v,side))+Vector((0,0,0.013))) for i in range(nu+1)]
            seams.append(seam)
            if lod=='near':
                for du in [-0.018,0.018]:
                    for i in range(55):
                        stitches.append([tuple(Vector(roof((i+0.15)/55,v,side))+Vector((0,du,0.032))),tuple(Vector(roof((i+0.60)/55,v,side))+Vector((0,du,0.032)))])
        seams.append([roof(1,i/nv,side) for i in range(nv+1)])
    seams.append([roof(0,i/nv,1) for i in range(nv+1)])
    # Rear wall, and a genuinely cut-open front (not a black rectangle).
    for rear in [True,False]:
        yy=2.72 if rear else -2.72
        def gable(u,v):
            xx=-4.59+9.18*u
            top=4.12-(4.12-1.76)*abs(xx)/4.59
            return (xx,yy,0.11+(top-0.11)*v)
        if rear:
            mesh_grid(K,'Rear_gable',nu,max(4,nu//3),gable,fabric,(9.2,4),True)
        else:
            for side in [-1,1]:
                def front(u,v):
                    xx=side*(1.12+3.47*u)
                    top=4.12-2.36*abs(xx)/4.59
                    zz=0.11+(top-0.11)*v
                    return (xx,yy+0.016*math.sin(u*9.3)*math.sin(v*PI),zz)
                mesh_grid(K,'Front_panel_'+str(side),max(5,nu//2),max(5,nu//2),front,fabric,(3.5,3),side<0)
            mesh_grid(K,'Entry_lintel',max(4,nu//2),3,lambda u,v: (-1.12+2.24*u,yy,2.45+(4.12-2.36*abs(-1.12+2.24*u)/4.59-2.45)*v),fabric,(2.2,1.6))
            # Bunched front flaps pull away from the central route.
            for side in [-1,1]:
                def flap(u,v):
                    return (side*(1.14+0.38*u+0.13*math.sin(PI*v)),yy-0.08-0.06*math.sin(u*6*PI)-0.06*math.sin(v*PI),0.18+2.30*v)
                mesh_grid(K,'Tied_back_flap_'+str(side),max(5,nu//2),max(5,nu//2),flap,fabric,(0.6,2.3),side<0)
                K.box('Flap_tie',side*1.43,-2.90,1.20,0.48,0.025,0.09,trim)
            seams.append([(-1.11,-2.80,0.13),(-1.11,-2.80,2.45),(1.11,-2.80,2.45),(1.11,-2.80,0.13)])
    # Poles inside both gables support the ridge; their forked front frame leaves the doorway clear.
    for yy in [-2.63,2.63]:
        for xx in [-1.04,1.04]:
            K.dircyl('Entry_upright',(xx,yy,0.08),(xx,yy,2.53),0.065,wood,segments=12 if lod=='near' else 8)
            K.dircyl('Ridge_brace',(xx,yy,2.50),(0,yy,4.04),0.055,wood,segments=10 if lod!='far' else 6)
        K.dircyl('Door_header',(-1.10,yy,2.50),(1.10,yy,2.50),0.055,wood,segments=10 if lod=='near' else 6)
    K.dircyl('Ridge_rope',(0,-2.75,4.13),(0,2.75,4.13),0.026,rope,segments=6)
    # A tensioned rope sags with the roof, rather than cutting through it.
    for ob in list(col.objects):
        if ob.name.startswith('Ridge_rope'): bpy.data.objects.remove(ob,do_unlink=True)
    tubes(K,'Ridge_support',[[tuple(Vector(roof(0,i/nv,1))-Vector((0,0,0.035))) for i in range(nv+1)]],0.026,rope)
    guy_paths=[]
    for side in [-1,1]:
        for v in [0,0.5,1]:
            point=Vector(roof(1,v,side)); point.z-=0.04
            anchor=Vector((side*5.68,(-3.60 if v==0 else 3.60 if v==1 else 0),0.10))
            guy_paths.append([point.lerp(anchor,i/8)-Vector((0,0,0.025*math.sin(PI*i/8))) for i in range(9)])
            K.dircyl('Ground_peg',anchor+Vector((0,0,-0.03)),anchor+Vector((-side*0.11,0,0.22)),0.03,metal,segments=6)
            if lod!='far':
                K.box('Tensioner',*(point.lerp(anchor,0.67)),0.12,0.035,0.04,wood)
    tubes(K,'Guy_ropes',guy_paths,0.018,rope,sides=5 if lod=='near' else 4)
    tubes(K,'Welded_panel_seams',seams,0.018 if lod!='far' else 0.022,trim,sides=5 if lod=='near' else 4)
    if stitches: tubes(K,'Double_stitching',stitches,0.005,thread,sides=4)
    K.box('Groundsheet',0,0,0.065,9.17,5.40,0.035,floor)
    # Enough interior detail to avoid an empty black hole through the doorway.
    if lod!='far':
        for xx in [-3.25,3.25]:
            for yy in [-1.6,0,1.6]:
                K.box('Sleeping_mat',xx,yy,0.12,1.8,0.8,0.09,bed)
                K.dircyl('Rolled_blanket',(xx-0.65,yy+0.24,0.27),(xx+0.65,yy+0.24,0.27),0.14,bed,segments=10 if lod=='near' else 6)
    print('VALIDATE',lod,K.validate(ground=0.0))
    return col

def export(col,lod):
    # Join copies for a tiny runtime object count; source parts remain independently editable.
    bpy.ops.object.select_all(action='DESELECT')
    copies=[]
    for original in col.objects:
        copy=original.copy(); copy.data=original.data.copy(); scene.collection.objects.link(copy)
        copy.select_set(True); copies.append(copy)
    bpy.context.view_layer.objects.active=copies[0]
    bpy.ops.object.join()
    merged=bpy.context.object; merged.name='Tent_'+lod
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    merged.data.calc_loop_triangles()
    tris=len(merged.data.loop_triangles)
    bounds=[list(min(v.co[i] for v in merged.data.vertices) for i in range(3)),list(max(v.co[i] for v in merged.data.vertices) for i in range(3))]
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'tent_'+lod+'.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False)
    return {'triangles':tris,'bounds_blender':bounds,'source_parts':len(col.objects)}

report={}
collections=[]
for lod in ['near','medium','far']:
    col=build(lod); collections.append(col); report[lod]=export(col,lod)
# One runtime file shares materials and embedded images across all three LODs.
bpy.ops.object.select_all(action='DESELECT')
runtime_meshes=[bpy.data.objects['Tent_'+lod] for lod in ['near','medium','far']]
for ob in runtime_meshes: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime_meshes[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'communal_tent.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False)
for ob in runtime_meshes: bpy.data.objects.remove(ob,do_unlink=True)
for col in collections[1:]: col.hide_render=True; col.hide_viewport=True

# Neutral photographic review rig; deliberately not the skill's sprite/ink rig.
ground=material('Review_ground',(0.12,0.14,0.11),0.95)
bpy.ops.mesh.primitive_plane_add(size=200)
bpy.context.object.name='Review_Ground'; bpy.context.object.data.materials.append(ground)
bpy.ops.object.light_add(type='AREA',location=(-5,-8,12))
key=bpy.context.object; key.name='Review_Key'; key.data.energy=2200; key.data.shape='DISK'; key.data.size=7
key.rotation_euler=(Vector((0,0,1.5))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='SUN',location=(0,0,10))
bpy.context.object.data.energy=1.5; bpy.context.object.rotation_euler=(0.6,-0.4,-0.6)
bpy.ops.object.camera_add(location=(12,-15,10))
camera=bpy.context.object; camera.name='Review_Camera'; scene.camera=camera
camera.data.lens=48
camera.rotation_euler=(Vector((0,0,1.6))-camera.location).to_track_quat('-Z','Y').to_euler()
with open(os.path.join(OUT,'tent_metrics.json'),'w') as output: json.dump(report,output,indent=2)
for img in [color,rough,normal]: img.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'communal_tent.blend'))
for name,location,target,lens in [('overview',(12,-15,10),(0,0,1.6),48),('entry',(4,-9,3.8),(0,-2,1.8),52),('roof',(7,-7,7),(1.5,-0.8,2.8),58)]:
    if os.path.exists(os.path.join(OUT,'STOP')): break
    camera.location=location; camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.lens=lens
    scene.render.filepath=os.path.join(OUT,'review_'+name+'.png')
    bpy.ops.render.render(write_still=True)
print('TENT_BUILD_COMPLETE',json.dumps(report))
