"""Guarded U line with an indexing outlet and second incoming test lane."""
from fabrication import *
from robotics_hall import PORTS,glass
from electronics_lines import cabinet,controls

L,R=PORTS
RAD=(R-L)*.5
CX=(L+R)*.5
Y=-16
DECK=1.52
STEP=(pi*RAD-2*Y)/10
FRAMES=144
# Position measured from the point on the left line opposite the exit.
def route(d):
    if d<-Y:return L,-d,-pi/2
    if d>pi*RAD-Y:return R,d-10*STEP,pi/2
    a=(d+Y)/RAD-pi
    return CX+RAD*cos(a),Y+RAD*sin(a),a+pi/2

def foundation(m):
    m.group('Jointed apron')
    m.box(0,0,0,40,60,.084,'mortar')
    for i in range(10):
        for j in range(15):m.box(i*4-18,j*4-28,.084,3.985,3.986,.026,m.vary('paving'),.007)
    m.group('Maintenance aisles')
    for x in [-11.31,-1.89,.38,6.79,9,16.63,18.36]:
        for a,b in [(-17,-2.94),(2.94,19.29)]:
            m.box(x,(a+b)/2,.11,.103,b-a,.009,'gantry')
    for x in (1.52,5.64):
        m.box(x,-.1,.11,.127,36.97,.012,'gantry')
    for y in (-17.18,18.27):
        m.box(3.58,y,.11,4.22,.121,.011,'gantry')
    for x in (-7.7,14.4):
        m.box(x,-28.42,.11,3.1,.74,.024,'iron')
        for i in range(23):m.box(x-1.425+.13*i,-28.42,.134,.054,.72,.021,'steel')

def conveyor(m):
    m.group('Roller chassis')
    for x in (L,R):
        for a,b in ([(Y,27.34)] if x==L else [(Y,-1.84),(1.84,27.34)]):
            m.box(x,(a+b)*.5,1.007,3.26,b-a,.361,'rubberbelt')
            for s in SIDES:
                m.box(x+s*1.56,(a+b)/2,1.359,.136,b-a,.172,'inox')
            n=ceil((b-a)/.255)
            for j in range(n):m.box(x,a+(b-a)*(j+.5)/n,1.376,3.02,(b-a)/n-.015,.144,'inox' if j%5 else 'bright',.012)
            for j in range(t:=ceil((b-a)/2.54)):
                y=a+(b-a)*(j+.5)/t
                for s in SIDES:
                    m.box(x+1.326*s,y,.11,.4,.47,.134,'ink')
                    m.box(x+1.326*s,y,.244,.221,.261,.788,'steel')
                m.box(x,y,.911,3.18,.34,.123,'gun')
    m.group('Front slat return')
    n=128
    def v(a,r,z):return CX+r*cos(a),Y+r*sin(a),z
    def arc(a,b,r,w,z,h,k):
        m.m.solid([[v(t,d,H) for t,d in ((a,r),(a,r+w),(b,r+w),(b,r))] for H in (z,z+h)],k)
    for j in range(n):
        a=-pi+j*pi/n;b=a+pi/n
        arc(a+.0008,b-.0008,RAD-1.51,3.02,1.37,.15,'inox' if j%5 else 'bright')
        for s in SIDES:
            c=RAD+s*1.56
            arc(a,b,c-.078,.156,1.016,.38,'rubberbelt')
            arc(a,b,c-.074,.148,1.396,.11,'inox')
            if j%8==3:
                m.cyl(*v(a,c,.11),.214,.124,'gun')
                m.cyl(*v(a,c,.22),.117,.812,'galv')
            if j%8==0:
                m.cyl(*v(a,RAD+1.87,.11),.111,2.008,'frameblue')
                m.cyl(*v(a,RAD+1.87,2.1),.142,.208,'safetylight')
                m.cyl(*v(a,RAD+1.87,2.32),.137,.042,'ink')
        if j%8==0:
            a2=a+8*pi/n
            m.beam(v(a,RAD+1.87,2.02),v(a2,RAD+1.87,2.02),.069,.089,'steel')
            m.beam(v(a,RAD+1.87,.38),v(a2,RAD+1.87,.38),.082,.105,'steel')
            m.group('Window glass')
            m.beam(v(a,RAD+1.87,1.2),v(a2,RAD+1.87,1.2),.019,1.61,'clear')
            m.group('Front slat return')
    # Right lane continues to the inspection doorway, as in C.
    m.group('Outlet drive')
    m.cyl(R,0,.11,1.74,1.088,'gun',52)
    m.cyl(R,0,1.198,1.797,.097,'gantry',52)
    m.group('Turntable',(R,0,0))
    m.cyl(R,0,1.29,1.785,.162,'ink',52)
    for j in range(-7,8):
        length=sqrt(1.736**2-(j*.215)**2)
        m.rod((R-length,j*.215,1.433),(R+length,j*.215,1.433),.087,'inox',12)
    transfer(m,R+1.844,False)
    m.group('Perimeter light curtains')
    for x in (L-1.91,R+1.86):
        for y in (-16,-11,-6,-3,3,7,11,15,19):
            m.cyl(x,y,.11,.14,.169,'gun')
            m.cyl(x,y,.264,.086,1.737,'steel')
            m.cyl(x,y,2,.102,.242,'safetylight')
    for x in (-1.44,8.56):
        for y in [-12.8,-6.43,0,6.43,12.8]:
            cabinet(m,x+(.765 if x<0 else -.765),y,.28,1.1,1.16,1.34,'galv')
            m.cyl(x+(.765 if x<0 else -.765),y,1.62,.071,.51,'ink')
            m.box(x+(.765 if x<0 else -.765),y-.042,1.95,.944,.168,.739,'ink',.062)
            m.box(x+(.765 if x<0 else -.765),y-.136,2.032,.813,.044,.574,'screen')
            for k in range(3):m.box(x+(.685 if x<0 else -.845),y-.166,2.15+.115*k,.404,.025,.04,'live')
            m.box(x+(.765 if x<0 else -.765),y-.52,1.622,.64,.28,.084,'graphite')


