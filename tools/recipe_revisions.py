"""Owner changes made after the recipe review was exported.

The review's data.json is kept outside the repository. Every import applies
these on top of it. To apply them to the checked-in catalogue, run
`python3 tools/recipe_revisions.py`. Running it again changes nothing.
New orders are installed here alongside revisions to existing recipes.
"""
import hashlib
import json
from pathlib import Path

CATALOGUE = Path(__file__).resolve().parents[1] / 'data/catalog/production.json'


def need(good, low=1, high=None):
    line = dict(good=good, min_grade=low, qty=1)
    if high:
        line['max_grade'] = high
    return line


REFIT = 'Refit previous grade'
# (good, output grade, review label): (inputs, detail)
RECIPES = {
    # Metal pipe needs no plastic. Ceramic lines the grade for corrosive or hot service.
    ('piping', 3, 'Copper pipe'): (
        [need('copper', 3)], 'Draw seamless tube from electrolytic copper.'),
    ('piping', 4, 'Specialist pipe'): (
        [need('high_temperature_alloy', 2), need('ceramics', 2)],
        'Line the alloy tube with porcelain for hot or corrosive service.'),
    ('supercritical_co2', 1, 'CO₂ compressor and heater'): (
        [need('carbon_dioxide'), need('heat', 2)],
        'Charge the plant from captured CO₂. Recirculate the inventory after cooling. '
        'Medium heat enters each cycle. The shaft pays the compressor load.'),
    # A salvaged machine keeps its casing and heavy parts. Only the worn parts are replaced.
    ('motor', 2, REFIT): (
        [need('motor', 1, 1), need('wire', 2), need('lubricant')],
        'Rewind the salvaged motor and grease its bearings. Its core, shaft and housing are reused.'),
    ('engine', 2, REFIT): (
        [need('engine', 1, 1), need('moving_parts'), need('fastener'), need('lubricant')],
        'Replace the worn parts and oil. The block and pipework are reused.'),
    ('compressor', 2, REFIT): (
        [need('compressor', 1, 1), need('moving_parts', 2), need('fastener'), need('lubricant')],
        'Replace the worn parts and oil. The pressure vessel and frame are reused.'),
    ('hydraulic_equipment', 2, REFIT): (
        [need('hydraulic_equipment', 1, 1), need('moving_parts', 2), need('insulator', 2), need('lubricant')],
        'Replace the pump parts, seals and oil. The cylinders and pipework are reused.'),
    ('transformer', 2, REFIT): (
        [need('transformer', 1, 1), need('wire', 2), need('insulator', 2)],
        'Rewind and insulate the coils. The core and tank are reused.'),
}
# Owner rule: a powered vehicle needs a chassis and either diesel or electricity.
# The review already lists the chassis, or a frame for carts and ships.
# Steam locomotives and balloons have no engine to fuel.
DIESEL, POWER = need('diesel', 2), need('electricity')
VEHICLES = {
    ('motorised_cart', 1, 'Cart assembly'): [DIESEL],
    ('pickup_truck', 2, 'Garage'): [DIESEL],
    ('truck', 1, 'Assembly'): [DIESEL],
    ('car', 2, 'Garage'): [DIESEL],
    ('car', 2, 'Car restoration'): [DIESEL],
    ('car', 3, 'Garage'): [DIESEL],
    ('car', 4, 'Garage'): [POWER],
    ('locomotive', 3, 'Rail works'): [DIESEL],
    ('locomotive', 4, 'Rail works'): [POWER],
    ('ship', 2, 'Shipyard'): [DIESEL],
    ('ship', 2, 'Ship restoration'): [DIESEL],
    ('ship', 3, 'Shipyard'): [POWER],
    ('flying_vehicles', 2, 'Hangar'): [DIESEL],
    ('flying_vehicles', 3, 'Hangar'): [DIESEL],
    ('military_vehicles', 1, 'Fleet conversion'): [DIESEL],
    ('military_vehicles', 1, 'Vehicle overhaul'): [DIESEL],
    ('military_vehicles', 2, 'Fleet conversion'): [DIESEL],
    ('military_vehicles', 2, 'Vehicle overhaul'): [DIESEL],
    ('military_vehicles', 3, 'Fleet conversion'): [DIESEL],
    ('military_vehicles', 3, 'Vehicle overhaul'): [DIESEL],
    ('military_vehicles', 4, 'Vehicle overhaul'): [DIESEL],
}
GRADES = {('piping', 1): 'Clay, lead or iron', ('piping', 2): 'Steel or copper',
          ('wire', 1): 'Iron or salvaged'}
