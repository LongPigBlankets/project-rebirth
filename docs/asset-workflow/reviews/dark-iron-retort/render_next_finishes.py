from pathlib import Path
import sys,subprocess
R=next(p for p in Path(__file__).resolve().parents if (p/'worktree').is_dir());W=R/'worktree';D=R/'review/dark-iron-retort';sys.path.insert(0,str(W/'tools'));from asset_job import host_job
ids=['piston_chamber','shaft_corner','shaft_tee','shaft_cross','steam_engine','steam_turbine','supercritical_turbine','supercritical_co2_turbine','machine_tool_g1','copper_retort','brick_retort','alloy_retort']
for aid in ids:
 route='shafts' if aid in ids[:4] else 'retort' if aid=='copper_retort' else 'machine_tool_g1' if aid=='machine_tool_g1' else aid
 new=W/f'.asset-image/dark-iron-retort/accepted-builds/{route}/{aid}.glb'
 shaft=aid in ids[:4];retort='retort' in aid;machine=aid=='machine_tool_g1'
 scale='10' if shaft else '18' if retort else '15' if machine else '19';target='0,0,1.1' if shaft else '0,0,3.3' if retort else '0,0,2.3';industry='chemistry' if retort else 'manufacturing' if machine else 'power'
 sources=[(aid,new,'iso,ne,top')]
 if retort:sources.append(('old-'+aid,W/f'assets/buildings/retort/{aid}.glb','iso'))
 for label,glb,views in sources:
  with host_job('Iron and retort render '+label),(D/(label+'-render.log')).open('w') as f:
   subprocess.run(['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tools/blender/review_render.py'),'--','--project',str(W),'--glb',str(glb),'--out',str(D),'--label',label,'--views',views,'--ortho-scale',scale,'--target',target,'--res','1100x825','--finish-environment','--industry',industry],stdout=f,stderr=subprocess.STDOUT,check=True)
  print(label,flush=True)
