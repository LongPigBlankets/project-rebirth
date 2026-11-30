"""Package verified exhaust finishes, exact artifacts and author-review evidence."""
import hashlib,json,struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT.parent/'review/water-system/exhaust-finishes';DOC=ROOT/'docs/asset-workflow/reviews/exhaust-finishes'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
rows=read(BASE/'selection.json')['assets'];runtime=read(BASE/'godot-v3/runtime-checks.json');assert not runtime['failures']
approved=(DOC/'APPROVAL.json').exists()
if approved:
 receipt=read(DOC/'APPROVAL.json')
 for r in rows:
  saved=next(x for x in receipt['assets'] if x['id']==r['id'])
  assert all(sha(Path(r[k]))==saved['artifacts'][ext] for k,ext in [('blend','.blend'),('glb','.glb')])
status='owner-approved appearance; not installed' if approved else 'appearance approval pending; not installed'
labels=['G1 · Rudimentary Exhaust','G2 · Exhaust Chimneys']
desc=['Dark forged iron stacks and fittings, working steel controls, existing brickwork and shared concrete coping/base.','Satin steel stacks, polished curved intake header, darker structural fittings, shared concrete pads and localized matte soot.']
records=[];cards=[];table=[]
for row,label,description in zip(rows,labels,desc):
 aid=row['id'];m=read(Path(row['manifest']))
 for ext,key in [('.glb','glb'),('.blend','blend')]:assert sha(Path(row[key]))==m['artifacts'][ext]
 for p,h in m['sources'].items():assert sha(ROOT/p)==h,p
 images=[f'godot-v3/{aid}-{v}.png' for v in ['near','reverse','top','medium','far','comparison','connected']]+[f'blender-v2/{aid}-{v}.png' for v in ['sw','ne','top']]
 for p in images:assert (BASE/p).exists(),p
 raw=Path(row['glb']).read_bytes();size=struct.unpack_from('<I',raw,12)[0];gltf=json.loads(raw[20:20+size]);blob=raw[size+28:]
 texture_records=[]
 for im in gltf.get('images',[]):
  v=gltf['bufferViews'][im['bufferView']];payload=blob[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
  texture_records.append({'name':im.get('name'),'mime':im['mimeType'],'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
 records.append({**row,'manifest_sha256':sha(Path(row['manifest'])),'artifacts':m['artifacts'],'metrics':m['metrics'],'blender_version':m['blender_version'],'glb_bytes':len(raw),'embedded_textures':texture_records,'captures':{p:sha(BASE/p) for p in images}})
 links=' · '.join(f'<a href="{p}">{p.split("/")[-1].removeprefix(aid+"-").removesuffix(".png")}</a>' for p in images[1:])
 files=' · '.join(f'<a href="{Path(row[k]).relative_to(BASE)}">{k.upper()}</a>' for k in ['blend','glb'])
 cards.append(f'<section><h2>{label}</h2><p>{description}</p><a href="{images[0]}"><img src="{images[0]}" alt="{label}"></a><p>{links}</p><p>{files}</p></section>')
 table.append('| '+label+' | '+' | '.join(f'{m["metrics"][lod]["triangles"]:,} / {m["metrics"][lod]["surfaces"]}' for lod in ['near','medium','far'])+' |')
source_paths=['tools/blender/exhaust_finishes.py','tools/blender/industrial_finishes.py','tools/blender/chamber_gasholder_finishes.py','tests/exhaust_finishes_review.gd','scripts/steel_factory.gd','scripts/lighting_controller.gd','tools/package_exhaust_review.py','docs/asset-workflow/reviews/exhaust-finishes/BRIEF.md','data/catalog/style_tokens.json']
report={'status':status,'assets':records,'runtime':runtime,'style_token_tests':7,'sources':{p:sha(ROOT/p) for p in source_paths},'reviewer':'Primary author, not independent','usage':{'child_agents':[],'image_api_calls':0,'exact_tokens':None,'reason':'Per-asset token accounting unavailable','build_revisions':2,'game_capture_revisions':3,'repair':'G2 polished shells changed to satin after renderer comparison; localized soot matched to satin; legacy factory soot-polishing override fixed.'}}
for p in [BASE/'manifest.json',DOC/'manifest.json']:p.write_text(json.dumps(report,indent=2)+'\n')
md=f'''# Exhaust G1–G2 finishes

Status: {status}; candidates saved separately from installed files. [Open gallery](http://127.0.0.1:8734/exhaust-finishes/).

G1 keeps the substantial brick base and three capped stacks, now using the shared dark forged iron and concrete, with working steel on handles/controls. Brick UVs and texture identity are preserved.

G2 keeps the tall, tapered steel shells, curved welded header and open sooted mouths. Large welded shells use SatinSteel; the header remains PolishedMetal. Ladder/structural anchors use DarkAlloy, smaller fittings use satin. No new general-purpose finishes were introduced. The existing soot mask and cylindrical UVs are retained, with the clean part of its colour/roughness/metalness bake matched to satin steel. Two existing 512×256 contextual maps are replaced, rather than adding texture slots.

The first pure-polish candidate reflected the dark lower sky and looked too dark in Godot. This revision uses the existing satin role on the tall shells. A separate factory bug multiplied the already-authored soot roughness by the generic metal polish clamp. The factory now preserves Chimney_RimSoot roughness; this narrow runtime fix also applies to the installed legacy chimney. No global lighting change.

## Contract and checks

- 6×6 m footprint, same heights and all original marker transforms. Single south inlet at (0,3.2,3), tested in four rotations.
- Actual approved Ventilation G1/G2 GLBs are assembled with their corresponding exhausts in review; both mating markers coincide in all four rotations.
- All six LOD meshes retain exact baseline triangle totals. Source object geometry and transforms are unchanged; exported point clouds match bidirectionally within 0.3 mm.
- Unchanged surface UV/weathering is asserted corner by corner. Concrete alone receives the shared metre-scaled UVs; changed metal alone receives reduced weathering and tighter map scale.
- {runtime['checks']} Godot checks passed with no failures: imports, bounds, opacity, shared maps, counts, LOD reduction, full marker parity, docking and preservation of soot roughness through the game factory. Seven style-token tests passed.
- Author reviewed Godot isometric/reverse/top, before-after and connected pairs, plus Blender cross-checks. No independent reviewer or new animation certification.

| Asset | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
{chr(10).join(table)}

G1 rises from four to five near/medium material surfaces because concrete and controls are now distinct; far remains four. G2 rises from five to six. No geometry, lights, particles or per-frame update code added. Counts and embedded texture bytes are in manifest.json; these are measured asset costs, not FPS/GPU timing claims. Installation should deduplicate shared textures.

These remain passive exhaust outlets with the existing capacity, not filters. No new performance bonus, gameplay grade, recipe or connection rule was introduced. G1 TL2 / G2 TL3 denotes the visual material era for this review only.

## Reproduction and saved files

Run tools/blender/exhaust_finishes.py using background Blender with -- --asset exhaust_tower or exhaust_chimneys --output NEW_DIR. Baseline editable files live in art_source/steelworks/exhaust; runtime baselines in assets/buildings/steelworks/exhaust. Current candidates are build-v2; prior revisions remain saved. Update selection.json, run tests/exhaust_finishes_review.gd through the render shim, then tools/blender/review_render.py for Blender angles and tools/package_exhaust_review.py.

Hashes cover the baseline Blender/GLB pairs, builder, brief, shared helpers/tokens, packed textures, exported artifacts, runtime factory and captures. Exact assistant tokens unavailable; no child agents or image API calls.
'''
for p in [BASE/'REVIEW.md',DOC/'REVIEW.md']:p.write_text(md)
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Exhaust G1–G2</title><style>body{max-width:1450px;margin:auto;padding:24px;background:#172129;color:#eff3f6;font:16px/1.5 system-ui}a{color:#9ad7ff}img{display:block;width:100%;border-radius:8px}section{margin:24px 0;padding:20px;background:#26333c;border-radius:12px}</style><h1>Exhaust G1–G2</h1><p>Shared materials · existing shapes and connections · appearance review</p><p>G1 left · G2 right, at the same scale.</p><a href="godot-v3/exhaust-ladder.png"><img src="godot-v3/exhaust-ladder.png" alt="Exhaust G1 and G2"></a>'''+''.join(cards)+f'''<p>{runtime['checks']} Godot checks passed. Before/after images show the installed version on the left and revised version on the right.</p><p><a href="REVIEW.md">Review and costs</a> · <a href="manifest.json">Provenance ledger</a></p></html>'''
if approved:page=page.replace('· appearance review','· owner-approved appearance, staged')
(BASE/'index.html').write_text(page)
(DOC/'staged-materials.json').write_text(json.dumps({'status':'owner-approved' if approved else 'awaiting approval','assets':{r['id']:{'glb':r['glb'],'blend':r['blend'],'review':'docs/asset-workflow/reviews/exhaust-finishes/manifest.json'} for r in rows}},indent=2)+'\n')
print(BASE/'index.html')
