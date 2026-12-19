"""Build with ./tools/asset-build silicon_freight --output <new directory> --execute.

Metres, chassis mounts at z=0, gate towards -Y. Each fill has its own surface
and silhouette. The steel body is shared by every nonempty lorry load.
"""
import math
from pathlib import Path
import random
import sys

import bpy

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'goods_icons')]
import game_export as kit
from fortification_builder import FortificationMesh, linear

WIDTH_FACTOR = 1.10  # Both the lower shell and the top opening, relative to the skid-mounted version.
FLOOR = .14
RISE = 1.48
BASE = (.78, 5.19)
FLARE = (.36, .35)


def ring(x, y, z, w, d):
    return [(x + a * w / 2, y + b * d / 2, z) for a, b in ((-1,-1), (1,-1), (1,1), (-1,1))]


def chassis(m):
    """Direct-mount chassis. The cab and all six rear wheels stay on the vehicle.

    The flatbed's three LOD meshes include its undercarriage. Replace those
    parts here, centred on the existing fifth wheel and axle locations.
    """
    iron, rail, silver, black = '34383B', '51555A', '828585', '22272A'
    # The coupling plate rests on the tractor's fifth wheel at 1.114 m.
    m.block(0, 5.2065, -.256, 1.16, .91, .062, iron, .085)
    m.post((0, 5.2065, -.32), (0, 5.2065, -.21), .061, black, sides=12)
    # The tractor's three coiled lines terminate at vehicle z=-3.741,
    # y=1.555. Their old sockets belonged to the removed flatbed headboard.
    # Fix the new socket bar to the frame so it stays clear of the sloped bin.
    bar = 5.8535
    m.block(0, 5.64, -.204, 1.24, .145, .19, iron, .018)
    for sign in (-1, 1):
        m.block(sign*.39, 5.76, -.142, .087, .363, .098, rail, .012)
        m.block(sign*.39, bar, -.061, .082, .066, .35, rail, .009)
        m.post((sign*.39, 5.63, -.062), (sign*.39, bar, .211), .031, silver, sides=6)
    m.block(0, bar, .097, .89, .062, .185, rail, .012, top=silver)
    m.block(0, bar+.034, .122, .724, .013, .131, iron)
    for sign in (-1, 1):
        for z in (.128, .25):
            m.post((sign*.39, bar+.029, z), (sign*.39, bar+.043, z), .016, silver, sides=6)
    for x, colour in ((-.25, 'BC4839'), (-.06, 'B8B6A8'), (.13, 'D5A044')):
        z = .185
        for a, b, radius, finish in ((.039,.050,.054,black), (.05,.069,.045,silver),
                                     (.069,.094,.039,colour)):
            m.post((x, bar+a, z), (x, bar+b, z), radius, finish, sides=10)
        # Align each boot with the downward tangent of the last coil.
        m.post((x,bar+.087,z+.003), (x+.002,bar+.118,z-.013), .024, black, tip=.021, sides=12)
        # Short fixed returns bend under the carrier into the chassis.
        y = bar-.086
        run = [(x,bar-.025,z), (x,y,z), (x,y-.042,z-.042), (x,y-.042,-.049),
               (x,y-.09,-.1), (x,5.68,-.1)]
        for a, b in zip(run, run[1:]):
            m.post(a, b, .016, black, sides=8)
    for sign in (-1, 1):
        x = sign*.54
        # Shallow rails clear the tractor. Deeper sections carry the rear bogie.
        m.block(x, .04, -.21, .089, 11.35, .192, iron)
        m.block(x, .04, -.222, .172, 11.35, .039, rail)
        m.block(x, -2.265, -.428, .092, 6.74, .23, iron)
        m.block(x, -2.265, -.446, .172, 6.74, .038, rail)
        m.solid([ring(x, 1.04, -.428, .09, .16), ring(x, 1.31, -.21, .09, .70)], iron)
        # The side guards hang from the chassis, with no platform behind them.
        for y in (-1.16, .87, 2.90):
            m.block(sign*.858, y, -.275, .66, .068, .103, rail)
            m.block(sign*1.155, y, -.94, .065, .068, .65, rail)
        for z in (-.94, -.607):
            m.block(sign*1.19, .87, z, .067, 4.22, .083, rail, .013, top=silver)
        m.block(sign*1.225, .87, -.604, .009, .24, .046, 'CC8A32')
        # Bumper brackets, rear lamps and mud flaps behind the last axle.
        m.block(x, -5.57, -.855, .121, .113, .679, rail)
        m.block(sign*1.023, -5.432, -1.091, .48, .035, .889, black, .012)
        m.block(sign*.977, -5.69, -.41, .476, .146, .198, black, .025)
        for offset, colour in [(-.143, 'DFDED4'), (0, 'BA3930'), (.143, 'E39932')]:
            m.block(sign*(.977+offset), -5.772, -.382, .126, .031, .142, colour, .009)
    m.block(0, -5.71, -.894, 2.35, .113, .132, silver, .024)
    m.block(0, -5.645, -.333, 2.39, .119, .104, rail)
    for i in range(-4, 5):
        # Individual saddles carry the flared ribs directly over the rails.
        depth = .076 if i >= 3 else .116  # keep clear of the tractor mudguards
        m.block(0, i*1.28, -depth, 2.45, .183, depth, rail, .022)
        m.block(0, i*1.28, -depth-.003, 2.49, .224, .023, iron, .014)
    for sign in (-1, 1):
        # Narrow folded guards cover the tyres without restoring a full-width platform.
        m.block(sign*1.021, -3.52, -.166, .506, 3.85, .027, rail, .043)
        m.block(sign*1.266, -3.52, -.202, .025, 3.81, .059, iron)
        for i in (-4, -3, -2):
            m.block(sign*1.014, i*1.28, -.16, .354, .125, .052, iron)
    for y in (2.2065-4.44, 2.2065-5.73, 2.2065-7.02):
        m.post((-1.04, y, -.788), (1.04, y, -.788), .079, iron, sides=12)
        for sign in (-1, 1):
            x = sign*.54
            m.block(x, y, -.792, .198, .268, .364, black, .037)
            m.block(x, y, -.669, .222, .907, .058, rail, .045)
            m.post((x, y+.319, -.636), (x, y+.319, -.409), .134, black, sides=12)
            m.post((x, y-.10, -.722), (x, y-.432, -.418), .049, silver)


