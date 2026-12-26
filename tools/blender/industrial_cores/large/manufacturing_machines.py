"""Manufacturing core, south machining floor. All dimensions in metres."""
from yard import *
from metals_bridges import girders, cabin as bridge_cab, hoist
palette.update(tool='E57020',ironcast='3F4A50',machined='C8C9C8',grease='504D46',
               housing='386694',roofblue='708397',highlight='FF963C')
palette.update(gantry='FFAB00',gantrylip='FCBD13',gantryweb='C67107',paving='AA9E8A')
metals.update(('tool','ironcast','machined','housing','roofblue','highlight'))

def wheel(m,x,y,z,r):
    m.rod((x,y+.32,z),(x,y-.06,z),.073,'iron',16)
    m.ring(x,y,z,r,.036,'inox','Y',24)
    for j in range(3):
        a=tau*j/3
        m.rod((x,y,z),(x+r*cos(a),y,z+r*sin(a)),.028,'galv')
    m.rod((x+r,y,z),(x+r,y-.19,z),.046,'black')

def console(m,x,y,z):
    m.box(x,y,z,.82,.45,1.07,'tank',.049)
    m.box(x,y-.23,z+.52,.67,.033,.45,'black',.022)
    m.box(x-.06,y-.25,z+.58,.465,.012,.338,'glass')
    for i in range(4):
        for j in range(2):
            u=x-.26+i*.17
            m.rod((u,y-.225,z+.16+j*.183),(u,y-.269,z+.16+j*.183),.055,
                  'railred' if i==3 else 'viridian' if i==0 else 'graphite',12)
    for j in range(3):m.box(x+.313,y-.25,z+.589+.116*j,.046,.027,.051,'teal')
    for j in range(7):m.box(x+.41,y,z+.54+j*.052,.014,.29,.021,'gun')

