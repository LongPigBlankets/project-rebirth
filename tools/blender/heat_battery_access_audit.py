"""Independent heat-battery saved-source geometry/access audit; run with blender -b --python ... --.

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
p.add_argument('--kind', required=True, choices=['heat_battery_g1','heat_battery_g2','heat_battery_g3','heat_battery_g4'])
p.add_argument('--out', required=True)
p.add_argument('--lod', choices=('near','medium','far'), default='near')
p.add_argument('--layout', required=True)
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
layout_path = Path(a.layout).resolve()
layout = json.loads(layout_path.read_text())
assert layout['kind'] == a.kind
assert layout.get('review_state') == 'ready_for_saved_source_audit', 'Heat-battery layout must finish independent review before an audit can pass'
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
    """Near LOD: area-sample each sole on actual grating, not its bounding box.

    Ordinary grating gaps may miss rays. Require several supported samples and
    contacts both ahead/behind the foot centre; record contact fractions. LOD
    simplification is explicitly not interpreted as physical walking grating.
    """
    if a.lod != 'near':
        return
    x, y, z = pos
    if abs(y) <= .001:
        check(label + ': ground stance on terrain Y0', True)
        return
    findings=[]
    directions=('north','east') if facing=='turn' else (facing,)
    for direction in directions:
        for side in (-1,1):
            contacts=[]
            for iw in range(7):
                width=-.06+iw*.02
                for idp in range(15):
                    depth=-.14+idp*.02
                    across=side*.11+width
                    xx,zz=(x+depth,z+across) if direction in ('west','east') else (x+across,z+depth)
                    for m in meshes.values():
                        if not (m['lo'][0]-.001 <= xx <= m['hi'][0]+.001 and m['lo'][2]-.001 <= zz <= m['hi'][2]+.001):continue
                        hit,normal,_,_=m['tree'].ray_cast(Vector((xx,y+.025,zz)),Vector((0,-1,0)),.06)
                        if hit is not None and abs(hit.y-y)<=.012 and abs(normal.y)>=.7:
                            contacts.append((width,depth));break
            supported=len(contacts)>=7 and any(d<=-.04 for _,d in contacts) and any(d>=.04 for _,d in contacts)
            findings.append({'direction':direction,'foot':side,'hits':len(contacts),'samples':105,'supported':supported})
    check(label + ': actual grating supports both sole areas',all(f['supported'] for f in findings),findings)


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
for label,parts,tolerance in (
    ('Fixed process hardware inside 8x8 plot',[(n,m) for n,m in meshes.items() if not n.startswith('PortFitting_')],.002),
    ('Standard PortFitting edge allowance .02m',[(n,m) for n,m in meshes.items() if n.startswith('PortFitting_')],.02),
):
    check(label+': actual members present',bool(parts))
    if parts:
        lower=[min(m['lo'][i] for _,m in parts) for i in range(3)]
        upper=[max(m['hi'][i] for _,m in parts) for i in range(3)]
        check(label,lower[0]>=-4-tolerance and upper[0]<=4+tolerance and lower[2]>=-4-tolerance and upper[2]<=4+tolerance,{'min':lower,'max':upper,'existing_edge_tolerance_m':tolerance})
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
    check(aisle['label']+': .9m minimum clear width',upper[width_axis]-lower[width_axis]>=.8999)
    check(aisle['label']+': standing headroom',upper[1]-lower[1]>=1.7599)
    clear_volume(aisle['label'],lower,upper)
    # Walking routes separately sample real near grating soles. Here prove
    # declared aisle support extents at every LOD, without pretending its AABB
    # is a solid floor. Actual routes and body sweeps remain independent.
    support=[]
    for prefix in aisle.get('support_prefixes',[]):support.extend(selected(prefix))
    check(aisle['label']+': named physical floor/support exists',bool(support))
    if support:
        floor_y=lower[1]-.08
        sx0=min(m['lo'][0] for _,m in support);sx1=max(m['hi'][0] for _,m in support)
        sz0=min(m['lo'][2] for _,m in support);sz1=max(m['hi'][2] for _,m in support)
        check(aisle['label']+': support assembly bounds cover aisle',sx0<=lower[0]+.003 and sx1>=upper[0]-.003 and sz0<=lower[2]+.003 and sz1>=upper[2]-.003)
        check(aisle['label']+': floor top matches walking elevation',any(abs(m['hi'][1]-floor_y)<=.012 for _,m in support))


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
    # Owner-requested forward-facing climb: infer the real vertical rung plane,
    # then prove the receiving route is normal to it rather than a side dismount.
    normal_axis=2 if width_axis==0 else 0
    normal_sign={'east':1,'west':-1,'south':1,'north':-1}[facing]
    centres=[[(m['lo'][j]+m['hi'][j])/2 for j in range(3)] for _,m in rungs]
    plane=sum(c[normal_axis] for c in centres)/len(centres) if centres else 0
    lateral=sum(c[width_axis] for c in centres)/len(centres) if centres else 0
    check(label+': measured vertical rung plane matches facing',bool(rungs) and all(abs(c[normal_axis]-plane)<.003 and abs(c[width_axis]-lateral)<.003 for c in centres) and all(m['hi'][normal_axis]-m['lo'][normal_axis]<.08 for _,m in rungs),{'axis':normal_axis,'plane':plane,'lateral_centre':lateral})
    check(label+': body starts on climbing side',normal_sign*(start[normal_axis]-plane)<=-.18)
    exits=ladder['exit_points']
    check(label+': straight forward exit normal to rung plane',len(exits)>=2 and all(abs(v[width_axis]-lateral)<=.015 and abs(v[1]-top)<=.003 for v in exits) and all(normal_sign*(q[normal_axis]-p[normal_axis])>=-.001 for p,q in zip(exits,exits[1:])) and normal_sign*(exits[-1][normal_axis]-plane)>=.30,exits)
    check(label+': exit begins at actual climb centreline',len(exits)>0 and abs(exits[0][normal_axis]-start[normal_axis])<.003 and abs(exits[0][width_axis]-start[width_axis])<.003)
    floors=[]
    for prefix in ladder['receiving_floor_prefixes']:floors.extend(selected(prefix))
    check(label+': actual forward receiving floor exists',bool(floors))
    if floors:
        front=min(m['lo'][normal_axis] for _,m in floors) if normal_sign>0 else max(m['hi'][normal_axis] for _,m in floors)
        gap=normal_sign*(front-plane)
        check(label+': rung-to-floor transfer gap <= .32m',-.015<=gap<=.32,{'plane':plane,'leading_floor_edge':front,'gap':gap})
    holds=selected(ladder['handhold_prefix'])
    check(label+': handholds extend .90m over floor',len(holds)>=2 and all(m['hi'][1]>=top+.89 for _,m in holds))
    left=[m for _,m in holds if (m['lo'][width_axis]+m['hi'][width_axis])/2<lateral]
    right=[m for _,m in holds if (m['lo'][width_axis]+m['hi'][width_axis])/2>lateral]
    opening=min((m['lo'][width_axis] for m in right),default=-999)-max((m['hi'][width_axis] for m in left),default=999)
    check(label+': straight exit opening between real handholds >= .50m',bool(left) and bool(right) and opening>=.50,opening)
    count=max(1,math.ceil((top-base)/.08))
    for i in range(count+1):body(label+' climb%d'%i,(start[0],base+(top-base)*i/count,start[2]),facing)
    for i,(p0,p1) in enumerate(zip(ladder['exit_points'],ladder['exit_points'][1:])):
        n=max(1,math.ceil((Vector(p1)-Vector(p0)).length/.04))
        for j in range(n+1):body(label+' dismount%d/%d'%(i,j),tuple(p0[k]+(p1[k]-p0[k])*j/n for k in range(3)),facing)
    body(label+' receiving stance',ladder['exit_points'][-1],facing,standing=True)

# Guardrail height is the owner's explicit aesthetic revision. Ladder handhold
# height remains separately checked above and is not halved by this rule.
for guard in layout.get('guardrails',[]):
    parts=selected(guard['prefix']);check(guard['label']+': actual horizontal rails exist',len(parts)>=2)
    heights=[(m['lo'][1]+m['hi'][1])/2-guard['floor'] for _,m in parts]
    check(guard['label']+': owner half-height rails .265/.525m',bool(heights) and all(min(abs(h-.265),abs(h-.525))<.004 for h in heights) and any(abs(h-.525)<.004 for h in heights),heights)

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

report={'kind':a.kind,'lod':a.lod,'source':str(source),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'layout':str(layout_path),'layout_sha256':hashlib.sha256(layout_path.read_bytes()).hexdigest(),'mesh_count':len(meshes),'source_mesh_count':len(objects),'empty_boolean_meshes':empty_meshes,'body_m':{'height':1.84,'shoulders':.50,'depth':.30},'foot_support_scope':'Near: 105 actual surface rays per sole, >=7 distributed contacts including fore/aft; medium/far: physical assembly envelope only, simplified grate holes are not a foot-support simulation.','audit_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'method':'Saved-source actual mesh body, foot, reach, stair and fixed-ladder transition tests; real shaft/bore, guarded passage, fluid/support joins and named LOD members. Rest pose only, not an operating or structural certification.','checks':checks,'poses':poses,'passed':all(c['passed'] for c in checks)}
out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'passed':report['passed'],'checks':len(checks),'failures':[c for c in checks if not c['passed']],'out':str(out)}));sys.exit(0 if report['passed'] else 1)
