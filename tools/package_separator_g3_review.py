#!/usr/bin/env python3
"""Package a scoped standalone Separator G3 review and source provenance."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
 stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/separator-g3';dest=ROOT.parent/'review/water-system/separator-g3';version='g3-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
 read=lambda p:json.loads(p.read_text());spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');review=read(captures/'review-checks.json')
 assert geometry['passed'] and review['passed'];assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
 for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
 sources=['tools/blender/'+n for n in ['separator_g3_builder.py','separation_shapes.py','workshop_mesh.py','mechanical_shapes.py','forge_extraction.py','fabricated_ducts.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
 sources += ['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_separator_g3_review.py','tests/separator_g3_review.gd','scripts/workshop_factory.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','scripts/asset_contract.gd','data/catalog/style_tokens.json',spec['base_source']]
 sources += ['docs/asset-workflow/reviews/separator-g3/'+n for n in ['scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/buildings/storage').glob('timber_storage_Storage_Timber_*.png')]
 td=read(ROOT/'data/catalog/style_tokens.json')
 for token in ['Shared_Brick','Shared_BlueShell']:
  prefix=td['materials'][token].get('texture_set')
  if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
 sources += [spec['previous_artifact'],spec['first_artifact'],'docs/asset-workflow/reviews/separator-g2/scoped-contract.json','docs/asset-workflow/batches/modules-2/briefs/separation.json']
 sources=sorted(set(sources));versions={}
 for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
  r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
 artifacts=['separator_g3.blend','separator_g3.glb','metrics.json','geometry-checks.json','endpoints.json']
 manifest={'asset_id':spec['id'],'grade':3,'tech_level':4,'status':'staged standalone appearance review; not approved or game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{p.name:digest(p) for p in captures.glob('*.png')},'metrics':metrics,'geometry':geometry,'review':review,'animation':'Static rest pose only; named groups are not working animation','reviewer':'Parent author; no independent or child-agent review','usage_note':'Unavailable token telemetry is null, not zero.'}
 (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
 for n in artifacts:shutil.copy2(stage/n,media/n)
 for n in ['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
 shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
 md=['# Separator G3 · TL4 · Dense-medium cyclone','','| G1 · TL1–2 | G2 · TL3 | G3 · TL4 |','|---|---|---|','| ![G1](g1-comparison.png) | ![G2](g2-comparison.png) | ![G3](iso.png) |','','A tilted dense-medium cyclone with high feed preparation, twin drain-and-rinse screens, a magnetic recovery drum, slurry pumps and medium receivers. 8×6m plot; maximum height 8.4m. Five identified endpoints; two separate product chutes remain at the shared bank height of 0.8m and 0.9m spacing.','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
 for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
 c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks; {review["checks"]} Godot checks passed.',f'Visible draw-call delta: {c["visible_draw_call_delta"]}; scene frame p50 {c["scene_frame_p50_ms"]:.2f}ms / p95 {c["scene_frame_p95_ms"]:.2f}ms. Compatibility scene with vsync; not isolated GPU cost.','','This is a static ore configuration. Animation, coal routing, process-column slot geometry and gameplay integration remain unimplemented. Rest-pose clearance tests cover selected interactions, not every contact or swept motion. Author visual review; token telemetry unavailable.']
 report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
 for n in ['iso','reverse','g1-comparison','g2-comparison']:report=report.replace(f']({n}.png)',f'](http://127.0.0.1:8734/separator-g3/{version}/{n}.png)')
 (doc/'REVIEW.md').write_text(report)
 with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for n in artifacts+['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
  for n in sources:z.write(ROOT/n,n)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Separator G3 · Dense-medium cyclone</title><style>body{background:#252320;color:#eee8df;font:16px/1.55 system-ui;max-width:1600px;margin:28px auto;padding:0 24px}a{color:#ecc6a4}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}article{background:#38312c;padding:12px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:20px}button{background:#614637;color:white;border:1px solid #b99c86;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#81533d}@media(max-width:750px){.row{grid-template-columns:1fr}}</style><h1>Separator · G3 · TL4</h1><p>A tilted dense-medium cyclone separates the conditioned feed. Two drain-and-rinse screens clean the products; a wet magnetic drum recovers magnetite for reuse. Shared satin steel, polished working surfaces and clean metallurgy-blue panels, with TL4 yellow guards and rails.</p><p>8×6m footprint · 8.4m maximum height · fixed edge connections.</p>'''
 html+=f'<p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering notes</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p><div class="row">'
 for title,n in [('G1 · TL1–2 · no concrete pad','g1-comparison'),('G2 · TL3 · pulsating jig','g2-comparison'),('G3 · TL4 · dense-medium cyclone','iso')]:html+=f'<article><h2>{title}</h2><a href="{version}/{n}.png"><img alt="{title}" src="{version}/{n}.png"></a></article>'
 html+='</div><h2>Inspect</h2>'
 for title,n in [('Isometric','iso'),('G1 comparison','g1-comparison'),('G2 comparison','g2-comparison'),('Reverse','reverse'),('East','east'),('Cyclone','cyclone'),('Product chutes','products'),('Feed mechanism','feed'),('Medium recovery','settler'),('Cutaway','cutaway'),('Magnetic drum','drum'),('Medium LOD','lod-medium'),('Far LOD','lod-far')]:html+=f'<button aria-pressed="{str(n=="iso").lower()}" onclick="mode(\'{n}\',this)">{title}</button>'
 html+=f'<img id="inspect" alt="Separator inspection view" src="{version}/iso.png"><p>Staged for visual review. Static ore configuration. Operating animation, recipe-swapped coal routing, column form and gameplay integration remain pending. All three grades retain the same five connection points. Future blue input/orange output glow is reserved for the player overlay; it is not baked into this asset.</p><script>function mode(name,button){{document.getElementById("inspect").src="{version}/"+name+".png";document.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b===button));}}</script></html>'
 (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
