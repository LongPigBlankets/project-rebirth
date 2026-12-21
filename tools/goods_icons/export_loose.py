"""Export physical goods from the Rebirth mesh kit and approved part builders.

blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/export_loose.py -- [--out FOLDER] [good ...]
Game exports use one lit vertex-colour surface per movable piece.
"""
from pathlib import Path
import argparse
import math
import runpy
import sys

import bpy
import numpy as np
from mathutils import Vector

TOOLS = Path(__file__).resolve().parent
GAME = TOOLS.parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--out',type=Path,default=GAME/'assets/goods/props')
parser.add_argument('goods',nargs='*')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.out.mkdir(parents=True,exist_ok=True)
KIT = GAME/'art_source/goods_icons/kit/loose'
PARTS = {p.stem[3:]: p for p in KIT.glob('rb_*.py')}
PARTS['stale_diesel'] = KIT/'stale_diesel_kit.py'
SCENES = {'bottles': 'small_containers.blend', 'blunt_weapons': 'blunt_weapons.blend',
          'broken_glass': 'broken_glass.blend', 'plastic': 'broken_glass.blend',
          'hematite': 'hematite.blend'}
# Longest horizontal dimension in metres for a loose item or group. The icon
# camera frames each subject separately and gives no indication of relative scale.
ELECTRICAL = {'chips': .145, 'printed_circuit_board': .265, 'electrical_components': .36,
              'battery': .316, 'lighting': .417, 'motor': .74, 'computers': .70,
              'transformer': 1.65}
# Oversize salvage, keyed separately from the compact handheld exports.
MACHINERY = {'compressor': 1.162, 'engine': 1.12, 'hydraulic_equipment': 1.20}
TEXTILES = {'carbon_fibre': 1.04, 'fabric': 1.04, 'thread': .54, 'wool': .245}
STAPLES = {'flour': .47, 'grains': .44, 'rice': .44, 'sugar': .47}
CONSTRUCTION = {'wood': .49, 'insulation': .80, 'window_glazing': 1.04, 'copper_plates': .39,
                'window': 1.20, 'window_frame': 1.20, 'window_rack': 1.36, 'sawn_lumber': 1.90, 'lumber_plank': 1.90,
                'concrete_block': .39, 'masonry_pallet': .84, 'roof_tiles': .39, 'roof_shingles': .39, 'roof_slate': .39,
                'cement': .47, 'rebar': .47, 'rebar_pickup': 1.90, 'rebar_lorry': 9.50}
WORLD_SIZES = {'sludge': .565, 'toxic_sludge': .565, 'wastewater': .565,'mining_equipment': 1.60, 'tinned_goods': .245, 'red_mud': .565,
               'books': .30, 'packaging': .47, 'dry_carbs': .32,
               'paper': .35, 'cardboard': .465,
               'ceramics': .395, 'welding_equipment': .47, 'integrated_electronics': .24, 'paint': .32,
               'tyre': .62, 'personal_electronics': .29, 'home_appliances': 1.29, 'furniture': 1.69,
               'wood_ash': .42, 'silicon_wafer': .30, 'wagon': 12.0,
               'hot_cast_steel': 1.05, 'semiconductor_gases': 0.878,
               'molten_hematite': 0.809, 'molten_steel': 0.809,
               'weapons': 0.472, 'broken_weapons': 0.472, 'ranged_weapons': 0.475,
               'broken_tools': 0.426, 'armour': 0.482,
               'iron': 0.811, 'steel': 0.811, 'sponge_iron': 0.811,
               'brick': 0.812, 'glass': 0.475, 'copper_foil': 0.812,
               'hides': 0.491,
               'car': 4.42, 'wheelbarrow': 1.68,
               'tungsten': 0.811, 'tantalum': 0.811,
               'mineral_salts': 0.47, 'lithium_salt': 0.47,
               'fertiliser': 0.47, 'flux': 0.47, 'industrial_salt': 0.47, 'lime': 0.47,
               'water': 0.512,
               'flying_vehicles': 10.1, 'locomotive': 16, 'ship': 62,
               'medical_imaging_equipment': 1.82, 'agri_forestry_robots': 1.76,
               'agricultural_equipment': 4.12, 'construction_equipment': 4.8, 'military_vehicles': 5.17,
               'drones': 0.715, 'industrial_robots': 1.075, 'medical_robots': 1.018,
               'melee_weapons': 0.476, 'broken_ranged_weapons': 0.48,
               'large_munitions': 0.83,
               'catalyst_ziegler_natta': 0.814,
               'medical_equipment': 0.735,
               'fibre_crops': 0.8, 'silk': 1.04, 'aramid': 1.04, 'rubber': 0.792,
               'grasses': 0.8, 'sugarcane': 0.804, 'legumes': 0.44, 'oilseed': 0.44,
               'animal_feed': 0.47,
               'biowaste': .37, **CONSTRUCTION, **ELECTRICAL, **MACHINERY, **TEXTILES, **STAPLES}
