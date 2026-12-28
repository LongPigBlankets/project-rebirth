"""The Condenser, grade 3. Everything is drawn by condenser_plant_builder.py.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build condenser_plant_g3 --out assets/buildings/condenser_plant
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import condenser_plant_builder as plant
if __name__ == '__main__': plant.main(3)
