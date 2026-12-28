"""Trace process orders to installed and proposed attachment bonuses."""
import csv
import json
from collections import Counter
from pathlib import Path
from recipe_revisions import TRAY

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/asset-workflow/reviews/industrial-cores/large/attachments.csv'
CORES = ('metal_refinery', 'petroleum_refinery', 'petrochemical_plant',
         'chemical_plant', 'polymer_works', 'manufacturing_core')


OIL_BAYS = {'distillation':'Crude & Vacuum Distillation', 'fuel_finishing_recovery':'Fuel Finishing & Recovery', 'cracking_coking':'Cracking & Coking', 'steam_cracker':'Steam Cracker', 'reformer':'Reformer', 'gas_treatment':'Gas Treatment & Purification', 'synthesis_finishing':'Synthesis & Finishing'}

METAL_SITES = {'smelting':'Smelting', 'steelmaking':'Alloying Chamber',
               'wet_refining':'Wet refining', 'electrolysis':'Electrolysis',
               'metal_refinery_g1':'Core casting and cooling'}


def matches(core, order, original):
    if order['building_type'] == TRAY:
        assert core=='petroleum_refinery' and order['hosts']==[TRAY]
        return ['Advanced Fractionating Tray (exclusive)']
    if core in ('petroleum_refinery','petrochemical_plant') and 'specialist' in order['production']:
        return [OIL_BAYS[order['production']['specialist']]]
    family = order['product_family']
    machine = original['building_type'].split('_g')[0]
    if core == 'metal_refinery':
        return [title for host, title in METAL_SITES.items() if host in order['hosts']]
    if core == 'petroleum_refinery':
        if family in ('light_oil', 'vacuum_residue'):
            return ['Distillation']
        if family in ('diesel', 'naphtha', 'kerosene', 'lubricant'):
            return ['Fuel Finishing & Recovery']
        raise ValueError(f"Assign a refinery specialist to {order['id']}")
    if core == 'petrochemical_plant':
        raise ValueError(original['id'])
    if core == 'chemical_plant':
        if family.startswith('catalyst_'):
            assert order['production'].get('chemical_specialist')=='catalyst_preparation'
            return ['Catalyst Preparation']
        if family in ('alkali', 'lithium_salt'):
            assert order['production'].get('chemical_specialist')=='salts_alkalis'
            return ['Salts & Alkalis']
        if order['production'].get('chemical_specialist')=='blending_formulation':
            assert family in ('paint','cleaning_products') or (family=='fertiliser' and order['produces'][0]['grade'] in (2,3))
            return ['Blending & Formulation']
        assert order['production'].get('chemical_specialist')=='reaction_recovery'
        return ['Reaction & Recovery']
    if core == 'polymer_works':
        specialist = order['production'].get('polymer_specialist')
        if family == 'rubber':
            assert specialist == 'rubber_curing'
            return ['Rubber & Curing (installed)']
        if family == 'thermoplastic':
            assert specialist == 'extrusion_granulation'
            return ['Extrusion & Granulation (installed)']
        assert family in ('solvent', 'thermoset_plastic') and specialist == 'solvent_recovery'
        return ['Solvent Recovery & Purification (installed)']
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
            elif core=='petroleum_refinery' and ('cracking_coking' in order['hosts'] or TRAY in order['hosts']):
                assert ('petroleum_refinery_g1' in order['hosts']) == ('petroleum_refinery_g2' in order['hosts'])
            elif core+'_g1' not in order['hosts']:
                continue
            else:
                assert core+'_g2' in order['hosts']
            original = recipes[order['production'].get('derived_from',order['id'])]
            bonuses = matches(core,order,original)
            assert bonuses and len(bonuses)==len(set(bonuses))
            if core=='chemical_plant' and order['production'].get('chemical_specialist'):
                assert order['production']['chemical_specialist'] in order['hosts']
                bonuses=[name+' (installed)' for name in bonuses]
            count.update(bonuses)
            stages = order['production'].get('casting',[original['id']])
            standalone = ' + '.join(recipes[k]['building_type'] for k in stages)
            rows.append((core,order['name'],order['id'],standalone,' / '.join(bonuses)))
        print(core,dict(count))
    assert len(rows)==402
    with OUT.open('w',newline='',encoding='utf-8') as output:
        writer=csv.writer(output,lineterminator='\n')
        writer.writerow(('Core','Order','Order ID','Standalone host','Specialist or exclusive attachment'))
        writer.writerows(rows)


if __name__=='__main__':
    generate()
