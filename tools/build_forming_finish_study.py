#!/usr/bin/env python3
"""Build one isolated forming appearance study and report the unchanged production gate."""
import argparse
import importlib.machinery
import importlib.util
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--asset',choices=['rolling_mill','rolling_mill_g2','rolling_mill_g3'],default='rolling_mill')
    p.add_argument('--workspace',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    loader=importlib.machinery.SourceFileLoader('preview',str(ROOT/'tools/asset-preview'))
    spec=importlib.util.spec_from_loader(loader.name,loader)
    preview=importlib.util.module_from_spec(spec);loader.exec_module(preview)
    workspace=a.workspace.resolve();out=a.output.resolve()
    preview.copy_project(ROOT,workspace)
    path=workspace/'tools/candidates/forming.json';d=json.loads(path.read_text())
    candidate=next(c for c in d['candidates'] if c['id']==a.asset)
    production=json.loads(json.dumps(candidate))
    candidate['budget']['surfaces']=18
    candidate['material_study']={'production_budget':production['budget'],
        'status':'appearance study only; unchanged production gate reported separately',
        'reason':'Separate working rolls and shafts from cast frames in independent moving groups.'}
    path.write_text(json.dumps(d,indent=2)+'\n')
    subprocess.run([str(workspace/'tools/asset-build'),a.asset,'--output',str(out),'--execute'],cwd=workspace,check=True)
    (out/'production-contract.json').write_text(json.dumps(production,indent=2)+'\n')
    m=json.loads((out/(a.asset+'_metrics.json')).read_text())
    actual={lod:m[lod]['surfaces'] for lod in ('near','medium','far')}
    gate={'limit':production['budget']['surfaces'],'actual':actual,
          'passed':all(n<=production['budget']['surfaces'] for n in actual.values())}
    (out/'production-surface-gate.json').write_text(json.dumps(gate,indent=2)+'\n')
    print(json.dumps(gate))

if __name__=='__main__':main()
