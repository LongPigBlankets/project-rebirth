"""Package the TL3 hot-blast candidate, preserving approved ladder artifacts."""
from pathlib import Path
import hashlib
import json
import struct

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT.parent / 'review/water-system/furnace-g2'
DOC = ROOT / 'docs/asset-workflow/reviews/furnace-g2'
def read(p): return json.loads(p.read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p, data): p.write_text(json.dumps(data, indent=2) + '\n')

rows = read(BASE / 'selection.json')['assets']
row = rows[1]
m = read(Path(row['manifest']))
runtime = read(BASE / 'godot-v5/runtime-checks.json')
assert not runtime['failures']
for key, ext in [('glb', '.glb'), ('blend', '.blend')]:
    assert sha(Path(row[key])) == m['artifacts'][ext]
for p, h in m['sources'].items():
    assert sha(ROOT / p) == h, p
assert m['markers'] == read(Path(rows[0]['manifest']))['markers']
assert m['footprint_m'] == [10, 10]
approval = read(ROOT / 'docs/asset-workflow/reviews/furnace-g3/APPROVAL.json')
for artifact in approval['artifacts'].values():
    assert sha(Path(artifact['path'])) == artifact['sha256']
prior_approval = read(DOC / 'APPROVAL-v3.json')
for artifact in prior_approval['artifacts'].values():
    assert sha(Path(artifact['path'])) == artifact['sha256']
