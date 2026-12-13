"""Independent saved-source body/foot audit; run with blender -b --python ... --.

No source mutations or exports. Geometry comes from reopening the saved near
collection. Route coordinates are the independently reviewed east-bay traversal,
including a bypass around each next ladder rather than walking through rungs.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

p = argparse.ArgumentParser()
p.add_argument('--blend', required=True)
p.add_argument('--kind', required=True, choices=['pump', 'pump_g2', 'pump_g3'])
p.add_argument('--out', required=True)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
source = Path(a.blend).resolve()
bpy.ops.wm.open_mainfile(filepath=str(source))
matches = [c for c in bpy.data.collections if c.name.startswith(a.kind + '_') and c.name.endswith('near_editable')]
assert len(matches) == 1, ('Expected one saved near collection', [c.name for c in matches])
objects = [o for o in matches[0].all_objects if o.type == 'MESH']
assert objects, 'No editable mesh evidence'
checks = []
poses = []


def check(label, ok, detail=None):
    checks.append({'check': label, 'passed': bool(ok), 'detail': detail})


def godot(v):
    return Vector((v.x, v.z, -v.y))


meshes = {}
for ob in objects:
    mesh = ob.data
    mesh.calc_loop_triangles()
    vs = [godot(ob.matrix_world @ v.co) for v in mesh.vertices]
    lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
    hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
    meshes[ob.name] = {'vs': vs, 'lo': lo, 'hi': hi,
                       'tree': BVHTree.FromPolygons(vs, [tuple(t.vertices) for t in mesh.loop_triangles], all_triangles=True)}


def selected(prefix):
    return [(name, m) for name, m in meshes.items() if name.startswith(prefix)]


def inside(point, tree):
    direction = Vector((.917, .263, .301)).normalized()
    origin, count = Vector(point), 0
    for _ in range(100):
        hit, _, _, _ = tree.ray_cast(origin, direction, 100)
        if hit is None:
            return count % 2 == 1
        count += 1
        origin = hit + direction * .0001
    return False


box_faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1),
             (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def body(label, pos, facing, standing=False):
    x, y, z = pos
    hx, hz = (.292, .292) if facing == 'turn' else ((.15, .25) if facing in ('west', 'east') else (.25, .15))
    lo = (x - hx, y + .08, z - hz)
    hi = (x + hx, y + 1.84, z + hz)
    corners = [Vector((xx, yy, zz)) for xx in (lo[0], hi[0]) for yy in (lo[1], hi[1]) for zz in (lo[2], hi[2])]
    tree = BVHTree.FromPolygons(corners, box_faces)
    hits = []
    for name, m in meshes.items():
        if not all(min(hi[i], m['hi'][i]) - max(lo[i], m['lo'][i]) > .001 for i in range(3)):
            continue
        overlap = bool(tree.overlap(m['tree']))
        contained = any(all(lo[i] + .001 < v[i] < hi[i] - .001 for i in range(3)) for v in m['vs'])
        if overlap or contained or inside(tuple((lo[i] + hi[i]) / 2 for i in range(3)), m['tree']):
            hits.append(name)
    check(label + ': body/head clear', not hits, hits)
    poses.append({'label': label, 'feet': pos, 'facing': facing, 'standing': standing})
    if standing:
        shoes(label, pos, facing)


def shoes(label, pos, facing):
    x, y, z = pos
    # Check both sole rectangles, corners and centre, against actual surfaces.
    samples = []
    if facing == 'turn':
        samples = [(x + dx, z + dz) for dx in (-.19, 0, .19) for dz in (-.19, 0, .19)]
    else:
        for side in (-1, 1):
            for width, depth in ((-.065, -.14), (-.065, .14), (.065, -.14), (.065, .14), (0, 0)):
                s = side * .11 + width
                samples.append((x + depth, z + s) if facing in ('west', 'east') else (x + s, z + depth))
    misses = []
    for xx, zz in samples:
        # The game's exterior ground is Y=0; no fake platform is assumed there.
        # Elevated poses still require support from actual saved mesh surfaces.
        supported = abs(y) <= .001
        for m in meshes.values():
            if not (m['lo'][0] - .001 <= xx <= m['hi'][0] + .001 and m['lo'][2] - .001 <= zz <= m['hi'][2] + .001):
                continue
            hit, normal, _, _ = m['tree'].ray_cast(Vector((xx, y + .025, zz)), Vector((0, -1, 0)), .06)
            if hit is not None and abs(hit.y - y) <= .012 and abs(normal.y) >= .7:
                supported = True
                break
        if not supported:
            misses.append((round(xx, 4), round(zz, 4)))
    check(label + ': both soles supported', not misses, misses)


def walk(label, start, end, facing):
    count = max(1, math.ceil((Vector(end) - Vector(start)).length / .08))
    for k in range(count + 1):
        point = tuple(start[i] + (end[i] - start[i]) * k / count for i in range(3))
        body(label + ' %d/%d' % (k, count), point, facing, standing=True)


def service_reach(label, pos, target_prefix, facing='west', allow_crouch=True):
    """Reach real hardware from a supported stance; report the chosen posture.

    A crouched maintenance reach is allowed explicitly, not mislabeled normal
    standing control. This uses the established .64m settler arm benchmark.
    """
    targets = selected(target_prefix)
    check(label + ': real service handle/fitting exists', bool(targets), target_prefix)
    if not targets:
        return
    x, y, z = pos
    options = []
    postures = [('standing', 1.30)]
    if allow_crouch:
        postures.append(('crouched maintenance', .95))
    for posture, shoulder_y in postures:
        for side in (-1, 1):
            shoulder = Vector((x, y + shoulder_y, z + side*.18)) if facing in ('west', 'east') else Vector((x + side*.18, y + shoulder_y, z))
            for name, mesh in targets:
                point = min(mesh['vs'], key=lambda v: (v-shoulder).length_squared)
                options.append(((point-shoulder).length, posture, shoulder, point, name))
    standing = [row for row in options if row[1] == 'standing' and row[0] <= .64]
    distance, posture, shoulder, point, target_name = min(standing or options, key=lambda row: row[0])
    check(label + ': actual arm reach <= .64 m', distance <= .64,
          {'distance': distance, 'posture': posture, 'target': target_name, 'point': list(point)})
    # Thin centreline obstruction check is supplemental to the full body sweep.
    direction = (point-shoulder).normalized()
    blockers = []
    for name, mesh in meshes.items():
        if name.startswith(target_prefix):
            continue
        hit, _, _, dist = mesh['tree'].ray_cast(shoulder, direction, max(distance-.035, .001))
        if hit is not None and dist < distance-.035:
            blockers.append(name)
    check(label + ': reach line unobstructed', not blockers, blockers)


check('Saved source has no review proxies', not any(o.name.startswith('REVIEW') for o in objects))
global_lo = [min(m['lo'][i] for m in meshes.values()) for i in range(3)]
global_hi = [max(m['hi'][i] for m in meshes.values()) for i in range(3)]
check('Actual height at least 10 m', global_hi[1] >= 10.0, global_hi[1])
check('All fixed near hardware within 4x4 m', all(global_lo[i] >= -2.002 and global_hi[i] <= 2.002 for i in (0, 2)), {'min': global_lo, 'max': global_hi})

levels = {'pump': [.18, 3.1, 6.1, 9.1], 'pump_g2': [.25, 3.1, 6.1, 9.1], 'pump_g3': [.25, 2.6, 5.3, 8.1]}[a.kind]
for i, (low, high) in enumerate(zip(levels, levels[1:])):
    prefix = 'Access%02d' % (i + 1)
    sign = 1 if i % 2 == 0 else -1
    facing = 'north' if sign > 0 else 'south'
    rungs = selected(prefix + '_rung')
    hands = selected(prefix + '_handhold')
    floors = selected(prefix + '_landing')
    check(prefix + ': actual rung/handhold/floor meshes exist', bool(rungs) and len(hands) == 2 and len(floors) == 1)
    if not rungs or len(hands) != 2 or len(floors) != 1:
        continue
    cx = sum((m['lo'].x + m['hi'].x) / 2 for _, m in rungs) / len(rungs)
    plane = sum((m['lo'].z + m['hi'].z) / 2 for _, m in rungs) / len(rungs)
    ys = sorted((m['lo'].y + m['hi'].y) / 2 for _, m in rungs)
    floor = floors[0][1]
    edge = floor['hi'].z if sign > 0 else floor['lo'].z
    hs = sorted(hands, key=lambda pair: pair[1]['lo'].x)
    opening = hs[1][1]['lo'].x - hs[0][1]['hi'].x
    check(prefix + ': receiving floor at reviewed level', abs(floor['hi'].y - high) < .005, floor['hi'].y)
    check(prefix + ': through opening clears .50 m shoulders', opening >= .64, opening)
    check(prefix + ': handholds continue above floor', min(m['hi'].y for _, m in hands) >= high + .95)
    check(prefix + ': no cross rung above landing', max(m['hi'].y for _, m in rungs) < high - .08)
    check(prefix + ': step-across gap .15-.30 m', .15 <= abs(plane - edge) <= .30, abs(plane - edge))
    check(prefix + ': first/last foot transfer and rung intervals', ys[0] - low <= .35 and high - ys[-1] <= .36 and all(.15 <= b-a <= .35 for a, b in zip(ys, ys[1:])), {'first': ys[0]-low, 'last': high-ys[-1]})
    approach = (cx, low, sign * 1.70)
    body(prefix + ' approach', approach, facing, standing=True)
    # Entire climb, including head crossing every deck underside and exit guard.
    count = max(1, math.ceil((high-low) / .10))
    for k in range(count + 1):
        body(prefix + ' climb %d/%d' % (k, count), (cx, low+(high-low)*k/count, sign*1.70), facing)
    end = (cx, high, sign*1.05)
    count = 14
    for k in range(count + 1):
        zz = sign*(1.70 + (1.05-1.70)*k/count)
        body(prefix + ' step-off %d/%d' % (k,count), (cx,high,zz), facing, standing=(k == count))
    # Walk east, bypass next-flight rungs, turn in a real pocket, then step behind it.
    walk(prefix + ' east jog', end, (1.65,high,sign*1.05), facing)
    walk(prefix + ' bay walk', (1.65,high,sign*1.05), (1.60,high,-sign*1.55), facing)
    body(prefix + ' far turning pocket', (1.60,high,-sign*1.55), 'turn', standing=True)
    if i < 2:
        next_face = 'south' if sign > 0 else 'north'
        walk(prefix + ' rear short step', (1.60,high,-sign*1.55), (1.60,high,-sign*1.70), next_face)
        walk(prefix + ' next ladder foot', (1.60,high,-sign*1.70), (cx,high,-sign*1.70), next_face)
    if a.kind == 'pump_g3' or i == 2 or (a.kind == 'pump_g2' and i == 0):
        # A bridge really joins the bay to the equipment face; no leaning across empty air.
        walk(prefix + ' service approach', (cx,high,sign*1.05), (cx,high,0), facing)
        body(prefix + ' service turn', (cx,high,0), 'turn', standing=True)
        walk(prefix + ' service bridge', (cx,high,0), (.45,high,0), 'west')
        target = None
        if a.kind in ('pump', 'pump_g2') and i == 2:
            target = 'HeaderHatchHandle'
        elif a.kind == 'pump_g2' and i == 0:
            target = 'ReliefServiceHandle'
        elif a.kind == 'pump_g3' and i == 1:
            target = 'RotorHatchHandle'
        elif a.kind == 'pump_g3' and i == 2:
            target = 'EvaporatorServiceHandle'
        if target:
            service_reach(prefix + ' service', (.45,high,0), target)

# Ground operations are separate from tower maintenance. G1 operators and the
# G2 west valve operator stand on exterior terrain, not an imaginary deck.
if a.kind == 'pump':
    for x in (-1.12, -.12):
        pose = (x, 0, -2.03)
        body('Ground lever operator '+str(x), pose, 'south', standing=True)
        service_reach('Ground lever operator '+str(x), pose, 'OperatorGrip', 'south', allow_crouch=False)
    pose = (-1.08, 0, 2.03)
    body('Ground trough stopcock operator', pose, 'north', standing=True)
    service_reach('Ground trough stopcock operator', pose, 'SpoutControl', 'north', allow_crouch=False)
else:
    pose = (-.65, .25, 1.72)
    body('Ground public tap operator', pose, 'north', standing=True)
    service_reach('Ground public tap operator', pose, 'TapLever', 'north', allow_crouch=False)
    if a.kind == 'pump_g2':
        pose = (-2.20, 0, -.48)
        body('Ground west isolation operator', pose, 'east', standing=True)
        service_reach('Ground west isolation operator', pose, 'FillIsolation_handwheel', 'east', allow_crouch=False)
    else:
        for x, target in [(-1.05, 'MineralCartridge_ServiceCap'), (-.25, 'UVBarrel_ServiceCap')]:
            pose = (x, .25, .87)
            body('Ground service '+target, pose, 'north', standing=True)
            service_reach('Ground service '+target, pose, target, 'north', allow_crouch=False)

report = {'kind': a.kind, 'source': str(source), 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
          'collection': matches[0].name, 'mesh_count': len(objects),
          'method': 'Saved near source reopened; all actual meshes included. AABB broad phase, triangle BVH and containment narrow phase; sampled body paths and conservative turns; sole support downward rays for elevated poses, declared exterior terrain Y=0 for ground poses. Actual-hardware arm reach and obstruction checks. No geometry is exported or edited. Not an articulated climbing simulation or standards certification.',
          'body_m': {'height': 1.84, 'shoulders': .50, 'depth': .30},
          'checks': checks, 'failures': [c for c in checks if not c['passed']], 'poses': poses}
report['passed'] = not report['failures']
out = Path(a.out)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(report, indent=2) + '\n')
print('WATER_PUMP_ACCESS_AUDIT', a.kind, len(checks), 'checks;', len(report['failures']), 'failures;', str(out))
for c in report['failures'][:20]:
    print(json.dumps(c))
if not report['passed']:
    raise SystemExit(1)
