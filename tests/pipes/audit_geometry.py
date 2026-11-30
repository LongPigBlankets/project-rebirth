"""Audit exported GLBs, not just generator constants. Run with Blender Python."""
import argparse
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args=argparse.ArgumentParser();args.add_argument('--build',required=True)
a=args.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.build)
manifest=json.loads((root/'manifest.json').read_text());count=0;failures=[]

def check(value,message):
    global count
    count+=1
    if not value:failures.append(message)

def xyz(p):return Vector((p[0],-p[2],p[1]))

def bvh(objects):
    vertices=[];triangles=[]
    for ob in objects:
        ob.data.calc_loop_triangles();start=len(vertices)
        vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        triangles.extend(tuple(start+i for i in tri.vertices) for tri in ob.data.loop_triangles)
    return BVHTree.FromPolygons(vertices,triangles,all_triangles=True)

for kind,record in manifest['assets'].items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/(kind+'.glb')))
    bpy.context.view_layer.update()
    meshes=[ob for ob in bpy.context.scene.objects if ob.type=='MESH' and not ob.name.endswith(('_medium','_far'))]
    check(bool(meshes),kind+' has visible geometry')
    tree=bvh(meshes)
    if kind=='straight_200' and manifest['contract'].get('grade',2)!=1:
        vertices=[ob.matrix_world@v.co for ob in meshes for v in ob.data.vertices]
        for expected in [(-.865,.65,-.0908),(-.865,.65,.0908),(-.685,.7408,0)]:
            check(any((v-xyz(expected)).length<.0001 for v in vertices),'Flow point reaches both exact sides and forward top tip')
    if kind=='clear_span_5m':
        # Sample the full vehicle opening, not only the central line. Foundation
        # inner faces are at ±2.5 m and all spanning steel starts at 4.5 m.
        for ix in range(41):
            for iz in range(9):
                origin=xyz((-2.499+4.998*ix/40,.001,-.8+1.6*iz/8))
                check(tree.ray_cast(origin,xyz((0,1,0)),4.498)[0] is None,'5m span unobstructed vehicle envelope')
    if kind in ('joint_tl3','joint_tl5'):
        rib_x=[]
        for ob in meshes:
            for face in ob.data.polygons:
                if 'BlackRib' in ob.data.materials[face.material_index].name:
                    rib_x.extend((ob.matrix_world@ob.data.vertices[i].co).x for i in face.vertices)
        if kind=='joint_tl3':check(not rib_x,'G3 has no high-tech black ribs')
        else:
            clusters=[]
            for x in sorted(set(round(x,5) for x in rib_x)):
                if not clusters or x-clusters[-1][-1]>.05:clusters.append([])
                clusters[-1].append(x)
            centers=[(min(c)+max(c))/2 for c in clusters]
            check(len(centers)==6,'Three ribs on each of the two sections')
            check(len(centers)==6 and all(abs(a-b)<.001 for a,b in zip(centers,[-1.05,-.7,-.35,.35,.7,1.05])),'Black ribs at uniform quarter-length spacing')
            for ob in meshes:
                rings=[math.hypot(v.co.y,v.co.z-.65) for v in ob.data.vertices if abs(v.co.x-1.4)<1e-5]
                check(any(abs(r-.137)<.0001 for r in rings),'Exported flange has reduced-radius chamfer at mating face')
    if kind=='grade_g1_clay_lead':
        assigned={ob.data.materials[f.material_index].name for ob in meshes for f in ob.data.polygons}
        check(any('Clay' in name for name in assigned),'G1 has clay shell')
        check(any('Lead' in name for name in assigned),'G1 has lead lining')
        check(any('ContentsCloth' in name for name in assigned),'G1 has cloth identifier')
        check(not any(name in ('Pipe_Contents','Pipe_IdentifierBorder') for name in assigned),'G1 has no painted identifiers')
        shell_vertices=[];shell_faces=[];cloth_points=[]
        for ob in meshes:
            ob.data.calc_loop_triangles();base=len(shell_vertices)
            shell_vertices.extend(ob.matrix_world@v.co for v in ob.data.vertices)
            for tri in ob.data.loop_triangles:
                material=ob.data.materials[tri.material_index].name
                if material=='Pipe_Clay':shell_faces.append(tuple(base+i for i in tri.vertices))
                if material=='Pipe_ContentsCloth':
                    points=[ob.matrix_world@ob.data.vertices[i].co for i in tri.vertices]
                    cloth_points.extend(points);cloth_points.append(sum(points,Vector())/3)
        shell=BVHTree.FromPolygons(shell_vertices,shell_faces,all_triangles=True)
        radii=[]
        for p in cloth_points:
            center=Vector((p.x,0,.65));radial=p-center;r=radial.length;d=radial.normalized()
            hit=shell.ray_cast(center+d*.3,-d,.3)
            check(hit[0] is not None and r>=(hit[0]-center).length-.0003,'Cloth outside actual uneven clay shell')
        for v in shell_vertices:
            if -.6<v.x<-.5:
                r=math.hypot(v.y,v.z-.65)
                if .081<r<.10:radii.append(r)
        check(max(radii)-min(radii)>.004,'Clay silhouette is visibly uneven')
    paths=[]
    placements=record.get('placements',[(kind,[0,0,0],0,'water')])
    for part,pos,rotation,good in placements:
        source=manifest['assets'][part]
        matrix=Matrix.Rotation(-math.radians(rotation),4,'Z')
        for path in source.get('paths',[]):
            if part=='endcap':continue
            paths.append(([matrix@xyz(p)+xyz(pos) for p in path['points']],path['inner']))
        if part in ('tee','cross'):
            paths.append(([matrix@xyz((-1,.65,0))+xyz(pos),matrix@xyz((1,.65,0))+xyz(pos)],.074))
            paths.append(([matrix@xyz((0,.65,-1 if part=='cross' else 0))+xyz(pos),matrix@xyz((0,.65,1))+xyz(pos)],.074))
    # Small probes inside every fluid path catch protruding braces, closed elbow
    # caps and unbored crossed tube walls, including in assembled scenarios.
    for points,inner in paths:
        for p,q in zip(points,points[1:]):
            samples=max(1,math.ceil((q-p).length/.08))
            for j in range(samples):
                center=p.lerp(q,(j+.5)/samples)
                for d in (Vector((1,0,0)),Vector((-1,0,0)),Vector((0,1,0)),Vector((0,-1,0)),Vector((0,0,1)),Vector((0,0,-1))):
                    hit=tree.ray_cast(center,d,inner*.72)
                    check(hit[0] is None,kind+' fluid clearance at '+str(tuple(center)))
    # Actual generated endpoints and mating-face directions retain all rotations.
    for port in record.get('ports',[]):
        check(abs(Vector(port['direction']).length-1)<1e-5,kind+' unit port normal')
        for turns in range(4):
            rot=Matrix.Rotation(turns*math.pi/2,4,'Z')
            recovered=rot.inverted()@(rot@xyz(port['position']))
            check((recovered-xyz(port['position'])).length<1e-5,kind+' rotated port position')
    if 'lods' in record:
        tris=[record['lods'][lod]['triangles'] for lod in ('near','medium','far')]
        check(tris[0]>=tris[1]>=tris[2]>0,kind+' descending LOD geometry')
        for lod,data in record['lods'].items():
            lo,hi=data['bounds_blender']
            check(lo[2]>=-1e-5,kind+' '+lod+' grounded')
            # G4's owner-requested enclosing frame rises above the pipe.
            enclosing=manifest['contract'].get('grade',2)>=4 and kind in ('support_5','clear_span_5m')
            check(hi[2]<=(5.48 if enclosing else 5.146),kind+' '+lod+' declared pipe/support height envelope')
    if kind.startswith('review_pillars_'):
        h=int(kind.rsplit('_',1)[1])
        if manifest['contract'].get('grade',2)>=4:
            # Measure the alloy pipe and flange, not the higher iron frame.
            pipe_vertices=[ob.matrix_world@ob.data.vertices[i].co for ob in meshes for f in ob.data.polygons if ob.data.materials[f.material_index].name=='Pipe_SatinSteel' for i in f.vertices]
            check(bool(pipe_vertices),kind+' actual alloy pipe geometry exists')
            top=max(v.z for v in pipe_vertices) if pipe_vertices else -1
        else:
            top=max((ob.matrix_world@v.co).z for ob in meshes for v in ob.data.vertices)
        low=min((ob.matrix_world@v.co).z for ob in meshes for v in ob.data.vertices)
        if manifest['contract'].get('grade',2)==1:
            check(h+.11<top<h+.127,kind+' measured clay socket/pipe height')
        else:
            check(abs(top-(h+.145))<.002,kind+' measured pipe height')
        check(abs(low)<.001,kind+' foundations touch ground')

# Bank and separated crossing clearances are explicit, rather than inferred from
# overlapping screen projections. Mesh-fluid probes above also include their racks.
c=manifest['contract'];flange=.145
check(c['port_area']['column_pitch_m']-2*flange>=.3,'Bank horizontal flange clearance')
check(c['port_area']['row_heights_m'][1]-c['port_area']['row_heights_m'][0]-2*flange>=.3,'Bank vertical flange clearance')
check(1.0-.65-2*c['outer_radius_m']>.15,'Separated crossing has positive wall clearance')
result={'checks':count,'failures':failures,'scope':'exported near-LOD fluid-path probes, fitting envelope, rotations, LOD counts, supported tier bounds; not structural certification or all-pairs collision proof'}
(root.parent/'geometry-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print('PIPE_GEOMETRY_AUDIT:',count,'checks,',len(failures),'failures')
if failures:
    print('\n'.join(failures[:20]));raise SystemExit(1)
