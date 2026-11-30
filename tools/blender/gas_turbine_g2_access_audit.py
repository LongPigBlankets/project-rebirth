"""Independent G2 gas-turbine saved-source geometry/access audit; run with blender -b --python ... --.

No source mutations or exports. Geometry comes from reopening the saved requested-LOD
collection. Route and mechanism coordinates are supplied in a separately reviewed layout JSON;
its hash is recorded. Every obstacle in the requested saved source LOD remains included. Exact selectors ignore Blender numeric uniqueness suffixes; do not encode those suffixes in layout selectors.
"""
import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

p = argparse.ArgumentParser()
p.add_argument('--blend', required=True)
p.add_argument('--kind', required=True, choices=['gas_turbine_g2'])
p.add_argument('--out', required=True)
p.add_argument('--lod', choices=('near','medium','far'), default='near')
p.add_argument('--layout', required=True)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
layout_path = Path(a.layout).resolve()
layout = json.loads(layout_path.read_text())
assert layout['kind'] == a.kind
assert layout.get('review_state') == 'ready_for_saved_source_audit', 'G2 layout must finish independent review before an audit can pass'
source = Path(a.blend).resolve()
bpy.ops.wm.open_mainfile(filepath=str(source))
# Hidden editable LODs retain stale world matrices until included in evaluation.
for collection in bpy.data.collections:
    if collection.name.endswith('_editable'):
        collection.hide_viewport = False
bpy.context.view_layer.update()
matches = [c for c in bpy.data.collections if c.name == a.kind + '_' + a.lod + '_editable']
assert len(matches) == 1, ('Expected one saved requested-LOD collection', [c.name for c in matches])
objects = [o for o in matches[0].all_objects if o.type == 'MESH']
assert objects, 'No editable mesh evidence'
checks = []
poses = []


def check(label, ok, detail=None):
    checks.append({'check': label, 'passed': bool(ok), 'detail': detail})


def godot(v):
    return Vector((v.x, v.z, -v.y))


meshes = {}
empty_meshes = []
for ob in objects:
    mesh = ob.data
    mesh.calc_loop_triangles()
    if not mesh.vertices or not mesh.loop_triangles:
        # A full-face Boolean opening may leave a named empty wall object.
        # Record it, but never construct a phantom obstacle/bounding box.
        # Required member selectors still fail if no physical mesh remains.
        empty_meshes.append(ob.name)
        continue
    vs = [godot(ob.matrix_world @ v.co) for v in mesh.vertices]
    lo = Vector(tuple(min(v[i] for v in vs) for i in range(3)))
    hi = Vector(tuple(max(v[i] for v in vs) for i in range(3)))
    meshes[ob.name] = {'vs': vs, 'lo': lo, 'hi': hi,
                       'tree': BVHTree.FromPolygons(vs, [tuple(t.vertices) for t in mesh.loop_triangles], all_triangles=True)}


def selected(prefix):
    return [(name, m) for name, m in meshes.items() if (re.sub(r'\.\d{3,}$','',name) == prefix[1:] if prefix.startswith('=') else name.startswith(prefix))]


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
        if (re.sub(r'\.\d{3,}$','',name) == target_prefix[1:] if target_prefix.startswith('=') else name.startswith(target_prefix)):
            continue
        hit, _, _, dist = mesh['tree'].ray_cast(shoulder, direction, max(distance-.035, .001))
        if hit is not None and dist < distance-.035:
            blockers.append(name)
    check(label + ': reach line unobstructed', not blockers, blockers)


# Independent layout expectations are reviewed separately from the builder.
check('Saved source contains no review proxies', not any(o.name.startswith('REVIEW') for o in objects))
lo=[min(m['lo'][i] for m in meshes.values()) for i in range(3)]
hi=[max(m['hi'][i] for m in meshes.values()) for i in range(3)]
check('Fixed hardware inside 8x6 plot',lo[0]>=-4.002 and hi[0]<=4.002 and lo[2]>=-3.002 and hi[2]<=3.002,{'min':lo,'max':hi})
check('Maximum height respected',hi[1]<=layout['height_max']+.002,hi[1])

