"""The grade 2 Coker. Everything about it is in coker_builder.py, where the three grades share one plot."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import coker_builder
coker_builder.main(2)
