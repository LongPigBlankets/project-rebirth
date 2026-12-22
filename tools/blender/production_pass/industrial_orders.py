"""Author the two farm schedules from the live garden rates and treatment choices."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'data/catalog'
CROPS={'grains':'grains','corn':'grains','rice':'rice','cotton':'fibre_crops','sugarcane':'sugarcane',
       'vegetables':'vegetables','fruit':'fruit','legumes':'legumes','starches':'starch_roots','sugar_beets':'sugar_beets'}
SIZES=[(72,40),(78,48)]
DEFAULTS={'vegetables','fruit','starch_roots'}
def generate():
    orders=json.loads((DATA/'production.json').read_text())['recipes']
    base=json.loads((DATA/'recipes.json').read_text())
    buildings=[];recipes=[]
    for grade,(width,depth) in enumerate(SIZES,1):
        name=f'industrial_farm_g{grade}'
        allowed=[]
        for crop,product in CROPS.items():
            fresh=product in DEFAULTS
            if fresh:
                sources=[next(r for r in base if r['id']=='grow_'+product+'_g2')]
            else:
                sources=[r for r in orders if r['product_family']==product and 'garden_g2' in r['hosts']]
                assert len(sources)==4
            for r in sources:
                label=r.get('production',{}).get('label','Base harvest')
                if grade==1 and label=='Advanced dressing':continue
                rid=name+'_'+crop+'_'+label.split()[0].lower()
                allowed.append(rid)
                # A standard reference plot is 6 x 6 m. Scale every input and waste
                # by planted area. Apply the productivity premium only to the harvest.
                plots=width*depth//36
                assert plots*36==width*depth
                outputs=[]
                for line in r['produces']:
                    qty=line['qty']*plots*(1.25 if line['good']==product else 1)
                    assert qty==int(qty)
                    outputs.append(dict(line,qty=int(qty)))
                title={'sugarcane':'Sugar Cane'}.get(crop,crop.replace('_',' ').title())
                recipes.append(dict(id=rid,name=title+' · '+label,building_type=name,product_family=product,
                    duration=r['duration'],duration_ticks=r['duration']//60,
                    consumes=[dict(t,qty=t['qty']*plots) for t in r['consumes']],produces=outputs,
                    production=dict(group='Farming and gathering',station='Field',label=label,crop=crop,
                                    detail=f'{width} × {depth} m planted. Collect the harvest under the yard cranes.'),
                    requires=[dict(capability='horticulture',min_level=grade+2)],
                    labour=[] if grade==2 else [dict(count=1,role='labourer',domain='agriculture',min_skill=0)],
                    tooling_min_grade=0,knowledge_domain='agriculture'))
        cost=dict(steel=85,concrete_block=90,piping=35,wire=24,motor=4,agricultural_equipment=1,electrical_components=10)
        if grade==2:cost.update(steel=120,computers=3,hydraulic_equipment=4,motor=8)
        tech='TL4' if grade==1 else 'TL5+'
        buildings.append(dict(id=name,name=f'Industrial Farm G{grade}',grade=grade,tech_level=grade+3,footprint=[50,25],color='88973f',
            worker_slots=1 if grade==1 else 0,allowed_recipes=allowed,asset='res://assets/buildings/industrial_farm/'+name+'.glb',
            capabilities=dict(horticulture=grade+2),construction_hours=144*grade,construction_cost=cost,hit_height=17,
            description=f'{tech} · 100 × 50 m. {width} × {depth} m planted. '+('One operator. ' if grade==1 else 'Automated. ')+
                '25% more crop per planted m². Water inlet first, then storage. Pick up harvests in the 20 × 6 m loading yard.',
            ports=[dict(id='water_in',offset=[0,10],direction='west',kind='in',transport_class='liquid',height=.35,storage_capacity=plots*4)]))
    return buildings,recipes

def save():
    for section,items in zip(('buildings','recipes'),generate()):
        p=DATA/(section+'.json')
        s=p.read_text()
        current=json.loads(s)
        # The farm rows form a generated tail. Preserve all unrelated formatting.
        prev=[r for r in current if r['id'].startswith('industrial_farm_')]
        if prev:
            assert current[-len(prev):]==prev
            s=s[:s.index(',\n  {"id":"industrial_farm_')]
        else:s=s.rstrip()[:-1].rstrip()
        p.write_text(s+',\n  '+',\n  '.join(json.dumps(r,separators=(',',':'),ensure_ascii=False) for r in items)+'\n]\n')
if __name__=='__main__':save()
