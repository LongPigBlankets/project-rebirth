from industry import *

def build(m):
    if m.g==2:return station(m)
    R=m.rod;B=m.box;C=m.cyl
    X=-.511;Z=1.016;Y=-.161
    pad(m,4.231,2.571,.357,.169,'stone',.684)
    m.group('Abutment')
    for a in [-1,1]:
        x=X+(.945 if a==1 else -1.043)
        wall(m,x+.45*a if a==1 else x+.202,-1.114,.047,1.967 if a==1 else .79,.968,'stone')
        x=2.236 if a>0 else -1.554
        m.rot(x,-1.746,.626,.4,1.614,.127,'stone',(.613,0,0))
        for i in range(7):
            h=1.011-.12*i
            B(x,-1.211-.18*i,.013,.341,.183,h,m.vary('stone'),.018)
        for i in range(77):
            x=X+a*m.rand.uniform(.56,1.215 if a<0 else 2.483)
            y=m.rand.uniform(-2.536,-1.174);scale=m.rand.uniform(.053,.203)
            h=.126+.164*(y+2.67)
            az=m.rand.random()*tau
            m.m.solid([[(x+scale*cos(az+q*tau/7)*m.rand.uniform(.65,.99)*w,y+scale*sin(az+q*tau/7)*m.rand.uniform(.71,1.14)*w,h+scale*(t+.19*sin(q*2.2))) for q in range(7)] for w,t in [(.778,-.589),(1,.11),(.53,.738)]],m.vary(m.rand.choice(['rock','stone','concrete'])))
    m.group('North inlet')
    m.roundpipe([(X,3.985,.45),(X,2.484,.45),(X,1.706,Z),(X,-1.813,Z)],.354,'iron',.557)
    for y,z in [(3.741,.45),(.658,Z),(-.946,Z)]:flange(m,X,y,z,.295 if y>2 else .352,'Y','gun')
    for a in [-1,1]:B(X+.392*a,3.661,.038,.231,.307,.327,'concrete')
    B(X,3.66,.01,1.038,.533,.141,'stone')
    m.group('Open outlet')
    m.ring(X,-1.364,Z,.374,.032,'power','Y',48)
    base=len(m.m.vertices)
    for y,r in [(-1.156,.377),(-3.217,.377),(-3.217,.325),(-1.156,.325)]:
        for i in range(56):
            m.m.vertices.append((X+r*cos(i*tau/56),y,Z+r*sin(i*tau/56)))
    for row in range(4):
        for i in range(56):
            a=base+row*56;b=base+(row+1)%4*56;j=(i+1)%56
            m.m.face((a+i,a+j,b+j,b+i),['594A40','power','iron','iron'][row])
    m.ring(X,-3.219,Z,.349,.026,'power','Y',56)
    R((X,-1.774,Z),(X,-1.817,Z),.333,'black',40)
    m.group('Gate housing')
    B(X,Y,.704,.949,.833,.932,'gun',.159)
    B(X,Y,1.519,1.084,.929,.096,'iron',.149)
    B(X,Y,1.644,1.096,.942,.087,'steel',.13)
    B(X,Y,1.732,.774,.669,.218,'gun',.085,.472)
    for i in range(12):
        t=tau*i/12
        C(X+.502*cos(t),Y+.426*sin(t),1.476,.042,.326,'iron',6)
        C(X+.502*cos(t),Y+.426*sin(t),1.713,.061,.075,'power',6)
    for a in [-1,1]:
        C(X+.232*a,Y,1.724,.064,.787,'iron')
        for z in [1.773,2.36,2.433]:C(X+.232*a,Y,z,.096,.084,'gun',8)
    B(X,Y,2.314,.606,.21,.112,'gun',.059)
    C(X,Y,1.861,.123,.218,'steel')
    m.group('Rising stem',(X,Y,2.45))
    C(X,Y,1.885,.067,1.049,'gun')
    for j in range(29):C(X,Y,1.982+j*.029,.078,.012,'brass',20)
    m.group('Gate wheel',(X,Y,2.825))
    m.ring(X,Y,2.807,.566,.049,'red','Z',48)
    C(X,Y,2.738,.133,.113,'red')
    C(X,Y,2.852,.085,.094,'gun',6)
    for i in range(8):
        a=i*tau/8
        R((X,Y,2.779),(X+.548*cos(a),Y+.548*sin(a),2.811),.033,'red')
    m.group('Walkway')
    wall(m,1.071,-1.137,.129,1.793,.841,'stone')
    wall(m,1.897,.141,.135,2.423,.833,'stone',True)
    for j in range(59):B(.962,-1.04+.041*j,1.014,1.843,.016,.041,'gun')
    for j in range(23):B(.067+.081*j,.155,1.019,.016,2.418,.039,'steel')
    for x in [.051,1.861]:
        for y in [-1.064,.161,1.358]:B(x,y,.619,.066,.068,.454,'gun')
        B(x,.161,.962,.094,2.496,.074,'gun')
    for y in [-1.066,.149,1.369]:B(.962,y,.96,1.868,.076,.095,'iron')
    rail(m,(1.853,-1.062,1.047),(1.853,-.71,1.047),.963)
    rail(m,(1.853,1.33,1.047),(.604,1.33,1.047),.963)
    B(.184,Y,1.112,.073,.09,1.083,'steel')
    B(.184,Y,2.013,.267,.218,.274,'iron',.03)
    B(.188,Y-.122,2.072,.041,.014,.123,'yellow')
    m.roundpipe([(.26,Y,2.086),(.374,Y,2.086),(.374,Y,1.028),(.374,1.846,1.028),(.374,1.846,.043)],.022,'black')
    bank_works(m)
    outflow(m,X,-3.217,Z,.325,-1.28)

