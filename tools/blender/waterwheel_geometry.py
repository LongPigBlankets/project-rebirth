"""G1 undershot wheel: replaceable timber floats, jointed rims and bank journals.
Design coordinates are Godot metres. Helpers also serve future timber mill assets.
"""
import math
import random
from mathutils import Vector
from curved_shapes import segments
import industrial_finishes

AXLE_Y=1.05
AXLE_R=.20
WHEEL_X=-1.86
RIM_X=(-2.50,-1.22)
PADDLES=24
JOURNALS=(-.47,.78,2.16)


def oriented_block(b,surface,name,center,axes,sizes,material,grain=False):
    """Rectangular member with explicit long axis; grain follows its first axis."""
    c=Vector(center);u,v,w=map(Vector,axes)
    vertices=[tuple(c+u*i*sizes[0]/2+v*j*sizes[1]/2+w*k*sizes[2]/2)
              for i in (-1,1) for j in (-1,1) for k in (-1,1)]
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    ob=surface(b,name,vertices,faces,material)
    if grain:
        # Timber's source grain runs along texture V. UVs are in member space,
        # avoiding a global projection that cuts across rotated spokes/paddles.
        uv=ob.data.uv_layers.active.data;offset=random.random();tone=random.uniform(.85,1.1)
        for face in ob.data.polygons:
            for li in face.loop_indices:
                p=Vector(vertices[ob.data.loops[li].vertex_index])-c
                if face.index<2:uv[li].uv=(p.dot(v)*1.5+offset,p.dot(w)*1.5)
                else:uv[li].uv=((p.dot(w) if face.index<4 else p.dot(v))*1.6+offset,p.dot(u)*.7)
                ob.data.color_attributes['Weathering'].data[li].color=(tone,tone,tone,1)
    return ob


