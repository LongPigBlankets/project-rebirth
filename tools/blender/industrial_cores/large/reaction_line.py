"""Reaction & Recovery, TL4. B2 layout. 40 x 60 m. +X mates with the plant."""
from oil_services import *
from envelope import glazing

palette.update(eaves='18444A',ridge='315C61',porcelain='EFE0C6',blood='7B3027',
               petrol='174447',redEdge='642921',silk='AFC2C6',felt='3A4347')
metals.update(('eaves','ridge','porcelain','blood','petrol','redEdge','silk','felt'))

CX=-10.6
W=8
F=-26
B=22
H=16
PIPES=(5.05,6.35,7.65,8.95)
REACTORS=(-18,-8,2,12)
WALL_Z=13.54
SHELLS=(4.48,3.94,3.42,2.86)
GALLERIES=(6.61,13.11,19.61)
DECK_RADII=(5.76,5.17,4.61)
TANKS=(2.45,7.35,12.25)
TX,TY=10,18
ROTORS=[]

def vertical_band(m,x,y,z,r,k='silver'):
    m.ring(x,y,z,r,.036,k,'Z',64)

def hatch(m,x,y,h,r=.5):
    for t,a,b,k in [(0,-.23,.83,'gun'),(-.18,-.27,1,'steel'),(-.265,-.31,.86,'jacket')]:
        m.rod((x,y+t,h),(x,y+a,h),r*b,k,32)
    for i in range(10):
        q=tau*i/10
        a=x+.905*r*cos(q);b=h+.905*r*sin(q)
        m.rod((a,y-.26,b),(a,y-.33,b),.042,'gun',6)

def vault(m):
    # A circular segment swept down the hall. Each half ends at a real rooflight opening.
    half=8.38
    rise=3.67
    radius=(half**2+rise**2)/(2*rise)
    bottom=H+rise-radius
    def roof(u):return bottom+sqrt(radius**2-u*u)
    def strip(a,b,y,d,z,t,k):
        h,l=roof(a),roof(b)
        m.rot(CX+(a+b)/2,y,(h+l)/2+z,hypot(b-a,l-h)+.004,d,t,k,(0,atan2(h-l,b-a),0))
    m.group('Hall / curved deck')
    for s in SIDES:
        for j in range(22):
            a,b=sorted([s*(.91+(half-.91)*i/22) for i in (j,j+1)])
            strip(a,b,-2,48.72,0,.155,'eaves')
        m.box(CX+s*.91,-2,roof(.91)-.18,.13,48.69,.38,'steel')
        m.box(CX+s*.91,-2,roof(.91)+.18,.19,48.72,.06,'silk')
        for j in range(73):
            y=F-.28+j*.675
            pts=[(CX+s*u,y,roof(u)+.095) for u in [.91+(half-.91)*i/20 for i in range(21)]]
            m.tube(pts,.041,'ridge')
    m.group('Hall / crown mullions')
    for i in range(25):
        y=F+i*2
        m.box(CX,y,roof(0)+.075,1.84,.072,.104,'steel')
        if i<24:
            m.group('WindowPaneCrown')
            m.box(CX,y+1,roof(0)+.06,1.71,1.95,.028,'clear')
            m.group('Hall / crown mullions')
    for y in (F-.16,B+.16):
        m.box(CX,y,roof(0)-.06,1.8,.34,.26,'ridge')
    m.group('Hall / trusses')
    for j in range(9):
        y=F+6*j
        m.box(CX,y,H-.54,16,.18,.24,'gun')
        for i in range(16):
            u=i-8
            m.beam((CX+u,y,roof(u)-.19),(CX+u+1,y,roof(u+1)-.19),.17,.19,'gun')
            m.beam((CX+u,y,H-.44),(CX+u+(i%2),y,roof(u+i%2)-.18),.079,.091,'steel')
            if i%2:m.beam((CX+u,y,H-.44),(CX+u-1,y,roof(u-1)-.18),.079,.091,'steel')
    # Fill both arched end lights with individually cut trapezoids.
    for y,sign in ((F,-1),(B,1)):
        for j in range(32):
            a,b=j*.5-8,j*.5-7.5
            m.group('Window glass')
            m.m.solid([[(CX+a,v,H-.29),(CX+a,v,roof(a)-.18),
                        (CX+b,v,roof(b)-.18),(CX+b,v,H-.29)] for v in (y-sign*.071,y-sign*.052)],'clear')
            m.group('Hall / arched fascia')
            strip(a,b,y+sign*.16,.305,-.15,.39,'porcelain')
            strip(a,b,y+sign*.32,.096,.012,.107,'eaves')
            if j%4==0:m.box(CX+a,y,H-.29,.09,.155,roof(a)-H+.24,'gun')
    m.group('Hall / gutters and rainwater')
    for s in SIDES:
        u=CX+s*8.47
        m.box(u,-2,H-.34,.32,48.67,.06,'galv')
        for offset in (-.138,.138):m.box(u+offset,-2,H-.32,.048,48.67,.25,'steel')
        for y in (F+.26,-2,B-.26):
            run(m,[(u,y,H-.25),(u,y,H-.93),(u-s*.173,y,H-1.27),
                   (u-s*.173,y,.44),(u+s*.16,y,.24)],.092,'galv')
            for z in (1,4.8,8.4,12.2,14.2):
                m.box(u-s*.304,y,z,.36,.088,.09,'gun')
                m.cyl(u-s*.173,y,z,.12,.098,'steel',16)
            m.box(u+s*.18,y,.111,.32,.46,.03,'iron')
        for i in range(33):m.box(u,-26+i*1.5,H-.37,.35,.061,.036,'iron')

