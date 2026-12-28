"""TL6 cracking trains. Independent combustion, transfer and steam circuits."""
from cracker_heaters import undercroft, access, bridges, BASE, SERVICE, ROOF
from firing import *
from polymer_finish import union


def radiant_cell(m,x,y,raw,name):
    from steam_g2 import radiant_shell,casing
    # Fit the standalone G3 refractory and inspection doors between the original
    # undercroft and recovery deck. The 29.22 m flue seat stays independent.
    def fit(u,v,h):
        return (x+(u-6.215)*1.178,y+(v-12.535)*.768,BASE+(h-.15)*(ROOF-BASE-.18)/17.9)
    radiant_shell(m,raw,name,fit,name,'ember')
    casing(m,x,y,ROOF-.185,12.94,12.94,.185,.26,'gun')
    # Infill below the roof catwalk and cap the cut rear face of the casing.
    casing(m,x,y+6.012,BASE,11.97,.457,10.58,.18,'cutRed')
    for u in (-5.4,-3.6,-1.8,0,1.8,3.6,5.4):
        m.box(x+u,y+6.252,BASE,.107,.14,10.57,'steel')
    for d in SIDES:
        # Steel runners support the outboard plates above the tapered shoulders.
        for j in range(7):
            a=(j-3)*1.89
            m.beam((x+a,y+d*6.27,ROOF-.24),(x+a,y+d*4.53,ROOF-2.86),.147,.19,'steel')
            m.beam((x+d*6.27,y+a,ROOF-.24),(x+d*4.53,y+a,ROOF-2.86),.147,.19,'steel')
        m.box(x,y+d*6.36,ROOF-.38,12.78,.166,.212,'relay')
        m.box(x+d*6.36,y,ROOF-.38,.166,12.78,.212,'relay')
        # Instrumentation below the heater observation doors.
        u=x+d*4.62
        casing(m,u,y-6.26,BASE+.33,1.27,.37,1.59,.117,'steel')
        m.box(u,y-6.463,BASE+1.16,.94,.064,.52,'graphite')
        for j in (-1,0,1):
            dial(m,u+j*.32,y-6.51,BASE+1.43,.12)
        for j in range(4):
            m.box(u,y-6.459,BASE+.48+j*.119,.91,.087,.042,'inox')
    for s in SIDES:
        u=x+6.355*s
        for i in range(4):
            v=y-.475+i*1.426
            m.roundpipe([(u-.78*s,v,6.23),(u+.57*s,v,6.23),(u+.57*s,v,16.432),
                         (u-2.52*s,v,16.432)],.237,'heaterAlloy',.372)
            for h in (7.018,14.69):union(m,(u+.57*s,v,h),(0,0,1),.237,10)
            m.box(u+.308*s,v,11.06,.651,.141,.148,'gun')
        for i in range(4):
            v=y-4.61+i*.78;h=7.06+i*.579
            m.rod((u-.86*s,v,h),(u+.193*s,v,h),.246,'gun',28)
            if x*s<0:m.rod((u+.183*s,v,h),(u+.238*s,v,h),.286,'steel',28)


def flue_hood(m,x,y):
    # Folded stainless transition. Keep the original throat and flue elevations.
    def profile(h,a,b,c):
        pts=[Vector((x+u,y+v,h)) for u,v in
             ((-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c))]
        return [p+(q-p).normalized()*.083 for i,p in enumerate(pts) for q in (pts[i-1],pts[(i+1)%8])]
    lower=profile(25.01,4.79,4.313,.83)
    upper=profile(28.741,2.122,1.911,.419)
    m.m.solid([profile(24.8,4.79,4.312,.78),profile(24.87,4.831,4.349,.82),
               profile(24.943,4.818,4.338,.82),lower,upper,
               profile(28.831,2.037,1.83,.397),profile(28.87,1.959,1.787,.366)],'stainless')
    # Raised folds follow the actual flat faces. A lapped joint crosses all four corners.
    for i in range(1,16,2):
        j=(i+1)%16
        for n in (range(1,8) if i%4==1 else (4,)):
            a=lower[i].lerp(lower[j],n/8)
            b=upper[i].lerp(upper[j],n/8)
            m.beam(a,b,.062,.072,'stainless:0.78')
    def band(t,lip):
        return [p.lerp(q,t)+Vector((p.x-x,p.y-y,0)).normalized()*lip for p,q in zip(lower,upper)]
    m.m.solid([band(.482,-.021),band(.484,.052),band(.502,.052),band(.506,-.008)],'stainless:0.86')


