"""Engineering-scoped finishes for chambers, burners and injection equipment.

No global colour/UV pass: semantic faces and hot-zone linings keep their source.
The review includes every selected object and every retained token for inspection.
"""
import json
import hashlib
from pathlib import Path
import industrial_finishes

CONCRETE = frozenset({
    'Foundation_slab', 'Roller_nest_pier', 'Drive_reducer_plinth',
    'Drive_motor_plinth', 'Drive_switchgear_plinth', 'Heat_throat_plinth',
    'Bearing_plinth', 'Converter_foundation', 'Fan_plinth',
    'Throat_collar_plinth', 'Coolant_pipe_shoe', 'Launder_pier',
})
WORKING = frozenset({
    'Roller', 'Drive_shaft', 'Cover_lift_rod', 'Floating_bearing_guide',
    'Carriage_roller', 'Hoist_shaft', 'Winch_shaft', 'Winch_pinion_shaft',
    'Trolley_wheel', 'Lead_sheave_pin', 'Metering_spindle',
})
# A lagged duct has an outer insulation cover; refractory is retained in throats,
# furnace roofs, ignition ceramics, lance coatings and hot-face reveals.
LAGGED = {'process_chambers': {'Hot_air_main_lagged', 'Heat_riser_clad', 'Heat_riser_lined'},
          'burners': {'Hot_air_main'}, 'lances': set()}
METALS = {'Shared_Iron', 'Shared_IronBrown', 'Shared_Stainless'}

def role(family, spec, name, token):
    tl = spec['tech_level']
    if token == 'Shared_Concrete': return 'FineConcrete'
    if family == 'process_chambers' and name in CONCRETE:
        return 'FineConcrete'
    if family == 'process_chambers' and name == 'Tilt_Converter_shell':
        return 'ForgedIron'  # external vessel steel, not a soot-filled void
    if name in LAGGED[family] and token == 'Shared_Refractory':
        return 'InsulationLagging'
    if family == 'lances' and token == 'Local_Lagging':
        # Existing metal lagging on the gas preheater, NOT its ceramic core.
        return 'SheetGrey'
    # Gauge faces, probe cartridges and sight windows retain their readability.
    if any(x in name.lower() for x in ('gauge_face', 'indicator', 'probe_cartridge', 'level_glass')):
        return None
    if token in ('Accent_CabinetGrey', 'Local_ControlGrey') and tl >= 3:
        return 'CoatedCabinet'
    if token == 'Shared_BlueShell' and tl >= 3:
        if family == 'process_chambers' and name in ('Tilt_Trunnion_ring', 'Tilt_Trunnion_boss'):
            return 'ForgedIron'  # heavy ferrous carrier next to the hot vessel
        # Recuperator is exposed to hot air; a bare alloy shell is more credible
        # than an ordinary enamel. Chamber casing is outside its refractory.
        if family == 'burners' and name.startswith('Recuperator_'):
            return 'DarkAlloy'
        return 'CleanEnamel'
    if token not in METALS: return None
    if name in WORKING and tl >= 3: return 'WorkingSteel'
    if token == 'Shared_Stainless': return 'SatinSteel'
    # Retain cast/blackened ferrous machinery, hot spouts and slag pots as dark
    # iron, without pretending all legacy iron objects are titanium or chrome.
    return 'ForgedIron'


def apply(b, project, spec, family, output):
    records = []
    def geometry():
        payload = [(ob.name, [list(row) for row in ob.matrix_world],
                    [list(v.co) for v in ob.data.vertices],
                    [list(p.vertices) for p in ob.data.polygons], ob.get('assembly', 'Static'))
                   for ob in b.col.objects if ob.type == 'MESH']
        return hashlib.sha256(json.dumps(payload).encode()).hexdigest()
    before = geometry()
    def choose(ob, old):
        name = ob.name.split('.')[0]
        finish = role(family, spec, name, old.get('token'))
        records.append({'object': ob.name, 'group': ob.get('assembly', 'Static'),
                        'source_token': old.get('token'), 'finish': finish,
                        'decision': 'assigned' if finish else 'retained'})
        return finish
    make = lambda name: industrial_finishes.material(project, name, 'power', family, spec['tech_level'])
    changed = industrial_finishes.apply(
        b.col.objects, project, make, choose,
        uv_scale=lambda ob, old, name: 1 if name == 'FineConcrete' else 3,
        weathering_retention=.7 if spec['tech_level'] < 3 else .2)
    assert geometry() == before, 'A material pass must not change geometry or assembly transforms'
    Path(output, spec['id'] + '-surfaces-' + b.lod + '.json').write_text(
        json.dumps({'asset': spec['id'], 'lod': b.lod, 'changed_faces': changed,
                    'geometry_sha256': before, 'geometry_preserved': True,
                    'assignments': records}, indent=2) + '\n')
