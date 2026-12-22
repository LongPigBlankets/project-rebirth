"""Owner changes made after the recipe review was exported.

The review's data.json is kept outside the repository. Every import applies
these on top of it. To apply them to the checked-in catalogue, run
`python3 tools/recipe_revisions.py`. Running it again changes nothing.
Recipe IDs stay the same.
"""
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
GRADES = {('piping', 2): 'Steel or lead'}


def revise(export):
    pending = dict(RECIPES)
    for recipe in export['recipes']:
        if not recipe['produces']:
            continue
        first = recipe['produces'][0]
        change = pending.pop((first['good'], first['grade'], recipe['production'].get('label')), None)
        if change:
            recipe['consumes'] = [dict(line) for line in change[0]]
            recipe['production']['detail'] = change[1]
    assert not pending, f'The review no longer contains {list(pending)}'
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
    print(len(RECIPES), 'recipes revised')
