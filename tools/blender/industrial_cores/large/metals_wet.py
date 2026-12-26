"""G2 rear wet-process hall and roof services. The west side faces -X."""
from equipment import *
from polymer_finish import union

palette.update(liquor='1B9895', wetcoat='32797B', porcelain='804737')
metals.update(('porcelain','wetcoat'))


def process_tank(m,y,open_top):
    x=-10.82
    m.group('Leach mixer %g'%y if open_top else 'Solution receiver %g'%y)
    m.cyl(x,y,.11,2.82,.55,'concrete',56)
    m.cyl(x,y,.66,2.57,.32,'graphite',56)
    high=8.4 if open_top else 11.2
    for i in range(5):
        t=(high-.98)/5
        m.cyl(x,y,.98+i*t,2.43,t,m.vary('wetcoat' if open_top else 'inox'),64)
        m.cyl(x,y,.98+i*t,2.48,.087,'steel',64)
    for z in (1.19,high-.23):
        collar(m,x,y,z,2.526,'gun',.27,16)
    for i in range(16):
        a=tau*i/16
        m.rot(x+2.443*cos(a),y+2.443*sin(a),1.59,.128,.107,.98,'gun',(0,0,a))
    if open_top:
        # Raised liner and free surface around the bridge-driven stirrer.
        m.cyl(x,y,high,2.4,.07,'liquor',64)
        for j in range(56):
            a=tau*j/56
            m.rot(x+2.391*cos(a),y+2.391*sin(a),high+.21,.094,.28,.43,'steel',(0,0,a))
        m.ring(x,y,high+.43,2.395,.087,'silver',n=56)
        for a in (-.66,.66):
            m.box(x+a,y,high+.41,.216,5.43,.37,'gantry')
        m.box(x,y,high+.75,1.68,2.15,.155,'gun')
        m.cyl(x,y,high,.209,1.58,'inox')
        m.cyl(x,y,high+.91,.683,.52,'galv')
        m.cyl(x,y,high+1.43,.504,1.32,'china',36)
        for j in range(18):
            a=tau*j/18
            m.rot(x+.509*cos(a),y+.509*sin(a),high+2.1,.106,.066,1.09,'azure',(0,0,a))
        m.cyl(x,y,high+2.74,.54,.194,'gun',36)
        m.roundpipe([(-6.66,y+1.44,14.54),(-6.66,y+1.44,10.15),(x-.94,y+1.44,10.15),
                     (x-.94,y+1.44,9.26)],.193,'copper',.65)
        m.cyl(x-.94,y+1.44,8.44,.149,.82,'liquor',16)
    else:
        m.oval(x,y,high,2.43,2.43,.91,'stainless',48)
        m.cyl(x,y,high+.82,.628,.38,'gun',36)
        m.roundpipe([(x,y,high+1.03),(x,y,14.54),(-6.66,y,14.54)],.417,'inox',.96)
        collar(m,x,y,high+1.34,.557,'gun',.16)
        m.box(x-2.44,y,8.27,.34,.51,2.36,'gun')
        m.box(x-2.63,y,8.42,.11,.28,2.04,'glass')
        m.box(x-2.693,y,8.43,.041,.228,1.18,'teal')
        for j in range(8):m.box(x-2.72,y+.13,8.5+j*.235,.047,.192,.028,'silver')
    # Sight port, valve stems and solution draw-off leading into the return main.
    for r,u,k in [(.619,2.52,'iron'),(.54,2.65,'galv'),(.393,2.68,'lightglass')]:
        m.rod((x-2.28,y,5.94),(x-u,y,5.94),r,k,36)
    for i in range(8):
        a=i*pi/4
        m.rod((x-2.64,y+.471*cos(a),5.94+.471*sin(a)),(x-2.72,y+.471*cos(a),5.94+.471*sin(a)),.045,'gun',6)
    m.roundpipe([(x-1.66,y+1.43,4.7),(x-2.82,y+1.43,4.7),(x-2.82,y+1.43,2.58),
                 (-14.67,y+1.43,2.58)],.177,'anode',.56)
    union(m,(x-2.82,y+1.43,3.54),(0,0,1),.177)
    m.rod((x-2.82,y+1.43,3.53),(x-3.39,y+1.43,3.53),.087,'brass')
    m.ring(x-3.4,y+1.43,3.53,.316,.034,'red','X')
    for i in range(5):
        a=tau*i/5
        m.rod((x-3.4,y+1.43,3.53),(x-3.4,y+1.43+.316*cos(a),3.53+.316*sin(a)),.02,'red',8)


