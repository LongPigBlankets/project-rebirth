"""Gives the grade 1 Process Chamber's powder pipe its own meshes (CarbonPipe_near, _medium, _far), so the game can show
the open carbon hopper instead. Run once after tools/blender/process_chamber_builder.py; a second run changes nothing.
python3 tools/split_chamber_carbon_pipe.py [file.glb]
"""
import struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import dedupe_textures as D

MODEL = Path(__file__).resolve().parents[1]/'assets/buildings/steelworks/chamber/process_chamber_industrial.glb'
WIDTH = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}


def read(document, binary, index, size):
    a = document['accessors'][index]; view = document['bufferViews'][a['bufferView']]; kind = np.dtype(WIDTH[a['componentType']])
    assert view.get('byteStride', kind.itemsize*size) == kind.itemsize*size
    return np.frombuffer(bytes(binary), kind, a['count']*size, view.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, size)


def islands(points, faces):
    """A number for each triangle: the same for triangles that share a corner, by place."""
    _, place = np.unique(points.round(4), axis=0, return_inverse=True); place = place.reshape(-1); label = np.arange(place.max()+1)
    while True:
        low = label[place[faces]].min(1); new = label.copy(); np.minimum.at(new, place[faces].reshape(-1), np.repeat(low, 3))
        if (new == label).all(): return label[place[faces[:, 0]]]
        label = new


def is_pipe(p):
    """The pipe from the port to the shell, its supports and their feet. The gland in the shell stays."""
    low, high = p.min(0), p.max(0)
    return low[0] > -.2 and high[0] < .2 and high[1] < 1.31 and (low[2] < -4.9 or high[2] < -2.7)


def main(path):
    document, binary = D.read_glb(path); binary = bytearray(binary)
    if any(n['name'].startswith('CarbonPipe') for n in document['nodes']): print('already split'); return
    def accessor(values, like):
        while len(binary) % 4: binary.append(0)
        raw = values.astype(WIDTH[like['componentType']]).tobytes()
        document['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(raw), 'target': 34963}); binary.extend(raw)
        document['accessors'].append({'bufferView': len(document['bufferViews'])-1, 'componentType': like['componentType'], 'count': int(values.size), 'type': 'SCALAR'})
        return len(document['accessors'])-1
    roots = document['scenes'][document.get('scene', 0)]['nodes']; moved = {}
    for lod in ('near', 'medium', 'far'):
        node = next(n for n in document['nodes'] if n['name'] == 'Steel_'+lod); pipe = []
        for primitive in document['meshes'][node['mesh']]['primitives']:
            points = read(document, binary, primitive['attributes']['POSITION'], 3); like = document['accessors'][primitive['indices']]
            faces = read(document, binary, primitive['indices'], 1).reshape(-1, 3).copy(); group = islands(points, faces); mine = np.zeros(len(faces), bool)
            for g in np.unique(group):
                if is_pipe(points[faces[group == g]].reshape(-1, 3)): mine |= group == g
            if not mine.any(): continue
            pipe.append({**primitive, 'indices': accessor(faces[mine].reshape(-1), like)}); primitive['indices'] = accessor(faces[~mine].reshape(-1), like); moved[lod] = moved.get(lod, 0)+int(mine.sum())
        document['meshes'].append({'name': 'CarbonPipe_'+lod, 'primitives': pipe}); document['nodes'].append({'name': 'CarbonPipe_'+lod, 'mesh': len(document['meshes'])-1}); roots.append(len(document['nodes'])-1)
    document['buffers'][0]['byteLength'] = len(binary); D.write_glb(path, document, bytes(binary)); print('moved', moved)


if __name__ == '__main__': main(Path(sys.argv[1]) if len(sys.argv) > 1 else MODEL)
