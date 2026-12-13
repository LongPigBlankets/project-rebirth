#!/usr/bin/env python3
"""Package final G4 pipe renders and source without changing installed assets."""
import argparse,hashlib,html,json,re,shutil,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--build',default='build-v4');a=p.parse_args()
OUT=ROOT.parent/'review/water-system/pipes-g4';BUILD=OUT/a.build;DOC=ROOT/'docs/asset-workflow/reviews/pipe-g4';DOC.mkdir(exist_ok=True)
manifest=json.loads((BUILD/'manifest.json').read_text());audit=json.loads((OUT/'geometry-audit.json').read_text());assert not audit['failures']
checks=[]
for label,path,pattern in [('exported geometry','/tmp/pipe-g4-audit-'+a.build.removeprefix('build-')+'.log','PIPE_GEOMETRY_AUDIT'),('runtime visuals','/tmp/pipe-g4-test-'+a.build.removeprefix('build-')+'.log','PIPE_VISUAL_TEST'),('G3 contract comparison','/tmp/pipe-g4-contract.log','PIPE_GRADE_CONTRACT_TEST'),('alloy markings','/tmp/pipe-g4-material.log','PIPE_G3_MATERIAL_TEST'),('rib and saddle details','/tmp/pipe-g4-details.log','PIPE_G4_DETAILS_TEST')]:
 text=Path(path).read_text();match=re.search(pattern+r': (\d+) checks, 0 failures',text);assert match and not any(x in text for x in ['SCRIPT ERROR','Traceback','\nERROR:']),label
 checks.append({'name':label,'checks':int(match[1]),'failures':0});shutil.copy2(path,DOC/Path(path).name)
for suffix in [a.build,'capture-'+a.build.removeprefix('build-'),'blender-'+a.build.removeprefix('build-')]:
 path=Path('/tmp/pipe-g4-'+suffix+'.log');text=path.read_text();assert not any(x in text for x in ['SCRIPT ERROR','Traceback','Shader compilation failed','\nERROR:']);shutil.copy2(path,DOC/path.name)
metrics=json.loads((OUT/'capture-metrics.json').read_text());assert len(metrics)==78
sources=['tests/pipes/audit_geometry.py','tools/package_pipe_g4_review.py','tests/pipes/pipe_g4_details_test.py','tests/pipes/pipe_g3_material_test.gd','tests/pipes/pipe_grade_contract_test.py','scripts/pipes/pipe_visual.gd','shaders/pipe_contents.gdshader']
validation={'grade':4,'build':a.build,'status':'awaiting owner review; not installed','checks':checks,'godot_captures':len(metrics),'geometry_scope':audit['scope'],'source_hashes':manifest['sources']|{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in sources},'artifact_hashes':manifest['artifacts'],'builder':'primary assistant','child_agents':[],'token_usage':None,'review':'author visual review, not independent; no structural certification or hydraulic-service approval'}
notes='''# G4 pipe variations — candidate for review

The complete shared route family now has SatinSteel precision-alloy bodies, chamfered flanges, machined necks, lands and washers, regular narrow welds and three uniformly spaced black collars per section. G2 and G3 outputs remain preserved. No new concept generation: the previously reviewed G4 joint sample is the reference.

Support revision: 160mm regular columns and 250mm bridge columns, thicker diagonal members, closed triangular frames extending above the pipes and enclosing full circular bearing collars with three radial braces, heavier rack posts and triangular riser ties. Previous renders remain archived under review-v1 and review-v3. Centreline heights and bridge headroom remain unchanged. Enclosing frames extend roughly 0.44–0.47m above the pipe centreline; the 5m tier has an overall height up to 5.48m.

## Geometry

36 G4 components/scenarios plus five legacy comparison coupons. Three LODs on standalone components, with editable source collections in `pipe_g4_sources.blend`. All G3 ports, path positions, bores, bank rows and clearances match exactly. Support tiers remain 1–5m; the bridge retains 5m clear width and 4.5m headroom.

Collars sit at quarter arc-length positions on each route. Tee/cross arms each have three; the valve has three per inlet/outlet run, with its body and handwheel left clear. Full circular support collars have a central relief with outer bearing lands, so rib collars do not penetrate the seat and the bare pipe remains supported. G4 details tests inspect the exported collars, actual flange chamfer and relief clearance.

Painted directional contents bands and paired gas identifiers remain. Gas-band gaps use the actual alloy colour/texture/roughness/metallic response. The rib can cross a colour ring physically; the wider identification and arrow remain visible on either side. No additional white outline or emissive surface markings.

## Verification

Exported geometry, contract comparison, runtime contents and G4 detail checks pass. Godot provides 78 captures including forward/reverse routes, 48 fluid identifiers, underground shared visuals and three LOD scales. Blender supplies front/reverse branching renders using the shared finish lighting.

Visual review covers branch junctions, supported heights, bank spacing, upright feed and bridge. Intended contacts are pipe/saddle bearing lands, weld collars and structural member joints. This is not an all-pairs collision proof or structural certification. The open-state valve is static; flow, shutoff animation, placement and service compatibility are separate work.

New staging candidate only; no installed grade was overwritten.
'''
for dest in [DOC,OUT]:
 (dest/'validation.json').write_text(json.dumps(validation,indent=2)+'\n');(dest/'REVIEW.md').write_text(notes)
