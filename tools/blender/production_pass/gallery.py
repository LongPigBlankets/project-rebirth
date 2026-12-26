"""Build the offline review after rendering. All links are repository relative."""
from pathlib import Path
import csv, json, struct
from collections import Counter
from plan import ROOT, OUT, ORDERS, check_plots

ART = ROOT / 'art_source/production_pass'
REL = '../../../../art_source/production_pass'
models = json.loads((OUT/'plan.json').read_text())
production = json.loads((ROOT/'data/catalog/production.json').read_text())['recipes']
catalog = json.loads((ROOT/'data/catalog/buildings.json').read_text())
orders = {r['Game ID']:r for r in ORDERS}
review = (OUT/'reviews.md').read_text().split('## ')[1:]
mapping = list(csv.DictReader((OUT/'orders.tsv').open(), delimiter='\t'))
temporary = {r['id'] for r in production if r['production'].get('temporary_host')}
farm_rows=[r for r in json.loads((ROOT/'data/catalog/recipes.json').read_text()) if r['id'].startswith('industrial_farm_')]
assert {r['id'] for r in production+farm_rows}==orders.keys()
assert len({r['Game ID'] for r in mapping})==len(mapping)
assert temporary=={r['Game ID'] for r in mapping if r['Temporary']=='yes'}
reuse = [r for r in mapping if r['Module'].startswith('existing ')]
direct = [r['asset'][6:] for r in catalog if r.get('asset','').startswith('res://') and r['asset'].endswith('.glb')]
assert all((ROOT/path).is_file() for path in direct)
assert len(review)==len(models)

def dimensions(file):
    with open(file,'rb') as fp:
        head=fp.read(24)
    assert head[:8]==b'\x89PNG\r\n\x1a\n' and file.stat().st_size>10000,file
    return struct.unpack('>2I',head[16:24])

def process_gallery(assets):
    """Count shared orders once in the summary and show both machines on each line."""
    from html import escape
    cards=[]
    distinct=set()
    for key in ('mixer','heat_exchanger','settling_tank','flow_heater','granulator'):
        name=key+'_g1'
        b=next(item for item in catalog if item['id']==name)
        title=b['name'].removesuffix(' G1')
        recipes=[r for r in production if name in r['hosts'] or any(name in e['kinds'] for e in r['production'].get('line', []))]
        assert len(recipes)>=4
        distinct.update(r['id'] for r in recipes)
        figures=[]
        for g in (1,2):
            model=key+'_g'+str(g)
            site=next(item for item in catalog if item['id']==model)
            assert all((name in r['hosts'])==(model in r['hosts']) for r in production)
            path=ART/key/model
            stats=json.loads(path.with_suffix('.json').read_text())
            assert path.with_suffix('.blend').is_file() and stats['id']==model
            assert stats['tech']==site['tech_level']==b['tech_level']+2*(g-1)
            assert stats['cycle_parts'] and site['footprint_m']==([15,15] if g==1 else [25,20])
            for suffix in ('','_rear','_godot'):
                dimensions(path.with_name(model+suffix+'.png'))
            base=f'../{REL}/{key}/{model}'
            assets.append([key,g,stats['tech'],len(recipes) if g==1 else 0,len(recipes),stats['triangles'],stats['assemblies'],
                           *site['footprint_m'],stats['bounds'][2][1],str(path.relative_to(ROOT))+'.blend'])
            figures.append(f"""<figure><a href="{base}_godot.png"><img src="{base}_godot.png" alt="{title} G{g} in game"></a>
<figcaption>G{g} &nbsp; / &nbsp; TL{stats['tech']} &nbsp; / &nbsp; {g}× speed</figcaption>
<a href="{base}.png">Blender</a> &nbsp; <a href="{base}_rear.png">Rear view</a> &nbsp; <a href="{base}.blend">Source file</a></figure>""")
        rows=[]
        for r in recipes:
            support=any(name in e['kinds'] for e in r['production'].get('line', []))
            mode=('Support' if support else 'Linked' if r['production'].get('line')
                  else 'Drying' if key=='granulator' else 'Independent')
            recipe=orders[r['id']]
            rows.append(f"<li><small>{mode}</small><b>{escape(r['name'])}</b><br>{escape(recipe['Inputs'])} → {escape(recipe['Outputs'])}<br>{escape(recipe['Proposed station or process'])}</li>")
        cards.append(f"""<article><div><small>Process equipment</small>
<h2>{title}</h2><p>{escape(b['description'])}</p>
<details><summary>{len(rows)} shared orders</summary><ul>{''.join(rows)}</ul></details></div>
{''.join(figures)}</article>""")
    pairs=[]
    for key,label in [('flow_heater','Heating container → Heat Exchanger'),('granulator','Mixer → Granulator')]:
        for grade in (1,2):
            dimensions(ART/key/f'{key}_g{grade}_line_godot.png')
            src=f'../{REL}/{key}/{key}_g{grade}_line_godot.png'
            pairs.append(f'<figure><a href="{src}"><img src="{src}" alt="{label}"></a><figcaption>G{grade} · {label}</figcaption></figure>')
    (OUT/'process/index.html').write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Process modules · Project Rebirth</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f1ea;color:#223d3b;font:16px/1.48 system-ui}
