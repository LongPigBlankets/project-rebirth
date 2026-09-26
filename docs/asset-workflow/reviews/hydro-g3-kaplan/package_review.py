from pathlib import Path
import json,shutil,hashlib,datetime
W=Path.cwd();D=W.parent/'review/hydro-g3-kaplan';A=W/'docs/asset-workflow/reviews/hydro-g3-kaplan'
B=W/'.asset-image/hydro-g3-kaplan/build-13';P=W/'.asset-image/hydro-g3-kaplan/preview-13'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
metrics=json.loads((B/'kaplan_turbine_metrics.json').read_text());preview=json.loads((P/'preview-report.json').read_text())
assert preview['passed']
for n in ('kaplan_turbine.glb','kaplan_turbine.blend','kaplan_turbine_metrics.json','kaplan_turbine_engineering.json','source-manifest.json'):shutil.copy2(B/n,D/n)
for n in ('source-manifest.json','kaplan_turbine_engineering.json'):shutil.copy2(B/n,A/n)
for n in ('preview-report.json','candidate_asset_test.log','asset_contract_test.log','port_heights_test.log','kaplan_motion_test.log','legibility_test.log'):
 shutil.copy2(P/n,D/n);shutil.copy2(P/n,A/n)
for n in ('containment.log','geometry.log'):shutil.copy2(D/n,A/n)
for v in ('sw','ne','strategy'):shutil.copy2(P/'captures'/('kaplan_turbine-'+v+'.png'),D/('game-'+v+'.png'))
shutil.copy2(W.parent/'review/hydro-assessment/dam_4x2-iso.png',D/'mountain-draft.png')
for n in ('BRIEF.md','source-manifest.json'):
 shutil.copy2(W/'docs/asset-workflow/drafts/mountain-dam'/n,D/('mountain-'+n))
for p in (W/'.asset-image/hydro-assessment/existing').iterdir():
 if p.name.startswith(('hsw_turbine','dam_4x2')):shutil.copy2(p,D/p.name)
for n in ('water-system.json','kaplan-g3.json'):shutil.copy2(W/'docs/asset-workflow/briefs/hydro'/n,D/n)
shutil.copy2(W/'docs/asset-workflow/briefs/hydro/README.md',D/'water-plan.md')
usage=[]
for build in sorted((W/'.asset-image/hydro-g3-kaplan').glob('build-*')):
 if (build/'usage.jsonl').exists():usage.extend((build/'usage.jsonl').read_text().splitlines())
