#!/usr/bin/env python3
"""Package a scoped standalone Fractionating Tray G4 review and source provenance."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
 stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/fractionating-tray-g4';dest=ROOT.parent/'review/water-system/fractionating-tray-g4';version='g4-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
 read=lambda p:json.loads(p.read_text());spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');review=read(captures/'review-checks.json')
 assert geometry['passed'] and review['passed'];assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
 for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
 sources=['tools/blender/'+n for n in ['fractionating_tray_g4_builder.py','tray_shapes.py','packing_shapes.py','helical_braces.py','laboratory_shapes.py','review_render.py','reflection_environment.py','separation_shapes.py','workshop_mesh.py','mechanical_shapes.py','forge_extraction.py','fabricated_ducts.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
 sources += ['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_fractionating_tray_g4_review.py','tests/fractionating_tray_g4_review.gd','scripts/workshop_factory.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','scripts/asset_contract.gd','scripts/module_assembly.gd','data/catalog/style_tokens.json',spec['base_source']]
 sources += ['docs/asset-workflow/reviews/fractionating-tray-g4/'+n for n in ['scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/buildings/storage').glob('timber_storage_Storage_Timber_*.png')]
 td=read(ROOT/'data/catalog/style_tokens.json')
 for token in ['Shared_Brick','Shared_BlueShell']:
  prefix=td['materials'][token].get('texture_set')
  if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
 sources += ['docs/asset-workflow/batches/modules-2/briefs/process_column.json','docs/asset-workflow/reviews/fractionating-tray-g2/scoped-contract.json','docs/asset-workflow/reviews/fractionating-tray-g2/approval.json']
 sources += ['docs/asset-workflow/reviews/fractionating-tray-g1/approval.json','docs/asset-workflow/reviews/fractionating-tray-g3/scoped-contract.json','docs/asset-workflow/reviews/fractionating-tray-g3/approval.json']
 sources=sorted(set(sources));versions={}
 for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
  r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
 artifacts=['fractionating_tray_g4.blend','fractionating_tray_g4.glb','metrics.json','geometry-checks.json','endpoints.json']
 manifest={'asset_id':spec['id'],'grade':4,'tech_level':5,'status':'staged mounted section appearance review; not approved or game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'comparison_artifacts':{'approved_g3_glb':digest(ROOT/'.asset-image/fractionating-tray-g3/v4/fractionating_tray_g3.glb'),'approved_g2_glb':digest(ROOT/'.asset-image/fractionating-tray-g2/v6/fractionating_tray_g2.glb'),'approved_g1_glb':digest(ROOT/'.asset-image/fractionating-tray-g1/v4/fractionating_tray_g1.glb')},'render_hashes':{p.name:digest(p) for p in captures.glob('*.png')},'metrics':metrics,'geometry':geometry,'review':review,'animation':'Static packed-section geometry and inspection lighting. No liquid curtain, operating fluid simulation or installed gameplay animation.','reviewer':'Parent author; no independent or child-agent review','usage_note':'Unavailable token telemetry is null, not zero.'}
 (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
 for n in artifacts:shutil.copy2(stage/n,media/n)
 for n in ['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
 shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
 titles=[('G1 · TL3 · Bubble caps','g1-iso'),('G2 · TL4 · Sieve trays','g2-iso'),('G3 · TL4 · Floating valves','g3-iso'),('G4 · TL5 · Structured packing','iso'),('G1 · Three decks','g1-cutaway'),('G2 · Five decks','g2-cutaway'),('G3 · Six decks','g3-cutaway'),('G4 · One packed bed','cutaway')]
 summary='G4 · TL5: one deep corrugated stainless bed beneath a trough distributor, with external spiral steel braces, chemistry-green lower cladding, white upper cladding and distributor collar, inspection glass and differential-pressure instrumentation. Same mounting interface, 2.6m mating height and east side-draw location as G1–G3.'
 limit='Appearance-review candidate. The G3/G4 fixture verifies mechanical mounting only. Live liquid flow, chassis collection/distribution, process performance, operating animation and game installation remain pending.'
 md=['# Fractionating Tray G4 · TL5 · Structured packing','','| G1 · approved | G2 · approved | G3 · approved | G4 · for review |','|---|---|---|---|','| '+' | '.join(f'![{t}]({n}.png)' for t,n in titles[:4])+' |','| '+' | '.join(f'![{t}]({n}.png)' for t,n in titles[4:])+' |','',summary,'',limit,'','| LOD | Triangles | Surfaces | Sheet pitch |','|---|---:|---:|---:|']
 for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} | {m["sheet_pitch_m"]:.2f}m |')
 c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks; {review["checks"]} Godot checks passed.',f'Visible draw-call delta {c["visible_draw_call_delta"]}; scene p50 {c["scene_frame_p50_ms"]:.2f}ms / p95 {c["scene_frame_p95_ms"]:.2f}ms, including vsync. Not isolated GPU timing.','',f'All LODs retain seven layers, six vapour risers and {metrics["near"]["drip_points"]} real drip apertures. Packing corrugations coarsen with LOD. Author visual review, not independent review. No paid image calls or new finish textures. G1/G2 images reuse their approved captures under the same review setup.','', '[Engineering and references](ENGINEERING.md) · [Scoped JSON](scoped-contract.json) · [Blender + GLB](source-and-glb.zip)']
 report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
 for title,n in titles:report=report.replace(f']({n}.png)',f'](http://127.0.0.1:8734/fractionating-tray-g4/{version}/{n}.png)')
 (doc/'REVIEW.md').write_text(report)
 with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for n in artifacts+['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
  for n in sources:z.write(ROOT/n,n)
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fractionating G4 · Structured packing</title><style>body{background:#252320;color:#eee8df;font:16px/1.55 system-ui;max-width:1750px;margin:28px auto;padding:0 24px}a{color:#ecc6a4}.row{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}article{background:#38312c;padding:10px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:18px}button{background:#614637;color:white;border:1px solid #b99c86;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#81533d}@media(max-width:750px){.row{grid-template-columns:repeat(2,1fr)}}</style><h1>Fractionating section · G4 · TL5</h1>'''
 html+=f'<p>{summary}</p><p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering notes</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p><div class="row">'
 for title,n in titles:html+=f'<article><h2>{title}</h2><a href="{version}/{n}.png"><img alt="{title}" src="{version}/{n}.png"></a></article>'
 html+='</div><h2>Inspect G4</h2>'
 for title,n in [('Closed shell','iso'),('Previous colours','previous-colours'),('Before spiral braces','before-spirals'),('Cutaway','cutaway'),('Reverse','reverse'),('Packing detail','packing-detail'),('Distributor','distributor'),('Collector','collector'),('Inspection window','instrument-detail'),('Manway','manway'),('Cover removed','manway-open'),('Top','top'),('G3/G4 stack fixture','stack-fixture'),('Medium LOD','lod-medium'),('Far LOD','lod-far'),('Blender isometric','blender-sw'),('Blender reverse','blender-ne'),('Blender top','blender-top')]:html+=f'<button aria-pressed="{str(n=="iso").lower()}" onclick="mode(\'{n}\',this)">{title}</button>'
 html+=f'<img id="inspect" alt="Fractionating G4 inspection view" src="{version}/iso.png"><p>{limit}</p><script>function mode(name,button){{document.getElementById("inspect").src="{version}/"+name+".png";document.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b===button));}}</script></html>'
 (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
