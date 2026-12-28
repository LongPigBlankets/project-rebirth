"""Common attachment datum. Standalone faces south, coupling on the right."""
from equipment import *
import metals_bridges as bridge
from metals_cells import vat
import metals_casting

OUT=ROOT/'art_source/industrial_cores/large/metals/attachments-g1'
SLOTS={'smelting':'west_south','steelmaking':'east_south','wet_refining':'west_north','electrolysis':'east_north'}
palette.update(kiln='594B45',mill='4C6453',brake='6B3C2B',dross='563F34',jade='60988D',bath='148BA2',linerBlue='395465',ironScale='434548')
metals.update(['kiln','mill','brake','ironScale','linerBlue'])

def ports(name):
    fittings={('molten' if name=='steelmaking' and i==0 else 'service_'+str(2+i)):[20,i*1.057,1.52] for i in range(-2,3)}
    if name in ('steelmaking','smelting'):fittings['return']=[20,0,metals_casting.HEIGHT]
    return fittings

# Receiving well spans X 2..14 and Y -10..10. Surrounding pad is continuous.
def cut_ground(sc,x,y,sign):
    plane=sc.objects['Ground']
    a,b=sorted([x+2*sign,x+14*sign])
    verts=[];faces=[]
    for l,r,f,t in [(-420,a,-420,420),(b,420,-420,420),(a,b,-420,y-10),(a,b,y+10,420)]:
        n=len(verts);verts.extend([(l,f,0),(r,f,0),(r,t,0),(l,t,0)])
        faces.append(tuple(range(n,n+4)))
    plane.data.clear_geometry()
    plane.data.from_pydata(verts,[],faces)
    plane.data.update()

def floor(m,pit,*,drain_offsets=None):
    m.group('Paving / movement joints')
    for i in range(10):
        x=i*4-18
        for j in range(15):
            y=j*4-28
            if pit and 2<=x<=14 and abs(y)<=8:
                if x==2:x0,w=1,2
                elif x==14:x0,w=15,2
                else:continue
            else:x0,w=x,4
            m.box(x0,y,0,w,4,.088,'mortar')
            m.box(x0,y,.088,w-.026,3.974,.022,m.vary('paving'),.008)
    for x in [-17.9,17.9]:
        for y in [-26,26]:
            y+=(drain_offsets or {}).get((x,y),0)
            m.box(x,y,.11,2.24,.44,.014,'iron')
            for j in range(20):m.box(x-.998+.105*j,y,.124,.04,.42,.01,'steel')
        for y in range(-21,22,3):m.box(x,y,.111,.105,1.6,.009,'ochre')

def station(m,hot,exposed=False):
    m.group('Service hood / canopy and anchors')
    m.box(18,0,.11,4,6,.24,'concrete',.035)
    for s in SIDES:
        for x in (16.36,19.64):
            m.box(x,s*2.8,.35,.34,.33,.19,'gun')
            m.box(x,s*2.8,.54,.153,.155,4.37,'mill')
            m.beam((x,s*2.8,4.01),(x,s*1.88,4.91),.112,.12,'steel')
        m.box(18,s*2.8,4.74,3.84,.188,.198,'ochre')
        m.box(18+1.64*s,0,4.79,.154,5.82,.146,'iron')
    for j in range(19):
        v=(j-9)*.31
        m.rot(18,v,5.19-.032*abs(j-9),3.89,.332,.09,'peacock',(-.103 if j>0 else .103,0,0))
        m.box(18,v,5.224-.032*abs(j-9),3.87,.044,.048,'duck')
    for s in SIDES:
        m.box(18,2.96*s,4.79,3.91,.08,.11,'steel')
        m.cyl(16.18,s*2.93,.35,.054,4.52,'steel')
    for i in range(-2,3):
        if hot and i==0:continue
        y=i*1.057;x=16.86+abs(i)*.57
        m.group('Service flange %d'%(i+2))
        m.rod((19.81,y,1.52),(20,y,1.52),.296,'gun',24)
        m.rod((19.857,y,1.52),(19.925,y,1.52),.321,'yellow',24)
        if exposed:
            m.roundpipe([(19.81,y,1.52),(x,y,1.52),(x,y,3.55),(16.25,y,3.55)],.167,'inox',.38)
        else:
            m.roundpipe([(19.81,y,1.52),(x,y,1.52),(x,y,.37)],.157,'inox',.38)
            m.cyl(x,y,.35,.23,.15,'iron',24)
        m.rod((18.83,y,1.52),(19.18,y,1.52),.212,'steel',24)
        m.cyl(19,y,1.63,.037,.31,'brass')
        m.ring(19,y,1.93,.176,.027,'railred',n=24)
        for j in range(8):
            a=j*tau/8
            m.rod((19.76,y+.25*cos(a),1.52+.25*sin(a)),(19.83,y+.25*cos(a),1.52+.25*sin(a)),.032,'galv',6)
        m.box(19.4,y,.35,.13,.193,1.029,'iron')

