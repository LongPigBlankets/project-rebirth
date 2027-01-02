"""Finds parts of a plant that hang in the air or run through each other, for builders made with tools/blender/plant_kit.py.
blender -b --python .claude/skills/project-rebirth-module-blender/scripts/collisions.py -- contactor_plant_builder 2 3 [--full FILE]      (through careful.py; builder, then grades)
It draws the near model without saving it, cuts it into the parts that were drawn, and tests triangle against triangle.
HANGS  groups of parts that nothing holds: more than 3 cm from everything else. CUTS  places where parts of two different drawing functions run through each other,
the thin and unexpected ones first: a frame, valve, ladder, fan or railing in something else, last the parts of one shape touching each other. Much of what it lists is meant (a pipe enters its vessel): judge each line.
Every line gives the builder's line numbers and the place in plot metres, x east, y north, z up."""
import importlib, os, sys
sys.path.insert(0, os.path.join(os.getcwd(), 'tools/blender'))
args = sys.argv[sys.argv.index('--')+1:]; full = None
if '--full' in args: i = args.index('--full'); full = args[i+1]; del args[i:i+2]
name, grades = args[0].removesuffix('.py'), [int(x) for x in args[1:]] or [1]
import plant_kit, salvage_kit as sk
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
c = importlib.import_module(name)
if not hasattr(c, 'main'): print(f'WRONG BUILDER  {name} has no main(): name the main builder, then the grades, e.g. granulator_plant_builder 2', flush=True); sys.exit(2)
g, real, FILE = sk.g, sk.faces, os.path.basename(c.__file__); PART, last, WHO, FOUND = [], [None, None], [''], []
THIN = ('bar', 'beam', 'rail', 'rails', 'ladder', 'post', 'posts', 'brace', 'relief', 'valve', 'fan', 'fans', 'gauge', 'walk', 'cage', 'strut', 'hook'); QUIET = ('bolts', 'weld', 'ribbon', 'puddle', 'seam')

def faces(m, pts, fs, *a, **k):
    f, inner, child, below = sys._getframe(1), None, None, None; chain = []
    while f:
        if os.path.basename(f.f_code.co_filename) == FILE:
            if inner is None: inner, below = f, child
            chain.append(f.f_code.co_name)
        child, f = f, f.f_back
    mat = sk.ZINC if m == sk.IRON else m; b = g.bm(mat); n = len(b.faces); real(m, pts, fs, *a, **k)
    if inner is None: return
    if not (below is not None and below is last[0] and inner is last[1]): PART.append(dict(who=WHO[0], kind=below.f_code.co_name if below else 'faces', line=inner.f_lineno, chain=[x for x in chain if x not in ('finish', 'main', '<module>', '<lambda>')], spans=[]))
    last[:] = below, inner; PART[-1]['spans'].append((mat, n, len(b.faces)))

