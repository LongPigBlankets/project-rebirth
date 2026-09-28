"""Component-scoped forming finishes. Keep hot masonry and category paint distinct."""
import hashlib
import json
from pathlib import Path
import industrial_finishes


def rolling_g1(b, project, output):
    def role(ob, old):
        name = ob.name.split('.')[0]
        token = old.get('token')
        if token == 'Shared_BlueShell' and name.startswith(('Receiving_table_', 'Delivery_table_',
                'Tank_stand_', 'Tank_platform', 'Tank_brace', 'Hot_bed_', 'Trunnion_stand',
                'Gear_guard', 'Worm_bracket', 'Screwdown_column', 'Screwdown_stay', 'Liquid_')):
            return 'ForgedIron'
        if token == 'Shared_Brick' and not name.startswith('Reheat_'):
            return 'FineConcrete'  # machine beds, piers and wet collection structures
        if token == 'Shared_Iron':
            if name.startswith(('Roll_bottom', 'Roll_middle', 'Roll_top', 'Table_roller',
                                'Tilting_roller', 'Spindle', 'Input_shaft', 'Trunnion_shaft',
                                'Screwdown_screw', 'Screwdown_worm_shaft', 'Screwdown_vertical_shaft')):
                return 'WorkingSteel'
            return 'ForgedIron'
        return None  # early painted iron, furnace brick and hot stock retain their roles

    _apply(b, project, output, 'rolling_mill', 2, role)


def _apply(b, project, output, asset, tech_level, role):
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
        lambda name: industrial_finishes.material(project,name,'power','forming',tech_level), choose,
        uv_scale=lambda ob,old,name: 1 if name == 'FineConcrete' else 3,
        weathering_retention=.7 if tech_level<3 else .15)
    assert before == geometry(), 'Finish pass changed geometry or moving groups'
    assert untouched == retained(), 'Unchanged surfaces lost UVs, weathering or materials'
    Path(output,asset+'-surfaces-'+b.lod+'.json').write_text(json.dumps({
        'lod':b.lod,'geometry_preserved':True,'geometry_sha256':before,
        'retained_surfaces_preserved':True,'retained_surfaces_sha256':untouched,
        'changed_faces':changed,'assignments':assignments},indent=2)+'\n')


def rolling_g2(b, project, output):
    def role(ob, old):
        name=ob.name.split('.')[0];token=old.get('token')
        if token=='Shared_Refractory' and not name.startswith(('Pit_burner_quarl','Pit_flue_offtake')):
            return 'FineConcrete'
        if token=='Shared_Brick' and name.startswith(('Liquid_', 'Flume', 'Sump')):
            return 'FineConcrete'
        if token=='Shared_BlueShell':return 'CleanEnamel'
        if token not in ('Shared_Iron','Shared_Stainless'):return None
        if name in ('Shear_crosshead','Shear_crank_case','Screwdown_worm_box'):return 'CleanEnamel'
        if name.startswith(('Terminal_box','Switchgear','Drum_controller')):
            return 'SheetGrey'
        if name.startswith('Cable') and name.endswith('_tray'):return 'SheetGrey'
        if name.startswith(('Stand_roll','Spindle','MG_shaft','Mill_motor_shaft','Screwdown_screw',
                            'Screwdown_cross_shaft','Shear_top_blade','Shear_bottom_blade')) or '_live_roller' in name or name.endswith(('_line_shaft','_manipulator_shaft')):
            return 'WorkingSteel'
        if name.startswith(('Liquid_', 'Descale_', 'Roll_cooling_', 'Header_blank')) and not any(k in name for k in ('pier','stand','support')):
            return 'SatinSteel'
        if any(k in name for k in ('_yoke','_end_bell','_fan_cowl','_motor_frame')) or name=='Crane_hoist_motor':return 'SatinSteel'
        if name.startswith(('Pit_', 'Fuel_')):return 'ForgedIron'
        return 'DarkAlloy'
    _apply(b,project,output,'rolling_mill_g2',3,role)


def rolling_g3(b, project, output):
    def role(ob,old):
        name=ob.name.split('.')[0];token=old.get('token')
        if token=='Shared_Refractory':return 'FineConcrete'
        if token=='Shared_BlueShell':return 'CleanEnamel'
        if token=='Accent_CabinetGrey':return 'SheetGrey'
        if token not in ('Shared_Iron','Shared_Stainless'):return None
        if name in ('Pinion_case','Pinion_case_flange'):return 'CleanEnamel'
        if name in ('HGC_rod',):return 'PolishedMetal'
        if name.startswith(('Backup_roll','Work_roll','Work_spindle','Spindle_coupling','Reel_shaft','Mandrel','Entry_pinch_roll','Downcoiler_pinch_roll','Coiler_pinch_roll')) or '_live_roller' in name or name.endswith('_shaft'):
            return 'WorkingSteel'
        if name.startswith(('Coiler_drum_housing','Control_house','Induction_inverter','Induction_coil_box','Descaler_hood','Cable_trench','HPU_tank')):return 'SheetGrey'
        if name.startswith(('HGC_', 'Spray_', 'Work_roll_spray', 'Supply_main', 'Laminar_', 'Liquid_', 'Make_up_line', 'Coil_coolant', 'HP_descale_line','Descaler_HP','Descaler_header','Descaler_blank','Treatment_filter','Treatment_exchanger','Coiler_end_cover')) and not any(k in name for k in ('pier','pad','portal','saddle')):
            return 'SatinSteel'
        if any(k in name for k in ('_motor_frame','_motor_fan_cowl','_motor_fin','_motor_pump_frame','_motor_pump_fan_cowl','_accumulator')):return 'SatinSteel'
        return 'DarkAlloy'
    _apply(b,project,output,'rolling_mill_g3',5,role)