def pot(m,x,y,z,r,h,level):
    # Continuous tapered wall with hollow bore and refractory lining.
    def band(a,b,q,w,c):
        for i in range(64):
            v=i*tau/64;t=v+tau/64
            m.m.solid([[(x+u*cos(A),y+u*sin(A),z+Z) for u,A in [(R-w,v),(R,v),(R,t),(R-w,t)]] for R,Z in [(a,q[0]),(b,q[1])]],c)
    m.cyl(x,y,z,.78*r,.20,'iron',64)
    band(.78*r,r,(.16,h),.17,'kiln')
    band(.78*r-.16,r-.16,(.16,h),.23,'clay')
    for t in [.12,.49,.58,.91,.988]:
        a=(.78+.22*t)*r
        band(a+.115,a+.12,(h*t-.12,h*t+.05),.16,'iron' if t<.95 else 'steel')
    for j in range(20):
        t=tau*j/20;u,v=cos(t),sin(t)
        m.beam((x+.80*r*u,y+.80*r*v,z+.16),(x+r*u,y+r*v,z+h-.1),.085,.12,'iron')
    for s in SIDES:
        m.rod((x+s*r*.86,y,z+h*.535),(x+s*(r+.59),y,z+h*.535),.396,'steel',32)
        m.rod((x+s*(r+.53),y,z+h*.535),(x+s*(r+.72),y,z+h*.535),.49,'iron',32)
    size=(.78+.22*(level-z)/h)*r-.335
    m.cyl(x,y,level-.11,size,.11,'ember',64)
    m.cyl(x,y,level-.01,size-.133,.021,'pool',64)
    for j in range(40):
        a=tau*(j+.5)/40; rad=r-.277
        m.rot(x+rad*cos(a),y+rad*sin(a),z+h-.068,.234,rad*.151,.148,m.vary('fireclay'),(0,0,a))
    for j in range(29):
        a=j*2.4;l=(size-.16)*(.64+.31*sin(j))
        m.rot(x+l*cos(a),y+l*sin(a),level+.014,.15+.12*(j%4),.083,.018,'dross' if j%3==0 else 'ember',(0,0,a))
    light=bpy.data.lights.new('Hot pool','POINT')
    light.energy=1200;light.color=(1,.152,.024);light.shadow_soft_size=1.6
    ob=bpy.data.objects.new('Hot pool',light)
    bpy.context.scene.collection.objects.link(ob);ob.location=(x,y,level+.43)

def bin_set(m,x,y,w,height):
    m.group('Charge bin %g'%x)
    hopper(m,x,y,1.4,w,w,height-1.4,'mill')
    for s in SIDES:
        for q in SIDES:
            a=x+s*(w/2-.18);b=y+q*(w/2-.18)
            m.box(a,b,.11,.52,.53,.3,'concrete')
            m.box(a,b,.41,.225,.22,height-.46,'gun')
            m.beam((a,b,.6),(x+s*.54,b,height-.44),.12,.12,'steel')
        for j in range(-2,3):
            m.box(x+j*w*.18,y+s*w/2,height-.58,.08,.112,.581,'steel')
    m.box(x,y,height,w-.13,w-.13,.024,'rock')
    for i in range(160):
        a,b=[m.rand.uniform(-1,1) for _ in range(2)]
        h=height+.43*(1-max(abs(a),abs(b)))
        m.rot(x+a*(w/2-.27),y+b*(w/2-.27),h,.34,.29,.24,m.vary(m.rand.choice(['rock','iron','slate','soil'])),(i,i*3,i*7))

def stand(m,x,y,w,h):
    m.box(x,y,.11,w+.34,w+.32,.47,'concrete',.046)
    m.box(x,y,.58,w+.12,w+.12,.11,'iron')
    m.box(x,y,.69,w*.28,w,h-.69,'mill')
    for s in SIDES:
        m.box(x+s*w*.46,y,.69,.09,w,h-.69,'mill')
        for q in SIDES:m.cyl(x+s*w*.54,y+q*w*.46,.69,.059,.09,'steel',6)
    m.box(x,y,h-.19,w+.14,w+.16,.19,'steel')

