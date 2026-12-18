"""Loose pickup and hopper fills. Build a single good with tools/asset-build <good>_freight."""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import silicon_freight as carrier
from silicon_freight import kit


def tint(rgb, value):
    return kit.lin(tuple(min(255, c*value) for c in rgb))


def rock(rnd, points, depth=.83, height=.78):
    spec = dict(shape='broken', points=(points, points), size=(1., depth, height))
    return kit.lump_shape(rnd, spec, 0)[0]


def hematite(rnd):
    # Iron oxide rubble with occasional dark ore seams and weathered ochre faces.
    base = rnd.choice(((147,65,43), (183,87,52), (120,58,45), (155,78,52), (94,65,59)))
    for face, normal in rock(rnd, 15):
        tone = rnd.choice(((76,52,50), (199,116,67))) if rnd.random()<.13 else base
        yield face, tint(tone, .79+.29*normal.z)


def slag(rnd):
    # Vesicles interrupt the clinker surface. Small exposed patches of glass
    # and iron oxide pick up the colours from the old slag pile.
    tones = kit.SLAG_HEAP['tones']
    base = rnd.choice(((56,54,55), (44,49,52), (71,68,62), tones['glass_side']))
    for face, normal in rock(rnd, 14, .94, .86):
        colour = tint(base, .93+.20*normal.z)
        if normal.z>.25 and rnd.random()<.18:
            colour = tint(rnd.choice((tones['glass'],tones['crack'],tones['glass'])), .92)
        if normal.z>.52 and len(face)==3 and rnd.random()<.41:
            centre = sum(face, Vector())/3
            inner = [centre.lerp(p,.37)-normal*.034 for p in face]
            for i in range(3):
                yield [face[i-1],face[i],inner[i],inner[i-1]], colour
            yield inner, kit.lin((23,25,26))
        else:
            yield face, colour


def ferrochrome(rnd):
    # A pale chrome fracture with an abrupt shift from a reflective face to
    # a gunmetal facet. Vary the cleavage direction between individual pieces.
    tones = kit.BULK_LUMPS['ferrochrome']['tones']
    reflection = Vector((rnd.uniform(-.8,.8),rnd.uniform(-.8,.8),1)).normalized()
    for face, normal in rock(rnd, 12, .76, .65):
        shine = reflection.dot(normal)
        if shine > .78:
            yield face, tint((178,191,204),rnd.uniform(.84,1.08))
        elif shine > .36:
            yield face, tint(tones['top'],rnd.uniform(.84,1.05))
        else:
            yield face, tint(tones['side'],.64+.26*normal.z)


def ferromanganese(rnd):
    # Squat rounded briquettes with a narrow pressed rim, like the icon.
    spec = kit.BULK_LUMPS['ferromanganese']
    depth = rnd.uniform(.56,.76)
    def curve(val):
        return math.copysign(abs(val)**spec['round'], val)
    outline = [(.5*curve(math.cos(i*math.pi/4)), depth*.5*curve(math.sin(i*math.pi/4))) for i in range(8)]
    rings = [[(x*s,y*s,z) for x,y in outline] for s,z in ((.72,0),(1,.22),(.82,.395))]
    tone = rnd.choice(((109,93,102), (98,86,93), spec['tones']['top'], (118,108,104)))
    yield rings[0][::-1], kit.lin(spec['tones']['side'])
    for i in range(8):
        for j, k in ((0,.6),(1,rnd.uniform(.91,1.27))):
            yield [rings[j][i-1],rings[j][i],rings[j+1][i],rings[j+1][i-1]], tint(tone,k)
        yield [rings[2][i-1], rings[2][i], (0,0,.435)], tint(tone,.96)


def tube(sides, height, inner, colour, *, horizontal=False):
    # Open bores and exposed cut ends remain legible among overlapping pieces.
    def circle(radius, z):
        for i in range(sides):
            x, y = radius*math.cos(math.tau*i/sides), radius*math.sin(math.tau*i/sides)
            yield (z,y,-x) if horizontal else (x,y,z)
    a,b,c,d = [list(circle(r,h)) for r,h in ((.5,0),(.5,height),(inner,height),(inner,0))]
    for p,q,k in ((a,b,.91),(b,c,1.32),(c,d,.43),(d,a,1.1)):
        for i in range(sides):
            yield [p[i-1],p[i],q[i],q[i-1]], tint(colour,k)


def plate(outline, h, base, edge):
    lower = [(x,y,0) for x,y in outline]
    upper = [(x,y,h) for x,y in outline]
    yield upper, kit.lin(base)
    yield lower[::-1], tint(base,.63)
    for i in range(len(outline)):
        yield [lower[i-1],lower[i],upper[i],upper[i-1]], kit.lin(edge)


