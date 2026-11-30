"""Build the four-slot TL5 variant through the shared graded column builder."""
import runpy,sys
from pathlib import Path
sys.argv.extend(["--grade","3"])
runpy.run_path(str(Path(__file__).with_name("process_column_g2_builder.py")),run_name="__main__")
