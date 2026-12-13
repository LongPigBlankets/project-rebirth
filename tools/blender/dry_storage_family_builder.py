"""Select the granary or warehouse builder."""
from pathlib import Path
import sys

project = Path(sys.argv[sys.argv.index('--project') + 1])
kind = sys.argv[sys.argv.index('--kind') + 1]
files = {'storage_g2': 'dry_storage_builder.py', 'storage_g3': 'dry_storage_warehouse_builder.py',
         'storage_g4': 'dry_storage_highbay_builder.py'}
builder = project / 'tools/blender' / files[kind]
exec(compile(builder.read_text(), str(builder), 'exec'))
