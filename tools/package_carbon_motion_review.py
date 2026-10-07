#!/usr/bin/env python3
"""Package the requested taller vat and actual Godot coal/dust motion revision."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1];BASE=ROOT/'.asset-image/carbon-finishes'
STAGE=BASE/'g1-v6';PREVIEW=BASE/'preview-g1-v6'
DOC=ROOT/'docs/asset-workflow/reviews/carbon-finishes';OUT=ROOT.parent/'review/water-system/carbon-finishes';DEST=OUT/'g1-v6'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def main():
    preview=read(PREVIEW/'preview-report.json');assert preview['passed']
    source=read(STAGE/'source-manifest.json');assert not verify_sources(source,ROOT)
    geometry=read(STAGE/'geometry-review.json');assert geometry['passed']
    digest=sha(STAGE/'carbon_grinder.glb');assert digest in preview['installed_in_copy'].values()
    motion=read(DEST/'motion-metrics.json');assert motion['glb']==digest
    metrics=read(STAGE/'carbon_grinder_metrics.json')
    events=[json.loads(s) for s in (STAGE/'usage.jsonl').read_text().splitlines()]
    if not any(e.get('agent_id')=='/root' for e in events):
        append_event(STAGE/'usage.jsonl',{'asset_id':'carbon_grinder','run_id':events[0]['run_id'],
            'stage':'review','actor':'agent','agent_id':'/root','attempt':1,
            'outcome':'Taller vat and production-driven flow reviewed in Blender and Godot; ready for owner',
            'usage':None,'model':None,'effort':None,'child_agents':[],
            'artifacts_sha256':{'carbon_grinder.glb':digest,'animation.mp4':sha(DEST/'animation.mp4')},
            'notes':'Initial extension build exceeded triangles due to extra rivets; redistributed the original rows. Raised loader trestle and constrained coal to the inner wall. Reopened hidden LODs with evaluated transforms for valid support/bounds checks. Dust billboards retain instance scale and mipmaps. No independent reviewer or image generation.'})
    for f in STAGE.iterdir():
        if f.suffix in ('.blend','.glb','.json','.jsonl'):shutil.copy2(f,DEST/f.name)
    shutil.copy2(DOC/'scoped-contract.json',DEST/'scoped-contract.json')
    for name in ('carbon_model.gd','carbon_flow_visual.gd'):shutil.copy2(ROOT/'scripts'/name,DEST/name)
    for view in ('sw','ne','strategy'):shutil.copy2(PREVIEW/'captures'/('carbon_feeder-'+view+'.png'),DEST/('godot-'+view+'.png'))
    for name in ('preview-report.json','carbon_asset_test.log'):shutil.copy2(PREVIEW/name,DEST/name)
    with zipfile.ZipFile(DEST/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in DEST.iterdir():
            if p.suffix in ('.blend','.glb','.json','.jsonl','.gd','.log'):z.write(p,p.name)
    receipt={'asset':'carbon_grinder','status':'Revised appearance and motion ready; not installed','sha256':{'glb':digest,'blend':sha(STAGE/'carbon_grinder.blend'),'source':source['source_sha256'],'video':sha(DEST/'animation.mp4')},'metrics':metrics,'geometry_review':geometry,'runtime':read(PREVIEW/'captures/runtime.json')['carbon_feeder'],'motion_capture':motion,'tests':preview['tests'],'production_surface_gate':preview['production_surface_gate'],'scope':'Raised vat, lumpy coal and bounded cosmetic flow. Fixed footprint/docks and lower machinery.','agent_tokens':None,'child_agents':[],'image_api_requests':0,'independent_review':False}
    write(DOC/'manifest.json',receipt)
    all_events={}
    for p in [DOC/'usage.jsonl']+list(BASE.glob('*/usage.jsonl')):
        if p.exists():
            for line in p.read_text().splitlines():
                e=json.loads(line);all_events[e['event_id']]=e
    (DOC/'usage.jsonl').write_text(''.join(json.dumps(e,sort_keys=True)+'\n' for e in all_events.values()))
    md='''# Carbon Source G1 — taller vat, lumpy coal and dust

The cylindrical vat extends upward by **0.85 m**, with its rim at **4.20 m**. The loader rises to discharge above it; its trestle is extended to keep physical contact. The complete source fits **4.8 m** headroom. The 6×6 m footprint, north input, south 1.2 m output, brick supports and lower grinder remain fixed.

Coal has larger irregular chunks and a shallow drawdown depression. Twenty cosmetic coal instances move downward from the loading hood or inward/down into the pile. Thirty-six grey dust puffs expand upward and outward. Existing worker states drive the effect: loading, grinding or both. Paused progress freezes the pose; inactive/unoccupied machinery emits nothing. The two MultiMeshes cull beyond 55 m, cast no shadows and add no simulation, inventory or production work.

[Open the comparison and animation](http://127.0.0.1:8734/carbon-finishes/?v=2).

## Verification

430 Godot checks pass, including downward coal trajectories, upward/outward dust, pause and idle behavior, independent instances, existing drives, bounds and outlet opening. 168 Blender checks pass for unchanged lower assemblies, raised rim/throat datum, all-LOD envelope, static coal clearance and loader/trestle contact. Shared-finish UV/weathering guards still apply only to changed material faces. These are selected checks, not a complete dust-physics or all-pairs collision certification.

'''
    md+='| LOD | Triangles | Surfaces |\n|---|---:|---:|\n'
    for lod in ('near','medium','far'):md+=f'| {lod} | {metrics[lod]["triangles"]} | {metrics[lod]["surfaces"]} |\n'
    md+=f'\nStatic geometry stays below its 16,000 / 8,000 / 4,000 triangle budgets. Material consolidation remains open: 10 surfaces versus the unchanged production limit of 8. The motion adds {motion["effect_draw_delta"]} visible draw calls in the isolated capture; full game draw and frame measurements are separate in the manifest.\n'
    md+='\nThe package includes editable Blender files, GLBs and the two Godot animation scripts. The GLB alone has no dust animation. The clip is an actual Godot factory-model render with game lighting and explicitly sampled production progress. The effect is cosmetic and does not feed pollution accounting. Previous revisions and failed attempts remain preserved.\n'
    (DOC/'REVIEW.md').write_text(md)
    for p in DOC.iterdir():
        if p.is_file():shutil.copy2(p,OUT/p.name)
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Carbon Source · taller vat and coal flow</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:30px auto;max-width:1600px;padding:0 24px}a{color:#acddbf}.row{display:flex;gap:18px;overflow:auto}article{flex:1;min-width:330px;background:#25382d;padding:14px}img{width:100%;display:block}video{width:100%;max-height:760px;background:#25382d}.note{padding:16px;background:#45432c}h2{font-size:20px}</style><h1>Carbon Source · taller vat and coal flow</h1><p>Vat raised 0.85 m. Larger irregular coal, with downward feed and rising, spreading dust. The footprint and material docks stay fixed.</p><h2>Running · Godot animation</h2><video src="g1-v6/animation.mp4" poster="g1-v6/motion-poster.png" controls autoplay muted loop playsinline></video><p>Two operators shown: loading and grinding together. Dust stops when inactive; game pause freezes motion.</p><p><a href="REVIEW.md">Checks and costs</a> · <a href="ENGINEERING.md">Engineering / G2</a> · <a href="manifest.json">Provenance</a> · <a href="g1-v6/source-and-glb.zip">Blender, GLBs and animation scripts</a></p><div class="row"><article><h2>Previous vat</h2><img src="previous-v1/carbon_grinder-iso.png"></article><article><h2>Taller vat and coal pile</h2><img src="g1-v6/carbon_grinder-iso.png"></article></div><p class="note">Staged for appearance review. 430 runtime and 168 source-geometry checks pass. Material consolidation remains open: 10 / 8 production surfaces.</p><div class="row"><article><h2>Reverse</h2><img src="g1-v6/carbon_grinder-ne.png"></article><article><h2>Top / coal pile</h2><img src="g1-v6/carbon_grinder-top.png"></article></div></html>'''
    (OUT/'index.html').write_text(page);print(OUT/'index.html')
if __name__=='__main__':main()
