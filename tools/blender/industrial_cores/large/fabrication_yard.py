"""Pressure vessel line and portal crane for the machining attachment."""
from manufacturing_machines import *
from metals_bridges import hoist
X,Y=-6.42,1.12
R,H=3.49,4.96
G=-6.82
TRACK=10.14
palette.update(vesselplate='A49E96',weld='947761',screen='A43F09',brightarc='93E7FF')
metals.update(('vesselplate','weld'))

def flange(m,x,y,z,r,inner,depth,finish,angle0=0,arc=tau,n=100):
    # Rolled tube with a visible inside edge and cut faces at both ends.
    def ring(i):
        a=angle0+i*arc/n
        return [(x+u*cos(a),v,z+u*sin(a)) for u,v in
                [(inner,y),(r,y),(r,y+depth),(inner,y+depth)]]
    for j in range(n):
        a,b=ring(j),ring(j+1)
        for k in range(4):
            l=(k+1)%4
            m.m.faces.append(tuple(range(len(m.m.vertices),len(m.m.vertices)+4)))
            m.m.vertices.extend([a[k],a[l],b[l],b[k]])
            m.m.finishes.append(finish if k!=3 else 'steel')
    if arc<tau:
        for face in [ring(0)[::-1],ring(n)]:
            m.m.faces.append(tuple(range(len(m.m.vertices),len(m.m.vertices)+4)))
            m.m.vertices.extend(face);m.m.finishes.append('inox')

