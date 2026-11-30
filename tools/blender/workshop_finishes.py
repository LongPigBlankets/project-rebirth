"""G1 shelter roles. Retain timber and fired brick; no concrete slab substitution."""
from carbon_finishes import _guarded_apply

def apply(b,project,output,kind="rudimentary_workshop"):
    def role(ob,old):
        if old.name=='Workshop_Iron':
            if kind=='workshop' and ob.name.split('.')[0] in ['Drill_spindle','Drill_column','Lathe_spindle','Lathe_bed','Anvil_face']: return 'WorkingSteel'
            return 'ForgedIron'
        if old.name=='Workshop_Reclaimed_Roof': return 'ReclaimedSheet'
        if old.name=='Workshop_Brick' and ob.name.startswith('Grinding_stone'): return 'AbrasiveStone'
        return None
    _guarded_apply(b,project,output,kind,1 if kind=='rudimentary_workshop' else 2,role,family='workshops')
