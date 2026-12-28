from works import *
from envelope import open_wall
from mathutils import Matrix

BORE=(-8.57,.276)

def trestle(m,y):
    # Link the four anchor blocks and brace each face of the tapered column.
    # Coordinates here share the linkage's construction frame, before drive().
    B=m.box;R=m.rod;C=m.cyl
    x=-1.609
    def leg(a,b,z):
        t=(z-.694)/5.70
        return Vector((x+a*(1.117-.952*t),y+b*(1.063-.646*t),z))
    m.group('Foundation ties')
    for a in (-1,1):
        B(x,y+a*1.063,.104,2.27,.458,.231,'concrete',.019)
        B(x+a*1.117,y,.104,.458,2.14,.231,'concrete',.019)
        for b in (-1,1):
            X,Y,_=leg(a,b,.694)
            B(X,Y,.104,1.013,.978,.19,'concrete',.047)
            B(X,Y,.293,.864,.847,.396,'concrete',.033,.926)
            B(X,Y,.68,.758,.742,.066,'iron',.024)
            B(X,Y,.747,.508,.476,.12,'gun')
            for i in (-1,1):
                for j in (-1,1):
                    u,v=X+i*.303,Y+j*.292
                    C(u,v,.737,.064,.028,'steel',12)
                    C(u,v,.763,.049,.061,'iron',6)
                    C(u,v,.822,.025,.036,'galv',10)
    m.group('Braced legs')
    levels=(.857,2.683,4.413,5.917)
    for a in (-1,1):
        for b in (-1,1):
            # Back-to-back channels with wide flange faces and plated joints.
            p,q=leg(a,b,.795),leg(a,b,6.27)
            m.beam(p,q,.287,.275,'iron')
            for side in (-1,1):
                d=Vector((0,.151*side,0))
                m.beam(p+d,q+d,.362,.046,'gun')
            for z in levels:
                X,Y,_=leg(a,b,z)
                B(X,Y,z-.115,.387,.412,.23,'gun',.027)
                B(X,Y+.213*b,z-.141,.34,.041,.298,'power',.033)
                for i in (-1,1):
                    for j in (-1,1):
                        u=X+.109*i;h=z+.09*j
                        R((u,Y+b*.227,h),(u,Y+b*.263,h),.026,'steel',6)
        for z in levels:
            m.beam(leg(a,-1,z),leg(a,1,z),.136,.132,'gun')
            m.beam(leg(-1,a,z),leg(1,a,z),.154,.125,'power')
        for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
            for sign in (-1,1):
                d=Vector((0,sign*.036,0))
                m.beam(leg(sign,a,lo)+d,leg(-sign,a,hi)+d,.095,.064,'steel' if j==0 else 'gun')
                d=Vector((sign*.036,0,0))
                m.beam(leg(a,sign,lo)+d,leg(a,-sign,hi)+d,.096,.064,'gun')
    m.group('Samson post')
    B(x,y,6.145,1.083,1.426,.159,'iron')
    B(x,y,6.298,.912,1.36,.163,'gun')
    R((x,y-.897,6.641),(x,y+.897,6.641),.318,'iron')
    for b in (-1,1):
        R((x,y+b*.751,6.641),(x,y+b*.905,6.641),.265,'steel')
        R((x,y+b*.904,6.641),(x,y+b*.953,6.641),.134,'gun',12)


