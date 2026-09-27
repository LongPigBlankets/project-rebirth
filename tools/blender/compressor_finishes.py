"""Component-scoped compressor finishes; preserve historic paint and semantic details."""
import hashlib
import json
from pathlib import Path
import industrial_finishes

CONCRETE = {'Plinth', 'Panel_plinth', 'Motor_pad', 'Foundation', 'Outboard_pier',
            'Intercooler_base', 'Aftercooler_saddle', 'Dock_support', 'Drain_channel', 'Crane_base',
            'Cooler_pad', 'Drain_trough', 'Slab'}
WORKING = {'Motor_shaft', 'Bull_shaft', 'Crankshaft', 'Piston_rod', 'Crank_pin'}
SHEET = {'Filter_house', 'Filter_door', 'Filter_hood', 'Hood_cheek', 'Fan_cowl'}
CABINETS = {'Control_panel', 'Control_cabinet', 'Lube_console', 'Isolator', 'Junction_box', 'Terminal_box'}

def role(name, token, tl):
    if token == 'Shared_Concrete' or (name in CONCRETE and token == 'Shared_Refractory'):
        return 'FineConcrete'
    if tl >= 3:
        if name in ('Gear_case_lower', 'Gear_case_cover', 'Gearbox_lower', 'Gearbox_cover', 'Inspection_cover') and token == 'Shared_Iron':
            return 'CleanEnamel'  # painted gearbox casing; the volutes remain stainless
        if name in WORKING and token in ('Shared_Iron', 'Shared_Stainless'):
            return 'PolishedMetal'
        if token == 'Accent_CabinetGrey' or (name in CABINETS and token == 'Shared_Iron'):
            return 'CoatedCabinet'
        if name in SHEET and token in ('Shared_Iron', 'Shared_Stainless'):
            return 'SheetGrey'
        if token == 'Shared_BlueShell': return 'CleanEnamel'
        if token == 'Local_MachinePaint' and name in ('Motor_frame','Frame_rib','End_bell','LP_cylinder','HP_cylinder','LP_cover','HP_cover'):
            return 'CleanEnamel'
        if token == 'Local_MachinePaint': return 'CoatedCabinet'  # dark painted cast housings, not bare chrome
        if token == 'Shared_Stainless': return 'SatinSteel'
    if token in ('Shared_Iron', 'Shared_IronBrown'): return 'ForgedIron'
    return None

def apply(b, project, spec, output):
    records = []
    def geometry():
        data = [(o.name, [list(r) for r in o.matrix_world], [list(v.co) for v in o.data.vertices],
                 [list(p.vertices) for p in o.data.polygons]) for o in b.col.objects if o.type == 'MESH']
        return hashlib.sha256(json.dumps(data).encode()).hexdigest()
    before = geometry()
    def choose(ob, old):
        finish = role(ob.name.split('.')[0], old.get('token'), spec['tech_level'])
        records.append({'object': ob.name, 'source_token': old.get('token'), 'finish': finish,
                        'decision': 'assigned' if finish else 'retained'})
        return finish
    make = lambda name: industrial_finishes.material(project, name, 'power', 'compressors', spec['tech_level'])
    changed = industrial_finishes.apply(b.col.objects, project, make, choose,
        uv_scale=lambda ob, old, name: 1 if name == 'FineConcrete' else 3,
        weathering_retention=.7 if spec['tech_level'] < 3 else .2)
    assert geometry() == before, 'Finish assignment changed geometry'
    Path(output, spec['id']+'-surfaces-'+b.lod+'.json').write_text(json.dumps({
        'asset': spec['id'], 'lod': b.lod, 'changed_faces': changed,
        'geometry_sha256': before, 'geometry_preserved': True, 'assignments': records}, indent=2)+'\n')
