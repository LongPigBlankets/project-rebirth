"""Automated filtration, raised dosing skids and independent wash trains."""
from chemical_trains import wash,kettle,flange,cover,X,Y,Z
from chemical_front import front
from equipment import *
from plant_chemical import walkways,CENTERS
from polymer_finish import union

LEVEL=12.48


def presses(m):
    front(m)
    for x in (-12.13,-4.59,2.95):
        m.group('Press drive track %g'%x)
        for s in SIDES:
            u=x+s*2.333
            m.box(u,-49.47,3.33,.194,13.247,.192,'ink')
            m.box(u,-49.47,3.514,.149,13.251,.049,'silver')
            for y in (-55.94,-49.47,-42.97):
                m.box(u,y,2.805,.161,.134,.528,'presscoat')
            for y in (-55.58,-43.14):
                m.box(u,y,3.57,.226,.31,.296,'ink',.043)
                m.box(u,y-.17,3.647,.137,.054,.146,'aqua')
        m.group('Plate shifter %g'%x,(x,-51.1,3.57))
        for s in SIDES:
            u=x+s*2.333
            m.box(u,-51.1,3.57,.594,1.296,.552,'presscoat',.094)
            for j in (-1,1):
                m.rod((u,-51.1+j*.389,3.646),(u+s*.358,-51.1+j*.389,3.646),.144,'gun',20)
            m.box(u,-51.1,4.116,.274,.448,.355,'ink')
            m.box(u,-51.1,4.473,.558,.65,.137,'presscoat')
        m.box(x,-51.1,4.43,4.716,.341,.217,'presscoat')
        m.box(x,-51.1,4.379,3.555,.155,.052,'silver')
        m.box(x,-51.1,4.647,.972,.445,.231,'ink',.05)
        m.box(x,-51.325,4.702,.816,.039,.104,'aqua')


def filtration(m,x):
    # A walkable upper platform occupies the back three kettle bays only.
    a=x-2.43
    m.group('Dosing skid %g'%x)
    for y in (-18.71,-12.64,-6.55,-1.671):
        for s in SIDES:
            u=x+4.47*s
            m.box(u,y,.105,.579,.573,.418,'concrete')
            m.box(u,y,.521,.238,.243,11.738,'ink')
            m.beam((u,y,10.481),(u-s*1.362,y,12.082),.186,.192,'steel')
        m.box(x,y,11.935,9.289,.26,.359,'ink')
    for s in SIDES:
        m.box(x+4.48*s,-10.193,12.142,.209,17.62,.238,'ink')
    deck(m,x-4.608,x+4.608,-19.1,-.57,LEVEL,'lr')
    rail(m,(x-4.608,-19.1,LEVEL),(x+(3.43 if x>0 else 4.608),-19.1,LEVEL))
    m.box(x,-19.176,12.067,9.259,.146,.391,'ink')
    m.box(x,-19.251,12.291,9.27,.065,.099,'aqua')
    # Two large weigh hoppers at the leading edge, ten smaller filter housings behind.
    for s in SIDES:
        u=x+s*1.69
        v=-16.48
        m.cyl(u,v,12.931,.203,1.866,'duplex',40,1.21)
        m.cyl(u,v,14.793,1.21,1.477,'duplex',48)
        m.oval(u,v,16.259,1.21,1.21,.424,'duplex',40)
        for h in (14.79,16.252):collar(m,u,v,h,1.248,'titanium',.103,14)
        for j in range(4):
            t=pi*.5*(j+.5)
            w,b=u+.922*cos(t),v+.922*sin(t)
            m.box(w,b,LEVEL,.278,.279,.174,'gun')
            m.box(w,b,12.653,.121,.121,2.147,'steel')
            m.box(w,b,14.651,.284,.28,.19,'ink')
        m.cyl(u,v,12.39,.149,.569,'gun')
        m.roundpipe([(u,v,16.493),(u,v,17.24),(u,-13.71,17.24),(u,-13.71,15.58)],.17,'stainless',.364)
        union(m,(u,v,16.84),Z,.182)
        m.rod((u,-13.71,15.58),(x+s*2.422,-13.71,15.58),.17,'stainless')
        m.box(u,-17.549,12.484,.64,.421,1.01,'titanium',.047)
        m.box(u,-17.769,13.129,.522,.058,.279,'ink')
        m.box(u,-17.808,13.201,.423,.032,.128,'teal')
        w=x+s*2.422
        m.rod((w,-13.72,15.58),(w,-2.82,15.58),.152,'stainless')
        m.rod((w,-13.17,12.984),(w,-2.82,12.984),.141,'steel')
        for i in range(5):
            p=-12.56+i*2.31
            m.cyl(w,p,12.49,.441,.286,'graphite')
            m.cyl(w,p,12.745,.627,2.414,'titanium',32)
            m.oval(w,p,15.11,.621,.621,.313,'duplex',24)
            for h in (12.82,15.12):collar(m,w,p,h,.676,'stainless',.085,8)
            m.cyl(w,p,15.38,.114,.258,'steel')
            m.rod((w,p,14.481),(w-s*.918,p,14.481),.105,'gun')
            m.box(w-s*.871,p,14.349,.304,.383,.42,'ink',.049)
            m.box(w-s*1.024,p,14.539,.021,.237,.091,'aqua')
            m.rod((w,p,15.58),(w+s*.851,p,15.58),.087,'steel')
            m.cyl(w+s*.854,p,15.524,.148,.349,'gearBlue')
    # Each bank returns through a deck sleeve into the common line below.
    for s in SIDES:
        u=x+s*2.422
        m.roundpipe([(u,-2.82,12.984),(u,-2.046,12.984),(u,-2.046,11.34),
                     (x,-2.046,11.34)],.134,'stainless')
        p=-16.48+s*.35
        m.roundpipe([(x+s*1.69,-16.48,12.492),(x+s*1.69,-16.48,11.54),
                     (x+s*1.69,p,11.54),(a-.942,p,11.54),(a-.942,p,9.71)],.109,'stainless',.145)
        for j in range(4):
            u=x+s*3.415
            v=-11.6+j*2.31
            m.rod((x+s*2.422,v,13.02),(u,v,13.02),.083,'steel')
            m.cyl(u,v,12.979,.112,1.75,'stainless',18)
            flange(m,(u,v,13.64),Z,.164)
            m.cyl(u,v,14.581,.181,.351,'gearBlue')
            m.rod((u,v,14.294),(x+s*2.422,v-.941,14.294),.092,'stainless')
    m.roundpipe([(x,-2.046,11.34),(x,-2.046,9.71),(a-.942,-2.046,9.71)],.134,'steel')