def clear_volume(label,lower,upper):
    corners=[Vector((x,y,z)) for x in (lower[0],upper[0]) for y in (lower[1],upper[1]) for z in (lower[2],upper[2])]
    tree=BVHTree.FromPolygons(corners,box_faces);hits=[]
    for name,m in meshes.items():
        if not all(min(upper[i],m['hi'][i])-max(lower[i],m['lo'][i])>.001 for i in range(3)):continue
        contained=any(all(lower[i]+.001<v[i]<upper[i]-.001 for i in range(3)) for v in m['vs'])
        if tree.overlap(m['tree']) or contained or inside(tuple((lower[i]+upper[i])/2 for i in range(3)),m['tree']):hits.append(name)
    check(label+': clear physical volume',not hits,hits)

for route in layout['routes']:
    check(route['label']+': continuous route specified',len(route['points'])>=2)
    for i,(start,end) in enumerate(zip(route['points'],route['points'][1:])):
        walk(route['label']+' segment %d'%i,start,end,route.get('facing','north'))
for pose in layout.get('poses',[]):body(pose['label'],pose['feet'],pose['facing'],standing=True)
for control in layout['controls']:
    body(control['label'],control['feet'],control['facing'],standing=True)
    service_reach(control['label'],control['feet'],control['prefix'],control['facing'],allow_crouch=control.get('allow_crouch',False))
for aisle in layout['aisles']:
    lower,upper=aisle['min'],aisle['max'];width_axis=aisle.get('width_axis',0)
    check(aisle['label']+': .8m minimum clear width',upper[width_axis]-lower[width_axis]>=.7999)
    check(aisle['label']+': standing headroom',upper[1]-lower[1]>=1.7599)
    clear_volume(aisle['label'],lower,upper)
    floor_y=lower[1]-.08;misses=[]
    nx=max(1,math.ceil((upper[0]-lower[0])/.15));nz=max(1,math.ceil((upper[2]-lower[2])/.15))
    for ix in range(nx+1):
        for iz in range(nz+1):
            xx=lower[0]+(upper[0]-lower[0])*ix/nx;zz=lower[2]+(upper[2]-lower[2])*iz/nz
            supported=abs(floor_y)<.001
            for m in meshes.values():
                hit,normal,_,_=m['tree'].ray_cast(Vector((xx,floor_y+.025,zz)),Vector((0,-1,0)),.06)
                if hit is not None and abs(hit.y-floor_y)<=.012 and abs(normal.y)>=.7:supported=True;break
            if not supported:misses.append((xx,zz))
    check(aisle['label']+': actual floor supports complete aisle',not misses,misses)

# Discrete stair transfer: raise torso over the supporting lower foot, advance,
# then prove actual supported landing. This does not pretend steps are a ramp.
for stair in layout.get('stairs',[]):
    stops=stair['stops'];facing=stair['facing']
    for i,(start,end) in enumerate(zip(stops,stops[1:])):
        rise=end[1]-start[1];run=math.hypot(end[0]-start[0],end[2]-start[2])
        check(stair['label']+' step%d  consistent rise/going'%i,abs(rise-stair.get('rise',.15))<.003 and abs(run-stair.get('going',.30))<=.02,{'rise':rise,'run':run})
        for k in range(6):body(stair['label']+' step%d lift%d'%(i,k),(start[0],start[1]+rise*k/5,start[2]),facing)
        for k in range(12):body(stair['label']+' step%d forward%d'%(i,k),(start[0]+(end[0]-start[0])*k/11,end[1],start[2]+(end[2]-start[2])*k/11),facing)
        body(stair['label']+' step%d landing'%i,end,facing,standing=True)


