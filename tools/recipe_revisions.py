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
        [need('copper', 4)], 'Draw seamless tube from electrolytic copper.'),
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
          ('wire', 1): 'Iron or salvaged',
          # The same metal has the same name while it is molten or glowing.
          **{(state+good, level): name for state in ('', 'molten_', 'hot_cast_') for good, level, name in [
              ('durable_alloy', 1, 'Hardened steel or white cast iron'), ('flexible_alloy', 2, 'Spring copper or aluminium bronze')]}}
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
    'order_piping_2_6a2c9b8f2c2c': ('From copper', [line('copper', 6, 3)], 2),
    'order_wire_2_e47445a95529': ('From copper', [line('copper', 2, 3)], 24),
    'order_copper_plates_1_bd2e36c05265': ('Press', [line('copper', 6, 2)], 12),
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
    ('order_piping_2_74152a7803b1', 'Copper sleeve on grade 1 pipe'): ([line('copper', 2, 3), line('piping', 2, 1, 1)], 2, ''),
    ('order_wire_2_e47445a95529', 'Copper over grade 1 wire'): ([line('wire', 12, 1, 1), line('copper', 2, 3)], 30, ''),
    ('order_wire_2_e47445a95529', 'Strand and coat grade 1 wire'): ([line('wire', 36, 1, 1), line('copper', 4, 3)], 60, ''),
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
# Mixers G1 to G3 stand at Tech Levels 1, 3 and 5 (docs/mixer.md).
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
        hosts = ['mixer_g1', 'mixer_g2', 'mixer_g3'][level-1:]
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

# Owner, 26 December 2026 (evening): the materials the shops wait for, docs/recipe-rulings.md.
SHOPS = ['workshop', 'advanced_workshop', 'modern_workshop', 'advanced_workshop_g4']
# Owner, 26 December 2026 (night): the Cutter is the Machine Tool. The saw bench is its grade 1, and the older machine tools are grades 2 to 5.
MACHINE_TOOLS = ['machine_tool_g1', 'machine_tool_g2', 'machine_tool_g3', 'machine_tool_g4', 'machine_tool_g5']
SLID = {'machine_tool_g1': 'machine_tool_g2', 'machine_tool_g2': 'machine_tool_g3', 'machine_tool_g3': 'machine_tool_g4', 'machine_tool_g4': 'machine_tool_g5',
        'cutter_g1': 'machine_tool_g1', 'cutter_g2': 'machine_tool_g3', 'cutter_g3': 'machine_tool_g4', 'cutter_g4': 'machine_tool_g5'}
FURNACES = ['furnace', 'furnace_g2', 'furnace_g3', 'furnace_g4']
MOULDS = ['casting_mould', 'casting_mould_g2', 'casting_mould_g3']
COPPER = {1: ('Recovered', 1), 2: ('Fire-refined', 1.5), 3: ('Electrolytic', 2.3), 4: ('High-conductivity electrolytic', 3.5),
          5: ('Oxygen-free / silver-bearing', 5)}
GLASS = {1: 'Bottle glass', 2: 'Flat glass', 3: 'Low-iron / borosilicate glass', 4: 'Alkali-free / fused silica glass'}


def shift_copper(orders):
    """Every copper good moves up one grade, because recovered copper is now grade 1. Runs once."""
    if any(t['good'] == 'copper' and t['grade'] == 5 for r in orders for t in r['produces']):
        return
    metals = {'copper', 'molten_copper', 'hot_cast_copper'}
    for order in orders:
        for entry in order['consumes']+order['produces']:
            if entry['good'] in metals:
                for key in ('min_grade', 'max_grade', 'grade'):
                    if key in entry:
                        entry[key] += 1
        parts = order['id'].split('_')
        if order['product_family'] in metals and 'copper' in parts:
            at = parts.index('copper')+1
            old, parts[at] = parts[at], str(int(parts[at])+1)
            order['id'] = '_'.join(parts)
            order['name'] = order['name'].replace(f'Copper G{old}', f'Copper G{parts[at]}')


def slide_machine_tools(export):
    """Puts the Cutters and the machine tools in one line of five grades. Runs once."""
    if not any('cutter_g1' in order['hosts'] for order in export['recipes']):
        return
    for order in export['recipes']:
        # Whatever a Cutter of grade 1 did, the lathe shop of grade 2 does too, because it keeps the saw.
        first = min((MACHINE_TOOLS.index(SLID[h]) for h in order['hosts'] if h in SLID), default=None)
        if first is None:
            continue
        at = min(order['hosts'].index(h) for h in order['hosts'] if h in SLID)
        others = [h for h in order['hosts'] if h not in SLID]
        order['hosts'] = others[:at]+MACHINE_TOOLS[first:]+others[at:]
        order['building_type'] = SLID.get(order['building_type'], order['building_type'])
        if order['production'].get('station') == 'Cutter':
            order['production']['station'] = 'Sawing'
    rules = export['rules']
    for key in ('buildCosts', 'module_bills'):
        rules[key] = {SLID.get(site, site): value for site, value in rules[key].items()}
    for entry in rules['installations']:
        entry['site'] = SLID.get(entry['site'], entry['site'])


ACID = {1: ('Sulfuric', 1), 2: ('Hydrochloric', 1.5), 3: ('Hydrofluoric', 2.3)}


def shift_acid(orders):
    """Vinegar is no acid grade (owner, 26 December 2026): sulfuric, hydrochloric and hydrofluoric acid are grades 1 to 3. Runs once."""
    if not any(t['good'] == 'acid' and t['grade'] == 4 for r in orders for t in r['produces']):
        return
    orders[:] = [r for r in orders if not (r['product_family'] == 'acid' and r['produces'][0]['grade'] == 1)]
    for order in orders:
        if order['id'] == 'order_cleaning_products_1_22cf361b307e':
            continue  # Rewritten in materials(): it always meant vinegar.
        for entry in order['consumes']+order['produces']:
            if entry['good'] == 'acid':
                for key in ('min_grade', 'max_grade', 'grade'):
                    if key in entry:
                        entry[key] = max(1, entry[key]-1)
        if order['product_family'] == 'acid':
            for level in (2, 3, 4):
                if f'acid_{level}_' in order['id']:
                    order['id'] = order['id'].replace(f'acid_{level}_', f'acid_{level-1}_')
                    order['name'] = order['name'].replace(f'Acid G{level}', f'Acid G{level-1}')
                    if 'derived_from' in order['production']:
                        order['production']['derived_from'] = order['production']['derived_from'].replace(f'acid_{level}_', f'acid_{level-1}_')
                    break


