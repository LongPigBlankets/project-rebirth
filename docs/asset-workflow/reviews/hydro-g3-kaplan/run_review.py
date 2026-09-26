from pathlib import Path
import subprocess,sys
W=Path.cwd();D=W.parent/'review/hydro-g3-kaplan';D.mkdir(exist_ok=True)
B=W/'.asset-image/hydro-g3-kaplan/build-13';exe='/Applications/Blender.app/Contents/MacOS/Blender'
sys.path.insert(0,str(W/'tools'));from asset_job import host_job
def blender(script,args,log):
 with (D/log).open('w') as f:subprocess.run([exe,'--background','--factory-startup','--python-exit-code','1','--python',str(script),'--',*map(str,args)],stdout=f,stderr=subprocess.STDOUT,check=True)
with host_job('Kaplan G3 geometry and renders'):
 blender(W/'tests/blender_containment_test.py',[],'containment.log');print('containment regression passed',flush=True)
 blender(W/'tests/blender_kaplan_geometry.py',['--glb',B/'kaplan_turbine.glb'],'geometry.log');print('GLB geometry passed',flush=True)
 for label,glb in [('g3',B/'kaplan_turbine.glb'),('g1',W/'assets/buildings/power/water_wheel.glb'),('g2',W/'.asset-image/hydro-g2/build-05/hydro_turbine.glb')]:
  blender(W/'tools/blender/review_render.py',['--project',W,'--glb',glb,'--out',D,'--label',label,'--views','iso,ne,top' if label=='g3' else 'iso','--ortho-scale','12','--target','0,0,1.3','--res','1200x900','--finish-environment','--industry','power'],label+'-render.log');print(label+' rendered',flush=True)
with (D/'preview.log').open('w') as f:
 result=subprocess.run([str(W/'tools/asset-preview'),'kaplan_turbine','--staging',str(B),'--output',str(W/'.asset-image/hydro-g3-kaplan/preview-13'),'--tests','candidate_asset_test,asset_contract_test,port_heights_test,kaplan_motion_test,legibility_test','--keep-project','--execute'],stdout=f,stderr=subprocess.STDOUT)
print('game preview exit',result.returncode,flush=True)
sys.exit(result.returncode)
