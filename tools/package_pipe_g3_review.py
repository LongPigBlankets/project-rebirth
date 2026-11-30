#!/usr/bin/env python3
"""Package the G3 pipe candidate and validation, preserving the installed G2 kit."""
import argparse,hashlib,html,json,re,shutil,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--build',default='build-v2');a=p.parse_args()
OUT=ROOT.parent/'review/water-system/pipes-g3';BUILD=OUT/a.build;DOC=ROOT/'docs/asset-workflow/reviews/pipe-g3';DOC.mkdir(exist_ok=True)
manifest=json.loads((BUILD/'manifest.json').read_text());audit=json.loads((OUT/'geometry-audit.json').read_text());assert not audit['failures']
checks=[]
for name,path,pattern in [('geometry','/tmp/pipe-g3-audit-v2.log','PIPE_GEOMETRY_AUDIT'),('runtime','/tmp/pipe-g3-test-v2.log','PIPE_VISUAL_TEST'),('G2 regression','/tmp/pipe-g2-regression.log','PIPE_VISUAL_TEST'),('grade contract','/tmp/pipe-g3-contract.log','PIPE_GRADE_CONTRACT_TEST'),('alloy markings','/tmp/pipe-g3-material.log','PIPE_G3_MATERIAL_TEST')]:
 text=Path(path).read_text();m=re.search(pattern+r': (\d+) checks, 0 failures',text);assert m and 'SCRIPT ERROR' not in text and '\nERROR:' not in text,(name,text[-500:])
 checks.append({'name':name,'checks':int(m[1]),'failures':0});shutil.copy2(path,DOC/(Path(path).name))
for path in ['/tmp/pipe-g3-build-v2.log','/tmp/pipe-g3-capture-v2.log','/tmp/pipe-g3-blender-v2.log']:
 text=Path(path).read_text();assert not any(e in text for e in ['SCRIPT ERROR','Traceback','Shader compilation failed','\nERROR:']);shutil.copy2(path,DOC/Path(path).name)
