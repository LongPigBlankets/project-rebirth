"""Compile the reviewed economy into the catalogue loaded by both simulation paths.

Run with the review's recipe-source/data.json. Keep authored legacy recipe IDs
intact for specialised modules, scripted milestones and the review's own imports.
"""
from production_routes import resolve, compile_bills, metal_stages
from recipe_revisions import revise, save
import argparse
import csv
import hashlib
import json
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / 'data/catalog'
EXTRA = {
    'vanadium_ore': ('bulk', 'ore'), 'magnesium_ore': ('bulk', 'ore'),
    'brine': ('liquid', 'chemical'), 'e_waste': ('bulk', 'waste'),
    'alumina': ('bulk', 'metal'), 'vanadium': ('palletized', 'metal')
}
DOMAINS = {'Food and drink': 'cooking', 'Farming and gathering': 'gathering',
           'Health': 'medical', 'Metals': 'metallurgy', 'Extraction': 'mining',
           'Alloys and parts': 'metallurgy', 'Defence and fieldwork': 'weaponry'}



def quantities(value):
    if isinstance(value, list):
        return [quantities(a) for a in value]
    if not isinstance(value, dict):
        return value
    out = {k: quantities(v) for k, v in value.items()}
    if 'good' in out and out.get('qty') is None:
        out['qty'] = 1
    return out