def hall(m):
    m.group('Hall / columns')
    m.box(CX,-2,.11,16.33,48.36,.09,'mortar')
    for s in SIDES:
        x=CX+s*W
        for i in range(9):
            y=F+i*6
            m.box(x,y,.2,.41,.38,H-.2,'porcelain',.025)
            m.box(x,y,.11,.55,.58,.64,'concrete',.037)
            m.box(x-s*.245,y,.2,.185,.23,H-.54,'gun')
        for i in range(8):
            y=F+3+i*6
            m.box(x,y,.2,.24,5.68,.59,'concrete')
            m.box(x,y,H-.51,.25,5.68,.53,'porcelain')
            if s==1 and i==5:
                # An opaque nozzle plate sits between the lights. No pipe through glass.
                glazing(m,s,y,.86,5.64,11.34,4,4,axis=x)
                glazing(m,s,y,14.7,5.64,.63,4,1,axis=x)
                m.group('Hall / service panel')
                m.box(x,y,12.33,.26,5.69,2.28,'porcelain')
                for v in PIPES:
                    m.rod((x-.17,v,WALL_Z),(x+.29,v,WALL_Z),.56,'steel',40)
                    m.rod((x+.25,v,WALL_Z),(x+.36,v,WALL_Z),.5,'gun',40)
                m.group('Hall / columns')
            else:glazing(m,s,y,.86,5.64,14.47,4,5,axis=x)
    for y in (F,B):
        for s in SIDES:
            x=CX+s*4.55
            m.box(x,y,.2,6.65,.24,.59,'concrete')
            m.box(CX+s*1.08,y,.2,.2,.26,15.46,'porcelain')
            m.box(x,y,15.46,6.85,.23,.23,'porcelain')
            if y==F:glazing(m,0,x,.86,6.56,14.47,4,5,axis=y)
            else:
                m.box(x,y,.78,6.66,.22,14.69,'porcelain')
                for i in range(18):m.box(x-3.08+i*.36,y+.12,.8,.026,.05,14.62,'jacket')
            m.box(CX+s*.49,y,.2,.97,.095,2.6,'petrol')
            m.box(CX+s*.49,y-.071,1.37,.66,.064,1.08,'smoked')
            m.box(CX+s*.16,y-.095,1.01,.061,.12,.3,'brass')
        if y==F:glazing(m,0,CX,2.91,1.99,12.42,2,4,axis=y)
        else:m.box(CX,y,2.78,2,.21,12.95,'jacket')
        m.box(CX,y,15.46,2,.25,.23,'porcelain')
        m.box(CX,y,2.79,2.34,.31,.13,'gun')
    # Rear service elevation. Keep the central exit clear.
    m.group('Hall / back wall services')
    for s in SIDES:
        u=CX+s*4.61
        for z in (5.36,11.68):
            m.box(u,B+.19,z,4.64,.18,2.52,'graphite')
            for i in range(14):
                m.rot(u,B+.32,z+.12+.175*i,4.42,.24,.044,'steel',(-.43,0,0))
            for a in (-2.27,0,2.27):m.box(u+a,B+.34,z,.084,.1,2.52,'gun')
            m.rot(u,B+.44,z+2.6,4.92,.77,.073,'eaves',(-.15,0,0))
        plinth(m,u,23.57,5.65,2.3)
        for i in range(4):
            x=u+(i-1.5)*1.25
            m.box(x,23.52,.49,1.21,1.71,2.76,'gun',.055)
            m.box(x,24.4,.69,1.14,.076,2.46,'jacket',.043)
            m.box(x+.36,24.48,1.52,.065,.063,.39,'graphite')
            m.box(x,24.47,2.53,.31,.055,.16,'petrol')
            for j in range(6):m.box(x,24.46,.94+.08*j,.75,.043,.028,'steel')
            run(m,[(x,23.52,3.19),(x,23.52,3.77),(x,21.96,3.77)],.091,'steel')
    m.rot(CX,22.7,3.32,3.17,1.65,.182,'eaves',(-.16,0,0))
    for s in SIDES:
        m.beam((CX+s*1.25,B,2.85),(CX+s*1.25,23.26,3.2),.084,.083,'gun')
    vault(m)

