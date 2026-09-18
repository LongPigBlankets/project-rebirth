## Module-load benchmark, 2026-09-18

Apple M5 Pro, Godot 4.6.2, 1920x1080, 24 completed modules (`tests/module_load_bench.gd`), 240 explicitly drawn frames per view after 90 warm-up frames, VSync off. Wall-clock frame intervals, not GPU timestamps. See docs/asset-roadmap/09-renderer-and-gpu-load.md §9.2.

Run again with:

```sh
REBIRTH_BENCH_OUT=/private/tmp/rebirth-module-bench "/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "$PWD" --windowed --resolution 1920x1080 --rendering-method forward_plus --script res://tests/module_load_bench.gd --quit-after 20000
```
