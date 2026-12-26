"""TL6 cracking trains. Independent combustion, transfer and steam circuits."""
from cracker_heaters import undercroft, radiant_box, access, bridges, BASE, SERVICE, ROOF
from firing import *
from polymer_finish import union


def burner_faces(m,x,y):
    # Offset the two banks towards the free half of the stair landing.
    f=y-6.34
    for z in (BASE,SERVICE):
        for j in range(5):
            u=x+(1 if x>0 else -1)*(j*1.54-.91)
            h=z+1.681
            for d,r,k in [(.144,.669,'graphite'),(.235,.571,'steel'),(.293,.445,'iron'),
                          (.327,.318,'ember'),(.34,.211,'lamp')]:
                m.rod((u,f+.038,h),(u,f-d,h),r,k,32)
            for i in range(10):
                a=tau*i/10
                v=u+.519*cos(a);b=h+.519*sin(a)
                m.rod((v,f-.233,b),(v,f-.279,b),.045,'silver',6)
            m.cyl(u,f-.217,z+.327,.075,.868,'brass',12)
            m.box(u,f-.22,z+.569,.274,.25,.218,'gun',.022)
        m.rod((x-5.67,f-.223,z+.352),(x+5.81,f-.223,z+.352),.103,'bluecoat',16)
        for s in SIDES:
            union(m,(x+s*4.606,f-.223,z+.352),(1,0,0),.103)
            m.rod((x+s*5.676,f-.223,z+.352),(x+s*5.676,f+.116,z+.352),.103,'bluecoat')
    for s in SIDES:
        u=x+6.355*s
        for i in range(4):
            v=y-.475+i*1.426
            m.roundpipe([(u-.15*s,v,6.23),(u+.57*s,v,6.23),(u+.57*s,v,16.432),
                         (u-.15*s,v,16.432)],.237,'inox',.372)
            for h in (7.018,14.69):union(m,(u+.57*s,v,h),(0,0,1),.237,10)
            m.box(u+.308*s,v,11.06,.651,.141,.148,'gun')
        for i in range(4):
            v=y-4.61+i*.78;h=7.06+i*.579
            m.rod((u-.206*s,v,h),(u+.193*s,v,h),.246,'gun',28)
            if x*s<0:m.rod((u+.183*s,v,h),(u+.238*s,v,h),.286,'steel',28)


def recovery(m,x,y):
    m.group('Convection and catalyst %g %g'%(x,y))
    z=ROOF
    m.box(x,y,z,9.33,8.39,6.64,'graphite',.145)
    for s in SIDES:
        # Access cassettes on both sides with two banks of return bends.
        for i in range(4):
            v=y+(i-1.5)*2.05
            u=x+s*4.731
            for h in (z+.162,z+3.398):
                m.box(u,v,h,.37,1.89,3.02,'relay',.058)
                for j in range(10):
                    m.box(u+s*.202,v,h+.547+j*.226,.096,1.595,.146,'silver')
                m.box(u+s*.224,v,h+.174,.105,.68,.172,'brass')
        for j in range(8):
            u=x+(j-3.5)*1.122
            v=y+s*5.103
            m.roundpipe([(u,y+s*4.06,z+.476),(u,v,z+.476),(u,v,z+6.061),
                         (u,y+s*4.06,z+6.061)],.364,'stainless',.49)
            for h in [z+1.039,z+4.92]:union(m,(u,v,h),(0,0,1),.364,8)
            m.box(u,y+s*4.619,z+3.07,.141,.969,.19,'steel')
        for h in (z+.022,z+3.216,z+6.537):
            m.box(x+s*4.763,y,h,.31,8.69,.139,'bluecoat')
            m.box(x,y+s*4.22,h,9.62,.151,.139,'relay')
    m.box(x,y,24.8,9.653,8.67,4.07,'shell',.105,.415)
    for s in SIDES:
        for i in range(-5,6):
            m.beam((x+i*.933,y+s*4.33,24.806),(x+i*.387,y+s*1.8,28.87),.068,.079,'gun')
            m.beam((x+s*4.832,y+i*.829,24.806),(x+s*2,y+i*.344,28.87),.072,.078,'steel')
    m.cyl(x,y,28.825,1.771,.396,'graphite',48,1.51)
    collar(m,x,y,29.175,1.589,'gun',.222,20)
    # The rear ladder stands outside the tube bundle and lands on the flue deck.
    cage(m,x,y+5.695,ROOF,29.74,1)
    deck(m,x-.68,x+.68,y+2.232,y+5.614,29.74,'lr')
    for s in SIDES:
        u=x+s*.556
        m.box(u,y+5.448,ROOF,.152,.182,11.49,'gun')
        m.beam((u,y+5.45,26.75),(u,y+2.558,29.572),.149,.151,'gun')
        for h in (19.1,21.93,24.71,27.68):
            m.box(x+s*.361,y+5.582,h,.461,.33,.096,'steel')


