"""Resolve the proposal's process labels to the installed building ladders.

Tuple order is increasing capability. A higher module can run lower recipes.
The first host is the default in the order index. Grades on goods are not
a requirement for an exact grade match on the building.
"""
def ladder(stem, count=4, base=False):
    return tuple(stem if base and i==1 else f'{stem}_g{i}' for i in range(1,count+1))


SHOPS=('workshop','advanced_workshop','modern_workshop','advanced_workshop_g4')
KITCHENS=('improvised_kitchen','kitchen','food_hall')
RETORTS=('retort','brick_retort','alloy_retort')
COLUMNS=ladder('process_column',3)
CONDENSERS=ladder('condenser',3,True)
ELECTROLYSERS=ladder('electrolyser',3)
FURNACES=ladder('furnace',3,True)
ROLLING=ladder('rolling_mill',3,True)
DRAWING=ladder('drawing_extrusion',3,True)
GAS=ladder('gas_reactor',3)
SORTERS=ladder('ore_sorter',3)
BENEFICIATION=ladder('concentrate_beneficiation',3)
TOOLS=ladder('machine_tool')
ASSEMBLY=ladder('assembly')
CLEAN=ladder('cleanroom')
PRESS=ladder('press')
FILTER=ladder('liquid_filter')
SEPARATE=ladder('separator')
CONTACT=ladder('contactor')
CRUSH=ladder('crusher',2)
LIQUID=('liquid_reactor_g1',)
MOULDS=ladder('casting_mould',3,True)
CLINICS=ladder('medical_station',3,True)
ARMOURY=ladder('armoury',4,True)
GARDENS=ladder('garden')
PUMPS=ladder('pump',3,True)
FREEZERS=ladder('frozen_storage',2)
JOIN=ladder('joining')
FINISH=ladder('surface_treatment')
PRINT=ladder('additive_works')
COMPRESS=ladder('compressor')

