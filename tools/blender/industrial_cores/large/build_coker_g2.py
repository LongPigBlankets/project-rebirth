"""Background Blender. Arguments after -- : build Overview Rear G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from coker_g2 import build_equipment,finishes,TICKS,animate
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='cracking_coking'
DEST=ROOT/'art_source/industrial_cores/large/oil_bays'/'coker-g2'
MODEL=DEST/(KEY+'_g2.blend')
VIEWS=[
 ('Overview',(0,0,13),(.245,-1,.615),75,(1630,1740)),
 ('Derricks',(-5,19,27),(.44,-1,.33),34,(1500,1300)),
 ('Detail',(-10,1,6),(-1,-.38,.63),52,(1620,1280)),
 ('Kiln',(-5,-11,4),(.26,-1,.64),34,(1580,1030)),
 ('Heaters',(-12.6,-22.55,7.3),(.41,-1,.52),27,(1410,1320)),
 ('Rear',(0,0,13),(-.43,1,.64),78,(1560,1560)),
 ('Routes',(0,0,10),(.01,-.05,1),67,(1280,1790))]

def check(sc):
    @lru_cache(None)
    def surface(ob):
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                   [f.vertices[:] for f in ob.data.polygons],epsilon=.00002)
    def touches(a,b):
        return bool(surface(sc.objects[a]).overlap(surface(sc.objects[b])))
    def contacts(a):
        return sorted(o.name for o in sc.objects if o.get('assembly') and o.name!=a and touches(a,o.name))
    if 'audit' in args:
        for o in sc.objects:
            if o.get('assembly'):print('HIT',o.name,contacts(o.name),flush=True)
    for i in range(5):assert touches('Service run '+str(i),'Service flange '+str(i))
    for i,target in enumerate(('Coolant header','Heater header','Hydrocracker','Distillation column 10.5 20.5','Fractionator overhead')):
        assert touches('Service run '+str(i),target)
    for i in ('0','1'):
        assert touches('Heater header','G3 reformer firebox '+i)
        assert touches('Silver coke drum '+i,'Dewatering receiver '+i)
        assert touches('Dewatering receiver '+i,'Conveyor casing 0')
        assert touches('Coker head '+i,'Coker stem '+i)
        assert touches('Coker head '+i,'Coker cables '+i)
        assert touches('Transfer box '+i,'Conveyor casing '+i)
        assert touches('Transfer box '+i,'Conveyor casing '+str(int(i)+1))
    assert touches('Conveyor casing 2','Kiln hood 0')
    assert not touches('Rotary kiln','Kiln service landing')
    assert not touches('Rotary kiln','Kiln pinion')
    surface.cache_clear()

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY+"_g2",grades=[[4],[6]],plot=[40,60,40],motion='Twin cutting heads, enclosed belts, kiln, pinion, compressor and four fans'))
    m=Studio(KEY+"_g2",2)
    floor(m,False)
    build_equipment(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    finishes()
    sc=stage(m)
    sc['model']=KEY+'_g2'
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    sc['ports']=json.dumps(ports(KEY))
    sc['tech_level']=6
    sc['grade']=2
    for name,p in ports(KEY).items():
        ob=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(ob)
        ob.location=p
        ob.empty_display_size=.15

    bpy.context.view_layer.update()
    coords=[o.matrix_world@v.co for o in sc.objects if o.get('assembly') for v in o.data.vertices]
    bounds=[(round(min(p[i] for p in coords),4),round(max(p[i] for p in coords),4)) for i in range(3)]
    print('Bounds',bounds,'triangles',tris,flush=True)
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40
    sc['bounds']=json.dumps(bounds)
    check(sc)
    for spec in VIEWS:camera(sc,*spec)
    animate(sc)
    for k in (0,96,192,288,384):
        sc.frame_set(k+1)
        for j in ('0','1'):
            z=sc.objects['Coker head '+j].location.z
            stem=sc.objects['Coker stem '+j]
            cables=sc.objects['Coker cables '+j]
            assert abs(max((stem.matrix_world@Vector(v)).z for v in stem.bound_box)-z)<.001
            assert abs(min((cables.matrix_world@Vector(v)).z for v in cables.bound_box)-z-.71)<.001
            if k in (0,192,384):assert abs(z-(28.74 if (k==192)==(j=='0') else 32.57))<.001
    sc.frame_set(1)
    sc.camera=sc.objects['Overview']
    save(MODEL)
    return sc

def render(sc,name):
    sc.camera=sc.objects[name]
    hidden=[]
    if name=='Kiln':
        for ob in sc.objects:
            if ob.get('assembly') and ob.name.startswith(('G3 reformer','Hot charge','Overhead pipe shoes','Burner ports','Heater header','Visbreaking','Compression','Compressor','Recycle','Air cooler','Fan deck','Cooler return','Coolant header','Transfer manifold','Service run')):
                hidden.append(ob)
                ob.hide_render=True
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=47 if 'draft' in args else 100
    samples=10 if name in ('Overview','Detail','Kiln','Derricks','Mounted') else 6
    sc.cycles.samples=2 if 'draft' in args else samples
    sc.render.filepath=str(DEST/(name+'.png'))
    try:
        bpy.ops.render.render(write_still=True)
        if name=='Overview' and 'draft' not in args:
            import shutil
            shutil.copyfile(sc.render.filepath,MODEL.with_suffix('.png'))
    finally:
        for o in hidden:o.hide_render=False

def attach(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    key='refinery' if grade==1 else 'refinery_g2'
    label='Attached-G'+str(grade)
    sc['model']=KEY+'_attached'
    sc.frame_end=TICKS+1
    sc.render.fps=24
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Petroleum Refinery',(0,0,0))
    bay=instance(sc,MODEL,'Cracking and Coking',(-40,-30,0))
    errs=verify(bay,core)
    print('Measured mating faces',label,errs,flush=True)
    (DEST/(label+'.json')).write_text(json.dumps(dict(flange_errors_mm=errs),indent=2)+'\n')
    camera(sc,'Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))
    sc.camera.data.clip_start=240.10
    camera(sc,'Interface',(-20,-30,1.85),(-.26,-1,.285),10,(1470,920))
    # Cut through the foreground to expose the five paired sockets.
    sc.camera.data.clip_start=234.4
    camera(sc,'Mounted',(-30,-26,13),(-.41,-1,.84),98,(1560,1450))
    camera(sc,label,(-15,-2,10 if grade==1 else 19),(-.58,-1,1.28),152 if grade==1 else 166,(1890,1710))
    sc.camera=sc.objects['Mounted']
    save(DEST/(label+'.blend'))
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    if 'G'+str(grade) in args:render(sc,label)
    if grade==2:
        for name in ('Coupling','Mounted','Interface'):
            if name in args:render(sc,name)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(parents=True,exist_ok=True)
    if 'build' in args:sc=build()
    elif any(k in args for k,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
    for name,*_ in VIEWS:
        if name in args:render(sc,name)
    for g in (2,):
        if 'G'+str(g) in args or 'fit' in args or (g==2 and any(k in args for k in ('Coupling','Mounted','Interface'))):attach(g)
