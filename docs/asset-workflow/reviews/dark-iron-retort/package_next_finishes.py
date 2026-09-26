from pathlib import Path
import json,hashlib,html,shutil,re
R=next(p for p in Path(__file__).resolve().parents if (p/'worktree').is_dir());W=R/'worktree';D=R/'review/dark-iron-retort';P=W/'.asset-image/dark-iron-retort/preview-material-final';B=W/'.asset-image/dark-iron-retort/accepted-builds'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=read(P/'preview-report.json');assert report['passed']
labels=[('copper_retort','G1 · copper retort','TL2 · hammered copper and darker iron'),('brick_retort','G2 · brick retort','TL2 · fireclay, masonry and darker iron'),('alloy_retort','G3 · electric alloy retort','TL5 · satin vessel, dark alloy and clean green enamel'),('machine_tool_g1','Machining G1 · iron reference','TL2 · same shared iron on the conveyor'),('piston_chamber','G1 · straight transmission','TL2 · shared darker iron'),('shaft_corner','G1 · corner','TL2 · shared darker iron'),('shaft_tee','G1 · tee','TL2 · shared darker iron'),('shaft_cross','G1 · cross','TL2 · shared darker iron'),('steam_engine','G1 · mill engine','TL2 · shared darker iron'),('steam_turbine','G2 · steam turbine','TL3 · clean enamel and dark castings'),('supercritical_turbine','G3 · supercritical steam','TL5 · clean enamel, alloy and satin steel'),('supercritical_co2_turbine','G3 · radial sCO₂','TL5 · authoritative sCO₂ design')]
rows=[]
for aid,title,subtitle in labels:
 route='retort' if aid=='copper_retort' else 'shafts' if aid in ['piston_chamber','shaft_corner','shaft_tee','shaft_cross'] else 'machine_tool_g1' if aid=='machine_tool_g1' else aid
 S=B/route;m=read(S/f'{aid}_metrics.json');manifest=read(S/'source-manifest.json')
 for f,h in manifest['sources'].items():assert sha(W/f)==h,f
 captures=P/'captures';runtime=report['runtime'];cid='retort' if aid=='copper_retort' else aid
 if aid=='machine_tool_g1':
  captures=W/'.asset-image/dark-iron-retort/preview-machine-material-final/captures';runtime=read(captures/'runtime.json')
 for view in ['sw','ne','strategy']:shutil.copy2(captures/f'{cid}-{view}.png',D/f'{aid}-game-{view}.png')
 baseline=W/f'art_source/retort/{aid}_metrics.json' if 'retort' in aid else W/'.asset-image/finishes/builds/g1-02/machine_tool_g1_metrics.json' if aid=='machine_tool_g1' else W/f'.asset-image/power-finishes/builds/{route.removesuffix("-02")}-01/{aid}_metrics.json'
 old=read(baseline)
 previous_triangles={l:old[l]['triangles'] for l in ['near','medium','far']}
 rows.append({'id':aid,'route':route,'title':title,'subtitle':subtitle,'triangles':{l:m[l]['triangles'] for l in ['near','medium','far']},'previous_triangles':previous_triangles,'surfaces':{l:m[l]['surfaces'] for l in ['near','medium','far']},'runtime':runtime[cid],'source_provenance':manifest,'style_warnings':m.get('style',{}).get('problems',[]),'coverage_warnings':read(S/'build-report.json').get('coverage_problems',[]),'artifacts':{str(S/f):sha(S/f) for f in [aid+'.glb',aid+'.blend',aid+'_metrics.json']}})
