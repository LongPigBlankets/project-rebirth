"""blender -b -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- polymer [draft]"""
from pathlib import Path
import importlib,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1]/'production_pass')]
from yard import *
from verify import check_windows
from core_limits import CORE_HEIGHT, validate_height

def steel():
    for key,mat in matcache.items():
        if key.split(':')[0] not in ('inox','ivory','silver','viridian','azure','duck','graphite','frost'):continue
        ns=mat.node_tree.nodes;link=mat.node_tree.links.new
        bs=ns.get('Principled BSDF')
        if key=='inox':
            bs.inputs['Metallic'].default_value=.75
            bs.inputs['Roughness'].default_value=.296
            bs.inputs['Anisotropic'].default_value=.29
        for node in list(ns):
            if node.type=='TEX_NOISE':
                v=ns.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.location=(-910,node.location.y)
                v.inputs[1].default_value=(.64,.64,6.1) if key=='inox' else (1.8,1.8,.42)
                link(ns.get('Texture Coordinate').outputs['Object'],v.inputs[0])
                link(v.outputs[0],node.inputs[0])
            if node.type=='BUMP':node.inputs['Strength'].default_value=.12

def studio(m,scene,out,draft,*,setup_only=False):
    scene.unit_settings.system='METRIC'
    scene.render.engine='CYCLES';scene.cycles.samples=3 if draft else 7
    scene.cycles.max_bounces=4;scene.cycles.use_denoising=True
    scene.render.resolution_x=scene.render.resolution_y=864 if draft else 1856
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.world=bpy.data.worlds.new('Overcast');scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.8,.87,1,1);bg.inputs[1].default_value=.5
    stage=bpy.data.collections.new('Review studio');scene.collection.children.link(stage)
    bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,-.009))
    o=bpy.context.object;o.name='Ground';o.hide_select=True;o.data.materials.append(material('ground'))
    stage.objects.link(o);bpy.context.collection.objects.unlink(o)
    for name,p,power,w,h,c in [('Day',(-18,-26,42),2.1,0,0,(1,.86,.72)),
            ('Front strip',(17,-26,18),16900,9,32,(1,.95,.87)),
            ('Silver rim',(-24,18,19),23500,13,26,(.85,.9,1)),
            ('Skylight',(8,6,40),14400,24,24,(.83,.93,1))]:
        light=bpy.data.lights.new(name,'AREA' if w else 'SUN');light.energy=power;light.color=c
        if w:light.shape='RECTANGLE';light.size=w;light.size_y=h
        else:light.angle=.105
        ob=bpy.data.objects.new(name,light);stage.objects.link(ob);ob.location=Vector(p)*3.25
        if w:light.energy*=11;light.size*=3.25;light.size_y*=3.25
        ob.rotation_euler=(Vector((0,0,5))-Vector(p)).to_track_quat('-Z','Y').to_euler()
    if setup_only:return
    views={'front':getattr(m,'front',(.39,-1,.57)),'strategy':(1.34,-1,1.68),'rear':(-.58,1,.58)}
    if hasattr(m,'detail'):views['detail']=m.detail[0]
    coords=[o.matrix_world@Vector(p) for o in scene.objects if o.type=='MESH' and o.name!='Ground' for p in o.bound_box]
    for name,view in views.items():
        cam=bpy.data.cameras.new(name);cam.type='ORTHO';cam.clip_end=650
        camera=bpy.data.objects.new(name,cam);stage.objects.link(camera)
        direction=Vector(view).normalized()
        rot=(-direction).to_track_quat('-Z','Y');camera.rotation_euler=rot.to_euler()
        axes=list(zip(*(rot.inverted()@p for p in coords)))
        focus=rot@Vector([(max(a)+min(a))*.5 for a in axes])
        scale=1.076*max(max(a)-min(a) for a in axes[:2])
        if name=='detail':focus=Vector(m.detail[1]);scale=m.detail[2]
        camera.location=focus+direction*260;cam.ortho_scale=scale
        if name=='front':
            scene.camera=camera
            for area in bpy.context.screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active;sp.region_3d.view_distance=scale
                    sp.region_3d.view_rotation=rot;sp.region_3d.view_location=focus
                    sp.shading.color_type='MATERIAL';sp.overlay.show_extras=False
    if m.name=='polymer':
        import polymer_views
        polymer_views.mount(scene)
    if m.name=='refinery':
        import refinery_views
        refinery_views.mount(scene)
    if m.name=='cracker':
        import cracker_views
        cracker_views.mount(scene)
    if m.name=='chemical':
        import chemical_views
        chemical_views.mount(scene)
    if m.name=="metals":
        import metals_views
        metals_views.mount(scene)
    if m.name in ('refinery_g2','cracker_g2','chemical_g2','polymer_g2','power_g2'):
        views=importlib.import_module('plant_'+m.name).cameras(scene,draft)
    if m.name=='metals_g2':
        import plant_metals_g2
        views=plant_metals_g2.cameras(scene,draft)
    if m.name=='manufacturing':
        import manufacturing_views
        manufacturing_views.mount(scene)
        views=manufacturing_views.outputs(scene,draft)
    if m.name=='power':
        import power_views
        views=power_views.mount(scene,draft)
    bpy.context.preferences.filepaths.save_version=0
    scene.render.filepath='//front.png'
    if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(out/(m.name+'.blend')),compress=True)
    if 'source-only' in sys.argv:return
    for name in (['front','strategy'] if draft and m.name not in ('manufacturing','power','metals_g2','refinery_g2','cracker_g2','chemical_g2','polymer_g2','power_g2') else views):
        if m.name in ('metals_g2','polymer_g2') and name=='loading':
            # Inspection only, after saving the source and rendering empty bays.
            import polymer_views
            polymer_views.stage_vehicles(scene)
        if m.name=='metals_g2' and name in ('loading','pickup_loading'):
            import metals_dispatch
            metals_dispatch.stage_hook(scene,'lorry' if name=='loading' else 'pickup',.42 if name=='loading' else .23)
        scene.camera=bpy.data.objects[name]
        if name!='front' and not draft and m.name not in ('metals_g2','refinery_g2','cracker_g2','chemical_g2','polymer_g2','power_g2'):scene.render.resolution_x=scene.render.resolution_y=1350
        if m.name=='manufacturing':
            manufacturing_views.configure(scene,name,draft)
        if m.name=='power':
            power_views.configure(scene,name,draft)
        scene.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)

