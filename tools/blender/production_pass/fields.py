from shells import *

def fence(m,a,b,steel=False,z=.12):
    A,B=Vector(a),Vector(b);n=ceil((A-B).length/2.25)
    for i in range(n+1):
        x,y=A.lerp(B,i/n)
        m.box(x,y,z,.134,.134,1.18,'gun' if steel else m.vary('oak'))
        m.box(x,y,z+1.18,.169,.169,.045,'galv' if steel else 'pine')
    for h in [.39,.88]:
        m.beam((*a,h+z),(*b,h+z),.082,.12,'galv' if steel else 'wood')

def lean(m,x,y,w,d,h=3.1):
    for a in [-1,1]:
        Y=y+a*(d/2-.16)
        for i in range(1+ceil(w/3)):
            X=x+(w-.46)*(i/ceil(w/3)-.5)
            k='oak' if m.t<=3 else 'gun'
            m.box(X,Y,.12,.174,.174,h+.13*a,k)
            m.box(X,Y,.1,.26,.26,.26,'stone')
            m.beam((X,Y,h-.71),(X+.72*(-1 if i else 1),Y,h-.04),.109,.13,k)
        m.box(x,Y,h-.14+.13*a,w-.21,.18,.19,k)
    roof(m,x,y,h,w,d,.32,'steel')

def boom(m):
    B=m.box;C=m.cyl;R=m.rod
    if m.g==3:
        m.group('Precision rails')
        for x in [-8.34,8.34]:
            B(x,-.65,.132,.336,16.5,.167,'gun')
            B(x,-.65,.3,.193,16.5,.084,'silver')
            for y in [-8.69,7.37]:C(x,y,.25,.065,2.35,'steel');C(x,y,2.6,.103,.25,'teal')
        m.group('Moving irrigator',(0,-2.02,.38))
        for x in [-8.34,8.34]:
            B(x,-2.02,.38,.41,1.76,.24,'iron')
            B(x,-2.02,.54,.271,.371,2.8,'yellow')
            for a in [-1,1]:m.beam((x,-2+a*.72,.6),(x,-2,2.23),.11,.11,'steel')
        for h in [2.86,3.39]:
            for y in [-2.26,-1.81]:B(0,y,h,16.82,.092,.091,'galv')
        for i in range(28):
            x=-8.33+.595*i
            for y in [-2.26,-1.81]:m.beam((x,y,2.92+.5*(i%2)),(x+.595,y,3.42-.5*(i%2)),.062,.061,'gun')
            B(x,-2.04,2.87,.059,.47,.06,'steel')
            C(x,-2.04,2.62,.047,.27,'iron');C(x,-2.04,2.51,.084,.127,'blue',8,.033)
        R((-8.34,-2.04,2.91),(8.34,-2.04,2.91),.073,'blue')
        B(0,-2.06,2.98,1.08,.81,.67,'white',.07)
        B(0,-2.49,3.17,.678,.05,.127,'teal')

def leaf(m,x,y,z,a,length,width,height,k):
    # Folded leaf, broad at midrib and curving back towards the soil.
    c,s=cos(a),sin(a)
    rings=[]
    for u,w,h in [(0,.09,0),(.37,.73,.62),(.76,1,1),(1,.18,.85)]:
        rings.append([(x+c*length*u-s*width*v*w,y+s*length*u+c*width*v*w,z+h*height+t*width*w)
                      for v,t in [(0,-.13),(1,.23),(0,.03),(-1,.23)]])
    m.m.solid(rings,k)

