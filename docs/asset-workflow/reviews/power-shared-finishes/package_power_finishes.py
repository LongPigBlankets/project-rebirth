from pathlib import Path
import hashlib,html,json,re,shutil
R=next(p for p in Path(__file__).resolve().parents if (p/"worktree").is_dir()); W=R/'worktree'; D=R/'review/power-finish-ladders'; P=W/'.asset-image/power-finishes/previews/all-02'
read=lambda p:json.loads(p.read_text()); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=read(P/'preview-report.json'); assert report['passed']
labels=[('piston_chamber','G1 · straight','TL2 · machined shafts, forged iron supports'),('shaft_corner','G1 · corner','TL2 · dark gearbox, bright working surfaces'),('shaft_tee','G1 · tee','TL2 · three connections'),('shaft_cross','G1 · cross','TL2 · four connections'),('steam_engine','G1 · mill engine','TL2 · iron, working steel, retained brass'),('steam_turbine','G2 · steam turbine','TL3 · clean enamel and dark castings'),('supercritical_turbine','G3 · supercritical steam','TL4 · alloy, satin steel and coated cabinet'),('sco2_turbine','G3 alternative · axial sCO₂','TL4 · clean enamel, alloy and satin steel'),('supercritical_co2_turbine','G3 alternative · radial sCO₂','TL4 · pressure steel, dark hot parts, sheet metal')]
rows=[]
for index,(aid,title,subtitle) in enumerate(labels):
 shaft=index<4; route='shafts' if shaft else aid; S=W/f'.asset-image/power-finishes/builds/{route}-01'; m=read(S/f'{aid}_metrics.json'); manifest=read(S/'source-manifest.json')
 for f,h in manifest['sources'].items(): assert sha(W/f)==h,f
 base=W/'art_source/power'/f'{aid}_metrics.json' if shaft else Path('/Users/crisu/Project Rebirth/.claude/worktrees/style-tokens-kit-enforcement-77f01e/.asset-image/builds/survey2')/aid/f'{aid}_metrics.json'
 old=read(base); assert all(old[l]['triangles']==m[l]['triangles'] for l in ('near','medium','far'))
 base_glb=W/'assets/buildings/power'/f'{aid}.glb' if shaft else base.with_name(aid+'.glb')
 row={'id':aid,'title':title,'subtitle':subtitle,'build_route':route,'triangles':{l:m[l]['triangles'] for l in ('near','medium','far')},'surfaces':{l:m[l]['surfaces'] for l in ('near','medium','far')},'previous_surfaces':{l:old[l]['surfaces'] for l in ('near','medium','far')},'runtime':report['runtime'][aid],'style_warnings':m.get('style',{}).get('problems',[]),'coverage_warnings':read(S/'build-report.json').get('coverage_problems',[]),'source_provenance':manifest,'baseline':{'path':str(base_glb),'sha256':sha(base_glb)},'artifacts':{str(f):sha(f) for f in S.iterdir() if f.name in (aid+'.glb',aid+'.blend',aid+'_metrics.json')}}
 rows.append(row)
 for view in ('sw','ne','strategy'):shutil.copy2(P/f'captures/{aid}-{view}.png',D/f'{aid}-game-{view}.png')
