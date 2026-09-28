#!/usr/bin/env python3
"""Strict G2 preview beside the approved G1 appearance study (10/8 surfaces)."""
import argparse,importlib.machinery,importlib.util,json
from pathlib import Path
from asset_job import host_job
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    loader=importlib.machinery.SourceFileLoader('carbon_ladder_preview',str(ROOT/'tools/asset-preview'))
    spec=importlib.util.spec_from_loader(loader.name,loader);preview=importlib.util.module_from_spec(spec);loader.exec_module(preview)
    config=argparse.Namespace(route='carbon_feeder_g2',staging=a.stage,output=a.output,
        also=['carbon='+str(ROOT/'.asset-image/carbon-finishes/g1-v6')],kinds=None,tests=None,
        godot=preview.DEFAULT_GODOT,batch_lineup=True,ladder=True,ladder_through=None)
    plan=preview.plan(config)
    plan['commands']['tests']['carbon_asset_test']+=['--','--finish-study']
    with host_job('Carbon G1/G2 appearance ladder'):report=preview.execute(plan,keep_project=True)
    report['g1_production_surface_gate']={'passed':False,'limit':8,'actual':10,'scope':'Approved G1 appearance study only; unchanged explicit study flag'}
    report['g2_scope']='Strict candidate geometry, surfaces, fittings and material limits. Static exterior; no process animation or live installation.'
    (plan['output']/'preview-report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'passed':report['passed'],'tests':report['tests']},indent=2))
    return 0 if report['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
