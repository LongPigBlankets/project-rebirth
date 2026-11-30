"""Produce the revised review version on the existing six-axle chassis."""
from pathlib import Path
base=Path(__file__).resolve().parent
source=(base/'build_regular.py').read_text()
def insert(before, file):
    global source
    assert source.count(before)==1
    source=source.replace(before,(base/file).read_text()+'\n'+before)
# A shorter cab and larger headboard setback follow the wheel and panel landmarks.
source=source.replace('front=3.26;', 'front=4.29;').replace('deck_z=1.488','deck_z=1.488')
source=source.replace('3.40,.697','3.28,.697').replace('(.574,1.14,.64)','(.574,1.40,.67)').replace('(3.03,3.77)','(2.81,3.73)')
source=source.replace('2.615,.662','2.36,.662').replace('(2.47,.425),(2.76,.425),(2.76,.884),(2.47,.884)','(2.16,.425),(2.56,.425),(2.56,.884),(2.16,.884)').replace('2.617,.651','2.36,.651').replace('(.548,.40,.60)','(.548,.48,.60)')
source=source.replace('9.06,z),(.063,3.62','9.28,z),(.063,4.28').replace('10.65]:','11.29]:')
source=source.replace('flatbed-regular-v1','flatbed-regular-v4')
source=source.replace('resolution_y=850','resolution_y=724')
source=source.replace('V((39,-30,7.55))','V((75,-65,9.45))').replace('.944/(b-a),.87/(d-c)', '.969/(b-a),.916/(d-c)')
source=source.replace('scene.cycles.samples=46','scene.cycles.samples=64')
source=source.replace('camdata.lens=55','camdata.clip_end=350;camdata.lens=55')
source=source.replace('j*.869','j*(length-.47)/14').replace('[1.46','[1.545')
insert('# Tank, battery cabinet','match_cab.py')
insert('# All authored component coordinates','match_running_gear.py')
exec(compile(source,str(base/'build_regular.py'),'exec'),globals())
