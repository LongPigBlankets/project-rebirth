"""Background Blender. Arguments after -- : build Overview Rear G1 G2 Coupling [draft] [movie]."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance
from build_polymer_recovery import verify,check_windows
from blending_line import build_bay,ANGLE,coated_surfaces
from mathutils.bvhtree import BVHTree
from functools import lru_cache

KEY='blending_formulation'
DEST=ROOT/'art_source/industrial_cores/large/chemical/blending-formulation'
MODEL=DEST/(KEY+'.blend')
VIEWS=[
 ('Overview',(0,0,13.7),(.21,-1,.49),70,(1740,1660)),
 ('Yard',(0,0,9),(.36,-1,1.13),77,(1600,1620)),
 ('Cycle',(-4,-3,5.7),(.075,-1,.79),38,(1536,960)),
 ('Granulation',(-12,0,6.45),(-.19,-1,.67),30,(1392,1380)),
 ('Rear',(0,0,11),(-.67,1,.78),80,(1360,1230)),
 ('Drive',(-1,-4,3.74),(.826,-.63,.54),34,(1536,960)),
 ('Services',(8,-10,4),(.31,-1,1.21),44,(1390,1200))]
def animate(sc,axes):
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=241
    sc['cycle']='Working · 6 rpm. Pause at current phase on idle.'
    # The tilted pan turns about local Z while the drum train uses local X.
    axes['Pan / shell']=(sc.objects['Pan / shell'].location.copy(),2)
    for name,(origin,speed) in axes.items():
        ob=sc.objects[name]
        ob.location=origin
        axis=2 if name=='Pan / shell' else 0
        if axis==2:
            ob.rotation_mode='ZXY'
            ob.rotation_euler.x=radians(34)
        else:
            ob.rotation_euler.z=ANGLE
        if not speed:continue
        ob['rpm']=6*speed
        for t in (0,240):
            ob.rotation_euler[axis]=tau*speed*t/240
            ob.keyframe_insert('rotation_euler',index=axis,frame=t+1)
        action=ob.animation_data.action
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
    sc.frame_set(1)

def check(sc):
    @lru_cache(None)
    def surface(ob):
        return BVHTree.FromPolygons([ob.matrix_world@p.co for p in ob.data.vertices],
                                     [f.vertices[:] for f in ob.data.polygons],epsilon=.00002)
    def touch(a,b):
        return bool(surface(sc.objects[a]).overlap(surface(sc.objects[b])))
    for i in range(1,4):
        assert (sc.objects[f'Feed silo {i}'].dimensions-Vector((5,5,25))).length<.001
    for i,target in enumerate(['Liquid mixer 2','Liquid mixer 3','Filter / solids receiver',
                               'Loading hall • plinth and walls','Loading hall • plinth and walls']):
        name=f'Utility {i}'
        assert touch(name,'Service flange '+str(i)),name
        for j in range(i):assert not touch(name,'Utility '+str(j)),(i,j)
        for other in ('Hood / inlet','Filling / paint and detergent','Silos / feed conveyor','Drive / reducer and motor'):
            assert not touch(name,other),(name,other)
        if i<3:assert touch(name,target),(i,target)
        else:
            hits=[ob.name for ob in sc.objects if ob.type=='MESH' and ob.name.startswith(('Loading hall','Wall','Cladding','Façade')) and touch(name,ob.name)]
            print('Hall inlet',i,hits,flush=True)
            assert hits
    for a,b in [('Silos / feed conveyor','Hood / inlet'),('Silos / feed conveyor','Silos / collector'),
                ('Filter / exhaust cyclone','Hood / inlet'),('Packing / grading and gantry','Hood / discharge')]:
        assert touch(a,b),(a,b)
    assert not touch('Silos / feed conveyor','Silos / frame')
    for a,b in [
        ('Weighing / elevator','Silos / feed conveyor'),
        ('Weighing / elevator','Weighing / distributor'),
        ('Weighing / paired bins','Weighing / distributor'),
        ('Weighing / twin chutes','Weighing / paired bins'),
        ('Pan / screens','Pan / bagging conveyor'),
        ('Pan / bagging conveyor','Packing / grading and gantry'),
        ('Premix / containment','Liquid yard / containment and access')]:
        assert touch(a,b),(a,b)
    for j in (0,1):
        name=f'Premix / metering {j}'
        for end in ('Utility 1',f'Premix / agitator {j}','Liquid yard / overhead headers'):
            assert touch(name,end),(name,end)
    assert not touch('Premix / metering 0','Premix / metering 1')
    for target in ['Utility 1','Pipe rack / cross supports']:
        assert not touch('Premix / containment',target),target
    for a,b in [('Filter / exhaust cyclone','Filter / rotary airlock'),
                ('Filter / rotary airlock','Filter / solids receiver'),
                ('Filter / cartridge bank','Filter / clean air outlet'),
                ('Hall / overhead saddles','Hall / supply 0')]:
        assert touch(a,b),(a,b)
    for i in (0,1):
        feed=f'Hall / supply {i}'
        fill=f'Filling / delivery {i}'
        assert touch(feed,f'Utility {3+i}') and touch(feed,f'Hall / buffer {i}'),feed
        tank=sc.objects[f'Hall / buffer {i}']
        for _,face in surface(sc.objects[feed]).overlap(surface(tank)):
            assert tank.data.materials[tank.data.polygons[face].material_index].name!='brass',feed
        assert not touch(feed,f'Hall / buffer {1-i}'),feed
        assert not touch(feed,f'Hall / supply {1-i}'),feed
        assert touch(f'Premix / pump {i}',f'Premix / metering {i}')
        assert touch(fill,'Filling / transfer pumps') and touch(fill,'Filling / supported rack'),fill
        assert not touch(fill,f'Filling / delivery {1-i}'),fill
        # Only the fixed stainless socket on the head may meet an outlet.
        target=sc.objects['Filling / paint and detergent']
        hits=surface(sc.objects[fill]).overlap(surface(target))
        assert hits and all(target.data.polygons[j].center.z>3.13 and
                            target.data.materials[target.data.polygons[j].material_index].name
                            in ('steel','inox') for _,j in hits),fill
        # Sweep the full conveyor, not just the tins and jugs at rest.
        corners=[(x,y,z) for z in (1.47,2.16) for x,y in
                 ((9.82,-25.02),(17.68,-25.02),(17.68,-24.30),(9.82,-24.30))]
        box=BVHTree.FromPolygons(corners,[(3,2,1,0),(4,5,6,7)]+
                                  [(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)])
        assert not surface(sc.objects[fill]).overlap(box),fill
    assert not touch('Liquid yard / product lines','Liquid yard / containment and access')
    for a,b in [('Filling / transfer pumps','Liquid yard / containment and access'),
                ('Filling / supported rack','Liquid yard / containment and access'),
                ('Pipe rack / cross supports','Filter / exhaust cyclone'),
                ('Pipe rack / cross supports','Hood / inlet'),
                ('Premix / pump 0','Yard / drainage')]:
        assert not touch(a,b),(a,b)
    rotor=sc.objects['Mixing drum']
    for f in range(1,241,20):
        sc.frame_set(f)
        surface.cache_clear()
        for fixed in ('Weighing / twin chutes','Pan / screens','Pan / scraper bridge'):
            assert not touch('Pan / shell',fixed),(f,fixed)
        for ob in sc.objects:
            if ob.type!='MESH' or ob==rotor or ob.name=='Ground' or ob.name.startswith(('Trunnion ','Drum pinion')):continue
            if touch(rotor.name,ob.name):raise AssertionError((f,ob.name))
    sc.frame_set(1)
    surface.cache_clear()
    check_windows(sc,1)

def build():
    PLAN.append(dict(id=KEY,grades=[[4]],plot=[40,60,40],motion='Geared mixing drum'))
    m=Studio(KEY,1)
    axes=build_bay(m)
    tris=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    coated_surfaces()
    sc=stage(m)
    sc['model']=KEY+'_g1'
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    sc['ports']=json.dumps(ports(KEY))
    sc['window_bays']=json.dumps(m.window_bays)
    for name,p in ports(KEY).items():
        ob=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(ob)
        ob.location=p
        ob.empty_display_size=.15
    animate(sc,axes)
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
    sc.cycles.samples=2 if 'draft' in args else 8
    sc.render.filepath=str(DEST/(name+'.png'))
    bpy.ops.render.render(write_still=True)

def movie(sc):
    """One complete 6 rpm rotation, sampled at 12 fps without repeating frame one."""
    import subprocess
    import tempfile
    sc.camera=sc.objects['Cycle']
    sc.render.resolution_x=864
    sc.render.resolution_y=540
    sc.render.resolution_percentage=100
    sc.cycles.samples=2
    sc.cycles.max_bounces=2
    sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG'
    sc.frame_end=239
    sc.frame_step=2
    with tempfile.TemporaryDirectory(prefix='blending-cycle-') as tmp:
        sc.render.filepath=str(Path(tmp)/'drive_')
        bpy.ops.render.render(animation=True)
        assert len(list(Path(tmp).glob('drive_*.png')))==120
        subprocess.run(['ffmpeg','-loglevel','error','-framerate','12','-pattern_type','glob',
                        '-i',str(Path(tmp)/'drive_*.png'),'-c:v','libx264','-pix_fmt','yuv420p',
                        '-crf','17','-movflags','+faststart','-y',str(DEST/'Drum.mp4')],check=True)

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
    bay=instance(sc,MODEL,'Blending and Formulation',(-40,-30,0))
    errs=verify(bay,core)
    print('Measured mating faces',label,errs,flush=True)
    (DEST/(label+'.json')).write_text(json.dumps(dict(flange_errors_mm=errs),indent=2)+'\n')
    camera(sc,'Coupling',(-20,-30,2.88),(0,-.001,1),10,(1480,1030))
    sc.camera.data.clip_start=240.10
    camera(sc,'Mounted',(-27,-26,10),(-.37,-1,1.36),103,(1560,1450))
    camera(sc,label,(-20,-2,10),(-.58,-1,1.28),150,(1890,1710))
    save(DEST/(label+'.blend'))
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    if 'G'+str(grade) in args:render(sc,label)
    if grade==1:
        for name in ('Coupling','Mounted'):
            if name in args:render(sc,name)

def service_views(sc):
    """Reveal connections in the review renders only. Keep the saved roof intact."""
    import bmesh
    obj=sc.objects['Filling / paint and detergent']
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>4.54],context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    def reveal(name,groups,at,direction,scale,size=(1344,870)):
        for ob in sc.objects:
            if ob.type=='MESH' and ob.get('assembly'):
                ob.hide_render=not ob.name.startswith(groups+('Paving /',))
        camera(sc,name,at,direction,scale,size)
        render(sc,name)
    reveal('Filling',('Filling /','Liquid yard / product','Liquid yard / containment'),
           (12.25,-24.57,2),(-.56,-1,.83),14.6)
    walls=sc.objects['Loading hall • plinth and walls'].data
    bm=bmesh.new()
    bm.from_mesh(walls)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                           plane_co=(0,0,2.42),plane_no=(0,0,1),clear_outer=True)
    bm.to_mesh(walls)
    bm.free()
    reveal('Buffers',('Hall / buffer','Hall / supply','Hall / overhead','Utility 3','Utility 4',
                      'Loading hall • plinth','Pipe rack /'),
           (10.62,18.93,3.42),(.16,-1,.96),19.54)
    reveal('Metering',('Premix /','Utility 1','Liquid yard / overhead','Liquid mixer 1','Liquid mixer 3','Liquid yard / containment','Pipe rack /'),
           (8.68,-9.34,3.64),(.95,-.54,.5),18.6)
    reveal('Filtration',('Filter /','Hood / inlet','Mixing drum','Utility 2','Pipe rack /','Utility 3','Utility 4','Service flange','Service hood','Utility 0','Utility 1'),
           (13.63,7.35,4.58),(.02,-1,.445),16.9,(1250,1000))

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    DEST.mkdir(parents=True,exist_ok=True)
    if 'build' in args:sc=build()
    elif 'cuts' in args or 'movie' in args or any(k in args for k,*_ in VIEWS):
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
    for name,*_ in VIEWS:
        if name in args:render(sc,name)
    if 'movie' in args:movie(sc)
    if 'cuts' in args:service_views(sc)
    for g in (1,2):
        if 'G'+str(g) in args or 'fit' in args or (g==1 and ('Coupling' in args or 'Mounted' in args)):attach(g)
