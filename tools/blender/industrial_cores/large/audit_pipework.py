"""Read-only centreline and endpoint checks on authored Blender meshes.

blender -b -t 4 --python-exit-code 1 --python tools/blender/industrial_cores/large/audit_pipework.py -- /tmp/pipes.json
Uses the topology of Studio.roundpipe and FortificationMesh.solid, before bevels.
This is a shortlist for review, not a simulation. Vents and boundary connections
can be legitimately exposed. An intersecting support need not be a pipe joint.
"""
import sys
from pathlib import Path
import json
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ART=Path(__file__).resolve().parents[4]/'art_source'

def models():
    root=ART/'industrial_cores/large'
    for p in sorted(root.rglob('*.blend')):
        parts=p.relative_to(root).parts
        if len(parts)==2 or (len(parts)==3 and parts[1] in {
            'attachments-g1','attachments-g2','conditioning','extensions','heat-recovery',
            'turbine-block','electronics-assembly','forming-and-drawing','machining-and-fabrication',
            'mechanical-assembly','power-electrics','robotics-automation'}):
            if p.stem.startswith(('attached','mounted','valley_','outboard','brackets')):continue
            yield p
    for name in ('mixer','heat_exchanger','flow_heater','settling_tank','granulator','oil','water','waste','valve'):
        yield from sorted((ART/'production_pass'/name).glob('*.blend'))

def coord(p):
    return [round(float(x),4) for x in p]