def crop(m,x,y,w,d,kind):
    wet=kind=='Paddy'
    bins=kind=='Wheat'
    U=m.rand.uniform
    m.group('Furrows')
    B=m.box
    n=round(w/(.54 if wet else .38 if bins else .68))
    step=w/n
    if wet:
        B(x,y,.168,w,d,.137,m.vary('637F72'))
        for j in range(95):
            m.oval(x+U(.37-w/2,w/2-.37),y+U(.32-d/2,d/2-.32),.301,U(.12,.36),U(.09,.29),.008,m.vary('798F77'),9)
        for q in range(170):
            B(x+U(.29-w/2,w/2-.29),y+U(.08-d/2,d/2-.08),.305,U(.08,.41),.019,.004,'A2B2A3')
    for i in range(n):
        xx=x-w/2+step*(i+.5)
        if not wet:
            m.group('Furrows')
            B(xx,y,.184,step*.93,d,.151,m.vary('soil'),.032,.72)
        m.group('Plants • '+kind)
        rows=round(d/(.465 if wet else .39 if bins else .63))
        for j in range(rows):
            X=xx+U(-.045,.045);Y=y+d*((j+.5)/rows-.5)+U(-.049,.049)
            if wet or bins:
                for q in range(7):
                    a=2.4*q+U(-.22,.22)
                    dx=U(.09,.202)*cos(a);dy=U(.08,.21)*sin(a)
                    h=U(.91,1.48) if bins else U(.66,1.03)
                    if wet:
                        leaf(m,X,Y,.289,a,.24,.047,h-.285,m.vary('crop' if q%2 else '93A741'))
                    else:
                        m.rod((X+dx*.76,Y+dy*.78,.3),(X+dx,Y+dy,h),.023,m.vary('B89A44'),5,.014)
                        m.rod((X+dx,Y+dy,h-.09),(X+dx+.058,Y+dy,h+.175),.049,m.vary('E7B64B'),6,.028)
            else:
                for q in range(11):
                    a=2.4*q+U(-.35,.35)
                    k=m.rand.choice(['507730','719944','8C9A3F']) if kind=='Beans' else m.rand.choice(['456A2C','648636','674C31'])
                    leaf(m,X,Y,.327,a,U(.28,.39)*(1-q*.075),.133,U(.14,.25)+.033*q,m.vary(k))
                if kind=='Oilseed':
                    h=U(.84,1.25)
                    m.cyl(X,Y,.421,.027,h-.421,'leaf',6)
                    for q in range(4):
                        a=2.4*q
                        pt=(X+.105*cos(a),Y+.105*sin(a),h+U(-.16,.04))
                        m.rod((X,Y,h-.19),pt,.014,'crop',5)
                        m.oval(*pt,.064,.061,.079,m.vary('EFC53C'),6)

def trellis(m,x,y,d):
    m.group('Trellis • hop bines')
    for u in [-1,0,1]:
        X=x+u
        for Y in [y-d/2,y,y+d/2]:
            m.cyl(X,Y,.21,.079,3.14,'oak')
            m.box(X,Y,3.168,.41,.119,.086,'wood')
        for t in (-.11,.11):
            m.rod((X+t,y-d/2,3.22),(X+t,y+d/2,3.22),.02,'iron')
        for j in range(14):
            Y=y+d*((j+.5)/14-.5)
            m.rod((X,Y,.24),(X+.11,Y,3.22),.023,'cloth')
            for i in range(m.rand.randint(11,17)):
                a=2.39*i;z=.31+.169*i
                leaf(m,X,Y,z,a,.317,.154,.16,m.vary('crop' if i%2 else 'leaf'))
                if i%3==1:m.oval(X+.16*cos(a),Y+.16*sin(a),z+.039,.079,.073,.125,'A1AE45',7)

