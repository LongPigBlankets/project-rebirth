"""Vertical HRSG. Build in metres, south-facing terminals, west service face."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from turbine_block import *
from fuel_conditioner import pad, control_house
from check_turbine_block import bounds,ring,tree

KEY='heat_recovery'
OUT=CORE.parent/'heat-recovery'
BLOCK=OUT/'heat_recovery.blend'
ASSEMBLY=OUT/'attached.blend'
PLAN.append(dict(id=KEY,grades=[[3]],plot=[40,60,40],motion='Feed pumps'))
palette.update(frame='145461',jacket='C9CDD1',boilerblue='255788',returnorange='EA7726',carbon='087883')
metals.update(['frame','jacket','boilerblue','returnorange','carbon'])
palette.update(bore='101517')
TERMINALS={
    'water_in':(-17,.65,.39,'boilerblue'),
    'steam_out':(-5,3.08,.53,'railred'),
    'water_out':(-1,1.05,.39,'returnorange'),
    'co2_out':(3,.8,.4,'carbon'),
    'exhaust_out':(7,1.05,.66,'graphite')}
BRIDGES={'Supply':EXIT,'Return':18.65}
PORTS={k:(x,-30,z) for k,(x,z,r,c) in TERMINALS.items()}
PORTS.update({'service_'+str(i):(-20,(i-2)*1.057,1.52) for i in range(5)})
PORTS.update({k.lower():(-20,0,h) for k,h in BRIDGES.items()})

def column_leg(m,x,y,top,w=.32):
    m.box(x,y,.11,w*2.55,w*2.55,.38,'concrete',.047)
    m.box(x,y,.49,w*2.17,w*2.17,.09,'gun')
    m.box(x,y,.58,w,w,top-.58,'frame')
    for s in SIDES:
        m.box(x,y+s*w*.5,.58,w*1.35,w*.12,top-.58,'ocean')
        for t in SIDES:m.cyl(x+w*.83*t,y+w*.83*s,.57,w*.109,.07,'galv',6)

def encased(m,x,y,z,r,length):
    drum(m,x,y,z,r,length,'jacket',feet=False)
    for i in range(-6,7):
        a=x+i*length/14
        m.rod((a-.023,y,z),(a+.023,y,z),r+.026,'galv',48)
    for s in SIDES:
        a=x+s*length*.335
        m.box(a,y,z-r-.33,.56,2*r,.43,'frame')
        m.box(a,y,z-r-.24,.41,1.52*r,.59,'gun')
    m.cyl(x,y,z+r-.07,.55,.36,'steel')
    collar(m,x,y,z+r+.25,.67,'galv')

def switchback(m):
    m.group('East stair tower')
    for x in (13.28,17.2):
        for y in (9.86,18.91):column_leg(m,x,y,28.2 if y<10 else 24.7,.236)
    for i in range(9):
        z=.2+i*3.5
        y=11.63 if i%2==0 else 17.23
        a,b=(9.86,y) if i%2==0 else (y,18.91)
        if i:
            deck(m,13.12,17.32,a,b,z,'fr' if i%2==0 else 'blr')
            m.box(15.22,(a+b)/2,z-.31,4.32,.25,.17,'frame')
            if i%2==0:
                deck(m,12.53,13.12,a,b,z,'fb')
        if i==8:break
        x=16.23 if i%2==0 else 14.22
        direction=1 if i%2==0 else -1
        for s in SIDES:
            u=x+.82*s
            m.beam((u,y,z-.12 if i else .21),(u,y+direction*5.6,z+3.38),.14,.22,'frame')
            rail(m,(u,y,z),(u,y+direction*5.6,z+3.5),1.06,'hazard')
        for j in range(20):
            h=z+(j+1)*.175
            m.box(x,y+direction*(j+.5)*.28,h-.082,1.66,.298,.082,'galv')
            m.box(x,y+direction*(j+.04)*.28,h,1.66,.043,.018,'hazard')

def bank(m,x,y,base,top,w,count,r):
    # The exposed return bends pass into a pair of transverse headers.
    m.box(x,y+.78,base,w+.42,.75,top-base,'iron')
    for z in (base+.43,top-.43):
        m.rod((x-w*.5-.18,y+.61,z),(x+w*.5+.18,y+.61,z),r*1.96,'steel',24)
    for i in range(count):
        # No tubes through the interstage pipe nozzle.
        if count==22 and i in (3,4):continue
        a=x+w*((i+.5)/count-.5)
        m.roundpipe([(a,y+.65,base+.43),(a,y,base+.43),(a,y,top-.43),(a,y+.65,top-.43)],
                    r,m.vary('silver'),.4)
        for z in (base+.43,top-.43):
            m.rod((a,y+.31,z),(a,y+.41,z),r*1.2,'galv',12)
    for z in (base+.06,top-.18):
        m.box(x,y+.16,z,w+.74,1.14,.18,'steel')

def tower(m):
    m.group('HRSG / structural frame')
    for x in (-3.6,12.6):
        for y in (12.11,19.78,27.45):column_leg(m,x,y,28.3,.51)
        for a in (12.11,19.78):
            for s in SIDES:
                m.beam((x,a,3.9+s*3.19),(x,a+7.67,3.9-s*3.19),.245,.26,'frame')
    for z in (7.2,14.2,21.2,28.2):
        for y in (12.11,27.45):m.box(4.5,y,z-.51,16.55,.55,.51,'frame')
        for x in (-3.6,12.6):m.box(x,19.78,z-.51,.55,15.85,.51,'frame')
        deck(m,-4.92,12.53,9.86,12,z,'fl')
        if z==28.2:
            deck(m,-4.92,13.9,12,27.89,z,'blr')
            rail(m,(12.53,12,z),(13.9,12,z))
        else:
            rail(m,(12.53,11.63,z),(12.53,12,z))
        for u in (-3.6,0,4.5,9,12.6):
            m.beam((u,10,z-.195),(u,12.12,z-1.35),.15,.18,'frame')
    m.group('Boiler / insulated enclosure')
    m.box(4.5,20.39,4.1,15.95,13.55,23.59,'galv')
    for j in range(6):
        b=4.1+j*3.935
        for i in range(10):
            m.box(-2.66+1.59*i,27.21,b,1.568,.09,3.89,m.vary('zinc'))
            for s in SIDES:m.box(4.5+s*8.02,14.32+1.35*i,b,.12,1.329,3.904,m.vary('galv'))
    for j in range(70):
        m.box(12.615,13.68+.193*j,4.17,.064,.048,23.42,'silver')
    for j in range(3):
        z=7.2+7*j
        m.group('Tube wall / '+str(j+1))
        bank(m,4.5,12.85,z,z+6.49,15.09,32,.178)
        for s in SIDES:
            m.beam((4.5+s*7.92,12.06,z+.16),(4.5-s*7.92,12.06,z+6.52),.31,.38,'frame')
        m.box(4.5,11.85,z+3.35,.91,.12,.64,'ocean',.04)
    m.group('Steam drum and upper gallery')
    encased(m,4.5,15.4,30.53,1.99,13.4)
    for x in (0,9):
        m.cyl(x,15.4,27.57,.343,2.21,'steel')
        for s in SIDES:
            u=x+s*.89
            m.roundpipe([(u,15.4,30.27),(u,19.32,30.27),(u,19.32,27.59)],.247,'inox',.63)
    for x in (-3.2,12.2):
        for y in (18.34,20.17):m.box(x,y,28.2,.19,.19,4.64,'frame')
        m.box(x,19.25,32.71,.28,2.26,.21,'frame')
    deck(m,-3.51,12.54,18.26,20.34,32.92,'l')
    rail(m,(-2.49,18.26,32.92),(11.47,18.26,32.92))
    rail(m,(-3.51,20.34,32.92),(11.32,20.34,32.92))
    rail(m,(12.54,18.26,32.92),(12.54,20.34,32.92))
    cage(m,11.75,20.53,28.2,32.92,1)
    for x in (-3.18,12.16):
        for y in (13.25,17.94):
            m.box(x,y,28.2,.254,.26,4.73,'frame')
        deck(m,x-.69,x+.69,12.96,18.27,32.92,'fl' if x<0 else 'fr')
    deck(m,-2.49,11.47,11.91,13.01,32.92,'flr')
    for x in (-3.18,12.16):
        m.beam((x,13.25,31.29),(x,11.94,32.85),.18,.18,'frame')
        m.box(x,12.42,32.76,1.38,1.08,.16,'gun')
        rail(m,(x-.69,11.91,32.92),(x+.69,11.91,32.92))
    m.box(4.49,13.04,32.74,14.14,.34,.18,'frame')
    for x in (-2.55,11.11):
        m.box(x,23.7,28.2,1.28,2.34,.44,'steel')
        for i in range(9):m.box(x,22.73+.239*i,28.64,1.16,.147,.07,'galv')
    switchback(m)


def flue(m,name,z):
    # A round stack takeoff transitions into lagged rectangular ducting.
    m.group('Flue / '+name)
    join(m,-20,0,z,1)
    m.rod((-19.85,0,z),(-18.35,0,z),R,'steel',48,1.49)
    def profile(x,y,a,r=1.65,h=1.65):
        return [(x-u*sin(a),y+u*cos(a),z+v) for u,v in
                [(r-.13,h),(-r+.13,h),(-r,h-.13),(-r,-h+.13),
                 (-r+.13,-h),(r-.13,-h),(r,-h+.13),(r,h-.13)]]
    path=[(-18.6,0,0),(-17.73,0,0)]
    for j in range(1,13):
        a=j*pi/24
        path.append((-17.73+3.63*sin(a),3.63*(1-cos(a)),a))
    for j in range(1,7):path.append((-14.1,3.63+1.95*j,pi/2))
    for j in range(1,13):
        a=j*pi/24
        path.append((-10.47-3.63*cos(a),15.33+3.63*sin(a),pi/2-a))
    m.m.solid([profile(*p) for p in path],'jacket')
    for i,(x,y,a) in enumerate(path):
        if 13<i<19 or i%3==1:
            m.m.solid([profile(x+d*cos(a),y+d*sin(a),a,1.71,1.71) for d in (-.053,.053)],'steel')
    # Expanding hood with a sloping upper face at the rear wall.
    for u in [0,.15,.32,.49,.66,.83,1]:
        x=-10.49+7.24*u
        h=z-1.65-u*(1.1 if name=='Supply' else .04)
        top=z+1.65+u*(.79 if name=='Supply' else 7.27)
        d=1.65+3.94*u
        points=[(x,18.96+s*d,v) for s in SIDES for v in (h,top)]
        if u:
            m.m.solid([prev,[points[j] for j in (1,0,2,3)]],'silver')
        prev=[points[j] for j in (1,0,2,3)]
        for a,b in [(0,1),(1,3),(3,2),(2,0)]:m.beam(points[a],points[b],.097,.103,'galv')
    for j in range(29):
        u=j/29
        for s in SIDES:
            x=-10.49+7.24*u
            y=18.96+s*(1.65+3.94*u)
            m.box(x,y,z-1.65-u*(1.1 if name=='Supply' else .04),.041,.062,3.3+u*(1.89 if name=='Supply' else 7.31),'galv')

def station_and_ducts(m):
    station(m)
    # Terminate the buried services before the blue intake rises from the pump.
    station_mesh=m.parts['Block / utility station']
    station_mesh.vertices=[(x,y if y>=-4 else -4+(y+4)*.48,z)
                           for x,y,z in station_mesh.vertices]
    for name,h in BRIDGES.items():flue(m,name,h)
    m.group('Ductwork trestles')
    for y in (4.4,10.31,15.4):
        for x in (-16.02,-12.15):column_leg(m,x,y,17,.31)
        for h in BRIDGES.values():
            m.box(-14.1,y,h-1.997,4.47,.38,.35,'frame')
            for s in SIDES:
                m.beam((-14.1+s*1.92,y,h-3.7),(-14.1+s*.41,y,h-1.98),.201,.22,'frame')
    for x in (-16.02,-12.15):
        for a,b in [(4.4,10.31),(10.31,15.4)]:
            for s in SIDES:m.beam((x,a,5.04+s*4),(x,b,5.04-s*4),.154,.167,'frame')
    # Cross-tie the two bent frames at both saddles.
    for y in (12.95,24.96):
        for z in (7.93,16.56):
            m.box(-6.66,y,z,6.47,.391,.394,'frame')
            m.beam((-9.72,y,z-3.25),(-5.14,y,z),.237,.237,'frame')
    for x in (-9.72,-5.14):
        for y in [12.95,24.96]:column_leg(m,x,y,16.94,.43)
        for z in [7.93,16.56]:
            m.box(x,18.96,z,.48,12.46,.4,'frame')
            for s in SIDES:
                m.beam((x,18.96+6*s,z-3.37),(x,18.96+2.33*s,z),.266,.272,'frame')
        for y in (15.21,22.71):
            m.box(x,y,8.33,.46,.63,1.062-(x+10.49)/7.24*1.1,'steel')
    for x in (-18.9,-15.52):
        for y in (-1.98,1.98):
            bottom=2.89 if x==-18.9 else .11
            if x==-18.9:m.box(x,y,.43,.22,.23,2.47,'frame')
            m.box(x,y,bottom,.28,.32,16.91-bottom,'frame')
        for z in BRIDGES.values():
            m.box(x,0,z-2,.39,4.34,.36,'frame')
    for y in (-1.98,1.98):
        for z in (6.02,13.68):
            for s in SIDES:m.beam((-18.9,y,z+s*2.8),(-15.52,y,z-s*2.8),.16,.16,'frame')

SKIDS=[(5.35,13.76),(-2.21,10.66),(-9.48,7.79)]
def exchangers(m):
    for i,(y,h) in enumerate(SKIDS):
        m.group('Economiser '+str(i+1))
        x=-1.
        for u in (-6.98,4.98):
            for v in (y-1.4,y+1.44):column_leg(m,u,v,h-2.27)
            m.beam((u,y-1.4,.86),(u,y+1.44,h-3.92),.17,.17,'frame')
        m.box(x,y,h-4.54,13.98,3.69,4.54,'jacket',.15)
        for j in range(36):
            m.box(-7.84+.391*j,y,h,.065,3.43,.036,'galv')
        for s in SIDES:
            v=y+1.74*s
            m.box(x,v,h-4.8,14.32,.35,.34,'frame')
            for j in range(6):m.box(x+6.98*s,y-1.45+j*.58,h-4.37,.12,.069,4.25,'galv')
        bank(m,x,y-2.51,h-4.45,h-.03,12.46,22,.219)
        deck(m,-8.94,6.94,y-3.89,y-2.83,h-4.07,'lr')
        rail(m,(-7.96,y-3.89,h-4.07),(6.94,y-3.89,h-4.07))
        deck(m,-8.99,6.99,y+1.94,y+3.12,h-.24,'lr')
        rail(m,(-8.99,y+3.12,h-.24),(6.09,y+3.12,h-.24))
        for u in (-7.68,-3.23,1.23,5.68):
            m.beam((u,y-3.85,h-4.23),(u,y-1.74,h-5.54),.14,.15,'frame')
            m.beam((u,y+3.12,h-.41),(u,y+1.72,h-1.6),.12,.15,'frame')
        cage(m,6.53,y+3.28,.11,h-.24,1)
        cage(m,-8.37,y-4.03,.11,h-4.07)
        for j in range(2):
            u=8.13+j*.83
            z=2.83+.62*j
            m.roundpipe([(5.9,y+.64*j,h-2.82+j),(u,y+.64*j,h-2.82+j),(u,y+.64*j,z)],.221,'blue',.63)
            collar(m,u,y+.64*j,h-3.91+j,.289,'gun')
    # Lagged link from each header into the next pass.
    for (y,h),(v,z) in zip([(13.7,17.31)]+SKIDS,SKIDS+[(-16.48,6.55)]):
        m.rod((-5.07,y-2.51,h-1.47),(-5.07,y-1.42,h-1.47),.591,'steel',36)
        m.roundpipe([(-5.07,y-1.18,h-1.47),(-5.07,v+.21,h-1.47),
                     (-5.07,v+.21,z-.34)],.466,'silver',.84)
        collar(m,-5.07,v+.21,z+.21,.579,'gun')
    for j in range(2):
        x=8.13+j*.83
        z=2.83+.62*j
        m.roundpipe([(x,13.3,z),(x,-13.27,z),(3.7+j,-13.27,z),(3.7+j,-13.27,5.19),(3.7+j,-16.48,5.19)],.221,'blue',.48)
        for y in (-12,-6,1,8.1):
            m.box(x,y,.11,.22,.27,z-.32,'gun')
            flange(m,x,y,z,.221,'steel')

def motor_pump(m,x,y,s):
    z=.49+1.14*s
    m.group('Feed set %g'%x)
    plinth(m,x,y,2.87*s,6.39*s)
    def axial(a,b,r,k):m.rod((x,y+a*s,z),(x,y+b*s,z),r*s,k,40)
    for u in (-.68,.68):
        m.box(x+s*u,y,.49,.31*s,5.7*s,.68*s,'navy')
    axial(-2.9,.28,.92,'boilerblue')
    for i in range(30):
        a=i*tau/30
        m.rot(x+.96*s*cos(a),y-1.31*s,z+.96*s*sin(a),.11*s,2.7*s,.143*s,'boilerblue',(0,-a,0))
    axial(-3,-2.88,.99,'navy')
    axial(-3.04,-3,.81,'iron')
    for j in range(-7,8):
        m.box(x,y-3.06*s,z+j*.1*s,2*s*sqrt(.8**2-(j*.10)**2),.059*s,.04*s,'blue')
    axial(.25,1.19,.39,'gun')
    axial(.48,.83,.58,'hazard')
    axial(1.1,2.51,1.08,'boilerblue')
    axial(2.5,2.94,.56,'steel')
    axial(1.52,1.66,1.15,'navy')
    m.cyl(x,y+1.83*s,z+.81*s,.34*s,.69*s,'boilerblue')
    collar(m,x,y+1.83*s,z+1.47*s,.46*s,'gun')
    return z

def water(m):
    z=motor_pump(m,-14,-21.32,1.22)
    m.roundpipe([(-17,-29.72,.65),(-17,-16.42,.65),(-17,-16.42,z),(-14,-16.42,z),(-14,-18.05,z)],.327,'boilerblue',.58)
    for y in (-26.4,-22.4,-18.8):
        m.box(-17,y,.11,.45,.27,.221,'gun')
        m.rod((-17,y-.11,.65),(-17,y+.11,.65),.422,'steel',24)
    m.roundpipe([(-14,-19.087,z+1.77),(-14,-19.087,5.66),(-14,-16.48,5.66),(-6.91,-16.48,5.66)],.34,'blue',.69)
    for u in [-11.8,-7.98]:
        column_leg(m,u,-16.48,5.33,.19)
        m.rod((u-.128,-16.48,5.66),(u+.128,-16.48,5.66),.418,'steel',20)
    m.group('Deaerator')
    for x in (-6.37,4.37):
        for y in (-18.1,-14.92):column_leg(m,x,y,4.04)
        m.box(x,-16.48,3.61,.4,4.8,.31,'frame')
    deck(m,-7.27,5.31,-18.93,-14.18,4.06,'blr')
    rail(m,(-7.27,-18.93,4.06),(1.74,-18.93,4.06))
    rail(m,(2.58,-18.93,4.06),(5.31,-18.93,4.06))
    encased(m,-1,-16.48,5.88,1.49,10.49)
    cage(m,2.16,-19.07,.11,4.06)
    for x in (-2.72,.64):
        z=motor_pump(m,x,-22.58,.762)
        m.roundpipe([(x,-20.54,z),(x,-19.64,z),(x,-19.64,2.66),(x,-16.48,2.66),(x,-16.48,4.84)],.212,'blue')
        m.roundpipe([(x,-21.19,z+1.1),(x,-21.19,3.5),(x,-20.31,3.5),(x,-20.31,2.09),(x,-13.63,2.09),(x,-13.63,.94),(x,12.69,.94),(x,12.69,4.55)],.166,'boilerblue',.29)
    m.rod((-2.72,-21.19,3.5),(.64,-21.19,3.5),.173,'blue',20)


def product_lines(m):
    m.group('Steam downcomer')
    m.roundpipe([(-2,15.4,30.6),(-6.88,15.4,30.6),(-6.88,8.96,30.6),(-6.88,8.96,6.82),
                 (-10.61,8.96,6.82),(-10.61,-22.5,6.82),(-5,-22.5,6.82),(-5,-22.5,3.08),(-5,-29.65,3.08)],.53,'jacket',1.14)
    for h in (9,13.5,18,23,27.4):
        collar(m,-6.88,8.96,h,.629,'steel')
        m.beam((-6.88,8.96,h),(-3.6,12.11,h),.25,.25,'frame')
        m.beam((-6.88,8.96,h),(-3.6,12.11,h-2.3),.17,.17,'frame')
    for y in (7.63,2.3,-3.3,-8.9,-14.11,-20.63):
        column_leg(m,-10.61,y,6.28,.26)
        m.box(-10.61,y,6.04,1.46,.41,.25,'steel')
        flange(m,-10.61,y,6.82,.53,'galv')
        for d in (1.45,2.81,4.16):
            if y-d>-21.31:m.rod((-10.61,y-d,6.82),(-10.61,y-d+.059,6.82),.56,'galv',24)
    for j in range(3):
        x=-9.58+1.45*j
        m.rod((x,-22.5,6.82),(x+.068,-22.5,6.82),.569,'steel',32)
    for y in (-24.12,-27.36):
        column_leg(m,-5,y,2.55,.18)
        flange(m,-5,y,3.08,.53,'galv')
    m.group('Secondary return and exhaust headers')
    # The water outlet drains the low-temperature bank. Separate gas take-offs
    # run to the front from enclosed ductwork, never via the water vessel.
    for x,k,r,port,h,end,approach in [
          (3.24,'inox',.39,-1,1.05,-9.5,[(-1,-26.39,1.05),(3.24,-26.39,1.05)]),
          (7.34,'steel',.4,3,.8,16.95,[(3,-27.9,.8),(5.76,-27.9,.8),(5.76,-12.82,.8),(7.34,-12.82,.8)]),
          (10.62,'gun',.66,7,1.05,19.52,[(7,-15.2,1.05),(10.62,-15.2,1.05)])]:
        m.roundpipe([(port,-29.36,h)]+approach+[(x,end,h),(x,end,5.61)],r,k,.89)
        for v in range(-24,int(end)-1,5):
            u=approach[1][0] if v<-13 and port==3 else (7 if v<-16 and port==7 else x)
            m.box(u,v,.11,.45,.34,h-r-.11,'frame')
            m.rod((u,v-.09,h),(u,v+.09,h),r+.094,'steel',28)

def terminals(m):
    m.group('Front couplings')
    for key,(x,z,r,k) in TERMINALS.items():
        m.rod((x,-30,z),(x,-29.972,z),r-.022,'bore',32)
        m.rod((x,-29.99,z),(x,-29.79,z),r+.184,'gun',36)
        m.ring(x,-29.975,z,r,.024,'silver','Y',36)
        m.rod((x,-29.82,z),(x,-29.32,z),r,'silver',32)
        m.rod((x,-29.57,z),(x,-28.45,z),r+.056,k,32)
        m.rod((x,-29.62,z),(x,-29.53,z),r+.072,'steel',32)
        for j in range(12):
            a=j*tau/12
            u=x+(r+.099)*cos(a)
            h=z+(r+.099)*sin(a)
            m.rod((u,-29.998,h),(u,-29.735,h),.044,'inox',6)
        m.box(x,-29.31,.11,.212,.24,z-r-.14,'frame')
        m.box(x,-29.31,.11,.57,.55,.12,'gun')
        m.box(x,-29.31,z-r-.146,.64,.29,.102,'frame')
    for x,z in [(-17,.65),(-5,3.08),(-1,1.05),(3,.8),(7,1.05)]:
        m.box(x,-29.31,.11,.83,.84,.11,'concrete')
    m.box(1,-29.31,.18,12.44,.26,.16,'frame')
    for x in (-5.41,-4.59):
        m.box(x,-29.31,.13,.17,.22,2.44,'frame')
    m.box(-5,-29.31,2.4,1.46,.28,.16,'frame')

views={
    'standalone':((0,0,14.8),(.21,-1,.546),70,(1700,2120)),
    'attached':((16,0,8.2),(.55,-1,1.18),152,(2496,2190)),
    'detail':((40,-30,14),(.56,-1,.9),87,(1930,1920)),
    'connections':((20,-30,10),(.37,-1,.445),33,(1760,1750)),
    'ports':((38,-53,3.64),(.13,-1,.46),43,(1920,1040))}

def build():
    OUT.mkdir(parents=True,exist_ok=True)
    m=Studio(KEY,1)
    for fn in [pad,station_and_ducts,tower,exchangers,water,product_lines,terminals]:fn(m)
    before=set(m.parts)
    control_house(m)
    # Leave a maintenance gap between the flue take-off and cabin downpipes.
    for group in set(m.parts)-before:
        house=m.parts[group]
        house.vertices=[Vector(p)+Vector((.93,0,0)) for p in house.vertices]
    tris=m.finish()
    sc=studio(False)
    sc['model']=KEY
    sc['triangles']=tris
    sc['footprint_m']=[40,60]
    for name,xyz in PORTS.items():
        ob=bpy.data.objects.new('Port_'+name,None)
        ob.location=xyz
        ob.empty_display_size=.25
        sc.collection.objects.link(ob)
        if name in TERMINALS:
            ob['kind']='in' if name.endswith('_in') else 'out'
            ob['direction']='south'
            ob['offset']=[int((xyz[0]+19)/2),29]
    view(sc,'standalone',*views['standalone'])
    save(BLOCK)
    m=Studio(KEY,1)
    for name,h in BRIDGES.items():adapter(m,h,name)
    m.finish()
    sc=studio(True)
    root=bpy.data.objects.new('East south recovery',None)
    sc.collection.objects.link(root)
    root.location=LOCATION
    bank=bpy.data.collections.new('Heat recovery')
    for item in library(BLOCK,lambda n:n not in ('standalone','Day','Front strip','Silver rim','Skylight','Ground')):
        if item.type in ('MESH','EMPTY'):bank.objects.link(item)
    root.instance_type='COLLECTION'
    root.instance_collection=bank
    for name in ['connections','ports','detail','attached']:view(sc,name,*views[name])
    save(ASSEMBLY)

def check():
    bpy.ops.wm.open_mainfile(filepath=str(BLOCK))
    sc=bpy.context.scene
    size=bounds([o for o in sc.objects if o.type=='MESH' and o.name!='Ground'])
    assert size[:2]==[[-20,20],[-30,30]] and size[2][0]==0 and size[2][1]<40,size
    report=dict(bounds_m=size,triangles=sc['triangles'],bays={},terminals={},bridges={})
    for key,(x,y,z) in PORTS.items():
        assert (sc.objects['Port_'+key].location-Vector((x,y,z))).length<.0001
        if key in TERMINALS:
            face=[p for p in sc.objects['Front couplings'].data.polygons
                  if (p.center-Vector((x,y,z))).length<.0001 and p.normal.y<-.99]
            assert len(face)==1,key
            report['terminals'][key]=[x,y,z]
    bpy.ops.wm.open_mainfile(filepath=str(ASSEMBLY))
    sc=bpy.context.scene
    bpy.context.view_layer.update()
    assert all(not lib.is_missing and lib.filepath.startswith('//') for lib in bpy.data.libraries)
    host=bpy.data.collections['Installed gas power plant'].objects
    root=sc.objects['East south recovery']
    parts=root.instance_collection.objects
    def error(a,b):
        err=max(min((u-v).length for v in b) for u in a)
        assert err<.0001,err
        return round(err*1000,5)
    for sign in SIDES:
        for y in [-30,30]:
            name=('east' if sign==1 else 'west')+('_south' if y<0 else '_north')
            transform=Matrix.Translation((40*sign,y,0))@Matrix.Rotation(pi if sign<0 else 0,4,'Z')
            errors=[]
            for i in range(5):
                point=Vector((20*sign,y+sign*(i-2)*1.057,1.52))
                a=ring(host['Transfer station / '+name],Matrix.Identity(4),point,.296,24,sign)
                b=ring(parts['Block / utility station'],transform,point,.296,24,-1)
                errors.append(error(a,b))
            report['bays'][name]={'rim_error_mm':errors}
    for name,h in BRIDGES.items():
        link=sc.objects[name+' / raised offset']
        shoe=sc.objects[name+' / stack saddle']
        point=Vector((20,-30,h))
        a=ring(link,Matrix.Identity(4),point,1.499,48,1)
        b=ring(parts['Flue / '+name],root.matrix_world,point,1.499,48,-1)
        duct,saddle=tree(link),tree(shoe)
        assert duct.overlap(saddle)
        contacts=[]
        for o in host:
            if o.type!='MESH':continue
            (x0,x1),(y0,y1),(z0,z1)=bounds([o])
            if x1<11 or y0>-28 or y1<-36 or z1<h-1.6 or z0>h+1.6:continue
            t=tree(o)
            assert not duct.overlap(t),(name,o.name)
            if saddle.overlap(t):contacts.append(o.name)
        assert contacts==['Exhaust chimney -34.2'],contacts
        report['bridges'][name]=dict(height=h,rim_error_mm=error(a,b),contact=contacts)
    print(report)
    (OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'render' not in args:
        build()
        check()
    for name in args:
        if name not in views:continue
        path=BLOCK if name=='standalone' else ASSEMBLY
        if bpy.data.filepath!=str(path):bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y=views[name][-1]
        sc.cycles.samples=2 if 'draft' in args else 7
        sc.render.resolution_percentage=48 if 'draft' in args else 100
        sc.render.filepath=str(OUT/(name+'.png'))
        bpy.ops.render.render(write_still=True)
