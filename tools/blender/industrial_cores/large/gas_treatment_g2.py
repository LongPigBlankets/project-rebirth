"""TL6 absorption, adsorption, knockouts and buffered gas delivery. Host to +X."""
from steam_g2 import *
from oil_purification import platform,saddle,cover,switchback,gas_holder
from oil_surface import grain_finish

BED_X=(-16.1,-11.58,-7.06,-2.54)
BED_Y=(-5.3,-15.64)
SPHERES=((9.,-6.),(6.2,-16.51))
DRUM_Y=(11.36,19.68)
PUMPS=(-9.18,8.66)
PYARD=-25.37
SHAFT=2.52

def finishes():
    finish_panels()
    grain_finish({'enamel':(7,.26,.34,(1.,1.,.24),.18),'tank':(5,.46,.342,(1.1,1.1,.35),.104),
                  'stageBlue':(7,.28,.319,(1.16,1.16,.43),.14),'brushed':(6,.68,.289,(1.,1.,4.2),.13)})

def towers(m):
    for i,(x,y,r,h,levels) in enumerate([(-13.56,18.35,3.53,34.7,6),(-1.28,16.56,2.5,16.24,3)]):
        m.group('Regenerator' if i else 'Absorber')
        skirt(m,x,y,r,3.5)
        stops=[.11+5.4*j for j in range(1,levels+1)]
        stripes=[] if i else [z-2.03 for z in stops[-3:]]
        jacket(m,x,y,r,3.5,h,'enamel',stripes,'jacket')
        for z in stops:
            cover(m,x,y-r,z+1.31,.46)
            for d in SIDES:
                u=x+d*.73*r
                v=y-r*.697
                casing(m,u,v,z+.66,.64,.52,1.08,.075,'brushed')
                dial(m,u,v-.27,z+1.33,.192)
                m.cyl(u,v,z+.09,.069,.64,'steel',12)
            if i:walk(m,x,y,r,z,ladder=True)
        for j in range(4):
            a,b=r*(1-.189*j),r*(1-.189*(j+1))
            m.cyl(x,y,h+.55*j,a,.55,'bright316' if j%2 else 'brushed',80,b)
            m.cyl(x,y,h+.55*j,a+.043,.081,'steel',80)
        m.cyl(x,y,h+2.18,.66,.55,'inox',48)
        collar(m,x,y,h+2.56,.82,'gun',.144,16)
        if i:cage(m,x,y-r-1.33,.11,stops[-1])
        else:switchback(m,(x,y),r,levels,'Absorber stairs',landings=stops)
    m.group('Rich solvent')
    run(m,[(-13.56,15.,3.96),(-13.56,9.21,3.96),(-1.28,9.21,3.96),(-1.28,14.4,3.96)],.302,'brushed')
    for x in (-10.,-4.):saddle(m,x,9.21,3.66)
    m.group('Lean return')
    run(m,[(-1.28,16.56,18.86),(-1.28,16.56,20.45),(-1.28,23.68,20.45),
           (-13.56,23.68,20.45),(-13.56,23.68,19.36),(-13.56,21.59,19.36)],.27,'brushed')
    for x in (-10.32,-4.47):saddle(m,x,23.68,20.18)
    m.group('Drying header')
    run(m,[(-13.56,18.35,37.31),(-13.56,18.35,38.69),(-19.01,18.35,38.69),
           (-19.01,18.35,10.7),(-19.01,-13.14,10.7)],.306,'bright316')
    for h in (7.8,15.,20.,29.,35.31):
        m.box(-18.,18.35,h,2.29,.216,.191,'steel')
        collar(m,-19.01,18.35,h,.38,'gun',.131,8)
    for v in (12.,5.,-1.,-8.45):saddle(m,-19.01,v,10.39)