def cultivation(m,s,y):
    m.group('Cultivation block')
    m.box(0,y,.137,s,s,.084,'earth')
    m.group('Plot edges')
    for a in [-1,1]:
        m.box(a*(s/2+.07),y,.125,.14,s+.22,.235,'old')
        m.box(0,y+a*(s/2+.07),.125,s,.14,.235,'old')
    if m.g==2:
        for i in range(3):
            x=-4.5+i*3
            crop(m,x,y,2.83,s,'Paddy')
            m.group('Bunds')
            m.box(x+1.5,y,.21,.209,s,.206,'soil',.06,.59)
        trellis(m,4.56,y,s-.38)
    elif m.g==1:
        for x,k in [(-2,'Beans'),(2,'Oilseed')]:crop(m,x,y-2,3.86,3.85,k)
        crop(m,0,y+2,7.9,3.83,'Wheat')
    else:
        for x,k in [(-5.36,'Beans'),(0,'Oilseed'),(5.36,'Wheat')]:
            crop(m,x,y,5.077,15.85,k)
        m.group('Flushing manifold')
        for Y in [-8.8,7.52]:
            m.rod((-8.1,Y,.433),(8.1,Y,.433),.081,'steel')
            for x in [-7.98,-2.68,2.68,7.98]:
                m.rod((x,Y,.43),(x,Y,.67),.072,'blue')
                m.ring(x,Y,.69,.139,.024,'red')
                m.rod((x,-8.8,.433),(x,7.52,.433),.047,'gun')
            for j in range(14):m.box(-7.81+j*1.2,Y,.122,.108,.19,.314,'iron')
        for x in [-6.715,-4.047,-1.32,1.32,4.047,6.715]:
            m.rod((x,-8.8,.426),(x,7.52,.426),.042,'blue')
            for i in range(26):m.cyl(x,-8.451+i*.62,.426,.063,.078,'steel',8)
        boom(m)
        m.group('Irrigation mist • preview')
        for j in range(14):
            x=-7.74+j*1.19
            for q in range(38):
                a=2.4*q;h=m.rand.uniform(.056,.99)
                p=(x+.426*cos(a)*h,-2.04+.375*sin(a)*h,2.55-h*1.716)
                m.rod(p,(p[0]+.028*cos(a),p[1]+.028*sin(a),p[2]-.105),.022,'B7D7DD',4,.006)