# Secondary routes are alternative pieces of hardware for the same process.
STATIONS = {
    'Generator': (tuple(f'generator_g{g}' for g in range(2,7)),),
    'Mine sorter': (SORTERS,), 'Beneficiation': (BENEFICIATION,),
    'Mine and washery': (SEPARATE,), 'Hand sorting / screening': (SORTERS, SEPARATE),
    'Blast furnace': (FURNACES,), 'Shaft furnace': (FURNACES,), 'Smelter': (FURNACES,),
    'Furnace': (FURNACES,), 'Furnace / refinery': (FURNACES,),
    'Electric furnace': (('furnace_g3',),), 'Furnace recovery': (CONTACT,),
    'Steel casting mould': (MOULDS,), 'Cooling': (('cooling','cooling_g2'),),
    'Process chamber': (ladder('process_chamber',4,True),),
    'Alloy works': (ladder('process_chamber',4,True), FURNACES),
    'Materials works': (ladder('process_chamber',4,True), FURNACES),
    'Glass furnace': (FURNACES,), 'Glass forming': (MOULDS, PRESS),
    'Glassworks': (CRUSH,), 'Alumina refinery': (LIQUID,),
    'Precious metals works': (LIQUID, ELECTROLYSERS), 'Specialist refinery': (LIQUID,),
    'Mineral works': (CRUSH, SEPARATE), 'Carbon works': (RETORTS,),
    'Retort and condenser': (RETORTS, CONDENSERS), 'Retort condensate': (CONDENSERS,),
    'Retort / scrubber': (RETORTS, CONTACT), 'Retort / column': (RETORTS, COLUMNS),
    'Column': (COLUMNS,), 'Vacuum column': (COLUMNS[1:],), 'Salvage / column': (COLUMNS,),
    'Distillery': (COLUMNS, CONDENSERS), 'Distillery / chemical plant': (COLUMNS,),
    'Precision distillation': (COLUMNS[1:],), 'Refinery and electrolyser': (ELECTROLYSERS,),
    'Electrolyser': (ELECTROLYSERS,), 'Electrolyser co-product': (ELECTROLYSERS,),
    'Air separator or electrolyser': (SEPARATE, ELECTROLYSERS),
    'Compressor and air separation plant': (COMPRESS, SEPARATE),
    'Gasification and synthesis': (GAS,), 'Gas plant': (GAS,), 'Synthesis plant': (GAS,),
    'Cracker / separator': (GAS[1:], SEPARATE), 'Refinery / synthesis': (LIQUID, GAS),
    'Purification': (CONTACT, SEPARATE), 'Exhaust recovery': (CONTACT,),
    'Specialist chemical works': (LIQUID, ELECTROLYSERS), 'Chemical plant': (LIQUID,),
    'Catalyst works': (LIQUID, GAS), 'Chemicals': (LIQUID,), 'Polymer plant': (LIQUID, GAS),
    'Closed solvent plant': (LIQUID, CONDENSERS), 'Fluid blending plant': (LIQUID,),
    'Brine works or chemical plant': (LIQUID,), 'Water polishing plant': (FILTER[2:],),
    'Soap works': (LIQUID, SHOPS), 'Compounding': (LIQUID,), 'Specialist cleaning line': (LIQUID,),
    'Paint mill': (LIQUID,), 'Pigment mill': (CRUSH,), 'Fibre plant': (LIQUID,),
    'Fibre works': (RETORTS,), 'Rubber works': (PRESS,), 'Block yard': (PRESS,),
    'Window assembly': (ASSEMBLY,), 'Joinery / forming': (DRAWING, SHOPS),
    'Joinery / assembly': (JOIN, ASSEMBLY), 'Joinery': (SHOPS,),
    'Casting / joining': (JOIN, MOULDS), 'Lamination': (PRESS,),
    'Press': (PRESS,), 'Press / machine tool': (PRESS, TOOLS),
    'Press / rolling mill': (ROLLING, PRESS), 'Rolling mill': (ROLLING,),
    'Alloys and parts': (DRAWING,), 'Drying rack or workshop press': (PRESS, SHOPS),
    'Assembly': (ASSEMBLY,), 'Heavy assembly yard': (ASSEMBLY[2:], ('machine_works',)),
    'Workshop / machine tool': (TOOLS, SHOPS), 'Machine tool': (TOOLS, PRINT),
    'Optical workshop': (FINISH, CLEAN), 'Electronics': (ASSEMBLY, CLEAN),
    'Electronics assembly': (ASSEMBLY, CLEAN), 'Cell assembly': (ASSEMBLY,),
    'Server assembly': (ASSEMBLY, CLEAN), 'Medical assembly': (ASSEMBLY, CLEAN),
    'Cleanroom': (CLEAN,), 'Mature-node cleanroom': (CLEAN[1:],),
    'Integrated-circuit line': (CLEAN[2:],), 'Leading-edge cleanroom': (CLEAN[3:],),
    'Diamond synthesis': (PRESS[2:],), 'Drone assembly': (ASSEMBLY,),
    'Clinic': (CLINICS,), 'Clinic supply bench': (CLINICS,), 'Surgical stores': (CLINICS,),
    'Dispense medicine allocation': (CLINICS,), 'Hygiene kit assembly': (CLINICS,),
    'Medical production order': (CLINICS,), 'Surgical kit assembly': (CLINICS,),
    'Cold store': (FREEZERS,), 'Prepare and freeze': (FREEZERS,),
    'Coker / kiln': (('coking_furnace','kiln'),), 'Kiln': (('kiln',),),
    'Kiln and mill': (('kiln',), CRUSH), 'Boiler': (('boiler','boiler_g2'),),
    'Coastal intake or brine well': (PUMPS,), 'CO₂ power plant': (COMPRESS[2:],),
    'Oil press and filter': (PRESS, FILTER), 'Workshop': (SHOPS,),
    'Workshop repair': (SHOPS,), 'Filter workshop': (SHOPS,),
}

# The closest available hosts for stations with no dedicated production building.
PROXIES={
    'O&M Centre G1': SHOPS, 'O&M Centre G2': SHOPS[1:], 'O&M Centre G3': SHOPS[2:],
    'Data Centre G1': SHOPS[2:], 'Salvage and waste': SORTERS,
    'Fleet conversion': ASSEMBLY, 'Vehicle overhaul': ASSEMBLY, 'Garage': ASSEMBLY,
    'Hangar': ASSEMBLY[2:], 'Rail works': ASSEMBLY, 'Shipyard': ASSEMBLY,
    'Transport': SHOPS, 'Fleet depot refit': ASSEMBLY, 'Liquid Valve': ('pump',),
}