def lathe(m,y,variant,*,unload=False):
    # Long bed with paired hardened ways, leadscrew and chip return.
    m.group('Lathe / bed %d'%variant)
    m.box(1,y,.11,19,3.72,.19,'concrete',.08)
    for i in range(5):
        x=-6.6+i*3.84
        m.box(x,y,.3,2.67,2.76,.17,'black',.09)
        m.box(x,y,.47,2.45,2.56,.86,'ironcast',.095,.92)
        for q in SIDES:
            m.box(x+q*.88,y-1.265,.48,.105,.15,.76,'gun')
            for s in SIDES:m.cyl(x+q*1.24,y+s*1.24,.47,.074,.065,'silver',6)
        m.box(x,y-1.263,.56,1.46,.064,.587,'gun',.04)
        for j in range(4):m.box(x,y-1.301,.66+j*.107,1.11,.069,.034,'black')
    m.box(1,y,1.3,18.64,2.66,.52,'graphite',.05)
    for s in SIDES:
        m.box(1,y+s*.88,1.82,18.6,.31,.19,'machined')
        m.box(1,y+s*1.334,1.36,18.42,.045,.095,'steel')
    for z in (1.02,1.54):m.rod((-6,y-1.51,z),(9.9,y-1.51,z),.063,'inox',16)
    m.box(1,y,1.82,18.1,1.22,.07,'black')
    for i in range(60):m.box(-7.86+i*.3,y,1.89,.06,1.2,.055,'gun')
    for x in (-6,0,5,9.9):m.box(x,y-1.41,.92,.139,.36,.725,'gun')
    m.group('Lathe / headstock %d'%variant)
    h=3.42
    m.box(-6.71,y,1.98,3.08,2.91,2.35,'ironcast',.255)
    m.box(-7.38,y,2,1.47,3.02,2.39,'tool',.21)
    for u in (-7.954,-6.842):
        for z in (2.412,3.818):
            m.rod((u,y-1.487,z),(u,y-1.586,z),.054,'steel',6)
    m.box(-7.38,y-1.51,2.29,1.228,.034,1.66,'highlight',.09)
    for j in range(8):m.box(-7.38,y-1.55,2.62+j*.112,.79,.078,.052,'tool')
    for u in (-5.92,-5.47):
        for z in (2.59,3.31):
            m.rod((u,y-1.44,z),(u,y-1.61,z),.166,'inox',20)
            m.rod((u,y-1.6,z),(u+.1,y-1.81,z+.21),.041,'black')
    for s in SIDES:
        turn_x=-7.38+s*.69
        m.box(turn_x,y,4.39,.061,2.557,.036,'gun')
    m.box(-7.38,y,4.398,1.171,1.11,.04,'iron',.035)
    for i in range(7):m.box(-7.8+.135*i,y,4.432,.062,1.04,.054,'tool')
    # Headstock access platform
    deck(m,-8.7,-5.03,y-3.04,y-1.6,1.48,'lf')
    for u in (-8.55,-5.22):
        for v in (y-2.9,y-1.79):m.box(u,v,.29,.134,.134,1.08,'iron')
    for j in range(7):m.box(-4.88+.27*j,y-2.32,.11,.277,1.26,(7-j)*.172,'steel')
    m.group('Lathe / spindle and turning %d'%variant,(-4.62,y,h))
    def turn(a,b,r,k='machined',end=None):
        m.rod((a,y,h),(b,y,h),r,k,48,end)
    turn(-5.2,-4.89,.94,'gun')
    turn(-4.91,-4.16,1.415,'steel')
    turn(-4.16,-4.09,1.357,'inox')
    for rad in (.94,1.28):m.ring(-4.082,y,h,rad,.017,'gun','X',48)
    for j in range(12):
        a=tau*j/12
        v=y+1.14*cos(a);z=h+1.14*sin(a)
        if j%4==0:
            m.rot(-3.983,y+.977*cos(a),h+.977*sin(a),.42,.855,.31,'iron',(a,0,0))
            m.rot(-3.755,y+.78*cos(a),h+.78*sin(a),.09,.449,.32,'steel',(a,0,0))
        else:m.rod((-4.09,v,z),(-4.03,v,z),.074,'gun',6)
    if unload:
        m.group('Finished shaft',(1,y,h))
    turn(-4.1,-2.66,.555)
    turn(-2.66,-2.38,.555,end=.855)
    turn(-2.38,-.82,.855)
    turn(-.82,.78,.854 if not variant else .68,'inox',.69)
    turn(.78,2.63,.69)
    turn(2.63,2.99,.69,end=.47)
    turn(2.99,5.982,.47)
    for u,r in ((-2.33,.86),(-1.09,.86),(.8,.693),(2.52,.693),(4.96,.474),(5.69,.474)):
        turn(u,u+.042,r,'steel')
    for u,r in ((-2.24,.856),(-1.212,.856),(1.152,.694),(4.71,.474)):
        turn(u,u+.026,r,'gun')
        turn(u+.026,u+.068,r+.012,'inox',r)
    m.group('Lathe / sliding tailstock %d'%variant)
    m.box(8.29,y,2.01,3.49,2.31,.42,'gun',.1)
    m.box(8.34,y,2.42,2.625,1.89,1.59,'ironcast',.2,.85)
    turn(7.03,9.72,.724,'gun')
    turn(6.298,7.063,.353)
    turn(5.969,6.31,.01,'inox',.35)
    turn(9.72,10.33,.132,'steel')
    m.ring(10.31,y,h,.526,.059,'inox','X',25)
    for j in range(3):
        a=tau*j/3
        m.rod((10.31,y,h),(10.31,y+.52*cos(a),h+.52*sin(a)),.052,'gun')
    m.box(9.82,y-1.33,.3,.195,.21,2.02,'graphite')
    console(m,9.82,y-1.37,2.32)
    x=3.73 if not variant else 4.36
    m.group('Lathe / tool carriage %d'%variant,(x,y,2.01))
    m.box(x,y-.411,2.01,2.08,3.105,.32,'steel',.073)
    m.box(x,y-1.852,.82,1.95,.5,1.38,'gun',.102)
    m.box(x,y-1.067,2.33,1.34,1.65,.326,'ironcast',.041)
    m.box(x,y-1,2.656,.847,.792,.901,'steel',.068)
    m.box(x,y-.72,3.33,.224,.49,.094,'brass')
    m.box(x,y-1.06,3.526,.849,.84,.058,'gun')
    m.box(x,y-1.51,2.412,1.295,.617,.118,'steel')
    for i in range(5):m.box(x-.544+i*.27,y-1.62,2.521,.091,.388,.059,'inox')
    m.rod((x,y-1.03,3.71),(x+.44,y-1.482,3.876),.04,'gun',12)
    m.oval(x+.44,y-1.482,3.876,.071,.071,.071,'black')
    m.cyl(x,y-1.03,3.568,.164,.147,'inox')
    for s in SIDES:
        for q in SIDES:m.cyl(x+s*.278,y-1+q*.24,3.557,.079,.11,'iron',6)
    wheel(m,x-.233,y-2.31,1.575,.426)
    wheel(m,x+.558,y-2.287,1.19,.17)

