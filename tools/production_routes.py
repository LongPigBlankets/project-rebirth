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
COLUMNS=ladder('process_column',4)
CONDENSERS=ladder('condenser',3,True)
ELECTROLYSERS=ladder('electrolyser',3)
FURNACES=ladder('furnace',4,True)
ROLLING=ladder('rolling_mill',3,True)
DRAWING=ladder('drawing_extrusion',3,True)
GAS=ladder('gas_reactor',3)
SORTERS=ladder('ore_sorter',3)
BENEFICIATION=ladder('concentrate_beneficiation',3)
TOOLS=ladder('machine_tool',5)[1:] # Metal, from the lathe of grade 2 on.
ASSEMBLY=ladder('assembly')
CLEAN=ladder('cleanroom')
PRESS=ladder('press')
CUT=ladder('machine_tool',5) # Grade 1 only saws.
FILTER=ladder('liquid_filter')
SEPARATE=ladder('separator')
CONTACT=ladder('contactor')
CRUSH=ladder('crusher',2)
LIQUID=ladder('liquid_reactor')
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
    'Electric furnace': (('furnace_g3','furnace_g4'),), 'Furnace recovery': (CONTACT,),
    'Steel casting mould': (MOULDS,), 'Cooling': (('cooling','cooling_g2'),),
    'Process chamber': (ladder('process_chamber',4,True),),
    'Alloy works': (ladder('process_chamber',4,True), FURNACES),
    'Materials works': (ladder('process_chamber',4,True), FURNACES),
    'Glass furnace': (FURNACES,), 'Glass forming': (MOULDS, PRESS),
    'Sawing': (CUT,), 'Glassworks': (CRUSH,), 'Alumina refinery': (LIQUID,),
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
    'Assembly': (ASSEMBLY,),
    'Workshop / machine tool': (TOOLS, SHOPS), 'Machine tool': (TOOLS, PRINT),
    'Optical workshop': (FINISH, CLEAN), 'Electronics': (ASSEMBLY, CLEAN),
    'Electronics assembly': (ASSEMBLY, CLEAN), 'Cell assembly': (ASSEMBLY,),
    'Server assembly': (ASSEMBLY, CLEAN), 'Medical assembly': (ASSEMBLY, CLEAN),
    'Cleanroom': (CLEAN,), 'Mature-node cleanroom': (CLEAN[1:],),
    'Integrated-circuit line': (CLEAN[2:],), 'Leading-edge cleanroom': (CLEAN[3:],),
    'Diamond synthesis': (PRESS[2:],),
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
    'Salvage and waste': SORTERS,
}


# A line has one crew and bill, at node zero. Each edge adds a mandatory
# machine, with a choice of compatible grades. Ports are named at BOTH ends.
def link(port, kinds, peer, source=0):
    return dict(source=source, port=port, kinds=list(kinds), peer=peer)


REFORMERS = ladder('flow_heater', 3)   # Each has its own heat exchanger (owner, 27 December 2026).
MIXERS = ('mixer_g2', 'mixer_g3')   # Grade 1 is an open pan for concrete only.
DRYERS = ladder('granulator', 3)
SETTLERS = ladder('settling_tank', 2)
ABSORB = link('product_out', CONTACT, 'gas_in')
COOLED = (link('product_out', ladder('heat_exchanger', 2), 'gas_in'),
          link('gas_out', CONTACT, 'gas_in', 1))
RESIN = link('mix_out', LIQUID, 'process_in')
CONDENSE = link('vapour_out', CONDENSERS[1:], 'gas_in')
CLOSED = link('vapour_out', CONTACT, 'gas_in')


