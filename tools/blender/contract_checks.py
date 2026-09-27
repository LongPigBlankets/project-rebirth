"""Blender implementation of mount export, measured hero bounds and sampled motion checks."""
import math
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import asset_motion

AXES = Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))


def transform(position, degrees, scale=(1,1,1)):
    rotation = Matrix.Identity(4)
    for axis, value in zip('XYZ', degrees): rotation = rotation @ Matrix.Rotation(math.radians(value),4,axis)
    godot = Matrix.Translation(Vector(position)) @ rotation @ Matrix.Diagonal((*scale,1))
    return AXES @ godot @ AXES.inverted()


def anchors(spec, runtime):
    entries = ([dict(spec['mount'], id='Mount')] if spec.get('mount') else [])
    entries += [dict(s,id='Socket_'+s['id']) for s in spec.get('sockets', [])]
    for entry in entries:
        ob = bpy.data.objects.new(entry['id'],None)
        bpy.context.scene.collection.objects.link(ob)
        ob.matrix_world = transform(entry['position'],entry.get('rotation_deg',[0,0,0]))
        runtime.append(ob)


def bounds(objects):
    points = [AXES.inverted() @ (ob.matrix_world @ v.co).to_4d() for ob in objects for v in ob.data.vertices]
    if not points: raise ValueError('No geometry matched the declared hero')
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    return {'min':lo,'max':hi,'size':[b-a for a,b in zip(lo,hi)]}


def design_metrics(spec, objects):
    result = {}
    hero = spec.get('hero')
    if isinstance(hero,dict):
        chosen = [ob for ob in objects if any(ob.name.startswith(prefix) for prefix in hero['objects'])]
        result['hero'] = dict(bounds(chosen),objects=[ob.name for ob in chosen])
        for prefix in hero['objects']:
            if not any(ob.name.startswith(prefix) for ob in chosen): raise ValueError('Missing hero assembly '+prefix)
        axis = hero.get('growth_axis','max')
        result['hero']['measure_m'] = max(result['hero']['size']) if axis=='max' else result['hero']['size']['xyz'.index(axis)]
    accents = spec.get('accent_objects', [])
    matched=set()
    for prefix in accents:
        assembly={ob.name for ob in objects if ob.name.startswith(prefix)}
        if not assembly: raise ValueError('Missing declared accent assembly '+prefix)
        if matched & assembly: raise ValueError('Accent object prefixes overlap; assemblies must be distinct')
        matched.update(assembly)
    result['accent_count'] = len(accents) if 'accent_objects' in spec else None
    return result


def geometry(objects):
    vertices, triangles = [], []
    for ob in objects:
        ob.data.calc_loop_triangles(); offset=len(vertices)
        vertices += [ob.matrix_world @ v.co for v in ob.data.vertices]
        triangles += [tuple(offset+i for i in tri.vertices) for tri in ob.data.loop_triangles]
    parent=list(range(len(vertices)))
    def root(i):
        while parent[i]!=i: parent[i]=parent[parent[i]]; i=parent[i]
        return i
    for tri in triangles:
        for i in tri[1:]: parent[root(i)]=root(tri[0])
    components={}
    for j,p in enumerate(vertices): components.setdefault(root(j),[]).append(p)
    representatives=[points[0] for points in components.values()]
    boxes=[([min(p[i] for p in points) for i in range(3)],[max(p[i] for p in points) for i in range(3)]) for points in components.values()]
    return vertices, BVHTree.FromPolygons(vertices,triangles,all_triangles=True) if triangles else None,representatives,boxes


def inside(tree, point):
    # Odd/even intersections catches complete containment, which triangle overlap alone misses.
    direction=Vector((.873,.391,.294)).normalized(); start=point.copy(); hits=0
    for _ in range(256):
        location,normal,index,distance=tree.ray_cast(start,direction)
        if location is None: return hits%2==1
        hits+=1; start=location+direction*.00001
    raise ValueError('Containment ray exceeded 256 intersections')


def motion_check(spec, runtime, roots, below_ground=(), edge_tolerance=.02):
    if spec.get('motion')!='animated':
        return {'status':'not_animated','scope':'rest pose only'}
    phases=asset_motion.sweep_phases(spec)
    rest={name:node.matrix_local.copy() for name,node in roots.items()}
    meshes=[ob for ob in runtime if ob.type=='MESH']
    groups={name:[ob for ob in meshes if ob.name==name+'_near' or (name=='Static' and ob.parent is None and ob.name.endswith('_near'))] for name in set(roots)|{'Static'}}
    half_x,half_z=spec['footprint']; top=spec['height_max']; checked=0
    try:
        for state in asset_motion.STATES:
            for phase in phases:
                for name,pose in asset_motion.sample(spec,phase,state).items():
                    if name not in roots: raise ValueError('Missing runtime moving group '+name)
                    roots[name].matrix_local=rest[name] @ transform(pose['pos'],pose['rot_deg'],pose['scale'])
                bpy.context.view_layer.update()
                for ob in meshes:
                    for vertex in ob.data.vertices:
                        p=AXES.inverted() @ (ob.matrix_world @ vertex.co).to_4d()
                        floor=-edge_tolerance
                        for prefix,ymin,xrange,zrange in below_ground:
                            if (ob.name.startswith(prefix) or (ob.parent and ob.parent.name==prefix)) and xrange[0]<=p.x<=xrange[1] and zrange[0]<=p.z<=zrange[1]: floor=ymin
                        if abs(p.x)>half_x+edge_tolerance or abs(p.z)>half_z+edge_tolerance or p.y<floor or p.y>top+edge_tolerance:
                            raise ValueError('Motion bounds: %s at phase %.5f %s' % (ob.name,phase,state))
                trees={}
                for rule in spec['animation'].get('clearances',[]):
                    moving=rule['moving']
                    for name in [moving]+rule['against']:
                        if name not in trees: trees[name]=geometry(groups.get(name,[]))
                        if trees[name][1] is None: raise ValueError('Clearance group has no near geometry: '+name)
                    av,at,ar,aboxes=trees[moving]
                    for name in rule['against']:
                        bv,bt,br,bboxes=trees[name]
                        collision=bool(at.overlap(bt)) or any(inside(bt,p) for p in ar) or any(inside(at,p) for p in br)
                        minimum=float(rule.get('minimum_m',0))
                        if not collision and minimum:
                            # Conservative box separation provides a lower bound; unlike vertex-only distances it cannot miss edge/edge proximity.
                            collision=any(sum(max(0,alo[i]-bhi[i],blo[i]-ahi[i])**2 for i in range(3))<minimum**2 for alo,ahi in aboxes for blo,bhi in bboxes)
                        if collision: raise ValueError('Motion clearance: %s / %s at phase %.5f %s' % (moving,name,phase,state))
                checked+=1
    finally:
        for name,node in roots.items(): node.matrix_local=rest[name]
        bpy.context.view_layer.update()
    return {'status':'passed','scope':'sampled sweep, all LOD bounds and named near-mesh pairs',
            'phases':phases,'states':list(asset_motion.STATES),'samples_checked':checked,
            'max_rotation_step_deg':5,'max_translation_step_m':.05,
            'minimum_distance_method':'conservative connected-component AABB lower bound (may reject close noncolliding shapes)',
            'clearances':spec['animation'].get('clearances',[]),'waiver':spec['animation'].get('clearance_waiver')}