def finish(stem, grade, draws, marks, top, moving=(), prepare=None):
    g.LOD = 'near'; g.B.clear(); PART.clear(); last[:] = None, None
    for d in draws: WHO[0] = d.__name__; d()
    for n, at, axis, draw in moving:
        WHO[0] = 'MOVING '+n
        with sk.placed(Matrix.Translation(V(at)) @ (sk.toward(V(axis)) if axis else Matrix.Identity(4))): draw()
    for b in g.B.values(): b.faces.ensure_lookup_table(); b.verts.index_update()
    parts, P, F, own, vown = [], [], [], [], []
    for p in PART:
        start, quads = len(P), []
        for m, a, b in p['spans']:
            idx = {}
            for i in range(a, b):
                q = []
                for v in g.bm(m).faces[i].verts:
                    if v.index not in idx: idx[v.index] = len(P); P.append(v.co.copy())
                    q.append(idx[v.index])
                quads.append(q)
        if not quads: continue
        n = len(parts); own += [n]*len(quads); vown += [n]*(len(P)-start); F += quads; box = [[f(v[k] for v in P[start:]) for k in range(3)] for f in (min, max)]; parts.append(dict(p, box=box, points=(start, len(P))))
    tree = BVHTree.FromPolygons(P, F); up = list(range(len(parts))); pairs = {}
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for a, b in tree.overlap(tree):
        i, j = own[a], own[b]
        if i == j: continue
        up[root(i)] = root(j)
        if i < j: pairs.setdefault((i, j), []).append((a, b))
    for i, v in enumerate(P):
        for _, _, f, _ in tree.find_nearest_range(v, .03):
            if own[f] != vown[i]: up[root(vown[i])] = root(own[f])
    groups, lines = {}, []; [groups.setdefault(root(i), []).append(i) for i in range(len(parts))]; base = max(groups.values(), key=len)
    label = lambda p: f"{p['who']}:{p['line']} {p['kind']}"; span = lambda lo, hi: ' '.join(f'{a} {l:.2f}-{h:.2f}' for a, l, h in zip('xyz', lo, hi))
    for q in sorted(groups.values(), key=len, reverse=True):
        if q is base or 'MOVING' in parts[q[0]]['who']: continue
        lo, hi = [min(parts[i]['box'][0][k] for i in q) for k in range(3)], [max(parts[i]['box'][1][k] for i in q) for k in range(3)]
        if max(h-l for l, h in zip(lo, hi)) < .12: continue
        mine, gap = set(q), 9.
        for i in q:
            a, b = parts[i]['points']
            for v in P[a:b:max(1, (b-a)//60)]: gap = min([gap]+[d for _, _, f, d in tree.find_nearest_range(v, .6) if own[f] not in mine])
        lines.append(f"HANGS  G{grade} {label(parts[q[0]])} ({len(q)} parts) {span(lo, hi)}, nearest {'more than 0.60' if gap > 8 else f'{gap:.2f}'} m")
    rows = {}
    for (i, j), hits in pairs.items():
        a, b = parts[i], parts[j]
        if a['kind'] in QUIET or b['kind'] in QUIET or 'slab' in (a['who'], b['who']) or 'ground' in (a['kind'], b['kind']): continue
        if a['who'] == b['who'] and (a['line'] == b['line'] or 'MOVING' in a['who']): continue
        cs = [[f(e(P[k][x] for k in F[q]) for q in hit) for x in range(3)] for hit in hits for f, e in ((max, min), (min, max))]; lo, hi = [min(v[k] for v in cs) for k in range(3)], [max(v[k] for v in cs) for k in range(3)]
        thin = sum(any(k in THIN for k in (p['kind'], *p['chain'][:1])) for p in (a, b)); far = a['who'] != b['who']; size = sum(max(0., h-l) for l, h in zip(lo, hi)); key = tuple(sorted((label(a), label(b)))); own_shape = a['chain'][:1] == b['chain'][:1] != [a['who']]; rank = (not own_shape, far, thin, size)
        if key not in rows or rank > rows[key][0]: rows[key] = (rank, lo, hi, rows.get(key, (0, 0, 0, 0))[3]+1)
        else: rows[key] = (*rows[key][:3], rows[key][3]+1)
    for key, (rank, lo, hi, n) in sorted(rows.items(), key=lambda r: r[1][0], reverse=True): lines.append(f"CUTS   G{grade} {key[0]} X {key[1]}{f' ({n} times)' if n > 1 else ''} {span(lo, hi)}")
    hangs = sum(x.startswith('HANGS') for x in lines); print(f'PARTS  G{grade} {len(parts)} parts, {hangs} hang in the air, {len(lines)-hangs} places cut'); [print(x) for x in lines[:hangs+60]]; FOUND.extend(lines)

for m in list(sys.modules.values()):
    if 'tools/blender' in str(getattr(m, '__file__', '') or ''):
        for k, v in list(vars(m).items()):
            if v is real: setattr(m, k, faces)
c.finish = plant_kit.finish = finish
for i in grades: c.main(i)
if full: open(full, 'w').write('\n'.join(FOUND)+'\n'); print('FULL', full, len(FOUND))