def compile_review(path):
    data = quantities(json.loads(path.read_text()))
    items = data['items']
    base = {g['id']: g for g in json.loads((CAT/'goods.json').read_text())}
    # Local intermediates are installed by recipe_revisions along with their
    # connection rules, and are also listed in newer reviews as live orders.
    assert set(items) - {'retort_gas'} == set(base) | set(EXTRA)
    grades = {(g['good_id'], g['level']): g for g in json.loads((CAT/'grades.json').read_text())}
    additions, ladder, recipes, names, seen = [], [], [], {}, set()
    for key, item in items.items():
        if key == 'retort_gas':
            continue
        if key in EXTRA:
            transport, tag = EXTRA[key]
            unit = 'L' if transport == 'liquid' else 'kg'
            additions.append(dict(id=key, name=item['name'], unit=unit, display_unit=unit,
                                  category='volume' if unit == 'L' else 'mass',
                                  transport_class=transport, tags=['haulable', 'catalogue', tag]))
        elif item['name'] != base[key]['name']:
            names[key] = item['name']
        for y in item['levels']:
            g = y['g']
            old = grades.get((key, g), {})
            ladder.append(dict(good_id=key, level=g, name=y['title'],
                               value_mult=old.get('value_mult', round(1.5**(g-1), 2)),
                               icon_modifier=old.get('icon_modifier', '')))

    def emit(route, field=False):
        # Multi-output recipes appear under every product in the review.
        signature = json.dumps(route, sort_keys=True, ensure_ascii=False)
        if signature in seen:
            return
        seen.add(signature)
        first = route['outputs'][0]
        k, g = first['good'], first['grade']
        item = items[k]
        y = item['levels'][g-1]
        group = item['group']
        station = y.get('station') or item.get('station') or group
        inputs = route['inputs']
        out = route['outputs']
        for t in inputs + out:
            assert 0 < t['qty'] and t['good'] in items, t
            assert 1 <= t.get('grade', t.get('min_grade', 1)) <= len(items[t['good']]['levels']), t
        for t in inputs:
            if t['good'] == k and t['min_grade'] < g:
                t['max_grade'] = min(t.get('max_grade', g-1), g-1)
        source = route.get('source', '')
        info = {a:b for a,b in route.items() if a not in ('name','inputs','outputs','cat')}
        info.update(group=group, station=station, label=route['name'])
        if field:
            info['field'] = True
            info['station'] = 'Field crew'
        if info.get('action') in ('repair', 'scrap'):
            info['station'] = 'Field crew · ' + info['site']
        if route.get('cat'):
            info['catalyst'] = route['cat']
        if y.get('installed'):
            info['installed'] = y['installed']
        if y.get('radius'):
            info['radius'] = y['radius']
        if source and not info.get('renewable'):
            info['finite'] = bool(info.get('finite') or field or not inputs or route.get('repair'))
        if route['name'].startswith('World wiring'):
            info['chance'] = dict(percent=50, otherwise=[dict(good='scrap', grade=1, qty=1)])
        if info.get('finite'):
            info['reserve'] = info.get('sharedCache', source + '/' + k + str(g))
        label = item['name'] + (f' G{g}' if len(item['levels']) > 1 else '')
        desc = route['name']
        if label != desc:
            label += ' · ' + desc
        # A balance pass can change quantities, duration and prose without
        # changing a building's persisted recipe or replenishing a salvage site.
        def key(t):
            return (t['good'],t.get('grade',t.get('min_grade',1)),t.get('max_grade',0))
        identity = [desc, list(map(key,inputs)), list(map(key,out)), key(route['cat']) if route.get('cat') else None]
        token = hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:12]
        # One hour at 200 kW is 0.2 MWh in the production catalogue.
        if token in ('7098bf9535d8','8e0b188e7114','a1a31aa7903a'):
            inputs = [dict(t, qty=.2) if t['good']=='electricity' else t for t in inputs]
        recipes.append(dict(id=f'order_{k}_{g}_{token}', name=label, product_family=k,
                            duration=3600,
                            knowledge_domain='exploration' if field else DOMAINS.get(group,'mechanical'),
                            consumes=inputs, produces=out, production=info))

    for k, item in items.items():
        for y in item['levels']:
            if y['terms']:
                emit(dict(name=y.get('station') or item.get('station') or item['group'],
                          inputs=y['terms'], outputs=[dict(good=k, grade=y['g'], qty=1)],
                          gate=y.get('gate',''), detail=y.get('purpose','')))
            for route in y['routes']:
                if route['name'].startswith('World wiring') and route['outputs'][0]['good']=='scrap':
                    continue
                emit(route, field=bool(route.get('field')))

    # An acquisition is a crew order, not a free repeatable manufacturing recipe.
    # Keep finite salvage distinct from repeatable extraction and harvesting.
    audit = path.parent.parent/'Source-review.csv'
    with audit.open(encoding='utf-8-sig') as fp:
        sources = {(r[3], int(r[1])): r[5] for r in list(csv.reader(fp))[1:] if r[7]=='True'}
    for (k,g), detail in sources.items():
        # Wreck salvage already awards the actual chassis at its location.
        if k == 'chassis': continue
        y = items[k]['levels'][g-1]
        source = y['source'] if y['source'] not in ('','Salvage') else detail.split('.')[0]
        renewable = k in {'wood','clay','berries','mixed_ore','coal','fuel_coal','crude_oil','limestone','gypsum',
                          'bog_iron_oxide','wool','honey','rubber','yeast','solid_rubbish'}
        products = [dict(good=k,grade=g,qty=4 if k in ('limestone','gypsum') else 1)]
        inputs = []
        if k == 'crude_oil':
            inputs.append(dict(good='electricity',min_grade=1,qty=1))
        if k == 'crude_oil' and g == 1:
            inputs.append(dict(good='heat',min_grade=1,qty=1))
        emit(dict(name='Gather' if renewable else 'Recover', inputs=inputs, outputs=products,
                  source=source, renewable=renewable, detail=detail), True)
    # Crew dispatch keeps the wreck at its discovery site. Only a repaired
    # vehicle enters the fleet. Decommissioning is an exclusive alternative.
    for order in data['operations']:
        if order.get('action') in ('repair', 'scrap'):
            result = dict(order['result'], qty=1)
            emit(dict(name=order['name'], inputs=order['assign'] + order['consume'],
                      outputs=[result], action=order['action'], site=order['site'],
                      detail=order['detail']))
        if order.get('module') == 'liquid_valve':
            key = order['consume'][0]['good']
            recipes.append(dict(id='order_discharge_'+key, name=order['name'], product_family=key,
                                duration=3600,
                                knowledge_domain='mechanical', consumes=order['consume'], produces=[],
                                production=dict(group='Water treatment', station='Liquid Valve',
                                                action='discharge', detail=order['detail'])))
    # The authored continuous generator is tied to a physical shaft.
    # Reuse its conversion ratio for the reviewed standalone generators.
    generator = next(row for row in json.loads((CAT/'recipes.json').read_text())
                     if row['id']=='generate_electricity')
    recipes.append(dict(id='order_generator_electricity', name='Generate electricity',
                        product_family='electricity', duration=generator['duration'],
                        knowledge_domain=generator['knowledge_domain'],
                        consumes=generator['consumes'], produces=generator['produces'],
                        production=dict(group='Heat and fuels', station='Generator',
                                        label='Generate electricity', derived_from=generator['id'])))
    # Short duplicate names occur for alternate refits and ration recipes.
    counts = {}
    for r in recipes:
        counts[r['name']] = counts.get(r['name'],0)+1
    for r in recipes:
        if counts[r['name']] > 1:
            alternatives = r['consumes']
            if r['product_family']=='drill':
                alternatives = [t for t in alternatives if t['good'] in ('tungsten','diamond')]
            r['name'] += ' · ' + ', '.join(items[t['good']]['name'] + ' G' + str(t['min_grade']) for t in alternatives[:2])
        r['hosts'] = list(resolve(r))
        r['building_type'] = r['hosts'][0]
        r['requires'] = [dict(capability='production_orders',min_level=1)]
        if r['product_family'] in ('cooked_food','cooked_rice','cooked_meat','cooked_mushrooms','cooked_fish','bread'):
            r['tags'] = ['cooking']
    phases=metal_stages(data,recipes,additions,ladder)
    assert len({r['id'] for r in recipes}) == len(recipes)
    rules = {k:data[k] for k in ('operations','repairRule','vehicleRecovery','commsRules','workplace',
              'installations','buildCosts','coverage','demands','healthcare','machinery','waterSystem')}
    buildings = json.loads((CAT/'buildings.json').read_text())
    rules['phases']=phases
    rules['module_bills'] = compile_bills(rules, buildings)
    hosts = {b['id'] for b in buildings if b.get('placeable', True)}
    for recipe in recipes:
        assert recipe['hosts'] and set(recipe['hosts']) <= hosts, recipe['id']
    return revise(dict(goods=additions, names=names, grades=ladder, recipes=recipes, rules=rules))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('review', type=Path)
    args = parser.parse_args()
    export = compile_review(args.review)
    save(export)
    print(len(export['grades']), 'grades,', len(export['recipes']), 'new production and acquisition orders')