def gantry(m,y,x,h,plates=False,tracks_only=False):
    m.group('Crane track / stanchions')
    m.window_bays=[]
    for s in SIDES:
        a=s*14
        for j in range(6):
            v=-21+8*j
            # Clear the sunken tracks and the central pipe manifold.
            u=a+(.89 if not plates and s>0 else 0)
            stand(m,u,v,.78,10.03)
            m.box((a+u)*.5,v,9.64,abs(u-a)+1.08,1.12,.39,'gun')
            for q in SIDES:
                if 0<=j+q<=5:m.beam((u,v,7.43),(a,v+2.72*q,10.15),.27,.23,'mill')
            if j in [0,4]:
                for q in SIDES:m.beam((u+q*.082,v,4.35+3.41*q),(u+q*.082,v+8,4.35-3.41*q),.16,.21,'mill')
        m.box(a,-1,10.03,.31,42,1.02,'mill')
        for z in (10.03,11.01):m.box(a,-1,z,.97,42,.14,'gun')
        m.box(a,-1,11.15,.18,42,.15,'inox')
        for v in [-21.82,19.82]:
            m.box(a,v,11.15,.49,.33,.74,'oxide')
        deck(m,a+s*.99-.49,a+s*.99+.49,-21.35,19.48,10.92,'bl' if s<0 else 'br')
        for v in range(-21,20,3):
            m.box(a+s*.82,v,10.65,1.67,.16,.156,'steel')
            m.beam((a,v,10.09),(a+s*1.45,v,10.69),.093,.112,'gun')
        cage(m,a+s*.99,-21.46,.11,10.92)
    if not tracks_only: lifting_bridge(m,y,x,h,plates)

def lifting_bridge(m,y,x,h,plates=False):
    bridge.girders(m,y,x)
    bridge.cabin(m,x,y)
    bridge.hoist(m,x,y,h)
    if plates:
        bridge.comb(m,x,y,h,True)
        return
    m.group('Hot metal / trunnion yoke')
    m.box(x,y,h,8.97,.777,.93,'gantry',.09)
    for z in [h,h+.91]:m.box(x,y,z,9.12,.98,.138,'gantrylip')
    for s in SIDES:
        u=x+s*4.25
        m.rod((x,y,h+1.67),(x+s*2.66,y,h+.78),.115,'gun',18)
        for t in SIDES:m.box(u,y+t*.34,h-.48,.57,.21,1.91,'gantry',.08)
        m.rod((u,y-.63,h-.21),(u,y+.63,h-.21),.243,'iron',20)
        pts=[(u,y,h-.22),(u,y,h-1.58)]
        pts+=[(u-s*.61*(1-cos(t*pi/14)),y,h-1.58-.708*sin(t*pi/14)) for t in range(1,14)]
        m.tube(pts,.217,'gun',16)
        for j in range(4):m.rot(x+s*(.64+.46*j),y-.399,h+.528,.158,.028,.91,'iron',(0,.53,0))

def rectifier(m,x,y):
    m.group('Transformer %g'%x)
    plinth(m,x,y,6.18,6.89)
    m.box(x,y,.493,4.58,4.11,6.17,'gun',.31)
    for s in SIDES:
        for j in range(24):
            m.box(x+(j-11.5)*.196,y+s*2.399,.86,.084,.923,5.37,'steel')
            m.box(x+s*2.69,y+(j-11.5)*.163,.86,.888,.09,5.38,'mill')
        for z in [1.1,5.9]:m.box(x,y+s*2.81,z,4.75,.12,.144,'galv')
    m.box(x,y,6.66,4.88,4.45,.192,'steel',.13)
    for j in [-1,0,1]:
        u=x+j*1.46
        m.cyl(u,y,6.85,.248,1.84,'brake')
        for i in range(8):m.cyl(u,y,7+i*.183,.374,.116,'kiln',20,.28)
        m.cyl(u,y,8.69,.161,.41,'copper')
        m.roundpipe([(u,y,9.09),(u,y+3.26,9.09),(u,y+3.26,.19)],.112,'copper',.474)
        m.box(u,y+3.26,.11,.48,.48,.29,'steel')