for p in sorted((W/'.asset-image/hydro-g3-kaplan').glob('preview-*/usage.jsonl')):usage.extend(p.read_text().splitlines())
usage.append(json.dumps(dict(asset_id='kaplan_turbine',stage='builder_and_self_review',actor='primary assistant',input_tokens=None,output_tokens=None,child_agents=0,image_api_calls=0,note='Thirteen numbered build attempts: first Blender startup failed in sandbox; geometry checks found a coupling contact and containment defects; later iterations refined materials, flow handedness, site contract and exported curve normals; builds 12–13 restore the G1/G2 space contract and fit wet foundations. Counters unavailable, not estimated. Diagnostic Blender runs are additional to numbered builds. Self-review, not independent review.')))
(A/'usage.jsonl').write_text('\n'.join(usage)+'\n');shutil.copy2(A/'usage.jsonl',D/'usage.jsonl')
provenance=dict(asset_id='kaplan_turbine',build='build-13',status='candidate awaiting owner visual approval; not installed',reviewer='primary assistant (same as builder)',brief_sha256=sha(A/'BRIEF.md'),scoped_json_sha256=sha(W/'docs/asset-workflow/briefs/hydro/kaplan-g3.json'),water_plan_sha256=sha(W/'docs/asset-workflow/briefs/hydro/water-system.json'),source_manifest_sha256=sha(B/'source-manifest.json'),artifacts={n:sha(B/n) for n in ('kaplan_turbine.blend','kaplan_turbine.glb','kaplan_turbine_metrics.json')},tests={n:sha(W/'tests'/n) for n in ('blender_containment_test.py','blender_kaplan_geometry.py','kaplan_motion_test.gd')},captures={p.name:sha(p) for p in D.glob('*.png')},limits='Geometry and pose checks, not hydraulic simulation, CFD, structural assessment or a power guarantee. Cutaway GLB is inspection only.')
(A/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n');shutil.copy2(A/'provenance.json',D/'provenance.json')
r=preview['runtime']['kaplan_turbine'];count=sum(int(x['summary'].split(':')[1].strip().split()[0]) for x in preview['tests'].values())
rows='\n'.join('| %s | %s | %s |'%(lod,format(metrics[lod]['triangles'],','),metrics[lod]['surfaces']) for lod in ('near','medium','far'))
notes=f'''# Water Turbine G3 — Kaplan review

Owner scope: briefs and Kaplan G3 now; water simulation and dam placement next. Staging `{B.relative_to(W)}`. No production installation or new image generation. Self-review by the builder, no child agents.

## Ladder and site decisions

Hydro G1 remains the approved installed wheel. G2 is the prior candidate and needs a separate pipe-feed revision; its forebay does not comply with the new transport direction. Hydro G3 is now `kaplan_turbine`. The former Pelton `hsw_turbine` and arch `dam_4x2` are preserved in the separate single-grade Mountain Dam draft; existing IDs keep their geometry identity. Other arch widths are G1 studies, not additional grades. Legacy geometry has not been enlarged to an 80 m dam.

The new scoped water-system brief requires pipes as the only constructed transport; natural surface water must redirect around barriers, overflow and retain conserved volume. River dams select 1–5 m crest height, 1/2 m horizontal modules and matching pillar spacing. G1 timber, G2 brick/metal, G3 concrete/metal at TL3+. Proposed western river: >=10 m wide, 3-degree reach, rocky banks 2–5.5 m above local bed. No map or simulation implementation in this pass.

## Machinery and finishes

Horizontal four-blade Kaplan with pitched hydrofoil surfaces and blade-root trunnions inside an enclosed pressure casing, upstream guide vanes and a connected gate actuator. The hollow elbow turns flow south while the shaft passes through a bored gland to dry journals and the east coupling. The west inlet and south outlet are full-bore pipe connections. Both connector bores remain open through their semantic bands; no tiny service-pipe constriction or authored water surface.

The unchanged 3x3 river-bank footprint gives space for concrete foundations, curved cradles, access to the governor cabinet and a grounded maintenance gantry. Shared finishes separate burgundy clean enamel, dark alloy pipework, forged iron, satin steel, polished actuator rod, cabinet sheet and concrete. Only changed material faces receive UV/weathering adjustments. Casing and pipe bends use smooth curved meshes, including recomputed normals after the shaft-bore Boolean.

The 3x3 footprint, western wet strip and east shaft port match G1/G2 exactly, with a regression test against the installed G1 catalog. No neighbouring shaft or ground-tile relocation is required. New pipe prerequisites must still be validated before replacement; that runtime guard belongs to the next simulation phase.

The east output remains at 1.05 m. That is a connector elevation, not a required river level: a closed return pipe leads to the site's submerged outlet. Priming, net head, discharge and cavitation margin remain site/simulation requirements. The 3 m / 1.5 m3/s / 82% example gives 36.20 kW only as an illustrative calculation. It is not a fixed game rating or a validated efficiency curve.

## Verification

- {count:,} Godot checks passed: candidate ports/materials/LODs, shared contracts, port heights, actual saved-phase motion and legibility harness.
- {metrics['motion_check']['samples_checked']} sampled state/phase configurations passed the builder's motion contract; all LOD bounds, near-mesh surface intersection and component containment checked.
- Independent GLB geometry pass within the same self-review: 72 rotor phases and 144 short inlet/outlet clearance rays; packed textures verified.
- Seven Blender containment regression checks; 24 Python contract/spec/upgrade unit tests. Full candidate registry validates with zero errors and existing warnings.
- Cutaway is explicitly an inspection derivative. The production GLB retains its closed shell. Rotor turns about X, with blade handedness matching west-to-east flow. Pitch/governor regulation is a fixed operating setting; hydraulic control animation is pending.

Two shared checker defects were fixed rather than waived: duplicate BVH hits on one triangle, and XOR-style parity over joined overlapping solids. Containment now checks the union of connected closed components. The generic positive AABB-distance test cannot measure an annular bearing clearance, so this candidate uses the intersection/containment sweep plus its documented radial dimensions (20 mm blade tip, 18 mm shaft journal); it does not claim an AABB lower bound through a bore.

## Cost and remaining warnings

| LOD | Triangles | Counted surfaces |
|---|---:|---:|
{rows}

Explicit budgets are 26k/16k/8.5k with no triangle overshoot; owner allows geometry growth for detail. Draw-call delta {r['visible_draw_call_delta']} in the paused strategy scene. Apple M5 Pro / GL compatibility / 1600x900: whole-scene frame intervals p50/p95 {r['frame_p50_ms']}/{r['frame_p95_ms']} ms; whole-scene texture allocation {int(r['texture_memory_bytes']):,} bytes. These include the surrounding scene and vsync; they are not isolated asset GPU timings or memory.

Legacy family report-only policy remains visible. The general TL4 accent coverage target warns (no yellow accent; explicit safety-yellow material waiver). Strategy luminance separation remains about 0.01 against a 0.10 target. Neither warning is silently relaxed or presented as a full visual pass; owner review is still required.

See `provenance.json` for scoped brief, source, kit/tool, texture and artifact linkage, and `usage.jsonl` for available build/preview usage. Agent token counts are unavailable/null. Prior numbered attempts are retained, not overwritten.
'''
(A/'README.md').write_text(notes);(D/'README.md').write_text(notes);shutil.copy2(A/'BRIEF.md',D/'BRIEF.md')
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Hydro G1–G3 · Kaplan review</title>
<style>*{box-sizing:border-box}body{margin:0;background:#142024;color:#edf1ef;font:16px/1.55 system-ui}main{max-width:1600px;margin:auto;padding:30px}h1{font-size:32px;margin:4px 0 12px}h2{font-size:22px;margin:30px 0 12px}p{max-width:1100px;color:#bfced0}a{color:#9edcf0}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}figure{margin:0;background:#223337;border:1px solid #46575b;border-radius:9px;overflow:hidden}img{display:block;width:100%}figcaption{padding:12px 16px}.tag{font-size:13px;letter-spacing:.09em;color:#acd0bd}.pair{display:grid;grid-template-columns:1fr 1fr;gap:18px}.wide{max-width:1200px}button,select{background:#304b50;color:white;border:1px solid #668990;border-radius:5px;padding:9px 14px;font:inherit;cursor:pointer}.controls{display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin:12px 0}input{width:240px}table{border-collapse:collapse}th,td{padding:10px 18px;border-bottom:1px solid #3d5156;text-align:left}details{margin:25px 0}summary{cursor:pointer}footer{margin:28px 0;color:#bac8ca}@media(max-width:900px){main{padding:16px}.row,.pair{grid-template-columns:1fr}}</style>
<main><div class="tag">HYDRO LADDER · G3 CANDIDATE · SIMULATION NEXT</div><h1>Water Turbine G3 — pipe-fed Kaplan</h1>
<p>Large-bore closed inlet, four-blade runner and a curved return pipe. Clean burgundy castings, dark alloy pipes, working steel, distinct concrete and cabinet sheet. The original 6×6 m footprint, western wet strip and east shaft connection are preserved. Pipe prerequisites must be checked before replacing a working building. The new machine is ready for visual review; river flow and dam placement remain the next phase.</p>
<h2>G1 → G2 → G3 · same isometric scale</h2><div class="row"><figure><a href="g1-iso.png"><img src="g1-iso.png" alt="G1 wooden undershot water wheel"></a><figcaption><b>G1 · Water wheel</b><br>Approved and installed.</figcaption></figure><figure><a href="g2-iso.png"><img src="g2-iso.png" alt="Previous G2 reaction turbine"></a><figcaption><b>G2 · Reaction turbine</b><br>Prior candidate. Forebay needs pipe-feed revision.</figcaption></figure><figure><a href="g3-iso.png"><img src="g3-iso.png" alt="New Kaplan G3 with closed pipe connections"></a><figcaption><b>G3 · Kaplan</b><br>New candidate; replaces the Pelton rung.</figcaption></figure></div>
<h2>Inspect G3</h2><div class="controls"><select id="view" aria-label="Kaplan view"><option value="g3-iso">Isometric</option><option value="g3-ne">Reverse</option><option value="g3-top">Plan</option><option value="game-sw">Godot daylight</option><option value="game-ne">Godot reverse</option><option value="game-strategy">Strategy scale</option></select></div><a id="main-link" href="g3-iso.png"><img class="wide" id="main-image" src="g3-iso.png" alt="Selected Kaplan review view"></a>
<h2>Water path and rotor · inspection cutaway</h2><p>Water enters from the west, crosses the guide vanes and runner, then turns south through the hollow elbow. The shaft passes through a seal to the east coupling. Both water ports connect to pipes; their height does not impose a river water level. The operating asset has a complete casing.</p><div class="pair"><figure><a href="cutaway-iso.png"><img src="cutaway-iso.png" alt="Half-shell inspection exposes the continuous water path"></a><figcaption>Inspection half-shell, not the production model.</figcaption></figure><figure><img id="runner" src="runner-00.png" alt="Runner phase inspection"><figcaption>Four-blade runner, guide vanes and shared shaft.</figcaption></figure></div><div class="controls"><button id="play">Play rotor</button><input id="phase" type="range" min="0" max="11" value="0" aria-label="Runner phase"><span id="readout">0°</span></div>
<h2>Dam brief · geometry and simulation next</h2><table><tr><th>Grade</th><th>Material</th><th>Technology</th></tr><tr><td>G1</td><td>Wood, iron fasteners</td><td>TL2</td></tr><tr><td>G2</td><td>Brick and metal</td><td>TL2</td></tr><tr><td>G3</td><td>Concrete and metal</td><td>TL3+</td></tr></table><p>Selectable heights: <b>1, 2, 3, 4 or 5 m</b>. Horizontal segments: <b>1 or 2 m</b>, with matching pillar spacing. Proposed western river: at least <b>10 m wide</b>, a <b>3° slope</b>, and <b>2–5.5 m rocky banks</b>. A low bank lets water bypass a taller dam. Built water transport uses pipes only.</p>
<h2>Mountain Dam · separate single G1 draft</h2><div class="pair"><figure><a href="mountain-draft.png"><img src="mountain-draft.png" alt="Preserved old arch dam design study"></a><figcaption>Preserved former hydro capstone. Small legacy geometry is a draft, not an 80 m dam.</figcaption></figure><div><p>The former Pelton and arch dam are now assigned to the separate <b>Mountain Dam G1</b> draft. Its future maximum height is <b>80 m</b>, with real site head supplied through pipes.</p><p><a href="mountain-BRIEF.md">Mountain draft brief</a> · <a href="mountain-source-manifest.json">Preserved source hashes</a></p><p><a href="dam_4x2.blend">Arch Blender source</a> · <a href="hsw_turbine.blend">Pelton Blender source</a></p></div></div>
<h2>Validation and cost</h2><p>CHECKCOUNT Godot checks passed. Builder motion sweep, exported GLB rotor checks and open-pipe clearance rays passed. Production triangle counts: TRIANGLES. Draw-call delta: DRAWS.</p><p>Report-only warnings remain: low luminance separation at strategy zoom and the general TL4 accent coverage target. Visual approval is still required. Full measurements, limits and fixes are in the review notes.</p><footer><a href="kaplan_turbine.blend">Editable Blender</a> · <a href="kaplan_turbine.glb">Production GLB</a> · <a href="README.md">Review notes</a> · <a href="water-plan.md">Water and dam plan</a> · <a href="water-system.json">Scoped water JSON</a> · <a href="kaplan-g3.json">Scoped Kaplan JSON</a> · <a href="preview-report.json">Checks and cost</a> · <a href="provenance.json">Provenance</a> · <a href="usage.jsonl">Usage</a></footer>
</main><script>const view=document.querySelector('#view');view.onchange=()=>{const s=view.value+'.png';document.querySelector('#main-image').src=s;document.querySelector('#main-link').href=s};let timer=null;const slider=document.querySelector('#phase'),play=document.querySelector('#play');function show(){document.querySelector('#runner').src='runner-'+String(slider.value).padStart(2,'0')+'.png';document.querySelector('#readout').textContent=(Number(slider.value)*30)+'°'}function stop(){clearInterval(timer);timer=null;play.textContent='Play rotor'}slider.oninput=()=>{stop();show()};play.onclick=()=>{if(timer){stop();return}play.textContent='Pause';timer=setInterval(()=>{slider.value=(Number(slider.value)+1)%12;show()},150)};</script></html>'''
html=html.replace('CHECKCOUNT',format(count,',')).replace('TRIANGLES',' / '.join(format(metrics[lod]['triangles'],',') for lod in ('near','medium','far'))).replace('DRAWS',str(r['visible_draw_call_delta']))
(D/'index.html').write_text(html)
(A/'index.md').write_text('# Hydro G1–G3 review\n\n[Open the HTML gallery](http://127.0.0.1:8732/). Regenerate with `run_review.py`, `make_cutaway.py`, `render_cutaway.py`, then `package_review.py`, from the worktree root. The local gallery includes one isometric row, alternate and Godot views, a rotor sequence and the preserved Mountain Dam draft.\n\n[Review notes](README.md) · [Water and dam brief](../../briefs/hydro/README.md)\n')
print(D/'index.html')
