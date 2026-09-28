"""Early spray-cooler material roles, shared by mesh and sprite construction."""
from carbon_finishes import _guarded_apply
WORKING={'Roller','Cross_drive_shaft','Piston_rod','Connecting_rod','Eccentric_pin'}
DARK_FRAME={'Long_chassis','Leg','Diagonal_leg_brace','Below_roller_cross_tie',
            'Tank_leg','Tank_platform','Pump_mount'}
def apply(b,project,output):
    def role(ob,old):
        name=ob.name.split('.')[0]
        if old.name=='Cool_Concrete':return 'FineConcrete'
        if old.name=='Cool_Iron':return 'WorkingSteel' if name in WORKING else 'ForgedIron'
        if old.name=='Cool_Blue' and name in DARK_FRAME:return 'ForgedIron'
        return None
    _guarded_apply(b,project,output,'cooling_spray',2,role,family='cooling')
