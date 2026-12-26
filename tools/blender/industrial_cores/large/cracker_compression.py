"""Air coolers, compression trains and separator drums at the south end of the cracker."""
from equipment import *
from polymer_finish import union, wheel


def cooler_bank(m,x):
    # Four independent two-fan cells between five braced bents.
    m.group('Air cooler support %g'%x)
    y=-54.65
    f=y-3.84
    b=y+3.84
    z=3.64
    a=x-7.68
    for j in range(5):
        u=a+j*3.84
        m.box(u,y,z-1.10,.203,7.88,.232,'graphite')
        m.box(u,y,z-.878,.192,7.811,.307,'gun')
        m.box(u,y,z-.592,.308,7.811,.049,'galv')
        for v in (f,b):
            m.box(u,v,.106,.628,.593,.251,'concrete',.031)
            m.box(u,v,.357,.452,.428,.083,'gun')
            m.box(u,v,.44,.182,.208,z-1.433,'steel')
            for s in SIDES:
                m.box(u+s*.096,v,.44,.041,.263,z-1.433,'galv')
                if 0<=j+s<=4:
                    m.beam((u,v,1.03),(u+s*1.52,v,z-.942),.143,.143,'steel')
    for v in (f,b):
        m.box(x,v,z-1.058,15.642,.211,.244,'steel')
    # The bridge across the front of each bank has a clear landing at its west end.
    deck(m,a-.19,a+15.55,f-.813,f+.055,z+.038,'lr')
    lx=a+.432
    rail(m,(lx+.466,f-.813,z+.038),(a+15.55,f-.813,z+.038))
    cage(m,lx,f-.873,.11,z+.038)
    for j in range(5):
        u=a+j*3.84
        m.beam((u,f,z-1.12),(u,f-.745,z-.103),.12,.135,'steel')
        m.box(u,f-.381,z-.247,.149,.883,.158,'gun')
    for v in (y,b):
        m.box(x,v,z-.579,15.673,.213,.617,'steel')
    for u in (a-.159,a+15.519):
        m.box(u,y,z-.591,.196,7.729,.629,'steel')
        rail(m,(u,f+.055,z+.038),(u,b,z+.038))
    rail(m,(a-.159,b,z+.038),(a+15.519,b,z+.038))
    # Low inlet and outlet manifolds are inside the legs, leaving the ladder clear.
    for v in (f+.72,b-.72):
        m.rod((a+.77,v,1.26),(a+14.59,v,1.26),.229,'inox',24)
        for t in (1.014,7.68,14.346):
            u=a+t
            union(m,(u,v,1.26),(1,0,0),.229,8)
            m.box(u,v,.109,.416,.519,.817,'graphite')
            m.box(u,v,.915,.457,.752,.122,'steel')
        for j in range(4):
            u=a+1.92+j*3.84
            m.cyl(u,v,1.26,.174,1.693,'inox')
            union(m,(u,v,2.028),(0,0,1),.174)
    m.cyl(x+5.76,f+.72,.154,.193,1.106,'steel')
    m.box(x+5.76,f+.72,.105,.681,.657,.144,'gun')
    m.rod((x+1.92,b-.72,1.26),(x+1.92,-49.65,1.26),.21,'inox',24)
    for j in range(4):
        u=a+1.92+j*3.84
        m.group('Air cooler tubes %g'%x)
        for v in (f+.72,b-.72):
            m.box(u,v,2.742,3.62,.276,.347,'steel')
        for i in range(14):
            q=u+(i-6.5)*.253
            m.rod((q,f+.73,2.919),(q,b-.73,2.919),.088,'galv',12)
        for v in (y-1.92,y+1.92):
            fan(m,u,v,z)
            m.group('Air cooler rims %g'%x)
            for i in range(12):
                t=i*tau/12
                m.cyl(u+1.74*cos(t),v+1.74*sin(t),z+.047,.042,.06,'brass',6)


