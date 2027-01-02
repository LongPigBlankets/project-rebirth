#!/usr/bin/env python3
"""One command for the module pipeline. Run it from the repository's root.

  module.py build  BUILDER... [--out FOLDER]              run Blender builders side by side, then import once
  module.py photo  --out SHEET.jpg KIND[@VIEW]...         one sheet of studio pictures (views: front back left right top, or YAW/PITCH/FIT/X/Y/Z)
  module.py clearance KIND --script RES.gd [--prefix Cut] [--cycle 60] [--moments 15] [--places 5] [--was REV]
  module.py play   --out FOLDER KIND[=RECIPE]... [--views front,back]     real buildings at work in the running game, and a sheet
  module.py icons  KIND...                                retake the build menu's pictures and import them
  module.py pair   KIND "Shown name" [--was REV]          before/after picture into the Desktop marketing folder (never overwrites)
  module.py test   [NAME...] [--related PATH...] [--all] [--save FILE] [--against FILE]

KIND is a building id, or a path to a .glb. Pictures need a window; the shim opens it and gives the focus back.
"""
import argparse, concurrent.futures as cf, json, os, re, signal, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
SHIMS = Path.home()/'.agent-shims'
WORK = Path(os.environ.get('MODULE_WORK', tempfile.gettempdir()))/'rebirth-module'
MARKETING = Path.home()/'Desktop/Project Rebirth Marketing Assets'
LIBRARY = 'art_source/furnace/furnace_g2.blend'        # the shared materials every builder starts from
VIEWS = {'front': '-28/30', 'back': '150/30', 'left': '-110/32', 'right': '70/30', 'top': '0/80'}
GAME_VIEWS = {'front': [-.5, .6, 1.], 'back': [.6, .6, -1.], 'top': [0., 1.6, .6]}
DURATIONS = HERE.parent/'references/test_seconds.json'
AT_ONCE = 4


def run(command, cap, window=False, log=None):
    """Runs the shims in a process group of their own, so that a run over its time takes its engine with it."""
    env = dict(os.environ, PATH=f"{SHIMS}:{os.environ['PATH']}")
    if window: env['AGENT_GODOT_WINDOW'] = '1'
    out = open(log, 'w+') if log else tempfile.TemporaryFile('w+')
    p = subprocess.Popen(command, stdout=out, stderr=subprocess.STDOUT, env=env, cwd=ROOT, start_new_session=True); late = False
    try: p.wait(cap)
    except subprocess.TimeoutExpired: late = True; os.killpg(p.pid, signal.SIGKILL); p.wait()
    out.seek(0); return p.returncode, late, out.read()
def trouble(text): return [l[:240] for l in text.splitlines() if re.search(r'SCRIPT ERROR|Parse Error|NO MODEL|TIMED OUT|Failed to load', l)]
def import_all(folder=None):
    """Imports everything new. Pictures in `folder` get their smaller steps for a distance, which Godot leaves out by itself: without them brick and timber turn into speckle that flickers."""
    code, late, text = run(['godot', '--headless', '--path', '.', '--import'], 600)
    bad = [l[:200] for l in text.splitlines() if l.startswith(('ERROR', 'SCRIPT ERROR'))]
    flat = [p for p in [*Path(folder).glob('*.png.import'), *(ROOT/'assets/materials/advanced').glob('advanced_p*.png.import')] if 'mipmaps/generate=false' in p.read_text()] if folder else []
    for p in flat: p.write_text(p.read_text().replace('mipmaps/generate=false', 'mipmaps/generate=true'))
    if flat: print(f'SMALLER STEPS for {len(flat)} pictures'); return import_all()
    print('IMPORTED' if not late and not bad else 'IMPORT PROBLEMS', *bad[:6], sep='\n  ')
def buildings():
    return {b['id']: b for b in json.loads((ROOT/'data/catalog/buildings.json').read_text())}
def model_of(kind):
    if kind.endswith('.glb'): return kind if kind.startswith('res://') else 'res://'+str(Path(kind).resolve().relative_to(ROOT)), Path(kind).stem
    b = buildings().get(kind)
    if not b or not b.get('asset'): sys.exit(f'{kind}: no such building, or it has no model of its own')
    return b['asset'], kind