def bank_works(m):
    """Stone wing walls, maintenance stair and dry access alongside the inlet."""
    B=m.box;R=m.rod
    m.group('Wing walls and rock apron')
    for side in (-1,1):
        outer=side*4.795
        start=-1.741 if side<0 else 2.412
        width=abs(outer-start)
        wall(m,(outer+start)/2,-1.104,.061,width,.952,'stone')
        wall(m,outer,-.062,.071,2.305,.762,'stone',True)
        for j in range(6):
            x=start+side*(j+.5)*width/6
            B(x,-1.103,1.002,width/6-.014,.354,.106,m.vary('rock'),.017)
        for j in range(10):
            h=1.007-.081*j
            y=-1.278-.225*j
            B(outer,y,.035,.306,.233,h,m.vary('rock'),.02)
            B(outer,y,h+.021,.366,.219,.073,'stone',.015)
        for j in range(13):
            x=start+side*(j+.5)*(width-.1)/13
            for i in range(8):
                y=-1.366-.268*i+m.rand.uniform(-.056,.056)
                r=m.rand.uniform(.126,.199)
                z=.241+.061*(7-i)+m.rand.uniform(-.041,.057)
                angle=m.rand.uniform(0,tau)
                cx=x+m.rand.uniform(-.076,.076)
                rock=[(r*cos(angle+t*tau/7)*m.rand.uniform(.64,1.06),
                       r*sin(angle+t*tau/7)*m.rand.uniform(.81,1.27)) for t in range(7)]
                m.m.solid([[(cx+dx*s,y+dy*s,z+r*(h+.11*sin(3*j))) for j,(dx,dy) in enumerate(rock)]
                           for s,h in ((.74,-.73),(1.05,.12),(.64,.754))],
                          m.vary(m.rand.choice(['stone','rock','concrete','mortar'])))
    m.group('Inlet yard and inspection steps')
    pad(m,9.547,4.776,0,1.433,'paving',.12)
    m.group('Inlet yard and inspection steps')
    for i in range(6):
        x=2.084+.338*i
        B(x,.124,.117,.334,1.603,.787-.155*i,'concrete',.012)
        B(x,.124,.89-.155*i,.338,1.616,.032,'steel')
        B(x+.148,.124,.921-.155*i,.044,1.607,.009,'yellow')
    for side in (-1,1):
        y=.124+.812*side
        rail(m,(1.863,y,1.045),(3.963,y,.124),.957)
    B(1.914,.124,.944,.128,1.597,.109,'steel')
    for y in (2.324,3.552):
        B(-.511,y,.119,1.109,.154,.109,'concrete')
        for sign in (-1,1):B(-.511+sign*.406,y,.204,.137,.149,.282,'steel')
    m.group('West service platform')
    B(-3.247,.338,.114,2.879,2.602,.341,'concrete',.034)
    for i in range(7):
        B(-3.251,-.78+i*.373,.449,2.794,.361,.052,m.vary('stone'))
    for h,y in ((.26,1.787),(.119,2.093)):
        B(-3.199,y,.113,1.578,.306,h-.054,'stone')
    for x in (-1.931,-4.573):
        rail(m,(x,-.948,.51),(x,1.527,.51),.951)
    rail(m,(-4.575,-.948,.511),(-1.93,-.948,.511),.951)
    # The channel is supported along its full length by the apron.
    m.group('Outfall saddle')
    B(-.511,-2.267,.044,1.088,.452,.612,'rock',.041)
    for a in (-1,1):B(-.511+a*.391,-2.267,.543,.178,.412,.336,'stone',.034)
    m.ring(-.511,-2.266,1.016,.384,.031,'iron','Y',48)

