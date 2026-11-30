"""Export mine control and production modules with a shared albedo atlas per asset."""
from pathlib import Path
import bpy
import sys
from mathutils import Matrix, Vector

repo = Path(__file__).resolve().parents[2]
grade = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'g1'
optical_sorter = grade == 'ore_sorter_g3'
powered_sorter = optical_sorter or grade == 'ore_sorter_g2'
is_sorter = grade == 'ore_sorter_g1' or powered_sorter
is_pit = grade == 'pit_development_g1'
is_loadout = grade == 'haulage_loadout_g1'
is_shaft = grade == 'shaft_development_g1'
is_depth = grade == 'shaft_depth_works_g1'
is_vent = grade == 'underground_ventilation_g1'
is_block = grade == 'block_handling_g1'
is_assay_station = grade in ('survey_and_assay_g2', 'survey_and_assay_g3')
is_assay = grade == 'survey_and_assay_g1' or is_assay_station
is_tunnel = grade == 'tunnel_support_g1'
is_wall = grade == 'quarry_wall_support_g1'
is_yard = grade == 'rehabilitation_yard_g1'
is_jig = grade == 'concentrate_beneficiation_g1'
is_plant = grade in ('concentrate_beneficiation_g2','concentrate_beneficiation_g3')
is_waste = grade == "mine_waste_handling_g1"
is_quarry = grade == "quarry_development_g1"
production = is_quarry or is_waste or is_plant or is_jig or is_yard or is_wall or is_tunnel or is_assay or is_depth or is_sorter or is_pit or is_loadout or is_shaft or is_vent or is_block
if not production and grade not in ('g1','g2','g3','g4'):
    raise ValueError('Expected a Mine Control grade or a supported mine module id')
family = grade.rsplit('_',1)[0] if production else 'mine_control'
if is_wall or is_tunnel: family = 'mine_support'
asset_id = grade if production else 'mine_control_' + grade
bpy.ops.wm.open_mainfile(filepath=str(repo/'art_source'/family/f'{asset_id}.blend'))
scene = bpy.context.scene if powered_sorter or is_quarry or is_plant or is_waste or is_assay_station else bpy.data.scenes['01 | Working hand jig' if is_jig else '01 | Working yard' if is_yard else '01 | Quarry Wall Support in place' if is_wall else '01 | Tunnel Support in place' if is_tunnel else '01 | Sampling shelter' if is_assay else '01 | Stone in slings' if is_block else '01 | Surface blower and exhaust' if is_vent else '01 | Whole works' if is_depth else '01 | Flat ground' if is_shaft else '01 | Pickup at raised dock' if is_loadout else '01 | Working sorter' if is_sorter else '01 Flat ground' if is_pit else '02 Hillside']
flat = scene if (is_quarry or is_waste or is_plant or is_jig or is_yard or is_wall or is_tunnel or is_assay or is_sorter or is_loadout or is_shaft or is_depth or is_vent or is_block) else bpy.data.scenes['01 Flat ground']
runtime = bpy.data.collections.new('Runtime')
scene.collection.children.link(runtime)
parts = []
def select(objects):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]

