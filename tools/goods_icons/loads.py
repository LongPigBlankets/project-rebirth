"""How goods are loaded on the pickup. Pure Python: the prop export records these layouts and the
load preview draws them, so they cannot differ.

The bay was measured on pickup_regular.glb (machine-tool-g4-direct line of work) by casting rays
down onto it. Positions are in metres in the pickup's own axes with z up (its front is -y):
(x, y, layer), from the cab back. Everything stands upright with its mark toward the tailgate.
"""
import math

BAY = {'x': (-0.80, 0.80), 'y': (0.36, 2.44), 'floor': 0.832,
       'arch_y': (1.04, 1.82), 'arch_x': 0.55}       # wheel arches: between these y, they reach in to this |x|

# Sizes across, in metres: the widest part of each prop.
BOTTLE_D = 0.53                                      # gas bottle (sized to the bay, not to life)
DRUM_D, DRUM_H = 0.585, 0.876                        # a 200 litre drum is about 0.584 across the rims, 0.597 across the hoops and 0.876 tall
CAN_W, CAN_D, CAN_H = 0.206, 0.1310, 0.2937          # a 5 litre can (owner, 2026-11-30): 5.5 litres outside, scaled from the prop's measured volume

CUBE_W, CUBE_D, CUBE_H = 1.00, 1.20, 1.16            # a 1000 litre IBC tote with its pallet

PALLET_W, PALLET_D, PALLET_H, PALLET_KG = 0.80, 0.60, 0.144, 9.5      # a half-size Euro pallet (EUR 6)
PALLET_MAX_KG = 100.0                                # with its load: three to a pickup, ten to a lorry
PAYLOAD_KG = {'pickup': 300, 'lorry': 1000}          # from the mine haulage work (PRs #21 and #22)

TALL_BODY, TALL_SHELL = 0.204, 0.800                 # tall gas cylinder, 20 litres: the body's width, and its height without the valve
TALL_D, TALL_H = 0.2264, 0.932                       # across its foot ring; height with the valve and handwheel
CUBE_LITRES = 1000
# How full a cube looks (owner, 2026-11-30): (holds at least this share, drawn this full), fullest
# first. A share on a boundary takes the fuller look. An empty cube has no look of its own.
CUBE_FILLS = ((0.90, 0.95), (0.70, 0.80), (0.50, 0.60), (0.30, 0.40), (0.0, 0.20))


def cube_look(litres):
    """The share of its height a cube holding `litres` is drawn filled to, or None if it is empty."""
    share = litres / CUBE_LITRES
    return next(shown for least, shown in CUBE_FILLS if share >= least) if litres > 0 else None


def cube_suffix(shown):
    """The fullest look is the plain prop, <good>_lod0.glb; the others are <good>_fill80_lod0.glb and so on."""
    return '' if shown == CUBE_FILLS[0][1] else '_fill%d' % round(shown * 100)


def bottles():
    """Ten gas bottles in one layer, touching: 3, 2, 2, 3. The block is centred along the bay:
    pushed up against the cab, its last row would stand about 1 cm into the wheel arches."""
    d = BOTTLE_D; nest = d * math.sqrt(3) / 2; length = 2 * d + 2 * nest; y = sum(BAY['y']) / 2 - length / 2 + d / 2; out = []
    for n, step in ((3, nest), (2, d), (2, nest), (3, 0)):
        out += [((i - (n - 1) / 2) * d, y, 0) for i in range(n)]; y += step
    return out


def drums():
    """Six drums in one layer. Two cannot stand side by side between the wheel arches (1.17 m into
    1.10 m), so they stand in two staggered columns of three, which fit the whole way along."""
    x = BAY['arch_x'] - DRUM_D / 2; y0 = BAY['y'][0] + DRUM_D / 2
    shift = math.sqrt(DRUM_D ** 2 - (2 * x) ** 2)
    return [p for k in range(3) for p in ((-x, y0 + k * DRUM_D, 0), (x, y0 + shift + k * DRUM_D, 0))]


def rows_of(w, d):
    """Rows of things w across and d deep, touching: (y, how many across). The block is placed along
    the bay where the most rows clear the wheel arches."""
    count = int((BAY['y'][1] - BAY['y'][0]) / d); wide = int((BAY['x'][1] - BAY['x'][0]) / w); narrow = int(2 * BAY['arch_x'] / w)
    spare = BAY['y'][1] - BAY['y'][0] - count * d; best = []
    for k in range(41):
        start = BAY['y'][0] + spare * k / 40
        rows = [(start + (j + 0.5) * d, narrow if start + j * d < BAY['arch_y'][1] and start + (j + 1) * d > BAY['arch_y'][0] else wide) for j in range(count)]
        if sum(n for _, n in rows) > sum(n for _, n in best):
            best = rows
    return best


def can_rows():
    return rows_of(CAN_W, CAN_D)


def tall_rows():
    return rows_of(TALL_D, TALL_D)


def cans():
    """Canisters in one full layer."""
    return [((i - (n - 1) / 2) * CAN_W, y, 0) for y, n in can_rows() for i in range(n)]


def talls():
    """Tall cylinders standing in one layer."""
    return [((i - (n - 1) / 2) * TALL_D, y, 0) for y, n in tall_rows() for i in range(n)]


def quarter(rows):
    """The whole rows, from the cab back, that come nearest to a quarter load."""
    totals = []; n = 0
    for _, across in rows:
        n += across; totals.append(n)
    return min(totals, key=lambda t: abs(t - n / 4))


