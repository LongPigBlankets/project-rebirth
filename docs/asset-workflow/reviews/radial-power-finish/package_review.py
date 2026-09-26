"""Package the radial correction and overlay it on the earlier ladder gallery.

Run from this worktree. Other ladder artifacts stay pinned to commit 268168a.
"""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess

W = Path.cwd()
R = W.parent
D = R / 'review/radial-power-finish'
G = R / 'review/dark-iron-retort'
T = W / 'docs/asset-workflow/reviews/radial-power-finish'
B = W / '.asset-image/radial-power-finish/build-01'
P = W / '.asset-image/radial-power-finish/preview-01'
A = 'supercritical_co2_turbine'
SNAPSHOT = '268168a'
read = lambda p: json.loads(p.read_text())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
manifest = read(B / 'source-manifest.json')
for path, digest in manifest['sources'].items():
    assert sha(W / path) == digest, path
report = read(P / 'preview-report.json')
assert report['passed']
log = (P / 'power_finish_test.log').read_text()
assert '89 checks, 0 failures' in log and 'SCRIPT ERROR' not in log
metrics = read(B / (A + '_metrics.json'))
old = read(W / '.asset-image/dark-iron-retort/accepted-builds' / A / (A + '_metrics.json'))
assert all(metrics[lod]['triangles'] == old[lod]['triangles'] for lod in ('near', 'medium', 'far'))
for view in ('sw', 'ne', 'strategy'):
    shutil.copy2(P / 'captures' / f'{A}-{view}.png', D / f'{A}-game-{view}.png')
for name in ('preview-report.json', 'power_finish_test.log'):
    shutil.copy2(P / name, D / name)
shutil.copy2(W / '.asset-image/radial-power-finish/usage.jsonl', D / 'usage.jsonl')
shutil.copy2(B / 'source-manifest.json', D / 'source-manifest.json')
# Preserve the immediately preceding look once; repeated packaging is safe.
if not (D / 'before-iso.png').exists():
    shutil.copy2(G / (A + '-iso.png'), D / 'before-iso.png')