def separation(m):
    for i,y in enumerate(DRUM_Y):
        m.group('Knockout '+str(i))
        drum(m,10.58,y,4.52,1.94,10.88,'brushed')
        platform(m,4.55,16.64,y-2.24,3.5)
        for u in (6.88,10.58,14.28):
            cover(m,u,y-1.96,4.64,.36)
            m.cyl(u,y,6.31,.24,.77,'steel')
            collar(m,u,y,6.89,.366,'gun',.143,12)
        for u in (7.85,13.31):
            m.ring(u,y,4.52,1.96,.063,'bright316','X',64)
    m.group('Inlet separator header')
    run(m,[(14.28,11.36,6.95),(14.28,11.36,8.41),(14.28,19.68,8.41),(14.28,19.68,6.95)],.249,'bright316')
    m.group('Wash header')
    run(m,[(6.88,11.36,6.95),(6.88,11.36,8.41),(6.88,19.68,8.41),(6.88,19.68,6.95)],.26,'brushed')
    run(m,[(6.88,11.36,8.41),(6.88,6.52,8.41),(-15.28,6.52,8.41),(-15.28,15.67,8.41)],.27,'brushed')
    for x in (-12,-6,.3,5.18):saddle(m,x,6.52,8.14)
    m.group('Condensate')
    run(m,[(10.58,5.15,1.15),(10.58,19.68,1.15),(10.58,19.68,2.83)],.235,'steel')
    run(m,[(10.58,11.36,1.15),(10.58,11.36,2.83)],.235,'steel')
    m.group('Cooling bank')
    for j in range(4):
        x=-8.38+j*7.72
        frame(m,x-3.68,x+3.68,25.52,28.92,[7.18],ends=(0,1),back=False)
        for u in (x-1.93,x+1.93):
            casing(m,u,27.21,6.92,3.82,3.8,.85,.22,'steel')
            casing(m,u,27.21,7.53,3.835,3.81,.181,.2,'enamel')
            fan(m,u,27.21,8.14)
            m.group('Cooling bank')
    deck(m,-12.21,18.59,24.21,25.43,7.26,'flr')
    cage(m,18.71,24.84,.11,7.26)
    run(m,[(-12.06,26.11,7.47),(18.39,26.11,7.47)],.22,'inox')
    for x in (-10.9,-5.19,1.84,8.4,15.74):
        m.beam((x,24.28,7.12),(x,25.72,5.16),.16,.19,'steel')
        m.box(x,24.99,7.01,.21,1.68,.16,'gun')
    # Enter the cooler plenum through its front face, clear of the fan guards.
    run(m,[(10.58,11.36,6.99),(10.58,11.36,9.52),(10.58,23.,9.52),(10.58,23.,5.9),
           (10.58,26.11,5.9),(10.58,26.11,7.47)],.205,'brushed')
    run(m,[(10.58,19.68,6.99),(10.58,19.68,9.52)],.205,'brushed')
    run(m,[(12.38,22.74,10.34),(12.38,23.53,10.34),(12.38,23.53,5.78),
           (12.38,26.11,5.78),(12.38,26.11,7.47)],.221,'brushed')

def beds(m):
    for i,y in enumerate(BED_Y):
        m.group('Bed platform '+str(i))
        deck(m,-18.,-.37,y-3.81,y-2.26,3.42,'flr')
        for u in (-17.87,-13.84,-9.32,-4.8,-.56):
            for v in (y-3.67,y-2.35):
                m.box(u,v,.11,.49,.49,.32,'concrete')
                m.box(u,v,.43,.17,.17,2.91,'gun')
                m.beam((u,v,2.47),(u+(.61 if u<-1 else -.61),v,3.27),.108,.112,'steel')
        cage(m,-17.32,y-3.9,.11,3.42)
        for j,x in enumerate(BED_X):
            m.group('Bed %d %d'%(i,j))
            skirt(m,x,y,1.72,2.07)
            jacket(m,x,y,1.72,2.07,8.25,'jacket',[],'enamel')
            m.cyl(x,y,2.08,1.756,3.57,'enamel',64)
            crown(m,x,y,1.72,8.25,1.07)
            cover(m,x,y-1.742,4.62,.358)
            for d in SIDES:
                u=x+d*.83
                m.rod((u,y-1.43,4.45),(u,y-2.06,4.45),.092,'brushed')
                tee(m,u,y-2.06,4.45,.134)
            run(m,[(x,y,9.74),(x,y,10.7),(x,y+2.5,10.7)],.189,'inox')
            valve(m,x,y+1.33,10.7,.156)
            run(m,[(x,y-1.47,2.56),(x,y-4.62,2.56),(x,y-4.62,1.58)],.18,'brushed')
            valve(m,x,y-1.95,2.56,.136)
        m.group('Inlet bank '+str(i))
        run(m,[(-19.01,y+2.5,10.7),(-2.25,y+2.5,10.7)],.26,'brushed')
        m.group('Outlet bank '+str(i))
        run(m,[(-16.44,y-4.62,1.58),(-2.27,y-4.62,1.58)],.23,'inox')
        for u in (-13.94,-5.02):
            m.group('Bed platform '+str(i))
            saddle(m,u,y+2.5,10.44)
            saddle(m,u,y-4.62,1.35)

    # Regeneration takeoffs sit above the switched feed rail, with a separate
    # return on each bank and a common riser to the smaller column.
    m.group('Purge main')
    run(m,[(.96,-13.98,11.79),(.96,10.5,11.79),(.96,10.5,13.87),
           (.96,13.31,13.87),(-.13,13.31,13.87),(-.13,14.59,13.87)],.197,'brushed')
    for y in (-12.28,-3.35,3.51,9.68):
        saddle(m,1.56,y,11.59)
        m.box(1.23,y,11.43,1.01,.198,.16,'gun')
        m.beam((.94,y,11.39),(1.56,y,10.41),.105,.119,'steel')
    for i,y in enumerate(BED_Y):
        m.group('Purge bank '+str(i))
        run(m,[(-15.52,y+1.66,11.79),(.96,y+1.66,11.79)],.196,'brushed')
        for x in BED_X:
            u=x+.61
            run(m,[(u,y+.16,9.11),(u,y+.16,11.79),(u,y+1.66,11.79)],.123,'inox')
            collar(m,u,y+.16,10.85,.191,'blueDrive',.27,8)
            m.cyl(u,y+.16,10.94,.088,.19,'brass')
        for x in (-13.94,-5.02):
            m.box(x,y+1.66,.11,.15,.174,11.48,'steel')
            m.box(x,y+1.66,.11,.55,.55,.32,'concrete')
            for z in (4.,8.,10.08):m.box(x,y+2.08,z,.128,.92,.16,'gun')