def gear(m,x,y,z,i):
    m.group('Hall / top entry drives')
    for h,r,d,k in ((0,.52,.36,'steel'),(.36,.46,.68,'petrol'),(1.04,.54,.12,'galv'),
                    (1.16,.37,.45,'iron'),(1.61,.66,1.38,'petrol'),(2.99,.69,.16,'steel')):
        m.cyl(x,y,z+h,r,d,k,32)
    for j in range(20):
        a=j*tau/20
        m.rot(x+.66*cos(a),y+.66*sin(a),z+2.3,.076,.13,1.15,'ridge',(0,0,a))
    name='Agitator coupling '+str(i)
    m.group(name,(x,y,z+1.35))
    ROTORS.append((name,2,4))
    for s in SIDES:m.box(x+.36*s,y,z+1.2,.1,.12,.3,'ochre')

def reactors(m):
    m.group('Hall / stairs')
    flights(m,-15.94,-20.35,11.31,8,(4,8),1)
    for z in (5.71,11.31):
        deck(m,-14.88,-12.44,-19.29,-17.49,z,'fb')
        deck(m,-12.44,-11.18,-23.24,18.44,z,'fb')
        for lo,hi in ((-23.24,-19.29),(-17.49,18.44)):
            rail(m,(-12.44,lo,z),(-12.44,hi,z))
        for y in (-23,-13,-3,7,17):
            deck(m,-11.18,-4.1,y-.62,y+.62,z,'fb')
        deck(m,-4.1,-3.04,-23.62,17.62,z,'frb')
    for x in (-12.31,-4.02):
        for y in (-23,-13,-3,6.32,17):
            m.box(x,y,.2,.24,.23,11.11,'graphite')
            for z in (5.5,11.1):
                m.beam((x,y,z-1.65),(x+(-1 if x>-6 else 1)*1.65,y,z),.13,.11,'steel')
    m.group('Hall / main headers')
    for x,z in ((-13.46,3.1),(-14.35,8.22),(-14.35,13.71)):
        run(m,[(x,-18,z),(x,12,z)],.228)
    for i,y in enumerate(REACTORS):
        x=-8
        m.group('Hall reactor '+str(i))
        m.cyl(x,y,.2,3.09,.41,'concrete',56)
        vessel(m,x,y,.61,2.69,10.8,'blood','redEdge',.76,False)
        for z in (3.2,6.21,9.29):
            collar(m,x,y,z,2.735,'redEdge',.145,16)
        hatch(m,x,y-2.58,7.91,.56)
        m.cyl(x+1.25,y,10.84,.43,.56,'steel')
        collar(m,x+1.25,y,11.39,.52,'jacket')
        for xx,z in ((-13.46,3.1),(-14.35,8.22)):
            run(m,[(xx,y,z),(x-2.47,y,z)],.17)
        run(m,[(x-1.15,y,11.06),(x-1.15,y,13.71),(-14.35,y,13.71)],.191)
        gear(m,x,y,11.3,i)
    m.group('Hall / entry and local controls')
    for x in (-8.24,-6.92,-5.6):
        m.box(x,-21.86,.2,.42,.43,1.12,'gun')
        m.box(x,-21.86,1.25,1.15,.61,1.47,'petrol',.041)
        m.box(x,-22.18,1.34,1.053,.07,1.22,'jacket',.017)
        m.box(x,-22.22,1.98,.7,.047,.41,'iron')
        for i in range(3):
            u=x-.27+i*.27
            m.rod((u,-22.24,1.64),(u,-22.3,1.64),.063,('redEdge','yellow','petrol')[i])
    for x in (-10.6,):
        m.box(x,F-.287,2.77,1.86,.38,.13,'steel')
        m.box(x,F-.32,2.73,1.61,.15,.04,'lamp')
        for pos in (x-.7,x+.7):m.box(pos,F-.12,2.79,.072,.31,.06,'gun')
    m.group('Hall / interior lights')
    for y in range(-22,21,8):
        for x in (-15.1,-5.6):
            m.box(x,y,14.97,.27,2.37,.15,'gun')
            m.box(x,y,14.91,.18,2.2,.085,'lamp')
            for v in (y-.91,y+.91):m.cyl(x,v,15.1,.024,1.99,'steel',8)
            m.lamp(x,y,14.58,260)


