"""blender -b -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/build.py -- polymer [draft]"""
from pathlib import Path
import importlib,sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/'production_pass')]
from works import *
from verify import check_windows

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

def studio(m,scene,out,draft):
    scene.unit_settings.system='METRIC'
    scene.render.engine='CYCLES';scene.cycles.samples=4 if draft else 12
    scene.cycles.max_bounces=4;scene.cycles.use_denoising=True
    scene.render.resolution_x=scene.render.resolution_y=780 if draft else 1440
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
        ob=bpy.data.objects.new(name,light);stage.objects.link(ob);ob.location=p
        ob.rotation_euler=(Vector((0,0,5))-Vector(p)).to_track_quat('-Z','Y').to_euler()
    views={'front':getattr(m,'front',(.307,-1,.344)),'strategy':(.74,-1,1.08),'rear':(-.67,1,.74)}
    if hasattr(m,'detail'):views['detail']=m.detail[0]
    coords=[Vector(p) for mesh in m.parts.values() for p in mesh.vertices]
    for name,view in views.items():
        cam=bpy.data.cameras.new(name);cam.type='ORTHO';cam.clip_end=650
        camera=bpy.data.objects.new(name,cam);stage.objects.link(camera)
        direction=Vector(view).normalized()
        rot=(-direction).to_track_quat('-Z','Y');camera.rotation_euler=rot.to_euler()
        axes=list(zip(*(rot.inverted()@p for p in coords)))
        focus=rot@Vector([(max(a)+min(a))*.5 for a in axes])
        scale=1.076*max(max(a)-min(a) for a in axes[:2])
        if name=='detail':focus=Vector(m.detail[1]);scale=m.detail[2]
        camera.location=focus+direction*110;cam.ortho_scale=scale
        if name=='front':
            scene.camera=camera
            for area in bpy.context.screen.areas:
                if area.type=='VIEW_3D':
                    sp=area.spaces.active;sp.region_3d.view_distance=scale
                    sp.region_3d.view_rotation=rot;sp.region_3d.view_location=focus
                    sp.shading.color_type='MATERIAL';sp.overlay.show_extras=False
    bpy.context.preferences.filepaths.save_version=0
    scene.render.filepath='//front.png'
    if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(out/(m.key+'.blend')),compress=True)
    for name in (['front','strategy'] if draft else views):
        scene.camera=bpy.data.objects[name]
        if name!='front' and not draft:scene.render.resolution_x=scene.render.resolution_y=1152
        scene.render.filepath=str(out/(name+'.png'))
        bpy.ops.render.render(write_still=True)

def make(key,draft):
    mod=importlib.import_module(key)
    PLAN.append(dict(id=key,grades=[[4]],plot=[14,32,34],motion='Review study',ports='',orders=[],first_grade={}))
    m=Studio(key,1);m.name=key;pad(m);mod.build(m)
    count=m.finish();steel()
    scene=bpy.context.scene
    scene['model']=key;scene['footprint_m']=[14,32];scene['site']=json.dumps(m.ends)
    scene['window_bays']=json.dumps(m.window_bays)
    scene['review']='docs/asset-workflow/reviews/industrial-cores/'+key
    assert len(m.ends)==4
    for name,p in m.ends.items():
        ob=pipe_marker(name,bpy.data.objects['Header • '+name],p,0)
        ob.empty_display_size=.16
    bpy.context.view_layer.update()
    check_windows(scene,1)
    bounds=[[round(min(a),4),round(max(a),4)] for a in zip(*(p for mesh in m.parts.values() for p in mesh.vertices))]
    print('BOUNDS',bounds,count,flush=True)
    for (a,b),lim in zip(bounds,[7,16]):assert -lim<=a and b<=lim
    assert bounds[2][0]>=-.001
    out=(Path('/private/tmp/rebirth-water-expansion') if draft else ROOT/'art_source/industrial_cores')/key
    out.mkdir(parents=True,exist_ok=True)
    (out/'checks.json').write_text(json.dumps(dict(id=key,assemblies=sum(bool(i.vertices) for i in m.parts.values()),triangles=count,bounds=bounds,
        ports=m.ends,panes=sum(w[-1]*w[-2] for w in m.window_bays)),indent=2)+'\n')
    studio(m,scene,out,draft)

args=sys.argv[sys.argv.index('--')+1:]
make(args[0],'draft' in args)
