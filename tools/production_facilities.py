"""Rebuild the player-facing route index and the facility coverage report."""
import csv
import json
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/design'
def catalog(key):
    return json.loads((ROOT/'data/catalog'/f'{key}.json').read_text())


# Map the review's functional labels to the registered module IDs. Related
# modules are candidates for reuse, never automatic runtime substitutions.
from production_routes import MATCHES, INSTALLATIONS, grades

RELATED = {
    'Advanced Workshop · precision room': ('workshop_room_mechanical_g2',),
    'Process column · precision controls': grades('process_column', 1, 3),
    'Rolling Mill G4': ('rolling_mill_g3',),
    'Drawing & Extrusion G4': ('drawing_extrusion_g3',),
    'Crude column G2': ('process_column_g2',),
    'Hydroprocessing Reactor G4': ('liquid_reactor_g4',),
    'Supercritical steam plant': ('supercritical_turbine',),
    'Combined-cycle gas turbine G2': ('gas_turbine_g2',),
    'Research computing room': ('workshop_room_computer', 'workshop_room_hpc'),
    'Cleanroom · lithography line': ('cleanroom_g4',),
}


def coverage(buildings, unassigned, total):
    with (DOC / 'reviewed-modules.csv').open(encoding='utf-8') as f:
        reviewed = {r['id']: r for r in csv.DictReader(f)}
    commit, = {r['commit'] for r in reviewed.values()}
    labels={label for entries in unassigned.values() for label in entries}
    text=[
        '', '## Module integration', '',
        f'The active catalogue has {len(buildings)} entries. All {len(reviewed)} IDs in the [review branch inventory](reviewed-modules.csv) '
        f'are present. Its prototype and recipe columns describe the source commit `{commit[:10]}`. '
        'Use the tables on this page for current availability.', '',
        '| Family | Current gameplay |', '|---|---|',
        '| Extraction | Pit and shaft heads provide surveyed parcels. The basic digsite still supports hand extraction. The deposit is shared across the settlement. See [underground fields](underground-fields.md) for local oil, gas and brine supplies. |',
        '| Ore processing | Ore Sorters G1–G3 recover iron, then lead, then a balanced mix. Beneficiation G1–G3 targets specific minerals. G3 supports tin priority. Unrecovered minerals remain in Mixed Ore. Crushers G1–G2 process solids. |',
        '| Steelworks | Furnaces G1–G3, burners and process chambers G1–G4, moulds G1–G3 and cooling G1–G2. The original connected line retains its own ports and buffers. Selecting a reviewed order switches that machine to the shared supply system. |',
        '| Refining | Retorts and condensers G1–G3, process columns G1–G3 and the G1 hydroprocessing reactor. Columns use assembled models with tray piping included in the construction bill. Loose tray models have a different socket size. |',
        '| Chemistry | Steam cracking, polymer production and chemical synthesis use [connected modules](process-lines.md). Place each required pair with the named sockets touching. Select the order and assign the crew at the first machine. |',
        '| Manufacturing | Machine Tools, Presses, Assembly, Joining, Surface Treatment, Additive Works and Cleanrooms G1–G4. Rolling Mills and Drawing & Extrusion end at G3. |',
        '| Power | Boilers feed steam engines and turbines. Generators G2–G6 use the original magnetic generator conversion ratio. |',
        '', '## Matching installation names', '',
        'Some proposal names differ from the registered model name. The game checks the compiled equipment bill during placement. '
        'The [site list](production-sites.csv) shows each grade, how many orders it accepts and what it needs.', '',
    ]
    for mapping in (MATCHES, RELATED):
        if mapping is RELATED:
            text += ['', '## Related hardware with a different grade or scope', '',
                     'These are candidates for reuse. No substitution has been made.', '']
        text += ['| Proposal | Registered models |', '|---|---|']
        for label in sorted(labels.intersection(mapping)):
            if mapping is RELATED and label in INSTALLATIONS: continue
            names = [buildings[key]['name']
                     for key in mapping[label]]
            text.append(f"| {label} | {'<br>'.join(names)} |")
    text += ['', '## Remaining links to investigate', '',
             'The mine branch has shaft, pit and quarry development modules. The five extraction labels do not map directly onto those modules. '
             'Pipe visuals exist separately from building records. A coolant valve and a pipe valve do not establish river or sea discharge support.', '',
             '| Function | Installation or connection |', '|---|---|']
    for group, entries in sorted(unassigned.items()):
        other = [label for label in entries if label not in INSTALLATIONS and label not in RELATED and label!='Steam cracker']
        if other:
            text.append(f"| {group} | {', '.join(other)} |")
    text += ['', '## Dedicated facilities still absent from the two catalogues', '',
             '- **Transport** — Both hangar grades, the Shipworks, vehicle garages and both rail works grades are installed and damaged vehicles are repaired in place.',
             '- **Food processing** — dedicated mills, sugar processing, cannery, brewery, winery and distillery. Gardens, industrial farms and kitchens are already available.',
             '- **Services and computing** — O&M Centres G1–G3 are installed in Manufacturing. Data Centre G1 runs Compute and can also commission Servers G2–G4. Construction takes 100 G3+ Servers once. The workshop computer rooms serve a different role.',
             '- **Waste** — Waste Treatment Plants G1–G2 are installed under Extraction. Water Treatment Facilities G1 and G2 are available under Extraction. Liquid Valves G1 and G2 are playable at TL2 and TL5.',
             '', '## Standalone prototypes without production orders', '',
             'These buildings can be placed. They have no reviewed production order. The site list identifies host-mounted parts separately.', '']
    return text


