from shells import *

def louvre(m,x,y,z,w=1.15,d=1.18,h=.87):
    B=m.box
    B(x,y,z,w,d,h,'galv',.038)
    B(x,y-d/2,z+.089,w-.152,.056,h-.157,'black')
    for j in range(6):m.rot(x,y-d/2-.04,z+.13+j*(h-.21)/6,w-.19,.154,.036,'steel',(-.39,0,0))
    B(x,y,z+h,w+.11,d+.14,.073,'steel')

def conveyor(m,x,y,z,w,d,k='gun'):
    feet(m,x,y,.11,w-.265,d-.17,z-.28)
    m.box(x,y,z-.138,w,d,.132,k)
    for j in range(ceil(w/.143)):
        X=x+w*((j+.5)/ceil(w/.143)-.5)
        m.rod((X,y-d*.5,z),(X,y+d*.5,z),.066,'galv',10)
    for a in [-1,1]:
        m.box(x,y+a*d*.5,z-.153,w+.087,.062,.212,'steel')
        for i in range(ceil(w/.374)):
            m.box(x-w/2+i*.374+.11,y+a*d*.5,z-.101,.064,.084,.064,'gun')

def cylinder(m,x,y,z,r,l,k='silver',axis='Y',ends=True):
    def p(t,h=0):return (x,y+t,z+h) if axis=='Y' else (x+t,y,z+h)
    m.rod(p(-l/2),p(l/2),r,k,40)
    for i in [-.5,-.3,.3,.5]:
        a,b,_=p(l*i)
        m.ring(a,b,z,r,.037,'steel',axis)
        if abs(i)==.5 and ends:
            m.oval(a,b,z,r if axis=='Y' else r*.35,r*.35 if axis=='Y' else r,r,k,26)
        if abs(i)==.3:
            m.box(a,b,.103,1.52*r if axis=='Y' else .293,1.52*r if axis=='X' else .293,z-.636*r-.103,'gun')
            m.box(a,b,.107,1.76*r if axis=='Y' else .479,1.76*r if axis=='X' else .479,.117,'steel')

def gauge(m,x,y,z,r=.152,needle=True):
    m.rod((x,y,z),(x,y-.164,z),r,'iron',24)
    m.rod((x,y-.164,z),(x,y-.171,z),r*.88,'white',24)
    if needle:m.rod((x,y-.18,z),(x-.43*r,y-.18,z+.53*r),r*.079,'red',7)
    for i in range(9):
        a=pi*(i/8-.5);m.box(x+.698*r*sin(a),y-.18,z+.698*r*cos(a),.016,.016,.021,'black')

def flange(m,x,y,z,r,axis='Y',k='steel'):
    p=Vector((x,y,z));u,v,n=({'Y':('X','Z','Y'),'X':('Y','Z','X'),'Z':('X','Y','Z')}[axis])
    dirs={'X':Vector((1,0,0)),'Y':Vector((0,1,0)),'Z':Vector((0,0,1))}
    n,u,v=dirs[n],dirs[u],dirs[v]
    for a in (-1,1):m.rod(p+n*r*a*.011,p+n*r*a*.24,r*1.46,k,28)
    for j in range(10):
        a=tau*j/10;pt=p+r*1.233*(u*cos(a)+v*sin(a))
        m.rod(pt-n*r*.31,pt+n*r*.31,r*.104,'gun',6)

def stairs(m,x,y,z,n,w=1,run=.26,low=.1):
    # Ascending toward +X from (x,y,low) to (x+n*run,y,z).
    rise=(z-low)/n
    for j in range(n):
        m.box(x+(j+.5)*run,y,low+(j+1)*rise-.066,run+.018,w,.065,'steel')
        m.box(x+j*run,y,low+(j+1)*rise-.068,.039,w,.069,'yellow')
    for a in [-1,1]:
        Y=y+a*(w/2-.04)
        m.beam((x,Y,low),(x+n*run,Y,z-.13),.097,.132,'gun')
        rail(m,(x+.06,Y,low+.071),(x+n*run,Y,z))