# Keyed by family, product grade and the reviewed route (including alternatives).
# tools/recipe_revisions.py (new_works) then says which grades have the equipment for it.
PROCESS_LINES = {
    ('olefins', 1, 'Steam cracking'): (REFORMERS,),
    ('olefins', 2, 'Ethane steam cracking and separation'): (
        REFORMERS, link('gas_out', CONDENSERS[2:], 'gas_in'),
        link('gas_out', COLUMNS, 'gas_in', 1)),
    ('thermoset_plastic', 1, 'Polymer plant'): (MIXERS, RESIN),
    ('thermoset_plastic', 1, 'Coal-tar phenolics'): (
        COLUMNS, link('fraction_out', MIXERS, 'feed_in'), link('mix_out', LIQUID, 'process_in', 1)),
    ('thermoset_plastic', 1, 'Sort and reclaim · 50 / 50'): (   # Without the Granulator beside it: half speed.
        DRAWING, dict(source=0, beside=True, optional=True, kinds=list(DRYERS))),
    ('thermoset_plastic', 2, 'Polymer plant'): (
        MIXERS, RESIN, link('liquor_out', DRYERS, 'slurry_in', 1)),
    ('thermoset_plastic', 3, 'Polymer plant'): (
        MIXERS, RESIN, link('vapour_out', CONDENSERS[1:], 'gas_in', 1)),
    ('thermoset_plastic', 4, 'Polymer plant'): (
        MIXERS, RESIN, link('liquor_out', SETTLERS, 'feed_in', 1)),
    ('thermoplastic', 1, 'Polymer plant'): (LIQUID, link('liquor_out', DRYERS, 'slurry_in')),
    ('thermoplastic', 2, 'Polyolefin line'): (
        GAS[1:2], link('product_out', DRAWING, 'process_in'), link('melt_out', DRYERS, 'slurry_in', 1)),
    ('thermoplastic', 3, 'Polymer plant'): (
        LIQUID, CONDENSE, link('liquor_out', DRYERS, 'slurry_in', 1)),
    ('thermoplastic', 3, 'Polycarbonate line'): (
        LIQUID, CLOSED, link('liquor_out', SETTLERS, 'feed_in', 1)),
    ('thermoplastic', 4, 'Specialist polymer line'): (LIQUID, CLOSED),
    ('phosgene', 1, 'Chemical plant'): (GAS, ABSORB),
    ('formaldehyde', 1, 'Chemical plant'): (GAS, *COOLED),
    ('acid', 1, 'Contact process'): (GAS[:1], *COOLED),
    ('acid', 2, 'Acid works'): (GAS, ABSORB),
    ('acid', 2, 'Recover hydrochloric acid from mineral chlorides'): (
        REFORMERS, link('gas_out', CONTACT, 'gas_in')),
    ('alkali', 2, 'Chemical plant'): (
        MIXERS, link('mix_out', SETTLERS, 'feed_in'), link('clear_out', DRYERS, 'slurry_in', 1)),
    ('alkali', 3, 'Chemical plant'): (ELECTROLYSERS, link('liquor_out', SETTLERS, 'feed_in')),
    ('alkali', 3, 'Press bauxite residue'): (FILTER[1:2], link('filtrate_out', SETTLERS, 'feed_in')),
    ('alkali', 4, 'Chemical plant'): (COLUMNS, link('fraction_out', DRYERS, 'slurry_in')),
    ('amine', 1, 'Chemical plant'): (LIQUID, link('liquor_out', COLUMNS, 'process_in')),
}


def resolve(r):
    spec=r['production']
    label=spec.get('label',r['name'])
    k=r['product_family']
    grade=r['produces'][0]['grade'] if r['produces'] else 1
    # Underground sources are local. A field's ledger is shared by every
    # pump or well on that deposit, independent of machine grade or order.
    deposit=None
    if k=='crude_oil' and grade in (1,2,3,4) and spec.get('field'):
        deposit=f'crude_g{grade}'
    elif k=='methane' and spec.get('field'):
        deposit='helium_gas' if any(t['good']=='air_gas' for t in r['produces']) else 'gas'
    elif k=='brine' and label=='Pump natural brine':
        deposit='brine'
    elif k=='brine' and label=='Concentrate seawater':
        spec['coastal']=True
    if deposit:
        spec['deposit']=deposit
        for flag in ('finite','renewable','reserve'):
            spec.pop(flag,None)
    route=PROCESS_LINES.get((k, grade, label))
    if route:
        hosts, *edges = route
        if edges: spec['line'] = edges
        if k=='olefins':
            spec['station']='Reformer'
        return hosts
    if (k=='fuel_gas' and label in ('Reform light fuel gas','Gas plant')
            and any(t['good']=='steam' for t in r['consumes'])):
        spec['station']='Reformer'
        return REFORMERS
    if k=='fertiliser' and grade>=2:
        spec.update(station='Granulator',line=[link('slurry_in', MIXERS, 'mix_out')])
        return DRYERS
    if (k=='paint' or k=='cleaning_products' and label!='Specialist cleaning line'
            or k=='lubricant' and label in ('Lithium soap grease','Fluid blending plant')):
        spec['station']='Mixer'
        return MIXERS
    hosts=base_hosts(r)
    if (k=='water' and label in ('Settle and filter','Clarify and polish','Recover coal fines')
            or k=='dirt' and label=='Screen and wash spoil' or k=='sand' and label=='Wash and screen'):
        return (*hosts,'settling_tank_g1','settling_tank_g2')
    if (k=='industrial_salt' and label=='Evaporate salt from brine'
            or k=='lithium_salt' and label=='Concentrate lithium brine'):
        return (*hosts,*DRYERS)
    return hosts

