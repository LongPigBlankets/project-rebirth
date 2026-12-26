from yard import *
from refinery import fan

def cooling(m,x,y,n=3,w=2,z=5.7):
    a=x-1.92*w;b=x+1.92*w;c=y-1.92*n;d=y+1.92*n
    m.group('Air cooler support %.1f %.1f'%(x,y))
    for i in range(n):
        frame(m,a,b,c+3.84*i,c+3.84*(i+1),[z-.86],back=i==n-1)
    deck(m,a-.19,b+.19,c-.28,d+.18,z-.89,'flr')
    rail(m,(a-.19,d+.18,z-.89),(x-.51,d+.18,z-.89))
    rail(m,(x+.51,d+.18,z-.89),(b+.19,d+.18,z-.89))
    deck(m,x-.54,x+.54,d+.18,d+.764,z-.89,'lr')
    cage(m,x,d+.839,.11,z-.89,side=1)
    for j in range(w):
        u=a+1.92+j*3.84
        m.roundpipe([(u,c-.57,.115),(u,c-.57,z-1.69),(u,c+1.45,z-1.69),(u,c+1.45,z-.74)],.163,'inox')
        for i in range(n):fan(m,u,c+1.92+i*3.84,z)
    m.group('Cooler return')
    for j in range(n*6):m.rod((a,c+j*.64,z-.66),(b,c+j*.64,z-.66),.11,'iron')

def drumfield(m,x,y,n=3):
    m.group('Feed treatment %g %g'%(x,y))
    for i in range(n):
        u=x+(i-(n-1)*.5)*4.55
        drum(m,u,y,2.57,1.72,9.52,axis='Y')
        for s in SIDES:
            m.roundpipe([(u,y+s*3,4.07),(u,y+s*3,5.66),(u+1.97,y+s*3,5.66),(u+1.97,y+s*3,.115)],.152,'steel',.44)
            collar(m,u,y+s*3,4.86,.226,'gun',.125,8)
        for j in range(4):m.ring(u,y-2.43+j*1.62,2.57,1.728,.04,'galv','Y',40)

def silo(m,x,y,r,h,k='inox',band='viridian'):
    m.group('Tank %+.1f %+.1f'%(x,y))
    m.cyl(x,y,.11,r+.224,.54,'concrete',52)
    m.cyl(x,y,.65,r,h-.65,k,64)
    m.oval(x,y,h,r,r,r*.213,k,52)
    for j in range(2,int(h),2):m.cyl(x,y,j,r+.021,.055,'steel',56)
    for z in [1.17,h-.356]:collar(m,x,y,z,r+.046,band,.663,26)
    m.cyl(x,y,h+.17*r,.54,.51,'inox',32)
    collar(m,x,y,h+.17*r+.411,.68,'steel',.167)
    for t in [.42,1.006]:
        for j in range(56):
            a=j*tau/56; b=a+tau/56
            if abs((a+b)*.5-(tau-.927))<.53/r:continue
            m.rod((x+(r+.08)*cos(a),y+(r+.08)*sin(a),h+.168+t),(x+(r+.08)*cos(b),y+(r+.08)*sin(b),h+.168+t),.044,'yellow',8)
    for t in [1,2.7,4.44]:
        u=x+r*.67*cos(t); v=y+r*.67*sin(t)
        m.cyl(u,v,h+.105*r,.331,.623,'steel')
        collar(m,u,v,h+.105*r+.5,.398,'gun',.09,8)
    m.box(x+.6*(r+.23),y-.8*(r+.23),h+.067,.83,.71,.135,'steel')
    m.ring(x,y,h+.1,r+.08,.13,'steel','Z',56)
    for i in range(ceil(tau*r/1.38)):
        a=i*tau/ceil(tau*r/1.38)
        if abs(a-(tau-.927))<.48/r:continue
        m.cyl(x+(r+.08)*cos(a),y+(r+.08)*sin(a),h,.041,1.2,'yellow',8)
    m.rod((x,y-r+.125,2.62),(x,y-r-.25,2.62),.681,'gun',32)
    m.rod((x,y-r-.245,2.62),(x,y-r-.336,2.62),.622,'galv',32)
    for i in range(14):
        t=i*pi/7
        m.rod((x+.561*cos(t),y-r-.322,2.62+.561*sin(t)),(x+.561*cos(t),y-r-.41,2.62+.561*sin(t)),.049,'brass',6)
    # Ladder lies along a tangent off the front-right quadrant.
    v=y-.8*(r+.45);u=x+.6*(r+.45)
    cage(m,u,v,.14,h+.29)
    for z in range(1,int(h)+1,3):m.box(u,v+.33,z,.69,.746,.091,'steel')
    m.roundpipe([(x,y,h+.21*r),(x,y,h+2.14),(x,y+r+.52,h+2.14),(x,y+r+.52,.115)],.204,'steel',.627)
    for j in range(3,int(h),4):
        m.box(x,y+r+.234,j,.217,.623,.129,'gun')
        collar(m,x,y+r+.52,j,.258,'viridian',.108,6)

