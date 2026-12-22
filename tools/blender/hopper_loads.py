"""Loose pickup and hopper fills. Build a single good with tools/asset-build <good>_freight."""
import math
import random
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


def mixed_ore(rnd):
    # Weathering and barren matrix only. Cargo appearance cannot reveal assay.
    base = rnd.choice(((86,93,101), (88,80,75), (109,107,99), (69,74,84)))
    for face, normal in rock(rnd, 15, .79, .71):
        tone = (181,111,54) if rnd.random() < .115 else base
        yield face, tint(tone, .88+.28*normal.z)


def bauxite(rnd):
    # Orange fracture planes and pale chips on the four-rock Bauxite study.
    base = rnd.choice(((187,62,17), (216,86,25), (157,48,14), (198,75,20)))
    for face, normal in rock(rnd, 18, .93, .79):
        colour = (255,195,115) if normal.z > .58 and rnd.random() < .15 else base
        yield face, tint(colour, .82+.24*normal.z)


def veined_ore(rnd, stone, mineral, glint, *, fracture=0):
    """Cut a continuous coloured seam through each crag, including its top.
    Shared edge points use the same signed distance on neighbouring faces.
    """
    def split(poly, offset):
        low, high = [], []
        for i, (point, h) in enumerate(poly):
            prev, ph = poly[i-1]
            if min(ph, h) < offset < max(ph, h):
                edge = prev.lerp(point, (offset-ph)/(h-ph)), offset
                low.append(edge)
                high.append(edge)
            if h <= offset:
                low.append((point, h))
            if h >= offset:
                high.append((point, h))
        return low, high

    slope = rnd.uniform(-.7,.7)
    centre = rnd.uniform(-.13,.13)
    thickness = rnd.uniform(.055,.115)
    value = rnd.uniform(.82,1.09)
    for face, normal in rock(rnd, 14, .78, .62):
        patch = [(v, v.y+slope*v.x+.2*v.z-centre+fracture*math.sin(13*v.x+6*v.z))
                 for v in face]
        for height, colour in ((-thickness, stone), (.56*thickness, mineral),
                               (thickness, glint), (2, stone)):
            region, patch = split(patch, height)
            if len(region) >= 3:
                shade = (.8+.24*normal.z+.09*normal.x)*value
                yield [v for v,_ in region], tint(colour, shade)
            if not patch:
                break


def chromium_ore(rnd):
    yield from veined_ore(rnd, (68,75,93), (120,166,96), (204,215,174))


def cobalt_ore(rnd):
    yield from veined_ore(rnd, (55,84,133), (212,42,112), (255,153,181))


def copper_ore(rnd):
    yield from veined_ore(rnd, (168,63,22), (28,138,107), (164,215,161))


def gold_ore(rnd):
    # The recovered Pyrite illustration uses interlocked brass-coloured cubes.
    # Keep the smaller crystal rooted in its parent as the whole cluster turns.
    def crystal(centre, size, tilt):
        turn = Euler(tilt).to_matrix()
        h = size*.5
        points = [Vector(centre)+turn @ Vector((x,y,z)) for z in (-h,h)
                  for x,y in ((-h,-h),(h,-h),(h,h),(-h,h))]
        for indices, colour in [((0,3,2,1),(81,55,24)), ((4,5,6,7),(246,186,55)),
                                ((0,1,5,4),(172,112,32)), ((1,2,6,5),(95,69,37)),
                                ((2,3,7,6),(138,91,27)), ((3,0,4,7),(204,149,57))]:
            yield [points[i] for i in indices], tint(colour, rnd.uniform(.80,1.02))

    yield from crystal((0,0,0), .74, (.07,-.14,0))
    if rnd.random() < .79:
        yield from crystal((.31,.21,.34), rnd.uniform(.26,.43),
                           (rnd.uniform(-.5,.5),.22,rnd.uniform(-.6,.6)))
    if rnd.random() < .43:
        yield from crystal((-.28,-.31,.17), .32, (-.17,.26,.43))


def cassiterite(rnd):
    # The water in the icon marks the alluvial source. Only stones are hauled.
    if rnd.random() < .15:
        for face, normal in rock(rnd, 14, .78, .55):
            yield face, tint((179,108,40), .79+.22*normal.z)
        return
    base = rnd.choice(((87,46,32), (110,55,29), (79,42,36), (128,66,33)))
    for face, normal in rock(rnd, 13, .74, .95):
        colour = base
        if normal.z > .60:
            colour = (237,184,111) if rnd.random()<.26 else (166,88,43)
        elif normal.x > .42:
            colour = (53,35,38)
        yield face, tint(colour, rnd.uniform(.8,1.06))


def cleaved_crystals(rnd, foot, top, dark, light, glint, bevel):
    # Silver and galena share the clipped crystal shapes of ore_crystals.json.
    width = rnd.uniform(.31,.46)
    cuts = [rnd.uniform(.06,.24) for _ in range(4)]
    outline = []
    for i,(x,y) in enumerate(((.49,width),(-.49,width),(-.49,-width),(.49,-width))):
        sx, sy = math.copysign(1,x), math.copysign(1,y)
        ends = [(x,y-sy*cuts[i]),(x-sx*cuts[i],y)]
        outline.extend(ends if i%2==0 else reversed(ends))
    rise = rnd.uniform(.49,.79)
    skew = rnd.uniform(-.2,.2)
    base = [(x*.91,y*.91,0) for x,y in outline]
    shoulder = [(x,y,rise-.13+x*skew) for x,y in outline]
    cap = [(.85*x,.85*y,rise+x*skew) for x,y in outline]
    yield base[::-1], tint(foot,1)
    yield cap, tint(top,rnd.uniform(.75,1.04))
    for i in range(8):
        side = dark if i in (0,1,2,7) else light
        edge = glint if i in (3,5) else bevel
        yield [base[i-1],base[i],shoulder[i],shoulder[i-1]], tint(side,rnd.uniform(.75,1.08))
        yield [shoulder[i-1],shoulder[i],cap[i],cap[i-1]], tint(edge,rnd.uniform(.72,1))


def galena(rnd):
    yield from cleaved_crystals(rnd, (38,43,62), (162,160,165), (48,53,77),
                                (94,98,122), (237,218,180), (127,129,148))


def silver_ore(rnd):
    yield from cleaved_crystals(rnd, (62,78,103), (178,190,205), (90,106,139),
                                (146,155,174), (220,214,193), (173,181,197))


def ilmenite(rnd):
    # A broken, truncated crystal. The red planes are part of the fracture,
    # so turning the stone also turns its thin rust-coloured streaks.
    sides = rnd.choice((5,6))
    foot = []
    neck = []
    peak = []
    dx, dy = rnd.uniform(-.17,.17), rnd.uniform(-.1,.1)
    height = rnd.uniform(.5,.82)
    for i in range(sides):
        a = (i+rnd.uniform(-.14,.14))*math.tau/sides
        x,y = .56*math.cos(a), .45*math.sin(a)
        foot.append((x*.88,y*.88,0))
        neck.append((x,y,rnd.uniform(.11,.24)))
        peak.append((dx+x*.21,dy+y*.21,height+.1*x))
    yield foot[::-1], tint((24,28,39),1)
    yield peak, tint((187,184,172),.92)
    streak = rnd.randrange(sides)
    for i in range(sides):
        ore = rnd.choice(((44,47,53),(32,34,42),(64,67,75),(79,84,94)))
        a,b,c,d = neck[i-1],neck[i],peak[i],peak[i-1]
        yield (foot[i-1],foot[i],b,a), tint((36,40,50),rnd.uniform(.55,1.15))
        if i==streak or i==(streak+2)%sides:
            tip = Vector(a).lerp(Vector(d),rnd.uniform(.16,.38))
            yield (a,b,tip), tint((135,36,25),rnd.uniform(.72,1))
            yield (tip,b,c,d), tint(ore,.96)
        else:
            yield (a,b,c,d), tint((144,146,151) if i==(streak+1)%sides else ore,.94)


