"""Owner changes made after the recipe review was exported.

The review's data.json is kept outside the repository. Every import applies
these on top of it. To apply them to the checked-in catalogue, run
`python3 tools/recipe_revisions.py`. Running it again changes nothing.
Recipe IDs stay the same.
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
    # Metal pipe needs no plastic. Ceramic lines the grades for corrosive or hot service.
    ('piping', 2, 'Steel pipe'): (
        [need('steel'), need('ceramics')],
        'Line the pipe with fired clay to resist corrosion.'),
    ('piping', 2, 'Lead pipe · industrial use'): (
        [need('lead')], 'Never use lead for drinking water.'),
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
GRADES = {('piping', 2): 'Steel or lead'}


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


def revise(export):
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
    for grade in export['grades']:
        grade['name'] = GRADES.get((grade['good_id'], grade['level']), grade['name'])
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
