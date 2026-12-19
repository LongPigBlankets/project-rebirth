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
PALLET_MAX_KG = 100.0                                # with its load (set when the pickup carried 300 kg and the lorry 1,000)
# Owner, 10 December. Was 300 and 1,000 kg, from the mine haulage work (PRs #21 and #22), whose game code still says so.
PAYLOAD_KG = {'pickup': 1000, 'lorry': 5000}
# Owner, 11 December: a load is drawn as a share of what the vehicle carries, not as the real number of containers. A full
# bay stands for a full payload whatever the good weighs, and a quarter of the payload (250 kg on the pickup, 1,250 on the
# lorry) for a quarter of the bay. Each container stays one size for every good.
FILL_STEPS = (0.25, 0.50, 0.75, 1.0)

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


def rod_rows():
    return [2,2,2,1,1,1,1,1,2,2]


def rods():
    return [((col-(width-1)/2)*.585, .4775+i*.205, 0)
            for i,width in enumerate(rod_rows()) for col in range(width)]


LAYOUTS = {
    'rods': {'positions': rods, 'size': (.56,.198), 'round': False, 'layers': 1, 'layer_height': .205, 'rows': rod_rows},
    'bottle': {'positions': bottles, 'size': (BOTTLE_D, BOTTLE_D), 'round': True, 'layers': 1, 'layer_height': 0.663, 'rows': lambda: [3, 2, 2, 3]},
    'drum': {'positions': drums, 'size': (DRUM_D, DRUM_D), 'round': True, 'layers': 1, 'layer_height': DRUM_H},
    'can': {'positions': cans, 'size': (CAN_W, CAN_D), 'round': False, 'layers': 1, 'layer_height': CAN_H, 'rows': lambda: [n for _, n in can_rows()]},
    'tall': {'positions': talls, 'size': (TALL_D, TALL_D), 'round': True, 'layers': 1, 'layer_height': TALL_H, 'rows': lambda: [n for _, n in tall_rows()]},
    'pallet': {'positions': pallets, 'size': (PALLET_W, PALLET_D), 'round': False, 'layers': 1, 'layer_height': PALLET_H},     # layer_height is the bare pallet; the stacks differ
    # One prop each: a step is drawn by a look of the prop (cube_look, bay_suffix), not by how many stand in the bay.
    'cube': {'positions': cubes, 'size': (CUBE_W, CUBE_D), 'round': False, 'layers': 1, 'layer_height': CUBE_H, 'one_prop': True},
    'bay': {'positions': bay, 'size': (BAY['x'][1] - BAY['x'][0], BAY['y'][1] - BAY['y'][0]), 'round': False, 'layers': 1, 'layer_height': 0.0, 'over_arches': True, 'one_prop': True},
}


def fill_step(kg, vehicle='pickup'):
    """The step a load of kg is drawn at: the nearest quarter of the vehicle's payload (a tie takes the fuller), at least
    a quarter. None for nothing. On the pickup: up to 375 kg a quarter, up to 625 a half, up to 875 three quarters."""
    if kg <= 0:
        return None
    return FILL_STEPS[min(len(FILL_STEPS), max(1, math.floor(kg / PAYLOAD_KG[vehicle] * 4 + 0.5))) - 1]


def step_count(shape, step):
    """How many of a layout's places a step fills, from the cab back: the share of them, to the nearest whole row where
    the layout stands in rows (a tie takes the fuller), at least one."""
    spec = LAYOUTS[shape]; room = len(spec['positions']()); want = room * step
    if spec.get('one_prop'):
        return 1
    if 'rows' in spec:
        totals = [sum(spec['rows']()[:k + 1]) for k in range(len(spec['rows']()))]
        return min(totals, key=lambda t: (abs(t - want), -t))
    return max(1, math.floor(want + 0.5))


def bay_suffix(step):
    """The full heap is the plain prop, <good>_lod0.glb; the others are <good>_fill75_lod0.glb and so on."""
    return '' if step == 1.0 else '_fill%d' % round(step * 100)