def cubes():
    """One cube, its 1.0 m side across the bed (it clears the wheel arches by 5 cm a side), 5 cm from
    the cab so that most of its weight is ahead of the rear axle."""
    return [(0.0, BAY['y'][0] + 0.05 + CUBE_D / 2, 0)]


# The wheel arches' height above the floor along the bay, as (y, height), cast down at |x| = 0.70 on the same pickup.
# They rise from |x| = arch_x outward (their flanks from 0.50). The inside faces of its sides, cab and tailgate; the
# ribs pressed into its sides every 0.1 m, which reach in further; and the top of its rails.
ARCH_PROFILE = ((1.00, 0.0), (1.05, 0.023), (1.10, 0.065), (1.15, 0.094), (1.20, 0.115), (1.25, 0.128), (1.30, 0.136), (1.35, 0.140), (1.40, 0.142),
                (1.45, 0.142), (1.50, 0.141), (1.55, 0.137), (1.60, 0.130), (1.65, 0.118), (1.70, 0.099), (1.75, 0.072), (1.80, 0.033), (1.85, 0.0))
BAY_WALLS = {'x': 0.827, 'y': (0.329, 2.464), 'ribs': 0.804, 'rail': 1.31}


def arch_height(y):
    """How high a wheel arch stands above the floor at y along the bay: 0 clear of it."""
    for (y0, h0), (y1, h1) in zip(ARCH_PROFILE, ARCH_PROFILE[1:]):
        if y0 <= y <= y1:
            return h0 + (h1 - h0) * (y - y0) / (y1 - y0)
    return 0.0


def bay():
    """One prop that fills the whole bay, its middle at the bay's middle. It is shaped round the wheel arches itself."""
    return [(0.0, sum(BAY['y']) / 2, 0)]


def pallets():
    """Three pallets between the wheel arches, 0.8 m across the bed, 4 cm apart, the first 5 cm from the cab."""
    return [(0.0, BAY['y'][0] + 0.05 + PALLET_D / 2 + k * (PALLET_D + 0.04), 0) for k in range(3)]


LAYOUTS = {
    'bottle': {'positions': bottles, 'size': (BOTTLE_D, BOTTLE_D), 'round': True, 'layers': 1, 'layer_height': 0.663, 'quarter': 3},
    'drum': {'positions': drums, 'size': (DRUM_D, DRUM_D), 'round': True, 'layers': 1, 'layer_height': DRUM_H, 'quarter': 2},
    'can': {'positions': cans, 'size': (CAN_W, CAN_D), 'round': False, 'layers': 1, 'layer_height': CAN_H, 'quarter': quarter(can_rows())},
    'tall': {'positions': talls, 'size': (TALL_D, TALL_D), 'round': True, 'layers': 1, 'layer_height': TALL_H, 'quarter': quarter(tall_rows())},
    'pallet': {'positions': pallets, 'size': (PALLET_W, PALLET_D), 'round': False, 'layers': 1, 'layer_height': PALLET_H, 'quarter': 1},     # layer_height is the bare pallet; the stacks differ
    'cube': {'positions': cubes, 'size': (CUBE_W, CUBE_D), 'round': False, 'layers': 1, 'layer_height': CUBE_H, 'quarter': 1},
    'bay': {'positions': bay, 'size': (BAY['x'][1] - BAY['x'][0], BAY['y'][1] - BAY['y'][0]), 'round': False, 'layers': 1, 'layer_height': 0.0, 'quarter': 1, 'over_arches': True},
}


def problems(shape):
    """Anything that leaves the bay, stands on a wheel arch or overlaps a neighbour."""
    spec = LAYOUTS[shape]; w, d = spec['size']; pts = spec['positions'](); out = []; eps = 1e-6
    for k, (x, y, layer) in enumerate(pts):
        if abs(x) + w / 2 > BAY['x'][1] + eps or y - d / 2 < BAY['y'][0] - eps or y + d / 2 > BAY['y'][1] + eps:
            out.append('outside the bay: %s' % ((round(x, 3), round(y, 3), layer),))
        if abs(x) + w / 2 > BAY['arch_x'] + eps and y - d / 2 < BAY['arch_y'][1] - eps and y + d / 2 > BAY['arch_y'][0] + eps:
            if spec.get('over_arches'):
                pass                                 # shaped round them
            elif not spec['round']:
                out.append('on a wheel arch: %s' % ((round(x, 3), round(y, 3), layer),))
            else:                                    # a round thing only reaches that far out near its middle
                half = math.sqrt(max(0.0, (w / 2) ** 2 - (BAY['arch_x'] - abs(x)) ** 2))
                if y - half < BAY['arch_y'][1] - eps and y + half > BAY['arch_y'][0] + eps:
                    out.append('on a wheel arch: %s' % ((round(x, 3), round(y, 3), layer),))
        for x2, y2, layer2 in pts[:k]:
            if layer2 == layer and (math.hypot(x - x2, y - y2) < w - eps if spec['round'] else abs(x - x2) < w - eps and abs(y - y2) < d - eps):
                out.append('overlap at %s' % ((round(x, 3), round(y, 3), layer),))
    return out


if __name__ == '__main__':
    for name, spec in LAYOUTS.items():
        pts = spec['positions'](); print(name, len(pts), 'in', spec['layers'], 'layer(s); top at %.2f m;' % (BAY['floor'] + spec['layers'] * spec['layer_height']), problems(name) or 'fits')
    print('can rows from the cab:', [n for _, n in can_rows()], '| tall cylinders:', [n for _, n in tall_rows()])
