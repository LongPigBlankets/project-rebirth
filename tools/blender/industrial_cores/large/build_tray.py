"""Background Blender. Arguments after -- : build Overview Rear G1 G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from rotary_tray import process,animate
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='advanced_fractionating_tray'
DEST=ROOT/'art_source/industrial_cores/large/oil_bays'/KEY
MODEL=DEST/(KEY+'.blend')
VIEWS=[
 ('Overview',(0,0,10.13),(.224,-1,.412),54,(1710,1710)),
 ('Detail',(-2,-4,15),(.54,-1,.35),43,(1540,1230)),
 ('Rear',(0,0,10),(-.53,1,.72),76,(1440,1390)),
 ('Boiler',(-1.65,11,5),(.22,1,.81),22,(1650,1200)),
 ('Valves',(1,-15,4.91),(.49,-1,.83),33,(1550,1180)),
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
    # Compare only fluid-bearing assemblies. Pipe shoes, bracing and
    # isolation instruments are expected to contact their host pipes.
    def connected(name,*expected):
        hits={h for h in contacts(name) if h.startswith(('Service run ','Receiver ','Feed manifold','Feed pump ',
            'Reboiler','Side draw ','Reflux ','Separator ','Product draw ','Jacket riser ',
            'Condenser ','Downcomer ','Vapour ','Recycle header ','Cooler header ','Coolant booster'))
            and ' / ' not in h}
        assert hits==set(expected),(name,hits,expected)
    connected('Reboiler','Separator 0','Service run 4')
    connected('Feed manifold','Service run 3','Feed pump 0','Feed pump 1','Feed pump 2')
    for i in range(2):
        for branch in ('Vapour ','Downcomer '):
            connected(branch+str(i),'Separator '+str(i),'Separator '+str(i+1))
    for i in range(3):
        connected('Receiver '+str(i),'Product draw '+str(2-i),'Service run '+str(i))
        connected('Product draw '+str(i),'Separator '+str(i),'Receiver '+str(2-i))
        connected('Feed pump '+str(i),'Feed manifold','Separator 0')
    for i,target in enumerate(('Receiver 0','Receiver 1','Receiver 2','Feed manifold','Reboiler')):
        name='Service run '+str(i)
        hits=contacts(name)
        print('Service contacts',i,hits,flush=True)
        assert target in hits and 'Service flange '+str(i) in hits
        allowed={target,'Service flange '+str(i),'Service / stanchions'}
        if i>=3:allowed.add('Pipe bridges')
        assert set(hits)<=allowed
    for i in range(3):
        suffix=str(i)
        for branch in ('Side draw ','Reflux '):
            connected(branch+suffix,'Condenser '+suffix,'Separator '+suffix)
        connected('Condenser '+suffix,'Side draw '+suffix,'Reflux '+suffix,'Jacket riser 0','Jacket riser 1')
    for i in ('0','1'):
        connected('Jacket riser '+i,'Recycle header '+i,'Condenser 0','Condenser 1','Condenser 2')
        booster=['Coolant booster'] if i=='0' else []
        connected('Recycle header '+i,'Cooler header '+i,'Jacket riser '+i,*booster)
        assert touches('Cooler header '+i,'Recovery / vee bank')
    assert not touches('Reflux / exchanger rack','Recycle header 1')
    for i in range(4):
        assert not touches('Recovery / vee bank','Air cooler rotor '+str(i))
    for i in range(3):
        assert not touches('Feed pump '+str(i),'Tower / octagonal frame')
    surface.cache_clear()

def surface_pass():
    # Family and nominal response go to the game. Cycles also gets directional
    # rolling marks, weathering and local variation in reflected highlights.
    finishes={
        'traySilver':(5,.57,.34,(2.65,2.65,.32),.215),
        'trayLag':(5,.51,.4,(1.61,1.61,.33),.219),
        'brushed':(6,.72,.277,(.55,.55,6.6),.166),
        'trayFrame':(7,.34,.49,(2.53,2.53,.256),.32),
        'trayNavy':(7,.24,.326,(3.1,3.1,.41),.226),
        'trayBlue':(7,.22,.368,(2.31,2.31,.475),.192),
        'trayIvory':(5,.15,.43,(1.55,1.55,.23),.193),
        'trayFin':(6,.54,.433,(.71,4.2,.6),.176),
        'trayDark':(6,.43,.39,(1.,1.,.5),.17),
        'traySeal':(0,.018,.77,(1.,1.,1.),.17)}
    for k in ('trayHeavy','trayMid','trayLight','trayWarm'):
        finishes[k]=(7,.16,.42,(2.51,2.51,.51),.14)
    from oil_surface import grain_finish
    grain_finish(finishes)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY,grades=[[5]],plot=[40,60,40],motion='Main spindle, three feed pumps and four cooling fans'))
    m=Studio(KEY,1)
    floor(m,False)
    process(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    surface_pass()
    sc=stage(m)
    sc['model']=KEY+'_g1'
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    sc['ports']=json.dumps(ports(KEY))
    sc['tech_level']=5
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
    hidden=[]
    if name=='Boiler':
        hidden=[o for o in sc.objects if o.name.startswith(('Recovery /','Air cooler rotor','Cooler header')) and not o.hide_render]
        for o in hidden:o.hide_render=True
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=47 if 'draft' in args else 100
    samples=10 if name in ('Overview','Detail','Boiler','Valves','Mounted') else 6
    sc.cycles.samples=2 if 'draft' in args else samples
    sc.render.filepath=str(DEST/(name+'.png'))
    try:
        bpy.ops.render.render(write_still=True)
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
    bay=instance(sc,MODEL,'Advanced Fractionating Tray',(-40,-30,0))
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