def lithium_ore(rnd):
    # A pale lilac matrix with plum seams. Cobalt's matrix is blue.
    base = rnd.choice(((181,113,163),(161,94,148),(197,134,177),(139,79,143)))
    yield from veined_ore(rnd, base, (103,57,121), (250,220,201))


def manganese_ore(rnd):
    # Warm grey host rock and a broad ochre vein, darker than copper ore.
    base = rnd.choice(((74,67,73),(87,78,82),(63,56,61),(97,86,88)))
    yield from veined_ore(rnd, base, (197,123,65), (239,199,148))


def embedded_shard(rnd, root, radius, height, lean, sides, tones, cap):
    # A crystal with a slanted break, rooted in the host matrix.
    theta = rnd.uniform(0,math.tau)
    base, shoulder, tip = [], [], []
    for i in range(sides):
        angle = theta+i*math.tau/sides
        dx = math.cos(angle)*radius
        dy = math.sin(angle)*radius*.78
        base.append(Vector(root)+Vector((dx,dy,0)))
        shoulder.append(Vector(root)+Vector((dx+.68*lean,dy,.68*height)))
        tip.append(Vector(root)+Vector((.57*dx+lean,.57*dy,height+.48*dx)))
    yield base[::-1], tint(tones[0],.75)
    for i in range(sides):
        tone = tones[i%len(tones)]
        yield (base[i-1],base[i],shoulder[i],shoulder[i-1]), tint(tone,rnd.uniform(.75,1))
        yield (shoulder[i-1],shoulder[i],tip[i],tip[i-1]), tint(tone,1.15)
    yield tip, tint(cap,rnd.uniform(.85,1.04))


def nickel_ore(rnd):
    # The Rebirth nickel study pairs green shards with a rust-red matrix.
    base = rnd.choice(((182,72,26),(135,50,24),(165,59,19)))
    for face, normal in rock(rnd, 16, .78, .50):
        yield face, tint(base,.84+.30*normal.z)
    green = ((22,77,45),(37,125,61),(72,159,62),(36,102,49),(27,98,55))
    yield from embedded_shard(rnd, (.02,0,.105), .23, rnd.uniform(.46,.74),
                              rnd.uniform(-.16,.19), 5, green, (172,216,90))
    if rnd.random()<.47:
        yield from embedded_shard(rnd, (-.19,-.1,.15), .11, .31, -.09,
                                  4, green, (147,197,76))


def rare_earth_ore(rnd):
    # Alternate the two specimens in the original illustration. The pale
    # columns are fluted along their length, the shorter ones break into
    # irregular planes with blue, violet and brass-coloured tarnish.
    if rnd.random()<.5:
        for face, normal in rock(rnd, 18, .54, .54):
            tone = rnd.choice(((73,86,108),(125,133,148),(106,115,132),
                               (57,97,141),(89,60,108),(175,130,49)))
            yield face, tint(tone,.83+.27*normal.z)
        return
    radius = rnd.uniform(.19,.32)
    phase = rnd.uniform(0,math.tau)
    left, right = [], []
    for i in range(12):
        a = phase+i*math.pi/6
        y = math.cos(a)*radius
        z = math.sin(a)*radius
        left.append((-.48+.24*z,y,z))
        right.append((.48-.3*y,y*.87,z*.87))
    yield left[::-1],tint((83,96,118),.85)
    yield right,tint((200,206,212),.96)
    for i in range(12):
        tone = ((98,109,126),(176,183,193),(127,144,164))[i%3]
        yield (left[i-1],left[i],right[i],right[i-1]), tint(tone,rnd.uniform(.79,1.06))


def tantalum_ore(rnd):
    # Narrow oxide streaks follow the long axis of the slate-blue blades.
    for face, normal in rock(rnd, 15, .88, .44):
        yield face, tint((197,167,115),.79+.29*normal.z)
    for centre, height, width, slope in [
            ((-.105,0,.115),rnd.uniform(.54,.80),.175,-.11),
            ((.165,.05,.107),rnd.uniform(.31,.52),.127,.14)]:
        base, cap = [], []
        for x,y in [(-1,-.71),(-.16,-.71),(.09,-.71),(.77,-.71),
                    (1,-.52),(1,.71),(-.75,.71),(-1,.53)]:
            base.append(Vector(centre)+Vector((width*x,width*y,0)))
            cap.append(Vector(centre)+Vector((slope+width*.85*x,width*.85*y,height+width*.29*y)))
        yield base[::-1], tint((21,28,49),1)
        yield cap, tint((99,117,157),rnd.uniform(.74,1.11))
        for i in range(len(cap)):
            colour = ((32,42,68),(51,67,101),(168,54,30),(33,46,79),
                      (86,100,134),(29,40,64),(49,67,100),(63,83,122))[i]
            yield (base[i-1],base[i],cap[i],cap[i-1]), tint(colour,rnd.uniform(.81,1.08))


def zinc_ore(rnd):
    # The four-stone zinc cluster has blue-grey faces over an ochre rind.
    # Colour adjacent facets together to keep the weathering in large patches.
    base = rnd.choice(((124,139,156),(100,119,137),(139,152,164)))
    ochre = rnd.choice(((146,86,44),(175,112,66),(128,76,42)))
    side = rnd.choice((-1,1))
    for face, normal in rock(rnd, 18, .86, .76):
        if normal.x*side-.31*normal.z > .57:
            colour = ochre
        elif normal.z>.81 and rnd.random()<.32:
            colour = (225,211,194)
        else:
            colour = base
        yield face, tint(colour,.76+.28*normal.z)


def molybdenum_ore(rnd):
    # Pale quartz among hexagonal tablets, with narrow exposed cleavage bands.
    if rnd.random() < .18:
        for face, normal in rock(rnd, 11, .71, .49):
            yield face, tint((212,167,109), .82+.24*normal.z)
        return
    width, rise = rnd.uniform(.32,.47), rnd.uniform(.23,.41)
    slope = rnd.uniform(-.24,.24)
    outline = [(.5*math.cos(i*math.pi/3),width*math.sin(i*math.pi/3)) for i in range(6)]
    def ring(t):
        return [(x,y,t*rise+slope*x) for x,y in outline]
    yield ring(0)[::-1], tint((30,44,64),1)
    low = ring(0)
    for t, colour in ((.38,(28,42,60)),(.5,(113,159,192)),(1,(34,57,75))):
        high = ring(t)
        for i in range(6):
            yield [low[i-1],low[i],high[i],high[i-1]], tint(colour,rnd.uniform(.82,1.05))
        low = high
    # A broad reflection on the flake, cut into the face so it cannot float.
    a,b,c,d,e,f = map(Vector,low)
    l,r = d.lerp(e,.76), a.lerp(b,.76)
    yield [d,l,b,c], tint((52,94,122),rnd.uniform(.85,1.12))
    yield [l,e,r,b], tint((152,197,217),rnd.uniform(.75,1.04))
    yield [e,f,a,r], tint((63,112,146),rnd.uniform(.83,1.09))


