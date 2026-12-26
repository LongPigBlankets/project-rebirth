from firing import *
from polymer_finish import finish, union, station_finish
from refinery_towers import towers
from refinery_storage import storage
from refinery_utilities import utilities

def build(m,utility_builder=utilities,*,storage_builder=storage,front_tanks=False):
    towers(m)
    storage_builder(m)
    utility_builder(m)
    station_finish(m)
    stair_access(m)
    m.group('Crude transfer')
    rack(m,-27.68 if front_tanks else -28.42,-14.76,14.76,6.85,8,True)
    rack(m,0,-41.81,-21.58,4.44,6)
    m.group('Fraction transfer')
    rack(m,4.95,-15,15,8.33,6,True)
    rack(m,.45,8.48,55.32,9.01,8)
    for j,y in enumerate([11.93,21.47,30.88]):
        u=-10.94 if j!=1 else -6.93
        z=[26,31,21][j]
        column(m,u,y,2.451,z,list(range(5,z-1,6)),'oxide')
        light_ends(m,u,y,z,j)
    m.group('Reflux returns')
    for s in SIDES:
        x=s*8.38
        for j in range(3):
            u=x+s*(4.17-j*.71)
            z=8.91+j*.78
            if front_tanks:
                # The front process tanks replace the old low receiver nozzles.
                m.roundpipe([(u,-32.6,z),(u,-14.51,z)],.207,'inox',.77)
            else:
                m.roundpipe([(u,-33.74,3.81),(u,-33.74,z),(u,-14.51,z)],.207,'inox',.77)
            if not front_tanks:collar(m,u,-33.74,6.23,.318,'steel')
            for y in [-28,-20]:union(m,(u,y,z),(0,1,0),.207,10)
            if not front_tanks:union(m,(u,-33.74,4.864),(0,0,1),.207,10)
        for y in [-27.34,-20.14]:
            m.box(x+3.416*s,y,.117,.236,.276,8.54,'graphite')
            for i in range(3):
                u=x+s*(4.17-i*.71)
                m.box(u,y,8.458,.124,.187,.327+i*.78,'gun')
            m.box(x+3.416*s,y,8.479,2.41,.264,.19,'gun')
    # Cross below the elevated corridor, then rise into three separate headers.
    for j in range(3):
        u=-4.082+j*.592
        v=9.62+j*.716
        t=.45+.382*(j-3.5)
        end=9.01-.112+[.158,.108,.137][j]
        m.roundpipe([(u,5.905,8.266),(u,5.905,6.279),(u,v,6.279),
                     (t,v,6.279),(t,v,end)],.109,'stainless',.316)
        union(m,(u,5.905,7.52),(0,0,1),.109)
        union(m,(t,v,7.642),(0,0,1),.109)
    m.box(-3.338,7.317,.11,.22,.26,5.974,'graphite')
    m.box(-3.338,7.317,6.029,1.87,.224,.149,'gun')
    # Both towers share transfer corridors. Keep the bundles outside the gallery cylinders.
    m.group('Overhead pipe bridges')
    bridge=-42.88 if front_tanks else -37.84
    for s in SIDES:
        u=16.18*s
        for j in range(4):
            b=7.76+.644*j; k=['gun','inox','steel','railred'][j]
            m.roundpipe([(u,bridge-.67-.58*j,.123),(u,bridge-.67-.58*j,b),(u,43.71+.58*j,b),(u,43.71+.58*j,.125)],.193,k,.91)
            for v in range(-36,44,7):
                m.rod((u,v-.097,b),(u,v+.097,b),.248,'gun',16)
        for y in [-35.73,-26,-18.66,-10.07,-3,6.29,14.76,23.23,35.38,42.31]:
            m.box(u+s*.48,y,.11,.207,.194,10.24,'graphite')
            m.box(u+s*.48,y,.11,.582,.551,.393,'concrete')
            for i in range(4):m.box(u+s*.167,y,7.48+.644*i,.826,.177,.122,'gun')
        for i in range(5):
            z=8.54+7.3*i
            v=-12.62-i*.73
            # Approach the four-high trunk from its inner side, clear of
            # the other three courses and the outer gallery handrail.
            target=7.76+.644*(i%4)
            riser=15.534*s
            m.roundpipe([(s*11.51,v,z),(riser,v,z),(riser,v,target),(u,v,target)],.166,'stainless',.362)
            union(m,(s*14.41,v,z),(1,0,0),.166,10)
            for j in range(1,i+1):
                h=5.41+7.3*j
                reach=(7.117**2-(v+11.85)**2)**.5+8.38
                m.box(s*(reach+15.721)*.5,v,h-.14,15.721-reach,.146,.148,'graphite')
                m.ring(riser,v,h+.178,.198,.029,'gun','Z',24)
                m.box(riser+s*.182,v,h-.012,.09,.119,.327,'steel')
                inner=8.38+(5.98**2-(v+11.85)**2)**.5
                m.beam((s*inner,v,h-1.012),(riser,v,h-.091),.102,.119,'gun')
    for v in [bridge,-23.54,6.77]:
        # Drop below all six reflux returns over the pump aisle.
        base=5.13 if v==-23.54 else 7.76
        for j in range(4):
            h=base+.644*j
            k=['steel','silver','iron','inox'][j]
            if v==-23.54:
                # Offset elbows in plan so the downcomers cannot bisect a lower line.
                q=v+.63*(j-1.5)
                for s in SIDES:
                    m.roundpipe([(s*16.18,q,7.76+.644*j),(s*15.07,q,7.76+.644*j),
                                 (s*15.07,q,h),(s*13.86,q,h),(s*13.86,v,h),(s*12.91,v,h)],.154,k,.29)
                reach=12.91
            else:reach=16.18
            m.rod((-reach,v,h),(reach,v,h),.154,k,20)
            for s in SIDES:union(m,(s*5.7,v,h),(1,0,0),.154,8)
        supports=[-12.36,-5.74,5.74,12.36] if v==-23.54 else [-15.34,-6.83,6.83,15.34]
        if front_tanks and v==bridge:supports=[-12.04,-3.55,3.55,12.04]
        for x in supports:
            shift=.65 if v==bridge else .359
            m.box(x,v+shift,.12,.227,.187,base+1.996,'graphite')
            m.box(x,v+shift,.111,.454,.49,.323,'concrete')
            for j in range(4):m.box(x,v+shift*.5,base-.265+.644*j,.157,shift+.338,.118,'steel')
    for j in range(3):
        v=11.37+j*12.91
        m.roundpipe([(16.18,v,8.404),(14.88,v,8.404),(14.88,v,5.74),(11.51,v,5.74),(11.51,v,7.02)],.148,'inox')
    m.front=(.523,-1,.697)

