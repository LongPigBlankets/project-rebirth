"""Background Blender. Arguments after -- : build Overview Rear G1 G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify,check_windows
from salts_line import process,animate,TARGETS
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='salts_alkalis'
DEST=ROOT/'art_source/industrial_cores/large/chemical/salts-alkalis'
MODEL=DEST/(KEY+'.blend')
VIEWS=[
 ('Overview',(0,0,10.56),(.21,-1,.431),65,(1840,1510)),
 ('Mixer',(-1.6,-1,11.55),(.14,-1,.66),22,(1520,1120)),
 ('Feed',(-3.08,-1.66,13.31),(.12,-1,.8),16.7,(1024,768)),
 ('Rear',(0,0,8),(-.6,1,.72),76,(1480,1280)),
 ('Lines',(0,0,4),(0,-.05,1),69,(1440,1810))]

def check(sc):
    @lru_cache(None)
    def surface(ob):
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                   [f.vertices[:] for f in ob.data.polygons],epsilon=.00002)
    def touches(a,b):
        return bool(surface(sc.objects[a]).overlap(surface(sc.objects[b])))
    check_windows(sc,1)
    targets=TARGETS
    for i,target in enumerate(targets):
        name='Service run '+str(i)
        hits=[o.name for o in sc.objects if o.get('assembly') and o.name!=name and touches(name,o.name)]
        print('Service contacts',i,hits,flush=True)
        assert target in hits and 'Service flange '+str(i) in hits
        assert set(hits)<={target,'Service flange '+str(i),'Service / stanchions'}
    for i in range(3):
        for item in ('Recovery / condenser','Crystalliser '+str(i)):
            assert touches('Vapour '+str(i),item),item
        assert touches('Crystalliser manifold','Crystalliser '+str(i))
        assert touches('Separator '+str(i),'Crystalliser '+str(i))
    for i in range(2):
        for name in ('Brine '+str(i),'Mixer / shell'):
            assert touches('Brine feed '+str(i),name),name
        for name in ('Membranes '+str(i),'Brine 0'):
            assert touches('Membrane return '+str(i),name),name
    assert touches('Mixer / shell','Crystalliser manifold')
    assert touches('Recovery / receiver','Recovery / condenser')
    surface.cache_clear()

def build():
    PLAN.append(dict(id=KEY,grades=[[4]],plot=[40,60,40],motion='Agitator, vortex and salt feed'))
    m=Studio(KEY,1)
    floor(m,False)
    process(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    for k in ('marine','spruce','porcelain','pressRed'):
        mat=matcache[k]
        mat['industrial_family']=7
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Coat Weight'].default_value=.22
        bs.inputs['Roughness'].default_value=.36
    for k in ('brushed','inox'):
        bs=matcache[k].node_tree.nodes['Principled BSDF']
        bs.inputs['Metallic'].default_value=.68
        bs.inputs['Anisotropic'].default_value=.38
    for k in ('slurry','wake'):
        bs=matcache[k].node_tree.nodes['Principled BSDF']
        bs.inputs['Roughness'].default_value=.19
        bs.inputs['Coat Weight'].default_value=.42
    # Tame the kit's coarse concrete grain on wet and brushed surfaces.
    for k,spread in (('slurry',.055),('salt',.09),('wake',.07),('brushed',.166),('porcelain',.146)):
        mat=matcache[k]
        for node in mat.node_tree.nodes:
            if node.type=='VALTORGB':
                for j,e in enumerate(node.color_ramp.elements):
                    e.color=tuple(c*(1+(2*j-1)*spread) for c in mat.diffuse_color[:3])+(1,)
            if node.type=='BUMP':
                node.inputs['Strength'].default_value=.012 if k=='slurry' else .075
    bs=matcache['salt'].node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(1,.99,.98,1)
    bs.inputs['Emission Strength'].default_value=1.25
    sc=stage(m)
    sc['model']=KEY+'_g1'
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    sc['ports']=json.dumps(ports(KEY))
    sc['window_bays']=json.dumps(getattr(m,'window_bays',[]))
    for name,p in ports(KEY).items():
        ob=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(ob)
        ob.location=p
        ob.empty_display_size=.15
    animate(sc)
    bpy.context.view_layer.update()
    coords=[o.matrix_world@v.co for o in sc.objects if o.get('assembly') for v in o.data.vertices]
    bounds=[(round(min(p[i] for p in coords),4),round(max(p[i] for p in coords),4)) for i in range(3)]
    print('Bounds',bounds,'triangles',tris,flush=True)
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40
    sc['bounds']=json.dumps(bounds)
    check(sc)
    for spec in VIEWS:camera(sc,*spec)
    sc.camera=sc.objects['Overview']
    save(MODEL)
    return sc

def render(sc,name):
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=47 if 'draft' in args else 100
    samples=9 if name in ('Overview','Mixer','Feed','Mounted') else 6
    sc.cycles.samples=2 if 'draft' in args else samples
    sc.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def movie(sc):
    """One complete 15 rpm rotation, sampled at 24 fps without repeating frame one."""
    import subprocess
    import tempfile
    sc.camera=sc.objects['Feed']
    sc.render.resolution_x=864
    sc.render.resolution_y=648
    sc.render.resolution_percentage=100
    sc.cycles.samples=2
    sc.cycles.max_bounces=2
    sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG'
    sc.frame_end=96
    sc.frame_step=1
    with tempfile.TemporaryDirectory(prefix='salts-cycle-') as tmp:
        sc.render.filepath=str(Path(tmp)/'drive_')
        bpy.ops.render.render(animation=True)
        assert len(list(Path(tmp).glob('drive_*.png')))==96
        subprocess.run(['ffmpeg','-loglevel','error','-framerate','24','-pattern_type','glob',
                        '-i',str(Path(tmp)/'drive_*.png'),'-c:v','libx264','-pix_fmt','yuv420p',
                        '-crf','17','-movflags','+faststart','-y',str(DEST/'Mixer.mp4')],check=True)

def attach(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    key='chemical' if grade==1 else 'chemical_g2'
    label='Attached-G'+str(grade)
    sc['model']=KEY+'_attached'
    sc.frame_end=97
    sc.render.fps=24
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Chemical Plant',(0,0,0))
    bay=instance(sc,MODEL,'Salts and Alkalis',(-40,-30,0))
    errs=verify(bay,core)
    print('Measured mating faces',label,errs,flush=True)
    (DEST/(label+'.json')).write_text(json.dumps(dict(flange_errors_mm=errs),indent=2)+'\n')
    camera(sc,'Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))
    sc.camera.data.clip_start=240.10
    camera(sc,'Interface',(-20,-30,1.85),(-.26,-1,.285),10,(1470,920))
    # Cut through the foreground to expose the five paired sockets.
    sc.camera.data.clip_start=234.4
    camera(sc,'Mounted',(-22,-29,7.1),(-.36,-1,.83),96,(1560,1450))
    camera(sc,label,(-15,-2,10),(-.58,-1,1.28),152,(1890,1710))
    save(DEST/(label+'.blend'))
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    if 'G'+str(grade) in args:render(sc,label)
    if grade==1:
        for name in ('Coupling','Mounted','Interface'):
            if name in args:render(sc,name)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(parents=True,exist_ok=True)
    if 'build' in args:sc=build()
    elif 'movie' in args or any(k in args for k,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
    for name,*_ in VIEWS:
        if name in args:render(sc,name)
    if 'movie' in args:movie(sc)
    for g in (1,2):
        if 'G'+str(g) in args or 'fit' in args or (g==1 and any(k in args for k in ('Coupling','Mounted','Interface'))):attach(g)
