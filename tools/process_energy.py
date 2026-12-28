"""Hourly utility budgets. Rates are balancing choices, not engineering ratings."""
# Order suffixes are stable even when a route has multiple hosts or the same label.
# kW, imported low heat, work performed. Electric barrel heat is in the motor budget.
POLYMER = {
    '001ec56bcbec': (24, .75, 'Ethanol rectification, reflux and cooling pumps'),
    '5b42ede540b1': (36, .5, 'Naphtha fractionation and condenser circulation'),
    '4abc5d77fc98': (64, .25, 'Chilled circulation, filtration and solvent stripping'),
    '3e04636f89a4': (48, .75, 'Vacuum distillation of spent solvent'),
    '2067fbbbbfd7': (84, 1, 'Repeated high-reflux fractionation and vacuum pumps'),
    '066f33d361e7': (92, .5, 'Mixing, monomer stripping and crumb drying'),
    '8bfa565aab53': (128, .75, 'Refrigeration, washing and drying'),
    '4bb07f299f74': (164, 1, 'Siloxane separation, devolatilisation and kneading'),
    '4f2cbe9ed8cb': (44, .5, 'Resin kettle agitation and water removal'),
    '3b686a9f6e30': (60, 1, 'Phenol separation from tar before condensation'),
    '206aa0b8d49c': (48, .5, 'Amino resin condensation and concentration'),
    'e2e696e10fa8': (76, .5, 'Resin blending and vacuum finishing'),
    'b89d2b2cb98d': (112, .75, 'Separation, washing and solvent recovery'),
    '82b7a1106756': (80, .5, 'Slurry agitation, monomer removal and drying'),
    'e6961a562aba': (144, 0, 'Dry polyolefin line with electric melt extrusion and pellet cutting'),
    '469377636e76': (152, .25, 'Extrusion with separate feed drying'),
    '2cebfd5b9927': (196, .75, 'Solvent stripping, drying and electric pelletising'),
    'ea3876caa7af': (240, 0, 'Dry specialist compounding with electrically heated barrels'),
}

# Includes internally generated heat. No separate charge for the same duty.
ELECTRIC = {
    '7098bf9535d8': 700, '8e0b188e7114': 800,  # exported G3 / G4 arc heat
    '3976177b9842': 1000, '132e24cebef6': 800, '01c6605f1e1a': 300,
    'a1a31aa7903a': 800, '58c980ad6af3': 750,  # aluminium cell, DRI steel
    '669aeffa052e': 800, 'acca94a64c6e': 700, 'f345fb59bc4b': 800,  # silicon, carbide, ferrochrome
}

# First pass for catalogue placeholders. These rates only replace existing
# power terms. No new dependency is added to other production families.
BANDS = {
    24: 'books packaging tinned_goods',
    36: 'water dirt sand frozen_cooked_food frozen_meat frozen_fish frozen_vegetables frozen_fruit frozen_starches',
    60: 'gold_ore lithium_salt coal vanadium_ore magnesium_ore brine scrap waste_metal maintenance moving_parts battery integrated_electronics iodine car locomotive ship',
    80: 'flux ethanol methanol acid fertiliser solvent phosgene insulation welding_equipment ultrapure_water vaccines antibiotics explosive toxic_sludge',
    100: 'crude_oil methane heavy_oil_fraction ethane carbon_monoxide steam mechanical_power coke',
    120: 'iron conductive_alloy copper gold vanadium lightweight_alloy thermoplastic catalyst_alumina carbon',
    160: 'olefins air_gas oxygen carbon_fibre ceramics',
    240: 'compute',
    320: 'alkali chlorine fluorine hydrogen',
    440: 'silicon diamond tantalum',
    560: 'magnesium lithium sodium_metal',
}
POWER = {name: kw for kw, names in BANDS.items() for name in names.split()}


def apply(orders):
    for r in orders:
        if r['building_type']=='advanced_fractionating_tray':
            # Same recycle duty for every fraction, including the heavy cut.
            continue
        key = r['id'].split('_')[-1]
        family = r['product_family']
        inputs = r['consumes']
        kw = ELECTRIC.get(key)
        if family == 'carbon' and r['produces'][0]['grade'] == 4:
            kw = 1000
            if key == '12a832869991':
                r['production']['detail'] = 'Acheson resistance heating is included in the electric draw. Needle coke is an alternative feed. Synthetic graphite can fill a minimum G3 graphite order.'
        if key in POLYMER or kw is not None:
            inputs[:] = [t for t in inputs if t['good'] not in ('heat','electricity')]
            if key in POLYMER:
                kw, heat, duty = POLYMER[key]
                r['production']['energy_duty'] = duty
                if heat:
                    inputs.append(dict(good='heat', min_grade=1, qty=heat))
            inputs.append(dict(good='electricity', min_grade=1, qty=kw*r['duration']/3600000))
        elif family in POWER:
            for t in inputs:
                if t['good']=='electricity':
                    rate = 200 if r['production'].get('deposit') == 'helium_gas' else POWER[family]
                    t['qty'] = rate*r['duration']/3600000