def compressor(m,x,y=-46.93):
    m.group('Turbo compressor %g'%x)
    z=2.39
    plinth(m,x,y,7.09,3.147)
    for s in SIDES:
        v=y+s*.843
        m.box(x,v,.49,6.74,.499,.495,'concrete',.044)
        m.box(x,v,.973,6.83,.571,.143,'gun')
        for j in range(6):m.cyl(x-3.16+j*1.241,v,1.11,.069,.116,'brass',6)
    # Finned motor, terminal box, cable gland and guarded coupling.
    drive(m,x+1.638,y,z,'motorblue',3.043,1.077)
    m.box(x+1.745,y,z+1.027,.928,.914,.434,'azure',.067)
    m.box(x+1.745,y,z+1.451,.968,.943,.072,'motorblue')
    m.roundpipe([(x+2.13,y,z+1.226),(x+2.472,y,z+1.226),(x+2.472,y-1.258,z+1.226),
                 (x+2.472,y-1.258,.492)],.063,'gun')
    m.rod((x-.937,y,z),(x+.126,y,z),.428,'graphite',32)
    for u in (x-.739,x-.125):
        m.rod((u-.063,y,z),(u+.063,y,z),.491,'galv',32)
    # Stepped cast casing with a bolted horizontal split line and bearing housings.
    c=x-1.821
    for s in SIDES:
        for u,w in [(x+1.638,2.485),(c,1.753)]:
            m.box(u,y+s*.676,1.113,w,.425,.657,'motorblue',.048)
        m.box(c,y+s*1.078,z-.075,1.922,.392,.151,'azure')
        for j in range(7):
            m.cyl(c-.866+j*.289,y+s*1.168,z+.073,.049,.079,'stainless',6)
        for d,r,w in [(.919,1.226,.124),(1.073,.814,.252),(1.278,.604,.189)]:
            m.rod((c+s*(d-w/2),y,z),(c+s*(d+w/2),y,z),r,'azure' if d<1 else 'motorblue',40)
        for i in range(16):
            t=tau*i/16
            v=y+1.118*cos(t); h=z+1.118*sin(t)
            m.rod((c+s*.973,v,h),(c+s*1.052,v,h),.051,'stainless',6)
    m.rod((c-.921,y,z),(c+.921,y,z),1.133,'motorblue',48)
    # Large delivery elbow drops beside the skid and runs forward into the cooler main.
    u=x-3.87
    m.roundpipe([(c,y,z+.998),(c,y,5.367),(u,y,5.367),(u,y,1.26),(u,y-2.72,1.26)],.278,'inox',.781)
    for q,h in [(c,3.969),(u,2.223),(u,3.687)]:
        union(m,(q,y,h),(0,0,1),.278,10)
    m.cyl(u,y,2.51,.341,.736,'steel')
    wheel(m,u,y,2.862,.251)
    m.roundpipe([(c+.527,y-.762,z+.591),(c+.527,y-1.223,z+.591),(c+.527,y-1.223,3.994)],.052,'brass')
    dial(m,c+.527,y-1.223,4.093,.192)
    m.roundpipe([(c,y+.96,z),(c,y+2.29,z),(c,y+2.29,4.856)],.241,'inox',.64)
    union(m,(c,y+1.35,z),(0,1,0),.241,8)


def separator(m,x):
    m.group('Feed treatment %g'%x)
    y=-38.32
    z=2.545
    r=1.727
    drum(m,x,y,z,r,8.49,'inox','Y',False)
    for s in SIDES:
        v=y+s*2.845
        m.box(x,v,.109,3.425,.775,.373,'concrete',.044)
        m.box(x,v,.482,3.165,.654,.094,'steel')
        m.box(x,v,.576,2.267,.217,.683,'graphite')
        for q in SIDES:
            m.cyl(x+q*1.437,v,.57,.069,.114,'brass',6)
            m.beam((x+q*1.301,v,.56),(x+q*1.068,v,1.204),.159,.203,'gun')
        for i in range(-10,11):
            t=i*.08
            m.rot(x+1.754*sin(t),v,z-1.754*cos(t),.157,.522,.077,'gun',(0,-t,0))
        m.ring(x,y+s*4.204,z,r+.041,.043,'ochre','Y',48)
        union(m,(x,y+s*5.231,z),(0,1,0),.367,12)
        m.rod((x,y+s*5.32,z),(x,y+s*5.417,z),.443,'steel',36)
    for j in (-1,0,1):
        m.ring(x,y+j*1.713,z,r+.003,.021,'galv','Y',48)
    # Offset crown walk leaves both nozzles clear. Its aft ladder stands off the curved head.
    h=4.487
    deck(m,x+.405,x+1.532,y-3.686,y+5.01,h,'flr')
    for i in range(5):
        v=y-3.524+1.797*i
        m.box(x+.557,v,4.078,.146,.144,.301,'steel')
        m.beam((x+1.24,v,3.61),(x+1.432,v,h-.111),.118,.112,'gun')
    cage(m,x+.976,y+5.078,.113,h,1)
    for level in (1.75,3.326,4.383):
        m.box(x+.976,y+4.586,level,.72,1.045,.094,'gun')
    m.roundpipe([(x,y-2.986,4.12),(x,y-2.986,5.966),(x,-44.64,5.966),(x,-44.64,4.856)],.19,'inox',.526)
    m.roundpipe([(x,y+2.78,4.12),(x,y+2.78,8.398),(x,-31.493,8.398),(x,-31.493,7.076)],.186,'inox',.63)
    for v in (y-2.986,y+2.78):
        union(m,(x,v,4.836),(0,0,1),.194,8)
    union(m,(x,-33.305,8.398),(0,1,0),.186,8)
    m.cyl(x,y,4.153,.208,.706,'steel')
    union(m,(x,y,4.798),(0,0,1),.214,8)
    m.cyl(x,y,4.956,.263,.065,'gun')
    m.roundpipe([(x,y-1.623,4.109),(x,y-1.623,5.066)],.051,'gun')
    dial(m,x,y-1.623,5.141,.152)


