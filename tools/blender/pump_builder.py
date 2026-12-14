"""All-wood hand water pump, calibrated to the game's 1.84m settler rig.
Blender -Y is the collection face; Godot converts it to +Z.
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
wood=material('Pump_Timber',(.23,.18,.12)); painted=material('Pump_Painted_Timber',(.43,.62,.68),.95)
water=material('Pump_Residual_Water',(.055,.14,.135),.24,0)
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
def cyl(K,name,pos,radius,depth,lod,mat=wood,axis='Z'):
    return decorate(K.cyl(name,*pos,radius,depth,mat,axis=axis,segments={'near':20,'medium':12,'far':8}[lod],smooth=lod!='far'),grain={'X':0,'Y':1,'Z':2}[axis])
def build(lod):
    random.seed(4081); col=bpy.data.collections.new('Pump_'+lod+'_editable'); scene.collection.children.link(col); K=Kit(col)
    B=lambda n,p,s,**kw:box(K,n,p,s,lod,**kw)
    # All supports and fasteners are timber: no metal castings or brick plinth.
    for x in [-1.25,1.25]: B('Ground_sleeper',(x,0,.075),(.22,3.28,.15))
    count={'near':14,'medium':4,'far':1}[lod]
    for i in range(count): B('Apron_board',(0,-1.6+(i+.5)*3.2/count,.19),(3.2,3.2/count-.014,.08),bevel=.003)
    B('Front_step',(0,-1.73,.07),(1.2,.34,.14))
    # Board-built square piston casing and mortised timber support frame.
    for x in [-.73,.73]:
        B('Frame_post',(x,.43,.86),(.14,.19,1.26),mat=painted)
        beam(K,'Knee_brace',(x,.43,.65),(x*.42,.43,1.28),.095,lod,painted)
    B('Casing_base',(0,.35,.34),(.82,.76,.22),mat=wood)
    for x in [-.26,.26]: B('Casing_side',(x,.35,.85),(.07,.57,1.02),mat=painted)
    for y in [.085,.615]:
        count=4 if lod!='far' else 1
        for i in range(count): B('Casing_face',(-.245+(i+.5)*.49/count,y,.85),(.49/count-.005,.065,1.02),mat=painted)
    for z in [.43,1.22]:
        for y in [.03,.67]: B('Wooden_cleat',(0,y,z),(.67,.075,.09))
    B('Head_cap',(0,.35,1.40),(.68,.73,.10),mat=painted)
    B('Piston_rod',(0,.35,1.51),(.055,.055,.15))
    B('Pivot_crossbeam',(0,.61,1.43),(1.72,.16,.14),mat=painted)
    # Two timber levers. Grips are 1.08m above ground, 0.85m over the deck.
    # Diameter 65mm vs a settler's 180mm-wide stylised hand; 440mm grip width.
    for x in [-.73,.73]:
        beam(K,'Lever',(x,.33,1.54),(x,1.80,1.08),.075,lod,painted)
        cyl(K,'Wood_pivot_pin',(x,.60,1.45),.042,.21,lod,wood,axis='X')
        cyl(K,'Hand_grip',(x,1.80,1.08),.0325,.44,lod,wood,axis='X')
    B('Piston_link',(0,.34,1.54),(1.50,.085,.075))
    # Open board-built chute: grain, side cheeks and a worn bare-wood lip.
    B('Spout_floor',(0,-.32,1.12),(.30,.94,.06),mat=painted,rot=(.10,0,0))
    for x in [-.155,.155]: B('Spout_cheek',(x,-.32,1.22),(.055,.94,.18),mat=painted,rot=(.10,0,0))
    B('Spout_lip',(0,-.78,1.07),(.35,.07,.055))
    # Low wooden collecting trough, open at the top; no metal liner or taps.
    for x in [-.51,.51]: B('Trough_foot',(x,-.91,.31),(.13,1.18,.16))
    B('Trough_bottom',(0,-.91,.43),(1.16,1.11,.10))
    for x in [-.57,.57]:
        for row in range(2 if lod!='far' else 1):
            count=2 if lod!='far' else 1
            B('Trough_side',(x,-.91,.48+(row+.5)*.30/count),(.075,1.16,.30/count-.006),mat=painted)
    for y in [-1.46,-.36]: B('Trough_end',(0,y,.63),(1.16,.075,.30),mat=painted)
    B('Residual_water',(0,-.91,.55),(1.06,1.02,.008),mat=water,bevel=0)
    for x in [-.53,.53]:
        for y in [-1.48,-.34]: B('Trough_corner_tenon',(x,y,.63),(.10,.10,.33))
    # A lift-out wooden bung replaces the small metal tap.
    cyl(K,'Drain_bung',(.635,-.91,.56),.035,.13,lod,wood,axis='X')
    B('Bung_grip',(.70,-.91,.56),(.035,.16,.055))
    if lod!='far':
        for x in [-.73,.73]:
            for z in [.45,1.30]: cyl(K,'Frame_dowel',(x,.32,z),.023,.06,lod,wood,axis='Y')
        for y in [.03,.67]:
            for z in [.43,1.22]:
                for x in [-.19,.19]: cyl(K,'Casing_peg',(x,y,z),.017,.10,lod,wood,axis='Y')
        # Small dry maintenance box, joined with wooden pegs/sliding catches.
        B('Service_box',(1.15,.12,.40),(.60,.72,.34))
        B('Service_lid',(1.15,.12,.59),(.66,.78,.06),mat=painted)
        B('Wooden_catch',(1.15,-.29,.48),(.14,.055,.09))
    return col
report={}; cols=[]; runtime=[]
# Keep the existing lever and rod geometry in pivot-local groups across all LODs.
pivots = {}
for name, position in [('LeverAssembly', (0, .60, 1.45)), ('Piston', (0, .35, 1.51))]:
    pivot = bpy.data.objects.new(name, None)
    scene.collection.objects.link(pivot)
    pivot.location = position
    pivots[name] = pivot
    runtime.append(pivot)

for lod in ['near', 'medium', 'far']:
    col = build(lod)
    cols.append(col)
    groups = {'Pump': [], 'LeverAssembly': [], 'Piston': []}
    for source in col.objects:
        part = source.name.split('.')[0]
        group = 'Pump'
        if part in ('Lever', 'Hand_grip', 'Piston_link'):
            group = 'LeverAssembly'
        elif part == 'Piston_rod':
            group = 'Piston'
        ob = source.copy()
        ob.data = source.data.copy()
        scene.collection.objects.link(ob)
        groups[group].append(ob)
    triangles = 0
    for name, pieces in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for ob in pieces:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = pieces[0]
        bpy.ops.object.join()
        ob = bpy.context.object
        ob.name = name + '_' + lod
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        ob.data.calc_loop_triangles()
        triangles += len(ob.data.loop_triangles)
        assert all(-2 < v.co.x < 2 and -2 < v.co.y < 2 and -.001 <= v.co.z < 4 for v in ob.data.vertices)
        if name in pivots:
            for v in ob.data.vertices:
                v.co -= pivots[name].location
            ob.parent = pivots[name]
        runtime.append(ob)
    report[lod] = {'triangles': triangles, 'surfaces': 3, 'parts': len(col.objects)}
    assert triangles < {'near':15000, 'medium':5000, 'far':2000}[lod], report[lod]
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime: ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(a.output,'hand_water_pump.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
# Pack shared timber maps for source editing. Runtime paint shader preserves
# pale blue paint while showing grain; it does not tint brown wood blue.
for mat,prefix,tint,strength in [(wood,'storage/timber_storage_Storage_Timber',(.76,.735,.70),.4),(painted,'storage/timber_storage_Storage_Timber',(1,1,1),.35)]:
    nodes=mat.node_tree.nodes; links=mat.node_tree.links; bs=nodes.get('Principled BSDF')
    for suffix in ['Color','Roughness','Normal']:
        path=os.path.join(a.project,'assets/buildings',prefix+'_'+suffix+'.png')
        img=bpy.data.images.load(path); img.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'; img.pack()
        tex=nodes.new('ShaderNodeTexImage'); tex.image=img
        if suffix=='Normal':
            nm=nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=strength
            links.new(tex.outputs['Color'],nm.inputs['Color']); links.new(nm.outputs['Normal'],bs.inputs['Normal'])
        elif suffix=='Color':
            vc=nodes.new('ShaderNodeVertexColor'); vc.layer_name='Weathering'
            mix=nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1
            if mat==painted:
                # Pale paint with the same source grain as the runtime shader.
                grey=nodes.new('ShaderNodeRGBToBW'); links.new(tex.outputs['Color'],grey.inputs[0])
                ramp=nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color=(.28,.43,.48,1); ramp.color_ramp.elements[1].color=(.55,.72,.77,1)
                links.new(grey.outputs[0],ramp.inputs[0]); links.new(ramp.outputs[0],mix.inputs[1])
            else: links.new(tex.outputs['Color'],mix.inputs[1])
            links.new(vc.outputs['Color'],mix.inputs[2])
            multiply=nodes.new('ShaderNodeMixRGB'); multiply.blend_type='MULTIPLY'; multiply.inputs[0].default_value=1; multiply.inputs[2].default_value=(*tint,1)
            links.new(mix.outputs[0],multiply.inputs[1]); links.new(multiply.outputs[0],bs.inputs['Base Color'])
        else: links.new(tex.outputs['Color'],bs.inputs['Roughness'])
for ob in reversed(runtime): bpy.data.objects.remove(ob,do_unlink=True)
for col in cols[1:]: col.hide_render=True; col.hide_viewport=True
scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=True; scene.view_settings.view_transform='AgX'
scene.world.use_nodes=True; scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.40,.48,1); scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
bpy.ops.object.light_add(type='AREA',location=(-4,-6,8)); key=bpy.context.object; key.data.energy=1400; key.data.size=5
key.rotation_euler=(Vector((0,0,1.2))-key.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(6,-8,5)); scene.camera=bpy.context.object; scene.camera.rotation_euler=(Vector((0,0,1.1))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
with open(os.path.join(a.output,'pump_metrics.json'),'w') as f: json.dump(report,f,indent=2)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.output,'hand_water_pump.blend'))
print('PUMP_BUILD_COMPLETE',json.dumps(report))
