"""Export the approved source scene with embedded colour, pivots and connection markers.
Run in background mode with the saved core as input.
"""
from pathlib import Path
import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[4]
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'production_pass'))
from finish_channels import pack,output_dir,compact_large_glb
sc=bpy.context.scene
if sc['model'] in ('rubber_curing_g1','rubber_curing_g2'):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import build_rubber_curing
    if sc['model']=='rubber_curing_g2':build_rubber_curing.select_g2()
    sc=build_rubber_curing.build(game=True)
if sc['model']=='manufacturing_g2':
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import plant_manufacturing_g2
    sc=plant_manufacturing_g2.build(False,game=True)
    # Front lifts share the runtime clock with their loads. Bake the rest of
    # the machine choreography as one clip, including the two vertical lifts.
    for lane in (1,2):sc.objects['Lift / platform %d'%lane].animation_data_clear()
    sc.frame_end+=1  # include the loop-closing key
if sc['model']=='manufacturing':
    # Author both receiver sizes per bay, preserving the reviewed source file.
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from manufacturing_receivers import game_core
    sc=game_core()
if sc['model']=='electronics_assembly':
    # Continue both lines across the seam into the core's standard receiver.
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from electronics_court import animate
    animate(sc,True)
if sc['model']=='robotics_automation':
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from robotics_line import mounted_dispatch
    mounted_dispatch(sc)
animated=sc['model'] in ('cracking_coking_g2','advanced_fractionating_tray_g1','blending_formulation_g1','blending_formulation_g2','catalyst_preparation_g1','salts_alkalis_g1','reaction_recovery_g1','manufacturing_g2','forming_drawing','electronics_assembly','robotics_automation')
if animated:
    sc.frame_set(sc.frame_start)
process_bays={f'{name}_g{grade}':(name,0) for name in ('smelting','steelmaking','wet_refining','electrolysis')
            for grade in (1,2)}
oil_bays=('advanced_fractionating_tray','cracking_coking','steam_cracker','reformer','distillation','fuel_finishing_recovery','gas_treatment','synthesis_finishing')
preserve_finish=sc['model'] not in ('valley_power','valley_scrubber')
for name in oil_bays:
    process_bays[name+'_g1']=(name,4 if name in ('advanced_fractionating_tray','fuel_finishing_recovery') else 6)
process_bays['synthesis_finishing_g2']=('synthesis_finishing',6)
process_bays['gas_treatment_g2']=('gas_treatment',8)
process_bays['reformer_g2']=('reformer',6)
process_bays['steam_cracker_g2']=('steam_cracker',9)
process_bays['fuel_finishing_recovery_g2']=('fuel_finishing_recovery',6)
process_bays['distillation_g2']=('distillation',8)
process_bays['cracking_coking_g2']=('cracking_coking',4)
process_bays['solvent_recovery_g2']=('solvent_recovery',10)
process_bays['solvent_recovery_g1']=('solvent_recovery',8)
process_bays['polymer_heat_recovery_g1']=('polymer_heat_recovery',0)
process_bays['polymer_heat_recovery_g2']=('polymer_heat_recovery',4)
process_bays['extrusion_granulation_g1']=('extrusion_granulation',0)
process_bays['extrusion_granulation_g2']=('extrusion_granulation',4)
process_bays['rubber_curing_g1']=('rubber_curing',0)
process_bays['rubber_curing_g2']=('rubber_curing',6)
process_bays['blending_formulation_g1']=('blending_formulation',0)
process_bays['blending_formulation_g2']=('blending_formulation',0)
process_bays['salts_alkalis_g1']=('salts_alkalis',0)
process_bays['reaction_recovery_g1']=('reaction_recovery',0)
process_bays['catalyst_preparation_g1']=('catalyst_preparation',0)
is_bay=sc['model'] in process_bays
casting=sc['model'] in ('casting_g1','casting_g2')
if casting:process_bays[sc['model']]=('refinery_casting',3 if sc['model']=='casting_g1' else 0)
kind,fan_count={**process_bays,'robotics_automation':('robotics_automation',0),'electronics_assembly':('electronics_assembly',0),'power_electrics':('power_electrics',0),'forming_drawing':('forming_drawing',0),'mechanical_assembly':('mechanical_assembly',0),'machining_attachment':('machining_fabrication',0),'polymer':('polymer_works',6),'polymer_g2':('polymer_works',6),'refinery':('petroleum_refinery',27),
                'refinery_g2':('petroleum_refinery',27),'cracker':('petrochemical_plant',16),'cracker_g2':('petrochemical_plant',24),'chemical':('chemical_plant',8),'chemical_g2':('chemical_plant',8),'metals':('metal_refinery',0),'metals_g2':('metal_refinery',4),
                'manufacturing':('manufacturing_core',0),'manufacturing_g2':('manufacturing_core',0),'power':('gas_power_plant',0),'power_g2':('gas_power_plant',4),
                'heat_recovery':('heat_recovery',0),'steam_turbine_block':('steam_turbine_block',8),
                'exhaust_treatment':('exhaust_treatment',2),'exhaust_scrubber':('exhaust_scrubber',2),'upper_ducts':('upper_ducts',0),
                'valley_power':('valley_power',0),'valley_scrubber':('valley_scrubber',0),
                'diverted_ducts':('diverted_ducts',0),'stack_generator':('stack_generator',0),'fuel_conditioner':('fuel_conditioner',0),'block':('gas_turbine_block',0),'returns':('gas_turbine_returns',0)}[sc['model']]
