#!/usr/bin/env python3
"""Workshop appearance review; retain the existing 4-surface production gate."""
import argparse,importlib.machinery,importlib.util,json
from pathlib import Path
from asset_job import host_job
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    loader=importlib.machinery.SourceFileLoader('workshop_preview',str(ROOT/'tools/asset-preview'));spec=importlib.util.spec_from_loader(loader.name,loader);preview=importlib.util.module_from_spec(spec);loader.exec_module(preview)
    config=argparse.Namespace(route='workshops',staging=a.stage,output=a.output,also=[],kinds='advanced_workshop',tests='workshop_asset_test,workshop_slots_test',godot=preview.DEFAULT_GODOT,batch_lineup=False,ladder=False,ladder_through=None)
    plan=preview.plan(config);plan['commands']['tests']['workshop_asset_test']+=['--','--finish-study']
    with host_job('Workshop G2 finish review'):report=preview.execute(plan,keep_project=True)
    m=json.loads((Path(a.stage)/'workshop_metrics.json').read_text())['workshop']
    report['production_surface_gate']={'limit':5,'actual':{l:m[l]['surfaces'] for l in ['near','medium','far']},'passed':all(m[l]['surfaces']<=5 for l in ['near','medium','far'])}
    report['scope']='Appearance study: 14-surface limit; production cap remains 5. Staged, not installed.'
    (plan['output']/'preview-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'passed':report['passed'],'tests':report['tests'],'production_surface_gate':report['production_surface_gate']},indent=2));return 0 if report['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
