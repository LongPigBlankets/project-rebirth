"""G1 carbon handling: cast/forged iron, machined shafts, retained brick/coal/wood."""
import hashlib
import json
from pathlib import Path
import industrial_finishes


def apply(b, project, output, asset):
    def role(ob, old):
        if old.name != 'Carbon_WornIron':
            return None
        name = ob.name.split('.')[0]
        if name in ('Loader_input_shaft', 'Powder_cross_shaft', 'Mill_axle',
                    'Mill_drive_shaft', 'Terminal_axle', 'Recessed_terminal_flight'):
            return 'WorkingSteel'
        return 'ForgedIron'
    _guarded_apply(b, project, output, asset, 2, role)


def _guarded_apply(b, project, output, asset, tech_level, role, family="carbon_sources"):
    objects = [o for o in b.col.objects if o.type == 'MESH']
    def geometry():
        return hashlib.sha256(json.dumps([(o.name, [list(r) for r in o.matrix_world],
            [list(v.co) for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons],
            o.get('assembly', 'Static')) for o in objects]).encode()).hexdigest()
    def retained():
        rows = []
        for o in objects:
            mesh = o.data
            uv = mesh.uv_layers.active
            weather = mesh.color_attributes.get('Weathering')
            for face in mesh.polygons:
                old = mesh.materials[face.material_index]
                if role(o, old) is not None or old.get('industrial_finish'):
                    continue
                rows.append((o.name, face.index, old.name,
                    [list(uv.data[i].uv) for i in face.loop_indices] if uv else [],
                    [list(weather.data[i].color) for i in face.loop_indices] if weather else []))
        return hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    before, untouched = geometry(), retained()
    assignments = []
    def choose(ob, old):
        selected = role(ob, old)
        assignments.append({'object':ob.name, 'group':ob.get('assembly','Static'),
            'source_token':old.get('token'), 'finish':selected,
            'decision':'assigned' if selected else 'retained'})
        return selected
    changed = industrial_finishes.apply(objects, project,
        lambda name: industrial_finishes.material(project,name,'power',family,tech_level), choose,
        uv_scale=lambda ob,old,name: 1 if name == 'FineConcrete' else 3,
        weathering_retention=.7 if tech_level<3 else .15)
    assert before == geometry(), 'Finish pass changed geometry or moving groups'
    assert untouched == retained(), 'Unchanged surfaces lost UVs, weathering or materials'
    Path(output,asset+'-surfaces-'+b.lod+'.json').write_text(json.dumps({
        'lod':b.lod,'geometry_preserved':True,'geometry_sha256':before,
        'retained_surfaces_preserved':True,'retained_surfaces_sha256':untouched,
        'changed_faces':changed,'assignments':assignments},indent=2)+'\n')

