"""Verify and package the ventilation ladder's saved candidates and review captures."""
import json,hashlib,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent/'review/water-system/ventilation-ladder';DOC=ROOT/'docs/asset-workflow/reviews/ventilation-ladder'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=read(BASE/'selection.json')['assets'];runtime=read(BASE/'godot-v5/runtime-checks.json');assert not runtime['failures']
approved=(DOC/'APPROVAL.json').exists()
if approved:
 receipt=read(DOC/'APPROVAL.json')
 for r in rows:
  saved=next(x for x in receipt['assets'] if x['id']==r['id'])
  assert all(sha(Path(r[k]))==saved['artifacts'][ext] for k,ext in [('blend','.blend'),('glb','.glb')]),'Approval does not cover these artifacts'
status='owner-approved appearance; not installed' if approved else 'owner appearance review pending'
labels=['G1 · Salvaged ventilation · TL2','G2 · Electric fan set · TL4','G3 · Vacuum pump set · TL5']
desc=[
 'Material refresh of the approved hand-cranked blower: dark cast iron and working steel, with its original brick supports, wooden grip and optional engine bay.',
 'Separate centrifugal supply and extraction fans, direct-coupled motors, filtered intake with individual vane pivots, an open extraction hood, lagged stack and a service stair.',
 'Roots booster and liquid-ring backing-pump skid with separator, knockout pot and seal-water cooler. Separate supply and extraction fans retain the lower grades’ duties.']
records=[];sections=[];table=[]
for row,label,description in zip(rows,labels,desc):
 aid=row['id'];manifest=read(Path(row['manifest']))
 for ext,key in [('.glb','glb'),('.blend','blend')]:assert sha(Path(row[key]))==manifest['artifacts'][ext]
 builder_source=BASE/'source-v6/ventilation_ladder_builder.py' if row['grade']==1 else ROOT/'tools/blender/ventilation_ladder_builder.py'
 assert manifest['sources']['tools/blender/ventilation_ladder_builder.py']==sha(builder_source)
 images=[f'godot-v5/{aid}-{v}.png' for v in ['near','reverse','top','medium','far']]+[f'blender-v7/{aid}-{v}.png' for v in ['sw','ne','top']]
 for p in images:assert (BASE/p).is_file(),p
 links=' · '.join(f'<a href="{html.escape(p)}">{html.escape(p.split("/")[-1].replace(aid+"-", ""))}</a>' for p in images[1:5])
 links+=' · '+ ' · '.join(f'<a href="{Path(row[key]).relative_to(BASE)}">{key.upper()}</a>' for key in ['blend','glb'])
 sections.append(f'<section><h2>{label}</h2><p>{description}</p><a href="{images[0]}"><img src="{images[0]}" alt="{label}"></a><p>{links} · <a href="blender-v7/{aid}-sw.png">Blender cross-check</a></p></section>')
 table.append('| '+label+' | '+' | '.join(f'{manifest["metrics"][lod]["triangles"]:,} / {manifest["metrics"][lod]["surfaces"]}' for lod in ['near','medium','far'])+' |')
 records.append({**row,'manifest_sha256':sha(Path(row['manifest'])),'artifacts':manifest['artifacts'],'metrics':manifest['metrics'],'build_checks':len(manifest['checks']),'builder_source':str(builder_source),'builder_sha256':sha(builder_source),'capture_hashes':{p:sha(BASE/p) for p in images}})
