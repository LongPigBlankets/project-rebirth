"""Package final staged G1 rebuild and immutable comparison evidence. Run from worktree."""
from pathlib import Path
import json,hashlib,shutil,re
W=Path.cwd();R=W.parent;D=R/'review/water-wheel-g1';T=W/'docs/asset-workflow/reviews/water-wheel-g1'
B=W/'.asset-image/water-wheel-g1/build-05';P=W/'.asset-image/water-wheel-g1/preview-05'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=read(B/'source-manifest.json')
for path,digest in manifest['sources'].items():assert sha(W/path)==digest,path
r=read(P/'preview-report.json');assert r['passed'];m=read(B/'water_wheel_metrics.json');old=read(W/'art_source/power/water_wheel_metrics.json')
assert '96 checks, 0 failures' in (D/'flow-test.log').read_text()
assert 'WATERWHEEL_SWEEP: 72' in (D/'sweep.log').read_text()
assert 'WATER_WHEEL_RENDER_TEST: 0 failures' in (D/'phase-capture.log').read_text()
checks=sum(int(re.search(r'(\d+) checks',v['summary']).group(1)) for v in r['tests'].values())
for view in ['sw','ne','strategy']:
 shutil.copy2(P/f'captures/water_wheel-{view}.png',D/f'after-game-{view}.png')
 shutil.copy2(R/f'review/hydro-assessment/water_wheel-game-{view}.png',D/f'before-game-{view}.png')
