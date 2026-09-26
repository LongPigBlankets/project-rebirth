"""Reopen the actual saved candidate .blend in a fresh Blender process and verify editable inputs."""
import argparse,json,sys
from pathlib import Path
import bpy
p=argparse.ArgumentParser()
p.add_argument('--blend',required=True);p.add_argument('--kind',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=str(Path(a.blend).resolve()))
spec=json.loads(bpy.context.scene['asset_contract'])
assert spec['id']==a.kind,'Saved source contract names another asset'
counts={}
for lod in ('near','medium','far'):
    collection=bpy.data.collections.get(a.kind+'_'+lod+'_editable')
    assert collection is not None,'Missing editable '+lod+' collection'
    meshes=[ob for ob in collection.objects if ob.type=='MESH']
    assert meshes,'No editable geometry at '+lod
    assert set(spec.get('moving_groups',[])) <= {ob.get('assembly') for ob in meshes},'Missing editable moving assembly at '+lod
    counts[lod]=len(meshes)
missing=[image.filepath for image in bpy.data.images if image.source=='FILE' and not image.packed_file and image.filepath and not Path(bpy.path.abspath(image.filepath)).is_file()]
assert not missing,'Missing source texture files: '+str(missing)
result={'status':'passed','scope':'fresh Blender reopen, source contract, editable LODs/assemblies and texture references','editable_objects':counts,'packed_images':sum(bool(image.packed_file) for image in bpy.data.images)}
Path(a.output).write_text(json.dumps(result,indent=2)+'\n')
print('SOURCE_CHECK_PASSED',a.kind)
