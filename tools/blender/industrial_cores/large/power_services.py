"""Fuel conditioning, tanks, service risers and stack structures."""
from power_turbines import *
from equipment import ring_walk

def stack(m,y):
    x=10.7
    m.group('Exhaust chimney %g'%y)
    m.cyl(x,y,.11,3.354,.586,'concrete',64)
    m.cyl(x,y,.69,3.062,2.57,'concrete',64,2.415)
    collar(m,x,y,3.26,2.472,'graphite',.246,24)
    for j in range(16):
        a=tau*j/16
        m.rot(x+2.21*cos(a),y+2.21*sin(a),3.64,.458,.158,.704,'steel',(0,0,a))
    for j in range(19):
        z=3.35+j*2.64
        k='railred' if j>=12 and j%2==0 else 'tank'
        m.cyl(x,y,z,2.067,2.64,k,64)
        m.cyl(x,y,z,2.108,.061,'steel' if j<12 else k,64)
    # Recessed dark flue inside a layered open lip.
    m.cyl(x,y,53.49,1.984,.036,'black',64)
    for i in range(64):
        a=tau*i/64
        m.rot(x+2.008*cos(a),y+2.008*sin(a),53.76,.126,.202,.473,'gun',(0,0,a))
    m.ring(x,y,53.98,2.062,.053,'steel','Z',64)
    for z in (14.7,34.81,51.76):
        ring_walk(m,x,y,z,2.065,1.087,0)
        for t in range(8):
            a=t*pi/4
            m.beam((x+2.04*cos(a),y+2.04*sin(a),z-1.156),(x+3.12*cos(a),y+3.12*sin(a),z-.113),.114,.132,'steel')
    for a in (0,pi*.5,pi,pi*1.5):
        u=x+3.15*cos(a); v=y+3.15*sin(a)
        m.cyl(u,v,51.76,.054,1.598,'gun',8)
        m.cyl(u,v,53.35,.129,.208,'red',16)
        m.cyl(u,v,53.56,.026,.948,'inox',8)
    # The ladder is outside the walk, with stand-offs to the shell.
    v=y-3.267
    cage(m,x,v,.11,51.76)
    for h in range(2,52,3):
        for u in (x-.284,x+.284):
            m.beam((u,v,h),(u,y-2.0,h),.079,.077,'steel')
    for u in (x-1.36,x-1.06):
        m.cyl(u,y+1.832,.11,.059,34.86,'steel',10)
        for z in range(4,35,4):m.box(u,y+1.788,z,.209,.424,.159,'gun')

def tank_stairs(m,x,y,h):
    # Each arc has a level resting landing after 16 rises.
    n=112; d=(h-.11)/n; r=5.58; a=-.72
    for i in range(n):
        step=1.21 if i%16==15 else .314
        da=step/r; z=.11+d*(i+1)
        t=a+da/2
        def point(radius,ang,z):return (x+radius*cos(ang),y+radius*sin(ang),z)
        m.rot(*point(r,t,z-.058),1.047,step+.041,.115,'galv',(0,0,t))
        if i%4==3:
            m.beam(point(4.78,t,max(.175,z-.795)),point(6.05,t,z-.089),.1,.101,'gun')
            m.cyl(*point(6.083,a+da,z-.189),.039,1.221,'hazard',8)
        for radius in [5.1,6.06]:
            m.beam(point(radius,a,max(.117,z-d-.156)),point(radius,a+da,max(.117,z-.156)),.117,.19,'graphite')
        for q in [.59,1.038]:
            m.rod(point(6.083,a,z-d+q),point(6.083,a+da,z+q),.039,'hazard',8)
        a+=da
    m.rot(*point(5.28,a-.106,h-.061),1.752,1.27,.117,'steel',(0,0,a-.106))
    return a-.106

def store(m,x,y,h):
    m.group('Water storage %g'%x)
    m.cyl(x,y,.11,5.173,.56,'concrete',64)
    for j in range(10):
        d=(h-.67)/10
        m.cyl(x,y,.67+j*d,4.934,d,m.vary('zinc'),80)
        m.cyl(x,y,.67+j*d,4.978,.066,'steel',80)
    m.cyl(x,y,h-.1,5.041,.14,'gun',80)
    m.cyl(x,y,h,4.99,.897,'galv',80,.434)
    m.cyl(x,y,h+.85,.56,.443,'zinc',32)
    collar(m,x,y,h+1.29,.643,'gun',.107,10)
    for i in range(24):
        a=i*pi/12
        m.rod((x+.44*cos(a),y+.44*sin(a),h+.889),(x+4.96*cos(a),y+4.96*sin(a),h+.037),.032,'inox',8)
    m.group('Tank stair %g'%x)
    end=tank_stairs(m,x,y,h)
    for i in range(48):
        a=end+i*pi/24; b=a+pi/24
        if i in [0,47]:continue
        if i%2:m.cyl(x+4.924*cos(a),y+4.924*sin(a),h,.037,1.064,'hazard',8)
        for dz in [.51,1.05]:
            m.rod((x+4.924*cos(a),y+4.924*sin(a),h+dz),(x+4.924*cos(b),y+4.924*sin(b),h+dz),.039,'hazard',8)
    for s in (0,1):
        u=x-.816+1.64*s
        m.roundpipe([(u,y-4.42,1.51),(u,y-6.61,1.51),(u,y-6.61,.126)],.198,'inox')
        m.rod((u,y-5.27,1.51),(u,y-5.47,1.51),.289,'navy',24)

