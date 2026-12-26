"""Cold section, four large separation columns and the control building."""
from firing import *
from polymer_finish import union
from refinery_utilities import rear_lights
from envelope import flat_seams

ROWS=(16.8,34.4)
AXES=(-9.26,3.49)
HEADS=((38.34,33.17),(48.49,54.82))
R=4.62


def tower(m,x,y,h):
    m.group('Separation column %g %g'%(x,y))
    m.cyl(x,y,.11,5.069,.687,'concrete',64)
    m.cyl(x,y,.795,R,4.162,'graphite',64)
    collar(m,x,y,.976,4.826,'steel',.279,24)
    for i in range(24):
        a=i*tau/24
        m.rot(x+4.735*cos(a),y+4.735*sin(a),2.946,.231,.152,3.727,'gun',(0,0,a))
        m.cyl(x+4.897*cos(a),y+4.897*sin(a),.795,.081,.239,'brass',6)
    n=ceil((h-4.95)/2.09)
    dz=(h-4.95)/n
    for i in range(n):
        z=4.95+i*dz
        m.cyl(x,y,z,R,dz,('shell','shell:0.94','shell:0.9')[i%3],80)
        m.cyl(x,y,z-.018,R+.014,.048,'steel',80)
        for j in range(18):
            a=tau*(j+.5*(i%2))/18
            m.rot(x+R*cos(a),y+R*sin(a),z+dz/2,.031,.027,dz-.04,'steel',(0,0,a))
    def cap(a,b):
        return (x+R*cos(a)*cos(b),y+R*sin(a)*cos(b),h+2.112*sin(b))
    m.m.solid([[cap(tau*j/80,pi*i/32) for j in range(80)] for i in range(16)],'shell')
    for j in range(16):
        m.tube([cap(tau*j/16,pi*i/32) for i in range(16)],.031,'steel',6)
    m.cyl(x,y,h+1.963,.821,.415,'steel',40)
    collar(m,x,y,h+2.428,.882,'graphite',.213,20)
    # Shared elevations let the bridges land level despite staggered column heights.
    levels=[6.21,13.11,20.01,26.91]
    if h>36:levels.append(33.81)
    if h>44:levels.append(40.71)
    if h>51:levels.append(47.61)
    levels.append(h-.444)
    m.group('Column galleries %g %g'%(x,y))
    s=1 if x>0 else -1
    for z in levels:
        # Rotate the sector gaps towards the other tower on bridge levels.
        for j in range(48):
            a=tau*j/48; b=tau*(j+1)/48
            def p(t,r,h):return (x+r*cos(t),y+r*sin(t),h)
            m.m.solid([[p(t,r,q) for t,r in ((a,4.62),(a,5.81),(b,5.81),(b,4.62))]
                       for q in (z-.151,z)],'gun')
            m.beam(p(a,4.64,z),p(a,5.77,z),.037,.029,'steel')
            if j%4==0:m.beam(p(a,4.59,z-1.194),p(a,5.717,z-.15),.117,.129,'gun')
            if j in (11,12) or (z in (13.11,26.91) and j in ((23,24) if s==1 else (0,47))):continue
            if j%2==0:m.cyl(*p(a,5.782,z-.096),.047,1.17,'yellow',8)
            for q in (.543,1.04):m.rod(p(a,5.782,z+q),p(b,5.782,z+q),.046,'yellow',8)
            m.beam(p(a,5.766,z+.074),p(b,5.766,z+.074),.057,.135,'yellow')
        m.cyl(x,y,z-.607,R+.038,.321,'steel',72)
        m.box(x,y+5.844,z-.134,1.09,.501,.134,'gun')
        m.box(x,y+5.364,z-.29,.607,1.574,.157,'steel')
        for t in SIDES:
            m.rod((x+t*4.574,y,z+.833),(x+t*4.883,y,z+.833),.348,'steel',24)
            union(m,(x+t*4.794,y,z+.833),(1,0,0),.295,10)
            m.cyl(x+t*4.801,y+.391,z+.643,.048,.392,'brass',8)
        m.box(x+1.944,y-4.324,z+.913,.346,.39,.341,'graphite')
        m.box(x+1.944,y-4.551,z+.977,.241,.095,.202,'lamp')
    cage(m,x,y+6.063,.11,levels[-1],1)
    # Each crown discharges on the front tangent into its own transverse header.
    m.group('Overhead return %g %g'%(x,y))
    v=y-6.574
    z=h+3.98
    m.roundpipe([(x,y,h+2.409),(x,y,z),(x,v,z),(x,v,10.98),
                 (x,y-7.987,10.98),(x,y-7.987,7.505)],.617,'stainless',1.199)
    union(m,(x,y-3.088,z),(0,1,0),.617,16)
    for k in levels[1:]:
        collar(m,x,v,k+.22,.721,'steel',.167,12)
        m.box(x,y-5.533,k-.289,.221,2.383,.179,'gun')
        m.beam((x,y-4.59,k-1.717),(x,v,k-.194),.152,.176,'gun')
    for j in range(4):
        u=x+(-1 if j<2 else 1)*(1.09+.58*(j%2))
        k=levels[1+j]+2.397
        m.roundpipe([(u,y-3.978,k),(u,y-6.093,k),(u,y-6.093,.116)],.186,'inox',.533)
        m.box(u,y-6.093,.11,.491,.49,.21,'steel')
        for t in levels[:j+2]:
            m.box(u,y-5.642,t-.219,.127,1.366,.131,'gun')
            collar(m,u,y-6.093,t+.137,.234,'steel',.103,6)


