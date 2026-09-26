from pathlib import Path
import sys,subprocess
W=Path.cwd();D=W.parent/'review/hydro-g2';D.mkdir(exist_ok=True);sys.path.insert(0,str(W/'tools'));from asset_job import host_job
build=sys.argv[1] if len(sys.argv)>1 else 'build-05'
with host_job('Hydro G2 geometry and comparison'):
 with (D/'sweep.log').open('w') as f:
  result=subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tests/blender_hydro_g2_geometry.py'),'--','--glb',str(W/'.asset-image/hydro-g2'/build/'hydro_turbine.glb')],stdout=f,stderr=subprocess.STDOUT)
 print('sweep',result.returncode,flush=True)
 for label,glb in [('before',W/'.asset-image/hydro-assessment/existing/hydro_turbine.glb'),('after',W/'.asset-image/hydro-g2'/build/'hydro_turbine.glb')]:
  with (D/(label+'-render.log')).open('w') as f:
   subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tools/blender/review_render.py'),'--','--project',str(W),'--glb',str(glb),'--out',str(D),'--label',label,'--views','iso,ne,top','--ortho-scale','11','--target','0,0,1.0','--res','1200x900','--finish-environment','--industry','power'],stdout=f,stderr=subprocess.STDOUT,check=True)
  print(label,flush=True)

 with (D/'water-path-render.log').open('w') as f:
  subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'docs/asset-workflow/reviews/hydro-g2/render_water_path.py'),'--','--project',str(W),'--glb',str(W/'.asset-image/hydro-g2'/build/'hydro_turbine.glb'),'--out',str(D),'--label','water-path','--views','iso','--ortho-scale','11','--target','0,0,.6','--res','1200x900','--finish-environment','--industry','power'],stdout=f,stderr=subprocess.STDOUT,check=True)
 print('water path',flush=True)

 with (D/'g1-render.log').open('w') as f:
  subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tools/blender/review_render.py'),'--','--project',str(W),'--glb',str(W/'assets/buildings/power/water_wheel.glb'),'--out',str(D),'--label','g1','--views','iso','--ortho-scale','11','--target','0,0,1.0','--res','1200x900','--finish-environment','--industry','power'],stdout=f,stderr=subprocess.STDOUT,check=True)
 print('approved G1 ladder comparison',flush=True)
