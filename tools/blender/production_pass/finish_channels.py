"""Compact finish data for the shared Godot industrial shader.

These opaque surfaces already use COLOR_0.rgb for the base coat. The spare
alpha stores the tiling family in sixteenths. UV0 holds the metallic and
roughness values at the material face corners. No additional draw surfaces.
"""
from pathlib import Path
import os
import numpy as np

def output_dir(root, kind):
    path = Path(os.environ.get('REBIRTH_BUILDING_STAGE',root/'assets/buildings')) / kind
    path.mkdir(exist_ok=True, parents=True)
    return path

def channels(mat,nominal):
    name=mat.name.split(':')[0].split('.')[0]
    bs=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if mat.node_tree else None
    metal=bs.inputs['Metallic'].default_value if bs else mat.metallic
    rough=bs.inputs['Roughness'].default_value if bs else mat.roughness
    if not nominal and bs and bs.inputs['Roughness'].is_linked:
        # The procedural review coatings remap noise to a bounded interval.
        src=bs.inputs['Roughness'].links[0].from_node
        if src.type=='MAP_RANGE':
            rough=.5*(src.inputs['To Min'].default_value+src.inputs['To Max'].default_value)
    if name in ('paving','concrete','stone','rock','mortar','stain','spall','asphalt','acidproof'):
        family=1
    elif name in ('brick','clay','workBrick','endBrick','fireclay','refractory','kiln'):
        family=2
    elif name in ('wood','oak','pine','old','end','board','timber'):
        family=3
    elif name in ('zinc','zincfold','zincpanel','zincseam','slate','roofblue','membrane','tile','standingSeam'):
        family=4
    elif name in ('lagging','tank','shell','jacket','vesselplate','ceramicWhite','liner','frost'):
        family=5
    elif metal>.38 or name in ('inox','brushed','steel','stainless','galv','copper','brass','silver','machined'):
        family=6
    elif metal>.08 or name in ('oxide','enamel','china','green','power','burner','railred','viridian','fuelblue','peacock'):
        family=7
    else:
        family=0
    # A locally named coating can select a shared map without changing
    # the name-based defaults for any other asset.
    if 'industrial_family' in mat:
        family=mat['industrial_family']
        assert isinstance(family,int) and 0<=family<=7,mat.name
    return metal,1-rough,1-family/16

def pack(mesh,colors,corners=None,*,nominal=False):
    """Call on a runtime copy before clearing material slots, once per mesh."""
    if not mesh.polygons or not mesh.materials:
        return
    if corners is None:
        slots=np.empty(len(mesh.polygons),dtype='i')
        starts=np.empty_like(slots)
        mesh.polygons.foreach_get('material_index',slots)
        mesh.polygons.foreach_get('loop_start',starts)
        corners=np.repeat(slots,np.diff(np.append(starts,len(mesh.loops))))
    values=np.array([channels(m,nominal) for m in mesh.materials],dtype='f')[corners]
    # The Blender exporter reverses V on the way to glTF. The game reads
    # its original roughness directly. Imported subassemblies may have UVs.
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])
    uv=mesh.uv_layers.new(name='MetallicRoughness',do_init=False)
    uv.data.foreach_set('uv',values[:,:2].copy().ravel())
    colors[:,3]=values[:,2]

def pack_existing(mesh,attr):
    colors=np.empty((len(mesh.loops),4),dtype='f')
    attr.data.foreach_get('color',colors.ravel())
    pack(mesh,colors)
    attr.data.foreach_set('color',colors.ravel())


def compact_large_glb(path):
    """Keep large plants under GitHub's size limit. glTF supports UNORM16
    UVs natively, with finer precision than the imported GPU mesh needs.
    Only pack dedicated float UV views emitted by the Blender exporter.
    """
    if path.stat().st_size < 95 * 1024**2:
        return
    import json, struct
    from collections import Counter
    raw=path.read_bytes()
    magic,version,size,n,chunk=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,size,chunk)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+n])
    data=memoryview(raw)[28+n:]
    assert len(doc['buffers'])==1 and raw[24+n:28+n]==b'BIN\0'
    accessors=doc['accessors']
    refs=Counter(a['bufferView'] for a in accessors)
    uvs={p['attributes']['TEXCOORD_0'] for mesh in doc['meshes']
         for p in mesh['primitives'] if 'TEXCOORD_0' in p['attributes']}
    views={accessors[i]['bufferView']:accessors[i] for i in uvs}
    binary=bytearray()
    for index,v in enumerate(doc['bufferViews']):
        start=v.get('byteOffset',0)
        block=data[start:start+v['byteLength']]
        if index in views:
            a=views[index]
            assert refs[index]==1 and a['type']=='VEC2' and a['componentType']==5126
            assert not a.get('byteOffset') and 'byteStride' not in v and len(block)==8*a['count']
            values=np.frombuffer(block,dtype='<f4')
            assert values.min()>=0 and values.max()<=1
            block=np.rint(values*65535).astype('<u2').tobytes()
            a.update(normalized=True,componentType=5123)
            for key in ('min','max'):a.pop(key,None)
        binary.extend(b'\0'*(-len(binary)%4))
        v.update(byteOffset=len(binary),byteLength=len(block))
        binary.extend(block)
    doc['buffers'][0]['byteLength']=len(binary)
    binary.extend(b'\0'*(-len(binary)%4))
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    size=28+len(js)+len(binary)
    assert size<100*1024**2, (path,size)
    with path.open('wb') as f:
        f.write(struct.pack('<4sIII4s',magic,version,size,len(js),chunk))
        f.write(js)
        f.write(struct.pack('<I4s',len(binary),b'BIN\0'))
        f.write(binary)
