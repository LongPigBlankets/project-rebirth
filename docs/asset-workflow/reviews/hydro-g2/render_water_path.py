"""Inspection render with the ground lowered to expose the submerged draft tube."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
p=Path(project,'tools/blender/review_render.py')
source=p.read_text().replace('location=(center.x, center.y, -0.002)','location=(center.x, center.y, -1.04)')
exec(compile(source,str(p),'exec'))