def roofing(m,x,y,w,d,h,pitch):
    # Form real flutes on the old short sheets. Newer long pans have folded
    # edges. Both run down slope, with colour breaks at the physical joints.
    old=m.g==1
    panels=10 if old else 17
    step=(d+.66)/panels
    width=w/2+.342
    slope=math.tan(pitch)
    ridge=h+width*slope
    tones=('777673','777B7D','888988','878581','8D8B87','797F84') if old else ('8B999E','959FA4','919B9F','98A3A7','9CA4A6')
    m.group('Roof sheets')
    for side in (-1,1):
        def height(u):return ridge-u*slope
        def strip(u,v,z,length,depth,thick,mat):
            m.rot(x+side*u,v,height(u)+z,length/cos(pitch),depth,thick,mat,(0,pitch*side,0))
        for j in range(panels):
            v0=y+(j-panels/2)*step
            v=v0+step/2
            for row in range(2 if old else 1):
                k=m.rand.choice(tones)
                start,end=(0,width)
                if old:start,end=(0,width*.515) if not row else (width*.5,width)
                # Subdivide along the run for local weathering in vertex colours.
                slices=9 if old else 18
                cross=36 if old else 4
                base=len(m.m.vertices)
                for i in range(slices+1):
                    u=start+(end-start)*i/slices
                    for t in range(cross+1):
                        wave=.029*cos(t*tau/6) if old else .004*cos(t*pi/2)
                        z=height(u)+.133+wave+(.014 if old and not row else 0)
                        m.m.vertices.append((x+side*u,v0+t*step/cross,z))
                        if i and t:
                            n=base+i*(cross+1)+t
                            quad=(n-cross-2,n-1,n,n-cross-1)
                            m.m.face(quad if side>0 else quad[::-1],k)
                if old:
                    for u in (start+.133,end-.103):
                        for t in (1,3,5):
                            m.cyl(x+side*u,v0+t*step/6,height(u)+.15,.032,.039,'iron',8)
                    if row:
                        strip(start+.065,v,.146,.041,step,.032,'6D5444')
                        for t in range(6):
                            if m.rand.random()<.35:
                                length=m.rand.uniform(.17,.715)
                                strip(end-length/2,v0+(t+.5)*step/6,.107,length,.033,.006,'8D593D')
            strip(width/2,v0,.168 if old else .161,width,.038,.049 if old else .086,'795D4B' if old and j%4==1 else 'zincfold')
            if not old:strip(width/2,v0,.205,width,.056,.021,'galv')
        # Rake flashing and ridge cap, with lapped lengths and gutter straps.
        for sign in (-1,1):
            strip(width/2,y+sign*(d/2+.334),.073,width+.025,.072,.224,'zincfold')
        for j in range(5):
            dy=(d+.73)/5
            strip(.15,y+(j-2)*dy,.224,.34,dy+.012,.047,'zincpanel' if j%2 else 'galv')
        for j in range(11):
            m.box(x+side*(width+.054),y+(j-5)*(d+.417)/10,h-.204,.226,.069,.239,'gun')
    if old:
        # Flashed penetration and discoloured apron around the flue.
        m.rot(x+2.665,y+1.92,height(2.665)+.195,.97,.87,.062,'635C55',(0,pitch,0))
        m.cyl(x+2.665,y+1.92,height(2.665)+.181,.347,.241,'iron',24)
    else:
        m.box(x+.637,y+.496,6.082,2.245,2.62,.393,'zincfold')


def jack(m):
    B=m.box;R=m.rod;C=m.cyl
    y=-.141
    trestle(m,y)
    m.group('Walking beam',(-1.609,y,6.641))
    for h in [6.725,7.459]:B(-1.105,y,h,6.181,.724,.118,'power')
    B(-1.105,y,6.786,6.147,.16,.711,'power')
    for i in range(8):B(-3.982+.791*i,y,6.766,.099,.65,.777,'power')
    for a in [-1,1]:
        # Curved horse head. The cable runs tangent to the outer rail.
        Y=y+.344*a
        left=[];right=[]
        for j in range(18):
            t=-.629+j*.0671
            left.append((-1.609-3.289*cos(t),Y,6.641+3.289*sin(t)))
            right.append((-1.609-2.957*cos(t),Y,6.641+2.957*sin(t)))
            if j>0:
                m.beam(left[-2],left[-1],.111,.128,'power')
                m.beam(right[-2],right[-1],.124,.141,'power')
            if j%3==0:m.beam(right[-1],(-3.776,Y,6.953),.157,.106,'power')
        if a==-1:
            # Continuous rolled wear plate between the two cheek plates.
            m.m.solid([[(u+off,vv,w) for off,vv in
                       [(-.034,y-.378),(-.034,y+.378),(.049,y+.378),(.049,y-.378)]]
                       for u,_,w in left],'864B32')
        for j in range(1,18):
            m.beam(tuple((Vector(left[j])+Vector(right[j]))*.5),tuple((Vector(left[j-1])+Vector(right[j-1]))*.5),.287,.064,'power')
        outline=left+[(-3.472,Y,7.562),(-3.511,Y,6.481)]
        m.m.solid([[(u,v+d,w) for u,v,w in reversed(outline)] for d in [.044,-.044]],'power')
        for i in range(4):
            u,v,w=right[3+i*4]
            R((u,v-.139,w),(u,v+.139,w),.091,'gun')
        R((-1.609,Y,6.641),(-1.609,Y+.552*a,6.641),.187,'galv')

    m.group('Reduction gear')
    B(1.519,y,.117,2.064,1.346,2.143,'gun',.161)
    R((1.553,y-1.09,2.312),(1.553,y+1.09,2.312),.481,'gun')
    m.group('Counterweights',(1.553,y,2.312))
    for a in [-1,1]:
        Y=y+a*.857
        m.beam((1.89,Y,3.232),(1.101,Y,1.203),.301,.164,'power')
        R((1.131,Y-.151,1.426),(1.131,Y+.151,1.426),.662,'power',28)
        R((1.131,Y-.181,1.426),(1.131,Y+.181,1.426),.222,'gun')
        R((1.89,Y-.188,3.232),(1.89,Y+.188,3.232),.201,'galv')
        m.group('Pitman '+str(a),(1.89,Y,3.232))
        m.beam((1.89,Y,3.232),(1.674,Y,6.982),.149,.152,'power')
        m.group('Counterweights')
    # Offset reduction input. Both V-belts run outboard of the crank.
    m.group('Reduction gear')
    B(2.537,y,.117,1.42,1.213,1.609,'gun',.096)
    for i in range(7):B(2.791+i*.062,y,.17,.025,1.253,1.417,'steel')
    R((2.985,y-1.459,1.458),(2.985,y+.613,1.458),.128,'steel')
    m.group('Belt and pulleys')
    for v in (y-1.195,y-1.378):
        belt(m,2.985,v,1.458,4.01,.915,.494,.191)
    for x,z,r in [(2.985,1.458,.494),(4.01,.915,.191)]:
        R((x,y-1.463,z),(x,y-1.487,z),r*.481,'steel',22)
        for j in range(8):
            u=x+.365*r*cos(tau*j/8);v=z+.365*r*sin(tau*j/8)
            R((u,y-1.475,v),(u,y-1.51,v),r*.044,'iron',6)


