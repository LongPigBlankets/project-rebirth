"""blender -b --factory-startup --python-exit-code 1 --python tools/blender/production_pass/build.py -- mill [grade]"""
import sys,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kit import *
args=sys.argv[sys.argv.index('--')+1:]
for key in args[0].split(','):
    builder=importlib.import_module(key)
    for g in ([int(args[1])] if len(args)>1 else range(1,1+len(next(f['grades'] for f in PLAN if f['id']==key)))):
        m=Studio(key,g);builder.build(m)
        shoot(m,builder.finish(m) if key=="industrial_farm" else m.finish(),ART/key,int(os.getenv('RENDER_PX','900')))
