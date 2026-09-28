#!/usr/bin/env python3
"""Current rolling-mill ladder review; preserve the earlier G1 review and artifacts."""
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
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def write(p,value):p.write_text(json.dumps(value,indent=2)+'\n')

def main():
    entries=[dict(id='rolling_mill',grade=1,stage='g1-v3',source='g1-source-v3',preview='preview-g1-v4',
                  view='finish-g1-v3',contract='scoped-contract.json',
                  notes='Less orange: dark iron table frames, tank supports, cooling-bed framing and gear guard. Main housings and tank retain orange. Approved shape unchanged.'),
             dict(id='rolling_mill_g2',grade=2,stage='g2-v3',source='g2-source-v3',preview='preview-g2-v3',
                  view='finish-g2-v3',contract='g2-scoped-contract.json',
                  notes='Added orange on screwdown boxes and shear head; bright working metal and darker structure retained. Shear beam now meets uprights without overlapping faces.'),
             dict(id='rolling_mill_g3',grade=3,stage='g3-v7',source='g3-source-v7',preview='preview-g3-v7',
                  view='finish-g3-v7',contract='g3-scoped-contract.json',
                  notes='Approximately 27% more orange than the previous revision, added to the pinion drive casing and flange. Clean orange posts and coiler rings, silver rolls and hydraulic rods, differentiated casings and cabinets. Hollow slotted coilers, curved saddles, clear hydraulic routes and supported motors.')]
    checks=[]
    for lod in ('near','medium','far'):
        old=read(BASE/'g1-v2'/('rolling_mill-surfaces-'+lod+'.json'))
        new=read(BASE/'g1-v3'/('rolling_mill-surfaces-'+lod+'.json'))
        assert old['geometry_sha256']==new['geometry_sha256']
        checks.append({'lod':lod,'geometry_sha256':new['geometry_sha256'],'unchanged_from_g1_v2':True})
    write(BASE/'g1-v3/revision-checks.json',{'checks':checks,'scope':'Exact geometry/transform/group hashes match the owner-approved G1 shape; only finishes changed.'})
    geometry={g:read(BASE/f'g{g}-v{v}/geometry-review.json') for g,v in ((2,3),(3,7))}
    for report in geometry.values():
        assert all(c['passed'] for c in report['checks']) and not report['contacts']['unexpected']
    paint_checks=[]
    for lod in ('near','medium','far'):
        old=read(BASE/('g3-v4/rolling_mill_g3-surfaces-'+lod+'.json'))
        new=read(BASE/('g3-v7/rolling_mill_g3-surfaces-'+lod+'.json'))
        assert old['geometry_sha256']==new['geometry_sha256']
        assert old['retained_surfaces_sha256']==new['retained_surfaces_sha256']
        paint_checks.append({'lod':lod,'geometry_unchanged':True,'retained_surfaces_unchanged':True})
    old_coverage=read(BASE/'g3-v4/coverage/rolling_mill_g3-coverage.json')
    new_coverage=read(BASE/'g3-v7/coverage/rolling_mill_g3-coverage.json')
    paint_revision={'baseline':'g3-v4','candidate':'g3-v7','requested_relative_increase':0.25,
        'measurement':'Mean SW/NE visible category-paint pixel share; equal cameras and lighting',
        'before':old_coverage['summary']['paint'],'after':new_coverage['summary']['paint'],
        'relative_increase':new_coverage['summary']['paint']/old_coverage['summary']['paint']-1,
        'checks':paint_checks,'build_attempts':['g3-v5','g3-v6','g3-v7'],
        'notes':'Three finish selections measured; the final selection paints only the pinion casing and its flange. Geometry, surfaces and triangle totals unchanged.'}
    write(BASE/'g3-v7/paint-revision.json',paint_revision)
    rows=[]
    for e in entries:
        aid=e['id'];stage=BASE/e['stage'];preview=BASE/e['preview'];source=BASE/e['source'];dest=OUT/e['view']
        report=read(preview/'preview-report.json');provenance=read(stage/'source-manifest.json')
        digest=sha(stage/(aid+'.glb'))
        assert report['passed'] and digest in report['installed_in_copy'].values()
        assert not verify_sources(provenance,source)
        events=[json.loads(x) for x in (stage/'usage.jsonl').read_text().splitlines()]
        if not any(x.get('agent_id')=='/root' for x in events):
            append_event(stage/'usage.jsonl',{'asset_id':aid,'run_id':events[0]['run_id'],'stage':'review',
                'actor':'agent','agent_id':'/root','attempt':1,'outcome':'Author review passed; revised appearance ready for owner review',
                'usage':None,'model':None,'effort':None,'child_agents':[],'artifacts_sha256':{aid+'.glb':digest},
                'notes':e['notes']+' No independent reviewer. Token counts unavailable.'})
        contract=read(DOC/e['contract']);contract['revision']=e['notes'];write(stage/'scoped-contract.json',contract)
        for f in stage.iterdir():
            if f.suffix in ('.blend','.glb','.json','.jsonl') or f.name=='build.log':shutil.copy2(f,dest/f.name)
        for view in ('sw','ne','strategy'):shutil.copy2(preview/'captures'/(aid+'-'+view+'.png'),dest/('godot-'+view+'.png'))
        shutil.copy2(preview/'preview-report.json',dest/'preview-report.json')
        for test in report['tests']:shutil.copy2(preview/(test+'.log'),dest/(test+'.log'))
        with zipfile.ZipFile(dest/'source-and-glb.zip','w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            for f in dest.iterdir():
                if f.suffix in ('.blend','.glb','.json','.jsonl','.log'):z.write(f,f.name)
        rows.append({**e,'sha256':{'glb':digest,'blend':sha(stage/(aid+'.blend')),'source':provenance['source_sha256'],
            'scoped_contract':sha(stage/'scoped-contract.json')},'metrics':read(stage/(aid+'_metrics.json')),
            'runtime':read(preview/'captures/runtime.json')[aid],'surface_gate':read(stage/'production-surface-gate.json'),
            'tests':report['tests'],'status':'revised appearance ready; not installed'})
    manifest={'assets':rows,'g3_paint_revision':paint_revision,'g1_shape_approval':read(DOC/'approval-g1-shape.json'),
        'g1_geometry_comparison':checks,'geometry_reviews':geometry,'g2_base_approval':read(DOC/'approval-g2-base.json'),
        'agent_tokens':None,'child_agents':[],'image_api_requests':0,'reviewer':'primary author, not independent'}
    approval=DOC/'approval-g3.json'
    if approval.exists():
        receipt=read(approval)
        if receipt['glb_sha256']==rows[2]['sha256']['glb']:
            manifest['g3_appearance_approval']=receipt
            rows[2]['status']='owner appearance approved; not installed'
    # Aggregate linked build/review history without duplicating events.
    events={}
    for path in [DOC/'usage.jsonl',DOC/'repair-history.jsonl']+list(BASE.glob('g*-v*/usage.jsonl'))+list(BASE.glob('preview-g*-v*/usage.jsonl')):
        if path.exists():
            for line in path.read_text().splitlines():
                event=json.loads(line);events[event['event_id']]=event
    (DOC/'usage-current.jsonl').write_text(''.join(json.dumps(e,sort_keys=True)+'\n' for e in sorted(events.values(),key=lambda e:e['timestamp'])))
    shutil.copy2(DOC/'usage-current.jsonl',OUT/'usage-current.jsonl')
    md=['# Rolling mill ladder — G1–G3 shared finishes','','G1 retained. G2’s requested orange accents are complete. G3 now has approximately 27% more orange than the previous revision, ready for appearance review. Nothing installed.',
        '', '## Changes','']+[f'- G{r["grade"]}: {r["notes"]}' for r in rows]
    md+=['','G1 rendered category-paint coverage falls from approximately 26.8% to 14.5%. Geometry and assembly hashes match G1 v2 in all three LODs. Only selected finish surfaces have UV/weathering edits; all retained surface hashes pass.',
        '', 'G2 retains the electric two-high reversing mill, motor-generator set, soaking pits, crane, shear and operator platform. Its existing curves use the shared tessellation/split-normal helper. Fuel and liquid flanges own their bodies instead of overlapping generic kit bodies. Cable insulation now has its existing nonmetal black token, separate from metal trays. Furnace brick, hot-face refractory, copper commutators and hot stock keep their roles.',
        '', '## Space and connection contract','',
        'All grades occupy 6×3 tiles (12×6 m). G2 retains its existing 6 m height allowance, west stock/east product docks at 0.8 m, and south liquid inlet at 0.65 m. Its established upgrade replaces the north 1.05 m mechanical input with electricity and adds a west gas inlet at 0.45 m. G3 keeps the established electricity and stock/product/liquid ports and 6 m height allowance; its electric heating drops G2’s gas inlet. This pass does not change those contracts or implement connection migration.',
        '', '## Validation and cost','',
        '| Grade | Near triangles | Medium | Far | Surfaces / production cap | Visible draw-call delta |',
        '|---|---:|---:|---:|---:|---:|']
    for r in rows:
        m=r['metrics'];md.append(f'| G{r["grade"]} | {m["near"]["triangles"]} | {m["medium"]["triangles"]} | {m["far"]["triangles"]} | {m["near"]["surfaces"]} / {r["surface_gate"]["limit"]} | {r["runtime"]["visible_draw_call_delta"]} |')
        md+=[]
    md+=['','Triangle totals include fittings; surface accounting uses the legacy exclusion of the port-band slot. G1 remains inside its existing 20% triangle allowance. G2 near/medium are below nominal budgets; its inclusive far total is 4,532 versus 4,500 nominal, while its 4,200 body triangles are below that limit. G3 totals are 18,112 / 9,128 / 5,792; its far body has 5,516 triangles against 5,000 nominal, inside the existing 20% legacy allowance. No production thresholds were increased.',
        '', '**Production surface acceptance remains open: G1 13/8; G2 17/10; G3 14/10.** Isolated source copies permit 18 surfaces for appearance study only. Runtime figures are visible/hidden draw-count differences in the same paused game scene, not GPU-time benchmarks. Detailed scene timing and texture-memory measurements are in the manifest.',
        '', 'G1 retains report-only TL2 warnings for paint coverage and missing brass accent. G2 has no reported style-material or coverage problems. G3 retains report-only TL5 warnings for missing teal LED accent and 2.2% accent coverage versus the 3% minimum.',
        '', 'G2 builder checks pass for all LODs: roll pass alignment, electrical inset, fuel nozzle placement, operator reach, three manipulator positions, thirteen crane slew poses and three shear positions. Twelve focused checks pass; eleven selected fluid/gas/air routes have no unexpected surface intersections. This is sampled motion and selected route review, not full continuous animation or internal-fluid certification. The static-authored roll/motor shafts still need runtime animation work before functional promotion.',
        '']
    md += ['', 'G3 uses real hollow coiler shells and stock openings, bored north end covers, curved saddles and motor mounting feet. The hydraulic risers clear both pump motors. Ninety focused checks pass for the coiler openings, shaft bores and motor support contact; sixteen selected pipe-route names have no unexpected surface intersections. The builder also checks four-high roll contact, strip gap, reel/mandrel envelopes, electrical setbacks and hydraulic valve-block junctions. These are selected geometry checks; working animation, all internal machinery and complete fluid balance remain outside this review.', '']
    for r in rows:
        md += [f'G{r["grade"]}:']+['- '+v['summary'] for v in r['tests'].values()]+['']
    md+=['G3 orange follow-up: category-paint coverage increased from 9.06% to 11.49%, a 26.8% relative increase averaged over SW/NE views. Three material selections were measured and one final Godot preview run. The drive casing and flange gain orange. Geometry and retained-surface hashes match G3 v4 at every LOD; triangle and material-surface counts are unchanged.', '', 'Author inspected Blender isometric/reverse and Godot captures. Geometry/transform hashes and retained-surface guards pass. The preceding geometry/material pass used two G2 builds and two previews, and four G3 builds and three previews. G3’s first build exceeded the far-LOD gate and was retained as failed; far coiler tessellation was reduced, followed by pipe-routing and motor-support repairs. G1 was not rebuilt. Earlier history is retained. No independent reviewer, child agents or image API calls; unknown token counts remain null.',
        '', '## Isometric ladder','', '<table><tr>'+''.join(f'<td>G{r["grade"]} revised<br><img width="420" src="http://127.0.0.1:8734/rolling-mill-finishes/{r["view"]}/{r["id"]}-iso.png"></td>' for r in rows)+'</tr></table>']
    for folder in (DOC,OUT):
        write(folder/'manifest-current.json',manifest)
        (folder/'CURRENT-REVIEW.md').write_text('\n'.join(md)+'\n')
    cards=[]
    for r in rows:
        path=r['view'];aid=r['id']
        cards.append(f'<article><h2>G{r["grade"]} · Revised</h2><a href="{path}/{aid}-iso.png"><img src="{path}/{aid}-iso.png" alt="G{r["grade"]}"></a><p>{r["notes"]}</p><p><a href="{path}/{aid}-ne.png">Reverse</a> · <a href="{path}/godot-sw.png">Game view</a> · <a href="{path}/source-and-glb.zip">Blender + GLB</a></p></article>')
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Rolling mills · G1–G3 finishes</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;max-width:1850px;margin:30px auto;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:16px;overflow-x:auto}article{flex:1;min-width:330px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:19px}.note{background:#45432c;padding:16px}</style><h1>Rolling mills · G1–G3 finishes</h1><p>Same camera, scale and reflection environment. G1 retains its approved shape with less orange. G2 gains a little orange on secondary housings. G3 gains approximately 27% more orange on the drive casing, with its geometry unchanged.</p><p><a href="CURRENT-REVIEW.md">Review and checks</a> · <a href="manifest-current.json">Runtime cost and provenance</a> · <a href="usage-current.jsonl">Usage history</a></p><div class="row">'''+''.join(cards)+'''</div><p class="note">Appearance candidates; nothing installed. Production material surfaces: G1 13/8, G2 17/10, G3 14/10. Consolidation remains open; thresholds unchanged.</p><h2>G3 · more orange</h2><p>Paint coverage: 9.06% → 11.49% (+26.8%, mean of two views).</p><div class="row"><article><h2>Previous revision</h2><img src="finish-g3-v4/rolling_mill_g3-iso.png" alt="Previous G3"></article><article><h2>Revised</h2><img src="finish-g3-v7/rolling_mill_g3-iso.png" alt="Revised G3"></article></div><h2>G2 · a little more orange</h2><div class="row"><article><h2>Previous</h2><img src="finish-g2-v1/rolling_mill_g2-iso.png" alt="Previous G2"></article><article><h2>Revised</h2><img src="finish-g2-v3/rolling_mill_g2-iso.png" alt="Revised G2"></article></div><h2>G3 · Godot view</h2><a href="finish-g3-v7/godot-sw.png"><img src="finish-g3-v7/godot-sw.png" alt="G3 in Godot"></a></html>'''
    (OUT/'index.html').write_text(page)
    print(OUT/'index.html')

if __name__=='__main__':main()
