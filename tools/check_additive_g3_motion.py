"""Check the staged powder-bed machine's mechanical inspection cycle in background Blender."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

stage = Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(stage / 'additive_works_g3.blend'))
for collection in bpy.data.collections:
    if collection.name.endswith('_editable'):
        collection.hide_viewport = False
bpy.context.view_layer.update()

def bounds(points):
    return tuple(min(p[i] for p in points) for i in range(3)), tuple(max(p[i] for p in points) for i in range(3))

def overlap(a, b):
    return all(a[1][i] >= b[0][i] and b[1][i] >= a[0][i] for i in range(3))

def inside(point, tree):
    nearest, normal, _, distance = tree.find_nearest(point)
    return nearest is not None and distance > .0001 and (point-nearest).dot(normal) < -.0001

def collides(pts, faces, a, geom):
    other_pts, other_faces, b, other_tree = geom
    if not overlap(a,b):
        return False
    tree = BVHTree.FromPolygons(pts,faces)
    if tree.overlap(other_tree):
        return True
    # Solid containment can occur without any triangle-to-triangle crossing.
    def encloses(inner, outer):
        return all(outer[0][i] <= inner[0][i] and outer[1][i] >= inner[1][i] for i in range(3))
    return ((encloses(a,b) and inside(pts[0],other_tree)) or
            (encloses(b,a) and inside(other_pts[0],tree)))

def name(ob):
    return ob.name.split('.')[0]

def poses(blower_pivot):
    for i in range(25):
        t=i/24
        yield 'lower_build', {'BuildPiston':Vector((0,0,-.48*t))}
        yield 'raise_powder', {'BuildPiston':Vector((0,0,-.48)), 'DispenserPiston':Vector((0,0,-.27*(1-t)))}
    for i in range(91):
        yield 'spread', {'BuildPiston':Vector((0,0,-.48)), 'Recoater':Vector((1.78*i/90,0,0))}
    for i in range(36):
        angle=i*math.tau/36
        pivot=blower_pivot
        yield 'blower', {'GasBlower':Matrix.Translation(pivot) @ Matrix.Rotation(angle,4,'Y') @ Matrix.Translation(-pivot)}
        yield 'sieve', {'SieveDeck':Vector((.003*math.cos(angle),.003*math.sin(angle),0))}

report = {'scope':'Static inspection pose, piston strokes, sequenced spread, blower rotation and sieve orbit', 'lods':{}}
exceptions = set()
for lod in ('near','medium','far'):
    col=bpy.data.collections['additive_works_g3_'+lod+'_editable']
    geo={}
    for ob in col.objects:
        if ob.type!='MESH': continue
        pts=[ob.matrix_world @ v.co for v in ob.data.vertices]
        faces=[p.vertices[:] for p in ob.data.polygons]
        geo[ob]=(pts,faces,bounds(pts),BVHTree.FromPolygons(pts,faces))
    groups={ob:ob.get('assembly','Static') for ob in geo}
    counts={}
    hub=next(g for ob,g in geo.items() if name(ob)=='Impeller_eye')
    pivot=(Vector(hub[2][0])+Vector(hub[2][1]))*.5
    for phase, shifts in poses(pivot):
        counts[phase]=counts.get(phase,0)+1
        moving=[ob for ob in geo if groups[ob] in shifts]
        # Coarse cull with a swept margin, then transform both moving participants into the same pose.
        transforms={group: value if isinstance(value,Matrix) else Matrix.Translation(value) for group,value in shifts.items()}
        posed={}
        for ob in moving:
            m=transforms[groups[ob]]
            pts=[m@p for p in geo[ob][0]]
            posed[ob]=(pts,geo[ob][1],bounds(pts),None)
        for ob in moving:
            pts,faces,box,_=posed[ob]
            for other,rest in geo.items():
                if groups[other]==groups[ob]:continue
                # Rubber mounts and coupling cuffs are intentionally compressed by the sieve deck.
                if (name(ob),name(other)) in {('Sieve_mount_flange','Sieve_elastomer'),('Sieve_flex_spigot','Sieve_flex_cuff')}:continue
                g=posed.get(other,rest)
                if not overlap(box,g[2]):continue
                if g[3] is None:
                    g=(*g[:3],BVHTree.FromPolygons(g[0],g[1]))
                    posed[other]=g
                if collides(pts,faces,box,g):
                    exceptions.add((lod,phase,name(ob),name(other)))
    get=lambda prefix: [g[2] for ob,g in geo.items() if name(ob)==prefix]
    blade_bottom=get('Recoater_blade')[0][0][2]
    bed_top=get('Spread_powder')[0][1][2]
    printable=max(b[1][2] for b in get('Stepped_fused_blank'))-.48
    blade_to_bed=blade_bottom-bed_top
    work_clearance=blade_bottom-printable
    assert .0035 < blade_to_bed < .0045 and work_clearance > .014
    report['lods'][lod]={'sampled_poses':counts,'recoater_travel_m':1.78,
                         'build_stroke_m':.48,'dispenser_stroke_m':.27,
                         'blade_to_bed_mm':round(blade_to_bed*1000,2),
                         'blade_to_lowered_part_mm':round(work_clearance*1000,2),
                         'sieve_orbit_radius_mm':3}
report['interferences']=sorted(exceptions)
(stage/'motion-clearance.json').write_text(json.dumps(report,indent=2)+'\n')
print('Unexpected contacts:',len(exceptions),sorted(exceptions)[:15])
assert not exceptions,'See motion-clearance.json'
