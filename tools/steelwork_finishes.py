"""Check steelworks exports after Blender promotion. Run with --repair for concrete.

The lances and runners have authored UVs and vertex shading but their standard
concrete is a flat colour. Share the furnace pad's external PBR maps, keeping
the existing concrete tint, LODs, animations and vertex data.
"""
import argparse
import os
from pathlib import Path
from dedupe_textures import read_glb, write_glb

BUILDINGS=Path(__file__).resolve().parents[1]/'assets/buildings'
STEEL=BUILDINGS/'steelworks'
CONCRETE={'Workshop_Concrete','Power_Concrete'}
PARTS=('injection_lance','electric_injection_lance','runners/furnace_iron_runner',
       'runners/chamber_iron_runner','runners/chamber_steel_runner')


def dress_pad(path,doc):
    mat,=[m for m in doc['materials'] if m['name'] in CONCRETE]
    surface=mat['pbrMetallicRoughness']
    if 'baseColorTexture' in surface:
        assert 'normalTexture' in mat and 'metallicRoughnessTexture' in surface
        return False
    assert 'normalTexture' not in mat and 'metallicRoughnessTexture' not in surface
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            if doc['materials'][prim['material']] is mat:
                assert {'TEXCOORD_0','COLOR_0','NORMAL'} <= prim['attributes'].keys()
    def texture(channel):
        name='FineConcrete_'+channel
        source=BUILDINGS/'storage'/('storage_g3_'+name+'.png')
        assert source.is_file()
        doc['images'].append(dict(name=name,uri=Path(os.path.relpath(source,path.parent)).as_posix()))
        doc['textures'].append(dict(sampler=0,source=len(doc['images'])-1))
        return dict(index=len(doc['textures'])-1)
    # The colour map averages linear RGB (.30,.29,.265). Compensate for
    # its value so it does not darken the original tinted footings twice.
    rgb=surface['baseColorFactor']
    surface['baseColorFactor']=[min(1,c/mean) for c,mean in zip(rgb,(.30,.29,.265,1))]
    surface['baseColorTexture']=texture('color')
    mat['normalTexture']=dict(texture('normal'),scale=.18)
    surface.pop('roughnessFactor',None)  # G is already 0.9 in the furnace map.
    surface['metallicRoughnessTexture']=texture('roughness')
    return True


def verify(repair):
    pads=[STEEL/(name+'.glb') for name in PARTS]
    lines=BUILDINGS.parent/'conveyors'
    pads.extend(sorted((lines/'molten').glob('molten_channel_g1*.glb')))
    pads.append(lines/'carbon/chamber_carbon_hopper.glb')
    paths=pads+sorted((STEEL/'salvage').glob('*.glb'))+sorted((STEEL/'chamber').glob('*.glb'))
    paths+=[BUILDINGS/'furnace'/(k+'.glb') for k in ('furnace_g1','furnace_tall_g1','furnace_tall_g2')]
    paths+=sorted((lines/'carbon').glob('carbon_trough*.glb'))
    for path in paths:
        doc,binary=read_glb(path)
        if repair and path in pads:
            if dress_pad(path,doc):
                write_glb(path,doc,binary)
                print('Restored',path.name)
                doc,binary=read_glb(path)
        for image in doc.get('images',[]):
            if 'uri' in image: assert (path.parent/image['uri']).is_file(),(path,image)
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                mat=doc['materials'][prim['material']]
                # The original, smaller furnace uses textured materials directly.
                assert mat['name'] and 'NORMAL' in prim['attributes']
                if path.name!='furnace_g1.glb':
                    assert 'COLOR_0' in prim['attributes'],(path,mesh['name'])
                spec=mat['pbrMetallicRoughness']
                if mat['name'] in CONCRETE or 'baseColorTexture' in spec:
                    assert 'TEXCOORD_0' in prim['attributes']
                    for slot in (spec['baseColorTexture'],spec['metallicRoughnessTexture'],mat['normalTexture']):
                        assert doc['images'][doc['textures'][slot['index']]['source']]
    print('Checked',len(paths),'steelworks exports')
    # Core GLBs store finish parameters instead of glTF materials.
    for family in ('metal_refinery','refinery_casting','smelting','steelmaking','wet_refining','electrolysis'):
        for grade in (1,2):
            path=BUILDINGS/family/f'{family}_g{grade}.glb'
            doc,_=read_glb(path)
            for mesh in doc['meshes']:
                if mesh['name'].startswith(('Window glass','WindowPane')):continue
                for prim in mesh['primitives']:
                    assert {'COLOR_0','TEXCOORD_0'} <= prim['attributes'].keys(),(path,mesh['name'])
    print('Checked 12 packed-finish exports')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repair',action='store_true')
    verify(parser.parse_args().repair)
