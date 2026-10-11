"""Reusable open metal flue top seated on the existing square masonry throat."""
import math
import bpy
from curved_shapes import smooth, segments
from fabricated_ducts import ring, rectangle_to_round


def metal_top(b, center, base, top, satin, steel, polished, iron):
    x,z=center
    def surface(builder,name,verts,faces,mat,curved):
        ob=builder.mesh(name,verts,faces,mat)
        if curved:smooth(ob)
        for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
        return ob
    # Bearing plate is four pieces around the existing .42m square opening.
    for dx in [-.315,.315]:b.box('Metal_stack_bearing',(x+dx,base+.02,z),(.21,.04,.84),steel)
    for dz in [-.315,.315]:b.box('Metal_stack_bearing',(x,base+.02,z+dz),(.42,.04,.21),steel)
    adapter=rectangle_to_round(b,surface,'Metal_stack_square_round',center,base+.04,base+.46,.456,.456,.30,satin,.018)
    smooth(adapter)
    bottom=base+.46;mouth=top-.36
    ring(b,surface,'Metal_stack_flue',(x,(bottom+mouth)/2,z),(0,1,0),.282,.30,mouth-bottom,satin)
    for y in ([6.15,7.30] if b.lod=='far' else [bottom+.05,6.15,7.30]):
        if b.lod!='far':ring(b,surface,'Metal_stack_joint_gasket',(x,y,z),(0,1,0),.300,.312,.075,iron)
        ring(b,surface,'Metal_stack_joint_band',(x,y,z),(0,1,0),(.300 if b.lod=='far' else .312),.331,.045,polished)
        if b.lod!='far':
            b.box('Metal_stack_clamp_lug',(x+.338,y,z),(.045,.075,.075),steel)
    ring(b,surface,'Metal_stack_rolled_lip',(x,mouth-.015,z),(0,1,0),.280,.321,.045,steel)
    # Rain cap stands clear of the mouth: exhaust leaves through the side gap.
    # Three legs land on the outer tube and meet the underside of the cap.
    for i in range(3):
        t=(i+.5)*math.tau/3
        b.beam('Metal_stack_cap_leg',(x+.305*math.cos(t),mouth-.10,z+.305*math.sin(t)),(x+.305*math.cos(t),top-.164,z+.305*math.sin(t)),.027,steel)
    n=segments(.40,b.lod,16)
    verts=[(x+r*math.cos(i*math.tau/n),y,z+r*math.sin(i*math.tau/n)) for r,y in [(.4,top-.20),(.018,top),(.018,top-.012),(.4,top-.212)] for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)]
    surface(b,'Metal_stack_rain_cap',verts,faces,satin,True)
    b.cyl('Metal_stack_cap_peak',(x,top-.006,z),.018,.012,satin)
    if b.lod!='far':
        for dx in [-.32,.32]:
            for dz in [-.32,.32]:b.cyl('Metal_stack_base_anchor',(x+dx,base+.065,z+dz),.025,.05,steel)


def upgrade(b,satin,steel,polished,iron):
    # Only shorten the authorised upper masonry; lower UV coordinates stay put.
    for ob in list(b.col.objects):
        if ob.get('assembly')!='ForgeStack':continue
        if ob.name.startswith('Chimney_coping') or (ob.name.startswith('Chimney_iron_strap') and min(v.co.z for v in ob.data.vertices)>4.45):
            bpy.data.objects.remove(ob,do_unlink=True)
        elif ob.name.startswith(('Stack_side','Stack_back','Stack_front_above')):
            uv=ob.data.uv_layers.active.data
            for face in ob.data.polygons:
                for li in face.loop_indices:
                    old=ob.data.vertices[ob.data.loops[li].vertex_index].co.z
                    if old>4.45 and abs(face.normal.z)<.9:uv[li].uv.y-=(old-4.45)*.24
            for v in ob.data.vertices:v.co.z=min(v.co.z,4.45)
            ob.data.update()
    b.group='ForgeStack'
    metal_top(b,(-1.35,3.25),4.45,8.40,satin,steel,polished,iron)
    b.group='Static'