def flights(m,x,y,z,n,levels,side=-1):
    # Alternating parallel stair runs with an opening at each service landing.
    h=(z-.11)/n
    steps=round(h/.18)
    dy=steps*.135
    for sx in SIDES:
        for sy in SIDES:
            u=x+sx*1.19; v=y+sy*(dy+1.15)
            m.box(u,v,.11,.45,.45,.27,'concrete')
            m.box(u,v,.38,.18,.18,z-.38-(h if sy<0 else 0),'graphite')
    for j in range(1,n+1):
        s=(-1)**(n-j)
        cx=x-s*.58
        a=y-s*dy;b=y+s*dy
        lo=.11+(j-1)*h;hi=lo+h
        for u in (cx-.51,cx+.51):
            m.beam((u,a,lo+.028),(u,b,hi-.09),.088,.15,'gun')
            rail(m,(u,a,lo),(u,b,hi))
        for k in range(steps):
            m.box(cx,a+s*(k+.5)*.27,lo+(k+1)*h/steps-.069,1.04,.283,.07,'galv')
        edge='b' if s==1 else 'f'
        deck(m,x-1.22,x+1.22,min(b,b+s*1.22),max(b,b+s*1.22),hi,
             edge+('lr' if j not in levels else ('r' if side<0 else 'l')))
        if j==n:rail(m,(x,b,z),(x+1.16,b,z))
        for u in (x-1.19,x+1.19):
            m.beam((u,b,hi-.13),(u,b+s*1.15,hi-.74),.083,.092,'gun')
    return y+dy+.61

def tower(m):
    x,y=TX,TY
    m.group('Absorber')
    m.cyl(x,y,.11,4.91,.72,'concrete',80)
    m.cyl(x,y,.83,4.67,.25,'steel',80)
    # Each pressure section reduces to the next behind its gallery.
    for j,r in enumerate(SHELLS):
        bottom=(1.08,*GALLERIES)[j]
        top=(*GALLERIES,22.48)[j]
        neck=top-(.52 if j<3 else .2)
        m.cyl(x,y,bottom,r,neck-bottom,'petrol',80)
        if j<3:
            m.cyl(x,y,neck,r,.52,'ridge',80,top=SHELLS[j+1])
        else:
            m.cyl(x,y,neck,r+.08,.2,'steel',80)
            m.oval(x,y,top,r,r,1.78,'petrol',64)
        for z in (bottom+.23,(bottom+neck)*.5,neck-.13):
            vertical_band(m,x,y,z,r+.005,'ridge')
        hatch(m,x,y-r+.1,(2.91,8.81,15.24,21.16)[j],.59)
    for j in range(24):
        a=j*tau/24
        m.cyl(x+4.55*cos(a),y+4.55*sin(a),1.046,.069,.21,'gun',6)
    for j,(z,outer) in enumerate(zip(GALLERIES,DECK_RADII)):
        inner=SHELLS[j+1]-.035
        def local(t,r,h):return (x+r*cos(t),y+r*sin(t),h)
        for i in range(48):
            a=tau*i/48;b=tau*(i+1)/48;q=(a+b)/2
            m.m.solid([[local(a,inner,t),local(a,outer,t),local(b,outer,t),local(b,inner,t)]
                       for t in (z-.22,z)],'gun')
            if i%3==0:
                m.beam(local(q,SHELLS[j]-.06,z-1.15),local(q,outer-.11,z-.17),.13,.14,'steel')
            if i in (0,47):continue
            m.rot(*local(q,outer-.04,z+.073),.07,outer*.132,.15,'ochre',(0,0,q))
            for dz in (.18,.61,1.13):
                m.rod(local(a,outer,z+dz),local(b,outer,z+dz),.041,'yellow',8)
            if i%2:m.cyl(*local(a,outer,z-.06),.043,1.2,'yellow',8)
        deck(m,x+outer-.105,16.03,17.36,18.64,z,'fb')
    m.group('Tower / stair tower')
    flights(m,17.23,15.77,19.61,12,(4,8,12))
    # Instrument lines on the back only so the decks stay walkable.
    for i in range(2):
        u=x-.72+i*1.44
        v=24.18+.56*i
        run(m,[(u,21.44,2),(u,v,2),(u,v,21.82),(u,20.4,21.82)],.144)
        for z,r in zip(GALLERIES,DECK_RADII):m.beam((u,y+r-.21,z-.15),(u,v,z-.15),.085,.091,'steel')
    m.group('Tower / sump circulation')
    for i in range(2):
        u=8.24+i*4
        plinth(m,u,26.57,3.97,2.2)
        m.box(u,26.57,.49,2.7,.97,.59,'gun')
        drive(m,u+.46,26.57,1.57,'petrol',1.56,.51)
        m.cyl(u-.87,26.57,.98,.54,1.19,'steel')
        run(m,[(u-.87,26.57,1.97),(u-.87,26.57,2.49),(u-.87,20.41,2.49)],.211)

