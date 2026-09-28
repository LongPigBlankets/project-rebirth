#!/usr/bin/env python3
"""Package the bounded chamber/burner/lance finish review; never install assets."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile
from asset_job import host_job

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / '.asset-image/material-refresh'
OUT = ROOT.parent / 'review/water-system/metallurgy-finishes'
DOC = ROOT / 'docs/asset-workflow/reviews/metallurgy-finishes'
FAMILIES = {'Process chambers': ['process_chamber_g2', 'process_chamber_g3', 'process_chamber_g4'],
            'Burners': ['burner_g1', 'burner_g2', 'burner_g3', 'burner_g4'],
            'Injection lances': ['injection_lance', 'electric_injection_lance']}
BLENDER = '/Applications/Blender.app/Contents/MacOS/Blender'

def latest(asset):
    versions = [p for p in STAGE.glob(asset + '-v*') if (p / 'build-report.json').exists()]
    return max(versions, key=lambda p: int(p.name.rsplit('-v', 1)[1]))

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def preview_for(asset, stage, industry):
    expected = digest(stage / (asset + '.glb'))
    for path in sorted(STAGE.glob('preview-*/preview-report.json'), key=lambda p: p.stat().st_mtime, reverse=True):
        report = json.loads(path.read_text())
        if not report.get('passed'): continue
        installed = report.get('installed_in_copy', {})
        if not any(Path(name).name == asset + '.glb' and value == expected for name, value in installed.items()): continue
        specs = json.loads((path.parent / 'candidates.json').read_text())
        if not any(c['id'] == asset and c.get('industry') == industry for c in specs): continue
        return path.parent
    raise ValueError('No passing Godot preview matches current GLB and industry: ' + asset)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--render', action='store_true')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for family, assets in FAMILIES.items():
        for asset in assets:
            stage = latest(asset)
            metrics = json.loads((stage / (asset + '_metrics.json')).read_text())
            industry = 'power' if family == 'Burners' else 'metallurgy'
            scale, target = (16, '0,0,3.5') if family == 'Process chambers' else (10, '0,0,2.4')
            render_stamp = OUT / asset / 'render-source.json'
            render_source = {'glb_sha256': digest(stage / (asset + '.glb')), 'industry': industry, 'camera': [scale, target]}
            if args.render:
                cmd = [BLENDER, '--background', '--factory-startup', '--python-exit-code', '1',
                       '--python', str(ROOT / 'tools/blender/review_render.py'), '--',
                       '--glb', str(stage / (asset + '.glb')), '--out', str(OUT / asset),
                       '--views', 'iso,ne', '--finish-environment', '--industry', industry,
                       '--ortho-scale', str(scale), '--target', target, '--res', '1000x1000']
                with host_job('finish review ' + asset), (stage / 'finish-render.log').open('w') as log:
                    subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
                render_stamp.write_text(json.dumps(render_source, indent=2) + '\n')
            elif not render_stamp.is_file() or json.loads(render_stamp.read_text()) != render_source:
                raise ValueError(asset + ' needs fresh renders: run with --render')
            for view in ('iso', 'ne'):
                assert (OUT / asset / (asset + '-' + view + '.png')).is_file(), asset + ' needs renders'
            preview = preview_for(asset, stage, industry)
            runtime = json.loads((preview / 'captures/runtime.json').read_text())
            spec_family = 'process_chambers' if family == 'Process chambers' else 'burners' if family == 'Burners' else 'lances'
            spec = next(c for c in json.loads((ROOT / 'tools/candidates' / (spec_family + '.json')).read_text())['candidates'] if c['id'] == asset)
            baseline = spec.get('material_study', {}).get('baseline_surface_budget', spec['budget']['surfaces'])
            record = {'id': asset, 'family': family, 'stage': str(stage),
                      'sha256': {ext: digest(stage / (asset + ext)) for ext in ('.blend', '.glb')},
                      'lods': {lod: metrics[lod] for lod in ('near', 'medium', 'far')},
                      'source_manifest': str(stage / 'source-manifest.json'),
                      'source_sha256': metrics['provenance']['source_sha256'],
                      'runtime': runtime.get(asset), 'industry': industry, 'game_preview': str(preview),
                      'approval': 'appearance accepted; staged' if family == 'Injection lances' else 'revised candidate; owner review pending',
                      'original_surface_limit': baseline,
                      'original_surface_limit_passed': metrics['near']['surfaces'] <= baseline,
                      'surface_study': spec.get('material_study'),
                      'attempts': [{'path': str(p), 'passed': (p / 'build-report.json').exists()} for p in sorted(STAGE.glob(asset + '-v*'))]}
            receipt = DOC / 'approval.json'
            if receipt.is_file():
                accepted = json.loads(receipt.read_text()).get('assets', [])
                if any(row['id'] == asset and row['sha256'] == record['sha256'] for row in accepted):
                    record['approval'] = 'appearance accepted; staged'
            records.append(record)
            dest = OUT / asset
            for suffix in ('-surfaces-near.json', '_metrics.json'):
                shutil.copy2(stage / (asset + suffix), dest / (asset + suffix))
            shutil.copy2(stage / 'source-manifest.json', dest / 'source-manifest.json')
            for view in ('sw', 'ne', 'strategy'):
                shutil.copy2(preview / 'captures' / (asset + '-' + view + '.png'), dest / ('godot-' + view + '.png'))
            shutil.copy2(preview / 'preview-report.json', dest / 'game-preview-report.json')
            with zipfile.ZipFile(dest / 'source-and-glb.zip', 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
                for suffix in ('.blend', '.glb', '_metrics.json', '-surfaces-near.json'):
                    archive.write(stage / (asset + suffix), asset + suffix)
                archive.write(stage / 'source-manifest.json', 'source-manifest.json')
                for proof in stage.glob(asset + '-masonry-uv-*.json'):
                    archive.write(proof, proof.name)
    for name in ('ENGINEERING.md', 'REVIEW.md', 'HEAT.md', 'MATERIAL-BASELINE.md'): shutil.copy2(DOC / name, OUT / name)
    report = {'scope': 'Nine staged material candidates; no game installation', 'assets': records,
              'reviewer': 'primary author; not independent', 'agent_tokens': None,
              'child_agents': [], 'new_texture_sets': [], 'image_api_requests': 0}
    for root in (DOC, OUT): (root / 'manifest.json').write_text(json.dumps(report, indent=2) + '\n')
    sections = []
    for family, assets in FAMILIES.items():
        cards = []
        for asset in assets:
            r = next(x for x in records if x['id'] == asset)
            m = r['lods']['near']
            title = asset.replace('_', ' ').title()
            cards.append(f'<article><h3>{title}</h3><a href="{asset}/{asset}-iso.png"><img src="{asset}/{asset}-iso.png?v={r["sha256"][".glb"][:12]}" alt="{title} material candidate"></a><p>{m["triangles"]:,} near triangles · {m["surfaces"]} material surfaces (excluding bands)</p><p><a href="{asset}/{asset}-ne.png">Reverse</a> · <a href="{asset}/godot-sw.png">In game</a> · <a href="{asset}/godot-strategy.png">Strategy scale</a> · <a href="{asset}/{asset}-surfaces-near.json">Surface decisions</a> · <a href="{asset}/{asset}_metrics.json">Metrics</a> · <a href="{asset}/source-and-glb.zip">Blend + GLB</a></p></article>')
        sections.append(f'<h2>{family}</h2><div class="row">'+''.join(cards)+'</div>')
    page = '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Metallurgy material review</title><style>body{margin:32px auto;max-width:1800px;padding:0 24px;background:#18221f;color:#e0e6df;font:16px/1.5 system-ui}a{color:#adddc3}.row{display:flex;gap:14px;overflow-x:auto}article{flex:1;min-width:290px;background:#28352e;padding:14px}img{width:100%}h3{margin:4px 0}p{max-width:1200px}article p{font-size:14px}.notice{padding:16px;background:#423d28}table{border-collapse:collapse}td,th{padding:10px;border-bottom:1px solid #506055;text-align:left}</style><h1>Chambers, burners and injection lances</h1><p>G1 burner has octagonal masonry with matching iron bands. Process Chamber G2 has a 2.1 m tall stepped brick dome, with one wall-sized brick course per step. Burners use power/heating burgundy across industries; chambers and lances retain metallurgy blue. Each ladder uses a consistent isometric camera, lighting and scale; click any image to inspect it.</p><p class="notice">Staged candidates, not installed. Chamber G2: 18/16 surfaces; Chamber G4: 25/20; Burner G3: 12/10; Lance G2: 12/10. These four exceed the unchanged production limits; proposed allocations are for review only. Brick, refractory, hot effects, insulation and semantic details are handled separately. This is an author review, not independent engineering certification.</p><p><a href="HEAT.md">Four heat goods and transport rules</a> · <a href="ENGINEERING.md">Engineering reasoning and sources</a> · <a href="REVIEW.md">Validation and remaining limits</a> · <a href="manifest.json">Artifact hashes, costs and attempts</a></p>'+''.join(sections)+'</html>'
    (OUT / 'index.html').write_text(page)
    print(OUT / 'index.html')

if __name__ == '__main__': main()