def arm(m):
    # The master is articulated at shoulder, elbow and tool flange. Each
    # installation reuses these meshes and has its own joint animation.
    m.group('Arm base')
    m.box(0,0,.11,1.833,1.836,.242,'gun',.122)
    m.box(0,0,.35,1.615,1.595,.62,'frameblue',.105,.9)
    for z,r,h,k in [(.97,.79,.112,'steel'),(1.082,.674,.217,'ink'),(1.299,.704,.169,'servo'),(1.468,.596,.132,'gun')]:
        m.cyl(0,0,z,r,h,k,32)
    for i in range(8):
        a=i*pi/4
        m.cyl(.703*cos(a),.703*sin(a),1.075,.049,.068,'inox',6)
    for s in SIDES:
        m.box(0,s*.799,.45,.964,.062,.321,'grille')
        m.box(-.28,s*.835,.534,.248,.029,.12,'service')
    a=Vector((0,0,1.961))
    b=Vector((1.119,0,4.992))
    c=Vector((3.58,0,4.073))
    def pin(p,r,w):
        def axle(l,u,rad,k):m.rod(p+Vector((0,l,0)),p+Vector((0,u,0)),rad,k,24)
        axle(-w,w,r,'servo')
        for s in SIDES:
            axle(s*w,s*(w+.071),r*.898,'ink')
            axle(s*(w+.07),s*(w+.124),r*.733,'sill')
            axle(s*(w+.124),s*(w+.156),r*.522,'graphite')
            axle(s*(w+.156),s*(w+.169),r*.283,'steel')
    m.box(0,0,1.56,1.017,.86,.478,'servo',.124)
    pin(a,.54,.559)
    m.group('Upper arm',a)
    m.beam(a,b,.667,.769,'servo')
    m.rod(a,b,.476,'servo',14,.361)
    for s in SIDES:
        m.beam(a+Vector((.03,s*.409,.33)),b+Vector((-.23,s*.409,-.39)),.071,.074,'bodygold')
    pin(b,.483,.47)
    m.roundpipe([(-.26,.1,1.97),(-.617,.1,2.589),(-.206,.1,4.369),(.592,.1,5.531),(1.19,.1,5.311)],.1,'ink',.61)
    for j in range(7):
        p=Vector((-.602,.1,2.66))+Vector((.059,0,.245))*j
        m.rod(p,p+Vector((.025,0,.105)),.127,'gun',10)
    m.group('Forearm',b)
    m.rod(b,c,.382,'servo',16,.271)
    m.beam(b.lerp(c,.1),b.lerp(c,.899),.51,.466,'servo')
    m.rod(b.lerp(c,.677),b.lerp(c,.737),.336,'ink',20)
    m.rod(b.lerp(c,.742),b.lerp(c,.765),.329,'galv',20)
    m.roundpipe([(1.18,0,5.31),(1.68,0,5.533),(3.18,0,4.98),(3.58,0,4.287)],.077,'rubber',.285)
    pin(c,.328,.31)
    m.group('Wrist',c)
    for z,r,h,k in [(3.628,.21,.452,'gun'),(3.538,.245,.089,'inox'),(3.426,.187,.112,'ink')]:
        m.cyl(c.x,0,z,r,h,k,16)
    m.box(c.x,0,3.355,.48,.421,.099,'steel')
    for s in SIDES:m.box(c.x+.178*s,0,3.18,.077,.207,.181,'ink')
    return a,b,c

