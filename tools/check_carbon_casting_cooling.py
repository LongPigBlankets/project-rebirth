#!/usr/bin/env python3
"""Validate archived review candidates without replacing live catalog assets."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REVIEW = ROOT / 'docs/asset-workflow/reviews/carbon-casting-cooling'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--godot', default='godot')
    args = parser.parse_args()
    fixtures = ROOT / 'test-results/pr-approved-assets'
    fixtures.mkdir(parents=True, exist_ok=True)
    candidates = json.loads((REVIEW / 'candidate-specs.json').read_text())
    for asset in [c['id'] for c in candidates] + ['casting_press']:
        archive = ROOT / 'art_source/review_candidates' / asset
        for suffix in ['.glb', '_metrics.json']:
            shutil.copy2(archive / (asset + suffix), fixtures / (asset + suffix))
    (fixtures / 'candidates.json').write_text(json.dumps(candidates, indent=2))
    (fixtures / 'cooling.json').write_text(json.dumps([c for c in candidates if c['id'] == 'cooling_g2'], indent=2))
    tests = [
        ('candidate_asset_test', ['--spec', 'res://test-results/pr-approved-assets/candidates.json']),
        ('cooling_g2_spray_test', ['res://test-results/pr-approved-assets/cooling.json']),
        ('asset_contract_test', []), ('carbon_asset_test', []),
        ('casting_asset_test', []), ('cooling_asset_test', []),
        ('cooling_production_test', []),
        ('casting_asset_test', ['--candidate', 'res://test-results/pr-approved-assets/casting_press.glb', '--finish-study']),
    ]
    base = [args.godot, '--headless', '--path', str(ROOT)]
    imported = subprocess.run(base + ['--log-file', str(fixtures / 'import.log'), '--editor', '--import'], cwd=ROOT, capture_output=True, text=True, timeout=180)
    (fixtures / 'import-output.log').write_text(imported.stdout + imported.stderr)
    if imported.returncode:
        print(imported.stdout + imported.stderr); return imported.returncode
    results = []
    for index, (name, extra) in enumerate(tests):
        label = f'{index + 1}-{name}'
        command = base + ['--log-file', str(fixtures / (label + '-engine.log')), '--script', 'res://tests/' + name + '.gd', '--'] + extra
        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=180)
        output = result.stdout + result.stderr
        (fixtures / (label + '.log')).write_text(output)
        summaries = [line for line in output.splitlines() if ' checks, ' in line]
        results.append({'test': name, 'arguments': extra, 'exit_code': result.returncode, 'summary': summaries})
        print(label, result.returncode, *summaries, flush=True)
    (fixtures / 'results.json').write_text(json.dumps(results, indent=2) + '\n')
    return int(any(r['exit_code'] for r in results))

if __name__ == '__main__':
    sys.exit(main())
