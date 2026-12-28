"""Background Blender. Arguments after -- : build Overview Rear G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify
from finishing_g2 import build_equipment,finishes
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='fuel_finishing_recovery'
TICKS=96
DEST=ROOT/'art_source/industrial_cores/large/oil_bays'/'finishing-g2'
MODEL=DEST/(KEY+'_g2.blend')
VIEWS=[
 ('Overview',(0,0,21),(-.145,-1,.67),86,(1630,1740)),
 ('Polishing',(3,-21,3.9),(.15,-1,.88),41,(1580,1020)),
 ('Recycle',(11,-8,3),(1,-.27,.98),22,(1560,1200)),
 ('Reactors',(6.9,17,26),(-.22,-1,.44),53,(1470,1640)),
 ('Rear',(0,0,20),(-.43,1,.64),94,(1560,1560)),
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
    links=[('Hydrogen return','Gas separator'),('Hydrogen return','Suction receiver'),
           ('Suction receiver','Suction elbow'),('Suction elbow','Barrel compressor'),
           ('Overhead supply','Barrel compressor'),('Rack 5','Gas separator'),
           ('Rack 0','Kerosene bundle'),('Rack 1','Lubricant plate cooler'),
           ('Rack 2','Naphtha stabiliser'),('Stabiliser overhead','Naphtha stabiliser'),
           ('Stabiliser overhead','Stabiliser reflux'),('Sour water','Gas separator')]
    for i,product in enumerate(('Diesel','Naphtha')):
        train=[product+' settling vessel','Drum outlet '+str(i),'Recovery pump '+str(i),
               'Dirty fuel '+str(i),'Polishing bank '+str(i),'Filtered outlet '+str(i),'Rack '+str(5-i)]
        links.extend(zip(train,train[1:]))
        links.append(('Oil waste '+str(i),'Polishing bank '+str(i)))
        reactor='Hydrotreater '+str(i)
        links.extend([(reactor,'Overhead supply'),(reactor,'Effluent '+str(i)),
                      ('Effluent '+str(i),'Gas separator'),(reactor,'Rack '+str(4-i))])
    for i in range(5):
        links.append(('Transfer manifold','Service flange '+str(i)))
        links.append(('Transfer manifold','Rack '+str(5-i)))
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
    # Keep live lines out of other circuits, stair flights and fan casings.
    for i in range(6):
        for other in ['West access','East access','Cooler deck','Overhead supply','Effluent 0','Effluent 1']+['Rack '+str(j) for j in range(i)]:
            assert not touches('Rack '+str(i),other),(i,other)
    for a,b in [('Hydrogen return','Hydrogen recycle drive'),('Cooler deck','West access'),
                ('Stabiliser overhead','Fan deck • shrouds and guards'),('Pipe bridge','Filter gantry'),
                ('Overhead supply','Transfer manifold'),('Drive cabinets','Recovery pump 0')]:
        assert not touches(a,b),(a,b)
    surface.cache_clear()

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY+"_g2",grades=[[4],[6]],plot=[40,60,52],motion='Six cooler fans, recycle compressor shaft and fuel pump couplings'))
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
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=52
    sc['bounds']=json.dumps(bounds)
    for index in range(2):
        tower=sc.objects['Hydrotreater '+str(index)]
        top=max((tower.matrix_world@v.co).z for v in tower.data.vertices)
        print('Reactor',index,'height',round(top,3),flush=True)
        assert abs(top-47.69)<.001
    check(sc)
    for spec in VIEWS:camera(sc,*spec)
    oil_distillation.working_preview(sc,burners=False)
    rotors=[o for o in sc.objects if o.get('cycle_cue')]
    assert len(rotors)==9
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
    samples=10 if name in ('Overview','Polishing','Recycle','Mounted') else 6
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
    bay=instance(sc,MODEL,'Fuel Finishing and Recovery',(-40,-30,0))
    errs=verify(bay,core)
    print('Measured mating faces',label,errs,flush=True)
    (DEST/(label+'.json')).write_text(json.dumps(dict(flange_errors_mm=errs),indent=2)+'\n')
    camera(sc,'Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))
    sc.camera.data.clip_start=240.10
    camera(sc,'Interface',(-20,-30,1.85),(-.26,-1,.285),10,(1470,920))
    # Cut through the foreground to expose the five paired sockets.
    sc.camera.data.clip_start=234.4
    camera(sc,'Mounted',(-30,-26,20),(-.41,-1,.84),104,(1560,1450))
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
