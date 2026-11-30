"""Single-width level belt with raised, constant-section U-shaped frame sides. Shared flat-kit frames, drives and materials."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import flat_conveyor_builder as common
from workshop_mesh import Build,xyz
from mathutils import Vector
import curved_shapes
ROOT=Path(__file__).resolve().parents[2]
R,C,YC,THICK=common.R,common.C,common.YC,common.THICK
def raised_side(b,sign,material):
    """Constant-section frame wall: rounded lower corner and vertical upper side.

    The belt stays flat. The static sheet clears its top by 2mm at its lowest
    outer edge; open ends preserve the shared 0.8m carrying seam.
    """
    n={'near':12,'medium':8,'far':6}[b.lod];profile=[]
    for j in range(n+1):
        t=math.pi/2*j/n
        profile.append((.29+.14*math.sin(t),.946-.14*math.cos(t),math.sin(t),-math.cos(t)))
    profile.append((.43,1.13,1,0));verts=[];count=len(profile)
    for z in [-2,2]:
        for thickness in [0,.004]:
            verts.extend((sign*(x+nx*thickness),y+ny*thickness,z) for x,y,nx,ny in profile)
    faces=[]
    for j in range(count-1):
        faces.extend([(j,j+1,2*count+j+1,2*count+j),
                      (count+j,3*count+j,3*count+j+1,count+j+1),
                      (j,count+j,count+j+1,j+1),
                      (2*count+j,2*count+j+1,3*count+j+1,3*count+j)])
    faces.extend([(0,2*count,3*count,count),(count-1,2*count-1,4*count-1,3*count-1)])
    ob=b.mesh('Raised_frame_U_side',verts,faces,material);curved_shapes.smooth(ob)
    ob['constant_rim_height_m']=1.13;ob['moving']=False
    return ob

def directional_cover(b,z,material):
    """Chevron hood, with its centreline tip pointing downstream (+Z)."""
    outline=[(-.505,-.26),(-.505,.06),(0,.52),(.505,.06),(.505,-.26),(0,-.04)]
    verts=[(x,y,z+dz) for y in [1.1575,1.1925] for x,dz in outline]
    n=len(outline);faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces.extend((j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n))
    ob=b.mesh('Directional_arrow_hood',verts,faces,material)
    ob['flow_axis']='+Z';ob['cover_station_z_m']=z
    return ob

def build(grade,lod):
    col=common.build(grade,'single',lod);M=common.M;b=Build(lod,col,M['steel'],None)
    for ob in list(col.objects):
        if ob.name.startswith(('Iron_edge_guide','Outer_guide','Guide_standoff','Photoeye_')):bpy.data.objects.remove(ob,do_unlink=True)
        elif ob.name.startswith('Endless_flat_belt'):
            ob.name=ob.name.replace('Endless_flat_belt','Endless_trough_belt');ob['carrying_height_m']=.8
    frame=M['iron'] if grade==1 else M['alloy']
    for sign in [-1,1]:
        raised_side(b,sign,M['iron'] if grade==1 else M['steel'] if grade<4 else M['sheet'])
        b.box('Continuous_rim_stiffener',(sign*.444,1.125,0),(.028,.025,4),frame)
        for z in [-1.65,-.85,0,.85,1.65]:
            b.beam('Raised_frame_stanchion',(sign*.49,.715,z),(sign*.456,1.09,z),.026,frame)
            b.box('Sidewall_mount',(sign*.446,1.08,z),(.024,.055,.058),frame)
            if lod=='near':b.cyl('Sidewall_fastener',(sign*.461,1.08,z),.012,.009,M['steel'],axis='x')
    if grade>=3:
        for z in ([-.70] if grade==3 else [-.72,.72]):
            directional_cover(b,z,M['steel'] if grade==3 else M['sheet'])
            for sign in [-1,1]:b.box('Hood_riser',(sign*.485,.961,z-.10),(.03,.393,.28),M['sheet'])
            b.cyl('Dust_extraction_neck',(0,1.249,z+.14),.09,.11,M['steel'])
            b.cyl('Dust_neck_flange',(0,1.304,z+.14),.114,.018,M['alloy'])
            b.cyl('Extraction_blanking_cap',(0,1.317,z+.14),.109,.009,M['steel'])
            if lod=='near':
                for j in range(6):
                    t=j*math.tau/6;b.cyl('Extraction_flange_bolt',(.096*math.cos(t),1.327,z+.14+.096*math.sin(t)),.009,.014,M['alloy'])
    return col

def main():
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);common.setup(a.output);OUT=common.OUT;spec=json.loads((ROOT/'data/catalog/trough_conveyor_visuals.json').read_text())
    manifest={'contract':spec,'assets':{},'blender_version':bpy.app.version_string,'usage':{'builder':'primary assistant','child_agents':[],'image_api_calls':0,'tokens':None}}
    for grade in range(1,5):
        name=f'trough_conveyor_g{grade}_single';runtime=[];metrics={}
        for lod in ['near','medium','far']:
            col=build(grade,lod);bpy.ops.object.select_all(action='DESELECT');copies=[]
            for src in col.objects:
                assert src.data.uv_layers and src.data.color_attributes.get('Weathering')
                ob=src.copy();ob.data=src.data.copy();bpy.context.scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
            bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=f'{name}_{lod}';ob.data.calc_loop_triangles();metrics[lod]={'triangles':len(ob.data.loop_triangles),'surfaces':len(ob.data.materials)};runtime.append(ob)
            assert metrics[lod]['triangles']<=spec['lod_budget'][lod] and metrics[lod]['surfaces']<=12
        for port,pos in spec['ports'].items():
            ob=bpy.data.objects.new('Port_'+port,None);ob.location=xyz(pos);bpy.context.scene.collection.objects.link(ob);runtime.append(ob)
        bpy.ops.object.select_all(action='DESELECT')
        for ob in runtime:ob.select_set(True)
        bpy.context.view_layer.objects.active=runtime[0];glb=OUT/(name+'.glb');bpy.ops.export_scene.gltf(filepath=str(glb),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
        for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
        for col in bpy.data.collections:col.hide_render=col.hide_viewport=col.name!=f'g{grade}_single_near_editable'
        blend=OUT/(name+'.blend');bpy.ops.wm.save_as_mainfile(filepath=str(blend))
        manifest['assets'][name]={'grade':grade,'variant':'single','metrics':metrics,'artifacts':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [glb,blend]}}
    manifest['sources']={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['tools/blender/trough_conveyor_builder.py','tools/blender/flat_conveyor_builder.py','tools/blender/workshop_mesh.py','tools/blender/shared_materials.py','tools/blender/curved_shapes.py','data/catalog/trough_conveyor_visuals.json']}
    manifest['textures']={im.name:hashlib.sha256(Path(im.filepath).read_bytes()).hexdigest() for im in bpy.data.images if im.filepath and Path(im.filepath).is_file()}
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('TROUGH_CONVEYORS_COMPLETE',json.dumps({k:v['metrics'] for k,v in manifest['assets'].items()}))
if __name__=='__main__':main()
