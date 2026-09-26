from pathlib import Path
import sys, subprocess
W=Path.cwd()
D=W.parent/'review/radial-power-finish';D.mkdir(exist_ok=True)
sys.path.insert(0,str(W/'tools'))
from asset_job import host_job
with host_job('Radial power material render'),(D/'render.log').open('w') as log:
 subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tools/blender/review_render.py'),'--','--project',str(W),'--glb',str(W/'.asset-image/radial-power-finish/build-01/supercritical_co2_turbine.glb'),'--out',str(D),'--label','supercritical_co2_turbine','--views','iso,ne,top','--ortho-scale','19','--target','0,0,2.3','--res','1100x825','--finish-environment','--industry','power'],stdout=log,stderr=subprocess.STDOUT,check=True)
print(D)