def rover(m):
    # Local forward is +X. Keep the boom folded inside the standard gateway.
    m.group('Rover chassis')
    for s in SIDES:
        m.box(0,s*.418,.364,2.453,.156,.184,'steel')
        for x in (-.854,.854):
            def hub(y,b,r,k,n=20):m.rod((x,y*s,.381),(x,b*s,.381),r,k,n)
            hub(0,.754,.103,'graphite')
            hub(.592,.931,.365,'rubber',24)
            hub(.933,.955,.252,'gun')
            hub(.951,.963,.203,'gantry')
            hub(.964,.982,.119,'iron')
            for j in range(14):
                a=tau*j/14
                m.rot(x+.367*sin(a),s*.761,.381+.367*cos(a),.127,.356,.031,'grille',(0,a,0))
    for x in (-1.193,-.54,.12,.641,1.19):m.box(x,0,.44,.137,1.233,.125,'gun')
    m.box(.09,0,.53,.924,.653,.174,'casing',.045)
    m.group('Rover shell')
    m.box(0,0,.546,2.58,1.415,.43,'leafpaint',.174,.965)
    m.box(-.067,0,.971,2.159,1.296,.162,'olive',.106,.912)
    m.box(.188,0,1.1,1.221,1.092,.237,'ink',.063,.85)
    m.box(.194,0,1.326,1.16,1.073,.062,'leafpaint',.054)
    for s in SIDES:
        m.box(1.301,s*.387,.706,.051,.292,.147,'lamp')
        m.box(-1.28,s*.462,.704,.057,.159,.113,'railred')
        for x in (-.855,.855):m.box(x,s*.722,.816,.898,.537,.111,'leafpaint',.052)
        for j in range(3):m.box(.064,s*.698,.635+j*.069,.601,.053,.033,'gun')
    m.box(1.306,0,.551,.126,1.254,.09,'ink')
    m.group('Rover picker')
    m.cyl(-.162,0,1.388,.226,.102,'gun')
    m.beam((-.162,0,1.475),(-.679,0,2.14),.188,.194,'gantry')
    m.beam((-.679,0,2.14),(.575,0,2.343),.166,.154,'gantry')
    for x,z in [(-.679,2.14),(-.162,1.475),(.575,2.343)]:
        m.rod((x,-.116,z),(x,.116,z),.119,'gun',14)
        m.rod((x,-.133,z),(x,.133,z),.063,'silver',12)
    m.box(.586,0,2.169,.162,.193,.23,'graphite')
    for s in SIDES:m.box(.591,s*.087,2.098,.128,.054,.133,'steel')
    # Decompose the tall picker into two rigid segments for the last station.
    # The upper link levels while the elbow swings back to fit the doorway.
    m.group('Closing boom',(-.162,0,1.475))
    m.cyl(-.162,0,1.388,.226,.102,'gun')
    m.beam((-.162,0,1.475),(-.679,0,2.14),.188,.194,'gantry')
    m.rod((-.162,-.116,1.475),(-.162,.116,1.475),.119,'gun',14)
    m.group('Closing jib',(-.679,0,2.14))
    m.beam((-.679,0,2.14),(.575,0,2.343),.166,.154,'gantry')
    for x,z in [(-.679,2.14),(.575,2.343)]:
        m.rod((x,-.116,z),(x,.116,z),.119,'gun',14)
        m.rod((x,-.133,z),(x,.133,z),.063,'silver',12)
    m.box(.586,0,2.169,.162,.193,.23,'graphite')
    for s in SIDES:m.box(.591,s*.087,2.098,.128,.054,.133,'steel')

