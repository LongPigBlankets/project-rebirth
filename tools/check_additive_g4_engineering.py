"""Measure routes and operating poses on the G4 editable meshes at every exported detail level."""
import json
import math
import sys
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

folder=Path(sys.argv[-1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(folder/'additive_works_g4.blend'))
for col in bpy.data.collections:
    if col.name.endswith('_editable'):col.hide_viewport=False
bpy.context.view_layer.update()

def part(obj):
    return obj.name.split('.')[0]

def bounds(points):
    return [tuple(fn(p[i] for p in points) for i in range(3)) for fn in (min,max)]

def overlaps(a,b):
    return all(a[0][i]<=b[1][i] and a[1][i]>=b[0][i] for i in range(3))

def inside(p,tree):
    pos,normal,_,distance=tree.find_nearest(p)
    return pos is not None and distance>.0001 and (p-pos).dot(normal)<-.0001

def encloses(a,b):
    return all(a[0][i]<=b[0][i] and b[1][i]<=a[1][i] for i in range(3))

class Mesh:
    def __init__(self,points,faces):
        self.pts,self.faces=points,faces
        self.box=bounds(points)
        self.tree=BVHTree.FromPolygons(points,faces)
    def hits(self,b):
        if not overlaps(self.box,b.box):return False
        return bool(self.tree.overlap(b.tree) or
                    (encloses(self.box,b.box) and inside(b.pts[0],self.tree)) or
                    (encloses(b.box,self.box) and inside(self.pts[0],b.tree)))
    def moved(self,matrix):
        return Mesh([matrix@p for p in self.pts],self.faces)

def rotate(pivot,axis,angle):
    p=Vector(pivot)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(angle),4,axis) @ Matrix.Translation(-p)

def poses():
    lower=Matrix.Translation((0,0,-.255))
    for i in range(26):
        yield 'column',{'BuildColumn': Matrix.Translation((0,0,-.255*i/25))}
    for i in range(66):
        yield 'rake',{'BuildColumn':lower,'Rake':rotate((-2.02,.75,2.244),'Z',2*i)}
    for deg in range(0,181,2):
        yield 'transfer',{'HandlingArm':rotate((.13,-.48,1.20),'Z',deg)}
    for i in range(36):
        a=math.radians(10*i)
        yield 'sieve',{'SieveDeck':Matrix.Translation((.003*math.cos(a),.003*math.sin(a),0))}
        yield 'turbo',{'TurboPump':rotate((-2.02,1.45,2.08),'Y',10*i)}

