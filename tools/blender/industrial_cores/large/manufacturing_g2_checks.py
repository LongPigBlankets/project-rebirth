"""Verify saved G2 at its real frame rate, including ports, travel and tool contact."""
from pathlib import Path
import bpy,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from manufacturing_checks import validate_imports
from plant_manufacturing_g2 import P,SY,LIFTS,TOP,PERIOD,check_windows,stop

sc=bpy.context.scene
assert sc['model']=='manufacturing_g2'
objects=[o for o in sc.objects if o.get('assembly')]
def tree(ob):
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],[p.vertices[:] for p in ob.data.polygons])
def separate(a,b):
    hits=tree(a).overlap(tree(b))
    assert not hits,(a.name,b.name,len(hits))
sc.frame_set(1)
bounds=[(min(v),max(v)) for v in zip(*(o.matrix_world@Vector(p) for o in objects for p in o.bound_box))]
print('Bounds',bounds,flush=True)
for (a,b),r in zip(bounds,(20,60,60)):assert -r-.001<a and b<r+.001
assert bounds[2][0]>=-.001
data=dict(imports=json.loads(sc['imports']),ports=json.loads(sc['site']),bounds=bounds,
          frames=PERIOD,animated=sum(bool(o.animation_data) for o in objects),meshes=len(objects))
validate_imports(sc,data,objects,sc.objects['Machining hall / open roof frame'],
                 [o for o in objects if o.name.startswith(('Travelling bridge','Operator cab','Crab and twin drums','Load hook'))],separate)
data['dispatch']=json.loads(sc['dispatch'])
assert len(data['dispatch'])==6
for i,x in enumerate((-5,-9,-13,-17),1):
    name='belt_out_%d'%i
    marker=sc.objects['Dispatch_'+name]
    assert (marker.location-Vector((x,60,.8))).length<.001
    assert marker['direction']=='+Y' and marker['mode']=='bulk'
    belt=sc.objects['Dispatch / belt out %d'%i]
    edge=[v.co for v in belt.data.vertices if abs(v.co.y-60)<.001 and abs(v.co.z-.8)<.001]
    assert len(edge)==2 and (sum(edge,Vector())*.5-marker.location).length<.001
for name,h in [('lorry',1.492),('pickup',.835)]:
    marker=sc.objects['Dispatch_'+name]
    plate=sc.objects['Dispatch / '+name+' platform']
    assert abs(marker.location.z-.109-h)<.001 and marker.location.x>0
    # The rubber face defines the stop. The replaceable ribs stand 5 mm proud, leaving 2 mm at the vehicle pose.
    buffers=[plate.data.vertices[k].co.y for face in plate.data.polygons
             if plate.data.materials[face.material_index].name=='rubber' for k in face.vertices]
    assert abs(max(buffers)-marker.location.y)<.001
    assert abs(max(v.co.y for v in plate.data.vertices if abs(v.co.x-marker.location.x)<1.25 and v.co.z<marker.location.z)-marker.location.y-.005)<.001
check_windows(sc,2)
assert len([o for o in objects if o.name.endswith('/ Wrist')])==17
assert len([o for o in objects if o.name.startswith('Lift / platform')])==2
clear=bpy.data.materials['clear']
mix=next(n for n in clear.node_tree.nodes if n.type=='MIX_SHADER')
assert mix.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT' and mix.inputs[0].default_value<.05
data['panes']=sum(row[-2]*row[-1] for row in json.loads(sc['window_bays']))
initial={o:o.matrix_world.copy() for o in objects if o.animation_data}
visited=[set(),set()]
travel={o:[] for o in initial}

for f in range(PERIOD+1):
    sc.frame_set(f+1)
    for node,values in travel.items():
        values.append(node.matrix_world.translation.copy())
    for i,x in enumerate(LIFTS):
        ob=sc.objects['Tower / carriage %d'%i]
        cable=sc.objects['Tower / suspension %d'%i]
        level,station,clamp=stop(f,i)
        assert abs(ob.location.z-level*P-1.03)<.0002
        assert abs(TOP-1.6-cable.scale.z-ob.location.z-.42)<.0002
        for j in range(5):
            wrist=sc.objects[('North' if not i else 'East')+' %d / Wrist'%(j+1)]
            tip=wrist.matrix_world@Vector((0,0,-.83))
            if station==j and clamp==1:
                delta=tip-Vector((x+(.668 if i else .12),SY,ob.location.z+2.76))
                assert delta.length<.001,(f,i,delta)
                visited[i].add(j)
            if abs(round(level)-level)>.001:
                assert abs(tip.y-SY)>2.33 or abs(tip.x-x)>2.33,(f,j,tip)
        if f%2==0:
            # Test reachable arm positions against the hoist lines and load.
            label=('North' if not i else 'East')+' %d / '%(station+1)
            moving=[sc.objects[label+n] for n in ('Upper arm','Forearm','Wrist')]
            ropes=tree(cable)
            for a in moving:
                assert not ropes.overlap(tree(a)),(f,a.name,'cables')
            if clamp>0:
                load=tree(ob)
                for a in moving:assert not load.overlap(tree(a)),(f,a.name,'load')
    if f%4==0:
        for n in (1,3):
            ram=sc.objects['Press %d / ram'%n]
            assert ram.location.z-4.58+3.868>=2.305
        for n in (2,5):
            head=sc.objects['Additive %d / head'%n]
            assert abs(head.location.y-sc.objects['Additive %d / gantry'%n].location.y)<.0001
assert all(len(l)==5 for l in visited)
for ob,start in initial.items():
    assert max(abs(a-b) for r,s in zip(start,ob.matrix_world) for a,b in zip(r,s))<1e-4,ob.name
for node,vals in travel.items():
    span=[max(coords)-min(coords) for coords in zip(*vals)]
    if node.name.startswith('Lift / platform'):assert abs(span[2]-16.38)<.001
    if node.name.startswith('Tower / carriage'):assert abs(span[2]-4*P)<.001
    if node.name.endswith('/ Wrist'):assert max(span)>1.9,node.name
    if node.name.endswith('/ ram'):assert span[2]>1.55
    if node.name.endswith('/ head'):assert span[0]>2.93 and span[1]>2.93
    if '/ cutter' in node.name:assert span[0]>1.62
data['visited']=[sorted(x) for x in visited]
print('Checked',data)
Path(bpy.data.filepath).with_name('checks.json').write_text(json.dumps(data,indent=2)+'\n')
