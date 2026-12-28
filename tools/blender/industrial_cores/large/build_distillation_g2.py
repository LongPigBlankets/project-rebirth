"""Background Blender. Arguments after -- : build Overview Rear G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from distillation_g2 import build_equipment,finishes
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='distillation'
TICKS=96
DEST=ROOT/'art_source/industrial_cores/large/oil_bays'/'distillation-g2'
MODEL=DEST/(KEY+'_g2.blend')
VIEWS=[
 ('Overview',(0,0,13),(.185,-1,.61),75,(1630,1740)),
 ('Cooling',(-8,-19,5),(.37,-1,.57),31,(1610,1180)),
 ('Pumps',(12,-20,3),(.59,-1,.83),21,(1510,1170)),
 ('Process',(0,0,14),(.83,-1,.72),65,(1480,1460)),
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
    for a,b in [('Vacuum suction','Gas return'),('Vacuum suction','Vacuum controls'),('Product filters 0','Product filters 1'),('Overhead vapour','Vacuum access stair'),('Condenser frame','Vacuum access stair'),('Side stripper','Reflux receiver and return')]:
        assert not touches(a,b),(a,b)
    for i in range(6):
        for j in range(i):
            assert not touches('Rack line '+str(i),'Rack line '+str(j)),(i,j)
    if 'audit' in args:
        for o in sc.objects:
            if o.get('assembly'):print('HIT',o.name,contacts(o.name),flush=True)
    for i in range(2):
        filt='Product filters '+str(i)
        assert touches(filt,'Rack line '+str(3+i)) and touches(filt,'Rack line '+str(4+i))
        assert not touches('Coupling guard '+str(i),'Pump coupling axial '+str(i))
    for i in range(5):
        assert touches('Transfer manifold','Service flange '+str(i)),i
        assert touches('Transfer manifold','Rack line '+str(5-i)),i
    for i in (0,1):
        for part in ('Vacuum suction','Gas return'):
            assert touches(part,'Vacuum skid '+str(i)),(part,i)
        for j in (i,i+1):
            assert touches('Ejector '+str(i),'Vacuum condenser '+str(j)),(i,j)
    assert not touches('Vacuum access stair','Heater / crude and bottoms circuits')
    assert touches('Overhead vapour','Vacuum column')
    assert touches('Overhead vapour','Vacuum condenser 0')
    assert touches('Vacuum suction','Vacuum condenser 2')
    assert touches('Side stripper','Atmospheric tower / tray courses')
    assert touches('Heater / crude and bottoms circuits','Vacuum column')
    assert touches('Heater / crude and bottoms circuits','Atmospheric tower / tray courses')
    for name in ('Air cooler rotor','Pump coupling'):
        assert sum(o.name.startswith(name) for o in sc.objects)==(8 if name.startswith('Air') else 2)
    surface.cache_clear()

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY+"_g2",grades=[[4],[6]],plot=[40,60,40],motion='Eight cooler rotors and twin vacuum pump couplings'))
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
    oil_distillation.working_preview(sc,pump_axis=1)
    rotors=[o for o in sc.objects if o.get('cycle_cue')]
    assert len(rotors)==10
    for tick in (1,6,37,97):
        sc.frame_set(tick)
        for ob in rotors:
            n=1 if ob.name.startswith('Air cooler') else 2
            assert abs(ob.rotation_euler[3-n]-(tick-1)*n*tau/24)<.0001
    sc.frame_set(1)
    sc.camera=sc.objects['Overview']
    save(MODEL)
    return sc

def render(sc,name):
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=47 if 'draft' in args else 100
    samples=10 if name in ('Overview','Cooling','Pumps','Mounted') else 6
    sc.cycles.samples=2 if 'draft' in args else samples
    sc.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def attach(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    key='refinery' if grade==1 else 'refinery_g2'
    label='Attached-G'+str(grade)
    sc['model']=KEY+'_attached'
    sc['grade']=grade
    sc['tech_level']=6
    sc.frame_end=TICKS+1
    sc.render.fps=24
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Petroleum Refinery',(0,0,0))
    bay=instance(sc,MODEL,'Crude and Vacuum Distillation',(-40,-30,0))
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
            if name in args:
                exposure=sc.view_settings.exposure
                if name in ('Interface','Coupling'):sc.view_settings.exposure+=1.28
                render(sc,name)
                sc.view_settings.exposure=exposure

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