def sphere_stairs(m,x,y,r,level):
    # Three curved flights reverse at full-depth landings. Top gate faces south.
    radius=r+.84
    def pt(a,h,q=0):return (x+(radius+q)*cos(a),y+(radius+q)*sin(a),h)
    for i in range(3):
        a,b=(-.11,-pi/2) if i!=1 else (-pi/2,-.11)
        z=.11+i*(level-.11)/3
        height=(level-.11)/3
        for j in range(21):
            low=z+height*j/21
            angle=a+(b-a)*j/21
            end=a+(b-a)*(j+1)/21
            t=(angle+end)*.5
            m.beam(pt(t,low+.133,-.52),pt(t,low+.133,.52),.403,.08,'galv')
            for d in (-.53,.53):
                m.beam(pt(angle,low,d),pt(end,low+height/21,d),.123,.174,'gun')
                if j%5==0:m.rod(pt(angle,low,d),pt(angle,low+1.1,d),.041,'yellow',8)
                for h in (.58,1.1):m.rod(pt(angle,low+h,d),pt(end,low+h+height/21,d),.038,'yellow',8)
        if i<2:
            u,v,h=pt(b,z+height)
            deck(m,u-1.12 if not i else u-.55,u+.56,v-.55,v+.55 if not i else v+1.13,h,'flb' if not i else 'lbr')
            for s in SIDES:
                m.box(u+s*.45,v,.11,.141,.156,h-.18,'gun')
                m.box(u+s*.45,v,.11,.44,.44,.31,'concrete')
        for angle in (-.35,-.93):
            m.beam(pt(angle,z+height*(angle-a)/(b-a)-.11,-.51),pt(angle,r+2.2,-1.29),.122,.122,'gun')
    deck(m,x-.564,x+.564,y-radius-.53,y-1.34,level,'lr')
    for d in SIDES:m.beam((x+d*.44,y-radius+.28,level-.19),(x+d*.44,y-r+.53,r+4.),.163,.16,'steel')