def transfer(m):
    # Front to back. The two aft reactors approach their sleeves from
    # opposite ends. The first two lanes stay outboard of both bends.
    h=WALL_Z
    for i,(ry,y,lane) in enumerate(zip(REACTORS,PIPES,(-3.69,-4.73,-5.77,-4.73))):
        m.group('Hall / bridge branches '+str(i))
        run(m,[(-6.75,ry,11.32),(-6.75,ry,h),(lane,ry,h),(lane,y,h),(-2.89,y,h)],.294,'brushed')
        collar(m,-6.75,ry,11.64,.41,'steel')
        # Higher runs behind lower ones, with the innermost bend turning first.
        x=TX+7-y
        z=16.78+i*.55
        m.group('Bridge run '+str(i))
        path=[(-3.09,y,h),(-.22,y,h),(-.22,y,z),(x,y,z)]
        if i>=2:
            path.extend([(x,11.25,z),(x,11.25,25.67 if i==2 else 22.64)])
        if i==2:
            path.extend([(x,TY,25.67),(x,TY,23.84)])
            collar(m,x,TY,24.32,.61,'steel',.22)
        else:
            height=path[-1][2]
            face=TY-sqrt(SHELLS[2 if i<2 else 3]**2-(x-TX)**2)
            path.append((x,face+.32,height))
            m.rod((x,face-.31,height),(x,face+.21,height),.54,'steel',32)
            m.rod((x,face-.36,height),(x,face-.23,height),.59,'gun',32)
        run(m,path,.398,'brushed')
        for u in (2.22,5.98):
            m.rod((u-.075,y,z),(u+.075,y,z),.44,'steel',32)
            m.rod((u-.034,y,z),(u+.034,y,z),.447,'ochre',32)
    m.group('Bridge / trussed supports')
    for y in (-14,-8,-2,4,10):
        m.box(-4.71,y,13.14,3.18,.14,.09,'steel')
        for u in (-3.69,-4.73,-5.77):
            if (u==-3.69 and y<=4) or (u==-4.73 and y>=-8) or (u==-5.77 and y==4):
                m.box(u,y,13.23,.37,.14,.056,'steel')
        for u in ((-4.19,-3.19) if y==-8 else (-6.23,-3.19)):
            m.box(u,y,13.18,.069,.081,2.66,'gun')
    for x in (1.41,7.15):
        for y in (4.29,9.71):
            m.box(x,y,.11,.79,.8,.55,'concrete')
            m.box(x,y,.66,.39,.38,15.72,'graphite')
            m.box(x,y,.66,.54,.55,.12,'steel')
        m.box(x,7,16.09,.33,5.81,.29,'gun')
        for i,y in enumerate(PIPES):
            m.box(x,y,16.38,.24,.22,.55*i+.08,'steel')
            m.box(x,y,16.33+.55*i,.36,.69,.093,'graphite')
    for y in (4.29,9.71):
        for z in (15.04,16.22):
            m.box(4.29,y,z,6.08,.175,.161,'gun')
        for j in range(5):
            m.beam((1.41+j*1.148,y,15.13 if j%2 else 16.34),
                   (1.41+(j+1)*1.148,y,16.34 if j%2 else 15.13),.13,.13,'steel')
    m.box(10,10.38,16.06,4.96,.31,.32,'gun')
    for i,y in enumerate(PIPES):
        m.box(TX+7-y,10.38,16.38,.23,.26,.55*i+.11,'steel')
    for u in (8.18,11.82):
        m.beam((u,10.38,16.21),(u,15.46,14.65),.26,.28,'gun')

