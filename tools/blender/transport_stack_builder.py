"""Four-level shared rack: reuse approved decks and installed straight pipes."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import flat_conveyor_builder as flat
import trough_conveyor_builder as trough
from elevated_conveyor_builder import REMOVE
from workshop_mesh import Build,xyz
from pipe_shapes import PipeShapes
ROOT=Path(__file__).resolve().parents[2]
SPEC=json.loads((ROOT/'data/catalog/transport_stack_visuals.json').read_text())
PIPE_FILES={2:'assets/pipes/reviewed/straight_200.glb',4:'assets/pipes/g4/straight_200.glb'}

def collection(name):
    col=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(col);return col

def clean_channels(ob):
    if not ob.data.uv_layers:ob.data.uv_layers.new(name='Surface')
    if not ob.data.color_attributes.get('Weathering'):
        weather=ob.data.color_attributes.new(name='Weathering',type='FLOAT_COLOR',domain='CORNER')
        for c in weather.data:c.color=(1,1,1,1)

def move_to(ob,col):
    for c in list(ob.users_collection):c.objects.unlink(ob)
    col.objects.link(ob)

def deck(route,lod):
    col=flat.build(route['grade'],route['variant'],lod) if route['family']=='flat' else trough.build(route['grade'],lod)
    col.name=f"Tier{route['tier']}_{lod}_editable"
    for ob in list(col.objects):
        if ob.name.startswith(REMOVE):bpy.data.objects.remove(ob,do_unlink=True)
        else:
            ob.data.transform(Matrix.Translation((0,0,2*route['tier'])))
            ob['stack_tier']=route['tier']
    return col

def pipe(route,lod):
    col=collection(f"Tier{route['tier']}_{lod}_editable");before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ROOT/PIPE_FILES[route['grade']]))
    imported=set(bpy.data.objects)-before
    meshes=[ob for ob in imported if ob.type=='MESH' and ob.name.endswith('_'+lod)]
    assert len(meshes)==1,[(ob.name,ob.type) for ob in imported]
    src=meshes[0];bpy.context.view_layer.update()
    for z in [-1,1]:
        ob=src.copy();ob.data=src.data.copy();ob.parent=None;ob.matrix_world=Matrix.Identity(4)
        # Native pipe +X becomes rack +Z, with unchanged segment geometry.
        transform=Matrix.Translation((0,-z,SPEC['levels_m'][route['tier']]-.65))@Matrix.Rotation(-math.pi/2,4,'Z')@src.matrix_world
        ob.data.transform(transform);col.objects.link(ob);ob.name=f"Pipe_segment_{z}_{lod}";ob['stack_tier']=route['tier'];clean_channels(ob)
        for i,mat in enumerate(ob.data.materials):
            if mat and mat.name.startswith('Pipe_Contents'):
                new=mat.copy();new.name=f"StackContents_{route['contents']}";color={'water':'58b9dc','oxygen':'8fd4ec','steam':'e8ebed','hydrogen':'eb8db8'}[route['contents']]
                from pipe_shapes import linear
                new.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*linear(color),1);ob.data.materials[i]=new
    for ob in imported:bpy.data.objects.remove(ob,do_unlink=True)
    return col

def rack(routes,lod):
    col=collection(f'Rack_{lod}_editable');M=flat.M;b=Build(lod,col,M['steel'],None)
    wide=any(r['variant']=='double' for r in routes);outer=1.28 if wide else .83;top=max(SPEC['levels_m'][r['tier']] for r in routes)+.16
    frame=M['alloy'] if max(r['grade'] for r in routes)>=3 else M['steel'];brace=M['steel']
    for side in [-1,1]:
        x=side*outer
        for z in [-1.38,1.38]:
            b.box('Rack_ground_foot',(x,.03,z),(.32,.06,.38),M['iron'])
            b.box('Rack_column',(x,(top+.06)/2,z),(.16,top-.06,.16),frame)
            for y in [.23,top-.08]:b.box('Rack_post_collar',(x,y,z),(.18,.055,.18),brace)
            if lod!='far':
                for dx in [-.12,.12]:
                    for dz in [-.13,.13]:b.cyl('Rack_anchor',(x+dx,.078,z+dz),.014,.036,brace)
        levels=[.2]+[h-.44 for h in SPEC['levels_m'][1:] if h<top]+[top-.05]
        for lo,hi in zip(levels,levels[1:]):
            # Only side planes carry full-height diagonals; no braces across routes.
            for sign in [-1,1]:
                xx=side*(outer+.10)+sign*.016
                b.beam('Rack_side_diagonal',(xx,lo,-sign*1.38),(xx,hi,sign*1.38),.04,brace,depth=.022)
            b.box('Rack_brace_spacer',(side*(outer+.10),(lo+hi)/2,0),(.055,.075,.09),brace)
            for z in [-1.38,1.38]:
                for y in [lo,hi]:b.box('Rack_brace_lug',(side*(outer+.06),y,z),(.13,.07,.08),brace)
    for route in routes:
        h=SPEC['levels_m'][route['tier']];ispipe=route['family']=='pipe';g=route['grade'];carrier=h-(.335 if ispipe and g==4 else .222 if ispipe else .44)
        for z in [-1.38,1.38]:
            b.box(f"Tier{route['tier']}_crosshead",(0,carrier,z),(2*outer+.12,.12,.18),frame)
            # Short end-plane moment knees occupy only the empty space below carriers.
            for side in [-1,1]:b.beam('Rack_carrier_knee',(side*outer,max(.15,carrier-.30),z),(side*(outer-.23),carrier-.055,z),.06,frame)
        if not ispipe:
            edge=.94 if route['variant']=='double' else .49
            for side in [-1,1]:b.box(f"Tier{route['tier']}_bearer",(side*edge,h-.375,0),(.13,.27,3.82),frame)
        else:
            s=PipeShapes({'WorkingSteel':M['steel'],'ForgedIron':M['iron']},{'grade':g},lod)
            for pos in [-1.38,1.38]:
                s.saddle(pos,h)
                if g==4:s.triangular_cradle(pos,h,half_span=.275)
            for ob in s.objects:
                bpy.context.view_layer.update();ob.data.transform(Matrix.Rotation(-math.pi/2,4,'Z')@ob.matrix_world);ob.matrix_world=Matrix.Identity(4);move_to(ob,col);clean_channels(ob)
    return col

def joined(col,name):
    bpy.ops.object.select_all(action='DESELECT');copies=[]
    for src in col.objects:
        if src.type!='MESH':continue
        ob=src.copy();ob.data=src.data.copy();bpy.context.scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=name;ob.data.calc_loop_triangles();return ob

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);flat.setup(a.output);out=flat.OUT
    manifest={'contract':SPEC,'assets':{},'blender_version':bpy.app.version_string,'usage':{'builder':'primary assistant','reviewer':'primary assistant (not independent)','child_agents':[],'tokens':None,'image_api_calls':0}}
    for scenario in SPEC['scenarios']:
        runtime=[];metrics={};name=scenario['id']
        for lod in ['near','medium','far']:
            cols=[rack(scenario['routes'],lod)]
            for route in scenario['routes']:cols.append(pipe(route,lod) if route['family']=='pipe' else deck(route,lod))
            obs=[joined(c,f'{c.name.removesuffix("_editable")}') for c in cols];runtime+=obs
            metrics[lod]={'triangles':sum(len(o.data.loop_triangles) for o in obs),'surfaces':sum(len(o.data.materials) for o in obs)}
            assert metrics[lod]['triangles']<=SPEC['lod_budget'][lod] and metrics[lod]['surfaces']<=SPEC['lod_budget']['surfaces'],metrics
        for route in scenario['routes']:
            for direction,z in [('in',-2),('out',2)]:
                ob=bpy.data.objects.new(f"Port_tier{route['tier']}_{direction}",None);ob.location=xyz((0,SPEC['levels_m'][route['tier']],z));bpy.context.scene.collection.objects.link(ob);runtime.append(ob)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in runtime:ob.select_set(True)
        bpy.context.view_layer.objects.active=runtime[0];glb=out/(name+'.glb')
        bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
        for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
        for col in bpy.data.collections:col.hide_render=col.hide_viewport=not col.name.endswith('_near_editable')
        blend=out/(name+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        manifest['assets'][name]={'routes':scenario['routes'],'metrics':metrics,'artifacts':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [glb,blend]}}
        for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
        for col in list(bpy.data.collections):bpy.data.collections.remove(col)
    sources=['tools/blender/transport_stack_builder.py','tools/blender/flat_conveyor_builder.py','tools/blender/trough_conveyor_builder.py','tools/blender/pipe_shapes.py','tools/blender/workshop_mesh.py','tools/blender/shared_materials.py','data/catalog/transport_stack_visuals.json']+list(PIPE_FILES.values())
    manifest['sources']={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in sources}
    manifest['textures']={im.name:hashlib.sha256(Path(im.filepath).read_bytes()).hexdigest() for im in bpy.data.images if im.filepath and Path(im.filepath).is_file()}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('TRANSPORT_STACKS_COMPLETE')
if __name__=='__main__':main()
