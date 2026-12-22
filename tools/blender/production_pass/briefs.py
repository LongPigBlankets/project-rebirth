from plan import *
from grades import first_grade

def build(final=True):
    OUT.mkdir(parents=True,exist_ok=True)
    queue=[]
    claims={}
    report=[]
    for index,f in enumerate(families,1):
        check_plots(f)
        key=f['id']
        name=f'{index:02}-{key}'
        w,d,h=f['plot']
        grades=f['grades']
        rows=[]
        for r in ORDERS:
            station=r['Proposed station or process']
            thaw=key=='kitchen' and r['Order'].endswith(' · Thaw')
            if not thaw and station not in f['stations']: continue
            if not thaw and r['Temporary host']!='yes' and key not in ('paper','insulation','valve','garage','rail','marine','hangar','oil','water','waste','maintenance') and station not in ('Tannery','Leatherworker','Spinning','Loom','Tailor','Tailor and jeweller','Industrial Farm','Kitchen','Server assembly','Workshop repair','Drone assembly','Heavy assembly yard','Oil press and filter','Distillery','Assembly'): continue
            if station=='Assembly' and not r['Order'].startswith('Lorry'): continue
            if station=='Workshop repair' and 'Drones' in r['Order']: continue
            if station=='Packing' and (key=='preserves')!=r['Order'].startswith('Rations'): continue
            if not thaw and station=='Farming and gathering' and (key=='farm')==r['Order'].startswith('Mushrooms'): continue
            if r['Game ID'] in claims: raise ValueError(r)
            claims[r['Game ID']]=key
            rows.append(r)
        f['orders']=[r['Game ID'] for r in rows]
        f['first_grade']={r['Game ID']:first_grade(key,r) for r in rows}
        assert set(f['first_grade'].values())==({1} if f.get('throughput') else set(range(1,len(grades)+1))),key
        title=f['title']
        reservation = 'Plots vary by grade.' if 'plots' in f else f'Reserve {w} × {d} m and up to {h} m high.'
        text=[f'# {title}', '',f['reason'],'',f"{reservation} The origin is at grade in the centre. The working front faces {'east' if key in ('marine','rail') else 'south'}. Target a 1.2 m service route and waist-height controls.",'',f"Connections — {f['ports']}. Keep ground delivery pads at grade, fluid fittings at 0.45 m and service corridors clear across upgrades.",'',f"Cycle cue — {f['motion']}. Park mechanisms and extinguish activity lighting when idle.",'','## Proposed progression','']
        if key=='industrial_farm':
            text=[line.replace('fluid fittings at 0.45 m','water fittings at 0.35 m') for line in text]
        prompt=f"{title}. Exactly {len(grades)} complete building design"+("s, aligned in one row from left to right, each separated by a gap." if len(grades)>1 else ", centred with whitespace around it. Use a square frame.")+f" Envelope {w} m wide by {d} m deep, at most {h} m high. {f['ports']}. "
        if key in ('water','waste','maintenance'):
            prompt=prompt.replace(f'Envelope {w} m wide by {d} m deep', 'Use the footprint shown for each grade')
        for i,(tl,changes,design) in enumerate(grades,1):
            label=f'G{i} · TL{tl}'
            if key in ('industrial_farm','waste') and i==2:label+='+'
            if 'plots' in f:
                pw,pd,ph=f['plots'][i-1]
                label+=f' · {pw} × {pd} m'
            text += [f'### {label} · {LEVELS[str(tl)]["era"]}', '',changes+'. '+design,'']
            added=[r['Order'] for r in rows if first_grade(key,r)==i]
            if not added and f.get("throughput"):text += ["All six G1 streams remain available.", ""]
            else:text += [f"First available here ({len(added)})", '']+['- '+order for order in added]+['']
            prompt+=f"Building {i} caption '{label}'. {design} "
        if key=='maintenance':
            text+=['## Garage and roof access','',
                   'G1 and G2 each have one 3.8 m garage opening. G3 has two, separate from the robot test station. The pickup in the scale views is the 2.19 × 4.86 m game model. The editable buildings keep the bays empty. The upper dispatch office and rooftop workshop share a rear stair.','']
        if key=='waste':
            text+=['## Revised layout','',
                   'The original concept sheet predates the new dimensions and TL5+ upgrade. G1 fits two pump sets and a short sorting hall. G2 adds a back-in scale on the south edge and a glazed control room between the sorting hall and oil recovery area. The separate west oil connections and north sludge outlet stay at 0.45 m.','']
        if key=='industrial_farm':
            text += ['## Harvest and loading', '', 'The southeast meadow beyond the bluff has space for two farms. Place their northwest corners at tiles (70, 102) and (70, 131), facing south. The two schedules are alternatives. Each covers all ten crops. G1 yields 400 kg at base and G2 yields 520 kg. The 36 m² Garden G2 reference yields 4 kg. Water and dressing scale with the growing block. Existing garden cycle times carry over for each crop. Both loading stations serve the yard on the southwest corner. The water port sits at the west edge, 4 m north of centre.', '']
        if key=='fields':
            text += ['## When to build it', '',
                     'Gardens currently handle 36 field orders from G1 and four rice orders from G2. Hops and oil crops can stay there. Mushrooms use a workshop and could share the farm’s shaded shelves. The 41 entries represent ten crops with four fertiliser choices each and one mushroom order.', '',
                     'The proposed benefit is fewer worker-hours per unit for bulk orders, especially feed, grain and oilseed. Garden G4 is already automated, so a mature farm would also need a throughput or energy advantage for those orders. Compare equal-input harvests per tile, worker and unit of power before adding a building. If there is no advantage, keep the field art as an open-air Garden option. No yields or recipe gates have changed.', '',
                     'The growing blocks occupy 64, 144 and 256 m² of the same 480 m² parcel. These dimensions include furrows and internal divisions. The remaining space covers access, fallow ground, storage and water handling.', '']
        if key=='kitchen':
            text += ['The six existing kitchen actions in recipes.json remain available. These include bread, cooked rice, mushrooms, fish, meat and the base meal. Only the separate production orders below count toward this audit.', '']
        text+=['## Production orders', '', 'Each listed order counts once across the ladder. Existing hosts remain available during art review.', '']
        for r in rows:
            text+=['- **'+r['Order']+'** — '+(r['Inputs'] or 'Site resource')+' → '+(r['Outputs'] or 'Discharge')]
            report.append([key,r['Game ID'],r['Order'],r['Proposed station or process'],r['Temporary host'],r['Can select at'],f'G{first_grade(key,r)}'])
        text+=['','## Art review','','One original ImageGen sheet. Match the three-quarter daylight views in the Project Rebirth asset style. Use existing approved industrial material families, with exposed supports and accessible controls. Avoid theatrical lighting and freestanding decorative machinery. Keep parts editable. Runtime LOD, port testing and balancing follow model review.']
        if key=='industrial_farm':
            text[-1]='The review combines the original ImageGen sheet, three Blender views and a Godot crop capture for each grade. Both grades are in the build menu. Mixed planting illustrates the crop choices. Each in-game order plants one crop at a time.'
        if key in ('textiles','leather','paper','insulation'):
            text=[line.replace('Existing hosts remain available during art review.', 'Each higher grade also runs all earlier orders. Choose the works in Manufacturing.').replace('Proposed progression','Installed progression') for line in text]
            text[-1]='Both grades are playable. Window and roof detail views show recessed glazing and the weathered coverings.' if key in ('leather','paper','insulation') else 'All three grades are playable. The workshop views show the machinery and the G3 cutting room view removes the roof.'
        if key=='hangar':
            text=[line.replace('Proposed progression','Installed progression').replace('Existing hosts remain available during art review.','G2 also runs the G1 aircraft order. Both hangars are available in Manufacturing.') for line in text]
            text[-1]='The original concept shows the hangar alone. The revised site adds an 18 m wide, 100 m long unmarked paved strip running left to right in front of both hangar doors, with a 2 m paved connection to the apron. Both grades retain the 24 × 20 m hangar and apron at the north end. Both grades fit on the southeast meadow at tile (70, 102). The service entrance is on the north side.'
        if key=='marine':
            text=[line.replace('Existing hosts remain available during art review.', 'Both ships are built at Shipworks G1 in Manufacturing.').replace('Proposed progression','Installed progression') for line in text]
            text[-1]='The installed waterfront yard has a 180 × 30 m berth. Rotate the launch end over the 80 m river from its northern bank. The cranes travel and move their spreaders while an order runs.'
        if key in ('maintenance','waste'):
            text=[line.replace('Existing hosts remain available during art review.', 'Installed in Manufacturing.' if key=='maintenance' else 'Installed in Extraction.').replace('Proposed progression','Installed progression') for line in text]
            text[-1]='The Godot views show the installed grades alongside the Blender details and original concept.'
        if key=='water':
            text=[line.replace('Existing hosts remain available during art review.', 'Both grades are available under Extraction. G2 inherits all five G1 orders.').replace('Proposed progression','Installed progression') for line in text]
            text[-1]='The original concept, Blender details and Godot captures show both grades. The dirty inlet faces west, clean outlet east and sludge collection north.'
        if key=='rail':
            text=[line.replace('Existing hosts remain available during art review.', 'G2 retains both G1 orders. Heavy crane orders also remain available at the existing assembly sites.').replace('Proposed progression','Installed progression') for line in text]
            text[-1]='Both grades are available in Manufacturing. The installed hall has a 16 m folding gate at G1 and an 18 m sectional shutter at G2. Both keep a separate east-side service apron.'
        if key=='garage':
            text=[line.replace('Existing hosts remain available during art review.', 'Higher grades inherit the earlier orders. Carts can also be assembled in workshops. Vehicle recovery stays at the wreck.').replace('Proposed progression','Installed progression') for line in text]
            text[-1]='All three grades are playable. The Godot views show the crane, lift and robot cell. Inspect the inset windows, wall finishes and roof lights in the Blender detail views.'
        if key=='valve':
            text=[line.replace('Existing hosts remain available during art review.', 'Choose Liquid Valve G1 or G2 beside the pumps. Each grade has all six orders.').replace('Proposed progression','Installed progression') for line in text]
            text[-1]='Compare the pump house and window details with the concept sheet. The Godot views show each active discharge over a preview water surface. In play the pipe faces the local river or sea.'
        if key=='oil':
            text=[line.replace('Proposed progression','Installed progression').replace(' Existing hosts remain available during art review.','') for line in text]
            text[-1]='Both grades share one bore and use electricity for lift. Sour heavy crude also needs heat. G2 extracts methane and ethane in a single order. At a helium-bearing field, the second gas order uses one additional unit of electricity for G4 Air Gas.'
        if index==1: text[0:2]=['# Grain and feed mill','']
        (OUT/(name+'.md')).write_text('\n'.join(text)+'\n')
        queue.append([name,prompt])
    pending=[r for r in ORDERS if r['Temporary host']=='yes' and r['Game ID'] not in claims]
    for r in pending[:]:
        host={'Packing':'existing medical station packing bench','Food and drink':'existing forming press with clean food tooling'}.get(r['Proposed station or process'])
        if host:
            report.append([host,r['Game ID'],r['Order'],r['Proposed station or process'],'yes',r['Can select at'],'existing'])
            pending.remove(r)
    totals=Counter('rail' if r[0]=='marine' else r[0] for r in report if not r[0].startswith('existing '))
    assert min(totals.values())>=4
    assert len(set(row[1] for row in report))==len(report)
    if final: assert not pending,[(r['Order'],r['Proposed station or process']) for r in pending]
    print('Unassigned',len(pending),Counter(r['Proposed station or process'] for r in pending))
    (OUT/'concepts.json').write_text(json.dumps(queue,indent=2,ensure_ascii=False)+'\n')
    (OUT/'plan.json').write_text(json.dumps(families,indent=2,ensure_ascii=False)+'\n')
    with (OUT/'orders.tsv').open('w') as file:
        writer=csv.writer(file,delimiter='\t',lineterminator='\n')
        writer.writerow(['Module','Game ID','Order','Original station','Temporary','Currently at','First grade'])
        writer.writerows(report)
    for f in families: print(f['id'],len(f['orders']),len(f['grades']))
if __name__=='__main__': build('--partial' not in __import__('sys').argv)