BOTTLES = ['diesel', 'bottled_water', 'milk', 'vinegar', 'vegetable_oil', 'carbonated_beverage',
           'beer', 'wine', 'ultrapure_water', 'kerosene', 'solvent']

def rgb(hex_rgb):
    return tuple(((v/255+0.055)/1.055)**2.4 for v in bytes.fromhex(hex_rgb)) + (1.,)

def paint(mesh, colors, gain=0.48):
    # Discard icon-only shader attributes such as the wash bottle's light_step.
    while mesh.color_attributes:
        mesh.color_attributes.remove(mesh.color_attributes[0])
    attr = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
    for face, color in zip(mesh.polygons, colors, strict=True):
        for i in face.loop_indices:
            attr.data[i].color = (*[v*gain for v in color[:3]],1.0)
    mesh.materials.clear()
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])

def kit_color(mat):
    for node in mat.node_tree.nodes:
        if node.type == 'VALTORGB':
            return tuple(node.color_ramp.elements[1].color)
    for node in mat.node_tree.nodes:
        if node.type == 'EMISSION':
            return tuple(node.inputs[0].default_value)
    return tuple(mat.diffuse_color)

# Glass sits around a separate, opaque liquid volume. Keep the outer wall
# in its own glTF surface so caps, contents and printed labels stay legible.
CLEAR_WALLS = {
    'milk': {'rb_milk_bottle','rb_milk_tumbler'},
    'vinegar': {'rb_vinegar_red','rb_vinegar_amber'},
    'carbonated_beverage': {'rb_soda_clear','rb_soda_orange'},
    'bottled_water': {'rb_water_bottle'},
    'ultrapure_water': {'rb_wash'},
}


def build_part(good):
    bpy.ops.wm.read_factory_settings(use_empty=False)
    env = runpy.run_path(str(TOOLS/'render.py'))['rb_setup'].__globals__
    if good in PARTS:
        path = PARTS[good]
        exec(compile(path.read_text(),str(path),'exec'),env)
    # Icon-only depth offsets pull the liquid, labels and tumblers apart in 3D.
    env['RB_CARGO'] = True
    env['rb_toward'] = lambda obj, distance: obj
    builder = env.get('cargo_'+good) or env['build_'+good]
    builder()
    bpy.context.view_layer.update()
    objects = [o for o in bpy.data.collections['ICON_'+good].objects if o.type == 'MESH' and not o.hide_render]
    if good in CLEAR_WALLS:
        solid = bpy.data.materials.new('solid')
        glass = bpy.data.materials.new('cargo_clear_wall')
        assert CLEAR_WALLS[good] <= {obj.name for obj in objects}
    for obj in objects:
        mesh = obj.data
        colors = [kit_color(m) for m in mesh.materials]
        # Electrical goods use the kit's midtones directly. Dark solder mask and
        # narrow traces need more contrast under the vehicle's ambient occlusion.
        if good == 'printed_circuit_board':
            if obj.name == 'pcb':
                colors[0] = rgb('208d60')
            elif obj.name.startswith('trace'):
                colors[0] = rgb('c7e876')
        elif good == 'roof_tiles' and obj.name.startswith('pantile'):
            # Keep the fired orange of the sunlit icon on the vehicle and in hand.
            colors[0] = rgb('cd612c' if 'tile_clay' in mesh.materials[0].name else 'bb4e22')
        elif good == 'cement':
            if obj.name.startswith(('kraft','gusset','seal')):
                colors[0] = rgb('ab895f' if obj.name.startswith('kraft') else '926d47')
            elif obj.name.startswith(('stripe','keyline')):
                colors[0] = rgb('ad3726')
        elif good == 'rice':
            colors = [rgb(c) for c in ('ded5b8','e6dfca','e9e4d8','c9bea2')]
        elif good == 'grains':
            colors = [rgb(c) for c in ('dcc05e','ecd176','c6a34c','f2dc8a')]
        elif good in STAPLES and obj.name.startswith(('burlap','tuck','fold','weave')):
            colors[0] = rgb('ca9e68' if obj.name.startswith(('fold','weave')) else 'a77e51')
        elif good == 'wool':
            # Keep the crossed strands readable in shadow and on the truck bed.
            if obj.name.startswith(('yarn.', 'yarn_0')) or obj.name == 'yarn':
                colors[0] = rgb('628d94')
            elif obj.name.startswith('wrap'):
                colors[0] = rgb('50838d')
            elif obj.name.startswith('cross'):
                colors[0] = rgb('88b4ad')
        elif good == 'fabric':
            if obj.name.startswith(('bolt','roll_end')):
                colors[0] = rgb('527aa1')
            elif obj.name.startswith('winding'):
                colors[0] = rgb('263d5c')
        elif good == 'motor':
            # Keep the narrow green ribs legible in the shadow of the cab.
            if obj.name.startswith(('stator','bracket')):
                colors[0] = rgb('1e5036')
            elif obj.name.startswith(('fin','front_plate','junction','foot')):
                colors[0] = rgb('336b48')
            elif obj.name.startswith(('bearing_plate','rear_flange','bearing_cap')):
                colors[0] = rgb('807f7b')
            elif obj.name.startswith(('end_cap','plug','cover')):
                colors[0] = rgb('969692')
        if good in WORLD_SIZES:
            # Preserve hue but leave headroom on pale enamel in direct sunlight.
            colors = [tuple(v*min(1.0, .66/max(.001,max(c[:3]))) for v in c) for c in colors]
            paint(mesh, [colors[f.material_index] for f in mesh.polygons], gain=1.0)
        else:
            paint(mesh, [colors[f.material_index] for f in mesh.polygons])
        if good in CLEAR_WALLS:
            mesh.materials.append(glass if obj.name in CLEAR_WALLS[good] else solid)
    return objects