grade=2 if sc['model'].endswith('_g2') else 1
# The standalone flow heater owns assets/buildings/reformer.
asset_key='reformer_attachment' if kind=='reformer' else kind
out=output_dir(ROOT,asset_key)/f'{asset_key}_g{grade}.glb'
out.parent.mkdir(exist_ok=True,parents=True)
# Preserve the separate finish for molten baths and polished tank lids
# when the rest of each assembly is baked down to vertex colours.
special_surfaces={
    'smelting_g1': ('LiquidMetal',('molten','ember','pool')),
    'steelmaking_g1': ('LiquidMetal',('molten','ember','pool','pour')),
    'metals': ('LiquidMetal',('molten','ember')),
    'metals_g2': ('LiquidMetal',('molten','ember')),
    'polymer_g2': ('PolishedLids',('polishedLid',)),
}
for name in ('smelting','steelmaking'):
    special_surfaces[name+'_g2']=special_surfaces[name+'_g1']
if casting:
    special_surfaces[sc['model']]=('IronFeed',('molten','ember'))
if sc['model'] in special_surfaces:
    part_name,materials=special_surfaces[sc['model']]
    import bmesh
    surfaces={}
    groups={'Ladle run WS':'ReturnWS','Ladle run ES':'ReturnES','Ladle run out':'ReturnOut',
            'Ladle carriage':'LiftBath','Upper pour':'LiftPour',
            'Lower pour 0':'TapPour','Lower pour 1':'SecondTapPour',
            'Chamber spill':'ChamberFeed','Chamber inlet':'ChamberFeed','Casting header':'CastHeader',
            'Pour WS':'PourWS','Pour ES':'PourES','Dry casting bed WS':'PourWS','Dry casting bed ES':'PourES',
            'Molten stream / receiving':'IronFeed','Gravity feed / refractory continuation':'IronFeed',
            'Receiving ladle':'IronFeed'}
    for ob in list(sc.objects):
        if ob.type!='MESH' or ob.data.shape_keys:continue
        slots={i for i,mat in enumerate(ob.data.materials) if mat.name in materials}
        if not slots:continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        flowing=[f for f in bm.faces if f.material_index in slots]
        if flowing:
            name=groups.get(ob.name,part_name)
            if name not in surfaces:surfaces[name]=bmesh.new()
            surface=surfaces[name]
            points={v:surface.verts.new(ob.matrix_world@v.co) for f in flowing for v in f.verts}
            for f in flowing:
                surface.faces.new([points[v] for v in f.verts])
            bmesh.ops.delete(bm,geom=flowing,context='FACES')
            bm.to_mesh(ob.data)
        bm.free()
        if (is_bay or casting) and not ob.data.polygons:
            bpy.data.objects.remove(ob,do_unlink=True)
    for part_name,surface in surfaces.items():
        mesh=bpy.data.meshes.new(part_name)
        surface.to_mesh(mesh)
        surface.free()
        mesh.materials.append(bpy.data.materials[materials[0]])
        metal=bpy.data.objects.new(part_name,mesh)
        metal['assembly']=True
        sc.collection.objects.link(metal)
