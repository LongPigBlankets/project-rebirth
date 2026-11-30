"""Install the owner-approved flat belt ladder as placeable transport prototypes."""
import hashlib,json,shutil
from pathlib import Path
import new_module_entry,dedupe_textures
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 source=ROOT.parent/'review/water-system/flat-conveyors/build-v5';manifest=read(source/'manifest.json')
 for f in ['geometry-checks.json','godot/runtime-checks.json']:assert not read(source/f)['failures']
 spec=manifest['contract'];catalog=read(ROOT/'data/catalog/buildings.json');ladders=read(ROOT/'data/catalog/ladders.json');menu=read(ROOT/'data/catalog/build_menu.json');entries=[]
 for aid,asset in manifest['assets'].items():
  grade=asset['grade'];variant=asset['variant'];v=spec['variants'][variant];f=source/(aid+'.glb');assert sha(f)==asset['artifacts'][f.name];assert not any(r['id']==aid for r in catalog),aid
  candidate={'id':aid,'name':f'Flat conveyor G{grade} · '+('Paired' if variant=='double' else 'Single'),'ladder':'flat_conveyor_'+variant,'grade':grade,'tech_level':grade+1,'industry':'manufacturing','kind':'module','footprint':v['footprint_tiles'],'height_max':1.25,'ports':[],'components':['moving_parts']+(['motor'] if grade>1 else [])+(['electrical_components'] if grade>2 else [])}
  metrics={'style':{'materials':{'frame':'Shared_Timber' if grade==1 else 'Shared_BlueShell','iron':'Shared_Iron'}},**asset['metrics']}
  row=new_module_entry.generate(ROOT,candidate,{'factory':'workshop','install_dir':'assets/conveyors/flat'},metrics,ladders)
  row['conveyor_visual']={'family':'flat','variant':variant}
  row['transport_contract']={'allowed_sizes':v['allowed_sizes'],'logical_anchors':spec['ports'],'carrying_height_m':.8,'flow_axis':[0,0,1],'throughput_multiplier':spec['grades'][grade-1]['throughput_multiplier'],'network_implemented':False,'inventory':'one shared route' if variant=='double' else 'one route'}
  row['description']=f"TL{grade+1} straight flat conveyor, {variant}. Placeable transport prototype; goods routing, rates and power are not implemented. Size: {', '.join(v['allowed_sizes'])}. Costs and research gates provisional."
  row['review_source']='docs/asset-workflow/reviews/flat-conveyors/validation.json';row['installed_review_sha256']=sha(f);entries.append((row,f))
 backup=ROOT/'.asset-image/installations/flat-conveyors-backup';backup.mkdir(parents=True,exist_ok=False)
 for name in ['buildings','ladders','build_menu']:shutil.copy2(ROOT/f'data/catalog/{name}.json',backup/(name+'.json'))
 _,canonical,_,_=dedupe_textures.survey(ROOT);artifacts=[]
 for row,f in entries:
  dest=ROOT/row['asset'].removeprefix('res://');dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists();shutil.copy2(f,dest)
  dedupe_textures.rewrite(ROOT,dest,canonical,'assets/conveyors/flat',execute=True,write_new_into='assets/conveyors/flat')
  catalog.append(row);next(r for r in menu if r['id']=='transport')['buildings'].append(row['id']);artifacts.append({'id':row['id'],'source_sha256':sha(f),'installed':str(dest.relative_to(ROOT)),'installed_sha256':sha(dest)})
 for variant in ['single','double']:
  ladders['ladders'].append({'id':'flat_conveyor_'+variant,'name':'Flat conveyor · '+variant,'role':'transport.flat','industry':'manufacturing','archetype':'conveyor','contract':{'footprint':spec['variants'][variant]['footprint_tiles'],'ports':[]},'anchor':'Fixed logical centreline anchors Z ±2m, Y 0.8m. Network integration deferred.','rungs':[{'grade':g,'building':f'flat_conveyor_g{g}_{variant}','tech_level':g+1,'type_name':variant,'status':'installed prototype'} for g in range(1,5)]})
 for name,data in [('buildings',catalog),('ladders',ladders),('build_menu',menu)]: (ROOT/f'data/catalog/{name}.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 record=ROOT/'docs/asset-workflow/installations/flat-conveyors';record.mkdir(parents=True,exist_ok=True)
 report={'authorization':'Owner: add them to the game then move on to trough conveyor','accepted_build':'build-v5','artifacts':artifacts,'scope':'Eight placeable Transport menu prototypes. Goods movement, route construction and capacity balancing remain deferred.'}
 (record/'installed.json').write_text(json.dumps(report,indent=2)+'\n');print('Installed eight flat conveyor models.')
if __name__=='__main__':main()