def process_bay(m,start,end):
    mid=(start+end)/2
    m.group('Wet bay / enclosure')
    m.box(-9.26,mid,18.51,12.72,end-start,.32,'iron')
    m.box(-2.95,mid,.11,.19,end-start,18.42,'steel')
    m.box(-9.26,start,.11,12.72,.19,18.42,'gun')
    for i in range(5):
        y=start+i*6.4
        m.box(-9.26,y,17.83,12.58,.36,.69,'graphite')
        m.box(-3.19,y,.11,.42,.47,18.39,'graphite')
        if i%2==0:
            m.box(-15.48,y,.11,.68,.62,18.4,'graphite')
            for s in SIDES:m.box(-15.48,y+.29*s,.12,.84,.095,18.39,'steel')
            m.box(-15.58,y,6.92,.69,.87,.391,'gantry')
        else:
            m.box(-15.59,y,17.27,.7,12.27,1.31,'gun')
            for z in (17.26,18.39):
                m.box(-15.6,y,z,.93,12.44,.19,'silver')
            for j in range(11):
                m.box(-15.986,y+(j-5)*1.142,17.41,.159,.138,1.01,'steel')
            for s in SIDES:
                m.beam((-15.55,y+s*6.15,14.83),(-15.55,y+s*4.18,17.36),.38,.37,'graphite')
            # Recessed exhaust louvres over the open bays.
            m.box(-15.76,y,19.45,.38,10.63,2.54,'iron')
            for j in range(10):
                m.rot(-15.98,y,19.61+j*.245,.38,10.48,.074,'steel',(0,.53,0))
            for j in range(5):m.box(-16.11,y+(j-2)*2.58,19.43,.11,.115,2.58,'gun')
    for i in range(4):
        y=start+3.2+6.4*i
        process_tank(m,y,i<2)
        m.group('Wet bay / lighting')
        for x in (-12.8,-8.1):
            m.box(x,y,17.68,1.15,4.61,.78,'iron')
            m.box(x,y,17.61,.85,4.35,.083,'cool')
        lamp=bpy.data.lights.new('Diffuser','AREA')
        lamp.shape='RECTANGLE'
        lamp.size=3.4
        lamp.size_y=4.1
        lamp.energy=1440
        lamp.color=(1,.89,.73)
        ob=bpy.data.objects.new('Wet bay light',lamp)
        bpy.context.collection.objects.link(ob)
        ob.location=(-13.29,y,16.71)
    m.group('Wet bay / headers')
    for x,z,r,k in [(-6.66,14.54,.454,'stainless'),(-14.67,2.58,.195,'anode'),(-13.32,15.84,.294,'silver'),(-13.32,14.91,.184,'copper')]:
        # Turn the west lines back inside before the glazed north wall.
        if x < -10:
            m.roundpipe([(x,start,z),(x,end-.77,z),(-3.01,end-.77,z)],r,k,.55)
            m.rod((-3.23,end-.77,z),(-2.87,end-.77,z),r+.11,'gun',24)
        else:
            m.rod((x,start,z),(x,end,z),r,k,24)
        for i in range(4):
            y=start+.48+6.4*i
            m.rod((x,y-.097,z),(x,y+.097,z),r+.109,'steel',24)
            if z>10:
                m.box(x,y,z,.129,.13,18.53-z,'gun')
            else:
                m.box(x,y,.11,.217,.19,z-.19,'gun')
    # Vertical risers on the service partition connect the two manifold levels.
    for i in range(2):
        u=-4.66-i*1.29
        z=15.84-.93*i
        m.roundpipe([(u,end-.77,z),(u,end-.77,18.07),(u,end-1.75,18.07),
                     (u,end-1.75,23.34)],.178,'silver' if i==0 else 'copper',.43)
    m.group('Wet bay / gallery')
    deck(m,-15.22,-13.66,start+.39,end-.39,7.62,'l')
    for i in range(9):
        y=start+.54+i*3.06
        m.box(-14.38,y,7.16,1.85,.224,.367,'gun')
        m.box(-14.38,y,.11,.213,.241,7.1,'graphite')
        m.beam((-14.38,y,6.29),(-15.21,y,7.34),.156,.19,'steel')
    cage(m,-14.47,start+.49,.11,7.62,1)
    for v in (mid-1.48,mid+1.48):
        m.box(-14.28,v,7.62,.47,.73,1.19,'steel')
        m.box(-14.55,v,8.15,.107,.6,.44,'gun')
        m.box(-14.61,v,8.22,.03,.466,.265,'teal')


