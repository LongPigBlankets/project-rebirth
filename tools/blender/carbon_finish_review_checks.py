"""Reopen source models and verify this finish pass preserves the installed geometry."""
import argparse,hashlib,json,sys
from pathlib import Path
import bpy
p=argparse.ArgumentParser();p.add_argument('--baseline',required=True);p.add_argument('--candidate',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    rows=[]
    for ob in sorted(bpy.data.objects,key=lambda o:o.name):
        if ob.type!='MESH':continue
        rows.append((ob.name,[list(r) for r in ob.matrix_world],
            [list(v.co) for v in ob.data.vertices],[list(f.vertices) for f in ob.data.polygons],ob.get('assembly','Steel')))
    return {'sha256':hashlib.sha256(json.dumps(rows).encode()).hexdigest(),'objects':len(rows)}
checks=[]
for name in ('carbon_grinder','carbon_chamber_adapter'):
    before=snapshot(Path(a.baseline)/(name+'.blend'));after=snapshot(Path(a.candidate)/(name+'.blend'))
    checks.append({'asset':name,'passed':before==after,'baseline':before,'candidate':after})
Path(a.output).write_text(json.dumps({'checks':checks,'scope':'Exact source vertices, faces, transforms and group assignments across all LODs; not a swept all-pairs collision proof.'},indent=2)+'\n')
assert all(c['passed'] for c in checks),checks
print('CARBON_GEOMETRY: both editable sources match their installed predecessors')
