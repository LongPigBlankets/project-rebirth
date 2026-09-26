"""Run from the worktree; review frozen existing hydro assets and corrected sCO2."""
from pathlib import Path
import sys,subprocess,shutil,json,hashlib,struct
W=Path.cwd();R=W.parent;D=R/'review/hydro-assessment';D.mkdir(exist_ok=True)
S=Path('/Users/crisu/Project Rebirth/.claude/worktrees/style-tokens-kit-enforcement-77f01e/.asset-image/builds/survey2')
B=W/'.asset-image/hydro-assessment/existing';B.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(W/'tools'));from asset_job import host_job
sources={}
for aid in ['water_wheel','hydro_turbine','hsw_turbine','dam_4x2']:
 source=W/'assets/buildings/power/water_wheel.glb' if aid=='water_wheel' else S/aid/(aid+'.glb')
 target=B/(aid+'.glb');shutil.copy2(source,target)
 sources[aid]={'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
 # The installed wheel references sibling textures; preserve those dependencies.
 data=source.read_bytes();gltf=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
 for image in gltf.get('images',[]):
  uri=image.get('uri')
  if not uri or uri.startswith('data:'):continue
  original=(source.parent/uri).resolve();dest=(target.parent/uri).resolve()
  assert dest.is_relative_to(B.parent.resolve())
  dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(original,dest)
  sources[aid].setdefault('textures',{})[uri]=hashlib.sha256(original.read_bytes()).hexdigest()
 metrics=W/'art_source/power/water_wheel_metrics.json' if aid=='water_wheel' else S/aid/(aid+'_metrics.json')
 shutil.copy2(metrics,B/metrics.name)
 if aid!='water_wheel':shutil.copy2(S/aid/(aid+'_engineering.json'),B/(aid+'_engineering.json'))
(D/'input-artifacts.json').write_text(json.dumps(sources,indent=2)+'\n')
jobs=[(aid,B/(aid+'.glb'),D,'iso,ne,top','16','0,0,1.5',False) for aid in sources]
C=R/'review/radial-curves';C.mkdir(exist_ok=True)
radial=W/'.asset-image/radial-curves/build-01/supercritical_co2_turbine.glb'
jobs=[('supercritical_co2_turbine',radial,C,'iso,ne,top','19','0,0,2.3',True),('gearbox',radial,C,'ne','7','2.25,0.4,1.1',True)]+jobs
for label,glb,out,views,scale,target,finish in jobs:
 if len(sys.argv)>1 and label not in sys.argv[1:]:continue
 cmd=['/Applications/Blender.app/Contents/MacOS/Blender','--background','--factory-startup','--python-exit-code','1','--python',str(W/'tools/blender/review_render.py'),'--','--project',str(W),'--glb',str(glb),'--out',str(out),'--label',label,'--views',views,'--ortho-scale',scale,'--target',target,'--res','1100x825','--industry','power']
 # Identical reflection lighting for both generations; no material replacement.
 cmd+=['--finish-environment']
 with host_job('Review render '+label),(out/(label+'-render.log')).open('w') as log:
  subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
 print(label,flush=True)
