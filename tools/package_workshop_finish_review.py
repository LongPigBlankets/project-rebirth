#!/usr/bin/env python3
"""Package the scoped G1 workshop material/coherence revision and attachment audit."""
import json,hashlib,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1]
STAGE=ROOT/'.asset-image/workshop-finishes/g1-v2';PREVIEW=ROOT/'.asset-image/workshop-finishes/preview-v2'
DOC=ROOT/'docs/asset-workflow/reviews/workshop-finishes';OUT=ROOT.parent/'review/water-system/workshop-finishes';DEST=OUT/'g1-v2';CAPTURE=Path('/tmp/workshop-finish-v2')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    report=read(PREVIEW/'preview-report.json');assert report['passed']
    sources=read(STAGE/'source-manifest.json');assert not verify_sources(sources,ROOT)
    geometry=read(STAGE/'workshop-geometry-checks.json');assert geometry['passed']
    guards={lod:read(STAGE/('rudimentary_workshop-surfaces-'+lod+'.json')) for lod in ['near','medium','far']}
    assert all(x['geometry_preserved'] and x['retained_surfaces_preserved'] for x in guards.values())
    digest=sha(STAGE/'rudimentary_workshop.glb');assert digest in report['installed_in_copy'].values()
    runtime=read(CAPTURE/'runtime.json');metrics=read(STAGE/'workshop_metrics.json')['rudimentary_workshop']
    events=[json.loads(s) for s in (STAGE/'usage.jsonl').read_text().splitlines()]
    if not any(x.get('stage')=='review' for x in events):
        append_event(STAGE/'usage.jsonl',{'asset_id':'rudimentary_workshop','run_id':events[0]['run_id'],'stage':'review','actor':'agent','agent_id':'/root','attempt':2,'outcome':'Ready for owner appearance review; production surface gate retained','usage':None,'child_agents':[],'artifacts_sha256':{'rudimentary_workshop.glb':digest},'notes':'Author visual review. v1 roof too light, inherited faceted grinder and floating tool board; v2 darker roof, rounder stone and supported fittings. No image API calls. Source-check assertion corrected to compare each LOD against its own original segment count.'})
    DEST.mkdir(parents=True,exist_ok=True)
    for p in STAGE.iterdir():
        if p.suffix in ['.blend','.json','.jsonl'] or p.name=='rudimentary_workshop.glb':shutil.copy2(p,DEST/p.name)
    for p in CAPTURE.iterdir():shutil.copy2(p,DEST/p.name)
    for n in ['ENGINEERING.md','scoped-contract.json']:shutil.copy2(DOC/n,DEST/n)
    shutil.copy2(PREVIEW/'preview-report.json',DEST/'preview-report.json')
    shutil.copy2(PREVIEW/'workshop_asset_test.log',DEST/'workshop_asset_test.log')
    supplements=['tools/blender/workshop_builder.py','tools/blender/workshop_finishes.py','tools/blender/workshop_finish_checks.py','tools/blender/industrial_finishes.py','tools/preview_workshop_finishes.py','tools/package_workshop_finish_review.py','tests/workshop_asset_test.gd','tests/workshop_finish_capture.gd','docs/asset-workflow/reviews/workshop-finishes/scoped-contract.json','docs/asset-workflow/reviews/workshop-finishes/ENGINEERING.md']
    manifest={'asset':'rudimentary_workshop','game_id':'workshop','grade':1,'approval':'Pending owner review; staged, not installed','glb_sha256':digest,'blend_sha256':sha(STAGE/'workshops.blend'),'source_sha256':sources['source_sha256'],'supplemental_source_hashes':{n:sha(ROOT/n) for n in supplements},'lods':metrics,'geometry_checks':geometry,'material_guards':guards,'tests':report['tests'],'runtime':runtime,'production_surface_gate':report['production_surface_gate'],'image_api_requests':0,'child_agents':[],'agent_tokens':None,'independent_review':False,'limitations':['G1 surface count 5/5/3 against production cap 4; review allowance is explicit, no automatic promotion.','Static machinery only. No new workshop-room attachment runtime or research mechanics.','Scoped support/roof checks, not exhaustive collision certification.','Godot 4.6.2 emits material cleanup diagnostics at model.free(); assertions and capture pass, including a repeat with the real renderer.','G3/room briefs require external footprint, mounting adapter and upgrade-headroom contracts before construction.']}
    manifest['media_sha256']={p.name:sha(p) for p in DEST.glob('*.png')}
    md=['# Workshop G1 material and coherence review','','[Open before/after and detail views](http://127.0.0.1:8734/workshop-finishes/).','','Shared dark iron, reclaimed iron roofing and natural abrasive stone. Retained timber and brick. Rounded wheel, bearing supports, grinder feet/tie and grounded tool-rack posts. Same 8×8 m footprint and four worker slots.','','| Before | Revised G1 |','|---|---|','| ![Before](g1-v2/before.png) | ![Revised](g1-v2/iso.png) |','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
    for lod,m in metrics.items():md.append(f'| {lod} | {m["triangles"]:,} | {m["surfaces"]} |')
    md+=['','Original triangles: 10,560 / 1,332 / 648. Revised counts remain below original 30k / 7k / 3.5k limits.',f'Godot: {report["tests"]["workshop_asset_test"]["summary"]}. Reopened Blender source: {geometry["checks"]} checks.',f'Isolated review draw delta: {runtime["visible_draw_call_delta"]}; frame p50/p95 {runtime["scene_frame_p50_ms"]}/{runtime["scene_frame_p95_ms"]} ms, including scene/vsync.', '', '[Engineering and attachment audit](ENGINEERING.md).', '', *['- '+x for x in manifest['limitations']]]
    for folder in [DOC,DEST]:
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');(folder/'REVIEW.md').write_text('\n'.join(md)+'\n')
    shutil.copy2(STAGE/'usage.jsonl',DOC/'usage.jsonl')
    with zipfile.ZipFile(DEST/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
        for p in DEST.iterdir():
            if p.suffix in ['.blend','.glb','.json','.jsonl','.md']:archive.write(p,p.name)
        for n in supplements:archive.write(ROOT/n,n)
    panels=[('Original G1','before'),('Revised G1','iso'),('Original entrance','before-entry'),('Revised entrance','entry'),('Tools and supports','detail'),('Reverse','rear'),('Strategy distance','strategy')]
    cards=''.join(f'<article><h2>{label}</h2><a href="g1-v2/{name}.png"><img alt="{label}" src="g1-v2/{name}.png"></a></article>' for label,name in panels)
    (OUT/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Workshop G1 · Material review</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:30px auto;max-width:1600px;padding:0 24px}a{color:#acddbf}.row{display:grid;grid-template-columns:1fr 1fr;gap:18px}article{background:#25382d;padding:14px}img{width:100%;display:block}.note{padding:16px;background:#45432c}h2{font-size:20px}@media(max-width:700px){.row{grid-template-columns:1fr}}</style><h1>Workshop G1 · Materials and supports</h1><p>Dark forged iron, weathered reclaimed roofing and natural grinding stone. Timber and brick retain their existing roles. The wheel is rounder, its axle has seated bearings, and the tool rack has grounded posts.</p><p>Same 8×8 m footprint, entrance and four worker slots. Matched camera and lighting for each before/after pair.</p><p class="note">Ready for appearance review; not installed. Near/medium: five material surfaces versus the current production limit of four. G2 and specialist rooms are next, one grade at a time.</p><p><a href="g1-v2/REVIEW.md">Checks and cost</a> · <a href="g1-v2/ENGINEERING.md">Workshop/attachment audit</a> · <a href="g1-v2/manifest.json">Provenance</a> · <a href="g1-v2/source-and-glb.zip">Blender + GLB</a></p><div class="row">'''+cards+'</div></html>')
    print(OUT/'index.html')
if __name__=='__main__':main()