def station(m):
    """TL5 twin pump house, north inlet and a 12 m open pile pier."""
    from envelope import open_wall,flat_seams,roof_materials
    B=m.box;C=m.cyl;R=m.rod
    m.views=[('windows',(1,-.68,.42),()),('pump',(.19,-1,.18),())]
    pad(m,9.91,7.93,0,6,'concrete',.8)
    m.group('Shore protection')
    B(0,2.146,.004,9.955,.33,1.088,'stone')
    for i in range(360):
        x=m.rand.uniform(-4.69,4.69);y=m.rand.uniform(.65,2.184)
        r=m.rand.uniform(.093,.305)
        m.oval(x,y,.315+.392*(y-.65),r,r*.92,r*.93,m.rand.choice(['rock','stone','concrete','slate']),7)
    m.group('Pump hall')
    wall(m,0,9.136,.797,7.6,4.77,'zincpanel',trim=False)
    for s in [-1,1]:
        open_wall(m,s,s*3.77,3.449,9.155,.798,5.573,'zincpanel',[(6.21,2.689,3.72,1.571,6,2)])
        wall(m,s*3.317,3.531,.797,.947,4.138,'zincpanel',trim=False)
        B(s*2.833,3.489,.798,.167,.308,4.119,'steel')
        B(s*3.712,3.417,.797,.216,.247,4.761,'galv')
        B(s*3.76,6.303,.779,.312,5.706,.388,'concrete')
        B(s*3.134,3.293,4.208,.28,.158,.236,'lamp')
        m.lamp(s*2.001,4.507,4.51,210)
        rail(m,(s*4.766,2.47,.812),(s*4.766,9.617,.812))
        rail(m,(s*1.928,2.47,.812),(s*4.766,2.47,.812))
        for i in range(5):B(s*1.528,2.424+.189*i,.797,.862,.067,.017,'yellow')
        m.roundpipe([(s*3.873,8.764,5.684),(s*4.091,8.764,5.423),(s*4.091,8.764,1.007),(s*4.297,8.764,.864)],.084,'steel')
    wall(m,0,3.531,4.863,5.731,.702,'zincpanel',trim=False)
    for j in range(4):B(0,3.562,4.432+.106*j,5.48,.099,.103,'galv')
    panel(m,3.33,3.334,1.54,.574,.931)
    m.group('Membrane and vents')
    roof_materials(False,True)
    B(0,6.294,5.533,7.902,5.963,.153,'gun')
    flat_seams(m,0,6.294,5.685,7.894,5.95)
    for s in [-1,1]:
        B(s*3.94,6.294,5.692,.117,6.014,.179,'steel')
        B(0,6.294+s*2.962,5.692,7.875,.123,.179,'steel')
    louvre(m,1.91,7.468,5.7,1.791,1.402,.784)
    for x in [-2.88,-2.444]:
        C(x,7.93,5.703,.125,.725,'galv')
        C(x,7.93,6.415,.173,.096,'iron')
    m.group('Pump sets')
    m.roundpipe([(0,9.987,.45),(0,9.59,.45),(0,8.234,1.56),(-1.379,8.234,1.56)],.338,'gun',.318)
    R((0,8.234,1.56),(1.379,8.234,1.56),.339,'gun',32)
    for s in (-1,1):
        x=s*1.379
        B(x,6.28,.788,1.698,3.544,.271,'concrete',.059)
        for y,v,r,k in [(8.251,7.287,.343,'steel'),(7.327,5.659,.603,'green'),(5.656,4.714,.727,'blue'),(4.713,3.751,.42,'galv')]:
            R((x,y,1.777),(x,v,1.777),r,k,40)
        for i in range(24):
            t=i*tau/24
            R((x+.616*cos(t),5.85,1.777+.616*sin(t)),(x+.616*cos(t),7.151,1.777+.616*sin(t)),.034,'green')
        for y,r in [(7.17,.591),(5.684,.673),(4.831,.638),(4.266,.429)]:flange(m,x,y,1.777,r)
        m.roundpipe([(x,3.819,1.777),(x,3.404,1.777),(0,2.26,1.777)],.422,'galv',.389)
        C(x,5.038,2.327,.061,.399,'steel')
        R((x,5.038,2.734),(x,4.904,2.734),.179,'gun',24)
        R((x,4.904,2.734),(x,4.876,2.734),.148,'white',24)
        R((x,4.85,2.734),(x+.091,4.85,2.8),.014,'red')
        B(x+.52*s,5.667,1.441,.533,1.71,.956,'green',.055)
        for i in range(9):B(x+.52*s,4.783,1.51+i*.093,.47,.095,.029,'green')
    m.group('Pile pier')
    for y in (1.168,-1.766,-4.7,-7.634):
        for s in [-1,1]:
            B(s*1.136,y,.001,.899,1.04,1.064,'concrete',.052)
            B(s*1.136,y,.371,.958,1.092,.198,'rock')
        B(0,y,.859,3.618,1.114,.254,'concrete',.044)
        B(0,y,1.107,1.521,.486,.353,'steel',.04)
    for s in [-1,1]:
        for x in [1.088,1.653]:B(s*x,-2.889,.977,.098,11.455,.155,'gun')
        for j in range(116):B(s*1.377,2.783-j*.098,1.113,.702,.072,.045,'steel')
        rail(m,(s*1.652,-8.482,1.153),(s*1.652,2.797,1.153),.994)
    m.group('Outlet main')
    R((0,2.568,1.777),(0,-7.521,1.777),.698,'galv',56)
    for y in [2.178,.21,-2.757,-5.732,-8.576]:flange(m,0,y,1.777,.703,'Y','steel')
    for y in (1.168,-1.766,-4.7,-7.634):
        m.ring(0,y,1.777,.711,.048,'iron','Y',48)
    C(0,.714,2.264,.326,.348,'blue')
    C(0,.714,2.61,.127,.409,'steel')
    m.group('Gate wheel',(0,.714,3.013))
    m.ring(0,.714,3.013,.449,.042,'red','Z',40)
    for j in range(6):R((0,.714,3.013),(.45*cos(tau*j/6),.714+.45*sin(tau*j/6),3.013),.029,'red')
    m.group('Open mouth')
    for j in range(64):
        t=tau*j/64
        m.rot(.655*cos(t),-8.119,1.777+.655*sin(t),.108,1.751,.068,'galv',(0,-t,0))
    m.ring(0,-8.993,1.777,.667,.056,'steel','Y',64)
    R((0,-7.502,1.777),(0,-7.527,1.777),.622,'black',48)
    outflow(m,0,-8.993,1.777,.603,2)

