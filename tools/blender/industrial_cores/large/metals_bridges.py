"""Metals tankhouse travelling cranes and cathode handling."""
from equipment import SIDES, cage, deck, drive, metals, palette, rail

# Rich yellow enamel with a lighter lip and darker end webs.
palette.update(gantry='FFC008', gantrylip='FFCF32', gantryweb='C9800E')
metals.update(('gantry', 'gantrylip', 'gantryweb'))
Y = 'gantry'
LIP = 'gantrylip'
WEB = 'gantryweb'
RUNWAY = 10.92
BRIDGE = 13.22


def east_stair(m):
    """Return flights across X, tucked between the first bent and the slab edge."""
    m.group('Runway / east stair')
    left, right = 13.87, 15.77
    for u in (13.15, 16.49):
        for v in (-59.77, -58.34):
            m.box(u,v,.1,.24,.24,.24,'concrete')
            m.box(u,v,.34,.118,.118,RUNWAY-.34,'graphite')
    for i in range(6):
        s = -1 if i%2==0 else 1
        a,b = (right,left) if s<0 else (left,right)
        v = -59.46 if s<0 else -58.65
        lo = .11 + (RUNWAY-.11)*i/6
        hi = .11 + (RUNWAY-.11)*(i+1)/6
        for q in SIDES:
            d = v+.36*q
            m.beam((a,d,lo+.03),(b,d,hi-.09),.073,.139,'gun')
            rail(m,(a,d,lo+.11),(b,d,hi),.95,Y)
        for j in range(9):
            u = a+(b-a)*(j+.5)/9
            h = lo+(hi-lo)*(j+1)/9
            m.box(u,v,h-.057,.24,.74,.057,'galv')
            m.box(u-s*.12,v,h-.057,.032,.76,.06,Y)
        c = b+s*.78
        edge = 'flb' if s<0 else 'frb' if i<5 else 'fr'
        deck(m,min(b,c),max(b,c),-59.84,-58.25,hi,edge)
        for d in (-59.77,-58.34):
            m.beam((c,d,hi-.82),(b,d,hi-.14),.08,.095,'gun')
            m.box((b+c)/2,d,hi-.21,.8,.1,.12,'iron')
        if i==5:
            rail(m,(b,-59.84,hi),(b,-59.055,hi),k=Y)
    deck(m,14.44,16.55,-58.25,-57.36,RUNWAY,'r')
    rail(m,(14.44,-58.25,RUNWAY),(15.77,-58.25,RUNWAY),k=Y)
    rail(m,(15.55,-57.36,RUNWAY),(16.55,-57.36,RUNWAY),k=Y)


def runways(m):
    m.group('Crane runways')
    for s in SIDES:
        x = s*14
        for i in range(8):
            v = -57.13+6.25*i
            m.box(x,v,.1,1.07,1.21,.62,'concrete',.055)
            m.box(x,v,.72,.93,1.04,.13,'steel')
            m.box(x,v,.85,.117,.54,9.18,'graphite')
            m.box(x,v,9.77,.89,.97,.26,'gun')
            for q in SIDES:
                m.box(x,v+q*.27,.85,.64,.092,8.92,'gun')
                for k in SIDES:
                    m.cyl(x+.377*k,v+.41*q,.85,.056,.095,'iron',6)
                    m.beam((x+.34*k,v+.26*q,.85),(x+.15*k,v+.26*q,1.39),.079,.082,'steel')
                if 0<=i+q<=7:
                    m.beam((x,v,7.21),(x,v+q*2.03,10.04),.229,.225,'gun')
                if i in (1,4,6):
                    m.beam((x+.09*q,v,5.24+q*4.18),(x+.09*q,v+6.25,5.24-q*4.18),.14,.121,'graphite')
            for h in (1.19,7.02,9.25):
                m.box(x,v,h,.66,.67,.082,'steel')
        m.box(x,-35,10.03,.22,46.42,1.02,'graphite')
        for h in (10.03,11.01):
            m.box(x,-35,h,.86,46.42,.14,'steel')
        m.box(x,-35,11.15,.18,46.31,.15,'inox')
        for v,q in ((-57.89,1),(-12.227,-1)):
            m.box(x,v,11.15,.44,.29,.74,'railred')
            m.rod((x,v,11.62),(x,v+q*.36,11.62),.17,'rubber',16)
        start = -58.25 if s<0 else -57.36
        deck(m,s*14.995-.555,s*14.995+.555,start,-12.65,RUNWAY,'bl' if s<0 else 'br')
        if s<0:
            cage(m,-14.995,-58.32,.11,RUNWAY)
            for h in (1,4,7,10):
                m.beam((x,-57.24,h),(x-.995,-58.32,h),.102,.124,'steel')
        for j in range(15):
            v = -57.25+j*3.126
            m.box(x+s*.24,v,10.15,.74,.096,.86,'gun')
            m.box(x+s*.756,v,10.62,1.5,.127,.175,'steel')
            m.beam((x,v,10.09),(x+1.48*s,v,10.65),.087,.108,'gun')
            for q in SIDES:
                m.box(x+.187*q,v,11.148,.159,.223,.065,'iron')
    east_stair(m)