def drive(m):
    # Build the linkage in its own frame. At top stroke the crank pin
    # is down and the pitman joins the far end of the raised beam.
    jack(m)
    p=Vector(m.pivots['Walking beam'])
    q=Vector(m.pivots['Counterweights'])
    crank=Vector(m.pivots['Pitman 1'])
    link=Vector((1.674,crank.y,6.982))
    # Longer crank, symmetric stroke around the walking beam's neutral pose.
    arm=(crank-q).xz.length
    length=(link-q).xz.length
    # At full lift the crank and pitman are on the same line.
    def angle(distance):
        lo,hi=-.45,.45
        for i in range(32):
            a=(lo+hi)/2
            end=p+Matrix.Rotation(a,3,'Y')@(link-p)
            if (end-q).xz.length>distance:lo=a
            else:hi=a
        return a
    a=angle(length-arm)
    m.beam_travel=a-angle(length+arm)
    rot=Matrix.Rotation(a,3,'Y')
    end=p+rot@(link-p)
    crankangle=atan2(crank.x-q.x,crank.z-q.z)
    targetangle=pi+atan2(end.x-q.x,end.z-q.z)
    turn=Matrix.Rotation(targetangle-crankangle,3,'Y')
    assert abs((end-q).xz.length+arm-length)<1e-5
    for part,center,rotation in [('Walking beam',p,rot),('Counterweights',q,turn)]:
        mesh=m.parts[part]
        mesh.vertices=[center+rotation@(Vector(v)-center) for v in mesh.vertices]
    m.group('Crosshead',tuple(end))
    m.rod(end-Vector((0,.847,0)),end+Vector((0,.847,0)),.145,'gun')
    for s in (-1,1):
        key='Pitman '+str(s)
        u=q+turn@(Vector(m.pivots[key])-q)
        v=Vector((end.x,u.y,end.z))
        m.parts.pop(key)
        m.group(key,tuple(u))
        m.beam(u,v,.149,.152,'power')
        for k in (u,v):
            m.rod(k-Vector((0,.146,0)),k+Vector((0,.146,0)),.217,'iron',22)
            m.rod(k-Vector((0,.183,0)),k+Vector((0,.183,0)),.121,'steel',16)

    m.group('Bridle',(-4.953,-.141,6.679))
    for s in (-1,1):
        m.rod((-4.953,-.141+.344*s,6.679),(-4.953,-.141+.344*s,5.396),.008,'iron')
    m.group('Rod clamp',(-4.953,-.141,5.396))
    m.box(-4.953,-.141,5.297,.216,.868,.144,'power')
    m.cyl(-4.953,-.141,5.428,.082,.098,'gun')
    m.cyl(-4.953,-.141,5.526,.071,.023,'brass')
    m.group('Polished rod',(-4.953,-.141,2.085))
    m.cyl(-4.953,-.141,2.085,.021,3.253,'bright')
    m.group('Drive shafts')
    m.rod((4.01,-1.457,.915),(4.01,4.138,.915),.113,'steel')
    for y in (-1.1,.77,2.68):
        m.box(4.01,y,.104,.592,.442,.793,'gun')
        m.box(4.01,y,.105,.701,.761,.142,'concrete')
        m.rod((4.01,y-.224,.915),(4.01,y+.224,.915),.225,'iron',20)
    for x in (-2.73,-.49):
        for y in (-1.204,.922):
            m.box(x,y,.103,1.003,1.03,.152,'mortar')
    # Uniform scale preserves the bearing centres and both pitman lengths.
    s=(m.h-.103)/(max(v.z for v in m.parts['Walking beam'].vertices)-.103)
    def place(v):
        x,y,z=v
        return ((x+4.953)*s+BORE[0],(y+.141)*s+BORE[1],.103+(z-.103)*s)
    for part in m.parts.values():part.vertices=[place(v) for v in part.vertices]
    m.pivots={k:place(v) for k,v in m.pivots.items()}
    x,y,z=place((4.01,4.138,.915))
    m.group('Geared motor')
    m.box(x,y,.104,3.37,3.042,z-.704,'concrete')
    m.rod((x,y-1.51,z),(x,y+1.217,z),.791,'gun',32)
    for j in range(17):
        m.rod((x,y-1.248+j*.143,z),(x,y-1.204+j*.143,z),.847,'steel',28)
    for v in (y-1.479,y+1.235):
        m.rod((x,v,z),(x,v+.114,z),.877,'iron',28)
    m.box(x,y,z+.8,.721,.782,.441,'gun',.062)
    m.group('Shaft housing')
    for j in range(3):
        a,b=place((4.01,-1.1+j*1.89,.915)),place((4.01,min(4.138,.77+j*1.89),.915))
        m.rod(a,b,.284,'green',24)
        for f in (.08,.92):
            c=Vector(a).lerp(Vector(b),f)
            m.rod(c,c+Vector((0,.086,0)),.317,'steel')
    # A perforated face keeps the belt silhouette visible.
    m.group('Belt guard')
    for j in range(14):
        f=j/13
        u=2.466+f*1.771
        z=1.61-.746*f
        for v in (-1.78,-1.68):
            m.rod(place((u,v,z-.618)),place((u,v,z+.636)),.011,'iron',6)
    for j in range(11):
        h=j*.126-.618
        m.rod(place((2.466,-1.78,1.61+h)),place((4.237,-1.78,.864+h)),.029 if j in (0,10) else .009,'yellow' if j in (0,10) else 'gun',8)
    for h in (-.618,.636):
        m.beam(place((2.466,-1.574,1.61+h)),place((4.237,-1.574,.864+h)),.079,.409,'power')
    m.group('Crank enclosure')
    for a,b in [((-.91,-3.24),(7.58,-3.24)),((7.58,-3.24),(7.58,3.56)),
                ((7.58,3.56),(-.91,3.56)),((-.91,3.56),(-.91,-3.24))]:
        n=ceil(math.dist(a,b)/1.83)
        for j in range(n*9+1):
            t=j/(n*9)
            u,v=a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t
            m.cyl(u,v,.105,.048 if j%9==0 else .009,1.838,'iron',8)
            if not j%9:m.box(u,v,.107,.16,.16,.113,'steel')
        for j in range(10):
            z=.162+.196*j
            m.rod((*a,z),(*b,z),.038 if j in (0,9) else .009,'yellow' if j==9 else 'gun',8)
    m.box(6.97,-3.322,1.01,.341,.157,.45,'yellow')
    m.rod((6.97,-3.438,1.275),(6.97,-3.367,1.275),.088,'red')
    m.beam((5.883,-3.268,.22),(7.523,-3.268,1.886),.052,.055,'steel')
    return place((-4.953,-.141,0))[:2]