def train(m,x):
    a=x-2.43
    u=x+1.92
    wash(m,a)
    m.group('Agitation line %.1f'%x)
    # Drop behind the scrubber, above the access bridge, then run below the skid.
    m.roundpipe([(a,-35.81,14.111),(a,-35.81,16.314),(a,-32.42,16.314),
                 (a,-32.42,10.81),(a,1.11,10.81),(a,1.11,8.083),
                 (a,2.284,8.083)],.408,'potSilver',1.058)
    for i in range(16):
        y=-30.691+i*1.996
        m.rod((a,y-.056,10.81),(a,y+.056,10.81),.447,'steel',28)
    m.roundpipe([(a-.942,-30.02,9.71),(a-.942,1.273,9.71),
                 (a-.942,1.273,7.17),(a-.942,3.431,7.17),
                 (a-.942,3.431,8.024)],.176,'stainless',.31)
    flange(m,(a-.942,-29.94,9.71),Y,.294)
    deck(m,u+2.265,u+3.325,-32.14,-1.88,4.51,'lrb')
    for i in range(6):
        v=-31.47+i*5.85
        w=u+2.85
        m.box(w,v,.106,.512,.542,.263,'concrete')
        m.box(w,v,.368,.204,.224,3.92,'ink')
        m.box(w,v,4.192,1.128,.159,.18,'steel')
    for j in range(5):
        v=-28.41+j*5.85
        m.group('Batch line %+.1f / %d'%(x,j+1))
        kettle(m,u,v,a,'kettleTeal' if x==0 else 'kettleBlue',vent_height=10.81)
        m.roundpipe([(a-.942,v,9.71),(u-1.19,v,9.71),(u-1.19,v,7.693)],.115,'stainless',.276)
        flange(m,(u-1.19,v,8.176),Z,.218)
        union(m,(a-.348,v,9.71),X,.123)
        for h in (3.032,6.62):
            m.cyl(u,v,h,2.213,.149,'ink',64)
            m.cyl(u,v,h+.148,2.218,.066,'aqua',64)
        for q in (-1.5,.762):
            w=a+q
            m.box(w,v-.69,.109,.447,.457,.318,'concrete')
            m.box(w,v-.69,.421,.154,.167,10.027,'ink')
        m.box(a-.39,v-.69,10.246,2.449,.219,.156,'gun')
        m.box(a-.992,v-.69,9.361,1.208,.158,.174,'steel')
    m.group('Supply returns %.1f'%x)
    m.roundpipe([(u-2.49,-3.89,1.25),(u-2.49,-39.49,1.25),(u-2.49,-39.49,5.83)],.181,'gun')
    flange(m,(u-2.49,-39.49,3.97),Z,.277)
    filtration(m,x)


def lines(m):
    presses(m)
    m.group('Press and batch header')
    rack(m,-39.81,-14.41,14.841,5.81,5,True)
    for x in CENTERS:train(m,x)
    walkways(m,lab=True)
    access(m)
    m.group('Scrubber and recovery header')
    rack(m,3.24,-14.94,14.56,8.02,6,True)


def access(m):
    m.group('East skid stair')
    # Two straight flights with a mid landing, outside the kettle gallery.
    x=16.251
    deck(m,15.66,16.835,-33.73,-32.14,4.51,'rf')
    deck(m,15.671,16.831,-26.42,-25.31,8.495,'lr')
    deck(m,13.876,16.831,-19.59,-19.1,LEVEL,'r')
    deck(m,15.054,16.831,-19.1,-18.404,LEVEL,'br')
    rail(m,(13.876,-19.59,LEVEL),(15.67,-19.59,LEVEL))
    for j in range(2):
        y=-32.14+j*6.83
        h=4.51+j*3.985
        for i in range(22):
            v=y+(i+.5)*.26
            z=h+(i+1)*3.985/22
            m.box(x,v,z-.072,1.139,.274,.072,'steel')
            m.box(x,v-.109,z-.018,1.14,.043,.026,'yellow')
        for s in SIDES:
            u=x+s*.55
            m.beam((u,y,h-.045),(u,y+5.72,h+3.894),.116,.163,'ink')
            rail(m,(u,y,h+.11),(u,y+5.72,h+3.985))
    for y,z in ((-32.53,4.51),(-25.84,8.495),(-18.779,LEVEL)):
        m.box(x,y,.11,.58,.466,.33,'concrete')
        m.box(x,y,.44,.189,.201,z-.719,'ink')
        m.box(x,y,z-.312,1.139,.27,.184,'steel')
