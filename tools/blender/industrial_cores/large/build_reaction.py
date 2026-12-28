"""Background Blender. Arguments after -- : build Overview Rear G1 G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify,check_windows
from reaction_line import process,animate,TARGETS
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='reaction_recovery'
DEST=ROOT/'art_source/industrial_cores/large/chemical/reaction-recovery'
MODEL=DEST/(KEY+'.blend')
VIEWS=[
 ('Overview',(0,0,9.66),(.47,-1,.385),67,(1880,1360)),
 ('Process',(1,0,10),(.64,-1,.84),76,(1670,1470)),
 ('Bridge',(4,11.5,14),(.54,-1,.74),41,(1550,1320)),
 ('Routes',(0,1,10),(.019,-.12,1),65,(1480,1830)),
 ('Front',(0,-5,11.46),(.28,-1,.295),63,(1880,1340)),
 ('Hall',(-10.2,-18,10),(.54,-1,.318),33,(1580,1340)),
 ('Tanks',(8,-1,9),(.37,-1,.43),30,(1460,1270)),
 ('Rear',(0,0,10),(.59,1,.66),83,(1580,1310)),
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
    for i in range(4):
        name='Bridge run '+str(i)
        branch='Hall / bridge branches '+str(i)
        assert touches(name,'Absorber') and touches(name,'Hall / service panel'),name
        assert not touches(name,'Window glass')
        assert touches(name,branch)
        for j in range(4):
            assert touches(branch,'Hall reactor '+str(j))==(j==i),(branch,j)
            if i!=j:
                assert not touches(branch,'Hall / bridge branches '+str(j)),(branch,j)
                assert not touches(name,'Bridge run '+str(j)),(name,j)
                assert not touches(name,'Hall / bridge branches '+str(j)),(name,j)
        assert not touches(branch,'Hall / main headers')
        assert not touches(name,'Outdoor / common return')
    for i in range(3):
        for obj in ('Outdoor tank '+str(i),'Outdoor / common return'):
            assert touches('Tank head '+str(i),obj),obj
    assert touches('Outdoor / common return','Absorber')
    for i in range(2):
        for j in range(2):
            assert touches('Exchanger crossover '+str(i),'Exchanger '+str(2*i+j))
        assert touches('Receiver '+str(i),'Recovery pump '+str(i))
        assert touches('Receiver '+str(i),'Exchanger 0')
        assert touches('Exchangers / overhead crossover','Exchanger '+str(2*i+1))
    print('Bridge, receiver loops, three raised tanks and five station runs checked',flush=True)
    assert not touches('Recovery pump 0','Recovery pump 1')
    assert touches('Exchangers / lower circuit','Exchangers / water side')
    for i in range(2):
        assert not touches('Receiver '+str(i),'Exchangers / water side')
    for i in range(4):
        assert touches('Exchangers / water side','Exchanger '+str(i))
    if 'audit' in args:
        for ob in sc.objects:
            if ob.name.startswith(('Hall / bridge','Bridge run','Receiver ','Recovery pump','Tank head ','Exchanger crossover','Outdoor / common','Hall / main','Hall reactor','Tower / sump','Hall / stairs')):
                print('Check',ob.name,[o.name for o in sc.objects if o!=ob and o.get('assembly') and touches(ob.name,o.name)],flush=True)
    surface.cache_clear()

def build():
    PLAN.append(dict(id=KEY,grades=[[4]],plot=[40,60,40],motion='Reactor agitators and receiver pumps'))
    m=Studio(KEY,1)
    floor(m,False)
    process(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    for k in ('petrol','blood','porcelain','eaves'):
        mat=matcache[k]
        mat['industrial_family']=7
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Coat Weight'].default_value=.22
        bs.inputs['Roughness'].default_value=.36
    for k in ('brushed','inox'):
        bs=matcache[k].node_tree.nodes['Principled BSDF']
        bs.inputs['Metallic'].default_value=.68
        bs.inputs['Anisotropic'].default_value=.38
    for k,spread in (('petrol',.15),('blood',.14),('eaves',.14),('brushed',.15),('porcelain',.129)):
        mat=matcache[k]
        for node in mat.node_tree.nodes:
            if node.type=='VALTORGB':
                for j,e in enumerate(node.color_ramp.elements):
                    e.color=tuple(c*(1+(2*j-1)*spread) for c in mat.diffuse_color[:3])+(1,)
            if node.type=='BUMP':
                node.inputs['Strength'].default_value=.075
    # Subtle sky reflections while preserving the view through two layers of glass.
    glass=matcache['clear'].node_tree
    next(n for n in glass.nodes if n.type=='MIX_SHADER').inputs[0].default_value=.031
    glass.nodes['Principled BSDF'].inputs['Roughness'].default_value=.122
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
    samples=9 if name in ('Overview','Bridge','Routes','Hall','Tanks','Mounted','Front') else 5
    sc.cycles.samples=2 if 'draft' in args else samples
    sc.render.filepath=str(DEST/(name+'.png'))
    hidden=[]
    if name=='Routes':
        for ob in sc.objects:
            if ob.name in ('Hall / curved deck','Hall / crown mullions','WindowPaneCrown',
                           'Hall / trusses','Hall / arched fascia','Hall / interior lights',
                           'Hall / gutters and rainwater','Window glass') and not ob.hide_render:
                hidden.append(ob)
                ob.hide_render=True
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        for ob in hidden:ob.hide_render=False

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
    bay=instance(sc,MODEL,'Reaction and Recovery',(-40,-30,0))
    errs=verify(bay,core)
    print('Measured mating faces',label,errs,flush=True)
    (DEST/(label+'.json')).write_text(json.dumps(dict(flange_errors_mm=errs),indent=2)+'\n')
    camera(sc,'Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))
    sc.camera.data.clip_start=240.10
    camera(sc,'Interface',(-20,-30,1.85),(-.26,-1,.285),10,(1470,920))
    # Cut through the foreground to expose the five paired sockets.
    sc.camera.data.clip_start=234.4
    camera(sc,'Mounted',(-24,-29,9),(.18,-1,.99),98,(1560,1450))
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
    elif any(k in args for k,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
    for name,*_ in VIEWS:
        if name in args:render(sc,name)
    for g in (1,2):
        if 'G'+str(g) in args or 'fit' in args or (g==1 and any(k in args for k in ('Coupling','Mounted','Interface'))):attach(g)