def enclosure(m):
    old=m.g==1
    x,y=(7.38,8.367) if old else (-6.25,7.43)
    w,d,h=(10.42,9.46,6.423) if old else (11.54,9.97,5.51)
    f=y-d/2;rear=y+d/2;left=x-w/2;right=x+w/2
    mat='brick' if old else 'cream'
    B=m.box;R=m.rod
    m.group('Pump house walls')
    wall(m,x,rear,.109,w,h-.109,mat,False,False)
    for side in (-1,1):
        X=x+side*w/2
        B(X,y,.107,.29,d,.431,'concrete')
        open_wall(m,side,X,f,rear,.538,h,mat,
                  [(y+i*2.918,2.584,2.264,2.04,4,3) for i in (-1,0,1)])
        if not old:B(X+side*.106,y,1.813,.037,d,.57,'green')
        for v in (f+.117,rear-.117):
            B(X,v,.108,.345,.362,h-.14,'rock' if old else 'steel')
            B(X,v,.11,.443,.419,.727,'concrete')
    if old:
        for a in (-1,1):
            wall(m,x+a*4.475,f,.108,1.47,h-.108,'brick',False,False)
            B(x+a*3.784,f-.132,.105,.189,.194,5.355,'iron')
        wall(m,x,f,5.417,7.484,h-5.417,'brick',False,False)
        for j in range(6):B(x,f-.132,4.84+j*.101,7.403,.184,.084,'zincseam')
        for a in (-1,1):
            B(x+a*2.431,y,4.861,.083,5.04,.12,'gun')
            m.lamp(x+a*2.431,y-2,4.56,648)
            m.cyl(x+a*3.386,f+.269,.105,.162,.16,'iron',24)
            m.roundpipe([(x+a*3.386,f+.269,.174),(x+a*3.386,f+.269,4.1),
                         (x+a*3.386,y+2.251,4.1),(x+a*3.386,y+2.251,.211)],.111,'copper')
    else:
        open_wall(m,0,f,left,left+2.468,.109,h,mat,[])
        open_wall(m,0,f,left+4.073,right,.109,h,mat,
                  [(x+.35,2.654,2.536,1.941,4,3),(x+3.978,2.654,2.497,1.941,4,3)])
        wall(m,left+3.267,f,2.807,1.61,h-2.807,mat,False,False)
        B(left+3.267,f,.11,1.619,.151,2.7,'gun',.045)
        B(left+3.267,f-.094,.246,1.435,.049,2.422,'steel')
        B(left+3.267,f-.126,1.521,.999,.042,.728,'glass')
        B(left+3.806,f-.196,1.155,.239,.118,.054,'silver')
        for x0,l in ((left+1.176,2.33),(x+2.152,7.112)):B(x0,f-.113,1.813,l,.028,.57,'green')
        for u in (x+.35,x+3.978):
            bench(m,u,f+1.644,.121,2.341,1.17,1.045,'steel')
            rack(m,u,f+2.967,.119,3.682)
            panel(m,u,f+2.302,2.488,.755,.61)
            m.lamp(u,f+1.455,4.884,421)
        for u in (x-4.718,x+2.392):
            panel(m,u,f-.251,1.267,.836,.854)
            m.roundpipe([(u,f-.257,1.336),(u,f-.257,.675),(left+.498,f-.257,.675),(left+.498,f-.257,.178)],.046)
        m.lamp(left+3.244,f-.352,3.125,142)
        B(left+3.244,f-.251,3.324,.108,.616,.106,'gun')
    m.group('Pitched roof')
    pitch=.23 if old else .123
    for side in (-1,1):
        length=(w/2+.342)/cos(pitch)
        center=x+side*(w/2+.342)/2
        Z=h+length*sin(pitch)/2
        m.rot(center,y,Z,length,d+.67,.158,'zincseam',(0,pitch*side,0))
        for j in range(10):
            x0=x+side*(j+.5)*w/20
            for v in (f,rear):B(x0,v,h-.061,w/20+.009,.185,.127+math.tan(pitch)*(w/2-abs(x-x0)),'zincfold')
        u=x+side*(w/2+.399)
        B(u,y,h-.177,.194,d+.72,.189,'steel')
        for v in (f+.442,rear-.442):
            m.roundpipe([(u,v,h-.108),(u,v,h-.454),(u-side*.177,v,h-.766),
                         (u-side*.177,v,.447),(u+.098*side,v,.187)],.082,'galv')
            for z in (1,3.24,h-.97):m.cyl(u-side*.177,v,z,.101,.058,'gun')
    roofing(m,x,y,w,d,h,pitch)
    if old:
        flue(m,x+2.665,y+1.92,6.981,.233,1.602)
        m.group('Gable vents')
        for side in (-1,1):
            v=y+side*(d/2+.073)
            B(x,v,h+.177,2.184,.121,.638,'gun')
            for j in range(6):
                m.rot(x,v+side*.086,h+.235+.098*j,2.054,.138,.036,'steel',(-side*.412,0,0))
            for u in (-1,1):
                B(x+u*1.081,v+side*.057,h+.154,.067,.189,.712,'iron')
            B(x,v,h+.816,2.317,.369,.054,'galv')
    else:louvre(m,x+.637,y+.496,6.465,2.061,2.428,1.161)