def platinum_group_ore(rnd):
    # The seam bends at fracture edges. Varying the host stone keeps the
    # platinum highlights visible even on small hopper fragments.
    matrix = rnd.choice(((42,43,56),(55,54,65),(35,39,53),(63,65,77)))
    edge = rnd.choice(((164,164,157),(188,178,164),(167,142,79),(136,143,121)))
    yield from veined_ore(rnd, matrix, (240,232,214), edge, fracture=.094)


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


def sorted_cullet(rnd):
    # Washed cullet is finer, brighter and more uniform than salvaged shards.
    base = rnd.choice(((79,166,174),(95,192,176),(157,219,214),(133,190,205)))
    outline = [(-.47,-.21),(.21,-.31),(.46,.08),(.31,.28),(-.35,.26)]
    yield from plate(outline,rnd.uniform(.12,.25),base,(196,238,241))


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


def stratified(rnd, colour, *, width=.75, height=.62, bands=2, sides=7, ragged=.1, seam=None):
    """A fractured piece with exposed layers along the sides."""
    outline = []
    for i in range(sides):
        a = math.tau*(i+rnd.uniform(-.14,.14))/sides
        radius = .5+rnd.uniform(-ragged,ragged)
        def bevel(t):
            return math.copysign(abs(t)**.67,t)
        outline.append((radius*bevel(math.cos(a)), radius*width*bevel(math.sin(a))))
    slope = rnd.uniform(-.21,.21)*height
    last = None
    for j in range(bands+1):
        scale = .86 if j in (0,bands) else rnd.uniform(.94,1.05)
        level = height*j/bands
        if seam and j==2:
            # A narrow, broken mineral inclusion follows the tilted bedding.
            level = height*1.12/bands
        row = [(x*scale,y*scale,level+x*slope) for x,y in outline]
        if last is None:
            yield row[::-1], tint(colour,.62)
        else:
            shade = rnd.uniform(.71,1.04) if j%2 else rnd.uniform(.53,.82)
            for i in range(sides):
                layer = seam if seam and j==2 and i%4 else colour
                yield [last[i-1], last[i], row[i], row[i-1]], tint(layer,shade*rnd.uniform(.88,1.07))
        last = row
    yield row, tint(colour,1.07)


def coal(rnd):
    # Rough run-of-mine coal with dull brown shale and occasional pale seams.
    colour = rnd.choice(((47,46,42),(41,41,39),(63,55,44),(55,54,50)))
    if rnd.random()<.73:
        yield from stratified(rnd,colour,width=rnd.uniform(.56,.84),height=rnd.uniform(.46,.68),
                              bands=3,sides=7,seam=(155,147,135))
    else:
        for f,n in rock(rnd,12):
            yield f, tint(colour,rnd.uniform(.76,1.14) if rnd.random()>.045 else 1.56)


def salvaged_plastic(rnd):
    # Torn packaging, bottle caps and crushed, faded containers.
    colour = rnd.choice(((198,202,182),(37,118,143),(26,88,110),(184,77,46),
                         (196,147,69),(48,136,123),(61,92,151),(209,215,198)))
    roll = rnd.random()
    if roll < .12:
        yield from tube(9,.34,.38,colour)
    elif roll < .42:
        for face,n in rock(rnd,9,.59,.53):
            yield face,tint(colour,.91+.23*n.z)
    else:
        outline = [(-.47,-.31),(.34,-.41),(.51,.27),(.12,.21),(-.31,.4)]
        for face,c in plate(outline,.085,colour,(209,213,198)):
            yield [(x,y,z+.76*x*x+.28*y) for x,y,z in face],c


def sulfur(rnd):
    base = rnd.choice(((220,158,23),(238,190,32),(240,203,65),(221,177,25)))
    for face,n in rock(rnd,10,.78,.68):
        yield face,tint(base,rnd.uniform(.87,1.06)+.17*n.z)


def fuel_coal(rnd):
    # The catalogue icon has sharp navy fracture planes with silver glints.
    base=rnd.choice(((28,39,61),(37,51,73),(41,58,81),(35,41,58)))
    for f,n in rock(rnd,14,rnd.uniform(.6,.86),rnd.uniform(.56,.89)):
        c=tint(base,rnd.uniform(.79,1.26) if n.z>0 else .59)
        if n.z>.46 and rnd.random()<.24 and len(f)==3:
            # Polished edge, rather than a whole silver face.
            a,b,p=f
            u=a.lerp(p,.19)
            v=b.lerp(p,.035)
            yield [a,b,v,u],tint((151,170,189),rnd.uniform(.81,1.06))
            yield [u,v,p],c
        else:
            yield f,c


def limestone(rnd):
    chalk = rnd.choice(((163,148,123),(181,166,141),(148,132,105),(176,155,127)))
    if rnd.random()<.48:
        yield from stratified(rnd,chalk,width=.87,height=.70,sides=6,ragged=.065)
    else:
        for f,n in rock(rnd,14,.92,.72):
            yield f, tint(chalk,.87+n.z*.16)


def porous(rnd, base, hole, probability, *, size=.41):
    """Inset pits with a shadowed floor, for ferruginous nodules and coke."""
    for f,n in rock(rnd,15,.91,.93):
        tone = tint(base,rnd.uniform(.8,1.14))
        if n.z>.29 and len(f)==3 and rnd.random()<probability:
            # Offset the pit and clip its corners so it does not trace the facet.
            mid = (sum(f,Vector())/3).lerp(rnd.choice(f),rnd.uniform(0,.19))
            inset = []
            radius = size*rnd.uniform(.67,1.06)
            for i in range(3):
                for t in (.21,.75):
                    p = f[i].lerp(f[(i+1)%3],t+rnd.uniform(-.065,.065))
                    inset.append(mid.lerp(p,radius)-n*.023)
            for i in range(3):
                j = 2*i
                yield [f[i],f[(i+1)%3],inset[j+1],inset[j]],tone
                yield [f[i],inset[j],inset[j-1]],tone
            if size>.55:
                # A broken lighter lip and dark floor make coke distinct from glossy coal.
                inner=[mid.lerp(p,.74)-n*.049 for p in inset]
                for k in range(6):
                    yield [inset[k-1],inset[k],inner[k],inner[k-1]],tint(base,1.47 if k<3 else .49)
                yield inner,kit.lin(hole)
            else:
                yield inset,kit.lin(hole)
        else:
            yield f,tone


def bog_iron_oxide(rnd):
    base = rnd.choice(((101,54,28),(135,75,26),(78,40,27),(64,38,22)))
    yield from porous(rnd, base, (37,22,17), .58, size=.52)