main{max-width:1480px;margin:auto;padding:3vw}header{display:flex;justify-content:space-between;align-items:center}
h1,h2{font:normal clamp(36px,4vw,60px)/1.05 Georgia,serif;margin:24px 0 12px}h2{font-size:30px;margin-top:8px}
small,figcaption{font:bold 12px system-ui;text-transform:uppercase;letter-spacing:1px}small{color:#86522c}
figure{margin:0}img{display:block;width:100%;border-radius:5px}figcaption{margin:10px 0}
a,summary{cursor:pointer;color:#25605a;text-underline-offset:3px}summary{margin:14px 0;font-weight:650}
article,section{display:grid;gap:24px;align-items:center;grid-template-columns:1fr 1fr 1fr;padding:26px 0;border-top:1px solid #bcc3b9}
section{grid-template-columns:1fr 1fr;border:0}li{list-style:none;margin:14px 0}ul{padding:0;font-size:14px}li small{display:block}
p{max-width:78ch}
@media(max-width:850px){main{padding:22px}article,section{grid-template-columns:1fr}}
</style><main><header><a href="../index.html">← Production buildings</a><a href="brief.md">Design brief</a></header>
<h1>Process modules</h1><small>Project Rebirth &nbsp; / &nbsp; Chemistry &nbsp; / &nbsp; G1 · 15 × 15 m &nbsp; / &nbsp; G2 · 25 × 20 m</small>
<p>G2 processes an identical batch in half the time. A mix of G1 and G2 process equipment runs at G1 speed. Place the modules with the indicated ports touching. One crew at the primary machine runs the entire line and draws one batch of inputs from shared supplies.</p>
<section>"""+''.join(pairs)+f"""</section><details><summary>ImageGen concept sheet</summary><a href="concept.png"><img src="concept.png" alt="Concepts for all five process modules"></a></details>
<p>These five modules participate in {len(distinct)} distinct orders. Expand an order list to see its inputs and outputs.</p>"""+''.join(cards)+'</main></html>')


def build():
    counts=Counter()
    index=[]
    assets=[]
    notes=[]
    for i,f in enumerate(models,1):
        check_plots(f)
        key=f['id']
        sheet=f'{i:02}-{key}'
        assert (OUT/(sheet+'.md')).exists() and (OUT/(sheet+'.prompt.txt')).exists()
        assert max(dimensions(OUT/(sheet+'.png')))>=1000
        counts['rail' if key=='marine' else key]+=len(f['orders'])
        assert review[i-1].startswith(f'{i:02} '),sheet
        notes.append([s[2:] for s in review[i-1].splitlines() if s.startswith('- ')])
        assert len(notes[-1])==len(f['grades']),sheet
        links=[]
        f['views']=[]
        for g,(tl,reason,design) in enumerate(f['grades'],1):
            name=f'{key}_g{g}'
            path=ART/key/name
            stats=json.loads(path.with_suffix('.json').read_text())
            assert stats['tech']==tl and stats['id']==name
            assert dimensions(path.with_suffix('.png'))==(900,756)
            assert path.with_suffix('.blend').stat().st_size>10000
            prefix=f'{REL}/{key}/{name}'
            views=[('', 'Exterior')]
            if key=='hangar':views.extend([('_workshop','Aircraft detail'),('_windows','Spares shop' if g==1 else 'Drone lab'),('_roof','Roof detail'),('_strip','Full runway')])
            if key=='marine':views.extend([('_bridge','Command centre'),('_offices','Shipyard offices'),('_berth','Cargo and gantry'),('_windows','Fitting hall'),('_roof','Roof detail'),('_profile','Crane heights'),('_plan','Berth plan')])
            if key=='mill':views.append(('_rear','Silos from rear'))
            if key in ('textiles','paper','insulation','garage','rail','oil'):
                views.extend([('_workshop','Loom detail' if key=='textiles' else 'Production line'),
                              ('_windows','Window detail'),('_roof','Roof detail')])
                if key=='textiles' and g==3:views.append(('_cutaway','Cutting room'))
            if key in ('maintenance','data','farm','fermentation','preserves'):
                detail={
                    'maintenance':['Tool bench','Lifting equipment','Diagnostic arm'],
                    'farm':['Milking stalls','Milking stalls'],
                    'data':['Server hall'],
                    'fermentation':['Kettle and vats','Fermenters'],
                    'preserves':['Smoking and packing','Retorts and seamer']
                }[key][g-1]
                if key=='data':
                    views=[('', 'Glazed cutaway'),('_exterior','Closed roof')]
                views.extend([('_workshop',detail),('_roof','Roof detail'),('_windows','Windows and finishes')])
                if key=='data':views.extend([('_intake','Loading and switchgear'),('_plant','Cooling equipment'),('_rear','Rear access')])
                if key=='farm':views.append(('_yard','Water tower' if g==1 else 'Fish raceways'))
                if key=='fermentation':views.append(('_utilities','Crop intake'))
                if key=='preserves':views.append(('_utilities','Smokehouse doors' if g==1 else 'Steam header'))
            if key=='maintenance':
                views.extend([('_occupied','Pickup for scale'),('_garage','Vehicle bays')])
                if g==3:views.extend([('_terrace','Roof workshop'),('_access','Rear stair')])
            if key=='waste':
                if g==2:views.append(('_control','Control room and weighing'))
                views.extend([('_workshop','Sorting line'),('_roof','Roof glazing'),
                              ('_windows','Collection bays'),('_utilities','Pump house' if g==1 else 'Oil recovery')])
            if key=='water':
                views.extend([('_windows','Pump house'),('_roof','Roofs and site'),
                              ('_clarifier','Clarifier drive'),('_workshop','Filter press' if g==1 else 'Aeration lanes')])
            if key=='valve' and g==2:views.extend([('_pump','Pump house'),('_windows','Window detail')])
            if key=='industrial_farm':views.extend([('_plan','Site plan'),('_yard','Loading yard')])
            if key=='leather':views.extend([('_bench','Workshop detail'),('_windows','Window detail'),('_roof','Roof detail')])
            if key=='fields':views.append(('_plan','Site plan'))
            if key=='kitchen' and g==3:views.extend([('_ground','Ground floor'),('_upper','Upper floor')])
            for suffix,label in views[1:]:
                assert dimensions(path.with_name(name+suffix+'.png'))==(900,756)
            if key in ('textiles','leather','paper','insulation','industrial_farm','valve','garage','rail','marine','hangar','oil','water','waste','maintenance'):
                assert path.with_name(name+'_godot.png').exists()
                assert (ROOT/'assets/buildings'/key/(name+'.glb')).exists()
                views.append(('_godot','Godot crop' if key=='industrial_farm' else 'Godot view'))
            if key=='oil':
                assert path.with_name(name+'_roof_godot.png').exists()
                views.append(('_roof_godot','Godot roof detail'))
            if key=='hangar':
                assert path.with_name(name+'_site_godot.png').exists()
                views.append(('_site_godot','Godot airstrip'))
            if key=='marine':
                assert dimensions(path.with_name(name+'_river.png'))==(1540,1000)
                views.append(('_river','Western river in game'))
            if key in ('paper','insulation'):
                assert path.with_name(name+'_wall_godot.png').exists()
                views.append(('_wall_godot','Godot wall detail'))
            f['views'].append(views)
            first=[r for r in f['orders'] if f['first_grade'][r]==g]
            assert first or f.get('throughput')
            level=f'TL{tl}'+('+' if key in ('waste','industrial_farm') and g==2 else '')
            links.append(f'[G{g} · {level}]({prefix}.blend) ([render]({prefix}.png), {len(first)} new)')
            assets.append([key,g,tl,len(first),len(first) if f.get('independent') else sum(n<=g for n in f['first_grade'].values()),stats['triangles'],stats['assemblies'],*map(lambda v:round(v[1]-v[0],3),stats['bounds']),str(path.relative_to(ROOT))+'.blend'])
        index.append(f"| [{f['title']}]({sheet}.md) | {len(f['orders'])} | [Concept]({sheet}.png) | "+' · '.join(links)+' |')
    assert min(counts.values())>=4
    process_gallery(assets)
    assert len(assets)==len(list(ART.glob('*/*.blend')))
    with (OUT/'models.tsv').open('w') as output:
        writer=csv.writer(output,delimiter='\t',lineterminator='\n')
        writer.writerow(['Layout','Grade','TL','New orders','Total orders','Source triangles','Assemblies','Width m','Depth m','Height m','Scene file'])
        writer.writerows(assets)
    readme=f"""# Project Rebirth production buildings

[Open the gallery](index.html) · [Five process modules](process/index.html) · [Order assignments](orders.tsv) · [Dimensions and mesh counts](models.tsv) · [Luna review follow-ups](reviews.md)

The current game has {len(catalog)} building records, including {len(direct)} direct GLB references. The other records include assembled models such as pipe and workshop components. This pass uses the production catalogue’s temporary hosts as the gap list and adds dedicated kitchens in place of repeated hearths.

The Industrial Farm adds {len(farm_rows)} grade-specific schedules outside the original audit. Of {len(production):,} production orders, {len(temporary)} currently use temporary hosts. The {len(counts)} proposed families cover {len(temporary)-len(reuse)} of these. The remaining {len(reuse)} fit existing equipment. The briefs also include {len(mapping)-len(temporary)-len(farm_rows)} existing routes to show how equipment can be shared. Each production order counts once. The six base kitchen actions in recipes.json are additional.

## Building footprints

Each grade of a new production module needs at least 80 m² of usable site area. A 10 × 8 m plot takes five by four tiles. Other aspect ratios are welcome. Site area includes dedicated outdoor work and access space. Existing gameplay footprints stay in use until the corresponding models are installed.

## Installed workshops

The [textile works](07-textiles.md), [tannery](08-leather.md), [timber and paper](09-paper.md), [insulation works](10-insulation.md) and [liquid valves](18-valve.md) are playable. Use the Godot view to check the game models and the window and roof views to inspect the Blender geometry. [Timber and paper](09-paper.md) is playable in both grades under Manufacturing. Its production line view shows the log carriage at G1 and the paper reel at G2.

## Farm or garden?

The [Industrial Farm](21-industrial_farm.md) is playable at TL4 and TL5+. Both grades fit in the new meadow southeast of camp. Each yields 25% more per planted square metre than a G2 garden on the same schedule. Pick a crop to fill the entire field. The Blender models show multiple examples together and the Godot views show individual crops.

The smaller [field farm](03-fields.md) remains a concept. Gardens retain their 40 crop orders, including hops and oil crops. The workshop still handles mushrooms.

## How to read the grades

The {len(models)} concept sheets lead to {len(assets)} Blender scenes. Grades inherit earlier operations except for the two separate Industrial Farm schedules. The totals combine all grades within a family. The rail and waterfront configurations share eight orders across one heavy assembly family. Ships use the shore layout and the rail installation keeps the other six. Neither layout replaces the other.

The minimum across families is {min(counts.values())} distinct orders. The two-grade mill has three new orders at TL2 and three more at TL4. Both [wellheads](15-oil.md) are installed under Extraction. G2 extracts methane and ethane directly and drains wastewater separately. Both [water treatment facilities](16-water.md) are installed under Extraction. G2 adds biological and nutrient-assisted treatment. Both [waste treatment plants](17-waste.md) are in Extraction. G2 adds a separate oil line. The three [O&M centres](19-maintenance.md) are in Manufacturing with 20, 40 and 80 m coverage. The [Data Centre G1](20-data.md) in Manufacturing requires 100 G3+ Servers at construction. It is the exclusive host for Compute. Server commissioning is optional and the independent assembly routes remain available. The O&M centre offers additional repair bays while workshop skill rules continue to apply.

| Brief | Orders | ImageGen | Blender scenes and orders first available |
|---|---:|---|---|
"""+'\n'.join(index)+'\n\n## Reuse existing modules\n\n'+'\n'.join('- '+r['Order']+' — '+r['Module'] for r in reuse)+"""

## Review scope

These are editable source models. The studio collection contains review helpers and the shoreline preview where applicable. Named mechanisms have local pivots. Counts are before bevel modifiers. Full-resolution source geometry needs optimisation for settlement-scale use.

Both Insulation Works grades are in Manufacturing. G1 runs the fibre mat order. G2 also handles glass fibre, thermoset panels and silica insulation. Liquid Valve G1 and G2 replace the pump for six discharge orders. Each cycle consumes one unit in 60 or 15 game minutes respectively. The [garage](11-garage.md) handles chassis manufacture and vehicle assembly. Its three grades cover 8, 13 and 17 orders. The [rail works](12-rail.md) handle two orders at G1 and six at G2. The [installed Shipworks](13-marine.md) reserves a 180 × 30 m container ship slot in a 240 × 80 m waterfront site. Both [aviation hangars](14-hangar.md) include a 100 m unmarked airstrip across the front. G1 builds the first aircraft. G2 adds two aircraft grades, drone assembly and fleet refits.

## Rebuild

Run these commands from the game root. Replace mill with any layout ID from models.tsv. The builder accepts a comma-separated list of layouts, or one layout and an optional single grade number. Rebuilding the briefs preserves the original ImageGen sheets and prompt files.

    python3 tools/blender/production_pass/briefs.py
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/build.py -- mill
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/verify.py
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/craft_export.py
    blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/unit_ops.py -- both
    python3 tools/blender/production_pass/gallery.py
"""
    (OUT/'README.md').write_text(readme)
    payload=dict(sites=models,notes=notes,base=REL,orders={r['Game ID']:[r['Order'],orders[r['Game ID']]['Inputs'] or orders[r['Game ID']]['Source'] or 'Site resource',orders[r['Game ID']]['Outputs']] for r in mapping},totals=[len(counts),len(assets),len(temporary)],reuse=[[r['Order'],r['Module']] for r in reuse])
    template=Path(__file__).with_name('review.html').read_text()
    (OUT/'index.html').write_text(template.replace('/*CATALOGUE*/null',json.dumps(payload,ensure_ascii=False).replace('<','\\u003c')))
    print(len(assets),'scenes and',len(temporary),'temporary orders verified.',sum(counts.values()),'orders in design briefs.')

if __name__=='__main__':
    build()