def pipeline(m,pts,r,k,risers=True):
    m.roundpipe(pts,r,k)
    for a,b in zip(pts,pts[1:]):
        delta=Vector(b)-Vector(a)
        if delta.length<1.563:continue
        axis='Z' if delta.z else 'Y' if delta.y else 'X'
        for j in range(ceil(delta.length/4.07)):
            x,y,z=Vector(a)+delta*(j+.5)/ceil(delta.length/4.07)
            flange(m,x,y,z,r,axis)
            if not risers or axis=='Z' or z<.8:continue
            m.box(x,y,.104,.617,.602,.236,'concrete')
            m.box(x,y,.326,.147,.153,z-r-.28,'gun')
            m.box(x,y,z-r-.119,.638,.311,.128,'steel')

def separator(m):
    old=m.g==1
    B=m.box;R=m.rod;C=m.cyl
    x,y,z,r,l=(.655,-6.,2.016,1.172,5.378) if old else (.74,-6.,2.516,1.476,8.42)
    m.group('Receiver on saddles')
    cylinder(m,x,y,z,r,l,'885240' if old else 'silver','X')
    for a in (-1,1):
        X=x+a*l*.473
        R((X-.079,y,z),(X+.079,y,z),r+.064,'steel',44)
        for i in range(24):
            t=tau*i/24
            m.rod((X-.113,y+r*cos(t),z+r*sin(t)),(X+.113,y+r*cos(t),z+r*sin(t)),.061,'gun',6)
        B(x+a*l*.3,y,.11,.933,1.79*r,.43,'concrete')
        B(x+a*l*.3,y,.532,.501,1.297*r,z-.502,'steel',.03)
        C(x+a*.723,y,z+r-.044,.075,.514,'silver')
        gauge(m,x+a*.723,y,z+r+.53,.305 if old else .371)
    if not old:
        # Edge stripes separate the green identification band from the steel.
        B(x,y-r,z-.177,l-.12,.069,.344,'green')
        for offset in (-.152,.152):
            R((x-l*.49,y-r,z+offset),(x+l*.49,y-r,z+offset),.023,'cream')
        for j in range(6):m.ring(x-3.56+j*1.424,y,z,r+.02,.032,'galv','X')
    for j in range(18):
        X=x+l/2+r*.35
        t=j*tau/18
        R((X-.118,y+.422*r*cos(t),z+.422*r*sin(t)),(X+.068,y+.422*r*cos(t),z+.422*r*sin(t)),.052,'iron',6)
    R((X-.21,y,z),(X+.039,y,z),.497*r,'steel',32)
    R((X+.038,y,z),(X+.053,y,z),.388*r,'silver',32)
    # Domed end plate, bolted service cover and local pressure readout.
    R((X+.069,y,z),(X+.432,y,z),.189,'gun',16)
    flange(m,X+.313,y,z,.191,'X')
    C(x+l*.298,y-.51,z+r-.159,.092,.61,'steel')
    gauge(m,x+l*.298,y-.51,z+r+.461,.296)
    for j in range(13):
        t=.18+j*.221
        u=x+l*.298+.231*cos(t);v=z+r+.461+.231*sin(t)
        R((u,y-.678,v),(u,y-.702,v),.016,'gun',8)
    if old:
        # Lap joints and rivets along the receiver's visible shell.
        for u in (x-1.14,x+1.14):
            m.ring(u,y,z,r+.014,.038,'644233','X',40)
            for j in range(30):
                a=j*tau/30
                R((u,y+r*cos(a),z+r*sin(a)),(u,y+(r+.074)*cos(a),z+(r+.074)*sin(a)),.034,'iron',8)
        R((x-2.518,y-.855,z+.807),(x+2.518,y-.855,z+.807),.038,'gun')
    m.group('Oil outlet')
    pipeline(m,[(x+l*.421,y,z),(10.728,y,z),(10.728,y,.45),(15,y,.45)],.145,'silver')
    for i in range(3):R((11.803+.164*i,y,.45),(11.906+.164*i,y,.45),.165,'green')
    R((8.278,y,z),(8.278,y-.646,z),.104,'gun')
    valve(m,8.278,y-.697,z,.392)
    return x-l*.468,y,z