def gas(m):
    m.group('Gas treatment')
    plinth(m,11.3,-54,8.92,7.14)
    for x in [8.16,11.26,14.36]:
        m.cyl(x,-54,.486,1.128,1.68,'gun',32)
        m.cyl(x,-54,2.11,1.16,6.09,'inox',48)
        m.oval(x,-54,8.195,1.158,1.158,.659,'inox',36)
        for h in (2.064,6.951,8.176):
            collar(m,x,-54,h,1.2,'steel',.108,14)
        m.rod((x,-55,3.42),(x,-55.46,3.42),.52,'gun',32)
        m.rod((x,-55.46,3.42),(x,-55.57,3.42),.479,'inox',32)
        m.roundpipe([(x,-54,8.47),(x,-54,9.744),(x,-51.49,9.744),(x,-51.49,3.284)],.214,'hazard',.5)
        for h in [8.897,9.12]: collar(m,x,-54,h,.287,'gun',.083,6)
        m.roundpipe([(x,-54.93,4.69),(x,-56.15,4.69),(x,-56.15,1.67)],.17,'hazard')
        m.rod((x,-56.15,2.7),(x,-56.61,2.7),.068,'gun')
        valve(m,x,-56.63,2.7,.275)
        for v,h in [(-56.15,1.67),(-51.49,3.284)]:
            m.box(x+.37,v,.485,.149,.341,h-.565,'gun')
    m.rod((8.16,-56.15,1.67),(14.36,-56.15,1.67),.24,'hazard',24)
    m.roundpipe([(11,-59.91,.45),(11,-58.5,.45),(11,-58.5,1.67),(11,-56.15,1.67)],.181,'hazard')
    m.rod((8.16,-51.49,3.284),(14.36,-51.49,3.284),.225,'hazard',24)
    # Fuel header turns west in the clear gap ahead of each row of filters.
    m.roundpipe([(14.36,-51.49,3.284),(14.36,-50,3.284),(14.36,-50,1.225),(14.36,-12.66,1.225)],.185,'hazard')
    for v in range(-49,-12,4):
        m.box(14.36,v,.11,.35,.27,1.02,'graphite')
    for y in ROWS:
        v=y-13.96
        m.roundpipe([(14.36,v,1.225),(13.93,v,1.225),(13.93,v,.228),(-9,v,.228),(-9,v,.107)],.114,'hazard')
        for x in AXES:
            m.roundpipe([(x+3.067,v,.228),(x+3.067,v,H),(x+2.94,v,H)],.115,'hazard')
            collar(m,x+3.067,v,3.41,.186,'gun',.36,6)

def east_services(m,converted=False):
    m.group('Service rack / east run')
    for i in range(3):
        u=14.963+i*.395
        h=.79+.212*i
        # Drop the three small service lines into the trench beneath the skid.
        for a,b in ([(-50.07,-6.1),(8.1,10.68)] if converted else [(-50.07,10.68)]):
            m.roundpipe([(u,a,.137),(u,a,h),(u,b,h),(u,b,.137)],.132,'inox' if i!=1 else 'blue')
        for y in range(-49,10,4):
            if converted and -6.1<y<8.1:continue
            m.box(u,y,.11,.155,.182,h-.19,'gun')
            m.rod((u,y-.093,h),(u,y+.093,h),.154,'silver')