def tanks(m):
    m.group('Outdoor / reactor gallery')
    for x in (.12,4.9,9.8,14.6):
        for y in (-5.69,1.49):
            plinth(m,x,y,.76,.77)
            m.box(x,y,.49,.3,.32,4.86,'graphite')
            m.box(x,y,.49,.45,.48,.12,'steel')
        m.box(x,-2.1,4.91,.31,7.54,.31,'gun')
    for y in (-5.69,1.49):
        m.box(7.36,y,4.95,14.81,.32,.3,'gun')
        for u in TANKS:
            for s in SIDES:m.beam((u+s*2.39,y,3.27),(u+s*.85,y,5),.147,.134,'gun')
    deck(m,-.17,14.87,-5.94,1.71,5.38,'lrb')
    rail(m,(1.67,-5.94,5.38),(14.87,-5.94,5.38))
    rail(m,(-.17,-5.94,5.38),(.22,-5.94,5.38))
    for x in (.25,1.63):
        m.beam((x,-13.52,.14),(x,-5.94,5.29),.134,.178,'gun')
        rail(m,(x,-13.52,.18),(x,-5.94,5.38))
    for u in (.25,1.63):
        m.box(u,-9.73,.11,.46,.47,.29,'concrete')
        m.box(u,-9.73,.4,.17,.16,2.32,'graphite')
    for i in range(28):
        m.box(.94,-13.52+7.58*(i+.5)/28,.11+5.27*(i+1)/28-.07,1.41,.3,.07,'galv')
    for i,x in enumerate(TANKS):
        y=-1.79
        m.group('Outdoor tank '+str(i))
        for z,r,t,k,top in [(5.38,2.138,.27,'steel',None),(5.65,2.025,6.47,'porcelain',None),
                            (12.12,2.07,.6,'blood',None),(12.72,2.07,1.31,'blood',.85),
                            (14.03,.85,.25,'redEdge',None),(14.28,.86,.18,'steel',None),
                            (14.46,.76,.13,'brushed',None),(14.59,.43,.36,'inox',None)]:
            m.cyl(x,y,z,r,t,k,64,top)
        for z in (5.91,7.64,9.59,11.41):vertical_band(m,x,y,z,2.012,'jacket')
        for z in (12.12,12.76,14.35):
            collar(m,x,y,z,2.108 if z<14 else .901,'redEdge' if z<14 else 'steel',.115,24)
        for sign in SIDES:
            m.rod((x+sign*.92,y-1.14,13.17),(x+sign*1.16,y-1.44,13.58),.068,'redEdge')
        hatch(m,x,y-1.919,6.84,.52)
        m.cyl(x,y,5.03,.35,.59,'steel')
        m.group('Tank head '+str(i))
        run(m,[(x,y,14.81),(x,y,16.16),(x,2.78,16.16),(x,2.78,11.54)],.241,'brushed')
        collar(m,x,y,14.91,.46,'gun')
        m.cyl(x-.68,y-.42,14,.053,.75,'brass',10)
        dial(m,x-.68,y-.42,14.81,.181)
        # inspection studs in the sloping bonnet and head joint
        for a in range(22):
            q=tau*a/22
            m.cyl(x+.798*cos(q),y+.798*sin(q),14.44,.052,.108,'iron',6)
            m.cyl(x+1.997*cos(q),y+1.997*sin(q),12.85,.052,.093,'brass',6)
    m.group('Outdoor / common return')
    run(m,[(TANKS[0],2.78,11.54),(TANKS[-1],2.78,11.54)],.273)
    # The outdoor bank uses a separate low return to the second stage.
    run(m,[(3.34,2.78,11.54),(3.34,2.78,10.5),(3.34,TY,10.5),(6.46,TY,10.5)],.201)
    for y in (6.52,12.21,17.27):trestle(m,3.34,y,10.31,1.37)
    for x in (4.9,9.8):
        m.box(x,1.49,5.38,.21,.24,5.94,'petrol')
        m.box(x,2.14,11.08,.19,1.69,.19,'steel')
        m.beam((x,1.49,9.87),(x,2.73,11.11),.114,.116,'steel')