for name in ['preview-report.json','power_buildings_test.log','port_heights_test.log']:shutil.copy2(P/name,D/name)
shutil.copy2(B/'source-manifest.json',D/'source-manifest.json');shutil.copy2(W/'.asset-image/water-wheel-g1/usage.jsonl',D/'usage.jsonl')
shutil.copy2(T/'BRIEF.md',D/'BRIEF.md')
md=f'''# Water wheel G1 — rebuilt timber and iron assembly

Owner request: rebuild G1 first. Final output: `.asset-image/water-wheel-g1/build-05`. The installed original is preserved. This is a staged replacement for visual approval; no G2/G3 change or game installation.

## What changed

The wheel is rebuilt around two jointed timber rims with smooth forged tyres, eight spokes per cheek, bolted hub cheeks and spoke straps. Twenty-four replaceable floats each have two timber boards at near LOD, seated on iron shoes. Cross ties connect the wheel cheeks. Wood grain follows the length of spokes, boards and rails, and follows the curved felloes rather than a global planar projection.

A thicker axle runs in three bank-side split journal housings with open bores, footplates, anchors, oil cups and rotating collars. Brick piers have distinct rough grey coping/footings. Timber service rails have braces and iron shoes. Shared ForgedIron matches the machining G1 baseline; FineConcrete differentiates the footing/coping from the brick. The guarded finish helper touches only changed iron/coping surfaces. Existing timber/brick textures are reused; every dependency is packed into the Blender and GLB artifacts.

Preserved: 3×3 footprint, undershot river placement, 1.05 m axle and east output, wheel centre, WheelRotor group, power behaviour and river-direction/froth integration. No stationary supports enter the wet strip. The paddle count changes from 32 to 24; all three new LODs retain 24 so the paddle silhouette does not change count with distance.

## Validation and cost

{checks} game checks pass: power-building/animation/river-direction contracts and port heights. The exported near-LOD GLB also passes 72 sampled phases covering 360°: no rotor/static triangle-surface intersections and no river/footprint envelope violations. An additional 96 flow-direction checks measure the actual rebuilt submerged paddle motion in world space for all four building orientations, both flow signs and the real river-current field at the preview site. The paddles move downstream and spray appears on the exit side. The river shader advects features along that same flow direction (p minus offset sampling); existing rotation code required no change.

Journal radial clearance is 14 mm; the bulky wheel assembly has at least 70 mm separation from the bank supports. Ninety-six actual-game frames sample a full turn; stopped and strategy views are included. Inspected isometric, reverse, plan, actual river and phase views. Sampled clearance is not a structural load-capacity or exhaustive continuous collision proof.

| LOD | Old triangles | Rebuilt triangles | Surfaces |
|---|---:|---:|---:|
'''
for lod in ['near','medium','far']:md+=f'| {lod} | {old[lod]["triangles"]:,} | {m[lod]["triangles"]:,} | {m[lod]["surfaces"]} |\n'
md+='''
Near geometry remains below the existing 10,000-triangle acceptance limit; no limits were relaxed. The measured visible draw-call delta remains 34. Runtime measurements: Apple M5 Pro, GL compatibility, 1600×900. Whole-scene p50/p95 frame intervals 8.398/9.480 ms include vsync and surrounding world cost; they are not per-wheel GPU timings. Scene texture allocation is 173,913,255 bytes, versus 149,796,018 in the original assessment fixture; this is a scene-level comparison with different loaded finish resources, not a per-asset texture budget.

## Production record

Five build attempts are retained in the usage ledger. Attempt 1 failed a tuple/vector conversion. Attempt 2 exported but was 156 triangles above the intended 10k target. Attempt 3 removed unseen inner hub bolt heads and corrected support geometry, then the new sweep detected collar/base-plate overlap. Attempt 4 moved the collars clear and passed. Attempt 5 removed redundant internal caps at the full-ring seams and is the final validated export. No external image calls, no child agents. Builder and reviewer: the same primary assistant; token counters unavailable, recorded as null.

`waterwheel_geometry.py` isolates the rebuild from other legacy power assets. Its `oriented_block` and `arc_x` helpers provide member-aligned and circumferential timber UVs for future mill components. `tests/blender_waterwheel_geometry.py` checks the exported geometry. `render_review.py`, `verify_and_capture.py` and `package_review.py` reproduce the review. The full-game capture uses the existing river/froth fixture with ninety-six phases and hides scene labels/progress overlays for clarity.
'''
(D/'README.md').write_text(md);(T/'README.md').write_text(md)
css='*{box-sizing:border-box}body{margin:0;background:#17211e;color:#e8eee8;font:16px/1.5 system-ui}main{max-width:1700px;margin:auto;padding:26px}a{color:#b6dbc4}p{max-width:1100px}.row{display:grid;grid-template-columns:repeat(2,minmax(280px,1fr));gap:16px;overflow:auto}figure{margin:0;background:#25332c;border-radius:8px;overflow:hidden}img{display:block;width:100%;object-fit:contain}figcaption{padding:12px}nav,.controls{display:flex;align-items:center;gap:18px;flex-wrap:wrap;margin:18px 0}select,button{font:inherit;padding:8px;background:#2c4035;color:white;border:1px solid #769280;border-radius:5px}.phase{max-width:1250px;margin:auto}.note{padding:14px;border-left:4px solid #d5b675;background:#30392e;margin:20px 0}'
base='../../worktree/.asset-image/water-wheel-g1/build-05/water_wheel'
p=f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Water wheel G1 · rebuild</title><style>{css}</style><main><h1>Water wheel G1 · rebuilt</h1><p>Jointed timber rims, replaceable paddle boards, bolted iron shoes and hubs, open split bearings and substantial bank piers. Grain follows each timber member. Dark iron matches the shared G1 finish.</p><nav><a href="README.md">Review notes</a><a href="provenance.json">Provenance</a><a href="preview-report.json">{checks} game checks</a><a href="flow-test.log">96 flow-direction checks</a><a href="{base}.blend">Blender</a><a href="{base}.glb">GLB</a><a href="../hydro-assessment/">Hydro ladder assessment</a></nav><div class="controls"><label>Comparison view <select id="view"><option value="iso">Isometric · equal scale</option><option value="ne">Reverse</option><option value="top">Plan</option><option value="game-sw">Actual river</option><option value="game-ne">Game reverse</option><option value="game-strategy">Strategy distance</option></select></label></div><div class="row">'
for label,title in [('before','Original · 3,568 triangles'),('after','Rebuilt · 9,804 triangles')]:p+=f'<figure><a href="{label}-iso.png"><img class="compare" data-label="{label}" src="{label}-iso.png" alt="{title}"></a><figcaption>{title} · six material surfaces</figcaption></figure>'
p+='</div><div class="note">Staged for review. Shaft connection and river placement preserved. Downstream rotation verified in all four orientations. 72 sampled rotation phases clear of stationary supports. Draw-call delta remains 34; no budget increases.</div><h2>Rotation in the actual river scene</h2><p>Ninety-six still frames sample a full turn (four samples per paddle pitch, to avoid apparent reverse rotation); use the slider to inspect the wheel and supports. This is a sequence of captured game frames.</p><div class="controls"><button id="play">Play phase sequence</button><label>Phase <input id="phase" type="range" min="0" max="95" value="0"></label><output id="counter">1 / 96</output><a href="phases/wheel-stopped.png">Stopped wheel</a><a href="phases/wheel-strategy-view.png">Strategy view</a></div><figure class="phase"><img id="motion" src="phases/froth-frame-0.png" alt="Rebuilt wheel rotating in the river beside the generator"></figure>'
p+='''<script>document.getElementById('view').addEventListener('change',e=>{document.querySelectorAll('.compare').forEach(im=>{im.src=im.dataset.label+'-'+e.target.value+'.png';im.parentElement.href=im.src;});});const slider=document.getElementById('phase'),motion=document.getElementById('motion'),button=document.getElementById('play');let timer=null;function show(){motion.src='phases/froth-frame-'+slider.value+'.png';document.getElementById('counter').textContent=(Number(slider.value)+1)+' / 96';}slider.addEventListener('input',show);button.addEventListener('click',()=>{if(timer){clearInterval(timer);timer=null;button.textContent='Play phase sequence';}else{for(let i=0;i<96;i++){const im=new Image();im.src='phases/froth-frame-'+i+'.png';}timer=setInterval(()=>{slider.value=(Number(slider.value)+1)%96;show();},62.5);button.textContent='Pause';}});</script></main></html>'''
(D/'index.html').write_text(p)
prov={'asset_id':'water_wheel','status':'staged rebuilt G1; owner approval pending','source_provenance':manifest,'brief':{'path':str(T/'BRIEF.md'),'sha256':sha(T/'BRIEF.md')},'baseline':{'glb':sha(W/'assets/buildings/power/water_wheel.glb'),'metrics':sha(W/'art_source/power/water_wheel_metrics.json')},'artifacts':{str(B/('water_wheel'+s)):sha(B/('water_wheel'+s)) for s in ['.blend','.glb','_metrics.json']},'tests':{'passed':True,'game_checks':checks+96,'preview_checks':checks,'flow_checks':96,'sampled_rotation_phases':72,'visual_phase_captures':96},'runtime':r['runtime']['water_wheel'],'agent_usage':{'builder':'primary assistant','reviewer':'same assistant','child_agents':0,'image_api_calls':0,'input_tokens':None,'output_tokens':None}}
prov['flow_test_source']={'path':'tests/water_wheel_flow_test.gd','sha256':sha(W/'tests/water_wheel_flow_test.gd')}
prov['files']={str(f.relative_to(D)):sha(f) for f in D.rglob('*') if f.is_file() and f.name!='provenance.json'}
(D/'provenance.json').write_text(json.dumps(prov,indent=2)+'\n')
for name in ['provenance.json','source-manifest.json','preview-report.json','sweep.log','phase-capture.log','usage.jsonl','power_buildings_test.log','port_heights_test.log','flow-test.log']:shutil.copy2(D/name,T/name)
print(D/'index.html')
