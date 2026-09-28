#!/usr/bin/env python3
"""Package the first carbon-source material review and the scoped G2 engineering findings."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from asset_provenance import append_event,verify_sources
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'.asset-image/carbon-finishes';STAGE=BASE/'g1-v1';PREVIEW=BASE/'preview-g1-v2'
DOC=ROOT/'docs/asset-workflow/reviews/carbon-finishes';OUT=ROOT.parent/'review/water-system/carbon-finishes'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def main():
    report=read(PREVIEW/'preview-report.json');assert report['passed']
    provenance=read(STAGE/'source-manifest.json');assert not verify_sources(provenance,ROOT)
    geometry=read(STAGE/'geometry-review.json');assert all(r['passed'] for r in geometry['checks'])
    digest=sha(STAGE/'carbon_grinder.glb');assert digest in report['installed_in_copy'].values()
    events=[json.loads(s) for s in (STAGE/'usage.jsonl').read_text().splitlines()]
    if not any(r.get('agent_id')=='/root' for r in events):
        append_event(STAGE/'usage.jsonl',{'asset_id':'carbon_grinder','run_id':events[0]['run_id'],
            'stage':'review','actor':'agent','agent_id':'/root','attempt':1,'outcome':'Author appearance review complete',
            'usage':None,'model':None,'effort':None,'child_agents':[],
            'artifacts_sha256':{'carbon_grinder.glb':digest},
            'notes':'One material build, two previews; first preview failed six assertions because the new test compared token IDs to factory names. Token lookup fixed; unchanged artifact passed. No independent reviewer or image API request.'})
    for asset in ('carbon_grinder','carbon_chamber_adapter'):
        for lod in ('near','medium','far'):
            guards=read(STAGE/(asset+'-surfaces-'+lod+'.json'))
            assert guards['geometry_preserved'] and guards['retained_surfaces_preserved']
    dest=OUT/'g1-v1'
    for f in STAGE.iterdir():
        if f.suffix in ('.glb','.blend','.json','.jsonl'):shutil.copy2(f,dest/f.name)
    for view in ('sw','ne','strategy'):shutil.copy2(PREVIEW/'captures'/('carbon_feeder-'+view+'.png'),dest/('godot-'+view+'.png'))
    shutil.copy2(PREVIEW/'preview-report.json',dest/'preview-report.json')
    shutil.copy2(PREVIEW/'carbon_asset_test.log',dest/'carbon_asset_test.log')
    with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as archive:
        for f in dest.iterdir():
            if f.suffix in ('.blend','.glb','.json','.jsonl','.log'):archive.write(f,f.name)
    metrics=read(STAGE/'carbon_grinder_metrics.json')
    manifest={'asset':'carbon_grinder','status':'G1 appearance ready for owner review; not installed','g2_status':'brief review only',
        'sha256':{'glb':digest,'blend':sha(STAGE/'carbon_grinder.blend'),'source':provenance['source_sha256']},
        'metrics':metrics,'geometry':geometry,'runtime':read(PREVIEW/'captures/runtime.json')['carbon_feeder'],
        'tests':report['tests'],'production_surface_gate':report['production_surface_gate'],
        'author_review':True,'independent_review':False,'agent_tokens':None,'child_agents':[],'image_api_requests':0}
    for attempt in (1,2):
        folder=BASE/f'preview-g1-v{attempt}'
        if not (folder/'usage.jsonl').exists():
            r=read(folder/'preview-report.json')
            append_event(folder/'usage.jsonl',{'asset_id':'carbon_grinder','run_id':events[0]['run_id'],
                'stage':'review' if attempt==1 else 'retry','actor':'tool','attempt':attempt,
                'outcome':r['tests']['carbon_asset_test']['summary'],'usage':None,
                'artifacts_sha256':{'carbon_grinder.glb':digest,'preview-report.json':sha(folder/'preview-report.json')},
                'notes':'Legacy preview receipt recorded during packaging; timestamp is receipt time.'})
    events={}
    for p in [STAGE/'usage.jsonl',BASE/'preview-g1-v1/usage.jsonl',PREVIEW/'usage.jsonl']:
        for line in p.read_text().splitlines():
            e=json.loads(line);events[e['event_id']]=e
    (DOC/'usage.jsonl').write_text(''.join(json.dumps(e,sort_keys=True)+'\n' for e in events.values()))
    md='''# Carbon Source G1 — shared finishes

Dark forged/cast iron replaces the all-over rusty finish. Exposed working shafts use the shared machined steel finish. Brick supports, wood grips and coal retain their existing textures, UVs and weathering. The body remains unpainted early machinery; no new texture set was generated.

[Isometric comparison](http://127.0.0.1:8734/carbon-finishes/) · [Engineering and G2 preparation](ENGINEERING.md) · [Scoped contract](scoped-contract.json)

## Validation

Both saved Blender sources exactly match their installed predecessors in vertices, faces, transforms and moving groups across all LODs. Changed-surface guards preserve every untouched face's UVs, weathering and material. North supply and south 1.2 m carbon mouth are retained. All 182 Godot checks pass, including worker-driven cranks, counter-rotating gears, idle freeze, outlet opening, bounds and LODs. Author inspected isometric, reverse and game views; no independent reviewer.

| LOD | Triangles | Production triangle limit | Surfaces | Production surface limit |
|---|---:|---:|---:|---:|
'''
    for lod,cap in [('near',16000),('medium',8000),('far',4000)]:md+=f'| {lod} | {metrics[lod]["triangles"]} | {cap} | {metrics[lod]["surfaces"]} | 8 |\n'
    md+='''
**Material consolidation remains open: 10 surfaces against the unchanged production limit of 8.** The explicit finish-study test allowance is 10; it does not approve live promotion. Runtime viewport draw delta is 53 in the paused game scene; frame intervals include vsync and are not isolated asset GPU time. Full measurements are in the manifest.

One build and two previews. The first preview failed six new material-role assertions because the test compared token IDs with factory material names. The test now resolves the registry token and the same GLB passes. Geometry was not repaired or weakened to pass. No image generation, child agents or invented token totals.

Pure Carbon Source G2 remains the next grade. Its existing brief is retained verbatim in scoped JSON; feed lifting, chemical purity versus sizing, power/inert-gas/drying provision and the taller upgrade envelope need explicit treatment before its geometry is built. No recipes or gameplay changed here.
'''
    (DOC/'REVIEW.md').write_text(md);write(DOC/'manifest.json',manifest)
    for f in DOC.iterdir():
        if f.is_file():shutil.copy2(f,OUT/f.name)
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Carbon sources · G1 finishes</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:30px auto;max-width:1600px;padding:0 24px}a{color:#acddbf}.row{display:flex;gap:18px;overflow:auto}article{flex:1;min-width:330px;background:#25382d;padding:14px}img{width:100%;display:block}.note{padding:16px;background:#45432c}h2{font-size:20px}</style><h1>Carbon Source · G1</h1><p>Dark iron structure, working-steel shafts, brick piers and wooden grips. Existing geometry and hand-driven mechanisms retained.</p><p><a href="REVIEW.md">Checks and measured costs</a> · <a href="ENGINEERING.md">Engineering / Pure Carbon Source G2</a> · <a href="manifest.json">Provenance</a> · <a href="g1-v1/source-and-glb.zip">Blender + GLBs</a></p><div class="row"><article><h2>Previous materials</h2><a href="baseline-g1/carbon_grinder-iso.png"><img src="baseline-g1/carbon_grinder-iso.png"></a></article><article><h2>G1 · Shared finishes</h2><a href="g1-v1/carbon_grinder-iso.png"><img src="g1-v1/carbon_grinder-iso.png"></a></article></div><p class="note">Appearance candidate; not installed. 182 runtime checks pass. Geometry unchanged. Material surfaces: 10 / 8 production cap; consolidation remains open.</p><div class="row"><article><h2>Reverse</h2><a href="g1-v1/carbon_grinder-ne.png"><img src="g1-v1/carbon_grinder-ne.png"></a></article><article><h2>Game view</h2><a href="g1-v1/godot-sw.png"><img src="g1-v1/godot-sw.png"></a></article></div><h2>Next · Pure Carbon Source G2</h2><p>Closed mill/classifier and product handling within the same 6 × 6 m site. The brief needs an explicit feed lift, utility supply and 8.2 m headroom requirement. Milling is not chemical purification. G2 remains planning only while G1 is reviewed.</p></html>'''
    (OUT/'index.html').write_text(page);print(OUT/'index.html')
if __name__=='__main__':main()