def utility_deck(m,start,end):
    mid=(start+end)/2
    m.group('Utilities / perimeter')
    for x in (-9.93,3.12):rail(m,(x,start+.31,34.13),(x,end-.31,34.13))
    for y in (start+.31,end-.31):rail(m,(-9.93,y,34.13),(3.12,y,34.13))
    # Paired flow and return risers, with larger vent duct behind them.
    m.group('Utilities / cooling circuit')
    for j,(x,r,k) in enumerate([(-8.86,.355,'inox'),(-7.82,.312,'stainless'),(-6.76,.22,'anode')]):
        z=36.6
        m.roundpipe([(x,start+1.45,33.87),(x,start+1.45,z),(x,end-1.57,z),(x,end-1.57,33.87)],r,k,1.18)
        for y in (start+1.45,end-1.57):
            m.cyl(x,y,34.06,r+.112,.484,'gun',24)
            collar(m,x,y,34.68,r+.121,'steel',.162,10)
        for y in (25.15,31.27,37.81,43.53):
            union(m,(x,y,z),(0,1,0),r,10)
        for y in (25.9,29.75):
            m.roundpipe([(x,y,z),(x,y,35.27+j*.307),(-5.56,y,35.27+j*.307)],.126,k,.394)
    for y in (24.55,28.13,33.6,39.2,42.85):
        m.box(-7.8,y,36.01,3.6,.25,.24,'gun')
        for x in (-9.27,-6.3):
            m.box(x,y,34.06,.453,.543,.204,'steel')
            m.box(x,y,34.25,.16,.2,1.83,'graphite')
        for x,r in [(-8.86,.355),(-7.82,.312),(-6.76,.22)]:
            m.box(x,y,36.22,.437,.22,.39-r,'iron')
            m.ring(x,y,36.6,r+.026,.043,'gun','Y')
    m.group('Utilities / condenser')
    m.box(-1.84,27.825,34.1,7.93,7.97,.29,'gun')
    m.box(-1.84,27.825,34.39,7.57,7.57,1.88,'steel')
    for s in SIDES:
        for j in range(13):
            m.box(-1.84+s*3.816,27.825,34.49+j*.13,.136,7.38,.076,'graphite')
            m.box(-1.84,27.825+s*3.816,34.49+j*.13,7.38,.136,.076,'graphite')
    for x in (-3.75,.07):
        for y in (25.915,29.735):fan(m,x,y,36.81)
    # Two independent transformer bays. Insulated bus runs enter roof curbs.
    for y in (36.12,42.36):
        x=-3.43
        m.group('Roof transformer %g'%y)
        m.box(x,y,34.12,4.83,5.15,.316,'iron')
        for s in SIDES:
            m.box(x+s*1.04,y,34.43,.341,4.51,.28,'galv')
        m.box(x,y,34.69,2.77,4.43,2.63,'sage',.193)
        m.box(x,y,37.32,3.08,4.62,.196,'steel',.082)
        for s in SIDES:
            u=x+1.83*s
            for i in range(18):
                m.box(u,y-1.99+.234*i,34.94,.815,.104,2.08,'gun')
            for h in (35.07,36.91):
                m.rod((u,y-2.08,h),(u,y+2.08,h),.121,'sage')
                m.rod((x+s*1.2,y,h),(u,y,h),.126,'galv')
        for i in range(3):
            v=y-1.37+i*1.37
            for s in SIDES:
                u=x+.72*s
                z=38.97 if s==-1 else 38.51
                m.cyl(u,v,37.47,.173,z-37.47,'porcelain',20)
                for j in range(7):
                    m.cyl(u,v,37.59+(z-37.6)*j/7,.281,.102,'porcelain',20,.162)
                m.cyl(u,v,z-.077,.117,.21,'brass',16)
                if s==1:
                    m.roundpipe([(u,v,z+.069),(u,v,39.12),(-.96,v,39.12),(-.96,v,34.31)],.088,'rubber',.53)
                else:
                    m.roundpipe([(u,v,z+.069),(u,v,39.67),(-5.99,v,39.67),(-5.99,v,34.21)],.091,'graphite',.463)
        m.group('Roof switchgear %g'%y)
        m.box(.59,y,34.09,3.54,4.55,.32,'graphite')
        for i in range(3):
            v=y-1.39+i*1.39
            m.box(.92,v,34.41,1.95,1.333,2.52,'shell',.083)
            m.box(1.937,v,34.54,.116,1.134,2.26,'steel')
            m.box(2.01,v,35.78,.062,.724,.43,'gun')
            m.box(2.046,v,35.89,.04,.509,.222,'teal')
            for j in range(5):m.box(2.01,v,34.69+.086*j,.091,.889,.047,'graphite')
            m.roundpipe([(-.96,v,35.25),(-.41,v,35.25),(.21,v,35.25)],.105,'gun')
        m.box(.92,y,36.93,2.18,4.36,.162,'silver',.073)
    m.group('Utilities / access hatch')
    m.box(-1.84,22.57,34.11,2.75,1.61,.41,'gun',.072)
    m.box(-1.84,22.57,34.51,2.64,1.54,.102,'shell',.064)
    for s in SIDES:
        rail(m,(-1.84+s*1.45,21.86,34.16),(-1.84+s*1.45,23.29,34.16))
