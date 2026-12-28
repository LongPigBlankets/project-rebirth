"""The Compressor, grade 4. Everything is drawn by compressor_plant_builder.py.

python3 .claude/skills/project-rebirth-module-blender/scripts/module.py build compressor_plant_g4 --out assets/buildings/compressor_plant
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import compressor_plant_builder as plant
if __name__ == '__main__': plant.main(4)
