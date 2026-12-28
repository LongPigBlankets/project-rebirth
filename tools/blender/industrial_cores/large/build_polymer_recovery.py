"""blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_polymer_recovery.py -- build [review] [attached]"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from oil_bays import *
from oil_synthesis_site import instance,ring
from verify import check_windows
from polymer_recovery import build_bay
from polymer_stock import fill_racks,verify_stock

DEST=ROOT/'art_source/industrial_cores/large/polymer/recovery'
KEY='solvent_recovery'
args=sys.argv[sys.argv.index('--')+1:] if __name__=='__main__' else []
G2='g2' in args
if G2:
    import polymer_recovery_g2 as g2
    build_bay=g2.build_bay
    DEST=DEST.with_name('recovery-g2')
MODEL=DEST/(KEY+('_g2' if G2 else '')+'.blend')
VIEWS=[
    ('Stock',(-.1,20,2.9),(0,1,.34),12,(1600,1100)),
    ('Plastics',(-3.25,13.6,5.68),(.52,-1,.68),5.55,(1450,950)),
    ('Yard',(-.1,20,3.3),(.31,1,1.23),24,(1500,1440)),
    ('Reverse',(0,0,7),(-1,.58,.71),80,(1420,1050)),
    ('Pumps',(11.6,-2,3.4),(1,-.32,.74),30,(1400,1000)),
    ('Overview',(0,0,8),(1,-.48,.69),77,(1920,1460))]


if G2:
    VIEWS=VIEWS[:-1]+[
        ('Overview',(0,0,12.2),(1,-.59,.495),79,(1960,1510)),
        ('Cooling',(-8,5.5,9),(1,-.033,.29),45,(1650,1030)),
        ('Hall',(12,19.8,9),(1,-.49,.45),32,(1500,1200))]


def render(sc,name,draft=False):
    sc.camera=sc.objects[name]
    sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
    sc.render.resolution_percentage=57 if draft else 100
    sc.cycles.samples=3 if draft else 8

    sc.render.filepath=str(DEST/(name+'.png'))
    # Isolate the two cooling tiers for a section view, avoiding clipped receivers.
    hidden=[]
    if name=='Cooling':
        keep=('Cool','Gallery','Air cooler','Distribution','Fin pack','Condenser','Drop ',
              'Water cooler','Liquid return','Vapour line','Riser supports','Recovery column 0')
        for obj in sc.objects:
            if obj.get('assembly') and not obj.name.startswith(keep) and not obj.hide_render:
                obj.hide_render=True
                hidden.append(obj)
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        for obj in hidden:obj.hide_render=False


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    PLAN.append(dict(id=KEY,grades=[[4],[6]],plot=[40,60,40],motion='Condenser fans and pump shafts'))
    m=Studio(KEY,2 if G2 else 1)
    build_bay(m)
    triangles=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    for k,mat in matcache.items():
        base=k.split(':')[0]
        if base in ('navy','hatAmber','hatIvory','capBlue','bottleAqua','liner','resinMilk','resinHoney'):
            bs=mat.node_tree.nodes['Principled BSDF']
            bs.inputs['Roughness'].default_value=.46 if base=='navy' else .31
            bs.inputs['Metallic'].default_value=.26 if base=='navy' else 0
    if G2:g2.finishes()
    fill_racks(bpy.context.scene)
    sc=stage(m)
    print(verify_stock(sc.objects),flush=True)
    sc['model']=KEY+('_g2' if G2 else '_g1')
    if G2:
        sc['tech_level']=6
        sc['grade']=2
    sc['footprint_m']=[40,60]
    sc['ports']=json.dumps(ports(KEY))
    sc['window_bays']=json.dumps(m.window_bays)
    sc['triangles']=triangles
    for name,p in ports(KEY).items():
        marker=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(marker)
        marker.location=p
        marker.empty_display_size=.16
    bpy.context.view_layer.update()
    pts=[o.matrix_world@Vector(v) for o in sc.objects if o.get('assembly') for v in o.bound_box]
    bounds=[(round(min(v[i] for v in pts),4),round(max(v[i] for v in pts),4)) for i in range(3)]
    print('Bounds',bounds,'triangles',triangles,flush=True)
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40,bounds
    sc['bounds']=json.dumps(bounds)
    oil_distillation.working_preview(sc,burners=False)
    for args in VIEWS:camera(sc,*args)
    # Look in through the open north end of the aisle.
    eye=sc.objects['Stock']
    eye.data.type='PERSP'
    eye.data.lens=25
    eye.location=(-.1,35.8,5.72)
    eye.rotation_euler=(Vector((-.1,20,1.56))-eye.location).to_track_quat('-Z','Y').to_euler()
    sc.objects['Plastics'].data.clip_start=236.9
    if G2:
        check_windows(sc,2)
        g2.check(sc)
    save(MODEL)


def verify(bay,core):
    report={}
    for side in SIDES:
        for y in (-30,30):
            name=('west' if side<0 else 'east')+('_south' if y<0 else '_north')
            pose=Matrix.Translation((side*40,y,0))@Matrix.Diagonal((-side,1,1,1))
            errors=[]
            for i in range(5):
                p=Vector((side*20,y+(i-2)*1.057,1.52))
                assert (pose@bay['Port_service_'+str(i)].location-p).length<.0001
                core_ring=ring(core['Transfer station / '+name],Matrix.Identity(4),p,.296,24,side)
                flange=ring(bay['Service flange '+str(i)],pose,p,.296,24,1)
                err=max(min((b-a).length for a in core_ring) for b in flange)
                assert err<.0001,(name,i,err)
                errors.append(round(err*1000,6))
            report[name]=errors
    return report


def attached(grade):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    sc=stage(None)
    sc['model']=KEY+'_attached'
    key='polymer' if grade==1 else 'polymer_g2'
    label='Attached-G'+str(grade)
    core=instance(sc,DEST.parents[1]/key/(key+'.blend'),'Polymer Works',(0,0,0))
    bay=instance(sc,MODEL,'Solvent Recovery',(-40,-30,0))
    fits=verify(bay,core)
    glass=bay['Window glass']
    mix=next(n for n in glass.data.materials[0].node_tree.nodes if n.type=='MIX_SHADER')
    assert mix.inputs[1].links[0].from_node.type=='BSDF_TRANSPARENT' and mix.inputs[0].default_value<.1
    rotors=[ob for ob in bay if ob.name.startswith('Air cooler rotor')]
    assert len(rotors)==(10 if G2 else 8) and all(ob.animation_data for ob in rotors)
    pumps=[ob for ob in bay if ob.name.startswith('Pump coupling')]
    assert len(pumps)==4 and all(ob.animation_data for ob in pumps)
    data=dict(store=verify_stock(bay),flange_errors_mm=fits,
              animated_fans=len(rotors),glass_opacity_per_face=round(mix.inputs[0].default_value,3))
    if G2:data['animated_pump_couplings']=len(pumps)
    (DEST/(label+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print('Verified',label,data,flush=True)
    camera(sc,'Seam',(-20,-30,1.52),(0,-.001,1),11,(1300,920))
    sc.camera.data.clip_start=239.1
    camera(sc,label,(-17,-4,13),(-.53,-1,1.13),153,(1900,1770))
    if G2:camera(sc,'Mounted',(-29,-29,14),(-.46,-1,.91),104,(1920,1460))
    save(DEST/(label+'.blend'))
    assert all(lib.filepath.startswith('//') and not lib.is_missing for lib in bpy.data.libraries)
    render(sc,label,'draft' in args)
    if G2:render(sc,'Mounted','draft' in args)
    if grade==1 or G2:render(sc,'Seam','draft' in args)


if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    if 'build' in args:build()
    views=[v[0] for v in VIEWS if v[0] in args]
    if views or 'review' in args or 'draft' in args and 'attached' not in args:
        bpy.ops.wm.open_mainfile(filepath=str(MODEL))
        sc=bpy.context.scene
        check_windows(sc,2 if G2 else 1)
        for name in views or [v[0] for v in VIEWS]:
            render(sc,name,'draft' in args)
    if 'attached' in args:
        for grade in ((2,) if G2 else (1,2)):attached(grade)
