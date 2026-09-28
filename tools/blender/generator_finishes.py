"""Component-scoped generator finishes; early paint and electrical insulation stay distinct."""
import hashlib
import json
from pathlib import Path
import industrial_finishes


def magnetic_g1(b, project, output):
    records=[]
    def geometry():
        rows=[(o.name,[list(r) for r in o.matrix_world],[list(v.co) for v in o.data.vertices],
               [list(p.vertices) for p in o.data.polygons]) for o in b.col.objects if o.type=='MESH']
        return hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    before=geometry()
    def choose(ob,old):
        name=ob.name.split('.')[0]
        role=None
        if name=='Generator_foundation':role='FineConcrete'
        elif old.name=='Power_Blue' and name!='Terminal_box' and not ob.get('category_band_middle_half'):
            role='ForgedIron' if name in ('Bearing_crossmember','Bearing_pedestal','Stator_mount','Fixed_stator_stay') else 'WorkingSteel'
        elif old.name=='Power_Iron':role='ForgedIron'
        elif old.name=='Generator_MachinedSteel':role='WorkingSteel'
        records.append({'object':ob.name,'source':old.name,'finish':role,'decision':'assigned' if role else 'retained'})
        return role
    make=lambda name:industrial_finishes.material(project,name,'power','generators',2)
    changed=industrial_finishes.apply(b.col.objects,project,make,choose,
        uv_scale=lambda ob,old,name:1 if name=='FineConcrete' else 3,weathering_retention=.7)
    assert geometry()==before,'Finish assignment must not alter geometry'
    Path(output,'electric_turbine-surfaces-'+b.lod+'.json').write_text(json.dumps({
        'lod':b.lod,'geometry_preserved':True,'geometry_sha256':before,'changed_faces':changed,
        'assignments':records},indent=2)+'\n')


def dynamo_g2(b, project, output):
    """Recoat the fixed machine frames; leave drive geometry and real conductors intact."""
    records=[]
    def geometry():
        rows=[(o.name,[list(r) for r in o.matrix_world],[list(v.co) for v in o.data.vertices],
               [list(p.vertices) for p in o.data.polygons],o.get('assembly','Static'))
              for o in b.col.objects if o.type=='MESH']
        return hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    before=geometry()
    def choose(ob,old):
        name=ob.name.split('.')[0];token=old.get('token');role=None
        if name=='Foundation_slab':role='FineConcrete'
        elif ob.get('category_band_middle_half') and token=='Shared_BlueShell':role='CleanEnamel'
        elif name in ('Dynamo_bedplate','Yoke_foot','Line_bearing_sole'):role='DarkAlloy'
        elif name in ('Field_yoke','Yoke_end_lip','Dynamo_terminal_box') or any(name.startswith(p) and name.endswith(s) for p in ('Dynamo_bearing','Dynamo_outboard_bearing','Line_bearing') for s in ('_housing','_cap','_pedestal')):
            role='SatinSteel'
        elif name in ('Pole_core','Pole_shoe','Armature_core'):role='SatinSteel'
        elif name.startswith(('Panel_','Belt_guard_rail')) and token in ('Shared_Iron','Local_WorkingSteel'):
            role='CoatedCabinet'
        elif token=='Shared_BlueShell':role='SatinSteel'
        records.append({'object':ob.name,'source_token':token,'finish':role,'decision':'assigned' if role else 'retained'})
        return role
    make=lambda name:industrial_finishes.material(project,name,'power','generators',3)
    changed=industrial_finishes.apply(b.col.objects,project,make,choose,
        uv_scale=lambda ob,old,name:1 if name=='FineConcrete' else 3,weathering_retention=.15)
    assert before==geometry(),'G2 finish revision must preserve geometry and assemblies'
    Path(output,'generator_g2-surfaces-'+b.lod+'.json').write_text(json.dumps({
        'lod':b.lod,'geometry_preserved':True,'geometry_sha256':before,'changed_faces':changed,
        'assignments':records},indent=2)+'\n')