def out(good, qty, grade=1):
    return dict(good=good, grade=grade, qty=qty)


def materials(orders):
    known = {r['id']: r for r in orders}

    def change(key, consumes=None, produces=None, label=None, hosts=None, detail=None, station=None):
        order = known[key]
        if consumes is not None: order['consumes'] = consumes
        if isinstance(produces, (int, float)): order['produces'][0]['qty'] = produces
        elif produces is not None: order['produces'] = produces
        if label is not None:
            order['name'] = order['name'].split(' · ')[0]+' · '+label
            order['production']['label'] = label
        if hosts is not None: order['hosts'], order['building_type'] = list(hosts), hosts[0]
        if detail is not None: order['production']['detail'] = detail
        if station is not None: order['production']['station'] = station
        return order

    def drop(*keys):
        orders[:] = [r for r in orders if r['id'] not in keys]

    def add(near, good, name, level, label, hosts, consumes, produces, detail='', station=None, domain=None, group=None, **spec):
        """A recipe the review never had, listed after `near`."""
        at = known[near]
        order = manufacture(good, name, level, label, group or at['production']['group'], domain or at['knowledge_domain'], list(hosts), consumes, detail)
        order['produces'] = produces if isinstance(produces, list) else [out(good, produces, level)]
        order['production']['station'] = station or at['production']['station']
        order['production'].update(spec)
        drop(order['id'])
        orders.insert(orders.index(known[near])+1, order)
        known[order['id']] = order
        return order

    # Copper. G1 is recovered, G2 comes from ore, from vinegar or from the furnace, G3 from basic electrolysis.
    ore, remelt, wire = 'order_copper_2_19cd0602ba42', 'order_copper_2_07dd787dcd5a', 'order_copper_2_836a4861447f'
    if remelt not in known: remelt, wire = 'order_copper_3_07dd787dcd5a', 'order_copper_3_836a4861447f'
    for key, consumes, produces, label, hosts in [
            (ore, [line('copper_ore', 12), line('heat', 1, 2)], [out('molten_copper', 6, 2), out('slag', 6)], 'Smelt ore', FURNACES),
            (remelt, [line('copper', 12, 1, 1), line('heat', 1, 2)], [out('molten_copper', 8, 2), out('scrap', 4)], 'Melt recovered copper', FURNACES),
            (wire, [line('wire', 24, 2, 2), line('heat', 1, 2)], [out('molten_copper', 2, 2)], 'Melt old copper wire', FURNACES)]:
        order = change(key, consumes, produces, hosts=hosts)
        order['name'] = 'Molten Copper G2 · '+label
        order['production']['label'] = label
        order['id'] = key.replace('copper_3', 'copper_2')
        known[order['id']] = order
    for order in orders:  # Sorting waste metal in a furnace gives melted copper, not cathodes.
        for entry in order['produces']:
            if entry['good'] == 'copper' and order['product_family'] == 'iron': entry['grade'] = 2
    contacts = next(k for k in known if k.endswith('copper_2_59225272d3ab') or k.endswith('copper_1_59225272d3ab'))
    order = change(contacts, [line('electrical_components', 4, 1, 1)], [out('copper', 2), out('waste_metal', 1)], hosts=SHOPS,
                   detail='Break up salvaged contacts by hand.', station='Workshop')
    order['id'], order['name'], order['production']['label'] = 'order_copper_1_59225272d3ab', 'Copper G1 · Recover from old contacts', 'Recover from old contacts'
    known[order['id']] = order
    add(order['id'], 'copper', 'Copper', 1, 'Recover from E-Waste', SHOPS, [line('e_waste', 6)],
        [out('copper', 1), out('scrap', 3), out('salvaged_plastic', 1)], 'Strip cables and boards by hand.')
    add(order['id'], 'copper', 'Copper', 2, 'Strip with vinegar', SHOPS, [line('copper', 6, 1, 1), line('vinegar', 2)],
        [out('copper', 4, 2), out('scrap', 2)], 'Vinegar lifts the tarnish and loosens plating and solder. Slower than a furnace, but it needs no heat.')
    add(order['id'], 'copper', 'Copper', 3, 'Basic electrolysis', ['electrolyser_g1', 'electrolyser_g2', 'electrolyser_g3'],
        [line('copper', 8, 2, 2), line('acid', 1, 1, 1), line('electricity', .02)], [out('copper', 8, 3), out('toxic_sludge', 1)],
        'Copper leaves the raw plate and settles clean on the other. It comes out solid, so it needs no casting.', station='Refinery and electrolyser')
    drop('order_cast_copper_3', 'order_cool_copper_3', 'order_refinery_cast_copper_3')
    # Lead and zinc.
    change('order_lead_1_784ae0d88bbb', [line('galena', 12), line('heat', 1)], 6)
    change('order_zinc_1_048a561d7cd5', [line('zinc_ore', 12), line('heat', 1)], 6)
    for key in ('copper_ore_1_e8e3ab73d034', 'galena_1_4b4df655cb47', 'zinc_ore_1_187de49a1c89'):
        change('order_'+key, [line('mixed_ore', 12)], 12)
    for metal, grade, qty in (('copper', 2, 8), ('lead', 1, 6), ('zinc', 1, 6)):
        for step in ('cast', 'cool'):
            order = known[f'order_{step}_{metal}_{grade}']
            order['consumes'][0]['qty'] = order['produces'][0]['qty'] = qty
    # Lumber comes from a Machine Tool, which saws from grade 1. Its waste is Forestry Waste or Woodchips.
    lumber = 'order_sawn_lumber_1_24b04843bd00'
    change(lumber, [line('wood', 16)], [out('sawn_lumber', 12), out('forestry_waste', 4)], hosts=MACHINE_TOOLS, station='Sawing')
    add(lumber, 'sawn_lumber', 'Sawn Lumber', 1, 'Saw logs and chip the waste', MACHINE_TOOLS, [line('wood', 16)],
        [out('sawn_lumber', 12), out('woodchips', 4)])['name'] = 'Sawn Lumber · Saw logs and chip the waste'
    for key in ('order_woodchips_1_d4bb524b270e', 'order_woodchips_1_963bc84dd464'): change(key, hosts=MACHINE_TOOLS, station='Sawing')
    for key, first in (('order_window_frame_1_f06f087eaafd', 1), ('order_roof_tiles_1_544c6d137fad', 1), ('order_roof_tiles_2_976f424d05da', 3),
                       ('order_window_frame_2_18761b875727', 3), ('order_magnetic_core_1_ae0c203be139', 3), ('order_magnetic_core_2_11e07fd59a0c', 4),
                       ('order_window_frame_3_7ed59c5db1bc', 4), ('order_magnetic_core_3_45904cbd0941', 4), ('order_magnetic_core_4_c168a04d1b22', 5),
                       ('order_frame_4_843f7e3d137d', 5)):
        known[key]['hosts'] = [h for h in known[key]['hosts'] if h not in MACHINE_TOOLS]+MACHINE_TOOLS[first-1:]
    # Leather. The older recipe in recipes.json is the Workshop's own.
    # Acid. Sulfur comes late, gypsum can be dug at Tech Level 2: roasted with carbon it gives off the gas and leaves lime.
    add('order_acid_1_c71fc5ae44d0', 'acid', 'Acid', 1, 'Roast gypsum', ['process_column_g1', 'process_column_g2', 'process_column_g3', 'process_column_g4'],
        [line('gypsum', 6), line('carbon', 1), line('water', 1), line('heat', 1, 3)], [out('acid', 3), out('lime', 2)],
        'Gypsum and carbon give off sulfur gas at High heat. Water takes it up in the tower as sulfuric acid.')
    change('order_cleaning_products_1_22cf361b307e', [line('vinegar', 1), line('water', 2), line('bottles', 1)], [out('cleaning_products', 2)],
           detail='Vinegar lifts limescale from taps, pipes and wash equipment.')
    for label, acid in (('Pickle in vinegar', 'vinegar'), ('Pickle in acid', 'acid')):
        order = add('order_leather_2_8883c4de883b', 'leather', 'Leather', 1, label, ['leather_g1', 'leather_g2'],
                    [line('hides', 8), line(acid, 2, 1, 1), line('water', 4)], [out('leather', 4), out('wastewater', 4)], 'The bath leaves dirty water.')
        if acid == 'vinegar': order['production']['bench'] = False
        orders.remove(order); orders.insert(orders.index(known['order_leather_2_8883c4de883b']), order)
    # Wood burns to Low heat in a Basic Oven, which the kiln and the kitchens then draw on.
    for order in orders:
        if order['product_family'] == 'heat' and 'kiln' in order['hosts']:
            order['hosts'] = [h for h in order['hosts'] if h != 'kiln']+(['basic_oven'] if 'Firebox' in order['name'] else [])
    # Cement, lime and glass.
    change('order_cement_1_e13a057819b9', [line('lime', 4), line('sand', 2)], 4)
    change('order_lime_1_167252b4ac01', [line('limestone', 6), line('heat', 1, 2)], [out('lime', 4), out('carbon_dioxide', 2)])
    sand = 'order_molten_glass_1_ab070c896ea6'
    change(sand, [line('sand', 12), line('alkali', 2), line('lime', 1), line('heat', 1, 3)], 12, 'From sand')['research'] = 'glass_from_sand'
    broken = add(sand, 'molten_glass', 'Molten Glass', 1, 'From broken glass', FURNACES+['kiln'], [line('broken_glass', 12), line('heat', 1, 2)], 2,
                 'Sort, wash and melt what the ruins give.')
    broken['research'] = 'glass_melting'
    orders.remove(broken); orders.insert(orders.index(known[sand]), broken)
    glass = add(sand, 'glass', 'Glass', 1, 'Pour and cool', MOULDS+['kiln'], [line('molten_glass', 2, 1, 1)], 2, station='Glass forming')
    glass['research'] = 'glass_melting'
    pane = change('order_window_glazing_1_9195b38a76ab', [line('molten_glass', 2)], 4)
    if 'kiln' not in pane['hosts']: pane['hosts'].append('kiln')
    for order in orders:
        order['name'] = order['name'].replace('Glass Cullet', 'Glass')
    # Tools G1. Mending broken tools stays the Workshop's own older recipe, and so does its version of Metal Scrap.
    tool = 'order_tool_2_0c288d0e7686'
    for label, consumes, qty in reversed([
            ('From wood and a little iron', [line('wood', 4), line('iron', 2)], 4), ('From wood and iron', [line('wood', 4), line('iron', 4)], 8),
            ('From iron and fasteners', [line('iron', 6), line('fastener', 12)], 12), ('From metal scrap', [line('scrap', 8), line('wood', 2)], 4)]):
        order = add(tool, 'tool', 'Tool', 1, label, MACHINE_TOOLS[1:], consumes, qty)
        if label == 'From metal scrap': order['production']['bench'] = False
        orders.remove(order); orders.insert(min(i for i, r in enumerate(orders) if r['product_family'] == 'tool'), order)
    change('order_tool_2_ba21e0ed0ebe', [line('tool', 4, 1, 1), line('steel', 1), line('drill', 1, 1, 3)], 4, detail='Recover usable parts from the previous grade.')
    drop('order_tool_2_f6240072cf4f')
    # Shop goods in batches.
    for key, consumes, qty, *label in [
            ('order_magnetic_core_2_11e07fd59a0c', [line('steel', 4, 2), line('silicon', 1)], 4),
            ('order_electrical_components_2_e6c78ce462e2', [line('copper_plates', 4), line('insulator', 4), line('wire', 8, 2), line('fastener', 24, 2)], 8),
            ('order_drill_2_e1c794f9db6e', [line('steel', 2), line('moving_parts', 1), line('fastener', 2)], 2),
            ('order_tyre_1_b0ecb0c78fc7', [line('rubber', 4), line('sulfur', 1)], 3),
            ('order_tyre_1_953b3913db47', [line('rubber', 4), line('sulfur', 1), line('fabric', 2, 2)], 4),
            ('order_rubber_2_066f33d361e7', [line('olefins', 4), line('aromatics', 4)], 8),
            ('order_copper_foil_1_6891834a661d', [line('copper_plates', 2)], 8),
            ('order_roof_tiles_2_976f424d05da', [line('sheet', 4, 2), line('fastener', 4)], 12),
            ('order_window_frame_1_f06f087eaafd', [line('sawn_lumber', 4)], 4),
            ('order_window_hardware_1_3838ae5dc526', [line('moving_parts', 1), line('fastener', 4), line('flexible_alloy', 1)], 4),
            ('order_window_1_5510e96bf2ab', [line('window_glazing', 4), line('window_frame', 4), line('window_hardware', 4), line('fastener', 12)], 4, 'Assemble'),
            ('order_window_2_b47a163d4dca', [line('window_glazing', 6, 2), line('window_frame', 6, 2), line('window_hardware', 12, 2), line('fastener', 18, 2)], 6, 'Assemble'),
            ('order_moving_parts_1_91b20375c075', [line('ceramics', 4)], 4),
            ('order_moving_parts_2_01cca660fef0', [line('scrap', 6), line('solvent', 1, 3), line('electricity', .02)], 4),
            ('order_insulator_2_a1fc497e4ff4', [line('insulator', 6, 1, 1), line('rubber', 2), line('fastener', 6)], 6),
            ('order_motor_2_50c7bfdef302', [line('motor', 2, 1, 1), line('wire', 4, 2), line('lubricant', 1)], 2),
            ('order_vessel_2_8cdcd9d833d5', [line('vessel', 2, 1, 1), line('steel', 2)], 2),
            ('order_wire_3_bbe6ac1fd09e', [line('wire', 8, 2, 2), line('rubber', 1)], 8, 'Insulate grade 2 wire')]:
        change(key, consumes, qty, *label)
    add('order_wire_3_bbe6ac1fd09e', 'wire', 'Wire', 3, 'From grade 4 copper', known['order_wire_3_bbe6ac1fd09e']['hosts'],
        [line('copper', 8, 4), line('rubber', 2)], 24)
    # Carbide in Furnace G2, so that Welding Equipment comes at Tech Level 3.
    carbide = known['order_calcium_carbide_1_acca94a64c6e']
    if 'furnace_g2' not in carbide['hosts']: carbide['hosts'].insert(0, 'furnace_g2'); carbide['building_type'] = 'furnace_g2'
    # The grade 1 steel modules have their own older recipes for these steps.
    for key, site in (('order_molten_steel_1_2dccd52aa5da', 'process_chamber'), ('order_hot_cast_steel_1_c81f80197cf7', 'casting_mould'),
                      ('order_steel_1_2bb4033f561c', 'cooling')):
        known[key]['hosts'] = [h for h in known[key]['hosts'] if h != site]
        known[key]['building_type'] = known[key]['hosts'][0]
    # A megawatt-hour for one small item is more than a village makes in days.
    for order in orders:
        good = order['produces'][0] if order['produces'] else None
        if good and good['grade'] <= 2 and good['good'] not in ('heat', 'steam', 'compute', 'maintenance'):
            for entry in order['consumes']:
                if entry['good'] == 'electricity' and entry['qty'] in (1, 2): entry['qty'] = .01*good['grade']


