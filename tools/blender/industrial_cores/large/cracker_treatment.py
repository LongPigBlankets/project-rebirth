"""Cracked gas separation, knockout receivers and the two utility workshops."""
from firing import *
from polymer_finish import union, wheel
from refinery_utilities import rear_lights


def gallery(m,x,y,z):
    """Rear access gate between the two end posts. Keep the floor at the gate."""
    def point(a,r,h):
        return (x+r*cos(a),y+r*sin(a),z+h)
    for i in range(36):
        a=i*tau/36
        b=(i+1)*tau/36
        m.m.solid([[point(t,r,h) for t,r in ((a,1.974),(a,3.02),(b,3.02),(b,1.974))]
                   for h in (-.132,0)],'gun')
        m.beam(point(a,1.987,0),point(a,3.02,0),.044,.033,'galv')
        if i%3==0:
            m.beam(point(a,1.966,-.938),point(a,2.936,-.142),.11,.124,'steel')
            m.beam(point(a,1.967,-.157),point(a,3.012,-.157),.104,.112,'gun')
        if i%2==0:
            m.cyl(*point(a,3.01,-.099),.041,1.187,'yellow',8)
        if i in (8,9):continue
        m.beam(point(a,3.01,.059),point(b,3.01,.059),.045,.128,'yellow')
        for h in (.521,1.056):
            m.rod(point(a,3.01,h),point(b,3.01,h),.038,'yellow',8)
    deck(m,x-.524,x+.524,y+2.952,y+3.237,z,'lr')


