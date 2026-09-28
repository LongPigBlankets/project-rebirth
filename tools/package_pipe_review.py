#!/usr/bin/env python3
"""Package the pipe material and routing review. No generated concepts or network requests."""
import argparse
import hashlib
import html
import json
import re
import shutil
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--build',default='build-v15');a=p.parse_args()
OUT=ROOT.parent/'review/water-system/pipes-g1';BUILD=OUT/a.build
DOC=ROOT/'docs/asset-workflow/reviews/pipe-g1';DOC.mkdir(parents=True,exist_ok=True)
manifest=json.loads((BUILD/'manifest.json').read_text());contract=manifest['contract']
audit=json.loads((OUT/'geometry-audit.json').read_text());assert not audit['failures']
log=Path('/tmp/pipe-visual-test.log').read_text()
match=re.search(r'PIPE_VISUAL_TEST: (\d+) checks, 0 failures',log);assert match
for name in ('pipe-capture','pipe-blender-render','pipe-geometry-audit','pipe-g1-build'):
    text=Path('/tmp',name+'.log').read_text()
    assert 'SCRIPT ERROR' not in text and 'Traceback' not in text and 'Shader compilation failed' not in text,name
    shutil.copy2(Path('/tmp',name+'.log'),OUT/(name+'.log'))
shutil.copy2('/tmp/pipe-visual-test.log',OUT/'pipe-visual-test.log')
metrics=json.loads((OUT/'capture-metrics.json').read_text())
assert len(metrics)==75
checks=audit['checks']+int(match[1])
scenarios=[
 ('grade_g1_clay_lead','G1 · clay with lead lining','Brown clay outside, continuous lead lining inside. Woven contents cloth wraps around the shell with a compact gathered knot and short tucked ends; no painted identifier.'),
 ('grade_g2_copper','G2 · copper','Copper pipe with a brazed socket. A visual module alternative; production-good grades are separate.'),
 ('clear_span_5m','5 m clear-span crossing','5 m clear width between foundations, 4.5 m clear headroom below the trusses. End towers only; pipe centreline stays at 5 m.'),
 ('underground_network','Underground network','Simplified grey tubes with a restrained grey halo. Contents bands do not emit light. Water and oxygen remain at different depths.'),
 ('underground_gas_detail','Underground gas detail','Paired oxygen bands remain separate from the grey emissive material and halo.'),
 ('joint_tl2','G2 copper · TL1–2 joint','Copper body with rough iron backing flanges and collars. Bolted mating faces remain separate.'),
 ('joint_tl3','G3 · TL3 joint','A narrow regular weld and machined neck refine the same connection envelope.'),
 ('joint_tl5','G4+ · TL4–5 joint','Chamfered satin flanges and three evenly spaced black ribs on each section between flanges. Regular welds, gasket lands and finer fasteners.'),
 ('review_branching_network','Branching network','One feed branches into two independent outlet runs, matching the mechanical-transmission layout.'),
 ('review_upward_feed','Feed upward','A continuous curved riser reaches the 5 m tier, with two lateral clamps and grounded support frames.'),
 ('review_isolated_crossing','Cross without connecting','Water passes below oxygen. The pipe walls remain 17 cm apart; the two routes do not share a junction.'),
 ('review_connector_bank','Six independent connections','Three columns at 60 cm pitch; centreline rows at 0.65 m and 1.25 m. Gas above, liquids below.'),
 ('valve','Isolation valve','A reachable handwheel, bored body and bolt circles outside the valve housing. Static open-state geometry.'),
 ('endcap','Closed end','A blind plate closes the unused connection.'),
 ('adapter_upper','Upper-row offset','An exact 20 cm rise between the 1.05 m port tier and the 1.25 m connector-bank row.'),
]
for h in range(1,6):scenarios.append((f'review_pillars_{h}',f'{h} m supported run',f'Pipe centreline {h} m above the ground. Height comparisons use the same camera scale.'))
pieces=[('review_straight_200','Straight'),('review_corner','90° corner'),('review_tee','Tee / split'),('review_cross','Connected cross')]
for key,title in pieces:scenarios.append((key,title,'Open connection mouths are shown for inspection. Neighbouring pieces mate at the flange face.'))
for key,title in [('review_upward_feed','Upward feed'),('review_connector_bank','Connector bank'),('review_tee','Tee')]:
    scenarios.append((key+'-reverse',title+' · reverse','Reverse view for checking hidden connections and support clearance.'))
