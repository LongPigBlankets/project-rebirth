from shells import *

def workings(m):
    B=m.box;C=m.cyl;R=m.rod
    pad(m,11.8,9.8)
    f,h=shed(m,10.2,7.44,-.62,.99,4.32,rise=2.63 if m.g==1 else .62,sidebay=True,pitched=True)
    m.group('Feed intake')
    for y in [f+.47,f+2.37]:B(4.21,y,.1,.22,.19,2.94,'oak' if m.g==1 else 'gun')
    m.rot(4.78,f+1.42,2.87,1.54,2.63,.12,'gun',(0,.28,0))
    for j in range(9):m.rot(4.78,f+.24+j*.29,2.956,1.54,.026,.052,'steel',(0,.28,0))
    for y in [f+.38,f+2.46]:m.beam((4.24,y,1.92),(5.29,y,2.65),.083,.083,'oak' if m.g==1 else 'gun')
    hopper(m,4.44,f+1.4,1.03,1.1,1.37,1.02)
    feet(m,4.44,f+1.4,.11,1.04,1.33,1.92)
    m.roundpipe([(4.44,f+1.4,1.08),(4.44,f+1.4,.78),(4.97,f+1.4,.49)],.137,'steel')
    B(3.62,.03,.1,.16,4.79,3.95,'wood' if m.g==1 else 'cream')
    for i in (-1,1):B(-.62+3.67*i,-3.76,.106,.123,2.02,.009,'straw')
    if m.g==1:
        m.group('Sack hoist dormer')
        x=-.62
        for j in (-1,1):
            wall(m,x+j*1.05,-1.23,4.73,1.87,1.67,'wood',True)
            B(x+j*.94,-2.18,4.63,.152,.154,1.83,'oak')
            m.beam((x+j*1.21,-2.24,6.36),(x,-2.24,7.12),.13,.12,'pine')
            m.rot(x+j*.612,-1.17,6.76,1.52,2.28,.107,'slate',(0,j*.565,0))
            for q in range(4):
                for r in range(6):
                    m.rot(x+j*(.153+q*.312),-2.128+r*.382,7.201-q*.195,.405,.371,.055,m.vary('tile'),(0,j*.63,0))
        B(x,-2.21,6.24,2.1,.21,.16,'oak')
        B(x,-2.28,6.11,.16,2.1,.16,'wood')
        B(x,-2.257,4.64,2.26,.71,.16,'wood')
        B(x,-2.1,4.81,1.8,.045,1.36,'black')
        for a in [-1,1]:
            m.beam((x+.88*a,-2.28,5.63),(x+.396*a,-2.28,6.251),.105,.128,'oak')
            for j in range(6):B(x+a*(.071+j*.14),-2.21,6.36,.14,.145,.718-.108*j,m.vary('wood'))
        B(x,-2.39,6.57,.118,.09,.59,'oak')
        m.ring(x,-3.172,5.903,.126,.031,'brass','Y')
        R((x,-3.3,5.9),(x,-3.05,5.9),.042,'gun')
        m.rod((x,-3.18,6.12),(x,-3.18,5.58),.022,'iron')
        m.ring(x,-3.18,5.56,.08,.018,'brass','Y')
        sack(m,x,-3.2,4.77,.93)
        for j in range(2):R((x,-3.18,5.55),(x+(.048 if j else -.048),-3.2,5.45),.019,'brass')
        m.group('Chimney')
        for j in range(11):
            B(-4.58,.86,6.31+.15*j,.77 if j<10 else .91,.68 if j<10 else .84,.147,m.vary('stone'),.028)
        B(-4.58,.86,7.962,.44,.39,.02,'iron')
        m.group('Stone housing')
        X=-2.26;Y=-1.12
        C(X,Y,.103,1.22,.89,'mortar',40)
        for j in range(4):
            for i in range(18):
                a=tau*(i+j*.5)/18
                m.rot(X+1.185*cos(a),Y+1.185*sin(a),.221+j*.223,.135,.392,.205,m.vary('stone'),(0,0,a))
        m.group('Runner stone',(X,Y,1.16))
        C(X,Y,1.01,1.17,.52,'stone',48)
        for z in (1.04,1.41):C(X,Y,z,1.19,.087,'iron',48)
        C(X,Y,1.53,.131,.55,'gun')
        m.group('Grist chute')
        hopper(m,X,Y,1.96,1.95,1.45,1.27,'pine')
        for j in (-1,1):
            B(X+j*.87,Y+.55,.105,.153,.16,3.55,'oak')
            B(X+j*.91,Y,3.15,.141,1.81,.14,'old')
        B(X,Y,3.18,2.21,.145,.11,'oak')
        m.group('Power shaft')
        B(1.21,-.77,.105,2.56,1.55,.58,'stone',.04)
        for xx in (.14,1.26,2.23):
            B(xx,-.76,.68,.27,.52,.48,'gun',.03)
            C(xx,-.76,1.2,.058,.248,'brass')
        R((-1.21,-.76,1.12),(2.52,-.76,1.12),.104,'steel')
        R((1.66,-1.25,1.82),(1.66,.35,1.82),.12,'iron')
        for xx in (-.015,1.66):B(xx,-.73,.13,.17,.2,1.7,'oak')
        m.group('Belt and pulley',(1.66,-1.12,1.82))
        belt(m,-.015,-1.17,1.1,1.66,1.82,.259,.93)
        m.group('Bearing caps and brass oilers')
        for xx in [-.015,1.66]:
            z=1.1 if xx<1 else 1.82
            R((xx,-.69,z),(xx,-1.42,z),.096,'steel')
            R((xx,-1.43,z),(xx,-1.5,z),.061,'brass')
            C(xx,-.76,z+.12,.05,.126,'brass')
        m.lamp(-.719,-1.432,2.79,90)
        m.rod((-.719,-1.432,3),(-.719,-1.432,3.68),.017,'gun')
        m.group('Sacked flour')
        for i,(x,y) in enumerate([(.17,-2.12),(.76,-2.2),(1.48,-2.28),(1.18,-1.77)]):sack(m,x,y,.111,.94+i*.047)
    else:
        m.group('Grain elevator')
        # Rear gutter turns inwards at both corners.
        R((-5.69,4.735,4.239),(4.467,4.735,4.239),.088,'galv')
        for x in (-5.42,4.136):
            m.roundpipe([(x,4.735,4.239),(x,4.735,3.992),(x,4.568,3.818),(x,4.568,.29),(x,4.868,.19)],.064,'steel')
        B(-2.13,2.42,.11,1.35,1.45,8.05,'steel',.075)
        R((-2.77,2.42,8.16),(-1.49,2.42,8.16),.706,'galv',32)
        for i in range(6):
            B(-2.13,2.42,4.95+i*.64,1.42,1.53,.048,'gun')
        B(-2.14,1.84,7.036,2.44,2.44,.15,'gun')
        for i in (-1,1):
            rail(m,(-2.14+1.16*i,.66,7.16),(-2.14+1.16*i,3.0,7.16))
            m.beam((-2.14+i*.51,1.74,6.21),(-2.14+i*1.1,.81,7.04),.1,.103,'gun')
        rail(m,(-3.3,.66,7.16),(-.977,.66,7.16))
        ladder(m,-2.87,.54,4.6,8.16)
        B(-2.87,1.31,4.91,.125,1.52,.1,'steel')

        for X in (-4.14,1.44):vent(m,X,-.95,4.639,.357)
        m.group('Stainless mixer')
        X=-3.05;Y=-1.28
        feet(m,X,Y,.11,1.21,1.09,.91)
        m.oval(X,Y,1.11,.83,.83,.61,'silver',32)
        C(X,Y,1.15,.83,.52,'silver',48)
        C(X,Y,1.67,.79,.012,'gun')
        m.ring(X,Y,1.66,.824,.038,'bright')
        C(X,Y+.66,.12,.102,2.51,'steel')
        B(X,Y+.33,2.49,.19,.95,.16,'steel')
        m.group('Mixing spindle',(X,Y,1.85))
        C(X,Y,1.35,.067,1.39,'galv')
        C(X,Y,2.68,.22,.41,'steel')
        for i in range(4):C(X,Y,2.68+i*.091,.24,.035,'silver')
        m.group('Dryer')
        B(-1.52,.31,.12,1.56,1.22,2.83,'galv',.086)
        for i in range(6):B(-1.52,-.32,.68+.25*i,1.19,.08,.135,'gun')
        m.group('Pasta press')
        bench(m,.21,-.71,.11,1.37,2.36,1.21,'galv')
        B(.21,-.76,1.32,.94,1.58,.65,'steel',.11)
        R((.21,-1.19,1.66),(.21,-2.19,1.66),.312,'silver',32)
        for i in range(4):R((.21,-1.71-i*.107,1.66),(.21,-1.762-i*.107,1.66),.34,'galv',28)
        hopper(m,.21,-.59,1.93,1.125,1.04,.94)
        motor(m,.24,.57,1.287,.76,'gun')
        m.group('Drying rack and noodles')
        feet(m,.21,-2.37,.11,1.02,.82,1.09,'galv')
        for j in range(3):
            B(.21,-2.37,.37+.382*j,1.15,.91,.065,'steel')
            for i in range(15):R((-.25+i*.065,-2.71,.437+.382*j),(-.25+i*.065,-2.04,.437+.382*j),.026,'grain',7)
        for i in range(14):R((.04+i*.026,-2.2,1.64),(-.026+i*.032,-2.45,1.21),.014,'grain',6)
        m.group('Bagging line')
        m.roundpipe([(2.13,.18,4.33),(2.13,.18,2.99),(2.13,-1.15,2.47),(2.13,-1.15,1.474)],.194,'silver')
        feet(m,2.13,-1.15,.11,1.01,.98,2.29,'steel')
        hopper(m,2.13,-1.15,1.28,1.01,.975,.811)
        sack(m,2.13,-1.15,.116,1.31,'white')
        B(1.62,-2.017,.108,.078,.112,1.967,'gun')
        panel(m,1.62,-2.06,1.52)
        panel(m,-1.56,-.512,2.108,.78,.586)
        panel(m,-4.35,-2.76,1.164)
        for x in [-3.185,-.27,1.92]:
            B(x,-2.183,3.02,1.42,.158,.072,'cool')
            for a in [-.51,.51]:R((x+a,-2.183,3.08),(x+a,-2.183,4.27),.017,'gun')
        for i in range(4):R((-.165,-1.709-i*.11,1.66),(-.14,-1.709-i*.11,1.66),.033,'gun')
        for side in (-1,1):B(2.13+side*.52,-1.15,2.33,.11,1,.101,'steel')
        for x in [-3.13,.03,2.07]:B(x,-1.42,3.29,1.66,.091,.071,'cool')

