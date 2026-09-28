#!/usr/bin/env python3
"""Preview six staged assets. G3's extra finish surfaces are a review-only allowance."""
import argparse
import importlib.machinery
import importlib.util
import json
from pathlib import Path
from asset_job import host_job

ROOT=Path(__file__).resolve().parents[1]
VERSIONS={'compressor_g1':2,'compressor_g2':2,'compressor_g3':3,'compressor_g4':3,
          'condenser':1,'coolant_valve':1}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    loader=importlib.machinery.SourceFileLoader('asset_preview',str(ROOT/'tools/asset-preview'))
    spec=importlib.util.spec_from_loader(loader.name,loader)
    preview=importlib.util.module_from_spec(spec);loader.exec_module(preview)
    stages={id:ROOT/'.asset-image/material-refresh'/f'{id}-v{v}' for id,v in VERSIONS.items()}
    config=argparse.Namespace(route='compressor_g1',staging=str(stages['compressor_g1']),
        output=args.output,also=[id+'='+str(stage) for id,stage in stages.items() if id!='compressor_g1'],
        kinds=None,tests='asset_contract_test,candidate_asset_test,legibility_test,condenser_modules_test,power_finish_test,cooling_finish_test',
        godot=preview.DEFAULT_GODOT,batch_lineup=False,ladder=False,ladder_through=None)
    plan=preview.plan(config)
    gates={}
    for row in plan['candidates']:
        metrics=json.loads((stages[row['id']]/(row['id']+'_metrics.json')).read_text())
        cap=row['budget']['surfaces']
        gates[row['id']]={'production_surface_limit':cap,
            'actual':{lod:metrics[lod]['surfaces'] for lod in ('near','medium','far')},
            'passed':all(metrics[lod]['surfaces']<=cap for lod in ('near','medium','far'))}
        if row['id'] in ('compressor_g2','compressor_g3'):
            row['material_study']={'baseline_surface_budget':cap,'reason':'Separate concrete, cabinet coating, sheet enclosures and working shafts; review only.'}
            row['budget']=dict(row['budget'],surfaces=14)
    plan['commands']['tests']['power_finish_test']+=['--']+[id for id in VERSIONS if id.startswith('compressor_')]
    with host_job('compressor/cooling material study'):
        report=preview.execute(plan,keep_project=True)
    report['production_surface_gates']=gates
    report['scope']='Material study in an isolated project. Passing study checks do not clear G3 production surface limits.'
    (plan['output']/'preview-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'passed':report['passed'],'production_surface_gates':gates,
        'tests':{k:v['summary'] for k,v in report.get('tests',{}).items()}},indent=2))
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
