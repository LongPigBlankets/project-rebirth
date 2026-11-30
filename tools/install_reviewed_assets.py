#!/usr/bin/env python3
"""Install an exact-hash, owner-authorized review selection without discarding a dirty tree.
Keeps a pre-install backup, copies accepted geometry, externalises identical texture pixels,
and preserves existing gameplay fields. New machinery uses the existing prototype policy.
"""
import argparse,copy,hashlib,json,shutil,sys
from pathlib import Path
import new_module_entry,asset_contract,dedupe_textures
ROOT=Path(__file__).resolve().parents[1];DOC=ROOT/'docs/asset-workflow/installations/2026-10-approved'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');a=ap.parse_args()
 selection=read(DOC/'selection.json');catalog=read(ROOT/'data/catalog/buildings.json');existing={x['id']:x for x in catalog};tokens=read(ROOT/'data/catalog/style_tokens.json');candidates={}
 for f in (ROOT/'tools/candidates').glob('*.json'):
  d=read(f)
  for c in d.get('candidates',[]):candidates[c['id']]=copy.deepcopy(c)
 aliases={'carbon_grinder':'carbon_feeder','cooling_spray':'cooling','rudimentary_workshop':'workshop','workshop':'advanced_workshop','copper_retort':'retort'}
 prepared=[]
 for item in selection['assets']:
  aid=item['id'];source=ROOT/item['source'];assert sha(source)==item['source_sha256'],aid
  review=ROOT/item['review'];scoped=review.parent/'scoped-contract.json';spec={}
  if review.parent.name=='contactor-guardrails':scoped=ROOT/'docs/asset-workflow/reviews'/aid.replace('_','-')/'scoped-contract.json'
  if scoped.exists():
   s=read(scoped);spec=copy.deepcopy(s.get('contract',s))
   described=spec.get('id',spec.get('asset_id',spec.get('asset','')))
   if described and described!=aid and not aid.startswith('process_column_'):spec={}
  gid=aliases.get(aid,aid);aux=False
  if aid.startswith('process_column_'):
   if '_g' in aid:
    host=aid.split('_filled')[0].split('_empty')[0].split('_bottom_only')[0].split('_top_only')[0].split('_section')[0]
    if aid.endswith('_filled'):gid=host
    elif aid.endswith('_section'):
     aux=True;spec=read(review.parent/'section-contract.json');spec['id']=aid
    else:aux=True
   else:aux=True
  if aid in candidates:spec={**candidates[aid],**spec}
  # Some material study briefs wrap budget/notes rather than a full contract.
  if not spec.get('footprint'):
   if spec.get('footprint_metres'):spec['footprint']=[int(v/2) for v in spec['footprint_metres']]
   elif gid in existing:spec['footprint']=existing[gid]['footprint']
  if aid=='casting_mould':spec={**existing[gid],**spec}
  if aid in ['modern_workshop','advanced_workshop_g4']:spec['kind']='building';spec['industry']='manufacturing';spec['ladder']='workshop'
  if aid in ['rudimentary_workshop','workshop']:spec['kind']='building';spec['industry']='manufacturing';spec['ladder']='workshop'
  spec['id']=gid;spec.setdefault('industry',existing.get(gid,{}).get('industry','chemistry'));spec.setdefault('tech_level',existing.get(gid,{}).get('tech_level',3));spec.setdefault('grade',existing.get(gid,{}).get('grade',1));spec.setdefault('kind','module');spec.setdefault('ports',existing.get(gid,{}).get('ports',[]));spec.setdefault('height_max',8)
  dest='assets/buildings/reviewed/'+aid+'.glb'
  if aux:
   prepared.append(dict(item,game_id=None,destination=dest,spec=spec,auxiliary=True));continue
  assert spec.get('footprint'),(aid,'missing footprint')
  problems=asset_contract.port_problems(spec,tokens);assert not problems,(aid,problems)
  if gid in existing:entry=copy.deepcopy(existing[gid])
  else:entry=new_module_entry.generate(ROOT,spec,{'factory':'workshop','install_dir':'assets/buildings/reviewed'},{},read(ROOT/'data/catalog/ladders.json'))
  # Preserve existing recipe simulation and workforce. New higher workshops inherit existing crafts.
  if gid in ['modern_workshop','advanced_workshop_g4']:
   base=existing['advanced_workshop'];entry.update(inherits='advanced_workshop',allowed_recipes=base.get('allowed_recipes',[]),worker_slots=base.get('worker_slots',4),prototype=False)
  for field in ['industry','grade','tech_level','footprint','ports','port_areas','kind','mount','sockets','compatible_hosts','supported_tech_levels','motion','animation','spray_groups','moving_groups','column']:
   if field in spec:entry[field]=copy.deepcopy(spec[field])
  # Named groups stay geometry metadata unless an explicit animation driver is supplied.
  if spec.get('ladder'):entry['ladder']=spec['ladder']
  hosts=read(ROOT/'data/catalog/workshop_attachment_contracts.json')['hosts']
  if gid in hosts:entry['sockets']=copy.deepcopy(hosts[gid]['sockets'])
  entry['asset']='res://'+dest;entry['hit_height']=float(spec['height_max'])+.1
  entry['factory']='workshop'
  if gid in ['carbon_feeder','casting_mould','cooling','process_chamber']:entry['factory']='steel'
  elif gid in ['retort','brick_retort','alloy_retort','condenser','coolant_valve']:entry['factory']='retort'
  elif gid in ['piston_chamber','shaft_corner','shaft_tee','shaft_cross','water_wheel','hydro_turbine','kaplan_turbine','electric_turbine','steam_engine','steam_turbine','supercritical_turbine','supercritical_co2_turbine'] or gid.startswith(('burner_','process_chamber_','generator_')) or gid in ['injection_lance','electric_injection_lance']:entry['factory']='power'
  entry['placeable']=spec['kind'] not in ['attachment','slot_section'];entry['review_source']=str(review.relative_to(ROOT));entry['installed_review_sha256']=item['source_sha256']
  if gid=='liquid_filter_g4':entry['upgrade_connection_warning']='Retires cake_out; migrate filtrate_out to filtrate_area__filtrate_out and connect new brine outlet before replacing a connected G3.'
  for ladder in read(ROOT/'data/catalog/ladders.json')['ladders']:
   for rung in ladder['rungs']:
    if rung['building']==gid:entry.update(ladder=ladder['id'],grade=rung['grade'],tech_level=rung['tech_level'])
  if gid not in existing or gid in ['modern_workshop','advanced_workshop_g4']:entry['name']=spec.get('name',entry['name'])
  prepared.append(dict(item,game_id=gid,destination=dest,spec=spec,entry=entry,auxiliary=False))
 report={'authorization':selection['authorization'],'assets':prepared,'missing_historical_sources':['gas_storage_g1','gas_storage_g2','gas_storage_g3','particulate_filter_g1','particulate_filter_g2','particulate_filter_g3','particulate_filter_g4'],'scope':'Accepted available artifacts installed. Existing functioning recipes preserved; new modules remain labelled prototypes. No working-animation claim inferred from named groups.'}
 (DOC/'plan.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Prepared',len(prepared),'artifacts;',sum(not x['auxiliary'] for x in prepared),'catalog models')
 if not a.execute:return
 backup=ROOT/'.asset-image/installations/2026-10-approved-backup';backup.mkdir(parents=True,exist_ok=True)
 for n in ['data/catalog/buildings.json','data/catalog/ladders.json']:
  b=backup/n
  if not b.exists():b.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/n,b)
 _groups,canonical,_keep,_glbs=dedupe_textures.survey(ROOT)
 for item in prepared:
  target=ROOT/item['destination'];target.parent.mkdir(parents=True,exist_ok=True)
  old=backup/item['destination']
  if target.exists() and not old.exists():old.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(target,old)
  shutil.copy2(ROOT/item['source'],target)
  before,after,created=dedupe_textures.rewrite(ROOT,target,canonical,'assets/buildings/reviewed',execute=True,write_new_into='assets/buildings/reviewed')
  item['installed_sha256']=sha(target);item['bytes_before']=before;item['bytes_after']=after;item['new_textures']=[str(x) for x in created]
  if not item['auxiliary']:existing[item['game_id']]=item['entry']
 (ROOT/'data/catalog/buildings.json').write_text(json.dumps(list(existing.values()),indent=2,ensure_ascii=False)+'\n')
 (DOC/'installed.json').write_text(json.dumps(report,indent=2)+'\n');print('Installed',len(prepared),'artifacts. Backup:',backup)
if __name__=='__main__':main()