def exchangers(m):
    m.group('Exchangers / main frame')
    frame(m,3.28,14.13,-19.94,-10.22,[3.59,7.07],ends=(),back=False)
    for x in (3.28,14.13):
        m.box(x,-15,.11,.23,.23,6.95,'graphite')
        for y in (-19.94,-10.22):
            for z in (3.36,6.84):
                m.beam((x,y,z-1.43),(x,y+(1.25 if y<-16 else -1.25),z),.151,.157,'gun')
    landing=flights(m,17.62,-17.3,7.07,4,(2,4))
    for z in (3.59,7.07):
        deck(m,3,14.44,-20.27,-9.91,z,'flb')
        deck(m,14.44,16.41,landing-.58,landing+.58,z,'fb')
        for a,b in ((-20.27,landing-.58),(landing+.58,-9.91)):
            rail(m,(14.44,a,z),(14.44,b,z))
    # Subdeck cooler circuit with both branches rising onto the water boxes.
    m.group('Exchangers / lower circuit')
    for i,x in enumerate((5.47,9.06)):
        plinth(m,x,-13.72,2.9,2.26)
        m.box(x,-13.72,.494,2.25,1.17,.47,'steel')
        drive(m,x+.42,-13.72,1.45,'petrol',1.46,.54)
        m.cyl(x-.83,-13.72,.91,.53,1.17,'gun')
        u=2.47-i*.67
        v=-13.72-i*2.47
        rise=[(x-.83,-13.72,1.84)]
        if i:rise.append((x-.83,v,1.84))
        rise.extend([(u,v,1.84),(u,v,5.23)])
        if i:rise.append((2.47,v,5.23))
        run(m,rise,.154)
        run(m,[(x-.83,-13.72,1.49),(x-.83,-11.44,1.49),(x-.83,-11.44,.24)],.15)
        m.cyl(x-.83,-11.44,.11,.314,.26,'steel')
    for j,y in enumerate((-17.62,-12.63)):
        for i,z in enumerate((5.23,8.71)):
            m.group('Exchanger '+str(j*2+i))
            for u in (6.43,11.56):
                m.box(u,y,z-1.64,.41,1.97,.96,'petrol')
                m.box(u,y,z-1.64,.76,2.22,.14,'gun')
            for a,b,r,k in ((4.92,12.59,.906,'brushed'),(4.19,4.92,.92,'silk'),
                            (12.59,13.39,.92,'silk'),(4.05,4.19,.997,'steel')):
                m.rod((a,y,z),(b,y,z),r,k,48)
            for u in (4.87,12.58,13.33):
                m.rod((u-.068,y,z),(u+.068,y,z),1.02,'steel',40)
            for a in range(16):
                q=tau*a/16
                u=y+.93*cos(q);v=z+.93*sin(q)
                m.rod((3.96,u,v),(4.23,u,v),.052,'iron',6)
            for u in (6.43,8.9,11.56):m.ring(u,y,z,.92,.049,'steel','X',40)
        m.group('Exchanger crossover '+str(j))
        # The return bend clears the open side of both process decks.
        run(m,[(13.31,y,5.23),(15.16,y,5.23),(15.16,y,8.71),(13.31,y,8.71)],.268,'brushed')
    m.group('Exchangers / overhead crossover')
    run(m,[(5.46,-17.62,9.45),(5.46,-17.62,10.61),(5.46,-12.63,10.61),(5.46,-12.63,9.45)],.237)
    # Two opposed utility bends and local instruments on the water side.
    m.group('Exchangers / water side')
    for h in (5.23,8.71):
        run(m,[(4.21,-17.62,h),(2.47,-17.62,h),(2.47,-12.63,h),(4.21,-12.63,h)],.208)
        tee(m,3.32,-17.62,h,.226)
        for u in (7.57,9.57):
            m.rod((u,-18.31,h+.23),(u,-18.91,h+.23),.096,'steel')
            dial(m,u,-18.91,h+.39,.139)
    for j in range(2):
        m.group('Receiver '+str(j))
        x=2.69+5.61*j
        y=-24.71
        drum(m,x,y,1.96,1.01,3.54,'petrol','X')
        hatch(m,x,y-.94,1.96,.31)
        run(m,[(x,y,2.81),(x,y,3.49),(x,-21.08,3.49),(x,-21.08,5.23),
               (6.57+j*4,-21.08,5.23),(6.57+j*4,-18.34,5.23)],.154)
        m.group('Recovery pump '+str(j))
        u=12.04+(1-j)*3.59
        plinth(m,u,y,3,1.94)
        m.box(u,y,.494,2.46,1.1,.39,'steel')
        drive(m,u+.47,y,1.33,'petrol',1.28,.46)
        m.cyl(u-.92,y,.89,.442,1.16,'gun')
        run(m,[(u-.92,y,1.37),(u-.92,-26.71-(1-j)*.74,1.37),
               (x,-26.71-(1-j)*.74,1.37),(x,-25.41,1.37)],.16)
        run(m,[(u-.92,y,1.97),(u-.92,y,2.84),(u-.92,-22.59,2.84),(u-.92,-22.59,.13)],.146)
        tee(m,u-.92,-25.55,1.37,.183)
        for a in (x+.76,u-1.78):
            b=-26.71-(1-j)*.74
            m.box(a,b,.11,.43,.54,.24,'concrete')
            m.box(a,b,.35,.128,.155,.81,'graphite')
            m.box(a,b,1.16,.21,.43,.065,'steel')
        for a in (x,6.57+j*4):
            m.box(a,-21.08,.11,.41,.39,.33,'concrete')
            m.box(a,-21.08,.44,.12,.12,2.91,'gun')
        m.box(u-.92,-22.59,.11,.76,.75,.19,'gun')
        m.cyl(u-.92,-22.59,.3,.31,.22,'steel')
        collar(m,u-.92,-22.59,.53,.25,'galv',.1,8)
        name='Pump drive '+str(j)
        m.group(name,(u-.37,y,1.33))
        ROTORS.append((name,0,8))
        for s in SIDES:m.box(u-.37,y+.178*s,1.23,.23,.115,.21,'ochre')

