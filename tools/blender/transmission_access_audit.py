"""Independent transmission saved-source geometry/access audit; run with blender -b --python ... --.

No source mutations or exports. Geometry comes from reopening the saved near
collection. Route and mechanism coordinates are supplied in a separately reviewed layout JSON;
its hash is recorded. Every obstacle in the saved near source remains included.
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
p.add_argument('--kind', required=True, choices=['transmission_g2', 'transmission_g3'])
p.add_argument('--out', required=True)
p.add_argument('--layout', required=True)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
layout_path = Path(a.layout).resolve()
layout = json.loads(layout_path.read_text())
assert layout['kind'] == a.kind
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


# Review configuration is independent evidence, not imported from the builder.
check('Saved source has no review proxies', not any(o.name.startswith('REVIEW') for o in objects))
lo = [min(m['lo'][i] for m in meshes.values()) for i in range(3)]
hi = [max(m['hi'][i] for m in meshes.values()) for i in range(3)]
check('Fixed near hardware within 6x6 m plot', all(lo[i] >= -3.002 and hi[i] <= 3.002 for i in (0, 2)), {'min': lo, 'max': hi})
check('Maximum height respected', hi[1] <= layout['height_max']+.002, hi[1])
for route in layout['routes']:
    for i, (start, end) in enumerate(zip(route['points'], route['points'][1:])):
        walk(route['label']+' segment %d'%i, start, end, route.get('facing','north'))
for pose in layout.get('poses', []):
    body(pose['label'], pose['feet'], pose['facing'], standing=True)
for control in layout['controls']:
    body(control['label'], control['feet'], control['facing'], standing=True)
    service_reach(control['label'], control['feet'], control['prefix'], control['facing'], allow_crouch=control.get('allow_crouch',False))

# Aisle verification uses an actual .8m-wide volume over the walking-floor span,
# not the distance between decorative rail centre lines. Toe boards, gates and
# fixtures are included. Floor support is sampled separately across its width.
def clear_volume(label, lower, upper):
    corners=[Vector((x,y,z)) for x in (lower[0],upper[0]) for y in (lower[1],upper[1]) for z in (lower[2],upper[2])]
    tree=BVHTree.FromPolygons(corners,box_faces)
    hits=[]
    for name,m in meshes.items():
        if not all(min(upper[i],m['hi'][i])-max(lower[i],m['lo'][i])>.001 for i in range(3)):continue
        contained=any(all(lower[i]+.001<v[i]<upper[i]-.001 for i in range(3)) for v in m['vs'])
        if tree.overlap(m['tree']) or contained or inside(tuple((lower[i]+upper[i])/2 for i in range(3)),m['tree']):hits.append(name)
    check(label+': actual clear volume',not hits,hits)
for aisle in layout['aisles']:
    lower,upper=aisle['min'],aisle['max']
    horizontal=aisle.get('width_axis',2)
    check(aisle['label']+': width at least .8 m',upper[horizontal]-lower[horizontal]>=.7999,upper[horizontal]-lower[horizontal])
    check(aisle['label']+': headroom at least 1.84 m',upper[1]-lower[1]>=1.7599)
    clear_volume(aisle['label'],lower,upper)
    floor_y=lower[1]-.08; misses=[]
    nx=max(1,math.ceil((upper[0]-lower[0])/.15));nz=max(1,math.ceil((upper[2]-lower[2])/.15))
    for ix in range(nx+1):
        for iz in range(nz+1):
            xx=lower[0]+(upper[0]-lower[0])*ix/nx;zz=lower[2]+(upper[2]-lower[2])*iz/nz
            supported=abs(floor_y)<.001
            for m in meshes.values():
                hit,normal,_,_=m['tree'].ray_cast(Vector((xx,floor_y+.025,zz)),Vector((0,-1,0)),.06)
                if hit is not None and abs(hit.y-floor_y)<=.012 and abs(normal.y)>=.7:supported=True;break
            if not supported:misses.append((xx,zz))
    check(aisle['label']+': full aisle floor support',not misses,misses)

# Verify the physically modeled torque path reaches both docking faces without
# missing axial segments. This checks axis/extent, not operating torque ratings.
intervals=[]
for item in layout['torque_parts']:
    parts=selected(item['prefix'])
    check(item['prefix']+': torque geometry exists',bool(parts))
    for name,m in parts:
        if item.get('axis_check',True):
            cy=(m['lo'].y+m['hi'].y)/2;cz=(m['lo'].z+m['hi'].z)/2
            check(name+': centred on shaft axis',abs(cy-1.05)<.003 and abs(cz)<.003,{'y':cy,'z':cz})
        intervals.extend((m['lo'].x,m['hi'].x) for _ in [0])
intervals.sort(); reach=-3.;gaps=[]
for start,end in intervals:
    if start>reach+.003:gaps.append((reach,start))
    reach=max(reach,end)
if reach<2.997:gaps.append((reach,3.))
check('Torque path axial intervals continuous west to east',not gaps,gaps)

# Annular bearing bore rings must be centered and genuinely hollow. Cast feet/
# split-cap bolts are intentionally separate selectors, never called bores.
for bore in layout['bearing_bores']:
    parts=selected(bore['prefix'])
    check(bore['prefix']+': actual bore ring exists',bool(parts))
    for name,m in parts:
        centre=[(m['lo'][i]+m['hi'][i])/2 for i in range(3)]
        radial=[math.hypot(v.y-1.05,v.z) for v in m['vs']]
        check(name+': bearing axis aligned',abs(centre[0]-bore['x'])<.003 and abs(centre[1]-1.05)<.003 and abs(centre[2])<.003,centre)
        check(name+': bore clears shaft without solid cap',min(radial)>=bore['shaft_radius']-.001,min(radial))
        axis_origin=Vector((m['lo'].x-.02,1.05,0))
        hit=m['tree'].ray_cast(axis_origin,Vector((1,0,0)),m['hi'].x-m['lo'].x+.04)[0]
        check(name+': bore open along actual axis',hit is None)

# Coverage proves guard axial spans around all rotating sections; mesh apertures
# and panel joints are additionally inspected visually (not a guarding standard).
for region in layout['guard_regions']:
    parts=[]
    for pfx in region['prefixes']:parts.extend(selected(pfx))
    spans=sorted((m['lo'].x,m['hi'].x) for _,m in parts)
    reach=region['x'][0];gaps=[]
    for start,end in spans:
        if end<reach:continue
        if start>reach+.006:gaps.append((reach,start))
        reach=max(reach,end)
    if reach<region['x'][1]-.006:gaps.append((reach,region['x'][1]))
    check(region['label']+': guard axial coverage',bool(parts) and not gaps,gaps)

# End-to-end distances between explicit mechanism meshes; used for lubrication
# connections and trip/brake joints, with design-scale contact tolerance.
for joint in layout.get('joins',[]):
    left,right=selected(joint['a']),selected(joint['b'])
    check(joint['label']+': both actual members exist',bool(left) and bool(right))
    if not left or not right:continue
    distance=0.0 if any(m['tree'].overlap(n['tree']) for _,m in left for _,n in right) else min((tree['tree'].find_nearest(v)[3] for _,m in left for v in m['vs'] for _,tree in right),default=1e9)
    check(joint['label']+': real mesh contact',distance<=joint.get('tolerance',.025),distance)

for relief in layout.get('reliefs',[]):
    clear_volume(relief['label'],relief['min'],relief['max'])

report={'kind':a.kind,'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'layout':str(layout_path),'layout_sha256':hashlib.sha256(layout_path.read_bytes()).hexdigest(),
        'collection':matches[0].name,'mesh_count':len(objects),'body_m':{'height':1.84,'shoulders':.50,'depth':.30},
        'method':'Saved near mesh BVH, containment, sole support, sampled body routes, actual reach and .8m aisle volume; measured shaft/bore/guard extents and selected mechanism joints. Rest pose only; not standards or performance certification.',
        'checks':checks,'poses':poses,'passed':all(c['passed'] for c in checks)}
out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'passed':report['passed'],'checks':len(checks),'failures':[c for c in checks if not c['passed']],'out':str(out)}))
sys.exit(0 if report['passed'] else 1)
