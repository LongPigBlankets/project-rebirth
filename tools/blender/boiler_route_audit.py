"""Reopen staged Boiler G2 and report selected route surface contacts."""
import sys,json
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from component_clearance import route_contacts
args=sys.argv[sys.argv.index('--')+1:]
root=Path(args[0])
bpy.ops.wm.open_mainfile(filepath=str(root/'boiler_g2.blend'))
objects=[ob for ob in bpy.data.collections['boiler_g2_near_editable'].objects if not ob.name.startswith('Internal_')]
joins={
 'Steam_header':'Main_shell Steam_joint Steam_stop_body Steam_reach_rod Steam_shoe Calorifier_steam',
 'Water_supply':'Feed_isolator Feedtank_shell Calorifier_cold Feed_riser_bracket',
 'Feedtank_suction':'Feedtank_shell Pump_body',
 'Feedtank_overflow':'Feedtank_shell Feedtank_drain_grate',
 'Feedtank_drain':'Feedtank_shell Feedtank_drain_grate Feedtank_drain_recess',
 'Feedtank_vent':'Feedtank_shell Feedtank_vent_mouth',
 'Feed_delivery':'Main_shell Pump_body Feed_check',
 'Calorifier_cold':'Water_supply Calorifier Small_pipe_stool',
 'Calorifier_hot':'Calorifier',
 'Calorifier_steam':'Steam_header Calorifier',
 'Condensate_return':'Calorifier Condensate_trap Main_shell Small_pipe_stool',
 'Relief_inlet':'Main_shell Relief_spring_body',
 'Relief_discharge':'Relief_spring_body Relief_lever Relief_open_mouth Relief_brace',
 'Pump_cable':'Control_cabinet Pump_motor Pump_motor_foot Motor_fin',
 'Heater_cable':'Heater_terminal Control_cabinet Heater_cable Cable_cleat Cable_carrier Cable_crossarm Cable_tank_bracket',
 'Blowdown':'Main_shell Blowdown_valve Blowdown_drain',
 'Blowdown_drain':'Blowdown Drain_grate Drain_recess',
}
allowed={route:{target:'Designed nozzle, inline instrument, branch, support or drain contact' for target in targets.split()} for route,targets in joins.items()}
audit=route_contacts(objects,allowed)
(root/'route-contact-audit.json').write_text(json.dumps(audit,indent=2)+'\n')
print('UNEXPECTED_CONTACTS',json.dumps(audit['unexpected']))
