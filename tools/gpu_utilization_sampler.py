#!/usr/bin/env python3
"""Sample macOS GPU utilisation for tests/water_quality_bench.gd's utilization mode.

Reads the GPU's own "Device Utilization %" counter from IOKit (no root needed) every
0.25 s and writes JSON lines {"t": unix_time, "device": percent, "renderer": percent}
until the stop file appears. Join the samples with the bench's WATER_UTIL_HOLD lines
by timestamp.

  python3 tools/gpu_utilization_sampler.py /tmp/gpu.jsonl /tmp/gpu.stop &
  WATER_BENCH_MODE=utilization godot --path . --script res://tests/water_quality_bench.gd > /tmp/util.log
  touch /tmp/gpu.stop
"""
import json
import os
import re
import subprocess
import sys
import time


def main() -> None:
    out, stop = sys.argv[1], sys.argv[2]
    with open(out, "w") as f:
        while not os.path.exists(stop):
            t = time.time()
            text = subprocess.run(["ioreg", "-r", "-d", "1", "-w", "0", "-c", "IOAccelerator"],
                                  capture_output=True, text=True).stdout
            device = re.search(r'"Device Utilization %"=(\d+)', text)
            renderer = re.search(r'"Renderer Utilization %"=(\d+)', text)
            if device:
                f.write(json.dumps({"t": t, "device": int(device.group(1)),
                                    "renderer": int(renderer.group(1)) if renderer else None}) + "\n")
                f.flush()
            time.sleep(max(0.0, 0.25 - (time.time() - t)))


if __name__ == "__main__":
    main()
