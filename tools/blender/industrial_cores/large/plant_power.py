"""TL3 open-cycle gas station, Blender +Y is the grid end."""
from power_grid import *

PORTS={
    'gas_in':(11,-60,.45,'gas',.263),
    'water_in':(-15,-60,.65,'liquid',.276),
    'electricity_out':(-3,60,20.5,'electricity',.438),
    'exhaust_out':(13,60,3.2,'exhaust',.787),
    'hot_water_out':(15,60,1.05,'hot_water',.271),
    'coolant_in':(17,60,.65,'liquid',.271),
}

def connectors(m):
    m.group('Water main')
    m.roundpipe([(-15,-59.94,.65),(-15,19.2,.65),(-13.53,19.2,.65)],.193,'blue')
    for y in range(-58,19,4):m.box(-15,y,.11,.49,.243,.416,'gun')
    for name,(x,y,z,mode,r) in PORTS.items():
        m.group('Terminal / '+name)
        sign=y/60
        m.rod((x,y-sign*.173,z),(x,y-sign*.013,z),r,'gun',32)
        m.rod((x,y-sign*.022,z),(x,y,z),r*.76,'black',28)
        m.rod((x,y-sign*.06,z),(x,y-sign*.024,z),r*1.014,
              'hazard' if mode in ('gas','electricity') else 'silver',32)
        for j in range(10):
            a=tau*j/10
            u=x+r*.898*cos(a); h=z+r*.898*sin(a)
            m.rod((u,y-sign*.202,h),(u,y-sign*.162,h),.027,'inox',6)
            m.rod((u,y-sign*.028,h),(u,y-sign*.002,h),.032,'inox',6)
    m.group('District return skid')
    for x in [11.99,15.75]:
        m.box(x,56.32,.106,.442,.64,.51,'concrete')
        m.box(x,56.32,.602,.226,.255,3.41,'gun')
    m.box(13.87,56.32,2.301,4.1,.456,.249,'gun')
    for x in [12.13,13.87]:
        m.box(x,59.14,.11,.452,.46,.353,'concrete')
        m.box(x,59.14,.462,.151,.2,1.88,'steel')
    m.box(13,59.14,2.335,2.08,.258,.218,'gun')

def markers(scene):
    d={}
    for key,(x,y,z,mode,_) in PORTS.items():
        ob=bpy.data.objects.new('Port_'+key,None)
        scene.collection.objects.link(ob); ob.location=(x,y,z); ob.empty_display_size=.29
        kind='out' if key.endswith('_out') else 'in'
        d[key]=dict(id=key,offset=[(x+19)//2,0 if y>0 else 59],height=z,
                    direction='north' if y>0 else 'south',transport_class=mode,kind=kind)
        for field in ('direction','transport_class','kind'):ob[field]=d[key][field]
    scene['terminals']=json.dumps(d)
    return d

def transfer_stations(m):
    m.ends={}
    for s in SIDES:
        for v in (-30,30):
            key=('west' if s<0 else 'east')+('_north' if v>0 else '_south')
            m.group('Transfer station / '+key)
            m.box(18*s,v,.11,4,6,.32,'concrete',.093)
            m.box(17.322*s,v,.424,1.975,5.169,2.46,'zinc',.068)
            for t in SIDES:
                m.box(18*s,v+t*2.746,.429,3.934,.134,.061,'hazard')
                rail(m,(16.22*s,v+t*2.821,.43),(19.83*s,v+t*2.821,.43))
            for i in range(-2,3):
                y=v+i*1.057
                m.rod((18.08*s,y,1.52),(19.91*s,y,1.52),.204,'inox',24)
                m.rod((19.815*s,y,1.52),(20*s,y,1.52),.296,'gun',24)
                m.rod((19.741*s,y,1.52),(19.816*s,y,1.52),.304,'hazard',24)
                m.box(19.365*s,y,.426,.156,.167,.923,'gun')
                m.box(18.301*s,y,2.119,.037,.845,.494,'steel')
                for j in range(4):m.box(18.348*s,y,2.209+.092*j,.079,.726,.034,'graphite')
            m.ends[key]=[20*s,v,1.52]
            m.group('Station utility trenches')
            for i in range(6):m.box(s*(15.74-.41*i),v,.11,.392,1.56,.051,'gun')

def build(m):
    m.window_bays=[]
    for y in ROWS:
        for x in AXES:train(m,x,y)
        stack(m,y)
    gas(m)
    store(m,-9.2,19.2,22)
    store(m,3.1,19.2,20.4)
    m.group('Water circulation')
    for u in [-10,-3,4]:pump(m,u,11.75,'china',.895)
    m.group('Boiler feed manifold')
    for x in (-10,-3,4):
        m.roundpipe([(x-1.5,11.75,1.24),(x-2.43,11.75,1.24),(x-2.43,10.59,1.24)],.174,'blue')
    m.rod((-12.43,10.59,1.24),(1.57,10.59,1.24),.198,'blue',24)
    for x in range(-12,2,3):m.box(x,10.59,.11,.177,.307,1.01,'steel')
    control(m)
    switchyard(m)
    recovery(m)
    circulation(m)
    connectors(m)
    m.front=(.82,-1,.495)
    m.detail=((.59,-1,.97),(-2,-45,3.88),35)
