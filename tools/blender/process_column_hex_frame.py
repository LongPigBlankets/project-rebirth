"""G3 hexagonal steel chassis and stair access; dimensions in Godot metres."""
import math
import bpy
from mathutils import Vector
from separation_shapes import surf


def rebuild_hex_frame(b, satin, green, steel, coated):
    # Keep the circular galleries and front entry. Replace the rectangular frame,
    # square-frame load paths and the old six switchback flights as one assembly.
    for ob in list(b.col.objects):
        group=ob.get('assembly');name=ob.name
        if (group=='Frame' or name.startswith(('Bearing_ring_spoke','Crown_tie','Rack_frame_tie','Riser_clamp_standoff','G2_riser_clamp','G2_riser_upper_bracket')) or
            (group=='Access' and not name.startswith(('Gallery','Entry_')))):
            bpy.data.objects.remove(ob,do_unlink=True)
    radius=5.70;apothem=radius*math.sqrt(3)/2
    corners=[(radius*math.cos(i*math.tau/6),radius*math.sin(i*math.tau/6)) for i in range(6)]
    levels=[.79,5.80,10.80,15.80,19.77]
    def beam(name,p,q,w=.12,depth=None,mat=None):
        return b.beam(name,p,q,w,mat or satin,depth=depth)
    def girder(p,q):
        beam('Hex_girder_web',p,q,.065,.28)
        for dy in [-.15,.15]:
            beam('Hex_girder_flange',(p[0],p[1]+dy,p[2]),(q[0],q[1]+dy,q[2]),.28,.035,green)
    b.group='Frame'
    for x,z in corners:
        b.box('Hex_column',(x,10.1,z),(.28,19.76,.28),satin)
        b.box('Hex_column_foot',(x,.28,z),(.58,.12,.58),satin)
        for dx in [-.21,.21]:
            for dz in [-.21,.21]:b.cyl('Hex_anchor_bolt',(x+dx,.38,z+dz),.027,.12,steel)
        for y in [5.8,10.8,15.8]:
            b.box('Hex_column_splice',(x,y,z),(.32,.42,.32),satin)
            for dx in [-.085,.085]:
                for dy in [-.12,.12]:b.tube('Hex_splice_bolt',[(x+dx,y+dy,z+.16),(x+dx,y+dy,z+.195)],.020,steel)
    for y in levels:
        for i,(x,z) in enumerate(corners):
            xx,zz=corners[(i+1)%6]
            if i==4 and y in [5.8,10.8,15.8]:
                # Recess the north beam into the pipe bay to leave the upper flight open.
                # Kept below the upper transfer ring, outside the central pipework.
                yy=y-.10;header=-4.10
                for nx in [x,xx]:beam('Hex_stair_return',(nx,yy,z),(nx,yy,header),.12,.22)
                beam('Hex_stair_header',(x,yy,header),(xx,yy,header),.12,.22)
            else:girder((x,y,z),(xx,y,zz))
    # Five braced faces; the north face stays open for the stair tower.
    for low,high in [(2.30,5.50),(7.30,10.50),(12.30,15.50),(17.30,19.45)]:
        for i,(x,z) in enumerate(corners):
            if i==4:continue
            xx,zz=corners[(i+1)%6]
            # One broad diagonal avoids coplanar crossing braces.
            p=Vector((x,low,z));q=Vector((xx,high,zz))
            beam('Hex_diagonal',p,q,.14,.09)
    # Radial bearing spokes meet face girders between the service risers.
    for y in [.95,5.96,10.96,15.96,19.92]:
        b.group='TopClosure' if y>19 else 'SlotSupports'
        for i in range(6):
            t=(i+.5)*math.tau/6;d=Vector((math.cos(t),0,math.sin(t)))
            end=4.10 if i==4 and 5<y<19 else apothem
            start=.50 if y>19 else 4.07
            beam('Hex_crown_tie' if y>19 else 'Hex_bearing_spoke',d*start+Vector((0,y-.08,0)),d*end+Vector((0,y-.08,0)),.14,.16)
    # Existing service stubs/receiver stay fixed; brackets reach the new diagonal faces.
    b.group='Receiver'
    for y in levels:
        x=radius-2.75/math.sqrt(3)
        beam('Hex_receiver_frame_tie',(x,y,2.75),(5.10,y,2.75),.09,mat=coated)
    b.group='Services'
    for z in [-.8,0,.8,-1.6]:
        x=radius-abs(z)/math.sqrt(3);inner=4.15 if z==-1.6 else 4.27
        for y in [.95,5.80]:beam('Hex_riser_standoff',(x,y,z),(inner,y,z),.07,mat=coated)
    beam('Hex_upper_riser_standoff',(radius-1.6/math.sqrt(3),10.8,-1.6),(4.15,10.35,-1.6),.07,mat=coated)
    # Compact industrial stairs: 3.6m run / 2.5m rise, 15 x 240mm treads.
    # Landings have 0.9m width and clear the rear structural posts.
    b.group='Access'
    for tier in range(3):
        base=1+tier*5
        for x0,x1,z,y0 in [(-1.8,1.8,-5.50,base),(1.8,-1.8,-4.65,base+2.5)]:
            for i in range(1,16):
                x=x0+(x1-x0)*(i-.5)/15;y=y0+2.5*i/15
                b.box('Stair_tread',(x,y-.025,z),(.255,.05,.8),satin)
                if b.lod=='near':b.box('Tread_nosing',(x+(1 if x1>x0 else -1)*.10,y+.002,z),(.025,.008,.78),steel)
            for dz in [-.43,.43]:
                beam('Stair_stringer',(x0,y0-.16,z+dz),(x1,y0+2.34,z+dz),.065,.20)
                for h in [.55,1.02]:b.tube('Stair_handrail',[(x0,y0+h,z+dz),(x1,y0+2.5+h,z+dz)],.028,satin)
                for i in range(6):
                    t=i/5;x=x0+(x1-x0)*t;y=y0+2.5*t
                    beam('Stair_baluster',(x,y-.06,z+dz),(x,y+1.02,z+dz),.04)
        y=base+2.5
        b.box('Turn_landing',(2.25,y-.045,-5.10),(.9,.09,1.8),satin)
        for z in [-5.96,-4.25]:
            b.tube('Turn_landing_guard',[(1.85,y+1.02,z),(2.65,y+1.02,z)],.028,satin)
            beam('Landing_guard_post',(2.65,y,z),(2.65,y+1.02,z),.04)
        b.tube('Turn_landing_end_guard',[(2.65,y+1.02,-5.96),(2.65,y+1.02,-4.25)],.028,satin)
    for y in [1,6,11,16]:
        b.box('Upper_landing',(-2.25,y-.045,-5.025),(.9,.09,1.85),satin)
        for h in [.55,1.02]:b.tube('Landing_outer_guard',[(-2.65,y+h,-5.95),(-2.65,y+h,-4.1)],.028,satin)
        for z in [-5.95,-4.10]:beam('Landing_outer_post',(-2.65,y,z),(-2.65,y+1.02,z),.04)
    for x,top in [(-2.6,15.91),(2.6,13.41)]:
        for z in [-5.80,-4.30]:
            beam('Stair_landing_column',(x,.22,z),(x,top,z),.12)
            b.box('Stair_column_foot',(x,.26,z),(.28,.08,.28),satin)
    # Short hangers connect external stair columns to rear frame posts at each landing.
    b.group='Frame'
    for x in [-2.85,2.85]:
        for y in ([.80,5.8,10.8,15.8] if x<0 else [3.3,8.3,13.3]):
            beam('Hex_stair_support',(x,y,-apothem),(math.copysign(2.6,x),y,-4.3),.10)
    for ob in b.col.objects:
        if ob.name.startswith(('Hex_','Stair_','Tread_nosing','Turn_landing','Upper_landing','Landing_')):
            ob['g2_finish_changed']=True
            for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