grades=''.join(f'<button class="piece" data-scene="{key}"><img src="{key}.png" alt="{title}"><span>{title}</span></button>' for key,title in [('grade_g1_clay_lead','G1 · clay with lead lining'),('joint_tl2','G2 · copper / iron flanges'),('grade_g2_copper','G2 · copper')])
joints=''.join(f'<button class="piece" data-scene="joint_tl{tl}"><img src="joint_tl{tl}.png" alt="{title}"><span>{title}</span></button>' for tl,title in [(2,'TL1–2 · copper / iron'),(3,'TL3 · machined'),(5,'TL4–5 · precision')])
options=''.join(f'<option value="{k}">{html.escape(t)}</option>' for k,t,_ in scenarios)
cards=''.join(f'<button class="piece" data-scene="{k}"><img src="{k}.png" alt="{t}"><span>{t}</span></button>' for k,t in pieces)
heights=''.join(f'<button class="piece" data-scene="review_pillars_{h}"><img src="review_pillars_{h}.png" alt="Pipes at {h} metres"><span>{h} m</span></button>' for h in range(1,6))
fluid_options=''.join(f'<option value="{k}">{html.escape(v["name"])} · {v["phase"]}</option>' for k,v in contract['indicators'].items())
legend=''.join(f'<button class="fluid" data-fluid="{k}"><i style="background:#{v["color"]}"></i><span>{html.escape(v["name"])}</span><small>{v["phase"]}</small></button>' for k,v in contract['indicators'].items())
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Pipe materials and routing</title>
<style>
:root{color-scheme:dark;font:16px/1.55 system-ui,sans-serif;color:#e7e7dd;background:#17221f}*{box-sizing:border-box}body{margin:0}main{max-width:1460px;margin:auto;padding:36px}a{color:#b0dccc}header{display:flex;justify-content:space-between;gap:24px;align-items:end;margin-bottom:30px}.eyebrow{font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:#acc4b4}h1{font-size:clamp(32px,4vw,58px);line-height:1.08;margin:10px 0 16px;font-weight:550;letter-spacing:-.03em}h2{font-size:23px;font-weight:520;margin:0 0 12px}p{max-width:860px;color:#bdc9bf;margin:8px 0}.tag{display:inline-block;border:1px solid #486255;border-radius:30px;padding:6px 14px;font-size:13px;white-space:nowrap}.section{margin:32px 0}.row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.joints{grid-template-columns:repeat(3,1fr)}.heights{grid-template-columns:repeat(5,1fr)}button,select{font:inherit;color:inherit;background:#263a31;border:1px solid #496152;border-radius:8px;padding:9px 13px;cursor:pointer}button:hover,button:focus-visible,select:focus-visible{outline:2px solid #b2d9c2;outline-offset:2px}.piece{padding:0;overflow:hidden;text-align:left;background:#28392f}.piece img{display:block;width:100%;aspect-ratio:1.4;object-fit:cover}.piece span{display:block;padding:10px 14px;font-size:15px}.stage{background:#28362f;border:1px solid #41594b;border-radius:12px;overflow:hidden}.toolbar{padding:18px 22px;display:flex;justify-content:space-between;gap:12px;align-items:center}.toolbar h2{margin:0}.hero-image{width:100%;height:min(69vh,720px);object-fit:contain;background:#4b524c;display:block}.caption{padding:12px 22px 20px}.content-section{display:grid;grid-template-columns:1fr 1.2fr;gap:26px;align-items:center;background:#23332b;padding:24px;border-radius:12px}.content-section img{width:100%;display:block;border-radius:8px}.legend{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:18px}.fluid{display:flex;gap:10px;align-items:center;text-align:left;font-size:13px}.fluid i{width:18px;height:18px;border:1px solid #a6b5a4;border-radius:50%;flex-shrink:0}.fluid small{margin-left:auto;color:#a7baa9}details{margin:24px 0;padding:20px;border:1px solid #405747;border-radius:10px}summary{cursor:pointer}.links{display:flex;flex-wrap:wrap;gap:18px;margin-top:15px}footer{padding:24px 0;color:#a8b8ab;font-size:13px}label{display:block;margin:18px 0 6px}select{max-width:100%}@media(max-width:850px){main{padding:20px}.row{gap:6px}.piece span{padding:8px;font-size:12px}.content-section{grid-template-columns:1fr}.legend{grid-template-columns:repeat(2,1fr)}header{display:block}.toolbar{align-items:start;flex-direction:column}.heights{min-width:700px}.scroll{overflow-x:auto}.hero-image{height:55vh}}
</style><main><header><div><div class="eyebrow">Project Rebirth / infrastructure study</div><h1>Pipe materials &amp; joints</h1><p>Brown clay with lead lining at G1; copper with iron fittings at G2; machined alloys above. The complete routing kit shown here is G2 copper, with reusable higher-tech joint studies.</p></div><span class="tag">Geometry review · revised grades</span></header>
<section class="section"><h2>Early material grades</h2><p>G1 has a brown clay exterior, a lead-lined bore and socket joints. Contents are identified by tied cloth, not paint. G2 uses copper bodies with iron flanges and supports. These module visuals are distinct from the Piping production-good grades.</p><div class="row joints">@GRADES@</div></section><section class="section"><h2>G2 copper · the four connections</h2><div class="row">@CARDS@</div></section>
<section class="stage" id="stage"><div class="toolbar"><h2 id="scene-title">Branching network</h2><select id="scenario" aria-label="Review scenario">@OPTIONS@</select></div><a id="full-image" href="review_branching_network.png"><img class="hero-image" id="hero" src="review_branching_network.png" alt="Branching pipe network"></a><p class="caption" id="scene-caption">One feed branches into two independent outlet runs, matching the mechanical-transmission layout.</p></section>
<section class="section"><h2>Supported height tiers</h2><p>1–5 m measured to the pipe centreline. Flanges extend 14.5 cm above it; supports stay below the bore.</p><div class="scroll"><div class="row heights">@HEIGHTS@</div></div></section>
<section class="section"><h2>Vehicle crossing · 5 m clear width</h2><p>End towers carry shallow overhead trusses. There are no middle pillars. The 5 m pipe centreline leaves 4.5 m headroom; vehicle envelopes must fit beneath that.</p><button class="piece" data-scene="clear_span_5m"><img src="clear_span_5m.png" alt="Five metre clear span" style="max-height:620px;object-fit:contain"><span>Inspect the clear-span crossing</span></button></section>
<section class="section"><h2>Joints across tech levels</h2><p>G2 uses copper bodies with rough iron fittings. G3 alloys use regular machined necks. G4+ adds a visible flange chamfer and exactly three black ribs per section, uniformly spaced along its length. Connection positions stay fixed. White outlines are removed. Each coloured ring and arrow is a single shape spanning the full top half of the pipe, beginning exactly at the side edges and pointing along the assigned flow direction.</p><div class="row joints">@JOINTS@</div></section>
<section class="section"><h2>Underground view</h2><p>Simplified grey tubes emit a restrained glow. Contents markers use separate non-emissive surfaces, with no grey halo over the paint. Buried placement and excavation remain part of game integration.</p><button class="piece" data-scene="underground_network"><img src="underground_network.png" alt="Underground pipes with coloured contents markers" style="max-height:620px;object-fit:contain"><span>Inspect underground pipes</span></button></section>
<section class="content-section"><div><div class="eyebrow">Contents identification</div><h2 id="fluid-title">Water</h2><p>G2+ painted contents markings are 50% larger: 27 cm liquid bands, or two 9 cm gas bands with a 9 cm gap. Their repeat spacing stays at 1 m. Liquids use one broad band; gases use a pair. Names in the legend keep similar colours identifiable.</p><label for="fluid-picker">Preview contents</label><select id="fluid-picker">@FLUID_OPTIONS@</select><p id="fluid-note">Liquid · single band</p></div><img id="fluid-image" src="contents-water.png" alt="Water contents bands"></section>
<details><summary>All 48 liquids and gases</summary><p>Colours identify contents; they do not approve a pipe material for chemical service.</p><div class="legend">@LEGEND@</div></details>
<details><summary>Review evidence and editable assets</summary><p>@CHECKS@ targeted checks passed, including exported fluid-path clearance probes and per-instance contents changes. Reviewed in Godot and Blender. These are candidate visuals; pipe placement and hydraulic delivery are not integrated yet.</p><div class="links"><a href="REVIEW.md">Review notes</a><a href="validation.json">Validation and provenance</a><a href="pipe-g1-assets.zip">GLB kit + editable Blender source</a><a href="@BUILD@/pipe_g1_sources.blend">Blender source</a><a href="blender/grade_g1_clay_lead-sw.png">Blender comparison</a></div></details><footer>G2 routing kit plus G1 and higher-grade material studies. Open mouths in the review expose the connection interface; the kit also includes a capped end.</footer></main>
<script>
const scenes=@SCENES@, fluids=@FLUIDS@;
const select=document.getElementById('scenario');
function scene(key){const s=scenes.find(s=>s[0]===key);select.value=key;document.getElementById('scene-title').textContent=s[1];document.getElementById('scene-caption').textContent=s[2];document.getElementById('hero').src=key+'.png';document.getElementById('hero').alt=s[1];document.getElementById('full-image').href=key+'.png'}
scene('grade_g1_clay_lead');select.onchange=()=>scene(select.value);document.querySelectorAll('[data-scene]').forEach(b=>b.onclick=()=>{scene(b.dataset.scene);document.getElementById('stage').scrollIntoView({behavior:'smooth',block:'start'})});
function fluid(key){const f=fluids[key];document.getElementById('fluid-picker').value=key;document.getElementById('fluid-title').textContent=f.name;document.getElementById('fluid-note').textContent=f.phase+' · '+f.pattern+' bands';const image=document.getElementById('fluid-image');image.src='contents-'+key+'.png';image.alt=f.name+' contents bands'}
document.getElementById('fluid-picker').onchange=e=>fluid(e.target.value);document.querySelectorAll('[data-fluid]').forEach(b=>b.onclick=()=>fluid(b.dataset.fluid));
</script></html>'''
for k,v in {'CARDS':cards,'JOINTS':joints,'GRADES':grades,'OPTIONS':options,'HEIGHTS':heights,'FLUID_OPTIONS':fluid_options,'LEGEND':legend,'CHECKS':f'{checks:,}','BUILD':a.build,'SCENES':json.dumps(scenarios),'FLUIDS':json.dumps(contract['indicators'])}.items():page=page.replace('@'+k+'@',v)
(OUT/'index.html').write_text(page)
notes=f'''# Pipe material ladder and G2 routing review

Status: candidate for owner review. The former G1 iron label was incorrect and is superseded: the routing kit is now G2 copper with iron fittings and supports. G1 remains a bounded lead-lined clay sample; its complete fitting kit is not yet built. Built directly following the owner's 2026-09-27 request, using the existing shared industrial finishes. No image API requests. Author self-review, not independent review.

## Delivered

- Straight, corner, tee, cross and the mechanical-transmission-style branching scenario; a separate unconnected crossing.
- 0.5 m, 1 m and 2 m straight components; risers terminating at each 1–5 m tier; five reusable support heights; a curved saddle, external riser ties, valve, end cap and exact 1.05→1.25 m offset.
- Continuous circular elbows; Boolean-unioned and bored tee/cross bodies. Flanges contain real openings. Pipe wall OD 180 mm, bore 148 mm, usual bend centreline radius 400 mm. These are provisional game dimensions.
- Individually spaced six-pipe connector bank. Its rack braces are on the outside faces, clear of the middle lower pipe.
- 48 data-driven contents indicators, including every current catalogue liquid and gas. Single liquid bands, paired gas bands. Gases/chemical colours are visual identifiers, not service-compatibility declarations; steam simulation remains deferred.
- Markings enlarged by 50%: 27 cm liquid bands; gas pairs use 9 cm stripes and a 9 cm gap. Repeat spacing remains 1 m.
- A 5 m clear-width crossing with end towers only. The truss underside is 4.5 m above ground; pipe centreline is 5 m. Overall width is 6 m. Vehicle clearance must be checked against these dimensions.
- G1 uneven brown clay shell (nominal 90–79 mm radius) with continuous lead lining (79–74 mm radius) and clay sockets for gravity drainage. Contents use 27 cm woven cloth wraps with tied compact knots and tucked ends, separate from the shell; no painted bands. Baked clay grain and cloth weave are embedded in the GLB. Runtime recolouring affects the cloth only; G2 copper bodies with iron backing flanges and supports, plus a brazed copper socket study. G3 machined necks and regular welds; G4+ / TL4–5 chamfered satin flanges, gasket lands and washers, and exactly three black ribs per section at quarter arc-length spacing. Higher-tech coupons establish reusable joint styles, not complete higher-grade ladders.
- Procedural underground tubes preserve route depth and use rounded bends. Grey surfaces emit light and have a subtle halo; separate contents surfaces do not emit, and halo geometry stops at each painted band.
- Shared forged iron, working steel, satin steel and fine-concrete helpers, with the explicit `pipes` family allowance. Colour changes affect the contents surface only.
- {len(manifest['assets'])} GLBs, three LODs per component, one editable Blender file with separate scenes, source/texture/artifact hashes, {len(metrics)} Godot captures and Blender comparisons.

## Grade authority

The owner clarified the module visual ladder on 2026-09-27. `docs/design/buildings-and-modules.md` now records it. The old black-iron G1 statement in the linear-asset roadmap is superseded. `docs/design/goods-recipes-catalogue.md` and `data/catalog/grades.json` separately define production-good Piping grades: G1 clay/lead, G2 steel/thermoplastic, G3 copper, G4 high-temperature alloy. Recipe grades are unchanged. Do not infer a module grade or fluid compatibility from those input-good numbers.

## Validation and repairs

{audit['checks']:,} checks probe the **exported** near-LOD fluid paths, fitting envelopes, rotations, tier ground contact and LOD counts. {int(match[1])} Godot checks cover catalogue indicator completeness, phase patterns, all-LOD assignment, independent instances and invalid-content rejection. All pass.

Fixed a real lower-bank pipe/brace collision by relocating bracing outside the bundle. Enlarged the valve flange and bolt circle to clear its larger housing. Added lateral clamps to the 5 m riser. Limited axial subdivisions to band boundaries. External weld detail increases mesh cost; per-asset LOD triangles are recorded in the build manifest. Actual scene surface/draw counts are in capture-metrics.json; these are isolated render measurements, not a whole-game FPS claim.

All height labels refer to the pipe centreline, so the standard flange envelope reaches height + 0.145 m. Ground runs use a 0.65 m centreline. The separated crossing has 0.17 m wall clearance; bank flanges have 0.31 m clearance horizontally and vertically. Colour alone cannot distinguish all 48 contents reliably, so the review names every fluid and the visual contract retains its goods ID.

Surface and underground contents rings have a triangular point on top in the authored flow direction. Review routes have assigned flow; live reversal and no-flow states remain hydraulic integration work. G1 cloth uses the same pointed silhouette.

## Remaining integration work

Game placement, underground excavation/reveal controls, finite source withdrawal, pump head and losses, sharing flow between branches, storage, fluid compatibility and save/load remain separate work. These visuals do not deliver water uphill. The valve is a static open-state representation; it does not claim an actuated gate or a working animation. Exact adapters to smaller individual liquid/gas port diameters remain necessary before connecting those buildings; the built upper-row offset preserves height, not a different bore standard. No replacement is promoted into the live catalogue.

The audit is not all-pairs collision proof or structural certification. Visual reviews include both directions for the tee, riser and bank. Curves, support contacts, bores, flange mating and handwheel access were inspected. Intended overlaps include welded flange collars and structural joints; pipes remain clear inside.

## Review images

| G1 clay with lead lining | G2 copper |
| --- | --- |
| ![Lead-lined clay](grade_g1_clay_lead.png) | ![Copper](grade_g2_copper.png) |


| Straight | Corner | Tee | Cross |
| --- | --- | --- | --- |
| ![Straight](review_straight_200.png) | ![Corner](review_corner.png) | ![Tee](review_tee.png) | ![Cross](review_cross.png) |

| 1 m | 2 m | 3 m | 4 m | 5 m |
| --- | --- | --- | --- | --- |
| ![1 m](review_pillars_1.png) | ![2 m](review_pillars_2.png) | ![3 m](review_pillars_3.png) | ![4 m](review_pillars_4.png) | ![5 m](review_pillars_5.png) |

![Upward feed](review_upward_feed.png)

![5 m clear span](clear_span_5m.png)

| TL1–2 | TL3 | TL4–5 |
| --- | --- | --- |
| ![Rough weld](joint_tl2.png) | ![Machined](joint_tl3.png) | ![Precision](joint_tl5.png) |

![Underground network](underground_network.png)

## Reproduce

Run Blender with `--background --factory-startup --python-exit-code 1 --python tools/blender/pipe_builder.py -- --output NEW_DIRECTORY`. Run `tests/pipes/audit_geometry.py` with Blender and `--build DIRECTORY`. Godot uses `tests/pipes/pipe_visual_test.gd` and `tests/pipes/pipe_visual_capture.gd`; both accept `-- --build=BUILD_FOLDER` under this review directory. Then run `python3 tools/package_pipe_review.py --build BUILD_FOLDER`.
'''
(OUT/'REVIEW.md').write_text(notes)
# Repository note links to the served review rather than embedding nonexistent local images.
(DOC/'REVIEW.md').write_text(notes.split('## Review images')[0]+'## Review package\n\n[Interactive review](http://127.0.0.1:8734/pipes-g1/) includes the isometric rows, contents selector, raw GLBs and editable Blender source.\n')
shutil.copy2(ROOT/'data/catalog/pipe_visuals.json',OUT/'pipe_visuals.json')
sources=[ROOT/p for p in ['tools/blender/pipe_builder.py','tools/blender/pipe_shapes.py','tools/blender/industrial_finishes.py','scripts/pipes/pipe_visual.gd','scripts/pipes/underground_pipe.gd','shaders/underground_pipe_halo.gdshader','shaders/pipe_contents.gdshader','shaders/pipe_cloth_contents.gdshader','data/catalog/style_tokens.json','data/catalog/pipe_visuals.json','docs/design/buildings-and-modules.md','docs/design/goods-recipes-catalogue.md','data/catalog/grades.json','tests/pipes/pipe_visual_test.gd','tests/pipes/pipe_visual_capture.gd','tests/pipes/audit_geometry.py','tools/package_pipe_review.py']]
textures=[ROOT/'assets/materials/industrial'/f'{role}_{suffix}.png' for role in ['ForgedIron','WorkingSteel','SatinSteel','FineConcrete'] for suffix in ['color','roughness','normal']]
textures += sorted((ROOT/'assets/materials/pipes').glob('*.png'))
hashes=lambda paths:{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
receipt={'status':'candidate for owner review','build':a.build,'geometry_checks':audit['checks'],'visual_checks':int(match[1]),'total_checks':checks,'capture_metrics':metrics,'builder':'primary assistant','reviewer':'same assistant; self-review','child_agents':0,'token_usage':None,'token_usage_note':'Per-asset token accounting unavailable; no estimate invented','paid_image_requests':0,'tools':{'Blender':'5.2.0 LTS fbe6228777e7','Godot':'4.6.2 Compatibility'},'repairs':['Export/test harness corrections during initial build','Rack bracing moved outside fluid bundle','Valve bolt circle enlarged beyond body','Tall riser tied to support frame','Axial mesh divisions limited to band boundaries','Markings enlarged 50 percent','Clear-span opening ray-tested in exported geometry','Underground halo excluded from contents surfaces','Corrected module material grades against owner clarification','Exported flange chamfer and six quarter-spaced ribs verified'],'sources':hashes(sources),'textures':hashes(textures),'renders':{str(f.relative_to(OUT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(OUT.glob('*.png'))+sorted((OUT/'blender').glob('*.png'))},'artifacts':manifest['artifacts'],'limits':['Candidate visuals only; no hydraulic integration','No independent reviewer','No whole-game performance benchmark','No all-pairs collision proof']}
for path in [OUT/'validation.json',DOC/'validation.json']:path.write_text(json.dumps(receipt,indent=2)+'\n')
with zipfile.ZipFile(OUT/'pipe-g1-assets.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for file in BUILD.iterdir():
        if file.suffix in ['.glb','.blend','.json']:archive.write(file,file.name)
    for file in sources+textures:archive.write(file,'source/'+str(file.relative_to(ROOT)))
    archive.write(OUT/'validation.json','validation.json')
    archive.write(OUT/'REVIEW.md','REVIEW.md')
print(OUT/'index.html')