# Owner, 26 December 2026: stale diesel can be freshened from Tech Level 2.
# Water settles out in the tank and clay filters take out the gums.
FRESHEN = 'order_diesel_2_80027911464e'
FRESHEN_HOSTS = ['settling_tank_g1', 'settling_tank_g2']


def freshen_diesel(orders):
    order = next(r for r in orders if r['id'] == FRESHEN)
    order['consumes'] = [dict(need('diesel', 1, 1), qty=20), dict(need('filter_media'), qty=2)]
    order['produces'] = [dict(good='diesel', grade=2, qty=16), dict(good='oil_waste', grade=1, qty=4)]
    order['production']['station'] = 'Settling tank / refinery'
    order['production']['detail'] = 'Let the water settle out, then filter the gums through clay.'
    order['hosts'] = FRESHEN_HOSTS + [h for h in order['hosts'] if h not in FRESHEN_HOSTS]
    order['building_type'] = FRESHEN_HOSTS[0]


# Owner, 26 December 2026: workshop goods come in batches, and grade 1 can be made from what the player has.
# (existing order): (name after the dot, inputs, output)
def line(good, qty, low=1, high=None):
    return dict(need(good, low, high), qty=qty)


BATCHES = {
    'order_fastener_1_7e748f6760d6': ('From iron', [line('iron', 2)], 15),
    'order_fastener_2_a4528222fd32': ('From steel', [line('steel', 4)], 36),
    'order_fastener_2_9416fc22bc7d': ('Reforge grade 1', [line('fastener', 24, 1, 1), line('steel', 2)], 30),
    'order_frame_1_77db5ca890b5': ('Lumber and iron', [line('sawn_lumber', 6), line('iron', 2), line('fastener', 12)], 4),
    'order_frame_2_f3e775c7073d': ('From steel', [line('steel', 6), line('fastener', 12, 2)], 4),
    'order_frame_2_5131ed599f77': ('Rebuild frame', [line('frame', 6, 1, 1), line('steel', 2), line('fastener', 12, 2)], 4),
    'order_piping_1_8099125b5a7a': ('From ceramics', [line('ceramics', 3)], 2),
    'order_piping_2_74152a7803b1': ('From steel', [line('steel', 4)], 2),
    'order_piping_2_6a2c9b8f2c2c': ('From copper', [line('copper', 6, 2)], 2),
    'order_wire_2_e47445a95529': ('From copper', [line('copper', 2, 2)], 24),
    'order_copper_plates_1_bd2e36c05265': ('Press', [line('copper', 6)], 12),
    'order_sheet_1_04be13b6122f': ('From iron', [line('iron', 4)], 8),
    'order_sheet_2_fbbcb13324b3': ('From steel', [line('steel', 4)], 12),
    'order_sheet_2_cc033a3113ea': ('Re-roll grade 1', [line('sheet', 8, 1, 1), line('steel', 2)], 8),
    'order_moving_parts_1_a667cf9006bf': ('From wood and leather', [line('wood', 4), line('leather', 4)], 2),
    'order_moving_parts_2_0ba34ace76fe': ('From steel', [line('steel', 4), line('fastener', 12, 2)], 6),
    'order_moving_parts_2_dabea47ab6dc': ('Rework grade 1', [line('moving_parts', 8, 1, 1), line('fastener', 12, 2)], 4),
    'order_vessel_1_849e4bbfee66': ('From iron', [line('iron', 4)], 1),
    'order_vessel_2_4a8e923b9cc8': ('From steel', [line('steel', 4)], 1),
    'order_insulator_1_9289a7a310d9': ('Fit terminals and mounting hardware', [line('clay', 6), line('fastener', 6)], 6),
    'order_insulator_2_a24f860d4a40': ('Fit terminals and mounting hardware', [line('rubber', 6), line('fastener', 6)], 6),
    'order_magnetic_core_1_ae0c203be139': ('Lamination', [line('sheet', 4)], 2),
    'order_electrical_components_2_a1f10ea7492e': ('Electronics', [line('wire', 4, 2), line('insulator', 4)], 8),
    'order_drill_1_fc29bceea425': ('Workshop', [line('wood', 1), line('steel', 1), line('fastener', 2)], 2),
    'order_tool_2_0c288d0e7686': ('Forge with Steel', [line('steel', 2, 1, 1), line('wood', 2), line('drill', 1, 1, 3)], 4),
    'order_motor_2_77ddbd632552': (
        'Assembly', [line('wire', 4, 2), line('magnetic_core', 2), line('moving_parts', 2), line('fastener', 4)], 2),
    'order_roof_tiles_1_544c6d137fad': ('Forming', [line('sawn_lumber', 4)], 16),
    'order_tyre_1_c126b25d2003': ('Steel belt tyre', [line('rubber', 4), line('sulfur', 1), line('steel', 1)], 4),
}
DETAILS = {'order_piping_1_8099125b5a7a': '', 'order_piping_2_74152a7803b1': '', 'order_piping_2_6a2c9b8f2c2c': ''}
JOINING = ['joining_g1', 'joining_g2', 'joining_g3', 'joining_g4']
# (order it stands next to, label): (inputs, output, detail[, hosts])
VARIANTS = {
    ('order_fastener_1_7e748f6760d6', 'From steel'): ([line('steel', 2)], 24, ''),
    ('order_fastener_2_a4528222fd32', 'From durable alloy'): ([line('durable_alloy', 2)], 36, ''),
    ('order_frame_1_77db5ca890b5', 'Lumber only'): ([line('sawn_lumber', 8), line('fastener', 12)], 2, ''),
    ('order_frame_1_77db5ca890b5', 'Lumber and steel'): ([line('sawn_lumber', 8), line('steel', 2), line('fastener', 12)], 6, ''),
    ('order_frame_1_77db5ca890b5', 'Lumber and metal scrap'): (
        [line('sawn_lumber', 8), line('scrap', 4), line('fastener', 12)], 3, ''),
    ('order_frame_1_77db5ca890b5', 'Lumber and leather'): (
        [line('sawn_lumber', 12), line('leather', 4)], 2, 'Pegged joints lashed with leather. Needs no Fasteners.'),
    ('order_frame_2_f3e775c7073d', 'From steel and durable alloy'): (
        [line('steel', 4), line('durable_alloy', 2), line('fastener', 12, 2)], 6, ''),
    ('order_piping_1_8099125b5a7a', 'From lead'): ([line('lead', 4)], 2, 'Never use lead for drinking water.'),
    ('order_piping_1_8099125b5a7a', 'From iron'): ([line('iron', 6)], 3, ''),
    ('order_piping_1_8099125b5a7a', 'From bricks'): ([line('brick', 4)], 1, ''),
    ('order_piping_2_74152a7803b1', 'From grade 2 steel'): ([line('steel', 4, 2)], 4, ''),
    ('order_piping_2_74152a7803b1', 'Copper sleeve on grade 1 pipe'): ([line('copper', 2, 2), line('piping', 2, 1, 1)], 2, ''),
    ('order_wire_2_e47445a95529', 'Copper over grade 1 wire'): ([line('wire', 12, 1, 1), line('copper', 2, 2)], 18, ''),
    ('order_wire_2_e47445a95529', 'Strand and coat grade 1 wire'): ([line('wire', 36, 1, 1), line('copper', 4, 2)], 36, ''),
    ('order_sheet_1_04be13b6122f', 'From lead'): ([line('lead', 4)], 8, ''),
    ('order_moving_parts_1_a667cf9006bf', 'From iron and wood'): ([line('iron', 2), line('wood', 2)], 4, ''),
    ('order_moving_parts_1_a667cf9006bf', 'From iron'): ([line('iron', 4)], 8, ''),
    # The owner named no output here; it matches four iron.
    ('order_moving_parts_1_a667cf9006bf', 'From iron and fasteners'): ([line('iron', 2), line('fastener', 12)], 8, ''),
    ('order_moving_parts_2_0ba34ace76fe', 'From iron'): ([line('iron', 6), line('fastener', 12, 2)], 3, ''),
    # The owner set six pieces from "zinc or durable alloy"; the metal needed is provisional.
    ('order_moving_parts_2_0ba34ace76fe', 'From zinc'): ([line('zinc', 4), line('fastener', 12, 2)], 6, ''),
    ('order_moving_parts_2_0ba34ace76fe', 'From durable alloy'): ([line('durable_alloy', 2), line('fastener', 12, 2)], 6, ''),
    # The owner chose the materials of Vessel G1; the amounts are provisional.
    ('order_vessel_1_849e4bbfee66', 'From lead'): ([line('lead', 4)], 1, ''),
    ('order_vessel_1_849e4bbfee66', 'From lead, iron and fasteners'): (
        [line('lead', 2), line('iron', 2), line('fastener', 12)], 2, ''),
    ('order_vessel_1_849e4bbfee66', 'From wood'): ([line('wood', 6)], 1, 'Staves held by hoops, like a barrel.', JOINING),
    ('order_vessel_1_849e4bbfee66', 'From clay'): ([line('clay', 6), line('heat', 1)], 1, 'Fire a thick clay jar.', ['kiln']),
    ('order_vessel_2_4a8e923b9cc8', 'From steel and fasteners'): ([line('steel', 2), line('fastener', 12, 2)], 1, ''),
}