def hopper():
    steel, shade, frame, bright = '565D64', '373F45', '71777A', '95928B'
    rust, amber = '976C49', 'F6AE33'
    m = FortificationMesh()
    m.block(0, 0, .045, 1.69, 10.53, FLOOR - .045, shade)
    rng = random.Random(619)
    def patch(points, colour):
        start = len(m.vertices)
        m.vertices.extend(points)
        m.face(tuple(range(start, start+len(points))), colour)

    for sign in (-1, 1):
        # Inner shell flares on all four faces. Lower rails sit on the chassis saddles.
        x, y = BASE
        X, Y = x + FLARE[0], y + FLARE[1]
        top = FLOOR + RISE
        m.solid([ring(sign*(x+.03), 0, FLOOR, .06, 2*y+.12),
                 ring(sign*(X+.03), 0, top, .06, 2*Y+.12)], steel)
        m.solid([ring(0, sign*(y+.03), FLOOR, 2*x, .06),
                 ring(0, sign*(Y+.03), top, 2*X, .06)], '62666A')
        m.block(sign*.77, 0, 0, .19, 10.56, .15, frame, .015)
        m.block(sign*1.17, 0, top-.055, .18, 11.28, .13, frame, .025, top=bright)
        m.block(sign*1.254, 0, top+.041, .017, 11.22, .023, 'A29C8E')
        m.block(0, sign*5.555, top-.055, 2.18, .17, .13, frame, top=bright)
        for _ in range(116):
            cy = rng.uniform(-5.45, 5.45)
            w = rng.uniform(.013,.175)
            colour = rng.choice(('65554B','757571','BFB7A8'))
            patch(ring(sign*rng.uniform(1.106,1.23), cy, top+.077, rng.uniform(.015,.037), w), colour)
        for i in range(-4, 5):
            # Web, cap, brace and two anchor bolts on a separate foot plate.
            by, ty = i*1.28, i*1.375
            m.solid([ring(sign*.878, by, .12, .11, .128),
                     ring(sign*1.219, ty, top-.05, .075, .128)], frame)
            m.solid([ring(sign*.929, by, .128, .017, .147),
                     ring(sign*1.251, ty, top-.05, .017, .147)], '878983')
            m.block(sign*1.036, by, 0, .39, .345, .043, frame, .025)
            m.solid([ring(sign*1.016, by, .04, .32, .164),
                     ring(sign*.954, by+.024*i, .415, .09, .164)], '606972')
            m.post((sign*1.153, by, .111), (sign*1.186, by, .124), .029, bright, sides=6)
            for j in (-1, 1):
                m.post((sign*1.15, by+j*.124, .042), (sign*1.15, by+j*.124, .07), .024, bright, sides=6)
            if i < 4:
                cy = by + .64 + .024*i
                m.block(sign*.902, cy, .335, .04, .217, .085, shade)
                m.block(sign*.929, cy, .347, .018, .174, .055, amber)
        # Broken streaks on the outside skin, following the slope of the panel.
        for _ in range(163):
            z = rng.uniform(.17, 1.48)
            h = rng.uniform(.004, .023)
            cy = rng.uniform(-5.07, 5.07)
            width = rng.uniform(.015, .265)
            x = sign * (.842 + (z-FLOOR)*FLARE[0]/RISE)
            end = x + sign*h*FLARE[0]/RISE
            patch([(x, cy-sign*width*.5, z), (x, cy+sign*width*.5, z),
                   (end, cy+.017+sign*width*.275, z+h), (end, cy+.017-sign*width*.275, z+h)],
                  rng.choice((rust, '737170', '66686A', '434D55')))
        # Tailgate frame, hinge pins, keeper and latch handle.
        m.solid([ring(sign*.714, -5.275, .16, .15, .076),
                 ring(sign*1.067, -5.623, 1.58, .15, .083)], frame)
        for j in (-1, 1):
            m.block(sign*.727+j*.089, -5.649, 1.435, .047, .102, .234, bright, .01)
        m.post((sign*.727-.155, -5.706, 1.578), (sign*.727+.155, -5.706, 1.578), .036, shade)
        m.post((sign*.727-.064, -5.706, 1.578), (sign*.727+.064, -5.706, 1.578), .068, frame)
        m.block(sign*.871, -5.431, .649, .303, .09, .085, bright, .012)
        m.post((sign*.969, -5.47, .70), (sign*.83, -5.427, .38), .025, shade)
        m.post((sign*.969, -5.482, .70), (sign*.969, -5.51, .70), .038, frame)
    m.block(0, -5.285, .145, 1.57, .12, .135, frame)
    m.block(0, -5.626, 1.428, 2.13, .093, .143, frame)
    m.solid([ring(0, -5.29, .246, .35, .043), ring(0, -5.588, 1.439, .52, .048)], '6E7273')
    # Widen the body and its fittings together, leaving the running gear at stock width.
    m.vertices = [(x*WIDTH_FACTOR, y, z) for x, y, z in m.vertices]
    chassis(m)
    b = kit.Builder()
    b.wound = True
    b.sharp_deg = 1
    for face, colour in zip(m.faces, m.finishes, strict=True):
        points = [m.vertices[i] for i in face]
        rgb = tuple(linear(colour[i:i+2]) for i in (0,2,4))
        shades = []
        for _, _, z in points:
            light = .51 + .42*max(0., min(z/1.5, 1.)) if colour != amber else 1.
            shades.append(tuple(c*light for c in rgb) + (1.,))
        b.face(points, shades)
    return b.finish('ore_hopper', 1.)