def stores(m):
    B=m.box;C=m.cyl;g=m.g
    x=[0,-7.71,-8.55,-9.97][g];w=[0,7.24,5.57,3.45][g]
    y=[0,6.68,7.48,7.17][g];d=[0,5.57,4.26,4.54][g]
    pad(m,w,d,x,y,'stone',.153)
    f,_=shed(m,w,d,x,y,3.39,doors=g==1,front=.53 if g==1 else .66,top=g==3)
    if g<3:
        # The front gable sits perpendicular to the store ridge.
        rise=2.16 if g==1 else 1.02
        m.parts.pop('Roof trusses')
        m.parts.pop('Back and gables')
        m.group('Gable and framing')
        finish='wood' if g==1 else 'brick'
        frame='oak' if g==1 else 'gun'
        wall(m,x,y+d/2-.27,.141,w-.54,3.26,finish)
        for a in [-1,1]:
            X=x+a*(w/2-.32)
            wall(m,X,y,.14,d-.56,3.255,finish,True)
            B(X,y,3.244,.216,d-.42,.168,frame)
            for Y in (f,y,y+d/2-.27):
                B(X,Y,.14,.21,.213,3.27,frame)
                m.beam((X,Y,3.331),(x,Y,3.342+rise),.178,.177,frame)
            for j in range(3):
                B(X,y,1.017+j*1.072,.218,d-.43,.078,frame)
        for Y in (f,y+d/2-.27):
            B(x,Y,3.271,w-.25,.234,.193,frame)
            for j in range(36):
                X=(w-.42)*((j+.5)/36-.5)
                B(x+X,Y,3.39,(w-.42)/36-.005,.176,rise*(1-abs(X)*2/w),m.vary(finish))
            B(x,Y,3.392,.192,.265,rise,frame)
        if g==1:
            window(m,x,f-.118,3.61,1.43,1.096,k='oak',panes=3)
        else:
            window(m,x,f-.118,3.462,1.16,.476,k='gun',panes=4,rows=1)
            for a in [-1,1]:
                for i in range(4):B(x+a*1.984,f-.171,.629+.502*i,.128,.08,.063,'galv')
        roof(m,0,0,3.39,d,w,rise,'slate' if g==1 else 'steel',True,g==1)
        tile=m.parts['Roof • ribs and weather edges']
        tile.vertices=[(x-v,y+u,z) for u,v,z in tile.vertices]
        for a in [-1,1]:
            X=x+a*w/2
            m.roundpipe([(X,y+d/2-.14,.21),(X,y+d/2-.14,3.287),(X,y-d/2,3.287)],.071,'steel')
    m.group('Headhouse')
    if g==1:
        for X in [x-1.12,x+1.12]:
            for h in [.51,1.13,1.75]:
                B(X,y-.48,h,.79,2.69,.11,'wood')
                for i in range(18):m.oval(X+.21*(-1)**i,y-1.73+.141*i,h+.165,.112,.089,.104,'cloth',7)
            feet(m,X,y-.48,.15,.62,2.54,1.89,'old')
        lean(m,-9.533,1.41,3.98,2.89,2.54)
        bench(m,-9.533,1.21,.142,3.12,1.77,.76)
        for i in range(6):
            for j in range(3):
                X,Y=-10.803+.49*i,.62+.54*j
                C(X,Y,.91,.148,.22,'clay',12,.186)
                for a in range(6):leaf(m,X,Y,1.12,2.4*a,.225,.096,.14+.026*a,m.vary('crop'))
    else:
        motor(m,x,f+.91,.166,1.5 if g==2 else 1,'blue')
        panel(m,x+.712,f+.45,1.47,.76,.94)
        B(x+.712,f+.78,.13,.148,.148,2.23,'iron')
        m.lamp(x,f-.24,2.978,72)
        if g==3:
            B(x,f-.111,.159,2.48,.206,2.487,'cream')
            B(x-.473,f-.24,.159,1.141,.113,2.219,'gun')
            B(x-.473,f-.31,.181,1.006,.062,2.144,'steel')
            B(x-.091,f-.378,1.01,.077,.079,.291,'silver')
            panel(m,x+.623,f-.3,1.25,.819,.957)
            B(x+.63,f-.419,1.83,.489,.048,.185,'teal')
            B(x,y,3.57,1.57,1.71,.3,'steel')
            vent(m,x,y,3.82,.521)
            B(x,f-.29,2.83,1.73,.116,.11,'teal')
        else:
            for X,end in [(-5.55,2),(2,10),(10,None)]:
                C(X,6.31,.13,.128,5.53,'oak')
                B(X,6.31,5.22,.148,1.07,.119,'wood')
                for a in [-.44,.44]:
                    C(X,6.31+a,5.29,.079,.295,'glass')
                    if end:m.tube([(X+(end-X)*j/24,6.31+a,5.49-.66*sin(j*pi/24)) for j in range(25)],.033,'black')
    m.group('Covered supplies')
    start=x+w/2+.28;length=11.29-start
    depth=[0,4.24,2.99,2.13][g];Y=9.65-depth/2
    lean(m,start+length/2,Y,length,depth,3.03)
    n=round(length/2.81)
    for i in range(n):
        X=start+length*(i+.5)/n
        if i%3==0:
            for q in range(3):
                for j in range(2):sack(m,X+(q-1)*.69,Y,.14+j*.933,1.12)
        elif g==2:
            for dx in [-.56,.56]:barrel(m,X+dx,Y,.14,.518,1.53,'blue' if i==1 else 'cream')
        elif g==3:
            for dx in [-.598,.598]:
                B(X+dx,Y,.242,1.09,1.17,1.39,'cream',.13)
                B(X+dx,Y,.129,1.151,1.21,.15,'gun')
                C(X+dx,Y,1.62,.17,.077,'black')
                for j in range(6):
                    B(X+dx-.524+j*.21,Y-.589,.21,.033,.036,1.442,'iron')
                    B(X+dx,Y-.589,.236+j*.27,1.096,.047,.033,'iron')
                valve(m,X+dx,Y-.625,.433,.105,'blue')
        else:
            for dx in [-.58,.58]:
                for j in range(2):crate(m,X+dx,Y,.14+.81*j,1.112,1.212,.81)

