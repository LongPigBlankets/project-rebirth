#!/usr/bin/env python3
"""Package the complete G1 clay pipe route review, preserving accepted grades."""
import argparse,hashlib,json,re,shutil,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--build',default='build-v13');a=p.parse_args();v=a.build.removeprefix('build-')
OUT=ROOT.parent/'review/water-system/pipes-g1-complete';BUILD=OUT/a.build;DOC=ROOT/'docs/asset-workflow/reviews/pipe-g1-complete'
m=json.loads((BUILD/'manifest.json').read_text());checks=[]
for label,path,pattern in [('cord mesh connectivity',f'/tmp/pipe-g1-knot-mesh-{v}.log','PIPE_STRING_MESH_TEST'),('reef-knot topology',f'/tmp/pipe-g1-knot-test-{v}.log','PIPE_STRING_KNOT_TEST'),('geometry',f'/tmp/pipe-g1-complete-audit-{v}.log','PIPE_GEOMETRY_AUDIT'),('clay/cloth/lining',f'/tmp/pipe-g1-clay-test-{v}.log','PIPE_CLAY_GEOMETRY_TEST'),('runtime',f'/tmp/pipe-g1-runtime-{v}.log','PIPE_VISUAL_TEST'),('routing contract','/tmp/pipe-g1-complete-contract.log','PIPE_GRADE_CONTRACT_TEST')]:
 text=Path(path).read_text();match=re.search(pattern+r': (\d+) checks, 0 failures',text);assert match and not any(x in text for x in ['SCRIPT ERROR','Traceback','\nERROR:']),label
 checks.append({'name':label,'checks':int(match[1]),'failures':0});shutil.copy2(path,DOC/Path(path).name)
for name in ['build','capture','blender']:
 log=Path(f'/tmp/pipe-g1-complete-{name}-{v}.log');text=log.read_text();assert not any(x in text for x in ['SCRIPT ERROR','Traceback','\nERROR:','Shader compilation failed']);shutil.copy2(log,DOC/log.name)
metrics=json.loads((OUT/'capture-metrics.json').read_text());assert len(metrics)==78
validation={'status':'candidate; awaiting owner approval','grade':1,'build':a.build,'checks':checks,'captures':78,'artifact_hashes':m['artifacts'],'source_hashes':m['sources']|{f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['tools/package_pipe_g1_complete_review.py','tests/pipes/pipe_clay_geometry_test.py','tests/pipes/pipe_string_knot_test.py','tests/pipes/pipe_string_mesh_test.py','tests/pipes/audit_geometry.py','scripts/pipes/pipe_visual.gd','shaders/pipe_cloth_contents.gdshader']},'usage':{'builder':'primary assistant','child_agents':[],'token_usage':None},'runtime_costs':metrics,'review':'Author visual review, not independent. Fluid-path and sampled surface checks are not all-pairs collision proof.'}
notes='''# G1 clay/lead pipes — complete route set

Candidate for owner review. Rough brown clay outside, continuous lead lining inside. Formed clay sockets, woven direction markers secured by separate neutral hemp string, with two binding turns and a continuous reef knot, dark timber trestles, iron shoes and saddles, stone feet. Three LODs and editable Blender scenes. No new image concept was needed; this extends the approved G1 sample.

36 G1 components/scenarios plus five comparison coupons. Includes straight 0.5/1/2m pieces, swept bends, bored tees/crosses, isolated crossing, stopcock, upper-row offset, six-line rack, 1–5m support heights, vertical route and a 5m clear bridge with 4.5m headroom. Same bores and ports as G2–G4. Short half-metre couplings omit cloth when sockets leave insufficient room; longer runs carry intermittent markers.

The lead lining follows curves and junction unions. The reef knot follows the six-crossing public-domain Square_knot.svg diagram by CountingPine (https://commons.wikimedia.org/wiki/File:Square_knot.svg). The compact knot aligns its loaded legs with the circumferential pull. Short straight approaches replace the sideways hooks, and two snug side-by-side turns bind the fabric, with clearance where the inner turn passes under the knot. Only the free ends droop. Its two free ends, opposing bights and wrap are one continuous capped strand. Crossing order and nonlocal segment clearance are checked in every LOD at each route-marker position. Cloth follows the curved, uneven shell; junction wraps fit actual exported geometry. Riser clamps are seated between sockets and cloth. Three riser end supports move 0.1m inward and the tee support moves 0.07m to sit clear of the G1 socket/tie geometry; pipe paths and ports stay fixed. The vertical scenario demonstrates geometry: gravity service needs upstream head; it does not imply G1 can pump upwards or serve every fluid. Underground retains the shared simple grey visual.

Checks cover fluid paths, lead lining, cloth/clay separation, riser clamps, ports, bridge clearance, LODs and runtime contents colours. 78 Godot captures and two Blender views. Detailed geometry is retained for shape review; measured triangle and draw-call costs for every scenario and LOD are recorded in validation.json. Final network-scale optimisation is separate. Previous game assets remain installed; G1 awaits approval.
'''
for dest in [DOC,OUT]:
 (dest/'validation.json').write_text(json.dumps(validation,indent=2)+'\n');(dest/'REVIEW.md').write_text(notes);(dest/'scoped-contract.json').write_text(json.dumps(m['contract'],indent=2)+'\n')
scenes=[('string-tie-detail','Hemp-string binding and knot (close-up)'),('review_straight_200','Lead-lined clay and tied cloth'),('review_branching_network','Branch network'),('review_connector_bank','Six-line rack'),('review_tee','Bored tee'),('review_corner','Swept elbow'),('review_cross','Cross'),('review_upward_feed','Vertical route'),('clear_span_5m','5m clear span'),('valve','Low-pressure stopcock'),('adapter_upper','Upper-row offset')]+[(f'review_pillars_{h}',f'{h}m timber supports') for h in range(1,6)]+[('underground_network','Underground shared view')]
cards=''.join(f'<figure><a href="{n}.png"><img src="{n}.png" alt="{title}"></a><figcaption>{title}</figcaption></figure>' for n,title in scenes)
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>G1 clay pipes</title><style>body{{font:16px/1.5 system-ui;background:#19271f;color:#e4eee7;margin:30px auto;max-width:1450px;padding:20px}}.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}}figure{{margin:0;background:#293e31}}img{{width:100%;display:block}}figcaption{{padding:14px}}a{{color:#a6dbc0}}</style><h1>G1 · Lead-lined clay pipes</h1><p>Rough brown clay, clay sockets, woven directional markers and timber supports. Candidate for review.</p><div class="grid">{cards}</div><p><a href="{a.build}/pipe_g1_sources.blend">Editable Blender source</a> · <a href="pipe-g1-assets.zip">GLB kit</a> · <a href="REVIEW.md">Review notes and costs</a> · <a href="validation.json">Validation and provenance</a></p></html>'''
(OUT/'index.html').write_text(page)
with zipfile.ZipFile(OUT/'pipe-g1-assets.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in BUILD.iterdir():
  if f.suffix in ['.glb','.blend','.json']:z.write(f,f.name)
print('PIPE_G1_COMPLETE_REVIEW_READY',sum(c['checks'] for c in checks),'checks',OUT/'index.html')
