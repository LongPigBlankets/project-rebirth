"""G2 focused roll and pipe-contact review, supplementing builder motion samples."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import bpy

p=argparse.ArgumentParser();p.add_argument('--blend',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.open_mainfile(filepath=a.blend)
sys.path.insert(0,str(Path(__file__).resolve().parent))
from component_clearance import route_contacts
checks=[]
for lod in ('near','medium','far'):
    obs=list(bpy.data.collections['rolling_mill_g2_'+lod+'_editable'].objects)
    rolls=[o for o in obs if o.name.split('.')[0]=='Stand_roll']
    checks.append({'check':lod+': two smooth roll profiles','passed':len(rolls)==2 and all(o.get('curved_surface') for o in rolls)})
    for name in ('Liquid_inlet_flange','Fuel_inlet_flange'):
        checks.append({'check':lod+': authored '+name,'passed':any(o.name.split('.')[0]==name for o in obs)})
    cables=[o for o in obs if o.type=='MESH' and o.name.startswith('Cable') and o.name.split('.')[0].endswith(('_cables','_drop'))]
    checks.append({'check':lod+': cable insulation separate from metal','passed':bool(cables) and all(o.data.materials[0].get('token')=='Accent_CableBlack' for o in cables)})
allowed={
 'Liquid_inlet_pipe':'Liquid_inlet_flange Liquid_isolating_valve Liquid_strainer Liquid_pipe_pier Liquid_main_entry Liquid_main_exit Liquid_main_pier',
 'Liquid_main_entry':'Liquid_inlet_pipe Descale_feed Header_blank_flange Roll_cooling_arm',
 'Liquid_main_exit':'Liquid_inlet_pipe Header_blank_flange Roll_cooling_arm',
 'Descale_feed':'Liquid_main_entry Descale_header',
 'Descale_header':'Descale_feed Descale_header_arm Header_blank_flange',
 'Pit_fuel_gas_main_riser':'Fuel_inlet_flange Pit_fuel_valve Pit_fuel_pipe_stand Pit_fuel_gas_main_header',
 'Pit_fuel_gas_main_header':'Pit_fuel_gas_main_riser Pit_fuel_gas_main_drop Pit_fuel_gas_drop',
 'Pit_fuel_gas_main_drop':'Pit_fuel_gas_main_header Pit_burner_body',
 'Pit_fuel_gas_drop':'Pit_fuel_gas_main_header Pit_burner_body',
 'Pit_hot_air_main':'Pit_recuperator Pit_hot_air_header',
 'Pit_hot_air_header':'Pit_hot_air_main Pit_burner_body',
}
contacts=route_contacts(bpy.data.collections['rolling_mill_g2_near_editable'].objects,
    {route:{name:'Designed inline joint, nozzle, end closure or support' for name in targets.split()} for route,targets in allowed.items()})
report={'checks':checks,'contacts':contacts,'tool_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'limits':'Selected pipe surface intersections; tagged generic fittings excluded. Builder separately samples manipulator, crane and shear travel. Not continuous all-component motion or internal-fluid certification.'}
Path(a.output).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'checks':len(checks),'failures':[c for c in checks if not c['passed']],'unexpected_contacts':contacts['unexpected']}))
assert all(c['passed'] for c in checks)
