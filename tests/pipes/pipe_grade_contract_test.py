"""Compare a grade kit against its predecessor's routing contract (stdlib only)."""
import argparse,json,struct
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--build',required=True);p.add_argument('--reference',required=True);a=p.parse_args()
r=Path(a.build);new=json.loads((r/'manifest.json').read_text());old=json.loads((Path(a.reference)/'manifest.json').read_text());checks=0
for key in ['outer_radius_m','bore_radius_m','bend_radius_m','base_centerline_m','elevated_centerlines_m','port_area','clear_span']:
 assert new['contract'][key]==old['contract'][key],key;checks+=1
for kind,record in new['assets'].items():
 if kind.startswith(('grade_','joint_')):continue
 for field in ['ports','paths','placements']:
  current=record.get(field);previous=old['assets'][kind].get(field)
  if new['contract']['grade']==1 and field=='placements' and current:
   assert [x for x in current if not x[0].startswith('support_')]==[x for x in previous if not x[0].startswith('support_')],(kind,'pipe placements unchanged')
   assert [x[0] for x in current]==[x[0] for x in previous],(kind,'same support and route parts')
   for x,y in zip(current,previous):
    if x[0].startswith('support_'):assert sum((a-b)**2 for a,b in zip(x[1],y[1]))<=.01001,(kind,'support relocation <= 0.1m to clear G1 socket')
  else:assert current==previous,(kind,field)
  checks+=1
 raw=(r/(kind+'.glb')).read_bytes();length=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+length])
 for mesh in g['meshes']:
  for prim in mesh['primitives']:
   mat=g['materials'][prim['material']]['name']
   forbidden=['Pipe_Copper','Pipe_SatinSteel','Pipe_Contents','Pipe_FineConcrete','Pipe_BlackRib'] if new['contract']['grade']==1 else ['Pipe_Copper','Pipe_Clay','Pipe_Lead']+(['Pipe_BlackRib'] if new['contract']['grade']==3 else [])
   assert mat not in forbidden,(kind,mat);checks+=1
print(f'PIPE_GRADE_CONTRACT_TEST: {checks} checks, 0 failures')
