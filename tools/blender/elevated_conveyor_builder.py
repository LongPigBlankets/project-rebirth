"""Raised 2/4/6m conveyor kit, reusing the accepted grade-specific deck geometry."""
import argparse,hashlib,json,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import flat_conveyor_builder as flat
import trough_conveyor_builder as trough
from conveyor_supports import add_supports
from workshop_mesh import Build,xyz
ROOT=Path(__file__).resolve().parents[2]
REMOVE=('Support_leg','Ground_shoe','Levelling_screw','Leg_mounting_plate','Low_cross_tie','Frame_knee_brace','Side_diagonal')
def build(family,grade,variant,height,lod):
    col=flat.build(grade,variant,lod) if family=='flat' else trough.build(grade,lod)
    col.name=f'{family}_g{grade}_{variant}_{height}m_{lod}_editable'
    for ob in list(col.objects):
        if ob.name.startswith(REMOVE):bpy.data.objects.remove(ob,do_unlink=True)
        else:ob.location.z+=height-.8
    # bake only this deck translation; supports are constructed at ground origin.
    for ob in col.objects:
        for vertex in ob.data.vertices:vertex.co+=ob.location
        ob.location=(0,0,0)
    b=Build(lod,col,flat.M['steel'],None);outer=(.94 if variant=='double' else .49)
    add_supports(b,grade,height,outer,flat.M)
    return col

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);flat.setup(a.output);OUT=flat.OUT
    spec=json.loads((ROOT/'data/catalog/elevated_conveyor_visuals.json').read_text())
    manifest={'contract':spec,'assets':{},'blender_version':bpy.app.version_string,'usage':{'builder':'primary assistant','child_agents':[],'image_api_calls':0,'tokens':None}}
    for family,variant in [('flat','single'),('flat','double'),('trough','single')]:
        for height in [2,4,6]:
            for grade in [1,2,3,4]:
                name=f'{family}_conveyor_g{grade}_{variant}_{height}m';runtime=[];metrics={}
                for lod in ['near','medium','far']:
                    col=build(family,grade,variant,height,lod);bpy.ops.object.select_all(action='DESELECT');copies=[]
                    for src in col.objects:
                        assert src.data.uv_layers and src.data.color_attributes.get('Weathering')
                        ob=src.copy();ob.data=src.data.copy();bpy.context.scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
                    bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=f'{name}_{lod}';ob.data.calc_loop_triangles();metrics[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)};runtime.append(ob)
                    assert metrics[lod]['triangles']<=spec['lod_budget'][lod] and metrics[lod]['surfaces']<=12
                for port,z in [('in',-2),('out',2)]:
                    ob=bpy.data.objects.new('Port_'+port,None);ob.location=xyz((0,height,z));bpy.context.scene.collection.objects.link(ob);runtime.append(ob)
                bpy.ops.object.select_all(action='DESELECT')
                for ob in runtime:ob.select_set(True)
                bpy.context.view_layer.objects.active=runtime[0];glb=OUT/(name+'.glb')
                bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
                for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
                for col in bpy.data.collections:col.hide_render=col.hide_viewport=not col.name.endswith('_near_editable')
                blend=OUT/(name+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(blend))
                manifest['assets'][name]={'family':family,'grade':grade,'variant':variant,'carrying_height_m':height,'metrics':metrics,'artifacts':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [glb,blend]}}
                # Keep each editable file scoped to this asset, rather than
                # accumulating every earlier variant in the next .blend.
                for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
                for col in list(bpy.data.collections):bpy.data.collections.remove(col)
                for mesh in list(bpy.data.meshes):
                    if mesh.users==0:bpy.data.meshes.remove(mesh)
    manifest['sources']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['tools/blender/elevated_conveyor_builder.py','tools/blender/conveyor_supports.py','tools/blender/flat_conveyor_builder.py','tools/blender/trough_conveyor_builder.py','tools/blender/workshop_mesh.py','tools/blender/shared_materials.py','tools/blender/curved_shapes.py','data/catalog/elevated_conveyor_visuals.json','data/catalog/flat_conveyor_visuals.json','data/catalog/trough_conveyor_visuals.json']}
    manifest['textures']={im.name:hashlib.sha256(Path(im.filepath).read_bytes()).hexdigest() for im in bpy.data.images if im.filepath and Path(im.filepath).is_file()}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('ELEVATED_CONVEYORS_COMPLETE',len(manifest['assets']))
if __name__=='__main__':main()
