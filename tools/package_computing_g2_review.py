#!/usr/bin/env python3
"""Stage the Computing G2 review with reproducible Blender/GLB source and measured cost."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
    stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/computing-g2'
    dest=ROOT.parent/'review/water-system/computing-g2';version='g2-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
    read=lambda p:json.loads(p.read_text())
    spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');guards=read(stage/'retained-surfaces.json');review=read(captures/'review-checks.json')
    assert geometry['passed'] and review['passed'] and all(v['unchanged'] for v in guards.values())
    assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
    for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
    sources=['tools/blender/'+n for n in ['mechanical_shapes.py','computing_g2_builder.py','electrical_shapes.py','modern_room_shell.py','laboratory_shapes.py','vaulted_rooflight.py','forge_extraction.py','forge_chimney.py','fabricated_ducts.py','workshop_mesh.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
    sources += ['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_computing_g2_review.py','tests/computing_g2_review.gd','scripts/workshop_factory.gd','scripts/module_assembly.gd','scripts/workshop_attachment_visual.gd','scripts/asset_contract.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','data/catalog/style_tokens.json','data/catalog/workshop_room_ladders.json','data/catalog/workshop_attachment_contracts.json',spec['base_source'],'docs/asset-workflow/reviews/computing-g1/scoped-contract.json','docs/asset-workflow/reviews/computing-g1/approval.json','docs/asset-workflow/reviews/electrical-g1/scoped-contract.json','docs/asset-workflow/reviews/electrical-g1/approval.json','docs/asset-workflow/reviews/mechanical-g2/approval.json']
    sources += ['docs/asset-workflow/reviews/computing-g2/'+n for n in ['scoped-contract.json','ENGINEERING.md']]
    sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
    sources += [str(p.relative_to(ROOT)) for pattern in ['process_chamber_industrial_Pilot_Chamber_Brick_*.png','process_chamber_industrial_Pilot_Chamber_BlueShell_*.png'] for p in (ROOT/'assets/buildings/steelworks/chamber').glob(pattern)]
    sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/buildings/storage').glob('timber_storage_Storage_Timber_*.png')]
    # Include the exact Shared_Brick map paths, irrespective of legacy capitalization.
    token_data=read(ROOT/'data/catalog/style_tokens.json')
    for token in ['Shared_Brick','Shared_BlueShell']:
        prefix=token_data['materials'][token].get('texture_set')
        if prefix:sources += [str(p.relative_to(ROOT)) for p in (ROOT/Path(prefix).parent).glob(Path(prefix).name+'*.png')]
    sources=sorted(set(sources))
    hosts=['.asset-image/workshop-g2/v3/workshop.glb','.asset-image/workshop-g3/v4/modern_workshop.glb','.asset-image/workshop-g4/v4/advanced_workshop_g4.glb']
    versions={}
    for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
        r=subprocess.run([exe,'--background' if name=='blender' else '--headless','--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
    artifacts=['workshop_room_hpc.blend','workshop_room_hpc.glb','metrics.json','geometry-checks.json','retained-surfaces.json']
    manifest={'asset_id':spec['id'],'grade':2,'supported_tech_levels':[5],'status':'staged appearance review; not game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'host_hashes':{n:digest(ROOT/n) for n in hosts},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{p.name:digest(p) for p in captures.glob('*.png')},'metrics':metrics,'geometry':geometry,'retained_surfaces':guards,'review':review,'animation':'Static rest pose; named fans and doors are not working animation','reviewer':'Parent author; no independent/child agent review','usage_note':'Unavailable token telemetry is null, not zero.'}
    (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    shutil.copy2(ROOT.parent/'review/water-system/computing-g1/g1-v4/room.png',media/'approved-g1.png')
    for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
    for n in artifacts:shutil.copy2(stage/n,media/n)
    for n in ['manifest.json','scoped-contract.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
    shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
    md=['# HPC Room G2 · TL5','','| Exterior | Equipment cutaway |','|---|---|','| ![Exterior](room.png) | ![Cutaway](cutaway.png) |','','Three dense HPC racks, paired coolant manifolds, glazed coolant distribution unit with twin pumps and plate exchanger, flat displays and four-fan roof heat rejection. Civic cream and shared metal finishes. Same 4×4 m plot, .30 m floor, 3.6 m height and workshop mount.','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
    for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
    c=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks; {review["checks"]} Godot checks pass.',f'Visible draw-call delta: {c["visible_draw_call_delta"]}; scene frame p50 {c["scene_frame_p50_ms"]:.2f}ms / p95 {c["scene_frame_p95_ms"]:.2f}ms. Compatibility scene including vsync, not isolated GPU cost.','','Author reviewed exterior, cutaway, rack access, roof connections and mounted workshop views. Named groups are static; door/fan animation, HVAC sizing and gameplay integration are not claimed.','No independent agent review. Owner appearance review pending. Usage telemetry unavailable; null is not zero.']
    report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
    for name in ['room','cutaway']:report=report.replace(f']({name}.png)',f'](http://127.0.0.1:8734/computing-g2/{version}/{name}.png)')
    (doc/'REVIEW.md').write_text(report)
    with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for n in artifacts+['manifest.json','scoped-contract.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
        for n in sources:z.write(ROOT/n,n)
    def card(title,name):return f'<article><h2>{title}</h2><a href="{version}/{name}.png"><img alt="{title}" src="{version}/{name}.png"></a></article>'
    html='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>HPC G2 · TL5</title><style>body{background:#252320;color:#eee8df;font:16px/1.55 system-ui;max-width:1600px;margin:28px auto;padding:0 24px}a{color:#ecc6a4}.row{display:grid;grid-template-columns:repeat(2,1fr);gap:14px}.hosts{grid-template-columns:repeat(3,1fr)}article{background:#38312c;padding:12px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:20px}.note{background:#493b2d;padding:14px}button{background:#614637;color:white;border:1px solid #b99c86;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#81533d}@media(max-width:750px){.row{grid-template-columns:1fr}}</style><h1>Computing · G2 · TL5</h1><p>A liquid-cooled HPC room: three dense compute racks, paired coolant headers, visible distribution pumps and heat exchanger, flat displays and a four-fan roof cooling skid. Rows of green and red rack lights are visible through the windows, with wall screens beside the doors. Vent grilles line both walls below the windows, with paired clipped service pipes above. Cream civic enamel, shared steel finishes and clear viewing panes. The TL5 second grade of the approved Computing chain.</p><p>Same 4×4 m plot, .30 m floor, 3.6 m height and workshop doorway. Rack service faces point into the clear central aisle; vented backs face the viewing wall.</p>'
    html+=f'<p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p>'
    html+='<div class="row">'+card('G1 · approved','approved-g1')+card('G2 · HPC','room')+'</div><h2>Inspect</h2>'
    for label,name in [('Exterior','room'),('Viewing wall','side'),('Equipment cutaway','cutaway'),('Rack service faces','racks'),('Flat displays','console'),('Cooling window','cooling-window'),('Coolant distribution unit','coolant-unit'),('Roof plant','roof-equipment'),('Roof cutaway','roof-cutaway'),('Rear workshop doorway','rear'),('Medium LOD','medium-lod'),('Far LOD','far-lod')]:
        html+=f'<button aria-pressed="{str(name=="room").lower()}" onclick="mode(\'{name}\',this)">{label}</button>'
    html+=f'<img id="inspect" alt="Computing G2 inspection view" src="{version}/room.png"><h2>Workshop fit</h2><div class="row hosts">'+card('Workshop G2','mounted-g2')+card('Modern Workshop G3','mounted-g3')+card('Advanced Workshop G4','mounted-g4')+'</div><p class="note">Appearance review. Static fans and doors; cutaway panels are hidden only for inspection. No working cooling simulation or gameplay installation yet.</p>'
    html+=f"<script>function mode(name,button){{document.getElementById('inspect').src='{version}/'+name+'.png';document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b===button));}}</script></html>"
    (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