def motion(sc,pivots):
    # Linked geometry, independent joint clocks. First build unique copies
    # from the unparented masters, then rig the four links.
    def copy(key,name):
        obj=sc.objects[key].copy()
        obj.name=name
        sc.collection.objects.link(obj)
        return obj
    def sample(o,f,attr,value):
        setattr(o,attr,value)
        o.keyframe_insert(data_path=attr,frame=f)
    a,b,c=pivots
    poses=[(L-3.58,-i*STEP,0,True) for i in range(-3,3)]
    poses.extend((L+3.58,-i*STEP,pi,True) for i in range(-3,3))
    poses.extend((R-3.58,i*STEP,0,False) for i in (-2,-1,1,2,3))
    poses.append((CX,-RAD+Y+3.58,-pi/2,False))
    for index,(x,y,az,bare) in enumerate(poses):
        name='Arm %02d '%(index+1)
        parts=[copy(k,name+k) for k in ('Arm base','Upper arm','Forearm','Wrist')]
        base,up,low,hand=parts
        base.location=(x,y,0)
        base.rotation_euler.z=az
        for p,o,v in [(base,up,a),(up,low,b-a),(low,hand,c-b)]:
            o.parent=p
            o.location=v
        for f in list(range(1,FRAMES+1,4))+[FRAMES]:
            t=(f-1)/FRAMES
            stroke=.5-.5*cos(tau*min(1,t*2.02))
            phase=index*1.84
            alpha=.053*sin(phase+tau*t)-.026
            beta=stroke*(.279 if bare else .049)-.434*(1-stroke)-alpha
            # Offset the opposed tools along the chassis. Track the rack of
            # fixtures at a slight angle, clearing the folded picker mast.
            yaw=(.208 if bare else .262)+.054*sin(phase+tau*t)
            if not bare:yaw=.358+.03*sin(phase+tau*t)
            sample(up,f,'rotation_euler',(0,alpha,yaw))
            sample(low,f,'rotation_euler',(0,beta,0))
            sample(hand,f,'rotation_euler',(0,-alpha-beta,.36*cos(phase+tau*t)))
    # Right-hand branch from the tests, held at the inspection gate during dispatch.
    for j in range(1,4):
        for k in ['Rover chassis','Rover shell','Rover picker']:
            o=copy(k,'Inspection %d '%j+k)
            o.location=(R,j*STEP,DECK)
            o.rotation_euler.z=-pi/2
    def smooth(a,b,f):
        u=min(1,max(0,(f-a)/(b-a)))
        return u*u*(3-2*u)
    for i in range(-4,11):
        name='Unit %02d '%(i+5)
        car=copy('Rover chassis',name+'chassis')
        for k,stage in [('Rover shell',4),('Rover picker',6)]:
            if i<stage-1:continue
            if stage==6 and i>=9:
                boom=copy('Closing boom',name+'closing boom')
                boom.parent=car
                jib=copy('Closing jib',name+'closing jib')
                jib.parent=boom
                jib.location=(-.517,0,.665)
                for f in range(1,FRAMES+1):
                    t=1 if i==10 else smooth(101,135,f)
                    sample(boom,f,'rotation_euler',(0,-.55*t,0))
                    sample(jib,f,'rotation_euler',(0,.728*t,0))
                continue
            unit=copy(k,name+k)
            unit.parent=car
            if i==stage-1:
                for f in (1,100,105,118,144):
                    sample(unit,f,'scale',(max(.00001,smooth(100,105,f)),)*3)
                    sample(unit,f,'location',(0,0,.72*(1-smooth(105,118,f))))
        for f in range(1,FRAMES+1):
            t=smooth(72,136,f)
            if i==10:
                x,y,r=R+(18.49-R)*smooth(23,75,f),0,pi*.5*(1-smooth(1,23,f))
            else:x,y,r=route((i+t)*STEP)
            sample(car,f,'location',(x,y,DECK))
            sample(car,f,'rotation_euler',(0,0,r))
            if i==10:
                sample(car,f,'scale',(1. if f<80 else .00001,)*3)
    for k in ('Rover chassis','Rover shell','Rover picker','Closing boom','Closing jib','Arm base','Upper arm','Forearm','Wrist'):
        bpy.data.objects.remove(sc.objects[k],do_unlink=True)
    for f in range(1,FRAMES+1):
        sample(sc.objects['Turntable'],f,'rotation_euler',(0,0,-pi*.5*(smooth(1,23,f)-smooth(61,91,f))))
        sample(sc.objects['Elevator car'],f,'location',(0,0,.47+PITCH_LIFT*(1-cos(tau*(f-1)/FRAMES))*.5))
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=FRAMES
    sc.frame_set(1)
    bpy.context.view_layer.update()
    return len(poses)