def tree(m,x,y,target):
    B=m.box;C=m.cyl;R=m.rod
    old=m.g==1
    m.group('Casing and production tree')
    C(x,y,.104,1.213,.377,'concrete',32)
    C(x,y,.456,.716,.601,'gun',28)
    C(x,y,.619,.383,2.28 if old else 4.132,'steel',32)
    for z in ([.718,1.172,1.613,2.536] if old else [.719,1.334,2.243,2.944,3.757,4.423]):
        flange(m,x,y,z,.423,'Z')
    if old:
        C(x,y,2.687,.256,.433,'iron')
        C(x,y,3.11,.205,.228,'silver')
        for h in (3.34,3.413,3.495):
            C(x,y,h,.129,.069,'brass')
        m.group('Insulated feed')
        pipeline(m,[(x,y,2.008),(x,-6,2.008),target],.142,'power')
        # Steam enters the annular jacket, never the oil casing.
        m.group('Heating jacket')
        R((x,-.833,2.008),(x,-4.804,2.008),.263,'galv')
        for j in range(7):flange(m,x,-1.02-j*.592,2.008,.231)
        pipeline(m,[(-15,0,.45),(-12,0,.45),(-12,-1.45,.45),(-12,-1.45,2.008),(x,-1.45,2.008)],.137,'power')
        m.roundpipe([(x,-4.48,1.86),(x,-4.48,.397),(-12,-4.48,.397),(-12,-4.48,.14)],.076,'steel')
        return
    # Actuated master and swab valves, one flowing wing and a blind service wing.
    C(x,y,4.72,.186,.345,'steel')
    C(x,y,4.97,.343,.434,'green')
    m.group('Wellhead valve',(x,y,5.405))
    B(x,y,5.405,.511,.074,.082,'yellow')
    m.group('Wing valves')
    for h in (1.819,3.361):
        R((x-1.274,y,h),(x+1.278,y,h),.183,'silver',24)
        for side in (-1,1):
            u=x+side*.927
            flange(m,u,y,h,.209,'X')
            R((u,y,h),(u,y-.551,h),.111,'gun')
            if h<2:valve(m,u,y-.566,h,.282)
            else:R((u,y-.24,h),(u,y-.664,h),.274,'green')
    m.group('Insulated feed')
    u=x+3.49
    pipeline(m,[(x+1.22,y,1.819),(u,y,1.819),(u,-6,1.819),(u,-6,target[2]),target],.13,'silver')
    R((x+1.65,y,1.819),(x+2.279,y,1.819),.27,'gun')
    C(x+1.95,y,1.819,.139,.627,'steel')
    valve(m,x+1.95,y,2.451,.284,'red','Z')
    m.group('Heating jacket')
    R((u,-1.078,1.819),(u,-4.458,1.819),.223,'galv')
    for j in range(6):flange(m,u,-1.209-j*.612,1.819,.192)
    # Below-deck steam conduit rises beside the process rack.
    pipeline(m,[(-15,0,.45),(-11.97,0,.45),(-11.97,-2.93,.45),(-11.97,-2.93,.226),
                (u,-2.93,.226),(u,-2.93,1.819)],.104,'power')
    m.group('Submersible pump drive')
    B(-12.87,1.52,.105,2.278,1.066,.217,'concrete')
    for i in range(2):
        a=-13.339+i*.966
        B(a,1.52,.316,.958,.865,2.264,'green',.047)
        B(a,1.068,.431,.884,.061,2.008,'cream')
        B(a,1.023,1.858,.502,.058,.331,'gun')
        B(a,.989,1.952,.394,.02,.174,'glass')
        for j in range(8):B(a,1.021,.636+j*.069,.622,.043,.033,'steel')
        for j,k in enumerate(('teal','red','yellow')):B(a-.14+.14*j,.994,1.693,.069,.064,.063,k)
    for i in (-1,0,1):
        v=y+.113*i
        m.roundpipe([(-12.442,1.54,1.13),(-11.813,1.54,1.13),(-11.813,1.54,.25),
                     (x-.624,1.54,.25),(x-.624,v,.25),(x-.624,v,1.221),(x,v,1.221)],.046,'rubber')
        R((x-.534,v,1.221),(x-.385,v,1.221),.074,'brass')
    B(-11.184,1.54,.11,2.297,.521,.119,'steel')
    gauge(m,x,y-.381,1.481,.198)