def resolve(r):
    spec=r['production']
    station=spec['station']
    label=spec['label'] if 'label' in spec else r['name']
    k=r['product_family']
    g=r['produces'][0]['grade'] if r['produces'] else 1
    materials={t['good'] for t in r['consumes']}

    def tier(*lines, level=g):

        return tuple(dict.fromkeys(host for line in lines for host in line[min(len(line),level)-1:]))

    def proxy(hosts):
        spec['temporary_host']=True
        return hosts

    if spec.get('field'):
        if k=='mixed_ore':
            spec.update(finite=True, renewable=False, reserve='vein_parcels', limit=100,
                        detail='Survey estimate 45–65% iron-bearing rock. Trace minerals vary by parcel.')
            r['produces'][0]['qty']=100
        if k in ('mixed_ore','coal','fuel_coal'):
            return ('pit_development_g1','shaft_development_g1','digsite')
        if k in ('gypsum','limestone','clay','bog_iron_oxide'):
            return ('quarry_development_g1','digsite')
        if k in ('crude_oil','ethane'): return proxy(PUMPS)
        return SHOPS
    if spec.get('action') in ('repair','scrap') or (spec.get('source') and not r['consumes'] and spec.get('finite')):
        return SHOPS
    if spec.get('repair'): return SHOPS
    if label=='Thaw' or label=='Reheat meal': return KITCHENS
    if station=='Kitchen': return KITCHENS[(g-1)//2:]
    if station=='Garden or field': return GARDENS
    if station in ('Field','Plantation','Trellis','Irrigated paddy','Pasture'):
        return proxy(GARDENS[1:] if station=='Irrigated paddy' else GARDENS)
    if station.startswith('Armoury'): return tier(ARMOURY)
    if 'mixed_ore' in materials:
        spec['separation']=True
    if k=='sand':
        if 'Crush' in label: return CRUSH
        if not materials: return ('quarry_development_g1','digsite')
        return tier(SEPARATE)
    if k=='water':
        if 'sour_water' in materials: return CONTACT[1:]+COLUMNS[1:]
        return proxy(FILTER[1:] if 'G2' in spec.get('gate','') else FILTER)
    if k=='dirt': return SEPARATE
    if k=='industrial_salt': return COLUMNS
    if k=='iodine': return SEPARATE+LIQUID
    if k=='air_gas' and 'Compress' in label: return COMPRESS
    if k=='carbon' and 'Grind' in label: return CRUSH+('carbon_feeder_g2',)
    if k=='heat':
        if 'electricity' in materials: return ('furnace_g3',)
        return tier(ladder('burner'), level=g)+(('kiln',) if g==1 else ())
    if k=='mechanical_power':
        if 'supercritical_co2' in materials: return ('supercritical_co2_turbine',)
        if 'fuel_gas' in materials: return ladder('gas_turbine',2)
        if 'Supercritical' in label: return ('supercritical_turbine',)
        return ('steam_engine','steam_turbine','supercritical_turbine')
    if 'mixed_ore' in materials and k=='carbon': return BENEFICIATION
    if k=='carbon' and g==4: return ('furnace_g3',)
    if k=='iron' and 'molten_hematite' in materials: return MOULDS
    if k=='waste_metal' or spec.get('pool'): return SORTERS
    if k=='copper' and ('acid' in materials or 'electrorefine' in label.lower()): return tier(ELECTROLYSERS)
    if k=='magnesium': return RETORTS[1:]+CONDENSERS[1:]
    if k=='light_oil': return COLUMNS[1:] if 'Advanced' in label else COLUMNS
    if k=='heavy_oil_fraction' and 'oil_waste' in materials: return proxy(SEPARATE[1:])
    if station=='Refinery': return LIQUID+FURNACES[1:] if spec['group']=='Metals' else COLUMNS
    if k=='methane': return CONDENSERS[-1:]
    if k=='hydrogen' and 'water' not in materials and 'Electrolysis' not in label: return GAS
    if k=='oxygen' and 'Recover' in label: return COLUMNS[1:]+SEPARATE[1:]
    if k=='diesel': return GAS[2:] if 'Fischer' in label else LIQUID
    if k=='fuel_gas' and g==3: return CONTACT+SEPARATE
    if k=='phosgene': return GAS
    if k=='acid' and 'sulphur' in materials: return CONTACT
    if k=='fertiliser' and g>1: return LIQUID
    if k=='piping': return tier(DRAWING)
    if k=='roof_tiles' and g==3: return ('kiln',)+PRESS[1:]
    if station=='Forming': return tier(PRESS, ROLLING)
    if k=='printed_circuit_board': return tier(FINISH,CLEAN)
    if k=='tool': return tier(TOOLS,SHOPS,level=max(1,g-1))
    if k in ('drill','welding_equipment'): return tier(TOOLS, SHOPS)
    if k in ('mining_equipment','agricultural_equipment'): return tier(SHOPS,ASSEMBLY)
    if k in ('industrial_robots','medical_robots','agri_forestry_robots'): return tier(ASSEMBLY,PRINT)
    if k=='construction_equipment' and g==1: return ASSEMBLY+SHOPS
    if station in ('Heavy assembly yard','Mature-node cleanroom','Integrated-circuit line','Leading-edge cleanroom','Vacuum column','Water polishing plant'):
        return tier(*STATIONS[station], level=1)
    if station in STATIONS: return tier(*STATIONS[station])
    if station in PROXIES: return proxy(PROXIES[station])
    return proxy(KITCHENS if spec['group']=='Food and drink' else SHOPS)


def grades(prefix, first, last):
    return tuple(f'{prefix}_g{i}' for i in range(first, last + 1))


MATCHES = {
    'Workshop · tools room': ('workshop_room_tools', 'workshop_room_tools_g2'),
    'Machine Tool G4 · CNC / EDM': ('machine_tool_g4',),
    'Hydraulic Press G3': ('press_g3',),
    'Isostatic Press G4': ('press_g4',),
    'Rolling Mill G3': ('rolling_mill_g3',),
    'Drawing & Extrusion G3': ('drawing_extrusion_g3',),
    'Assembly G3 · production line': ('assembly_g3',),
    'Assembly G4 · precision line': ('assembly_g4',),
    'Precision Casting Mould': ('casting_mould_g2',),
    'Additive Works G4': ('additive_works_g4',),
    'Fractionating tray': grades('fractionating_tray', 1, 4),
    'Fixed-bed Reactor G1': ('gas_reactor_g1',),
    'High-pressure Reactor G3': ('gas_reactor_g3',),
    'Chemical condenser': ('condenser', 'condenser_g2', 'condenser_g3'),
    'Heat recovery module': ('process_heat_recovery', 'process_heat_recovery_g2'),
    'Heat Battery G2': ('heat_battery_g2',),
    'Open-cycle gas turbine G1': ('gas_turbine_g1',),
    'Joining G4 · vacuum brazing': ('joining_g4',),
    'Surface Treatment G4 · coating': ('surface_treatment_g4',),
    'Mechanical sorter': grades('ore_sorter', 1, 3),
    'Crusher': grades('crusher', 1, 2),
    'Beneficiation line': grades('concentrate_beneficiation', 1, 3),
}

# One bill may serve more than one installed grade. Keep the original proposal
# intact and compile a separate per-site index for construction and the UI.
INSTALLATIONS = {
    **MATCHES,
    'Crude column G2': COLUMNS[1:],
    'Process column · precision controls': COLUMNS[2:],
    'Supercritical steam plant': ('supercritical_turbine',),
    'Combined-cycle gas turbine G2': ('gas_turbine_g2',),
    'Cleanroom · lithography line': CLEAN[2:],
    'Hand extraction frame G1': ('pit_development_g1','shaft_development_g1','quarry_development_g1'),
    'Research computing room': ('workshop_room_hpc',),
    'Advanced Workshop · precision room': ('workshop_room_mechanical_g2',),
}


def compile_bills(rules, buildings):
    bills = {}
    def add(site, line):
        dest=bills.setdefault(site,{})
        good=line['good']
        if good in dest:
            # A base item can be specified again with a higher minimum grade.
            prev=dest[good]
            line=dict(line, qty=max(prev['qty'],line['qty']),
                      min_grade=max(prev['min_grade'],line['min_grade']))
        dest[good]=line
    for row in rules['installations']:
        sites=(row['site'],) if row['site'] else INSTALLATIONS.get(row['name'],())
        for site in sites:
            for line in row['inputs']:
                add(site,line)
    for b in buildings:
        site=b['id']
        if b.get('industry')=='manufacturing' and b.get('grade')==4 and b.get('ladder') and b['ladder'] in ('assembly','machine_tool','press','joining','surface_treatment','additive_works','cleanroom'):
            add(site,dict(good='industrial_robots',qty=1,min_grade=1))
            add(site,dict(good='computers',qty=2,min_grade=3))
        if not bills.get(site,{}).get('construction_equipment'):
            add(site,dict(good='construction_equipment',qty=1,min_grade=1,assignment=True))
    # Columns ship as a filled model. Charge for each tray inside its host.
    # The reviewed loose trays are a different socket generation.
    for b in buildings:
        if b['id'] not in COLUMNS:
            continue
        count=b['column']['slot_count']
        site=b['id']
        line=bills['fractionating_tray_g1']['piping']
        prev=bills[site].get('piping',{})
        add(site,dict(line,qty=count*line['qty']+prev.get('qty',0)))
    assert set(bills)=={b['id'] for b in buildings}
    return {site:list(entries.values()) for site,entries in bills.items()}


def metal_stages(data, recipes, goods, grades):
    """Expand the review's melt → mould → cooling diagram at compile time.

    Keep the steel chain and the incoming molten iron ID used by the
    connected steelworks. Multi-metal scrap sorting and solid-state
    treatments deliver their stated products directly.
    """
    solid=set(data['solidOnly'])
    phases={}
    stages={}
    items=data['items']
    for r in recipes:
        k=r['product_family']
        if not items[k].get('metal') or k in solid or k=='steel' or not r['produces']:
            continue
        spec=r['production']
        g=r['produces'][0]['grade']
        if (f'{k}:{g}' in solid or spec.get('field') or spec.get('pool')
                or spec.get('action') or not r['consumes']):
            continue
        if any(items[t['good']].get('metal') for t in r['produces'][1:]):
            continue
        # Surface treatments, plating and stock rework do not melt the charge.
        if spec['label'] in {'Case harden','Diamond facing','Hard facing','Roll stock',
                             'Rework wrought stock','Recover copper','Recover oxidised copper contacts',
                             'Refine recovered conductor','Composite core','Reinforced conductor',
                             'Precision spring','Spring strip','Copper–nickel'}:
            continue
        incoming='molten_hematite' if k=='iron' else 'molten_'+k
        casting='hot_cast_'+k
        level=items[k]['levels'][g-1]
        band=level['melt']
        name=items[k]['name']
        for phase,prefix in ((incoming,'Molten '),(casting,'Hot Cast ')):
            if phase not in phases:
                phases[phase]={}
                if phase not in items:
                    goods.append(dict(id=phase,name=prefix+name,category='mass',unit='kg',
                                      tags=['building_only','local_only','hot'],transport_class='palletized'))
            if g not in phases[phase] and (phase not in items or len(items[phase]['levels'])<g):
                grades.append(dict(good_id=phase,level=g,name=level['title'],value_mult=1,icon_modifier=''))
            phases[phase][g]=band
        if k=='iron' and g==1:
            # The two-unit mould and cooling order already has a molten input.
            r['produces'][0]['good']=casting
            r['name']='Hot Cast Iron G1 · Iron mould'
            r['consumes'][0]['max_grade']=1
            r['hosts']=list(MOULDS)
            r['building_type']=MOULDS[0]
            spec['station']='Iron casting mould'
        else:
            r['produces'][0]['good']=incoming
            r['name']='Molten '+r['name']
            if not any(t['good']=='heat' for t in r['consumes']):
                r['consumes'].append(dict(good='heat',min_grade=band,qty=1))
        for step,source,target,line in [('Cast',incoming,casting,MOULDS),('Cool',casting,k,('cooling','cooling_g2'))]:
            if k=='iron' and g==1 and step=='Cast': continue
            rid=f'order_{step.lower()}_{k}_{g}'
            station='Casting mould' if step=='Cast' else 'Cooling'
            qty=2 if k=='iron' and g==1 else 1
            stages[rid]=dict(id=rid,name=f'{step} {name} G{g}',product_family=target,
                             duration=3600,knowledge_domain='metallurgy',building_type=line[0],hosts=list(line),
                             consumes=[dict(good=source,min_grade=g,max_grade=g,qty=qty)],
                             produces=[dict(good=target,grade=g,qty=qty)],
                             requires=[dict(capability='production_orders',min_level=1)],
                             production=dict(group='Metals',station=station,label=step,derived_from='metal_states'))
    recipes.extend(stages.values())
    return phases
