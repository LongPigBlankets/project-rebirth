"""Heavy four-post press, wire-fed additive cell, and powered CNC tooling."""
from manufacturing_vertical import *

def skid(m,x,y):
    m.box(x,y,.11,9.93,5.63,.27,'ink',.112)
    m.box(x,y,.38,9.61,5.28,.76,'cobalt',.19)
    for s in SIDES:
        for i in range(8):
            m.box(x+(2.22+i*.26)*s,y-2.674,.664,.113,.097,.238,'grille')
        m.box(x+4.28*s,y-2.69,.52,.53,.11,.42,'steel')
        for q in SIDES:
            m.cyl(x+4.28*s,y+2.22*q,1.14,.335,.12,'steel')
    for j in range(11):
        m.box(x-3.86+j*.77,y,1.14,.747,4.68,.18,'steel')

def press(m,x,y,i):
    label='Press %d'%i
    m.group(label+' / four columns')
    skid(m,x,y)
    for s in SIDES:
        for q in SIDES:
            u,v=x+3.57*s,y+q*1.87
            for h,r,d,k in [(1.32,.613,.37,'gun'),(1.69,.516,.17,'gantry'),(1.86,.31,5.19,'machined'),
                            (7.05,.549,.18,'gantry'),(8.17,.527,.17,'steel'),(8.34,.34,.27,'ink')]:
                m.cyl(u,v,h,r,d,k,24 if k!='ink' else 6)
            for j in range(8):
                a=tau*j/8
                m.cyl(u+.484*cos(a),v+.484*sin(a),1.68,.043,.12,'steel',6)
        for j in range(7):
            m.rot(x+s*(.36+j*.414),y-2.516,7.54,.211,.035,.576,'ink',(0,-.57,0))
        m.box(x+s*4.39,y,1.22,.316,4.88,5.98,'porcelain',.092)
        glass(m,x,y+s*2.595,1.32,8.57,.031,5.86)
        m.box(x+s*4.17,y-2.61,1.32,.175,.132,5.85,'frameblue')
        m.box(x+s*4.17,y-2.69,2.11,.089,.031,3.32,'service')
        m.cyl(x+s*1.41,y,6.41,.835,3.48,'cobalt',28)
        for z in (6.33,8.39,9.75):m.cyl(x+s*1.41,y,z,.943,.191,'gun',32)
        for t in SIDES:
            m.roundpipe([(x+s*1.41,y+t*.26,9.91),(x+s*1.41,y+t*.26,10.26),
                         (x+s*2.85,y+t*.26,10.26),(x+s*2.85,y+t*.26,8.153)],.091,'steel')
    m.box(x,y,7.23,9.31,5,1,'gantry',.138)
    m.box(x,y,8.23,9.2,4.77,.156,'cobalt')
    controls(m,x+3.71,y-2.88,2.6)
    m.box(x,y,1.32,5.85,3.68,.475,'ironcast',.067)
    for s in SIDES:
        m.box(x+1.316*s,y,1.795,2.33,3.11,.307,'silver',.092)
        m.cyl(x+1.316*s,y,2.102,.926,.153,'gun',32)
        m.cyl(x+1.316*s,y,2.255,.829,.051,'copper',40)
    m.group(label+' / ram',(x,y,4.58))
    m.box(x,y,4.58,8.354,4.93,.651,'cobalt',.142)
    m.box(x,y,4.295,5.85,3.687,.286,'steel')
    for s in SIDES:
        m.cyl(x+s*1.316,y,3.868,.793,.427,'machined',32)
        m.cyl(x+s*1.41,y,5.231,.523,3.23,'machined',32)
        for t in SIDES:m.cyl(x+s*3.57,y+t*1.87,4.434,.583,.936,'gantry')

