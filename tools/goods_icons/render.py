"""Render Rebirth goods icons with the Carbon and Capital kit and the Rebirth standard.

Run headless, from the repository root:

    blender -b --factory-startup --python-exit-code 1 --python tools/goods_icons/render.py -- <out_dir> <good> [...]

Loads the frozen kit (kit/), the standard, the shared parts and every builder in goods/, then
runs the kit's own render body (colour, shade mask, contour, IDs, ink and path passes). The one
change to that body: its camera check compares against the view the builder chose from the
Rebirth standard, not the kit's isometric camera.
"""
import sys
from pathlib import Path
RB_ROOT = Path(__file__).resolve().parent
RB_PARTS_DIR = RB_ROOT / 'parts'
kit = RB_ROOT / 'kit'
for fn in ['sprite_kit.py', 'base_kit.py', 'ore_builders.py', 'legacy_batch.py', 'typography.py', 'goods_icon_kit.py',
           'pure_water_kit.py', 'power_kit.py', 'alkaline_kit.py', 'nitrogen_kit.py']:
    exec(compile((kit / fn).read_text(), str(kit / fn), 'exec'), globals())
for path in [RB_ROOT / 'rebirth_standard.py', RB_PARTS_DIR / 'rebirth_parts.py', RB_PARTS_DIR / 'chemical_containers.py', RB_PARTS_DIR / 'tall_cylinders.py', RB_PARTS_DIR / 'metal_stock.py', RB_PARTS_DIR / 'ingots.py', RB_PARTS_DIR / 'silverware.py', RB_PARTS_DIR / 'gold_watch.py', RB_PARTS_DIR / 'rocks.py', RB_PARTS_DIR / 'scrap.py', RB_PARTS_DIR / 'metal_pieces.py', RB_PARTS_DIR / 'carbide.py', RB_PARTS_DIR / 'crucible.py', RB_PARTS_DIR / 'jerrycan.py', RB_PARTS_DIR / 'safety_can.py', RB_PARTS_DIR / 'tin_can.py', RB_PARTS_DIR / 'tar_bucket.py', RB_PARTS_DIR / 'saucepan.py', RB_PARTS_DIR / 'drain_pan.py', RB_PARTS_DIR / 'oil_can.py', RB_PARTS_DIR / 'milk_bottle.py', RB_PARTS_DIR / 'vinegar_bottles.py', RB_PARTS_DIR / 'oil_bottle.py', RB_PARTS_DIR / 'soda.py', RB_PARTS_DIR / 'beer.py', RB_PARTS_DIR / 'wine.py', RB_PARTS_DIR / 'droplets.py', RB_PARTS_DIR / 'water_bottle.py', RB_PARTS_DIR / 'wash_bottle.py', RB_PARTS_DIR / 'radiator.py'] + sorted((RB_ROOT / 'goods').glob('*.py')):
    exec(compile(path.read_text(), str(path), 'exec'), globals())
if __name__ == '__main__':
    lines = (kit / 'render.py').read_text().split('\n')
    assert lines[3].startswith('for fn in ') and lines[4].startswith('args='), 'kit/render.py changed: update this loader'
    body = '\n' * 4 + '\n'.join(lines[4:])
    assert body.count('zip(angles,(54.7356,0,45))') == 1, 'kit/render.py camera check changed: update this loader'
    body = body.replace('zip(angles,(54.7356,0,45))', "zip(angles,RB_VIEW['euler_deg'])")
    exec(compile(body, str(kit / 'render.py'), 'exec'), globals())