def chimney(m,x,y):
    m.group('Chimney %g %g'%(x,y))
    # Rings and recessed dark flue. Include the lip in the measured height.
    r=1.397
    for i in range(8):
        z=29.22+i*3.5
        m.cyl(x,y,z,r,3.5,'railred' if i%2 else 'frost',56)
        m.cyl(x,y,z,1.422,.054,'steel',56)
        m.cyl(x,y,z+1.729,1.406,.032,'galv',56)
    m.cyl(x,y,57.211,1.35,.025,'black',56)
    for i in range(56):
        a=(i+.5)*tau/56
        m.rot(x+1.314*cos(a),y+1.314*sin(a),57.56,.163,.154,.703,'gun',(0,0,a))
    m.ring(x,y,57.91,1.314,.09,'graphite','Z',56)
    for h in (29.74,41.14,52.63):
        balcony(m,x,y,h,r,1.083,.187,True)
        for s in SIDES:
            m.rod((x+s*1.31,y,h+1.273),(x+s*1.818,y,h+1.273),.139,'steel')
            m.box(x+s*1.88,y,h+1.131,.211,.386,.334,'relay')
    cage(m,x,y+2.586,29.74,52.63,1)
    for i in range(10):
        for s in SIDES:m.box(x+s*.293,y+1.973,30.026+i*2.446,.094,1.291,.107,'gun')


def quench(m,x,y):
    # Both rows have a separate exchanger beside the stair, outside its walk line.
    side=1 if x>0 else -1
    u=x+side*4.823
    v=y-9.153
    m.group('Transfer exchanger %g %g'%(x,y))
    m.cyl(u,v,.11,1.139,.442,'concrete',32)
    m.cyl(u,v,.552,.891,4.08,'graphite',36)
    m.cyl(u,v,4.602,.969,14.7,'stainless',48)
    m.oval(u,v,19.302,.969,.969,.588,'shell',32)
    for i in range(12):
        m.cyl(u,v,4.78+i*1.248,.986,.066,'steel',40)
    for z in (5.1,10.5,18.5):
        collar(m,u,v,z,1.057,'gun',.157,16)
    for h in (BASE,SERVICE,ROOF):
        m.beam((u,v+.769,h-.287),(u,y-7.69,h-.265),.272,.217,'steel')
    m.roundpipe([(u,v,19.609),(u,v,21.447),(u,y-5.928,21.447),
                 (u,y-5.928,18.087)],.279,'stainless',.666)
    union(m,(u,v,20.243),(0,0,1),.279,12)
    m.roundpipe([(u+side*.72,v,13.71),(side*16.162,v,13.71),
                 (side*16.162,v,8.218)],.203,'steel',.57)
    collar(m,side*16.162,v,10.04,.281,'bluecoat')
    m.roundpipe([(u-side*.77,v,7.36),(u-side*1.47,v,7.36),(u-side*1.47,v,.119)],.166,'inox',.419)
    m.box(u-side*1.47,v,.109,.52,.52,.311,'gun')


def heaters(m):
    for y in (-17,0):
        for x in (-8.5,8.5):
            m.group('Furnace %g %g'%(x,y))
            undercroft(m,x,y)
            radiant_box(m,x,y,single_manway=False)
            burner_faces(m,x,y)
            recovery(m,x,y)
            chimney(m,x,y)
            access(m,x,y,offset=-3.24 if x>0 else 3.24)
            quench(m,x,y)
    bridges(m)