def printer(m,x,y,i):
    label='Additive %d'%i
    m.group(label+' / deposition chamber')
    skid(m,x,y)
    for s in SIDES:
        u=x+s*4.32
        for t in SIDES:
            m.box(u,y+t*2.297,1.32,.378,.33,6.38,'cobalt')
            m.box(u,y+t*2.297,7.68,.461,.431,.27,'gantry')
            glass(m,x,y+2.29*s,1.32,8.31,.038,6.27)
        m.box(u,y,7.57,.614,4.953,.268,'porcelain')
        m.box(u,y,7.838,.137,4.67,.105,'machined')
        m.box(x,y+s*2.297,7.57,8.47,.325,.263,'fibre')
        glass(m,u,y,1.32,.043,4.265,6.24)
        m.box(x+s*3.95,y,7.31,.114,4.23,.132,'cool')
    # A layered, fluted transmission casing grows around a central opening.
    m.cyl(x,y,1.32,2.06,.242,'graphite',48)
    for j in range(21):
        z=1.68+j*.107
        m.ring(x,y,z,1.47,.067,'machined' if j%3 else 'fibre','Z',48)
    for k in range(14):
        a=tau*k/14
        u,v=x+1.642*cos(a),y+1.642*sin(a)
        m.rot(u,v,2.69,.372,.196,2.193,'silver',(0,0,a))
        m.cyl(u,v,1.573,.163,.14,'steel')
    for k in range(2):
        u=x+3.163*(-1 if k else 1)
        m.box(u,y,1.32,.884,1.416,1.34,'cobalt',.078)
        for d,l,r,c in [(-.46,.92,.72,'copper'),(-.54,.079,.841,'steel'),(.46,.078,.841,'steel'),(-.573,1.14,.213,'ink')]:
            m.rod((u,y+d,2.956),(u,y+d+l,2.956),r,c,28)
        for j in range(9):m.rod((u,y-.45+j*.099,2.956),(u,y-.41+j*.099,2.956),.742,'brass',26)
        m.roundpipe([(u,y+.81,1.43),(u,y+.81,6.96),(u,y+1.94,6.96),(x+4.27*(-1 if k else 1),y+1.94,6.96)],.057,'ink')
    controls(m,x+3.72,y-2.757,2.272)
    m.group(label+' / gantry',(x,y,8))
    m.box(x,y,7.955,9.413,.874,.445,'cobalt',.094)
    for s in SIDES:
        m.box(x+s*4.32,y,7.855,.525,.765,.309,'gun')
        m.rod((x-4.12,y+s*.424,8.317),(x+4.12,y+s*.424,8.317),.101,'inox')
    m.group(label+' / head',(x,y,8))
    m.box(x,y,7.54,1.176,1.245,1.096,'gantry',.108)
    m.cyl(x,y,5.24,.404,2.3,'frameblue',20)
    for j in range(12):m.cyl(x,y,5.34+j*.161,.447,.057,'steel',20)
    m.cyl(x,y,4.62,.219,.632,'machined',16)
    m.cyl(x,y,4.014,.108,.613,'copper',20,.357)
    m.oval(x,y,3.953,.094,.094,.091,'lamp',14)
    m.roundpipe([(x,y,8.628),(x,y,9.044),(x+.8,y,9.044),(x+.8,y,5.856),(x,y,5.856)],.068,'ink')

def cutter(m,x,y,i):
    m.group('Turning centre / tool changer %d'%i)
    m.box(x,y-1.04,6.329,5.81,1.11,.124,'gun')
    for s in SIDES:
        m.rod((x-2.794,y-1.05+.373*s,6.497),(x+2.794,y-1.05+.373*s,6.497),.079,'machined')
    for j in range(9):
        u=x-2.134+j*.531
        m.cyl(u,y+.851,6.328,.193,.153,'gun')
        m.cyl(u,y+.851,6.481,.086,.316+(j%3)*.168,'silver',12)
        m.cyl(u,y+.851,6.797+(j%3)*.168,.088,.143,'copper',12,.037)
    m.group('Turning centre / cutter %d'%i,(x,y,6.68))
    m.box(x,y-1.062,6.571,1.101,1.17,.554,'gantry',.089)
    m.cyl(x,y-1.098,5.039,.294,1.631,'gun')
    m.cyl(x,y-1.098,4.807,.214,.401,'silver',20)
    m.cyl(x,y-1.098,4.139,.081,.688,'brass',12)
    for s in SIDES:
        m.roundpipe([(x+.38*s,y-1.07,6.75),(x+.58*s,y-1.07,6.08),
                     (x+.58*s,y-1.07,4.996),(x+.211*s,y-1.07,4.479)],.067,'cobalt')
        m.cyl(x+.22*s,y-1.069,4.433,.087,.164,'servo')

def tools(sc,key,period):
    for ob in sc.objects:
        if ob.name.startswith(('Press ','Additive ','Turning centre / cutter')):
            if ob.name.endswith('chamber') or ob.name.endswith('columns'):continue
            x,y,z=ob.location
            for f in range(period+1):
                a=tau*f/120+x+y
                if ob.name.startswith('Press'):
                    key(ob,'location',(x,y,z-1.56*(.5-.5*cos(a))**2),f+1)
                elif ob.name.startswith('Additive'):
                    key(ob,'location',(x+(1.47*cos(a) if ob.name.endswith('head') else 0),y+1.47*sin(a),z),f+1)
                else:key(ob,'location',(x+.815*sin(a),y,z),f+1)