def column(m,x,y,r,top,levels,band='railred',sign=1):
    m.group('Distillation column %g %g'%(x,y))
    m.cyl(x,y,.11,r+.454,.74,'concrete',64)
    m.cyl(x,y,.85,r,3.93,'graphite',56)
    m.cyl(x,y,4.78,r,top-4.78,'inox',64)
    m.oval(x,y,top,r,r,r*.481,'inox',56)
    collar(m,x,y,1.11,r+.162,'steel',.338,24)
    for j in range(16):
        a=j*pi/8
        m.rot(x+r*cos(a),y+r*sin(a),2.61,.28,.16,3.36,'gun',(0,0,a))
    for j in range(5,int(top),2):m.cyl(x,y,j,r+.024,.058,'galv',64)
    for i,z in enumerate(levels):
        ring_walk(m,x,y,z,r,1.21,.13 if r>=4 else .326,-sign if r==6 and z in (12.9,34.8) else 0)
        collar(m,x,y,z-.699,r+.039,band if r==6 or i%2==0 else 'gun',1.02 if r==6 else .529,24)
        m.rod((x,y-r+.042,z+.63),(x,y-r-.21,z+.63),.342,'steel',28)
        m.rod((x,y-r-.21,z+.63),(x,y-r-.254,z+.63),.271,'gun',28)
        m.box(x-r-.263,y,z-.39,.719,.146,.11,'steel')
        # Fan side draws across the face, with a short hanger on every outlet.
        if i==len(levels)-1:continue
        u=x+(i-(len(levels)-2)*.5)*min(.723,r*.315)*sign
        v=y-r-1.647-.43*(i%2)
        m.roundpipe([(u,y-r*.57,z+2.68),(u,v,z+2.68),(u,v,.123)],.17,'silver',.617)
        m.rod((u,y-r-.52,z+2.68),(u,y-r-.29,z+2.68),.259,'gun',20)
        m.box(u,v+.618,z-.133,.164,1.509,.136,'gun')
        collar(m,u,v,1.53,.247,'steel',.115,6)
    cage(m,x-r-.61,y,.115,levels[-1])
    m.cyl(x,y,top+r*.41,r*.208,1.13,'steel',36)
    collar(m,x,y,top+r*.48+.393,r*.242,'gun',.189,14)


def ring_walk(m,x,y,z,r,extra,skip,bridge=0):
    inner=r+.02;outer=r+extra
    for j in range(40):
        a=tau*(j+.5)/40
        u,v=cos(a),sin(a)
        if skip and abs(v)<skip and u<0:continue
        m.rot(x+u*(inner+outer)/2,y+v*(inner+outer)/2,z-.069,outer-inner,2*pi*outer/40+.008,.115,'gun',(0,0,a))
        if j%5==0:m.beam((x+r*u,y+r*v,z-.74),(x+outer*u,y+outer*v,z-.1),.096,.091,'steel')
        if bridge*u>0 and .155<v<.39:continue
        for b in [.47,.98]:
            m.rod((x+outer*cos(a-pi/40),y+outer*sin(a-pi/40),z+b),(x+outer*cos(a+pi/40),y+outer*sin(a+pi/40),z+b),.033,'yellow')
        if j%2==0:m.cyl(x+outer*u,y+outer*v,z-.069,.035,1.08,'yellow',8)