def base_hosts(r):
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

    if label in ('Compost plant waste','Compost spoiled food','Treat organic waste',
                 'Sort discarded devices','Sort mixed solid rubbish','Recover oil from refinery waste'):
        spec.pop('temporary_host',None)
        spec['station']='Waste Treatment Plant'
        return tier(ladder('waste',2),level=2 if k=='heavy_oil_fraction' else 1)
    if k=='compute':
        # The 100 server installation is paid by construction, once.
        spec.pop('installed',None)
        spec.pop('temporary_host',None)
        return ('data_centre_g1',)
    if station=='Server assembly':
        return (*tier(*STATIONS[station]),'data_centre_g1')
    if k=='maintenance':
        spec.pop('temporary_host',None)
        # All permanent kit, including servers, is already in the graded build bill.
        spec.pop('installed',None)
        return tier(ladder('maintenance',3))
    if spec.get('repair') and k in ('industrial_robots','agri_forestry_robots','medical_robots'):
        return SHOPS+tier(ladder('maintenance',3),level=3 if k=='medical_robots' else 2)
    if (k=='water' and label in ('Clarify and polish','Recover coal fines','Settle and filter',
                                'Press ordinary sludge','Biological treatment','Nutrient-assisted treatment')) or (
            k=='wastewater' and label=='Sanitation return'):
        minimum=2 if label in ('Biological treatment','Nutrient-assisted treatment') else 1
        spec.pop('temporary_host',None)
        spec['station']='Water Treatment Facility'
        if k=='water': spec['gate']=f'Water Treatment Facility G{minimum}'
        return tier(ladder('water',2),level=minimum)
    if spec.get('field'):
        if k=='mixed_ore':
            spec.update(finite=True, renewable=False, reserve='vein_parcels', limit=100,
                        detail='Survey estimate 45–65% iron-bearing rock. Trace minerals vary by parcel.')
            r['produces'][0]['qty']=100
        if k in ('mixed_ore','coal','fuel_coal'):
            return ('pit_development_g1','shaft_development_g1','digsite')
        if k in ('gypsum','limestone','clay','bog_iron_oxide'):
            return ('quarry_development_g1','digsite')
        if k in ('crude_oil','methane'):
            spec['station']='Production wellhead'
            return ladder('oil',2) if k=='crude_oil' else ('oil_g2',)
        return SHOPS
    if spec.get('action') in ('repair','scrap') or (spec.get('source') and not r['consumes'] and spec.get('finite')):
        return SHOPS
    if spec.get('repair'): return SHOPS
    if label=='Thaw' or label=='Reheat meal': return KITCHENS
    if station in ('Spinning','Loom','Tailor','Tailor and jeweller'):
        spec.pop('temporary_host',None)
        minimum=3 if k=='luxury_goods' else 2 if k in ('industrial_protective_equipment','cold_weather_clothing') else 1
        return tier(ladder('textiles',3),level=max(g,minimum))
    if station in ('Tannery','Leatherworker'):
        spec.pop('temporary_host',None)
        return tier(ladder('leather',2),level=g-1 if station=='Tannery' else g)
    if station in ('Sawpit','Chipper','Paper mill','Board mill','Print and binding workshop','Packing workshop'):
        spec.pop('temporary_host',None)
        powered=station in ('Paper mill','Board mill') or 'electricity' in materials
        return tier(ladder('paper',2),level=2 if powered else 1)
    if station=='Hangar': return tier(ladder('hangar',2))
    if station in ('Drone assembly','Fleet depot refit'): return ('hangar_g2',)
    if station=='Shipyard': return ('marine_g1',)
    if station=='Rail works':
        return ladder('rail',2) if k=='wagon' or g==2 else ('rail_g2',)
    if station=='Heavy assembly yard':
        return ('rail_g2',)+ASSEMBLY[2:]+('machine_works',)
    if station in ('Garage','Transport','Fleet conversion','Vehicle overhaul') or (station=='Assembly' and k=='truck'):
        if station=='Transport':
            return ladder('garage',3)+SHOPS
        first={'truck':2,'car':max(1,g-1),'military_vehicles':min(g,3),'chassis':max(1,g-1)}.get(k,1)
        return tier(ladder('garage',3),level=first)
    if station=='Liquid Valve': return ladder('valve',2)
    if station=='Insulation works':
        spec.pop('temporary_host',None)
        return tier(ladder('insulation',2))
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
        if 'electricity' in materials: return ('furnace_g3','furnace_g4')
        return tier(ladder('burner'), level=g)+(('kiln',) if g==1 else ())
    if k=='mechanical_power':
        if 'supercritical_co2' in materials: return ('supercritical_co2_turbine',)
        if 'fuel_gas' in materials: return ladder('gas_turbine',2)
        if 'Supercritical' in label: return ('supercritical_turbine',)
        return ('steam_engine','steam_turbine','supercritical_turbine')
    if 'mixed_ore' in materials and k=='carbon': return BENEFICIATION
    if k=='carbon' and g==4: return ('furnace_g3','furnace_g4')
    if k=='iron' and 'molten_hematite' in materials: return MOULDS
    if k=='waste_metal' or spec.get('pool'): return SORTERS
    if k=='copper' and ('acid' in materials or 'electrorefine' in label.lower()): return tier(ELECTROLYSERS)
    if k=='magnesium': return RETORTS[1:]+CONDENSERS[1:]
    if k=='light_oil': return COLUMNS[1:] if 'Advanced' in label else COLUMNS
    if k=='heavy_oil_fraction' and 'oil_waste' in materials: return proxy(SEPARATE[1:])
    if station=='Refinery': return LIQUID+FURNACES[1:] if spec['group']=='Metals' else COLUMNS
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
    if station in ('Mature-node cleanroom','Integrated-circuit line','Leading-edge cleanroom','Vacuum column','Water polishing plant'):
        return tier(*STATIONS[station], level=1)
    if station in STATIONS: return tier(*STATIONS[station])
    if station in PROXIES: return proxy(PROXIES[station])
    return proxy(KITCHENS if spec['group']=='Food and drink' else SHOPS)


