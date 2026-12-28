"""Finishing pass on authored large cores and attachments.

After generating source blends, run audit_pipework.py, then
blender -b --python-exit-code 1 --python tools/blender/industrial_cores/large/fit_pipework.py -- /tmp/pipes.json /tmp/backup
Run export_core.py on each changed runtime model. Preserve assembly names,
pivots, material slots and animations by appending fittings to their pipe mesh.
"""
from pathlib import Path
from math import cos, sin, tau
import json
import shutil
import sys
import bpy
import bmesh
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from audit_pipework import ART, solids, coord

def decision(kind,name,pt,*_):
    if kind=='branch':return 'Branch on a shared header'
    if kind=='inline':
        if name.startswith('Leach mixer'):return 'Free liquor stream below nozzle'
        if name=='Gas treatment':return 'Small combustor takeoff on fuel manifold'
        return 'Reducer'
    if kind=='turn':
        if name.startswith('Hot blast'):return 'Tuyere branch on ring main'
        if name.startswith('Four test') and pt[0]>0:return 'Drop from test cell header'
        return 'Reducing elbow'
    for prefix,action in [
        ('Supply returns','Blind flange'),('Acid mist','Blind flange'),
        ('Reagent / crossfeed','Blind flange'),('Chilled water','Roof sleeve'),
        ('Roof transformer','Roof sleeve'),('Overhead return','Column nozzle'),
        ('Process lines / feed','Press inlet'),('Press lines','Press inlet'),
        ('Plate press','Filtrate return'),('Economiser','Economiser return'),
        ('Feed set','Tube bank inlet')]:
        if name.startswith(prefix):return action
    return None

def axis_frame(axis):
    x=axis.orthogonal().normalized()
    return x,axis.cross(x).normalized()

def fit(key,rows,backup):
    work=[(decision(*r),r) for r in rows if decision(*r) in (
        'Reducer','Reducing elbow','Blind flange','Roof sleeve','Column nozzle',
        'Press inlet','Filtrate return','Economiser return','Tube bank inlet')]
    if not work:return
    p=ART/key
    bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    if sc.get('fittings_pass'):return
    caps={}
    names={n for _,(_,n,*rest) in work}
    names.update(r[-1] for _,r in work if len(r)>4)
    for name in names:
        o=sc.objects[name]
        for s in solids(o):
            for i in (0,-1):
                pt=Vector(s['points'][i])
                v=pt-Vector(s['points'][1 if i==0 else -2])
                face=o.data.polygons[s['lo'] if i==0 else s['hi']]
                caps[name,tuple(coord(s['points'][i])),s['r']]=(o,face,pt,v.normalized(),v.length)
    geometry={}
    for action,(kind,name,xyz,r,*other) in work:
        o,face,p0,a,leg=caps[name,tuple(xyz),r]
        parts=geometry.setdefault(o,[])
        base=face.material_index
        steel=next((i for i,m in enumerate(o.data.materials) if m.name in ('steel','inox','silver','galv','stainless')),base)
        def tube(path,mat=steel,n=24):
            rings=[]
            for centre,axis,radius in path:
                if not rings:x,y=axis_frame(axis)
                else:
                    y=axis.cross(x).normalized()
                    x=y.cross(axis).normalized()
                rings.append([centre+radius*(x*cos(i*tau/n)+y*sin(i*tau/n)) for i in range(n)])
            parts.append((rings,mat))
        def straight(start,end,radius,mat=steel,n=24):
            d=(end-start).normalized()
            tube([(start,d,radius),(end,d,radius)],mat,n)
        def band(c,d,radius):
            straight(c-d*radius*.205,c+d*radius*.205,radius*1.24)
        def trim(obj,cap,axis,length):
            delta=obj.matrix_world.to_3x3().inverted()@(axis*length)
            for i in cap.vertices:obj.data.vertices[i].co-=delta
        if kind!='end':
            q,peer=other
            ob,f,p1,b,run=caps[peer,tuple(xyz),q]
            assert a.dot(b)<.25,(key,xyz,a,b)
            length=min(min(leg,run)*.46,max(r,q)*(1.25 if kind=='inline' else 2.4))
            trim(o,face,a,length)
            trim(ob,f,b,length)
            start,end=p0-a*length,p1-b*length
            steps=1 if kind=='inline' else 12
            path=[]
            for i in range(steps+1):
                t=i/steps
                centre=start.lerp(p0,t).lerp(p0.lerp(end,t),t)
                path.append((centre,a.lerp(-b,t).normalized(),r+(q-r)*t))
            tube(path)
            band(start,a,r)
            band(end,b,q)
        elif action=='Blind flange':
            band(p0,a,r)
            straight(p0+a*r*.20,p0+a*r*.47,r*1.24)
            x,y=axis_frame(a)
            for i in range(8):
                c=p0+r*(x*cos(i*tau/8)+y*sin(i*tau/8))
                straight(c-a*r*.26,c+a*r*.58,r*.102,base,6)
        else:
            if action=='Filtrate return':
                # Route the press outlet up to the cross-collector behind it.
                b=Vector((0,1,0))
                trim(o,face,a,.56)
                path=[]
                for i in range(13):
                    u=i*tau/48
                    path.append((p0-.56*a*(1-sin(u))+.56*b*(1-cos(u)),a*cos(u)+b*sin(u),r))
                tube(path,base)
                p0,a=path[-1][:2]
                length=13.13-p0.y
            elif action=='Roof sleeve':length=p0.z-(28.12 if name.startswith('Chilled') else 34.078)
            elif action=='Press inlet':length=1.04 if p0.y<6 else 1.51
            elif action=='Column nozzle':length=3.4
            elif action=='Tube bank inlet':length=2.81
            else:
                # Last pair of risers tee into the common returns at y=5.35/5.99.
                # Only the unused projecting stubs beyond those tees need caps.
                length=.42
                cut=p0.y-(5.35 if p0.x<8.5 else 5.99)
                trim(o,face,a,cut)
                p0=p0-a*cut
            target=p0+a*length
            straight(p0-a*.03,target+a*.045,r,base)
            band(target-a*r*.15,a,r)
            if length>.6:band(p0,a,r)
        print('FIT',key,action,name,xyz,flush=True)
    for obj,parts in geometry.items():
        mesh=obj.data
        bm=bmesh.new()
        bm.from_mesh(mesh)
        inv=obj.matrix_world.inverted()
        for rings,mat in parts:
            rows=[[bm.verts.new(inv@v) for v in ring] for ring in rings]
            for cap in (rows[0][::-1],rows[-1]):bm.faces.new(cap).material_index=mat
            for bottom,top in zip(rows,rows[1:]):
                for j in range(len(top)):
                    f=bm.faces.new((bottom[j-1],bottom[j],top[j],top[j-1]))
                    f.material_index=mat
                    f.smooth=True
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
    sc['fittings_pass']=1
    dest=backup/key
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():shutil.copyfile(p,dest)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    print('SAVED',key,flush=True)

if __name__=='__main__':
    src,dest=sys.argv[sys.argv.index('--')+1:]
    for key,item in json.loads(Path(src).read_text()).items():
        if key.startswith('industrial_cores/large/'):fit(key,item['flags'],Path(dest))