def scrubber(m):
    x=8.;y=5.12
    B=m.box;C=m.cyl;R=m.rod
    m.group('Vertical scrubber')
    C(x,y,.109,2.186,.459,'concrete',40)
    C(x,y,.508,1.51,1.421,'gun',40)
    tank(m,x,y,1.715,1.431,10.269,'silver',.145)
    m.oval(x,y,11.974,1.435,1.435,1.018,'silver',40)
    for z in (1.84,3.59,7.437,11.878):m.ring(x,y,z,1.472,.066,'steel')
    C(x,y,12.841,.366,.558,'gun',24)
    flange(m,x,y,13.356,.364,'Z')
    gauge(m,x+.263,y-1.387,11.526,.244)
    m.group('Closed gas header')
    # Common export header for both gaseous products.
    pipeline(m,[(2.32,-6,3.718),(2.32,-6,6.82),(2.32,y,6.82),(x,y,6.82)],.148,'galv',False)
    for v in (-3.434,1.76,5.12):
        for dx in (-.582,.582):
            B(2.32+dx,v,.105,.749,.751,.447,'concrete')
            B(2.32+dx,v,.53,.181,.179,5.99,'gun')
        B(2.32,v,6.515,1.531,.275,.157,'steel')
        m.beam((1.742,v,4.822),(2.902,v,6.48),.114,.115,'steel')
    # Flange crown sets the maximum at exactly 15 metres.
    r=.15
    top=15-r*1.46
    pipeline(m,[(x,y,13.27),(x,y,top),(x,11.756,top),(x,11.756,.45),(x,15,.45)],r,'steel',False)
    for dx in (-.51,.51):
        B(x+dx,11.756,.104,.668,.669,.429,'concrete')
        B(x+dx,11.756,.514,.169,.171,top-.823,'gun')
    for j in range(6):
        h=.71+j*2.29
        B(x,11.756,h,1.174,.113,.106,'steel')
        m.beam((x-.48,11.937,h),(x+.48,11.937,h+2.237),.078,.089,'steel')
    m.group('Produced water and condensate')
    pipeline(m,[(1.51,-6,1.292),(1.51,-6,.45),(1.51,-3.67,.45),(14,-3.67,.45),(14,15,.45)],.111,'blue')
    pipeline(m,[(x,y,2.139),(11.711,y,2.139),(11.711,y,.45),(14,y,.45)],.092,'steel')
    for u,v in ((9.98,5.12),(4.65,-3.67)):
        h=2.139 if u>9 else .45
        C(u,v,h,.088,.42,'steel')
        valve(m,u,v,h+.421,.261,'blue','Z')
    m.group('Level control and relief')
    for u in (-1.834,3.451):
        m.roundpipe([(u,-6.824,3.612),(u,-7.721,3.612),(u,-7.721,1.44),(u,-6.824,1.44)],.068,'brass')
        C(u,-7.721,1.76,.106,1.53,'gun')
        C(u,-7.721,1.855,.114,.666,'teal')
        for j in range(9):B(u+.143,-7.801,1.87+.153*j,.116,.068,.026,'white')
    C(-.88,-6,3.798,.148,.743,'gun')
    C(-.88,-6,4.524,.246,.433,'red')
    m.roundpipe([(-.88,-6,4.411),(-.88,-4.96,4.411),(-.88,-4.96,1.055),(12,-4.96,1.055),(12,14.023,1.055),(12,14.023,.45),(12,15,.45)],.089,'steel')
    for a,b in [(3,-4.96),(7,-4.96),(11,-4.96),(12,-2),(12,2),(12,7),(12,11)]:
        B(a,b,.106,.191,.233,.872,'steel')
    for z in (3.6,7.33):
        R((x-.51,y-1.21,z),(x-.51,y-1.766,z),.172,'iron')
        gauge(m,x-.51,y-1.768,z,.221)
    m.roundpipe([(x-.51,y-1.664,7.33),(x-1.018,y-1.664,7.33),(x-1.018,y-1.664,3.6),(x-.51,y-1.664,3.6)],.052,'brass')
    m.group('Inspection gallery')
    for j in range(48):
        t=tau*(j+.5)/48
        m.rot(x+1.962*cos(t),y+1.962*sin(t),10.37,1.022,.268,.116,'iron',(0,0,t))
        if j%3==0:
            C(x+2.421*cos(t),y+2.421*sin(t),10.39,.048,1.104,'yellow')
            R((x+1.423*cos(t),y+1.423*sin(t),9.166),(x+2.42*cos(t),y+2.42*sin(t),10.317),.077,'steel')
        if j not in (38,39,40):
            for z in (10.958,11.484):
                m.beam((x+2.421*cos(tau*j/48),y+2.421*sin(tau*j/48),z),
                       (x+2.421*cos(tau*(j+1)/48),y+2.421*sin(tau*(j+1)/48),z),.064,.068,'yellow')
    u=x+1.052;v=y-2.276
    ladder(m,u,v,.112,11.477)
    for j in range(10):
        z=2.611+j*.797
        m.tube([(u+.53*cos(i*pi/12),v-.643*sin(i*pi/12),z) for i in range(13)],.033,'yellow',8)
    for i in (2,6,10):C(u+.53*cos(i*pi/12),v-.643*sin(i*pi/12),2.61,.026,7.177,'yellow')

