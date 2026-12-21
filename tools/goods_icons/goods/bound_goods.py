"""Bound volumes, shipping cartons and dried pasta for the HUD and loose cargo."""
from math import cos, sin, pi, tau
from mathutils import Matrix, Vector


def build_books():
    e = MarketGoods('books', 26, 32)
    supply_paint(e, 'petrol', '082533', '10516a', '22869a')
    supply_paint(e, 'cloth', '841c11', 'cc301e', 'ed3924')
    supply_paint(e, 'ochre', '974013', 'e88810', 'ffba28')
    supply_paint(e, 'foil', 'b66417', 'ffcb49', 'ffcc50')
    supply_paint(e, 'leaves', 'ffe2a6', 'fff0cf', 'fff2cd')
    supply_paint(e, 'leafline', 'c79157', 'dfae6c', 'f3bd72')
    bevel = 0 if e.small else .019
    for i, (colour, dx, angle) in enumerate([('petrol', 0, .04), ('ochre', .045, -.07), ('cloth', -.01, .005)]):
        before = set(e.k.col.objects)
        label = 1 + 2*i
        e.block('page block', (0, .085, 0), (1.49, 1.29, .39), 'leaves', label+1, bevel)
        # Carry the cream endpapers inside the curved back of the binding.
        arc = [(-.546-.19*sin(pi*j/12), .19*cos(pi*j/12)) for j in range(13)]
        edge = arc + [(.73, -.19), (.73, .19)]
        e.loft('endpaper', [[(x,y,z) for y,z in edge] for x in (.74, .804)], 'leaves', label+1)
        if not e.small:
            for z, length in [(-.116, 1.33), (-.056, 1.38), (.041, 1.4), (.112, 1.32)]:
                e.block('page edges', (.805, .73-length/2, z), (.003, length, .009), 'leafline', label+1)
        for z in (-.22, .22):
            e.block('cloth cover', (0, .122, z), (1.6, 1.336, .065), colour, label, bevel)
        e.pin('round spine', (0, -.546, 0), .252, 1.6, colour, label, 'X', 16 if e.small else 64)
        for side in (-1, 1):
            for x, w in [(.664, .045), (.574, .024)]:
                e.pin('gilt band', (side*x, -.546, 0), .256, w, 'foil', label, 'X', 16 if e.small else 64)
        if i == 2:
            for sign in (-1, 1):
                e.block('cover rule', (sign*.667, .13, .254), (.023, 1.04, .005), 'foil', label)
                e.block('cover rule', (0, .13+sign*.52, .254), (1.356, .023, .005), 'foil', label)
            e.block('bookmark', (.831, .039, .112), (.085, .213, .026), 'petrol', 7)
            edge = [(-.067, .123), (.146, .123), (.128, -.481), (.028, -.368), (-.085, -.481)]
            e.loft('ribbon tails', [[(x-z*.081, y, z) for y,z in edge] for x in (.855, .873)], 'petrol', 7)
        e.layout(before, (dx, 0, .506*i), angle)
    return e.done('Three clothbound books with gilt spines and a forked ribbon', range(1, 8))