def pump(m,i,x):
    y,z=PYARD,SHAFT
    n=str(i)
    m.group('Platform '+n)
    m.box(x,-29.59,.11,1.43,.46,.29,'concrete')
    frame(m,x-6.84,x+6.84,y-2.98,y+2.29,[1.05],ends=(),back=False)
    deck(m,x-6.94,x+6.94,y-3.13,y+2.37,1.11,'lr')
    for u in (-5.12,-2.52,0,2.52,5.12):
        for v in (y-2.93,y+2.13):
            m.box(x+u,v,.11,.24,.26,.93,'gun')
            m.box(x+u,v,.11,.52,.51,.27,'concrete')
    for d in SIDES:rail(m,(x+d*.76,y-3.13,1.11),(x+d*6.94,y-3.13,1.11))
    flight(m,(x,-29.87,.307),(x,y-3.13,1.11),1.31)
    for d in SIDES:
        rail(m,(x+d*6.92,y+2.35,1.11),(x+d*5.72,y+2.35,1.11))
    m.group('Motor '+n)
    drive(m,x-4.46,y,z,'stageBlue',3.12,1.09)
    for j in range(30):
        a=tau*j/30
        m.rot(x-4.46,y+1.1*cos(a),z+1.1*sin(a),2.49,.112,.069,'blueDrive',(a,0,0))
    casing(m,x-4.46,y,1.11,3.4,2.64,.47,.21,'fuelblue')
    casing(m,x-4.46,y,3.52,1.41,.91,.39,.12,'stageBlue')
    m.group('Pump '+n)
    drum(m,x+.65,y,z,1.07,4.18,'bright316',feet=False)
    for a in (-1.31,-.67,.78,2.03,2.74):
        union(m,(x+a,y,z),(1,0,0),1.02,18)
    for d in SIDES:
        casing(m,x+.65+d*1.33,y,1.12,.54,2.58,.69,.088,'fuelblue')
        for s in SIDES:m.cyl(x+.65+d*1.33,y+s*1.14,1.8,.092,.11,'inox',6)
    for j in range(12):
        t=tau*j/12
        v,h=y+1.11*cos(t),z+1.11*sin(t)
        m.rod((x-1.49,v,h),(x+2.86,v,h),.046,'steel',10)
    run(m,[(x+3.14,y,z),(x+5.18,y,z),(x+5.18,y+1.62,z)],.298,'brushed')
    valve(m,x+4.11,y,z,.22)
    casing(m,x+3.97,y-1.86,1.14,1.49,.48,1.74,.13,'panel')
    for a in (3.65,4.29):dial(m,x+a,y-2.11,2.46,.224)
    for a in range(5):m.box(x+3.98,y-2.115,1.39+.112*a,1.16,.073,.043,'gun')
    # Oil return loop and pressure regulator on the inboard side of the skid.
    run(m,[(x+.41,y+.92,z),(x+.41,y+1.63,z),(x+.41,y+1.63,3.87),
           (x+4.43,y+1.63,3.87),(x+4.43,y+1.63,2.48),(x+4.43,y,2.48)],.114,'inox')
    valve(m,x+2.87,y+1.63,3.87,.153)
    for a in (1.33,3.83):
        m.box(x+a,y+1.63,1.11,.125,.145,2.65,'gun')
    m.group('Guard '+n)
    for j in range(17):
        a=pi*j/16
        v,h=y+.963*cos(a),z+.963*sin(a)
        m.rod((x-2.83,v,h),(x-1.63,v,h),.034,'yellow',8)
    for u in (-2.82,-2.22,-1.64):
        for j in range(16):
            a,b=pi*j/16,pi*(j+1)/16
            m.rod((x+u,y+.963*cos(a),z+.963*sin(a)),(x+u,y+.963*cos(b),z+.963*sin(b)),.042,'ochre',8)
        for d in SIDES:m.box(x+u,y+d*.963,1.12,.087,.08,z-1.12,'yellow')
    m.group('Pump coupling '+n,(x-2.23,y,z))
    m.rod((x-3.16,y,z),(x-1.34,y,z),.397,'brushed',40)
    for j in range(7):
        t=tau*j/7
        v,h=y+.554*cos(t),z+.554*sin(t)
        m.rod((x-2.69,v,h),(x-1.84,v,h),.126,'railred' if j==0 else 'brass',12)
    for u in (-2.76,-1.82):m.rod((x+u-.09,y,z),(x+u+.09,y,z),.73,'steel',40)

