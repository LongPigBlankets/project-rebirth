"""Run after the Blender build with Python and NumPy. Verify against the installed GLB."""
import json
from pathlib import Path
from struct import unpack_from
import numpy as np

ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'art_source/industrial_cores/large/manufacturing/electronics-assembly'

def primitives():
    data=(ROOT/'assets/buildings/manufacturing_core/manufacturing_core_g1.glb').read_bytes()
    n=unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])

    def read(idx):
        a=doc['accessors'][idx]
        v=doc['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v
        dt={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        offset=n+28+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(data,dtype=dt,offset=offset,count=a['count']*(3 if a['type']=='VEC3' else 1))

    for node in doc['nodes']:
        name=node['name']
        if 'Wide' in name:continue
        assert not any(key in node for key in ('matrix','children','rotation','scale')),name
        pos=np.array(node.get('translation',[0,0,0]))
        if 'mesh' not in node:
            if name.startswith('Station_'):yield name,pos
            continue
        for part in doc['meshes'][node['mesh']]['primitives']:
            vertices=read(part['attributes']['POSITION']).reshape(-1,3)+pos
            yield name,vertices[read(part['indices'])].reshape(-1,3,3)

def verify(OUT=OUT,half_width=.872,top=2.091):
    report=json.loads((OUT/'checks.json').read_text())
    parts=dict(primitives())
    results={}
    for key in ('west_north','east_north','west_south','east_south'):
        x,y,z=report[key]['location']
        target=np.array([x,z,-y])
        marker=parts['Station_'+key]
        assert np.linalg.norm(target-marker)<1e-5
        receiver=parts['Regular'+key.replace('_','')].reshape(-1,3)
        # Check the two ends of the sill and all four recessed service faces.
        for s in (-1,1):
            lip=target+[0,0,s*1.2865]
            assert np.linalg.norm(receiver-lip,axis=1).min()<1e-5
            for h in (.641,1.053):
                centre=np.array([x*.9999,h,-y+2.162*s])
                v=receiver-centre
                ring=v[(abs(v[:,0])<1e-5)&(abs(np.linalg.norm(v,axis=1)-.148)<1e-5)]
                pts=np.unique(ring,axis=0)
                assert len(pts)==16 and np.linalg.norm(pts.mean(axis=0))<1e-5
        # Conservatively reject even triangle bounding boxes that enter the moving
        # loaded carrier envelope, allowing 1 mm at the roller contact surface.
        lo=np.array([min(x,x*.85),1.521,-y-half_width])
        hi=np.array([max(x,x*.85),top,-y+half_width])
        for name,tri in parts.items():
            if tri.ndim!=3:continue
            if np.any(tri.max(axis=(0,1))<lo) or np.any(tri.min(axis=(0,1))>hi):continue
            assert not ((tri.max(axis=1)>lo)&(tri.min(axis=1)<hi)).all(axis=1).any(),(key,name)
        results[key]=dict(marker=True,roller_edges=2,services=4,clear_depth_m=3)
    print(results)
    (OUT/'game-core-checks.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':verify()
