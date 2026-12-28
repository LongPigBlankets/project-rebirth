"""Background Blender. Arguments after -- : [reformer | gas_treatment | synthesis_finishing] build [audit] Overview Drive Heaters Routes G2 Coupling Mounted [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from steam_g2 import build_equipment,finishes
from mathutils.bvhtree import BVHTree
from functools import lru_cache

SYN='synthesis_finishing' in sys.argv[sys.argv.index('--')+1:]
GAS='gas_treatment' in sys.argv[sys.argv.index('--')+1:]
REFORMER='reformer' in sys.argv[sys.argv.index('--')+1:]
if REFORMER:from reformer_g2 import build_equipment,connections
if GAS:from gas_treatment_g2 import build_equipment,connections,finishes
if SYN:from synthesis_g2 import build_equipment,connections,finishes
KEY='synthesis_finishing' if SYN else 'gas_treatment' if GAS else 'reformer' if REFORMER else 'steam_cracker'
TICKS=96
DEST=ROOT/'art_source/industrial_cores/large/oil_bays'/(KEY.replace('_','-')+'-g2')
MODEL=DEST/(KEY+'_g2.blend')
VIEWS=[
 ('Overview',(0,0,14),(.211,-1,.548) if SYN else (.166,-1,.78) if GAS else (.32,-1,.69),75 if SYN else 81,(1680,1740)),
 ('Drive',(0,-20,5) if SYN else (0,-24,2) if GAS else (0,-21,3) if REFORMER else (-7.8,-22.6,3.8),(.09,-1,.73),43 if SYN else 39 if GAS or REFORMER else 28,(1620,960)),
 ('Treatment' if GAS else 'Heaters',(0,17,19),(.229,-1,.45),55,(1640,1440)),
 ('Rear',(0,0,14),(-.43,1,.64),87,(1560,1560)),
 ('Routes',(0,0,10),(.01,-.05,1),67,(1280,1790))]

if SYN:
    VIEWS.extend([('Hall',(-8,7,13),(.24,-1,.24),31,(1640,1480)),
                  ('Process',(-1,-7,6.1),(.28,-1,.58),35,(1560,1200))])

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
    if REFORMER or GAS or SYN:links=list(connections())
    else:
        links=[]
        for i,key in enumerate(['Air bank','Fractionator 2','Fractionator 1','Steam header','Firebox feed']):
            links.extend([('Service flange '+str(i),'Service line '+str(i)),('Service line '+str(i),key)])
        for i in range(2):
            n=str(i)
            for chain in [['Firebox feed','G3 firebox '+n,'Coils '+n,'Quench '+n,'Quench leg '+n,'Hot header'],
                          ['Quench staging '+n,'Steam drum '+n],
                          ['Quench '+n,'Steam loop '+n,'Steam drum '+n,'Steam header'],
                          ['Fractionator '+n,'Side draw '+n,'Fractionator '+str(i+1)]]:
                links.extend(zip(chain,chain[1:]))
        chain=['Fractionator 2','Suction drop','Intercooler 0','Compressor inlet','Blue compressor',
               'Compressor coupling','Blue motor']
        links.append(('Hot header','Fractionator 0'))
        links.extend(zip(chain,chain[1:]))
        chain=['Blue compressor','Compressor discharge','Intercooler 1','Air bank feed','Air bank']
        links.extend(zip(chain,chain[1:]))
    if 'audit' in args:
        for i,o in enumerate(sc.objects):
            if not o.get('assembly') or o.name.startswith(('Paving','Air cooler','Service')):continue
            for b in contacts(o.name):
                a=o.name
                if a>=b or b.startswith(('Paving','Air cooler','Service')) or (a,b) in links or (b,a) in links:continue
                pairs=surface(o).overlap(surface(sc.objects[b]))
                pts=[o.data.polygons[j].center for j,_ in pairs]
                print('Cross',a,b,[(round(min(v[k] for v in pts),2),round(max(v[k] for v in pts),2)) for k in range(3)],flush=True)
    errors=[(a,b) for a,b in links if not touches(a,b)]
    print('Process connections',len(links),'misses',errors,flush=True)
    assert not errors
    for i in range(5):
        for j in range(i):assert not touches('Service line '+str(i),'Service line '+str(j))
    if GAS or REFORMER or SYN:
        if SYN:
            for i in range(5):
                assert not touches('Pump coupling '+str(i),'Pump '+str(i)+' guard')
            assert not touches('Compressor coupling','Recycle guard')
            assert len(sc.objects['Window glass'].data.vertices)==64
            for name in ('Column feed','Recycle arch','Reactor link','Return','Service line 3'):
                assert not touches('Window glass',name)
                assert not touches('Catalyst service galleries',name)
            assert not touches('Return','Stacked exchangers')
        elif GAS:
            for k in ('0','1'):
                assert set(contacts('Pump coupling '+k))=={'Pump '+k,'Motor '+k}
                assert not touches('Delivery '+k,'Purge main')
                assert not touches('Suction '+k,'Drying header')
            assert not touches('Condensate','Fan deck • shrouds and guards')
        else:
            for k in ('LP','HP'):
                assert not touches('Compressor coupling '+k,'Guard '+k)
        for i in range(5):
            name='Service line '+str(i)
            permitted={b if a==name else a for a,b in links if name in (a,b)}
            if SYN and i==3:permitted.update(('Hall rails','Insulated ribbed walls'))
            assert set(contacts(name))<=permitted|{'Service rack'},contacts(name)
    else:
        assert not touches('Compressor coupling','Shaft guard')
        for a,b in [('Compressor discharge','Compressor inlet'),('Service rack','Fractionator 1'),
                    ('Service line 0','Cooler stair'),('Steam header','Hot header')]:
            assert not touches(a,b),(a,b)
    surface.cache_clear()

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY+"_g2",grades=[[4],[6]],plot=[40,60,40],motion='Six fans, five pumps and a recycle compressor' if SYN else 'Eight fans and twin pump shafts' if GAS else 'Six fans, twin shafts and burner ports' if REFORMER else 'Nine fans, compressor shaft and furnace ports'))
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
    oil_distillation.working_preview(sc,burners=not (GAS or SYN))
    rotors=[o for o in sc.objects if o.get('cycle_cue')]
    assert len(rotors)==(12 if SYN else 8 if REFORMER else 10)
    for tick in (1,6,37,97):
        sc.frame_set(tick)
        for ob in rotors:
            n=1 if ob.name.startswith('Air cooler') else 2
            assert abs(ob.rotation_euler[2 if n==1 else 0]-(tick-1)*n*tau/24)<.0001
    sc.frame_set(1)
    sc.camera=sc.objects['Overview']
    save(MODEL)
    return sc

def render(sc,name):
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=47 if 'draft' in args else 100
    samples=10 if name in ('Overview','Drive','Heaters','Mounted') else 6
    sc.cycles.samples=2 if 'draft' in args else samples
    sc.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def attach(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    key='cracker' if grade==1 else 'cracker_g2'
    label='Attached-G'+str(grade)
    sc['model']=KEY+'_attached'
    sc['grade']=grade
    sc['tech_level']=6
    sc.frame_end=TICKS+1
    sc.render.fps=24
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Petrochemical Plant',(0,0,0))
    bay=instance(sc,MODEL,'Synthesis and Finishing' if SYN else 'Gas Treatment' if GAS else 'Reformer' if REFORMER else 'Steam Cracker',(-40,-30,0))
    errs=verify(bay,core)
    print('Measured mating faces',label,errs,flush=True)
    (DEST/(label+'.json')).write_text(json.dumps(dict(flange_errors_mm=errs),indent=2)+'\n')
    camera(sc,'Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))
    sc.camera.data.clip_start=240.10
    camera(sc,'Interface',(-20,-30,1.85),(-.26,-1,.285),10,(1470,920))
    # Cut through the foreground to expose the five paired sockets.
    sc.camera.data.clip_start=234.4
    camera(sc,'Mounted',(-30,-27,14),(-.38,-1,.78),99,(1560,1450))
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
