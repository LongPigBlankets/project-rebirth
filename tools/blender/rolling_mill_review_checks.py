"""Focused editable-source audit of G1 roll profiles and liquid routes."""
import argparse
import hashlib
import json
import math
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
    objects=list(bpy.data.collections['rolling_mill_'+lod+'_editable'].objects)
    rolls=[o for o in objects if o.name.split('.')[0] in ('Roll_top','Roll_middle','Roll_bottom')]
    checks.append({'check':lod+': three curved roll profiles','passed':len(rolls)==3 and all(o.get('curved_surface') for o in rolls)})
    for roll in rolls:
        zc={'Roll_top':2.02,'Roll_middle':1.28,'Roll_bottom':.54}[roll.name.split('.')[0]]
        pts=[roll.matrix_world@v.co for v in roll.data.vertices]
        radii=[math.hypot(v.x+.20,v.z-zc) for v in pts]
        angles={round(math.atan2(v.z-zc,v.x+.20),5) for v in pts}
        error=max(radii)*(1-math.cos(math.pi/len(angles)))
        checks.append({'check':lod+': roll silhouette error '+roll.name,
            'passed':error<={'near':.006,'medium':.025,'far':.08}[lod]+1e-6,'error_m':error})

allowed={
 'Liquid_inlet_pipe':{'Liquid_inlet_flange':'Mated inlet','Liquid_isolating_valve':'Inline isolation',
     'Liquid_strainer':'Inline strainer','Liquid_non_return':'Inline check valve',
     'Liquid_pipe_pier':'Pipe support','Liquid_riser_bracket':'Riser support','Water_tank':'Tank fill nozzle'},
 'Water_main':{'Water_tank':'Tank outlet','Tank_platform':'Outlet through platform',
     'Water_valve':'Inline valve','Water_main_pier':'Pipe support','Descaler_header':'Header junction',
     'Descaler_downcomer':'Header junction','Roll_cooling_riser':'Header junction'},
 'Descaler_header':{'Water_main':'Supply junction','Descaler_downcomer':'Lower supply branch',
     'Descaler_spray_arm':'Spray connection','Roll_cooling_riser':'Upper supply branch'},
 'Descaler_downcomer':{'Water_main':'Supply junction','Descaler_header':'Upper supply branch',
     'Descaler_low_spray_arm':'Spray connection','Roll_cooling_riser':'Upper supply branch'},
 'Roll_cooling_riser':{'Water_main':'Supply junction','Descaler_header':'Supply junction',
     'Descaler_downcomer':'Supply junction','Roll_cooling_spray_arm':'Spray connection'},
 'Pump_return':{'Hand_pump_body':'Pump discharge','Water_tank':'Tank return nozzle'},
 'Sump_suction':{'Sump':'Suction opening','Hand_pump_body':'Pump suction'},
}
contacts=route_contacts(bpy.data.collections['rolling_mill_near_editable'].objects,allowed)
report={'tool_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'checks':checks,'contacts':contacts,
    'limits':'Selected fluid-route surface intersections; no containment or complete animated-machine certification. Existing builder checks sample six table poses and bound drive sweeps.'}
Path(a.output).write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'checks':len(checks),'failures':[c for c in checks if not c['passed']],
    'unexpected_contacts':contacts['unexpected']}))
assert all(c['passed'] for c in checks)
