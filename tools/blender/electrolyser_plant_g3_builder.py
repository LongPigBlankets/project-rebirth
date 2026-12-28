"""The Electrolyser, grade 3: see electrolyser_plant_builder.py, where everything is drawn."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import electrolyser_plant_builder as plant
if __name__ == '__main__': plant.main(3)