def vessel_line(m):
    m.group('Vessel / turning shell',(X,-7.25,H))
    for i in range(5):
        y=-16.15+3.52*i
        flange(m,X,y,H,R,R-.155,3.52,'vesselplate:'+str([1,.92,1.07,.96,1.03][i]))
        a=1.12+i%2*1.76
        m.rod((X+R*cos(a),y,H+R*sin(a)),(X+R*cos(a),y+3.52,H+R*sin(a)),.023,'weld')
        if i:
            for q in SIDES:m.ring(X,y+q*.068,H,R,.049,'weld','Y',100)
            m.ring(X,y,H,R,.043,'inox','Y',100)
            flange(m,X,y-.116,H,R-.151,R-.302,.232,'steel')
    for y in (-16.42,1.45):
        flange(m,X,y,H,R+.279,R-.159,.271,'machined')
        m.ring(X,y-.004,H,R-.082,.039,'steel','Y',96)
        for j in range(48):
            a=tau*j/48
            x=X+(R+.124)*cos(a);z=H+(R+.124)*sin(a)
            m.rod((x,y-.007,z),(x,y+.276,z),.082,'gun',14)
            m.ring(x,y-.007,z,.085,.011,'inox','Y',14)
    # Two cradle pairs tangent to the barrel, with separate drives.
    m.group('Vessel / driven supports')
    r=.768
    z=H-sqrt((r+R)**2-2.436**2)
    for y in (-14.26,-.64):
        m.box(X,y,.11,7.86,2.2,.29,'gun',.06)
        for side in SIDES:
            x=X+2.436*side
            m.box(x,y,.4,2.27,1.92,.19,'steel')
            m.rod((x,y-.68,z),(x,y+.68,z),r,'gantry',40)
            for j in [-1,1]:
                m.rod((x,y+j*.53,z),(x,y+j*.69,z),r,'ironcast',36)
                m.box(x,y+j*.815,.59,1.81,.211,z-.42,'china',.066,.66)
                m.rod((x,y+j*.68,z),(x,y+j*.93,z),.486,'china',28)
                m.rod((x,y+j*.93,z),(x,y+j*.983,z),.254,'galv',24)
                for q in SIDES:m.cyl(x+.91*q,y+j*.81,.59,.087,.084,'gun',6)
        m.box(X+4.,y,.11,1.54,1.37,.71,'ironcast',.078)
        drive(m,X+4.49,y,.987,'china',1.34,.44)
        m.box(X+3.3,y,.41,.98,1.54,.96,'gun',.08)
    # Column and boom welder. The torch lands on the girth seam.
    x=.13;y=-5.59
    m.group('Weld / column')
    m.box(x,y,.11,2.5,2.4,.21,'steel',.11)
    m.cyl(x,y,.32,1.13,.56,'graphite',32)
    m.cyl(x,y,.88,.976,.265,'gantry',32)
    m.box(x,y,1.145,1.14,1.24,10.82,'china',.071)
    for s in SIDES:
        m.box(x-.57,y+.53*s,1.15,.12,.13,10.85,'inox')
        m.box(x+.52,y+.53*s,1.15,.13,.15,10.81,'gantry')
    m.box(x,y,11.89,1.48,1.46,.54,'gantry',.058)
    m.box(x+.57,y,1.18,1.35,1.54,2.32,'tank',.078)
    console(m,x+.6,y-.86,1.96)
    for j in range(10):m.box(x+1.26,y,1.42+j*.107,.05,1.04,.053,'gun')
    # Inspection balcony fixed to the mast, with a ladder outboard of the beam.
    m.box(x-.15,y-1.34,8.63,2.83,1.51,.178,'china',.041)
    for j in range(15):
        m.box(x-1.46+j*.186,y-1.34,8.808,.119,1.47,.043,'steel')
    for s in SIDES:
        m.beam((x+.54*s,y-.45,7.19),(x+1.13*s,y-1.96,8.65),.121,.154,'gun')
        u=x-.15+s*1.37
        rail(m,(u,y-.64,8.84),(u,y-2.05,8.84),1.18,'gantry')
    rail(m,(x-1.52,y-2.05,8.84),(x+.28,y-2.05,8.84),1.18,'gantry')
    for u in (x+.32,x+1.14):
        m.cyl(u,y-2.13,.11,.051,9.93,'gantry',12)
        for i in range(5):
            m.rod((u,y-2.13,.5+i*1.92),(u,y-.54,.5+i*1.92),.044,'gun')
    for i in range(30):
        m.rod((x+.32,y-2.13,.36+i*.286),(x+1.14,y-2.13,.36+i*.286),.033,'steel')
    m.group('Weld / automatic seam head',(x,y,10.1))
    m.box(x,y,9.155,1.68,1.78,1.813,'gantry',.093)
    m.box(-2.35,y,9.68,9.067,.816,.762,'graphite',.061)
    for q in SIDES:m.box(-2.36,y+.388*q,10.275,9.08,.12,.142,'inox')
    m.box(-6.36,y,9.45,1.1,1.04,1.29,'gantry',.12)
    m.cyl(X,y,8.69,.21,.86,'steel')
    m.cyl(X,y,H+R+.052,.071,.242,'copper')
    m.oval(X,y,H+R+.055,.108,.115,.076,'brightarc')
    for j in range(4):
        m.roundpipe([(x-.42,y+.148*j,10.85),(-1.4,y+.148*j,11.88),(-4.9,y+.148*j,11.51),
                     (X,y+.148*j,10.69)],.065,'rubber',1.21)
    for q in SIDES:
        m.rod((X,y+.48*q,10.04),(X,y+.81*q,10.04),.426,'iron',28)
        m.rod((X,y+.81*q,10.04),(X,y+.849*q,10.04),.206,'gantry',22)
    light=bpy.data.lights.new('Welding arc','POINT')
    light.color=(.24,.51,1);light.energy=155;light.shadow_soft_size=.15
    obj=bpy.data.objects.new('Welding arc',light);bpy.context.collection.objects.link(obj)
    obj.location=(X,y-.12,8.64)