# ------------------------------------------------------------------ weights
# What one container really weighs, for reference: the load drawn does not depend on it (FILL_STEPS).
# Every good with a pickup load is weighed the same way: the container empty, plus what it holds. The pallet
# goods weigh their own pieces (game_export.py); the container goods are weighed here. Estimates, from
# real containers of the same size: litres is what the container holds, tare_kg is its weight empty.
CONTAINERS = {
    'can': {'litres': 5, 'tare_kg': 0.25, 'as_': '5 litre plastic can'},
    'drum': {'litres': 200, 'tare_kg': 18.0, 'as_': '200 litre steel drum'},
    'cube': {'litres': CUBE_LITRES, 'tare_kg': 60.0, 'as_': '1000 litre IBC tote with its cage and pallet'},
    'tall': {'litres': 20, 'tare_kg': 25.0, 'as_': '20 litre steel cylinder for 200 bar, with its valve'},
    'bottle': {'litres': 70, 'as_': 'gas bottle holding 70 litres of water (77 outside)'},     # its tare depends on the gas: see GAS_BOTTLE_TARE
}
# kg of steel per litre the bottle holds, by what its walls must stand
GAS_BOTTLE_TARE = {'compressed': 1.1, 'toxic': 0.9, 'liquefied': 0.6, 'low': 0.5, 'dissolved': 1.9}     # 'dissolved' includes the porous mass and acetone
# kg per litre of the container, and what the estimate assumes. Liquids are filled to the container's litres;
# gases are as much as a cylinder of that kind is filled with at 15 C.
CONTENTS = {
    # canisters
    'acid': (1.84, 'concentrated sulphuric acid'), 'ammonia_liquor': (0.90, 'ammonia solution, 25%'),
    'formaldehyde': (1.09, 'formalin, 37%'), 'lubricant': (0.88, 'lubricating oil'),
    # drums
    'crude_oil': (0.87, 'medium crude'), 'sour_water': (1.00, 'water'), 'naphtha': (0.72, 'naphtha'),
    'light_oil': (0.82, 'light oil'), 'medium_oil_fraction': (0.87, 'gas oil'), 'heavy_oil_fraction': (0.95, 'heavy oil'),
    'ethanol': (0.79, 'ethanol'), 'methanol': (0.79, 'methanol'), 'black_water': (1.02, 'water with sediment'),
    'diesel': (0.84, 'diesel'), 'kerosene': (0.80, 'kerosene'), 'solvent': (0.78, 'white spirit'),
    'tar': (1.20, 'coal tar'), 'vacuum_residue': (1.03, 'vacuum residue'), 'oil_waste': (0.90, 'used oil'),
    # cubes
    'amine': (1.01, 'ethanolamine solution'), 'aromatics': (0.87, 'benzene, toluene and xylenes'),
    # tall cylinders, 200 bar unless they say otherwise
    'oxygen': (0.27, 'oxygen'), 'nitrogen': (0.23, 'nitrogen'), 'hydrogen': (0.015, 'hydrogen'),
    'carbon_monoxide': (0.20, 'carbon monoxide'), 'carbon_dioxide': (0.75, 'carbon dioxide, liquefied'),
    'air_gas_compressed_air': (0.24, 'air'), 'air_gas_helium': (0.033, 'helium'), 'air_gas_neon': (0.16, 'neon'),
    'air_gas_argon': (0.33, 'argon'), 'air_gas_krypton': (1.0, 'krypton'), 'air_gas_xenon': (1.0, 'xenon'),
    # gas bottles, with their kind of bottle
    'methane': (0.16, 'methane', 'compressed'), 'coal_gas': (0.08, 'town gas: hydrogen and methane', 'compressed'),
    'fuel_gas': (0.16, 'refinery gas, mostly methane', 'compressed'), 'fluorine': (0.05, 'fluorine, 28 bar', 'compressed'),
    'ethane': (0.29, 'ethane, liquefied', 'compressed'), 'acetylene': (0.17, 'acetylene, dissolved in acetone', 'dissolved'),
    'ammonia': (0.53, 'ammonia, liquefied', 'liquefied'), 'chlorine': (1.25, 'chlorine, liquefied', 'toxic'),
    'phosgene': (1.25, 'phosgene, liquefied', 'toxic'), 'olefins': (0.43, 'propylene, liquefied', 'low'),
}


def weigh(good, container, litres=None):
    """One container of `good`, full (or holding `litres`): the same record the pallet goods give."""
    C = CONTAINERS[container]; per_litre, as_, *kind = CONTENTS[good]
    tare = C['litres'] * GAS_BOTTLE_TARE[kind[0]] if container == 'bottle' else C['tare_kg']
    contents = (litres or C['litres']) * per_litre
    out = {'pieces': 1, 'contents_kg': round(contents, 2), 'container_kg': round(tare, 2), 'total_kg': round(contents + tare, 1),
           'estimated_as': '%s in a %s' % (as_, C['as_'])}
    if litres:
        out['litres'] = litres
    return out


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
    print('drawn at each step (%s):' % ', '.join('%d%%' % (s * 100) for s in FILL_STEPS), {k: [step_count(k, s) for s in FILL_STEPS] for k in LAYOUTS})