def sheet(items, out, columns=2, size=(1000, 0)):
    from PIL import Image, ImageDraw, ImageFont
    pictures = [Image.open(p).convert('RGB') for p, _ in items]; w = size[0]; h = round(pictures[0].height*w/pictures[0].width); columns = min(columns, len(items))
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 28); o = Image.new('RGB', (columns*(w+20)-20, -(-len(items)//columns)*(h+62)-2), (30, 31, 36)); d = ImageDraw.Draw(o)
    for i, (im, (_, label)) in enumerate(zip(pictures, items)):
        x, y = i % columns*(w+20), i//columns*(h+62); o.paste(im.resize((w, h), Image.LANCZOS), (x, y+60)); d.text((x+20, y+14), label, fill='white', font=font)
    Path(out).parent.mkdir(parents=True, exist_ok=True); o.save(out, quality=88); print('PICTURE', out)


def build(a):
    def one(b):
        path = Path(b) if b.endswith('.py') else ROOT/f'tools/blender/{b}_builder.py'
        return path.name, *run(['blender', '-b', LIBRARY, '--python-exit-code', '1', '--python', str(path), '--', '--output', a.out], 300)
    failed = False
    with cf.ThreadPoolExecutor(AT_ONCE) as ex:
        for name, code, late, text in ex.map(one, a.builders):
            good = [l for l in text.splitlines() if l.startswith('SALVAGE')]; ok = code == 0 and good and not late; failed |= not ok
            print(f"{'BUILT ' if ok else 'FAILED'} {name}", *(good if ok else text.splitlines()[-12:]), sep='\n  ')
    if failed: sys.exit(1)
    import_all(ROOT/a.out)
def photographs(shots, name):
    """shots = [(model, kind, view)]; returns the pictures' paths, all taken in one window."""
    folder = WORK/'photo'; folder.mkdir(parents=True, exist_ok=True); args, files, all_ = [], [], buildings()
    for i, (model, kind, view) in enumerate(shots):
        v = VIEWS.get(view, view).split('/')
        if len(v) == 2:     # aim at the middle of the plot, at a scale that holds it
            fx, fy = all_.get(kind, {}).get('footprint', [8, 5]); high = all_.get(kind, {}).get('hit_height', 6.); v += [str(max(fx, fy)*2*.99 if view != 'top' else max(fx, fy)*1.9), '0', str(round(high*.33, 2)), '0']
        files.append(folder/f'{name}_{i}.jpg'); args += (['--next'] if i else [])+[str(files[-1]), model, kind, '-', *v]
    code, late, text = run(['godot', '--path', '.', '-s', str(HERE/'photo.gd'), '--', *args], 90, True)
    if trouble(text) or late: sys.exit('\n'.join(trouble(text)) or 'The photographs ran out of time')
    return files
def photo(a):
    shots, labels = [], []
    for s in a.shots:
        kind, _, view = s.partition('@'); model, id_ = model_of(kind); shots.append((model, a.kind or id_, view or 'front')); labels.append(f"{id_} · {view or 'front'}")
    sheet(list(zip(photographs(shots, Path(a.out).stem), labels)), a.out, a.columns)
def earlier(kind, rev):
    """The committed model, laid beside the others for a moment: its textures are found by paths that count folders."""
    asset = model_of(kind)[0].removeprefix('res://'); blob = subprocess.run(['git', 'show', f'{rev}:{asset}'], capture_output=True, cwd=ROOT)
    if blob.returncode: sys.exit(f'{asset} is not in {rev}')
    folder = ROOT/'assets/buildings/_earlier'; folder.mkdir(exist_ok=True); path = folder/f'{kind}.glb'; path.write_bytes(blob.stdout); import_all(); return path
def forget(path):
    """Removes only what earlier() laid down."""
    for p in (path, Path(str(path)+'.import')): p.unlink(missing_ok=True)
    try: path.parent.rmdir()
    except OSError: pass
def clearance(a):
    def look(model):
        text = run(['godot', '--headless', '--path', '.', '-s', str(HERE/'clearance.gd'), '--', model, a.script or '-', a.prefix, str(a.cycle), str(a.moments)], 110)[2]; pairs = {}
        for l in text.splitlines():
            if l.startswith('TOUCH'): one, other, where = l.removeprefix('TOUCH ').split(' | '); pairs[one.removesuffix('_near')+' | '+other.removesuffix('_near')] = [(at, int(n)) for at, n in re.findall(r'(\([^)]*\)) x(\d+)', where)]
        return pairs, [l for l in text.splitlines() if l.startswith(('PARTS', 'CLEARANCE'))]+trouble(text)
    pairs, rest = look(model_of(a.kind)[0]); old = None; print(*rest, sep='\n')
    if not any(l.startswith('CLEARANCE') for l in rest): sys.exit('The check did not finish')
    if a.was:
        path = earlier(a.kind, a.was)
        try: old = look('res://'+str(path.relative_to(ROOT)))[0]
        finally: forget(path)
    for k, v in sorted(pairs.items(), key=lambda x: x[0] in (old or {})):
        mark = '' if old is None else 'as before  ' if k in old else 'NEW        '; most = max(n for _, n in v)     # few moments and few places: likely a clash; all moments: likely a bearing
        print(f"{mark}{k}: {len(v)} places, up to {most} of {a.moments} moments; "+'; '.join(f'{at} x{n}' for at, n in sorted(v, key=lambda x: -x[1])[:a.places]))
def play(a):
    folder = Path(a.out).resolve(); folder.mkdir(parents=True, exist_ok=True); views = a.views.split(','); job = WORK/'play.json'; job.parent.mkdir(parents=True, exist_ok=True)
    job.write_text(json.dumps({'out': str(folder), 'kinds': a.kinds, 'heights': {k: b['hit_height'] for k, b in buildings().items() if 'hit_height' in b}, 'views': {v: GAME_VIEWS[v] for v in views}}))
    code, late, text = run(['godot', '--path', '.', '-s', str(HERE/'in_game.gd'), '--', str(job)], 110, True)
    print(*[l for l in text.splitlines() if l.startswith(('AT WORK', 'NOT PLACED', 'RECIPE REFUSED', 'DONE'))]+trouble(text), sep='\n'); names = {k: b['name'].split(' · ')[0] for k, b in buildings().items()}
    items = [(folder/f'{k}_{v}.jpg', names[k]+('' if v == 'front' else f', {v}')) for v in views for k in [s.split('=')[0] for s in a.kinds] if (folder/f'{k}_{v}.jpg').exists()]
    if late or not items: sys.exit('The game run gave no pictures')
    sheet(items, folder/'in_game.jpg')
def icons(a):
    print(*trouble(run(['godot', '--path', '.', '-s', 'tools/building_pictures.gd', '--', *a.kinds], 110, True)[2]), sep='\n'); import_all()
def pair(a):
    out = MARKETING/f"{a.name} old vs new {time.strftime('%b %Y').lower()}.jpg"
    if out.exists(): sys.exit(f'{out} exists already; the owner keeps the first pair of each month')
    path = earlier(a.kind, a.was)
    try: files = photographs([('res://'+str(path.relative_to(ROOT)), a.kind, 'front'), (model_of(a.kind)[0], a.kind, 'front')], 'pair')
    finally: forget(path)
    sheet([(files[0], f'{a.name}: before'), (files[1], 'After')], out)


def one_test(name, cap, logs):
    start = time.time(); code, late, text = run(['godot', '--headless', '--path', '.', '-s', f'tests/{name}_test.gd'], cap, log=logs/f'{name}.log')
    count = re.findall(r'(\d+) checks\D*?(\d+) fail|(\d+) checks\D*failures (\d+)', text) or re.findall(r'(\d+) (?:checks|orders)\D*(\d+) fail', text); count = [[x for x in c if x] for c in count]
    skipped = 'skipped, needs a window' in text
    return {'skipped': skipped, 'exit': None if late else code, 'checks': int(count[-1][0]) if count else None, 'failures': int(count[-1][1]) if count else None, 'seconds': round(time.time()-start, 1),
            'errors': sorted({l[:230] for l in text.splitlines() if l.startswith(('ERROR:', 'SCRIPT ERROR:')) and 'leaked' not in l and 'still in use' not in l})[:12] if late or code or not count and not skipped else []}
def test(a):
    every = sorted(n for p in (ROOT/'tests').glob('*_test.gd') if not (n := p.name.removesuffix('_test.gd')).endswith('render') and n != 'generated_modules'); known = json.loads(DURATIONS.read_text()) if DURATIONS.exists() else {}
    # The render suites need a window, and generated_modules is far over the time limit in one piece: name those when they matter.
    names = every if a.all else list(a.names)
    if a.related:       # tests that name what changed: file stems, and the building ids whose model is one of the files
        words = {Path(p).stem.removesuffix('_builder') for p in a.related} | {k for k, b in buildings().items() if any(b.get('asset', '').endswith(Path(p).name) for p in a.related)}
        words |= {re.sub(r'_g\d$', '', w) for w in words}; names += [n for n in every if n not in names and any(re.search(rf'\b{re.escape(w)}(_g\d)?\b', (ROOT/f'tests/{n}_test.gd').read_text()) for w in words)]
    names.sort(key=lambda n: -known.get(n, 20)); logs = WORK/'tests'; logs.mkdir(parents=True, exist_ok=True); start = time.time(); results = {}   # longest first, so that no long one is left alone at the end
    print(f'{len(names)} suites, {AT_ONCE} at a time, about {sum(known.get(n, 20) for n in names)/AT_ONCE/60:.0f} min'); old = json.loads(Path(a.against).read_text()) if a.against else {}
    with cf.ThreadPoolExecutor(AT_ONCE) as ex:
        for f in cf.as_completed([ex.submit(lambda n=n: (n, one_test(n, a.cap, logs))) for n in names]):
            n, r = f.result(); results[n] = r; same = n in old and [old[n][k] for k in ('exit', 'failures')] == [r['exit'], r['failures']]
            if (r['exit'] != 0 or not r['checks'] and not r['skipped']) and not same: print(f"  {n}: exit {r['exit']}, {r['failures']} failures of {r['checks']}, {r['seconds']} s", *r['errors'][:4], sep='\n      ', flush=True)
    bad = [n for n, r in results.items() if r['exit'] != 0 or not r['checks'] and not r['skipped']]; new = [n for n in bad if n not in old or [old[n][k] for k in ('exit', 'failures')] != [results[n][k] for k in ('exit', 'failures')]]
    if a.save: Path(a.save).write_text(json.dumps(results, indent=1, sort_keys=True))
    print(f"{len(results)} suites in {time.time()-start:.0f} s; {len(bad)} not clean"+(f', of which {len(new)} differ from {a.against}: {" ".join(sorted(new)) or "none"}' if old else ': '+' '.join(sorted(bad))), f'Logs: {logs}', sep='\n'); sys.exit(bool(new if old else bad))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest='do', required=True)
q = s.add_parser('build'); q.add_argument('builders', nargs='+'); q.add_argument('--out', required=True)
q = s.add_parser('photo'); q.add_argument('shots', nargs='+'); q.add_argument('--out', required=True); q.add_argument('--kind', help='finish a draft .glb as this building'); q.add_argument('--columns', type=int, default=2)
q = s.add_parser('clearance'); q.add_argument('kind'); q.add_argument('--script'); q.add_argument('--prefix', default='Cut'); q.add_argument('--cycle', type=float, default=60.); q.add_argument('--moments', type=int, default=15); q.add_argument('--was'); q.add_argument('--places', type=int, default=5)
q = s.add_parser('play'); q.add_argument('kinds', nargs='+'); q.add_argument('--out', required=True); q.add_argument('--views', default='front')
q = s.add_parser('icons'); q.add_argument('kinds', nargs='+')
q = s.add_parser('pair'); q.add_argument('kind'); q.add_argument('name'); q.add_argument('--was', default='HEAD')
q = s.add_parser('test'); q.add_argument('names', nargs='*'); q.add_argument('--related', nargs='+', default=[]); q.add_argument('--all', action='store_true'); q.add_argument('--save'); q.add_argument('--against'); q.add_argument('--cap', type=int, default=110)
if __name__ == '__main__': a = p.parse_args(); globals()[a.do](a)
