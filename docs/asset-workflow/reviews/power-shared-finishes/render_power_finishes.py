from pathlib import Path
import sys,subprocess
R=next(p for p in Path(__file__).resolve().parents if (p/"worktree").is_dir());W=R/'worktree';D=R/'review/power-finish-ladders';sys.path.insert(0,str(W/'tools'));from asset_job import host_job
items=['piston_chamber','shaft_corner','shaft_tee','shaft_cross','steam_engine','steam_turbine','supercritical_turbine','sco2_turbine','supercritical_co2_turbine']
for aid in items:
 shaft=aid in items[:4];route='shafts' if shaft else aid
 new=W/f'.asset-image/power-finishes/builds/{route}-01/{aid}.glb'
 old=W/f'assets/buildings/power/{aid}.glb' if shaft else Path('/Users/crisu/Project Rebirth/.claude/worktrees/style-tokens-kit-enforcement-77f01e/.asset-image/builds/survey2')/aid/(aid+'.glb')
 for label,glb,views in [(aid,new,'iso,ne,top'),('old-'+aid,old,'iso')]:
  with host_job('Power material review '+label),(D/(label+'-render.log')).open('w') as f:
   subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tools/blender/review_render.py'),'--','--project',str(W),'--glb',str(glb),'--out',str(D),'--label',label,'--views',views,'--ortho-scale','10' if shaft else '19','--target','0,0,1.1' if shaft else '0,0,2.3','--res','1100x825','--finish-environment','--industry','power'],stdout=f,stderr=subprocess.STDOUT,check=True)
  print(label,flush=True)
