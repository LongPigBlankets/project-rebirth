from works import *

def tower(m,x,y,r,levels,lines):
    h=levels[-1]+1.26
    m.group('Fractionation %.1f m'%h)
    m.cyl(x,y,.11,r+.247,.41,'concrete',56)
    m.cyl(x,y,.52,r,2.12,'graphite',56)
    m.cyl(x,y,2.64,r,h-2.64,'inox',64)
    m.oval(x,y,h,r,r,r*.53,'inox',48)
    collar(m,x,y,.58,r+.107,'steel',.102,24)
    for j in range(int((h-2.8)/.91)):
        m.cyl(x,y,2.802+j*.91,r+.008,.023,'galv',64)
    for j in range(16):
        a=j*pi/8
        m.rot(x+(r+.039)*cos(a),y+(r+.039)*sin(a),1.22,.13,.092,1.18,'gun',(0,0,a))
    for i,z in enumerate(levels):
        balcony(m,x,y,z,r,1.017,.263)
        if i%2==0:collar(m,x,y,z-.87,r+.059,'A32F25',.81,20)
        else:collar(m,x,y,z-.47,r+.045,'922827',.48,20)
        m.rod((x,y-r+.086,z+.39),(x,y-r-.08,z+.39),.201,'steel',24)
        m.rod((x,y-r-.081,z+.39),(x,y-r-.101,z+.39),.15,'gun',24)
        m.box(x-r-.25,y,z-.35,.55,.114,.093,'steel')
    cage(m,x-r-.54,y,.118,levels[-1])
    # Stagger the independent side draws clear of the circular walkways.
    for i,z in enumerate(levels[:lines]):
        u=x+(-.39+.465*i if r<1.6 else -.3-.44*i)
        v=y-r-1.35-.381*i
        a=z+2.35
        m.roundpipe([(u,y-.15*r,a),(u,v,a),(u,v,.123)],.129,'inox',.44)
        m.rod((u,y-r-.4,a),(u,y-r-.26,a),.192,'gun',24)
        collar(m,u,v,1.66+.35*i,.193,'steel',.09,8)
        m.box(u,v,.106,.34,.34,.132,'iron')
        m.box(u,v+.26+.19*i,z-.066,.158,.71+.39*i,.086,'steel')
    m.cyl(x,y,h+.36*r,.366,.616,'gun')
    collar(m,x,y,h+.53*r+.17,.468,'steel')
    return h

def fan(m,x,y,z):
    m.group('Fan deck • shrouds and guards')
    m.box(x,y,z-.58,3.64,3.64,.63,'galv',.075)
    m.cyl(x,y,z+.044,1.671,.178,'graphite',64)
    for b in [.075,.22,.45]:m.ring(x,y,z+b,1.656,.043,'silver','Z',64)
    for i in range(64):
        a=i*pi/32
        m.rot(x+1.673*cos(a),y+1.673*sin(a),z+.269,.055,.173,.367,'steel',(0,0,a))
    m.group('Air cooler rotor %.2f %.2f'%(x,y),(x,y,z+.318))
    for j in range(8):
        t=j*pi/4
        m.rot(x+.914*cos(t),y+.914*sin(t),z+.318,1.272,.33,.059,'galv',(.275,0,t-.118))
    m.cyl(x,y,z+.235,.278,.183,'silver',32)
    m.cyl(x,y,z+.42,.112,.066,'gun')
    m.group('Fan deck • shrouds and guards')
    for i in range(1,10):m.ring(x,y,z+.512,i*.166,.011,'gun','Z',40)
    for i in range(12):
        t=tau*i/12
        m.rod((x,y,z+.527),(x+1.651*cos(t),y+1.651*sin(t),z+.468),.019,'gun')