# Explicit fixed-ladder climb and dismount. Bodies stay on the climbing side
# of the receiving deck; the transfer is swept through its actual guard opening.
for ladder in layout.get('ladders', []):
    label=ladder['label'];facing=ladder['facing'];base=ladder['bottom'];top=ladder['top']
    start=ladder['climb_position'];rungs=selected(ladder['rung_prefix'])
    body(label+': supported initial climbing stance',(start[0],base,start[2]),facing,standing=True)
    check(label+': actual rungs exist',len(rungs)>=2,len(rungs))
    levels=sorted((m['lo'][1]+m['hi'][1])/2 for _,m in rungs)
    check(label+': first rung reachable',bool(levels) and -.001<=levels[0]-base<=.30,levels[0]-base if levels else None)
    check(label+': rung spacing <= .32m',bool(levels) and all(b-a<=.32 for a,b in zip(levels,levels[1:])),levels)
    check(label+': no rung above receiving floor',bool(rungs) and all(m['hi'][1]<=top-.025 for _,m in rungs))
    width_axis=0 if facing in ('north','south') else 2
    check(label+': usable rung width >= .50m',bool(rungs) and all(m['hi'][width_axis]-m['lo'][width_axis]>=.50 for _,m in rungs))
    holds=selected(ladder['handhold_prefix'])
    check(label+': handholds extend .90m over floor',len(holds)>=2 and all(m['hi'][1]>=top+.89 for _,m in holds))
    count=max(1,math.ceil((top-base)/.08))
    for i in range(count+1):body(label+' climb%d'%i,(start[0],base+(top-base)*i/count,start[2]),facing)
    for i,(p0,p1) in enumerate(zip(ladder['exit_points'],ladder['exit_points'][1:])):
        n=max(1,math.ceil((Vector(p1)-Vector(p0)).length/.04))
        for j in range(n+1):body(label+' dismount%d/%d'%(i,j),tuple(p0[k]+(p1[k]-p0[k])*j/n for k in range(3)),facing)
    body(label+' receiving stance',ladder['exit_points'][-1],facing,standing=True)

# Axis checks use real shaft/coupling meshes. The enclosed reduction intentionally
# has distinct input/output axes; no diagonal pseudo-shaft is accepted.
def spans(parts,axis):return sorted((m['lo'][axis],m['hi'][axis]) for _,m in parts)
def continuous(label,parts,axis,start,end,tol=.004):
    reach=start;gaps=[]
    for lower,upper in spans(parts,axis):
        if upper<reach:continue
        if lower>reach+tol:gaps.append((reach,lower))
        reach=max(reach,upper)
    if reach<end-tol:gaps.append((reach,end))
    check(label+': continuous axial coverage',bool(parts) and not gaps,gaps)
for shaft in layout.get('shafts',[]):
    parts=[]
    for prefix in shaft['prefixes']:parts.extend(selected(prefix))
    check(shaft['label']+': real shaft meshes exist',bool(parts))
    axis=shaft.get('axis',0)
    for name,m in parts:
        center=[(m['lo'][i]+m['hi'][i])/2 for i in range(3)]
        check(name+': shaft axis aligned',all(abs(center[i]-shaft['center'][i])<.003 for i in range(3) if i!=axis),center)
    continuous(shaft['label'],parts,axis,shaft['start'],shaft['end'])
for ring in layout.get('bores',[]):
    parts=selected(ring['prefix']);axis=ring['axis'];center=Vector(ring['center']);others=[i for i in range(3) if i!=axis]
    check(ring['label']+': actual open fitting exists',bool(parts))
    for name,m in parts:
        radii=[math.sqrt(sum((v[i]-center[i])**2 for i in others)) for v in m['vs']]
        check(name+': bore radius clears shaft',min(radii)>=ring['minimum_radius']-.001,min(radii))
        direction=Vector((0,0,0));direction[axis]=1;origin=center.copy();origin[axis]=m['lo'][axis]-.02
        check(name+': axial hole is open',m['tree'].ray_cast(origin,direction,m['hi'][axis]-m['lo'][axis]+.04)[0] is None)
for expected in layout.get('part_bounds',[]):
    parts=selected(expected['prefix']);check(expected['label']+': named mesh exists',bool(parts))
    if parts:
        lower=[min(m['lo'][i] for _,m in parts) for i in range(3)];upper=[max(m['hi'][i] for _,m in parts) for i in range(3)]
        check(expected['label']+': independent expected envelope',all(lower[i]>=expected['min'][i]-.003 and upper[i]<=expected['max'][i]+.003 for i in range(3)),{'min':lower,'max':upper})