def chimney(m,x,y,z,w,h):
    B=m.box
    B(x,y,z,w-.02,w-.02,h,'brick')
    for j in range(ceil(h/.14)):
        for a in [-1,1]:
            for i in range(3):
                xx=(i-1)*w/3
                B(x+xx,y+a*w/2,z+j*.14,w/3-.01,.04,.129,m.vary('brick'))
                B(x+a*w/2,y+xx,z+j*.14,.04,w/3-.01,.129,m.vary('brick'))
    B(x,y,z+h,w*1.18,w*1.18,.129,'stone')
    B(x,y,z+h+.126,w*.826,w*.826,.009,'black')

def monitor_roof(m,x,y,z,w,d,n=3,h=1.27):
    # Sawteeth with glazed northlights on the short slope.
    m.group('Northlights')
    run=w/n
    for i in range(n):
        X=x-w*.5+i*run;ridge=X+run*.69
        for a in [-1,1]:
            dx=(ridge-X if a==-1 else X+run-ridge)
            length=hypot(dx,h);pitch=a*atan2(h,dx);Y=y-d*.5
            m.rot(ridge+a*dx*.5,y,z+.5*h,length,d,.103,'steel' if a<0 else 'clear',(0,pitch,0))
            for j in range(1+ceil(d/.55)):
                m.rot(ridge+a*dx*.5,Y+j*d/ceil(d/.55),z+.5*h+.052,length,.054,.083,'gun',(0,pitch,0))
            if a>0:
                for j in (.33,.66):
                    m.box(ridge+j*dx,y,z+(1-j)*h+.064,.066,d,.065,'gun')
            for j in range(ceil(dx/.158)):
                u=(j+.5)/ceil(dx/.158)
                for sign in [-1,1]:
                    if m.key!='garage':
                        m.box(ridge+a*u*dx,y+sign*(d*.5-.104),z-.044,dx/ceil(dx/.158),.147,h*(1-u)+.047,'slate')
            if m.key=='garage':
                for row in range(int(h/.136)):
                    span=dx*(1-(row+.57)*.136/h)
                    n=ceil(span/.326)
                    for j in range(n):
                        for sign in [-1,1]:
                            m.box(ridge+a*(j+.5)*span/n,y+sign*(d*.5-.106),z+.136*row,span/n-.004,.154,.131,m.vary('brick'))
        m.box(ridge,y,z+h-.01,.202,d+.081,.124,'gun')
    drain(m,x,y-d/2-.029,z-.086,w)

def cloth_roll(m,x,y,z,r,length,k,axis='Y',core='board'):
    def pt(t):return (x+t,y,z) if axis=='X' else (x,y+t,z)
    m.rod(pt(-length*.5),pt(length*.5),r,k,32)
    m.rod(pt(-length*.5-.036),pt(length*.5+.036),r*.299,core,16)
    for a in [-1,1]:
        for factor in [.49,.702,.96]:
            m.ring(*pt(a*length*.5),r*factor,.008,k+':0.75',axis,24)
    m.rod(pt(-length*.5-.041),pt(length*.5+.041),r*.173,'earth')

def bale(m,x,y,z,w=1.21,d=.865,h=.832,k='cloth'):
    for j in range(4):
        m.box(x,y,z+j*h*.25,w-.043*m.rand.random(),d-.038*m.rand.random(),h*.27,m.vary(k),.092,.961)
    for i in [-1,1]:
        m.box(x+i*.264*w,y,z,.042,d+.02,h+.031,'oak')
        m.box(x,y+.282*d*i,z,w+.02,.034,h+.026,'old')

