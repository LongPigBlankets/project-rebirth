"""Small integration fixture, never a game candidate. Exercises banks, mounts and moving retort LODs."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
def build(b):
    part=SPEC.get('kind') in ('attachment','slot_section')
    b.box('Base',(0,.12,0),(.7 if part else 2,.24,.7 if part else 2),iron)
    def rotor():
        b.cyl('Hero',(0,1,0),.28 if part else .55,.3,iron,n=lod_pick(b,24,12,6))
        b.box('Spoke',(.15,1.2,0),(.1,.4,.1),iron)
    moving(b,'Rotor',(0,1,0),rotor)
export_candidate(build,port_markers())
