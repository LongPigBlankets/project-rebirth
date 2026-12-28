"""Extract the two reusable sections of the standalone G3 reformer's near mesh.
Run with the original reformer_g3.glb as argument. Preserve source triangles.
"""
from pathlib import Path
import struct, gzip, json, sys, hashlib
from collections import Counter
source=Path(sys.argv[1]).read_bytes()
length=struct.unpack_from('<I',source,12)[0]
data=json.loads(source[20:20+length])
def values(index):
    a=data['accessors'][index]
    view=data['bufferViews'][a['bufferView']]
    start=28+length+view.get('byteOffset',0)+a.get('byteOffset',0)
    fmt='<'+{5126:'f',5123:'H',5125:'I'}[a['componentType']]*{'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
    return list(struct.iter_unpack(fmt,source[start:start+struct.calcsize(fmt)*a['count']]))
out={'source_sha256':hashlib.sha256(source).hexdigest(),'groups':{}}
for part in next(m for m in data['meshes'] if m['name']=='Steel_near')['primitives']:
    mat=data['materials'][part['material']]['name']
    if mat in ('Power_FineConcrete','Machine_Pane'):continue
    pts=[(round(x+10,5),round(13-z,5),round(y,5)) for x,y,z in values(part['attributes']['POSITION'])]
    colors=values(part['attributes']['COLOR_0'])
    ids=[v[0] for v in values(part['indices'])]
    verts={};faces=[]
    for i in range(0,len(ids),3):
        tri=ids[i:i+3]
        if not all(.8<x<11.59 and 4.28<=y<25.91 and z>.019 for x,y,z in (pts[j] for j in tri)):continue
        # Omit the inlet stub and crossover, fed from the new overhead manifold.
        if any(pts[j][1]<4.57 and 9<pts[j][2]<11 for j in tri):continue
        if any(pts[j][0]>11.36 and pts[j][1]<8.14 and 6.3<pts[j][2]<8.52 for j in tri):continue
        if any(pts[j][0]>10 and pts[j][1]>20 and pts[j][2]<2.3 for j in tri):continue
        rgb=[sum(colors[j][c] for j in tri)/196605 for c in range(3)]
        color=''.join('%02x'%min(255,round(5*(1.055*v**(1/2.4)-.055 if v>.0031308 else 12.92*v)*51/4)*4) for v in rgb)
        faces.append([*[verts.setdefault(pts[j],len(verts)) for j in tri],color])
    if faces:
        print(mat,len(verts),len(faces),Counter(f[-1] for f in faces).most_common(3))
        out['groups'][mat]=[list(verts),faces]
dest=Path(__file__).resolve().parents[4]/'art_source/industrial_cores/large/oil_bays/coker-g2'
dest.mkdir(exist_ok=True,parents=True)
(dest/'reformer_firebox.json.gz').write_bytes(gzip.compress(json.dumps(out,separators=(',',':')).encode(),mtime=0))
