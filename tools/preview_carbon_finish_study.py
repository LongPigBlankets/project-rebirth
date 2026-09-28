#!/usr/bin/env python3
"""Review G1 carbon finishes without relaxing the production eight-surface gate."""
import argparse
import importlib.machinery
import importlib.util
import json
from pathlib import Path
from asset_job import host_job
ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage',required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args()
    loader=importlib.machinery.SourceFileLoader('carbon_preview',str(ROOT/'tools/asset-preview'))
    spec=importlib.util.spec_from_loader(loader.name,loader)
    preview=importlib.util.module_from_spec(spec);loader.exec_module(preview)
    config=argparse.Namespace(route='carbon',staging=args.stage,output=args.output,also=[],
        kinds=None,tests=None,godot=preview.DEFAULT_GODOT,batch_lineup=False,ladder=False,ladder_through=None)
    plan=preview.plan(config)
    plan['commands']['tests']['carbon_asset_test']+=['--','--finish-study']
    with host_job('Carbon G1 shared finishes'):
        report=preview.execute(plan,keep_project=True)
    metrics=json.loads((Path(args.stage)/'carbon_grinder_metrics.json').read_text())
    report['production_surface_gate']={'limit':8,'actual':{k:metrics[k]['surfaces'] for k in ('near','medium','far')},'passed':False}
    report['scope']='Appearance study only. Runtime checks use the explicit ten-surface study flag; production still allows eight.'
    (plan['output']/'preview-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'passed':report['passed'],'production_surface_gate':report['production_surface_gate'],'tests':report['tests']},indent=2))
    return 0 if report['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