metrics=json.loads((OUT/'capture-metrics.json').read_text());assert len(metrics)==78
scope='Geometry candidate only. No fluid compatibility, hydraulic delivery or placement integration. Author review, no independent reviewer.'
validation={'date':'2026-10-12','build':a.build,'grade':3,'checks':checks,'captures':78,'scope':scope,'geometry_audit':audit,'source_hashes':manifest['sources'],'runtime_source_hashes':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in ['scripts/pipes/pipe_visual.gd','shaders/pipe_contents.gdshader','tests/pipes/pipe_visual_capture.gd','tests/pipes/pipe_g3_material_test.gd','tests/pipes/pipe_grade_contract_test.py']},'artifact_hashes':manifest['artifacts'],'usage':{'builder':'primary assistant','child_agents':[],'token_usage':None,'note':'Exact per-turn token telemetry unavailable; not estimated.'}}
for dest in [DOC,OUT]:(dest/'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
notes='''# G3 pipe variations — candidate for review

Full route kit uses machined WorkingSteel alloy bodies and necks, regular narrow welds, dark iron supports and shared concrete foundations. Existing connector positions, port normals, diameter and routing envelopes match G2 exactly. No G4 black ribs.

Built from the previously reviewed G3 joint study; no new image-generation request. New staging only; installed G2 remains unchanged.

## Delivered

- 36 G3 kit/scenario GLBs plus five legacy material/joint comparison coupons (41 total); editable `pipe_g3_sources.blend` with three LODs per standalone component.
- 0.5/1/2m straights, continuous elbow, truly bored tee/cross, valve, endcap, 1–5m risers and supports, upper-row adapter, bank rack, riser braces, isolated crossing, upward feed and 5m clear-width crossing.
- 0.65m base centreline, 180mm OD / 148mm bore. Six-pipe bank preserves 0.6m pitch and 0.65/1.25m height rows. Clear-span headroom remains 4.5m.
- All 48 contents identifiers. Gas gaps now use the actual alloy finish instead of copper. G3 arrow geometry follows the swept shell frame continuously around vertical elbows.

## Review and limits

All reported tests pass. Exported geometry probes inspect bore clearance, support/vehicle envelopes, LOD counts and ports. Contract comparison verifies unchanged route dimensions and port positions. Targeted runtime tests verify alloy contents material and unchanged G2 behavior. These checks are not an all-pairs collision proof or a structural certification.

Godot views include front/reverse, contents variants and near/medium/far LODs. Blender provides both-side branching views with the shared reflection environment. Static valve only; no actuated shutoff. No hydraulic simulation, gameplay placement or new chemical-service approval. Grade samples other than G3 are comparison coupons, not newly completed grade kits.

Build v1 exposed inherited upright-arrow frame discontinuities and a copper gas-band fallback. Build v2 corrects both. Review imagery comes from final build v2.
'''
for dest in [DOC,OUT]:(dest/'REVIEW.md').write_text(notes)
shutil.copy2(DOC/'scoped-contract.json',OUT/'scoped-contract.json')
scenes=[('review_branching_network','Branching network'),('review_straight_200','Straight'),('review_corner','Swept elbow'),('review_tee','Tee'),('review_cross','Connected cross'),('review_upward_feed','Feed upward'),('review_upward_feed-reverse','Upward feed · reverse'),('review_isolated_crossing','Crossing without connection'),('review_connector_bank','Six independent lines'),('review_connector_bank-reverse','Connector bank · reverse'),('review_tee-reverse','Tee · reverse'),('clear_span_5m','5m clear span'),('valve','Valve'),('endcap','Blind end'),('adapter_upper','Upper-row adapter'),('joint_tl3','G3 joint detail')]+[(f'review_pillars_{h}',f'{h}m supports') for h in range(1,6)]
for key,_ in scenes:assert (OUT/(key+'.png')).exists(),key
cards=lambda items:''.join(f'<button class="card" onclick="selectScene(\'{k}\')"><img src="{k}.png" alt="{t}"><span>{t}</span></button>' for k,t in items)
fluids=manifest['contract']['indicators'];total=sum(x['checks'] for x in checks)
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>G3 pipes · machined alloy</title><style>
:root{color-scheme:dark;font:16px/1.5 system-ui;color:#e3ebe7;background:#172420}*{box-sizing:border-box}body{margin:0}main{max-width:1450px;margin:auto;padding:32px}h1{font-size:48px;line-height:1.1;margin:12px 0}h2{font-size:24px;margin:32px 0 12px}p{color:#b6c8bf;max-width:900px}a{color:#a8e6d3}small{color:#b6c8bf}.row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}.five{grid-template-columns:repeat(5,1fr)}.two{grid-template-columns:repeat(2,1fr)}.three{grid-template-columns:repeat(3,1fr)}button,select{font:inherit;color:inherit;background:#23392f;border:1px solid #526c5d;border-radius:8px;cursor:pointer}button:hover{border-color:#b2edd5}.card{padding:0;overflow:hidden;text-align:left}.card img{width:100%;display:block}.card span{display:block;padding:10px}select{padding:10px;max-width:100%}.hero{border:1px solid #415c4c;border-radius:12px;overflow:hidden;margin-top:24px}.hero img{width:100%;max-height:720px;object-fit:contain;background:#4b524c;display:block}.bar{padding:16px;display:flex;align-items:center;justify-content:space-between;gap:16px}.bar h2{margin:0}.tag{font-size:12px;letter-spacing:.15em;text-transform:uppercase}.content{display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:24px;background:#23392f;padding:24px;border-radius:12px}.content img{width:100%}.links{display:flex;gap:22px;flex-wrap:wrap;margin:20px 0}.comparison img{width:100%}.note{border-left:3px solid #65937b;padding-left:16px}@media(max-width:800px){main{padding:16px}h1{font-size:34px}.row{grid-template-columns:repeat(2,1fr)}.content{grid-template-columns:1fr}.five{min-width:780px}.scroll{overflow-x:auto}.bar{flex-wrap:wrap}}
</style><main><div class="tag">Project Rebirth · G3 geometry candidate</div><h1>Machined-alloy pipes</h1><p>The complete routing family: clean steel bodies, regular welds and machined flanges. Dark supports keep the structure readable; directional colour bands identify contents.</p>
<div class="row">@PIECES@</div><section class="hero" id="stage"><div class="bar"><h2 id="title">Branching network</h2><select id="scenes" aria-label="Choose pipe variation">@OPTIONS@</select></div><a id="full" href="review_branching_network.png"><img id="hero" src="review_branching_network.png" alt="G3 branching network"></a></section>
<h2>Height variations · 1–5m</h2><p>Measured to the pipe centreline. Each tier uses the same camera scale.</p><div class="scroll"><div class="row five">@HEIGHTS@</div></div>
<h2>Vertical routes, banks and clearance</h2><div class="row">@ROUTES@</div><p class="note">The vehicle span is 5m wide with no middle pillars; its actual clear headroom is 4.5m. Paired gas lines remain physically separate from liquid lines in the connector bank.</p>
<h2>G2 → G3</h2><div class="row two comparison"><div><img src="../pipes-g1/review_branching_network.png" alt="Existing copper G2 pipe kit"><p>G2 · copper and iron fittings</p></div><div><img src="review_branching_network.png" alt="New G3 machined pipe kit"><p>G3 · machined alloy, unchanged connections</p></div></div>
<h2>Contents indicators</h2><div class="content"><div><p>48 identifiers. Liquids have one band; gases have paired bands. The space between gas stripes now matches the alloy body.</p><select id="fluids" aria-label="Choose pipe contents">@FLUIDS@</select><p id="fluidnote">Water · liquid</p></div><a id="fluidfull" href="contents-water.png"><img id="fluidimg" src="contents-water.png" alt="Water markings"></a></div>
<h2>Strategy-view LODs</h2><div class="row three">@LODS@</div>
<h2>Review evidence</h2><p>@CHECKS@ targeted checks pass, including the existing G2 regression. 78 Godot captures and two Blender views. Geometry and materials only: placement and fluid simulation are separate work.</p><div class="links"><a href="REVIEW.md">Review notes</a><a href="validation.json">Validation and hashes</a><a href="@BUILD@/pipe_g3_sources.blend">Editable Blender file</a><a href="pipe-g3-assets.zip">Download GLB kit</a><a href="blender-v2/review_branching_network-sw.png">Blender front</a><a href="blender-v2/review_branching_network-ne.png">Blender reverse</a></div><p>Awaiting owner review. The installed G2 kit has not been replaced.</p></main><script>
const scenes=@SCENES@,fluids=@DATA@;
function selectScene(key){const item=scenes.find(x=>x[0]===key);document.getElementById('scenes').value=key;document.getElementById('title').textContent=item[1];document.getElementById('hero').src=key+'.png';document.getElementById('hero').alt=item[1];document.getElementById('full').href=key+'.png'}
document.getElementById('scenes').onchange=e=>selectScene(e.target.value);
document.getElementById('fluids').onchange=e=>{const key=e.target.value;document.getElementById('fluidimg').src='contents-'+key+'.png';document.getElementById('fluidimg').alt=fluids[key].name+' markings';document.getElementById('fluidfull').href='contents-'+key+'.png';document.getElementById('fluidnote').textContent=fluids[key].name+' · '+fluids[key].phase};
</script></html>'''
lods=''.join(f'<div class="card"><a href="lod-{k}.png"><img src="lod-{k}.png" alt="{k} LOD"></a><span>{k.capitalize()}</span></div>' for k in ['near','medium','far'])
replace={'PIECES':cards(scenes[1:5]),'HEIGHTS':cards(scenes[-5:]),'ROUTES':cards([scenes[i] for i in [5,7,8,11]]),'OPTIONS':''.join(f'<option value="{k}">{t}</option>' for k,t in scenes),'FLUIDS':''.join(f'<option value="{k}">{html.escape(v["name"])}</option>' for k,v in fluids.items()),'LODS':lods,'CHECKS':str(total),'BUILD':a.build,'SCENES':json.dumps(scenes),'DATA':json.dumps(fluids)}
for key,value in replace.items():page=page.replace('@'+key+'@',value)
(OUT/'index.html').write_text(page)
with zipfile.ZipFile(OUT/'pipe-g3-assets.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in BUILD.iterdir():
  if f.suffix in ['.glb','.blend','.json']:z.write(f,f.name)
print('PIPE_G3_REVIEW_READY',total,'checks;',OUT/'index.html')
