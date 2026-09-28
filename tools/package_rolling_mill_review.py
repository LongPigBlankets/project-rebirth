#!/usr/bin/env python3
"""Package the bounded G1 finish review; higher grades are historical context only."""
import hashlib
import json
import shutil
import zipfile
from pathlib import Path
from asset_provenance import append_event, verify_sources

ROOT=Path(__file__).resolve().parents[1]
DOC=ROOT/'docs/asset-workflow/reviews/rolling-mill-finishes'
OUT=ROOT.parent/'review/water-system/rolling-mill-finishes'
BASE=ROOT/'.asset-image/rolling-mill-finishes'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    stage=BASE/'g1-v2';preview=BASE/'preview-g1-v3';source=BASE/'g1-source-v2'
    report=json.loads((preview/'preview-report.json').read_text())
    provenance=json.loads((stage/'source-manifest.json').read_text())
    digest=sha(stage/'rolling_mill.glb')
    assert report['passed'] and digest in report['installed_in_copy'].values()
    assert not verify_sources(provenance,source)
    geometry=json.loads((stage/'geometry-review.json').read_text())
    assert all(c['passed'] for c in geometry['checks']) and not geometry['contacts']['unexpected']
    metrics=json.loads((stage/'rolling_mill_metrics.json').read_text())
    runtime=json.loads((preview/'captures/runtime.json').read_text())['rolling_mill']
    gate=json.loads((stage/'production-surface-gate.json').read_text())
    contract=json.loads((DOC/'scoped-contract.json').read_text())
    events=[]
    for folder in ('g1-v1','g1-v2','preview-g1-v1','preview-g1-v2','preview-g1-v3'):
        path=BASE/folder/'usage.jsonl'
        if path.exists():events.extend(json.loads(x) for x in path.read_text().splitlines())
    ledger=DOC/'usage.jsonl'
    if not ledger.exists():
        ledger.write_text(''.join(json.dumps(e,sort_keys=True)+'\n' for e in events))
        for attempt,phase,outcome in ((1,'review','Found tank brace/downpipe intersection and duplicate authored/kit fittings.'),
                                      (2,'repair','Moved brace into rear leg plane and registered authored fitting bodies.'),
                                      (2,'review','Author visual/geometry/runtime review passed; owner appearance review pending.')):
            append_event(ledger,{'asset_id':'rolling_mill','run_id':'rolling-mill-finishes-g1',
                'stage':phase,'actor':'agent','agent_id':'/root','attempt':attempt,'outcome':outcome,
                'usage':None,'model':None,'effort':None,'child_agents':[],
                'artifacts_sha256':{'rolling_mill.glb':digest} if attempt==2 else {},
                'notes':'No independent reviewer or image API calls. Token counts unavailable. First preview failed because new art_source/metalworks lacked .gdignore; preserved and corrected.'})
    dest=OUT/'finish-g1-v2';dest.mkdir(parents=True,exist_ok=True)
    for f in stage.iterdir():
        if f.suffix in ('.blend','.glb','.json','.jsonl') or f.name=='build.log':shutil.copy2(f,dest/f.name)
    for view in ('sw','ne','strategy'):shutil.copy2(preview/'captures'/('rolling_mill-'+view+'.png'),dest/('godot-'+view+'.png'))
    shutil.copy2(preview/'preview-report.json',dest/'preview-report.json')
    for name in report['tests']:shutil.copy2(preview/(name+'.log'),dest/(name+'.log'))
    shutil.copy2(ledger,dest/'usage.jsonl');shutil.copy2(DOC/'scoped-contract.json',dest/'scoped-contract.json')
    with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for f in dest.iterdir():
            if f.suffix in ('.blend','.glb','.json','.jsonl','.log'):z.write(f,f.name)
    historical=Path(contract['baseline']['path']).parent.parent
    baselines=[{'grade':g,'path':str(historical/aid/(aid+'.glb')),
        'sha256':sha(historical/aid/(aid+'.glb'))} for g,aid in ((1,'rolling_mill'),(2,'rolling_mill_g2'),(3,'rolling_mill_g3'))]
    manifest={'asset':'rolling_mill','grade':1,'status':'appearance review pending; not installed',
        'stage':str(stage.relative_to(ROOT)),'source':str(source.relative_to(ROOT)),
        'sha256':{'glb':digest,'blend':sha(stage/'rolling_mill.blend'),'source':provenance['source_sha256']},
        'production_surface_gate':gate,'metrics':metrics,'runtime':runtime,'tests':report['tests'],
        'geometry_review':geometry,'baseline_assets':baselines,'reviewer':'primary author; not independent',
        'agent_tokens':None,'child_agents':[],'image_api_requests':0,'build_attempts':2,'preview_attempts':3}
    md=['# Rolling mill G1 — shared finishes','','Appearance candidate; not installed. G2/G3 remain unchanged historical baselines.',
        '', '## Changes','',
        '- Shared WorkingSteel on contact rolls, conveyor rollers, exposed shafts and screwdown shafts; dark ForgedIron on cast machinery and wet-service hardware.',
        '- Shared FineConcrete on machine beds, support feet and wet collection structures. Furnace brick and early manufacturing paint retain their separate roles.',
        '- Roll profiles use the shared chord-error tessellation and split-normal helper. Cardinal extrema preserve pass-line contacts.',
        '- Repaired the tank brace crossing the downpipe; the brace now runs in the rear leg plane. The authored coupling and liquid flange own their fitting bodies, removing duplicate kit geometry.',
        '', '## Contract and engineering review','',
        'The 6×3-tile footprint is 12×6 m. Maximum permitted height remains 5 m. North mechanical input stays at 1.05 m, west hot-stock/east product docks at 0.8 m and south liquid inlet at 0.65 m. Five articulated groups and their pivots remain. No catalogue or live asset replacement.',
        '', 'The existing builder checks all three LODs: roll gaps/pass heights, reduction ratio and direction, flywheel/gear swept envelopes, six tilting-table positions and reachable handles. The closest conservative drive gaps are 60 mm (flywheel) and 43 mm (gear); ground clearance is 130 mm. Twelve focused roll-profile checks pass, plus a selected seven-route pipe surface-contact audit with no unexpected intersections.',
        '', 'The material pass hashes geometry and transforms before/after; retained faces keep their original material, UV and weathering hashes. These checks cover the finish assignment, while the separate curve/support/fitting edits are declared above.',
        '', 'This is not complete working-animation certification. Roll and table-roller rotation are still part of the old static authoring arrangement; six sampled table poses are not a continuous all-component sweep. The low-head tank/spray layout is a visual cooling/rinsing service, not evidence of high-pressure descaling. Historical multi-liquid compatibility and reheating fuel/heat gameplay remain separate contract work.',
        '', '## Runtime and acceptance','',
        '| LOD | Triangles including fittings | Fitting triangles | Surfaces | Production surface cap |',
        '|---|---:|---:|---:|---:|']
    for lod in ('near','medium','far'):
        m=metrics[lod];md.append(f'| {lod} | {m["triangles"]} | {m["fitting_triangles"]} | {m["surfaces"]} | {gate["limit"]} |')
    md+=['',f'Measured visible draw-call delta: **{runtime["visible_draw_call_delta"]}**. Scene p50/p95: {runtime["frame_p50_ms"]}/{runtime["frame_p95_ms"]} ms on {runtime["device"]}, {runtime["renderer"]}; vsync-inclusive scene intervals, not per-asset GPU time.',
        '', '**Production material acceptance remains open: 13/8 surfaces.** The copied appearance-study spec permits 18 for inspection; the production spec remains unchanged. Triangle totals exceed nominal 16,000/8,000/4,000 but fit the existing 20% legacy allowance. No triangle threshold was increased. Surface accounting excludes the semantic port-band slot under the existing family policy.',
        '', 'Report-only style warnings remain: TL2 paint coverage exceeds its generic 10% maximum and the original brass accent is absent. No style waiver or threshold change was made.',
        '']+['- '+v['summary'] for v in report['tests'].values()]+[
        '', 'The first Godot preview failed because the new editable-source folder lacked .gdignore and Godot tried importing .blend texture paths. Added the same source exclusion as other families; the GLB import, captures and tests pass. Two builds and three previews are retained. The final build fixes the brace/fitting defects found in the first.',
        '', 'Author inspected Blender isometric/reverse/top and Godot views. No independent review, child agents or image-generation requests. Unknown token counts remain null. Source, kit, texture and tool hashes, scoped JSON and the linked usage ledger accompany the artifact.',
        '', '## Isometric ladder','',
        '<table><tr><td>G1 revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/finish-g1-v2/rolling_mill-iso.png"></td><td>G2 unchanged<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/baseline-g2/rolling_mill_g2-iso.png"></td><td>G3 unchanged<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/baseline-g3/rolling_mill_g3-iso.png"></td></tr></table>']
    for folder in (DOC,OUT):
        (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        (folder/'REVIEW.md').write_text('\n'.join(md)+'\n')
    cards=[]
    for title,folder,aid,note in [('G1 · Revised','finish-g1-v2','rolling_mill','Working steel rolls, dark cast iron and shared concrete. Footprint and ports preserved.'),('G2 · Existing baseline','baseline-g2','rolling_mill_g2','Unchanged. Next grade after G1 review.'),('G3 · Existing baseline','baseline-g3','rolling_mill_g3','Unchanged. Included for ladder context.')]:
        cards.append(f'<article><h2>{title}</h2><a href="{folder}/{aid}-iso.png"><img src="{folder}/{aid}-iso.png" alt="{title}"></a><p>{note}</p></article>')
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Rolling mill · G1 finish review</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;max-width:1850px;margin:30px auto;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:16px;overflow-x:auto}article{flex:1;min-width:330px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:19px}.note{background:#45432c;padding:16px}</style><h1>Rolling mill · G1</h1><p>Brighter contact metal, dark cast iron, shared concrete. Existing early-grade manufacturing paint and furnace masonry retained. All grades use the same isometric camera, scale and reflection environment.</p><p><a href="REVIEW.md">Review and engineering limits</a> · <a href="manifest.json">Measured cost and provenance</a> · <a href="finish-g1-v2/source-and-glb.zip">Blender + GLB package</a></p><div class="row">'''+''.join(cards)+'''</div><p class="note">G1 appearance review pending. Geometry/import checks pass; 13 material surfaces against the unchanged production cap of 8 remains open. Nothing installed.</p><h2>G1 · before and after</h2><div class="row"><article><h2>Original</h2><img src="baseline-g1/rolling_mill-iso.png" alt="Original G1"></article><article><h2>Revised</h2><img src="finish-g1-v2/rolling_mill-iso.png" alt="Revised G1"></article></div><h2>G1 · other views</h2><div class="row"><article><h2>Drive side</h2><a href="finish-g1-v2/rolling_mill-ne.png"><img src="finish-g1-v2/rolling_mill-ne.png" alt="Reverse"></a></article><article><h2>Godot</h2><a href="finish-g1-v2/godot-sw.png"><img src="finish-g1-v2/godot-sw.png" alt="Godot"></a></article><article><h2>Strategy distance</h2><a href="finish-g1-v2/godot-strategy.png"><img src="finish-g1-v2/godot-strategy.png" alt="Strategy view"></a></article></div></html>'''
    (OUT/'index.html').write_text(page)
    print(OUT/'index.html')

if __name__=='__main__':main()
