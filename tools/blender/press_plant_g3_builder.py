"""The Press, grade 3. Everything is drawn by press_plant_builder.py; this file only names the grade."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import press_plant_builder as press
if __name__ == "__main__": press.main(3)
