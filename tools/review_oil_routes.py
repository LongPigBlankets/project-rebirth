"""Generate the installed industrial core order comparison."""
import json
from html import escape
from recipe_revisions import PETROCHEMICAL_TRAINS as TRAINS, TRAY
from pathlib import Path
from review_core_attachments import METAL_SITES, OIL_BAYS, matches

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
    assert set(installed) == set(approved) and len(installed) == 39
    forbidden = {'crude_oil','vacuum_residue','light_oil','heavy_oil_fraction','medium_oil_fraction',
                 'thermoplastic','thermoset_plastic','rubber','salvaged_plastic'}
    for key in approved:
        r = recipes[key]
        assert r not in refinery and not any(t['good'] in forbidden for t in r['consumes']+r['produces']), key

    def token(item, catalyst=False, polymer=False):
        good = item['good']
        level = item.get('grade',item.get('min_grade',1))
        title = escape(names[good])
        suffix = grades.get((good,level),'')
        label = f'G{level}'
        if suffix and (good == 'rubber' or suffix not in ('Standard','Ungraded',names[good])):
            label += ' (' + escape(suffix) + ')'
        if item.get('max_grade') == level:
            label += ' only'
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
            image=picture({'magnesium_ore':'gypsum','toxic_waste':'toxic_sludge','compost':'lignin'}.get(good,good))
        if polymer and good in ('electricity','heat'):
            qty=item['qty']*(1000 if good=='electricity' else 1)
            suffix=' kW' if good=='electricity' else ' × '+title
            label='Electricity at base speed' if good=='electricity' else label
            return (f'<span><i>{image}</i><b><em class="full">{qty:g}</em>'
                    f'<em class="reduced">{qty*.75:g}</em>{suffix}<small>{label}</small></b></span>')
        return (f'<span><i>{image}</i>'
                f'<b>{item["qty"]} × {title}<small>{label}</small></b></span>')

    def row(recipe, title, polymer=False):
        title = escape(title)
        specialist = recipe['production'].get('polymer_specialist' if polymer else 'specialist')
        anchor = ('polymer-' if polymer else '') + recipe['id']
        if recipe['production'].get('chemical_specialist')=='blending_formulation':
            title += '<small>1.5× · Blending &amp; Formulation</small>'
        if recipe['production'].get('chemical_specialist')=='catalyst_preparation':
            title += '<small>1.5× · Catalyst Preparation</small>'
        if recipe['production'].get('chemical_specialist')=='salts_alkalis':
            title += '<small>1.5× · Salts &amp; Alkalis</small>'
        if recipe['production'].get('chemical_specialist')=='reaction_recovery':
            title += '<small>1.5× · Reaction &amp; Recovery</small>'
        if recipe['building_type']==TRAY:
            title += '<small>Exclusive · one loop per tray</small>'
        for emission in recipe.get('emits',[]):
            title += f'<small>Emits {emission["qty"]:g} × {escape(names[emission["good"]])} to air</small>'
        if specialist in OIL_BAYS:
            title += '<small>1.5× · '+escape(OIL_BAYS[specialist])+'</small>'
        if specialist=='solvent_recovery':
            title += '<small>1.5× · Solvent Recovery &amp; Purification</small>'
        if specialist=='rubber_curing':
            title += '<small>1.5× · Rubber &amp; Curing</small>'
        if specialist=='extrusion_granulation':
            title += '<small>1.5× · Extrusion &amp; Granulation</small>'
        if polymer:
            title += '<small>'+escape(recipe['production']['energy_duty'])+'</small>'
        feed = ''.join(token(t, polymer=polymer) for t in recipe['consumes'])
        catalyst = recipe['production'].get('catalyst')
        if catalyst:
            feed += token(catalyst,True)
        products = ''.join(token(t) for t in recipe['produces'])
        return (f'<article id="{anchor}"><h4>{title}</h4>'
                f'<div>{feed}</div><strong>→</strong><div>{products}</div></article>')

    page = [f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Industrial core recipes</title>
<style>
body{{max-width:1280px;margin:auto;padding:30px 4vw 60px;background:#f5f2ea;color:#173c36;font:16px/1.45 system-ui}}
a{{color:#146354}}nav{{display:flex;gap:24px;flex-wrap:wrap}}h1{{font-size:clamp(28px,4vw,48px);line-height:1.1}}
p{{max-width:860px}}section{{padding-top:20px}}h2{{border-top:3px solid #234d45;padding-top:16px}}
h3{{background:#174d42;color:white;padding:9px 14px}}article{{display:grid;grid-template-columns:18% 1fr 28px 1fr;gap:8px;align-items:center;border-top:1px solid #bdc6bd;padding:14px 0}}
article:target{{background:#fff2ce}}h4{{margin:0}}div{{display:flex;flex-wrap:wrap;gap:10px}}span{{display:flex;align-items:center;gap:6px;flex:1 1 170px}}img{{height:44px;width:44px;object-fit:contain}}i{{display:flex}}i img+img{{margin-left:-7px}}b{{font-size:14px}}small{{display:block;font-weight:450;color:#49625a}}strong{{color:#ac5328;font-size:22px}}
#crude-waste+section{{overflow-x:auto;padding:0}}
.cuts{{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}}
.cuts th,.cuts td{{border-bottom:1px solid #b8ccc2;padding:7px 10px;text-align:right}}
.cuts th:first-child{{text-align:left}}.cuts tr:nth-child(even){{background:#e7eee6}}
.cuts img{{width:36px;height:36px;display:block;margin-left:auto}}
#polymer em{{font-style:normal}}#polymer .reduced,#savings:checked~article .full{{display:none}}
#savings:checked~article .reduced{{display:inline;color:#007461}}#savings{{accent-color:#146354;width:18px;height:18px;vertical-align:middle}}label[for=savings]{{font-weight:700;cursor:pointer}}
.specialties{{gap:8px}}.specialties button{{font:inherit;background:transparent;cursor:pointer;color:#174d42;border:1px solid #174d42;border-radius:5px;padding:7px 12px}}.specialties [aria-pressed=true]{{background:#174d42;color:white}}
@media(max-width:760px){{article{{grid-template-columns:1fr 22px 1fr}}h4{{grid-column:1/-1}}span{{display:block}}}}
</style>
<nav><a href="../index.html">← Industrial cores</a><a href="#cracker">Installed petrochemical plant</a><a href="#refinery">Installed refinery</a><a href="#chemical">Installed chemical plant</a><a href="#fertiliser">Fertiliser</a><a href="#polymer">Polymer Works</a><a href="#metals">Metal Refinery</a><a href="#manufacturing">Manufacturing Core</a></nav>
<h1>Industrial core recipes</h1>
<p>The refinery supplies fresh naphtha for the cracker. Gas wells supply ethane and methane directly. The petrochemical plant stops at intermediates and selected refined products. Polymer Works makes plastics, solvents and synthetic rubber.</p>
<p>At G2 the Metal Refinery and Gas Power Plant unlock at TL5. The <a href="grade-two/index.html#refinery">Petroleum Refinery</a>, <a href="grade-two/index.html#cracker">Petrochemical Plant</a>, Chemical Plant, Polymer Works and Manufacturing Core unlock at TL6. G2 doubles process speed or the rated output of the <a href="#power">Gas Power Plant</a>. Input grades are minimums unless marked “only”. Catalysts are labelled separately. Select a plant below to review its model.</p>
<section id="cracker"><h2><a href="cracker/pass.html">Petrochemical Plant</a> · {len(approved)} installed orders</h2>
<p>The <a href="https://www.eia.gov/energyexplained/hydrocarbon-gas-liquids/uses-of-hydrocarbon-gas-liquids.php">EIA description of cracker feeds</a> supports ethane and naphtha as inputs to olefins. The wider gas and derivatives sections represent an integrated site. Existing modular routes stay available.</p>"""]
    def bays(core):
        base = '../../../../../art_source/industrial_cores/large/oil_bays/'
        page.append('<p><a href="oil-bays/index.html">Compare the revised attachments on G1 and G2</a> · <a href="oil-bays/index.html#audit">Material audit through PR #51</a></p>')
        photo = base+core+('_g1-installed.png' if core=='petrochemical_plant' else '_g1-bays.png')
        all_bays = base+core+'_g1-installed.png'
        page.append(f'<a href="{all_bays}"><img style="width:100%;height:auto" loading="lazy" src="{photo}" alt="Installed attachments"></a>')
        for key, name in OIL_BAYS.items():
            if (key in ('cracking_coking','distillation','fuel_finishing_recovery')) != (core=='petroleum_refinery'): continue
            jobs=[r for r in recipes.values() if r['production'].get('specialist')==key]
            page.append(f'<h3><a style="color:white" href="{base}{key}.png">{escape(name)}</a> · {len(jobs)} boosted recipes</h3>')
            page.append('<nav>'+''.join(f'<a href="#{r["id"]}">{escape(r["production"]["label"])} · {escape(r["name"].split(" · ")[0])}</a>' for r in jobs)+'</nav>')
    page.append(f'<p>The Petrochemical Plant and its bays each run two jobs. All four petrochemical attachments accept all {len(installed)} plant recipes. Matching jobs run at 1.5× on G1 and 3× on G2. Feed steam to the building running the job. Every plant recipe now has a specialist attachment.</p>')
    bays('petrochemical_plant')
    page.append('<p><a href="oil-bays/gas-treatment/index.html">Gas Treatment &amp; Purification · compare concepts and installed layout B</a> · <a href="oil-bays/synthesis-finishing/index.html">Synthesis &amp; Finishing · installed layout B</a></p>')
    for title, group in TRAINS.items():
        page.append(f'<h3>{title}</h3>')
        page.extend(row(installed['order_'+key],name) for key,name in group)
    page.append(f"""</section><section id="refinery"><h2><a href="refinery/pass.html">Petroleum Refinery</a> · {len(refinery)} core orders plus attachment exclusives</h2>
<p><a href="https://www.eia.gov/todayinenergy/detail.php?id=9130">Vacuum distillation</a> and <a href="https://www.eia.gov/TODAYinENERGY/detail.php?id=9150">heavy oil catalytic cracking</a> stay here. The latter produces some olefins alongside fuel gas and light oil. It uses a different feed from the petrochemical steam crackers.</p>""")
    bays('petroleum_refinery')
    loops=[r for r in recipes.values() if TRAY in r['hosts']]
    assert len(loops)==3 and all(r['hosts']==[TRAY] for r in loops)
    cuts=[r for r in refinery if r['production'].get('specialist')=='distillation'
          and any(t['good']=='crude_oil' for t in r['consumes'])]
    assert len(cuts)==5
    streams=('oil_waste','vacuum_residue','sour_water','polluted_exhaust')
    page.append('<h3 id="crude-waste">Refinery waste per 100 crude</h3><section>'
                '<table class="cuts"><thead><tr><th scope="col">Select a recipe</th>')
    for good in streams:
        page.append(f'<th scope="col"><img alt="" src="../../../../../assets/goods/{good}.png">{escape(names[good])}</th>')
    page.append('</tr></thead><tbody>')
    for r in cuts+loops:
        scale=100/next(t['qty'] for t in r['consumes'] if t['good']=='crude_oil')
        waste={t['good']:t['qty']*scale for t in r['produces']+r['emits']}
        page.append(f'<tr><th scope="row"><a href="#{r["id"]}">{escape(r["production"]["label"])}</a></th>'
                    + ''.join(f'<td>{waste[good]:g}</td>' for good in streams)+'</tr>')
    page.append('</tbody></table></section><p>Oil waste, vacuum residue and sour water can be recovered. '
                'Polluted exhaust goes into the air. The recipes below show amounts per batch.</p>')
    page.append('<h3 id="fractionating-tray">Advanced Fractionating Tray · G1 only · TL5</h3>'
                '<p>Fit to either Petroleum Refinery grade. Each tray runs one of these three loops at a time, '
                'with no other jobs or specialist multiplier. Changing targets resets progress. '
                'On either refinery grade, one hour at base speed turns 100 crude into 96 of the target fraction and 2 of each other fraction. The tray draws 300 kW (0.3 MWh per batch). '
                'The heavy loop releases less exhaust and oil waste. The light loop produces the most sour water.</p>'
                '<p>Recover more products from the extra waste streams. Send the 12 Vacuum Residue to '
                '<a href="#order_visbreaking">Visbreaking</a> or delayed coking. Recover heavy oil from '
                'Oil Waste at Waste Treatment G2. Strip Sour Water for sulphur and ammonia. '
                'These quantities are provisional. <a href="oil-bays/advanced-fractionating-tray/index.html#model">Compare the rotary tray with the mockup and both refinery grades</a>. <a href="oil-bays/advanced-fractionating-tray/index.html#installed">Installed tray</a> · <a href="oil-bays/petroleum-g2/index.html">G2 attachment concepts</a></p>')
    page.extend(row(r,r['name']) for r in loops)
    page.append('<h3>Additional jobs in Cracking &amp; Coking</h3><p>The attachment adds hydrocracking, visbreaking, delayed coking, calcination and needle coke production to this site. Catalytic cracking also runs on the bare refinery.</p>')
    page.extend(row(r,r['name']) for r in recipes.values() if 'cracking_coking' in r['hosts'] and r not in refinery)
    page.append('<h3>Also available on the bare refinery</h3>')
    page.extend(row(r,r['name']) for r in refinery if r['production'].get('specialist'))
    page.append('<h2 id="refinery-plan">Petroleum Refinery · installed attachments</h2>')
    for key in ('distillation','fuel_finishing_recovery'):
        folder=key.replace('_','-')
        page.append(f'<p id="proposal-{folder}"><a href="oil-bays/{folder}/index.html">{escape(OIL_BAYS[key])} · compare the designs</a> · <a href="oil-bays/{folder}/brief.md">Design brief</a></p>')
    page.append('<p id="coking-options">The kiln still makes <a href="#order_coke_3_34784e2d57d1">needle coke</a> from aromatics. '
                'The coker adds a faster route with the same inputs. '
                '<a href="#order_visbreaking">Visbreaking</a> turns vacuum residue into liquid fractions. Quantities are provisional.</p>')
    chemical = [r for r in recipes.values() if 'chemical_plant_g1' in r['hosts']]
    assert len(chemical) == 41 and chemical == [r for r in recipes.values() if 'chemical_plant_g2' in r['hosts']]
    page.append(f"""</section><section id="chemical"><h2><a href="chemical/pass.html">Chemical Plant</a> · {len(chemical)} installed orders</h2>
<p>Choose the plant directly for any of these orders. Fifteen recipes have an integrated version that uses the equipment inside this building. The original modular lines remain available.</p>""")
    proposals = {
        'Catalyst Preparation': 'Mixing vessels, filter presses and a rotary kiln leading to pellet screens. Covers nine catalyst families, including all three iron routes.',
        'Salts & Alkalis': 'Brine tanks, cell banks, crystallisers and a filter press. Covers lithium salts, alkalis and the red mud recovery route.',
        'Reaction & Recovery': 'Glazed reactor hall, three outdoor vessels, an absorber and two levels of condensers. Covers acids, industrial reagents and two closed solvent routes.',
        'Blending & Formulation': 'A liquid line blends cleaners and paint. A separate dry line granulates three Chemical G2 fertilisers and coats Advanced G3 fertiliser. Organic G1 stays at the Mixer.',
    }
    groups = {title: [] for title in proposals}
    for r in chemical:
        title, = matches('chemical_plant',r,recipes[r['production'].get('derived_from',r['id'])])
        groups[title].append(r)
    assert [len(rows) for rows in groups.values()] == [11,8,11,11]
    for key in ('blending_formulation','catalyst_preparation','salts_alkalis','reaction_recovery'):
        assert chemical == [r for r in recipes.values() if key in r['hosts']]
    page.append('<h3 id="chemical-plan">Chemical Plant attachments</h3>'
                '<p>Blending &amp; Formulation, Catalyst Preparation, Salts &amp; Alkalis and Reaction &amp; Recovery unlock at TL4. Each fits any of the four bays. '
                'Each adds two parallel jobs, bringing a fully fitted plant to ten. '
                'All four run all 41 orders. Each runs its specialist orders 50% faster. '
                'Reaction &amp; Recovery specialises in five acid, four reagent and two solvent recovery orders.</p>')
    page.append('<nav class="specialties"><button type="button" aria-pressed="true">All 41</button>')
    for title, rows in groups.items():
        page.append(f'<button type="button" aria-pressed="false">{escape(title)} · {len(rows)}</button>')
    page.append('</nav>')
    for title, rows in groups.items():
        page.append(f'<section><h3>{escape(title)} · {len(rows)} · Installed</h3><p>{escape(proposals[title])}</p>')
        if title=='Reaction & Recovery':
            art='../../../../../art_source/industrial_cores/large/chemical/reaction-recovery/'
            page.append('<p><b>Blender model</b> · '
                        f'<a href="{art}Overview.png">Standalone</a> · '
                        f'<a href="{art}Hall.png">Barrel vault and hall</a> · '
                        f'<a href="{art}Bridge.png">Four lines to the stepped tower</a> · '
                        f'<a href="{art}Routes.png">Trace the reactor pipes with the roof off</a> · '
                        f'<a href="{art}Tanks.png">Outdoor tanks</a> · '
                        f'<a href="{art}Rear.png">Rear</a> · '
                        f'<a href="{art}Lines.png">Pipe layout</a> · '
                        f'<a href="{art}Coupling.png">Five flanges</a> · '
                        f'<a href="{art}Attached-G1.png">Chemical Plant G1</a> · '
                        f'<a href="{art}Attached-G2.png">Chemical Plant G2</a> · '
                        f'<a href="{art}reaction_recovery.blend">Blender file</a></p>')
            live='../../../../../art_source/industrial_cores/large/oil_bays/'
            page.append('<p><b>Installed in Godot</b> · '
                        f'<a href="{live}chemical_plant_g1-reaction.png">G1 with neighbours</a> · '
                        f'<a href="{live}chemical_plant_g2-reaction.png">G2 with neighbours</a> · '
                        f'<a href="{live}chemical_plant_g2-installed.png">All four attachments</a> · '
                        f'<a href="{art}chemical_plant_g1-mounted.png">G1 bay</a> · '
                        f'<a href="{art}chemical_plant_g2-mounted.png">G2 bay</a> · '
                        f'<a href="{art}chemical_plant_g1-glass.png">Glazing</a> · '
                        '<a href="chemical/reaction-recovery/model-review.md">Model checks</a></p>')
            page.append('<p>TL4 · <a href="chemical/reaction-recovery/b2.png"><b>B2 · Barrel vault and three outdoor tanks</b></a> · '
                        '<a href="chemical/reaction-recovery/a.png">A · Open tower terrace</a> · '
                        '<a href="chemical/reaction-recovery/b.png">B · Selected hall</a> · '
                        '<a href="chemical/reaction-recovery/b-roofs.png">Three roof options</a> · '
                        '<a href="chemical/reaction-recovery/brief.md">Brief</a> · '
                        '<a href="chemical/reaction-recovery/concept-review.md">Comparison</a></p>')
        if title=='Salts & Alkalis':
            live='../../../../../art_source/industrial_cores/large/oil_bays/'
            page.append('<p><b>Installed in Godot</b> · '
                        f'<a href="{live}chemical_plant_g1-salts.png">Chemical Plant G1</a> · '
                        f'<a href="{live}chemical_plant_g2-salts.png">Chemical Plant G2</a> · '
                        f'<a href="{live}chemical_plant_g1-salts-inlet.png">Red mud inlet</a> · '
                        f'<a href="{live}chemical_plant_g1-salts-feed.png">Powder feed</a> · '
                        f'<a href="{live}chemical_plant_g2-installed.png">All four installed attachments</a></p>')
            art='../../../../../art_source/industrial_cores/large/chemical/salts-alkalis/'
            page.append('<p><b>Blender model</b> · '
                        f'<a href="{art}Overview.png">Standalone</a> · '
                        f'<a href="{art}Attached-G1.png">Chemical Plant G1</a> · '
                        f'<a href="{art}Attached-G2.png">Chemical Plant G2</a> · '
                        f'<a href="{art}Mounted.png">Bay detail</a> · '
                        f'<a href="{art}Feed.png">Powder chute</a> · '
                        f'<a href="{art}Mixer.mp4">Watch the mixer</a> · '
                        f'<a href="{art}Lines.png">Pipe layout</a> · '
                        f'<a href="{art}Coupling.png">Five flanges</a> · '
                        f'<a href="{art}Interface.png">Canopy cutaway</a> · '
                        '<a href="chemical/salts-alkalis/model-review.md">Model checks</a></p>')
            page.append('<p>TL4 · <a href="chemical/salts-alkalis/a2.png"><b>A2 · 12 m mixer and powder chute</b></a> · '
                        '<a href="chemical/salts-alkalis/a.png">Original A · Crystalliser terrace</a> · '
                        '<a href="chemical/salts-alkalis/b.png">B · Clarifier and cell hall</a> · '
                        '<a href="chemical/salts-alkalis/brief.md">Brief</a> · '
                        '<a href="chemical/salts-alkalis/concept-review.md">Comparison</a></p>')
        if title=='Catalyst Preparation':
            live='../../../../../art_source/industrial_cores/large/oil_bays/'
            page.append('<p><b>Installed in Godot</b> · '
                        f'<a href="{live}chemical_plant_g1-catalyst.png">Chemical Plant G1</a> · '
                        f'<a href="{live}chemical_plant_g2-catalyst.png">Chemical Plant G2</a> · '
                        f'<a href="{live}chemical_plant_g2-catalyst-yard.png">Storage detail</a> · '
                        f'<a href="{live}chemical_plant_g1-installed.png">All four installed attachments</a></p>')
            art='../../../../../art_source/industrial_cores/large/chemical/catalyst-preparation/'
            page.append('<p><b>Blender model</b> · '
                        f'<a href="{art}Overview.png">Standalone</a> · '
                        f'<a href="{art}Attached-G1.png">Chemical Plant G1</a> · '
                        f'<a href="{art}Attached-G2.png">Chemical Plant G2</a> · '
                        f'<a href="{art}Mounted.png">Bay detail</a> · '
                        f'<a href="{art}Storage.png">Ground-level ISO tanks</a> · '
                        f'<a href="{art}Banks.png">Two five-level catalyst racks</a> · '
                        f'<a href="{art}Coupling.png">Five flanges</a> · '
                        f'<a href="{art}Interface.png">Under the canopy</a> · '
                        '<a href="chemical/catalyst-preparation/model-review.md">Model checks</a></p>')
            page.append('<p>TL4 · <a href="chemical/catalyst-preparation/a2.png"><b>A2 · Horizontal kiln and mixed catalyst storage</b></a> · '
                        '<a href="chemical/catalyst-preparation/a.png">Original A</a> · '
                        '<a href="chemical/catalyst-preparation/b.png">B · Process tower</a> · '
                        '<a href="chemical/catalyst-preparation/brief.md">Brief</a> · '
                        '<a href="chemical/catalyst-preparation/concept-review.md">Comparison</a></p>')
        if title=='Blending & Formulation':
            live='../../../../../art_source/industrial_cores/large/oil_bays/'
            page.append('<p><b>Installed in Godot</b> · '
                        f'<a href="{live}chemical_plant_g1-blending.png">Chemical Plant G1</a> · '
                        f'<a href="{live}chemical_plant_g2-blending.png">Chemical Plant G2</a> · '
                        f'<a href="{live}chemical_plant_g2-pumps.png">Service detail</a></p>')
            art='../../../../../art_source/industrial_cores/large/chemical/blending-formulation/'
            page.append('<p><b>Blender review</b> · '
                        f'<a href="{art}Overview.png">Standalone</a> · '
                        f'<a href="{art}Attached-G1.png">Chemical Plant G1</a> · '
                        f'<a href="{art}Attached-G2.png">Chemical Plant G2</a> · '
                        f'<a href="{art}Mounted.png">Bay detail</a> · '
                        f'<a href="{art}Coupling.png">Five service connections</a> · '
                        f'<a href="{art}Granulation.png">Hoppers and pan</a> · '
                        f'<a href="{art}Services.png">Dosing vessels</a> · '
                        '<a href="chemical/blending-formulation/review/after.png">Trace five services</a> · '
                        f'<a href="{art}Filling.png">Filling station</a> · '
                        f'<a href="{art}Buffers.png">Rear tank feeds</a> · '
                        f'<a href="{art}Metering.png">Premix pumps</a> · '
                        f'<a href="{art}Filtration.png">Filtration</a> · '
                        f'<a href="{art}Drum.mp4">Drum and pan cycle</a></p>')
            page.append('<p>TL4 revision · <a href="chemical/blending-formulation/a2.png">A2 · Diagonal drum and three elevated silos</a> · '
                        'Originals · <a href="chemical/blending-formulation/a.png">A · Rotary drum</a> · '
                        '<a href="chemical/blending-formulation/b.png">B · Dosing tower and pan</a></p>')
        for r in rows:
            page.append(row(r,r['name']))
        page.append('</section>')
    page.append("""<script>
    const buttons = document.querySelectorAll('.specialties button');
    const groups = document.querySelectorAll('#chemical > section');
    buttons.forEach((btn,i)=>btn.onclick=()=>{
        buttons.forEach(other=>other.setAttribute('aria-pressed',String(other===btn)));
        groups.forEach((group,j)=>group.hidden=i!==0 && j!==i-1);
    });
    </script>""")
    page.append("""</section><section id="fertiliser"><h2>Fertiliser · modular production</h2>
    <p>Farms supply Agricultural Waste. Mature some of it at Waste Treatment and keep the rest for the Mixer. Composting spoiled food also supplies Dirt.</p>
    <h3>1 · Make Compost at Waste Treatment G1 or G2</h3>""")
    for r in recipes.values():
        if r['product_family']=='compost':
            page.append(row(r,r['production']['label']))
    page.append("""<h3>2 · Blend Organic Fertiliser G1 in a Mixer</h3>
    <p>Both Mixer grades can run either blend on their own. For a faster batch, connect a hot water pipe to the orange inlet and select the warm blend. Each batch yields one unit. Adding one unit of hot water halves the mixing time.</p>""")
    for variant in ('dry','hot'):
        r=recipes['order_organic_fertiliser_'+variant]
        minutes=r['duration']/60
        page.append(row(r,f"{r['production']['label']} · G1 {minutes:g} min / G2 {minutes/2:g} min"))
    page.append('<h3>Chemical G2 and Advanced G3 · Mixer → Granulator</h3><p>Both Chemical Plant grades also run these four recipes internally. The <a href="#chemical-plan">Blending &amp; Formulation</a> attachment speeds them up by 50%.</p>')
    for r in recipes.values():
        if r['product_family']=='fertiliser' and 'granulator_g1' in r['hosts']:
            page.append(row(r,r['name']))
    for site, key, name, count in [('polymer_works','polymer','Polymer Works',18),
                                   ('metal_refinery','metals','Metal Refinery',47),
                                   ('manufacturing_core','manufacturing','Manufacturing Core',142)]:
        selected=[r for r in recipes.values() if site+'_g1' in r['hosts']]
        assert len(selected)==count and selected==[r for r in recipes.values() if site+'_g2' in r['hosts']]
        summary='47 core recipes and 94 attachment recipes' if key=='metals' else f'{count} installed orders'
        page.append(f'</section><section id="{key}"><h2><a href="{key}/pass.html">{name}</a> · {summary}</h2>')
        if key=='polymer':
            page.append('<p>Both core grades can run every order below. The three rubber recipes also run on presses. '
                        'G1 (Salvaged) comes from wrecks or reclaiming two tyres at either Waste Treatment Plant.</p>'
                        '<p><a href="polymer/recovery/a.png">A · Twin columns</a> · '
                        '<a href="polymer/recovery/b.png">B · Condenser gallery</a></p>'
                        '<p><a href="../../../../../art_source/industrial_cores/large/polymer/recovery/Plastics.png">Installed B · plastics racks</a> · '
                        'Solvent Recovery &amp; Purification adds two jobs. All five solvent and five thermoset recipes run 50% faster here, including both chlorinated routes. '
                        'Rubber runs at core speed. Solvent G2 also retains its separate Synthesis &amp; Finishing bonus at the Petrochemical Plant.</p>')
            page.append('<p><a href="../../../../../art_source/industrial_cores/large/polymer/extrusion-granulation/Overview.png">Extrusion &amp; Granulation</a> adds two jobs. All five thermoplastic recipes run 50% faster here. Other orders run at core speed.</p>')
            page.append('<p><a href="../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g1-rubber.png">Rubber &amp; Curing</a> adds two jobs. The three rubber routes run 50% faster here. The lift feeds a conveyor above the five service pipes. <a href="../../../../../art_source/industrial_cores/large/polymer/rubber-curing/Rubber-Working.mp4">Watch the lift cycle in Godot</a></p>')
            page.append('<p><a href="../../../../../art_source/industrial_cores/large/oil_bays/polymer_works_g2-recovery.png">Heat Recovery</a> '
                        'takes one bay and cuts electricity and process heat use by 25% across the plant. '
                        'It leaves room for up to eight simultaneous jobs. Each order below takes one hour at base speed. '
                        'Faster lines spend the same amount per batch and draw more per hour.</p>'
                        '<input type="checkbox" id="savings"> <label for="savings">Apply Heat Recovery to all 18 orders</label>')
            assert sum(r['production'].get('polymer_specialist')=='rubber_curing' for r in selected)==3
            assert all({'solvent_recovery','extrusion_granulation','rubber_curing'} <= set(r['hosts']) for r in selected)
            assert sum(r['production'].get('polymer_specialist')=='extrusion_granulation' for r in selected)==5
            assert sum(r['production'].get('polymer_specialist')=='solvent_recovery' for r in selected)==10
            for family, heading in [('solvent','Solvents'),('thermoset_plastic','Thermosets'),
                                    ('thermoplastic','Thermoplastics'),('rubber','Rubber')]:
                group=[r for r in selected if r['product_family']==family]
                page.append(f'<h3>{heading} · {len(group)} recipes</h3>')
                for r in group:
                    source = recipes[r['production'].get('derived_from',r['id'])]
                    proposals = [label for label in matches(site,r,source) if not label.endswith('(installed)')]
                    title = r['name'] + (' — proposed · ' + ' or '.join(proposals) if proposals else '')
                    page.append(row(r, title, polymer=True))
            page.append('<h3 id="toxic-waste">Toxic Waste · Water Treatment Facility G2</h3>'
                        '<p>Both chlorinated solvent routes, parts degreasing, wet gold concentration and gold refining '
                        'produce Toxic Waste. Filter it before discharge. Send wastewater through ordinary treatment. '
                        'Red mud, sour water and oil waste keep their own routes. Toxic Waste temporarily shares the Toxic Sludge icon.</p>')
            page.append(row(recipes['order_filter_toxic_waste'], 'Filter toxic waste'))
            continue
        if key=='metals':
            page.append('<p>The metal orders list their standard inputs. For melts that import heat, the G2 Smelting and Alloying bays substitute a single electric arc charge of 700–800 kW. Direct hot-metal transfers keep their existing requirements. Primary aluminium costs 800 kW including cell heat.</p>')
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