def gantry(m):
    m.group('Portal / ground rails')
    for s in SIDES:
        x=G+s*TRACK
        m.box(x,-6.42,.11,.5,44.12,.084,'steel')
        m.box(x,-6.42,.194,.114,44.04,.126,'gun')
        m.box(x,-6.42,.32,.207,44.06,.056,'machined')
        for j in range(49):
            for q in SIDES:
                m.box(x+q*.16,-27.9+j*.89,.18,.12,.173,.087,'gun')
                m.cyl(x+q*.16,-27.9+j*.89,.267,.046,.033,'inox',6)
        for y in [-27.55,15.1]:
            m.box(x,y,.181,.605,.807,.737,'gantry',.064)
            m.box(x,y,.918,.61,.77,.132,'gun')
    m.group('Portal / wheeled frames',(G,Y,.375))
    for s in SIDES:
        x=G+s*TRACK
        m.box(x,Y,1.36,1.04,10.55,.31,'gantryweb',.075)
        for q in SIDES:
            v=Y+q*4.14
            for i in (-1,1):
                p=v+i*.593
                m.rod((x-.292,p,.9),(x+.292,p,.9),.524,'iron',36)
                m.rod((x-.684,p,.9),(x+.684,p,.9),.26,'steel',24)
                for h in SIDES:
                    m.box(x+.46*h,v,.65,.218,2.51,.81,'gantry',.078)
                    m.rod((x+.657*h,p,.9),(x+.728*h,p,.9),.163,'gun',8)
            m.box(x,v+q*1.29,.53,1.29,.14,1.05,'gantry')
            for j in range(4):m.rot(x-.46+j*.29,v+q*1.37,1.054,.162,.028,1.042,'black',(0,.315,0))
            m.beam((x,v,1.58),(x-.48*s,Y+q*1.88,12.04),.89,1.117,'gantry')
            for i in SIDES:
                m.beam((x+i*.506,v,1.59),(x+i*.506-.48*s,Y+q*1.88,12.06),.119,1.218,'gantrylip')
            for t in (.074,.72,.96):
                m.rot(x-.48*s*t,v-q*2.26*t,1.61+t*10.4,1.25,1.32,.21,'gantryweb',(q*.209,0,0))
            m.beam((x,v,1.59),(x,Y+q*2.75,2.94),.127,.173,'gantryweb')
        m.box(x-.48*s,Y,11.73,1.47,5.43,.49,'gantryweb')
    for q in SIDES:
        v=Y+q*1.92
        m.box(G,v,12.193,21.15,.681,1.036,'gantry')
        for z in (12.196,13.16):m.box(G,v,z,21.23,1.03,.135,'gantrylip')
        m.box(G,v,13.292,20.44,.158,.068,'inox')
        for j in range(16):
            u=G+(j-7.5)*1.34
            m.box(u,v,12.302,.1,.967,.876,'gantryweb')
            for d in SIDES:
                m.box(u,v+d*.479,12.294,.189,.05,.877,'gantry')
                for z in (12.43,13.012):m.rod((u,v+d*.508,z),(u,v+d*.54,z),.041,'gun',8)
        edge=Y+q*2.99
        m.box(G,edge,13.04,21.16,1.16,.14,'gantry')
        for j in range(16):
            m.cyl(G-10.5+j*1.4,edge+.54*q,13.15,.057,1.22,'gantrylip',10)
        for z in (13.76,14.37):
            m.rod((G-10.52,edge+.54*q,z),(G+10.52,edge+.54*q,z),.048,'gantrylip',12)
        m.box(G,edge+.54*q,13.16,21.08,.064,.14,'gantryweb')
        for j in range(11):
            u=G-10+j*2.
            m.beam((u,v,12.23),(u,edge+.29*q,13.1),.114,.112,'gantryweb')
    # Inclined access ladder fixed to the leading left leg.
    for j in range(48):
        t=j/47
        x=G-TRACK+t*.53
        v=Y-4.14+t*2.26-.711
        m.rod((x-.34,v,1.88+10*t),(x+.34,v,1.88+10*t),.035,'gun')
    for d in SIDES:m.rod((G-TRACK+.34*d,Y-4.851,1.6),(G-TRACK+.34*d+.584,Y-2.34,12.71),.048,'gantry')
    for j in range(7):
        m.tube([(G-1.39+1.51*(j+t/12),Y-2.565,12.82-.81*sin(t*pi/12)) for t in range(13)],.042,'rubber')
    u=-7.82
    hoist(m,u,Y,8.16)
    m.group('Portal / free hook',(u,Y,9.87))
    m.cyl(u,Y,9.68,.098,.293,'steel')
    m.tube([(u,Y,9.784),(u,Y,9.568),(u-.24,Y,9.312),(u-.19,Y,9.093),
            (u+.06,Y,9.017),(u+.268,Y,9.11),(u+.381,Y,9.363)],.102,'iron')
    m.rod((u,Y,9.568),(u+.367,Y,9.366),.027,'inox')