PITCH_LIFT=5.56

def services(m):
    # Island distribution, accessible cabinets and protected cable trays.
    m.group('Distribution island')
    for x,s in [(-.63,-1),(7.91,1)]:
        m.box(x,0,.11,1.551,35.45,.112,'sill')
        m.box(x,0,.222,1.408,35.38,.055,'galv')
        for i in range(-2,3):
            y=i*STEP
            u=x-s*.333
            cabinet(m,u,y+1.775,.279,1.272,1.712,1.837,'casing')
            m.box(u,y+1.775,2.116,1.3,1.719,.082,'ink')
            m.box(u,y+.895,1.19,.635,.18,.082,'gantry')
            for j,k in enumerate(('teal','safetylight','steel')):
                m.box(u-.332+j*.184,y+.901,1.773,.099,.04,.093,k)
            for j in range(2):
                v=x+s*(.365+j*.178)
                m.rod((v,y-3.15,.384),(v,y+3.15,.384),.075,'brass' if j else 'gun')
                m.box(v,y,.277,.2,.13,.189,'steel')
                if s==-1 or i:
                    end=x+s*2.061
                    m.roundpipe([(v,y+.43,.384),(end,y+.43,.384),(end,y+.43,.746)],.067,'gun',.183)
            if s==-1 or i:
                x0=L+3.58 if s==-1 else R-3.58
                for a in SIDES:
                    m.cyl(x0+a*.751,y-.741,.349,.075,.088,'inox',8)
                m.cyl(x0+s*1.136,y+.624,.11,.119,1.805,'steel')
                m.cyl(x0+s*1.136,y+.624,1.915,.138,.222,'safetylight')
        for j in range(27):m.box(x,-16.8+1.287*j,.278,1.406,.037,.022,'ink')
    # Preserve two clear walkways at the centre and a service opening near the back.
    for x in [1.042,6.177]:
        for i in range(11):
            y=-17.04+i*3.027
            m.box(x,y,.11,.125,.125,2.236,'sill')
            m.box(x,y,2.346,.16,.155,.084,'service')
            if i!=10:
                glass(m,x,y+1.5135,.395,.026,2.91,1.816)
                for z in (.315,2.211):m.box(x,y+1.514,z,.104,3.022,.084,'steel')
    for i in range(8):
        y=-15+i*4.035
        for s in SIDES:
            m.rot(CX+s*.228,y,.123,.641,.099,.009,'yellow',(0,0,s*.687))
    for y in (-8.73,8.73):
        m.box(CX,y,.119,2.723,.921,.028,'grille')
        for i in range(16):m.box(CX-1.243+i*.165,y,.147,.084,.87,.028,'galv')
    # Access interlocks and low guide rail on the open side.
    for start,stop in [(-16,-3),(3,19)]:
        for k in range(5):
            y=start+(stop-start)*k/4
            m.box(16.16,y,.11,.166,.172,1.628,'frameblue')
            m.cyl(16.16,y,1.738,.121,.187,'lamp')
        for h in (.55,1.53):m.box(16.16,(start+stop)/2,h,.105,stop-start,.113,'steel')
    m.group('Drive trunking')
    for x in [L-4.611,L+4.699,R-4.654]:
        m.box(x,3.145,.11,.3,35.35,.177,'gun')
        for a in [-.081,.081]:
            m.rod((x+a,-14.531,.311),(x+a,21.11,.311),.063,'galv',8)
        for y in range(-14,21,2):m.box(x,y,.116,.369,.11,.305,'steel')


def mounted_dispatch(sc):
    # Extend the standalone hand-off through the wall onto the core's rollers.
    moving=sc.objects['Unit 15 chassis']
    for f in range(1,FRAMES+1):
        u=min(1,max(0,(f-23)/52))
        moving.location.x=R+(22.03-R)*u*u*(3-2*u)
        moving.keyframe_insert(data_path='location',index=0,frame=f)
