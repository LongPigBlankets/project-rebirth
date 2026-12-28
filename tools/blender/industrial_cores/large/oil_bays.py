"""Build the refinery and petrochemical layouts. Run blender -b --python oil_bays.py -- [kind ...]."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent),str(HERE.parents[1]/'production_pass')]
from metal_bay_kit import *
from oil_services import finish_materials
from metal_bays import steel,finish,coatings,stage,camera,save

from oil_coking import cracking_coking,coker_finish
from oil_steam import steam_cracker
from oil_reformer import reformer
import oil_distillation
from oil_finishing import fuel_finishing_recovery
from oil_purification import gas_treatment
from oil_synthesis import synthesis_finishing

DEST=ROOT/'art_source/industrial_cores/large/oil_bays'

LAYOUTS={f.__name__:f for f in (cracking_coking,steam_cracker,reformer,oil_distillation.distillation,fuel_finishing_recovery,gas_treatment,synthesis_finishing)}

def build(kind):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matcache.clear()
    key=kind+'_g1'
    PLAN.append(dict(id=key,grades=[[4]],plot=[40,60,40],motion='Process drives and air cooling'))
    m=Studio(key,1)
    m.name=key
    floor(m,False)
    LAYOUTS[kind](m)
    triangles=m.finish()
    steel()
    finish()
    coatings()
    finish_materials()
    if kind=="cracking_coking":coker_finish()
    if kind=="distillation":oil_distillation.finishes()
    sc=stage(m)
    sc['model']=key
    sc['footprint_m']=[40,60]
    sc['ports']=json.dumps(ports(kind))
    for name,p in ports(kind).items():
        marker=bpy.data.objects.new('Port_'+name,None)
        sc.collection.objects.link(marker)
        marker.location=p
        marker.empty_display_size=.16
    bpy.context.view_layer.update()
    points=[o.matrix_world@Vector(v) for o in sc.objects if o.get('assembly') for v in o.bound_box]
    bounds=[(round(min(v[i] for v in points),4),round(max(v[i] for v in points),4)) for i in range(3)]
    assert bounds[:2]==[(-20.,20.),(-30.,30.)] and 0<=bounds[2][0] and bounds[2][1]<=40,bounds
    print(kind,bounds,triangles,flush=True)
    if kind=='distillation':
        oil_distillation.working_preview(sc)
        camera(sc,'Heater and vacuum train',(0,0,13.2),(-.385,-1,.78),74,(1600,1600))
        camera(sc,'Distillation rear',(0,0,14),(-.65,1,.62),83,(1600,1600))
        camera(sc,'Vacuum and feed detail',(-1,-11,10.8),(.4,-1,.72),51,(1600,1280))
        camera(sc,kind,(0,0,13.4),(.29,-1,.64),70.5,(1600,1600))
    elif kind=='fuel_finishing_recovery':
        oil_distillation.working_preview(sc,burners=False)
        camera(sc,'Recovery rear',(0,0,10),(.61,1,.7),76,(1600,1600))
        camera(sc,'Recycle compressor and filters',(0,-18,4.6),(-.18,-1,.57),44,(1760,1056))
        camera(sc,'Hydrogen treatment',(2,12,12),(.43,-1,.65),54,(1600,1350))
        camera(sc,kind,(0,0,9.6),(-.15,-1,.78),63,(1728,1728))
    elif kind=='synthesis_finishing':
        oil_distillation.working_preview(sc,burners=False)
        sc.cycles.samples=10
        camera(sc,'Tank access',(-8.6,-20,5.25),(.06,-1,.82),27,(1480,1110))
        camera(sc,'Reactor glazing',(-8,7,10),(.24,-1,.27),31,(1580,1230))
        camera(sc,kind,(0,0,13.3),(.29,-1,.735),70,(1700,1700))
    elif kind=='gas_treatment':
        oil_distillation.working_preview(sc,burners=False)
        camera(sc,kind,(0,0,10),(.072,-1,.88),66,(1640,1640))
    else:
        camera(sc,kind,(0,0,13),(.33,-1,.74),81,(1460,1460))
    save(DEST/(kind+'.blend'))
    sc.render.filepath=str(DEST/(kind+'.png'))
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    DEST.mkdir(exist_ok=True,parents=True)
    for kind in sys.argv[sys.argv.index('--')+1:] or LAYOUTS:build(kind)