def scrap(rnd):
    base = rnd.choice(((139,68,34),(87,55,41),(92,86,72),(44,62,66),(142,88,54)))
    roll = rnd.random()
    if roll < .22:
        yield from tube(7, rnd.uniform(1.55,2.95), .36, base, horizontal=True)
    elif roll < .57:
        # Reuse the torn sheet profile and punched holes from the scrap kit.
        faces, _ = kit.scrap_sheet(rnd, 1, kit.SCRAP_PIECES['sheet'])
        for face, (top,side) in faces:
            yield face, top if top == kit.OPENING else tint(base, rnd.uniform(.79,1.05))
    else:
        w = rnd.uniform(.126,.35)
        yield from plate([(-.5,-w),(.51,-w),(.46,w),(-.5,w)], .11, base, (58,47,41))
        # A torn flange along one of the long sides.
        yield from plate([(-.5,-w),(.51,-w),(.51,-w+.055),(-.5,-w+.055)], .31,
                         (169,105,64), base)


def alloy_scrap(rnd):
    # Non-ferrous offcuts, with bright saw cuts, machined collars and gear segments.
    base = rnd.choice(((125,142,146),(140,149,155),(133,106,69),(153,122,82),(86,99,109)))
    roll = rnd.random()
    if roll<.28:
        yield from tube(9,rnd.uniform(.18,.49),rnd.uniform(.215,.36),base)
    elif roll<.41:
        faces, _ = kit.scrap_gear(rnd, 1, kit.SCRAP_PIECES['gear'])
        for face, _ in faces:
            yield face, tint(base,1.04 if len(face)>4 else .74)
    else:
        # Sawed billets. Two bright cut faces with a darker, brushed side.
        w = rnd.uniform(.115,.238)
        cut = rnd.uniform(-.17,.17)
        for i, (face, colour) in enumerate(plate([(-.5,-w),(.5,-w),(.5+cut,w),(-.5,w)], .235, base, (78,96,104))):
            yield face, tint(base,1.32) if i in (2,4) else colour


def broken_glass(rnd):
    # Frosted green cullet with bright fracture edges and pointed slivers.
    # Use opaque facets to avoid sorting hundreds of overlapping transparent shards.
    base = rnd.choice(((112,172,165),(100,161,178),(140,189,187),(61,109,121),(108,152,140)))
    width = rnd.uniform(.11,.43)
    outline = [(-.55,-width),(.54,rnd.uniform(-width,.07)),(rnd.uniform(-.41,.24),width)]
    if rnd.random()<.44:
        outline.append((-.49,width*.65))
    for i,(face,colour) in enumerate(plate(outline,rnd.uniform(.051,.124),base,(179,235,225))):
        if i==0 and rnd.random()<.17:
            colour = kit.lin((195,238,240))
        yield face, colour


MATERIALS = {
    # Fragment, seed, size multiplier, grid density, shadow and interstitial colours.
    'hematite': (hematite, 101, 1.12, .86, ((78,39,31),(110,52,35),(133,68,48),(97,53,44))),
    'slag': (slag, 149, 1.17, .84, ((32,31,32),(47,44,40),(42,47,48),(54,54,52))),
    'ferrochrome': (ferrochrome, 183, 1.04, .94, ((61,71,80),(69,81,102),(93,104,117),(103,108,125))),
    'ferromanganese': (ferromanganese, 207, 1.17, .80, ((53,43,47),(71,57,65),(74,66,70),(59,53,60))),
    'scrap': (scrap, 226, 1.4, .73, ((57,42,38),(93,62,45),(52,50,49),(83,77,68))),
    'alloy_scrap': (alloy_scrap, 302, 1.22, .77, ((66,74,76),(84,80,69),(93,102,108),(74,85,93))),
    'broken_glass': (broken_glass, 354, .95, 1.22, ((35,85,88),(80,141,137),(49,109,120),(98,159,157))),
}


def scatter(make_piece):
    def fragment(builder, rnd, centre, size, lod):
        # Normalise each fragment after rotation, so even long cut-offs stay
        # within the measured clearance between this sample and the wall.
        faces = list(make_piece(rnd))
        turn = Euler((rnd.uniform(-.38,.38), rnd.uniform(-.42,.42), rnd.uniform(-math.pi,math.pi))).to_matrix()
        faces = [([turn @ Vector(p) for p in face], c) for face, c in faces]
        axes = list(zip(*(p for face, _ in faces for p in face)))
        lo = Vector(tuple(map(min, axes)))
        span = Vector(tuple(map(max, axes))) - lo
        origin = lo + Vector((span.x*.5,span.y*.5,0))
        scale = min(1.10/max(span.x,span.y), .76/span.z)
        for face, colour in faces:
            points = [(p-origin)*scale for p in face]
            shades = [tuple(c*min(1.08,.51+p.z*1.13) for c in colour[:3])+(1.,) for p in points]
            builder.face([p*size+Vector(centre) for p in points], shades)
    return fragment


def build(good, out):
    make_piece, seed, size, density, tones = MATERIALS[good]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for vehicle in ('pickup','lorry'):
        for step in range(4):
            obj = carrier.load(vehicle, step, good=good, seed=seed, fragment=scatter(make_piece),
                               size_scale=size, density=density, tones=tones)
            carrier.export(obj, out)
            obj.hide_render = vehicle != 'lorry' or step != 3
            obj.hide_set(obj.hide_render)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(good+'_freight.blend')), compress=True)


if __name__ == '__main__':
    build(sys.argv[sys.argv.index('--kind')+1], Path(sys.argv[sys.argv.index('--output')+1]))
