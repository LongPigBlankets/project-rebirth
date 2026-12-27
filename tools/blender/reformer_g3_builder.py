"""The grade 3 Reformer. Everything about it is in reformer_builder.py, where the three grades share one plot."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reformer_builder
reformer_builder.main(3)
