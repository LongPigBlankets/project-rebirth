"""The grade 1 conveyor splitter: a turntable in one 2 x 2 m tile, from the straight belts' own materials.
blender -b --factory-startup --python-exit-code 1 --python tools/blender/conveyor_splitter_builder.py -- --output DIR [--render PNG]

After .asset-image/concepts/steelworks-g1/conveyor_splitter_g1-v1.png: a short roller trough on an excavator's slewing ring takes
a load from any side, turns, and lets it out on another. Meshes: `splitter_*` stands still, `table_*` turns about the middle
(scripts/conveyor_splitter.gd), `load_*` is a heap of loose goods that lies on the table while there are any.
Axes are Godot's: X east, Y up, Z south. The table's trough runs along Z. Every edge meets a belt at 0.80 m.
"""
import argparse, json, math, random, sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parent))
import conveyor_piece_builder as P
import flat_conveyor_builder as F
from workshop_mesh import Build

TOP, DECK, GEAR, RIM = .80, .78, .80, .84   # belt height; radius of the deck, the gear and its teeth
SIDES = {'near': 48, 'medium': 24, 'far': 12}
KIND = 'flat_conveyor_g1_single_splitter'


def new(name, lod):
    random.seed(77); col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    return col, Build(lod, col, F.M['steel'], None)


def turned(b, name, parts, angle):
    """Turns what was just built a quarter at a time round the middle."""
    c, s = math.cos(angle), math.sin(angle)
    for ob in parts:
        for v in ob.data.vertices: v.co.x, v.co.y = v.co.x*c-v.co.y*s, v.co.x*s+v.co.y*c


def prism(b, name, outline, y0, y1, mat):
    """A flat plate; `outline` is [(x, z)] going round anticlockwise as seen from above (Z south)."""
    n = len(outline); verts = [(x, y0, z) for x, z in outline]+[(x, y1, z) for x, z in outline]
    return b.mesh(name, verts, [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], mat)


def ring(b, name, y0, y1, r0, r1, n, mat):
    verts = [(r*math.cos(math.tau*i/n), y, -r*math.sin(math.tau*i/n)) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1)) for i in range(n)]
    return b.mesh(name, verts, [(k*n+i, k*n+(i+1) % n, (k+1) % 4*n+(i+1) % n, (k+1) % 4*n+i) for k in range(4) for i in range(n)], mat)


def gear(b, name, y0, y1, r, tip, teeth, mat, x=0, z=0, turn=0):
    outline = []
    for i in range(teeth):
        for f, rad in ((-.30, r), (-.16, tip), (.16, tip), (.30, r)):
            a = math.tau*(i+f+turn)/teeth; outline.append((x+rad*math.cos(a), z-rad*math.sin(a)))
    return prism(b, name, outline, y0, y1, mat)


