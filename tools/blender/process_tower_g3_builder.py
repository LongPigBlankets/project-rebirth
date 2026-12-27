"""The grade 3 Process Tower. Everything about it is in process_tower_builder.py, where the four grades share one yard."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import process_tower_builder
process_tower_builder.main(3)