def transformer_paint(ob,paint,indices):
    # The imported yard asset multiplies paint/texture by a separate wear layer.
    # Godot reads only COLOR_0 under the core shader, so combine them before export.
    mesh=ob.data
    wear=mesh.color_attributes.active_color
    colors=np.empty(len(wear.data)*4,dtype='f')
    wear.data.foreach_get('color',colors)
    colors=colors.reshape(-1,4)
    paint*=colors[indices] if wear.domain=='POINT' else colors
    mesh.color_attributes.remove(wear)
    return paint

def transformer_colors(ob):
    import json,struct
    with (ROOT/ob['source_asset']).open('rb') as src:
        src.seek(12)
        size=struct.unpack('<I',src.read(4))[0]
        assert src.read(4)==b'JSON'
        materials=json.loads(src.read(size))['materials']
    lookup={m['name']:m['pbrMetallicRoughness'] for m in materials}
    colors=[]
    for mat in ob.data.materials:
        pbr=lookup[mat.name]
        color=np.array(pbr.get('baseColorFactor',[1,1,1,1]),dtype='f')
        if 'baseColorTexture' in pbr:
            image=next(node.image for node in mat.node_tree.nodes if node.type=='TEX_IMAGE' and node.image.colorspace_settings.name=='sRGB')
            pixels=np.empty(len(image.pixels),dtype='f')
            image.pixels.foreach_get(pixels)
            color[:3]*=pixels.reshape(-1,4)[::97,:3].mean(axis=0)
        colors.append(color)
    return np.array(colors)

for ob in list(sc.objects):
    if is_bay and ob.type=='EMPTY' and ob.name.startswith(('Port_','ChargeStep','LadleStroke')):
        continue
    if sc['model'] in ('robotics_automation','electronics_assembly','power_electrics','forming_drawing','mechanical_assembly','machining_attachment','power','power_g2','block','returns','fuel_conditioner','heat_recovery','steam_turbine_block','exhaust_treatment','exhaust_scrubber') and ob.type=='EMPTY' and ob.name.startswith(('Port_','Wing_')):
        continue
    if sc['model'] in ('manufacturing','manufacturing_g2') and ob.type=='EMPTY':
        prefix,_,lane=ob.name.partition(' / infeed_')
        marker={'Import':'Port_infeed','Upper stop':'LiftStop','Receiver':'Receiver'}.get(prefix)
        if marker and lane in ('1','2'):
            ob.name=marker+'_'+lane
            continue
    if ob.type=='EMPTY' and ob.name.startswith(('Station_','Dispatch_','Roller_')):
        key=ob.name.removeprefix('Dispatch_')
        if key in ('belt_out','pipe_out') or key.startswith(('pipe_out_','belt_out_')):ob.name='Port_'+key
        continue
    if ob.type!='MESH' or not ob.get('assembly'):
        bpy.data.objects.remove(ob,do_unlink=True)
        continue
    mesh=ob.data
    if sc['model']=='power_electrics':
        ob.animation_data_clear()
        if ob.name.startswith('Copper mandrel'):ob.rotation_euler.z=0.
    ob.modifiers.clear()
    if ob.get('catalog_good'):
        # Shared cargo meshes already have their baked vertex colours.
        assert mesh.color_attributes.active_color
        while mesh.uv_layers:mesh.uv_layers.remove(mesh.uv_layers[0])
        mesh.materials.clear()
        continue
    if kind=='extrusion_granulation' and ob.name=='Skylights / laminated glass':
        ob.name='WindowPaneSkylights'
    if ob.name=='Window glass' or ob.name.startswith('WindowPane'):
        if ob.name=='Window glass':ob.name='WindowPane'
        else:ob.name=''.join(c for c in ob.name if c.isalnum())
        mesh.materials.clear()
        continue
    label=ob.name
    ob.name=''.join(c for c in label if c.isalnum())
    # Bake vertex colours only once on linked robots and switchyard transformers.
    if sc['model'] in ('robotics_automation','power_g2','manufacturing_g2','solvent_recovery_g1','solvent_recovery_g2','rubber_curing_g1','rubber_curing_g2') and mesh.color_attributes.get('Col'):
        continue
    transformer=ob.get('source_asset')=='assets/buildings/reviewed/transformer_g2.glb'
    colors=transformer_colors(ob) if transformer else np.array([mat.diffuse_color[:] for mat in mesh.materials],dtype='f')
    slots=np.empty(len(mesh.polygons),dtype='i')
    mesh.polygons.foreach_get('material_index',slots)
    starts=np.empty(len(mesh.polygons),dtype='i')
    mesh.polygons.foreach_get('loop_start',starts)
    indices=np.empty(len(mesh.loops),dtype='i')
    mesh.loops.foreach_get('vertex_index',indices)
    verts=np.empty(3*len(mesh.vertices),dtype='f')
    mesh.vertices.foreach_get('co',verts)
    x,y,z=verts.reshape((-1,3)).T
    # Keep variation in sheet metal, brick and paving when baking the shader.
    shade=1-.26*np.clip(1-z/1.25,0,1)+.047*np.sin(4.7*x+7.2*y)*np.sin(2.7*y+4.61*z)
    if label.startswith('Air cooler rotor'):shade[:]=1
    corners=np.repeat(slots,np.diff(np.append(starts,len(indices))))
    paint=colors[corners]
    if transformer:transformer_paint(ob,paint,indices)
    paint[:,:3]*=shade[indices,None]
    if preserve_finish:
        # The oil bay kit sets explicit runtime lobes under its Cycles nodes.
        pack(mesh,paint,corners,nominal=kind in oil_bays or kind in ('solvent_recovery','extrusion_granulation','polymer_heat_recovery','rubber_curing','blending_formulation','catalyst_preparation','salts_alkalis','reaction_recovery'))
    col=mesh.color_attributes.new(name='Col',type='BYTE_COLOR',domain='CORNER')
    col.data.foreach_set('color',paint.ravel())
    mesh.materials.clear()
