"""Proposal only. Trace each process order to the equipment it would benefit from."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/asset-workflow/reviews/industrial-cores/large/attachments.csv'
CORES = ('metal_refinery', 'petroleum_refinery', 'petrochemical_plant',
         'chemical_plant', 'polymer_works', 'manufacturing_core')


METAL_SITES = {'smelting':'Smelting', 'steelmaking':'Alloying Chamber',
               'wet_refining':'Wet refining', 'electrolysis':'Electrolysis',
               'metal_refinery_g1':'Core casting and cooling'}


def matches(core, order, original):
    family = order['product_family']
    machine = original['building_type'].split('_g')[0]
    if core == 'metal_refinery':
        return [title for host, title in METAL_SITES.items() if host in order['hosts']]
    if core == 'petroleum_refinery':
        if family in ('light_oil', 'vacuum_residue'):
            return ['Distillation']
        if order['production']['label'].startswith(('Salvage', 'Recover')):
            return ['Fuel recovery']
        return ['Fuel conversion']
    if core == 'petrochemical_plant':
        return [{'fuel_gas': 'Gas treatment', 'olefins': 'Cracking', 'hydrogen': 'Reforming',
                 'aromatics': 'Reforming', 'methanol': 'Synthesis', 'lubricant': 'Synthesis',
                 'solvent': 'Synthesis'}[family]]
    if core == 'chemical_plant':
        if family.startswith('catalyst_'):
            return ['Catalyst preparation']
        if family in ('alkali', 'lithium_salt'):
            return ['Salt separation']
        if family in ('paint', 'cleaning_products'):
            return ['Blending']
        return ['Reactor train']
    if core == 'polymer_works':
        # Consider each ancillary machine. The reactor itself is already in the core.
        stages = [machine]+[link['kinds'][0].split('_g')[0] for link in original['production']['line']]
        benefits = {'mixer':'Blending', 'granulator':'Granulation', 'condenser':'Solvent recovery',
                    'process_column':'Solvent recovery', 'contactor':'Purification',
                    'settling_tank':'Purification'}
        return list(dict.fromkeys(benefits[s] for s in stages if s in benefits))
    if core == 'manufacturing_core':
        if machine == 'assembly':
            if family in {'computers', 'personal_electronics', 'integrated_electronics'}:
                return ['Electronics Assembly']
            if family in {'industrial_robots', 'agri_forestry_robots','medical_robots','medical_imaging_equipment'}:
                return ['Robotics & Automation']
            if family in {'lighting', 'battery', 'electrical_components', 'transformer'}:
                return ['Power electrics']
            return ['Mechanical assembly']
        return [{'press':'Forming and drawing','drawing_extrusion':'Forming and drawing',
                 'machine_tool':'Machining and fabrication',
                 'joining':'Machining and fabrication'}[machine]]
    raise ValueError(core)


def generate():
    data = json.loads((ROOT/'data/catalog/production.json').read_text())
    recipes = {r['id']:r for r in data['recipes']}
    rows = []
    for core in CORES:
        count = Counter()
        for order in recipes.values():
            if core == 'metal_refinery' and METAL_SITES.keys() & set(order['hosts']):
                assert ('metal_refinery_g1' in order['hosts']) == ('metal_refinery_g2' in order['hosts'])
            elif core+'_g1' not in order['hosts']:
                continue
            else:
                assert core+'_g2' in order['hosts']
            original = recipes[order['production'].get('derived_from',order['id'])]
            bonuses = matches(core,order,original)
            assert bonuses and len(bonuses)==len(set(bonuses))
            count.update(bonuses)
            stages = order['production'].get('casting',[original['id']])
            standalone = ' + '.join(recipes[k]['building_type'] for k in stages)
            rows.append((core,order['name'],order['id'],standalone,' / '.join(bonuses)))
        print(core,dict(count))
    assert len(rows)==358
    with OUT.open('w',newline='',encoding='utf-8') as output:
        writer=csv.writer(output,lineterminator='\n')
        writer.writerow(('Core','Order','Order ID','Standalone host','Proposed speed bonus options'))
        writer.writerows(rows)


if __name__=='__main__':
    generate()