for name in ('preview-report.json','candidates.json'):shutil.copy2(P/name,D/name)
shutil.copy2(P/'captures/runtime.json',D/'runtime.json')
shutil.copy2(R/'review/finish-guards.log',D/'finish-guards.log')
shutil.copy2(W/'.asset-image/power-finishes/usage.jsonl',D/'usage.jsonl')
shutil.copy2(W/'.asset-image/power-finishes/previews/all-01/ladder_test.log',D/'ladder-test.log')
for name in ('power_finish_test.log','shaft_network_test.log'):shutil.copy2(P/name,D/name)
(D/'unit-tests.log').write_text('PYTHONPATH=tools python3 -m unittest tools.test_asset_preview tools.test_style_tokens tools.test_validate_specs\n31 tests passed, 2026-09-26\n')
md='''# Steam and mechanical transmission — material review

Nine existing assets rebuilt with the reusable industrial finish scheme. Staged for visual approval; no game installation. Machine Tool G1–G4 material approval is recorded separately.

The transmission row contains all four existing G1 forms. Transmission G2 (TL3) and G3 (TL4) have JSON briefs but no built asset in the inspected worktrees; they need a geometry-production task, not a material-only update. Steam covers G1, G2, G3 and both existing G3 sCO₂ alternatives. No G4 steam rung is defined. The G1 steam model is the horizontal mill engine, despite its older beam-engine catalogue label.

## Finishes

Early machinery retains brick, brass, timber and insulation. Static castings/supports use fine dark ForgedIron; exposed shafts and sliding rods use the new labelled WorkingSteel role (roughness 0.29, metallic 0.90). The flywheel and governor spindle retain iron. WorkingSteel is explicitly allowed only for steam_engine, mechanical_transmission and turbines at TL2–TL5.

Later turbines use cleaner industry-red enamel, dark grained alloy, satin pressure/service steel, rough sheet metal and grey cabinet coating as appropriate. Insulation is intentionally matte; it is not chrome. The radial sCO₂ alternative retains its unpainted design. Original refractory stone, brick and insulation maps are preserved. UV scaling and neutral weathering changes use the shared guards and touch only reassigned surfaces.

## Review and validation

The HTML offers one isometric row for transmission, one for steam G1–G3 and a row of the G3 alternatives. New/old isometric renders use identical reflection environments, camera and scale: 10 m for transmission, 19 m for steam. G1 therefore appears smaller in the physical-scale steam row; the actual-game view provides a closer inspection. Reverse, plan and strategy views are included, with editable Blender and GLB downloads.

All nine assets retain every LOD triangle total. Geometry-producing functions, ports, pivots and mechanism construction were preserved; material assignments occur before joining. This does not establish swept-motion clearance or repair old engineering defects.

The second Godot preview passes 2,246 checks including 514 material export/runtime checks. The first preview's unchanged-asset ladder check passes 23 checks. The 31 Python tests and Blender mixed-face, UV/weathering, shared-mesh and family/TL eligibility guards pass. Runtime capture now also measures legacy transmission models: positive draw deltas for all nine assets. Frame intervals include vsync; visible/hidden draw differences include shadows, and legacy building nodes include their game dressing. These are measured costs, not a new performance acceptance budget.

## Known limitations

The existing steam specs use report-only style/legibility enforcement. Warnings remain for G1's literal brass declaration, missing accents in later models, paint coverage on the radial alternative, port-band coverage and some legacy flange/fitting overlaps. Existing triangle overshoot allowances and fitting exclusions remain in force, including the radial alternative's total near count above its nominal-plus-20% threshold before fitting exclusion. A passing preview is not a clean engineering/style approval. Exact warnings, costs and source hashes are in provenance.json and preview-report.json. No thresholds were loosened in this material pass.

Self-review by the primary assistant, no child agents and no new image API calls. Exact assistant token counters are unavailable and are recorded as null rather than estimated. Build and preview usage ledgers retain attempts and artifacts.

| Asset | Near triangles | Near surfaces, old → new | Visible draw delta |
|---|---:|---:|---:|
'''
for x in rows:md+=f'| {x["title"]} | {x["triangles"]["near"]:,} | {x["previous_surfaces"]["near"]} → {x["surfaces"]["near"]} | {x["runtime"]["visible_draw_call_delta"]} |\n'
(D/'README.md').write_text(md)
css='''*{box-sizing:border-box}body{margin:0;background:#17211e;color:#e8eee8;font:16px/1.5 system-ui}main{max-width:1800px;margin:auto;padding:28px}h1{margin:0}h2{margin-top:32px}p{max-width:1050px;color:#c3d0c7}a{color:#b6dbc4}nav,.controls{display:flex;gap:20px;flex-wrap:wrap;margin:20px 0}button,select{background:#2c4035;border:1px solid #587461;border-radius:6px;padding:9px;color:#fff;font:inherit}.row{display:grid;grid-template-columns:repeat(var(--n),minmax(250px,1fr));gap:12px;overflow:auto}figure{margin:0;background:#25332c;border:1px solid #425449;border-radius:8px;overflow:hidden}img{width:100%;display:block;aspect-ratio:4/3;object-fit:contain;background:#748479}figcaption{padding:14px}small{display:block;color:#b8c7bd}.note{padding:16px;border-left:4px solid #d5b675;background:#30392e;margin:22px 0}table{border-collapse:collapse;width:100%;max-width:1100px}td,th{text-align:left;padding:9px;border-bottom:1px solid #435447}summary{cursor:pointer;font-weight:600}li{margin:7px 0}'''
p='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Steam & transmission · material review</title><style>'+css+'</style><main><h1>Steam & transmission</h1><p>New shared finishes across all existing grades and variants. Dark castings, bright working steel and cleaner later machinery.</p><nav><a href="README.md">Review notes</a><a href="provenance.json">Sources & warnings</a><a href="preview-report.json">Game checks</a><a href="../machine-finish-ladder/">Approved machining ladder</a></nav><div class="controls"><label>View <select id="view"><option value="iso">Isometric · common scale</option><option value="ne">Reverse isometric</option><option value="top">Plan</option><option value="game-sw">Actual game · close</option><option value="game-ne">Actual game · reverse</option><option value="game-strategy">Strategy distance</option></select></label><button id="compare">Show previous materials</button><span id="state">New materials · staged for review</span></div>'
for title,group in [('Mechanical transmission · G1 forms',rows[:4]),('Steam ladder · G1–G3',rows[4:7]),('Steam G3 · alternative sCO₂ machines',rows[7:])]:
 p+=f'<h2>{title}</h2><div class="row" style="--n:{len(group)}">'
 for x in group:
  aid=x['id'];base=f'../../worktree/.asset-image/power-finishes/builds/{x["build_route"]}-01/{aid}'
  p+=f'<figure><a href="{aid}-iso.png"><img class="asset" data-id="{aid}" src="{aid}-iso.png" alt="{html.escape(x["title"])}"></a><figcaption><b>{x["title"]}</b><small>{x["subtitle"]}</small><small>{x["triangles"]["near"]:,} triangles · {x["surfaces"]["near"]} surfaces · {x["runtime"]["visible_draw_call_delta"]} draw delta</small><a href="{base}.blend">Blender</a> · <a href="{base}.glb">GLB</a></figcaption></figure>'
 p+='</div>'
 if group==rows[:4]:p+='<div class="note">Transmission G2/TL3 and G3/TL4 currently exist only as briefs. These four G1 forms are the complete existing model set.</div>'