shutil.copy2(DOC/'scoped-contract.json',OUT/'scoped-contract.json')
scenes=[('review_branching_network','Branching network'),('joint_tl5','Precision joints'),('review_connector_bank','Six-line connector bank'),('review_upward_feed','Upward feed'),('clear_span_5m','5m clear span'),('review_straight_200','Straight'),('review_corner','Swept elbow'),('review_tee','Tee'),('review_cross','Connected cross'),('review_isolated_crossing','Separate crossing'),('valve','Isolation valve'),('adapter_upper','Upper-row offset')]
scenes += [(f'review_pillars_{h}',f'{h}m supports') for h in range(1,6)]
scenes += [(k+'-reverse',t+' · reverse') for k,t in [('review_upward_feed','Upward feed'),('review_connector_bank','Connector bank'),('review_tee','Tee')]]
detail='support-detail-'+a.build.removeprefix('build-')+'/support_low-east'
if (OUT/(detail+'.png')).exists():scenes.insert(0,(detail,'Triangular frame and circular bearing · end view'))
for k,t in scenes:assert (OUT/(k+'.png')).exists()
cards=''.join(f'<figure><a href="{k}.png"><img src="{k}.png" alt="{t}"></a><figcaption>{t}</figcaption></figure>' for k,t in scenes)
options=''.join(f'<option value="{k}">{html.escape(v["name"])}</option>' for k,v in manifest['contract']['indicators'].items())
total=sum(x['checks'] for x in checks)
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>G4 precision-alloy pipes</title><style>
:root{{color-scheme:dark;font:16px/1.5 system-ui;color:#e5eee8;background:#172420}}body{{margin:0}}main{{max-width:1450px;margin:auto;padding:32px}}h1{{font-size:46px;margin:12px 0}}p{{color:#bbcfc3;max-width:920px}}a{{color:#a7dfc4}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}figure{{margin:0;background:#263b30;border-radius:10px;overflow:hidden}}img{{display:block;width:100%}}figcaption{{padding:12px}}.hero{{margin:24px 0}}.hero img{{max-height:720px;object-fit:contain;background:#4b524c}}.links{{display:flex;gap:20px;flex-wrap:wrap;margin:24px 0}}select{{padding:12px;font:inherit;background:#263b30;color:inherit;border:1px solid #749482;border-radius:6px}}.fluid{{max-width:720px;margin:24px 0}}@media(max-width:850px){{.grid{{grid-template-columns:repeat(2,1fr)}}main{{padding:16px}}h1{{font-size:32px}}}}
</style><main><small>PROJECT REBIRTH · G4 CANDIDATE</small><h1>Precision-alloy pipes</h1><p>Satin alloy, chamfered flanges and three black ribs per section. The complete route kit retains G3 connection positions, with thick columns and triangular frames enclosing circular pipe bearings.</p><figure class="hero"><a href="review_branching_network.png"><img src="review_branching_network.png" alt="G4 branching network"></a><figcaption>G4 branching network</figcaption></figure><div class="grid">{cards}</div><h2>Contents colours</h2><p>48 liquids and gases. Gas bands reveal the same alloy finish as the pipe shell.</p><select id="contents" aria-label="Pipe contents">{options}</select><div class="fluid"><img id="fluid-image" src="contents-water.png" alt="Pipe contents markings"></div><h2>Validation</h2><p>{total:,} targeted checks pass. 78 Godot captures, two Blender renders and editable Blender scenes. Candidate visuals only; placement and hydraulics remain separate.</p><div class="links"><a href="REVIEW.md">Review notes</a><a href="validation.json">Checks and hashes</a><a href="{a.build}/pipe_g4_sources.blend">Blender source</a><a href="pipe-g4-assets.zip">GLB kit download</a><a href="../pipes-g3/">G3 comparison</a><a href="blender-{a.build.removeprefix("build-")}/review_branching_network-ne.png">Blender reverse view</a></div></main><script>document.getElementById('contents').onchange=e=>document.getElementById('fluid-image').src='contents-'+e.target.value+'.png';</script></html>'''
(OUT/'index.html').write_text(page)
with zipfile.ZipFile(OUT/'pipe-g4-assets.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in BUILD.iterdir():
  if f.suffix in ['.glb','.blend','.json']:z.write(f,f.name)
print('PIPE_G4_REVIEW_READY',total,'checks;',OUT/'index.html')
