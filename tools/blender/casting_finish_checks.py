"""Exact geometry/group preservation for the casting material-only revision."""
import argparse,hashlib,json,sys
from pathlib import Path
import bpy
p=argparse.ArgumentParser();p.add_argument('--baseline',required=True);p.add_argument('--candidate',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    rows=[]
    for ob in sorted(bpy.data.objects,key=lambda o:o.name):
        if ob.type!='MESH':continue
        rows.append((ob.name,[list(r) for r in ob.matrix_world],[list(v.co) for v in ob.data.vertices],
            [list(f.vertices) for f in ob.data.polygons],ob.get('assembly','Steel')))
    return dict(sha256=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),objects=len(rows))
before=snapshot(a.baseline);after=snapshot(a.candidate)
result=dict(passed=before==after,baseline=before,candidate=after,scope='Exact editable vertices, faces, transforms and articulated groups across all LODs. Material-only revision, not new engineering or swept-collision certification.')
Path(a.output).write_text(json.dumps(result,indent=2)+'\n');assert result['passed'],result
print('CASTING_GEOMETRY: exact baseline match across',before['objects'],'objects')