def leather():
    """Stack skins traced from the installed leather silhouette, with raised edges."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    icon = bpy.data.images.load(str(GAME/'assets/goods/leather.png'))
    w,h = icon.size
    pixels = np.empty(w*h*4, np.float32)
    icon.pixels.foreach_get(pixels)
    alpha = pixels.reshape(h,w,4)[:,:,3]
    n = 64
    outline = []
    for i in range(n):
        angle = 2*math.pi*i/n
        x,y = math.cos(angle), math.sin(angle)
        r = next(r for r in range(1,w) if alpha[int(h/2+r*y),int(w/2+r*x)]<0.5)
        outline.append((r*x/w,r*y/h))
    verts, faces, colors = [], [], []
    def face(indices,tone):
        faces.append(indices)
        colors.append(rgb(tone))
    for layer,(angle,tone) in enumerate([(-0.12,'874022'),(0.09,'af5426'),(-0.04,'964222'),(0.14,'c76931'),(0,'ac5124')]):
        start = len(verts)
        for side in range(2):
            verts.append((0,0,layer*0.034+side*0.033))
            for radius in (0.67,1.0):
                for u,v in outline:
                    x = radius*(math.cos(angle)*u-math.sin(angle)*v)
                    y = radius*(math.sin(angle)*u+math.cos(angle)*v)
                    curl = max(0,abs(x)+abs(y)-0.49)**2 * (0.19+0.10*layer)
                    verts.append((x,y,layer*0.034+side*0.033+curl))
            center = start+side*(2*n+1)
            for i in range(n):
                a,b = center+1+i,center+1+(i+1)%n
                face((center,a,b) if side else (center,b,a),tone)
                face((a,a+n,b+n,b) if side else (a,b,b+n,a+n),tone)
        for i in range(n):
            a,b = start+1+n+i,start+1+n+(i+1)%n
            face((a,b,b+2*n+1,a+2*n+1),'da8a49' if layer%2 else '783819')
    mesh = bpy.data.meshes.new('Leather sheets')
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    paint(mesh,colors)
    # Sample the original hide's highlights onto the top skin.
    for face in mesh.polygons:
        if face.normal.z < 0.2 or min(face.vertices) < start:
            continue
        for loop in face.loop_indices:
            co = mesh.vertices[mesh.loops[loop].vertex_index].co
            texel = pixels.reshape(h,w,4)[int(h*(0.5+co.y*0.86)),int(w*(0.5+co.x*0.86))]
            mesh.color_attributes['Color'].data[loop].color = (*list(texel[:3]*0.44),1)
    obj = bpy.data.objects.new('Leather sheets',mesh)
    bpy.context.scene.collection.objects.link(obj)
    return [obj]

def build_scene(good):
    if good == 'leather':
        return leather()
    bpy.ops.wm.open_mainfile(filepath=str(KIT/SCENES[good]))
    objects = [o for o in bpy.context.scene.objects if o.type=='MESH']
    for obj in objects:
        mesh = obj.data
        if good in ('bottles','blunt_weapons'):
            colors = [mesh.materials[f.material_index].diffuse_color[:] for f in mesh.polygons]
        elif good in ('broken_glass','plastic'):
            if good == 'plastic':
                # Keep the glass pile's existing shards. Compress them into flakes and
                # use the salvaged-plastic illustration's teal, red and cream.
                ramp = [rgb(v) for v in ('276978','4d9eab','af3115','e95019','b18048','eccb97')]
                colors = [ramp[row.value] for row in mesh.attributes['kind'].data]
                obj.scale.z *= 0.67
                obj.rotation_euler.z += math.radians(136)
            else:
                colors = [kit_color(mesh.materials[f.material_index]) for f in mesh.polygons]
        else:
            # The ore scenes pack their material IDs in the red channel of the control map.
            mask = mesh.materials[0].node_tree.nodes['Image Texture'].image
            w,h = mask.size
            buf = np.empty(w*h*4,np.float32)
            mask.pixels.foreach_get(buf)
            ids = np.rint(buf.reshape(h,w,4)[:,:,0]*255/16).astype(int)
            pal = bpy.data.images['icon_palette']
            colors = []
            for face in mesh.polygons:
                uv = sum((mesh.uv_layers.active.data[i].uv for i in face.loop_indices),Vector((0,0)))/len(face.loop_indices)
                row = ids[min(h-1,max(0,int(uv.y*h))),min(w-1,max(0,int(uv.x*w)))]
                # Ignore the illustration's cream highlight. Use the base rock tone.
                start = 4*(4*row+1)
                values = pal.pixels[start:start+4]
                if min(values[:3]) > 0.7:
                    colors.append(rgb('9b3a23' if good == 'hematite' else 'ccaa32'))
                else:
                    colors.append(tuple(((v+0.055)/1.055)**2.4 for v in values))
        paint(mesh,colors)
    return objects

def join_piece(objects, budget=3000):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    if len(objects)>1:
        bpy.ops.object.join()
    obj = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # Icon builders tessellate for 2048 px close-ups. Simplify for a half-metre cargo slot.
    mesh = obj.data
    tris = sum(len(f.vertices)-2 for f in mesh.polygons)
    if tris > budget:
        mod = obj.modifiers.new('Carry detail','DECIMATE')
        mod.ratio = budget/tris
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.context.view_layer.update()
    return obj


def burlap(obj, shader, mat):
    # A tiny repeating basket weave. Project in the dominant plane of each
    # face so the grain follows the long sides as well as the top.
    mesh = obj.data
    uv = mesh.uv_layers.new(name='Sack weave')
    for face in mesh.polygons:
        axis = max(range(3), key=lambda i: abs(face.normal[i]))
        u,v = [(1,2),(0,2),(0,1)][axis]
        for loop in face.loop_indices:
            p = mesh.vertices[mesh.loops[loop].vertex_index].co
            uv.data[loop].uv = (p[u]*8,p[v]*8)
    tile = bpy.data.images.new('burlap',width=128,height=128)
    y,x = np.mgrid[:128,:128]
    warp = np.where((x//8+y//8)%2==0,x,y)
    value = .53 + .45*np.sin((warp%8+.5)*math.pi/8)
    value += np.random.default_rng(73).uniform(-.085,.085,value.shape)
    tile.pixels[:] = np.stack([value,value,value,np.ones_like(value)],axis=2).ravel()
    tile.pack()
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = tile
    mat.node_tree.links.new(tex.outputs[0],shader.inputs['Base Color'])


def export(good,objects):
    if 'cargo_piece' in objects[0]:
        groups = {}
        for obj in objects:
            groups.setdefault(obj['cargo_piece'], []).append(obj)
        budgets = {'Frame':5100, 'Wheel':3100, 'LegL':320, 'LegR':320} if good=='wheelbarrow' else {}
        parts = {key: join_piece(group, budgets.get(key,3000//len(groups))) for key,group in groups.items()}
    elif good == 'bottles':
        # Keep a pivot at each base so the game can lay the bottle down independently.
        tub = [o for o in objects if o.name.startswith('Tub ')]
        bottle = [o for o in objects if o not in tub]
        parts = {'Bottle': join_piece(bottle), 'Tub': join_piece(tub)}
    else:
        # Parked vehicles appear once per pile. Retain their wheels, grilles and railings.
        budget = {'mining_equipment':5400, 'personal_electronics':4800, 'home_appliances':4200, 'furniture':5200,
                  'silicon_wafer':4600, 'construction_equipment':8500, 'wagon':12000, 'flying_vehicles':9800, 'ship':18000, 'car':9000, 'locomotive':14000, 'wool':1250, 'legumes':14000, 'oilseed':14000, 'grains':14000, 'rice':14000, 'rebar_lorry':7200, 'rebar_pickup':4200}.get(good,3000)
        parts = {good: join_piece(objects, budget)}
    bounds = [(Vector(obj.bound_box[0]),Vector(obj.bound_box[6])) for obj in parts.values()]
    lo = Vector(min(a[i] for a,b in bounds) for i in range(3))
    hi = Vector(max(b[i] for a,b in bounds) for i in range(3))
    centre = (lo+hi)/2
    centre.z = lo.z
    dims = hi-lo
    factor = min(0.515/dims.x,0.48/dims.y,0.46/dims.z)
    if good == 'wheelbarrow':
        # The playable model is built in metres relative to the tray centre.
        centre = Vector((0,0,0))
        factor = 1.
    elif good in WORLD_SIZES:
        factor = WORLD_SIZES[good]/max(dims.x,dims.y)
    elif good == 'bottles':
        factor *= 0.7
    mat = bpy.data.materials.new(good)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    color = nodes.new('ShaderNodeVertexColor')
    color.layer_name = 'Color'
    shader = nodes['Principled BSDF']
    mat.node_tree.links.new(color.outputs[0],shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value = 0.24 if good in ('broken_glass','glass') else 0.68
    for (name,obj),(lower,upper) in zip(parts.items(),bounds):
        pivot = (lower+upper)/2
        pivot.z = lower.z
        if good == 'wheelbarrow':
            # Keep moving pieces local to the axle and the support bolts.
            pivot = Vector({'Frame':(0,0,0), 'Wheel':(0,-.51,.26),
                            'LegL':(-.28,.254,.568), 'LegR':(.28,.254,.568)}[name])
        for v in obj.data.vertices:
            v.co = (v.co-pivot)*factor
            if good == 'leather':
                # Double the hide area without stretching the thickness or the curled edges vertically.
                v.co.xy *= math.sqrt(2)
        obj.data.update()
        obj.location = (pivot-centre)*factor
        if good in CLEAR_WALLS:
            glass = bpy.data.materials['cargo_clear_wall']
            glass.use_nodes = True
            glass.surface_render_method = 'BLENDED'
            glass.use_backface_culling = True
            wall = glass.node_tree.nodes['Principled BSDF']
            wall.inputs['Base Color'].default_value = (.59,.79,.9,1)
            wall.inputs['Alpha'].default_value = .32 if good=='ultrapure_water' else .16
            wall.inputs['Roughness'].default_value = .17
            obj.data.materials[obj.data.materials.find('solid')] = mat
        else:
            obj.data.materials.append(mat)
        obj.name = obj.data.name = name
        obj.select_set(True)
    if good == 'leather':
        dims.xy *= math.sqrt(2)
    print('EXPORT',good,sum(len(o.data.polygons) for o in parts.values()),dims*factor,flush=True)
    sacks = good in ('flour','sugar')
    if sacks:
        burlap(parts[good],shader,mat)
    bpy.ops.export_scene.gltf(filepath=str(args.out/('loose_'+good+'.glb')),
                              use_selection=True,export_format='GLB',export_extras=False,
                              export_vertex_color='ACTIVE' if sacks else 'MATERIAL')
    if sacks:
        # Both prints share one external swatch in the game.
        sys.path.insert(0,str(TOOLS.parent))
        from dedupe_textures import read_glb, embedded_images, externalise, write_glb
        path = args.out/('loose_'+good+'.glb')
        doc, buf = read_glb(path)
        tile = args.out/'burlap.png'
        tile.write_bytes(embedded_images(doc,buf)[0][2])
        write_glb(path,*externalise(doc,buf,{0:tile.name}))

for good in args.goods or ['leather',*SCENES,*sorted(PARTS),*BOTTLES,*WORLD_SIZES]:
    print('BUILD',good,flush=True)
    export(good, build_scene(good) if good in SCENES or good=="leather" else build_part(good))
