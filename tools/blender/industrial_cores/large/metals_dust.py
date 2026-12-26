"""Feed and fines recovery at the north edge of the refinery."""
from equipment import *
from polymer_finish import union
from refinery_utilities import rear_lights


def loading_end(m,x,y,w,h,skin):
    m.group('Feed house / north receiving bay')
    for s in SIDES:
        a=x+s*(w+4.6)/4
        wall(m,a,y,.15,(w-4.6)/2,1.05,'brick',False,False)
        wall(m,a,y,1.2,(w-4.6)/2,4.3,skin,False,False)
        m.box(x+s*2.36,y+.08,.13,.19,.26,5.44,'gun')
        m.cyl(x+s*2.58,y+.68,.12,.129,1.35,'yellow')
        for i in range(3):m.cyl(x+s*2.58,y+.68,.44+.32*i,.132,.108,'gun')
        for j in range(3):m.box(x+s*(3.69+j*1.33),y+.123,1.21,.09,.101,4.29,'galv')
        m.beam((x+s*2.38,y+.09,6.58),(x+s*2.38,y+1.13,5.81),.09,.08,'iron')
    rear_lights(m,y,x-w/2,x+w/2,5.5,h,skin,[(x+i*w/3,7.61,w/3-.8,3.22,6,4) for i in (-1,0,1)])
    m.group("Caster blank / back shutter")
    m.box(x,y-.04,.141,4.61,.083,5.36,'viridian')
    for j in range(32):m.box(x,y+.014,.24+j*.162,4.59,.049,.04,'duck')
    m.group("Feed house / north receiving bay")
    m.box(x,y+.12,5.51,5.05,.43,.29,'gun')
    m.rot(x,y+.68,5.82,5.66,1.38,.094,'steel',(-.089,0,0))
    for offset in (-4.83,4.83):
        m.box(x+offset,y+.11,3.1,1.21,.18,1.52,'gun')
        for i in range(11):m.rot(x+offset,y+.226,3.2+i*.13,1.18,.162,.036,'galv',(.52,0,0))


def feed_bin(m,x):
    y=36.06
    m.group('Fines silo %g'%x)
    for i in SIDES:
        for j in SIDES:
            u,v=x+i*2.27,y+j*2.27
            plinth(m,u,v,.9,.9)
            m.box(u,v,.475,.324,.318,7.084,'iron')
            m.beam((u,v,.52),(x-i*2.27,v,6.69),.106,.124,'steel')
            m.beam((u,v,.52),(u,y-j*2.27,6.69),.106,.124,'steel')
        m.box(x,y+i*2.27,6.69,5.08,.32,.48,'iron')
        m.box(x+i*2.27,y,6.69,.32,4.44,.48,'iron')
    m.cyl(x,y,.12,.398,2.17,'gun')
    m.box(x,y,1.23,1.13,1.06,.614,'steel',.065)
    m.rod((x,y,1.54),(x+.963,y,1.54),.249,'viridian',20)
    m.cyl(x,y,1.89,.437,5.42,'galv',48,3.119)
    for i in range(5):
        z=7.31+i*1.872
        m.cyl(x,y,z,3.119,1.873,m.vary('inox'),64)
        m.cyl(x,y,z,3.161,.106,'galv',64)
    m.cyl(x,y,7.125,3.406,.285,'steel',64)
    m.cyl(x,y,16.59,3.174,.22,'steel',64)
    m.cyl(x,y,16.81,3.098,.247,'inox',64,2.84)
    for i in SIDES:
        m.cyl(x+i*1.49,y,17.021,.58,.188,'gun',32)
        m.cyl(x+i*1.49,y,17.209,.624,.074,'galv',32)
        for j in range(10):
            m.cyl(x+i*1.49+.531*cos(tau*j/10),y+.531*sin(tau*j/10),17.283,.039,.05,'iron',6)
    deck(m,x-1.43,x+1.43,y-3.55,y-2.28,17.084,'lr')
    for s in SIDES:
        rail(m,(x+s*.56,y-3.55,17.084),(x+s*1.43,y-3.55,17.084))
        m.beam((x+s*1.14,y-2.79,15.83),(x+s*1.14,y-3.5,17.02),.094,.094,'steel')
    cage(m,x,y-3.66,.12,17.084)
    for j in range(28):
        a=-pi/2+tau*(j+2)/32
        b=a+tau/32
        p=(x+2.806*cos(a),y+2.806*sin(a))
        q=(x+2.806*cos(b),y+2.806*sin(b))
        if j%2==0:m.cyl(*p,16.94,.037,1.152,'yellow',8)
        for z in (17.56,18.066):m.rod((*p,z),(*q,z),.033,'yellow',8)
    m.cyl(*q,16.94,.037,1.152,'yellow',8)
    m.roundpipe([(x,y,17.04),(x,y,20.46),(x,47.23,20.46),(x,47.23,12.55)],.38,'steel',1.26)
    union(m,(x,y,17.56),(0,0,1),.38,10)
    for v in (38.03,41.21,44.4):union(m,(x,v,20.46),(0,1,0),.38,10)
    for s in SIDES:
        u=x+s*.766
        m.box(u,41.21,.113,.66,.64,.39,'concrete')
        m.box(u,41.21,.5,.171,.182,19.53,'iron')
        m.beam((u,41.21,17.65),(x,41.21,19.86),.125,.13,'steel')
    m.box(x,41.21,19.872,1.723,.39,.191,'steel')
    for j in range(5):
        m.beam((x-.766,41.21,.59+j*3.42),(x+.766,41.21,4.01+j*3.42),.079,.088,'galv')
        m.beam((x+.766,41.21,.59+j*3.42),(x-.766,41.21,4.01+j*3.42),.079,.088,'galv')
    m.cyl(x,47.23,13.97,.69,.44,'galv',32)
    union(m,(x,47.23,14.52),(0,0,1),.38,10)


