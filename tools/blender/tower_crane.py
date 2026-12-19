"""G3 construction equipment, centred on the mast foot. +X is the working jib."""
from pathlib import Path
from math import pi, sin, cos
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export, LAMP
from watchtowers import beam

YELLOW, GOLD, PALE = 'F2A31C', 'D17C12', 'FFD358'
BLACK, STEEL, EDGE = '30353B', '59616B', 'ABB3B7'
GLASS, BLUE, WHITE = '274754', '508197', 'F1E9D2'
CEMENT, RED = 'ACA698', 'C0442D'
DECK = 44.4
JIB = 46.2
TROLLEY = 23.5
HOOK = 29.75


def bar(m, a, b, width, colour=YELLOW):
    beam(m,a,b,width,width,colour)


def rails(m, a, b, count):
    if m.far:
        return
    x,y,z = a
    dx,dy = b[0]-x,b[1]-y
    for i in range(count+1):
        m.box(x+dx*i/count,y+dy*i/count,z,.052,.052,1.04,GOLD)
    for h in ([.48,1.] if m.near else [1.]):
        bar(m,(x,y,z+h),(x+dx,y+dy,z+h),.065,PALE)


def tower(m):
    m.box(0,0,0,6,6,.46,CEMENT,.16)
    for s in (-1,1):
        bar(m,(-2.57,-2.57*s,.69),(2.57,2.57*s,.69),.46,STEEL)
        for y in (-1,1):
            m.box(s*2.37,y*2.37,.46,1.09,1.09,.66,'8B897E',.07)
            bar(m,(s*2.4,y*2.4,1.03),(s*1.25,y*1.25,4.92),.222,GOLD)
            m.box(s*1.25,y*1.25,.78,.32,.32,42.94,YELLOW)
            if not m.far:
                m.box(s*1.25,y*1.25,.76,.74,.74,.57,STEEL)
                m.box(s*2.4,y*2.4,1.12,.74,.74,.086,BLACK)
                for z in (6.55,13,19.45,25.9,32.35,38.8):
                    m.box(s*1.25,y*1.25,z-.11,.38,.38,.22,GOLD)
                if m.near:
                    for i in (-.29,.29):
                        for j in (-.29,.29):
                            m.post((s*2.4+i,y*2.4+j,1.2),(s*2.4+i,y*2.4+j,1.34),.063,EDGE,sides=6)
    # Alternating diagonals shared by all levels. Horizontal ties at section joints.
    bays = 12 if m.far else 20
    for face in range(4):
        def p(x,z):
            return ((x,-1.25,z),(1.25,x,z),(-x,1.25,z),(-1.25,-x,z))[face]
        for i in range(bays):
            h = 42.2/bays
            z = 1.22+i*h
            x = 1.25*(-1)**i
            bar(m,p(x,z),p(-x,z+h),.205 if m.far else .144,PALE if i%2 else YELLOW)
            if (m.near and i%2==0) or (not m.far and i%4==0) or i==0:
                bar(m,p(-1.25,z),p(1.25,z),.146,GOLD)
    if not m.far:
        m.box(0,0,.89,2.45,2.45,.21,STEEL)
        for x in (-.28,.28):
            m.box(x,-.4,1,.067,.076,42.87,EDGE)
        if m.near:
            for r in range(132):
                m.box(0,-.4,1.10+r*.323,.6,.056,.053,EDGE)
            for i in range(6):
                z=5.44+i*6.33
                m.box(0,.51,z,2.18,1.13,.119,STEEL)
                rails(m,(-1,.935,z+.116),(1,.935),2)
            # Cabinet, armoured feeder and service steps.
            m.box(-.75,-1.61,1.21,.95,.51,1.57,STEEL,.04)
            m.box(-.75,-1.88,1.28,.851,.052,1.4,WHITE)
            for j in range(5):
                m.box(-.75,-1.915,1.51+.068*j,.57,.021,.031,BLACK)
            m.box(-.75,-1.92,2.28,.12,.04,.17,RED)
            m.box(-1.04,-1.046,1,.092,.092,42.42,BLACK)
            for j in range(4):
                m.box(.06,-2.3+.26*j,.46,.67,.29,.147*(j+1),STEEL)
    if m.near:
        m.box(0,-1.543,1.057,1.105,.646,.083,STEEL)
        for x in (-.456,.456):
            m.box(x,-1.35,.86,.054,.048,1.44,YELLOW)
    m.box(0,0,43.4,3.86,3.86,.24,GOLD)
    m.post((0,0,43.64),(0,0,44.18),1.658,BLACK,sides=24 if m.near else 10)
    if m.near:
        for i in range(24):
            x,y = 1.54*cos(i*pi/12),1.54*sin(i*pi/12)
            m.box(x,y,43.63,.09,.09,.42,EDGE)