def louvre_panel(m,u,v,h,s):
    m.box(u,v,h,.37,1.89,3.02,'relay',.058)
    m.box(u+s*.183,v,h+.423,.054,1.63,2.428,'graphite')
    # The blades tip down towards the exterior, tucked behind two vertical rails.
    for j in range(10):
        z=h+.636+j*.23
        m.rot(u+s*.287,v,z,.263,1.58,.052,'ventSteel',(0,s*.66,0))
        m.box(u+s*.389,v,z-.13,.041,1.58,.073,'stainless')
    for d in SIDES:
        w=v+d*.819
        m.box(u+s*.271,w,h+.091,.218,.103,2.839,'bluecoat',.022)
        for z in (h+.25,h+2.804):
            m.rod((u+s*.376,w,z),(u+s*.413,w,z),.046,'stainless',6)
    m.box(u+s*.229,v,h+.129,.1,.77,.197,'brass')
    for d in SIDES:
        m.box(u+s*.205,v+d*.574,h+.151,.061,.17,.152,'gun')
        m.box(u+s*.245,v+d*.574,h+.192,.033,.13,.061,'stainless')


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
                louvre_panel(m,u,v,h,s)
        for j in range(8):
            u=x+(j-3.5)*1.122
            v=y+s*5.103
            m.roundpipe([(u,y+s*4.06,z+.476),(u,v,z+.476),(u,v,z+6.061),
                         (u,y+s*4.06,z+6.061)],.364,'heaterAlloy',.49)
            for h in (z+1.039,z+4.92):
                union(m,(u,v,h),(0,0,1),.364,8)
            # Heat-tinted weld bands with a turned lip at the elbow tangents.
            for h in (z+1.45,z+4.51):
                m.cyl(u,v,h,.373,.108,'temper',24)
                m.cyl(u,v,h+.039,.383,.029,'stainless',24)
            m.box(u,y+s*4.619,z+3.07,.141,.969,.19,'steel')
        for h in (z+.022,z+3.216,z+6.537):
            m.box(x+s*4.763,y,h,.31,8.69,.139,'bluecoat')
            m.box(x,y+s*4.22,h,9.62,.151,.139,'relay')
    flue_hood(m,x,y)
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
                 (u,y-5.928,18.087)],.279,'heaterAlloy',.666)
    union(m,(u,v,20.243),(0,0,1),.279,12)
    m.roundpipe([(u+side*.72,v,13.71),(side*16.162,v,13.71),
                 (side*16.162,v,8.218)],.203,'steel',.57)
    collar(m,side*16.162,v,10.04,.281,'bluecoat')
    m.roundpipe([(u-side*.77,v,7.36),(u-side*1.47,v,7.36),(u-side*1.47,v,.119)],.166,'inox',.419)
    m.box(u-side*1.47,v,.109,.52,.52,.311,'gun')


def heaters(m):
    import gzip
    from pathlib import Path
    raw=json.loads(gzip.decompress((Path(__file__).resolve().parents[4]/'art_source/industrial_cores/large/oil_bays/coker-g2/reformer_firebox.json.gz').read_bytes()))
    for y in (-17,0):
        for x in (-8.5,8.5):
            m.group('Furnace %g %g'%(x,y))
            undercroft(m,x,y)
            radiant_cell(m,x,y,raw,'Furnace %g %g'%(x,y))
            recovery(m,x,y)
            chimney(m,x,y)
            access(m,x,y,offset=-3.24 if x>0 else 3.24)
            quench(m,x,y)
    bridges(m)
