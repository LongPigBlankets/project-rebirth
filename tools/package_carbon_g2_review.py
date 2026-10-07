#!/usr/bin/env python3
"""Package the approved G1 and new G2 at identical isometric scale."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'.asset-image/carbon-finishes';STAGE=BASE/'g2-v14';PREVIEW=BASE/'preview-g2-v3'
OUT=ROOT.parent/'review/water-system/carbon-finishes';DEST=OUT/'g2-v14'
DOC=ROOT/'docs/asset-workflow/reviews/carbon-g2'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def main():
    report=read(PREVIEW/'preview-report.json');assert report['passed']
    sources=read(STAGE/'source-manifest.json');assert not verify_sources(sources,ROOT)
    digest=sha(STAGE/'carbon_feeder_g2.glb')
    assert digest in report['installed_in_copy'].values()
    assert sha(BASE/'g1-v6/carbon_grinder.glb') in report['installed_in_copy'].values()
    apertures=read(STAGE/'aperture-checks.json');assert apertures['passed']
    for lod in ['near','medium','far']:
        assert not read(STAGE/f'carbon_feeder_g2-contacts-{lod}.json')['unexpected']
        assert all(j['shell_contact'] for j in read(STAGE/f'carbon_feeder_g2-joints-{lod}.json'))
    metrics=read(STAGE/'carbon_feeder_g2_metrics.json');runtime=read(PREVIEW/'captures/runtime.json')['carbon_feeder_g2']
    assert runtime['visible_draw_call_delta']<=70
    for name in ['carbon_feeder_g2-iso.png','carbon_feeder_g2-ne.png','carbon_feeder_g2-top.png']:assert (DEST/name).exists()
    assert (OUT/'g1-ladder/carbon_grinder-iso.png').exists()
    events=[json.loads(s) for s in (STAGE/'usage.jsonl').read_text().splitlines()]
    if not any(e.get('agent_id')=='/root' for e in events):
        append_event(STAGE/'usage.jsonl',{'asset_id':'carbon_feeder_g2','run_id':events[0]['run_id'],'stage':'review','actor':'agent','agent_id':'/root','attempt':1,'outcome':'G2 exterior, supported flow paths and actual chute apertures reviewed; ready for owner','usage':None,'model':None,'effort':None,'child_agents':[],'artifacts_sha256':{'carbon_feeder_g2.glb':digest},'notes':'Owner-requested left corner pipe joint repair. Reshaped bin inlet and mill feed for axial entries, added six hollow socket/flange joints, checked actual neck-to-shell contact in every LOD, cleared classifier neck/elbow and adjacent frame. Restored guard visibility after revised occlusion changed strict coverage. Previous versions preserved. Author review, no image API or new animation.'})
    for p in STAGE.iterdir():
        if p.suffix in ['.glb','.blend','.json','.jsonl']:shutil.copy2(p,DEST/p.name)
    for name in ['ENGINEERING.md','scoped-brief.json']:shutil.copy2(DOC/name,DEST/name)
    for view in ['sw','ne','strategy']:shutil.copy2(PREVIEW/'captures'/f'carbon_feeder_g2-{view}.png',DEST/f'godot-{view}.png')
    for name in report['tests']:shutil.copy2(PREVIEW/(name+'.log'),DEST/(name+'.log'))
    shutil.copy2(PREVIEW/'preview-report.json',DEST/'preview-report.json')
    write(DEST/'render-source.json',{'glb_sha256':digest,'renderer_sha256':sha(ROOT/'tools/blender/review_render.py'),'industry':'metallurgy','iso_scale':13,'iso_target':[0,0,3.4],'resolution':[1200,1200]})
    write(OUT/'g1-ladder/render-source.json',{'glb_sha256':sha(BASE/'g1-v6/carbon_grinder.glb'),'renderer_sha256':sha(ROOT/'tools/blender/review_render.py'),'industry':'metallurgy','iso_scale':13,'iso_target':[0,0,3.4],'resolution':[1200,1200]})
    with zipfile.ZipFile(DEST/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for p in DEST.iterdir():
            if p.suffix in ['.glb','.blend','.json','.jsonl','.md','.log']:z.write(p,p.name)
        z.write(ROOT/'tools/blender/pure_carbon_builder.py','pure_carbon_builder.py')
    manifest={'asset':'carbon_feeder_g2','approval':'G1 appearance approved; G2 pending owner review, not installed','glb_sha256':digest,'blend_sha256':sha(STAGE/'carbon_feeder_g2.blend'),'source_sha256':sources['source_sha256'],'tests':report['tests'],'apertures':apertures,'runtime':runtime,'lods':{lod:metrics[lod] for lod in ['near','medium','far']},'coverage':metrics.get('coverage'),'attempts':[{'path':str(p.relative_to(ROOT)),'passed':(p/'build-report.json').exists()} for p in sorted(BASE.glob('g2-v*'))],'agent_tokens':None,'child_agents':[],'independent_review':False,'image_api_requests':0}
    for folder in [DOC,DEST]:write(folder/'manifest.json',manifest)
    all_events=[]
    for p in sorted(BASE.glob('g2-v*/usage.jsonl')):all_events.extend(json.loads(s) for s in p.read_text().splitlines())
    (DOC/'usage.jsonl').write_text(''.join(json.dumps(e,sort_keys=True)+'\n' for e in all_events))
    md=['# Carbon Source G1 → Pure Carbon Source G2','','G1 appearance approved; G2 staged for visual review. Both grades retain the 6×6 m footprint, north 0.8 m bulk intake and south 1.2 m carbon output. G2 adds explicit electricity and nitrogen ports and requires 8.2 m headroom. No live installation or new recipes in this pass.','', '[Open the comparison](http://127.0.0.1:8734/carbon-finishes/?v=4).','','| LOD | Triangles | Total surfaces |','|---|---:|---:|']
    for lod in ['near','medium','far']:md.append(f'| {lod} | {metrics[lod]["triangles"]:,} | {metrics[lod]["surfaces"]} |')
    md+=['',f'G2 strict budgets: 44,000 / 24,000 / 11,000 triangles, 14 surfaces. Actual visible draw delta: **{runtime["visible_draw_call_delta"]}** against a cap of 70, in the real paused scene. Frame p50 / p95: {runtime["frame_p50_ms"]} / {runtime["frame_p95_ms"]} ms, including scene work and vsync; not isolated asset GPU cost.','', '## Verification','']
    md+=['- '+v['summary'] for v in report['tests'].values()]
    md+=['- 18 positive neck-to-equipment contact checks (six joints in each LOD).', '- 54 exported-mesh ray probes confirm inlet and outlet passages at all three LODs.', '- All selected process routes checked against authored meshes at each LOD; no unexpected surface intersections. Intended nozzles, branches and brackets are named. This is not full containment, all-pairs or swept-motion certification.', '- Positive inside elbow radius, bounds, fixed material docks, utility contract, source hashes, material eligibility, scoped finish guards and strict colour coverage passed.', '- Isometric, reverse and top views reviewed, plus actual Godot close and strategy captures. Both grade-row images use identical camera, lighting and scale.', '- G2 is static exterior geometry. The closed dust collector replaces G1’s open dust effect; internal motion and gameplay utilities remain separate work.', '- G1’s existing approved appearance study still has 10 surfaces against its unchanged production cap of 8. Its explicit study flag was used; G2 received no such waiver.', '- Author review only. Tokens are unavailable, not zero; no subagents or image-generation calls.', '', '## Remaining visual warnings','']
    warnings=[]
    for name in ['legibility_test','ladder_test']:
        warnings.extend(line for line in (PREVIEW/(name+'.log')).read_text().splitlines() if line.startswith('WARNING:'))
    md+=['- '+line for line in warnings]
    md+=['','The broader industry-colour warnings do not invalidate the measured G2 paint/contrast pass. G1 lacks modern hero-geometry metrics; this review does not treat overall height as a measured hero-growth score.','','<table><tr><td>G1 · Approved<br><img width="460" src="http://127.0.0.1:8734/carbon-finishes/g1-ladder/carbon_grinder-iso.png"></td><td>G2 · Review<br><img width="460" src="http://127.0.0.1:8734/carbon-finishes/g2-v14/carbon_feeder_g2-iso.png"></td></tr></table>']
    for folder in [DOC,DEST]:(folder/'REVIEW.md').write_text('\n'.join(md)+'\n')
    old=OUT/'g1-approved-review.html'
    if not old.exists():shutil.copy2(OUT/'index.html',old)
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Carbon Source · G1 → G2</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:30px auto;max-width:1680px;padding:0 24px}a{color:#acddbf}.row{display:flex;gap:18px;overflow:auto}article{flex:1;min-width:330px;background:#25382d;padding:14px}img{width:100%;display:block}video{width:100%;max-height:720px;background:#25382d}.note{padding:16px;background:#45432c}h2{font-size:20px}</style><h1>Carbon Source · G1 → Pure Carbon Source G2</h1><p>Same 6×6 m site and two material docks. G2 adds a powered elevator, enclosed mill/classifier, weighed silo and independent dust-collector tower.</p><p class="note">G1 approved. G2 ready for appearance review; not installed. G2 needs electricity, nitrogen and 8.2 m headroom. Enclosed machinery is static in this candidate.</p><p><a href="g2-v14/ENGINEERING.md">Flow and interfaces</a> · <a href="g2-v14/REVIEW.md">Checks and measured cost</a> · <a href="g2-v14/scoped-brief.json">Scoped JSON</a> · <a href="g2-v14/manifest.json">Provenance</a> · <a href="g2-v14/source-and-glb.zip">G2 Blender + GLB</a></p><div class="row"><article><h2>G1 · Carbon Source · approved</h2><a href="g1-ladder/carbon_grinder-iso.png"><img src="g1-ladder/carbon_grinder-iso.png"></a><p>Hand-operated loader and grinder; tall open vat, lumpy coal and rising dust.</p><a href="g1-approved-review.html">Approved G1 review and animation</a></article><article><h2>G2 · Pure Carbon Source · review</h2><a href="g2-v14/carbon_feeder_g2-iso.png"><img src="g2-v14/carbon_feeder_g2-iso.png"></a><p>Satin steel, dark alloy drives, metallurgy-blue enamel and shared concrete. A closed collector captures dust.</p><a href="g2-v14/godot-strategy.png">Game strategy view</a> · <a href="g2-v14/godot-sw.png">Game detail</a></article></div><p>Identical isometric camera, lighting and scale. North bulk/chute intake at 0.8 m; south carbon output at 1.2 m. The current G1 recipes accept coal and charcoal.</p><div class="row"><article><h2>G2 · Reverse / receiving chute</h2><a href="g2-v14/carbon_feeder_g2-ne.png"><img src="g2-v14/carbon_feeder_g2-ne.png"></a></article><article><h2>G2 · Top / separate flow paths</h2><a href="g2-v14/carbon_feeder_g2-top.png"><img src="g2-v14/carbon_feeder_g2-top.png"></a></article></div><h2>Approved G1 · coal flow and dust</h2><video src="g1-v6/animation.mp4" poster="g1-v6/motion-poster.png" controls muted loop playsinline></video></html>'''
    detail='<h2>Revised left-side connections</h2><p>Axial entries, hollow necks and bolted flanges. The previous version is preserved below for comparison.</p><div class="row"><article><h2>Elevator into bin</h2><img src="g2-v14/upper-joints-iso.png"></article><article><h2>Feeder into mill</h2><img src="g2-v14/lower-joints-iso.png"></article></div><div class="row"><article><h2>Previous G2</h2><img src="g2-v9/carbon_feeder_g2-iso.png"></article><article><h2>Revised G2</h2><img src="g2-v14/carbon_feeder_g2-iso.png"></article></div>'
    page=page.replace('<h2>Approved G1 · coal flow and dust</h2>',detail+'<h2>Approved G1 · coal flow and dust</h2>')
    (OUT/'index.html').write_text(page)
    print(OUT/'index.html')
if __name__=='__main__':main()
