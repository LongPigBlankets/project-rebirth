"""Focused G4 source checks: centred band, shaft bores, curved supports and selected pipe contacts."""
import argparse,json,math,sys
from pathlib import Path
import bpy
p=argparse.ArgumentParser();p.add_argument('--blend',required=True);p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=a.blend)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from component_clearance import route_contacts
objects=list(next(c for c in bpy.data.collections if c.name=='generator_g4_near_editable').objects)
checks=[]
def expect(ok,label):
 checks.append({'check':label,'passed':bool(ok)})
for lod in ('near','medium','far'):
 obs=list(next(c for c in bpy.data.collections if c.name=='generator_g4_'+lod+'_editable').objects)
 casing=next(o for o in obs if o.name.split('.')[0]=='Stator_casing')
 expect(abs(casing.get('category_band_outer_area_fraction',0)-.5)<1e-5,lod+': half the curved casing is category paint')
 expect(len([o for o in obs if o.name.split('.')[0]=='Casing_saddle'])==2,lod+': two curved casing supports')
 for ob in obs:
  if ob.type!='MESH' or ob.name.split('.')[0] not in ('Shaft_seal_housing','End_shield','End_shield_boss'):continue
  points=[ob.matrix_world@v.co for v in ob.data.vertices]
  # Rotor axis Blender (x,0,2.4). Inner-face chord is the conservative bore clearance.
  radii=[math.hypot(v.y,v.z-2.4) for v in points];r=min(radii)
  angles={round(math.atan2(v.y,v.z-2.4),5) for v,rv in zip(points,radii) if abs(rv-r)<1e-4}
  expect(r*math.cos(math.pi/len(angles))>.16,lod+': shaft sweep clears '+ob.name)
allowed={
 'Cooling_water_supply':'Supply_tee_south_box Water_box_nozzle_flange Cooler_water_box Supply_isolation_valve Pipe_support Riser_bracket Coolant_port_flange',
 'Cooling_water_return':'Return_tee_south_box Water_box_nozzle_flange Cooler_water_box Return_isolation_valve Pipe_support Riser_bracket Coolant_port_flange',
 'Hydrogen_fill_line':'H2_fill_isolation_valve H2_fill_line_flange H2_fill_nozzle_flange H2_riser_bracket Gas_control_cabinet',
 'Seal_oil_feed_west':'Seal_oil_tank Seal_oil_inlet_boss Shaft_seal_housing',
 'Seal_oil_feed_east':'Seal_oil_tank Seal_oil_inlet_boss Shaft_seal_housing',
 'Cooler_oil_loop':'Seal_oil_pump Air_oil_cooler',
 'Cooler_oil_return':'Seal_oil_tank Air_oil_cooler'}
contacts=route_contacts(objects,{k:{name:'Intended nozzle, valve or support connection' for name in names.split()} for k,names in allowed.items()})
report={'checks':checks,'contacts':contacts,'scope':'Selected pipe surface intersections and geometric shaft/bore clearance; not a full internal machine or animation certification'}
Path(a.output).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'checks':len(checks),'failures':[x for x in checks if not x['passed']],'unexpected_contacts':contacts['unexpected']}))
assert all(x['passed'] for x in checks)
