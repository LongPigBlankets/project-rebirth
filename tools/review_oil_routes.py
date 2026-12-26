"""Generate the installed industrial core order comparison."""
import json
from html import escape
from recipe_revisions import PETROCHEMICAL_TRAINS as TRAINS
from pathlib import Path
from review_core_attachments import METAL_SITES

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / 'data/catalog'
OUT = ROOT / 'docs/asset-workflow/reviews/industrial-cores/large/paths.html'

def generate():
    data = json.loads((CAT/'production.json').read_text())
    names = {r['id']: r['name'] for r in json.loads((CAT/'goods.json').read_text()) + data['goods']}
    names.update(data['names'])
    grades = {(r['good_id'], r['level']): r['name'] for r in data['grades']}
    recipes = {r['id']: r for r in data['recipes']}
    refinery = [r for r in recipes.values() if 'petroleum_refinery_g1' in r['hosts']]
    approved = ['order_'+key for group in TRAINS.values() for key,_ in group]
    installed = {r['production'].get('derived_from',r['id']):r
                 for r in recipes.values() if 'petrochemical_plant_g1' in r['hosts']}
    assert set(installed) == set(approved) and len(installed) == 15
    forbidden = {'crude_oil','vacuum_residue','light_oil','heavy_oil_fraction','medium_oil_fraction',
                 'thermoplastic','thermoset_plastic','rubber','salvaged_plastic'}
    for key in approved:
        r = recipes[key]
        assert r not in refinery and not any(t['good'] in forbidden for t in r['consumes']+r['produces']), key

    def token(item, catalyst=False):
        good = item['good']
        level = item.get('grade',item.get('min_grade',1))
        title = escape(names[good])
        suffix = grades.get((good,level),'')
        label = f'G{level}'
        if suffix and suffix not in ('Standard','Ungraded',names[good]):
            label += ' (' + escape(suffix) + ')'
        if catalyst:
            label = 'Catalyst · '+label
        def picture(key):
            assert (ROOT/f'assets/goods/{key}.png').is_file(), key
            return f'<img src="../../../../../assets/goods/{key}.png" alt="">'
        if good.startswith('molten_'):
            metal='iron' if good=='molten_hematite' else good.removeprefix('molten_')
            heat=data['rules']['phases'].get(good,{}).get(str(level),3)
            mark=['molten_hematite','molten_orange','molten_steel','molten_white'][heat-1]
            image=picture('process/'+mark)+picture(metal)
        elif good=='heat':
            image=picture(f'process/heat_g{level}')
        else:
            image=picture('gypsum' if good=='magnesium_ore' else good)
        return (f'<span><i>{image}</i>'
                f'<b>{item["qty"]} × {title}<small>{label}</small></b></span>')

    def row(recipe, title):
        feed = ''.join(token(t) for t in recipe['consumes'])
        catalyst = recipe['production'].get('catalyst')
        if catalyst:
            feed += token(catalyst,True)
        products = ''.join(token(t) for t in recipe['produces'])
        return (f'<article id="{recipe["id"]}"><h4>{escape(title)}</h4>'
                f'<div>{feed}</div><strong>→</strong><div>{products}</div></article>')

    page = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Industrial core recipes</title>
