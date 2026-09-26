"""Shared material roles for all retort grades; preserve hot-zone and copper surfaces."""
import industrial_finishes

def apply(b,project,make,grade):
 def choose(ob,old):
  token=old.get('token'); name=ob.name.lower()
  if grade<3:
   return 'ForgedIron' if token in ('Shared_Iron','Shared_IronBrown') or old.name=='Retort_Fittings' else None
  if token=='Shared_BlueShell':return 'CleanEnamel'
  if token=='Accent_CabinetGrey':return 'CoatedCabinet'
  if token=='Shared_Concrete':return 'FineConcrete'
  if token=='Local_Shell' or old.name=='Retort_Shell':return 'SatinSteel'
  if token in ('Shared_Iron','Shared_IronBrown','Shared_Stainless'):return 'DarkAlloy'
  return None
 return industrial_finishes.apply(b.col.objects,project,make,choose,uv_scale=3,weathering_retention=.7 if grade<3 else .2)
