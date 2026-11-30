#!/usr/bin/env python3
"""Package a scoped standalone Fractionating Tray G3 review and source provenance."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
 stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/fractionating-tray-g3';dest=ROOT.parent/'review/water-system/fractionating-tray-g3';version='g3-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
 read=lambda p:json.loads(p.read_text());spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');review=read(captures/'review-checks.json')
 assert geometry['passed'] and review['passed'];assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
 for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
 sources=['tools/blender/'+n for n in ['fractionating_tray_g3_builder.py','tray_shapes.py','valve_shapes.py','laboratory_shapes.py','review_render.py','reflection_environment.py','separation_shapes.py','workshop_mesh.py','mechanical_shapes.py','forge_extraction.py','fabricated_ducts.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
 sources += ['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_fractionating_tray_g3_review.py','tests/fractionating_tray_g3_review.gd','scripts/workshop_factory.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','scripts/asset_contract.gd','scripts/module_assembly.gd','data/catalog/style_tokens.json',spec['base_source']]
 sources += ['docs/asset-workflow/reviews/fractionating-tray-g3/'+n for n in ['scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
 sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/buildings/storage').glob('timber_storage_Storage_Timber_*.png')]
 td=read(ROOT/'data/catalog/style_tokens.json')
 for token in ['Shared_Brick','Shared_BlueShell']:
  prefix=td['materials'][token].get('texture_set')
  if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
 sources += ['docs/asset-workflow/batches/modules-2/briefs/process_column.json','docs/asset-workflow/reviews/fractionating-tray-g2/scoped-contract.json','docs/asset-workflow/reviews/fractionating-tray-g2/approval.json']
 sources += ['docs/asset-workflow/reviews/fractionating-tray-g1/approval.json']
 sources=sorted(set(sources));versions={}
 for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
  r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
 artifacts=['fractionating_tray_g3.blend','fractionating_tray_g3.glb','metrics.json','geometry-checks.json','endpoints.json']
 manifest={'asset_id':spec['id'],'grade':3,'tech_level':4,'status':'staged mounted section appearance review; not approved or game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'comparison_artifacts':{'previous_g3_glb':digest(ROOT/'.asset-image/fractionating-tray-g3/v3/fractionating_tray_g3.glb'),'approved_g2_glb':digest(ROOT/'.asset-image/fractionating-tray-g2/v6/fractionating_tray_g2.glb'),'approved_g1_glb':digest(ROOT/'.asset-image/fractionating-tray-g1/v4/fractionating_tray_g1.glb')},'render_hashes':{p.name:digest(p) for p in captures.glob('*.png')},'metrics':metrics,'geometry':geometry,'review':review,'animation':'Seated GLB rest pose; review-controlled 9mm valve lift only. No fluid-driven or installed gameplay animation.','reviewer':'Parent author; no independent or child-agent review','usage_note':'Unavailable token telemetry is null, not zero.'}
 (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
 for n in artifacts:shutil.copy2(stage/n,media/n)
 for n in ['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
 shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
 titles=[('G1 · TL3 · Bubble caps','g1-iso'),('G2 · TL4 · Sieve trays','g2-iso'),('G3 · TL4 · Floating valves','iso'),('G1 · Three decks','g1-cutaway'),('G2 · Five decks','g2-cutaway'),('G3 · Six decks','cutaway')]
 summary='G3 · TL4: six floating-valve decks, six domed perimeter pillars, staggered level chambers and six red-rimmed inspection hatches. Same column mount, 2.6m height, flanges and east side-draw location as G1/G2.'
 limit='Review-stage mounted section. The mixed G2/G3 fixture demonstrates mechanical fit. Valve close-ups demonstrate seated and 9mm lifted poses; full column hydraulics, individual valve control, service animation, recipes and game installation remain pending.'
 md=['# Fractionating Tray G3 · TL4 · Floating valves','','| G1 · approved | G2 · approved | G3 · for review |','|---|---|---|','| '+' | '.join(f'![{t}]({n}.png)' for t,n in titles[:3])+' |','| '+' | '.join(f'![{t}]({n}.png)' for t,n in titles[3:])+' |','',summary,'',limit,'','| LOD | Triangles | Surfaces |','|---|---:|---:|']
 for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
 c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks; {review["checks"]} Godot checks passed.',f'Visible draw-call delta {c["visible_draw_call_delta"]}; scene p50 {c["scene_frame_p50_ms"]:.2f}ms / p95 {c["scene_frame_p95_ms"]:.2f}ms, including vsync. Not isolated GPU timing.','','All LODs retain 379 valves per deck across six decks. Far LOD omits tiny retaining legs. Near/medium preserve the disc, three legs and bent travel stops. No new texture family is introduced. G1 comparison images reuse the approved capture under the same review setup.','', '[Engineering and references](ENGINEERING.md) · [Scoped JSON](scoped-contract.json) · [Blender + GLB](source-and-glb.zip)']
 report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
 for title,n in titles:report=report.replace(f']({n}.png)',f'](http://127.0.0.1:8734/fractionating-tray-g3/{version}/{n}.png)')
 (doc/'REVIEW.md').write_text(report)
 with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
  for n in artifacts+['manifest.json','scoped-contract.json','original-brief.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
  for n in sources:z.write(ROOT/n,n)
  z.write(ROOT/'.asset-image/fractionating-tray-g2/v6/fractionating_tray_g2.glb','comparison/fractionating_tray_g2.glb')
 html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fractionating Tray G3 · Valve tray</title><style>body{background:#252320;color:#eee8df;font:16px/1.55 system-ui;max-width:1600px;margin:28px auto;padding:0 24px}a{color:#ecc6a4}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}article{background:#38312c;padding:12px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:20px}button{background:#614637;color:white;border:1px solid #b99c86;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#81533d}@media(max-width:750px){.row{grid-template-columns:1fr}}</style><h1>Fractionating Tray · G3 · TL4</h1>'''
 html+=f'<p>{summary}</p><p>Shared satin steel, grey sheet cladding, chemistry-green upper collar and stainless instrument frames. A column section: no standalone foundation or ground-edge connections.</p><p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering notes</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p><div class="row">'
 for title,n in titles:html+=f'<article><h2>{title}</h2><a href="{version}/{n}.png"><img alt="{title}" src="{version}/{n}.png"></a></article>'
 html+='</div><h2>Inspect</h2>'
 for title,n in [('Closed shell','iso'),('Previous G3','before-pillars'),('Cutaway','cutaway'),('Reverse','reverse'),('Manway','manway'),('Cover removed','manway-open'),('Valve decks','tray-detail'),('Valves seated','valves-seated'),('Valves lifted 9mm','valves-lifted'),('Inspection hatches open','hatches-open'),('Downcomers','downcomers'),('Top','top'),('Mixed G2/G3 stack','stack-fixture'),('Medium LOD','lod-medium'),('Far LOD','lod-far'),('Blender isometric','blender-sw'),('Blender top','blender-top')]:html+=f'<button aria-pressed="{str(n=="cutaway").lower()}" onclick="mode(\'{n}\',this)">{title}</button>'
 html+=f'<img id="inspect" alt="Fractionating tray inspection view" src="{version}/cutaway.png"><p>{limit}</p><script>function mode(name,button){{document.getElementById("inspect").src="{version}/"+name+".png";document.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",b===button));}}</script></html>'
 (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
