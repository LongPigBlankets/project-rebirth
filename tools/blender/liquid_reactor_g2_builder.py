"""The grade 2 Liquid Reactor. Everything about it is in liquid_reactor_builder.py, where the four grades share one plot."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import liquid_reactor_builder
liquid_reactor_builder.main(2)