def separator(m,x,y,head):
    m.group('Distillation column %g %g'%(x,y))
    r=1.986
    m.cyl(x,y,.107,2.401,.565,'concrete',64)
    m.cyl(x,y,.672,2.22,.168,'gun',64)
    m.cyl(x,y,.84,r,3.61,'graphite',64)
    for j in range(16):
        a=tau*j/16
        def seat(d,z,w,b,h,k):
            m.rot(x+d*cos(a),y+d*sin(a),z,w,b,h,k,(0,0,a))
        seat(2.127,.794,.42,.301,.227,'steel')
        seat(2.024,2.624,.132,.113,3.504,'gun')
        m.cyl(x+2.221*cos(a),y+2.221*sin(a),.907,.064,.118,'brass',6)
    # Stagger the vertical lap seams between successive courses of lagging.
    count=ceil((head-4.45)/2.032)
    step=(head-4.45)/count
    for i in range(count):
        z=4.45+i*step
        m.cyl(x,y,z,r,step,('shell:0.9','shell','shell:0.94')[i%3],64)
        m.cyl(x,y,z-.028,r+.021,.056,'steel',64)
        for j in range(10):
            a=tau*(j+.5*(i%2))/10
            m.rot(x+r*cos(a),y+r*sin(a),z+step/2,.036,.029,step-.046,'galv',(0,0,a))
    m.m.solid([[(x+r*cos(t)*cos(a),y+r*cos(t)*sin(a),head+.96*sin(t))
                for a in (j*tau/64 for j in range(64))]
               for t in (i*pi/32 for i in range(16))],'shell')
    for j in range(12):
        a=tau*j/12
        m.tube([(x+2*cos(t)*cos(a),y+2*cos(t)*sin(a),head+.966*sin(t))
                for t in (i*pi/20 for i in range(10))],.022,'steel',6)
    m.cyl(x,y,head-.042,r+.04,.116,'steel',64)
    m.cyl(x,y,head+.891,.455,.298,'steel',32)
    union(m,(x,y,head+1.269),(0,0,1),.365,12)
    # Access stays on the rear tangent, away from all three process drops.
    m.group('Column galleries %g %g'%(x,y))
    flights=ceil((head-5.6)/6.1)
    levels=[5+i*(head-5.6)/flights for i in range(flights+1)]
    cage(m,x,y+3.28,.118,levels[-1],1)
    for i,z in enumerate(levels):
        gallery(m,x,y,z)
        m.cyl(x,y,z-.487,r+.04,.273,'steel',64)
        for s in SIDES:
            m.box(x+s*.281,y+2.648,z-.241,.105,1.356,.126,'steel')
        # Side manways have individual covers, through studs and a hinge.
        s=1 if x>0 else -1
        h=z+.704 if i<flights else z+.248
        m.rod((x+s*1.877,y,h),(x+s*2.206,y,h),.321,'steel',28)
        m.rod((x+s*2.151,y,h),(x+s*2.259,y,h),.414,'gun',32)
        m.rod((x+s*2.25,y,h),(x+s*2.286,y,h),.327,'silver',28)
        m.cyl(x+s*2.214,y+.391,h-.16,.056,.32,'brass',10)
        for k in range(10):
            a=k*tau/10
            m.rod((x+s*2.245,y+.367*cos(a),h+.367*sin(a)),
                  (x+s*2.301,y+.367*cos(a),h+.367*sin(a)),.029,'brass',6)
    m.group('Tower overhead %g %g'%(x,y))
    f=y-3.783
    rack_y=(10.43 if y<30 else 42.26)+.955
    m.roundpipe([(x,y,head+1.298),(x,y,head+2.874),(x,f,head+2.874),
                 (x,f,8.91),(x,rack_y,8.91),(x,rack_y,6.575)],.321,'stainless',.911)
    union(m,(x,f,head+.832),(0,0,1),.321,12)
    union(m,(x,f,10.188),(0,0,1),.321,12)
    m.rod((x-.427,rack_y,6.575),(x+.427,rack_y,6.575),.226,'steel',24)
    for i,z in enumerate(levels):
        if not i:continue
        m.box(x,y-2.937,z-.244,.158,2.044,.166,'graphite')
        m.beam((x,y-1.961,z-1.417),(x,f,z-.206),.127,.106,'steel')
        m.cyl(x,f,z-.194,.372,.171,'gun',28)
    # The two side cuts descend independently into the service trench.
    for s,level in [(-1,levels[1]),(1,levels[-2])]:
        u=x+s*1.019
        z=level+2.803
        v=f+.319
        m.roundpipe([(u,y-1.414,z),(u,v,z),(u,v,.137)],.17,
                    'inox' if s<0 else 'china',.542)
        union(m,(u,y-2.23,z),(0,1,0),.17,8)
        for h in levels:
            if h>=z:break
            m.box(u,y-2.593,h-.238,.128,2.018,.142,'gun')
            m.cyl(u,v,h-.194,.206,.146,'steel',20)
        m.box(u,v,.106,.657,.686,.153,'gun')
        union(m,(u,v,1.673),(0,0,1),.17,8)
        wheel(m,u,v,1.196,.234)


