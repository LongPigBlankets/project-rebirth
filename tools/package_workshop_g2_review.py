#!/usr/bin/env python3
"""Package the owner-requested G2 roof and four-slot shell, leaving live assets untouched."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.asset-image/workshop-g2';STAGE=BASE/'v3';PREVIEW=BASE/'preview-v3'
DOC=ROOT/'docs/asset-workflow/reviews/workshop-g2';OUT=ROOT.parent/'review/water-system/workshop-g2';DEST=OUT/'g2-v3';CAPTURE=Path('/tmp/workshop-g2-final')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    report=read(PREVIEW/'preview-report.json');assert report['passed']
    source=read(STAGE/'source-manifest.json');assert not verify_sources(source,ROOT)
    geometry=read(STAGE/'g2-geometry-checks.json');assert geometry['passed']
    digest=sha(STAGE/'workshop.glb');assert digest in report['installed_in_copy'].values()
    assert sha(STAGE/'rudimentary_workshop.glb')==sha(ROOT/'.asset-image/workshop-finishes/g1-v2/rudimentary_workshop.glb')
    metrics=read(STAGE/'workshop_metrics.json')['workshop'];runtime=read(CAPTURE/'runtime.json')
    guards={lod:read(STAGE/('workshop-surfaces-'+lod+'.json')) for lod in ['near','medium','far']}
    assert all(x['geometry_preserved'] and x['retained_surfaces_preserved'] for x in guards.values())
    events=[json.loads(x) for x in (STAGE/'usage.jsonl').read_text().splitlines()]
    if not any(x.get('stage')=='review' for x in events):append_event(STAGE/'usage.jsonl',{'asset_id':'workshop','run_id':events[0]['run_id'],'stage':'review','actor':'agent','agent_id':'/root','attempt':3,'outcome':'G2 roof/slots ready for owner review; production surfaces remain above cap','usage':None,'child_agents':[],'artifacts_sha256':{'workshop.glb':digest},'notes':'Author review; no image API requests. v1 developed roof and four bays; v2 separated room centres to 4m; v3 supported downpipes and adjusted footprint-contact test for 1mm float tolerance. No grade G3/room build or gameplay integration.'})
    DEST.mkdir(parents=True,exist_ok=True)
    for p in STAGE.iterdir():
        if p.suffix in ['.blend','.json','.jsonl'] or p.name=='workshop.glb':shutil.copy2(p,DEST/p.name)
    for p in CAPTURE.iterdir():shutil.copy2(p,DEST/p.name)
    for name in ['ENGINEERING.md','scoped-contract.json']:shutil.copy2(DOC/name,DEST/name)
    shutil.copy2(PREVIEW/'preview-report.json',DEST/'preview-report.json')
    for name in report['tests']:shutil.copy2(PREVIEW/(name+'.log'),DEST/(name+'.log'))
    supplements=['tools/blender/workshop_builder.py','tools/blender/workshop_g2_shell.py','tools/blender/workshop_g2_checks.py','tools/blender/workshop_finishes.py','tools/preview_workshop_g2.py','tools/package_workshop_g2_review.py','scripts/workshop_attachment_visual.gd','tests/workshop_slots_test.gd','tests/workshop_g2_capture.gd','tests/workshop_asset_test.gd','data/catalog/workshop_attachment_contracts.json']
    manifest={'asset':'workshop','game_id':'advanced_workshop','grade':2,'status':'Pending owner appearance review; staged, not installed','glb_sha256':digest,'blend_sha256':sha(STAGE/'workshops.blend'),'source_sha256':source['source_sha256'],'supplemental_source_hashes':{n:sha(ROOT/n) for n in supplements},'g1_unchanged':True,'lods':metrics,'geometry_checks':geometry,'tests':report['tests'],'runtime':runtime,'production_surface_gate':report['production_surface_gate'],'material_guards':{lod:{k:v[k] for k in ['geometry_preserved','retained_surfaces_preserved','changed_faces']} for lod,v in guards.items()},'agent_tokens':None,'child_agents':[],'independent_review':False,'image_api_requests':0,'limits':['Original production cap 5 surfaces remains exceeded; review ceiling 14 only.','Draft sockets and removable covers are implemented visual contracts. Attachment placement, saving, recipes and research remain separate.','All-LOD sampled passage and roof/flue checks; not all-pairs collision certification.','Static kiln ember grate is decorative.','G3 and real tools/forge rooms are not built by this pass.']}
    manifest['media_sha256']={p.name:sha(p) for p in DEST.glob('*.png')}
    md=['# Workshop G2 — roof and room bays','','[Open G1–G2 comparison and bay views](http://127.0.0.1:8734/workshop-g2/).','','Same 8×8 m rectangular footprint, under 4 m height and four worker slots. Split pitched roof, raised glazed/louvred monitor, seams, gutters and supported downpipes. Four framed side bays have independently removable panels and exported room sockets.','','| LOD | Triangles | Material surfaces |','|---|---:|---:|']
    for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
    md+=['',*[v['summary'] for v in report['tests'].values()],f'{geometry["checks"]:,} scoped Blender geometry checks passed.',f'Visible draw delta: {runtime["visible_draw_call_delta"]}; scene frame p50/p95 {runtime["scene_frame_p50_ms"]}/{runtime["scene_frame_p95_ms"]} ms including scene/vsync, not isolated GPU cost.','', 'G1 GLB hash is identical to the approved version. Material-only guards preserve geometry and retained-face UV/weathering.','', '[Engineering rationale and attachment scope](ENGINEERING.md).','',*['- '+s for s in manifest['limits']]]
    for folder in [DOC,DEST]:
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(folder/'REVIEW.md').write_text('\n'.join(md)+'\n')
    shutil.copy2(STAGE/'usage.jsonl',DOC/'usage.jsonl')
    with zipfile.ZipFile(DEST/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in DEST.iterdir():
            if p.suffix in ['.glb','.blend','.json','.jsonl','.md']:z.write(p,p.name)
        for name in supplements:z.write(ROOT/name,name)
    def card(label,name):return f'<article><h2>{label}</h2><a href="g2-v3/{name}.png"><img alt="{label}" src="g2-v3/{name}.png"></a></article>'
    html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Workshop G2 · Modular roof and room bays</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:30px auto;max-width:1600px;padding:0 24px}a{color:#acddbf}.row{display:grid;grid-template-columns:1fr 1fr;gap:18px}article{background:#25382d;padding:14px}img{width:100%;display:block}.note{padding:16px;background:#45432c}h2{font-size:20px}button{background:#345747;color:white;border:1px solid #87a792;padding:10px 16px;font:inherit;cursor:pointer;margin-right:8px}button[aria-pressed=true]{background:#527e62}@media(max-width:700px){.row{grid-template-columns:1fr}}</style><h1>Workshop G2 · Roof and room bays</h1><p>Same rectangular 8×8 m footprint. A raised roof monitor, two pitched roof planes, capped seams and supported guttering distinguish G2. Four framed side bays make future tools, forge and other specialist rooms legible.</p><p><a href="g2-v3/REVIEW.md">Checks and cost</a> · <a href="g2-v3/ENGINEERING.md">Engineering and upgrade contract</a> · <a href="g2-v3/scoped-contract.json">Room sockets</a> · <a href="g2-v3/source-and-glb.zip">Blender + GLB</a></p><div class="row">'''+card('G1 · approved','g1-iso')+card('G2 · revised','iso')+'''</div><h2>Inspect the side bays</h2><p>Each 4×4 m room plot lies outside the workshop. The central entrance stays clear; four side markers preserve the future connection locations.</p><p><button id="closed" aria-pressed="true" onclick="showBay(false)">Panels fitted</button><button id="opened" aria-pressed="false" onclick="showBay(true)">Panels removed</button></p><div class="row"><article><h2>East side</h2><img id="east" alt="East side bays" src="g2-v3/entry.png"></article><article><h2>West side</h2><img id="west" alt="West side bays" src="g2-v3/iso.png"></article></div><div class="row">'''+card('Four reserved room footprints · guides only','room-footprints')+card('Reverse and monitor glazing','rear')+'''</div><h2>Original G2 → Revised G2</h2><div class="row">'''+card('Original G2','before')+card('Revised G2','iso')+'''</div><p class="note">Staged for appearance review. G1 is unchanged. The room sockets and removable covers are real exported asset components; room gameplay and the specialist room models come later. The original five-surface production cap remains exceeded and is recorded in the cost report.</p><script>function showBay(open){document.getElementById('east').src='g2-v3/'+(open?'open-bays':'entry')+'.png';document.getElementById('west').src='g2-v3/'+(open?'open-west':'iso')+'.png';document.getElementById('closed').setAttribute('aria-pressed',!open);document.getElementById('opened').setAttribute('aria-pressed',open);}</script></html>'''
    (OUT/'index.html').write_text(html);print(OUT/'index.html')
if __name__=='__main__':main()