def operator_cab(m):
    # Outboard cab with a sloping windscreen, skylight, wiper and work lamps.
    m.box(.76,-1.97,44.44,2.32,1.39,.55,GOLD,.097)
    m.box(.76,-1.97,44.99,2.21,1.3,1.85,GLASS,.056)
    m.box(.76,-1.97,46.84,2.52,1.55,.172,WHITE,.094)
    if m.far:
        return
    for y in (-2.61,-1.34):
        for x in (-.316,.42,1.827):
            m.box(x,y,44.9,.081,.089,1.955,YELLOW)
        bar(m,(1.856,y,45.01),(2.141,y,46.85),.083,BLACK)
    m.poly([(1.864,-2.62,45),(1.864,-1.315,45),(2.147,-1.315,46.84),(2.147,-2.62,46.84)],BLUE)
    for y in (-2.62,-1.315):
        points=[(1.857,y,45),(2.147,y,46.84),(1.857,y,46.84)]
        m.poly(points if y< -2 else points[::-1],GLASS)
    m.box(.78,-1.98,47.012,1.163,.937,.039,BLUE)
    if m.near:
        for y in (-2.48,-1.49):
            m.box(1.904,y,44.817,.125,.26,.14,BLACK)
            m.box(1.975,y,44.842,.052,.188,.09,WHITE)
        bar(m,(1.89,-1.92,45.086),(2.069,-1.5,46.149),.039,BLACK)
        for x in (-.165,.571):
            m.box(x,-2.655,45.071,.116,.037,1.71,BLUE)
        for i in range(5):
            m.box(.471+.15*i,-2.673,44.519,.084,.062,.316,BLACK)
        m.box(-.405,-2.235,45.24,.065,.249,.049,EDGE)


def machinery(m):
    # Counterjib with a motor, winch, guardrails and independent concrete slabs.
    m.box(-6.35,0,46.02,12.71,2.425,.415,GOLD)
    for s in (-1,1):
        m.box(-6.4,1.156*s,46.35,12.75,.172,.49,YELLOW)
        rails(m,(-9.04,s*1.153,46.56),(-1.11,s*1.153),7)
    for j in range(5):
        x=-12.304+j*.716
        m.box(x,0,44.53,.679,2.123,2.76,'A39D8F' if j%2 else 'C5BFB2',.087)
        if m.near:
            for s in (-1,1):
                m.box(x,s*1.065,44.77,.44,.03,.079,WHITE)
            m.box(x,0,47.27,.362,.111,.16,STEEL)
    m.box(-7.62,0,46.23,2.422,1.86,1.224,WHITE,.109)
    m.post((-5.071,-.92,46.889),(-5.071,.92,46.889),.587,STEEL,sides=12)
    for s in (-1,1):
        m.box(-5.071,s*.817,46.203,.72,.197,.707,YELLOW)
        m.post((-5.071,.87*s,46.889),(-5.071,1.019*s,46.889),.659,BLACK,sides=12)
        if m.near:
            for j in range(7):
                m.box(-8.35+j*.158,s*.939,46.481,.076,.037,.705,STEEL)
    # Lead the hoist rope from the drum through guide sheaves to the trolley.
    if not m.far:
        route=[(-5.071,0,47.48),(-.34,0,48.20),(1.47,0,46.70),(TROLLEY-.5,0,46.70)]
        for a,b in zip(route,route[1:]):
            bar(m,a,b,.048,STEEL)
        for x,y,z in route[1:]:
            m.post((x,-.106,z-.197),(x,.106,z-.197),.207,BLACK,sides=10)
            m.post((x,-.113,z-.197),(x,.113,z-.197),.118,YELLOW,sides=10)
            m.box(x,0,46.24,.129,.143,z-46.41,STEEL)
    if m.near:
        for j in range(14):
            y=-.67+.102*j
            m.post((-5.071,y,46.889),(-5.071,y+.046,46.889),.61,EDGE,sides=12)
        m.box(-2.866,0,46.193,1.63,1.15,1.02,YELLOW,.079)


