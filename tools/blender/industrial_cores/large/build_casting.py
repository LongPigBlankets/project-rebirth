"""blender -b -t 5 --python-exit-code 1 --python tools/blender/industrial_cores/large/build_casting.py"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from metal_bays import *
import metals_casting

for grade in (1,2):
    key='casting_g%d'%grade
    PLAN.append(dict(id=key,grades=[[3 if grade==1 else 5]],plot=[40,120,40],motion='Casting'))
    m=Studio(key,1)
    m.name=key
    bath_material()
    metals_casting.wing(m,grade)
    n=m.finish()
    steel()
    finish()
    sc=stage(m)
    sc['model']=key
    sc['grade']=grade
    sc['tech_level']=3 if grade==1 else 5
    camera(sc,key,(8,-5,5),(1,-.37,.93),67,(1400,1050))
    print(key,n,flush=True)
    save(OUT/(key+'.blend'))