def recovery(m,converted=False):
    m.group('Exhaust bypass and heat recovery')
    # A valved slipstream can be sent to the rear. Each stack retains its own path.
    x=14.81
    for y in (ROWS[:1] if converted else ROWS):
        m.roundpipe([(11.92,y,7.87),(x,y,7.87),(x,y,5.64)],.64,'silver',.863)
        m.rod((13.19,y,7.87),(13.56,y,7.87),.741,'graphite',32)
        m.box(13.39,y,8.56,.673,.584,.509,'blue')
    detour=[]
    if converted:
        # Carry the bypass along the east perimeter, clear of the alternator.
        detour=[(x,-7.8,5.64),(18.94,-7.8,5.64),(18.94,9.4,5.64),(x,9.4,5.64)]
        for v in (-5.48,.11,6.36):
            base=.48 if v>-4.7 else .11
            m.box(18.94,v,base,.59,.7,.77-base,'concrete')
            m.box(18.94,v,.77,.278,.288,4.06,'gun')
            m.box(18.94,v,4.8,1.37,.32,.23,'steel')
            m.ring(18.94,v,5.64,.661,.067,'steel','Y',28)
    m.roundpipe([(x,ROWS[0],5.64),*detour,(x,56.45,5.64),(13,56.45,5.64),(13,56.45,3.2),(13,59.93,3.2)],.64,'silver',.832)
    for i in range(17):
        y=-33+i*5.48
        if converted and -8<y<10:continue
        if converted and i==8:y=11.48
        if abs(abs(y)-30)<3.4:
            y=math.copysign(33.65 if abs(y)>=30 else 26.35,y)
        # Straddle the low-pressure services without putting a column through the fuel pipe.
        for u in [14.01,15.975]:
            m.box(u,y,.11,.448,.561,.458,'concrete')
            m.box(u,y,.559,.169,.248,4.31,'gun')
            m.beam((u,y,4.12),((u+x)/2,y,4.84),.083,.093,'steel')
        m.box(14.993,y,4.81,2.207,.29,.221,'graphite')
        m.ring(x,y,5.64,.661,.067,'steel','Y',28)
        if i<16 and not (converted and -11<y<10):m.rod((x,y+2.65,5.64),(x,y+2.762,5.64),.675,'steel',24)
    for x,z,k,u in [(15,1.05,'power',15.32),(17,.65,'blue',15.764)]:
        m.roundpipe([(x,59.947,z),(x,54.4,z),(u,53.5,z),(u,52.4,1.51),(u,11.82,1.51),
                     (u,11.82,.164)],.177,k)
        for v in range(13,54,4):
            m.box(u,v,.11,.182,.213,1.244,'gun')
            m.rod((u,v-.106,1.51),(u,v+.106,1.51),.211,'steel',16)
        m.rod((x,57.13,z),(x,57.53,z),.324,'gun',24)
        m.cyl(x,57.3,z,.071,.655,'brass')
        valve(m,x,57.3,z+.67,.246,'red','Z')
        for y in (55.39,58.58):m.box(x,y,.11,.377,.263,z-.241,'gun')

def circulation(m):
    m.group('Heat recovery / water treatment')
    for x in [-12.94,-9.035]:
        drum(m,x,35.67,2.41,1.568,11.83,'inox','Y')
        for v in range(31,42,2):
            m.ring(x,v,2.41,1.568,.064,'zinc','Y',40)
        for v in [31.47,39.94]:
            m.roundpipe([(x,v,3.71),(x,v,5.07),(x+1.867,v,5.07),(x+1.867,v,.112)],.16,'silver')
            collar(m,x,v,4.393,.266,'gun',.181,8)
        m.roundpipe([(x,42.14,2.41),(x,43.16,2.41),(x,43.16,.124)],.239,'steel')
    m.roundpipe([(-12.94,29.03,2.41),(-12.94,27.75,2.41),(-12.94,27.75,1.39),(-9.2,27.75,1.39),(-9.2,23.65,1.39)],.222,'inox')
    m.roundpipe([(-9.035,29.03,2.41),(-9.035,28.23,2.41),(-9.035,28.23,1.39),(-9.2,27.75,1.39)],.219,'blue')
    for x in [-12.94,-9.035]:
        m.box(x,28.852,.11,.316,.181,2.154,'gun')
    east_services(m)
    # Covered cable trenches to the two grid transformers.
    m.group('Buried cable trays')
    for j in range(175):
        v=-24.94+.405*j
        m.box(-15.537,v,.109,.845,.39,.038,'steel')
    for y in ROWS:
        for j in range(52):
            m.box(-14.945+.396*j,y+9.26,.11,.383,.671,.044,'steel')
    for j in range(58):m.box(-15.421+j*.394,45.271,.11,.381,.771,.044,'gun')
    for y in ROWS:
        for x in AXES:
            for i in range(3):
                u=x+2.54-i*.31
                m.box(u,y+8.871,.108,.297,1.12,.051,'gun')
    # Painted safe walkways and equipment clearances.
    m.group('Walkways and exclusion markings')
    for x in [-18.85,-17.16,17.1,18.79]:
        for a,b in [(-59,-33.24),(-26.78,26.78),(33.24,54.28)]:
            m.box(x,(a+b)/2,.109,.093,b-a,.006,'ivory')
    for x in [-3.63,7.172]:
        for y in ROWS:
            m.box(x,y-12.68,.11,.101,18.64,.009,'hazard')
    for x in [10.7]:
        for y in ROWS:
            for i in range(32):
                a=tau*i/32
                m.rot(x+3.64*cos(a),y+3.64*sin(a),.115,.178,.642,.012,'hazard' if i%2 else 'iron',(0,0,a))
