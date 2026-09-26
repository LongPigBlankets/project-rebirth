"""Run from the worktree; stage Blender comparison without changing game assets."""
from pathlib import Path
import sys,subprocess
W=Path.cwd();D=W.parent/'review/water-wheel-g1';D.mkdir(exist_ok=True)
sys.path.insert(0,str(W/'tools'));from asset_job import host_job
for label,glb in [('before',W/'assets/buildings/power/water_wheel.glb'),('after',W/'.asset-image/water-wheel-g1/build-05/water_wheel.glb')]:
 with host_job('Wheel comparison '+label),(D/(label+'-render.log')).open('w') as f:
  subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tools/blender/review_render.py'),'--','--project',str(W),'--glb',str(glb),'--out',str(D),'--label',label,'--views','iso,ne,top','--ortho-scale','14','--target','0,0,1.2','--res','1200x900','--finish-environment','--industry','power'],stdout=f,stderr=subprocess.STDOUT,check=True)
 print(label,flush=True)