def cold_box(m,y,h):
    x=12.76
    m.group('Cold box %g'%y)
    plinth(m,x,y,5.579,8.163)
    m.box(x,y,.481,5.267,7.901,h-.48,'icebox',.089)
    for s in SIDES:
        for j in range(27):
            m.box(x+2.643*s,y+(j-13)*.293,.602,.128,.062,h-.604,'coldseam')
        for j in range(17):
            m.box(x+(j-8)*.307,y+3.957*s,.602,.067,.143,h-.604,'coldseam')
        for q in SIDES:m.box(x+2.61*s,y+3.91*q,.502,.192,.173,h-.38,'steel')
        for z in (.689,h*.54,h-.138):
            m.box(x+2.655*s,y,z,.163,7.959,.12,'galv')
            m.box(x,y+3.957*s,z,5.428,.166,.12,'galv')
        rail(m,(x+2.52*s,y-3.825,h+.136),(x+2.52*s,y+3.825,h+.136))
        rail(m,(x-2.52,y+s*3.825,h+.136),(x+2.52,y+s*3.825,h+.136))
    m.box(x,y,h,5.47,8.135,.142,'frost')
    for j in range(4):
        u=x-1.404+j*.916
        v=y-4.979
        m.roundpipe([(u,y-2.332,h+.092),(u,y-2.332,h+1.268),(u,v,h+1.268),
                     (u,v,.138)],.202,'stainless',.671)
        collar(m,u,y-2.332,h+.237,.31,'gun',.15)
        for z in (1.663,6.38,11.374):union(m,(u,v,z),(0,0,1),.202)
        m.box(u,v,.11,.49,.485,.188,'gun')
    for z in (3.74,9.32,14.239):
        m.box(x,y-4.521,z,4.23,1.212,.171,'steel')
    cage(m,x+3.031,y-3.18,.11,h+.142,1)
    for j in range(7):
        m.box(x+2.682,y-3.18,1.3+2.111*j,.809,.693,.119,'gun')
    m.box(x+2.767,y-3.104,h-.084,.915,1.07,.212,'steel')
    m.box(x+2.737,y+.441,.194,.702,3.087,2.332,'gun',.068)
    for j in range(3):
        v=y-.514+j*.953
        m.box(x+3.102,v,.231,.079,.897,2.235,'shell')
        m.box(x+3.151,v,1.491,.039,.531,.374,'navy')
        m.box(x+3.182,v,1.527,.031,.424,.287,'teal')


