"""The grade 4 Contactor. Everything about it is in contactor_plant_builder.py, where the four grades share one plot."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import contactor_plant_builder
contactor_plant_builder.main(4)