def knockout(m,x):
    m.group('Vertical separator %g'%x)
    y=-38
    vessel(m,x,y,.11,1.34,9.134,'inox','steel',legs=1.859,details=False)
    for s in SIDES:
        for t in SIDES:
            u=x+s*.881;v=y+t*.881
            m.box(u,v,.107,.497,.471,.213,'concrete')
            m.box(u,v,.312,.206,.206,2.171,'steel')
            m.beam((u,v,.489),(x-s*.881,v,2.216),.093,.108,'gun')
    # Three-sided valve landing and an independent climb on the front face.
    level=2.412
    deck(m,x-1.463,x+1.463,y-2.562,y-1.431,level,'lr')
    for s in SIDES:
        rail(m,(x+.475*s,y-2.562,level),(x+1.463*s,y-2.562,level))
        m.beam((x+s*.881,y-.881,.578),(x+s*1.179,y-2.452,2.302),.115,.118,'gun')
    ladder(m,x,y-2.632,.113,level+.96)
    m.rod((x,y-1.201,3.448),(x,y-1.618,3.448),.234,'steel',28)
    union(m,(x,y-1.614,3.448),(0,1,0),.225,8)
    wheel(m,x,y-1.716,3.448,.203)
    m.roundpipe([(x+.767,y-1.029,3.143),(x+.767,y-1.628,3.143),(x+.767,y-1.628,4.165)],.049,'brass')
    dial(m,x+.767,y-1.628,4.211,.155)
    m.roundpipe([(x,y,9.07),(x,y,10.592),(x,y+2.068,10.592),(x,y+2.068,.147)],.162,'inox',.55)
    m.box(x,y+2.068,.105,.512,.557,.159,'steel')
    for h in (2.984,5.462,8.072):
        m.box(x,y+1.624,h,.191,.917,.124,'gun')
        union(m,(x,y+2.068,h+.233),(0,0,1),.162)
    m.roundpipe([(x,y-1.209,6.663),(x,y-3.741,6.663),(x,y-3.741,4.856),(x,-44.64,4.856)],.193,'inox',.547)
    union(m,(x,y-2.176,6.663),(0,1,0),.193,8)


def compression(m):
    for s in SIDES:
        cooler_bank(m,8.24*s)
        knockout(m,14.03*s)
    for x in (-10.12,0,10.12):
        compressor(m,x)
        separator(m,x)
    m.group('Compression headers and shoes')
    for y,z,a,b,r,feet,k in [
        (-49.65,1.26,-14.47,10.71,.245,(-12.667,-7.926,-2.164,3.436,8.82),'inox'),
        (-44.64,4.856,-14.03,14.03,.232,(-13.057,-7.536,-2.849,3.39,8.974,13.299),'motorblue')]:
        m.rod((a,y,z),(b,y,z),r,k,28)
        for u in feet:
            m.box(u,y,.109,.521,.492,.277,'concrete')
            m.box(u,y,.382,.179,.196,z-r-.452,'graphite')
            m.box(u,y,z-r-.082,.478,.674,.09,'steel')
            m.ring(u,y,z,r+.013,.028,'gun','X',24)
            union(m,(u+.423,y,z),(1,0,0),r,8)