def apron(m):
    B=m.box
    m.group('Inspection walk')
    for x in range(-11,12,2):
        B(x,-10.635,.105,.21,2.123,.512,'gun')
        B(x,-10.635,.105,.427,2.286,.089,'steel')
    for v in (-11.676,-9.599):
        B(0,v,.438,22.177,.118,.189,'gun')
        B(0,v,.612,22.177,.094,.057,'yellow')
    for j in range(162):
        B(-11+j*.137,-10.634,.527,.108,2.039,.104,'steel')
    stairs(m,-12.02,-10.629,.639,3,1.471,.314)
    if m.g==2:
        # Valve service platform branches off the transverse inspection walk.
        x=BORE[0]
        B(x,-5.267,.492,2.412,8.657,.115,'gun')
        for j in range(62):
            B(x,-9.519+.14*j,.603,2.414,.102,.046,'galv')
        for u in (x-1.142,x+1.142):
            for v in (-9.341,-6.64,-3.523,-1.222):B(u,v,.104,.199,.202,.396,'steel')
            rail(m,(u,-9.532,.64),(u,-2.318 if u<x else -1.172,.64))
        stairs(m,x-2.773,-1.674,.648,3,1.221,.526)
    for x in (-11,11):
        if x>0:rail(m,(x,-11.661,.627),(x,-9.619,.627))
        for j in range(3):
            B(x*.925,-9.51+j*.31,.103,1.446,.298,.161*(3-j),'steel')
            B(x*.925,-9.373+j*.31,.082+.161*(3-j),1.447,.04,.057,'yellow')
        rail(m,(x,-9.616,.627),(x,-8.69,.119))
    for x in [-10.95,10.95]:
        for y in [-12.973,12.744]:
            m.cyl(x,y,.103,.133,.902,'gun')
            m.cyl(x,y,.728,.135,.153,'yellow')
    if m.g==2:
        rail(m,(-7.362,-9.637,.639),(-3.854,-9.637,.639))
        rail(m,(-1.463,-9.637,.639),(9.28,-9.637,.639))
        for i in range(3):
            B(-2.934,-9.49+i*.301,.103,1.27,.29,.155*(3-i),'steel')

def build(m):
    if m.g==1:
        x,y=drive(m)
    else:
        x,y=BORE
        scrubber(m)
    pad(m,30,30,k='paving')
    enclosure(m)
    tree(m,x,y,separator(m))
    apron(m)
    m.views=[('workshop',(.169,-1,.342),()),('windows',(1,-.491,.294) if m.g==1 else (-.702,-1,.291),()),
             ('roof',(.424,-1,1.56),())]