def delivery(m):
    for i,(x,y) in enumerate(SPHERES):
        gas_holder(m,x,y,4.29,(15.3,3.55),access=sphere_stairs)
        pump(m,i,PUMPS[i])
    m.group('Product manifold')
    run(m,[(15.3,-16.237,3.55),(15.3,-4.06,3.55)],.232,'inox')
    for v in (-14.,-8.):trestle(m,15.3,v,3.32,1.06)
    m.group('Suction 0')
    run(m,[(-16.44,-9.92,1.58),(-19.13,-9.92,1.58),(-19.13,-21.5,1.58),
           (-8.51,-21.5,1.58),(-8.51,-21.5,4.48),(-8.51,PYARD,4.48),(-8.51,PYARD,3.37)],.184,'brushed')
    m.group('Suction 1')
    run(m,[(-2.27,-20.26,1.58),(.03,-20.26,1.58),(.03,-22.38,1.58),
           (9.33,-22.38,1.58),(9.33,-22.38,4.48),(9.33,PYARD,4.48),(9.33,PYARD,3.37)],.184,'bright316')
    for i,(x,y) in enumerate(SPHERES):
        m.group('Delivery '+str(i))
        u=PUMPS[i]+5.18
        path=[(u,PYARD+1.48,SHAFT)]
        if not i:path.extend([(u,-22.21,SHAFT),(.69,-22.21,SHAFT),(.69,y,SHAFT)])
        else:path.extend([(u,y,SHAFT)])
        run(m,path+[(x,y,SHAFT),(x,y,3.15)],.233,'brushed')
    m.group('Pipe supports')
    for x,y,h in [(-19.13,-13,1.39),(-19.13,-19.,1.39),(-13,-21.5,1.39),(3.77,-22.38,1.39),
                  (13.84,-19.26,2.28),(.69,-17.15,2.28),(.69,-9.2,2.28),(4.,-6.,2.28)]:
        saddle(m,x,y,h)

def services(m):
    station(m,False,exposed=True)
    routes=[
        [(15.3,-2.114,3.55),(15.3,-4.06,3.55)],
        [(10.58,-1.057,3.55),(10.58,-1.057,1.15),(10.58,5.15,1.15)],
        [(3.55,0,3.55),(3.55,0,6.85),(-1.28,0,6.85),(-1.28,14.32,6.85)],
        [(12.38,1.057,3.55),(12.38,1.057,10.34),(12.38,22.74,10.34)],
        [(14.28,2.114,3.55),(14.28,6.92,3.55),(14.28,6.92,8.41),(14.28,11.36,8.41)]]
    for i,path in enumerate(routes):
        m.group('Service line '+str(i))
        y=(i-2)*1.057
        run(m,[(16.34,y,3.55)]+path,.219,'bright316' if i%2 else 'brushed')
        union(m,(15.89,y,3.55),(1,0,0),.218,10)
        if i in (1,2,3):valve(m,14.12,y,3.55,.159)
    m.group('Service rack')
    for x in (5.69,9.21,13.36):trestle(m,x,0,3.33,3.33)
    for x,y,z in [(12.38,5.63,10.12),(14.28,5.16,3.33),(-1.28,3.57,6.63),(-1.28,10.94,6.63)]:
        trestle(m,x,y,z,1.14)
    for y in DRUM_Y:
        m.cyl(12.38,y,6.33,.101,3.8,'steel',16)

def build_equipment(m):
    palette.update(ckFrame='38505C',ckZinc='A2ACAF',bright316='D3DADC',mist='E0E7E3',
                   stageBlue='155394',blueDrive='2A699C',panel='ABB4BA',lagging='D1D7D6',
                   fuelblue='254762',jacket='E4DFD1',tank='D9D9D3',enamel='057379')
    metals.update(('ckFrame','ckZinc','bright316','mist','blueDrive','stageBlue','panel','lagging'))
    towers(m)
    beds(m)
    separation(m)
    delivery(m)
    services(m)

def connections():
    for i,end in enumerate(('Product manifold','Condensate','Regenerator','Cooling bank','Inlet separator header')):
        yield 'Service flange '+str(i),'Service line '+str(i)
        yield 'Service line '+str(i),end
    for i,(x,y) in enumerate(SPHERES):
        n=str(i)
        for k in ('Condensate','Inlet separator header','Wash header','Cooling bank'):
            yield 'Knockout '+n,k
        for j in range(4):
            for k in ('Inlet bank ','Outlet bank '):yield k+n,'Bed %d %d'%(i,j)
        yield 'Drying header','Inlet bank '+n
        for chain in [('Outlet bank '+n,'Suction '+n,'Pump '+n,'Delivery '+n,
                       'LPG sphere %.1f %.1f'%(x,y),'Product manifold'),
                      ('Motor '+n,'Pump coupling '+n,'Pump '+n)]:
            yield from zip(chain,chain[1:])
    yield 'Purge main','Regenerator'
    for i in range(2):
        yield 'Purge main','Purge bank '+str(i)
        for j in range(4):yield 'Purge bank '+str(i),'Bed %d %d'%(i,j)
    yield 'Wash header','Absorber'
    yield 'Absorber','Drying header'
    for line in ('Rich solvent','Lean return'):
        yield line,'Absorber'
        yield line,'Regenerator'