def load(kind, step, *, good='silicon', seed=817, fragment=kit.silicon_chunk, size_scale=1.,
         tones=((34,38,57),(41,49,70),(55,60,85),(40,47,65)), density=1., fine_surface=None):
    """A low irregular core closes gaps between the individual surface pieces."""
    lorry = kind == 'lorry'
    rnd = random.Random(seed + step)
    b = kit.Builder()
    b.wound = True
    b.sharp_deg = 76 if good in ('starch_roots','sugar_beets') else 1
    if fine_surface:
        b.sharp_deg = 58
    level = (.26, .605, .95, 1.265)[step] if lorry else (.032, .116, .222, .292)[step]
    if lorry:
        wx, wy = [a + delta * (level-.04)/RISE - .012 for a, delta in zip(BASE, FLARE)]
        wx *= WIDTH_FACTOR
        nx, ny = 13, 62
    else:
        wx, wy = (.577, .746, .79, .79)[step], (.75, .953, 1.03, 1.03)[step]
        nx, ny = 14, 19

    nx, ny = round(nx*density), round(ny*density)

    def surface(u, v):
        # Eccentric ridge with several crests along the length of the trailer.
        ridge = max(0, 1-abs(u-.08*math.sin(v*8))**1.3) * (1-abs(v)**3)
        wave = .82 + .14*math.cos(v*13+u) + .09*math.sin(v*23-u*3)
        if fine_surface:
            # A broader, softer crest at each pour of fine material, with a shallow saddle between pours.
            ridge = max(0, 1-abs(u-.14*math.sin(5*v))**1.35)*(1-v**4)
            wave = (1.13+.37*math.sin(10*v+.4)+.12*math.cos(18*v+u)) if lorry else (1.23-.31*v)
        x, y = wx*u, wy*v
        if lorry:
            return (x, y, FLOOR + level + .275*ridge*wave)
        arch = kit.loads.arch_height(1.4-y)
        if step == 0:
            # A small pour forms a rounded mound between the wheel arches.
            x = .46*u*math.sqrt(1-.7*v*v)
            y *= math.sqrt(1-.7*u*u)
        elif step == 1:
            # Curve around both arch shoulders and round off the ends of a small load.
            stretch = min(1., max(0., (abs(.025+y)-.47)*4.5))
            x = u * (.46+(wx-.46)*stretch) * (1-.38*abs(v)**5)
        return (x, y, max(arch+.03 if abs(x)>.47 else 0, level + (.154+.014*step)*ridge*wave))

    grid = {}
    for i in range(nx+1):
        for j in range(ny+1):
            u = i if i in (0,nx) else i+rnd.uniform(-.34,.34)
            v = j if j in (0,ny) else j+rnd.uniform(-.34,.34)
            x, y, z = surface(2*u/nx-1, 2*v/ny-1)
            jitter = rnd.uniform(-.003,.003) if fine_surface else rnd.uniform(-.025,.034)
            grid[i,j] = (x, y, z+jitter)
    for i in range(nx):
        for j in range(ny):
            corners = [grid[i,j],grid[i+1,j],grid[i+1,j+1],grid[i,j+1]]
            if rnd.random() < .5:
                corners = corners[1:]+corners[:1]
            for tri in (corners[:3], corners[2:]+corners[:1]):
                if fine_surface:
                    fine_surface(b,rnd,tri,tones)
                else:
                    b.face(tri, kit.lin(rnd.choice(tones)))
    edge = ([grid[i,0] for i in range(nx)] + [grid[nx,j] for j in range(ny)] +
            [grid[i,ny] for i in range(nx,0,-1)] + [grid[0,j] for j in range(ny,0,-1)])
    def foot(point):
        x, y, _ = point
        if lorry:
            return (x*(BASE[0]*WIDTH_FACTOR-.01)/wx, y*(BASE[1]-.01)/wy, FLOOR)
        return (x, y, kit.loads.arch_height(1.4-y) if abs(x)>.47 else 0)
    for p, q in zip(edge, edge[1:]+edge[:1]):
        b.face([foot(p), foot(q), q, p], kit.lin((50,56,78) if good == "silicon" else tones[0]))

    # Stratified scatter plus larger fragments along the ridge. Keep the
    # actual hulls inside the tapered walls, including at the lowest level.
    for k in range(nx*ny if fragment else 0):
        u = 2*(k%nx+rnd.random())/nx-1
        v = 2*(k//nx+rnd.random())/ny-1
        size = rnd.uniform(.125,.277) if lorry else rnd.uniform(.072,.171)
        if good in ('starch_roots','sugar_beets'):
            # Tubers vary less than broken rock and never form boulder-sized pieces.
            size = rnd.uniform(.15,.252) if lorry else rnd.uniform(.105,.167)
        elif abs(u)<.56 and abs(v)<.93 and rnd.random()<.18:
            size = rnd.uniform(.34,.51) if lorry else rnd.uniform(.18,.264)
        size *= size_scale
        x, y, z = surface(u*(1-.61*size/wx), v*(1-.61*size/wy))
        if not lorry and step<2 and abs(y+.025)<.45+size*.6:
            x = min(.475-.6*size, abs(x))*math.copysign(1,x)
        lower = FLOOR if lorry else (kit.loads.arch_height(1.4-y) if abs(x)+size*.6>.47 else 0)
        fragment(b, rnd, (x,y,max(lower,z-size*.2)), size, 0)
    return b.finish('%s_%s_%d' % (good, kind, 25*(step+1)), 1.)


def export(obj, out):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=str(out/(obj.name+'.glb')), export_format='GLB',
                              use_selection=True, export_vertex_color='MATERIAL')


def build(out):
    kit.export_goods(out, ['silicon'])
    for name in ('silicon', 'ore_hopper', 'silicon_pickup', 'silicon_lorry'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        if name == 'silicon':
            kit.silicon_heap(0).finish(name, 1.)
        elif name == 'ore_hopper':
            export(hopper(), out)
        else:
            for step in range(4):
                obj = load(name.split('_')[1], step)
                export(obj, out)
                obj.hide_render = step < 3
                obj.hide_set(step < 3)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(name+'.blend')), compress=True)


if __name__ == '__main__':
    build(Path(sys.argv[sys.argv.index('--output')+1]))