# Contacts are permitted only on the connector, mounting device or bushing specified for that route.
allowed={
 'Route_Cyclone_riser':{'Blast_extract_socket','Cyclone_inlet'},
 'Route_Arm_dress':{'Robot_output_gland','Gripper_gland'},
 'Route_Foreline':{'Foreline_outlet','Foreline_intake','Foreline_union'},
 'Route_HV':{'HV_bushing_gland','Beam_feedthrough'},
 'Route_Feed_gas_area__backfill_argon':{'Regulator','PortFitting_gas_area__backfill_argon_in_band'},
 'Route_Feed_gas_area__cooling_helium':{'Regulator','PortFitting_gas_area__cooling_helium_in_band'},
 'Route_Argon':{'Regulator','Receiver_inlet'},
 'Route_Helium':{'Regulator','Helium_coupling'},
 'Route_Backfill':{'Purge_receiver','Backfill_nozzle'},
 'Route_Powder_dock':{'Powder_dock','Powder_inlet'},
}
elastic={('Sieve_foot','Sieve_elastomer'),('Vibratory_sieve','Sieve_flexible_seal')}
results={};bad=set()
for lod in ('near','medium','far'):
    collection=bpy.data.collections['additive_works_g4_'+lod+'_editable']
    mesh={o:Mesh([o.matrix_world@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for o in collection.objects if o.type=='MESH'}
    groups={o:o.get('assembly','Static') for o in mesh}
    routes={}
    for obj,m in mesh.items():
        route=part(obj)
        if not route.startswith('Route_'):continue
        hits={part(other) for other,b in mesh.items() if obj!=other and m.hits(b)}
        routes[route]=sorted(hits)
        for unexpected in hits-allowed[route]:bad.add((lod,'route',route,unexpected))
    assert set(routes)==set(allowed)
    bands=Counter()
    # Broad-phase sweep volumes avoid repeated checks against remote rooms and decorative fittings.
    neighborhood={}
    for group in set(groups.values())-{'Static'}:
        participants=[o for o,g in groups.items() if g==group]
        a,b=bounds([Vector(v) for o in participants for v in mesh[o].box])
        margin={'Rake':1.8,'BuildColumn':.30,'HandlingArm':2.5,'SieveDeck':.01,'TurboPump':.61}[group]
        swept=(tuple(x-margin for x in a),tuple(x+margin for x in b))
        neighborhood[group]=[o for o,g in groups.items() if g!=group and (g!='Static' or overlaps(mesh[o].box,swept))]
    for phase,transforms in poses():
        bands[phase]+=1
        moved={o:mesh[o].moved(transforms[g]) for o,g in groups.items() if g in transforms}
        for obj,m in moved.items():
            for other in neighborhood[groups[obj]]:
                if (part(obj),part(other)) in elastic:continue
                if m.hits(moved.get(other,mesh[other])):bad.add((lod,phase,part(obj),part(other)))
    def indices(label):
        return [g for o,g in mesh.items() if part(o)==label]
    blade=min(g.box[0][2] for g in indices('Rake_blade'))
    bed=max(g.box[1][2] for g in indices('Bed_rim'))
    lowered=max(g.box[1][2] for g in indices('Sintered_lug'))-.255
    jaw_floor=min(g.box[0][2] for g in indices('Gripper_jaw'))
    nest_top=max(g.box[1][2] for g in indices('Nest_locator'))
    assert blade>bed and blade>lowered and jaw_floor>nest_top
    jaw_xy=sum((Vector((g.box[0][0]+g.box[1][0],g.box[0][1]+g.box[1][1],0))*.5 for g in indices('Gripper_jaw')),Vector())/2
    stations=[Vector(((g.box[0][0]+g.box[1][0])/2,(g.box[0][1]+g.box[1][1])/2,0)) for g in indices('Transfer_nest')]
    for angle in (0,90,180):
        target=rotate((.13,-.48,0),'Z',angle)@jaw_xy
        assert min((target-seat).length for seat in stations)<.002
    # A clear human-sized envelope above every tread and at both intermediate transitions.
    access=[]
    for x,z0,z1,y0,y1,n in [(-2.52,2.89,1.71,.21,1.16,5),(3.27,2.88,1.02,.21,1.62,8),(3.27,.48,-1.89,1.62,3.75,11)]:
        access.extend((x,z0+(i+.5)*(z1-z0)/n,y0+(i+1)*(y1-y0)/n) for i in range(n))
    access.extend([(-2.52,1.51,1.16),(3.27,.75,1.62),(3.27,-2.12,3.75)])
    for x,z,y in access:
        # The first 20 cm allow for toes below the body envelope on the next riser.
        pts=[Vector((x+.17*math.cos(k*math.tau/12),-z+.145*math.sin(k*math.tau/12),y+h)) for h in (.22,1.67) for k in range(12)]
        faces=[tuple(reversed(range(12))),tuple(range(12,24))]+[(k,(k+1)%12,12+(k+1)%12,12+k) for k in range(12)]
        probe=Mesh(pts,faces)
        for o,g in mesh.items():
            if probe.hits(g):bad.add((lod,'stair clearance','body envelope',part(o)))
    results[lod]={'routes':routes,'pose_samples':dict(bands),'stair_and_landing_samples':len(access),'blade_to_bed_mm':round((blade-bed)*1000,2),'blade_to_lowered_build_mm':round((blade-lowered)*1000,2),'jaw_to_locator_mm':round((jaw_floor-nest_top)*1000,2),'aligned_transfer_stations':3}
report={'asset':'additive_works_g4','scope':'Posed route meshes, solid containment and sampled kinematics of all five groups. Fixed connectors and identified elastic contacts are intentional.','lods':results,'unexpected_contacts':sorted(bad)}
(folder/'engineering-check.json').write_text(json.dumps(report,indent=2)+'\n')
print('Unexpected contacts:',len(bad),sorted({(phase,a,b) for lod,phase,a,b in bad}))
assert not bad,'See engineering-check.json'
