#!/usr/bin/env python3
"""Package a hash-matched, common-scale coolant tank ladder for owner review."""
import argparse, hashlib, json, shutil, subprocess, zipfile
from pathlib import Path
from asset_job import host_job
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parent / 'review/water-system/coolant-tanks'
DOC = ROOT / 'docs/asset-workflow/reviews/coolant-tanks'
BLENDER = '/Applications/Blender.app/Contents/MacOS/Blender'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p = argparse.ArgumentParser()
    for key in ('g1', 'g3', 'g4', 'preview'): p.add_argument('--' + key, required=True, type=Path)
    a = p.parse_args()
    preview = a.preview.resolve()
    report = json.loads((preview / 'preview-report.json').read_text())
    assert report['passed'], 'Preview failed'
    runtime = json.loads((preview / 'captures/runtime.json').read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(parents=True, exist_ok=True)
    rows = []
    for asset, folder, title, description in [
        ('coolant_tank_g1', a.g1.resolve(), 'G1 · Wooden tower', 'Coopered water cistern, iron hoops, braced timber tower and accessible valve.'),
        ('coolant_valve', ROOT / '.asset-image/material-refresh/coolant_valve-v1', 'G2 · Metal tank', 'Existing tank retained: coated metal reservoir, sight tube and manual control.'),
        ('coolant_tank_g3', a.g3.resolve(), 'G3 · Nitrogen Dewar', 'Vacuum-jacketed liquid nitrogen storage with a pressure-building vaporiser and guarded instruments.'),
        ('coolant_tank_g4', a.g4.resolve(), 'G4 · Four-container helium bank', 'Four towers grouped at the original G2 tank position, about 35% taller; horizontal Dewar moved forward. 8×8 m site, original connection tile preserved.')]:
        dest = OUT / asset
        dest.mkdir(exist_ok=True)
        glb = folder / (asset + '.glb')
        sha = digest(glb)
        assert any(Path(k).name == glb.name and v == sha for k, v in report['installed_in_copy'].items()), 'Capture hash mismatch'
        stamp = {'glb_sha256': sha, 'renderer_sha256': digest(ROOT / 'tools/blender/review_render.py'), 'industry': 'chemistry', 'scale': 12, 'target': [0, 0, 3]}
        if not (dest / 'render-source.json').exists() or json.loads((dest / 'render-source.json').read_text()) != stamp:
            cmd = [BLENDER, '--background', '--factory-startup', '--python-exit-code', '1', '--python', str(ROOT / 'tools/blender/review_render.py'), '--', '--glb', str(glb), '--out', str(dest), '--views', 'iso,ne', '--finish-environment', '--industry', 'chemistry', '--ortho-scale', '12', '--target=0,0,3', '--res', '1200x1200']
            with host_job('coolant ladder review'), (dest / 'render.log').open('w') as log:
                subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True, cwd=ROOT)
            (dest / 'render-source.json').write_text(json.dumps(stamp, indent=2) + '\n')
        for view in ('sw', 'ne', 'strategy'):
            shutil.copy2(preview / 'captures' / (asset + '-' + view + '.png'), dest / ('godot-' + view + '.png'))
        m = json.loads((folder / (asset + '_metrics.json')).read_text())
        rows.append(dict(id=asset, title=title, description=description, glb_sha256=sha,
                         blend_sha256=digest(folder / (asset + '.blend')),
                         lods={l:m[l] for l in ('near', 'medium', 'far')}, runtime=runtime[asset],
                         source_sha256=m['provenance']['source_sha256']))
        if asset != 'coolant_valve':
            assert runtime[asset]['visible_draw_call_delta'] <= 70
            packet = subprocess.check_output(['python3', 'tools/component_briefs.py', 'packet', asset], cwd=ROOT)
            (dest / 'scoped-brief.json').write_bytes(packet)
            (DOC / (asset + '-brief.json')).write_bytes(packet)
        if asset == 'coolant_valve':
            buildings = json.loads((ROOT / 'data/catalog/buildings.json').read_text())
            (dest / 'catalog-snapshot.json').write_text(json.dumps(next(b for b in buildings if b['id'] == asset), indent=2) + '\n')
        for f in folder.iterdir():
            if f.suffix in ('.glb', '.blend', '.json', '.jsonl'): shutil.copy2(f, dest / f.name)
        with zipfile.ZipFile(dest / 'source-and-glb.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
            for f in sorted(dest.iterdir()):
                if f.suffix in ('.glb', '.blend', '.json', '.jsonl'): archive.write(f, f.name)
    for name in ('preview-report.json', 'candidates.json'): shutil.copy2(preview / name, OUT / name)
    for name in report['tests']: shutil.copy2(preview / (name + '.log'), OUT / (name + '.log'))
    warnings = []
    for name in ('ladder_test', 'legibility_test'):
        warnings += [line for line in (preview / (name + '.log')).read_text().splitlines() if line.startswith('WARNING:') or 'silhouettes differ' in line]
    manifest = dict(assets=rows, tests=report['tests'], warnings=warnings, reviewer='primary author; no independent reviewer', visual_review='Completed: common-scale Blender isometric and reverse views; Godot game and strategy captures', agent_tokens=None, child_agents=[], image_api_requests=0,
                    approval='G1/G3/G4 pending owner appearance review; G2 reclassified, preserved geometry; new grades not installed',
                    attempts=[dict(path=str(f), build_report=json.loads((f/'build-report.json').read_text()) if (f/'build-report.json').exists() else None) for f in sorted(a.g4.resolve().parent.glob('g*-v*')) if f.is_dir()])
    for d in (DOC, OUT): (d / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    cards = []
    for r in rows:
        aid = r['id']; near = r['lods']['near']
        cards.append(f'<article><h2>{r["title"]}</h2><a href="{aid}/{aid}-iso.png"><img alt="{r["title"]}" src="{aid}/{aid}-iso.png?v={r["glb_sha256"][:12]}"></a><p>{r["description"]}</p><p>{near["triangles"]:,} triangles · {near["surfaces"]} surfaces · draw delta {r["runtime"]["visible_draw_call_delta"]}</p><p><a href="{aid}/{aid}-ne.png">Reverse view</a> · <a href="{aid}/godot-sw.png">Game view</a> · <a href="{aid}/godot-strategy.png">Strategy view</a> · <a href="{aid}/source-and-glb.zip">Blender + GLB</a></p></article>')
    page = '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Coolant Tank G1–G4</title><style>body{background:#192720;color:#e4e8e2;font:16px/1.55 system-ui;margin:30px auto;max-width:1900px;padding:0 22px}a{color:#acddbf}.row{display:flex;gap:14px;overflow-x:auto}article{flex:1;min-width:280px;background:#25382d;padding:14px}img{width:100%;display:block}h2{font-size:18px}.note{padding:16px;background:#3d422a}</style><h1>Coolant Tank · G1 → G2 → G3 → G4</h1><p>Same isometric camera, lighting and scale. G1–G3 occupy 6 × 6 m; G4 expands to 8 × 8 m. The north connection tile and 0.65 m dock height are preserved by keeping the northwest placement anchor and growing east/south. Upgrading requires those extra tiles to be free. The ladder reserves 6.8 m overhead.</p><p class="note">Appearance review: new G1/G3/G4 remain staged. G2 is the retained existing tank. Coolant compatibility, liquid phases, replenishment and thermal operation need a separate gameplay pass. These tanks store and deliver coolants; they do not create free refrigeration.</p><p><a href="ENGINEERING.md">Engineering and contracts</a> · <a href="REVIEW.md">Checks and runtime cost</a> · <a href="manifest.json">Provenance and attempts</a></p><div class="row">''' + ''.join(cards) + '</div></html>'
    (OUT / 'index.html').write_text(page)
    md = ['# Coolant Tank G1–G4', '', 'G4 revised to a compact 2×2 tower bank at the former G2 tank position, about 35% taller, with the Dewar forward on the 8×8 m site. G1–G3 remain 6×6 m. Preserve the northwest placement anchor and north dock tile/height; require clear east/south expansion. New geometry remains staged for appearance review.', '', '<table><tr>' + ''.join('<td>' + r['title'] + '<br><img width="400" src="http://127.0.0.1:8734/coolant-tanks/' + r['id'] + '/' + r['id'] + '-iso.png"></td>' for r in rows) + '</tr></table>', '', '| Grade | Triangles near / medium / far | Surfaces near / medium / far | Visible draw delta |', '|---|---|---|---|']
    for r in rows:
        md.append('| ' + r['title'] + ' | ' + ' / '.join(str(r['lods'][l]['triangles']) for l in ('near','medium','far')) + ' | ' + ' / '.join(str(r['lods'][l]['surfaces']) for l in ('near','medium','far')) + ' | ' + str(r['runtime']['visible_draw_call_delta']) + ' |')
    md += ['', '## Upgrade anchoring', '', 'The G4 contract declares the 4×4 tile exception. `python3 tools/test_coolant_upgrade_contract.py` verifies both physical socket positions remain unchanged through all four rotations with the northwest placement tile retained. Extra east/south tiles must be clear; future gameplay integration must enforce that requirement.', '', '## Validation', ''] + ['- ' + v['summary'] for v in report['tests'].values()]
    md += ['- Strict triangle/surface limits, material eligibility and paint coverage apply. Runtime draw-delta cap is 70 per new asset; legacy G2 is measured, not rebuilt.', '- Selected new pipe routes pass surface-intersection checks against authored meshes at every LOD. Named intended joints are documented; positive elbow inside radii are asserted. This is not complete volume-containment, load or thermal simulation.', '- G1 is an explicit documented primitive wooden first-rung exception to the usual TL2 module rule. The validator still rejects undocumented TL1 modules.', '- Source, brief, kit, textures, Blender/tool versions and artifact hashes are recorded. Token usage is unavailable, not zero; no child agents or image-generation calls were used.', '- Runtime captures are isolated real-scene measurements, not a many-building benchmark. Frame intervals include presentation overhead and are not asset GPU time.', '', '## Remaining visual diagnostics', ''] + ['- ' + w for w in warnings]
    md += ['', 'Silhouette/legibility diagnostics remain review evidence. G2 predates named hero bounds; no complete measured hero-growth claim is made. Static exterior geometry has no working fluid animation.', '', 'See [engineering notes](ENGINEERING.md) for component references and gameplay boundaries.']
    (DOC / 'REVIEW.md').write_text('\n'.join(md) + '\n')
    for name in ('ENGINEERING.md', 'REVIEW.md'): shutil.copy2(DOC / name, OUT / name)
    print(OUT / 'index.html')

if __name__ == '__main__': main()