def alternator_g3(b, project, output):
    """Preserve the alternator layout; expose separate housing, structure and cabinet roles."""
    records=[]
    def geometry():
        rows=[(o.name,[list(r) for r in o.matrix_world],[list(v.co) for v in o.data.vertices],
               [list(p.vertices) for p in o.data.polygons],o.get('assembly','Static'))
              for o in b.col.objects if o.type=='MESH']
        return hashlib.sha256(json.dumps(rows).encode()).hexdigest()
    before=geometry()
    def choose(ob,old):
        name=ob.name.split('.')[0];token=old.get('token');role=None
        if name=='Foundation_slab':role='FineConcrete'
        elif ob.get('category_band_middle_half') and token=='Shared_BlueShell':role='CleanEnamel'
        elif token=='Local_CubicleGrey':role='SheetGrey'
        elif name.startswith(('Gearcase_','Base_frame','Guard_rail','Kick_plate','LS_guard')) or name.endswith('_plinth'):role='DarkAlloy'
        elif name.startswith(('Cable_tray','Row_trench_cover','Excitation_trench_cover')) and token!='Accent_CableBlack':role='SheetGrey'
        elif name.startswith(('Stator_','End_bracket','Vent_louvre','Exciter_frame','Exciter_end_ring','Exciter_foot','Exciter_rib','NDE_bearing')) or name in ('Rotor_spider','Salient_pole_body','Pole_shoe'):
            if token in ('Shared_Iron','Local_WorkingSteel','Shared_BlueShell'):role='SatinSteel'
        elif token=='Shared_BlueShell':role='SatinSteel'
        records.append({'object':ob.name,'source_token':token,'finish':role,'decision':'assigned' if role else 'retained'})
        return role
    make=lambda name:industrial_finishes.material(project,name,'power','generators',4)
    changed=industrial_finishes.apply(b.col.objects,project,make,choose,
        uv_scale=lambda ob,old,name:1 if name=='FineConcrete' else 3,weathering_retention=.1)
    assert before==geometry(),'G3 finishes must preserve shapes, space and moving groups'
    Path(output,'generator_g3-surfaces-'+b.lod+'.json').write_text(json.dumps({
        'lod':b.lod,'geometry_preserved':True,'geometry_sha256':before,'changed_faces':changed,
        'assignments':records},indent=2)+'\n')


def turbo_g4(b, project, output):
    records=[]
    def geometry():
        return hashlib.sha256(json.dumps([(o.name,[list(r) for r in o.matrix_world],
            [list(v.co) for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons],
            o.get('assembly','Static')) for o in b.col.objects if o.type=='MESH']).encode()).hexdigest()
    before=geometry()
    def choose(ob,old):
        name=ob.name.split('.')[0];token=old.get('token');role=None
        if token=='Shared_Concrete':role='FineConcrete'
        elif ob.get('category_band_middle_half') and token=='Shared_BlueShell':role='CleanEnamel'
        elif ob.get('assembly')=='DriveRotor' and token=='Shared_Stainless':role='PolishedMetal'
        elif token in ('Local_CasingGrey','Shared_BlueShell','Shared_Stainless'):role='SatinSteel'
        elif token=='Shared_Iron':role='DarkAlloy'
        elif token=='Accent_CabinetGrey':
            role='SatinSteel' if name.startswith(('Hydrogen_cooler_shell','Exciter_end_cover','Gas_bottle','Seal_oil_pump_motor')) else 'SheetGrey'
        records.append({'object':ob.name,'source_token':token,'finish':role,'decision':'assigned' if role else 'retained'})
        return role
    changed=industrial_finishes.apply(b.col.objects,project,
        lambda name:industrial_finishes.material(project,name,'power','generators',5),choose,
        uv_scale=lambda ob,old,name:1 if name=='FineConcrete' else 3,weathering_retention=.1)
    assert geometry()==before,'G4 finish assignment changed geometry'
    Path(output,'generator_g4-surfaces-'+b.lod+'.json').write_text(json.dumps({
        'lod':b.lod,'geometry_preserved':True,'geometry_sha256':before,'changed_faces':changed,'assignments':records},indent=2)+'\n')
