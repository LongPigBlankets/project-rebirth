"""Dispatch the requested surface treatment grade to its dedicated Blender builder."""
from pathlib import Path
import sys

project = Path(sys.argv[sys.argv.index('--project') + 1])
kind = sys.argv[sys.argv.index('--kind') + 1]
builders = {'surface_treatment_g1': 'surface_treatment_builder.py',
            'surface_treatment_g2': 'surface_treatment_g2_builder.py',
            'surface_treatment_g3': 'surface_treatment_g3_builder.py',
            'surface_treatment_g4': 'surface_treatment_g4_builder.py'}
if kind not in builders:
    raise ValueError(f'{kind} has no approved model yet')
source = project / 'tools' / 'blender' / builders[kind]
exec(compile(source.read_text(), str(source), 'exec'))
