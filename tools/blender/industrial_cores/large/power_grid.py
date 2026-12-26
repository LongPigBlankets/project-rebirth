"""Grid end. Transformers, bus gantry, substation control room and cable terminations."""
from power_services import *
from envelope import flat_seams

def control(m):
    m.group('Control room / brick shell')
    m.box(3,37,.107,18.46,12.46,.469,'concrete',.045)
    for s,x in [(-1,-6),(1,12)]:
        open_wall(m,s,x,31,43,.576,8.45,'brick',
                  [(v,z,4.975,h,6,n) for v in (34.19,39.81) for z,h,n in [(1.71,1.64,2),(5.46,2.32,2)]])
    open_wall(m,0,31,-6,6,.576,8.45,'brick',
              [(v,z,4.943,h,6,2) for v in (-2.93,2.94) for z,h in [(1.71,1.64),(5.46,2.32)]])
    open_wall(m,0,31,6,12,3.88,8.45,'brick',[(9,5.46,4.94,2.32,6,2)])
    for u in [6.91,11.09]:wall(m,u,31,.576,1.82,3.304,'brick',trim=False)
    wall(m,9,31,3.19,2.36,.69,'brick',trim=False)
    m.box(9,31.03,.576,2.36,.128,2.613,'graphite')
    for u in [8.44,9.56]:
        m.box(u,30.956,.631,1.069,.058,2.463,'china')
        m.box(u,30.918,1.88,.759,.047,.94,'smoked')
        m.box(u+(9-u)*.704,30.867,1.54,.056,.104,.395,'silver')
    m.box(9,30.23,3.246,3.81,1.904,.149,'steel')
    for i in range(3):m.box(9,30.73-.342*i,.107,2.85,.69,.48-.16*i,'stone')
    m.box(3,43,.576,18,.27,7.876,'concrete')
    for z in [4.23,8.45]:
        m.box(3,37,z,18.52,12.53,.247,'concrete')
        m.box(3,37,z+.219,18.526,12.536,.084,'cream')
    for v in (32.16,35.99,40,42.47):
        m.box(3,v,5.02,16.7,.116,3.39,'cream')
    for x in [-4,0,4,8]:
        m.box(x,37.37,5.33,1.24,5.9,.36,'gun')
    m.group('Control room / roof and drainage')
    flat_seams(m,3,37,8.753,18.31,12.31)
    for s in SIDES:
        for z,w,k in [(8.776,.327,'tank'),(9.098,.084,'galv')]:
            m.box(3+9.128*s,37,z,.222,12.398,w,k)
            m.box(3,37+6.094*s,z,18.19,.235,w,k)
        for y in [31.262,42.728]:
            x=3+9.391*s
            m.roundpipe([(x-.645*s,y,8.826),(x,y,8.826),(x,y,.463),(x+.352*s,y,.463),(x+.352*s,y,.117)],.102,'steel')
            for h in [1,3.16,5.31,7.43]:m.box(x-.169*s,y,h,.489,.21,.107,'galv')
    for u in [-2.95,2,7]:
        m.box(u,38.8,8.785,3.43,4.36,.289,'gun')
        m.box(u,38.8,9.038,3.22,4.223,1.31,'galv',.116)
        for v in [37.91,39.71]:
            m.cyl(u,v,10.324,.828,.09,'gun',32)
            m.cyl(u,v,10.414,.71,.08,'black',32)
            for i in range(-6,7):m.box(u+i*.106,v,10.49,.038,2*sqrt(.702**2-(i*.106)**2),.025,'silver')
        for j in range(6):m.box(u,36.682,9.243+j*.149,2.72,.091,.059,'steel')
        m.roundpipe([(u,37,9.37),(u,35,9.37),(u,35,8.78)],.281,'inox',.32)

def bushing(m,x,y,z,h,r=.263):
    m.cyl(x,y,z,r*.69,h,'power',16)
    for i in range(round(h/.162)):
        m.cyl(x,y,z+.16*i,r,.104,'power',16,r*.69)
    m.cyl(x,y,z+h-.084,r*.74,.163,'silver',16)

def transformer(m,x):
    m.group('Grid transformer %g'%x)
    plinth(m,x,49.52,10.48,7.27)
    for u in [x-2.41,x+2.41]:
        m.box(u,49.52,.476,.342,5.73,.365,'iron')
    m.box(x,49.52,.837,6.49,3.623,4.34,'sage',.23)
    m.box(x,49.52,5.16,6.87,3.99,.283,'steel',.134)
    for s in SIDES:
        u=x+s*3.97
        for i in range(18):m.box(u,47.11+i*.283,1.092,1.28,.106,3.943,'gun')
        for h in [1.33,4.83]:
            m.rod((u,46.981,h),(u,52.11,h),.135,'sage')
            m.rod((x+3*s,49.52,h),(u,49.52,h),.196,'sage')
        for i in range(3):
            v=49.52+s*1.931
            m.box(x-2.41+i*2.41,v,1.42,1.75,.24,3.59,'sage')
    for i in range(3):
        u=x+(i-1)*2.37
        bushing(m,u,50.53,5.425,2.49)
        bushing(m,u,48.5,5.425,1.44,.201)
        m.roundpipe([(u,48.5,6.942),(u,48.5,7.64),(u,46.28,7.64),(u,46.28,.142)],.09,'graphite')
        # Separate rising leads to the three phase bus.
        m.tube([(u,50.53,7.94),(u,52.26,8.274),(u,55.22,10.51)],.058,'inox',10)
        m.cyl(u,55.22,.11,.164,8.32,'steel')
        bushing(m,u,55.22,8.43,2.06)
        m.rod((u,55.22,10.51),(u,55.22,12.67),.076,'steel')
        for j in range(11):m.cyl(u,55.22,10.86+j*.151,.197,.076,'sage',12)

