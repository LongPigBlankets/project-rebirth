"""Package the six mixed-stack comparisons with evidence and downloadable sources."""
import argparse,hashlib,json,html,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('build',type=Path);a=p.parse_args();build=a.build.resolve();review=build.parent;root=Path(__file__).resolve().parents[1];docs=root/'docs/asset-workflow/reviews/transport-stacks'
approved=(docs/'approval.json').exists()
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(build/'manifest.json');geo=read(build/'geometry-checks.json');run=read(build/'godot/runtime-checks.json');assert not geo['failures'] and not run['failures']
cards=[];rows=[];md=[]
for scenario in m['contract']['scenarios']:
 name=scenario['id'];record=m['assets'][name];label=scenario['label'];image=f'{build.name}/godot/{name}-near.png';links=' · '.join(f'<a href="{build.name}/godot/{name}-{suffix}.png">{title}</a>' for suffix,title in [('reverse','Reverse'),('end','End'),('medium','Medium LOD'),('far','Far LOD')])
 slots='<br>'.join(f'<b>{.8+2*r["tier"]:.1f}m</b> — G{r["grade"]} '+('paired flat' if r['variant']=='double' else r['family'])+(' · '+r['contents'] if 'contents' in r else '') for r in reversed(scenario['routes']))
 metric=run['costs'][name+'/near'];cards.append(f'<article><h2>{label}</h2><a href="{image}"><img src="{image}" alt="{label}"></a><p>{slots}</p><p>{links}</p><p><a href="{build.name}/{name}.blend">Editable Blender</a> · <a href="{build.name}/{name}.glb">GLB</a></p><small>{metric["triangles"]:,} triangles · {metric["surfaces"]} surfaces at near LOD</small></article>')
 rows.append(f'| {label} | '+ ' | '.join(f'{run["costs"][name+"/"+lod]["triangles"]:,}' for lod in ['near','medium','far'])+f' | {metric["surfaces"]} |')
 md.append(f'## {label}\n\n![{label}](<{build/"godot"/(name+"-near.png")}>)\n')
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Mixed transport stacks</title><style>body{{background:#172129;color:#edf1f3;padding:28px;font:16px/1.5 system-ui}}main{{max-width:1800px;margin:auto}}a{{color:#9ad5ff}}.row{{display:grid;grid-template-columns:repeat(3,minmax(280px,1fr));gap:20px}}article{{background:#25313b;padding:18px;border-radius:12px}}h2{{font-size:21px}}img{{width:100%;border-radius:8px;display:block}}.rules{{background:#293c36;border-left:4px solid #99c6ac;padding:18px}}small{{color:#b9c8d2}}@media(max-width:1000px){{.row{{grid-template-columns:repeat(2,1fr)}}}}@media(max-width:620px){{.row{{grid-template-columns:1fr}}}}</style><main><h1>Mixed conveyors and pipes</h1><p>Four slots · 0.8m / 2.8m / 4.8m / 6.8m · 2m spacing</p><p class="rules">One shared rack, removable carriers. Each slot holds one route: single flat, paired flat, trough or pipe. Paired flat counts as one route; no double trough. Empty levels retain their slot positions. Heights refer to belt carrying surfaces or pipe centrelines.</p><p>Six visual candidates below. Click any image for full resolution; reverse and end views show the clearances.</p><div class="row">{''.join(cards)}</div><p><a href="{build.name}/blender-mixed.png">Blender cross-check render</a></p><h2>Checked</h2><p>{geo['checks']:,} geometry checks and {run['checks']:,} Godot checks passed. Three LODs per layout, four shared feet, port alignment in four rotations, independent belt phases, belt/rack clearance and side-brace clearance against the route geometry.</p><h2>Connection rules</h2><p>Routes connect directly only at matching heights. The old ground pipe is at 0.65m and will need a 0.15m transition. The 6.8m pipe tier belongs to this rack; standalone pipe pillars still stop at 5m. Existing standalone conveyors at absolute 2/4/6m are a separate profile.</p><p>Visual review only: gameplay placement, bends, junctions, lifts and structural load limits remain separate work. Common support geometry is reusable; these six examples do not enumerate every possible grade combination.</p><p><a href="{build.name}/manifest.json">Source and artifact ledger</a> · <a href="{build.name}/geometry-checks.json">Geometry results</a> · <a href="{build.name}/godot/runtime-checks.json">Runtime results and costs</a></p></main></html>'''
(review/'index.html').write_text(page)
for link in re.findall(r'(?:href|src)="([^"]+)"',page):assert (review/link).is_file(),link
for record in m['assets'].values():
 for file,digest in record['artifacts'].items():assert sha(build/file)==digest
report=f'''# Shared transport stack review

[HTML review](<{review/'index.html'}>)

Six candidate layouts use the owner-approved 0.8/2.8/4.8/6.8m levels. One route per slot; paired flat is one route; four routes maximum. One four-post rack replaces all independent full-height supports. Crossheads and carriers are removable per occupied tier. No fifth under-slung route or paired trough. Sparse occupancy keeps empty tiers empty. Narrow layouts reserve 2×4m; any paired flat makes the common reservation 4×4m.

Author review, not independent. Inspected the Blender mixed-stack render and Godot near/reverse/end views of mixed utilities, G1–G4 conveyors, wide mixed routes and sparse occupancy, plus medium/far reductions. The first build caught rack-post overlap with G4 drive electronics/status lights; posts moved 3cm outward and base plates narrowed by 4cm, retaining the footprint. The final geometry checks pass. Numeric slot indices are canonicalized to integers to prevent JSON floats bypassing duplicate-slot checks.

{geo['checks']:,} geometry checks; {run['checks']:,} Godot checks, zero failures. Checks cover grounded shared feet, unscaled belt loops, tier separation, central goods clearance against rack geometry, all route geometry against columns/side braces, selected LOD visibility, UV/weathering, independent route phases and ports rotated in four orientations. Fixed carrier-to-body contacts are intentional. These checks are not exhaustive structural, maintenance-access or arbitrary cargo-size certification. Runtime costs are measured geometry/surface counts, not GPU timings. Material consolidation and instancing remain desirable before widespread placement.

| Layout | Near triangles | Medium | Far | Near surfaces |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

Shared placement contract and visual helper are ready for later game integration; this pass installs no new player-buildable stack. Direct connections require the same height. The legacy pipe ground datum is 0.65m, so a 0.15m transition is still required. Only this rack extends pipes to 6.8m; the separate standalone support limit remains 5m. Existing 2/4/6m conveyors are preserved as standalone variants. Preview scenarios reuse installed G2/G4 pipes, approved G1–G4 conveyor decks and G4 triangle collars. The contract allows G1–G4, but a complete rack variant library and G1/G3 pipe examples are not produced here.

Artifacts include scoped editable Blender files, per-tier meshes in three-LOD GLBs, source/texture hashes and Blender/Godot versions. No child agents or paid image requests. Exact assistant token consumption is unavailable (null). First build required one geometry repair; final build is build-v2. {'Owner approved; exact artifacts saved in assets/transport/approved-stacks, with no gameplay placement enabled.' if approved else 'Owner visual approval is pending.'}

{chr(10).join(md)}
'''
(docs/'REVIEW.md').write_text(report)
sources=['tools/blender/transport_stack_render.py','tools/blender/transport_stack_builder.py','scripts/conveyors/transport_stack_visual.gd','tests/conveyors/transport_stack_geometry.py','tests/conveyors/transport_stack_review.gd','tools/package_transport_stack_review.py','data/catalog/transport_stack_visuals.json','docs/asset-workflow/reviews/transport-stacks/BRIEF.md']
(docs/'validation.json').write_text(json.dumps({'status':'owner approved; saved asset library' if approved else 'awaiting owner visual review','build':str(build),'manifest_sha256':sha(build/'manifest.json'),'geometry':geo,'runtime':run,'sources':{f:sha(root/f) for f in sources},'usage':m['usage']},indent=2)+'\n')
print(review/'index.html')