def grades(prefix, first, last):
    return tuple(f'{prefix}_g{i}' for i in range(first, last + 1))


MATCHES = {
    'Data Centre G1': ('data_centre_g1',),
    **{f'O&M Centre G{g}': (f'maintenance_g{g}',) for g in range(1,4)},
    **{f'Waste Treatment Plant G{g}': (f'waste_g{g}',) for g in (1,2)},
    'Water Treatment Facility G1': ('water_g1',),
    'Water Treatment Facility G2': ('water_g2',),
    'Workshop · tools room': ('workshop_room_tools', 'workshop_room_tools_g2'),
    'Machine Tool G5 · CNC / EDM': ('machine_tool_g5',),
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
    equipment={
        'heat_exchanger_g1':dict(concrete_block=2,vessel=1,piping=6),
        'settling_tank_g1':dict(concrete_block=6,piping=3,motor=1,moving_parts=1),
        'granulator_g1':dict(concrete_block=3,vessel=2,piping=4,motor=2,moving_parts=2),
    }
    # The three Mixers are different machines, each with a bill of its own (docs/mixer.md).
    mixers={'mixer_g1':dict(brick=40,wood=30,iron=6,tyre=2),
            'mixer_g2':dict(steel=30,concrete_block=20,frame=4,vessel=3,piping=8,rubber=6,motor=2),
            'mixer_g3':dict(steel=60,durable_alloy=15,concrete_block=40,vessel=6,piping=12,motor=4,integrated_electronics=1)}
    # So are the three Reformers (docs/module-footprints.md).
    reformers={'flow_heater_g1':dict(brick=40,steel=20,concrete_block=12,vessel=3,piping=12),
               'flow_heater_g2':dict(steel=50,concrete_block=24,frame=6,vessel=5,piping=18,motor=2),
               'flow_heater_g3':dict(steel=80,durable_alloy=25,concrete_block=40,vessel=8,piping=26,motor=4,integrated_electronics=1)}
    for b in buildings:
        site=b['id']
        for good,qty in reformers.get(site,{}).items():
            add(site,dict(good=good,qty=qty,min_grade=2 if site!='flow_heater_g1' and good in ('vessel','piping','motor') else 1))
        for good,qty in mixers.get(site,{}).items():
            add(site,dict(good=good,qty=qty,min_grade=2 if site=='mixer_g3' and good in ('vessel','piping','motor') else 1))
        # The apartment is a restoration site with its own repair bill.
        if site=='apartment_g1' and not b.get('placeable',True):
            bills[site]={}
            continue
        base=site.removesuffix('_g2')+'_g1' if site.endswith('_g2') else site
        for good,qty in equipment.get(base,{}).items():
            if site!=base: qty=(3*qty+1)//2
            precision=b['tech_level']>=4 and good in ('brick','piping','vessel','motor')
            add(site,dict(good=good,qty=qty,min_grade=2 if precision else 1))
        if b.get('industry')=='manufacturing' and b.get('grade')==(5 if b.get('ladder')=='machine_tool' else 4) and b.get('ladder') and b['ladder'] in ('assembly','machine_tool','press','joining','surface_treatment','additive_works','cleanroom'):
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