def starch_roots(rnd, close=False, beet=False):
    # Rounded, pale potatoes mixed with narrower, bent red sweet potatoes.
    sweet = rnd.random() < .31
    skin = rnd.choice(((130,53,45),(142,68,53),(112,50,40)) if sweet else
                      ((164,115,69),(178,133,84),(194,146,97),(151,103,62)))
    width = rnd.uniform(.205,.27) if sweet else rnd.uniform(.32,.42)
    profile = ((-.54,.25),(-.21,1),(.19,.89),(.55,.14)) if sweet else (
              (-.5,.43),(-.22,1),(.22,.98),(.49,.42))
    # Ground piles have few enough tubers to round the ends at close zoom.
    sides = 12 if close else 6
    if close:
        profile = ((-.55,.07),(-.46,.59),(-.32,.88),(-.11,1),(.13,.92),(.33,.64),
                   (.46,.32),(.55,.084)) if sweet else (
                   (-.51,.12),(-.462,.56),(-.33,.865),(-.12,1),(.145,.99),(.349,.818),
                   (.469,.46),(.5,.12))
    if beet:
        # Trimmed crowns and a tapered, slightly hooked root.
        sweet = True
        skin = rnd.choice(((219,190,146),(184,152,107),(205,166,126),(224,186,133)))
        width = rnd.uniform(.31,.39)
        profile = ((-.5,.62),(-.37,1),(-.12,.91),(.19,.45),(.536,.046))
    rings = []
    for x,r in profile:
        bend = .49*x*x if sweet else -.085*x
        ring = []
        for i in range(sides):
            a = math.tau*i/sides
            radius = width*r*rnd.uniform(.966,1.035)
            ring.append((x,bend+radius*math.cos(a),.94*radius*math.sin(a)))
        rings.append(ring)
    yield rings[0][::-1],tint(skin,.86)
    for left,right in zip(rings,rings[1:]):
        for j in range(sides):
            yield [left[j-1],left[j],right[j],right[j-1]],tint(skin,rnd.uniform(.94,1.05))
    yield rings[-1],tint(skin,.88)


def clay(rnd):
    # Moist clay breaks into flattened cakes with thin darker edges.
    base = rnd.choice(((140,86,60),(152,105,71),(141,79,58),(155,107,80)))
    if rnd.random()<.55:
        yield from stratified(rnd,base,width=rnd.uniform(.53,.95),height=rnd.uniform(.32,.51),
                              bands=2,sides=rnd.randint(5,8),ragged=.13)
    else:
        for face,n in rock(rnd,13,.83,.55):
            yield face,tint(base,.89+.14*n.z)


def spoil(rnd):
    # Excavated spoil combines shale plates, earth and pale broken stones.
    pick = rnd.random()
    if pick<.42:
        yield from stratified(rnd,rnd.choice(((91,94,98),(126,125,119),(78,80,83))),
                              width=.69,height=.36,bands=2,sides=6)
    else:
        base = rnd.choice(((99,77,59),(118,93,65),(89,78,61),(157,146,123)))
        for f,n in rock(rnd,10):
            yield f,tint(base,.87+.15*n.z)


def tungsten_ore(rnd):
    # Cleaved wolframite blades and shorter pale quartz points. Fragments
    # share the archived specimen's palette even in a half-full hopper.
    quartz = rnd.random() < .29
    base = ((177,191,213) if quartz else rnd.choice(((40,46,63),(64,72,94),(50,54,72))))
    cap = (247,239,213) if quartz else (144,155,175)
    r = rnd.uniform(.20,.28) if quartz else rnd.uniform(.15,.215)
    length = rnd.uniform(.54,.80) if quartz else rnd.uniform(.77,1.07)
    outline = [(-1,-.43),(-.68,-.79),(.62,-.79),(1,-.32),(.79,.71),(-.68,.75)]
    heel = [(0,y*r,z*r) for y,z in outline]
    edge = [(length-.11+y*.06,y*r,z*r) for y,z in outline]
    cut = .21 if quartz else .73
    tip = [(length+y*.06,(y*cut+.14)*r,z*r*cut) for y,z in outline]
    yield heel[::-1],tint(base,.75)
    yield tip,tint(cap,1)
    rust = rnd.randrange(6) if not quartz and rnd.random()<.22 else -1
    for i in range(6):
        yield (heel[i-1],heel[i],edge[i],edge[i-1]),tint(base,rnd.uniform(.72,1.22))
        tone = (163,79,46) if i==rust else cap
        yield (edge[i-1],edge[i],tip[i],tip[i-1]),tint(tone,rnd.uniform(.64,1.02))


def gypsum(rnd):
    # Pearly blades and split lamellae have a much longer profile than chalk.
    base = rnd.choice(((179,182,182),(179,169,163),(193,188,182),(166,164,164)))
    yield from stratified(rnd,base,width=rnd.uniform(.23,.52),height=.27,bands=3,sides=6,ragged=.05)


def granular_surface(builder, rnd, tri, tones, *, soil=False):
    # Sample the actual triangle for each fleck so it sits flush on the slope.
    pts = [Vector(p) for p in tri]
    def shade(p):
        t = .49+.30*math.sin(4*p.x+2*p.y)+.15*math.sin(7*p.y-p.x)
        if soil:
            # Mottled earth on a continuous surface. Sample in world space to
            # keep neighbouring triangles the same colour along their edges.
            t = .49+.19*math.sin(6*p.x+2*p.y)+.16*math.sin(9*p.y-p.x)
            t += .09*math.cos(19*p.x-15*p.y)+.06*math.sin(37*p.y+11*p.x)
        return kit.lin(tuple(a+(b-a)*t for a,b in zip(tones[1],tones[2])))
    builder.face(tri,[shade(p) for p in pts])
    a,b,c = pts
    for _ in range(5 if soil else 3):
        u,v = rnd.random(),rnd.random()
        if u+v>1:
            u,v = 1-u,1-v
        centre = a+(b-a)*u+(c-a)*v
        radius = rnd.uniform(.042,.126) if soil else rnd.uniform(.052,.153)
        fleck = [centre.lerp(p,radius)+Vector((0,0,.0014)) for p in pts]
        if soil and rnd.random()<.22:
            # Sparse grains rise just a few millimetres above the fine soil.
            peak = centre + Vector((0,0,rnd.uniform(.002,.005)))
            tone = rnd.choice(tones)
            for i in range(3):
                builder.face((fleck[i-1],fleck[i],peak),tint(tone,.89+.06*i))
        else:
            builder.face(fleck, kit.lin(rnd.choice((tones[0],tones[3]))))


def soil_surface(builder, rnd, tri, tones):
    granular_surface(builder, rnd, tri, tones, soil=True)


FINE_SURFACES = {'carbon': granular_surface, 'sand': granular_surface, 'dirt': soil_surface, 'lignin': soil_surface}


def charcoal(rnd):
    # Long blackened timber splits, with silvery ash in the grain.
    char = rnd.choice(((37,39,36),(32,34,32),(46,44,40),(42,41,37)))
    if rnd.random()<.24:
        for face,n in rock(rnd,11,.54,.44):
            yield face,tint(char,.94+.25*n.z)
        return
    width = rnd.uniform(.20,.39)
    height = rnd.uniform(.16,.31)
    # V-shaped fissures running along one split face.
    section = [(-.46,0),(.45,0),(.5,.69),(.31,1.),(.21,.57),(.17,.97),
               (-.10,1.),(-.15,.68),(-.26,.96),(-.5,.73)]
    ends = [[(s*rnd.uniform(.29,.55),y*width,z*height*rnd.uniform(.84,1.08)) for y,z in section] for s in (-1,1)]
    yield ends[0][::-1], tint(char,.81)
    yield ends[1], tint(char,1.18)
    for i in range(len(section)):
        shade = (21,22,21) if i in (4,7) else char
        if i in (3,6,9) and rnd.random()<.28:
            shade = (97,99,92)
        yield [ends[0][i-1],ends[0][i],ends[1][i],ends[1][i-1]],tint(shade,rnd.uniform(.85,1.2))


