#!/usr/bin/env python3
"""Package the four-slot G3 and approved G1 comparison, with review provenance."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);a=p.parse_args();stage=Path(a.stage).resolve();captures=stage/'captures'
 doc=ROOT/'docs/asset-workflow/reviews/process-column-g3';dest=ROOT.parent/'review/water-system/process-column-g3';version='g3-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
 read=lambda p:json.loads(p.read_text());spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');review=read(captures/'review-checks.json')
 assert geometry['passed'] and review['passed'];assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
 for lod,variants in metrics.items():
  for m in variants.values():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
 docs=['scoped-contract.json','section-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']
 sources=['tools/blender/'+n for n in ['process_column_g3_builder.py','process_column_hex_frame.py','process_column_g1_builder.py','column_service_bypass.py','vessel_heads.py','tray_shapes.py','review_render.py','reflection_environment.py','separation_shapes.py','workshop_mesh.py','forge_extraction.py','fabricated_ducts.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
 sources+=['tools/blender/process_column_g2_builder.py','.asset-image/process-column-g2/v6/process_column_g2_filled.glb','docs/asset-workflow/reviews/process-column-g2/scoped-contract.json']
 sources+=['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_process_column_g3_review.py','tests/process_column_g3_review.gd','scripts/workshop_factory.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','scripts/asset_contract.gd','scripts/module_assembly.gd','data/catalog/style_tokens.json',spec['base_source'],'.asset-image/process-column-g1/v12/process_column_section_v2.glb','.asset-image/process-column-g1/v12/process_column_g1_filled.glb']
 sources+=['docs/asset-workflow/reviews/process-column-g3/'+n for n in docs]
 sources+=['docs/asset-workflow/reviews/process-column-g1/'+n for n in ['scoped-contract.json','approval.json','one-slot-approval.json']]
 sources+=['docs/asset-workflow/batches/modules-2/DESIGN-RULES.md','docs/asset-workflow/batches/modules-2/briefs/process_column.json','docs/design/buildings-and-modules.md']
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
 td=read(ROOT/'data/catalog/style_tokens.json')
 for token in ['Shared_Brick','Shared_BlueShell']:
  prefix=td['materials'][token].get('texture_set')
  if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
 sources=sorted(set(sources));versions={}
 for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
  r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
 artifacts=['process_column_g3.blend','process_column_g3_filled.glb','process_column_g3_empty.glb','process_column_section_v2.glb','metrics.json','geometry-checks.json','endpoints.json']
 for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
 for variant in ['filled','empty']:
  for view in ['sw','ne','top']:shutil.copy2(stage/('blender-'+variant)/('process_column_g3_'+variant+'-'+view+'.png'),media/('blender-'+variant+'-'+view+'.png'))
 manifest={'asset_id':spec['id'],'grade':3,'tech_level_range':[5,5],'status':'G3 filled and empty for owner appearance review; not game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{p.name:digest(p) for p in media.glob('*.png')},'metrics':metrics,'geometry':geometry,'review':review,'reviewer':'Parent author; no independent/child-agent review','usage_note':'Unavailable token telemetry is null, not zero.','scope':'Static four-slot chassis, filled and empty; plain interchangeable process enclosures. No gameplay/recipe integration.'}
 (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for n in artifacts:shutil.copy2(stage/n,media/n)
 for n in docs+['manifest.json']:shutil.copy2(doc/n,media/n)
 shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
 summary='G3 at TL5: four 8 m cylindrical modules within a six-post hexagonal 20 m frame, reaching 23.75 m with the rounded dome and vent. Bright stainless cladding, 2 m half-height chemistry-green bands and a black raised dome-base rim, satin structural steel, shared concrete and a small instrument cabinet with status lights distinguish the final grade.'
 dimensions='Slot bottoms: 1 m, 6 m, 11 m and 16 m. Four-metre modules and three one-metre pipe bays. Same proposed 12 × 12 m floor, lower slot datums, service bank and receiver outlets. Six stair flights reach the four circular galleries.'
 limits='G3 filled and empty are for appearance review. Generic external enclosures and visual instrumentation only; internal process engineering, live fluid ports and game integration remain pending. G1 is approved; G2 shows the requested taller-band revision. Mixed-occupancy G3 presets are outside this pass.'
 titles=[('G1 · approved','g1-comparison'),('G2 · taller bands','g2-comparison'),('G3 · four modules','filled-iso'),('G3 · empty chassis','empty-iso')]
 md=['# Process Column G3 · TL5','',summary,'',dimensions,'','| G1 · approved | G2 · taller bands | G3 · filled | G3 · empty |','|---|---|---|---|','| ![G1](g1-comparison.png) | ![G2](g2-comparison.png) | ![G3 filled](filled-iso.png) | ![G3 empty](empty-iso.png) |','',limits,'','| LOD | Filled triangles / surfaces | Empty triangles / surfaces |','|---|---:|---:|']
 for lod,v in metrics.items():md.append('| '+lod+' | '+' | '.join(f'{v[k]["triangles"]:,} / {v[k]["surfaces"]}' for k in ['filled','empty'])+' |')
 c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks and {review["checks"]} Godot checks passed.',f'Filled near LOD draw-call delta: {c["visible_draw_call_delta"]}. Scene p50 {c["scene_frame_p50_ms"]:.2f} ms / p95 {c["scene_frame_p95_ms"]:.2f} ms; not isolated GPU timing.','', '[Engineering](ENGINEERING.md) · [Column contract](scoped-contract.json) · [Section contract](section-contract.json) · [Blender + GLBs + source](source-and-glb.zip)','', 'The assembled view uses four independently loaded sections mounted through the runtime API. Both exports include three LODs.']
 report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
 local=report
 for n in ['g1-comparison.png','g2-comparison.png','filled-iso.png','empty-iso.png','ENGINEERING.md','scoped-contract.json','section-contract.json','source-and-glb.zip']:local=local.replace(']('+n+')','](http://127.0.0.1:8734/process-column-g3/'+version+'/'+n+')')
 (doc/'REVIEW.md').write_text(local)
 with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for n in artifacts+docs+['manifest.json','REVIEW.md','review-checks.json']:z.write(media/n,n)
  for n in sources:z.write(ROOT/n,n)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Process Column G3 · TL5</title><style>body{background:#252923;color:#eef0e8;font:16px/1.55 system-ui;max-width:1650px;margin:28px auto;padding:0 24px}a{color:#b9d9aa}.row{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}article{background:#343c31;padding:10px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#b1c7b4}h2{font-size:19px}button{background:#41523d;color:white;border:1px solid #8aa57e;padding:9px 14px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#657d58}@media(max-width:750px){.row{grid-template-columns:1fr}}</style><h1>Process Column · G3 · TL5</h1>'''
 html+=f'<p>{summary}</p><p>{dimensions}</p><p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLBs</a></p><div class="row">'
 for title,n in titles:html+=f'<article><h2>{title}</h2><a href="{version}/{n}.png"><img alt="{title}" src="{version}/{n}.png"></a></article>'
 html+='</div><h2>Inspect the column</h2>'
 views=[('Filled isometric','filled-iso'),('Empty isometric','empty-iso'),('Filled reverse','filled-reverse'),('Empty reverse','empty-reverse'),('Stairs','stairs'),('Upper pipe bay','intermediary'),('Dome detail','dome-detail'),('Receiver tank','receiver-detail'),('Full pipe route','pipe-route'),('Hexagonal frame · top','blender-empty-top'),('Filled top','filled-top'),('Empty top','empty-top'),('Assembled from four sections','assembled-iso'),('Medium LOD','lod-medium'),('Far LOD','lod-far'),('Blender filled','blender-filled-sw'),('Blender empty','blender-empty-sw'),('Blender reverse','blender-filled-ne')]
 for title,n in views:html+=f'<button aria-pressed="{str(n=="filled-iso").lower()}" onclick="mode(\'{n}\',this)">{title}</button>'
 html+=f'<img id="inspect" alt="Process column inspection view" src="{version}/filled-iso.png"><p>{limits}</p><script>function mode(name,button){{document.getElementById("inspect").src="{version}/"+name+".png";document.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b===button));}}</script></html>'
 (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
