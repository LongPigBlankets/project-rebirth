"""Package the three-grade furnace plan and twin EAF candidate with evidence."""
from pathlib import Path
import hashlib,json,struct
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent/'review/water-system/furnace-g3';DOC=ROOT/'docs/asset-workflow/reviews/furnace-g3'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=read(BASE/'selection.json')['assets'];row=rows[1];m=read(Path(row['manifest']));runtime=read(BASE/'godot-v6/runtime-checks.json');assert not runtime['failures']
for key,ext in [('glb','.glb'),('blend','.blend')]:assert sha(Path(row[key]))==m['artifacts'][ext]
for p,h in m['sources'].items():assert sha(ROOT/p)==h,p
pictures=[f'godot-v6/furnace_g3-{v}.png' for v in ['near','reverse','top','medium','far','connected']]+['godot-v6/furnace-ladder.png']+[f'blender-v6/furnace_g3-{v}.png' for v in ['sw','ne','top']]
pictures += ['junctions-v6/'+n+'.png' for n in ['front-junctions','channels-top','channels-underside','exhaust-junctions']]
junctions=read(BASE/'junctions-v6/junction-checks.json');assert junctions and all(v['manifold'] and not v['nonadjacent_triangle_intersections'] for v in junctions.values())
for p in pictures:assert (BASE/p).exists(),p
raw=Path(row['glb']).read_bytes();length=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+length]);blob=raw[length+28:];textures=[]
for im in gltf.get('images',[]):
 v=gltf['bufferViews'][im['bufferView']];b=blob[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']];textures.append(dict(name=im.get('name'),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
paths=['tools/blender/furnace_service_geometry.py','tools/blender/furnace_service_review.py','tools/blender/furnace_twin_g3.py','tools/blender/furnace_twin_export.py','tools/package_furnace_twin_review.py','tests/furnace_finishes_review.gd','scripts/steel_factory.gd','scripts/building_finish.gd','scripts/lighting_controller.gd','docs/asset-workflow/reviews/furnace-g3/CONTRACT.json','docs/asset-workflow/reviews/furnace-g3/BRIEF.md']
report={'status':'appearance approval pending; not installed','asset':row,'build':m,'runtime':runtime,'junction_mesh_checks':junctions,'style_token_tests':7,'glb_bytes':len(raw),'embedded_textures':textures,'sources':{p:sha(ROOT/p) for p in paths},'captures':{p:sha(BASE/p) for p in pictures},'reviewer':'Primary author; no independent review','usage':{'child_agents':[],'image_api_calls':0,'tokens':None,'reason':'Exact per-asset agent tokens unavailable','saved_revisions':6,'repairs':['Evaluated source transforms before vessel placement, including medium/far LODs','Separated electrical phases and routed around masts','Moved flux lift out of charging skip and narrowed shared transformer bay','Clear air piping past cabinet faces and service foundations','Welded continuous molten, slag, scrap and flux channel floors and rims','Unioned exhaust/flux/air/carbon/coolant branch meshes; cut continuous bores in large ducts','Separated coolant supply/return and injection feeds; seated port reducers','Lowered welded coolant rings and moved front panel hoses away from tapping spouts','Retained full-size access and added stair posts']}}
md=f'''# Furnace G3 — twin electric arc furnace

Appearance candidate, not installed. Revision 6 repairs pipe/channel joins and collisions. [Review gallery](http://127.0.0.1:8734/furnace-g3/).

The revised ladder is G1 blast furnace at TL2, 10×10 m; G2 hot-blast furnace at TL3, 10×10 m (planned, not built in this pass); G3 twin EAF at TL4, 12×10 m. The previous single-vessel EAF is preserved as historical source. It no longer represents current G2.

G3 has two 3.036 m shell diameters, spaced 4.8 m centre to centre. Each has three electrodes, a regulating mast, a cooled lid, its own rocker cradle, charge skip and tapping spout. Transformer enclosure, exhaust header, cooling connections, flux elevator and external ports are shared. Access decks remain 1.15 m wide with full-scale steps, guardrails and controls; the whole module is not a scaled duplicate.

Twin-shell EAFs are a real industrial arrangement ([Primetals](https://www.primetals.com/en/portfolio/solutions/steelmaking/electric-steelmaking/)). They do not imply a universal 2:1 size advantage: furnace capacity and the surrounding meltshop matter. This compact game representation is not an industrial plant layout. No production-rate or power multiplier was introduced.

All nine external port anchors exactly match the previous 12×10 EAF candidate. G1→G2 preserves 10×10 m occupancy; G2→G3 needs a 2 m strip westward and a 1 m westward centre shift to hold the east ventilation dock fixed. Other G1/G2 recipe/port details will be resolved during the hot-blast build. CONTRACT.json is the authoritative scoped geometry; the old batch EAF draft is superseded, not a worker brief for current G2.

Validation: {runtime['checks']} Godot checks passed across G1 and G3, covering import, all markers under four rotations, actual geometry bounds, shared finish maps, opacity, LOD counts, surface budgets and ventilation docking. G3 targeted rest-pose triangle-pair checks: {m['surface_guards']['near']['targeted_triangle_pairs']} near, {m['surface_guards']['medium']['targeted_triangle_pairs']} medium, {m['surface_guards']['far']['targeted_triangle_pairs']} far. These cover service runs against masts, decks, charging gear, foundations and transformer enclosure, plus electrode clearance; separate coolant/injection circuits, pipes against channels, and coolant rings/hoses against both tapping spouts. They are not exhaustive swept-motion validation. Seven style-token tests passed.

The molten and slag networks now use continuous floors and inset corner walls, including their branches. Exhaust and flux ducts have unioned branch shells and continuous bores. Coolant supply/return cross at different heights; air and carbon injection follow separate lanes above the slag mouths. The carbon hopper now sits clear of the scrap channel. Front cooling hoses flank the tapping spouts and the two welded cooling rings sit below them. Original external anchors and 12×10 m footprint are preserved.

Saved-source inspection checks {len(junctions)} repaired near-LOD meshes: every mesh is manifold with zero nonadjacent triangle intersections. Connectivity and closed-volume checks also run during all three LOD builds. Inspection renders isolate channel undersides and exhaust junctions; these are diagnostic views, not alternate assets.

| LOD | Triangles | Material surfaces |
|---|---:|---:|
'''+''.join(f"| {lod} | {m['metrics'][lod]['triangles']:,} | {m['metrics'][lod]['surfaces']} |\n" for lod in ['near','medium','far'])+f'''
These are measured geometry costs, not FPS/GPU timings. Near geometry fits the predeclared 100k triangle / 60 surface authoring limits. Sources, kit, brief, contract, packed textures, Blender/Godot versions, artifact hashes and capture hashes are saved in manifest.json. Editable source and runtime GLB are linked in the gallery. Author reviewed Blender and Godot isometric/reverse/top and the connected assembly.

Two independent sets of articulated groups are present. Animation, flexible-service motion, charging/lid sequencing, placement/save migration and runtime installation remain pending. A named group is not evidence of working motion.

Rebuild using tools/blender/furnace_twin_g3.py in background Blender, --kind furnace_g3 --output NEW_DIR --project REPO. The builder reuses the earlier vessel geometry and the shared finish/curve helpers; furnace_twin_export.py assembles world-space meshes explicitly, retaining materials, UVs, weathering and sharp edges. Update selection.json, run tests/furnace_finishes_review.gd through the render shim, then tools/blender/review_render.py in background Blender and this packager.
'''
approval=read(DOC/'APPROVAL.json') if (DOC/'APPROVAL.json').exists() else None
if approval:
 report['approval']=approval;report['status']=approval['status']
 md=md.replace('Appearance candidate, not installed.','Appearance approved by owner on '+approval['date']+'; not installed.')
for dest in [DOC,BASE]:
 (dest/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');(dest/'REVIEW.md').write_text(md)
(BASE/'CONTRACT.json').write_text((DOC/'CONTRACT.json').read_text())
links=' · '.join(f'<a href="{p}">{Path(p).stem}</a>' for p in pictures[1:])
files=' · '.join(f'<a href="{Path(row[k]).relative_to(BASE)}">{k.upper()}</a>' for k in ['blend','glb'])
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Furnace G3 — twin EAF</title><style>body{max-width:1550px;margin:auto;padding:24px;background:#18232c;color:#eff3f6;font:16px/1.5 system-ui}a{color:#9ad7ff}img{width:100%;border-radius:10px}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card{background:#293844;padding:16px;border-radius:10px}.pending{display:grid;place-items:center;min-height:200px;border:1px dashed #7793a5}@media(max-width:800px){.row{grid-template-columns:1fr}}</style><h1>G3 · Twin Electric Arc Furnace</h1><p>TL4 · 12×10 m · two compact vessels, shared services · appearance review</p><a href="godot-v6/furnace_g3-near.png"><img src="godot-v6/furnace_g3-near.png" alt="Two EAF vessels in G3"></a><div class="row"><div class="card"><h2>G1 · TL2</h2><p>Blast furnace · 10×10 m</p><img src="godot-v6/furnace_g1-near.png"></div><div class="card"><h2>G2 · TL3</h2><p>Hot-blast furnace · 10×10 m</p><div class="pending">Planned — not built yet</div></div><div class="card"><h2>G3 · TL4</h2><p>Twin EAF · 12×10 m</p><img src="godot-v6/furnace_g3-near.png"></div></div><h2>Repaired tapping channels and coolant routing</h2><img src="junctions-v6/front-junctions.png"><p>Continuous floors and corners; cooling hoses flank the tapping spouts. External connections unchanged.</p><h2>Same-scale G1 / G3 comparison</h2><img src="godot-v6/furnace-ladder.png">'''+f'<p>{links}</p><p>{files}</p><p>{runtime["checks"]} game-renderer checks passed. Animation and installation pending.</p><p><a href="REVIEW.md">Review and costs</a> · <a href="CONTRACT.json">Geometry contract</a> · <a href="manifest.json">Provenance</a></p></html>'
if approval:html=html.replace('· appearance review','· appearance approved').replace('Animation and installation pending.','Appearance approved. Animation and installation pending.')
(BASE/'index.html').write_text(html)
(DOC/'staged-materials.json').write_text(json.dumps({'status':approval['status'] if approval else 'awaiting approval','assets':{'furnace_g3':{'glb':row['glb'],'blend':row['blend'],'review':'docs/asset-workflow/reviews/furnace-g3/manifest.json'}}},indent=2)+'\n')
# Preserve old comparisons; make their superseded identity explicit to avoid reviewing the wrong grade.
p=BASE.parent/'furnace-finishes/index.html';s=p.read_text();banner='<p><strong>Superseded two-grade layout:</strong> G2 is now a 10×10 m hot-blast furnace. <a href="../furnace-g3/">Open current twin-EAF G3 and three-grade plan.</a></p>'
if banner not in s:s=s.replace('<h1>Furnace G1–G2</h1>','<h1>Furnace G1–G2 (archived layout)</h1>'+banner);p.write_text(s)
print(BASE/'index.html')