notes = '''# Radial sCO₂: power paint and concrete floor

The floor was black because the finish policy mapped Base_plinth's DurableAlloy_Base token to DarkAlloy unless its name contained “concrete”. The plinth now explicitly uses FineConcrete. The earlier radial design also lacked paintable power enclosures.

Six cool enclosure components now use shared CleanEnamel: epicyclic gear housing, generator gear case, gear inspection cover, local control panel, lube oil tank and lube pump motor. The game factory applies the exact shared power colour. Hot casings, pressure pipes, flanges, insulation, shafts, gauges and screens retain their separate materials. Existing surface-only UV/weathering guards apply.

Validation: 148 preview checks and 89 runtime finish checks pass, including the exact power tint, separate concrete/enamel roles and portable material maps. Near/medium/far triangles remain 18,316 / 8,356 / 3,876. Counted surfaces are 8 / 8 / 7 within the existing cap of 10. Visible draw delta is 45 (previously 40) on Apple M5 Pro, GL compatibility, 1600×900. Frame p50/p95 is 8.44 / 8.558 ms for the whole scene with vsync; this is not per-asset GPU time. Existing report-only accent/port warnings remain. No geometry or motion-clearance approval is implied.

Reviewed by the primary assistant in Blender isometric/reverse and actual Godot views. No child agents or image API calls; assistant token counts unavailable. This is a staged visual correction, not a game installation or owner approval. Editable Blender and GLB downloads are on the HTML page.

The preceding ladder gallery now displays this radial correction. Other ladder artifacts retain their original source hashes, pinned to commit 268168a; they were not rebuilt in this pass. The earlier full-ladder test report applies to that earlier snapshot. The focused report here applies to the corrected radial export.
'''
(D / 'README.md').write_text(notes)
base = '../../worktree/.asset-image/radial-power-finish/build-01/' + A
page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Radial sCO₂ · power materials</title><style>body{margin:0;background:#17211e;color:#e8eee8;font:16px/1.5 system-ui}main{max-width:1450px;margin:auto;padding:24px}a{color:#b6dbc4}p{max-width:1000px}.row{display:grid;grid-template-columns:1fr 1fr;gap:16px}figure{margin:0;background:#25332c}img{display:block;width:100%}figcaption{padding:12px}nav{display:flex;gap:20px;flex-wrap:wrap;margin:20px 0}</style><main><h1>Radial sCO₂ · power materials</h1><p>Power burgundy on the cool gear housings, oil tank and control cabinet. Grey concrete on the foundation. Pressure machinery, fittings and insulation keep their distinct finishes.</p><nav><a href="../dark-iron-retort/">Full ladders</a><a href="README.md">Review notes</a><a href="provenance.json">Provenance</a><a href="preview-report.json">Game checks</a>'''
page += f'<a href="{base}.blend">Blender</a><a href="{base}.glb">GLB</a></nav>'
for pairs in [[('before-iso.png','Before · alloy floor and unpainted enclosures'),(A+'-iso.png','After · concrete foundation and power enamel')],[(A+'-ne.png','Reverse · material separation'),(A+'-game-sw.png','Actual Godot preview · power tint')]]:
    page += '<div class="row">' + ''.join(f'<figure><a href="{src}"><img src="{src}" alt="{caption}"></a><figcaption>{caption}</figcaption></figure>' for src, caption in pairs) + '</div>'
page += '<p>237 checks pass · 18,316 near triangles (unchanged) · 8 surfaces · measured draw delta 45. Staged for review.</p></main></html>'
(D / 'index.html').write_text(page)
provenance = {'asset_id': A, 'status': 'staged for review', 'source_provenance': manifest,
 'artifacts': {str(B / (A + s)): sha(B / (A + s)) for s in ('.glb','.blend','_metrics.json')},
 'tests': {'preview_checks': 148, 'runtime_finish_checks': 89, 'passed': True},
 'runtime': report['runtime'][A], 'agent_usage': {'builder': 'primary assistant', 'reviewer': 'same assistant', 'child_agents': 0, 'image_api_calls': 0, 'input_tokens': None, 'output_tokens': None}}
provenance['files'] = {f.name: sha(f) for f in D.iterdir() if f.is_file() and f.name != 'provenance.json'}
(D / 'provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
# Overlay only the radial row; keep other source manifests historically accurate.
prior = read(G / 'provenance.json')
for row in prior['rows']:
    if row['id'] != A:
        for path, digest in row['source_provenance']['sources'].items():
            if sha(W / path) != digest:
                content = subprocess.check_output(['git','show', SNAPSHOT+':'+path], cwd=W)
                assert hashlib.sha256(content).hexdigest() == digest, path
        row['source_snapshot_commit'] = SNAPSHOT
        continue
    row.update(source_provenance=manifest, artifacts=provenance['artifacts'], runtime=report['runtime'][A],
               triangles={lod: metrics[lod]['triangles'] for lod in ('near','medium','far')},
               surfaces={lod: metrics[lod]['surfaces'] for lod in ('near','medium','far')},
               subtitle='TL5 · power burgundy and concrete foundation', focused_review='../radial-power-finish/')
    row.pop('source_snapshot_commit', None)
for suffix in ('iso','ne','top','game-sw','game-ne','game-strategy'):
    shutil.copy2(D / f'{A}-{suffix}.png', G / f'{A}-{suffix}.png')
page = (G / 'index.html').read_text()
page = page.replace(f'../../worktree/.asset-image/dark-iron-retort/accepted-builds/{A}/{A}', base)
page = page.replace('TL5 · authoritative sCO₂ design', 'TL5 · power burgundy and concrete foundation')
page = re.sub(r'(G3 · radial sCO₂</b>.*?<small>18,316 triangles · )\d+( surfaces)', r'\g<1>8\2', page)
link = '<a href="../radial-power-finish/">Radial paint & concrete correction</a>'
if link not in page: page = page.replace('<nav>', '<nav>' + link, 1)
(G / 'index.html').write_text(page)
notes_path = G / 'README.md'
earlier_notes = notes_path.read_text()
correction_note = '> Radial sCO₂ was subsequently corrected with power enamel and a concrete plinth: 8 near surfaces, draw delta 45. [Current radial evidence](../radial-power-finish/README.md). The counts and full-ladder tests below describe the preceding snapshot.\n\n'
if correction_note not in earlier_notes:
    notes_path.write_text(correction_note + earlier_notes)
prior['validation_scope'] = {'original_ladders': SNAPSHOT, 'corrected_radial': '../radial-power-finish/preview-report.json', 'corrected_radial_finish_checks': 89}
prior['files'] = {str(f): sha(f) for f in G.iterdir() if f.is_file() and f.name != 'provenance.json'}
(G / 'provenance.json').write_text(json.dumps(prior, indent=2) + '\n')
for name in ('README.md','provenance.json','preview-report.json','power_finish_test.log','source-manifest.json','usage.jsonl'):
    shutil.copy2(D / name, T / name)
print(D / 'index.html')
