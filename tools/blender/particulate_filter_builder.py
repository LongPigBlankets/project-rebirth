"""Production builder reserved for the three-ladder pilot worker.
Replace build() with the scoped ladder's geometry; keep shared kit code unchanged.
"""
from pathlib import Path
import sys
project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))


def build(b):
    raise RuntimeError('PILOT_NOT_AUTHORED: implement '+SPEC['id']+' from its pilot packet')


export_candidate(build, port_markers())