def coke(rnd):
    # Pale, cellular coke with larger open cavities than bog iron.
    base = rnd.choice(((88,88,96),(105,101,105),(114,108,109),(75,79,89)))
    yield from porous(rnd,base,(13,18,28),.67,size=.69)


def waste_metal(rnd):
    # Furnace skimmings and curled grey swarf. Reserve pipes, gears and brass
    # for the existing Metal Scrap and Alloy Scrap loads.
    shade = rnd.choice(((91,101,99),(96,85,73),(70,84,83),(123,122,111),(81,92,106)))
    if rnd.random()<.45:
        for f,n in rock(rnd,10,.72,.34):
            yield f,tint(shade,rnd.uniform(.68,1.34))
        return
    span = rnd.uniform(2.5,5.5)
    rise = rnd.uniform(.18,.49)
    width = rnd.uniform(.12,.27)
    for i in range(7):
        t = i/6
        a = span*t
        z = rise*t
        row = [(math.cos(a)*r,math.sin(a)*r,z+h)
               for r,h in ((.47,0),(.47,width),(.525,width),(.525,0))]
        if not i:
            yield row[::-1],kit.lin(shade)
        else:
            for j in range(4):
                face = [last[j-1],last[j],row[j],row[j-1]]
                yield face,tint(shade,(.63,.68,1.51,1.07)[j])
        last = row
    yield row, tint(shade,1.44)


def stem(rnd, length, radius, colour, *, y=0., z=0., sides=5, split=False):
    # Long axis along X. The pale ends stand out at normal play distance.
    points = [(math.cos(i*math.tau/sides),math.sin(i*math.tau/sides)) for i in range(sides)]
    ends = [[(s*length*.5,y+radius*u,z+radius*v*(.69 if split else 1.)) for u,v in points]
            for s in (-1,1)]
    for i in range(sides):
        yield [ends[0][i-1],ends[0][i],ends[1][i],ends[1][i-1]], tint(colour,rnd.uniform(.83,1.12))
    for ring in (ends[0][::-1],ends[1]):
        yield ring, kit.lin((234,183,109) if split else (207,157,83))


def dry_leaf(rnd):
    base = rnd.choice(((107,109,43),(137,129,46),(145,85,34),(155,111,42)))
    outline = [(-.48,0),(-.24,-.18),(.17,-.17),(.5,.02),(.16,.22),(-.27,.13)]
    yield from plate(outline,.044,base,(94,71,35))
    yield [(-.46,-.015,.045),(.43,0,.045),(-.46,.015,.045)],kit.lin((215,177,80))


def solid_biofuel(rnd, close=False):
    # One die-pressed slab. Uneven bevels catch the light around the compacted
    # strata. Keep the fibre colours visible even on the smaller freight meshes.
    base = rnd.choice(((131,80,35),(127,70,34),(150,101,47),(100,64,32),(135,99,48)))
    corners = [(-.45,-.307),(.45,-.307),(.5,-.261),(.5,.261),
               (.45,.307),(-.45,.307),(-.5,.261),(-.5,-.261)]
    height = .254
    last = None
    for t,scale in [(0,.932),(.034,1.),(.127,.988),(.225,1.),(height,.933)]:
        row = [(x*scale+rnd.uniform(-.007,.007),y*scale+rnd.uniform(-.005,.005),t) for x,y in corners]
        if last is None:
            yield row[::-1],tint(base,.55)
        else:
            for i in range(8):
                yield [last[i-1],last[i],row[i],row[i-1]],tint(base,rnd.uniform(.71,1.08))
        last = row
    yield last,tint(base,1.01)
    straw = ((233,178,92),(89,105,29),(65,42,22),(123,129,41),(211,142,57),(74,86,25))
    # Flattened chaff, bark and leaf flakes on the top and the compressed edges.
    for side in range(5 if close else 1):
        for j in range((113 if close else 14) if not side else 43):
            angle = rnd.uniform(-math.pi,math.pi) if not side else rnd.uniform(-.17,.17)
            a = rnd.uniform(-.36,.36) if side<3 else rnd.uniform(-.18,.18)
            b = rnd.uniform(-.202,.202) if not side else rnd.uniform(.057,.202)
            length = rnd.uniform(.024,.096 if close else .124)
            width = rnd.uniform(.011,.04 if close else .063) if not side else rnd.uniform(.004,.018)
            depth = rnd.uniform(.001,.005)
            face = []
            for u,v in [(-1,-.35),(-.23,-1),(1,.24),(.22,1)]:
                x = a+u*length*math.cos(angle)-v*width*math.sin(angle)
                y = b+u*length*math.sin(angle)+v*width*math.cos(angle)
                face.append(((x,y,height+depth),(x,-.313-depth,y),(-x,.313+depth,y),
                             (.507+depth,x,y),(-.507-depth,-x,y))[side])
            yield face,kit.lin(rnd.choice(straw))


def biofuel_stack(rnd):
    b = kit.Builder()
    b.wound = True
    for i,(x,y,turn) in enumerate([(0,0,-.08),(-.009,.008,.085),(.014,-.005,-.032)]):
        rotate = Euler((0,0,turn)).to_matrix()
        for face,colour in solid_biofuel(rnd,close=True):
            b.face([rotate @ Vector(p)*.378+Vector((x,y,.254*.378*i)) for p in face],colour)
    return b.finish('loose_solid_biofuel',1.)


def biofuel_freight(vehicle, step, seed):
    """Three by five on the pickup. The lorry adds pairs of 125-slab bundles."""
    b = kit.Builder()
    b.wound = True
    b.sharp_deg = 1
    pickup = vehicle=='pickup'
    bays = 1 if pickup else 2*(step+1)
    layers = step+1 if pickup else 5
    columns = 3 if pickup else 5
    dx,dy = (.244,.388) if pickup else (.388,.244)
    slab = .378
    lift = .045
    top = lift+layers*.254*slab
    edge = columns*dx/2
    width = edge+.054
    for i in range(bays):
        mid = (i-(bays-1)/2)*1.344
        rnd = random.Random(seed+i)
        for layer in range(layers):
            for row in range(5):
                for col in range(columns):
                    # Only the perimeter and the upper course are visible.
                    if layer<layers-1 and row not in (0,4) and col not in (0,columns-1):
                        continue
                    x=(col-(columns-1)/2)*dx
                    y=mid+(row-2)*dy
                    z=lift+layer*.254*slab
                    turn=math.pi*.5 if pickup else 0.
                    rotate=Euler((0,0,turn+rnd.uniform(-.009,.009))).to_matrix()
                    for face,colour in solid_biofuel(rnd):
                        if layer<layers-1 and min(p[2] for p in face)>=.254:
                            continue
                        b.face([rotate @ Vector(p)*slab+Vector((x,y,z)) for p in face],colour)
        # Bearers beneath the pressed fuel and steel-blue bands with ratchet buckles.
        for off in ((-dy*2,0,dy*2) if pickup else (-dy,dy)):
            centre=mid+off
            y=(centre-.033,centre+.033)
            strap=kit.lin((42,66,77))
            b.box((-width,width),(centre-.059,centre+.059),(0,lift),kit.lin((115,76,42)))
            b.box((-edge,edge),y,(top+.001,top+.012),strap)
            for side in (-1,1):
                x=side*(edge-.004)
                b.box((x-.006,x+.006),y,(lift,top+.012),strap)
                b.box((x-.022,x+.022),(centre-.045,centre+.045),(.04,.063),kit.lin((93,109,115)))
            b.box((edge-.18,edge-.091),(centre-.045,centre+.045),(top+.012,top+.028),kit.lin((154,168,168)))
            b.box((edge-.167,edge-.098),y,(top+.028,top+.04),kit.lin((190,103,35)))
    return b.finish('solid_biofuel_%s_%d'%(vehicle,25*(step+1)),1.)