def silo(m,x,y,h):
    old=m.g==1
    r=1.25 if old else 2
    shoulder=h-(1.12 if old else 1.25)
    C=m.cyl;B=m.box;R=m.rod
    label='West' if x<0 else 'East'
    m.group(label+' silo foundation')
    C(x,y,.098,r+.086,.31,'mortar',48)
    for i in range(24):
        a=tau*i/24
        m.rot(x+r*cos(a),y+r*sin(a),.26,.139,.257*r,.295,m.vary('stone' if old else 'concrete'),(0,0,a))
    m.group(label+' silo barrel')
    C(x,y,.377,r-.045 if old else r,shoulder-.377,'old' if old else 'silver',64)
    if old:
        n=40
        for i in range(n):
            a=tau*i/n
            m.rot(x+(r-.032)*cos(a),y+(r-.032)*sin(a),(shoulder+.38)/2,.064,.188,shoulder-.38,m.vary('wood' if i%3 else 'oak'),(0,0,a))
    m.group(label+' silo bands and access')
    for i in range(9 if old else 36):
        z=.43+(shoulder-.5)*i/(8 if old else 35)
        C(x,y,z,r+.019,.085 if old else .052,'iron' if old else 'gun',64)
        if old or i%5==0:
            for j in range(8 if old else 24):
                a=tau*j/(8 if old else 24)
                R((x+r*cos(a),y+r*sin(a),z+.034),(x+(r+.056)*cos(a),y+(r+.056)*sin(a),z+.034),.032,'brass' if old else 'silver',8)
    if not old:
        for i in range(12):
            a=tau*i/12
            C(x+r*cos(a),y+r*sin(a),.39,.041,shoulder-.41,'silver',8)
    # Inspection hatch and stiffening bars face the rear.
    B(x,y+r,.46,.86,.12,1.32,'iron',.04)
    B(x,y+r+.064,.535,.721,.061,1.18,'pine' if old else 'silver')
    for z in [.63,1.49]:B(x,y+r+.12,z,.82,.051,.079,'gun')
    B(x+.23,y+r+.17,.947,.049,.056,.28,'brass')
    side=-1 if x<0 else 1
    X=x+side*(r+.222)
    for a in (-.245,.245):
        C(X,y+a,.116,.041,shoulder+.08,'oak' if old else 'yellow')
        for i in range(5):
            z=.54+i*(shoulder-.64)/4
            R((X,y+a,z),(x+side*(r-.06),y+a,z),.038,'gun')
    for j in range(int(shoulder/.31)):R((X,y-.244,.398+j*.31),(X,y+.244,.398+j*.31),.034,'wood' if old else 'steel')
    if not old:
        for j in range(8):m.ring(X+side*.258,y,2.72+j*.962,.418,.027,'yellow')
        for a in [-1,0,1]:C(X+side*(.258+.418*cos(a)),y+.418*sin(a),2.72,.023,6.744,'steel')
    m.group(label+' silo cap')
    C(x,y,shoulder,r+.11,h-shoulder-.294,'slate' if old else 'silver',48,.24)
    for j in range(16):
        a=tau*j/16
        R((x+(r+.106)*cos(a),y+(r+.106)*sin(a),shoulder+.008),(x+.24*cos(a),y+.24*sin(a),h-.282),.027,'tile' if old else 'galv')
    C(x,y,shoulder-.09,r+.106,.098,'iron',48)
    C(x,y,h-.305,.252,.228,'gun')
    C(x,y,h-.087,.33,.087,'steel',32,.24)
    m.group(label+' mill connection')
    if old:
        B(x,3.483,2.05,.6,.98,.58,'wood')
        for j in range(4):B(x,3.15+.216*j,2.016,.661,.041,.65,'iron')
    else:
        start=Vector((-2.13,2.42-(m.d-10)/2,8.34))
        end=Vector((x,y-.23,h-.24))
        R(start,end,.169,'steel',24)
        for j in range(8):R(start.lerp(end,j/8),start.lerp(end,j/8+.012),.208,'silver',20)
        R(start+Vector((0,0,-.27)),end+Vector((0,0,-.27)),.065,'gun')
        for j in range(1,8):
            p=start.lerp(end,j/8)
            R(p,p-Vector((0,0,.29)),.047,'gun')
        m.roundpipe([(x,y-r+.12,1.56),(x,y-r-.26,1.56),(x,1.65,.77)],.19,'steel')

def build(m):
    workings(m)
    extra=m.d-10
    m.place(0,-extra/2)
    peak=max(v[2] for part in m.parts.values() for v in part.vertices)
    pad(m,11.8,extra,0,4.9)
    for x in ([-1.46,3.81] if m.g==1 else [-2.76,2.76]):
        silo(m,x,4.95,peak+(0 if m.g==1 else 2))
    m.views=[('rear',(-.48,1,.55),())]