def main():
    buildings={b['id']:b for b in catalog('buildings')}
    p=catalog('production')
    goods={g['id']:g['name'] for g in catalog('goods')+p['goods']}
    goods.update(p['names'])
    rows=p['recipes']
    unassigned=defaultdict(list)
    for row in p['rules']['installations']:
        if row.get('site') not in buildings:
            unassigned[row['group']].append(row['name'])
    def names(ids):
        return ', '.join(buildings[k]['name'] for k in ids)
    deposits = {r['production']['deposit']:r for r in rows if 'deposit' in r['production']}
    fields = catalog('underground_fields')
    assert {f['type'] for f in fields} == deposits.keys()
    survey = ['# Underground fields', '',
              'Choose an Oil and Gas Wellhead or water pump to see surveyed fields on the map. '
              'The footprint centre must fall inside the ring. Terrain, surface resources and access still matter. '
              'New wells and pumps away from fresh water default to their local order. Near fresh water, select Pump natural brine.', '',
              'See the [extraction audit](extraction-audit.md) for the orders that still lack local checks.', '',
              'Each successful batch draws once, including gas recipes with multiple products. '
              'All machines at a field share its reserve. Replacing a building or changing a recipe preserves depletion. '
              'G1 heavy crude also needs heat. Seawater concentration requires a pump within three tiles of the sea. Rivers and ponds cannot supply it. Inland brine wells do not produce fresh water.', '',
              '| Field | Eligible orders | Centre tile (x, y) | Radius | Batches | Eligible equipment |',
              '|---|---|---|---:|---:|---|']
    for field in fields:
        row=deposits[field['type']]
        x,y=field['center']
        survey.append(f"| {field['id'].replace('_',' ').title()} | {row['name']} | {x}, {y} | {field['radius_m']} m | {field['batches']} | {names(row['hosts'])} |")
    (DOC/'underground-fields.md').write_text('\n'.join(survey)+'\n')

    def shorthand(ids):
        labels = [buildings[k]['name'].split(' · ')[0] for k in ids]
        stem = labels[0].removesuffix(' G1')
        if len(ids)>1 and labels==[f'{stem} G{n}' for n in range(1,len(ids)+1)]:
            return f'{stem} G1–G{len(ids)}'
        return ' / '.join(labels)

    def joints(r):
        stages = [shorthand(r['hosts'])]
        result = []
        for edge in r['production'].get('line', []):
            source = stages[edge['source']]
            target = shorthand(edge['kinds'])
            if edge.get('beside'):
                exception = ' unless using ' + shorthand(edge['unless']) if edge.get('unless') else ''
                result.append(f"{source} beside {target}{exception}")
            else:
                result.append(f"{source} ({edge['port']}) ↔ {target} ({edge['peer']})")
            stages.append(target)
        return result

    guide = ['# Connected process orders', '',
             'Select the order and assign one crew at the first machine. Align every listed pair of ports directly. '
             'Each grade range offers a choice. Each row uses one batch of inputs from shared supplies. '
             'A missing, disabled or occupied module pauses the line before it spends inputs.', '',
             'G2 Mixers, Heat Exchangers, Settling Tanks and Granulators run at twice the standard rate. '
             'A G1 machine in any of those four families limits the whole line to standard speed. Other module grades determine eligibility.', '',
             '| Order | Select at | Required connections |', '|---|---|---|']
    for r in rows:
        if r['production'].get('line'):
            guide.append(f"| {r['name']} | {shorthand(r['hosts'])} | {'<br>'.join(joints(r))} |")
    (DOC/'process-lines.md').write_text('\n'.join(guide)+'\n')

    def terms(entries):
        parts=[]
        for t in entries:
            grade=t.get('grade',t.get('min_grade',1))
            hi=t.get('max_grade',0)
            suffix='' if 'grade' in t or grade==hi else ('–G'+str(hi) if hi else '+')
            parts.append(f"{t['qty']} × {goods[t['good']]} G{grade}{suffix}")
        return ' + '.join(parts)
    with (DOC/'production-orders.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Order','Can select at','Proposed station or process','Inputs','Outputs','Retained catalyst',
                    'Install once','Source','Game ID','Temporary host'])
        for r in sorted(rows,key=lambda x:x['name']):
            spec=r['production']
            out=terms(r['produces'])
            for emission in r.get('emits',[]):
                out+=f" + {emission['qty']} × {goods[emission['good']]} to {emission['field']}"
            if spec.get('pool'):out='8 total across five alloy families + 2 slag'
            if spec.get('randomMix'):out='6 kg total in random proportions'
            if spec.get('chance'):out=f"{spec['chance']['percent']}% {out}, otherwise "+terms(spec['chance']['otherwise'])
            w.writerow([r['name'],names(r['hosts']),' + '.join(joints(r)) or spec['station'],terms(r['consumes']),out,
                        terms([spec['catalyst']]) if 'catalyst' in spec else '',terms(spec.get('installed',[])),
                        spec.get('source',''),r['id'],'yes' if spec.get('temporary_host') else 'no'])
    counts=Counter(host for r in rows for host in r['hosts'])
    # The farm schedules are authored recipes, kept separate from the review export.
    farm_counts=Counter(r['building_type'] for r in catalog('recipes') if r['id'].startswith('industrial_farm_'))
    helpers=Counter(kind for r in rows for edge in r['production'].get('line',[]) for kind in edge['kinds'])
    temp=Counter(host for r in rows if r['production'].get('temporary_host') for host in r['hosts'])
    with (DOC/'production-sites.csv').open('w',newline='',encoding='utf-8-sig') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['Building','ID','Role','Added orders','Temporary orders','Base materials','Graded requirements (included where overlapping)','Construction kit on loan','Model'])
        for k,b in sorted(buildings.items(),key=lambda entry:entry[1]['name']):
            role='Line support' if helpers[k] and not counts[k] else 'Production' if counts[k] or farm_counts[k] else ('Host-mounted' if not b.get('placeable',True) else 'Prototype' if b.get('prototype') else 'Existing gameplay')
            lines=p['rules']['module_bills'].get(k,[])
            base=' + '.join(f"{qty} × {goods[good]}" for good,qty in b['construction_cost'].items())
            w.writerow([b['name'],k,role,counts[k]+farm_counts[k],temp[k],base,terms([t for t in lines if not t.get('assignment')]),terms([t for t in lines if t.get('assignment')]),b.get('asset','')])
    text=['# Production facilities and module coverage','',
          'Use the recipe search in a building inspector to find a good, ingredient, site or station. The [order index](production-orders.csv) lists the current hosts, inputs, products and reusable equipment for each added order. Goods of G2 and above can also be made one building grade lower, at half speed. Those buildings are not listed.','',
          f"{len(rows)} orders run across {len(counts)} building types. {sum(bool(r['production'].get('temporary_host')) for r in rows)} use temporary hosts. The [site list](production-sites.csv) includes the graded construction bills. See the [dependency review](production-dependencies.md) for circular paths and potential salvage.",'',
          '## Where to run orders now','',
          '| Select at | Added orders |','|---|---:|']
    for hosts,n in Counter(tuple(r['hosts']) for r in rows).most_common():
        text.append(f'| {names(hosts)} | {n} |')
    text+=['','An order available in multiple buildings counts once. The site list also counts the 55 Industrial Farm schedules from the main recipe catalogue. A field order represents a crew working away from its host. Railway depots and ports are currently represented by finite recovery orders. They have no dedicated ruins on the map.',]
    text += coverage(buildings, unassigned, len(p['rules']['installations']))
    for b in buildings.values():
        if not counts[b['id']] and not helpers[b['id']] and b.get('prototype') and b.get('placeable',True):text.append('- '+b['name'])
    text+=['','## Station lookup','',
           'The review also names processes, building types and production families. This table preserves those labels. A row here does not imply a separate building is required.','',
           '| Review label | Current hosts | Orders |','|---|---|---:|']
    stats=defaultdict(Counter)
    for r in rows:stats[r['production']['station']][tuple(r['hosts'])]+=1
    for station,groups in sorted(stats.items()):
        text.append(f"| {station} | {' / '.join(names(x) for x in groups)} | {sum(groups.values())} |")
    (DOC/'production-facilities.md').write_text('\n'.join(text)+'\n')


if __name__=='__main__':
    main()