def receivers(m):
    y=34.59
    for i,x in enumerate([4.24,8.79,13.34]):
        m.group('Treatment receiver %d'%(i+1))
        drum(m,x,y,2.57,1.72,9.52,'shell',axis='Y')
        for j in range(5):
            v=y+(j-2)*1.584
            m.rod((x,v-.042,2.57),(x,v+.042,2.57),1.749,'steel',48)
        for s in SIDES:
            for j in range(12):
                a=j*tau/12
                u=x+.493*cos(a)
                z=2.57+.493*sin(a)
                m.rod((u,y+s*5.563,z),(u,y+s*5.777,z),.045,'brass',6)
            v=y+3.189*s
            for t in SIDES:
                m.box(x+t*1.376,v,.384,.24,.527,1.37,'gun')
                m.cyl(x+t*1.52,v,.388,.056,.097,'brass',6)
            # Feed and vapour lines land on the inside pipes of the adjacent racks.
            u=x+1.123
            target,h=(27.875,7.605) if s<0 else (41.305,6.596)
            m.roundpipe([(u,v,3.617),(u,v,h+1.087),(u,target,h+1.087),
                         (u,target,h)],.172,'stainless',.496)
            union(m,(u,v,4.469),(0,0,1),.172,8)
            union(m,(u,v+s*1.602,h+1.087),(0,1,0),.172,8)
            m.box(u-.319,v,4.325,.163,.124,h-3.481,'gun')
            m.box(u-.178,v,h+.811,.556,.112,.142,'steel')
            m.box(u-.533,v,4.195,.61,.164,.161,'steel')
        deck(m,x-.93,x+.235,y-3.467,y+5.828,4.451,'flr')
        cage(m,x-.347,y+5.918,.116,4.451,1)
        for j in [-3,0,3]:
            for u in [x-.827,x+.126]:
                m.box(u,y+j,3.948,.126,.171,.382,'gun')
        for z in [1.703,3.81]:
            for u in (x-.627,x-.067):
                m.box(u,y+5.209,z,.108,1.501,.111,'steel')
        m.cyl(x+.721,y,4.086,.269,.655,'gun')
        collar(m,x+.721,y,4.693,.353,'galv',.157,10)
        m.cyl(x+.721,y,4.762,.128,.428,'steel')
        dial(m,x+.721,y,5.351,.172)


def utility_roof(m,x,y,w,d,eaves,rise):
    """Folded cladding with four glazed cuts and separate ridge extractors."""
    peak=eaves+rise
    slope=atan2(rise,w/2)
    span=hypot(w/2,rise)+.245
    pitch=(d+.448)/20
    for s in SIDES:
        def sheet(a,b,v,depth,offset,thickness,material):
            mid=(a+b)/2
            m.rot(x+s*(mid*cos(slope)+offset*sin(slope)),v,
                  peak-mid*sin(slope)+offset*cos(slope),
                  b-a,depth,thickness,material,(0,s*slope,0))
        for i in range(20):
            v=y+pitch*(i-9.5)
            cut=i in (4,5,6,13,14,15)
            for a,b in ([(0,2.046),(4.84,span)] if cut else [(0,span)]):
                sheet(a,b,v,pitch+.001,0,.129,'lagging:0.95' if i%4 else 'lagging')
                sheet(a,b,v-pitch/2,.049,.094,.069,'ivory')
            if cut:
                sheet(2.046,4.84,v,pitch,.032,.032,'northlight')
                sheet(2.046,4.84,v-pitch/2,.063,.096,.123,'steel')
                for a in (2.046,4.84):
                    sheet(a-.064,a+.064,v,pitch,.067,.164,'galv')
                for j in range(1,5):
                    a=2.046+j*.5588
                    sheet(a-.024,a+.024,v,pitch,.072,.061,'steel')
            if i in (7,16):
                sheet(2.046,4.84,v-pitch/2,.063,.096,.123,'steel')
        for q in SIDES:
            sheet(0,span,y+q*(d/2+.213),.095,-.011,.247,'steel')
        u=x+s*(w/2+.232)
        f=y-d/2
        m.box(u,y,eaves-.231,.205,d+.508,.148,'galv')
        m.roundpipe([(u,f,eaves-.142),(u,f-.266,eaves-.142),
                     (u,f-.266,.353),(u,f-.527,.191)],.072,'steel')
        for i in range(5):
            m.box(u-s*.109,f-.164,1.146+i*1.945,.324,.352,.068,'gun')
    m.box(x,y,peak+.043,.334,d+.562,.119,'galv')
    for j,r in [(-1,.489),(0,.681),(1,.489)]:
        v=y+j*d*.334
        m.box(x,v,peak-.53,2.199*r,2.199*r,.692,'steel')
        vent(m,x,v,peak+.152,r,'stainless')