def girders(m,y,x):
    m.group('Travelling bridge %g'%y)
    for s in SIDES:
        u = 14*s
        # Open wheel pockets, axle bosses and sprung buffers.
        m.box(u,y,11.99,.78,5.67,.21,WEB)
        for q in SIDES:
            m.box(u+q*.28,y,11.49,.15,5.58,.51,Y)
            v = y+q*1.92
            m.rod((u-.18,v,11.68),(u+.18,v,11.68),.38,'iron',32)
            m.rod((u-.415,v,11.68),(u+.415,v,11.68),.18,'steel',20)
            m.rod((u-.44,v,11.68),(u+.44,v,11.68),.089,'gun',8)
            m.rod((u,y+q*2.61,11.62),(u,y+q*3,11.62),.172,'rubber',16)
            m.box(u,y+q*2.69,11.44,.59,.17,.63,WEB)
        v = y+s*1.92
        m.box(0,v,12.19,28.7,.55,.99,Y)
        for h in (12.18,13.12):
            m.box(0,v,h,28.7,.94,.105,LIP)
        for j in range(17):
            a = (j-8)*1.739
            m.box(a,v,12.28,.074,.887,.85,WEB)
            for q in SIDES:
                m.box(a,v+q*.441,12.28,.135,.049,.85,Y)
            if j in (2,8,14):
                for q in SIDES:
                    m.box(a+.163*q,v+s*.283,12.29,.23,.054,.822,WEB)
                    for h in (12.41,12.97):
                        m.rod((a+.158*q,v+s*.3,h),(a+.158*q,v+s*.359,h),.043,'gun',6)
        m.box(0,v,13.225,28.17,.152,.135,'inox')
        for a in (-13.63,13.63):
            m.box(a,v,13.222,.169,.29,.376,'railred')
        for a in range(-13,14,2):
            m.beam((a,v,12.27),(a,v+s*1.36,13.1),.091,.136,WEB)
        # Recess the front guard into the cab threshold.
        edge = y+s*3.36
        deck(m,-14.36,14.36,min(edge,v+s*.46),max(edge,v+s*.46),BRIDGE,'blr' if s>0 else 'l')
        if s<0:
            for a,b in ((-14.36,x-1.035),(x+1.035,14.36)):
                rail(m,(a,edge,BRIDGE),(b,edge,BRIDGE),k=Y)
                m.box((a+b)/2,edge,BRIDGE,b-a,.058,.101,Y)
            for d in (-3.17,-2.61):
                m.box(14.43,y+d,RUNWAY+.19,.065,.067,3.09,Y)
            for j in range(8):
                h = RUNWAY+.26+j*.271
                m.rod((14.43,y-3.17,h),(14.43,y-2.61,h),.03,'steel')
        # Two downward-facing work lights beneath each flange.
        for a in (-8.67,8.67):
            m.box(a,v,12.01,.592,.349,.19,'gun',.042)
            m.box(a,v,11.977,.49,.28,.043,'lamp')