def slew(m):
    m.box(0,0,44.17,4.22,5.48,.278,STEEL,.123)
    m.box(0,0,44.44,2.66,2.55,1.764,YELLOW,.166)
    operator_cab(m)
    if not m.far:
        rails(m,(-2.018,-2.553,44.441),(-2.018,2.57),5)
        rails(m,(-2.018,2.57,44.441),(2.014,2.57),4)
        rails(m,(-2.018,-2.553,44.441),(-.411,-2.553),2)
        for s in (-1,1):
            for t in (-1,1):
                bar(m,(s*1.263,t*1.25,43.98),(s*1.99,t*2.48,44.275),.136,STEEL)
    machinery(m)
    # Triangular space frame. The trolley runs underneath the two bottom chords.
    n = 9 if m.far else 18
    for s in (-1,1):
        m.box(20,s*.94,JIB-.1,40,.206,.205,YELLOW)
        for j in range(n):
            x = 40*j/n
            bar(m,(x,s*.94,JIB),(x+20/n,0,47.847),.142 if m.far else .103,PALE)
            bar(m,(x+20/n,0,47.847),(x+40/n,s*.94,JIB),.142 if m.far else .103,YELLOW)
    m.box(20,0,47.752,40-40/n,.196,.189,GOLD)
    if not m.far:
        for j in range(n+1):
            m.box(j*40/n,0,JIB-.059,.109,1.88,.119,GOLD)
        m.box(20,.526,46.305,39.956,.514,.055,STEEL)
        if m.near:
            rails(m,(1,.957,46.364),(39.92,.957),26)
            for j in range(1,18):
                bar(m,(j*40/n,-.927,JIB),((j+1)*40/n,.927,JIB),.073,GOLD)
    m.box(39.934,0,46.011,.286,2.114,.435,RED)
    for s in (-1,1):
        bar(m,(-1.06,s*.921,46.379),(0,s*.305,50.074),.188,YELLOW)
        bar(m,(1.147,s*.921,46.24),(0,s*.305,50.074),.188,YELLOW)
        for x,z in [(-9.45,47.336),(14.443,47.847),(32.222,47.847)]:
            bar(m,(0,s*.245,50.036),(x,s*.105,z),.07 if m.near else .098,BLACK)
    m.box(0,0,49.93,.62,.984,.253,GOLD)
    for x,z in [(0,50.183),(39.93,46.446),(-12.39,47.29)]:
        m.box(x,0,z,.161,.161,.084,BLACK)
        m.box(x,0,z+.084,.135,.135,.133,LAMP)


def trolley(m):
    x = TROLLEY
    m.box(x,0,45.675,1.815,2.22,.341,GOLD)
    for s in (-1,1):
        for dx in (-.632,.632):
            m.post((x+dx,s*.853,46.06),(x+dx,s*1.156,46.06),.18,STEEL,sides=8)
        for dx in (-.504,.504):
            bar(m,(x+dx,s*.466,45.761),(x+.317*dx,s*.163,HOOK+.845),
                .051 if m.near else .084,BLACK)
    if not m.far:
        for y in (-.544,.544):
            m.post((x-.348,y,45.53),(x+.348,y,45.53),.22,STEEL)
        m.box(x,0,45.426,1.25,.52,.262,STEEL)


def hook(m):
    x,z = TROLLEY,HOOK
    m.post((x,-.327,z+.852),(x,.327,z+.852),.485,YELLOW,sides=16 if m.near else 9)
    m.post((x,-.378,z+.852),(x,.378,z+.852),.194,STEEL)
    m.box(x,0,z+.135,.32,.283,.363,BLACK)
    n = 16 if m.near else 9
    points = [(x,0,z+.175),(x-.058,0,z+.01)]
    for j in range(n+1):
        a = .746*pi+1.33*pi*j/n
        points.append((x+.352*cos(a),0,z-.39+.342*sin(a)))
    for j,(a,b) in enumerate(zip(points,points[1:])):
        m.post(a,b,.109 if j<n else .072,BLACK,tip=.029 if j==n+1 else None,sides=7)
    if m.near:
        bar(m,(x-.071,0,z+.023),(x+.314,0,z-.277),.041,EDGE)


if __name__ == '__main__':
    project = Path(sys.argv[sys.argv.index('--project')+1])
    output = Path(sys.argv[sys.argv.index('--output')+1])
    export(project,output,'tower_crane','Crane','Mast',tower,(40.2,3.01,50.401),
           parts=[('Slew',(0,0,DECK),slew),('Trolley',(TROLLEY,0,JIB),trolley),
                  ('Hook',(TROLLEY,0,HOOK),hook)], lamp_color=(1,.045,.016,1),tint_all=True)
