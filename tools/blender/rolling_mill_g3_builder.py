"""The Rolling Mill, grade 3. Everything is drawn by rolling_mill_builder.py; this file only names the grade."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rolling_mill_builder as mill
if __name__ == "__main__": mill.main(3)