def build_packaging():
    e = MarketGoods('packaging', 28, 21)
    supply_paint(e, 'kraft', 'bd591a', 'ee942e', 'ffb745')
    supply_paint(e, 'flap', '995016', 'e6932d', 'ffb74b')
    supply_paint(e, 'inside', '381c15', '67290f', '8a3d12')
    supply_paint(e, 'seal', '713116', '9d4617', 'cc691e')
    supply_paint(e, 'cut', 'ffb641', 'ffdc85', 'fff1bd')
    height = 1.44
    e.block('bottom', (0, 0, .024), (1.32, 1.32, .048), 'inside', 1)
    for i, pitch in enumerate((-.03, .38, .64, .78)):
        side = set(e.k.col.objects)
        label = 2+i
        width = 1.4 if i%2 == 0 else 1.32
        e.block('carton wall', (0, -.68, height/2), (width, .04, height), 'kraft', label)
        e.block('unlit interior', (0, -.658, height/2), (1.32, .006, height), 'inside', label)
        if i == 0:
            e.block('blank label', (-.405, -.704, .833), (.38, .012, .237), 'milkwhite', label)
            e.block('gummed strip', (0, -.704, .095), (.36, .014, .19), 'seal', label)
        # Hinge each flap independently about its scored top edge.
        flap = set(e.k.col.objects)
        length = .425 if i%2 == 0 else .464
        e.block('fold', (0, -length/2, 0), (1.37, length, .047), 'flap', label+4)
        e.block('cut edge', (0, -length, 0), (1.365, .009, .046), 'inside', label+4)
        if not e.small:
            points = [(-.67+1.34*j/36, -length-.005, .014*(-1)**j) for j in range(37)]
            e.pipe('corrugation', points, .005, 'cut', label+4)
            for x in (-.671, .671):
                e.block('fold highlight', (x, -length/2, .024), (.022, length, .004), 'cut', label+4)
            e.block('lip', (0, .014-length, .024), (1.35, .024, .004), 'cut', label+4)
        e.layout(flap, (0, -.68, height), -pitch, 'X')
        e.layout(side, (0, 0, 0), i*pi/2)
    info = e.done('Empty kraft carton with four open corrugated flaps, seal and shipping label', range(1, 10))
    info['stipple']['strength'] = .23
    return info


def build_dry_carbs():
    import random
    rng = random.Random(3517)
    e = MarketGoods('dry_carbs', 44, 39)
    supply_paint(e, 'semolina', 'b5540d', 'ffb313', 'ffdd58')
    supply_paint(e, 'strand', '9c3904', 'ed8c08', 'ffc32a')
    supply_paint(e, 'wrapper', '901b0c', 'd92616', 'f83422')
    supply_paint(e, 'rim', 'e89019', 'ffdd70', 'fff0ae')
    supply_paint(e, 'inner', '732908', 'ae4906', 'd5680b')
    # Concentric rows let the outside of the bundle sit flush against the band.
    layers = 3 if e.small else 4
    pitch = .892/(2*layers+1)
    for j in range(layers+1):
        count = max(1, 6*j)
        for i in range(count):
            a = tau*(i+.37*j)/count
            x, z = j*pitch*cos(a), .456+j*pitch*sin(a)
            low = rng.uniform(-1.305, -1.254)
            high = rng.uniform(1.2, 1.34)
            tone = 'strand' if (i+j)%3 == 0 else 'semolina'
            e.pin('spaghetti', (x, (high+low)/2, z), pitch*.497, high-low, tone, 1, 'Y', 8 if e.small else 20)
            if not e.small:
                e.pin('cut tip', (x, low, z), pitch*.48, .006, 'rim' if i%3==0 else 'semolina', 1, 'Y', 20)
    segments = 24 if e.small else 64
    e.pin('paper band', (0, 0, .456), .456, .69, 'wrapper', 2, 'Y', segments)
    for y in (-.282, .282):
        e.pin('paper trim', (0, y, .456), .46, .033, 'milkwhite', 2, 'Y', segments)

    # Shear both ends together, keeping the flutes parallel and the bore hollow.
    for i, (x, y, angle) in enumerate([(.714, -.31, -.248), (1.055, -.432, -.317)]):
        before = set(e.k.col.objects)
        label = 3+i
        e.ring('penne', (0,0,0), (0,1,0), .115, .16, 1.269, 'semolina', label)
        e.ring('bore', (0,0,0), (0,1,0), .112, .117, 1.267, 'inner', label)
        e.ring('bevel cut', (0,-.636,0), (0,1,0), .112, .16, .009, 'rim', label)
        if not e.small:
            for j in range(16):
                a = tau*j/16
                e.pin('fluting', (.155*cos(a), 0, .155*sin(a)), .012, 1.258, 'strand', label, 'Y', 8)
        for ob in set(e.k.col.objects)-before:
            for vertex in ob.data.vertices:
                vertex.co.x *= 1.105
                vertex.co.z *= 1.105
                vertex.co.y += 1.13*vertex.co.z
        e.layout(before, (x, y, .184), angle)
    return e.done('Band of dried spaghetti beside two ridged, bias-cut penne', [1,2,3,4])