def owner_batches(orders):
    known = {r['id']: r for r in orders}
    for key, (label, consumes, qty) in BATCHES.items():
        order = known[key]
        order['name'] = order['name'].split(' · ')[0]+' · '+label
        order['production']['label'] = label
        order['consumes'] = [dict(x) for x in consumes]
        order['produces'][0]['qty'] = qty
        order['production']['detail'] = DETAILS.get(key, order['production'].get('detail', '')).replace(' Final saving is open.', '')
    for (key, label), (consumes, qty, detail, *hosts) in VARIANTS.items():
        near = known[key]
        good, level = near['produces'][0]['good'], near['produces'][0]['grade']
        spec = near['production']
        order = manufacture(good, near['name'].split(' G')[0], level, label, spec['group'], near['knowledge_domain'],
                            list(hosts[0] if hosts else near['hosts']), [dict(x) for x in consumes], detail)
        order['production']['station'] = 'Kiln' if hosts and hosts[0] == ['kiln'] else spec['station']
        order['produces'][0]['qty'] = qty
        orders[:] = [r for r in orders if r['id'] != order['id']]
        last = max(i for i, r in enumerate(orders) if r['product_family'] == good and r['produces'][0]['grade'] == level)
        orders.insert(last+1, order)


# Owner, 26 December 2026: a mixer turns cement into concrete, and a shaping machine turns concrete into blocks.
# Until the Concrete Mixer is built (docs/mixer.md) the Press that mixed it before, or a Mixer, does the first step.
# Grade 1 amounts are the owner's; grades 2 and 3 are provisional.
BLOCKS = {1: 'order_concrete_block_1_94ec3309ed03', 2: 'order_concrete_block_2_d138444cfce8', 3: 'order_concrete_block_3_ef1b269ca1e7'}
SCREENED = 'order_concrete_block_1_51db432eb380'