def switchyard(m):
    for u in (-8.95,4.198):transformer(m,u)
    m.group('Bus gantry')
    for x in [-14.17,-2.38,9.6]:
        m.box(x,55.22,.109,1.82,1.82,.618,'concrete',.08)
        for s in SIDES:
            for t in SIDES:
                m.box(x+s*.53,55.22+t*.53,.71,.133,.133,13.42,'steel')
                for j in range(10):
                    p=-1 if j%2 else 1; z=.74+1.316*j
                    m.beam((x+s*.53,55.22+t*.53,z),(x+s*.53,55.22-t*.53,z+1.316),.088,.082,'gun')
    for s in SIDES:
        for z in [12.64,13.986]:m.box(-2.3,55.22+s*.53,z,25.1,.156,.181,'steel')
        for i in range(20):
            u=-14.84+1.254*i
            m.beam((u,55.22+s*.53,12.77),(u+1.254,55.22+s*.53,14),.114,.114,'steel')
            m.box(u,55.22,12.66,.138,1.18,.126,'steel')
    pylon(m)


def pylon(m,*,bank_centres=(-8.95,4.198),pitch=2.37):
    """Two raked lattice legs, a through-truss crossarm and three suspension strings."""
    m.group('H pylon / steel and footings')
    cx=-3
    y=58.78
    half=.542

    def girder(a,b,w=.113,k='graphite'):
        m.beam(a,b,w,w,k)

    def tower(s):
        foot=cx+s*8.28
        m.box(foot,y,.107,2.133,2.202,.587,'concrete',.108)
        m.box(foot,y,.69,1.661,1.683,.163,'gun')
        levels=[(foot-s*2.87*j/21,.82+25.33*j/21) for j in range(22)]
        levels.extend((cx+s*(5.41+.53*j/5),26.15+5.509*j/5) for j in range(1,6))
        for j,(x,z) in enumerate(levels):
            for t in SIDES:
                v=y+t*half
                girder((x-half,v,z),(x+half,v,z),.091)
                girder((x+t*half,y-half,z),(x+t*half,y+half,z),.091)
                if not j: continue
                a,h=levels[j-1]
                for side in SIDES:
                    girder((a+half*side,v,h),(x+half*side,v,z),.164,'gun')
                d=half*(-1 if j%2 else 1)
                girder((a+d,v,h),(x-d,v,z))
                girder((a+t*half,y+d,h),(x+t*half,y-d,z))
        # Outward-facing earth-wire horns folded back to the cap.
        for t in SIDES:
            v=y+t*half
            root=(x+s*half,v,z)
            end=(x+s*1.895,v,z)
            tip=(x+s*2.17,v,z-1.163)
            knee=(x+s*1.35,v,z-2.021)
            p=(x+s*.422,v,z-1.163)
            for a,b in [(root,end),(end,tip),(tip,knee),(knee,p),(p,tip),(root,tip)]:
                girder(a,b,.141,'gun')
        for u,h in [(x+s*1.895,z),(x+s*2.17,z-1.163),(x+s*1.35,z-2.021)]:
            girder((u,y-half,h),(u,y+half,h),.141,'gun')
        m.cyl(x+s*1.895,y,z,.103,.235,'silver')
        m.cyl(x+s*1.895,y,z+.235,.112,.145,'red')
    for s in SIDES: tower(s)
    for t in SIDES:
        v=y+t*half
        for h in (25.56,26.77):
            girder((cx-10.5,v,h),(cx+10.5,v,h),.181,'gun')
        for i in range(19):
            u=cx-10.5+i*21/18
            girder((u,v,25.56),(u,v,26.77),.089)
            if t==1:
                for h in (25.56,26.77): girder((u,y-half,h),(u,y+half,h),.108,'gun')
            if i<18:
                for h in (25.56,26.77):
                    girder((u,v,h),(u+21/18,v,52.33-h),.093)
    m.group('Grid takeoff')
    for i in range(3):
        x=cx+(i-1)*9.48
        m.box(x,y,25.417,.426,1.215,.228,'steel')
        m.cyl(x,y,20.5,.082,5.017,'gun')
        for j in range(21):
            z=21.113+j*.193
            m.cyl(x,y,z,.212,.131,'power',18,.126)
        m.box(x,y,19.976,.866,.848,1.047,'graphite',.081)
        m.rod((x,59,20.5),(x,59.921 if i==1 else 59.477,20.5),.328,'steel',24)
        if i!=1:
            m.rod((x,59.41,20.5),(x,59.51,20.5),.368,'gun',24)
        # Separate the three phase buses in both height and depth. Each
        # connects the matching bushing of all banks to one suspended takeoff.
        h=14.16+1.56*i
        v=56.68+i*.505
        leads=[u+(i-1)*pitch for u in bank_centres]
        a,b=leads[0],leads[-1]
        tap=min(b,max(a,x))
        for u in leads:
            m.tube([(u,55.22,10.51),(u,56.17,10.28),(u,v,11.04),(u,v,h)],.068,'gun')
            m.cyl(u,v,h-.13,.126,.271,'silver',12)
        m.rod((a,v,h),(b,v,h),.079,'steel',14)
        m.tube([(tap,v,h),(x,v,18.41),(x,y,20.507)],.086,'graphite',12)
        m.cyl(tap,v,h-.109,.12,.226,'steel')