def material_grades(export):
    copper = {'copper', 'molten_copper', 'hot_cast_copper'}
    out_rows, done = [], set()
    for row in export['grades']:
        if row['good_id'] in copper:
            if row['good_id'] in done: continue
            done.add(row['good_id'])
            for level, (name, value) in COPPER.items():
                # Basic electrolysis gives solid cathodes, so grade 3 is never molten. (Grade 1 is not either, but every good needs that row.)
                if row['good_id'] != 'copper' and level == 3: continue
                out_rows.append(dict(row, level=level, name=name, value_mult=value if row['good_id'] == 'copper' else 1))
        else:
            if row['good_id'] == 'glass': row['name'] = GLASS[row['level']]
            if row['good_id'] == 'acid':
                if row['level'] not in ACID: continue
                row['name'], row['value_mult'] = ACID[row['level']]
            out_rows.append(row)
    export['grades'] = out_rows
    for bill in export['rules']['module_bills'].get('concentrate_beneficiation_g1', []):
        if bill['good'] == 'hydraulic_equipment': bill['min_grade'] = 1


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
                bay = {'liquid_reactor':'wet_refining', 'wet_refining':'wet_refining', 'electrolyser':'electrolysis',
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


GAS_REACTORS = [f'gas_reactor_g{g}' for g in (1, 2, 3)]
REFORMERS = [f'flow_heater_g{g}' for g in (1, 2, 3)]
TOWERS = [f'process_column_g{g}' for g in (1, 2, 3, 4)]
# Equipment a grade adds, and what cannot be made without it: not even at half speed one grade lower.
REACTOR_EQUIPMENT = {
    'regenerator': (2, ['order_fuel_gas_1_0e0e7d85650f', 'order_thermoplastic_2_e6961a562aba']),
    'solids feeder': (2, ['order_fuel_gas_2_8023b3c0da32', 'order_fuel_gas_2_dd4eca03da8c',
                          'order_fuel_gas_2_7aba4795ecd8', 'order_fuel_gas_2_ea9516656814']),
    'high-pressure stage': (3, ['order_diesel_2_c441ae16bb5f', 'order_ammonia_1_a23e673c86fa']),
}
PRESSED = ['order_ammonia_1_af0061d493d5', 'order_methanol_1_d22ba507dd7f', 'order_methanol_1_b54e56d83f36']
COOLED = ['order_formaldehyde_1_719cb6a7dc4b', 'order_acid_1_c71fc5ae44d0']


def gas_reactors(orders):
    """Owner, 27 December 2026: one Gas Reactor whose grades add equipment and keep what the grade below makes.
    Hydrogen and olefins leave it. A Compressor or a Heat Exchanger works for it by standing against it."""
    by_id = {order['id']: order for order in orders}

    def host(key, new, old=tuple(GAS_REACTORS)):
        order = by_id[key]
        kept = [h for h in order['hosts'] if h not in old and h not in new]
        order['hosts'] = [*new, *kept]
        order['building_type'] = new[0]
        return order

    for key in ('order_hydrogen_1_4e9ac772eeef', 'order_hydrogen_1_0d9dab7ade51', 'order_olefins_1_a58865f6104c'):
        host(key, REFORMERS)['production']['station'] = 'Reformer'
    for key, first in (('order_olefins_2_8af84d49d12a', 1), ('order_olefins_3_fce1d387e76a', 2)):
        host(key, TOWERS[first:])
    for equipment, (grade, keys) in REACTOR_EQUIPMENT.items():
        for key in keys:
            host(key, GAS_REACTORS[grade-1:])['production']['equipment'] = equipment
    for key in PRESSED:
        order = by_id[key]
        # The plant that makes methanol by itself gets an order of its own below.
        order['hosts'] = list(GAS_REACTORS)
        order['production']['line'] = [dict(source=0, beside=True, kinds=[f'compressor_g{g}' for g in (1, 2, 3, 4)],
                                            unless=['gas_reactor_g3'])]
    for key in COOLED:
        host(key, GAS_REACTORS)['production']['line'][0]['touch'] = True


COKERS = [f'coker_g{g}' for g in (1, 2, 3)]


def cokers(orders):
    """Owner, 27 December 2026: one Coker makes all three grades of petroleum coke. Each grade adds the equipment for the next
    and keeps what the one below makes. Heavy oil serves as well as vacuum residue, which only comes at Tech Level 4."""
    by_id = {order['id']: order for order in orders}
    green, calcined, needle = 'order_coke_1_4ddba6c06e55', 'order_coke_2_368b880e9a0e', 'order_coke_3_34784e2d57d1'
    for key, first, equipment in ((green, 0, None), (calcined, 1, 'rotary kiln'), (needle, 2, 'clean feed line')):
        order = by_id[key]
        order['hosts'], order['building_type'] = COKERS[first:], COKERS[first]
        order['production']['station'] = 'Coker'
        if equipment: order['production']['equipment'] = equipment
    by_id[needle]['name'] = 'Petroleum Coke G3 · Needle coke from aromatics'
    by_id[needle]['production'].update(label='Needle coke from aromatics', gate='Clean feed line',
                                       detail='Filters and a feed tower clean the aromatics, so that the coke grows in needles. It becomes the best graphite.')
    # A batch of 12 in and 12 out, as for residue, with less coke and more light cut. The amounts are provisional.
    heavy = json.loads(json.dumps(by_id[green]))
    heavy.update(id='order_coke_1_heavy_oil', name='Petroleum Coke G1 · Coke heavy oil',
                 consumes=[line('heavy_oil_fraction', 10), line('steam', 2, 1, 1), line('heat', 1), line('electricity', .01)],
                 produces=[out('coke', 2), out('naphtha', 5, 2), out('fuel_gas', 3), out('sour_water', 2)])
    heavy['production'].update(label='Coke heavy oil', gate='Coker', detail='Heavy oil straight from the first Process Tower. It leaves less coke than vacuum residue and more naphtha.')
    orders[:] = [order for order in orders if order['id'] != heavy['id']]
    orders.insert(orders.index(by_id[green])+1, heavy)


LIQUID_REACTORS = [f'liquid_reactor_g{g}' for g in (1, 2, 3, 4)]
# The lowest grade that makes each order at full speed, by the equipment it needs. Orders without a name for it can be made
# one grade lower at half speed, if they are goods of G2 or above.
LIQUID_ORDERS = {
    (1, None): ['lithium_salt_1_11d38d8f4a77', 'toiletries_2_8ba5d57ae038', 'catalyst_iron_1_416da9955eae'],
    (2, None): ['lithium_salt_2_cb8568095cb1', 'catalyst_iron_2_48259b0a3aa9', 'catalyst_iron_2_d29bab57ce9f', 'toiletries_3_cde7d5b17c10',
                'catalyst_fischer_tropsch_1_974358ea7383', 'catalyst_cu_zn_1_02b7bdefbc04', 'catalyst_platinum_1_a7069f9817a2',
                'catalyst_co_mo_1_3eaccf71da31', 'catalyst_zeolite_1_bf70ff9e1976', 'iodine_1_7800c69533d9'],
    (2, 'steam jacket'): ['lithium_salt_2_41243b43cb71', 'lithium_salt_3_12887af9b499', 'catalyst_vanadium_1_07c34ec4f9d2',
                          'catalyst_alumina_1_c809a9300d47', 'lubricant_1_37065c111875'],
    (2, 'filters'): ['diesel_2_80027911464e', 'solvent_3_3e04636f89a4'],
    (3, 'high-pressure vessel'): ['diesel_2_890c4fe6ca89', 'diesel_2_f7456256fc5f', 'lubricant_2_604be0e270b5', 'amine_1_4ceea3acc31d',
                                  'thermoplastic_1_82b7a1106756', 'thermoplastic_3_469377636e76'],
    (3, 'second kettle'): ['catalyst_ziegler_natta_1_f8814a99676d', 'solvent_3_4abc5d77fc98', 'toiletries_4_8de17461209d'],
    (4, 'sealed section'): ['acid_3_d9f2181136f2', 'fluorine_1_df766d233d80', 'thermoplastic_3_2cebfd5b9927', 'thermoplastic_4_ea3876caa7af',
                            'aramid_1_c10bac7a8071', 'cleaning_products_4_933f1f6d78d3'],
}
# Resins that a Mixer or a Process Tower prepares and a Liquid Reactor cures. Two of them give off vapour or need the second kettle.
CURED = {'thermoset_plastic_1_4f2cbe9ed8cb': 2, 'thermoset_plastic_1_3b686a9f6e30': 2, 'thermoset_plastic_2_206aa0b8d49c': 2,
         'thermoset_plastic_3_e2e696e10fa8': 3, 'thermoset_plastic_4_b89d2b2cb98d': 3}


def liquid_reactors(orders):
    """Owner, 27 December 2026: one Liquid Reactor in four grades, at Tech Levels 1, 2, 4 and 5. Each adds equipment and keeps what the one
    below makes. Metals leave it: the Metal Refinery's wet bay and the furnaces make them. Which order needs which grade is provisional."""
    by_id = {order['id']: order for order in orders}
    old = {'liquid_reactor_g1', *LIQUID_REACTORS}
    for (grade, equipment), keys in LIQUID_ORDERS.items():
        for key in keys:
            order = by_id['order_'+key]
            others = [h for h in order['hosts'] if h not in old]
            order['hosts'] = [*LIQUID_REACTORS[grade-1:], *others]
            if order['building_type'] in old: order['building_type'] = LIQUID_REACTORS[grade-1]
            # The other buildings that make it have means of their own.
            if equipment: order['production'].update(equipment=equipment, equipment_of='liquid_reactor')
    for key, grade in CURED.items():
        edges = [edge for edge in by_id['order_'+key]['production']['line'] if old & set(edge['kinds'])]
        assert len(edges) == 1
        edges[0]['kinds'] = LIQUID_REACTORS[grade-1:]


CONTACTORS = [f'contactor_g{g}' for g in (1, 2, 3, 4)]
# The lowest grade that has the equipment for each order. Orders that another machine leads only name which Contactors can wash for it.
CONTACTOR_ORDERS = {
    'carbon_dioxide_1_2e766f39115e': (2, 'stripping column'), 'fuel_gas_3_e997c910b350': (2, 'stripping column'), 'water_1_5ef912b72df5': (2, 'stripping column'),
    'coal_gas_2_4d73c8a3a483': (2, 'filters'), 'fuel_gas_3_c9b2428cc27a': (2, 'filters'), 'carbon_monoxide_1_d43f39b686d4': (2, 'closed retort'),
    'coal_gas_3_c8a0aebcd737': (3, 'guard bed'), 'semiconductor_gases_1_18de54195050': (4, 'polishing columns')}
WASHED = {'phosgene_1_c364e48dd3d4': 2, 'thermoplastic_3_2cebfd5b9927': 3, 'thermoplastic_4_ea3876caa7af': 4,
          'formaldehyde_1_719cb6a7dc4b': 1, 'acid_1_c71fc5ae44d0': 1, 'acid_2_b4b40ef60dfa': 1, 'acid_2_b482fe55033e': 1}


def contactors(orders):
    """Owner, 28 December 2026: the Contactors go in as glass rain towers. Each grade adds equipment and keeps what the one below makes.
    Which order needs which equipment is provisional. The first grade has no opening for heat: its retort burns coal of its own."""
    by_id = {order['id']: order for order in orders}
    for key, (grade, equipment) in CONTACTOR_ORDERS.items():
        order = by_id['order_'+key]
        others = [h for h in order['hosts'] if h not in CONTACTORS]
        order['hosts'] = [*CONTACTORS[grade-1:], *others]
        if order['building_type'] in CONTACTORS: order['building_type'] = CONTACTORS[grade-1]
        order['production'].update(equipment=equipment, equipment_of='contactor')
    for key, grade in WASHED.items():
        edges = [edge for edge in by_id['order_'+key]['production']['line'] if set(CONTACTORS) & set(edge['kinds'])]
        assert len(edges) == 1
        edges[0]['kinds'] = CONTACTORS[grade-1:]
    baked = by_id['order_coal_gas_1_8a7d5951a7fd']
    baked['hosts'] = [h for h in baked['hosts'] if h != CONTACTORS[0]]
    own = json.loads(json.dumps(baked))
    own.update(id='order_coal_gas_1_own_fire', name='Coal Gas G1 · Retort with its own fire', hosts=CONTACTORS[:1], building_type=CONTACTORS[0], consumes=[line('coal', 2, 2)])
    own['production'].update(label='Retort with its own fire', detail='Half the coal bakes in the retort, the other half keeps its fire going.')
    orders[:] = [order for order in orders if order['id'] != own['id']]
    orders.insert(orders.index(baked)+1, own)


# Owner, 28 December 2026 and 2 January 2027: the Electrolyser, Granulator, Settling Tank, Compressor, Condenser and Drawing & Extrusion go in as
# new models. Each grade adds equipment and keeps what the grade below makes. Which recipe needs which equipment is provisional, except where
# the owner is named. The Compressor, the Condenser and Drawing & Extrusion keep their recipes.
ELECTROLYSERS = [f'electrolyser_g{g}' for g in (1, 2, 3)]
GRANULATORS = [f'granulator_g{g}' for g in (1, 2, 3)]
SETTLING_TANKS = [f'settling_tank_g{g}' for g in (1, 2)]
DRAWING = ['drawing_extrusion', 'drawing_extrusion_g2', 'drawing_extrusion_g3']
# Alkali G3 and Copper G4 stay out of this list: the grade below makes them at half speed, as every grade does with goods of the next one.
# Without that copper there is no Cu-Zn catalyst, and so no methanol, before Tech Level 4.
CELL_ORDERS = {
    'chlorine_1_7b4b98bd5c97': (2, 'tight sheets between the plates'),
    'aluminium_1_a1a31aa7903a': (3, 'hot cell'), 'lithium_1_27a4a871ca50': (3, 'hot cell'), 'sodium_metal_1_cc5de845fa57': (3, 'hot cell'),
    'silver_1_c086b0dd3837': (3, 'hot cell'), 'gold_1_a9a49296273f': (3, 'hot cell'),
}
# Made in the Liquid Reactor's sealed section too, which their `equipment` already names.
SEALED_CELLS = ['fluorine_1_df766d233d80', 'acid_3_d9f2181136f2']
# The lowest grade of Granulator, and what it has that the grade below lacks. Alkali G4 from the second grade on: owner, 28 December.
GRAINED = {
    'industrial_salt_1_69d652139670': (1, None), 'lithium_salt_1_11d38d8f4a77': (1, None),
    'fertiliser_2_d83bb8b965b5': (2, 'closed steel drum'), 'fertiliser_2_08bb09a04c8e': (2, 'closed steel drum'), 'fertiliser_2_5a51f4badbcc': (2, 'closed steel drum'),
    'fertiliser_3_357dc428cee6': (3, 'coating drum'),
}
GRAINED_LINES = {'alkali_2_d5c7fc0abb81': 1, 'alkali_4_5ab606ec36a5': 2, 'thermoplastic_1_82b7a1106756': 2, 'thermoplastic_2_e6961a562aba': 2,
                 'thermoplastic_3_469377636e76': 2, 'thermoset_plastic_2_206aa0b8d49c': 3}
# The closed settler with slanted plates, and the covered press.
SETTLED_LINES = ['thermoset_plastic_4_b89d2b2cb98d', 'thermoplastic_3_2cebfd5b9927', 'alkali_3_24fb8a66c50a']
SALVAGED_PLASTIC = 'order_thermoset_plastic_1_1d9fee221a56'


def lowest_grade(order, ladder, grade, equipment, family):
    """Keep `order` from `grade` of `ladder` on. Other buildings that make it stay."""
    at = min((i for i, h in enumerate(order['hosts']) if h in ladder), default=len(order['hosts']))
    others = [h for h in order['hosts'] if h not in ladder]
    order['hosts'] = [*others[:at], *ladder[grade-1:], *others[at:]]
    if order['building_type'] in ladder: order['building_type'] = ladder[grade-1]
    if equipment: order['production'].update(equipment=equipment, equipment_of=family)


def partners(order, ladder, grade):
    """Which grades of `ladder` can stand in the line of `order`."""
    edges = [edge for edge in order['production']['line'] if set(ladder) & set(edge['kinds'])]
    assert len(edges) == 1, order['id']
    edges[0]['kinds'] = ladder[grade-1:]


def new_works(orders):
    by_id = {order['id']: order for order in orders}
    for key, (grade, equipment) in CELL_ORDERS.items(): lowest_grade(by_id['order_'+key], ELECTROLYSERS, grade, equipment, 'electrolyser')
    for key in SEALED_CELLS: lowest_grade(by_id['order_'+key], ELECTROLYSERS, 3, None, None)
    for key, (grade, equipment) in GRAINED.items(): lowest_grade(by_id['order_'+key], GRANULATORS, grade, equipment, 'granulator')
    for key, grade in GRAINED_LINES.items(): partners(by_id['order_'+key], GRANULATORS, grade)
    for key in SETTLED_LINES: partners(by_id['order_'+key], SETTLING_TANKS, 2)
    # The gas line runs through the closed extruder of the second grade on.
    partners(by_id['order_thermoplastic_2_e6961a562aba'], DRAWING, 2)
    # Owner, 28 December 2026: Drawing & Extrusion recovers salvaged plastic by itself at half speed. A Granulator of any grade that
    # touches it shreds, washes and sorts the scrap and brings it to full speed. The amounts stay. Waste Treatment is out of it.
    scrap = by_id[SALVAGED_PLASTIC]
    scrap.update(name='Thermoset Plastics G1 · Recover salvaged plastic', hosts=list(DRAWING), building_type=DRAWING[0])
    scrap['production'].update(label='Recover salvaged plastic', station='Drawing & Extrusion',
                               detail='The soft plastic melts and runs off. What does not melt is ground to filler.',
                               line=[dict(source=0, beside=True, optional=True, kinds=list(GRANULATORS))])


# Owner, 28 December 2026: a Rolling Mill turns six ingots an hour into one product, and what it trims off is Waste Metal: most from the soft
# metals, least from the alloys. It takes the ingots hot from the casting wheel (scripts/rolling_feed.gd). The waste from Lightweight Alloy
# and the recipes for chromium steel are mine: that is what the game calls the metal of stainless bars, so it rolls like the owner's stainless.
ROLLING_MILLS = ['rolling_mill', 'rolling_mill_g2', 'rolling_mill_g3']
ROLLED = [
    # id, good, its grade, label, the lowest grade of mill, inputs, amount, Waste Metal, listed after
    ('sheet_1_rolled_iron', 'sheet', 1, 'Rolled iron', 1, [line('iron', 6)], 10, 8, 'sheet_1_04be13b6122f'),
    ('sheet_1_rolled_lead', 'sheet', 1, 'Rolled lead', 1, [line('lead', 6)], 15, 10, 'sheet_1_3ae84e40b259'),
    ('sheet_2_rolled_steel', 'sheet', 2, 'Rolled steel', 2, [line('steel', 6)], 10, 4, 'sheet_2_fbbcb13324b3'),
    ('sheet_3_rolled_aluminium', 'sheet', 3, 'Rolled aluminium', 3, [line('aluminium', 6)], 15, 4, 'sheet_3_a9b3618d5ecb'),
    ('sheet_3_rolled_light_alloy', 'sheet', 3, 'Rolled light alloy', 3, [line('lightweight_alloy', 6)], 20, 2, 'sheet_3_rolled_aluminium'),
    ('sheet_3_rolled_durable_1', 'sheet', 3, 'Rolled hardened steel', 3, [line('durable_alloy', 6, 1, 1)], 20, 2, 'sheet_3_rolled_light_alloy'),
    ('sheet_3_rolled_durable_2', 'sheet', 3, 'Rolled tool steel', 3, [line('durable_alloy', 6, 2, 2)], 20, 1, 'sheet_3_rolled_durable_1'),
    ('sheet_3_rolled_chromium', 'sheet', 3, 'Rolled chromium steel', 3, [line('high_temperature_alloy', 6, 1, 1)], 20, 2, 'sheet_3_rolled_durable_2'),
    ('sheet_4_rolled_nickel', 'sheet', 4, 'Rolled high-temperature alloy', 3, [line('high_temperature_alloy', 6, 2)], 15, 1, 'sheet_4_8fe661ede3e4'),
    ('copper_plates_1_rolled', 'copper_plates', 1, 'Rolled copper', 1, [line('copper', 6, 2)], 10, 6, 'copper_plates_1_bd2e36c05265'),
    ('rebar_1_rolled_iron', 'rebar', 1, 'From iron', 1, [line('iron', 6)], 15, 8, None),
    ('rebar_1_a4b10d80c04d', 'rebar', 1, 'From steel', 1, [line('steel', 6)], 30, 4, 'rebar_1_rolled_iron'),
    ('rebar_2_27786c6b24ee', 'rebar', 2, 'From steel, zinc-coated', 2, [line('steel', 6), line('zinc', 1)], 30, 4, 'rebar_1_a4b10d80c04d'),
    ('rebar_3_rolled_durable_1', 'rebar', 3, 'From hardened steel', 3, [line('durable_alloy', 6, 1, 1)], 45, 2, 'rebar_2_27786c6b24ee'),
    ('rebar_3_rolled_durable_2', 'rebar', 3, 'From tool steel', 3, [line('durable_alloy', 6, 2, 2)], 45, 1, 'rebar_3_rolled_durable_1'),
    ('rebar_3_42eb1c3cf2b7', 'rebar', 3, 'From chromium steel', 3, [line('high_temperature_alloy', 6, 1, 1)], 45, 2, 'rebar_3_rolled_durable_2'),
    ('frame_1_rolled_iron', 'frame', 1, 'Iron beams', 1, [line('iron', 6)], 6, 8, 'frame_1_77db5ca890b5'),
    ('frame_2_rolled_steel', 'frame', 2, 'Steel beams', 2, [line('steel', 6)], 4, 4, 'frame_2_f3e775c7073d'),
]
NAMES_ROLLED = {'sheet': 'Sheet', 'copper_plates': 'Copper Plates', 'rebar': 'Rebar', 'frame': 'Frame'}


def rolling_mills(orders):
    """The orders of the table above. Of the older ones only foil (at the finest mill) and the re-rolling of sheets stay at the mills."""
    ids = ['order_'+row[0] for row in ROLLED]
    first = min(i for i, order in enumerate(orders) if order['product_family'] == 'rebar')
    orders[:] = [order for order in orders if order['id'] not in [*ids, 'order_sheet_1_rolled_steel']]
    for order in orders:
        if not set(ROLLING_MILLS) & set(order['hosts']) or order['production'].get('upgrade') and order['product_family'] == 'sheet': continue
        others = [host for host in order['hosts'] if host not in ROLLING_MILLS]
        order['hosts'] = others or ROLLING_MILLS[2:]
        if order['building_type'] in ROLLING_MILLS: order['building_type'] = order['hosts'][0]
        if order['product_family'] == 'sheet':
            order['production'].update(station='Press', label='Press')
            order['name'] = order['name'].split(' · ')[0]+' · Press'
        assert others or order['product_family'] == 'copper_foil', order['id']
    for key, good, level, label, grade, consumes, qty, waste, after in ROLLED:
        order = manufacture(good, NAMES_ROLLED[good], level, label, 'Construction', 'mechanical', ROLLING_MILLS[grade-1:], [dict(entry) for entry in consumes], '')
        order.update(id='order_'+key, produces=[out(good, qty, level), out('waste_metal', waste)])
        if good == 'copper_plates': order['name'] = 'Copper Plates · '+label
        order['production']['station'] = 'Rolling mill'
        if 'lead' in consumes[0]['good']: order['production']['detail'] = 'Lead is soft enough to roll cold.'
        at = first if after is None else next(i for i, r in enumerate(orders) if r['id'] == 'order_'+after)+1
        orders.insert(at, order)


# Owner, 28 December 2026: several routes into every grade of alloy, all of them at the Process Chamber. These three were missing. The amounts
# follow the older alloy recipes, one of each metal to one of the alloy, and are mine.
ALLOYS = [
    # id, good, its grade, label, metals, detail, listed after
    ('durable_alloy_1_white_cast_iron', 'durable_alloy', 1, 'White cast iron', [line('iron', 1), line('ferrochrome', 1)],
     'Hard, cheap and brittle. Made straight from iron, without steel.', 'durable_alloy_1_b7048ae4658e'),
    ('durable_alloy_2_chrome_vanadium', 'durable_alloy', 2, 'Chrome-vanadium steel', [line('steel', 1, 2), line('ferrochrome', 1), line('vanadium', 1)],
     'The steel of spanners and springs. The only route to this grade without tungsten.', 'durable_alloy_2_64a4ddfbac3e'),
    ('flexible_alloy_2_aluminium_bronze', 'flexible_alloy', 2, 'Aluminium bronze', [line('copper', 1, 2), line('aluminium', 1)],
     'For bearings, valves and ship propellers. Needs neither tin nor nickel.', 'flexible_alloy_2_324bcf19a3ee'),
]
NAMES_ALLOYS = {'durable_alloy': 'Molten Durable Alloy', 'flexible_alloy': 'Molten Flexible Alloy'}


def alloys(orders):
    """The orders of the table above, at the same machines as the recipe they are listed after."""
    ids = ['order_'+row[0] for row in ALLOYS]
    orders[:] = [order for order in orders if order['id'] not in ids]
    for key, good, level, label, metals, detail, after in ALLOYS:
        at, beside = next((i, r) for i, r in enumerate(orders) if r['id'] == 'order_'+after)
        assert beside['building_type'].startswith('process_chamber') and beside['produces'][0]['grade'] == level, after
        order = manufacture(good, NAMES_ALLOYS[good], level, label, 'Alloys and parts', 'metallurgy', list(beside['hosts']),
                            [dict(entry) for entry in metals] + [line('heat', 1, 3)], detail)
        order.update(id='order_'+key, produces=[out('molten_'+good, 1, level)])
        order['production']['station'] = beside['production']['station']
        orders.insert(at+1, order)


def leave_metals(orders):
    """What is still listed at a Liquid Reactor without a place in the table above is a metal, and has its bay by now."""
    kept = {'order_'+key for keys in LIQUID_ORDERS.values() for key in keys}
    for order in orders:
        if order['id'] in kept or not any(h in LIQUID_REACTORS for h in order['hosts']): continue
        assert order['production']['group'] == 'Metals' and 'wet_refining' in order['hosts'], order['id']
        order['hosts'] = [h for h in order['hosts'] if h not in LIQUID_REACTORS]
        order['building_type'] = 'wet_refining'


def revise(export):
    shift_copper(export['recipes'])
    shift_acid(export['recipes'])
    slide_machine_tools(export)
    retort_orders(export)
    gas_reactors(export['recipes'])
    cokers(export['recipes'])
    liquid_reactors(export['recipes'])
    contactors(export['recipes'])
    new_works(export['recipes'])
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
        elif spec.get('station')=='Polymer plant' and spec.get('line'):
            host,station=polymer,'Polymer Works'
        else:
            continue
        if not spec.get('line'):
            if host not in original['hosts']:
                original['hosts'].append(host)
            continue
        production=dict(spec,station=station,derived_from=original['id'])
        del production['line']
        production.pop('equipment', None); production.pop('equipment_of', None)
        prefix=host.removesuffix('_g1')
        orders.append(dict(original,id=f'order_{prefix}_'+original['id'].removeprefix('order_'),
                           hosts=[host],building_type=host,production=production))
    assert not approved, f'Missing petrochemical recipes {approved}'
    freshen_diesel(orders)
    owner_batches(orders)
    grade_one_wire(orders)
    concrete(orders)
    materials(orders)
    rolling_mills(orders)
    alloys(orders)
    material_grades(export)
    arc_furnaces(orders)
    # Both core grades run the same orders.
    metal_refining(orders)
    leave_metals(orders)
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
