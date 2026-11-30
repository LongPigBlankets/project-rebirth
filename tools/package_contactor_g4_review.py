#!/usr/bin/env python3
"""Package a scoped standalone Contactor G4 review and source provenance."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
 stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/contactor-g4';dest=ROOT.parent/'review/water-system/contactor-g4';version='g4-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
 read=lambda p:json.loads(p.read_text());spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');review=read(captures/'review-checks.json')
 assert geometry['passed'] and review['passed'];assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
 for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
 sources=['tools/blender/'+n for n in ['contactor_g4_builder.py','access_guards.py','separation_shapes.py','tray_shapes.py','vessel_heads.py','review_render.py','reflection_environment.py','workshop_mesh.py','mechanical_shapes.py','forge_extraction.py','fabricated_ducts.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
 sources += ['.asset-image/contactor-g3/v5/contactor_g3.glb','docs/asset-workflow/reviews/contactor-g3/approval.json']
 sources += ['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_contactor_g4_review.py','tests/contactor_g4_review.gd','scripts/workshop_factory.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','scripts/asset_contract.gd','data/catalog/style_tokens.json',spec['base_source']]
 sources += ['docs/asset-workflow/reviews/contactor-g4/'+n for n in ['scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/buildings/storage').glob('timber_storage_Storage_Timber_*.png')]
 td=read(ROOT/'data/catalog/style_tokens.json')
 for token in ['Shared_Brick','Shared_BlueShell']:
  prefix=td['materials'][token].get('texture_set')
  if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
 sources=sorted(set(sources));versions={}
 for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
  r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
 artifacts=['contactor_g4.blend','contactor_g4.glb','metrics.json','geometry-checks.json','endpoints.json']
 manifest={'asset_id':spec['id'],'grade':4,'tech_level':5,'supported_tech_levels':[5,5],'status':'staged standalone appearance review; not approved or game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{**{p.name:digest(p) for p in captures.glob('*.png')},**{'blender-'+p.name:digest(p) for p in (stage/'blender').glob('*.png')}},'metrics':metrics,'geometry':geometry,'review':review,'animation':'Static rest pose only; named groups are not working animation','reviewer':'Parent author; no independent or child-agent review','usage_note':'Unavailable token telemetry is null, not zero.'}
 (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
 for f in (stage/'blender').glob('*.png'):shutil.copy2(f,media/('blender-'+f.name))
 for n in artifacts:shutil.copy2(stage/n,media/n)
 for n in ['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
 shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
 md=['# Contactor G4 · TL5 · Catalytic converter','','| G3 · approved | G4 · catalytic conversion |','|---|---|','| ![G3](g3-comparison.png) | ![G4](iso.png) |','','Single converter with two catalyst beds, interbed quench, a feed-effluent exchanger and heat-fed preheater. Clean cladding, green upper shell and dome, teal viewing ports, yellow stairs and a loading davit. 6×6m plot, 11.8m envelope; all five G3 connection positions preserved.','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
 for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
 c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks; {review["checks"]} Godot checks passed.',f'Visible draw-call delta: {c["visible_draw_call_delta"]}; scene frame p50 {c["scene_frame_p50_ms"]:.2f}ms / p95 {c["scene_frame_p95_ms"]:.2f}ms. Compatibility scene with vsync; not isolated GPU cost.','','Static standalone appearance candidate. The cutaway is explanatory; normal operation uses a closed shell. Targeted pipe/shell/frame/access checks passed, but no operating animation or fluid simulation is installed. Catalyst beds are a bulk proxy with enlarged surface grains. Viewing ports and LEDs are gameplay readability concessions. Quench compatibility, heat duties, recipe eligibility and connected burner placement are not validated by this appearance build. Column placement uses the agreed generic v2-8m enclosure, not an automatic shrink of this tower. Author review; token telemetry unavailable.']
 report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
 for n in ['iso','reverse','g3-comparison']:report=report.replace(f']({n}.png)',f'](http://127.0.0.1:8734/contactor-g4/{version}/{n}.png)')
 (doc/'REVIEW.md').write_text(report)
 with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for n in artifacts+['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
  for n in sources:z.write(ROOT/n,n)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Contactor G4 · Catalytic converter</title><style>body{background:#252320;color:#eee8df;font:16px/1.55 system-ui;max-width:1600px;margin:28px auto;padding:0 24px}a{color:#ecc6a4}.row{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}article{background:#38312c;padding:12px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:20px}button{background:#614637;color:white;border:1px solid #b99c86;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#81533d}@media(max-width:750px){.row{grid-template-columns:1fr}}</style><h1>Contactor · G4 · TL5</h1><p>A TL5 catalytic converter: one tall vessel with two catalyst beds, green upper cladding and dome, teal-lit viewing ports and a top-loading davit. A feed-effluent exchanger and heat-fed preheater replace the twin-tower circulation loop. The liquid inlet supplies interbed quench; the liquid outlet drains condensate. Catalyst maintenance has its own capped nozzle.</p><p>6×6m footprint · 11.8m maximum height · all five G3 connection positions preserved.</p>'''
 html+=f'<p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering notes</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p><div class="row">'
 for title,n in [('G3 · approved','g3-comparison'),('G4 · catalytic conversion','iso')]:html+=f'<article><h2>{title}</h2><a href="{version}/{n}.png"><img alt="{title}" src="{version}/{n}.png"></a></article>'
 html+='</div><h2>Inspect</h2>'
 for title,n in [('Isometric','iso'),('Reverse','reverse'),('Front','front'),('Gas downcomer','gas-pipes'),('Preheater and heat inlet','preheater'),('Exchanger and connections','exchanger'),('Viewing ports','windows'),('Hatch and davit','top'),('Cutaway','cutaway'),('Two catalyst beds','beds'),('Interbed quench','quench'),('Medium LOD','lod-medium'),('Far LOD','lod-far'),('Blender isometric','blender-contactor_g4-iso')]:html+=f'<button aria-pressed="{str(n=="iso").lower()}" onclick="mode(\'{n}\',this)">{title}</button>'
 html+=f'<img id="inspect" alt="Contactor inspection view" src="{version}/iso.png"><p>Staged for visual review. Closed rest-pose asset; cutaways are inspection views. Operating animation, fluid behaviour and game integration remain pending.</p><script>function mode(name,button){{document.getElementById("inspect").src="{version}/"+name+".png";document.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b===button));}}</script></html>'
 (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