def cabin(m,x,y):
    m.group('Operator cab %g'%y)
    c = y-4.23
    m.box(x,c,13.055,2.17,1.795,.165,WEB,.077)
    for s in SIDES:
        u = x+s*.916
        m.beam((u,y-2.01,12.25),(u,c-.76,13.105),.146,.167,WEB)
        m.box(u,c,13.005,.152,1.93,.101,'gun')
        m.box(x+s*.99,c,13.22,.11,1.702,.648,Y)
        m.box(x+s*.731,c+.803,13.22,.63,.106,2.113,Y)
        for q in SIDES:
            m.box(x+s*.982,c+q*.79,13.22,.137,.138,2.149,LIP)
    m.box(x,c-.802,13.22,1.985,.103,.648,Y)
    m.box(x,c+.779,13.22,.847,.078,2.12,'gun')
    m.box(x,c+.825,13.26,.769,.038,2.04,WEB)
    m.box(x+.307,c+.871,14.21,.047,.065,.23,'silver')
    # Thin inset glass and an open cab interior. Keep all panes in the
    # normal window audit so a later opaque infill will fail the build.
    for side in (0,-1,1):
        mid,axis,w,n = (c,x+side*1.02,1.49,2) if side else (x,c-.836,1.89,3)
        m.window_bays.append((axis,side,mid,13.868,w,1.463,n,1))
        def part(off,z,width,d,h,k,depth=0):
            if side:
                m.box(axis+side*depth,mid+off,z,d,width,h,k)
            else:
                m.box(mid+off,axis-depth,z,width,d,h,k)
        for j in range(n+1):
            part(w*(j/n-.5),13.866,.068,.108,1.473,'graphite',-.023)
        for h in (13.844,15.259):
            part(0,h,w+.031,.148,.087,WEB)
        m.group('Window glass')
        part(0,13.914,w-.038,.01,1.354,'clear',-.063)
        m.group('Operator cab %g'%y)
    m.box(x,c,15.328,2.223,1.945,.141,Y,.069)
    m.box(x,c,15.469,2.032,1.761,.053,LIP,.093)
    m.box(x,c-.497,13.22,1.54,.346,.75,'graphite')
    m.box(x,c-.469,13.96,1.66,.432,.101,'gun')
    m.cyl(x,c+.079,13.22,.124,.477,'steel')
    m.box(x,c+.079,13.677,.56,.54,.132,'iron',.065)
    m.box(x,c+.298,13.771,.542,.139,.666,'iron',.059)
    for s in SIDES:
        m.rod((x+s*.456,c-.359,14),(x+s*.456,c-.256,14.285),.032,'iron')
        m.oval(x+s*.456,c-.256,14.285,.061,.061,.071,'red')
        m.box(x+s*.727,c-.878,13.49,.31,.059,.155,'graphite')
        m.box(x+s*.727,c-.919,13.51,.253,.046,.111,'lamp')
    m.cyl(x+.742,c+.496,15.52,.13,.079,'gun')
    m.cyl(x+.742,c+.496,15.599,.093,.162,'railred',16,.067)