def waterworks(m):
    g=m.g;B=m.box;C=m.cyl;R=m.rod
    x=-10.07;Y=-4.76
    m.group('Water tower')
    tank(m,x,Y,2.72,1.19,1.91,'steel',.49,2.6)
    for a in [-1,1]:
        for b in [-1,1]:
            X=x+a*.724
            B(X,Y+b*.724,.134,.261,.261,2.64,'oak' if g<3 else 'iron')
            m.beam((X,Y+b*.724,.23),(x-a*.724,Y+b*.724,2.71),.099,.11,'wood' if g<3 else 'steel')
            m.beam((X,Y+b*.724,.23),(X,Y-b*.724,2.71),.085,.093,'wood' if g<3 else 'steel')
    ladder(m,x-.1,Y-1.268,.144,4.71,'steel')
    supply=[(x,Y,4.24),(x,Y+1.56,4.24),(x,Y+1.56,.51)]
    if g==3:
        supply.extend([(-11.26,Y+1.56,.51),(-11.26,7.52,.51),(-8,7.52,.432)])
    elif g==2:
        supply.extend([(x,5.32,.51),(6.34,5.32,.51),(6.34,5.32,.147)])
    else:
        supply.extend([(x,-1.47,.51),(-7,-1.47,.51),(-7,-4.46,.51)])
    m.roundpipe(supply,.118,'steel')
    R((-11.94,Y,.45),(x,Y,.45),.123,'gun')
    R((x,Y,.45),(x,Y,2.76),.141,'steel')
    R((x,Y+1.56,1.33),(x,Y+1.34,1.33),.067,'brass')
    m.group('Water gate',(x,Y+1.34,1.33))
    valve(m,x,Y+1.34,1.33,.26)
    m.group('Irrigation')
    if g==1:
        pad(m,2.4,1.81,-7.1,-4.42,'stone',.212)
        C(-7,-4.46,.21,.218,1.68,'gun')
        for h in [.24,1.42,1.79]:C(-7,-4.46,h,.251,.095,'brass')
        m.roundpipe([(-7,-4.46,1.53),(-7.78,-4.46,1.53),(-7.78,-4.46,1.226)],.093,'gun')
        m.beam((-7,-4.46,1.89),(-5.99,-4.46,1.418),.083,.112,'iron')
        barrel(m,-7.78,-4.46,.22,.38,.74)
        m.group('Cart')
        for a in [-1,1]:
            wheel(m,-5.36,-8.31+a*.831,.816,.676,'oak')
            for j in range(4):
                B(-5.33,-8.31+a*.719,.91+j*.162,2.41,.104,.146,m.vary('wood'))
                B(-5.33+a*1.153,-8.31,.91+j*.162,.118,1.401,.146,m.vary('wood'))
            B(-3.45,-8.31+a*.59,.81,1.99,.093,.125,'oak')
            B(-4.49,-8.31+a*.59,.14,.101,.101,.77,'oak')
        B(-5.33,-8.31,.827,2.4,1.44,.102,'pine')
        for i in range(68):m.oval(m.rand.uniform(-6.29,-4.45),m.rand.uniform(-8.85,-7.74),1.468,.196,.17,m.rand.uniform(.113,.28),m.vary('earth'),7)
    if g==2:
        for X in [-4.5,-1.5,1.5,4.5]:
            C(X,5.32,.46,.108,.751);valve(m,X,5.32,1.21,.245,'blue','Z')
            B(X,5.32,.135,.48,.51,.26,'stone')
            m.roundpipe([(X,5.32,.541),(X,4.74,.541),(X,4.74,.37)],.11)
        B(-7.43,-4.59,.14,1.21,5.781,.167,'water')
        for a in [-1,1]:
            B(-7.43+a*.628,-4.59,.134,.164,5.91,.47,'concrete')
            B(-7.43,-4.59+a*2.87,.134,1.31,.131,.47,'concrete')
            B(-7.43+a*.56,-6.76,.42,.144,.17,1.416,'steel')
        B(-7.43,-6.76,1.725,1.318,.17,.125,'steel')
        B(-7.43,-6.76,.46,1.124,.12,.68,'gun')
        C(-7.43,-6.76,.88,.074,1.24,'brass');valve(m,-7.43,-6.76,2.119,.375,'red','Z')
        m.roundpipe([(x,-2.19,.51),(-7.47,-2.19,.51),(-7.47,-2.19,.32)],.12)
        R((-7.43,-6.18,.304),(-5.78,-6.18,.304),.147,'steel')
    if g==3:
        for j in range(3):
            X=-10.983+j*.886
            crate(m,X,-8.12,.15,.858,1.42,1.31)
            for i in range(6):
                B(X,-8.874,.211+i*.207,.831,.062,.17,'yellow')
                B(X,-8.112,.221+i*.233,.829,1.405,.101,'straw')
            for a in [-1,1]:B(X+a*.283,-8.12,.132,.064,1.611,1.414,'gun')