def make(key,draft):
    mod=importlib.import_module("plant_"+key)
    if key in ('refinery_g2','cracker_g2','chemical_g2','polymer_g2'):tech=6
    elif key.endswith('_g2'):tech=5
    else:tech=3 if key in ('metals','manufacturing','power') else 4
    PLAN.append(dict(id=key,grades=[[tech]],plot=[40,120,CORE_HEIGHT],motion='Review study',ports='',orders=[],first_grade={}))
    m=Studio(key,1);m.name=key;m.key=key+'_large';padfloor(m)
    getattr(mod,'transfer_stations',stations)(m)
    mod.build(m)
    count=m.finish();steel()
    if hasattr(mod,'finish'):mod.finish()
    scene=bpy.context.scene
    scene['model']=key;scene['footprint_m']=[40,120];scene['attachment_limit_m']=40;scene['station_m']=[4,6];scene['site']=json.dumps(m.ends)
    scene['window_bays']=json.dumps(m.window_bays)
    scene['review']='docs/asset-workflow/reviews/industrial-cores/large/'+key
    extra={}
    if key in ('power','power_g2'):
        scene['tech_level']=tech
        extra.update(tech_level=tech,terminals=mod.markers(scene))
    if key=='manufacturing':
        scene['tech_level']=tech
        extra.update(tech_level=tech,imports=mod.import_markers(scene))
    if key in ('refinery_g2','cracker_g2','chemical_g2','polymer_g2','power_g2'):
        scene['grade']=2
        scene['tech_level']=tech
        extra.update(tech_level=tech)
    if key in ('metals','metals_g2'):
        scene['grade']=2 if key=='metals_g2' else 1
        scene['tech_level']=tech
        scene['molten_out']='east_south'
        extra.update(tech_level=tech,molten_out='east_south')
    if key in ('polymer','polymer_g2','metals_g2','cracker_g2'):extra['dispatch']=mod.dock_markers(scene)
    assert len(m.ends)==4
    for name,p in m.ends.items():
        flange=bpy.data.objects['Transfer station / '+name]
        if key=='manufacturing':
            edge=[v.co for v in flange.data.vertices if abs(v.co.x-p[0])<.001 and abs(v.co.z-p[2])<.001]
            assert len(edge)==2 and (sum(edge,Vector())/2-Vector(p)).length<.001
        elif key in ('metals','metals_g2') and name=='east_south':
            lip=bpy.data.objects['Molten channel / station']
            ends=[v.co for v in lip.data.vertices if abs(v.co.x-p[0])<.001 and abs(v.co.z-p[2])<.001]
            assert len(ends)==2 and (sum(ends,Vector())/2-Vector(p)).length<.001
        else:
            assert sum(abs(v.co.x-p[0])<.001 and (v.co-Vector(p)).length<.31 for v in flange.data.vertices)==24
        ob=bpy.data.objects.new('Station_'+name,None)
        scene.collection.objects.link(ob);ob.location=p
        ob.empty_display_size=.16
    bpy.context.view_layer.update()
    check_windows(scene,1)
    bounds=[[round(min(o.location[j]+min(p[j] for p in o.bound_box) for o in scene.objects if o.type=='MESH'),4),round(max(o.location[j]+max(p[j] for p in o.bound_box) for o in scene.objects if o.type=='MESH'),4)] for j in range(3)]
    print('BOUNDS',bounds,count,flush=True)
    for (a,b),lim in zip(bounds,[20.002,60.002]):assert -lim<=a and b<=lim
    assert bounds[2][0]>=-.001
    validate_height(key,scene.objects)
    out=(Path('/private/tmp/rebirth-water-expansion/large') if draft else ROOT/'art_source/industrial_cores/large')/key
    out.mkdir(parents=True,exist_ok=True)
    (out/'checks.json').write_text(json.dumps(dict(id=key,assemblies=sum(bool(i.vertices) for i in m.parts.values())+len(getattr(m,'extra',[])),triangles=count,bounds=bounds,
        ports=m.ends,panes=sum(w[-1]*w[-2] for w in m.window_bays),**extra),indent=2)+'\n')
    studio(m,scene,out,draft)

if __name__ == '__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    make(args[0],'draft' in args)