def fixed(lod):
    col, b = new('splitter_'+lod, lod); m = F.M; near = lod == 'near'
    for side in range(4):
        before = set(col.objects)
        # The frame, a square of timber strapped with iron, open in the middle for the ring.
        b.box('Frame_beam', (0, .61, .930), (1.72, .20, .11), m['wood'])
        # A plate carries each load over the gap between the belt and the table. Its inner edge follows the table.
        n = max(4, SIDES[lod]//4); w = .455; r = .80; a0 = math.asin(w/r)
        arc = [(r*math.sin(a0-2*a0*i/n), r*math.cos(a0-2*a0*i/n)) for i in range(n+1)]
        prism(b, 'Transfer_plate', [(-w, .912), (w, .912)]+arc, .782, .7985, m['steel'])
        b.cyl('Edge_roller', (0, .770, .950), .030, .90, m['steel'], axis='x')
        b.box('Edge_lip', (0, .7975, .991), (.98, .005, .018), m['iron'])
        b.box('Edge_angle', (0, .752, .996), (.98, .086, .008), m['iron'])
        for x in (-.475, .475):
            b.box('Plate_bracket', (x, .745, .935), (.035, .10, .12), m['iron'])
            b.box('Entry_guide', (x*1.055, .81, .915), (.045, .10, .16), m['iron'])
        if lod != 'far':
            for x in (-.70, .70): b.box('Frame_iron_band', (x, .61, .930), (.07, .212, .122), m['iron'])
        # Corner leg.
        b.box('Support_leg', (.87, .31, .87), (.14, .62, .14), m['wood']); b.box('Ground_shoe', (.87, .028, .87), (.22, .055, .22), m['iron'])
        b.box('Corner_plate', (.87, .725, .87), (.23, .03, .23), m['iron'])
        turned(b, '', set(col.objects)-before, side*math.pi/2)
    # Two crossed girders hold the fixed half of the slewing ring.
    b.box('Cross_girder', (0, .455, 0), (1.90, .11, .13), m['iron']); b.box('Cross_girder', (0, .455, .4825), (.13, .11, .835), m['iron']); b.box('Cross_girder', (0, .455, -.4825), (.13, .11, .835), m['iron'])
    ring(b, 'Slewing_ring_fixed', .51, .575, .42, .56, SIDES[lod], m['alloy'])
    # North-east: the motor stands on its corner and turns the ring through a pinion.
    x, z = .672, -.672
    gear(b, 'Pinion', .585, .655, .095, .125, 9, m['steel'], x, z, .5)
    prism(b, 'Motor_plate', [(.60, -.60), (.60, -.86), (.86, -.86), (.86, -.60)][::-1], .705, .735, m['iron'])
    b.cyl('Motor_shaft', (x, .68, z), .025, .06, m['steel']); b.cyl('Gearbox', (x, .80, z), .095, .13, m['alloy'])
    b.cyl('Electric_motor', (x, .985, z), .098, .24, m['paint']); b.cyl('Motor_cap', (x, 1.125, z), .088, .04, m['alloy'])
    if near:
        for i in range(12):
            a = math.tau*i/12; b.box('Motor_fin', (x+.102*math.cos(a), .985, z+.102*math.sin(a)), (.016, .20, .016), m['paint'])
    if lod != 'far': b.box('Terminal_box', (x+.105, 1.0, z-.05), (.07, .10, .09), m['alloy'])
    # South-west: one lever for each way out.
    b.box('Lever_box', (-.845, .865, .845), (.24, .25, .24), m['yellow']); b.box('Lever_quadrant', (-.845, 1.0, .845), (.20, .02, .20), m['iron'])
    for i in range(4):
        x, lean = -.905+.04*i, (-.05, .05, .05, -.05)[i]
        b.beam('Lever', (x, .99, .845), (x, 1.17, .845+lean), .016, m['steel'])
        if lod != 'far': b.box('Lever_grip', (x, 1.18, .845+lean), (.026, .05, .026), m['black'])
    # Yellow posts keep a barrow or a boot out of the turning table.
    for x, z in ((.87, .87), (-.87, -.87)):
        b.box('Guard_post', (x, .90, z), (.13, .33, .13), m['yellow'])
        if lod != 'far': b.box('Guard_cap', (x, 1.072, z), (.145, .015, .145), m['iron'])
    return col


def table(lod):
    col, b = new('table_'+lod, lod); m = F.M; n = SIDES[lod]
    if lod == 'far': b.cyl('Slewing_ring', (0, .62, 0), RIM-.02, .07, m['alloy'])
    else: gear(b, 'Slewing_ring', .585, .655, GEAR, RIM, 60, m['alloy'])
    b.cyl('Ring_drum', (0, .555, 0), .40, .06, m['alloy']); b.cyl('Table_drum', (0, .675, 0), .45, .042, m['iron'])
    outline = [(DECK*math.cos(math.tau*i/n), -DECK*math.sin(math.tau*i/n)) for i in range(n)]
    prism(b, 'Table_deck', outline, .695, .725, m['iron'])
    step = .078 if lod != 'far' else .16; count = int(.70/step)
    for i in range(-count, count+1):
        z = i*step; w = min(.445, math.sqrt((DECK-.01)**2-(abs(z)+.03)**2)); b.cyl('Table_roller', (0, .770, z), .030, 2*w, m['steel'], axis='x')
    for sign in (-1, 1):
        b.box('Table_board', (sign*.490, .840, 0), (.045, .23, 1.10), m['orange'])
        if lod != 'far':
            for z in (-.42, 0, .42): b.box('Board_strap', (sign*.518, .800, z), (.012, .19, .07), m['iron']); b.box('Board_foot', (sign*.545, .731, z), (.06, .012, .07), m['iron'])
    return col


def load(lod):
    """A heap between the boards, 16 cm at its crest."""
    col, b = new('load_'+lod, lod); a, c = {'near': (12, 9), 'medium': (8, 7), 'far': (4, 5)}[lod]; verts, faces = [], []
    for i in range(a+1):
        z = -.52+1.04*i/a
        for j in range(c):
            x = -.462+.924*j/(c-1); edge = max(0, 1-(z/.52)**2)*max(0, 1-(x/.60)**2)
            verts.append((x, .802+.165*edge**.7*(1+random.uniform(-.13, .13)), z))
    for i in range(a):
        for j in range(c-1): faces.append((i*c+j, (i+1)*c+j, (i+1)*c+j+1, i*c+j+1))
    b.mesh('Heap', verts, faces, F.M['black']); return col


def check(parts):
    """Nothing leaves the tile, what turns clears what stands still, and all that carries is level with the belts."""
    for name, col in parts.items():
        for ob in col.objects:
            for v in ob.data.vertices:
                x, y, z = v.co.x, v.co.z, -v.co.y; r = math.hypot(x, z)
                assert abs(x) <= 1.0005 and abs(z) <= 1.0005 and -.001 <= y <= 1.25, (name, ob.name, x, y, z)
                if name == 'table': assert r <= RIM+.001 and (y < .70 or r <= .7955), (ob.name, r, y)
                if name == 'splitter' and .70 < y: assert r >= .7955, ('in the way of the table', ob.name, r, y)
                if P.base(ob) in ('Table_roller', 'Edge_roller', 'Edge_lip', 'Transfer_plate'): assert y <= TOP+.0012, (ob.name, y)
    for ob in parts['splitter'].objects: # The gear's own height: only the pinion may reach in.
        if P.base(ob) == 'Pinion': continue
        ys = [v.co.z for v in ob.data.vertices]
        if min(ys) < .655 and max(ys) > .585:
            for v in ob.data.vertices: assert math.hypot(v.co.x, v.co.y) > RIM, ('cuts the gear', ob.name)


def main(out, picture):
    P.load_materials(); extra = {'yellow': ('Workshop_SafetyYellow', 'c89a1e'), 'paint': ('Conveyor_Splitter_Blue', '3f5f78')}
    for key, (name, tone) in extra.items(): F.M[key] = F.simple(name, tone, .62, .2)
    runtime, report = [], {}
    for lod in ('near', 'medium', 'far'):
        parts = {'splitter': fixed(lod), 'table': table(lod), 'load': load(lod)}; check(parts)
        for name, col in parts.items():
            bpy.ops.object.select_all(action='DESELECT'); obs = list(col.objects)
            for ob in obs: ob.select_set(True)
            bpy.context.view_layer.objects.active = obs[0]
            if len(obs) > 1: bpy.ops.object.join()
            ob = bpy.context.object; ob.name = ob.data.name = f'{name}_{lod}'; ob.data.calc_loop_triangles(); runtime.append(ob)
            report[ob.name] = (len(ob.data.loop_triangles), len(ob.data.materials))
    bpy.ops.object.select_all(action='DESELECT')
    for ob in runtime: ob.select_set(True)
    bpy.context.view_layer.objects.active = runtime[0]; out.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(out/(KIND+'.glb')), export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                              export_animations=False, export_vertex_color='NAME', export_vertex_color_name='Weathering')
    P.share_textures(out, [KIND]); print('CONVEYOR_SPLITTER', json.dumps(report))
    if picture: render(runtime, picture)


def render(runtime, picture):
    for ob in runtime: ob.hide_render = not ob.name.endswith('_near') or ob.name.startswith('load'); ob.rotation_euler.z = math.radians(35) if ob.name.startswith('table') else 0
    scene = bpy.context.scene; bpy.ops.mesh.primitive_plane_add(size=20)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam); scene.camera = cam
    cam.location = (3.1, -3.6, 3.4); cam.rotation_euler = (math.radians(56), 0, math.radians(41)); cam.data.lens = 55
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.5; sun.rotation_euler = (.7, .2, .9); scene.collection.objects.link(sun)
    scene.world = bpy.data.worlds.new('w'); scene.world.use_nodes = True; scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.7, .75, .8, 1); scene.world.node_tree.nodes['Background'].inputs[1].default_value = .7
    scene.render.engine = 'CYCLES'; scene.cycles.samples = 32; scene.render.resolution_x, scene.render.resolution_y = 1000, 800; scene.render.filepath = picture; bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--output', required=True); p.add_argument('--render', default='')
    a = p.parse_args(sys.argv[sys.argv.index('--')+1:]); main(Path(a.output).resolve(), a.render)
