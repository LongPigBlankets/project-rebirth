"""The grade 2 Gas Reactor. Everything about it is in gas_reactor_builder.py, where the three grades share one plot."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gas_reactor_builder
gas_reactor_builder.main(2)