def mill(m,x,y):
    m.group('Vertical mill %g %g'%(x,y))
    m.box(x,y,.11,4.05,4.23,.21,'concrete',.07)
    m.box(x,y,.32,3.41,3.88,.526,'iron',.145)
    m.box(x,y+1.06,.84,2.09,1.48,4.87,'tool',.127,.87)
    for s in SIDES:
        m.box(x+s*.79,y+.31,.87,.16,.182,4.73,'steel')
        m.box(x+s*.97,y+.98,1.13,.071,1,2.94,'highlight')
    m.box(x,y-.53,.849,2.47,1.91,.74,'gun',.11)
    m.box(x,y-.693,1.575,3.89,1.81,.27,'ironcast')
    for j in range(7):m.box(x,y-1.455+j*.254,1.845,3.89,.196,.11,'inox')
    m.box(x,y-.714,1.955,1.387,.86,.39,'steel',.067)
    wheel(m,x,y-1.83,1.29,.32)
    m.box(x,y+.09,4.556,2.1,3.707,1.395,'tool',.149)
    m.cyl(x,y-.723,3.61,.677,1.01,'ironcast')
    m.cyl(x,y-.723,2.86,.389,.762,'machined')
    m.cyl(x,y-.723,2.35,.144,.516,'gun')
    for j in range(5):m.box(x+.49,y-1.778,4.85+j*.134,.64,.031,.064,'iron')
    m.cyl(x,y+.552,5.95,.61,.628,'gun')
    m.cyl(x,y+.552,6.578,.637,.08,'steel')
    # Operator pendant drops from the side of the fixed head.
    m.box(x+1.294,y+.61,4.712,.701,.137,.164,'black')
    m.box(x+1.58,y+.61,3.51,.127,.13,1.275,'gun')
    console(m,x+1.58,y+.61,2.526)
    for s in SIDES:
        m.box(x+s*1.053,y+.08,4.737,.052,2.721,1.049,'iron')
        m.box(x+s*1.085,y+.08,4.765,.045,2.61,.974,'tool')
        for t in SIDES:
            for z in (4.879,5.632):
                m.rod((x+1.09*s,y+.08+t*1.16,z),(x+1.143*s,y+.08+t*1.16,z),.047,'steel',6)
    m.box(x,y-1.77,4.577,2,.08,.081,'gun')
    m.box(x-.464,y-1.778,5.08,.418,.042,.36,'gun')
    dial(m,x-.464,y-1.812,5.258,.141)
    if x<-8:
        # Rotate on the anchors so the table faces the service aisle.
        for i,(u,v,h) in enumerate(m.m.vertices):
            m.m.vertices[i]=(x-(v-y),y+(u-x),h)

def bridge(m):
    # Main longitudinal rails. Crane wheel contact is at 11.30 m.
    m.group('Machining runway')
    for s in SIDES:
        x=s*14
        for y in range(-57,-14,7):
            m.box(x,y,.11,1.23,1.16,.45,'concrete',.05)
            m.box(x,y,.56,.89,.94,.132,'steel')
            m.box(x,y,.68,.224,.66,9.35,'ironcast')
            for q in SIDES:
                m.box(x,y+.319*q,.68,.75,.097,9.35,'graphite')
                if -57<=y+q*7<=-15:
                    m.beam((x,y,7.51),(x,y+q*1.77,10.16),.18,.23,'gun')
                for t in SIDES:m.cyl(x+.366*t,y+.382*q,.692,.066,.078,'iron',6)
            m.box(x,y,9.83,.926,.99,.201,'steel')
            m.beam((x,y,8.87),(x+s*1.356,y,10.81),.139,.132,'gun')
            m.box(x+s*.7,y,10.63,1.55,.158,.155,'gun')
        m.box(x,-36,10.03,.293,43.61,1.12,'ironcast')
        for z in (10.03,11.01):m.box(x,-36,z,.98,43.66,.14,'steel')
        m.box(x,-36,11.15,.18,43.69,.15,'inox')
        for y in (-51.56,-14.45):m.box(x,y,11.15,.55,.292,.78,'red')
        deck(m,x+s*1-.534,x+s*1+.534,-57.58,-14.88,10.92,'bl' if s<0 else 'br')
        cage(m,x+s,-57.667,.11,10.92)
    y=-47
    girders(m,y,-10)
    bridge_cab(m,-10,y)
    hoist(m,.69,y,4.1)
    m.group('Load hook')
    for i in range(4):
        m.rot(.224+i*.301,y-.468,6.31,.119,.029,.203,'iron',(0,-.46,0))
    pts=[(.69,y,5.71),(.69,y,5.344),(.441,y,5.054),(.487,y,4.75),(.694,y,4.633),(.891,y,4.67),(1.027,y,4.934)]
    m.tube(pts,.102,'iron',16)
    for p in pts[1:-1]:m.oval(*p,.102,.102,.102,'gun',10)
    m.rod((.69,y,5.365),(1.027,y,4.934),.036,'steel')
    # Festoon cable hangs between sliding carriers on the front beam.
    for i in range(9):
        u=.71+i*1.45
        m.box(u,y-2.44,12.33,.21,.214,.21,'iron')
        m.tube([(u+1.45*t/10,y-2.44,12.41-1.19*sin(pi*t/10)) for t in range(11)],.046,'black',8)
    m.box(13.76,y-2.44,12.33,.21,.214,.21,'iron')
