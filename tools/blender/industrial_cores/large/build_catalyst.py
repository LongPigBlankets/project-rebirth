"""Background Blender. Arguments after -- : build Overview Rear G1 G2 Coupling [draft]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify,check_windows
from catalyst_stock import storage,tank_pair,SHELVES,LEVELS,PITCH,GROUND
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='catalyst_preparation'
DEST=ROOT/'art_source/industrial_cores/large/chemical/catalyst-preparation'
MODEL=DEST/(KEY+'.blend')
VIEWS=[
 ('Overview',(0,0,8.2),(-.54,-1,.53),68,(1880,1390)),
 ('Storage',(10.62,-21.7,5.44),(-.46,-1,.55),26.4,(1740,1320)),
 ('Banks',(10.56,-20.67,4.12),(.98,-.78,1.1),27.9,(1540,1430)),
 ('Yard',(0,0,4),(.22,-1,1.48),72,(1370,1580)),
 ('Rear',(0,0,7),(-.6,1,.72),79,(1480,1280)),
 ('Lines',(12,5,4.8),(1,-.26,.81),49,(1400,1130)),
 ('Presses',(3,11,11),(-.37,-1,.4),38,(1490,1080)),
 ('Kiln',(-10,-9,4.1),(-.74,-1,.56),53,(1480,1190))]

def check(sc):
    @lru_cache(None)
    def surface(ob):
        return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                   [f.vertices[:] for f in ob.data.polygons],epsilon=.00002)
    def touches(a,b):
        return bool(surface(sc.objects[a]).overlap(surface(sc.objects[b])))
    check_windows(sc,1)
    targets=('Polisher 0','Pellet lines / transfer','Calciner / insulated casing','Press / power pack','Wet tank 3')
    for i,target in enumerate(targets):
        name='Service run '+str(i)
        hits=[o.name for o in sc.objects if o.get('assembly') and o.name!=name and touches(name,o.name)]
        print('Service contacts',i,hits,flush=True)
        assert target in hits and 'Service flange '+str(i) in hits
        assert not any(n.startswith('Service run ') for n in hits)
        assert 'Pellet lines / deck' not in hits
    for a,b in [('Kiln / extraction manifold','Calciner / insulated casing'),
                ('Pellet lines / transfer','Calciner / insulated casing'),
                ('Recirculation skid 0','Filter press 1'),('Recirculation skid 1','Filter press 2'),
                ('Wet tank / headers','Wet tank 0'),('Wet tank / headers','Wet tank 3')]:
        assert touches(a,b),(a,b)
    tanks=[sc.objects['Goods / ISO tank '+str(i)] for i in (1,2)]
    assert abs(tanks[0].location.y-tanks[1].location.y)<.001
    gap=tanks[1].location.x-tanks[0].location.x-sum(t.dimensions.x/2 for t in tanks)
    assert gap>0
    for tank in tanks:
        assert abs(min((tank.matrix_world@Vector(p)).z for p in tank.bound_box)-GROUND)<.001
        assert not touches('Storage / rack frames',tank.name)
    # Measure the true clear spans, including frame feet and pallet labels.
    racks=[ob for ob in sc.objects if ob.name.startswith(('Storage / rack frames','Storage / pallet beams','Storage / bin surrounds'))]
    spans=[]
    for y in SHELVES:
        points=[v.co.y for ob in racks for v in ob.data.vertices if abs(v.co.y-y)<2]
        spans.append((min(points),max(points)))
        for j in range(LEVELS):
            h=.5+j*PITCH
            assert any(abs(v.co.z-h)<.001 and abs(v.co.y-y)<1 for v in sc.objects['Storage / pallet beams'].data.vertices)
    tank_edge=max(t.location.y+t.dimensions.y/2 for t in tanks)
    aisles=(spans[0][0]-tank_edge,spans[1][0]-spans[0][1])
    assert min(aisles)>3 and len(spans)==2
    print('End gap and clear aisle widths',gap,aisles,flush=True)
    assert touches('Polisher 0','Polish / manifold') and touches('Polisher 1','Polish / manifold')
    print('Rack goods',sc['goods'],flush=True)
    surface.cache_clear()

def animate(sc):
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=241
    rotor=sc.objects['Calciner rotor']
    for f in (1,241):
        rotor.rotation_euler.y=tau*(f-1)/240
        rotor.keyframe_insert('rotation_euler',index=1,frame=f)
    for track in rotor.animation_data.action.layers[0].strips[0].channelbags:
        for fc in track.fcurves:
            for point in fc.keyframe_points:point.interpolation='LINEAR'
    for i in range(2):
        screen=sc.objects['Sizing / screen '+str(i)]
        base=screen.location.copy()
        for j in range(81):
            screen.location=base+Vector((0,.043*cos(j*pi/2),.032*sin(j*pi/2)))*(-1)**i
            screen.keyframe_insert('location',frame=1+3*j)
    sc.frame_set(1)

def build():
    PLAN.append(dict(id=KEY,grades=[[4]],plot=[40,60,40],motion='Indirect calciner and vibrating screens'))
    m=Studio(KEY,1)
    floor(m,False,drain_offsets={(17.9,-26):3.0})
    storage(m)
    from catalyst_line import process
    process(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    for k in ('petrol','rackBlue','rackOrange','ceramic','firedoor','bone','yellow'):
        mat=matcache[k]
        mat['industrial_family']=7
        bs=mat.node_tree.nodes['Principled BSDF']
        bs.inputs['Coat Weight'].default_value=.24
        bs.inputs['Roughness'].default_value=.41
    for k in ('brushed','platinum','inox'):
        bs=matcache[k].node_tree.nodes['Principled BSDF']
        bs.inputs['Metallic'].default_value=.72
        bs.inputs['Anisotropic'].default_value=.33
    # Preserve the white of the ceramic pellets under the metal shelf lips.
    bs=matcache['pallor'].node_tree.nodes['Principled BSDF']
    bs.inputs['Emission Color'].default_value=(.97,.91,.85,1)
    bs.inputs['Emission Strength'].default_value=.18
    tris+=tank_pair(m)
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
    sc['goods']=json.dumps(m.stock)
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
    samples=10 if name in ('Overview','Storage','Banks','Mounted') else 6
    sc.cycles.samples=2 if 'draft' in args else samples
    sc.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def attach(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    key='chemical' if grade==1 else 'chemical_g2'
    label='Attached-G'+str(grade)
    sc['model']=KEY+'_attached'
    sc.frame_end=241
    sc.render.fps=24
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Chemical Plant',(0,0,0))
    bay=instance(sc,MODEL,'Catalyst Preparation',(-40,-30,0))
    errs=verify(bay,core)
    print('Measured mating faces',label,errs,flush=True)
    (DEST/(label+'.json')).write_text(json.dumps(dict(flange_errors_mm=errs),indent=2)+'\n')
    camera(sc,'Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))
    sc.camera.data.clip_start=240.10
    camera(sc,'Interface',(-20,-30,1.85),(-.26,-1,.285),10,(1470,920))
    # Look through the service aisle, clipping the cargo in the foreground.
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
    elif any(k in args for k,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
    for name,*_ in VIEWS:
        if name in args:render(sc,name)
    for g in (1,2):
        if 'G'+str(g) in args or 'fit' in args or (g==1 and ('Coupling' in args or 'Mounted' in args)):attach(g)
