#!/usr/bin/env python3
"""Install the two owner-approved transformer models; preserve unrelated catalog rows."""
import argparse,hashlib,json,shutil
from pathlib import Path
import new_module_entry,dedupe_textures
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def main():
    p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');a=p.parse_args()
    docs=ROOT/'docs/asset-workflow/reviews/transformers';proof=read(docs/'validation.json')
    source=ROOT.parent/'review/water-system/transformers'/proof['build']
    assert proof['build']=='build-v4' and not proof['geometry']['failures'] and not proof['runtime']['failures']
    spec=read(docs/'scoped-contract.json');catalog=read(ROOT/'data/catalog/buildings.json');ladders=read(ROOT/'data/catalog/ladders.json')
    entries=[]
    for g in spec['grades']:
        aid=g['id'];f=source/(aid+'.glb');expected=proof['artifact_manifest']['grades'][str(g['grade'])]['artifacts'][f.name]
        assert sha(f)==expected
        assert not any(r['id']==aid for r in catalog),'Already installed: '+aid
        candidate={'id':aid,'name':f'Transformer G{g["grade"]} · {g["input_kv"]}–{g["output_kv"]} kV','ladder':'transformer','grade':g['grade'],'tech_level':g['technology_level'],'industry':'power','kind':'module','footprint':[4,4],'height_max':g['height_limit_m'],'ports':[],'components':['vessel','conductive_alloy','electrical_components']+(['motor'] if g['grade']==2 else [])}
        metrics={'style':{'materials':{'base':'Shared_Concrete','tank':'Shared_Iron','copper':'Shared_Copper'}},**proof['artifact_manifest']['grades'][str(g['grade'])]['metrics']}
        entry=new_module_entry.generate(ROOT,candidate,{'factory':'power','install_dir':'assets/buildings/reviewed'},metrics,ladders)
        entry['color']='731712';entry['description']=f'{g["input_kv"]}→{g["output_kv"]} kV transformer, TL{g["technology_level"]}, 8×8 m. Placeable electrical infrastructure prototype. Voltage conversion and the 1 km route limit await the electrical network system. Construction costs and research gates are provisional.'
        entry['electrical_contract']={'input_kv':g['input_kv'],'output_kv':g['output_kv'],'route_limit_m':1000,'network_implemented':False,'logical_anchors':spec['interfaces'],'upgrade_rule':spec['operating_contract']['voltage_upgrade_rule']}
        entry['review_source']='docs/asset-workflow/reviews/transformers/validation.json';entry['installed_review_sha256']=expected
        entries.append((entry,f,expected))
    print('Verified approved transformer G1/TL4 and G2/TL5; install as placeable prototypes.')
    if not a.execute:return
    record=ROOT/'docs/asset-workflow/installations/transformers';record.mkdir(parents=True,exist_ok=True)
    backup=ROOT/'.asset-image/installations/transformers-backup';backup.mkdir(parents=True,exist_ok=True)
    for name in ['buildings','ladders']:
        target=backup/(name+'.json');assert not target.exists(),'Existing backup; inspect before repeating installation'
        shutil.copy2(ROOT/f'data/catalog/{name}.json',target)
    _,canonical,_,_=dedupe_textures.survey(ROOT);installed=[]
    for entry,f,expected in entries:
        dest=ROOT/entry['asset'].removeprefix('res://');assert not dest.exists(),dest
        shutil.copy2(f,dest);dedupe_textures.rewrite(ROOT,dest,canonical,'assets/buildings/reviewed',execute=True,write_new_into='assets/buildings/reviewed')
        catalog.append(entry);installed.append({'id':entry['id'],'source':str(f),'source_sha256':expected,'installed':str(dest.relative_to(ROOT)),'installed_sha256':sha(dest)})
    ladders['ladders'].append({'id':'transformer','name':'Transformer','role':'power.voltage_conversion','industry':'power','archetype':'transformer','contract':{'footprint':[4,4],'ports':[]},'anchor':'Fixed west/east logical electrical anchors; future voltage network, not ordinary tile-centred goods ports.','rungs':[{'grade':g['grade'],'building':g['id'],'tech_level':g['technology_level'],'type_name':f'{g["input_kv"]}–{g["output_kv"]} kV','status':'installed prototype'} for g in spec['grades']]})
    for name,data in [('buildings',catalog),('ladders',ladders)]:
        (ROOT/f'data/catalog/{name}.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    report={'authorization':'Owner: Ok good, add them in game, then add ruined variations.','accepted_build':'build-v4','artifacts':installed,'scope':'Placeable power-factory models; electricity route simulation remains deferred. Ruins are separate appearance variants, not new grades.'}
    (record/'installed.json').write_text(json.dumps(report,indent=2)+'\n')
    (docs/'approval.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Installed both approved models; preserved catalog backup:',backup)
if __name__=='__main__':main()