def grade_one_wire(orders):
    """Owner, 26 December 2026: grade 1 wire is drawn from iron or salvaged. The iron amounts are provisional."""
    iron = manufacture('wire', 'Wire', 1, 'From iron', 'Alloys and parts', 'metallurgy',
                       ['drawing_extrusion', 'drawing_extrusion_g2', 'drawing_extrusion_g3'], [line('iron', 2)], '')
    iron['produces'][0]['qty'] = 12
    iron['production']['station'] = 'Alloys and parts'
    # The second is the old order that turned grade 1 wire into copper wire without any copper.
    orders[:] = [r for r in orders if r['id'] not in ('order_wire_1_5c362ec9329f', 'order_wire_2_db42885da484', iron['id'])]
    for order in orders:
        if order['id'] != 'order_wire_2_42a1f39ce63e':
            continue
        order['id'] = manufacture('wire', 'Wire', 1, order['production']['label'], '', '', order['hosts'], [], '')['id']
        order['name'] = order['name'].replace('Wire G2', 'Wire G1')
        order['produces'][0]['grade'] = 1
        order['production']['detail'] = 'One roll per piece. Recover either old wire or Metal Scrap, never both.'
        orders.insert(next(i for i, r in enumerate(orders) if r['product_family'] == 'wire'), orders.pop(orders.index(order)))
        break
    orders.insert(next(i for i, r in enumerate(orders) if r['product_family'] == 'wire'), iron)


