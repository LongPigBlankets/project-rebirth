#!/usr/bin/env python3
"""Publish the complete Forge G1–G3 appearance ladder and reproducible G3 source."""
import argparse,json,shutil,subprocess,zipfile
from pathlib import Path
from asset_provenance import digest
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--captures',required=True);a=p.parse_args()
    stage=Path(a.stage).resolve();captures=Path(a.captures).resolve();doc=ROOT/'docs/asset-workflow/reviews/forge-g3'
    dest=ROOT.parent/'review/water-system/forge-g3';version='g3-'+stage.name;media=dest/version;media.mkdir(parents=True,exist_ok=True)
    read=lambda p:json.loads(p.read_text())
    spec=read(doc/'scoped-contract.json');metrics=read(stage/'metrics.json');geometry=read(stage/'geometry-checks.json');guards=read(stage/'retained-surfaces.json');review=read(captures/'review-checks.json')
    assert geometry['passed'] and review['passed'] and all(v['unchanged'] and v['brick_materials']==0 for v in guards.values())
    for lod,m in metrics.items():assert m['triangles']<=spec['budget'][lod] and m['surfaces']<=spec['budget']['surfaces']
    for grade,path in [(1,'.asset-image/forge-g1/v4'),(2,'.asset-image/forge-g2/v9')]:
        approval=read(ROOT/f'docs/asset-workflow/reviews/forge-g{grade}/approval.json')
        for n,h in approval['artifact_hashes'].items():assert digest(ROOT/path/n)==h
    sources=['tools/blender/vaulted_rooflight.py','tools/blender/modern_workshop_builder.py','tools/blender/advanced_workshop_builder.py','tools/blender/forge_g3_builder.py','tools/blender/forge_extraction.py','tools/blender/forge_chimney.py','tools/blender/fabricated_ducts.py','tools/blender/workshop_mesh.py','tools/blender/pipe_shapes.py','tools/blender/curved_shapes.py','tools/blender/industrial_finishes.py','tools/blender/contract_checks.py','tools/blender/tokens.py','tools/asset_contract.py','tools/asset_provenance.py','tools/package_forge_g3_review.py','tests/forge_g3_review.gd','scripts/workshop_factory.gd','scripts/module_assembly.gd','scripts/workshop_attachment_visual.gd','scripts/asset_contract.gd','scripts/building_finish.gd','scripts/lighting_controller.gd','data/catalog/style_tokens.json','data/catalog/workshop_room_ladders.json','data/catalog/workshop_attachment_contracts.json',spec['base_source']]
    sources += [f'docs/asset-workflow/reviews/forge-g{i}/approval.json' for i in [1,2]]
    sources += ['docs/asset-workflow/reviews/forge-g3/'+n for n in ['scoped-contract.json','ENGINEERING.md']]
    sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/materials/industrial').glob('*.png')]
    sources += [str(p.relative_to(ROOT)) for p in (ROOT/'assets/buildings/steelworks/chamber').glob('process_chamber_industrial_Pilot_Chamber_Refractory_*.png')]
    hosts=['.asset-image/workshop-g2/v3/workshop.glb','.asset-image/workshop-g3/v4/modern_workshop.glb','.asset-image/workshop-g4/v4/advanced_workshop_g4.glb']
    versions={}
    for name,exe in [('blender','/Applications/Blender.app/Contents/MacOS/Blender'),('godot','/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot')]:
        r=subprocess.run([exe,'--version'],capture_output=True,text=True,check=True);versions[name]={'version':r.stdout.splitlines()[0],'executable_sha256':digest(exe)}
    artifacts=['workshop_room_forge_g3.blend','workshop_room_forge_g3.glb','metrics.json','geometry-checks.json','retained-surfaces.json']
    manifest={'asset_id':spec['id'],'grade':3,'supported_tech_levels':[5],'status':'staged appearance review; not game installed','source_hashes':{n:digest(ROOT/n) for n in sources},'host_hashes':{n:digest(ROOT/n) for n in hosts},'tool_versions':versions,'artifact_hashes':{n:digest(stage/n) for n in artifacts},'render_hashes':{p.name:digest(p) for p in captures.glob('*.png')},'metrics':metrics,'geometry':geometry,'retained_surfaces':guards,'review':review,'animation':'Static articulated geometry only','reviewer':'Parent author, not independent; no child agents','usage_note':'Unavailable token telemetry is recorded as null.'}
    (doc/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    for f in captures.glob('*.png'):shutil.copy2(f,media/f.name)
    for n in artifacts:shutil.copy2(stage/n,media/n)
    for n in ['manifest.json','scoped-contract.json','ENGINEERING.md','usage.jsonl']:shutil.copy2(doc/n,media/n)
    shutil.copy2(captures/'review-checks.json',media/'review-checks.json')
    md=['# Forge Room ladder — G3 / TL5 review','','| G1 / TL2 / approved | G2 / TL3–4 / approved | G3 / TL5 / review |','|---|---|---|','| ![G1](g1.png) | ![G2](g2.png) | ![G3](standalone.png) |','','G3 contains no brick. Advanced Workshop-style vaulted skylight beside the shared wall, with a real roof opening and metal curb/ribs. Three connected pickups at furnace/press/quench, overhead header and wider stack collector. Metal wall framing and cladding, full metal exhaust stack, an electrically heated ceramic-lined chamber with lifting door, and electronically controlled hydraulic press. Same 4×4m plot, floor and mount; same 8.4m stack limit.','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
    for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
    cost=review['runtime'];md += ['',f'{sum(v["checks"] for v in geometry["lods"].values()):,} scoped Blender checks and {review["checks"]} Godot checks pass. Approved G1/G2 output hashes verified.',f'Visible draw-call delta: {cost["visible_draw_call_delta"]}; scene frame p50 {cost["scene_frame_p50_ms"]:.2f} ms / p95 {cost["scene_frame_p95_ms"]:.2f} ms. Compatibility scene measurement includes scene/vsync, not isolated GPU cost.','','Static review: separate PressRam and FurnaceDoor groups are not operating animations. Gameplay services, placement and research integration remain separate. Author review, not independent review.']
    report='\n'.join(md)+'\n';(media/'REVIEW.md').write_text(report)
    (doc/'REVIEW.md').write_text(report.replace('](g1.png)',f'](http://127.0.0.1:8734/forge-g3/{version}/g1.png)').replace('](g2.png)',f'](http://127.0.0.1:8734/forge-g3/{version}/g2.png)').replace('](standalone.png)',f'](http://127.0.0.1:8734/forge-g3/{version}/standalone.png)'))
    with zipfile.ZipFile(media/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for n in artifacts+['manifest.json','scoped-contract.json','ENGINEERING.md','REVIEW.md','usage.jsonl','review-checks.json']:z.write(media/n,n)
        for n in sources:z.write(ROOT/n,n)
    def card(title,name):return f'<article><h2>{title}</h2><a href="{version}/{name}.png"><img alt="{title}" src="{version}/{name}.png"></a></article>'
    def button(label,name,pressed=False):return f'<button aria-pressed="{str(pressed).lower()}" onclick="mode(\'{name}\',this)">{label}</button>'
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Forge G3 · TL5</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;max-width:1600px;margin:28px auto;padding:0 24px}a{color:#acddbf}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.pair{display:grid;grid-template-columns:1fr 1fr;gap:18px}article{background:#25382d;padding:12px}img{width:100%;display:block}#inspect{max-height:82vh;object-fit:contain;background:#afc6b4}h2{font-size:20px}.note{background:#45432c;padding:14px}button{background:#345747;color:white;border:1px solid #87a792;padding:10px 16px;margin:0 8px 10px 0;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#527e62}@media(max-width:750px){.row,.pair{grid-template-columns:1fr}}</style><h1>Forge Room · G3 · TL5</h1><p>A curved skylight beside the shared workshop wall uses the Advanced Workshop glazing and metal-rib style. Three roof ducts feed a supported overhead header and a wider flanged collector with an access cover and damper actuator. All-metal chimney and wall panels. Electric reheat chamber with a lifting door, ceramic-supported heating elements, press side guards and electronic controls. No brick. The footprint, doorway, foundations and chimney height carry through from the approved grades.</p>'''
    html+=f'<p><a href="{version}/REVIEW.md">Checks and cost</a> · <a href="{version}/ENGINEERING.md">Engineering</a> · <a href="{version}/scoped-contract.json">Scoped JSON</a> · <a href="{version}/source-and-glb.zip">Blender + GLB</a></p>'
    html+='<div class="row">'+card('G1 · TL2 · approved','g1')+card('G2 · TL3–4 · approved','g2')+card('G3 · TL5 · review','standalone')+'</div><h2>Inspect G3</h2><p>'
    html+=''.join(button(label,name,name=='skylight') for label,name in [('Skylight and roof','skylight'),('Mounted on Advanced Workshop','mounted-g4'),('Roof pipes and collector','roof-ducts'),('Reverse pipe view','roof-ducts-rear'),('Roof cutaway','cutaway'),('Electric furnace and door','furnace'),('Press and controls','press'),('All-metal chimney','chimney'),('Mounted on Modern Workshop','mounted-g3')])
    html+=f'</p><img id="inspect" alt="Forge G3 inspection view" src="{version}/skylight.png"><h2>Equipment progression</h2><div class="row">'+card('G1 · hand forge','g1-cutaway')+card('G2 · powered forge','g2-cutaway')+card('G3 · controlled electric forge','cutaway')+'</div><h2>Workshop fit</h2><div class="row">'+card('Workshop G2 chassis','mounted-g2')+card('Modern Workshop G3 chassis','mounted-g3')+card('Advanced Workshop G4 chassis','mounted-g4')+'</div><div class="pair">'+card('Reverse view and service panels','blower')+card('Doorway and host collar','door-collar')+'</div>'
    html+='<p class="note">G3 is staged for appearance review. The door and ram are separate geometry groups; working animation and game integration are separate. G1 and G2 remain approved.</p>'
    html+=f"<script>function mode(name,button){{document.getElementById('inspect').src='{version}/'+name+'.png';document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b===button));}}</script></html>"
    (dest/'index.html').write_text(html);print(dest/'index.html')

if __name__=='__main__':main()
