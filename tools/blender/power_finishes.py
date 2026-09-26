"""Component finish policies for transmission and steam prime movers; geometry stays with builders."""
import industrial_finishes


def transmission(b, project):
 def choose(ob, old):
  if old.name!='Power_Iron':return None
  if ob.get('assembly','Static')!='Static':return 'WorkingSteel'
  return 'ForgedIron'
 make=lambda name:industrial_finishes.material(project,name,'power','mechanical_transmission',2)
 return industrial_finishes.apply(b.col.objects,project,make,choose,uv_scale=3,weathering_retention=.65)


def steam(b, project, make, spec):
 early=spec['tech_level']==2
 def choose(ob, old):
  token=old.get('token');name=ob.name.lower();group=ob.get('assembly','Static')
  if token=='Shared_Concrete':return 'FineConcrete'
  if token=='Shared_BlueShell' and not early:return 'CleanEnamel'
  if token=='Accent_CabinetGrey':return 'CoatedCabinet'
  if token=='Local_DurableAlloy_Base':return 'FineConcrete' if 'concrete' in name else 'DarkAlloy'
  if token=='Local_DurableAlloy_Insulation':return None
  if token in ('Local_DurableAlloy_Hot','Local_DurableAlloy_Fittings'):return 'DarkAlloy'
  if token=='Local_DurableAlloy_Pressure':return 'SatinSteel'
  if token=='Local_DurableAlloy_Cold':return 'SheetGrey' if any(x in name for x in ('panel','cabinet')) else 'SatinSteel'
  if token not in ('Shared_Iron','Shared_IronBrown','Shared_Stainless'):return None
  if group!='Static':
   return 'ForgedIron' if early and group in ('DriveRotor','GovernorSpindle') else 'WorkingSteel'
  if early:return 'ForgedIron'
  # G2 has one spare static surface; use a coherent casting finish and polished moving shafts.
  if spec['id']=='steam_turbine':return 'DarkAlloy'
  if any(x in name for x in ('panel','cabinet','control_box')):return 'SheetGrey'
  if any(x in name for x in ('rod','spindle','coupling','shaft')):return 'WorkingSteel'
  if any(x in name for x in ('cold','coolant','condenser','return','water','seal','pipe')):return 'SatinSteel'
  return 'DarkAlloy'
 return industrial_finishes.apply(b.col.objects,project,make,choose,uv_scale=3,weathering_retention=.65 if early else .2)