<style>
body{{max-width:1280px;margin:auto;padding:30px 4vw 60px;background:#f5f2ea;color:#173c36;font:16px/1.45 system-ui}}
a{{color:#146354}}nav{{display:flex;gap:24px;flex-wrap:wrap}}h1{{font-size:clamp(28px,4vw,48px);line-height:1.1}}
p{{max-width:860px}}section{{padding-top:20px}}h2{{border-top:3px solid #234d45;padding-top:16px}}
h3{{background:#174d42;color:white;padding:9px 14px}}article{{display:grid;grid-template-columns:18% 1fr 28px 1fr;gap:8px;align-items:center;border-top:1px solid #bdc6bd;padding:14px 0}}
article:target{{background:#fff2ce}}h4{{margin:0}}div{{display:flex;flex-wrap:wrap;gap:10px}}span{{display:flex;align-items:center;gap:6px;flex:1 1 170px}}img{{height:44px;width:44px;object-fit:contain}}i{{display:flex}}i img+img{{margin-left:-7px}}b{{font-size:14px}}small{{display:block;font-weight:450;color:#49625a}}strong{{color:#ac5328;font-size:22px}}
@media(max-width:760px){{article{{grid-template-columns:1fr 22px 1fr}}h4{{grid-column:1/-1}}span{{display:block}}}}
</style>
<nav><a href="../index.html">← Industrial cores</a><a href="#cracker">Installed petrochemical plant</a><a href="#refinery">Installed refinery</a><a href="#chemical">Installed chemical plant</a><a href="#polymer">Polymer Works</a><a href="#metals">Metal Refinery</a><a href="#manufacturing">Manufacturing Core</a></nav>
<h1>Industrial core recipes</h1>
<p>The refinery supplies fresh naphtha for the cracker. Gas wells supply ethane and methane directly. The petrochemical plant stops at intermediates and selected refined products. Polymer Works handles plastics separately.</p>
<p>At G2 the Metal Refinery and Gas Power Plant unlock at TL5. The <a href="grade-two/index.html#refinery">Petroleum Refinery</a>, <a href="grade-two/index.html#cracker">Petrochemical Plant</a>, Chemical Plant, Polymer Works and Manufacturing Core unlock at TL6. G2 doubles process speed or the rated output of the <a href="#power">Gas Power Plant</a>. Input grades are minimums. Catalysts are labelled separately. Select a plant below to review its model.</p>
<section id="cracker"><h2><a href="cracker/pass.html">Petrochemical Plant</a> · {len(approved)} installed orders</h2>
<p>The <a href="https://www.eia.gov/energyexplained/hydrocarbon-gas-liquids/uses-of-hydrocarbon-gas-liquids.php">EIA description of cracker feeds</a> supports ethane and naphtha as inputs to olefins. The wider gas and derivatives sections represent an integrated site. Existing modular routes stay available.</p>"""]
    for title, group in TRAINS.items():
        page.append(f'<h3>{title}</h3>')
        page.extend(row(installed['order_'+key],name) for key,name in group)
    page.append(f"""</section><section id="refinery"><h2><a href="refinery/pass.html">Petroleum Refinery</a> · {len(refinery)} installed orders</h2>
<p><a href="https://www.eia.gov/todayinenergy/detail.php?id=9130">Vacuum distillation</a> and <a href="https://www.eia.gov/TODAYinENERGY/detail.php?id=9150">heavy oil catalytic cracking</a> stay here. The latter produces some olefins alongside fuel gas and light oil. It uses a different feed from the petrochemical steam crackers.</p>""")
    page.extend(row(r,r['name'].split(' · ',1)[1] if r['product_family']=='light_oil' else r['name']) for r in refinery)
    chemical = [r for r in recipes.values() if 'chemical_plant_g1' in r['hosts']]
    assert len(chemical) == 37
    page.append(f"""</section><section id="chemical"><h2><a href="chemical/pass.html">Chemical Plant</a> · {len(chemical)} installed orders</h2>
<p>Choose the plant directly for any of these orders. Eleven recipes have an integrated version that uses the equipment inside this building. The original modular lines remain available.</p>""")
    sections = {
        'Acids and alkalis': ('acid', 'alkali'),
        'Industrial reagents': ('amine', 'fluorine', 'formaldehyde', 'phosgene'),
        'Lithium salts': ('lithium_salt',),
        'Catalysts': tuple(sorted({r['product_family'] for r in chemical if r['product_family'].startswith('catalyst_')})),
        'Closed solvent processing': ('solvent',),
        'Cleaning products and paint': ('cleaning_products', 'paint'),
    }
    displayed = []
    for title, families in sections.items():
        page.append(f'<h3>{title}</h3>')
        for family in families:
            for r in chemical:
                if r['product_family'] == family:
                    page.append(row(r,r['name']))
                    displayed.append(r['id'])
    assert sorted(displayed) == sorted(r['id'] for r in chemical)
    for site, key, name, count in [('polymer_works','polymer','Polymer Works',10),
                                   ('metal_refinery','metals','Metal Refinery',47),
                                   ('manufacturing_core','manufacturing','Manufacturing Core',142)]:
        selected=[r for r in recipes.values() if site+'_g1' in r['hosts']]
        assert len(selected)==count and selected==[r for r in recipes.values() if site+'_g2' in r['hosts']]
        summary='47 core recipes and 94 attachment recipes' if key=='metals' else f'{count} installed orders'
        page.append(f'</section><section id="{key}"><h2><a href="{key}/pass.html">{name}</a> · {summary}</h2>')
        if key=='metals':
            page.append('<p>The TL3 core casts and cools in one job. Each TL4 attachment adds two specialist jobs. '
                        'All five sites run at 1.5× speed on G1 and 3× on G2. '
                        'Send liquid iron directly to the Alloying Chamber by leaving it uncast. '
                        'Magnesium Ore uses the temporary gypsum artwork.</p>')
            page.append('<h3>Steel casting · water and time per batch</h3><p>Before core speed bonuses</p><nav>')
            for cast in selected:
                if cast['product_family']!='steel' or 'casting' not in cast['production']:
                    continue
                steel=next(item for item in cast['produces'] if item['good']=='steel')
                water=sum(item['qty'] for item in cast['consumes'] if item['good']=='water')
                page.append(f'<a href="#{cast["id"]}">G{steel["grade"]} · {water:g} water for '
                            f'{steel["qty"]:g} steel · {cast["duration"]/60:g} min</a>')
            page.append('</nav>')
            groups={host:[r for r in recipes.values() if host in r['hosts']] for host in METAL_SITES}
            page.append('<nav>'+''.join(f'<a href="#metal-{k}">{label} · {len(groups[k])}</a>'
                                        for k,label in METAL_SITES.items())+'</nav>')
            for host,label in METAL_SITES.items():
                page.append(f'<h3 id="metal-{host}">{label} · {len(groups[host])}</h3>')
                page.extend(row(r,r['name']) for r in groups[host])
            continue
        if key=='manufacturing':
            page.append('<p>G1 starts at TL3. Two jobs per site. Choose four of six specialist workshops in the <a href="manufacturing/recipe-bonuses.html">bay planner</a>. The core imports refined metals and chips from specialist sites.</p>')
            for machine,title in [('drawing_extrusion','Drawing and extrusion'),('press','Pressing'),('machine_tool','Machining'),('joining','Joining'),('assembly','Assembly')]:
                page.append(f'<h3>{title}</h3>')
                page.extend(row(r,r['name']) for r in selected if r['building_type'].split('_g')[0]==machine)
        else:
            page.extend(row(r,r['name']) for r in selected)
    page.append('</section><section id="power"><h2><a href="power/pass.html">Gas Power Plant</a> · continuous supply</h2>')
    page.append('<p>Hourly fuel and energy at full condition. The core reserves fuel by the hour and supplies electricity each minute. Each gas turbine needs half a core load. Unused output is discarded.</p>')
    page.append('<h3>Steam and exhaust</h3><p>Heat recovery supplies 4 steam/h or 16 hot water/h at G1. A steam turbine converts 4 steam/h into 1,250 kW. G2 doubles these values. The self-powered exhaust block captures 60% of clean CO₂ or treats 90% of the toxic fraction. Hydrogen bypasses treatment. A standalone scrubber draws 15 kW.</p>')
    page.append('<h3>Multi-Fuel Conditioning Block · one bay</h3><p>Enable individual grades to blend the available stock. The station uses the best yields first. A G1 load of 60 Methane and 40 Fuel Gas G2 (Syngas) loses 4% and supplies <b>4,800 kW</b>.</p>')
    page.append('<p><b>Full output</b> · Methane, Hydrogen, Fuel Gas G3<br><b>−10%</b> · Ethane, Fuel Gas G1–2, Diesel G2, Coal Gas G3<br><b>−20%</b> · Naphtha G2, Coal Gas G2, Methanol, Ethanol<br><b>−30%</b> · Coal Gas G1, Light Oil</p><p>Filter Media G2 treats 1,000 alternative units or 500 Light Oil. Methane bypasses the filter.</p><h3>Base plant · Methane</h3>')
    for grade in (1,2):
        order=recipes[f'order_gas_power_plant_g{grade}']
        page.append(row(order,f'G{grade} · {order["produces"][0]["qty"]:g} MWh per hour'))
    page.append('</section><a href="#cracker">Back to the petrochemical plant ↑</a></html>')
    OUT.write_text('\n'.join(page)+'\n')


if __name__ == '__main__':
    generate()