def workshop(m,x,y,w,d,h,rise):
    l=x-w/2
    r=x+w/2
    f=y-d/2
    b=y+d/2
    m.group('Utility hall %g / walls and steelwork'%x)
    m.box(x,y,.107,w,d,.107,'concrete')
    for s in SIDES:
        u=x+s*w/2
        wall(m,u,y,.212,d,.833,'concrete',True,False)
        lights=[(y+j*d/3,z,d/3-.773,1.756,4,3)
                for j in [-1,0,1] for z in [2.147,h-3.249]]
        open_wall(m,s,u,f,b,1.045,h,'ivory',lights)
        for j in range(4):
            v=f+j*d/3
            m.box(u,v,.204,.288,.207,h-.176,'steel')
            m.beam((u,v,h-.106),(x,v,h+rise-.128),.158,.173,'gun')
            m.beam((u,v,h-1.562),(u-s*1.768,v,h+.481),.127,.125,'gun')
        m.box(u,y,4.668,.257,d,.157,'galv')
        a=x+s*(w/4+.978)
        wall(m,a,f,.212,w/2-1.956,4.046,'ivory',False,False)
        m.box(x+s*1.969,f-.035,.214,.179,.247,4.078,'gun')
        m.beam((x+s*2.097,f-.085,3.934),(x+s*2.097,f-.839,4.589),.094,.097,'steel')
        t=x+s*2.283
        m.cyl(t,f-.547,.109,.119,1.235,'yellow',16)
        for z in [.461,.902]:m.cyl(t,f-.547,z,.122,.163,'iron',16)
        # Filters, enclosed drives and local controls inside the glazed bays.
        for j in [-1,0,1]:
            v=y+j*d/3
            u=x+s*3.684
            m.box(u,v,.214,1.919,1.867,.313,'gun')
            m.box(u,v,.527,1.528,1.419,1.693,'china',.082)
            m.cyl(u,v,2.213,.426,1.053,'steel')
            panel(m,u,v-.749,1.145,.938,.838)
            m.roundpipe([(u,v,3.244),(u,v,5.244),(x+s*.949,v,5.244),
                         (x+s*.949,v,h+.577)],.211,'galv')
    lights=[(x+j*w/4,h-3.248,w*.207,1.752,5,3) for j in SIDES]
    open_wall(m,0,f,l,r,4.258,h,'ivory',lights)
    rear_lights(m,b,l,r,.212,h,'ivory',lights)
    for j in range(25):
        m.box(x,f+.042,.214+j*.162,3.907,.127,.151,'steel' if j>1 else 'gun')
    m.box(x,f-.061,4.251,4.351,.321,.292,'gun')
    m.box(x,f-.462,4.539,4.758,1.068,.141,'galv')
    for s in SIDES:
        u=x+3.298*s
        m.box(u,f-.192,3.819,.774,.386,.114,'gun')
        m.box(u,f-.207,3.739,.573,.243,.087,'lamp')
    for j in [-1,0,1]:
        v=y+j*d/3
        m.rod((x-.949,v,h+.577),(x+.949,v,h+.577),.211,'galv',16)
        m.cyl(x,v,h+.577,.306,rise-.379,'galv')
    for v in (f,b):
        for j in range(76):
            a=(j-37.5)*w/76
            m.box(x+a,v,h-.039,w/76,.184,rise*(1-2*abs(a)/w)+.041,'ivory')
        m.box(x,v,h-.144,w,.228,.146,'galv')
    m.group('Utility hall %g / roof lights and extraction'%x)
    utility_roof(m,x,y,w,d,h,rise)


def treatment(m):
    for x,y,h in [(-12.2,17.75,23.11),(-5.32,17.75,31.25),
                  (5.46,17.75,22.63),(12.76,17.75,28.67),
                  (-12.36,49,23.6),(-5.34,49,32.3)]:
        separator(m,x,y,h)
    workshop(m,-9.03,34.42,12.04,10.6,9.82,2.13)
    workshop(m,8.97,49.64,12.33,9.26,10.31,2.17)
    receivers(m)