def recovery(m):
    m.group('Dust return, trunk and feed')
    rack(m,29.163,-14.65,14.65,6.69,6,True,offsets={1:-1.15})
    for x in [-12,-4.05,3.91,11.862]:feed_bin(m,x)
    hall(m,-7.98,50.47,14.25,15.69,12.17,2.017,'ivory','zincpanel',rear_panel=loading_end,pass_through=True)
    for x in [4.04,11.86]:
        m.group('Baghouse %g'%x)
        frame(m,x-2.8,x+2.8,44.165,55.55,[6.099,12.221])
        m.box(x,49.82,6.18,6.14,12.04,7.86,'ivory')
        for j in range(3):
            v=45.91+j*3.91
            m.box(x,v,2.41,1.42,.91,3.77,'galv',.076,4.2)
            m.cyl(x,v,.122,.411,2.51,'gun',24)
        for side in SIDES:
            for i in range(17):m.box(x+side*3.113,44.02+i*.723,6.2,.137,.117,7.84,'steel')
        m.box(x,49.82,14.04,6.456,12.23,.209,'steel')
        for i in range(20):m.box(x,43.78+i*.633,14.243,6.45,.075,.083,'galv')
        deck(m,x-3.29,x+3.29,55.89,57.30,12.22,'lr')
        rail(m,(x-3.29,57.3,12.22),(x+2.13,57.3,12.22))
        cage(m,x+2.731,57.406,.118,12.22,side=1)
        for u in [-2.76,0,2.76]:m.beam((x+u,55.49,10.612),(x+u,57.21,12.12),.149,.153,'gun')
        for j in range(18):m.box(x-3.01+.351*j,43.753,6.24,.068,.131,7.84,'steel')

        for i in range(3):
            v=45.91+i*3.91
            plinth(m,x,v,1.64,1.41)
            m.box(x,v,1.65,1.32,1.05,.65,'steel',.056)
            m.rod((x,v,1.97),(x+.93,v,1.97),.209,'peacock',20)
            for s in SIDES:
                m.box(x+s*2, v,14.293,1.48,2.35,.14,'gun',.084)
                m.box(x+s*2, v,14.43,1.37,2.28,.12,'galv',.08)
                m.box(x+s*2,v-.91,14.545,.62,.08,.092,'iron')
        for j in range(4):
            u=x+(j-1.5)*1.473
            m.box(u,55.896,12.39,1.264,.124,1.505,'iron')
            m.box(u,55.974,12.49,1.116,.085,1.31,'sage')
            for z in (12.72,13.52):m.box(u-.53,56.024,z,.128,.057,.18,'gun')
            m.box(u+.42,56.046,13.07,.08,.065,.32,'galv')
            m.box(u,55.859,6.24,.136,.157,5.92,'steel')
        m.cyl(x,53.36,14.244,.917,.392,'gun',36)
        m.cyl(x,53.36,14.63,.742,2.836,'galv',36)
        m.cyl(x,53.36,17.46,.798,.16,'steel',36)
        m.cyl(x,53.36,17.611,.711,.016,'graphite',36)
        for s in SIDES:m.cyl(x+s*.68,53.36,17.61,.053,.438,'gun',10)
        m.cyl(x,53.36,18.036,1.048,.337,'steel',36,.064)