def stair_access(m):
    """Four transverse flights between the tower skirts and front crossover."""
    m.group('Main stair / switchbacks')
    z=12.9
    y=-18.24
    half=2.131
    outer=half+1.111
    for s in SIDES:
        for t in SIDES:
            u=s*(outer-.087)
            v=y+t*1.071
            m.box(u,v,.11,.396,.396,.314,'concrete')
            m.box(u,v,.424,.165,.166,z-.424,'graphite')
            m.box(u,v,.416,.314,.314,.077,'steel')
    for i in range(4):
        low=.11+i*(z-.11)/4
        high=.11+(i+1)*(z-.11)/4
        s=1 if i%2==0 else -1
        v=y+s*.524
        for q in SIDES:
            a=(-s*half,v+q*.473,low)
            b=(s*half,v+q*.473,high)
            m.beam(a,b,.114,.158,'gun')
            rail(m,a,b)
        for j in range(18):
            x=s*half*((j+.5)/9-1)
            h=low+(j+1)*(high-low)/18
            m.box(x,v,h-.09,.248,.967,.082,'galv')
            m.box(x-s*.112,v,h-.039,.034,.948,.041,'yellow')
        deck(m,s*half if s>0 else -outer,outer if s>0 else -half,y-1.082,y+1.082,high,'frb' if s>0 else 'flb')
        if i==3:
            # Tie the landing to the rear beam at its outer edge.
            m.beam((-half,y+1.059,high-.137),(-half,y-.957,high-.137),.119,.151,'gun')
        for q in SIDES:
            m.beam((s*half,y+q*1.07,high-.136),(s*(outer-.086),y+q*1.07,high-1.105),.126,.109,'gun')
        m.box(0,y-1.07,high-.246,outer*2,.125,.178,'graphite')
    # Final return crosses behind the last flight and opens to the bridge.
    deck(m,-half,0.63,y+.014,y+1.081,z,'f')
    rail(m,(-half,y+1.081,z),(-.62,y+1.081,z))
    rail(m,(.63,y+.014,z),(.63,y+1.081,z))
    deck(m,-.62,.62,y+1.081,-12.556,z,'lr')
    for q in SIDES:
        m.box(q*.521,-14.859,z-.31,.16,4.67,.19,'gun')
        m.beam((q*.512,-12.667,z-.202),(q*.512,-17.26,z-2.513),.163,.162,'graphite')
    for j in range(2):
        u=(j-.5)*1.024
        m.box(u,y+1.062,.109,.368,.385,.237,'concrete')
        m.box(u,y+1.062,.346,.156,.156,z-.346,'graphite')
    m.box(0,y+1.059,z-.28,outer*2,.158,.161,'graphite')

def light_ends(m,u,y,z,j):
    m.group('Side column services %d'%j)
    # Take each smaller tower return over the rack, then down onto one line only.
    key=[0,2,4][j]
    main=.45+.382*(key-3.5)
    level=9.01-.112+[.158,.137,.158][j]
    x=u+4.57
    m.roundpipe([(u,y,z+.975),(u,y,z+3.64),(x,y,z+3.64),(x,y,11.186),
                 (main,y,11.186),(main,y,level)],.238,'stainless',.849)
    union(m,(u,y,z+2.616),(0,0,1),.238,12)
    union(m,(x,y,13.076),(0,0,1),.238,12)
    m.rod((main,y-.348,level),(main,y+.348,level),.18,'enamel',24)
    for h in range(11,z-1,6):
        m.box(u+3.558,y,h-.321,2.31,.171,.176,'graphite')
        m.ring(x,y,h-.086,.265,.034,'gun','Z',28)
        m.beam((u+2.383,y,h-1.573),(x,y,h-.278),.127,.131,'gun')
    for i in range(1,4):
        h=z-.794*i
        m.cyl(u,y,h,2.467,.057,'galv',56)
    for i in range(18):
        a=tau*i/18
        m.rot(u+2.575*cos(a),y+2.575*sin(a),.975,.262,.221,.21,'steel',(0,0,a))
        m.cyl(u+2.641*cos(a),y+2.641*sin(a),1.066,.051,.073,'brass',6)
    for h in range(5,z-1,6):
        union(m,(u,y-2.691,h+.63),(0,1,0),.277,12)
    m.box(x,y,.112,.652,.584,.36,'concrete')
    m.box(x,y,.472,.213,.218,10.156,'graphite')
    m.box(x+.48,y,10.579,1.36,.279,.288,'steel')
    m.beam((x,y,9.683),(x+.887,y,10.646),.14,.142,'gun')