checks=sum(int(re.search(r'(\d+) checks',v['summary']).group(1)) for v in report['tests'].values())
md=f'''# Dark iron, authoritative radial sCO₂ and retort materials

Owner request 26 September 2026: darker iron; select radial sCO₂ and delete axial; refresh the next building family, retort.

## Material decisions

ForgedIron is now linear RGB (0.035, 0.042, 0.045), roughness 0.72, metallic 0.70. The shared colour map was regenerated deterministically. Machining G1, steam G1, transmission G1 and retorts G1/G2 use the same finish with weathering retention 0.70. TL2 moving assemblies no longer receive WorkingSteel simply because they move. UV/weathering edits remain restricted to changed surfaces. Approved machining G2–G4 variants are unaffected; machining G1 has a new staged darker variant beside its preserved approved original.

Retort G1 retains hammered copper, copper seams, oxide, brick and soot; G2 retains brick, refractory and combustion surfaces. Their iron now matches machining G1. G3 uses satin steel on the water-cooled vessel and services, dark alloy structure and clean chemistry-green enamel. Copper busbars, graphite, glow, insulation and connector markings remain untouched. Material surface counts remain bounded. The subsequent owner-requested curve correction smooths cylindrical walls and increases tessellation where needed; exact old/new triangle counts are recorded below.

G3 steam insulation and concrete are now separate roles: FineConcrete on Base_slab, Deck_column and Turbine_deck; fine off-white InsulationLagging on the white hot pipe/casing covers. Instrument faces retain their original material. This adds two surfaces within the existing eight-surface budget. The former common refractory texture is no longer used for both lagging and the concrete structure.

## Canonical sCO₂ source

`tools/candidates/turbines.json` and `tools/blender/turbine_builder.py::supercritical_co2_turbine` are authoritative. The registry and module context retain radial only. The axial candidate, its builder/helper block, active backlog entry and local staged GLB/Blender/render copies have been removed. Historical review records and Git history remain for traceability, not as an active alternative. The radial choice does not replace the separate supercritical steam design and does not install new game mechanics. G3 steam and radial are TL5; the previous page's TL4 captions were incorrect and are corrected here.

## Validation

The complete steam/retort preview passes {checks:,} checks, including material round trips, model/port contracts, retort integration, shaft network and ladder tests. All eleven models in this preview have measured positive draw deltas. Machining G1 has its own final passing candidate and legibility preview. Earlier combined or partial ladder runs incorrectly demanded unstaged machining grades; final previews separate the single-grade reference from complete steam and retort ladders. Python suite: 31 tests passed. Blender mixed-surface/UV/weathering/family eligibility guards pass. Curved-shape regression checks smooth walls, flat caps, disconnected panel seams and unchanged UVs, including a GLB export/reimport normal check.

Material exports and renders are staged for visual approval; no game installation. Legacy report-only style and engineering warnings remain, including accent/port-fitting issues. Passing checks do not establish animation clearance. See provenance.json and preview-report.json for exact warnings and measured costs. Build source and artifact hashes are recorded. Self-review by the primary assistant; no child agents or image API calls. Assistant token counters unavailable, recorded as null.

## Curved shapes and budgets

`tools/blender/curved_shapes.py` supplies split normals and radius/LOD-based tessellation (target chord error 6 mm near, 25 mm medium, 80 mm far; existing higher detail retained). Shared cylinders no longer force flat shading. Hex nuts/bolts remain faceted. Pipes, annuli, revolved shells, steam domes, the half-round shaft guard and separate retort arc panels have smooth walls with hard caps/profile transitions. Coincident polygon corners share normals without welding UV seams or changing materials. This audit covers the twelve models in this review, not every asset in the repository. All GLBs remain polygon meshes; smooth normals and enough silhouette geometry produce the curved appearance.

Radial sCO2 near budget explicitly changes from 14,000 to 18,500: the old model already had 18,028 total triangles; the corrected model has 18,316 including fittings (+288). Other budgets and acceptance multipliers stay unchanged. Source geometry checks still run; no new claim of swept-motion validation.

## Presentation

One isometric row per ladder, common camera/scale within each row. Reverse, plan and actual-game views are available. Retort before/after uses installed assets as baseline; power before/after uses the previous material pass. Machining G1 is a separate shared-iron reference. Existing copper, masonry and soot can therefore appear intentionally more weathered than modern steel. The retort render uses chemistry tint; power uses red; machining uses orange.

| Asset | Near triangles, old → new | Near surfaces | Measured draw delta |
|---|---:|---:|---:|
'''
for x in rows:md+=f'| {x["title"]} | {x["previous_triangles"]["near"]:,} → {x["triangles"]["near"]:,} | {x["surfaces"]["near"]} | {x["runtime"]["visible_draw_call_delta"]} |\n'
(D/'README.md').write_text(md)
shutil.copy2('/private/tmp/curved-shapes-test-final.log',D/'curved-shapes-test.log')
for name in ['preview-report.json','candidates.json']:shutil.copy2(P/name,D/name)
shutil.copy2(P/'captures/runtime.json',D/'runtime.json')
shutil.copy2(R/'review/finish-guards.log',D/'finish-guards.log')
shutil.copy2(W/'.asset-image/dark-iron-retort/usage.jsonl',D/'usage.jsonl')
for name in ['ladder_test.log','power_finish_test.log','retort_finish_test.log']:shutil.copy2(P/name,D/name)
css='''*{box-sizing:border-box}body{margin:0;background:#17211e;color:#e8eee8;font:16px/1.5 system-ui}main{max-width:1800px;margin:auto;padding:28px}h1{margin:0}h2{margin-top:32px}p{max-width:1050px;color:#c3d0c7}a{color:#b6dbc4}nav,.controls{display:flex;gap:20px;flex-wrap:wrap;margin:20px 0}button,select{background:#2c4035;border:1px solid #587461;border-radius:6px;padding:9px;color:#fff;font:inherit}.row{display:grid;grid-template-columns:repeat(var(--n),minmax(250px,1fr));gap:12px;overflow:auto}figure{margin:0;background:#25332c;border:1px solid #425449;border-radius:8px;overflow:hidden}img{width:100%;display:block;aspect-ratio:4/3;object-fit:contain;background:#748479}figcaption{padding:14px}small{display:block;color:#b8c7bd}.note{padding:16px;border-left:4px solid #d5b675;background:#30392e;margin:22px 0}.reference{max-width:550px}summary{cursor:pointer;font-weight:600}'''
p='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Retort ladder & darker iron</title><style>'+css+'</style><main><h1>Retort ladder & darker iron</h1><p>Shared dark iron for early machinery. Copper and brick retain their character; the electric retort gains satin steel, dark alloy and clean painted surfaces.</p><nav><a href="README.md">Review notes</a><a href="provenance.json">Provenance & warnings</a><a href="preview-report.json">Game checks</a></nav><div class="controls"><label>View <select id="view"><option value="iso">Isometric</option><option value="ne">Reverse</option><option value="top">Plan</option><option value="game-sw">Actual game</option><option value="game-ne">Game reverse</option><option value="game-strategy">Strategy distance</option></select></label><button id="compare">Show previous materials</button><span id="state">New materials</span></div>'
for title,group in [('Retort · G1–G3',rows[:3]),('Machining G1 · shared iron reference',rows[3:4]),('Mechanical transmission · G1 forms',rows[4:8]),('Steam · G1–G3 and canonical radial sCO₂',rows[8:])]:
 p+=f'<h2>{title}</h2><div class="row {"reference" if len(group)==1 else ""}" style="--n:{len(group)}">'
 for x in group:
  aid=x['id'];base=f'../../worktree/.asset-image/dark-iron-retort/accepted-builds/{x["route"]}/{aid}'
  p+=f'<figure><a href="{aid}-iso.png"><img class="asset" data-id="{aid}" data-before="{str((D/("old-"+aid+"-iso.png")).exists()).lower()}" src="{aid}-iso.png" alt="{html.escape(x["title"])}"></a><figcaption><b>{x["title"]}</b><small>{x["subtitle"]}</small><small>{x["triangles"]["near"]:,} triangles · {x["surfaces"]["near"]} surfaces</small><a href="{base}.blend">Blender</a> · <a href="{base}.glb">GLB</a></figcaption></figure>'
 p+='</div>'