def longroof(m,x,y,w,d,z,rise,k='steel',tiles=False,sky=True,skin=None):
    m.group('Truss canopy')
    B=m.box;run=w*.5;angle=atan2(rise,run);L=hypot(run,rise)
    beam='oak' if m.t<=2 else 'gun'
    spans=round((d-.96)/3.4) if skin else ceil(d/3.65)
    for j in range(1+spans):
        Y=y+(d-(.96 if skin else .48))*(j/spans-.5)
        if skin and not tiles and j==0:continue
        if skin and not tiles and j in (1,2):
            # Raised tie clears the pulper canopy and steam headers.
            B(x,Y,z+rise*.55,run*.84,.189,.181,beam)
            for a in (-1,1):
                X=x+(run-.31)*a
                B(X,Y,.103,.207,.244,z-.087,beam)
                m.beam((X+.196*a,Y,z-.07),(x,Y,z+rise-.078),.196,.18,beam)
                m.beam((X,Y,z-1.23),(X-a*1.48,Y,z+.327),.156,.16,beam)
            continue
        B(x,Y,z-.19,w-.27,.182,.204,beam)
        B(x,Y,z-.139,.154,.161,rise+.053,beam)
        for a in [-1,1]:
            X=x+(run-.31)*a
            B(X,Y,.103,.207,.244,z-.087,beam)
            B(X,Y,.103,.413,.439,.724,'stone' if tiles else 'concrete')
            m.beam((X,Y,z-1.23),(X-a*1.248,Y,z-.11),.123,.17,beam)
            m.beam((X+.196*a,Y,z-.07),(x,Y,z+rise-.078),.196,.18,beam)
            m.beam((x,Y,z-.119),(x+a*run*.514,Y,z+.44*rise),.123,.179,beam)
            B(x+a*run*.514,Y,z-.12,.102,.132,.519*rise,beam)
    for a in [-1,1]:
        def piece(t,v,b,l,d,h,c,pitch=0):
            m.rot(x+a*(t*cos(angle)+b*sin(angle)),y+v,z+rise-t*sin(angle)+b*cos(angle),l,d,h,c,(0,a*(angle+pitch),0))
        if skin:skin(m,piece,L,d,tiles)
        else:
            piece(L/2,0,0,L,d,.117,k)
            if tiles:
                steps=ceil(L/.342)
                for i in range(steps):
                    N=ceil(d/.431)
                    for j in range(N):piece(L*(i+.5)/steps,d*((j+.5)/N-.5),.084,L/steps+.021,d/N-.011,.061,m.vary(k),-.036)
            else:
                for j in range(ceil(d/.348)):piece(L/2,-d*.5+.348*j+.129,.079,L,.052,.059,'galv')
            if sky:
                piece(L*.527,0,.151,L*.51,d*.368,.053,'lightglass')
                for j in range(9):piece(L*.527,(j-4)*d*.046,.212,L*.539,.064,.084,beam)
                for i in range(4):piece(L*(.272+.17*i),0,.226,.067,d*.382,.091,'galv')
        X=x+a*run
        m.rod((X,y-d*.5,z-.047),(X,y+d*.5,z-.047),.085,'galv')
        m.roundpipe([(X,y+d*.46,z),(X,y+d*.46,.418),(X,y+d*.478,.264)],.072,'steel')
        B(X-.24*a,y,z-.199,.161,d-.175,.156,beam)
    m.rod((x,y-d*.5,z+rise+.091),(x,y+d*.5,z+rise+.091),.107,k)

def incline(m,x,y,z,w,d,rise,k='gun',covered=False):
    m.group('Incline and supports')
    pitch=atan2(rise,d);L=hypot(d,rise)
    def part(u,v,h,width,length,height,c):
        m.rot(x+u,y+v*cos(pitch)-h*sin(pitch),z+v*sin(pitch)+h*cos(pitch),width,length,height,c,(pitch,0,0))
    part(0,L*.5,0,w,L,.12,'rubber')
    for i in range(1+int(L/.265)):part(0,i*.265,.083,w-.125,.033,.071,'steel')
    if covered:
        part(0,L*.5,.43,w+.213,L,.078,'galv')
        for i in range(ceil(L/1.325)):part(0,i*1.325,.465,w+.234,.04,.051,'gun')
    for a in [-1,1]:
        X=x+w*.5*a
        part(w*.5*a,L*.5,.069,.112,L,.441,k)
        part(w*.5*a,L*.5,.298,.136,L,.071,'steel')
        n=ceil(d/2.1)
        for j in range(n+1):
            Y=y+d*j/n;H=z+rise*j/n
            m.box(X,Y,.105,.108,.116,H-.157,k)
            m.box(X,Y,.114,.263,.251,.18,'concrete')
            if j<n:m.beam((X,Y,.251),(X,Y+d/n,H+rise/n-.117),.082,.087,k)
