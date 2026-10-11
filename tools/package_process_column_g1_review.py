#!/usr/bin/env python3
"""Package the four G1 column states, reusable section and their review evidence."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);a=p.parse_args();stage=Path(a.stage).resolve();captures=stage/'captures'
 doc=ROOT/'docs/asset-workflow/reviews/process-column-g1';dest=ROOT.parent/'review/water-system/process-column-g1';version='g1-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
 read=lambda p:json.loads(p.read_text());spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');review=read(captures/'review-checks.json')
 assert geometry['passed'] and review['passed'];assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
 for lod,variants in metrics.items():
  for m in variants.values():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
 sources=['tools/blender/'+n for n in ['process_column_g1_builder.py','column_service_bypass.py','vessel_heads.py','tray_shapes.py','review_render.py','reflection_environment.py','separation_shapes.py','workshop_mesh.py','forge_extraction.py','fabricated_ducts.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
 sources+=['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_process_column_g1_review.py','tests/process_column_g1_review.gd','scripts/workshop_factory.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','scripts/asset_contract.gd','scripts/module_assembly.gd','data/catalog/style_tokens.json',spec['base_source']]
 docs=['scoped-contract.json','section-contract.json','bypass-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl','approval.json','approved-v10-manifest.json']
 sources+=['docs/asset-workflow/reviews/process-column-g1/'+n for n in docs]
 sources+=['docs/asset-workflow/batches/modules-2/DESIGN-RULES.md','docs/asset-workflow/batches/modules-2/briefs/process_column.json','docs/design/buildings-and-modules.md']
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
 td=read(ROOT/'data/catalog/style_tokens.json')
 for token in ['Shared_Brick','Shared_BlueShell']:
  prefix=td['materials'][token].get('texture_set')
  if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
 sources=sorted(set(sources));versions={}
 for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
  r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
 artifacts=['process_column_g1.blend','process_column_g1_filled.glb','process_column_g1_empty.glb','process_column_g1_bottom_only.glb','process_column_g1_top_only.glb','process_column_section_v2.glb','process_column_bypass_v2.glb','metrics.json','geometry-checks.json','endpoints.json']
 for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
 for variant in ['filled','empty','bottom_only','top_only']:
  for view in ['sw','ne','top']:shutil.copy2(stage/('blender-'+variant)/('process_column_g1_'+variant+'-'+view+'.png'),media/('blender-'+variant+'-'+view+'.png'))
 manifest={'asset_id':spec['id'],'grade':1,'tech_level_range':[2,3],'status':'v10 appearance approved; new lower-only and upper-only variants for owner review; not game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{p.name:digest(p) for p in media.glob('*.png')},'metrics':metrics,'geometry':geometry,'review':review,'reviewer':'Parent author; no independent/child-agent review','usage_note':'Unavailable token telemetry is null, not zero.','scope':'Static shared chassis with removable dome plus generic cylindrical sections; no operating process internals or recipe semantics.','comparison_artifacts':{'approved_empty_v10_sha256':digest(ROOT/'.asset-image/process-column-g1/v10/process_column_g1_empty.glb'),'approved_filled_v10_sha256':digest(ROOT/'.asset-image/process-column-g1/v10/process_column_g1_filled.glb')}}
 (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for n in artifacts:shutil.copy2(stage/n,media/n)
 for n in docs+['manifest.json']:shutil.copy2(doc/n,media/n)
 shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
 summary='G1 at TL2–3: the approved two-module and empty column, plus new lower-only and upper-only variants. The unused slot contains a narrow central trunk and three smaller bypass lines in place of the full cylinder. 8 m shell diameter; 13.75 m filled height including the rounded 3.5 m dome and short vent, 10 m for the open empty frame. Shared brick foundation, riveted iron frame, grey cylinders and chemistry-green bands. A supported pipe from the upper dome descends to a receiver beside the east outlet bank.'
 dimensions='1 m permanent base + 4 m lower slot + 1 m intermediary pipe bay + 4 m upper slot + 3.75 m removable dome/vent allowance. Proposed 12 × 12 m floor includes the galleries and stairs.'
 limits='One-slot variants are for appearance review; the prior two-slot G1 and empty chassis are approved. G2 (18.75 m / 3 slots) and G3 (23.75 m / 4 slots) are planned. The new 8 m section interface preserves lower socket positions; older small sections need purpose-built replacements. Process internals and game integration are pending.'
 titles=[('Two modules · approved','filled-iso'),('Lower slot only','bottom_only-iso'),('Upper slot only','top_only-iso'),('Empty · approved','empty-iso')]
 md=['# Process Column G1 · TL2–3','',summary,'',dimensions,'','| Two modules · approved | Lower slot only | Upper slot only | Empty · approved |','|---|---|---|---|','| ![Filled](filled-iso.png) | ![Lower only](bottom_only-iso.png) | ![Upper only](top_only-iso.png) | ![Empty](empty-iso.png) |','',limits,'','| LOD | Filled triangles / surfaces | Lower only | Upper only | Empty |','|---|---:|---:|---:|---:|']
 for lod,v in metrics.items():md.append("| "+lod+" | "+" | ".join(f'{v[k]["triangles"]:,} / {v[k]["surfaces"]}' for k in ["filled","bottom_only","top_only","empty"])+" |")
 c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks and {review["checks"]} Godot checks passed.',f'Filled near LOD draw-call delta: {c["visible_draw_call_delta"]}. Scene p50 {c["scene_frame_p50_ms"]:.2f} ms / p95 {c["scene_frame_p95_ms"]:.2f} ms including vsync; not isolated GPU timing.','', '[Engineering](ENGINEERING.md) · [Column contract](scoped-contract.json) · [Section contract](section-contract.json) · [Blender + GLBs + source](source-and-glb.zip)','', 'The empty variant keeps the enclosed bottom, full-height structure and intermediary plumbing. The assembled view uses two independently loaded sections mounted through the runtime API. All variants include three LODs.']
 report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
 local_report=report
 for n in ['filled-iso.png','bottom_only-iso.png','top_only-iso.png','empty-iso.png','ENGINEERING.md','scoped-contract.json','section-contract.json','source-and-glb.zip']:local_report=local_report.replace(']('+n+')','](http://127.0.0.1:8734/process-column-g1/'+version+'/'+n+')')
 (doc/'REVIEW.md').write_text(local_report)
 with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for n in artifacts+docs+['manifest.json','REVIEW.md','review-checks.json']:z.write(media/n,n)
  for n in sources:z.write(ROOT/n,n)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Process Column G1 · slot variants</title><style>body{background:#252923;color:#eef0e8;font:16px/1.55 system-ui;max-width:1650px;margin:28px auto;padding:0 24px}a{color:#b9d9aa}.row{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}article{background:#343c31;padding:10px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#b1c7b4}h2{font-size:19px}button{background:#41523d;color:white;border:1px solid #8aa57e;padding:9px 14px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#657d58}@media(max-width:1000px){.row{grid-template-columns:repeat(2,1fr)}}@media(max-width:650px){.row{grid-template-columns:1fr}}</style><h1>Process Column · G1 · TL2–3</h1>'''
 html+=f'<p>{summary}</p><p>{dimensions}</p><p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLBs</a></p><div class="row">'
 for title,n in titles:html+=f'<article><h2>{title}</h2><a href="{version}/{n}.png"><img alt="{title}" src="{version}/{n}.png"></a></article>'
 html+='</div><h2>Inspect the column</h2>'
 views=[('Lower slot only','bottom_only-iso'),('Upper slot only','top_only-iso'),('Lower-only reverse','bottom_only-reverse'),('Upper-only reverse','top_only-reverse'),('Lower bypass detail','top_only-bypass'),('Upper bypass detail','bottom_only-bypass'),('Lower-only assembled','bottom_only-assembled'),('Upper-only assembled','top_only-assembled'),('Lower-only far LOD','bottom_only-far'),('Upper-only far LOD','top_only-far'),('Blender lower-only','blender-bottom_only-ne'),('Blender upper-only','blender-top_only-ne'),('Filled isometric','filled-iso'),('Empty isometric','empty-iso'),('Filled reverse','filled-reverse'),('Empty reverse','empty-reverse'),('Stairs','stairs'),('Intermediary pipe bay','intermediary'),('Dome detail','dome-detail'),('Receiver tank','receiver-detail'),('Full pipe route','pipe-route'),('Filled top','filled-top'),('Empty top','empty-top'),('Assembled from reusable sections','assembled-iso'),('Medium LOD','lod-medium'),('Far LOD','lod-far'),('Blender filled','blender-filled-sw'),('Blender empty','blender-empty-sw'),('Blender filled reverse','blender-filled-ne'),('Blender empty reverse','blender-empty-ne')]
 for title,n in views:html+=f'<button aria-pressed="{str(n=="filled-iso").lower()}" onclick="mode(\'{n}\',this)">{title}</button>'
 html+=f'<img id="inspect" alt="Process column inspection view" src="{version}/filled-iso.png"><p>{limits}</p><script>function mode(name,button){{document.getElementById("inspect").src="{version}/"+name+".png";document.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b===button));}}</script></html>'
 (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