def build(m):
    hall(m,.17,11.38,11.74,7.34,7.88,1.58,'ivory','steel','oxide',False)
    cabin(m,-4.894,-10.54,3.22,5.94,1.453,3.76)
    a=tower(m,-3.89,1.096,1.214,[3.34,7.58,11.82,16.06,20.3],4)
    b=tower(m,2.753,2.876,2.151,[3.34,7.58,11.82,16.06],3)
    m.group('Overheads and steel rack')
    # Each overhead is independently supported to the air cooler header.
    for x,y,h,u,v,entry in [(-3.89,1.096,a,-.988,-3.089,-.381),(2.753,2.876,b,5.799,-1.355,4.21)]:
        t=h+2.246
        m.roundpipe([(x,y,h+.36),(x,y,t),(u,y,t),(u,v,t),(u,v,3.577),(entry,v,3.577),(entry,-5.54,3.577),(entry,-5.54,4.361)],.286,'inox',.829)
        for i in range(5):
            z=5.99+i*(t-7.2)/4
            collar(m,u,v,z,.331,'steel',.114,12)
        for side in [-1,1]:
            q=u+.431*side
            m.box(q,v+.29,.108,.537,.591,.4,'concrete',.037)
            m.box(q,v+.29,.502,.129,.145,t-1.34,'graphite')
            m.box(q,y,t-.68,.158,.23,.341,'steel')
            m.box(q,(v+y)/2,t-.61,.16,y-v+.63,.203,'gun')
            m.beam((q,v+.29,t-3.46),(q,y,t-.61),.144,.156,'gun')
        for i in range(5):
            z=1.34+i*(t-2.33)/4
            m.box(u,v+.3,z,.991,.131,.187,'gun')
            m.beam((u-.416,v+.391,z),(u+.416,v+.391,z+(t-2.33)/4 if i<4 else z),.071,.082,'steel')
        m.box(u,y,t-.518,.936,.21,.201,'steel')
    m.group('Air cooler • support and heat exchange')
    frame(m,-1.84,5.77,-11.77,-4.35,[4.57],back=False)
    deck(m,-2.284,6.21,-12.19,-3.925,4.446,'flr')
    rail(m,(-2.284,-3.925,4.446),(2.86,-3.925,4.446))
    rail(m,(3.85,-3.925,4.446),(6.21,-3.925,4.446))
    cage(m,3.35,-3.84,.11,4.446,side=1)
    for u in [-1.84,1.96,5.77]:
        m.box(u,-8.06,4,.207,7.742,.34,'gun')
        for v in [-11.77,-4.35]:
            if u==1.96:
                m.box(u,v,.116,.29,.36,4.179,'graphite')
                m.box(u,v,.106,.56,.66,.334,'concrete')
            for s in [-1,1]:
                if -2<u+1.35*s<6:m.beam((u,v,2.31),(u+s*1.35,v,4.18),.155,.139,'gun')
    for x in [.098,3.83]:
        for y in [-9.94,-6.18]:fan(m,x,y,5.383)
    for i in range(21):
        m.rod((-1.52,-11.54+.34*i,4.683),(5.48,-11.54+.34*i,4.683),.084,'iron')
    m.group('Receiver and reflux pumps')
    drum(m,1.081,-13.92,1.744,1.027,4.57,'ivory')
    m.roundpipe([(.15,-11.22,4.366),(.15,-11.22,3.615),(.15,-12.66,3.615),(1.081,-12.66,3.615),(1.081,-13.92,3.53),(1.081,-13.92,2.42)],.14,'inox')
    collar(m,1.081,-13.92,2.916,.219,'steel')
    for v in [-14.87,-13.31]:
        m.box(5.23,v,.106,2.483,1.21,.313,'concrete')
        m.box(5.23,v,.41,2.337,1.05,.139,'gun')
        drive(m,5.55,v,.94,'oxide',1.249,.346)
        m.rod((4.268,v,.94),(4.633,v,.94),.382,'oxide',28)
        m.roundpipe([(4.281,v,.94),(3.007,v,.94),(3.007,-13.92,.94)],.104,'iron')
        m.roundpipe([(4.417,v,1.23),(4.417,v,1.836),(6.45,v,1.836)],.086,'silver')
        valve(m,4.399,v-.106,1.587,.143,'red')
    m.roundpipe([(6.45,-14.87,1.836),(6.45,-.51,1.836),(6.45,-.51,3.06),(3.92,-.51,3.06),(3.92,1.81,3.06)],.094,'inox')
    for y in [-13.3,-10.51,-6.17,-2.54]:
        m.box(6.452,y,.107,.12,.11,1.68,'gun')
        m.box(6.452,y,1.67,.264,.21,.085,'steel')
    sockets(m,[(-1,9,.65,'column'),(-1,-7,.45,'exchanger'),(1,9,.65,'settler'),(1,-7,.45,'condenser')])
    m.front=(.311,-1,.413)
    m.detail=((.47,-1,.886),(1.48,-8.68,3.5),16.7)


    m.group('Receiver • bolted inspection plates')
    for sign in [-1,1]:
        u=1.081+sign*2.84
        m.rod((u,-13.92,1.744),(u+.05*sign,-13.92,1.744),.401,'steel',36)
        for j in range(10):
            a=j*tau/10
            v=-13.92+.331*cos(a);z=1.744+.331*sin(a)
            m.rod((u,v,z),(u+sign*.097,v,z),.034,'brass',6)
    for j in [-.59,1.74]:
        m.rod((j,-14.78,1.744),(j,-14.991,1.744),.212,'gun',32)
        m.rod((j,-14.991,1.744),(j,-15.041,1.744),.264,'steel',32)
        for i in range(8):
            a=i*pi/4
            x=j+.21*cos(a);z=1.744+.21*sin(a)
            m.rod((x,-15.033,z),(x,-15.079,z),.021,'brass',6)
