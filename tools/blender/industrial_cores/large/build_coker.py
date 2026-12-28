"""Background Blender. Arguments after -- : build Overview Rear G1 G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from oil_coking import cracking_coking,coker_finish
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='cracking_coking'
DEST=ROOT/'art_source/industrial_cores/large/oil_bays'/'coker-review'
MODEL=DEST.parent/(KEY+'.blend')
VIEWS=[
 ('Overview',(0,0,13),(.33,-1,.74),77,(1700,1700)),
 ('Derricks',(-5,20,21),(-.51,.95,.44),50,(1490,1500)),
 ('Detail',(-6,19,19),(-.47,-1,.37),47,(1520,1570)),
 ('Kiln',(-5,-12,4),(.18,-1,.67),23,(1600,1060)),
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
    # Exact contact sets for line assemblies catch accidental cross-ties,
    # as well as lines cut short of either flange.
    column='Distillation column 10.5 20.5'
    furnace='Furnace -10.8 -22.0'
    routes=[['Cooling header','Fan deck • shrouds and guards','Transfer manifold'],
            ['Cyclone reactor','Heater branch','Feed rack'],['Hydrogen reactor'],
            [column],['Overhead distillate']]
    for i,targets in enumerate(routes):
        hits=contacts('Service run '+str(i))
        assert set(hits)==set(targets+['Service flange '+str(i)]),(i,hits)
    assert set(contacts('Regenerator flue'))=={'Riser supports','Catalyst regenerator'}
    assert set(contacts('Overhead distillate'))=={column,'Service run 4'}
    assert touches('Heater branch',furnace)
    assert touches('Hot feed to coker',furnace)
    assert touches('Drum vapour header',column)
    assert touches('Cooling header','Cooling booster')
    assert touches('Covered coke transfer','Rotary kiln')
    assert touches('Kiln discharge hood','Rotary kiln')
    assert not touches('Kiln pinion','Rotary kiln')
    for i in ('0','1'):
        for part in ('Hot feed to coker','Drum vapour header','Wet coke pit','Cutting tower '+i):
            assert touches('Coke drum '+i,part),part
    surface.cache_clear()

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY+"_g1",grades=[[4]],plot=[40,60,40],motion='Twin cutting heads, reclaim crane, kiln, pinion, compressor and six fans'))
    m=Studio(KEY+"_g1",1)
    floor(m,False)
    cracking_coking(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    coker_finish()
    sc=stage(m)
    sc['model']=KEY+'_g1'
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    sc['ports']=json.dumps(ports(KEY))
    sc['tech_level']=4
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
    sc.camera=sc.objects['Overview']
    save(MODEL)
    return sc

def render(sc,name):
    sc.camera=sc.objects[name]
    hidden=[]
    if name in ('Kiln','Detail'):
        # Isolate the equipment for two cutaway views.
        for ob in sc.objects:
            if not ob.get('assembly') or ob.hide_render:continue
            if name=='Detail':
                show=ob.name.startswith(('Reclaim','Coker ','Wet coke','Coke drum','Drum frame','Cutting tower',
                                         'Coker gallery','Distillation column','Drum vapour','Column side'))
            else:
                show=ob.name.startswith(('Kiln','Rotary kiln','Covered coke','Coke takeoff'))
            if not show:hidden.append(ob)
        for o in hidden:o.hide_render=True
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
    sc.frame_end=97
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
    camera(sc,'Mounted',(-24,-29,9),(.18,-1,.99),98,(1560,1450))
    camera(sc,label,(-15,-2,10 if grade==1 else 19),(-.58,-1,1.28),152 if grade==1 else 166,(1890,1710))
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
    elif any(k in args for k,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
    for name,*_ in VIEWS:
        if name in args:render(sc,name)
    for g in (1,2):
        if 'G'+str(g) in args or 'fit' in args or (g==1 and any(k in args for k in ('Coupling','Mounted','Interface'))):attach(g)