def perished_food(rnd, item=None):
    """Spoiled tomato, mouldy slice or blackened banana with the poster colours."""
    kind = item if item else rnd.choice(('tomato','tomato','bread','bread','banana'))
    if kind=='bread':
        outline=[(-.41,-.44),(.37,-.44),(.43,-.4),(.43,.246),(.49,.328),
                 (.41,.489),(.185,.534),(-.014,.49),(-.247,.53),(-.433,.46),
                 (-.49,.347),(-.44,.213),(-.44,-.41)]
        yield from plate(outline,.156,(151,83,39),(99,49,22))
        yield [(x*.88,y*.88,.159) for x,y in outline],kit.lin((215,176,119))
        for u,v,r in [(-.124,.19,.194),(.15,-.13,.142),(-.16,-.16,.051)]:
            angles=[j*math.tau/10 for j in range(10)]
            for s,z,c in [(1,.163,(235,221,186)),(.78,.167,(96,125,75))]:
                yield [(u+r*s*math.cos(a),v+r*s*(1+.21*math.cos(5*a))*math.sin(a),z)
                       for a in angles], kit.lin(c)
    elif kind=='tomato':
        last=None
        n=32 if item else 9
        profile=[(0,.236),(.185,.447),(.426,.463),(.667,.378),(.752,.134)]
        if item:
            profile=[(0,.17),(.024,.272),(.092,.378),(.206,.438),(.34,.475),
                     (.451,.474),(.59,.438),(.684,.367),(.743,.248),(.758,.132),(.713,.06)]
        red=rnd.choice(((151,50,32),(167,60,33),(137,62,36)))
        for z,w in profile:
            ring=[]
            for i in range(n):
                a=i*math.tau/n+.128*math.sin(12*z)
                r=w*(1+.039*math.cos(5*a+z))
                ring.append((r*math.cos(a),r*math.sin(a),z))
            if not last:
                yield ring[::-1],kit.lin((100,46,26))
            else:
                for j in range(n):
                    base=(101,74,31) if j<n//3 else red
                    yield [last[j-1],last[j],ring[j],ring[j-1]], kit.lin(base)
            last=ring
        yield last,kit.lin((106,109,35))
        for i in range(5):
            a=i*math.tau/5
            yield [(-.062*math.sin(a),.062*math.cos(a),.771),
                   (.063*math.sin(a),-.063*math.cos(a),.771),
                   (.262*math.cos(a),.262*math.sin(a),.744)],kit.lin((87,98,32))
    else:
        last=None
        for i in range(8):
            t=i/7
            r=.034+.084*math.sin(t*math.pi)**.62
            ring=[(t-.5,.28*(2*t-1)**2+r*math.cos(a),.121+r*math.sin(a))
                  for a in [j*math.tau/7 for j in range(7)]]
            if last is None:
                yield ring[::-1],kit.lin((55,31,25))
            else:
                for j in range(7):
                    c=(213,147,53) if j==2 and 1<i<7 else (92,48,30) if j<5 else (57,30,24)
                    yield [last[j-1],last[j],ring[j],ring[j-1]],kit.lin(c)
            last=ring
        yield last,kit.lin((55,31,25))


def food_scraps(rnd):
    b=kit.Builder()
    b.wound=True
    b.sharp_deg=56
    for item,scale,offset,rotation in [
        ('bread',.208,(.071,.054,0),(0,0,-.33)),
        ('tomato',.164,(-.129,.019,0),(0,0,.37)),
        ('bread',.185,(.085,.068,.034),(.016,.018,.187)),
        ('tomato',.099,(.094,.109,.066),(0,0,.64)),
        ('banana',.276,(-.011,-.143,0),(0,0,-.202))]:
        turn=Euler(rotation).to_matrix()
        for face,colour in perished_food(rnd,item):
            b.face([turn @ Vector(p)*scale+Vector(offset) for p in face],colour)
    return b.finish('loose_perished_food',1.)


def agricultural_waste(rnd):
    pick = rnd.random()
    if pick<.24:
        yield from dry_leaf(rnd)
    elif pick<.45:
        yield from stem(rnd,.79,.186,(191,113,32),sides=6)
    else:
        # Chopped crop stems with a range of lengths and broken tips.
        for j in range(3):
            colour = rnd.choice(((189,154,73),(211,182,96),(157,139,60),(199,171,84)))
            tilt = rnd.uniform(-.42,.42)
            for face,c in stem(rnd,rnd.uniform(.61,1.04),.05,colour,sides=4):
                yield [(x,y+x*tilt+.124*(j-1),z+.071*j) for x,y,z in face],c


def solid_rubbish(rnd, item):
    # Illustrative litter only. Never key these meshes to a batch's hidden output ratios.
    kind=item
    if kind=='carton':
        yield from plate([(-.5,-.26),(.37,-.38),(.5,.19),(.21,.13),(.17,.29),(-.46,.36)],
                         .075,(191,140,78),(97,66,40))
        yield from plate([(-.5,-.26),(-.483,-.38),(.302,-.493),(.37,-.38)],
                         .166,(156,98,56),(124,76,52))
        return
    if kind=='peel':
        yield from perished_food(rnd,'banana')
        return
    if kind=='sack':
        profile=[(.32,0),(.52,.14),(.41,.51),(.062,.729),(.153,.845)]
        color=rnd.choice(((38,54,67),(43,60,74),(53,64,72),(26,38,52)))
    elif kind=='bottle':
        profile=[(.186,0),(.19,.54),(.094,.67),(.084,.889),(.103,.94)]
        color=(76,117,46)
    else:
        profile=[(.27,0),(.27,.036),(.284,.29),(.231,.38),(.269,.601),(.269,.637)]
        color=(203,68,36)
    last=None
    for r,z in profile:
        row=[]
        for i in range(8):
            a=i*math.tau/8
            d=r*rnd.uniform(.78,1.14) if kind=='sack' else r
            x,y=d*math.cos(a),d*math.sin(a)
            row.append((x,y,z) if kind=='sack' else (z,y,-x))
        if last is None:
            yield row[::-1],kit.lin((161,170,170)) if kind=='can' else tint(color,.62)
        else:
            tone=(187,188,179) if kind=='can' and z in (.036,.637) else color
            for j in range(8):
                yield [last[j-1], last[j], row[j], row[j-1]], tint(tone,rnd.uniform(.8,1.24))
        last=row
    yield last,kit.lin((187,188,179) if kind=='can' else color)


