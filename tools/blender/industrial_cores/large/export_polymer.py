"""Original background export entry point for Polymer Works."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('export_core.py')))