if sc['model'] in ('manufacturing','manufacturing_g2'):
    # The review model has five identical demonstration loads. Take a single
    # tray off the first belt and instance it for the two timed lift cycles.
    import bmesh
    from mathutils import Vector
    for lane,count in [(1,2),(2,3)]:
        landing=sc.objects[f'LiftStop_{lane}'].location
        belt=sc.objects[f'Overheadbelt{lane}']
        bm=bmesh.new()
        bm.from_mesh(belt.data)
        cargo=[v for v in bm.verts if v.co.z>landing.z+.0325 and abs(v.co.x-landing.x)<1.1]
        assert len(cargo)==count*8*8, (lane,len(cargo))
        if lane==1:
            pivot=Vector((landing.x,min(v.co.y for v in cargo)+1.105,landing.z))
            for v in cargo:v.tag=abs(v.co.y-pivot.y)<1.11
            sample=bm.copy()
            bmesh.ops.delete(sample,geom=[v for v in sample.verts if not v.tag],context='VERTS')
            assert len(sample.verts)==64
            bmesh.ops.translate(sample,vec=-pivot,verts=list(sample.verts))
            tray=bpy.data.meshes.new('StrappedSteel')
            sample.to_mesh(tray)
            sample.free()
        bmesh.ops.delete(bm,geom=cargo,context='VERTS')
        bm.to_mesh(belt.data)
        bm.free()
        for i in range(3):
            load=bpy.data.objects.new(f'Tray{lane}_{i}',tray)
            sc.collection.objects.link(load)
            load.location=(landing.x,(-45,-16,10)[i],landing.z)