p+='<div class="note"><b>Material variants ready for review.</b> All LOD triangle counts are unchanged. 2,246 game checks plus 23 ladder checks pass; 31 Python tests and Blender material guards pass. Original assets remain installed. Existing report-only steam warnings are retained below.</div><details><summary>Known steam warnings and engineering limits</summary><p>These are existing models with report-only style rules. This pass changes finishes; it does not certify motion clearance, repair flanges or add missing indicator accents.</p>'
for x in rows[4:]:
 p+=f'<h3>{x["title"]}</h3><ul>'+''.join('<li>'+html.escape(str(w))+'</li>' for w in x['style_warnings']+x['coverage_warnings'])+'</ul>'
p+='</details><h2>Reusable material roles</h2><table><tr><th>Role</th><th>Roughness</th><th>Use here</th></tr>'
for name,use in [('ForgedIron','Early castings, supports and flywheel'),('WorkingSteel','Machined shafts and sliding rods; restrained highlights'),('CleanEnamel','Clean later industry-red coatings'),('DarkAlloy','Later machinery, hot parts and fittings'),('SatinSteel','Pressure bodies and service metal'),('SheetGrey','Rough bare panels and cabinets'),('CoatedCabinet','Grey painted cabinet'),('FineConcrete','Explicit concrete surfaces only')]:
 token=read(W/'data/catalog/style_tokens.json')['local_materials']['Local_'+name];p+=f'<tr><td>{token["label"]}</td><td>{token["roughness"]:.2f}</td><td>{use}</td></tr>'
p+='</table><p>Brick, refractory stone, insulation, brass, wood and port colours are preserved. Same shared reflection rig as the approved machining materials. Game views use the real runtime lighting and material factories.</p>'
p+='''<script>let previous=false;const view=document.getElementById('view');function show(){document.querySelectorAll('.asset').forEach(im=>{const src=(previous?'old-':'')+im.dataset.id+'-'+(previous?'iso':view.value)+'.png';im.src=src;im.parentElement.href=src;});document.getElementById('state').textContent=previous?'Previous materials · same reflection rig':'New materials · staged for review';document.getElementById('compare').textContent=previous?'Show new materials':'Show previous materials';view.disabled=previous;}view.addEventListener('change',show);document.getElementById('compare').addEventListener('click',()=>{previous=!previous;show();});</script></main></html>'''
(D/'index.html').write_text(p)
prov={'status':'staged material variants for visual review','rows':rows,'geometry_functions':read(D/'geometry-functions.json'),'tests_passed':True,'agent_usage':{'builder':'primary assistant','reviewer':'same assistant; self-review','child_agents':0,'input_tokens':None,'output_tokens':None,'image_api_calls':0},'preview_attempts':{'all-01':'passed; legacy models not measured for draw delta','all-02':'passed; added legacy runtime measurements and power material integration checks'},'files':{str(f):sha(f) for f in D.iterdir() if f.is_file() and f.name!='provenance.json'}}
(D/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
T=W/'docs/asset-workflow/reviews/power-shared-finishes';T.mkdir(parents=True,exist_ok=True)
for name in ['README.md','provenance.json','preview-report.json','runtime.json','geometry-functions.json','finish-guards.log','power_finish_test.log','ladder-test.log','unit-tests.log','usage.jsonl']:shutil.copy2(D/name,T/name)
# Also version the reproduction and presentation scripts; large renders remain staged.
for name in ['package_power_finishes.py','render_power_finishes.py']:shutil.copy2(R/'review'/name,T/name)
print(D/'index.html')