def solids(o):
    # Each loft consists of two n-gon caps and rows of n quads. Match the
    # winding, length and vertex offsets before interpreting a loft as a pipe.
    mesh=o.data
    starts=np.empty(len(mesh.polygons)+1,dtype=np.int32)
    mesh.polygons.foreach_get('loop_start',starts[:-1])
    starts[-1]=len(mesh.loops)
    count=np.diff(starts)
    caps=np.flatnonzero(count>=8)
    if len(caps)<2:return
    lo,hi=caps[:-1],caps[1:]
    n=count[lo]
    rows=(hi-lo-1)//n+1
    mask=(count[hi]==n)&(hi-lo-1==n*(rows-1))&(rows>=2)&((rows==2)|((n==20)&((rows-2)%8==0)))
    lo,hi,n,rows=(k[mask] for k in (lo,hi,n,rows))
    if not len(lo):return
    idx=np.empty(len(mesh.loops),dtype=np.int32)
    mesh.loops.foreach_get('vertex_index',idx)
    a,b=idx[starts[lo]+n-1],idx[starts[hi]]
    xyz=np.empty(len(mesh.vertices)*3,dtype=np.float32)
    mesh.vertices.foreach_get('co',xyz)
    mat=np.array(o.matrix_world)
    xyz=xyz.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    mask=(b-a==(rows-1)*n)&(idx[starts[lo]]==a+n-1)&(idx[starts[hi]+n-1]==b+n-1)
    mask&=(np.linalg.norm(xyz[a]-xyz[a+n//2],axis=1)>.119)
    mask&=(np.linalg.norm(xyz[a]-xyz[b],axis=1)>.48)
    for j in np.flatnonzero(mask):
        rings=xyz[a[j]:b[j]+n[j]].reshape(-1,n[j],3)
        centres=rings.mean(axis=1)
        r=np.linalg.norm(rings-centres[:,None,:],axis=2)
        if np.ptp(r)>.00015:continue
        length=np.linalg.norm(np.diff(centres,axis=0),axis=1).sum()
        if length<.5 or (r.mean()<=1.8 and length<2*r.mean()):continue
        yield dict(name=o.name,lo=int(lo[j]),hi=int(hi[j]),r=round(float(r.mean()),5),
                   sweep=bool(rows[j]>2),points=centres)

def inspect(p):
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render and o.name!='Ground']
    for o in objs:
        for mod in o.modifiers:mod.show_viewport=False
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    features=[s for o in objs for s in solids(o)]
    bodies=[s for s in features if s['r']>1.8 and not s['sweep']]
    features=[s for s in features if s['r']<=1.8]
    tree={}
    bounds=[]
    for o in objs:
        box=np.array([tuple(o.matrix_world@Vector(c)) for c in o.bound_box])
        bounds.append([box.min(0),box.max(0)])
    bounds=np.array(bounds)
    def exposed(s,pt,tangent,side):
        radius=s['r']+.025
        for body in bodies:
            a,b=body['points']
            axis=b-a
            t=np.dot(axis,pt-a)/np.dot(axis,axis)
            if 0<t<1 and np.linalg.norm(pt-a-t*axis)<body['r']:return False
        candidates=np.flatnonzero(((bounds[:,0]<=pt+radius)&(bounds[:,1]>=pt-radius)).all(axis=1))
        for k in candidates:
            o=objs[k]
            if k not in tree:tree[k]=BVHTree.FromObject(o,dg)
            local=o.matrix_world.inverted_safe()@Vector(pt)
            # A cap embedded in a larger vessel can be far from the skin.
            # Probe along the outward axis, looking for an exit from that solid.
            vec=(o.matrix_world.to_3x3().inverted_safe()@Vector(tangent)).normalized()
            hit,normal,face,_=tree[k].ray_cast(local+vec*.003,vec)
            if hit is not None and normal.dot(vec)>0:return False
            for _,__,face,___ in tree[k].find_nearest_range(local,radius):
                if o.name!=s['name'] or not s['lo']<=face<=s['hi']:return False
        # Test from the pipe interior back towards its cap. Inward-facing
        # tank heads and drain sumps need a surface crossing test too.
        route=s['points'][::-1] if side else s['points']
        back=0.
        for a,b in zip(route,route[1:]):
            step=Vector(b-a)
            depth=min(step.length,radius*5-back)
            if depth<.0001:break
            ray=step.normalized()
            for k in candidates:
                o=objs[k]
                inv=o.matrix_world.inverted_safe()
                vec=(inv.to_3x3()@ray).normalized()
                hit,_,face,_=tree[k].ray_cast(inv@Vector(a)+vec*.001,vec,depth)
                if hit is not None and (o.name!=s['name'] or not s['lo']<=face<=s['hi']):return False
            back+=depth
        return True
    pipes=[s for s in features if s['sweep']]
    ends=np.array([s['points'][i] for s in features for i in (0,-1)])
    issues=[]
    for s in pipes:
        for side,pt in enumerate(s['points'][[0,-1]]):
            vec=Vector(pt-s['points'][1 if side==0 else -2]).normalized()
            mates=np.flatnonzero(np.linalg.norm(ends-pt,axis=1)<.002)
            for j in mates:
                t=features[j//2]
                if t is s or round(abs(t["r"]-s["r"]),5)<.001:continue
                if t['sweep'] and t['r']>s['r']:continue
                other=Vector(ends[j]-t['points'][1 if j%2==0 else -2]).normalized()
                shape='branch' if len(mates)>2 else ('inline' if vec.dot(other)<-.97 else 'turn')
                issues.append([shape,s['name'],coord(pt),s['r'],t['r'],t['name']])
            if pt[2]>s['r']+.18 and len(mates)==1 and exposed(s,pt,vec,side):
                issues.append(['end',s['name'],coord(pt),s['r']])
    ports=[]
    for o in bpy.context.scene.objects:
        if not o.name.lower().startswith('port_'):continue
        ports.append((o.name,coord(o.matrix_world.translation)))
    # Validate the actual circular cap vertices of each five-line oil station.
    if p.parent.name=='oil_bays':
        assert len(ports)==5
        for i in range(5):
            obj=bpy.context.scene.objects['Service flange '+str(i)]
            target=Vector((20,(i-2)*1.057,1.52))
            rim=[obj.matrix_world@v.co for v in obj.data.vertices if abs((obj.matrix_world@v.co).x-20)<.0001]
            assert len(rim)==24 and (sum(rim,Vector())/len(rim)-target).length<.0001
            assert (bpy.context.scene.objects['Port_service_'+str(i)].location-target).length<.0001
        if p.stem=='fuel_finishing_recovery':
            for name,r in (('Hydrogen return',.408),('Hydrogen discharge',.257)):
                spans=[s for s in pipes if s['name']==name]
                assert len(spans)==1 and spans[0]['r']==r
                assert np.ptp(spans[0]['points'][:,1])>32
    return dict(sweeps=len(pipes),cylinders=len(features)-len(pipes),ports=ports,flags=issues)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    report={}
    for p in models():
        key=str(p.relative_to(ART))
        if len(args)>1 and not any(x in key for x in args[1:]):continue
        item=report[key]=inspect(p)
        print('PIPE',key,item['sweeps'],len(item['flags']),flush=True)
        Path(args[0]).write_text(json.dumps(report,indent=1)+'\n')
