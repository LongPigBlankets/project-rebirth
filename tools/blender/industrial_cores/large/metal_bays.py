"""blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/metal_bays.py -- smelting | steelmaking | wet_refining | electrolysis | attached"""
from pathlib import Path
import sys,importlib
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1]/'production_pass')]
from metal_bay_kit import *
from metal_bay_finish import coatings
from build import steel,studio
from turbine_block import view,save
from polymer_finish import finish
from metals_thermal import bath_material

def stage(m):
    sc=bpy.context.scene
    studio(m,sc,OUT,False,setup_only=True)
    sc.cycles.samples=6
    sc.cycles.transparent_max_bounces=8
    sc.cycles.max_bounces=5
    sc.unit_settings.system='METRIC'
    sc['tech_level']=4
    sc['grade']=1
    return sc

def render(sc,names):
    for name in names:
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y=sc.camera['size']
        sc.render.filepath=str(OUT/(name+'.png'))
        bpy.ops.render.render(write_still=True)

def make(name):
    part=importlib.import_module('metal_bay_'+name)
    grade=2 if name.endswith('_g2') else 1
    name=name.removesuffix('_g2')
    key=f'{name}_g{grade}'
    tech=grade+3
    height=45 if grade==1 and name in ('smelting','steelmaking') else 40
    PLAN.append(dict(id=key,grades=[[tech]],plot=[40,60,height],motion=part.MOTION))
    m=Studio(key,1)
    m.name=key
    bath_material()
    floor(m,name=='steelmaking')
    station(m,name=='steelmaking')
    part.build(m)
    if name in ('smelting','steelmaking'):
        import metal_routes
        metal_routes.build(m,grade,name=='steelmaking')
    tris=m.finish()
    steel()
    finish()
    if hasattr(part,'finish'):part.finish()
    coatings()
    sc=stage(m)
    sc["grade"]=grade
    sc["tech_level"]=tech
    if name=='steelmaking':cut_ground(sc,0,0,1)
    sc['footprint_m']=[40,60]
    sc['model']=key
    sc['motion']=part.MOTION
    sc['bay']=SLOTS[name]
    sc['ports']=json.dumps(ports(name))
    for label,p in ports(name).items():
        ob=bpy.data.objects.new('Port_'+label,None)
        sc.collection.objects.link(ob)
        ob.location=p
        ob.empty_display_size=.19
    bpy.context.view_layer.update()
    pieces=[o for o in sc.objects if o.get('assembly')]
    points=[o.matrix_world@Vector(v) for o in pieces for v in o.bound_box]
    bounds=[(round(min(v[i] for v in points),4),round(max(v[i] for v in points),4)) for i in range(3)]
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and bounds[2][1]<=height,bounds
    data=dict(grade=grade,TL=tech,parts=len(pieces),triangles=tris,ports=ports(name),bounds=bounds)
    if hasattr(part,'check'): data['geometry']=part.check(sc)
    if name in ('smelting','steelmaking'):
        data['flow']=metal_routes.audit(m,sc)
        assert (grade==1 and bounds[2][1]==45.) or (grade==2 and data['geometry']['arc_height_m']==15.)
    (OUT/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    print('Verified',name,data,flush=True)
    for label,center,direction,size in part.DETAIL:
        camera(sc,label,center,direction,size,(1600,1060))
    direction=Vector(part.ANGLE).normalized()
    q=(-direction).to_track_quat('-Z','Y')
    axes=list(zip(*(q.inverted()@p for p in points)))
    center=q@Vector([(max(a)+min(a))/2 for a in axes])
    camera(sc,name,center,direction,max(max(a)-min(a) for a in axes[:2])*1.045,(1560,1560))
    save(OUT/(name+'.blend'))
    if 'source-only' in sys.argv:return
    if 'flow' in sys.argv:
        render(sc,[name])
        return
    render(sc,[name]+[x[0] for x in part.DETAIL])

def camera(sc,label,target,direction,scale,size):
    view(sc,label,target,direction,scale,size)
    sc.camera['size']=size

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    base=OUT
    for arg in args:
        if arg in ("source-only","layout-only","delivery-only","review","flow","north"):continue
        OUT=base.with_name("attachments-g2") if arg.endswith("_g2") else base
        OUT.mkdir(exist_ok=True,parents=True)
        if arg=="mounted_steelmaking_g2":
            from metal_bay_steelmaking_g2 import mounted
            mounted(OUT,stage,camera,save,render)
        elif arg in ('attached','attached_g1','attached_g2'):
            import metal_bay_site
            OUT=base
            grades=(1,2) if arg=='attached' else (int(arg[-1]),)
            metal_bay_site.build(stage,camera,save,render,grades)
        else:make(arg)