def hoist(m,x,y,h):
    m.group('Crab and twin drums %g'%y)
    # Open machine frame with slots under the inboard drum tangents.
    for s in SIDES:
        u = x+s*1.79
        m.box(u,y,13.775,.588,4.41,.269,Y)
        v = y+s*1.92
        m.box(x,v,13.79,3.11,.547,.239,WEB)
        for q in SIDES:
            a = x+1.79*q
            m.rod((a,v-.155,13.552),(a,v+.155,13.552),.192,'iron',24)
            m.rod((a,v-.218,13.552),(a,v+.218,13.552),.098,'galv',12)
            for k in SIDES:
                m.box(a,v+k*.185,13.451,.385,.071,.365,WEB,.045)
    m.box(x,y,13.802,3.11,.779,.269,'gun')
    m.box(x-1.388,y,14.044,1.012,3.039,1.013,WEB,.113)
    m.box(x-1.388,y,15.057,1.061,3.069,.072,LIP,.085)
    for j in range(8):
        m.box(x-1.394,y-1.525,14.202+j*.085,.673,.048,.039,'gun')
    drive(m,x+.491,y,14.514,'graphite',1.921,.439)
    for d in (-.32,1.27):
        m.box(x+d,y,14.066,.23,.776,.25,'steel')
    m.rod((x-.935,y,14.514),(x-.554,y,14.514),.264,'railred',20)
    for s in SIDES:
        v = y+s*1.094
        m.rod((x-.95,v,14.571),(x+1.824,v,14.571),.151,'steel',24)
        m.rod((x-.776,v,14.571),(x+1.48,v,14.571),.395,'iron',32)
        for j in range(23):
            a = x-.776+j*.095
            m.rod((a,v,14.571),(a+.056,v,14.571),.424,'steel',24)
        for a in (x-.822,x+1.436):
            m.rod((a,v,14.571),(a+.082,v,14.571),.521,'gun',32)
        m.box(x+1.758,v,14.044,.264,.673,.665,Y,.037)
        m.rod((x+1.58,v,14.571),(x+1.921,v,14.571),.284,'gun',24)
        m.rod((x+1.91,v,14.571),(x+1.99,v,14.571),.132,'silver',8)
        for q in SIDES:
            # Two paired falls per drum run to sheaves in the floating block.
            a = x+q*.529
            z = h+2.529
            m.rod((a,y+s*.684,14.57),(a,y+s*.443,z),.039,'iron')
            m.rod((a,y+s*.317,13.848),(a,y+s*.103,z),.039,'iron')
            m.rod((a-.086,y+s*.273,z),(a+.086,y+s*.273,z),.188,'gun',20)
            m.box(a+q*.092,y+s*.273,z-.389,.104,.41,.543,Y,.042)
            m.rod((a-.184,y+s*.273,z),(a+.184,y+s*.273,z),.076,'steel',8)
    m.box(x,y,h+2.097,1.356,.93,.212,Y,.061)
    m.cyl(x,y,h+1.816,.181,.312,'steel')
    m.ring(x,y,h+1.707,.214,.078,WEB,'Y',20)


def comb(m,x,y,h,loaded):
    m.group('Cell bay / lifting spreader %g'%y)
    for s in SIDES:
        a = x+s*1.461
        m.box(a,y,h-.129,.228,4.292,.296,Y)
        m.box(a,y,h+.164,.281,4.313,.063,LIP)
        m.box(x,y+s*1.612,h-.083,2.82,.178,.242,WEB)
        for q in SIDES:
            v = y+q*1.612
            m.box(a,v,h+.226,.144,.266,.232,Y)
            m.rod((a-.141,v,h+.369),(a+.141,v,h+.369),.064,'gun',8)
            m.rod((a,v,h+.369),(x+s*.107,y+q*.069,h+1.615),.065,Y)
    for i in range(11):
        v = y+(i-5)*.362
        for s in SIDES:
            # The toe under each projecting cathode bar carries the load.
            a = x+s*1.511
            m.box(a+s*.083,v,h-.332,.282,.179,.194,'gun')
            m.box(a+s*.194,v,h-.623,.103,.174,.434,'graphite')
            m.box(a+s*.084,v,h-.623,.305,.188,.082,'steel')
            m.rod((a,v-.135,h-.231),(a,v+.135,h-.231),.065,'brass',8)
        if loaded:
            m.box(x,v,h-2.667,2.644,.088,2.172,m.vary('copper'),.026)
            m.box(x,v,h-.541,3.288,.122,.122,'copper')
            for s in SIDES:
                m.box(x+s*.963,v,h-.77,.185,.103,.242,'copper')


def bridges(m,positions=((-46.78,-7,True),(-28.77,7,False))):
    if not hasattr(m,'window_bays'):
        m.window_bays = []
    runways(m)
    for y,x,loaded in positions:
        h = 7.24 if loaded else 9.64
        girders(m,y,x)
        cabin(m,x,y)
        hoist(m,x,y,h)
        comb(m,x,y,h,loaded)