def mesh_distance(m,n):
    if m['tree'].overlap(n['tree']):return 0.
    return min([n['tree'].find_nearest(v)[3] for v in m['vs']]+[m['tree'].find_nearest(v)[3] for v in n['vs']])
for joint in layout.get('joins',[]):
    lhs=selected(joint['a']);rhs=[]
    for prefix in joint['b'] if isinstance(joint['b'],list) else [joint['b']]:rhs.extend(selected(prefix))
    check(joint['label']+': actual members exist',bool(lhs) and bool(rhs))
    distances=[{'part':name,'distance':min((mesh_distance(m,n) for _,n in rhs),default=999)} for name,m in lhs]
    check(joint['label']+': every selected member contacts support/connection',bool(distances) and all(d['distance']<=joint.get('tolerance',.004) for d in distances),distances)
# A circuit chain uses independently named pieces in process order. Each join
# is tested on actual saved surfaces; a label alone never establishes a path.
for circuit in layout.get('circuit_chains',[]):
    chain=circuit['members']
    check(circuit['label']+': complete ordered chain specified',len(chain)>=2)
    for i,(left,right) in enumerate(zip(chain,chain[1:])):
        lhs=selected(left);rhs=selected(right)
        check(circuit['label']+' join%d: actual members exist'%i,bool(lhs) and bool(rhs),[left,right])
        distance=min((mesh_distance(m,n) for _,m in lhs for _,n in rhs),default=999)
        check(circuit['label']+' join%d: actual contact'%i,distance<=circuit.get('tolerance',.004),distance)

for pair in layout.get('separations',[]):
    lhs=selected(pair['a']);rhs=[]
    for prefix in pair['b'] if isinstance(pair['b'],list) else [pair['b']]:rhs.extend(selected(prefix))
    hits=[]
    for name,m in lhs:
        for other,n in rhs:
            if not all(min(m['hi'][i],n['hi'][i])-max(m['lo'][i],n['lo'][i])>.0005 for i in range(3)):continue
            if m['tree'].overlap(n['tree']):hits.append([name,other])
    check(pair['label']+': actual physical clearance',bool(lhs) and bool(rhs) and not hits,hits)
for ray in layout.get('clear_rays',[]):
    origin=Vector(ray['start']);end=Vector(ray['end']);direction=(end-origin).normalized();distance=(end-origin).length;hits=[];parts=[]
    for prefix in ray['obstacle_prefixes']:parts.extend(selected(prefix))
    for name,m in parts:
        if m['tree'].ray_cast(origin,direction,distance)[0] is not None:hits.append(name)
    check(ray['label']+': intended passage open',bool(parts) and not hits,hits)
for count in layout.get('lod_counts',[]):
    for lod in ('near','medium','far'):
        col=bpy.data.collections.get(a.kind+'_'+lod+'_editable')
        found=[o.name for o in col.all_objects if o.type=='MESH' and o.name.startswith(count['prefix'])] if col else []
        check(lod+'/'+count['label'],len(found)==count['expected'],found)

report={'kind':a.kind,'lod':a.lod,'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'layout':str(layout_path),'layout_sha256':hashlib.sha256(layout_path.read_bytes()).hexdigest(),'mesh_count':len(meshes),'source_mesh_count':len(objects),'empty_boolean_meshes':empty_meshes,'body_m':{'height':1.84,'shoulders':.50,'depth':.30},'method':'Saved-source actual mesh body, foot, reach, stair and fixed-ladder transition tests; real shaft/bore, guarded passage, fluid/support joins and named LOD members. Rest pose only, not an operating or structural certification.','checks':checks,'poses':poses,'passed':all(c['passed'] for c in checks)}
out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'passed':report['passed'],'checks':len(checks),'failures':[c for c in checks if not c['passed']],'out':str(out)}));sys.exit(0 if report['passed'] else 1)