def concrete(orders):
    known = {r['id']: r for r in orders}
    orders[:] = [r for r in orders if r['product_family'] != 'concrete' and r['id'] != SCREENED]
    mixes = [(1, 'Mix', [line('cement', 4), line('sand', 8), line('water', 2)], ''),
             (1, 'Mix with screened spoil', [line('cement', 4), line('sand', 4), line('spoil', 8), line('water', 2)],
              'Use only the spoil that passes the aggregate check.'),
             (2, 'Mix', [line('cement', 4, 2), line('sand', 8, 2), line('water', 2)], ''),
             (3, 'Mix', [line('cement', 4, 3), line('sand', 8, 2), line('water', 2)], '')]
    made = []
    for level, label, consumes, detail in mixes:
        near = known[BLOCKS[level]]
        hosts = [h for h in near['hosts'] if h.startswith('press_')]+['mixer_g1', 'mixer_g2'][level//3:] # The two chemical Mixers stand at Tech Levels 3 and 5.
        order = manufacture('concrete', 'Concrete', level, label, near['production']['group'], near['knowledge_domain'], hosts, consumes, detail)
        order['production']['station'] = 'Concrete mixer'
        order['produces'][0]['qty'] = 12
        made.append(order)
    for level, key in BLOCKS.items():
        block = known[key]
        block['consumes'] = [line('concrete', 8, level)]+([line('rebar', 4, level-1)] if level > 1 else [])+[line('heat', 1)]
        block['produces'][0]['qty'] = 8
    at = orders.index(known[BLOCKS[1]])
    orders[at:at] = made


def arc_furnaces(orders):
    """Furnace G4 (owner, 26 December 2026) melts whatever Furnace G3 melts."""
    for order in orders:
        hosts = order['hosts']
        if 'furnace_g3' in hosts and 'furnace_g4' not in hosts:
            hosts.insert(hosts.index('furnace_g3')+1, 'furnace_g4')


# Recipes the review never had. A label makes the ID stable.
def manufacture(good, name, level, label, group, domain, hosts, consumes, detail):
    code = hashlib.sha1(f'{good} {level} {label}'.encode()).hexdigest()[:12]
    return {
        'id': f'order_{good}_{level}_{code}', 'name': f'{name} G{level} · {label}',
        'product_family': good, 'duration': 3600, 'knowledge_domain': domain,
        'consumes': consumes, 'produces': [dict(good=good, grade=level, qty=1)],
        'production': dict(detail=detail, source='', gate='', group=group, station=label, label=label),
        'hosts': hosts, 'building_type': hosts[0],
        'requires': [dict(capability='production_orders', min_level=1)]}


ADDED = [
    # Owner: Ranged Weapons G2 must not depend on finding or making a G1.
    manufacture('ranged_weapons', 'Ranged Weapons', 2, 'Armoury production', 'Defence and fieldwork',
                'weaponry', ['armoury_g2', 'armoury_g3', 'armoury_g4'],
                [need('wood'), need('steel'), need('lead'), need('munitions')],
                'Make a black-powder firearm from new materials. No salvaged weapon needed.'),
]
# Owner: settlers each clinic grade can treat in a day.
CLINIC_DAILY = {1: 5, 2: 25, 3: 150}


def retort_orders(export):
    """Recover the three coproducts in a single cycle at the receiving machine."""
    if any(g['id']=='retort_gas' for g in export['goods']):
        return
    export['goods'].append(dict(id='retort_gas', name='Retort Gas', unit='kg', display_unit='kg',
                                category='mass', transport_class='gas', tags=['building_only','catalogue','fuel']))
    export['grades'].append(dict(good_id='retort_gas',level=1,name='Raw retort gas',value_mult=1,icon_modifier=''))

    def product(good, qty=1):
        return dict(good=good,grade=1,qty=qty)

    def feed(good, qty=1, grade=1):
        return dict(good=good,min_grade=grade,qty=qty)

    def order(key, name, station, hosts, inputs, outputs, role, detail):
        return dict(id=key, name=name, product_family=outputs[0]['good'], duration=3600,
                    knowledge_domain='mechanical', consumes=inputs, produces=outputs,
                    production=dict(group='Heat and fuels',station=station,label=name,retort=role,detail=detail),
                    hosts=hosts, building_type=hosts[0],requires=[dict(capability='production_orders',min_level=1)])

    rows=export['recipes']
    # Older drafts included direct coal-to-tar and coal-to-liquor orders.
    # The current review shows the live connected recipes instead.
    rows[:]=[r for r in rows if r['id'] not in ('order_tar_1_a2a3bc5d286b','order_ammonia_liquor_1_e029a3debb0c')]
    tar=next((i for i,r in enumerate(rows) if r['product_family']=='tar'),len(rows))
    rows.insert(tar,order(
        'order_retort_gas', 'Retort Gas · Heat coal', 'Retort', ['retort','brick_retort','alloy_retort'],
        [feed('coal',2,2),feed('heat')], [product('retort_gas',2)], 'produce',
        'Connect Gas Out to a burner for heat or a condenser for three products. Assign a worker at each machine.'))
    gas=max((i+1 for i,r in enumerate(rows) if r['product_family']=='coal_gas'),default=len(rows))
    rows.insert(gas,order(
        'order_ammonia_liquor_1_e029a3debb0c', 'Condense Retort Gas · Tar, Ammonia Liquor and Fuel Gas',
        'Condenser', ['condenser','condenser_g2','condenser_g3'],
        [feed('retort_gas',2),feed('water')], [product('ammonia_liquor'),product('tar'),product('fuel_gas')],
        'condense','Join Gas In to the retort’s Gas Out. Water comes from settlement supplies.'))
    rows.append(order(
        'order_burn_retort_gas','Heat G1 · Burn Retort Gas','Burner',
        ['burner_g1','burner_g2','burner_g3','burner_g4'], [feed('retort_gas',2)],[product('heat',2)],
        'burn','Join Fuel In to the retort’s Gas Out. Burning the gas gives up all three condenser products.'))


# Only processes in the gas-processing, steam cracking or derivatives trains.
# Pin each choice to its existing order so that biomass and other routes to
# the same output cannot be silently included on a catalogue refresh.
PETROCHEMICAL_TRAINS = {
    'Gas treatment and synthesis gas': [
        ('fuel_gas_2_6e84b8688a1e', 'Reform methane'),
        ('fuel_gas_2_a6af2b673920', 'Reform light fuel gas'),
        ('fuel_gas_2_3d74df7029a8', 'Blend synthesis gas'),
        ('fuel_gas_3_c9b2428cc27a', 'Purify fuel gas'),
        ('fuel_gas_3_e997c910b350', 'Treat sour gas'),
        ('hydrogen_1_4e9ac772eeef', 'Steam reforming'),
        ('hydrogen_1_0d9dab7ade51', 'Shift and separate'),
    ],
    'Olefin production and separation': [
        ('olefins_1_5ef62f189478', 'Crack naphtha'),
        ('olefins_2_6289d6061530', 'Crack ethane and separate'),
        ('olefins_2_8af84d49d12a', 'Separate light olefins'),
        ('olefins_3_fce1d387e76a', 'Separate heavy olefins'),
    ],
    'Refined products': [
        ('aromatics_1_b1f083cc1541', 'Reform naphtha'),
        ('methanol_1_b54e56d83f36', 'Synthesise methanol'),
        ('solvent_2_5b42ede540b1', 'Separate naphtha solvent'),
        ('lubricant_2_604be0e270b5', 'Make synthetic lubricant from olefins'),
    ],
}


# Distinguish e.g. heavy-oil lubricant from the later olefin-based route.
PETROLEUM_PROCESSES = {(product, frozenset(feeds.split())) for product, feeds in [
    ('light_oil', 'crude_oil'),  # five distillation cuts
    ('vacuum_residue', 'heavy_oil_fraction heat'),
    ('fuel_gas', 'heavy_oil_fraction heat'),
    ('lubricant', 'heavy_oil_fraction'),
    ('kerosene', 'medium_oil_fraction'),
    ('diesel', 'medium_oil_fraction hydrogen'),
    ('diesel', 'diesel filter_media'),
    ('naphtha', 'light_oil'),
    ('naphtha', 'naphtha light_oil filter_media hydrogen heat'),
]}


# Catalogue workstations and compounding jobs served by the batch plant.
# Distillery cuts and oil-derived solvents stay at their existing stations.
CHEMICAL_STATIONS = {
    'Chemical plant', 'Specialist chemical works', 'Brine works or chemical plant',
    'Catalyst works', 'Chemicals', 'Closed solvent plant', 'Specialist cleaning line',
}


def chemical_order(order):
    station = order['production']['station']
    return (station in CHEMICAL_STATIONS or
            (station == 'Mixer' and order['product_family'] in {'paint','cleaning_products'}))


def manufacturing_order(order):
    # Only use the production lines inside the factory. Other press orders
    # include food, construction materials and high-pressure diamond synthesis.
    spec=order['production']
    machine=order['building_type'].split('_g')[0]
    # Only new medical builds belong on the line. Recovery stays at workshops.
    if machine=='assembly' and order['product_family'] in {'medical_robots','medical_imaging_equipment'}:
        return not spec.get('line')
    return (machine in {'drawing_extrusion','press','machine_tool','joining','assembly'}
            and spec['group'] in {'Alloys and parts','Machinery','Electronics'}
            and order['product_family']!='diamond' and not spec.get('line'))


# Water to cool one cast of steel in the refinery, by grade.
STEEL_WATER = {1: 5, 2: 1, 3: 1}


def metal_refining(orders):
    """Route each melt to one bay and combine each mould/cooler pair on the core."""
    core = 'metal_refinery_g1'
    # Discard previously generated casting cycles before rebuilding from source orders.
    orders[:] = [r for r in orders if r['building_type'] != core]
    moulds = {}
    coolers = {}
    for order in orders:
        spec = order['production']
        family = order['product_family']
        machine = order['building_type'].split('_g')[0]
        if machine == 'casting_mould' and order['produces'][0]['good'].startswith('hot_cast_'):
            hot = order['produces'][0]
            key = (hot['good'], hot['grade'])
            assert key not in moulds
            moulds[key] = order
            continue
        if machine == 'cooling' and order['consumes'][0]['good'].startswith('hot_cast_'):
            hot = order['consumes'][0]
            key = (hot['good'], hot['min_grade'])
            assert key not in coolers
            coolers[key] = order
            continue
        if machine == 'process_chamber' and (family.endswith('_alloy') or family == 'molten_steel'):
            bay = 'steelmaking'
        elif spec['group'] == 'Metals' and spec['station'] in {
                'Furnace','Blast furnace','Shaft furnace','Furnace / refinery',
                'Refinery','Smelter','Retort and condenser','Refinery and electrolyser',
                'Precious metals works','Electric furnace','Electrolyser','Specialist refinery',
                'Alumina refinery'}:
            # These furnace charges deliberately combine two metals. Reductants
            # such as silicon in magnesium extraction do not make an alloy.
            if family in {'ferrochrome', 'ferromanganese'}:
                bay = 'steelmaking'
            else:
                bay = {'liquid_reactor':'wet_refining', 'electrolyser':'electrolysis',
                       'furnace':'smelting', 'retort':'smelting', 'brick_retort':'smelting'}[machine]
        else:
            continue
        assert not spec.get('line')
        order['hosts'] = [h for h in order['hosts'] if h not in
                          {core, 'metal_refinery_g2', 'smelting', 'steelmaking', 'wet_refining', 'electrolysis'}] + [bay]

    assert moulds and moulds.keys() == coolers.keys()
    for key, mould in moulds.items():
        cooler = coolers[key]
        metal = cooler['produces'][0]
        feed = mould['consumes'][0]
        assert len(mould['produces']) == 1 and mould['produces'][0]['qty'] == cooler['consumes'][0]['qty']
        assert feed['good'].startswith('molten_') and feed['min_grade'] == feed['max_grade'] == metal['grade'] == key[1]
        name = cooler['name'].removeprefix('Cool ').split(' · ')[0]
        orders.append(dict(cooler, id=f"order_refinery_cast_{metal['good']}_{metal['grade']}",
                           name=name+' · Cast and cool', building_type=core, hosts=[core],
                           consumes=mould['consumes'] + cooler['consumes'][1:] + (
                               [line('water', STEEL_WATER[metal['grade']])] if metal['good'] == 'steel' else []),
                           duration=mould['duration'] + cooler['duration'],
                           production=dict(group='Metals', station='Metal Refinery', label='Cast and cool',
                                           casting=[mould['id'], cooler['id']])))


def revise(export):
    retort_orders(export)
    pending = dict(RECIPES)
    vehicles = dict(VEHICLES)
    for recipe in export['recipes']:
        if not recipe['produces']:
            continue
        first = recipe['produces'][0]
        change = pending.pop((first['good'], first['grade'], recipe['production'].get('label')), None)
        if change:
            recipe['consumes'] = [dict(line) for line in change[0]]
            recipe['production']['detail'] = change[1]
        for line in vehicles.pop((first['good'], first['grade'], recipe['production'].get('label')), []):
            if all(line['good'] != t['good'] for t in recipe['consumes']):
                recipe['consumes'].append(dict(line))
    assert not pending and not vehicles, f'The review no longer contains {[*pending, *vehicles]}'
    added = {recipe['id']: recipe for recipe in ADDED}
    export['recipes'] = [r for r in export['recipes'] if r['id'] not in added]
    for recipe in added.values():
        family = [i for i, r in enumerate(export['recipes']) if r['product_family'] == recipe['product_family']]
        export['recipes'].insert(family[-1]+1, recipe)
    for station in export['rules']['healthcare']['stations']:
        station['daily'] = CLINIC_DAILY[station['grade']]
    export['grades'] = [g for g in export['grades'] if g['good_id'] != 'concrete']
    at = next(i for i, g in enumerate(export['grades']) if g['good_id'] == 'concrete_block')
    export['grades'][at:at] = [dict(good_id='concrete', level=i+1, name=n, value_mult=v, icon_modifier='')
                               for i, (n, v) in enumerate([('Lime concrete', 1), ('Slag concrete', 1.5), ('Portland concrete', 2.3)])]
    for grade in export['grades']:
        grade['name'] = GRADES.get((grade['good_id'], grade['level']), grade['name'])
    # A self-contained facility can run the same processes internally.
    # Keep standalone process lines and their reservations untouched.
    orders=export['recipes']
    # Share the actual standalone orders here. Keep steam cracking, gas
    # treatment and downstream synthesis out of the crude refinery.
    for order in orders:
        inputs={line['good'] for line in order['consumes']}
        family=order['product_family']
        host='petroleum_refinery_g1'
        if (family, frozenset(inputs)) in PETROLEUM_PROCESSES and host not in order['hosts']:
            assert not order['production'].get('line')
            order['hosts'].append(host)
    # Standalone equipment still runs the same recipes. Only processes
    # needing a linked line get a dedicated, self-contained plant order.
    plant='petrochemical_plant_g1'
    chemical='chemical_plant_g1'
    polymer='polymer_works_g1'
    orders[:]=[r for r in orders if r['building_type'] not in (plant,chemical,polymer)]
    approved={'order_'+key for rows in PETROCHEMICAL_TRAINS.values() for key,_ in rows}
    assert len(approved)==15
    for original in list(orders):
        spec=original['production']
        if original['id'] in approved:
            approved.remove(original['id'])
            host,station=plant,'Petrochemical Plant'
        elif chemical_order(original):
            host,station=chemical,'Chemical Plant'
        elif spec.get('station')=='Polymer plant' and spec.get('line') and 'waste_g1' not in original['hosts']:
            host,station=polymer,'Polymer Works'
        else:
            continue
        if not spec.get('line'):
            if host not in original['hosts']:
                original['hosts'].append(host)
            continue
        production=dict(spec,station=station,derived_from=original['id'])
        del production['line']
        prefix=host.removesuffix('_g1')
        orders.append(dict(original,id=f'order_{prefix}_'+original['id'].removeprefix('order_'),
                           hosts=[host],building_type=host,production=production))
    assert not approved, f'Missing petrochemical recipes {approved}'
    freshen_diesel(orders)
    owner_batches(orders)
    grade_one_wire(orders)
    concrete(orders)
    arc_furnaces(orders)
    # Both core grades run the same orders.
    metal_refining(orders)
    factory='manufacturing_core_g1'
    core_hosts={plant,chemical,polymer,'petroleum_refinery_g1','metal_refinery_g1',factory}
    for order in orders:
        hosts=order['hosts']
        if manufacturing_order(order) and factory not in hosts:
            hosts.append(factory)
        for site in list(hosts):
            if site in core_hosts:
                advanced=site.removesuffix('_g1')+'_g2'
                if advanced not in hosts:hosts.append(advanced)
    # Power is displayed in kW. Electricity recipes use MWh per game-hour.
    # These are dedicated generator orders, independent of shaft generators.
    for grade,kw in ((1,5000),(2,10000)):
        host=f'gas_power_plant_g{grade}'
        orders[:]=[r for r in orders if r['building_type']!=host]
        orders.append(dict(
            id='order_'+host,name=f'Gas turbine generation · {kw:,} kW',
            product_family='electricity',building_type=host,hosts=[host],
            duration=3600,knowledge_domain='electrical_engineering',
            consumes=[dict(good='methane',qty=100*grade,min_grade=1)],
            produces=[dict(good='electricity',qty=kw/1000,grade=1)],
            production=dict(group='Heat and fuels',station='Gas Power Plant',
                            label='Gas turbine generation',detail='Continuous supply. Unused power is discarded.'),
            requires=[dict(capability='production_orders',min_level=1)]))
    return export


def save(export):
    def encode(x):
        return json.dumps(x, ensure_ascii=False, separators=(',', ':'))
    chunks = []
    for key, value in export.items():
        content = '[\n'+',\n'.join(encode(row) for row in value)+'\n]' if isinstance(value, list) else encode(value)
        chunks.append(encode(key)+':'+content)
    CATALOGUE.write_text('{\n'+',\n'.join(chunks)+'\n}\n')


if __name__ == '__main__':
    save(revise(json.loads(CATALOGUE.read_text())))
    print(len(RECIPES)+len(VEHICLES), 'recipes revised,', len(ADDED), 'added')
