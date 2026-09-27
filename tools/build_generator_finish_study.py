#!/usr/bin/env python3
"""Isolated generator finish study; preserve and report the production surface limit."""
import argparse,importlib.machinery,importlib.util,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 p=argparse.ArgumentParser();p.add_argument('--asset',choices=['generator_g2','generator_g3','generator_g4'],default='generator_g2');p.add_argument('--workspace',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 loader=importlib.machinery.SourceFileLoader('preview',str(ROOT/'tools/asset-preview'));spec=importlib.util.spec_from_loader(loader.name,loader);preview=importlib.util.module_from_spec(spec);loader.exec_module(preview)
 workspace=a.workspace.resolve();out=a.output.resolve();preview.copy_project(ROOT,workspace)
 path=workspace/'tools/candidates/generators.json';d=json.loads(path.read_text());g=next(x for x in d['candidates'] if x['id']==a.asset);production=dict(g['budget']);g['budget']=dict(production,surfaces=18)
 g['material_study']={'production_budget':production,'status':'appearance study only; original surface gate still applies','reason':'Distinct machine coatings, electrical dielectrics and working metals across independent rotating groups.'}
 path.write_text(json.dumps(d,indent=2)+'\n')
 subprocess.run([str(workspace/'tools/asset-build'),a.asset,'--output',str(out),'--execute'],cwd=workspace,check=True)
 (out/'production-contract.json').write_text(json.dumps(next(x for x in json.loads((ROOT/'tools/candidates/generators.json').read_text())['candidates'] if x['id']==a.asset),indent=2)+'\n')
 m=json.loads((out/(a.asset+'_metrics.json')).read_text());gate={'limit':production['surfaces'],'actual':{l:m[l]['surfaces'] for l in ('near','medium','far')},'passed':all(m[l]['surfaces']<=production['surfaces'] for l in ('near','medium','far'))}
 (out/'production-surface-gate.json').write_text(json.dumps(gate,indent=2)+'\n');print(json.dumps(gate))
if __name__=='__main__':main()