junctions = read(BASE / 'junctions-v5/junction-checks.json')
assert len(junctions) == 6
assert all(v['manifold'] and v['nonadjacent_triangle_intersections'] == 0 for v in junctions.values())
pictures = sorted(str(p.relative_to(BASE)) for folder in ['godot-v5', 'blender-v5', 'junctions-v5'] for p in (BASE / folder).glob('*.png'))
assert len(pictures) == 28
raw = Path(row['glb']).read_bytes()
length = struct.unpack_from('<I', raw, 12)[0]
gltf = json.loads(raw[20:20+length]); blob = raw[length+28:]
textures = []
for im in gltf.get('images', []):
    v = gltf['bufferViews'][im['bufferView']]
    b = blob[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']]
    textures.append(dict(name=im.get('name'), bytes=len(b), sha256=hashlib.sha256(b).hexdigest()))
paths = ['tools/package_furnace_hotblast_review.py', 'tools/blender/furnace_hotblast_review.py', 'tests/furnace_finishes_review.gd', 'scripts/steel_factory.gd', 'scripts/building_finish.gd', 'scripts/lighting_controller.gd']
report = dict(status='appearance approval pending; not installed', asset=row, build=m, runtime=runtime,
    junction_mesh_checks=junctions, g1_marker_identity=True, g3_approval_verified=approval, prior_ceramic_approval=prior_approval,
    style_token_tests=7, glb_bytes=len(raw), embedded_textures=textures,
    sources={p:sha(ROOT/p) for p in paths}, captures={p:sha(BASE/p) for p in pictures},
    reviewer='Primary author; not independent review',
    usage=dict(child_agents=[], image_api_calls=0, tokens=None, reason='Exact asset-linked token usage unavailable', saved_revisions=5,
        repairs=['Separated stove flue, cold blast and fuel gas runs', 'Routed dust-pot gas branch clear of relocated ladder', 'Added platform guardrail opening at ladder', 'Changed large shells to rougher sheet steel and clarified blue bands', 'Exposed main hearth ceramic: 240 curved refractory blocks, staggered joints and local tap staining; all other surface UV/weathering preserved', 'Replaced receiving bay with tapered hopper and continuous throat through a cut lift-boot opening', 'Moved hopper support posts outside tapered walls after close-up inspection']))
costs = '\n'.join(f"| {lod} | {m['metrics'][lod]['triangles']:,} | {m['metrics'][lod]['surfaces']} |" for lod in ['near','medium','far'])
md = f'''# Furnace G2 — hot-blast furnace

TL3 · 10×10 m · appearance candidate, not installed. [Review gallery](http://127.0.0.1:8734/furnace-g2/).

Two domed regenerative stoves, a primary dust separator and separate cold-blast, insulated hot-blast, fuel-gas, top-gas and flue networks upgrade the approved G1 shaft and charging lift, with exposed ceramic replacing the central brick hearth finish. Large shells use rougher shared sheet steel; fittings use working steel, with dark iron braces and metallurgy-blue bands. The existing refractory maps provide the warm ceramic finish; the shared concrete foundation remains unchanged. The old masonry loading bay is replaced by a sheet-steel hopper with a rolled dark rim, external support legs and a continuous tapered throat into a cut opening in the lift boot. The receiving marker stays in its original position. The exposed ceramic is a stylised presentation of the lining, not a ceramic pressure shell. Dark steel retaining bands remain in place.

Hot-blast stoves store heat in refractory checkerwork and alternate heating/blast duty ([Primetals reference](https://www.primetals.com/en/portfolio/solutions/ironmaking/blast-furnace/hot-blast-stoves/)). This is a compressed game layout; two stoves and the dust pot are not a complete industrial plant or capacity claim. G1 already has a bustle ring; G2 adds explicit regenerative heat-recovery equipment.

All ten G1 markers are exactly preserved, with the same 10×10 m footprint and ventilation docking. Approved G3 remains byte-identical. G3 is the separate TL4 twin-EAF step at 12×10 m; the historical single EAF is not current G2.

Validation: {runtime['checks']} Godot checks passed across G1–G3, including rotated markers, geometry bounds, material maps, LOD budgets and ventilation docking. Seven style-token tests passed. Six saved near-LOD meshes (five service networks and the hopper shell) are manifold with zero nonadjacent triangle intersections; all three builds also check network connectivity and targeted triangle clearances. These tests are scoped geometry checks, not exhaustive physical validation. The author inspected Blender and Godot near/reverse/top views and service close-ups.

| LOD | Triangles | Material surfaces |
|---|---:|---:|
{costs}

Costs are measured geometry, not FPS or GPU timings. Predeclared budgets are 55k/30k/16k triangles and 20 surfaces. Build source, brief, contract, kit, texture and artifact hashes plus Blender/Godot versions are in manifest.json. No image generation or child agents were used; exact token usage is unavailable.

Static rest pose only. The ceramic revision (build-v3) is owner-approved and preserved with an artifact-hashed receipt. The new hopper revision needs appearance review. Installation, upgrade/save migration, recipes and operational animation remain separate work. Diagnostic service captures isolate geometry and do not apply the game category tint.

Rebuild with tools/blender/furnace_hotblast_g2.py in background Blender, --kind furnace_g2 --output NEW_DIR --project REPO. Update selection.json, capture using tests/furnace_finishes_review.gd through the render shim, render Blender and service inspection views, then run tools/package_furnace_hotblast_review.py. Preserve old revision directories.
'''
current_approval = read(DOC/'APPROVAL.json') if (DOC/'APPROVAL.json').exists() else None
if current_approval and all(current_approval['artifacts'][k]['sha256'] == sha(Path(row[k])) for k in ['blend','glb']):
    report['status'] = current_approval['status']
    report['approval'] = current_approval
    md = md.replace('appearance candidate, not installed.', 'appearance approved; not installed.')
    md = md.replace('The new hopper revision needs appearance review.', 'The hopper revision (build-v5) is also owner-approved.')
else:
    current_approval = None
for dest in [DOC, BASE]:
    write(dest/'manifest.json', report)
    (dest/'REVIEW.md').write_text(md)
(BASE/'CONTRACT.json').write_text((DOC/'CONTRACT.json').read_text())
(BASE/'BRIEF.md').write_text((DOC/'BRIEF.md').read_text())
write(DOC/'staged-materials.json', dict(status=current_approval['status'] if current_approval else 'awaiting approval', assets={'furnace_g2':dict(glb=row['glb'], blend=row['blend'], review='docs/asset-workflow/reviews/furnace-g2/manifest.json')}))
links = ' · '.join(f'<a href="{p}">{Path(p).stem}</a>' for p in pictures if 'furnace_g2' in p or 'junctions' in p)
files = ' · '.join(f'<a href="{Path(row[k]).relative_to(BASE)}">{k.upper()}</a>' for k in ['blend','glb'])
cards = ''.join(f'<article><h2>G{g} · TL{g+1}</h2><p>{name}</p><a href="godot-v5/furnace_g{g}-near.png"><img src="godot-v5/furnace_g{g}-near.png" alt="Furnace grade {g}"></a></article>' for g,name in [(1,'Blast furnace · 10×10 m'),(2,'Hot-blast furnace · 10×10 m · review'),(3,'Twin EAF · 12×10 m · approved')])
page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Furnace G2 — hot blast</title><style>body{max-width:1550px;margin:auto;padding:24px;background:#18232c;color:#eff3f6;font:16px/1.5 system-ui}a{color:#9ad7ff}img{width:100%;border-radius:10px}.row{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}article{background:#293844;padding:16px;border-radius:10px}@media(max-width:800px){.row{grid-template-columns:1fr}}</style><h1>G2 · Hot-blast furnace</h1><p>TL3 · 10×10 m · two domed regenerative stoves · appearance review</p><a href="godot-v5/furnace_g2-near.png"><img src="godot-v5/furnace_g2-near.png" alt="G2 hot-blast furnace"></a>'''+f'<div class="row">{cards}</div><h2>Same-scale ladder comparison</h2><a href="godot-v5/furnace-ladder.png"><img src="godot-v5/furnace-ladder.png" alt="G1 G2 G3 at matching scale"></a><h2>Loading hopper</h2><img src="junctions-v5/loading-hopper.png" alt="Open tapered steel hopper on an external frame"><h2>Rear services and access</h2><img src="godot-v5/furnace_g2-reverse.png" alt="Rear service pipes"><h2>Exposed ceramic hearth</h2><img src="junctions-v5/ceramic-hearth.png" alt="Curved refractory blocks with dark retaining bands"><h2>Top view</h2><img src="godot-v5/furnace_g2-top.png" alt="Footprint and service layout"><p>{links}</p><p>{files}</p><p>{runtime["checks"]} game-renderer checks passed. All ten G1 markers preserved. G2 appearance approval and installation pending.</p><p><a href="REVIEW.md">Review and costs</a> · <a href="CONTRACT.json">Contract</a> · <a href="manifest.json">Provenance</a></p></html>'
if current_approval:
    page = page.replace('· appearance review', '· appearance approved').replace('· 10×10 m · review', '· 10×10 m · approved').replace('G2 appearance approval and installation pending.', 'G2 appearance approved; installation pending.')
(BASE/'index.html').write_text(page)
print(BASE/'index.html')
