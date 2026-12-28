"""The Contactor as a rain tower, grade 3: see contactor_rain_builder.py, where everything is drawn."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import contactor_rain_builder as plant
if __name__ == '__main__': plant.main(3)