report={'status':status,'assets':records,'runtime':runtime,'style_token_unit_tests':7,'scope':'Visual assets and source contracts; no live installation or new airflow/vacuum gameplay. G1 source geometry preserved; G2/G3 newly authored.','reviewer':'Primary author; not independent','usage':{'builder':'primary assistant','child_agents':[],'image_api_calls':0,'tokens':None,'tokens_note':'Exact per-asset assistant usage unavailable'},'sources':{p:sha(ROOT/p) for p in ['tools/blender/ventilation_ladder_builder.py','tests/ventilation_ladder_review.gd','tools/package_ventilation_review.py','docs/asset-workflow/reviews/ventilation-ladder/BRIEF.md']}}
for p in [BASE/'manifest.json',DOC/'manifest.json']:p.write_text(json.dumps(report,indent=2)+'\n')
md=f'''# Ventilation G1–G3 review

Status: {status}. [Open gallery](http://127.0.0.1:8734/ventilation-ladder/). Editable Blender and portable GLB pairs saved in build-v6 (unchanged G1) and build-v7 (raised G2/G3 caps), with all earlier attempts retained. No live asset/catalog installation.

{chr(10).join('- **'+label+'**: '+d for label,d in zip(labels,desc))}

All three retain the 6×6 m footprint and the original west air (1.05 m) and north exhaust (3.2 m) port positions. Source JSON is preserved in source-briefs.json. BRIEF.md records the stale burner-docking claim and layout adjustments. Metallurgy-blue remains the brief’s current category colour; later industry-specific tinting can use the same paintable finish.

G2/G3 rain caps are raised by 0.30 m, with 0.40 m clearance above the chimney lips and extended stays meeting their sloping undersides. Their revised height envelopes are 7.1 m and 7.9 m.

## Review and checks

{runtime['checks']} Godot checks passed, zero failures: all nine LOD imports, marker rotation and positions, G1 marker/drive-pivot parity with its installed baseline, bounds, opacity, shared maps, exact exported triangles, surface caps and decreasing LOD geometry. Seven shared style-token unit tests passed. Blender guards preserve G1 vertices, faces, transforms, and untouched-surface UV/weathering; exact G1 triangle totals and its nine-surface budget remain unchanged.

Targeted triangle-intersection checks cover the new stair treads/stringers/rails against the air delivery duct, G3 upper supports against its lower motor, the separator against suction/discharge ducts, and the booster frame against its interstage spool. These are bounded engineering checks, not proof of every possible contact or a swept-motion certification. Source inspection and isometric/reverse/top renders supplement them.

Corrections during author review: intake louvres now stay on their casing rather than rotating around the world origin; the stair rises over the fixed air outlet; upper pump-drive supports pass beside the lower motor; the booster bed has an opening for the interstage pipe; G3's extraction discharge runs in front of and around the separator; the cooler isolation valve sits on the actual return pipe. Hidden bores in internal piping were removed to meet the declared geometry budget; external port mouths and the stack top remain open. The owner-requested cap lift expands only the G2/G3 height envelopes; geometry and surface budgets remain unchanged.

| Grade | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
{chr(10).join(table)}

G1 totals include the optional engine (default review hides it; a separate engine view is provided). G2's 8 individually articulated inlet vanes account for 8 additional surfaces at each LOD. New G2/G3 authoring ceilings are 40k/23k/13k triangles and 24 surfaces, declared before building; these are review ceilings, not an FPS guarantee or production approval. No dynamic lights were added. Textures are reused from the shared library and packed into review files; installation must use the project's texture deduplication path.

G1 retains the existing crank, pinion and coupling pivots/controller contract. New fan/pump/vanes/damper groups are separated for later animation integration. The new grades do not yet implement game speed control, recipe effects, vacuum production or blocked-state smoke. Vanes need radial hinge axes and linked actuation; they must not simply rotate together around the fan shaft. The G3 sealed internal pump geometry is a readable external depiction, not a cutaway simulation.

Review performed by the builder, not an independent reviewer. Final Blender and Godot captures include iso, reverse and top; Godot adds medium/far and a common-scale grade row. No fresh concept-image generation; source and packed-texture hashes, Blender/Godot versions and exact artifact hashes are recorded. Exact assistant tokens were unavailable; no child agents or image API calls.

Engineering references and interpretation: Greenheck's [direct-drive fan arrangements](https://content.greenheck.com/public/DAMProd/Original/10002/IPFPerformance_catalog.pdf) inform the separate motor/coupling layout. Leybold's [Roots blower documentation](https://www.leybold.com/en-us/products/vacuum-pumps/roots-blowers) supports the need for a backing pump. These references inform the visual layout, not a certified performance specification.

## Reproduction

Run background Blender with tools/blender/ventilation_ladder_builder.py -- --kind ventilation_gN --output NEW_DIR --project REPO. Update selection.json with all three outputs. Run tests/ventilation_ladder_review.gd through the Godot render shim; use tools/blender/review_render.py with --finish-environment --industry metallurgy for Blender captures. Then run tools/package_ventilation_review.py.
'''
for p in [DOC/'REVIEW.md',BASE/'REVIEW.md']:p.write_text(md)
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Ventilation G1–G3</title><style>body{max-width:1500px;margin:auto;padding:24px;background:#172129;color:#eff3f6;font:16px/1.5 system-ui}a{color:#9ad7ff}img{width:100%;display:block;border-radius:8px}section{margin:24px 0;padding:20px;background:#26333c;border-radius:12px}h1,h2{line-height:1.2}</style><h1>Ventilation G1–G3</h1><p>Shared finishes · 6×6 m upgrade footprint · fixed air and exhaust connections · candidates for review</p><h2>G1 → G2 → G3, common scale</h2><a href="godot-v5/ventilation-ladder.png"><img src="godot-v5/ventilation-ladder.png" alt="All ventilation grades"></a>'''+''.join(sections)+f'''<section><h2>G1 material comparison</h2><p>Before left, refreshed right; same geometry and lighting.</p><img src="godot-v5/ventilation_g1-comparison.png"><p><a href="godot-v5/ventilation_g1-engine.png">G1 with optional engine</a></p></section><p>{runtime['checks']} Godot checks passed. No new gameplay or installation yet. Named moving groups are prepared, with new-grade animation integration still pending.</p><p><a href="REVIEW.md">Review and measured costs</a> · <a href="manifest.json">Artifact ledger</a></p></html>'''
if approved:page=page.replace('candidates for review','owner-approved appearance · staged for installation')
(BASE/'index.html').write_text(page)
(DOC/'staged-materials.json').write_text(json.dumps({'status':'owner-approved' if approved else 'awaiting approval','assets':{('rudimentary_ventilation' if r['grade']==1 else r['id']):{'glb':r['glb'],'blend':r['blend'],'review':'docs/asset-workflow/reviews/ventilation-ladder/manifest.json'} for r in rows}},indent=2)+'\n')
print(BASE/'index.html')