def woodchips(rnd):
    # Split flakes from fresh sapwood, with a minority of bark edges.
    w = rnd.uniform(.09,.19)
    tint = rnd.choice(((239,182,102),(220,148,69),(255,211,139),(207,130,54),(190,107,42)))
    edge = (119,59,22) if rnd.random()<.28 else (179,100,38)
    yield from plate([(-.51,-w*.67),(.36,-w),(.54,-w*.48),(.462,w*.28),
                      (.52,w*.77),(-.415,w),(-.37,w*.16)],rnd.uniform(.051,.113),tint,edge)


def forestry_waste(rnd):
    pick = rnd.random()
    if pick<.27:
        yield from stem(rnd,1.,.128,(96,58,36),sides=6)
    elif pick<.64:
        # Dark curled bark with a warm cut edge.
        last = None
        for i in range(5):
            a = (i-2)*.64
            row = [(x,r*math.sin(a),r*math.cos(a)) for x,r in
                   [(-.53,.22),(.46,.22),(.52,.29),(-.46,.29)]]
            if last is None:
                yield row,kit.lin((172,107,55))
            else:
                for j,c in enumerate(((172,107,55),(96,47,28),(183,109,61),(123,50,28))):
                    yield [last[j-1],row[j-1],row[j],last[j]],tint(c,rnd.uniform(.87,1.08))
            last = row
        yield last[::-1],kit.lin((172,107,55))
    else:
        colour = rnd.choice(((197,135,79),(166,87,36),(219,157,93),(121,69,39)))
        yield from plate([(-.55,-.161),(.23,-.2),(.51,.026),(.35,.123),(-.31,.255)],
                         rnd.uniform(.10,.18),colour,(92,54,28))


LOOSE_GOODS = {
    'solid_rubbish': (solid_rubbish, 1035, 1.84, .52, ((34,37,39),(51,59,67),(53,48,40),(72,65,51))),
    'woodchips': (woodchips, 1014, .61, 1.54, ((130,70,29),(210,137,57),(184,101,35),(218,151,76))),
    'bauxite': (bauxite, 841, 1.03, .93, ((94,35,23),(125,47,21),(170,64,25),(208,99,43))),
    'chromium_ore': (chromium_ore, 842, 1.11, 1.02, ((36,44,58),(50,60,76),(66,77,93),(88,113,77))),
    'cobalt_ore': (cobalt_ore, 843, 1.08, .94, ((24,39,61),(51,67,90),(92,93,116),(103,107,124))),
    'copper_ore': (copper_ore, 844, 1.13, .96, ((88,34,16),(121,44,19),(160,68,29),(35,96,78))),
    'gold_ore': (gold_ore, 845, 1.15, .90, ((72,53,29),(120,86,36),(136,91,30),(189,126,37))),
    'cassiterite': (cassiterite, 861, 1.06, .95, ((54,33,25),(85,43,32),(110,64,39),(142,76,31))),
    'galena': (galena, 862, 1.12, .95, ((36,43,61),(58,63,78),(83,85,99),(116,117,134))),
    'ilmenite': (ilmenite, 863, 1.08, .93, ((27,29,38),(53,55,61),(65,60,64),(100,55,48))),
    'lithium_ore': (lithium_ore, 864, 1.11, .94, ((80,47,92),(114,66,124),(147,88,145),(177,119,163))),
    'manganese_ore': (manganese_ore, 865, 1.09, .97, ((42,34,41),(68,55,61),(83,70,73),(125,86,49))),
    'molybdenum_ore': (molybdenum_ore, 871, 1.16, .99, ((24,41,62),(39,68,89),(54,88,112),(85,121,147))),
    'platinum_group_ore': (platinum_group_ore, 872, 1.13, .94, ((27,31,44),(37,39,49),(57,57,71),(77,78,90))),
    'nickel_ore': (nickel_ore, 866, 1.10, .95, ((77,40,22),(125,55,23),(40,81,39),(62,102,40))),
    'rare_earth_ore': (rare_earth_ore, 867, 1.12, .98, ((46,54,76),(59,75,98),(86,89,100),(126,132,144))),
    'silver_ore': (silver_ore, 868, 1.01, .99, ((78,89,110),(112,129,153),(147,157,170),(177,186,198))),
    'tantalum_ore': (tantalum_ore, 869, 1.15, .94, ((45,46,54),(66,75,101),(104,94,73),(167,141,93))),
    'zinc_ore': (zinc_ore, 870, 1.13, .94, ((48,63,77),(71,85,95),(113,124,137),(114,76,51))),
    'carbon': (None, 820, 0., 1.22, ((20,21,23),(29,30,32),(57,58,61),(68,69,71))),
    'tungsten_ore': (tungsten_ore, 819, 1.28, 1.03, ((49,51,65),(74,81,99),(120,117,118),(143,136,122))),
    'mixed_ore': (mixed_ore, 817, 1.07, .94, ((66,63,61),(83,79,72),(94,96,99),(119,102,85))),
    'salvaged_plastic': (salvaged_plastic,2034,1.10,1.08,((64,90,100),(56,84,95),(89,115,112))),
    'sulfur': (sulfur,2036,.68,1.48,((167,115,20),(207,153,19),(195,142,17))),
    'perished_food': (perished_food, 1812, 1.21, .822, ((112,68,35),(95,75,35),(127,84,38),(129,61,32))),
    'agricultural_waste': (agricultural_waste, 993, 1.5, 1.14, ((118,93,40),(147,118,50),(158,133,61),(135,116,54))),
    'forestry_waste': (forestry_waste, 1012, 1.45, 1., ((75,43,25),(115,59,35),(146,84,40),(92,54,28))),
    'lignin': (None, 1063, 0., 1.13, ((57,24,15),(75,32,22),(137,62,33),(171,89,53))),
    'sugar_beets': (lambda rng: starch_roots(rng,beet=True), 749, 1.31, .95, ((148,112,71),(155,127,86),(129,99,63),(121,82,53))),
    'starch_roots': (starch_roots, 929, 1.16, .94, ((80,49,27),(115,76,44),(94,57,33),(106,65,47))),
    'charcoal': (charcoal, 757, 1.34, .84, ((18,20,19),(33,33,30),(38,38,35),(24,23,22))),
    'coke': (coke, 803, 1.28, .65, ((45,48,53),(51,60,67),(65,70,75),(39,44,51))),
    'waste_metal': (waste_metal, 846, 1.17, .79, ((53,55,55),(71,66,59),(62,66,68),(73,80,81))),
    'dirt': (None, 546, 0., 1.24, ((52,33,19),(71,45,28),(108,76,51),(131,101,73))),
    'clay': (clay, 598, .94, .84, ((112,65,42),(145,85,49),(147,95,62),(122,68,45))),
    'spoil': (spoil, 631, .93, .87, ((81,72,64),(89,75,59),(91,90,85),(102,90,78))),
    'sand': (None, 684, 0., 1.27, ((116,91,58),(165,127,77),(184,151,97),(202,169,116))),
    'gypsum': (gypsum, 701, 1.19, .74, ((131,126,119),(159,151,140),(166,164,160),(146,143,141))),
    'coal': (coal, 411, 1.18, .76, ((28,26,24),(39,36,32),(48,43,35),(32,34,33))),
    'fuel_coal': (fuel_coal, 432, .92, .99, ((20,24,34),(28,34,47),(36,42,51),(32,37,44))),
    'limestone': (limestone, 473, 1.23, .73, ((124,107,82),(151,131,99),(163,143,107),(140,120,92))),
    'bog_iron_oxide': (bog_iron_oxide, 499, 1.09, .69, ((60,34,17),(86,48,19),(104,59,22),(63,38,24))),
}


