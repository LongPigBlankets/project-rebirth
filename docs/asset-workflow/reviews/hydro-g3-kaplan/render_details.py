from pathlib import Path
import subprocess,sys
W=Path.cwd();D=W.parent/'review/hydro-g3-kaplan';A=W/'docs/asset-workflow/reviews/hydro-g3-kaplan';B=W/'.asset-image/hydro-g3-kaplan/build-14'
sys.path.insert(0,str(W/'tools'));from asset_job import host_job
exe='/Applications/Blender.app/Contents/MacOS/Blender'
def run(script,args,log):
 with (D/log).open('w') as f:subprocess.run([exe,'--background','--factory-startup','--python-exit-code','1','--python',str(script),'--',*map(str,args)],stdout=f,stderr=subprocess.STDOUT,check=True)
with host_job('Kaplan front rotor and water-path review'):
 run(A/'make_cutaway.py',['--project',W],'cutaway-build.log')
 run(W/'tools/blender/review_render.py',['--project',W,'--glb',D/'kaplan-cutaway.glb','--out',D,'--label','cutaway','--views','iso','--ortho-scale','10','--target','0,0,1.3','--res','1200x900','--finish-environment','--industry','power'],'cutaway-render.log')
 run(A/'render_cutaway.py',['--project',W,'--glb',B/'kaplan_turbine.glb','--out',D,'--label','normal','--views','none','--ortho-scale','12','--target','0,0,1.3','--res','1200x900','--finish-environment','--industry','power'],'rotor-render.log')
print('Water path and actual normal-model rotor sequence rendered',flush=True)
