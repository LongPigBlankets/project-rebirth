"""G1 casting roles: early iron, working contact steel and structural concrete.
Keep refractory, mould coating, molten metal and early category paint intact.
"""
from carbon_finishes import _guarded_apply

CONCRETE={'Foundation_foot','Crane_foundation_raft','Crane_ballast_mass','Stacked_ballast_block'}
WORKING={'Press_traverse_rail','Traverse_leadscrew','Traverse_drive_shaft',
         'Ram_guide','Carriage_roller','Press_screw','Screw_thread',
         'Full_length_press_platen','Output_roller'}

def apply(b,project,output):
    def role(ob,old):
        name=ob.name.split('.')[0]
        if old.name=='Cast_Refractory' and name in CONCRETE:return 'FineConcrete'
        if old.name=='Cast_Iron':return 'WorkingSteel' if name in WORKING else 'ForgedIron'
        return None
    _guarded_apply(b,project,output,'casting_press',2,role,family='casting')