p+=f'<div class="note"><b>Radial sCO₂ is authoritative; axial has been removed.</b> Material variants are staged for review. {checks:,} game checks pass; curved shapes and their measured triangle increases are documented. Transmission G2/G3 remain brief-only.</div><details><summary>Legacy style warnings and review limits</summary><p>Original report-only warnings remain; this material pass does not repair geometry or certify animation clearance. The machining reference remains the new finish when comparing previous materials.</p>'
for x in rows:
 warnings=x['style_warnings']+x['coverage_warnings']
 if warnings:p+=f'<h3>{x["title"]}</h3><ul>'+''.join('<li>'+html.escape(str(t))+'</li>' for t in warnings)+'</ul>'
p+='</details>'
p+='''<script>let previous=false;const view=document.getElementById('view');function show(){document.querySelectorAll('.asset').forEach(im=>{const before=previous&&im.dataset.before==='true';const src=(before?'old-':'')+im.dataset.id+'-'+(previous?'iso':view.value)+'.png';im.src=src;im.parentElement.href=src;});document.getElementById('state').textContent=previous?'Previous materials · machining reference remains new':'New materials';document.getElementById('compare').textContent=previous?'Show new materials':'Show previous materials';view.disabled=previous;}view.addEventListener('change',show);document.getElementById('compare').addEventListener('click',()=>{previous=!previous;show();});</script></main></html>'''
(D/'index.html').write_text(p)
prov={'status':'staged material variants; radial sCO2 source selected by owner','rows':rows,'tests_passed':True,'preview_attempts':{'preview-01':'material checks pass; ladder scope incorrectly included incomplete machining ladder','preview-02':'material-only steam/retort ladders pass','preview-final':'curved steam/retort pass; machining prefix rejected installed later rung','preview-material-final':'final steam/retort ladders pass','preview-machine-material-final':'single-grade machining reference passes'},'agent_usage':{'builder':'primary assistant','reviewer':'same assistant','child_agents':0,'image_api_calls':0,'input_tokens':None,'output_tokens':None},'files':{str(f):sha(f) for f in D.iterdir() if f.is_file() and f.name!='provenance.json'}}
(D/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
T=W/'docs/asset-workflow/reviews/dark-iron-retort';T.mkdir(exist_ok=True)
for name in ['README.md','provenance.json','preview-report.json','runtime.json','removed-axial-artifacts.json','finish-guards.log','usage.jsonl','ladder_test.log','power_finish_test.log','retort_finish_test.log','curved-shapes-test.log']:shutil.copy2(D/name,T/name)
for name in ['package_next_finishes.py','render_next_finishes.py']:shutil.copy2(R/'review'/name,T/name)
(R/'review/power-finish-ladders/index.html').write_text('<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=../dark-iron-retort/"><a href="../dark-iron-retort/">Latest review: darker iron, canonical radial sCO₂ and retorts</a>')
print(D/'index.html')
