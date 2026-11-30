"""Static game-asset guards: supported posts, top/mid rails and optional toe boards.
Paths are explicit deck-edge polylines; callers leave traversal portals open.
Not a dimensional building-code certificate or a gate animation system.
"""
import math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def guard(b,name,points,y,material,height=1.0,toe=True):
    assert len(points)>=2
    pts=[]
    for a,c in zip(points,points[1:]):
        a,c=Vector(a),Vector(c);n=max(1,math.ceil((c-a).length/1.3))
        pts.extend(tuple(a.lerp(c,i/n)) for i in range(n))
    pts.append(tuple(points[-1]))
    for i,(x,z) in enumerate(pts):
        ob=b.beam(name+'_post',(x,y-.025,z),(x,y+height,z),.036,material)
        ob['guard_role']='post';ob['deck_y']=y
    for i,(a,c) in enumerate(zip(pts,pts[1:])):
        for h in [.5*height,height]:
            ob=b.beam(name+'_rail',(a[0],y+h,a[1]),(c[0],y+h,c[1]),.031,material)
            ob['guard_role']='supported_rail';ob['guard_start']=[a[0],y+h,a[1]];ob['guard_end']=[c[0],y+h,c[1]]
        if toe:b.beam(name+'_toe',(a[0],y+.06,a[1]),(c[0],y+.06,c[1]),.022,material,depth=.12)

def gate(b,name,a,c,y,material):
    # Closed rest pose, hinge side and latch visibly distinguish it from a fixed barrier.
    for x,z in [a,c]:b.beam(name+'_jamb',(x,y-.025,z),(x,y+1.0,z),.04,material)
    for h in [.50,.95]:
        b.beam(name+'_leaf',(a[0],y+h,a[1]),(c[0],y+h,c[1]),.027,material)
        b.box(name+'_hinge',(a[0],y+h,a[1]),(.07,.09,.07),material)
    b.box(name+'_latch',(c[0],y+.95,c[1]),(.08,.05,.08),material)

def stair_landing(b,name,y,north,material,open_east=False,open_north=False):
    entry=.24 if north else 2.12;edge=-.56 if north else 2.90
    pts=[(-2.47,entry),(-2.54,entry),(-2.54,edge),(-.65,edge)]
    if open_north:
        guard(b,name+'_west',[(-2.47,entry),(-2.54,entry),(-2.54,edge),(-2.18,edge)],y,material)
        pts=[(-.65,edge)]
    if not open_east:pts +=[(-.65,entry),(-.72,entry)]
    if len(pts)>1:guard(b,name,pts,y,material)
    # The narrow well between the flights; both ramp inner rails meet this return.
    guard(b,name+'_well',[(-1.67,entry),(-1.52,entry)],y,material,toe=False)

def validate(b):
    posts=[];rails=[]
    for ob in b.col.objects:
        if ob.get('guard_role')=='post':
            coords=[v.co for v in ob.data.vertices];posts.append((sum(v.x for v in coords)/len(coords),-sum(v.y for v in coords)/len(coords),float(ob['deck_y'])))
        if ob.get('guard_role')=='supported_rail':rails.append(ob)
    decks=[o for o in b.col.objects if o.name.startswith(('Door_catwalk','Ladder_landing','Top_service_deck','Service_platform','Stair_landing','Absorber_gallery','Regenerator_bridge','Converter_gallery'))]
    trees=[BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],all_triangles=False) for o in decks]
    checks=0
    for x,z,y in posts:
        checks+=1
        assert any(t.ray_cast(Vector((x,-z,y+.035)),Vector((0,0,-1)),.12)[0] is not None for t in trees),('Guard post without deck support',x,y,z)

    for ob in rails:
        for key in ['guard_start','guard_end']:
            x,y,z=ob[key];checks+=1
            assert any(abs(x-px)<.025 and abs(z-pz)<.025 and 0<y-py<=1.001 for px,pz,py in posts),ob.name+' unsupported endpoint'
    return checks