assert len([o for o in sc.objects if o.name.startswith('Aircoolerrotor')])==fan_count
# Each cooler has the same casing and guard. Share one static mesh across
# all bays while retaining the independent rotor pivots from the study.
if sc['model'] in ('refinery','refinery_g2','cracker','cracker_g2'):
    import bmesh
    housing=next(ob for ob in sc.objects if ob.name.startswith('Fandeck'))
    centers=[ob.location.copy() for ob in sc.objects if ob.name.startswith('Aircoolerrotor')]
    mesh=housing.data
    faces=len(mesh.polygons)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    # Tube headers between rows share the source object. Split those fixed
    # parts off at the gap below the shrouds before instancing the casings.
    fixed={v for v in bm.verts if v.co.z<7.05} if sc['model']=='refinery' else set()
    pending=list(fixed)
    while pending:
        v=pending.pop()
        for edge in v.link_edges:
            other=edge.other_vert(v)
            if other not in fixed:
                fixed.add(other)
                pending.append(other)
    for v in bm.verts: v.tag=v in fixed
    if fixed:
        headers=housing.copy()
        headers.name='CoolerTubeHeaders'
        headers.data=mesh.copy()
        sc.collection.objects.link(headers)
        bm.verts.index_update()
        extra=bm.copy()
        bmesh.ops.delete(extra,geom=[v for v in extra.verts if not v.tag],context='VERTS')
        faces-=len(extra.faces)
        extra.to_mesh(headers.data)
        extra.free()
        bmesh.ops.delete(bm,geom=list(fixed),context='VERTS')
    center=centers[0]
    discard=[v for v in bm.verts if max(abs(v.co.x-center.x),abs(v.co.y-center.y))>1.9]
    bmesh.ops.delete(bm,geom=discard,context='VERTS')
    assert len(bm.faces)*fan_count==faces,(len(bm.faces),faces)
    bmesh.ops.translate(bm,vec=-center,verts=list(bm.verts))
    bm.to_mesh(mesh)
    bm.free()
    housing.location=center
    for pos in centers[1:]:
        copy=housing.copy()
        sc.collection.objects.link(copy)
        copy.location=pos
if sc['model']=='refinery_g2':
    # Reuse translated assemblies without merging their scene nodes or pivots.
    from mathutils import Vector
    for prefix in ('LPG sphere ', 'Chimney ', 'Furnace ', 'Flue filters ', 'Compressor train '):
        units=[o for o in sc.objects if o.type=='MESH' and o.data.name.startswith(prefix)]
        assert len(units)>1,prefix
        src=units[0].data
        def coords(mesh):
            points=np.empty(3*len(mesh.vertices),dtype='f')
            mesh.vertices.foreach_get('co',points)
            return points.reshape((-1,3))
        ref=coords(src)
        for unit in units[1:]:
            diff=coords(unit.data)-ref
            offset=diff[0]
            assert np.max(np.abs(diff-offset))<.0001,unit.name
            unit.data=src
            unit.location+=Vector(offset)
if is_bay or casting or sc['model'] in ('refinery_g2','cracker_g2','chemical_g2','power_g2','polymer_g2'):
    # Use shared normals across curved surfaces. Keep flange rims, beams and
    # panel edges sharp. This also avoids duplicating every pipe vertex in GLB.
    for mesh in {o.data for o in sc.objects if o.type=='MESH'}:
        mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
        mesh.set_sharp_from_angle(angle=np.deg2rad(48.))
bpy.ops.export_scene.gltf(filepath=str(out),export_format='GLB',export_materials='NONE',
    export_vertex_color='ACTIVE',export_active_vertex_color_when_no_material=True,
    export_texcoords=preserve_finish,export_animations=animated,export_yup=True,
    export_anim_slide_to_zero=kind in ('cracking_coking','advanced_fractionating_tray','blending_formulation','catalyst_preparation','salts_alkalis','reaction_recovery'),
    **({'export_animation_mode':'SCENE','export_anim_scene_split_object':False,'export_frame_range':True} if animated else {}))
if preserve_finish:compact_large_glb(out)
print(out,out.stat().st_size)

if sc['model']=='cracking_coking_g2':
    # Scene baking linearises constant keys. The identical repeating flights
    # wrap by a pitch each second. A linear blend would run them backwards
    # for one frame at higher display rates.
    import json,struct
    blob=out.read_bytes()
    end=20+struct.unpack_from('<I',blob,12)[0]
    gltf=json.loads(blob[20:end])
    clip=gltf['animations'][0]
    belts=0
    for c in clip['channels']:
        t=c['target']
        if gltf['nodes'][t['node']]['name'].startswith('Beltflights') and t['path']=='translation':
            clip['samplers'][c['sampler']]['interpolation']='STEP'
            belts+=1
    assert belts==3
    text=json.dumps(gltf,separators=(',',':')).encode()
    text+=b' '*(-len(text)%4)
    tail=blob[end:]
    out.write_bytes(blob[:8]+struct.pack('<II',20+len(text)+len(tail),len(text))+b'JSON'+text+tail)
