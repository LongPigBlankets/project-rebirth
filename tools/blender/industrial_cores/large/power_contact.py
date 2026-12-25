"""Pad contact for the two separately repairable Central Valley modules.
Bake only from permanent machinery and the collapsed structures. Trees,
vehicles and all three foliage LODs must not leave permanent shadows.
"""
from math import sqrt, cos, sin
from mathutils.bvhtree import BVHTree
import numpy as np
from dedupe_textures import read_glb
from bungalow_finish import write_map


def fixed_geometry(base, names):
    points, faces = [], []
    offset = 0
    for name, excluded in names:
        doc, binary = read_glb(base/name/(name+'_g1.glb'))

        def array(i, channels):
            a = doc['accessors'][i]
            v = doc['bufferViews'][a['bufferView']]
            dtype = {5123:'<u2', 5125:'<u4', 5126:'<f4'}[a['componentType']]
            assert 'byteStride' not in v
            pos = v.get('byteOffset',0)+a.get('byteOffset',0)
            return np.frombuffer(binary,dtype,a['count']*channels,pos).reshape((-1,channels))

        for obj in doc['nodes']:
            if 'mesh' not in obj or obj['name'].startswith(excluded): continue
            assert not ('rotation' in obj or 'matrix' in obj or 'scale' in obj)
            for primitive in doc['meshes'][obj['mesh']]['primitives']:
                p = array(primitive['attributes']['POSITION'],3)+obj.get('translation',(0,0,0))
                # glTF Y up. Ignore structures above the hemisphere reach.
                t = array(primitive['indices'],1).reshape((-1,3)).astype('i')
                t = t[(p[t,1].min(axis=1)<3.4) & (p[t,1].max(axis=1)>.18)]
                if not len(t): continue
                used, indices = np.unique(t.ravel(),return_inverse=True)
                points.append(p[used])
                faces.append(indices.reshape((-1,3))+offset)
                offset += len(used)
    return BVHTree.FromPolygons(np.concatenate(points).tolist(),np.concatenate(faces).tolist(),all_triangles=True)


def bake(base, plant):
    model, depth = ('valley_power',120) if plant else ('valley_scrubber',60)
    original = ('gas_power_plant',('Controlroom','Gridtransformer','Exhaustchimney13',
        'Exhausttransition8413','Exhausttransition22513','Exhaustbypass','Servicerackeastrun',
        'Waterstorage31','Tankstair31','Expansionjointslab')) if plant else (
        'exhaust_treatment',('Filterhall','Hallflue','Washcircuit','Aircoolerrotor','Fandeck','Pavingandfalls'))
    scene = fixed_geometry(base,[original,(model,())])
    # As on the bungalow, a cosine-weighted hemisphere with a short falloff.
    rays = []
    for i in range(16):
        y = sqrt((i+.5)/16)
        r = sqrt(1-y*y)
        rays.append((r*cos(i*2.4),y,r*sin(i*2.4)))
    w,h = 40*8,depth*8
    mask = np.zeros((h,w),dtype='f')
    for z in range(h):
        for x in range(w):
            p = ((x+.5)/8-20,.177,depth/2-(z+.5)/8)
            total = 0
            for direction in rays:
                d = scene.ray_cast(p,direction,3.1)[3]
                if d is not None: total += 1-d/3.1
            mask[z,x] = total/16
    for axis in (0,1):
        pad = np.pad(mask,((1,1),(1,1)),mode='edge')
        mask = (.25*np.roll(pad,-1,axis)+.5*pad+.25*np.roll(pad,1,axis))[1:-1,1:-1]
    assert .01 < mask.mean() < .7 and mask.max()>.45
    print('Pad contact',model,mask.mean(),mask.max(),flush=True)
    write_map(base/'power',model+'_contact',np.repeat(mask[:,:,None],3,axis=2))
