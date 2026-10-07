#!/usr/bin/env python3
"""Cooling appearance review; retain the existing 11-surface production gate."""
import argparse,importlib.machinery,importlib.util,json
from pathlib import Path
from asset_job import host_job
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    loader=importlib.machinery.SourceFileLoader('cooling_preview',str(ROOT/'tools/asset-preview'));spec=importlib.util.spec_from_loader(loader.name,loader);preview=importlib.util.module_from_spec(spec);loader.exec_module(preview)
    config=argparse.Namespace(route='cooling',staging=a.stage,output=a.output,also=[],kinds=None,tests='cooling_asset_test,cooling_production_test,cooling_material_test',godot=preview.DEFAULT_GODOT,batch_lineup=False,ladder=False,ladder_through=None)
    plan=preview.plan(config);plan['commands']['tests']['cooling_asset_test']+=['--','--finish-study']
    with host_job('Cooling G1 finish review'):report=preview.execute(plan,keep_project=True)
    m=json.loads((Path(a.stage)/'cooling_spray_metrics.json').read_text())
    report['production_surface_gate']={'limit':11,'actual':{l:m[l]['surfaces'] for l in ['near','medium','far']},'passed':all(m[l]['surfaces']<=11 for l in ['near','medium','far'])}
    report['scope']='Appearance study: 13-surface limit; production cap remains 11. Staged, not installed.'
    (plan['output']/'preview-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':report['passed'],'tests':report['tests'],'production_surface_gate':report['production_surface_gate']},indent=2));return 0 if report['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