# G2 repeats very small pieces (roof ridges, fixings and brick joints). Give
# each original material a full texture swatch so thin faces keep their colour at distance.
swatches = {}
def tile_uv(index, u, v, inset=.055):
    return ((index % 8 + inset + (1-2*inset)*u)/8,
            (index // 8 + inset + (1-2*inset)*v)/8)

def map_to_swatches(mesh):
    layer = mesh.uv_layers.new(name='Atlas')
    original = mesh.uv_layers.get('SourceUV')
    points = [tuple(v.co) for v in mesh.vertices]
    low = [min(point[i] for point in points) for i in range(3)]
    spans = [max(point[i] for point in points)-low[i] for i in range(3)]
    for poly in mesh.polygons:
        mat = mesh.materials[poly.material_index]
        tile = swatches.setdefault(mat, len(swatches))
        normal_axis = max(range(3),key=lambda i:abs(poly.normal[i]))
        a,b = [i for i in range(3) if i != normal_axis]
        for li in poly.loop_indices:
            if original and mat.name.startswith(('Field survey','Terrain monitor')):
                u,v = original.data[li].uv
            else:
                point = points[mesh.loops[li].vertex_index]
                u = (point[a]-low[a])/max(spans[a],.001)
                v = (point[b]-low[b])/max(spans[b],.001)
            layer.data[li].uv = tile_uv(tile,u,v)

def make_swatch_bake_target():
    assert len(swatches) <= 64
    corners = [(0,0),(1,0),(1,1),(0,1)]
    vertices = [(tile%8+u,tile//8+v,0) for tile in swatches.values() for u,v in corners]
    mesh = bpy.data.meshes.new('Material samples')
    mesh.from_pydata(vertices,[],[tuple(range(i*4,i*4+4)) for i in range(len(swatches))])
    for mat in swatches:
        mesh.materials.append(mat)
    mesh.uv_layers.new(name='SourceUV')
    mesh.uv_layers.new(name='Atlas')
    mesh.attributes.new('SourceLocal','FLOAT_VECTOR','POINT')
    for poly in mesh.polygons:
        poly.material_index=poly.index
        for loop,(u,v) in zip(poly.loop_indices,corners):
            mesh.uv_layers['Atlas'].data[loop].uv=tile_uv(poly.index,u,v,.001)
            # Extend the original map smoothly into the texture gutter.
            su,sv=(u-.055)/.89,(v-.055)/.89
            mesh.uv_layers['SourceUV'].data[loop].uv=(su,sv)
            mesh.attributes['SourceLocal'].data[mesh.loops[loop].vertex_index].vector=(2*su,2*sv,sv)
    mesh.uv_layers.active=mesh.uv_layers['Atlas']
    mesh.uv_layers.active.active_render=True
    obj=bpy.data.objects.new('Swatches for baking',mesh)
    runtime.objects.link(obj)
    select([obj])

if is_wall:
    source_names = ('Strip footing and open toe drain','First stretcher course','Interlocked crib courses',
                    'Crown fastenings','Keeper straps','First fill course','Graded stone packing')
    part_names = ('BaseDrain','BaseSleepers','CribCourses','CrownBolts','KeeperStraps','BaseStone','TierStone')
    collections = [(scene,f'{i:02d} | {source}',part)
                   for i,(source,part) in enumerate(zip(source_names,part_names),1)]
    for angle in (45,90):
        for tier in (1,2,3):
            collections.append((scene,f'Keyed stone corner | {angle} degrees | {tier} tiers',f'Pier{angle}T{tier}'))
    for _,collection_name,_ in collections:
        scene.collection.children.link(bpy.data.collections[collection_name])
    bpy.context.view_layer.update()
elif is_quarry:
    quarry = bpy.data.collections['Quarry Development G1']
    bed, shelter, strip = sorted(c.name for c in quarry.children)
    collections = [(scene, bed, key) for key in ('Bedrock','FaceStone','SplitTools')]
    collections += [(scene,shelter,'ToolShelter'),(scene,shelter,'EndReturn'),
                    (scene,strip,'WorkingStrip'),(scene,strip,'Stakes'),
                    (scene,'Review ground | level field','Crest')]
elif is_waste:
    yard = bpy.data.collections['Mine Waste Handling G1 | 20 m yard']
    names = ('Bench','RockTip','SettlingCells','WaterReturn','Cyclone','Scrubber','Implements')
    collections = [(scene,c.name,n) for c,n in zip(sorted(yard.children,key=lambda c:c.name),names,strict=True)]
elif is_plant:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from beneficiation_runtime import plant_parts, animate_parts
    plant = next(c for c in scene.collection.children if c.name.startswith('Concentrate Beneficiation G'))
    grouped_objects,motion = plant_parts(scene,plant)
    collections = [(scene,plant.name,name) for name in grouped_objects]
elif is_jig:
    scene.frame_set(1)
    feed = bpy.data.objects['Port_sorted_ore_in']
    feed['lowering_m'] = .20
    feed.update_tag()
    bpy.context.view_layer.update()
    sections = sorted(bpy.data.collections['Concentrate Beneficiation G1 | physical hand jig'].children, key=lambda c:c.name)
    collections = [(scene, c.name, name) for c,name in zip(sections[:7],('Bench','Screen','Feed','Stand','Concentrate','Tailings','WaterService'),strict=True)]
    pivots = {key:bpy.data.objects[label] for key,label in [('Lever','Animated walking lever'),('Link','Animated pinned connecting link'),('Plunger','Animated translating crosshead')]}
    collections.extend((scene,sections[3].name,key) for key in pivots)
elif is_yard:
    collections = [(scene, child.name, name) for child, name in zip(
        sorted(bpy.data.collections['Rehabilitation Yard G1 | recovery works'].children, key=lambda c:c.name),
        ('ShaftCollar', 'WinchBed', 'Winch', 'Headframe', 'AccessLanding', 'SalvageStores', 'ToolBench'), strict=True)]
elif is_tunnel:
    collections = [(scene,'Mine Support G1 | Tunnel Support','PortalSets')]
elif is_assay_station:
    station = bpy.data.collections['Survey and Assay ' + grade[-2:].upper()]
    names = ('Shell','Roof','Seismographs','TestingBench','InspectionDesk','FieldKit') if grade.endswith('g2') else (
        'Shell','Roof','CoreDrill','CoreScanner','AssaySuite','CoreReceiving','CoreArchive','Access')
    collections = [(scene, c.name, name) for c, name in zip(sorted(station.children, key=lambda c:c.name), names, strict=True)]
elif is_assay:
    collections = [(scene, 'Survey and Assay G1 | sampling shelter', 'SurveyBench')]
elif is_block:
    scene.frame_set(1)
    derrick = 'Block Handling G1 | complete derrick and cradle'
    bed = 'Review | quarry bench and pick bed'
    swivel = bpy.data.objects['Slew bearing | about vertical hoist line']
    hook = bpy.data.objects['Hook block, basket slings and limestone']
    falls = sorted((o for o in swivel.children if o.name.startswith('Adjustable rope fall')),key=lambda o:o.name)
    assert len(falls) == 2
    pivots = {'Jib':swivel, 'Brace':swivel, 'HookBlock':hook, 'Stone':hook, 'Strops':hook, 'FaceSlings':hook, 'LiveFall':falls[0], 'DeadFall':falls[1]}
    def block_part(obj):
        if obj in falls: return 'LiveFall' if obj == falls[0] else 'DeadFall'
        if obj.parent == hook:
            if obj.name.startswith(('Flax basket sling','Woven sling edge','Bound sling eye')): return 'Strops'
            return 'Stone' if obj.name == 'Rough dressed limestone block' else 'HookBlock'
        if obj.parent == swivel: return 'Brace' if obj.name == 'Full-length oak compression strut' else 'Jib'
        if obj.name.startswith('Transverse stone bearer'): return 'Bearers'
        if obj.parent and obj.parent.name.startswith('Set-down cradle |'): return 'CradleBed'
        return 'Foundation'
    collections = [(scene,derrick,k) for k in ('Foundation','CradleBed','Bearers',*pivots)]
    collections.append((scene,bed,'PickBed'))
elif is_vent:
    ventilation = bpy.data.collections['Underground Ventilation G1 | complete standalone module']
    collections = [(scene, ventilation.name, part) for part in ('Ventilation', 'Impeller', 'Flywheel')]
    def vent_part(obj):
        if obj.name.startswith(('Swept impeller vane', 'Impeller spinner')): return 'Impeller'
        if obj.name.startswith(('Flywheel spoke', 'Cast flywheel rim', 'Machined flywheel tyre', 'Flywheel hub')): return 'Flywheel'
        return 'Ventilation'
elif is_shaft:
    scene.frame_set(1)
    lift = 'Shaft | starter cage and ore tram'
    def lift_group(obj):
        if obj.name.startswith('Mixed stone in tub'): return 'Charge'
        if obj.name.startswith('Variable hoist fall'): return 'HoistFall'
        ancestors = set()
        parent = obj.parent
        while parent:
            ancestors.add(parent.name)
            parent = parent.parent
        for pivot, group in [('Tipper axle | pit hopper side','Tub'),('Side-tipping mine tub','Wheels'),('Guided cage carrier','Cage')]:
            if pivot in ancestors: return group
        if obj.name.startswith(('Station rail','Cargo landing steel bed','Deck-mounted siding stool','Lower landing knee','Cage guide rail','Guide to shaft set','Portal door jamb','Underground cart drift lintel')):
            return 'Station'
        return 'Headgear'
    collections = [(scene,'Shaft | permanent works','Collar'),
                   (scene,'Shaft | foreground lining removed for section','Lagging')]
    collections.extend((scene,lift,part) for part in ('Station','Headgear','HoistFall','Cage','Wheels','Tub','Charge'))
elif is_depth:
    machinery = '03 | Drum, motor, gearing and brake'
    def machinery_group(obj):
        if obj.name.startswith('Powered fall to bridle'): return 'PoweredFall'
        if obj.name.startswith(('Grooved head sheave','Sheave flange')): return 'HeadSheave'
        if obj.name.startswith(('Hoist line to head sheave','Sheave axle')): return 'UpperRope'
        if obj.name.startswith(('Bull gear','Winding barrel','Drum shaft','Barrel cheek','Cheek rim','Brake wheel')): return 'Drum'
        if obj.name.startswith(('Pinion','Meshing pinion teeth')): return 'DrivePinion'
        return 'Winch'
    collections = [(scene,c,n) for c,n in (
        ('01 | Masonry bed and operating floor','Foundation'),
        ('02 | Riveted steel and corrugated envelope','Workshop'),
        ('Lift-off roof | formed sheets, flashing and purlins','Roof'),
        ('04 | Reciprocating mine pump and screened suction','Pump'),
        ('05 | Salvaged electrics and work lights','Electrics'),
        ('Review | sump lining and working-level water','Sump'),
        ('Headframe | projecting steelwork','Jib'))]
    collections.extend((scene,machinery,part) for part in ('Winch','Drum','DrivePinion','PoweredFall','HeadSheave','UpperRope'))
elif is_loadout:
    collections = [(scene,'Haulage and Loadout G1 | module only','LoadoutYard')]
elif is_pit:
    collections = [(scene,'Pit Development G1 | two-face workshop','PitHouse'),
                   (scene,'Pit attachment | cart receiving siding','CartReceiver'),
                   (scene,'Review | flat','FlatCut'),
                   (bpy.data.scenes['02 Hillside'],'Review | slope','HillsideCut')]
elif optical_sorter:
    line = bpy.data.collections['Ore Sorter G3 | module']
    sections = sorted(line.children,key=lambda c:c.name)
    names = ('Foundation','SplitFeed','Tracks','Housings','Optics','GateBank','Collectors','OperatorDeck','Canopy')
    collections = [(scene,c.name,name) for c,name in zip(sections[:9],names,strict=True)]
    gate_pivots = {'Gate'+lane+route:bpy.data.objects[f'{lane} gate {route} pivot']
                   for lane in 'AB' for route in ('R','1','3')}
    collections.extend((scene,sections[11].name,name) for name in gate_pivots)
elif powered_sorter:
    line = bpy.data.collections['Ore Sorter G2 | sorting line']
    groups = ('Foundation', 'Infeed', 'WeighFeeder', 'SizingScreen', 'PickingBelt', None, 'Material', 'Shelter')
    collections = [(scene,c.name,part) for c,part in zip(sorted(line.children,key=lambda c:c.name),groups,strict=True) if part]
elif is_sorter:
    collections = [(scene,'Machine and foundation','SortingLine'),
                   (scene,'Lift-off shelter | trusses and corrugated roof','Shelter')]
elif grade == 'g1':
    collections = [(scene,'Mine Control G1 | shared building','Dispatch'),
                   (flat,'Terrain and footings | 01 Flat ground','FlatFeet'),
                   (scene,'Terrain and footings | 02 Hillside','SlopeDeck')]
elif grade == 'g2':
    collections = [(scene,'12 m survey and dispatch office','Dispatch'),
                   (flat,'Approach and site | 01 Flat ground','FlatFeet'),
                   (scene,'Approach and site | 02 Hillside','SlopeDeck'),
                   (scene,'Approach and site | 02 Hillside','SlopeStairs')]
elif grade == 'g3':
    collections = [(scene,'Mine Control G3 | radio exchange and dispatch','Dispatch'),
                   (flat,'Foundation and access | 01 Flat ground','FlatFeet'),
                   (scene,'Foundation and access | 02 Hillside','SlopeDeck'),
                   (scene,'Foundation and access | 02 Hillside','SlopeStairs')]
else:
    collections = [(scene,'Mine Control G4 | autonomous fleet centre','Dispatch'),
                   (flat,'Site and foundations | 01 Flat ground','FlatFeet'),
                   (scene,'Site and foundations | 02 Hillside','SlopeDeck')]
terrain_names = ('Local ground','Cut earth','Screened gravel','Tussocks',
                 'Site terrain','Edges of terrain','Weeds beyond apron','Terrain surface','Earth cut','Angular mine gravel','Verge tufts','Site ground','Ground section','Weathered rock ledges','Grasses in rock crevices','Loose angular rock')
for source_scene, collection_name, name in collections:
    bpy.context.window.scene = source_scene
    source_objects = bpy.data.collections[collection_name].all_objects if is_yard or is_tunnel or is_assay or is_vent or is_block else bpy.data.collections[collection_name].objects
    if optical_sorter and name in gate_pivots:
        source_objects = gate_pivots[name].children
    if is_plant:
        source_objects = grouped_objects[name]
    if grade != 'g1':
        # The review file bevels even mortar joints, case labels and individual bricks.
        # Keep their silhouettes and the formed roof flutes in the runtime mesh.
        for obj in source_objects:
            for modifier in obj.modifiers:
                if modifier.type in ('BEVEL','WEIGHTED_NORMAL'):
                    modifier.show_viewport = False
        bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    pieces = []
    pieces_to_export = [(obj, obj.matrix_world.copy()) for obj in source_objects]
    if (grade == 'g4' and name == 'Dispatch') or (is_waste and name == 'Implements'):
        # Include only the embedded equipment at its authored transform.
        instance_root = next(obj for obj in source_objects if obj.instance_collection)
        instances = [(instance.object.original, instance.matrix_world.copy())
                     for instance in graph.object_instances
                     if instance.is_instance and instance.parent.original == instance_root and instance.object.type == 'MESH']
        assert instances, 'Missing embedded equipment'
        pieces_to_export.extend(instances)
    for obj, world_matrix in pieces_to_export:
        if is_quarry:
            if collection_name == shelter:
                end_return = obj.name.startswith(('End pier','Limestone coping','Raking buttress','Inclined buttress'))
                if end_return != (name == 'EndReturn'): continue
            if collection_name == strip:
                stake = obj.name.startswith(('Strip witness stake','Red ochre dip'))
                if stake != (name == 'Stakes'): continue
            if name == 'Crest' and not obj.name.startswith('Grass and soil over lip'): continue
            if collection_name == bed:
                if obj.name.startswith(('Partly freed','Chisel spall','Split starting')): part = 'FaceStone'
                elif obj.name.startswith(('Dark rim','Feather cheek','Driven splitting')): part = 'SplitTools'
                else: part = 'Bedrock'
                if name != part: continue
        if optical_sorter and name in gate_pivots:
            world_matrix = gate_pivots[name].matrix_world.inverted() @ world_matrix
        if is_jig and collection_name == sections[3].name:
            part = next((key for key, pivot in pivots.items() if obj.parent == pivot), 'Stand')
            if part != name: continue
            if name in pivots:
                world_matrix = pivots[name].matrix_world.inverted() @ world_matrix
        if is_block:
            if collection_name == bed:
                if not obj.name.startswith('Temporary quarry sleeper'): continue
            elif block_part(obj) != ('Strops' if name == 'FaceSlings' else name): continue
            if name in pivots:
                world_matrix = pivots[name].matrix_world.inverted() @ world_matrix
        if is_vent:
            if vent_part(obj) != name: continue
            world_matrix.translation.y -= .94  # Centre both complete airways within the 6 m plot.
        if is_depth:
            if collection_name == machinery and machinery_group(obj) != name: continue
            world_matrix.translation.x += .505
            world_matrix.translation.y -= .07
        if is_shaft and collection_name == lift and lift_group(obj) != name:
            continue
        if is_shaft:
            world_matrix.translation.x += .5
        if is_pit and obj.name.startswith("Review ground"):
            continue
        if obj.type not in ({'MESH','CURVE','FONT'} if (powered_sorter or is_waste or is_plant or is_jig or is_yard or is_assay or is_vent or is_depth or is_shaft or is_loadout or grade in ('g3','g4')) else {'MESH','CURVE'}) or obj.name.startswith(terrain_names):
            continue
        if grade != 'g1' and name in ('SlopeDeck','SlopeStairs'):
            is_stair = obj.name.startswith(('Downhill access step','Stair handrail','Downhill public stair','Stair rail'))
            if is_stair != (name == 'SlopeStairs'):
                continue
        for modifier in obj.modifiers:
            if modifier.type == 'BEVEL':
                modifier.segments = 1
        evaluated = obj.evaluated_get(graph)
        mesh = bpy.data.meshes.new_from_object(evaluated,depsgraph=graph)
        # Preserve object-space grain and the original UV map through the join.
        local = mesh.attributes.new('SourceLocal','FLOAT_VECTOR','POINT')
        for v in mesh.vertices:
            local.data[v.index].vector = v.co
        if mesh.uv_layers:
            mesh.uv_layers.active.name = 'SourceUV'
        mesh.transform(world_matrix)
        if is_quarry and name == 'FaceStone':
            for v in mesh.vertices:
                v.co.z = max(0.0,v.co.z)
            mesh.transform(Matrix.Translation(Vector((-2.17,.075,0))))
        if is_quarry and obj.name.startswith('Shallow sill'):
            for v in mesh.vertices:
                v.co.x = min(.736,v.co.x)
        if is_block and name == 'FaceSlings':
            # Match the approved broad face stone. The upper eyes stay on the
            # swivel and the two longer baskets wrap around the short sides.
            for v in mesh.vertices:
                x,y,z = v.co
                t = max(0,min(1,(-z-.66)/.78))
                lower = max(0,min(1,(-z-1.44)/.82))
                v.co = (-y*(1+.34*t),x*(1+.67*t),z+.215*t-.415*lower)
        if grade != 'g1':
            map_to_swatches(mesh)
        if name == 'SlopeStairs':
            # A whole tread moves together. Railing heights stay fixed as the
            # stair pitch follows the elevation at the lower end of the run.
            weights = mesh.attributes.new('StairWeight','FLOAT','POINT')
            is_tread = obj.name.startswith(('Downhill access step','Downhill public stair'))
            for vertex in mesh.vertices:
                if grade == 'g3' and is_tread:
                    index = round((obj.matrix_world.translation.y + 7.46) / (1.98 / 7) - .5)
                    weight = 1 - (index + 1) / 7
                elif grade == 'g3':
                    weight = (6 / 7) * (-5.53 - vertex.co.y) / 1.84
                elif is_tread:
                    index = round((obj.matrix_world.translation.x + 4.26) / .307 - .5)
                    weight = 1 - (index + 1) / 10
                else:
                    weight = .9 * (-1.24 - vertex.co.x) / 2.93
                weights.data[vertex.index].value = max(0,min(1,weight))
        piece = bpy.data.objects.new('Export piece',mesh)
        runtime.objects.link(piece)
        pieces.append(piece)
    bpy.context.window.scene=scene
    select(pieces)
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=name
    if optical_sorter and name in gate_pivots:
        obj.location = gate_pivots[name].location
        obj.rotation_euler.y = 0.349977  # closed along the 0.365 pan slope
    if is_vent and name in ('Impeller', 'Flywheel'):
        pivot = Vector((-1.73, -.94, 1.91) if name == 'Impeller' else (0, -.94, 1.36))
        obj.data.transform(Matrix.Translation(-pivot))
        obj.location = pivot
    if is_quarry and name == 'FaceStone': obj.location=(2.17,-.075,0)
    parts.append(obj)

if grade != 'g1':
    make_swatch_bake_target()
else:
    select(parts)
    for obj in parts:
        layer=obj.data.uv_layers.new(name='Atlas')
        obj.data.uv_layers.active=layer
        layer.active_render=True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(island_margin=.0025,margin_method='FRACTION',area_weight=.5)
    bpy.ops.object.mode_set(mode='OBJECT')
atlas_label = family.replace('_',' ').title()+' G1' if production else f'Mine Control {grade.upper()}'
if powered_sorter or is_plant or is_wall or is_tunnel or is_assay_station: atlas_label = asset_id.replace('_',' ').title()
atlas=bpy.data.images.new(atlas_label+' baked albedo',2048,2048)
materials={s.material for obj in parts for s in obj.material_slots}
finish={}
emissions={}
for m in materials:
    nodes=m.node_tree.nodes
    links=m.node_tree.links
    bs=nodes['Principled BSDF']
    finish[m]=(bs.inputs['Metallic'].default_value,bs.inputs['Roughness'].default_value)
    emissions[m]=(tuple(bs.inputs['Emission Color'].default_value),bs.inputs['Emission Strength'].default_value)
    for n in list(nodes):
        if n.type=='TEX_COORD':
            attr=nodes.new('ShaderNodeAttribute')
            attr.attribute_name='SourceLocal'
            for link in list(n.outputs['Object'].links):
                links.new(attr.outputs['Vector'],link.to_socket)
        if n.type=='TEX_IMAGE':
            uv=nodes.new('ShaderNodeUVMap')
            uv.uv_map='SourceUV'
            links.new(uv.outputs['UV'],n.inputs['Vector'])
    color=bs.inputs['Base Color']
    emission=nodes.new('ShaderNodeEmission')
    if color.is_linked:
        links.new(color.links[0].from_socket,emission.inputs['Color'])
    else:
        emission.inputs[0].default_value=color.default_value
    links.new(emission.outputs[0],nodes.get('Material Output').inputs['Surface'])
    target=nodes.new('ShaderNodeTexImage')
    target.image=atlas
    nodes.active=target
scene.render.engine='CYCLES'
scene.cycles.samples=1
bpy.ops.object.bake(type='EMIT',margin=3,use_clear=True)
atlas.pack()
runtime_mats={}
for obj in parts:
    remap=[]
    slots=[]
    for slot in obj.material_slots:
        metal,rough=finish[slot.material]
        is_glass = slot.material.name in ('Recovered factory glass','Factory glazing','Low iron architectural glazing','Workshop glazing','Laminated clear glazing')
        lit = slot.material.name in ('Lit amber signal glass','Amber workshop lamp','Warm worklight')
        glow,strength=emissions[slot.material]
        map_glow=grade=='g4' and slot.material.name.startswith('Terrain monitor')
        key=(round(metal*4)/4,round(rough*4)/4,is_glass,lit,glow if grade=='g4' and strength else None,strength if grade=='g4' else 0,map_glow)
        jig_water = is_jig and slot.material.name.startswith('Pulsed water over jig bed')
        decant_water = is_waste and slot.material.name == 'Grey-green decanted water'
        if decant_water: key += ('decant water',)
        if jig_water: key += ('jig water',)
        if key not in runtime_mats:
            prefix = atlas_label+' finish' if production else 'Mine finish'
            m=bpy.data.materials.new(prefix + ' %.2f %.2f'%key[:2])
            m.use_nodes=True
            bs=m.node_tree.nodes['Principled BSDF']
            bs.inputs['Metallic'].default_value=key[0]
            bs.inputs['Roughness'].default_value=key[1]
            tex=m.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image=atlas
            m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
            if lit:
                bs.inputs['Emission Color'].default_value=(1,.49,.105,1)
                bs.inputs['Emission Strength'].default_value=1.8
            if grade=='g4' and strength:
                bs.inputs['Emission Strength'].default_value=strength
                if map_glow:
                    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Emission Color'])
                else:
                    bs.inputs['Emission Color'].default_value=glow
            if is_glass:
                m.name = 'Translucent factory glazing'
                bs.inputs['Alpha'].default_value = 0.025 if grade=='g4' else 0.075
                m.surface_render_method = 'BLENDED'
            if decant_water:
                m.name = 'Mine decant water'
                bs.inputs['Alpha'].default_value = .70
                m.surface_render_method = 'BLENDED'
            if jig_water:
                m.name = 'Jig clear process water'
                bs.inputs['Alpha'].default_value = .25
                m.surface_render_method = 'BLENDED'
            runtime_mats[key]=m
        m=runtime_mats[key]
        if m not in slots:slots.append(m)
        remap.append(slots.index(m))
    indices=[remap[poly.material_index] for poly in obj.data.polygons]
    obj.data.materials.clear()
    for m in slots:obj.data.materials.append(m)
    obj.data.polygons.foreach_set('material_index',indices)
    for uv in list(obj.data.uv_layers):
        if uv.name!='Atlas':obj.data.uv_layers.remove(uv)
    if obj.name == 'SlopeStairs':
        weights = obj.data.attributes['StairWeight']
        adjustment = obj.data.uv_layers.new(name='Stair adjustment',do_init=False)
        for loop in obj.data.loops:
            adjustment.data[loop.index].uv = (weights.data[loop.vertex_index].value,.5)
        obj.data.uv_layers.active = obj.data.uv_layers['Atlas']
        obj.data.uv_layers['Atlas'].active_render = True
if is_waste:
    parts.extend(obj for obj in yard.all_objects if obj.type=='EMPTY' and obj.name.startswith('Port_'))
elif is_loadout:
    source = bpy.data.collections['Haulage and Loadout G1 | module only']
    parts.extend(source.objects[f'Port_bulk_in_{i}'] for i in range(1,4))
elif is_jig:
    parts.extend(bpy.data.objects['Port_'+key] for key in ('sorted_ore_in','wash_water_in','tailings_out'))
    takeoff=bpy.data.objects['Port_concentrate_out']
    takeoff.name='ConcentrateDrawOff'
    parts.append(takeoff)
elif is_shaft:
    marker = bpy.data.objects['Port_goods_cart_out']
    marker.location.x += .5
    parts.append(marker)
elif is_pit:
    parts.extend(bpy.data.objects[k] for k in ('Port_raw_ore_out','Port_goods_cart_in'))
elif optical_sorter:
    parts.extend(ob for ob in sections[9].objects if ob.type=='EMPTY' and ob.name.startswith('Port_'))
elif is_sorter:
    source = bpy.data.collections['06 | Bulk coupling markers' if powered_sorter else 'Machine and foundation']
    parts.extend(source.objects['Port_'+port] for port in ('mixed_in','primary_ore_out','reject_out'))
def marker(name, position):
    obj = bpy.data.objects.new(name,None)
    runtime.objects.link(obj)
    obj.location=position
    parts.append(obj)
if is_plant:
    feed = bpy.data.objects['SortedFeed'].matrix_world.translation.copy()
    marker('Port_sorted_ore_in',feed)
    # The open skips are collected on the apron. Only pipe and chute mouths at
    # the slab edge are network ports. Names here match the built geometry.
    if grade.endswith('g2'):
        outlets = {'tailings_out':(-7.26,-5,.64),'filtrate_out':(8,-4.34,.53),'wash_water_in':(8,4.75,.68)}
    else:
        outlets = {'tailings_out':(-9.26,-6,.42),'filtrate_out':(.71,-6,.53),'wash_water_in':(2.22,6,.68),
                   'flotation_concentrate_out':(10,2.85,.45),'flotation_tailings_out':(6.86,6,.54)}
    for key,point in outlets.items(): marker('Port_'+key,point)
    for key in ('DenseConcentrateSkip','CakeSkip'):
        marker('Pickup_'+key,bpy.data.objects[key].matrix_world.translation.copy())
if is_shaft:
    marker('Port_hoist_in',(0,3,0.8))
    marker('CageEye',(1.07,0,2.155))
if is_depth:
    marker('Port_hoist_out',(4,-1,0.8))
    # Read the attachment points from the authored fall rather than rounding the tangent.
    fall=bpy.data.objects['Powered fall to bridle']
    marker('SheaveExit',(7,.07,fall.location.z))
    marker('RestEye',(7,.07,2.155))
    marker('DrumAxis',(-1.78+.505,.14-.07,1.39))
    marker('PinionAxis',(-2.78+.505,.14-.07,1.35))
animation_options = {'use_active_scene': True, 'export_animations': False} if powered_sorter or is_quarry or is_waste or is_yard or is_tunnel or is_wall or is_assay else {}
if is_plant:
    animate_parts(scene,parts,motion)
    scene.name='PlantMaintenance'
    animation_options={'export_animation_mode':'SCENE','export_frame_range':True,'export_force_sampling':True,
                       'use_active_scene':True,'export_anim_scene_split_object':False}
if is_jig:
    marker('Port_concentrate_out',(-1.34,-4,-.196))
    for dst in [obj for obj in parts if obj.name in pivots]:
        src=pivots[dst.name]
        dst.matrix_basis=src.matrix_basis.copy()
        anim=dst.animation_data_create()
        anim.action=src.animation_data.action
        anim.action_slot=src.animation_data.action_slot
    scene.name='JigStroke'
    animation_options={'export_animation_mode':'SCENE','export_frame_range':True,'export_force_sampling':True,
                       'use_active_scene':True,'export_anim_scene_split_object':False}
if is_block:
    nodes = {obj.name:obj for obj in parts}
    # The actual assigned settler occupies the review operator's position at the crank.
    soles = [obj for obj in bpy.data.collections['Review | winch operator'].objects if obj.name.startswith('Boot welt')]
    assert len(soles) == 2
    stance = (soles[0].location + soles[1].location) / 2
    stance.z -= soles[0].dimensions.z / 2
    marker('WinchStation',stance)
    for child, parent in [('Brace','Jib'),('HookBlock','Jib'),('Stone','HookBlock'),('Strops','HookBlock'),('FaceSlings','HookBlock'),('LiveFall','Jib'),('DeadFall','Jib')]:
        nodes[child].parent = nodes[parent]
    for name in ('Jib','HookBlock','LiveFall','DeadFall'):
        src = pivots[name]
        dst = nodes[name]
        dst.matrix_basis = src.matrix_basis.copy()
        anim = dst.animation_data_create()
        anim.action = src.animation_data.action
        anim.action_slot = src.animation_data.action_slot
    scene.name = 'QuarryLift'
    animation_options = {'export_animation_mode':'SCENE','export_frame_range':True,'export_force_sampling':True,
                         'use_active_scene':True,'export_anim_scene_split_object':False}
select(parts)
bpy.ops.export_scene.gltf(filepath=str(repo/'assets/buildings'/family/f'{asset_id}.glb'),
    export_format='GLB',use_selection=True,export_yup=True,export_attributes=False,**animation_options)