def control(m):
    x,y=8.09,51.28
    l,r=x-7.21,x+7.21
    f,b=y-7.24,y+7.24
    m.group('Control hall / insulated panels')
    m.box(x,y,.107,14.792,14.873,.437,'concrete',.075)
    levels=(.54,4.49,8.44)
    windows=[(y,z+.923,13.436,2.153,14,2) for z in levels]
    for s in SIDES:
        u=x+7.21*s
        open_wall(m,s,u,f,b,.54,12.44,'chinaivory',windows)
        for t in SIDES:m.box(u,y+7.24*t,.551,.292,.303,12.347,'graphite')
        a=x+4.342*s
        open_wall(m,0,f,a-2.823,a+2.823,.54,4.49,'chinaivory',[(a,1.462,4.938,2.146,5,2)])
        m.box(x+.757*s,f,.544,1.503,.134,2.941,'relay')
        m.box(x+.757*s,f-.093,.747,1.362,.065,2.523,'lightglass')
        m.box(x+.181*s,f-.142,1.563,.048,.139,.674,'brass')
        m.box(x+1.748*s,f-.15,2.614,.241,.225,.419,'lamp')
    wall(m,x,f,3.48,3.044,1.01,'chinaivory',False,False)
    open_wall(m,0,f,l,r,4.49,12.44,'chinaivory',[(x,z+.923,13.317,2.153,14,2) for z in levels[1:]])
    rear_lights(m,b,l,r,.54,12.44,'chinaivory',[(x,z+.923,13.317,2.153,14,2) for z in levels])
    for i,z in enumerate(levels):
        for s in SIDES:
            m.box(x+s*7.292,y,z+.136,.132,14.591,.131,'steel')
            m.box(x,y+7.316*s,z+.136,14.591,.132,.131,'steel')
        if i:m.box(x,y,z-.213,14.617,14.685,.211,'gun')
        for s in SIDES:
            for j in range(6):
                v=y+(j-2.5)*2.042
                u=x+s*5.28
                m.box(u,v,z,1.117,1.822,.833,'graphite')
                m.box(u,v,z+.831,1.404,1.901,.094,'anodised')
                m.box(u,v,z+.919,.093,.115,.727,'gun')
                m.box(u+s*.167,v,z+1.31,.182,1.432,.839,'navy')
                for k in range(6):
                    m.box(u+s*.267,v-.533+k*.209,z+1.43,.026,.157,.277+((j+k)%4)*.089,'cool' if k%3 else 'teal')
        for v in (-3.6,3.6):
            m.lamp(x,y+v,z+3.481,477,'cool')
            m.box(x,y+v,z,1.658,3.514,2.687,'navy')
    m.box(x,f-.554,.109,3.683,1.14,.438,'concrete')
    m.box(x,f-.67,3.704,4.045,1.621,.147,'gun')
    steps(m,x,f-1.09,.55,3.52)
    m.group('Control hall / membrane and drainage')
    m.box(x,y,12.408,14.911,14.95,.275,'graphite')
    flat_seams(m,x,y,12.683,14.622,14.72)
    for s in SIDES:
        for z,t,k in [(12.667,.503,'chinaivory'),(13.164,.093,'steel')]:
            m.box(x+s*7.272,y,z,.203,14.711,t,k)
            m.box(x,y+s*7.306,z,14.687,.209,t,k)
        u=x+6.693*s
        m.cyl(u,b+.334,.128,.11,12.765,'steel',20)
        m.roundpipe([(u,b-.341,12.757),(u,b+.334,12.757),(u,b+.334,12.276)],.114,'gun')
        for z in (1.031,4.7,8.55,12.02):m.box(u,b+.169,z,.291,.411,.107,'gun')
        for j in range(3):
            v=y-4.07+j*4.103
            u=x+4.417*s
            m.box(u,v,12.716,3.3,3.031,.248,'iron',.057)
            m.box(u,v,12.951,3.094,2.844,1.602,'shell',.055)
            for t in SIDES:
                for i in range(10):m.box(u+1.559*t,v,13.072+i*.132,.075,2.64,.064,'gun')
            vent(m,u,v,14.521,1.026)
            m.box(x+1.992*s,v,13.069,1.885,1.337,.873,'silver')
    m.box(x,y,12.745,2.193,10.311,1.469,'galv')
