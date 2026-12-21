"""Build a goods icon made of generated meshes: material maps, 3D scene and passes, 2D icon.

    python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/pyrite.json <out_dir> [--compare approved_2048.png]
    python3 tools/goods_icons/mesh_goods/make.py art_source/goods_icons/kit/ores/ores.json <out_dir> --variant copper_ore

A spec with `variants` is one layout in several colourings: {good: {colours: {area: rgb}}}, where
the areas are named in its piece's marks. --variant picks one; every colouring must name every
area, and the resolved spec is written to <out_dir>/<good>.json. A colouring's `depth` changes
those depth settings for that good only, and its `dots_on_dark` sets that good's dots on dark paint.

Writes into <out_dir> (which must not be assets/ or art_source/): <good>.png (512 px),
<good>_super.png (2048 px), <good>.blend, scene.json, the passes and four previews rendered from
the .blend's own materials. --compare measures the new 2048 px icon against an approved one.
Blender is found through BLENDER_BIN, PATH, or the agent shim, and always runs in the background.
"""
import argparse, json, os, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]


def blender():
    for found in (os.environ.get('BLENDER_BIN'), shutil.which('blender'), str(Path.home() / '.agent-shims/blender')):
        if found and Path(found).exists():
            return found
    sys.exit('Blender not found: set BLENDER_BIN')


def resolve(path, variant, out):
    """The spec to build: itself, or one colouring of it with its files' full paths."""
    spec = json.loads(path.read_text())
    if 'variants' not in spec:
        return path if variant is None else sys.exit(f'{path.name} has no variants')
    if variant not in spec['variants']:
        sys.exit('choose --variant from: ' + ', '.join(spec['variants']))
    chosen = spec.pop('variants')[variant]; spec['good'] = variant
    spec.get('depth', {}).update(chosen.get('depth', {}))
    if 'dots_on_dark' in chosen:
        spec['dots_on_dark'] = chosen['dots_on_dark']
    for p in spec['pieces']:
        for holder, key in ((p, 'mesh'), (p, 'classes'), (p, 'relief'), (p, 'unlit'), (p.get('marks', {}), 'map')):
            if key in holder:
                holder[key] = str(path.parent / holder[key])
        if 'areas' in p.get('marks', {}):
            names = p['marks']['areas']
            if set(names) != set(chosen['colours']):
                sys.exit(f'{variant} must colour exactly: ' + ', '.join(names))
            p['marks']['colours'] = [chosen['colours'][n] for n in names]
    resolved = out / f'{variant}.json'; resolved.write_text(json.dumps(spec, indent=1))
    return resolved


def compare(new, approved):
    import numpy as np
    from PIL import Image

    def flat(path):
        im = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im)
        return np.asarray(bg.convert('RGB')).astype(int), np.asarray(im)[..., 3] > 127
    (a, ma), (b, mb) = flat(new), flat(approved)
    assert a.shape == b.shape, (a.shape, b.shape)
    diff = np.abs(a - b).max(-1); area = ma | mb
    result = {'silhouette_iou': round(float((ma & mb).sum() / area.sum()), 5),
              'pixels_differing_by_more_than_24': round(float((diff[area] > 24).mean()), 5),
              'mean_abs_difference': round(float(np.abs(a - b)[area].mean()), 3)}
    Image.fromarray(np.where(diff[..., None] > 24, [255, 0, 255], (a * 0.35 + 150)).clip(0, 255).astype('uint8')).save(Path(new).with_name('difference.png'))
    return result


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('spec', type=Path); ap.add_argument('out', type=Path); ap.add_argument('--compare', type=Path); ap.add_argument('--variant')
    a = ap.parse_args(); spec = a.spec.resolve(); out = a.out.resolve()
    for live in ('assets', 'art_source'):
        if (REPO / live) in (out, *out.parents):
            sys.exit(f'refusing to build into {live}/: build elsewhere, review, then copy')
    out.mkdir(parents=True, exist_ok=True); spec = resolve(spec, a.variant, out); good = json.loads(spec.read_text())['good']
    run = lambda *cmd: subprocess.run([str(c) for c in cmd], check=True)
    run(sys.executable, HERE / 'compose.py', 'maps', spec, out)
    log = out / 'blender.log'
    with log.open('w') as f:
        code = subprocess.run([blender(), '-b', '--factory-startup', '--python-exit-code', '1', '--python', str(HERE / 'build_scene.py'),
                               '--', str(spec), str(out), str(out / f'{good}.blend')], stdout=f, stderr=subprocess.STDOUT).returncode
    if code or not (out / 'scene.json').exists():
        print(log.read_text()[-3000:]); sys.exit('Blender build failed')
    run(sys.executable, HERE / 'compose.py', 'icon', spec, out, out / f'{good}.png')
    info = json.loads((out / 'scene.json').read_text()); info.update(json.loads((out / 'agree.json').read_text()))
    if a.compare:
        info['against_approved'] = compare(out / f'{good}_super.png', a.compare)
    (out / 'metrics.json').write_text(json.dumps(info, indent=1)); print(json.dumps(info, indent=1))