def outflow(m,x,y,z,r,bank):
    # A continuous, widening lip with a broken crest in the receiving water.
    m.group('Shore water • preview')
    mesh=m.m
    for j in range(69):
        v=-m.d/2+.014+(bank+m.d/2-.017)*j/68
        for i in range(63):
            u=-4.983+9.966*i/62
            mesh.vertices.append((u,v,.109+.022*sin(7*u+13*v)+m.rand.uniform(-.024,.024)))
            if i*j:
                n=len(mesh.vertices)-1
                mesh.face((n-64,n-63,n,n-1),m.vary('285C71'))
    m.group('Discharge • operating cue',(x,y,z-.09))
    def point(t,a):
        slip=.052*sin(7*a+14*t)+.024*sin(11*a-8*t)
        width=r*(.891+.26*t*t+slip)
        return (x+width*cos(a),y+r*(.52-1.39*t)+r*.103*sin(4*a)*t,z-r*.168-(z-r*.168-.149)*t*t+r*(.749-.596*t)*sin(a))
    m.m.solid([[point(j/32,q*tau/56) for q in range(56)] for j in range(33)],'75A3B6')
    for i in range(43):
        a=m.rand.uniform(.071,pi-.076)
        m.tube([point(j/32,a+.023*sin(j*.7+i)) for j in range(m.rand.randint(7,23),m.rand.randint(26,33))],r*m.rand.uniform(.009,.032),m.rand.choice(['CFE5E8','8FB6C8','A2C9D1']),6)
    for i in range(410):
        a=m.rand.uniform(0,tau)
        size=m.rand.uniform(.024,.094)
        dist=r*m.rand.uniform(.049,2.4)
        u=x+dist*cos(a);v=y+r*(-.888+.379*sin(a)+.31*sin(a)*dist/r)
        if v-size<-.5*m.d+.06:continue
        m.oval(u,v,.177+size*m.rand.uniform(.12,1.95),size*1.58,size,size*.83,m.rand.choice(['white','B6D4DF','EBF5EA','ADCFD8']),7)
