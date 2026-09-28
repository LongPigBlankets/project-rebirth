"""Selected vat-extension, coal containment and support-contact checks, all LODs."""
import argparse,json,sys,hashlib
from pathlib import Path
import bpy
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--blend',required=True);p.add_argument('--baseline',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
def unhide():
    for c in bpy.data.collections:c.hide_viewport=False
    for o in bpy.data.objects:o.hide_viewport=False
    bpy.context.view_layer.update()
def vertices(o):return [o.matrix_world@v.co for v in o.data.vertices]
def geometry(o):return [list(v) for v in vertices(o)],[list(p.vertices) for p in o.data.polygons]
def tree(o):return BVHTree.FromPolygons(vertices(o),[list(p.vertices) for p in o.data.polygons])
bpy.ops.wm.open_mainfile(filepath=str(Path(a.baseline).resolve()))
unhide()
stable=('Brick_pier','Mill_brick_foot','Grinder_control_foot','Pipe_support','Powder_screw_barrel','Powder_round_coupling','Grinder_body','Iron_leg','Tray_floor')
baseline={o.name:geometry(o) for o in bpy.data.objects if o.type=='MESH' and o.name.split('.')[0] in stable}
bpy.ops.wm.open_mainfile(filepath=str(Path(a.blend).resolve()))
unhide()
checks=[]
def check(ok,label):checks.append({'passed':bool(ok),'check':label})
for name,shape in baseline.items():check(geometry(bpy.data.objects[name])==shape,'Unchanged lower assembly: '+name)
for col in bpy.data.collections:
    if not col.name.endswith('_editable'):continue
    objects=[o for o in col.objects if o.type=='MESH']
    def find(prefix):return next(o for o in objects if o.name.split('.')[0]==prefix)
    hopper=vertices(find('Riveted_hopper'))
    check(abs(max(v.z for v in hopper)-4.2)<.001,col.name+': rim raised exactly 0.85m')
    check(abs(min(v.z for v in hopper)-1.99)<.001,col.name+': throat datum unchanged')
    check(all(-.001<=v.z<4.8 for o in objects for v in vertices(o)),col.name+': 4.8m source envelope')
    for ob in objects:
        if ob.name.startswith('Coal_fragment'):
            check(all(v.x*v.x+v.y*v.y<.955**2 for v in vertices(ob)),ob.name+': coal clear of vat wall')
    check(bool(tree(find('Loader_trestle')).overlap(tree(find('Inclined_screw_casing')))),col.name+': raised loader still contacts its trestle')
Path(a.output).write_text(json.dumps({'checks':checks,'passed':all(c['passed'] for c in checks),'scope':'Selected unchanged lower assemblies, vat extension, static coal radial containment and loader support intersection; not an all-pairs collision certification.'},indent=2)+'\n')
assert all(c['passed'] for c in checks),[c for c in checks if not c['passed']]
print('CARBON_VAT_CHECKS:',len(checks),'checks passed')