MATERIALS = {
    **LOOSE_GOODS,
    # Fragment, seed, size multiplier, grid density, shadow and interstitial colours.
    'hematite': (hematite, 101, 1.12, .86, ((78,39,31),(110,52,35),(133,68,48),(97,53,44))),
    'slag': (slag, 149, 1.17, .84, ((32,31,32),(47,44,40),(42,47,48),(54,54,52))),
    'ferrochrome': (ferrochrome, 183, 1.04, .94, ((61,71,80),(69,81,102),(93,104,117),(103,108,125))),
    'ferromanganese': (ferromanganese, 207, 1.17, .80, ((53,43,47),(71,57,65),(74,66,70),(59,53,60))),
    'scrap': (scrap, 226, 1.4, .73, ((57,42,38),(93,62,45),(52,50,49),(83,77,68))),
    'alloy_scrap': (alloy_scrap, 302, 1.22, .77, ((66,74,76),(84,80,69),(93,102,108),(74,85,93))),
    'glass': (sorted_cullet, 195, .68, 1.59, ((69,131,148),(118,191,193),(86,155,160),(148,203,211))),
    'broken_glass': (broken_glass, 354, .95, 1.22, ((35,85,88),(80,141,137),(49,109,120),(98,159,157))),
}


def scatter(make_piece):
    def fragment(builder, rnd, centre, size, lod):
        if make_piece is solid_rubbish:
            kind=rnd.choice(('sack','sack','sack','carton','bottle','can','carton','peel'))
            size *= {'can':.48, 'bottle':.72, 'peel':.6, 'carton':.82}.get(kind,1.)
            faces=list(solid_rubbish(rnd,kind))
        else:
            faces=list(make_piece(rnd))
        # Normalise each fragment after rotation, so even long cut-offs stay
        # within the measured clearance between this sample and the wall.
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


def ground_heap(good, seed, make_piece, tones):
    """One compact pile for a hand, cart slot or ground stack."""
    rnd = random.Random(seed)
    if good=='perished_food':
        return food_scraps(rnd)
    b = kit.Builder()
    b.wound = True
    b.sharp_deg = 76 if good in ('starch_roots','sugar_beets') else 1
    count = 16
    rim = []
    for i in range(count):
        a = math.tau*i/count
        radius = rnd.uniform(.178,.207)
        rim.append((radius*math.cos(a),radius*.88*math.sin(a),0))
    if good in FINE_SURFACES:
        surface = FINE_SURFACES[good]
        b.sharp_deg = 55
        last = rim
        for r,z in ((.76,.026),(.53,.062),(.31,.096),(.13,.113)):
            row = [(x*r+.024*(1-r), y*r, z+rnd.uniform(-.004,.004)) for x,y,_ in rim]
            for i in range(count):
                surface(b,rnd,(last[i-1],last[i],row[i]),tones)
                surface(b,rnd,(last[i-1],row[i],row[i-1]),tones)
            last = row
        for i in range(count):
            surface(b,rnd,(last[i-1],last[i],(.026,0,.119)),tones)
        return b.finish('loose_'+good,1.)
    if good=='solid_rubbish':
        # Centre the spill and sack together in the half-metre handling slot.
        for kind,pos,size in [('sack',(-.006,.05,0),.339),('bottle',(.119,-.073,.005),.159),
                              ('can',(-.118,-.094,.003),.119),('carton',(-.028,-.117,.004),.14),
                              ('peel',(.078,-.144,.001),.094)]:
            scatter(lambda rng: solid_rubbish(rng,kind))(b,rnd,pos,size,0)
        return b.finish('loose_'+good,1.)
    for a,c in zip(rim,rim[1:]+rim[:1]):
        b.face([a,c,(0,0,.115)],kit.lin(rnd.choice(tones)))
    piece = scatter(lambda rng: starch_roots(rng,close=True)) if good=="starch_roots" else scatter(make_piece)
    layers = ((.175,15,.079,0),(.103,9,.132,.014),(.04,4,.13,.062))
    if good=='woodchips':
        layers = ((.18,52,.047,0),(.146,45,.052,.018),(.113,39,.053,.043),
                  (.079,29,.052,.068),(.043,23,.055,.094),(.016,11,.049,.109))
    if good=='agricultural_waste':
        # Thin stalks and leaves need a denser cover along the slope of the pile.
        layers = ((.17,22,.086,.004),(.128,18,.118,.026),
                  (.089,14,.112,.048),(.049,9,.125,.073),(.02,4,.13,.093))
    for ring, number, size, z in layers:
        for i in range(number):
            angle = math.tau*(i+rnd.random()*.45)/number
            pos = (ring*math.cos(angle),.88*ring*math.sin(angle),z)
            piece(b,rnd,pos,size*rnd.uniform(.72,1.19),0)
    # This is the reference size for one ground or handheld unit only.
    # The pickup bed and hopper use their own full-volume meshes.
    return b.finish('loose_'+good, .68 if good=='woodchips' else 1.)


def build(good, out):
    if good=='solid_biofuel':
        seed = 971
    else:
        make_piece, seed, size, density, tones = MATERIALS[good]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if good in ('carbon','sand','clay','dirt','sugar_beets','starch_roots','lignin','solid_biofuel','perished_food','woodchips','forestry_waste','agricultural_waste'):
        kit.game_material().node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .91
    if good in LOOSE_GOODS or good=='solid_biofuel':
        prop = biofuel_stack(random.Random(seed)) if good=='solid_biofuel' else ground_heap(good,seed,make_piece,tones)
        carrier.export(prop,out)
        prop.hide_set(True)
        prop.hide_render = True
    for vehicle in ('pickup','lorry'):
        for step in range(4):
            if good=='solid_biofuel':
                obj = biofuel_freight(vehicle,step,seed)
            else:
                # Keep the largest sack under 33 cm in the shallow pickup bed.
                piece_scale = 1.24 if good=='solid_rubbish' and vehicle=='pickup' else size
                obj = carrier.load(vehicle, step, good=good, seed=seed,
                                   fragment=scatter(make_piece) if make_piece else None,
                                   fine_surface=FINE_SURFACES.get(good), size_scale=piece_scale,
                                   density=density, tones=tones)
            carrier.export(obj, out)
            obj.hide_render = vehicle != 'lorry' or step != 3
            obj.hide_set(obj.hide_render)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(good+'_freight.blend')), compress=True)


if __name__ == '__main__':
    build(sys.argv[sys.argv.index('--kind')+1], Path(sys.argv[sys.argv.index('--output')+1]))
