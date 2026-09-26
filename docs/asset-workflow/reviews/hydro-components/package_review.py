from pathlib import Path
import hashlib,json,shutil
W=Path.cwd();A=W/'docs/asset-workflow/reviews/hydro-components';D=W.parent/'review/hydro-g3-kaplan/components'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for name in ('index.html','README.md'):shutil.copy2(A/name,D/name)
sources=['data/catalog/hydro_connections.json','scripts/hydro_connections.gd','scripts/hydro_connection_visual.gd','scripts/data/building_data.gd','scripts/industrial_modules.gd','scripts/world_view.gd','tests/hydro_connections_test.gd','tests/hydro_components_capture.gd']
proof={'status':'component review; site and hydraulic integration pending','builder':'primary assistant','reviewer':'same assistant','tokens':None,'child_agents':0,'image_api_calls':0,'sources':{s:sha(W/s) for s in sources},'textures':{p.name:sha(p) for role in ('SatinSteel','CleanEnamel','ForgedIron','FineConcrete') for p in (W/'assets/materials/industrial').glob(role+'_*.png')},'base_glb':sha(W/'.asset-image/hydro-g3-kaplan/build-14/kaplan_turbine.glb'),'artifacts':{p.name:sha(p) for p in D.iterdir() if p.suffix in ('.png','.glb')},'metrics':json.loads((D/'metrics.json').read_text())}
(A/'provenance.json').write_text(json.dumps(proof,indent=2)+'\n');shutil.copy2(A/'provenance.json',D/'provenance.json');shutil.copy2(D/'metrics.json',A/'metrics.json')
for label in ('data','schema','ports'):
 p=Path('/tmp/hydro-'+label+'-test.log')
 shutil.copy2(p,A/(label+'-test.log'));shutil.copy2(p,D/(label+'-test.log'))
print(D/'index.html')