def build(m):
    B=m.box;C=m.cyl;R=m.rod;U=m.rand.uniform
    g=m.g;s=m.f['beds'][g-1];y=[0,-.8,-1,-.65][g]
    front=[0,-7.03,-7.93,-9.27][g]
    B(0,0,0,23.68,19.74,.134,'93734F',.128)
    m.group('Meadow and boundary')
    for a in (-1,1):
        fence(m,(a*2,front),(a*11.51,front))
        fence(m,(a*11.51,front),(a*11.51,9.63))
        fence(m,(a*2,front-.036),(a*.08,front-.036))
        m.beam((a*2,front-.07,.38),(a*.05,front-.07,1.184),.083,.103,'old')
        for z in [.45,.94]:
            B(a*1.79,front-.083,z,.483,.065,.092,'iron')
            for i in range(3):R((a*(1.624+.147*i),front-.09,z+.051),(a*(1.624+.147*i),front-.133,z+.051),.022,'brass')
    pad(m,4.52,front+9.78,0,(front-9.78)/2,'paving',.167)
    for a in [-1,1]:
        B(a*2.17,(front-9.78)/2,.166,.088,front+9.78,.013,'straw')
        B(a*1.85,-9.692,.166,.714,.086,.013,'straw')
    m.group('Fallow • soil and grass')
    for i in range(2450):
        x=U(-11.53,11.53);Y=U(-9.68,9.5)
        if abs(x)<s/2+.18 and abs(Y-y)<s/2+.18 or Y>4.2 or (abs(x)<2.4 and Y<front):continue
        m.rot(x,Y,.133,U(.08,.36),U(.058,.211),.022,m.vary(m.rand.choice(['soil','93734F','927552','927552','stone'])),(0,0,Y*x))
        if abs(x)>11 or abs(Y-front)<.57 or abs(x)>s/2+.56 and i%6==0:
            for q in range(6):
                dx=U(-.158,.158);dy=U(-.12,.12)
                R((x+dx,Y+dy,.124),(x+dx*1.66,Y+dy*1.52,U(.22,.46)),.039,m.vary('grass' if q%2 else 'crop'),4,.002)
    if g<3:
        m.group('Worn tracks and fallow margins')
        for side in [-1,1]:
            for j in range(140):
                Y=U(front+.42,4.85)
                X=side*(s*.5+.741+.148*sin(Y)) + U(-.33,.33)
                m.oval(X,Y,.132,U(.131,.331),U(.242,.58),U(.009,.023),m.vary('AD8B62'),8)
            for j in range(24):
                X=side*U(s/2+1.43,10.82);Y=U(front+.28,4.53)
                for i in range(22):
                    xx=X+U(-.482,.482);yy=Y+U(-.38,.38)
                    R((xx,yy,.124),(xx+U(-.139,.136),yy+.053,U(.209,.422)),.048,m.vary('78803F'),5,.004)
    cultivation(m,s,y)
    stores(m)
    waterworks(m)
    m.group('Harvest storage')
    for Y in [front+1.61,front+4.32,front+7.03]:
        tank(m,10.085,Y,.734,1.118,2.52,'galv',.668,.592)
        for j in range(9):C(10.085,Y,.91+.266*j,1.135,.04,'steel',40)
        for j in range(7):
            a=tau*j/7
            C(10.085+1.121*cos(a),Y+1.121*sin(a),.695,.034,2.574,'gun',8)
        C(10.085,Y,.229,.226,.51,'gun',18,.781)
        R((10.085,Y,.35),(9,Y,.268),.11,'steel')
    m.views=[('plan',(0,-.001,1),('Irrigation mist',))]
