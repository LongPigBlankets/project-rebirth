"""Check saved plant/block geometry, including the transforms of the linked meshes."""
import bpy
import json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path

OUT=Path(__file__).resolve().parents[4]/'art_source/industrial_cores/large/power/turbine-block'


def bounds(objects):
    points=[o.matrix_world@Vector(p) for o in objects for p in o.bound_box]
    return [[round(min(a),5),round(max(a),5)] for a in zip(*points)]


def tree(obj,placement=Matrix.Identity(4)):
    matrix=placement@obj.matrix_world
    return BVHTree.FromPolygons([matrix@v.co for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons])


def ring(obj,placement,expected,radius,n,sign):
    matrix=placement@obj.matrix_world
    # Look for the actual end face, not a port marker or a bounding box.
    faces=[p for p in obj.data.polygons if len(p.vertices)==n
           and (matrix@p.center-expected).length<.001 and p.normal.x*sign>.999]
    assert len(faces)==1,(obj.name,len(faces),expected)
    pts=[matrix@obj.data.vertices[i].co for i in faces[0].vertices]
    assert all(abs(p.x-expected.x)<.0001 and abs((p-expected).length-radius)<.0001 for p in pts)
    return pts


def check():
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'gas_turbine_block.blend'))
    sc=bpy.context.scene
    parts=[o for o in sc.objects if o.type=='MESH' and o.name!='Ground']
    size=bounds(parts)
    assert size[:2]==[[-20,20],[-30,30]] and size[2][0]==0 and size[2][1]<=40,size
    assert len([o for o in parts if o.name.startswith('Block shaft')])==2
    report=dict(bounds_m=size,assemblies=len(parts),triangles=sc['triangles'])
    bpy.ops.wm.open_mainfile(filepath=str(OUT/'attached.blend'))
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    assert all(not lib.is_missing and lib.filepath.startswith('//') for lib in bpy.data.libraries)
    root=sc.objects['East south block']
    parts=root.instance_collection.objects
    world=root.matrix_world
    host=bpy.data.collections['Installed gas power plant'].objects
    assert len(parts)==report['assemblies']
    assert len([o for o in host if o.name.startswith('Exhaust chimney')])==2
    assert not any(o.name in sc.objects for o in parts)
    assert (world.translation-Vector((40,-30,0))).length<.0001
    marker=host['Station_east_south'].location
    assert (marker-Vector((20,-30,1.52))).length<.0001
    result=[]
    identity=Matrix.Identity(4)
    def match(station,block,p,r,n):
        a=ring(station,identity,p,r,n,1)
        b=ring(block,world,p,r,n,-1)
        error=max(min((u-v).length for v in b) for u in a)
        assert error<.0001,(station.name,error)
        result.append(dict(centre_m=[round(k,4) for k in p],radius_m=r,rim_error_mm=round(error*1000,4)))
    for j in range(-2,3):
        match(host['Transfer station / east_south'],parts['Block / utility station'],
              marker+Vector((0,j*1.057,0)),.296,24)
    link=sc.objects['Return / raised offset']
    saddle=sc.objects['Return / stack saddle']
    match(link,parts['Block / exhaust outlet'],Vector((20,-30,11.04)),1.499,48)
    report['mating_faces']=result
    duct=tree(link)
    shoe=tree(saddle)
    assert duct.overlap(shoe)
    # The bolted flanges are coplanar. The rim comparison above checks contact,
    # and their bodies must stay on opposite sides of the seam.
    assert bounds([link])[0][1]==20
    contacts=[]
    for obj in host:
        if obj.type!='MESH':
            continue
        b=bounds([obj])
        if b[0][1]<11 or b[1][0]>-28 or b[1][1]<-36 or b[2][1]<9.5:
            continue
        t=tree(obj)
        assert not duct.overlap(t),obj.name
        if shoe.overlap(t):
            contacts.append(obj.name)
    assert contacts==['Exhaust chimney -34.2'],contacts
    report['saddle_contact']=contacts[0]
    stack=tree(host[contacts[0]])
    # Inspect every point of both fish-mouth edges against the existing stack.
    errors=[]
    for j in [0,96]:
        for v in saddle.data.vertices[j:j+48]:
            pos=v.co
            hit=stack.ray_cast(pos+Vector((.5,0,0)),Vector((-1,0,0)),.6)[0]
            assert hit is not None and 0< hit.x-pos.x <.012,(pos,hit)
            errors.append(hit.x-pos.x)
    report['saddle_seating_mm']=[round(k*1000,2) for k in (min(errors),max(errors))]
    bypass=tree(host['Exhaust bypass and heat recovery'])
    clearance=min(bypass.find_nearest(v.co)[3] for o in (link,saddle) for v in o.data.vertices)
    assert clearance>.35,clearance
    report['bypass_nearest_sample_m']=round(clearance,3)
    (OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=="__main__":
    check()
