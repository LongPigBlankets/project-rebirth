#!/usr/bin/env python3
"""Stage the Chemical G1 review with reproducible Blender/GLB source and measured cost."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
    stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/chemical-g1'
    dest=ROOT.parent/'review/water-system/chemical-g1';version='g1-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
    read=lambda p:json.loads(p.read_text())
    spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');guards=read(stage/'retained-surfaces.json');review=read(captures/'review-checks.json')
    assert geometry['passed'] and review['passed'] and all(v['unchanged'] for v in guards.values())
    assert digest(ROOT/spec['base_source'])==spec['base_source_sha256']
    for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
    sources=['tools/blender/'+n for n in ['chemical_side_tank.py','chemical_room_shell.py','chemical_room_builder.py','laboratory_shapes.py','vaulted_rooflight.py','forge_extraction.py','forge_chimney.py','fabricated_ducts.py','workshop_mesh.py','pipe_shapes.py','curved_shapes.py','industrial_finishes.py','shared_materials.py','masonry_uv.py','contract_checks.py','tokens.py']]
    sources += ['tools/asset_contract.py','tools/asset_motion.py','tools/asset_provenance.py','tools/package_chemical_g1_review.py','tests/chemical_g1_review.gd','scripts/workshop_factory.gd','scripts/module_assembly.gd','scripts/workshop_attachment_visual.gd','scripts/asset_contract.gd','scripts/building_finish.gd','scripts/style_tokens.gd','scripts/lighting_controller.gd','data/catalog/style_tokens.json','data/catalog/workshop_room_ladders.json','data/catalog/workshop_attachment_contracts.json',spec['base_source'],'docs/asset-workflow/reviews/forge-g1/approval.json']
    sources += ['docs/asset-workflow/reviews/chemical-g1/'+n for n in ['scoped-contract.json','ENGINEERING.md']]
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
        r=subprocess.run([exe,'--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
    artifacts=['workshop_room_chemical.blend','workshop_room_chemical.glb','metrics.json','geometry-checks.json','retained-surfaces.json']
    manifest={'asset_id':spec['id'],'grade':1,'supported_tech_levels':[2,3],'status':'staged appearance review; not game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'host_hashes':{n:digest(ROOT/n) for n in hosts},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{p.name:digest(p) for p in captures.glob('*.png')},'metrics':metrics,'geometry':geometry,'retained_surfaces':guards,'review':review,'animation':'Static rest pose; sash group is not operating animation','reviewer':'Parent author; no independent/child agent review','usage_note':'Unavailable token telemetry is null, not zero.'}
    (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
    for n in artifacts:shutil.copy2(stage/n,media/n)
    for n in ['manifest.json','scoped-contract.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
    shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
    md=['# Chemical Room G1 · TL2–3','','G1 is staged for appearance review. G2 is planned at TL4–5; it has not been built.','','| G1 exterior | G1 roof cutaway | G1 mounted on Modern Workshop |','|---|---|---|','| ![Exterior](standalone.png) | ![Cutaway](cutaway.png) | ![Mounted](mounted-g3.png) |','','4×4m plot, .30m floor, same workshop doorway. Slate bench and balance, counterweighted fume sash, cold-chemistry titration apparatus, full-height side tank, gravity-fed sink and waste receiver. Existing shared timber/dark iron/concrete; chemistry forest-green accents.','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
    for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
    cost=review['runtime'];md+=['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks and {review["checks"]} Godot checks pass.',f'Visible draw-call delta {cost["visible_draw_call_delta"]}; scene frame p50 {cost["scene_frame_p50_ms"]:.2f}ms / p95 {cost["scene_frame_p95_ms"]:.2f}ms (Compatibility scene including vsync; not isolated GPU cost).','','One thin translucent sash pane; bottles and exterior glazing remain opaque. No new real-time lights.','Static articulated geometry, not working animation or gameplay integration. Author review, no child agents. Token telemetry unavailable.']
    report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
    for name in ['standalone','cutaway','mounted-g3']:report=report.replace(f']({name}.png)',f'](http://127.0.0.1:8734/chemical-g1/{version}/{name}.png)')
    (doc/'REVIEW.md').write_text(report)
    with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for n in artifacts+['manifest.json','scoped-contract.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
        for n in sources:z.write(ROOT/n,n)
    def card(title,name):return f'<article><h2>{title}</h2><a href="{version}/{name}.png"><img alt="{title}" src="{version}/{name}.png"></a></article>'
    def button(label,name):return f'<button aria-pressed="{str(name=="side-tank").lower()}" onclick="mode(\'{name}\',this)">{label}</button>'
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chemical Room G1 · TL2–3</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;max-width:1600px;margin:28px auto;padding:0 24px}a{color:#acddbf}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}article{background:#25382d;padding:12px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:20px}.note{background:#45432c;padding:14px}button{background:#345747;color:white;border:1px solid #87a792;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#527e62}@media(max-width:750px){.row{grid-template-columns:1fr}}</style><h1>Chemical Room · G1 · TL2–3</h1><p>A timber-framed works laboratory with a pitched gable roof and slim dark extraction vent. No furnace or brickwork. Counterweighted glazed fume cabinet, slate workbench, balance and glass apparatus, full-height side tank and bench reagent bottles, gravity-fed sink and contained waste receiver. Timber boarding and dark iron with a shared concrete curb and chemistry-green accents. Same 4×4m plot and doorway as the other workshop rooms.</p><p>Confirmed ladder: G1 TL2–3 → G2 TL4–5. This review builds G1 only.</p>'''
    html+=f'<p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering and references</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p>'
    html+='<div class="row">'+card('G1 · exterior','standalone')+card('G1 · roof cutaway','cutaway')+card('G1 · mounted on Modern Workshop','mounted-g3')+'</div><h2>Inspect the room</h2><p>Equipment close-ups hide the roof and room shell so fittings and connections can be inspected.</p><p>'
    html+=''.join(button(label,name) for label,name in [('Roof cutaway','cutaway'),('Exterior close view','room'),('Fume cupboard','fume-cupboard'),('Bench and balance','bench'),('Full-height side tank','side-tank'),('Facing the workshop entrance','workshop-front'),('Water and waste','water-waste'),('Reverse cutaway','reverse-cutaway'),('Full reverse view','rear')])
    html+=f'</p><img id="inspect" alt="Chemical G1 inspection view" src="{version}/side-tank.png"><h2>Workshop fit</h2><div class="row">'+card('Workshop G2 chassis','mounted-g2')+card('Modern Workshop G3 chassis','mounted-g3')+card('Advanced Workshop G4 chassis','mounted-g4')+'</div><p class="note">Staged for appearance review. The sash is separate geometry in a static pose. Working animation, research gates and game installation are separate.</p>'
    html+=f"<script>function mode(name,button){{document.getElementById('inspect').src='{version}/'+name+'.png';document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b===button));}}</script></html>"
    (dest/'index.html').write_text(html);print(dest/'index.html')
if __name__=='__main__':main()