def stock(m):
    m.group('Yard / dished end and cut plate')
    for s in SIDES:
        m.box(-11.91+2.24*s,-24.41,.11,.56,6.62,.39,'oak')
        m.box(-4.41+1.98*s,-25.14,.11,.56,6.14,.39,'oak')
        for v in (-26.89,-23.39):
            m.box(-4.41+1.98*s,v,.5,.56,.56,R-sqrt(R*R-1.7**2),'wood')
    m.box(-4.41,-25.14,.11,.64,6.14,.39,'oak')
    # Hemispherical end cut at the tangent line with a rolled skirt.
    for i in range(20):
        def ring(j):
            a=j/20*1.556
            return [(-11.91+R*cos(a)*cos(t*tau/72),-24.41+R*cos(a)*sin(t*tau/72),.69+2.51*sin(a)) for t in range(72)]
        a,b=ring(i),ring(i+1)
        for j in range(72):
            face=(a[j],a[(j+1)%72],b[(j+1)%72],b[j])
            m.m.faces.append(tuple(range(len(m.m.vertices),len(m.m.vertices)+4)))
            m.m.vertices.extend(face);m.m.finishes.append('vesselplate')
    m.cyl(-11.91,-24.41,.5,R,.19,'machined',72)
    m.cyl(-11.91,-24.41,3.19,.082,.045,'inox')
    for j in range(8):
        t=j*tau/8
        m.tube([(-11.91+(R+.022)*cos(a/20*1.55)*cos(t),-24.41+(R+.022)*cos(a/20*1.55)*sin(t),
                 .69+2.523*sin(a/20*1.55)) for a in range(21)],.027,'weld')
    for j in range(6):
        flange(m,-4.41,-27.92,3.99+.185*j,R,R-.134,5.57,'steel' if j%2 else 'vesselplate',-pi*.783,pi*.566,32)
    m.group('Yard / plate rolls')
    x=-.46;y=-20.96
    m.box(x,y,.11,6.13,2.32,.34,'graphite',.08)
    for s in SIDES:
        m.box(x+2.41*s,y,.45,.661,2.21,2.51,'olive',.14,.75)
        for d in SIDES:
            m.box(x+s*2.41,y+d*.89,.45,.303,.239,2.21,'gun')
            m.cyl(x+s*2.41,y+d*.89,2.66,.117,.246,'inox',12)
    for dy,z in [(0,2.42),(-.496,1.46),(.496,1.46)]:
        m.rod((x-2.73,y+dy,z),(x+2.73,y+dy,z),.463,'machined',48)
        for s in SIDES:m.rod((x+2.615*s,y+dy,z),(x+2.82*s,y+dy,z),.264,'gun',24)
    console(m,1.71,y-1.05,.48)

def yard(m,show_goods=False):
    gantry(m)
    vessel_line(m)
    stock(m)
    # T-slot fixture tables for machining the shell flanges
    m.group('Fixture tables')
    for x in (-12.62,-.54):
        for v in (-1.65,1.65):
            m.box(x,6.8+v,.11,2.91,1.52,1.02,'china',.046)
            m.box(x,6.8+v,.21,3.14,1.61,.16,'gun')
        m.box(x,6.8,1.13,3.46,5.64,.24,'ironcast',.063)
        for j in range(12):
            m.box(x-1.54+j*.28,6.8,1.37,.247,5.51,.075,'steel')
        if show_goods:continue
        for i in range(2):
            y=5.54+2.51*i
            m.cyl(x,y,1.445,1.06,.181,'machined',42)
            m.cyl(x,y,1.626,.68,.41,'steel',42)
            m.cyl(x,y,2.036,.51,.008,'gun',42)
            for j in range(14):
                a=j*tau/14
                m.cyl(x+.87*cos(a),y+.87*sin(a),1.626,.069,.073,'gun',6)
    m.group('Welding screens and extraction')
    for x in [-13.76,-11.52]:
        m.box(x,-2.75,.57,2.11,.08,2.69,'screen')
        for u in [x-1.068,x+1.068]:
            m.box(u,-2.75,.11,.072,.139,3.23,'gun')
            m.box(u,-2.75,.11,.23,.861,.111,'steel')
    for y in (-3.1,4.23):
        x=-18.82
        m.box(x,y,.11,1.26,1.74,1.54,'china',.093)
        m.cyl(x,y,1.65,.37,2.71,'gun')
        m.roundpipe([(x,y,4.31),(x,y,6.2),(x+1.19,y,7.38),(x+1.41,y,7.33)],.236,'gantry',.46)
        m.rod((x+1.41,y,7.33),(x+1.93,y,6.4),.28,'graphite',24,.54)
        m.rod((x+1.91,y,6.41),(x+1.954,y,6.36),.463,'black',24)
        for j in range(11):m.cyl(x,y,4.43+j*.143,.263,.073,'gun')
