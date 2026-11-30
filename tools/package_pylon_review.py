"""Package the pylon ladder and G3 structural revision with reproducible provenance."""
import argparse
import hashlib
import html
import json
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('build', type=Path)
args = p.parse_args()
root = Path(__file__).resolve().parents[1]
build = args.build.resolve()
review = build.parent
docs = root / 'docs/asset-workflow/reviews/pylons'
manifest = json.loads((build / 'manifest.json').read_text())
runtime = json.loads((build / 'godot/runtime-checks.json').read_text())
geometry = json.loads((build / 'geometry-checks.json').read_text())
assert not runtime['failures'] and not geometry['failures']
old = json.loads((review / 'build-v1/manifest.json').read_text())
assert all(manifest['grades'][g]['anchors'] == old['grades'][g]['anchors'] for g in old['grades'])
assert all(manifest['grades'][g]['artifacts'][f'pylon_g{g}.glb'] == old['grades'][g]['artifacts'][f'pylon_g{g}.glb'] for g in ('1', '2', '4'))
cards = []
rows = []
for grade in manifest['contract']['grades']:
    g = grade['grade']
    prefix = f'{build.name}/renders/pylon_g{g}'
    title = f"G{g} · {grade['nominal_kv']} kV" if grade['nominal_kv'] else 'G1 · Timber pole'
    image = f'{prefix}-iso.png'
    assert (review / image).is_file(), image
    triangles = manifest['grades'][str(g)]['metrics']['near']['triangles']
    cards.append(f'''<article><h2>{title}</h2><a href="{image}"><img src="{image}" alt="{title} isometric view"></a>
      <p>{html.escape(grade['label'])}</p><p>{triangles:,} near triangles</p>
      <p><a href="{prefix}-south.png">Front</a> · <a href="{prefix}-ne.png">Reverse</a> ·
      <a href="{build.name}/pylon_g{g}.blend">Blender</a> · <a href="{build.name}/pylon_g{g}.glb">GLB</a></p></article>''')
    rows.append(f'| G{g} | {grade["nominal_kv"] or "Unspecified"} | {triangles:,} | ![G{g}](<{review / image}>) |')
page = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Overground pylons · G1–G4</title><style>
body{{font:16px/1.5 system-ui;background:#161d23;color:#edf1f3;margin:0;padding:32px}}main{{max-width:1800px;margin:auto}}
h1{{margin:0}}a{{color:#9ed7ff}}.row{{display:grid;grid-template-columns:repeat(4,minmax(240px,1fr));gap:16px;overflow-x:auto}}
article{{background:#232d35;border-radius:12px;padding:16px}}h2{{font-size:20px}}img{{width:100%;display:block;border-radius:8px}}
.comparison{{display:grid;grid-template-columns:1fr 1fr;gap:20px;max-width:1200px}}.note{{color:#bdcbd4}}figure{{margin:0}}
</style><main><h1>Overground pylons · G1–G4</h1>
<p>G3 revision: broader mast head, full-width braced fork roots, thicker main members and reinforcing plates.</p>
<p class="note">Appearance candidates. Individual views are enlarged to fit; the overview below uses one common scale.
Wire spans and routing are the next stage. G1 voltage is not assigned.</p><div class="row">{''.join(cards)}</div>
<h2>All grades at the same scale</h2><a href="{build.name}/godot/ladder-isometric.png"><img src="{build.name}/godot/ladder-isometric.png" alt="G1–G4 at common scale in Godot"></a>
<h2>G3 fork revision</h2><div class="comparison"><figure><figcaption>Previous narrow junction</figcaption><img src="build-v1/renders/pylon_g3-south.png" alt="Previous G3"></figure>
<figure><figcaption>Reinforced junction</figcaption><img src="{build.name}/renders/pylon_g3-south.png" alt="Revised G3"></figure></div>
<p>{runtime['checks']} Godot checks passed. All LODs checked for structural members crossing future straight conductor centrelines.
Wire markers, overall envelope and foundation positions are unchanged in this revision. G1/G2/G4 GLBs are unchanged.</p>
<p><a href="{build.name}/manifest.json">Artifact/source hashes</a> · <a href="{build.name}/godot/runtime-checks.json">Runtime checks</a> ·
<a href="{build.name}/geometry-checks.json">Geometry checks and scope</a></p></main></html>'''
(review / 'index.html').write_text(page)
md = f'''# Overground pylon appearance review

[Open the HTML review](<{review / 'index.html'}>).

G1 timber, G2 100kV, G3 400kV, G4 800kV. These are straight-line supports; cable spans, routing and installation remain separate. G1 nominal voltage is unspecified. No gameplay capacity or technology levels were invented.

## G3 revision

The former fork pinched to two narrow points on a 1.6m-wide mast head. The revised head is 3.1m wide, with a 0.9m-wide root for each fork, four load-bearing chords per arm, triangulation on all four faces, knee braces into the upper mast and paired bolted reinforcing plates. The middle conductor window stays clear. Overall envelope, foundations and wire anchors remain unchanged. G1/G2/G4 GLB hashes remain identical to build-v1.

![G3 revised](<{build / 'renders/pylon_g3-iso.png'}>)

## Ladder

| Grade | Nominal kV | Near triangles | Isometric |
|---|---:|---:|---|
{chr(10).join(rows)}

## Verification

{runtime['checks']} Godot checks passed: import, all LODs, material/UV presence, bounds, rotated wire markers and surface/triangle budgets. {geometry['checks']:,} straight-conductor versus structural-member checks passed. These checks do not simulate structural loads, conductor sag, wind swing or electrical flashover clearances. Visual review used Blender front/isometric/reverse captures and Godot near/medium/far captures.

Sources and engineering references are in [the scoped contract](scoped-contract.json). Geometry sources, textures, artifact hashes and tool versions are recorded in manifest.json and validation.json. Primary agent only; no child agents or image API calls. Exact token usage is unavailable rather than estimated.
'''
(docs / 'REVIEW.md').write_text(md)
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
tracked = ['tools/blender/pylon_builder.py','tools/blender/lattice_shapes.py','tools/blender/review_render.py','tools/package_pylon_review.py','tests/pylon_geometry.py','tests/pylon_review.gd','docs/asset-workflow/reviews/pylons/BRIEF.md','docs/asset-workflow/reviews/pylons/scoped-contract.json']
validation = {'status':'awaiting visual approval','build':str(build),'runtime':runtime,'geometry':geometry,'manifest_sha256':sha(build/'manifest.json'),'sources':{f:sha(root/f) for f in tracked},'wire_anchors_unchanged':True,'other_grade_glbs_unchanged':True,'usage':manifest['usage'],'revision_history':[{'build':'build-v1','role':'initial candidate ladder'},{'build':build.name,'role':'G3 reinforced fork after owner feedback'}]}
(docs / 'validation.json').write_text(json.dumps(validation,indent=2)+'\n')
print(review / 'index.html')