def arc_x(b,surface,name,x,cy,cz,inner,outer,width,start,end,material,grain=False):
    """Open annular sector with smooth curved walls, flat end faces and arc UVs."""
    n=segments(outer,b.lod,3 if grain else 8,end-start)
    vertices=[]
    for i in range(n+1):
        t=start+(end-start)*i/n
        for r in (inner,outer):
            for xx in (x-width/2,x+width/2):vertices.append((xx,cy+r*math.cos(t),cz+r*math.sin(t)))
    faces=[]
    for i in range(n):
        q=4*i;k=q+4
        faces.extend([(q,q+1,k+1,k),(q+2,k+2,k+3,q+3),(q,k,k+2,q+2),(q+1,q+3,k+3,k+1)])
    if end-start < math.tau-1e-6:
        faces.extend([(0,2,3,1),(4*n,4*n+1,4*n+3,4*n+2)])
    ob=surface(b,name,vertices,faces,material,True)
    if grain:
        uv=ob.data.uv_layers.active.data;offset=random.random();tone=random.uniform(.82,1.08)
        for face in ob.data.polygons:
            for li in face.loop_indices:
                vi=ob.data.loops[li].vertex_index;p=vertices[vi];t=start+(end-start)*(vi//4)/n
                transverse=(p[0]-x) if face.index%4<2 else math.hypot(p[1]-cy,p[2]-cz)-inner
                uv[li].uv=(transverse*1.6+offset,t*(inner+outer)/2*.7)
                ob.data.color_attributes['Weathering'].data[li].color=(tone,tone,tone,1)
    return ob


def build(b,env):
    surface=env['surface'];wood=env['wood'];iron=env['iron'];brick=env['brick'];stone=env['refractory']
    xyz=env['xyz'];shaft=env['shaft'];moving=env['moving']
    X=Vector((1,0,0));Y=Vector((0,1,0));Z=Vector((0,0,1))
    def block(name,p,s,m=iron,grain=False):return oriented_block(b,surface,name,p,(X,Y,Z),s,m,grain)
    def beam(name,p,q,width,depth=None,m=wood):
        p=Vector(p);q=Vector(q);u=(q-p).normalized();v=X-u*u.dot(X)
        if v.length<.1:v=Z-u*u.dot(Z)
        v.normalize();w=u.cross(v)
        return oriented_block(b,surface,name,(p+q)/2,(u,v,w),((q-p).length,width,depth or width),m,m==wood)
    def arc(name,x,r0,r1,width,start=0,end=math.tau,m=iron,grain=False):
        return arc_x(b,surface,name,x,AXLE_Y,0,r0,r1,width,start,end,m,grain)
    def bolt(name,p,r=.032,h=.055,axis='x'):
        return b.cyl(name,p,r,h,iron,axis=axis,n=6)
    def rotor():
        shaft(b,'Iron_axle',(-2.92,AXLE_Y,0),(2.88,AXLE_Y,0),AXLE_R,iron)
        for x in RIM_X:
            b.cyl('Keyed_hub',(x,AXLE_Y,0),.35,.36,iron,axis='x')
            for side in (-1,1):
                b.cyl('Hub_cheek',(x+side*.20,AXLE_Y,0),.47,.065,iron,axis='x')
                if b.lod=='near' and side==(-1 if x==RIM_X[0] else 1):
                    for j in range(8):
                        a=j*math.tau/8
                        bolt('Hub_bolt',(x+side*.24,AXLE_Y+.39*math.cos(a),.39*math.sin(a)))
            # Jointed felloes: curved timber segments, circumferential grain and
            # small joint gaps. Outer iron tyre holds the segmented rim together.
            count=12 if b.lod!='far' else 8
            for j in range(count):
                a=j*math.tau/count;gap=.003 if b.lod=='near' else 0
                arc('Timber_felloe',x,2.40,2.65,.20,a+gap,a+math.tau/count-gap,wood,True)
            arc('Forged_tyre',x,2.65,2.715,.235)
            for j in range(8):
                a=j*math.tau/8;er=Vector((0,math.cos(a),math.sin(a)));et=X.cross(er)
                c=Vector((x,AXLE_Y,0))
                beam('Oak_spoke',c+er*.36,c+er*2.49,.17,.19)
                if b.lod!='far':
                    for side in (-1,1):
                        oriented_block(b,surface,'Spoke_heel_strap',c+er*.64+X*side*.099,(er,X,et),(.54,.022,.13),iron)
                        oriented_block(b,surface,'Felloe_joint_shoe',c+er*2.50+X*side*.111,(er,X,et),(.34,.025,.20),iron)
                    if b.lod=='near':
                        for rr in (.48,.80,2.43,2.60):bolt('Spoke_joint_bolt',c+er*rr+X*(-.13),.027,.055)
        # Cross ties join both wheel cheeks; each paddle bears on two radial
        # shoes, one per rim. Two boards form each replaceable 0.40m float.
        for j in range(PADDLES):
            a=j*math.tau/PADDLES;er=Vector((0,math.cos(a),math.sin(a)));et=X.cross(er)
            c=Vector((WHEEL_X,AXLE_Y,0))
            boards=(2.63,2.835) if b.lod=='near' else (2.7325,)
            for radius in boards:
                oriented_block(b,surface,'Float_board',c+er*radius,(X,er,et),(1.76,.20 if b.lod=='near' else .405,.065),wood,True)
            for x in RIM_X:
                # Shoes seat against the back of each float, not through it.
                if b.lod!='far':
                    oriented_block(b,surface,'Paddle_mount_shoe',Vector((x,AXLE_Y,0))+er*2.72-et*.055,(er,X,et),(.37,.12,.045),iron)
                if b.lod=='near':
                    p=Vector((x,AXLE_Y,0))+er*2.70+et*.056
                    ob=b.cyl('Paddle_pin_bolt',(0,0,0),.027,.045,iron,n=6)
                    ob.location=xyz(p);ob.rotation_euler=Vector(xyz(et)).to_track_quat('Z','Y').to_euler()
            if j%3==0 and b.lod!='far':
                beam('Wheel_cross_tie',Vector((RIM_X[0],AXLE_Y,0))+er*2.30,Vector((RIM_X[1],AXLE_Y,0))+er*2.30,.09,.09)
        # Collars rotate with the axle, with axial clearance beside the journals.
        for x in JOURNALS:
            for side in (-1,1):arc('Shaft_collar',x+side*.335,AXLE_R,.245,.05)
        b.cyl('Shaft_coupling',(2.90,AXLE_Y,0),.27,.20,iron,axis='x')
        if b.lod=='near':
            for j in range(6):
                a=j*math.tau/6;bolt('Coupling_bolt',(2.965,AXLE_Y+.23*math.cos(a),.23*math.sin(a)),.025,.065)
    moving(b,'WheelRotor',(WHEEL_X,AXLE_Y,0),rotor)
    # Bank-side masonry carries all bearings. No fixed solid enters the wet strip.
    for index,x in enumerate(JOURNALS):
        sx=.70 if index==0 else .56;sz=1.08 if index==0 else .80
        block('Pier_footing',(x,.07,0),(sx+.12,.14,sz+.12),stone)
        block('Masonry_pier',(x,.405,0),(sx,.53,sz),brick)
        block('Stone_coping',(x,.735,0),(sx+.07,.13,sz+.07),stone)
        block('Bearing_sole',(x,.82,0),(.56,.04,.80),iron)
        # Open bored split journal; .014m radial gap to the rotating axle.
        arc('Bearing_lower',x,.214,.285,.38,math.pi/2+.006,3*math.pi/2-.006)
        arc('Bearing_cap',x,.214,.285,.38,-math.pi/2+.006,math.pi/2-.006)
        for sign in (-1,1):
            block('Bearing_lug',(x,.962,sign*.305),(.38,.16,.14),iron)
            block('Bearing_web',(x,.8675,sign*.235),(.30,.065,.10),iron)
            if b.lod!='far':
                bolt('Bearing_stud',(x,1.065,sign*.305),.041,.072,'y')
                for xx in (x-.22,x+.22):bolt('Foundation_anchor',(xx,.876,sign*.32),.030,.05,'y')
        if b.lod!='far':
            b.cyl('Oil_cup_stem',(x,1.348,0),.025,.035,iron)
            b.cyl('Oil_cup',(x,1.391,0),.057,.065,iron)
            b.cyl('Oil_cup_lid',(x,1.428,0),.063,.016,iron)
    # Low timber rails keep a walk-up service approach outside the rotating shaft.
    for z in (-.93,.93):
        for x in (.02,1.18,2.58):
            beam('Rail_post',(x,.02,z),(x,1.10,z),.095)
            if b.lod!='far':block('Rail_post_shoe',(x,.09,z),(.13,.17,.13),iron)
        for y in (.59,1.09):beam('Service_rail',(.02,y,z),(2.58,y,z),.07)
        if b.lod=='near':beam('Rail_brace',(.06,.22,z),(1.10,1.05,z),.055)
    def choose(ob,old):
        if old==iron:return 'ForgedIron'
        if old==stone:return 'FineConcrete'
        return None
    make=lambda name:industrial_finishes.material(env['project'],name,'power','hydro',2)
    industrial_finishes.apply(b.col.objects,env['project'],make,choose,uv_scale=lambda ob,old,name:3 if name=='ForgedIron' else 1,weathering_retention=.7)
    # Analytic full-rotation separation: only the shaft/collars leave the wet strip.
    assert (JOURNALS[0]-.41)-(RIM_X[1]+.27) >= .069
    assert .214-AXLE_R >= .0139
    assert math.hypot(2.935,.0325)<2.95
    if b.lod=='near':print('WATERWHEEL_GEOMETRY: paddle envelope <2.95m; bank gap >=0.07m; journal radial clearance 0.014m')
