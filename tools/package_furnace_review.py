"""Verify and package the staged 10x10 / 12x10 furnace appearance ladder."""
import hashlib,json,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent/'review/water-system/furnace-finishes';DOC=ROOT/'docs/asset-workflow/reviews/furnace-finishes'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=read(BASE/'selection.json')['assets'];runtime=read(BASE/'godot-final/runtime-checks.json');assert not runtime['failures']
records=[];cards=[];table=[]
labels=['G1 · Blast Furnace · 10×10 m','G2 · Electric Arc Furnace · 12×10 m']
descriptions=['Rotated 55° charging lift, existing brickwork, dark forged iron, working steel and shared concrete on the foundations.','Three graphite electrodes, copper buswork, transformer bay, cooled steel vessel, swing-lid structure, scrap skip, flux elevator, slag and molten-metal outlets.']
for row,label,description in zip(rows,labels,descriptions):
 aid=row['id'];m=read(Path(row['manifest']))
 for ext,key in [('.glb','glb'),('.blend','blend')]:assert sha(Path(row[key]))==m['artifacts'][ext]
 for p,h in m['sources'].items():assert sha(ROOT/p)==h,p
 images=[f'godot-final/{aid}-{v}.png' for v in ['near','reverse','top','medium','far','connected']]+[f'blender-final/{aid}-{v}.png' for v in ['sw','ne','top']]
 for p in images:assert (BASE/p).exists(),p
 raw=Path(row['glb']).read_bytes();size=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+size]);blob=raw[size+28:];textures=[]
 for im in gltf.get('images',[]):
  v=gltf['bufferViews'][im['bufferView']];payload=blob[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
  textures.append({'name':im.get('name'),'mime':im['mimeType'],'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
 records.append({**row,'manifest_sha256':sha(Path(row['manifest'])),'artifacts':m['artifacts'],'metrics':m['metrics'],'surface_guards':m['surface_guards'],'blender_version':m['blender_version'],'glb_bytes':len(raw),'embedded_textures':textures,'captures':{p:sha(BASE/p) for p in images}})
 links=' · '.join(f'<a href="{p}">{p.split("/")[0]} {p.split("/")[-1].removeprefix(aid+"-").removesuffix(".png")}</a>' for p in images[1:])
 files=' · '.join(f'<a href="{Path(row[k]).relative_to(BASE)}">{k.upper()}</a>' for k in ['blend','glb'])
 cards.append(f'<section><h2>{label}</h2><p>{description}</p><a href="{images[0]}"><img src="{images[0]}" alt="{label}"></a><p>{links}</p><p>{files}</p></section>')
 table.append('| '+label+' | '+' | '.join(f'{m["metrics"][lod]["triangles"]:,} / {m["metrics"][lod]["surfaces"]}' for lod in ['near','medium','far'])+' |')
source_paths=['tools/blender/furnace_square_g1.py','tools/blender/furnace_arc_g2.py','tools/blender/furnace_export.py','tools/blender/furnace_finishes.py','tools/blender/industrial_finishes.py','tests/furnace_finishes_review.gd','scripts/steel_factory.gd','scripts/building_finish.gd','scripts/lighting_controller.gd','tools/package_furnace_review.py','docs/asset-workflow/reviews/furnace-finishes/BRIEF.md','docs/asset-workflow/reviews/furnace-finishes/CONTRACT.json','data/catalog/style_tokens.json']
report={'status':'appearance approval pending; not installed','assets':records,'runtime':runtime,'style_token_tests':7,'sources':{p:sha(ROOT/p) for p in source_paths},'reviewer':'Primary author; not independent','usage':{'child_agents':[],'image_api_calls':0,'exact_tokens':None,'reason':'Per-asset token accounting unavailable','saved_build_revisions':{'G1':2,'G2':5},'repairs':['G1 lift rotation and west bound adjustment','G2 hydraulic cylinder origin and pipe/charge boundary checks','G2 coolant return moved away from stair foot','Lid hangers, flux penetration, launder and duct supports seated','Grey outer plates differentiated from dark cradle in game lighting'],'failed_build_attempts':'Recorded in session; initial G2 origin and boundary assertions failed before first saved build.'}}
for p in [BASE/'manifest.json',DOC/'manifest.json']:p.write_text(json.dumps(report,indent=2)+'\n')
contract=read(DOC/'CONTRACT.json');(BASE/'CONTRACT.json').write_text(json.dumps(contract,indent=2)+'\n')
md=f'''# Furnace G1–G2 appearance review

Status: awaiting owner appearance approval; saved Blender sources and GLBs, not installed. [Gallery](http://127.0.0.1:8734/furnace-finishes/).

G1 occupies **10×10 m**, with the existing 55° charging lift and its receiving bin/supports rotated together by 30° around the furnace. The charge socket follows that rotation. Brick, refractory and soot retain their original maps, UVs and weathering. Shared forged iron and working steel replace the old structural finish; shared concrete is limited to foundations and feet.

G2 is a new **12×10 m TL4 electric arc furnace**. Its broader, lower vessel is differentiated from G1 by the three graphite electrodes, individual arms, mast, copper buswork and transformer vault. The grey cooled shell panels, dark cradle, blue lid, refractory openings, supported lagged off-gas duct and dedicated cooling loops have distinct surface roles. Scrap uses a visible powered skip; flux has a separate elevator. The roof has real electrode and service penetrations. Tap and slag channels are open, gravity-directed troughs.

## Placement contract

CONTRACT.json is authoritative for the revised candidate geometry. source-brief-g2.json archives the original draft; its 5×5 footprint and stale offsets are not the current contract. G1 Port_air is (5,1.05,0); G2 Port_air is (6,1.05,0), in Godot metres. Aligning east boundaries shifts the upgraded G2 centre **1 m west**, reserving a **2 m strip on the west** and preserving the ventilation neighbour. That space must be available before upgrading. Other feed/coolant connections are not claimed to be interchangeable.

The long installed G1 and compact legacy-save variant remain unchanged. This pass does not implement placement or save migration. It defines and tests the geometry contract needed for that later integration.

## Verification

- {runtime['checks']} Godot checks passed: actual imported bounds, all marker positions in four rotations, mapped/opaque materials, triangle and surface parity, decreasing LODs and docking to the approved ventilation assets at a fixed neighbour position.
- G1: actual triangle checks keep the rotated lift clear of decks, rails and platform supports at every LOD. The material assignment stage preserves geometry; all untouched brick/refractory/soot face UVs and weathering are guarded.
- G2: 281/249/237 targeted mesh-pair checks at near/medium/far cover electrodes against lids/pipes, non-matching electrode arms, buswork against duct/mast/lid structure, and supply/return pipes against stairs, decks and charge structures. These are targeted rest-pose checks, not an exhaustive collision or swept-motion certificate.
- Seven shared style-token tests passed. Only the explicit furnace family allowlist was extended; no new general material textures.
- Author inspected isometric, reverse and top views in Blender and Godot, plus ventilation assembly views. No independent reviewer used.

| Grade | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
{chr(10).join(table)}

These are measured geometry/material-surface costs, not FPS or GPU timings. GLB bytes, embedded texture sizes/hashes, builder/brief/kit/tool hashes and capture hashes are in manifest.json. Exact per-asset agent tokens are unavailable.

## Articulation and reproduction

G2 has separate furnace, lid, charge-skip, electrode and electrode-arm groups. They are an editable rest-pose candidate. No animation or motion validation is claimed; flexible buswork, cooling connections and charge/lid sequencing still need animated integration.

Build with background Blender using tools/blender/furnace_square_g1.py or furnace_arc_g2.py, --kind furnace_g1/furnace_g2, --output NEW_DIR and --project REPO. Each build validates CONTRACT.json and saves .blend, .glb and manifest.json. selection.json selects the exact revisions. Capture through tests/furnace_finishes_review.gd using the rendering shim, and tools/blender/review_render.py in background Blender. Run tools/package_furnace_review.py after visual review. Installed assets are not overwritten.
'''
for p in [BASE/'REVIEW.md',DOC/'REVIEW.md']:p.write_text(md)
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Furnace G1–G2</title><style>body{max-width:1600px;margin:auto;padding:24px;background:#172129;color:#eff3f6;font:16px/1.5 system-ui}a{color:#9ad7ff}img{display:block;width:100%;border-radius:8px}section{margin:24px 0;padding:20px;background:#26333c;border-radius:12px}.grades{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:20px}</style><h1>Furnace G1–G2</h1><p>G1: 10×10 m · G2: 12×10 m · appearance review</p><p>G1 left · G2 right, at the same scale.</p><a href="godot-final/furnace-ladder.png"><img src="godot-final/furnace-ladder.png" alt="Both furnace grades at the same scale"></a><div class="grades">'''+''.join(cards)+f'''</div><p>{runtime['checks']} game-renderer checks passed. Saved separately; installation and animation are pending.</p><p><a href="REVIEW.md">Review and costs</a> · <a href="CONTRACT.json">Resolved dimensions and connections</a> · <a href="manifest.json">Provenance ledger</a></p></html>'''
(BASE/'index.html').write_text(page)
(DOC/'staged-materials.json').write_text(json.dumps({'status':'awaiting approval','assets':{('furnace' if r['grade']==1 else r['id']):{'glb':r['glb'],'blend':r['blend'],'review':'docs/asset-workflow/reviews/furnace-finishes/manifest.json'} for r in rows}},indent=2)+'\n')
print(BASE/'index.html')
