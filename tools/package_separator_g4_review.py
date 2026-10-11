#!/usr/bin/env python3
"""Package a scoped standalone Separator G4 review and source provenance."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
 stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/separator-g4';dest=ROOT.parent/'review/water-system/separator-g4';version='g4-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
 read=lambda p:json.loads(p.read_text());spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');review=read(captures/'review-checks.json')
 assert geometry['passed'] and review['passed'];assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
 for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
 sources=['tools/blender/'+n for n in ['separator_g4_builder.py','review_render.py','reflection_environment.py','separation_shapes.py','workshop_mesh.py','mechanical_shapes.py','forge_extraction.py','fabricated_ducts.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
 sources += ['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_separator_g4_review.py','tests/separator_g4_review.gd','scripts/workshop_factory.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','scripts/asset_contract.gd','data/catalog/style_tokens.json',spec['base_source']]
 sources += ['docs/asset-workflow/reviews/separator-g4/'+n for n in ['scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/buildings/storage').glob('timber_storage_Storage_Timber_*.png')]
 td=read(ROOT/'data/catalog/style_tokens.json')
 for token in ['Shared_Brick','Shared_BlueShell']:
  prefix=td['materials'][token].get('texture_set')
  if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
 sources += [spec['previous_artifact'],spec['second_artifact'],spec['first_artifact'],'docs/asset-workflow/reviews/separator-g3/scoped-contract.json','tools/test_separator_upgrade_contract.py','docs/asset-workflow/batches/modules-2/briefs/separation.json']
 sources=sorted(set(sources));versions={}
 for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
  r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
 artifacts=['separator_g4.blend','separator_g4.glb','metrics.json','geometry-checks.json','endpoints.json']
 manifest={'asset_id':spec['id'],'grade':4,'tech_level':5,'status':'staged standalone appearance review; not approved or game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{p.name:digest(p) for p in captures.glob('*.png')},'metrics':metrics,'geometry':geometry,'review':review,'animation':'Static rest pose only; named groups are not working animation','reviewer':'Parent author; no independent or child-agent review','usage_note':'Unavailable token telemetry is null, not zero.'}
 (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
 for n in artifacts:shutil.copy2(stage/n,media/n)
 for n in ['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
 shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
 titles=[('G1 · TL1–2','g1-comparison'),('G2 · TL3','g2-comparison'),('G3 · TL4','g3-comparison'),('G4 · TL5','iso')]
 summary='Four mechanical flotation cells, conditioning tower, twin pressure-filter presses and powered cake conveyors. 8×10m footprint: unchanged 8m width, two extra 2m tiles of length. Growth is northward.'
 interfaces='Both bulk product chutes and the wastewater outlet retain their G3 world positions, heights and identities. The side water inlet also stays fixed. The feed inlet moves 4m north and requires reconnection. The extra northern rows must be clear before upgrading; gameplay enforcement remains pending.'
 limit='Staged static appearance review. Operating animation, recipe switching, process-column slot form and gameplay integration remain pending. The pressure-filter pose is closed; batch plate opening and cake release are not animated. Author review only.'
 md=['# Separator G4 · TL5 · Froth flotation and filtration','','| '+' | '.join(t for t,n in titles)+' |','|---|---|---|---|','| '+' | '.join(f'![{t}]({n}.png)' for t,n in titles)+' |','',summary,'',interfaces,'','| LOD | Triangles | Surfaces |','|---|---:|---:|']
 for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
 c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks; {review["checks"]} Godot checks passed. Upgrade contract tested at all four rotations.',f'Visible draw-call delta {c["visible_draw_call_delta"]}; scene p50 {c["scene_frame_p50_ms"]:.2f}ms / p95 {c["scene_frame_p95_ms"]:.2f}ms, including vsync. Not isolated GPU cost.','',limit,'','[Engineering](ENGINEERING.md) · [Scoped contract](scoped-contract.json) · [Blender + GLB](source-and-glb.zip)']
 report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
 for title,n in titles:report=report.replace(f']({n}.png)',f'](http://127.0.0.1:8734/separator-g4/{version}/{n}.png)')
 (doc/'REVIEW.md').write_text(report)
 with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for n in artifacts+['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
  for n in sources:z.write(ROOT/n,n)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Separator G4 · Froth flotation</title><style>body{background:#252320;color:#eee8df;font:16px/1.55 system-ui;max-width:1760px;margin:28px auto;padding:0 24px}a{color:#ecc6a4}.row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}article{background:#38312c;padding:10px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:20px}button{background:#614637;color:white;border:1px solid #b99c86;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#81533d}@media(max-width:800px){.row{grid-template-columns:repeat(2,1fr)}}</style><h1>Separator · G4 · TL5</h1>'''
 html+=f'<p>{summary}</p><p>{interfaces}</p><p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering notes</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p><h2>G1–G4 · same camera scale</h2><div class="row">'
 for title,n in titles:html+=f'<article><h2>{title}</h2><a href="{version}/{n}.png"><img alt="{title}" src="{version}/{n}.png"></a></article>'
 html+='</div><h2>Inspect G4</h2>'
 for title,n in [('Isometric','iso'),('Reverse','reverse'),('East / outputs','east'),('Flotation cells','cells'),('Filter presses','presses'),('Feed preparation','feed'),('Output chutes','products'),('Cutaway','cutaway'),('Medium LOD','lod-medium'),('Far LOD','lod-far'),('Blender layout','blender-top'),('Blender isometric','blender-sw')]:html+=f'<button aria-pressed="{str(n=="iso").lower()}" onclick="mode(\'{n}\',this)">{title}</button>'
 html+=f'<img id="inspect" alt="Separator G4 inspection view" src="{version}/iso.png"><p>{limit}</p><script>function mode(name,button){{document.getElementById("inspect").src="{version}/"+name+".png";document.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b===button));}}</script></html>'
 (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