TARGETS=('Exchanger 0','Outdoor tank 2','Outdoor tank 1','Outdoor tank 0','Absorber')

def services(m):
    station(m,False,True)
    for i in range(5):
        v=(i-2)*1.057
        path=[(16.27,v,3.55)]
        if i==0:
            path.extend([(15.68,v,3.55),(15.68,-8.63,3.55),(15.68,-8.63,5.34),(15.68,-16.38,5.34),
                         (11.26,-16.38,5.34),(11.26,-16.91,5.34)])
        elif i==4:
            path.extend([(13.2,v,3.55),(13.2,10.55,3.55),(11.83,10.55,3.55),(11.83,15.16,3.55)])
        else:
            x=TANKS[3-i]
            path.extend([(x,v,3.55),(x,-1.79,3.55),(x,-1.79,5.19)])
        m.group('Service run '+str(i))
        run(m,path,.167)
        m.rod((16.11,v,3.55),(16.29,v,3.55),.225,'steel',24)
    m.group('Service / stanchions')
    for x,ys in ((15.68,(-5.98,)),(13.2,(4.73,9.12))):
        for y in ys:
            plinth(m,x,y,.59,.59)
            m.box(x,y,.49,.19,.15,2.79,'graphite')
            m.box(x,y,3.25,.68,.27,.137,'steel')
    m.box(15.68,-12.09,.11,.42,.44,.46,'concrete')
    m.box(15.68,-12.09,.57,.17,.18,4.51,'graphite')
    m.box(15.68,-12.09,5.07,.43,.23,.124,'steel')
    for x in (4.9,9.8,14.6):
        m.box(x,-.14,3.19,.21,3.54,.2,'gun')
        m.box(x,-1.79,3.38,.16,.14,1.58,'steel')

def process(m):
    ROTORS.clear()
    hall(m)
    reactors(m)
    tower(m)
    transfer(m)
    tanks(m)
    exchangers(m)
    services(m)
    m.group('Yard / stripes')
    for y in (-28.73,28.73):m.box(0,y,.11,38.77,.094,.012,'yellow')
    for x in (-1.13,19.21):m.box(x,0,.11,.095,57.5,.012,'yellow')
    for i in range(14):
        y=-26+i*4
        m.box(-.81,y,.11,.36,3.99,.013,'gun')
        for j in range(20):m.box(-.81,y-1.89+.2*j,.123,.35,.076,.012,'steel')

def animate(sc):
    sc.render.fps=24
    sc.frame_start=1
    sc.frame_end=97
    for name,axis,n in ROTORS:
        ob=sc.objects[name]
        for f in (1,97):
            ob.rotation_euler[axis]=tau*n*(f-1)/96
            ob.keyframe_insert('rotation_euler',index=axis,frame=f)
        for channel in ob.animation_data.action.layers[0].strips[0].channelbags:
            for fc in channel.fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
    sc.frame_set(1)
