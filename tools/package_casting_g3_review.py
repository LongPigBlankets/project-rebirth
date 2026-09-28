#!/usr/bin/env python3
"""Package the TL5 casting candidate and matched-camera G1–G3 review."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'.asset-image/casting-g3';STAGE=BASE/'v6';PREVIEW=BASE/'preview-v4'
OUT=ROOT.parent/'review/water-system/casting-g3';DEST=OUT/'g3-v6'
DOC=ROOT/'docs/asset-workflow/reviews/casting-g3';MOTION=Path('/tmp/casting-g3-motion-v6')
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def main():
    report=read(PREVIEW/'preview-report.json');assert report['passed']
    sources=read(STAGE/'source-manifest.json');assert not verify_sources(sources,ROOT)
    checks={name:read(STAGE/(name+'.json')) for name in ['clearance','hood-checks','feed-checks']}
    assert all(v['passed'] for v in checks.values())
    digest=sha(STAGE/'casting_mould_g3.glb');assert digest in report['installed_in_copy'].values()
    motion=read(MOTION/'metrics.json');assert motion['glb_sha256']==digest and motion['frames']==576
    assert len(list(MOTION.glob('frame-*.png')))==576
    assert (MOTION/'animation.mp4').stat().st_size>10000
    metrics=read(STAGE/'casting_mould_g3_metrics.json');runtime=report['runtime']['casting_mould_g3']
    events=[json.loads(line) for line in (STAGE/'usage.jsonl').read_text().splitlines()]
    if not any(e.get('stage')=='review' for e in events):
        append_event(STAGE/'usage.jsonl',{'asset_id':'casting_mould_g3','run_id':events[0]['run_id'],'stage':'review','actor':'agent','agent_id':'/root','attempt':6,'outcome':'Ready for owner review; not installed','usage':None,'model':None,'effort':None,'child_agents':[],'artifacts_sha256':{'casting_mould_g3.glb':digest},'notes':'Author visual review, sampled mesh clearances and open feed-path checks across all LODs. 576 actual pose-contract frames. No image API calls. Initial collisions and channel obstruction repaired; no all-pairs or continuous collision claim.'})
    DEST.mkdir(parents=True,exist_ok=True)
    for p in STAGE.iterdir():
        if p.suffix in ['.glb','.blend','.json','.jsonl']:shutil.copy2(p,DEST/p.name)
    write(DOC/'scoped-brief.json',read(ROOT/'tools/candidates/casting_automated.json'))
    write(DOC/'authoritative-brief.json',next(m for m in read(ROOT/'docs/asset-workflow/batches/modules-2/briefs/mechanical_power.json')['modules'] if m['id']=='casting_mould_g3'))
    for name in ['ENGINEERING.md','scoped-brief.json','authoritative-brief.json']:shutil.copy2(DOC/name,DEST/name)
    for name in ['iso.png','pickup.png','lift.png','transfer.png','lower.png','right_pickup.png','handoff.png','pose.json','animation.mp4','metrics.json']:shutil.copy2(MOTION/name,DEST/('motion-metrics.json' if name=='metrics.json' else name))
    prior=OUT.parent/'casting-g2/g2-v14'
    for src,dst in [('g1-iso.png','g1-iso.png'),('iso.png','g2-iso.png')]:shutil.copy2(prior/src,DEST/dst)
    for view in ['sw','ne','strategy']:shutil.copy2(PREVIEW/'captures'/f'casting_mould_g3-{view}.png',DEST/f'godot-{view}.png')
    for name in report['tests']:shutil.copy2(PREVIEW/(name+'.log'),DEST/(name+'.log'))
    shutil.copy2(PREVIEW/'preview-report.json',DEST/'preview-report.json')
    supplemental=['scripts/module_pose_model.gd','tools/asset_motion.py','tests/asset_contract_test.gd','tools/test_asset_contracts.py','tests/casting_g3_review_capture.gd','tools/check_casting_g3_clearance.py','tools/check_casting_g3_hood.py','tools/check_casting_g3_feed.py','tools/package_casting_g3_review.py','docs/asset-workflow/reviews/casting-g3/ENGINEERING.md','data/catalog/ladders.json']
    limitations=['Staged asset only; no game installation or production recipes.', '20-second production cycle plus four seconds of receiving transport; illustrative timing, no faster solidification or throughput claim.', 'Inspection equipment is visual provision; no inspection decisions or utility accounting.', 'Exhaust fan is static geometry; ventilation performance is not simulated.', 'Receiving rollers and downstream payload continuation are review fixtures, not installed game transport.', 'Sampled, scoped collision and opening checks; not continuous/all-pairs certification.', 'Author review only; owner appearance approval pending. G1 production surface gate remains separate.']
    manifest={'asset':'casting_mould_g3','grade':3,'tech_level':5,'approval':'Pending owner review; staged, not installed','glb_sha256':digest,'blend_sha256':sha(STAGE/'casting_mould_g3.blend'),'source_sha256':sources['source_sha256'],'supplemental_source_hashes':{n:sha(ROOT/n) for n in supplemental},'checks':checks,'tests':report['tests'],'runtime':runtime,'motion':motion,'lods':{lod:metrics[lod] for lod in ['near','medium','far']},'agent_tokens':None,'child_agents':[],'independent_review':False,'image_api_requests':0,'attempts':['v1: initial geometry; jaw/workplate and carriage/bridge contacts found','v2: raised jaws, separated crossbeams and carriage; motion checks passed','v3: opened tundish inlet and joined branch bends; feed rays found floor thickness extending upwards','v4: corrected channel thickness; lower floor skin contacted moving inserts', 'v5: raised branch floors to clear inserts while retaining gravity fall', 'v6: removed scale disappearance; discrete full-size payload handoff with receiving roller demonstration'],'limitations':limitations,'render_notes':'G1–G3 row uses identical Godot camera, scale, noon lighting and floor. Blender alternate views are secondary geometry previews.'}
    manifest['review_artifact_hashes']={p.name:sha(p) for p in DEST.iterdir() if p.suffix in ['.png','.mp4']}
    ledger=[]
    for p in sorted(BASE.glob('v*/usage.jsonl')):ledger.extend(json.loads(line) for line in p.read_text().splitlines())
    for folder in [DOC,DEST]:
        write(folder/'manifest.json',manifest);(folder/'usage.jsonl').write_text(''.join(json.dumps(e,sort_keys=True)+'\n' for e in ledger))
    md=['# Casting G1–G3 review','','[Open comparison and animation](http://127.0.0.1:8734/casting-g3/).','','G1/G2 appearance approved. New G3 at TL5: twin independently clamped precision moulds, Cartesian transfer gantry and inspection arch. Reuses the approved fabricated G2 extraction hood. Same 6×6m site, north/south docks at 0.8m and G2’s 5.8m maximum height.','','<table><tr>'+''.join(f'<td>{label}<br><img width="420" src="http://127.0.0.1:8734/casting-g3/g3-v6/{img}"></td>' for label,img in [('G1 · approved','g1-iso.png'),('G2 · approved','g2-iso.png'),('G3 · TL5 candidate','iso.png')])+'</tr></table>','','Identical camera, scale, lighting and floor.','','| LOD | Triangles | Surfaces |','|---|---:|---:|']
    for lod in ['near','medium','far']:md.append(f'| {lod} | {metrics[lod]["triangles"]:,} | {metrics[lod]["surfaces"]} |')
    md+=['','Budgets: 45k / 25k / 13k triangles, 44 surfaces.','','## Verification','',*[f'- {v["summary"]}' for v in report['tests'].values()],*[f'- {name}: {v["checks"]:,} checks passed. {v["scope"]}' for name,v in checks.items()],f'- Runtime visible draw delta: {runtime["visible_draw_call_delta"]}. Animation scene including receiving fixture maximum: {motion["max_draws"]} draws.',f'- Paused game frame p50/p95: {runtime["frame_p50_ms"]}/{runtime["frame_p95_ms"]} ms; includes scene/vsync, not isolated asset GPU cost.','- Full two-station cycle captured in 576 actual-pose frames at 24 fps.','- Brief, builder, kit, textures, tool versions and output hashes recorded. Token counts unavailable; no child agents or image API requests.','','## Scope','',*['- '+s for s in limitations],'','[Engineering rationale and references](ENGINEERING.md).']
    for folder in [DOC,DEST]:(folder/'REVIEW.md').write_text('\n'.join(md)+'\n')
    with zipfile.ZipFile(DEST/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in DEST.iterdir():
            if p.suffix in ['.glb','.blend','.json','.jsonl','.md','.log']:z.write(p,p.name)
        for name in sorted(set(supplemental+['tools/candidates/casting_automated.json']+[n for n in sources['sources'] if n.endswith('.py')])):z.write(ROOT/name,name)
    cards=''.join(f'<article><h2>{label}</h2><a href="g3-v6/{img}"><img src="g3-v6/{img}" alt="{label}"></a><p>{desc}</p></article>' for label,img,desc in [('G1 · Approved','g1-iso.png','Open moulds, press and crane.'),('G2 · Approved','g2-iso.png','Indexed carousel, guided extractor and fabricated fume hood.'),('G3 · TL5 candidate','iso.png','Independent precision cassettes, servo gantry, inspection arch and cleaner finishes.')])
    phases=''.join(f'<article><h2>{label}</h2><a href="g3-v6/{name}.png"><img src="g3-v6/{name}.png" alt="{label}"></a></article>' for name,label in [('pickup','Pickup'),('transfer','Transfer'),('lower','Set down'),('handoff','Full-size outlet handoff')])
    (OUT/'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Casting · G1–G3</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:30px auto;max-width:1800px;padding:0 24px}a{color:#acddbf}.row{display:flex;gap:16px;overflow:auto}article{flex:1;min-width:300px;background:#25382d;padding:14px}img{width:100%;display:block}video{width:100%;max-height:850px;background:#25382d}.note{padding:16px;background:#45432c}h2{font-size:20px}</style><h1>Casting · G1–G3</h1><p>G3 at TL5 adds two independently clamped precision mould stations, an overhead Cartesian gantry and an optical inspection arch. The approved G2 hood remains a shared extraction assembly.</p><p class="note">G1/G2 appearance approved · G3 ready for review. Same 6×6m site, north/south docks at 0.8m and G2’s 5.8m headroom. Staged; not installed.</p><p><a href="g3-v6/REVIEW.md">Checks and runtime cost</a> · <a href="g3-v6/ENGINEERING.md">Engineering</a> · <a href="g3-v6/authoritative-brief.json">Brief</a> · <a href="g3-v6/manifest.json">Provenance</a> · <a href="g3-v6/source-and-glb.zip">Blender + GLB packet</a></p><div class="row">'''+cards+'''</div><p>Identical camera, scale, game lighting and floor. Click an image for full resolution.</p><h2>Open → grip → lift → transfer → set down → inspect</h2><video src="g3-v6/animation.mp4" poster="g3-v6/iso.png" controls autoplay muted loop playsinline></video><p>Both stations alternate over a 20-second illustrative cycle, followed by four seconds of downstream travel. The casting stays full-sized and continues onto a receiving roller fixture; the fixture demonstrates the visual handoff and is not part of the module footprint or installed game transport. Recipe rates and solidification are not simulated. Inspection equipment is visual provision; the extraction fan is static.</p><div class="row">'''+phases+'''</div><p><a href="g3-v6/godot-ne.png">Reverse game view</a> · <a href="g3-v6/casting_mould_g3-top.png">Overhead geometry</a> · <a href="g3-v6/casting_mould_g3-ne.png">Reverse geometry</a></p></html>''')
    print(OUT/'index.html')
if __name__=='__main__':main()
