"""Waterfront heavy works. Model the launch along -Y, then turn it east."""
from works import *
from envelope import open_wall, flat_seams

SIDES=(-1,1)
# Overall length 180 m, beam 30 m. Positive station values lie aft.
STATIONS=[(-105,.12),(-103,3.78),(-99,7.42),(-93,10.93),(-85,13.58),
          (-77,14.84),(-69,15),(47,15),(60,14.97),(69,14.22),(75,12.61)]

def line(z,w=1,off=0):
    return [(a*b*w,y+off*(max(0,(-77-y)/28)-.53*max(0,(y-50)/25)),z+.137*max(0,-82-y))
            for a in (1,-1) for y,b in (STATIONS if a>0 else STATIONS[::-1])]

def ship(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Red oxide and keel')
    m.m.solid([line(3,.58,11),line(5,.831,8),line(8.5,.953,3.2)],'963F30','old')
    m.group('Hull plating')
    m.m.solid([line(8.5,.953,3.2),line(12,.991,.93),line(15)],'233744','gun')
    # Bow watch, anchor windlass, foremast and a raised breakwater.
    m.group('Foredeck and sheer')
    for z,w,off,k in [(8.54,.955,3.18,'power'),(8.98,.962,2.89,'red'),(14.81,1,.02,'steel')]:
        pts=line(z,w,off)
        m.tube(pts+[pts[0]],.096,k,10)
    for z in (15.51,16.04):
        pts=line(z,.994)
        m.tube(pts+[pts[0]],.052,'steel',8)
    for p,q in zip(line(15,.994),line(15,.994)[1:]+line(15,.994)[:1]):
        for i in range(ceil((Vector(p)-Vector(q)).length/2.15)):
            x,y,z=Vector(p).lerp(Vector(q),i/ceil((Vector(p)-Vector(q)).length/2.15))
            C(x,y,z,.051,1.04,'steel',8)
    for a in SIDES:
        for j in range(30):
            y=-68+j*4.16
            m.beam((a*14.31,y,8.59),(a*15,y,14.85),.063,.077,'gun')
            if j%2==0:
                R((a*14.81,y,13.92),(a*15,y,13.92),.291,'black',18)
                m.ring(a*15,y,13.92,.288,.053,'steel','X',16)
        for j in range(12):
            u=14.338+.045*j
            B(a*u,-55,8.79+j*.435,.056,.711 if j%2 else 1.14,.12,'cream')
        m.beam((0,-85.46,15.83),(a*12.5,-82.49,15.83),.29,1.69,'steel')
        for j in range(4):
            x=a*(2+j*2.9)
            m.beam((x,-82.44+.23*abs(x),15),(x,-85.11+.23*abs(x),16.54),.14,.184,'iron')
        B(a*3.82,-89,16.08,4.34,2.26,.49,'iron',.1)
        for i in range(15):
            x=2.37+.19*i
            R((a*x,-89,17.24),(a*(x+.189),-89,17.24),1.12 if i in (0,7,14) else .778,'power' if i in (0,7,14) else 'steel',18)
        for j in range(13):
            m.ring(a*3.82,-89.89-.51*j,17.03+.034*j,.298,.061,'iron','X' if j%2 else 'Z',12)
        C(a*3.82,-96.41,16.83,.72,.653,'iron')
        for y in (-90,-87,70,72):
            C(a*9,y,15+.137*max(0,-82-y),.429,.806,'iron')
            C(a*9,y,15.8+.137*max(0,-82-y),.58,.134,'steel')
        for y in (-84,-82,65,68):B(a*10,y,15.29,2.48,1.42,.89,'galv',.12)
        for y in (-93,-92.2):
            R((10.22*a,y,14.38),(11.22*a,y,14.38),.53,'black')
    C(0,-100,17.3,.311,7.6,'bright',20,.17)
    B(0,-100,22.24,5.51,.2,.207,'silver')
    for a in SIDES:R((a*4.5,-95.3,16.83),(0,-100,23.54),.042,'iron')
    C(0,-100,24.9,.151,.29,'lamp')

def portlights(m,side,axis,start,end,centres,width,z,h):
    # Welded returns suit the steel deckhouse. Test the same 60 mm recess as the hall.
    def piece(u,d,l,b,t,k):
        if side:m.box(axis+side*d,u,z+b,.009 if k=='clear' else .153,l,t,k)
        else:m.box(u,axis-d,z+b,l,.009 if k=='clear' else .153,t,k)
    cursor=start
    for u in centres:
        left,right=u-width/2,u+width/2
        if left>cursor:piece((cursor+left)/2,0,left-cursor,0,h,'white')
        piece(u,-.76,width,0,h,'navy')
        m.window_bays.append((axis,side,u,z,width,h,1,1))
        m.group('Window glass')
        piece(u,-.06,width,0,h,'clear')
        m.group('Aft command centre')
        for b in (0,h-.067):piece(u,.008,width,b,.067,'steel')
        cursor=right
    if end>cursor:piece((cursor+end)/2,0,end-cursor,0,h,'white')

def command(m):
    B=m.box;R=m.rod;C=m.cyl
    m.group('Aft command centre')
    # Stepped accommodation decks underneath the navigation bridge.
    for floor in range(5):
        z=15+3.08*floor
        w=(21,20,18,16,16)[floor]
        B(0,54,z,w,14,1.24,'white',.11)
        B(0,54,z+2.24,w,14,.65,'white',.11)
        B(0,60.92,z+1.24,w,.159,1,'white')
        B(0,54,z+2.889,w+1.82,15.75,.198,'galv',.117)
        portlights(m,0,47.076,-w/2,w/2,[(j-4.5)*(w-2.2)/10 for j in range(10)],1.11,z+1.24,1)
        for a in SIDES:
            portlights(m,a,a*(w/2-.076),47.15,60.87,[49.68+2.11*j for j in range(5)],1,z+1.24,1)
            B(a*w/2,59.89,z,.198,1.15,2.27,'steel')
            B(a*w/2,59.89,z+1.125,.236,.87,.712,'navy')
            rail(m,(a*(w/2+.823),46.21,z+3.084),(a*(w/2+.823),61.78,z+3.084),1,'bright')
            ladder(m,a*(w/2-.89),46.63,z+.011,z+3.18,'steel')
        rail(m,(-w/2-.8,46.2,z+3.084),(w/2+.8,46.2,z+3.084),1,'bright')
    B(0,53,30.38,28.6,11.77,1.23,'white',.36)
    B(0,53,31.61,26.6,9.3,1.75,'navy',.18)
    portlights(m,0,47.32,-14.1,14.1,[(j-8.5)*1.54 for j in range(18)],1.44,31.61,1.74)
    for a in SIDES:portlights(m,a,14.09*a,47.34,58.73,[48.82+1.64*j for j in range(6)],1.53,31.61,1.74)
    B(0,53,33.35,29.78,12.7,.44,'white',.31)
    B(0,53,33.79,29.79,12.7,.196,'power',.31)
    for j in range(19):
        x=(j-9)*1.54
        m.beam((x,47.19,31.55),(x*1.031,46.944,33.38),.155,.17,'cream')
    for a in SIDES:
        for j in range(7):m.beam((14.207*a,48+j*1.64,31.61),(14.71*a,48+j*1.64,33.38),.166,.194,'white')
        m.beam((8*a,51,25.97),(13.78*a,51,30.61),.65,.67,'bright')
        C(a*9.71,53.39,33.94,.64,1.43,'steel')
        m.oval(a*9.71,53.39,35.39,1.14,1.14,1.23,'white')
        C(a*13.61,48,33.94,.103,1.09,'iron')
        C(a*13.61,48,35.03,.221,.39,'teal' if a==1 else 'red')
        R((6.58*a,54,33.98),(0,53,40.34),.061,'gun')
        # Enclosed orange lifeboats on the lower davits.
        for y in (52,58):
            m.beam((a*9.74,y,18.13),(a*13.81,y,23.75),.38,.36,'cream')
            R((a*13.61,y,23.59),(a*12.8,y,20.11),.086,'iron')
        m.oval(a*12.85,55,20.16,1.49,4.82,1.14,'DF631C')
        m.oval(a*12.85,55,20.87,1.06,3.22,.87,'D87526')
        for j in (-1,0,1):
            R((13.22*a,55+j*1.22,21.16),(13.858*a,55+j*1.22,21.16),.269,'glass',12)
        for j in (-1,1):
            m.tube([(a*(12.85+1.365*cos(i*tau/20)),55+2.12*j,20.15+1.112*sin(i*tau/20)) for i in range(21)],.068,'silver')
    for i in range(3):
        C(0,53,33.9+i*3.48,.432-i*.112,3.49,'bright')
        B(0,53,36.55+i*3.48,11.44-3*i,.31,.24,'silver')
        for a in SIDES:C((5.44-1.5*i)*a,53,36.79+i*3.48,.085,.82,'iron')
    C(0,53,44.29,.16,.52,'red')
    for a in SIDES:
        louvre(m,4.9*a,56.4,33.98,2.56,2.18,1.26)
        C(11.52*a,57.12,33.98,.094,3.06,'gun')
        C(11.52*a,57.12,37.03,.102,.31,'silver')
        rail(m,(a*14.47,47.12,34),(a*14.47,58.78,34),1,'steel')
        B(a*6.43,49.66,33.99,3.86,1.81,.19,'galv',.09)
        B(a*6.43,49.66,34.18,3.35,1.52,.082,'glass')
    m.group('Funnel and engine casing')
    B(0,65.35,15,11.79,7.98,5.4,'galv',.6)
    for z,h,k in [(20.4,6.82,'navy'),(27.22,3.16,'red'),(30.38,1.67,'black')]:
        B(0,65,z,7.84,6.23,h,k,.91)
    for a in SIDES:
        C(a*1.72,65,32.04,1.21,.92,'gun')
        C(a*1.72,65,32.95,1.04,.041,'black')
        for j in range(8):B(a*3.95,65,22.8+j*.39,.23,3.53,.17,'steel')
        louvre(m,a*7.7,66,15,2.22,5.41,2.29)

def container(m,x,y,z,k,side,front,top):
    B=m.box
    B(x,y,z,2.438,12.19,2.584,k,.055)
    if side:
        for j in range(28):B(x+1.225*side,y-5.69+.419*j,z+.137,.085,.152,2.293,k)
        for h in (.05,2.43):B(x+1.227*side,y,z+h,.113,12.18,.132,k)
    if front:
        for j in (-1,1):
            B(x+j*.574,y-6.105,z+.11,1.096,.043,2.35,k)
            for u in (.253,.884):B(x+j*u,y-6.166,z+.18,.052,.087,2.21,'galv')
        B(x,y-6.13,z+.1,.047,.061,2.33,'gun')
    if top:
        for j in range(19):B(x,y-5.63+j*.621,z+2.578,2.15,.128,.06,k)

def cargo(m):
    B=m.box
    colors=['984331','36556A','A74632','748685','4B767A','BCA575','2D506A','6F3731','C8C7B9']
    for i in range(9):
        y=-72.3+13.18*i
        m.group('Cargo bay '+str(i+1))
        B(0,y,15,26.42,12.94,.42,'steel')
        # One bay is being fitted beneath the crane.
        if i==4:
            B(0,y,15.42,25.82,12.78,.12,'iron')
            for j in range(11):B((j-5)*2.53,y,15.54,.186,12.84,1.18,'power')
            for a in SIDES:B(0,y+6.38*a,15.42,26.2,.227,1.48,'power')
            continue
        stack=[(2,3,3,2,0,2,3,3,2)[i]+m.rand.choice([-1,0,0,0,1]) for _ in range(10)]
        for j,n in enumerate(stack):
            for t in range(n):
                side=1 if j==9 or stack[j+1]<=t else -1 if j==0 or stack[j-1]<=t else 0
                container(m,(j-4.5)*2.55,y,15.42+2.611*t,m.rand.choice(colors),side,True,t==n-1)

def ways(m):
    B=m.box;C=m.cyl;R=m.rod
    for a in SIDES:pad(m,22.8,229.8,a*28.5,4.9,'concrete',2.6)
    pad(m,34.2,41.34,0,99.13,'paving',2.6)
    m.group('Inclined ways')
    m.rot(0,-20.7,1.15,34.2,198.42,.31,'mortar',(.009,0,0))
    for a in SIDES:
        for w,z,c in ((1.13,1.34,'iron'),(.54,1.47,'power'),(.28,1.58,'steel')):
            m.rot(a*7.6,-20.7,z,w,198.42,.134,c,(.009,0,0))
        # Travelling cranes stop before the temporary deckhouse scaffolds.
        B(a*21.4,-33.65,2.604,1.09,151.32,.113,'iron')
        B(a*21.4,-33.65,2.717,.36,151.32,.234,'steel')
        for stop,dir_y in ((-108,1),(40.4,-1)):
            B(a*21.4,stop,2.95,1.45,.92,1.25,'yellow')
            B(a*21.4,stop+.52*dir_y,3.26,1.28,.21,.76,'rubber')
            m.beam((a*21.4,stop,4.06),(a*21.4,stop-1.17*dir_y,2.93),.48,.46,'brass')
        for i in range(133):
            y=-108.81+1.136*i
            B(a*21.4,y,2.65,1.41,.18,.1,'gun')
            for x in (19.955,22.852):B(a*x,y,2.61,.148,.94,.024,'yellow')
        for j in range(4):
            x=a*(18.7+6.11*j)
            C(x,-107.39,2.605,.836,.19,'iron')
            C(x,-107.39,2.79,.424,.992,'gun')
            C(x,-107.39,3.782,.627,.156,'black')
            m.ring(x,-110.25,1.56,.793,.247,'rubber','Y',26)
            R((x,-110.31,2.26),(x,-109.34,2.59),.082,'power')
            for b in SIDES:B(x+b*1.22,-107.33,2.606,.141,2.66,.042,'yellow')
            B(x,-106,2.606,2.56,.14,.042,'yellow')
        for i in range(80):
            B(a*(17.3+i*.281),-110.03,.015,.351,.125,m.rand.uniform(.47,.97),m.vary('effluent'))
        # Return the stone coping down each exposed face and brace its outer corner.
        for i in range(10):
            x=(18.24+i*2.28)*a
            B(x,-110.054,.41,2.257,.169,2.18,m.vary('concrete'))
            B(x,-110.16,.392,2.262,.058,m.rand.uniform(.31,.68),m.vary('effluent'))
        for j in range(6):
            B((17.76+j*.236)*a,-110.161,.91,.236,.075,1.654,'yellow' if j%2 else 'iron')
        for i in range(41):
            y=-106+4.55*i
            B(17.31*a,y,2.6,.45,4.55,.191,'gun')
            for j in range(4):B(17.31*a,y-1.76+1.14*j,2.79,.46,.63,.04,'yellow')
    for j in range(19):
        y=-94+j*9;z=1.65+.009*(y+20.7)
        B(0,y,z,26.8,1.31,.42,'oak')
        B(0,y,z+.42,25.6,1.08,.23,'old')
        for a in SIDES:
            B(a*8.63,y,z+.642,2.92,1.05,1.33,'wood')
            B(a*8.63,y,z+1.956,3.1,1.19,.28,'oak')
        B(0,y,z+.42,4.7,1.06,3.01-z-.42,'wood')
        for a in SIDES:
            x=a*min(12.36,2.2+(y+96)*.395)
            m.beam((13.1*a,y,z+.34),(x,y,5.57),.72,.74,'oak')
            m.beam((13.06*a,y,z+.4),(x*.51,y,3.33),.33,.37,'wood')
    # Wet concrete, lichen and rail fastenings along the tidal strip.
    for j in range(64):
        d=m.rand.uniform(5.2,8.56)
        B(-16.81+j*.532,-119.91+d*.5,.503,.539,d,.037,m.vary('535B50'))
    for i in range(10):
        y=-119.1+1.392*i
        for a in SIDES:
            B(a*7.6,y,1.503+.009*(y+20.7),1.72,.27,.147,'power')
    m.group('Shore water • preview')
    nx,ny=210,39
    for j in range(ny+1):
        for i in range(nx+1):
            x=(i/nx-.5)*79.86;y=-119.99+j/ny*10.12
            m.m.vertices.append((x,y,.578+.036*sin(.85*x+4*y)+.054*sin(5*y-.59*x)+m.rand.uniform(-.021,.021)))
            if i*j:
                n=len(m.m.vertices)-1
                m.m.face((n-nx-2,n-nx-1,n,n-1),m.vary('497879' if sin(.85*x+4*y)+sin(5*y-.59*x)>1.28 else '254E54' if j<21 else '315C5D'))

def gantry(m,y,forward=False):
    # The forward spreader parks clear of loaded stacks. The second services the open bay.
    prefix='Forward ' if forward else ''
    lift=11 if forward else 0
    B=m.box;C=m.cyl;R=m.rod
    m.group(prefix+'Portal crane',(0,y,2.95))
    for a in SIDES:
        x=21.4*a
        B(x,y,3.77,1.78,13.41,.91,'yellow',.11)
        for b in SIDES:
            v=y+b*5.31
            for t in (-.73,.73):
                R((x-.97,v+t,3.591),(x+.97,v+t,3.591),.64,'gun',20)
                R((x-1,v+t,3.591),(x+1,v+t,3.591),.32,'brass',16)
            m.beam((x,v,4.36),(x,y+b*1.11,48.66),1.63,1.18,'yellow')
            m.beam((x-.82*a,v,4.36),(x-.82*a,y+b*1.11,48.66),.129,1.43,'brass')
            m.beam((x,v,4.61),(x-a*5,y,48.48),.39,.41,'brass')
            for j in range(4):
                m.rot(x,v+b*(.587-.063*j),4.88+j*.66,1.613,.12,.307,'iron',(-.095*b,.281,0))
        B(x,y,48.04,2.97,5.24,1.06,'yellow')
        B(x,y,26.52,1.12,7.01,.6,'yellow')
        for front in SIDES:
            for t in (.14,.32,.5,.68,.86):
                B(x,y+front*(5.31-4.2*t),4.43+44.12*t,1.87,1.52,.152,'brass')
        for i in range(6):
            B(x,y+1,4.64+7.38*i,2.79,3.63,.21,'gun')
            ladder(m,x,y+.07,4.72+7.38*i,12.77+7.38*i)
            for j in range(6):m.ring(x,y-.26,6.63+7.38*i+j*.97,.523,.032,'brass')
        # Two stiffened bays share a narrow protected ladder landing.
        for z,r,Z,R2 in [(5,5.21,26.55,3.2),(26.55,3.2,48.5,1.15)]:
            for side in SIDES:
                m.beam((x+.65*a,y+side*r,z),(x+.65*a,y-side*R2,Z),.25,.33,'brass')
        for offset in (-1.42,1.42):
            C(x+offset,y,49.06,.094,1.4,'gun')
            C(x+offset,y,50.46,.153,.22,'red')
    for b in SIDES:
        B(0,y+1.08*b,48.8,45.47,.69,1.93,'yellow')
        for z in (48.68,50.72):B(0,y+1.08*b,z,45.52,1.18,.174,'brass')
        for j in range(27):B(-22.1+j*1.7,y+1.47*b,48.83,.135,.176,1.92,'brass')
        rail(m,(-22.65,y+b*1.87,50.915),(22.65,y+b*1.87,50.915),1.15)
        B(0,y+1.68*b,50.77,45.45,.742,.145,'gun')
    for j in range(8):
        m.tube([(1.25+j*2.49+i*.249,y-1.799,49.44-2.1*sin(pi*i/10)) for i in range(11)],.079,'rubber')
    m.group(prefix+'Operator cab')
    x=21.4
    B(x,y-2.53,40.86,3.01,5.7,.27,'gun')
    B(x,y-4,41.13,2.72,2.51,.789,'yellow',.09)
    B(x,y-4,44.24,2.91,2.717,.32,'yellow',.1)
    for b in SIDES:
        B(x+1.23*b,y-4,41.9,.052,2.21,2.34,'glass')
        B(x,y-4+b*1.105,41.9,2.46,.052,2.34,'glass')
        for j in (-1,0,1):B(x+1.23*b,y-4+j*1.105,41.9,.11,.11,2.34,'yellow')
        B(x,y-4+b*1.105,41.9,.11,.11,2.34,'yellow')
    for side in SIDES:
        m.beam((x+side*1.19,y-4,41.06),(x+side*1.19,y-1.85,48.63),.15,.18,'brass')
    hoist(m,0,y,51.19,45.11,1.5,'yellow',26.85-lift,True,prefix)
    m.group(prefix+'Winch')
    for i in range(22):
        x=-1.6+i*.15
        R((x,y-1.8,51.18),(x+.148,y-1.8,51.18),1.27 if i in (0,21) else .958,'yellow' if i in (0,21) else 'iron' if i%2 else 'steel',28)
    for a in SIDES:
        B(a*1.89,y-1.62,50.58,.339,2.18,1.22,'gun')
        R((a*.71,y-2.72,51.15),(a*.314,y-1.15,24.17+lift),.056,'black')
    m.group(prefix+'Lifting hook')
    R((0,y-1.413,24.34+lift),(0,y-.58,24.34+lift),.81,'yellow',8)
    R((0,y-1.471,24.34+lift),(0,y-1.387,24.34+lift),.39,'iron',16)
    m.tube([(.484*sin(i*.24),y-.922,23.13+lift+.58*cos(i*.24)) for i in range(20)],.116,'iron')

    m.group(prefix+'Container spreader',(0,y,20.81+lift))
    B(0,y,20.8+lift,1.36,11.72,.42,'brass')
    for a in SIDES:
        B(a*1.1,y,20.52+lift,.26,12.18,.64,'yellow')
        B(0,y+5.87*a,20.48+lift,2.62,.51,.87,'yellow')
        for b in SIDES:
            R((0,y-.92,23.13+lift),(1.06*a,y+5.39*b,21.23+lift),.076,'iron')
            B(a*1.1,y+b*5.89,20.23+lift,.31,.42,.29,'iron')
            for i in range(4):B(a*1.241,y+b*(2.41+i*.75),20.55+lift,.056,.32,.58,'iron')
    for i in range(5):B(0,y-4.72+2.36*i,20.8+lift,2.18,.23,.47,'yellow')

def fitting_shop(m):
    B=m.box;R=m.rod;C=m.cyl
    m.group('Fitting hall')
    wall(m,0,58,2.6,72,26.01,'blue',trim=False)
    for a in SIDES:
        open_wall(m,a,36*a,20,58,2.6,28.64,'blue',[(24+6*i,21.76,5.31,4.47,4,3) for i in range(6)])
        m.group('Fitting hall')
        wall(m,a*28.04,20,2.6,15.92,25.99,'blue',trim=False)
        B(a*28,20,2.61,16,.398,1.16,'concrete')
        B(a*36,39,2.61,.398,38,1.16,'concrete')
        B(a*20.07,20,2.61,.42,.76,24.134,'gun')
        B(a*29,19.753,19.22,4.67,.367,5.26,'gun')
        for j in range(20):B(a*29,19.54,19.412+.244*j,4.44,.15,.122,'galv')
        if a<0:B(a*24,19.61,2.614,1.671,.127,2.808,'navy')
        if a<0:B(a*24,19.53,3.83,1.163,.06,1.168,'glass')
        if a<0:B(a*24,19.38,5.6,2.9,.82,.19,'gun')
        for z in (10.8,19.8):
            B(36.14*a,39,z,.19,38.1,.24,'navy')
            B(a*28,19.85,z,15.92,.19,.24,'navy')
        for y in (20,57.98):
            m.roundpipe([(a*36.82,y,28.63),(a*36.82,y,27.61),(a*36.35,y,27.18),(a*36.35,y,2.91),(a*36.84,y,2.74)],.198,'galv')
            for i in range(10):C(a*36.35,y,3.2+2.5*i,.244,.139,'gun')
        for i in range(6):
            y=24+6*i
            B(36.44*a,y,8.95,.92,1.29,.22,'gun')
            B(36.71*a,y,8.83,.39,1.06,.15,'lamp')
        for j in range(5):
            x=a*(20.69+j*2.76)
            B(x,19.82,26.23,1.73,.46,.21,'lamp')
        for i in range(7):
            y=20.76+6.03*i
            B(a*35.39,y,2.6,.66,.58,25.92,'gun')
            m.beam((a*35.38,y,28.05),(0,y,31.32),.51,.36,'gun')
            B(a*17.7,y,26.94,35.45,.41,.31,'steel')
            for j in range(9):
                x=j*3.9
                m.beam((x*a,y,27),((x+1.95)*a,y,31.19-.09*x),.16,.192,'gun')
                m.beam(((x+1.95)*a,y,31.19-.09*x),((x+3.9)*a,y,27),.16,.192,'gun')
        # Leave a through aisle. Show work bays immediately behind the portal.
        for i in range(3):
            x=a*(8.6+4.2*i)
            for y in (24,32):
                B(x,y,2.62,3.99,4.2,.32,'gun')
                for b in SIDES:
                    B(x+b*1.85,y,2.94,.17,4.2,5.14,'steel')
                for j in range(4):
                    B(x,y,3.02+j*1.32,3.67,4.2,.169,'brass')
                    for b in SIDES:
                        crate(m,x+b*.846,y-.29,3.19+j*1.32,1.45,3.52,1.029)
        cabinet(m,17.98*a,21.88,2.61,2.62)
        for y in (23,34,46):
            C(13*a,y,22,.059,5.29,'gun')
            m.lamp(13*a,y,21.98,2346)
        for j in range(8):
            rack(m,26*a,23+j*4.45,2.61,3.94)
        B(a*19.73,39,2.61,.152,36.94,.021,'yellow')
    wall(m,0,20,26.72,40.24,1.9,'blue',trim=False)
    B(0,20,26.5,40.64,1.06,.44,'gun')
    for y in (20,58):
        for i in range(180):
            x=(i-89.5)*.4
            B(x,y,28.54,.396,.198,3.46-.09*abs(x),'blue')
    m.group('Standing seam roof')
    for a in SIDES:
        def sheet(x,y,z,w,d,h,k):
            m.rot(x*a,y,32.11-.09*x+z,w*1.00404,d,h,k,(0,a*atan2(.09,1),0))
        # Leave two bands open per slope for glazed roof lights.
        for i in range(37):
            for start,end in ([(19,21),(25,38),(42,59)] if 7<=i<28 else [(19,59)]):
                sheet(i+.5,(start+end)/2,0,1,end-start,.2,m.vary('slate'))
                sheet(i,(start+end)/2,.12,.094,end-start,.15,'steel')
        for y in (23,40):
            sheet(17.5,y,0,21,4,.056,'clear')
            for j in range(11):sheet(7+2.1*j,y,.097,.147,4.1,.238,'galv')
            for b in (-2,0,2):sheet(17.5,y+b,.112,21.15,.15,.253,'galv')
        B(36.87*a,39,28.54,.478,40,.219,'gun')
        for y in (29.6,47.6):
            C(a*30,y,29.14,.951,1.39,'steel')
            C(a*30,y,30.52,1.38,.49,'galv',24,1.28)
            C(a*30,y,31.01,1.29,.08,'silver')
    B(0,39,32.19,1.03,40,.196,'steel')
    m.group('Extraction stack and plant')
    B(24.7,53.5,29.29,17,7.8,1.777,'gun')
    for x in (19.66,24.53):louvre(m,x,53.5,31.06,4.35,5.13,2.16)
    for a in SIDES:
        rail(m,(16.21,53.5+a*3.78,31.06),(33.1,53.5+a*3.78,31.06))
        rail(m,(24.65+a*8.45,49.72,31.06),(24.65+a*8.45,57.28,31.06))
    C(30,53.5,31.04,1.16,2.39,'steel',24,.89)
    for i in range(3):C(30,53.5,31.23+i*.91,1.213-.11*i,.167,'gun')
    C(30,53.5,33.42,.94,.092,'black')
    m.ring(30,53.5,33.48,.92,.082,'silver')

def bays(m):
    B=m.box;C=m.cyl;R=m.rod
    for a in SIDES:
        x=31.76*a
        m.group('Stock racks' if a<0 else 'Workshop benches')
        for b in SIDES:
            B(x+b*7.3,-10,2.61,.19,52,.037,'yellow')
            B(x,-10+b*26,2.61,14.61,.154,.037,'yellow')
            B(x+b*6.7,-10,10.63,.354,51,.414,'gun')
        for j in range(9):
            y=-35+6.25*j
            for b in SIDES:
                X=x+b*6.7
                B(X,y,2.6,.352,.39,8.46,'gun')
                B(X,y,2.61,.787,.798,1.53,'yellow')
                m.beam((X,y,8.71),(X-b*2.63,y,10.85),.208,.208,'steel')
            B(x,y,10.82,13.8,.33,.28,'gun')
            B(x,y,10.61,3.12,.56,.21,'lamp')
            if a<0:
                for b in (-1,1):B(x+b*3.6,y,2.61,.29,.45,5.92,'iron')
                for i in range(3):B(x,y,3.11+i*1.85,8.9,.54,.39,'steel')
            elif j<8:
                bench(m,x,y+2.35,2.614,8.41,2.511)
                cabinet(m,x+3,y+4.62,2.614,1.73)
                for i in range(4):crate(m,x-3+i*1.41,y+2.35,3.584,1.313,1.52,m.rand.uniform(.62,1.41))
                for t in range(3):
                    C(x-5.36,y+1+t*.67,2.61,.304,2.24,'blue' if t else 'power',16,.256)
                    C(x-5.36,y+1+t*.67,4.85,.121,.279,'brass')
        if a<0:
            for i in range(3):
                for j in range(7):
                    X=x+(j-3)*.91
                    R((X,-35.54,3.92+i*1.85),(X,15,3.92+i*1.85),.421,['steel','power','gun'][i],18)
                    R((X,-35.59,3.92+i*1.85),(X,-35.53,3.92+i*1.85),.364,'iron',18)
            rail(m,(x-5.38,-35.93,2.61),(x+5.38,-35.93,2.61))
        for j in range(25):
            y=-34.96+j*2.08
            m.rot(x,y,11.53,15.2,2.08,.134,m.vary('slate'),(0,a*.065,0))
            m.rot(x,y-1.01,11.614,15.21,.081,.089,'steel',(0,a*.065,0))
        for j in range(5):B(x-6*a+j*3*a,-10,11.586+.065*(6-3*j),.09,52,.154,'steel')
        B(x+a*7.54,-10,11,.352,52,.28,'gun')

def staging(m):
    B=m.box;C=m.cyl;R=m.rod
    m.group('Quayside staging')
    for a in SIDES:
        x=31.65*a
        for j in range(6):
            y=-95+14.63*j if j<4 else 33+(j-4)*16
            for b in SIDES:
                B(x+6.48*b,y,2.607,.181,12.99,.028,'yellow')
                B(x,y+6.6*b,2.61,13.21,.18,.028,'yellow')
            if j in (2,4):
                for i in range(6):
                    for t in (-1,1):B(x,y+4.11*t,2.61+i*.55,11.4,.54,.223,'oak')
                    B(x,y,2.84+i*.55,11.78,11.31,.323,'gun' if i%2 else 'power')
            elif j==0 and a==1:
                for i in range(4):
                    for t in (-1,1):
                        Y=y+3.14*t
                        u=x-4.61+3.12*i
                        R((u,Y-1,4.07),(u,Y+.98,4.07),1.22,'iron',24)
                        for side in SIDES:R((u,Y+side,4.07),(u,Y+1.19*side,4.07),1.47,'power',24)
            else:
                for i in range(4):
                    n=m.rand.choice((1,2,2,3))
                    for j2 in range(n):
                        container(m,x-4.05+i*2.7,y,2.614+j2*2.61,m.rand.choice(('navy','power','steel','green')),a,True,j2==n-1)
        for v in (-103,-38,19,47 if a>0 else 64):
            C(x+a*6.45,v,2.6,.19,13.8,'steel',16,.122)
            B(x+a*6.45,v,16.36,3.24,.253,.204,'steel')
            for t in (-1,0,1):
                B(x+a*6.45+t,v,16.54,.948,.52,.65,'navy')
                B(x+a*6.45+t,v-.27,16.64,.811,.076,.48,'lamp')
        if a>0:continue  # Keep the office approach clear.
        for j in range(7):
            R((x-5.3+j*1.74,61,3.41),(x-5.3+j*1.74,76.76,3.41),.794,'power' if j%2 else 'steel',24)
            R((x-5.3+j*1.74,60.95,3.41),(x-5.3+j*1.74,61.05,3.41),.71,'iron',24)

def build(m):
    # The inland shed uses local coordinates. Translate its lights and pane tests with it.
    fitting_shop(m)
    m.place(0,60)
    m.window_bays=[(axis,side,u+60,z,w,h,nx,nz) for axis,side,u,z,w,h,nx,nz in m.window_bays]
    ways(m)
    bays(m)
    staging(m)
    ship(m)
    cargo(m)
    command(m)
    gantry(m,-72.3,True)
    gantry(m,-19.58)
    scaffolding(m)
    offices(m)
    east_facing(m)
    m.views=[('bridge',(1,.24,.69),()),('offices',(.9,1,.32),()),('berth',(1,.62,.54),()),('windows',(.38,1,.19),()),('roof',(.41,1,.55),()),('profile',(.054,1,.257),()),('plan',(0,.001,1),())]

def scaffolding(m):
    """Paired fitting towers occupy the quay between the ways and the crane tracks."""
    B=m.box;R=m.rod
    for a in SIDES:
        m.group('Fitting scaffold '+('right' if a>0 else 'left'))
        x=18.79*a
        start=52.5 if a>0 else 44
        n=3 if a>0 else 5
        run=4.2*n
        # Keep the guardrails and access platforms clear of the crane bogies.
        for j in range(n+1):
            y=start+4.2*j
            for side in SIDES:
                X=x+side*1.06
                B(X,y,2.61,.47,.53,.31,'iron')
                R((X,y,2.87),(X,y,47.62),.109,'steel',8)
                for i in range(14):
                    z=3.03+i*3.33
                    B(X,y,z,.298,.3,.18,'brass' if i%3==1 else 'gun')
            for i in range(14):
                z=3.03+i*3.33
                B(x,y,z,2.34,.183,.15,'steel')
                if i<13 and j in (0,n):
                    R((x-1.06,y,z),(x+1.06,y,z+3.33),.077,'silver',8)
                    R((x+1.06,y,z),(x-1.06,y,z+3.33),.077,'steel',8)
        for i in range(14):
            z=3.03+i*3.33
            # Boards stop at the access ladder in the last bay.
            for k in range(5):
                d=run-(1.07 if k in (2,3) else 0)
                B(x+a*(k-2)*.413,start+d*.5,z+.134,.394,d,.126,'wood' if i%3==1 else 'galv')
            for side in SIDES:
                X=x+side*1.06
                B(X,start+run/2,z+.144,.158,run,.228,'yellow' if i%3==1 else 'gun')
                sections=[(start,start+run)]
                if side==-a and i in (4,9,13):
                    centre={4:start+.93,9:56.33,13:62.1}[i]
                    sections=[(start,centre-.68),(centre+.68,start+run)]
                for lo,hi in sections:
                    for h in (.76,1.28):R((X,lo,z+h),(X,hi,z+h),.05,'yellow',8)
                if i==13:continue
                for j in range(n):
                    Y=start+j*4.2
                    b=(j+i)%2
                    R((X,Y,z+3.33*b),(X,Y+4.2,z+3.33*(1-b)),.088,'silver',8)
            for y in (start,start+run):
                for h in (.76,1.28):R((x-1.06,y,z+h),(x+1.06,y,z+h),.046,'brass',8)
        ladder(m,x+.21*a,start+run-.31,2.72,47.6)
        # Access landings reach the ship's side deck and bridge wings.
        for level,height,y in ((4,15.09,start+.93),(9,34.04,56.33)):
            z=3.03+3.33*level+.26
            p=(17.73*a,y,z);q=(14.95*a,y,height)
            m.beam(p,q,1.28,.16,'steel')
            for side in SIDES:
                Y=y+side*.62
                R((17.73*a,Y,z+1.03),(14.95*a,Y,height+1.03),.055,'yellow')
                R((14.95*a,Y,height),(14.95*a,Y,height+1.03),.054,'yellow')
        for y in (start,start+run):
            m.cyl(x,y,46.48,.072,1.34,'gun')
            m.cyl(x,y,47.82,.14,.259,'red')

    # Temporary top walk runs aft of the antenna. Side trusses support the span.
    m.group('Scaffold crosswalk')
    z=3.03+13*3.33+.26
    B(0,62.1,z-.17,35.58,1.44,.17,'galv')
    for a in SIDES:
        Y=62.1+a*.73
        B(0,Y,z-.17,35.65,.16,.33,'brass')
        B(0,Y,z+1.47,35.65,.15,.18,'yellow')
        rail(m,(-17.76,Y,z),(17.76,Y,z),1,'steel')
        for j in range(24):
            X=-17.76+1.48*j
            m.beam((X,Y,z+1.48*(j%2)),(X+1.48,Y,z+1.48*(1-j%2)),.122,.143,'steel')

def offices(m):
    """Five office floors on the right when viewed from the water."""
    B=m.box;C=m.cyl
    m.group('Yard offices')
    x=30.18;front=67.81;rear=79.8;mid=(front+rear)/2
    left=x-7.32;right=x+7.32
    # The spandrels, deep window reveals and glass are separate meshes.
    for floor in range(5):
        z=2.61+floor*3.63
        B(x,mid,z,15.06,12.16,.24,'concrete')
        B(x,mid,z+3.41,14.84,12,.22,'navy')
        lights=[(x+u,z+1.05,3.81,1.94,3,1) for u in (-4.65,0,4.65)]
        if floor:
            open_wall(m,0,front,left,right,z+.24,z+3.41,'cream',lights)
            B(x,front+2.54,z+.24,14.27,.103,3.13,'slate')
            for u in (-4.65,0,4.65):
                if (floor+int(u/4.65))%3==0:continue
                B(x+u,front+1.07,z+1.132,2.95,.86,.1,'wood')
                B(x+u,front+1.24,z+1.228,.123,.16,.56,'gun')
                B(x+u,front+1.17,z+1.44,.94,.118,.638,'iron')
                B(x+u,front+1.10,z+1.48,.85,.031,.541,'cool')
                B(x+u,front+1.71,z+2.748,2.114,.32,.06,'lamp')
                m.lamp(x+u,front+1.66,z+2.79,46)
        else:
            for a in SIDES:
                open_wall(m,0,front,x-7.32 if a<0 else x+1.72,x-1.72 if a<0 else x+7.32,
                          z+.24,z+3.41,'navy',[lights[0 if a<0 else 2]])
            B(x,front+.39,z+.236,3.45,.084,3.15,'glass')
            B(x,front-.41,z+3.05,5.23,2.21,.29,'navy')
            B(x,front-.43,z+3.34,5.26,2.26,.09,'yellow')
            for u in (-1.68,0,1.68):B(x+u,front+.34,z+.24,.102,.154,2.84,'silver')
            for a in SIDES:
                B(x+a*.16,front+.241,z+1.09,.058,.084,.742,'silver')
                C(x+a*2.43,front-1.312,z,.078,3.116,'gun')
            for i in range(2):B(x,front-.42-i*.367,z,4.22,.725,.241-.118*i,'concrete')
        for side,X in ((1,right),(-1,left)):
            open_wall(m,side,X,front,rear,z+.24,z+3.41,'cream' if floor else 'navy',
                      [(mid+u,z+1.05,4.52,1.94,4,1) for u in (-2.81,2.81)])
            B(X-side*1.906,mid,z+.24,.104,11.72,3.12,'glass')
            if floor in (2,4):
                B(X-side*1.21,mid+2.81,z+2.78,.29,3.06,.097,'lamp')
                m.lamp(X-side*1.28,mid+2.81,z+2.72,58)
            B(X,front,z,.49,.499,3.63,'blue')
            B(X,rear,z,.49,.499,3.63,'blue')
        B(x,rear,z+.24,14.62,.165,3.21,'cream')
        B(x,front-.157,z+3.4,14.74,.382,.211,'steel')
    for a in SIDES:
        B(x+2.47*a,front-3.14,2.611,.126,4.52,.026,'yellow')
        B(x+5.45*a,front-.25,5.58,1.12,.58,.19,'gun')
        B(x+5.45*a,front-.28,5.52,.88,.36,.098,'lamp')
    for i in range(6):B(x,front-2.16-.55*i,2.614,4.42,.28,.021,'bright')
    roof=20.76
    B(x,mid,roof,15.11,12.22,.27,'galv')
    flat_seams(m,x,mid,roof+.27,14.86,12.02)
    for a in SIDES:
        B(x+a*7.47,mid,roof+.27,.146,12.19,.61,'navy')
        B(x,mid+a*6.01,roof+.27,14.92,.152,.61,'navy')
        B(x,mid+a*6.01,roof+.88,15.11,.19,.081,'silver')
        C(x+a*7.656,front+.412,2.77,.111,18.58,'galv')
        m.roundpipe([(x+a*7.656,front+.412,3.38),(x+a*7.656,front+.412,2.775),(x+a*7.983,front+.412,2.775)],.123,'steel')
        louvre(m,x+a*3.98,76.38,roof+.294,3.182,2.81,1.77)
        m.roundpipe([(x+a*3.98,75,22.11),(x+a*3.98,73.84,22.11),(x+a*1.76,73.84,22.11),(x+a*1.76,73.84,21.09)],.172,'steel')
    B(x,77.78,roof+.29,3.46,3.02,2.92,'blue')
    B(x,77.78,roof+3.21,3.75,3.33,.182,'galv')
    B(x,76.21,roof+.31,1.25,.119,2.29,'steel')
