from kit import *

def pad(m,w=None,d=None,x=0,y=0,k='concrete',h=.1):
    w=w or m.w-.15;d=d or m.d-.15
    m.group('Paving and falls')
    m.box(x,y,0,w,d,h,'mortar',.035)
    nx=ceil(w/2.6);ny=ceil(d/2.6)
    for i in range(nx):
        for j in range(ny):m.box(x+w*((i+.5)/nx-.5),y+d*((j+.5)/ny-.5),h-.02,w/nx-.012,d/ny-.012,.023,m.vary(k),.009)

def wall(m,x,y,z,l,h,k=None,side=False,trim=True):
    k=k or ('stone' if m.t==2 else 'brick' if m.t==3 else 'cream')
    def slab(u,v,b,w,d,h,c,cut=0):
        if side:m.box(x+v,y+u,b,d,w,h,c,cut)
        else:m.box(x+u,y+v,b,w,d,h,c,cut)
    if k in ('stone','brick'):
        stone=k=='stone'
        slab(0,0,z,l,.19,h,'mortar')
        n=max(1,round(h/(.33 if stone else .14)));q=h/n
        for j in range(n):
            a=-l/2
            step=.56 if stone else .34
            while a<l/2-.001:
                w=m.rand.uniform(.33,.86) if stone else step
                if a==-l/2 and j%2:w*=.5
                if a+w>l/2-.11:w=l/2-a
                slab(a+w/2,0,z+j*q+.008,w-.014,m.rand.uniform(.213,.252) if stone else .212,q-.013,m.vary(m.rand.choice(['stone','stone','rock','stone','stone','concrete']) if stone else k),.042 if stone else .009)
                a+=w
    elif k in woodset:
        n=ceil(l/.21)
        for i in range(n):
            u=l*((i+.5)/n-.5);slab(u,0,z,l/n-.008,.13,h,m.vary(k))
            if i%3==1:slab(u,.065,z,.04,.032,h,'wood')
        for t in (.1,h-.13):slab(0,0,z+t,l,.19,.11,'oak')
    else:
        slab(0,0,z,l,.16,h,k)
        n=ceil(l/(1.55 if m.t>=5 else .182))
        for i in range(n+1):
            slab(l*(i/n-.5),0,z,.034,.21,h,'galv' if m.t>=5 else k)
        if m.t>=5:
            for i in range(1,ceil(h/1.25)):slab(0,0,z+i*1.25,l,.174,.018,'steel')
        if trim and h>1.2:
            slab(0,0,z+h-.68,l,.235,.41,m.accent)
            slab(0,0,z,l,.246,.33,'concrete')
def window(m,x,y,z,w,h,side=False,k='gun',panes=4,rows=2):
    def piece(a,b,c,d,e,f,g):
        if side:m.box(x+b if m.key=='mill' and x<0 else x-b,y+a,c,e,d,f,g)
        else:m.box(x+a,y+b,c,d,e,f,g)
    piece(0,0,z,w+.11,.075,h+.04,k)
    for i in range(panes):
        for j in range(rows):
            piece(w*((i+.5)/panes-.5),-.038,z+.025+j*h/rows,w/panes-.045,.022,h/rows-.048,m.vary('glass'))
    piece(0,-.035,z-.04,w+.20,.16,.065,'galv' if k=='gun' else k)
def roof(m,x,y,z,w,d,rise=.38,k='steel',gable=False,tiles=False):
    m.group('Roof • ribs and weather edges')
    for s in ([1,-1] if gable else [1]):
        run=d/(2 if gable else 1); cy=y-s*(run/2 if gable else 0)
        a=atan2(s*rise,run); L=hypot(run,rise)
        m.rot(x,cy,z+rise*.5,w,L,.12,k,(a,0,0))
        def on(X,v,u):return x+X,cy+v*cos(a)-u*sin(a),z+rise*.5+v*sin(a)+u*cos(a)
        if tiles:
            if m.key=='textiles':
                from envelope import SLATES
            nr=ceil(L/.28 if m.key=='textiles' else L/.31)
            for j in range(nr):
                n=ceil(w/(.319 if m.key=="textiles" else .43))
                for i in range(n+(j%2)):
                    left=max(-w/2,-w/2+(i-.5*(j%2))*w/n)
                    right=min(w/2,-w/2+(i+1-.5*(j%2))*w/n)
                    slate=m.rand.choice(SLATES) if m.key=='textiles' else m.vary('slate' if m.rand.random()>.23 else 'tile')
                    m.rot(*on((left+right)/2,L*((j+.5)/nr-.5),.091),right-left-.008,L/nr+.028,.061,slate,(a-.095*s if m.key=='textiles' else a-.05,0,0))
        else:
            n=ceil(w/(.45 if k not in woodset else .205))
            for i in range(n):
                u=w*((i+.5)/n-.5)
                if k in woodset:m.rot(*on(u,0,.081),w/n-.007,L,.072,m.vary(k),(a,0,0))
                else:m.rot(*on(u,0,.072),.038,L,.051,'galv' if k=='steel' else k,(a,0,0))
        for sign in [-1,1]:
            m.rot(*on(sign*(w/2-.018),0,0),.107,L+.02,.21,'oak' if tiles or k in woodset else 'galv',(a,0,0))
        m.box(x,cy-s*run/2,z-.11,w+.02,.13,.17,'oak' if tiles or k in woodset else 'galv')
        if gable:m.rod((x-w/2,y,z+rise+.1),(x+w/2,y,z+rise+.1),.115,k,10)
def drain(m,x,y,z,w):
    m.group('Rainwater goods')
    m.rod((x-w/2,y,z),(x+w/2,y,z),.094,'galv')
    for a in [-1,1]:
        X=x+a*(w*.5-.25)
        m.roundpipe([(X,y,z),(X,y,z-.3),(X,y+.21,z-.54),(X,y+.21,.33),(X,y-.05,.18)],.064,'steel')
        for H in (.48,z*.57,z-.72):m.cyl(X,y+.21,H,.087,.061,'gun')
        for i in range(5):m.rod((x+a*i*w*.105,y,z),(x+a*i*w*.105+.052,y,z),.115,'gun')
def rail(m,a,b,h=1.04,k='yellow'):
    a=Vector(a);b=Vector(b);u=Vector((0,0,h))
    for i in (.5,1):m.rod(a+u*i,b+u*i,.029,k)
    n=ceil((a-b).length/1.4)
    for j in range(n+1):
        v=a.lerp(b,j/n);m.rod(v,v+u,.034,k)
def ladder(m,x,y,b,z,k='yellow'):
    for i in [-.28,.28]:m.box(x+i,y,b,.046,.07,z-b,k)
    for i in range(int((z-b)/.28)):m.rod((x-.28,y,b+.25+i*.28),(x+.28,y,b+.25+i*.28),.023,k)
def crate(m,x,y,z,w=.84,d=.66,h=.64):
    m.box(x,y,z,w,d,h,'old',.025)
    for i in range(4):m.box(x,y,z+i*h/4+.011,w+.02,d+.025,h*.25-.025,m.vary('wood'))
    for a in [-1,1]:
        for b in [-1,1]:m.box(x+a*(w/2-.052),y+b*(d/2+.018),z,.094,.052,h,'pine')
    m.beam((x-w*.43,y-d*.5-.025,z+.051),(x+w*.43,y-d*.5-.025,z+h-.051),.069,.042,'pine')
def sack(m,x,y,z,s=1,k='cloth'):
    levels=[(0,.23),(.049,.31),(.33,.325),(.63,.25),(.734,.11),(.78,.061),(.84,.115)]
    m.m.solid([[(x+r*s*cos(a)*(1+.056*cos(7*a))+.036*h,y+r*s*.83*sin(a),z+s*h) for a in [i*tau/24 for i in range(24)]] for h,r in levels],m.vary(k))
    m.cyl(x+.026,y,z+.76*s,.089*s,.041*s,'old')
def barrel(m,x,y,z,r=.39,h=1,k='oak'):
    m.cyl(x,y,z,r,h,k)
    for i in [.02,.22,.78,.96]:m.cyl(x,y,z+i*h,r+.021,h*.043,'gun' if k in woodset else 'silver')
    if k in woodset:
        for i in range(16):
            a=i*tau/16;m.cyl(x+r*cos(a),y+r*sin(a),z,.01,h,'old',6)
def bench(m,x,y,z,w,d,h=.95,k='wood'):
    m.box(x,y,z+h-.086,w,d,.09,k,.024)
    for a in [-1,1]:
        for b in [-1,1]:m.box(x+a*(w/2-.092),y+b*(d/2-.09),z,.11,.11,h-.05,'oak' if k in woodset else 'gun')
    m.box(x,y,z+.17,w-.14,d-.14,.068,k)
def panel(m,x,y,z,w=.5,h=.71):
    m.box(x,y,z,w,.25,h,'cream',.022)
    m.box(x,y-.129,z+h*.46,w*.77,.032,h*.43,'black')
    m.box(x,y-.15,z+h*.53,w*.61,.018,h*.26,'glass')
    for i,k in enumerate(['red','teal','black']):m.rod((x+w*(i-1)*.255,y-.136,z+h*.22),(x+w*(i-1)*.255,y-.176,z+h*.22),min(.052,w*.09),k)
def hopper(m,x,y,z,w,d,h,k='galv'):
    def band(a,b,H):return [(x+a*i/2,y+b*j/2,H) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    m.m.solid([band(w*.28,d*.28,z),band(w,d,z+h*.87),band(w,d,z+h)],k,'old' if k in woodset else 'gun')
    for s in [-1,1]:
        m.box(x,y+s*d/2,z+h-.082,w+.075,.065,.096,k)
        m.box(x+s*w/2,y,z+h-.082,.065,d,.096,k)
def valve(m,x,y,z,r=.24,k='red',axis='Y'):
    m.ring(x,y,z,r,.021,k,axis,24)
    for i in range(5):
        a=tau*i/5;u,v=r*cos(a),r*sin(a)
        m.rod((x,y,z),(x+u,y+v,z) if axis=='Z' else (x+u,y,z+v),.017,k)
    m.oval(x,y,z,.067,.065,.068,'brass')
def feet(m,x,y,z,w,d,h,k='gun'):
    for a in [-1,1]:
        for b in [-1,1]:
            X=x+a*w*.5;Y=y+b*d*.5
            m.box(X,Y,z,.11,.11,h,k);m.box(X,Y,z,.21,.21,.054,k)
def vent(m,x,y,z,r=.36,k='silver'):
    m.box(x,y,z,2.3*r,2.3*r,.125,'gun');m.cyl(x,y,z+.1,.77*r,r*.91,'galv')
    m.oval(x,y,z+r*1.37,r,r,.71*r,k)
    for i in range(22):
        a=tau*i/22
        m.tube([(x+cos(a+q)*r*b,y+sin(a+q)*r*b,z+r*v) for q,b,v in [(0,.73,.93),(.18,1.007,1.32),(.36,.88,1.73),(.49,.56,1.97)]],.018,'steel',6)
    m.cyl(x,y,z+1.91*r,.72*r,.07,k)
def flue(m,x,y,z,r,h):
    m.cyl(x,y,z,r,h,'gun')
    for i in (0,.12,.8,.94):m.cyl(x,y,z+i*h,r+.032,.069,'iron')
    m.cyl(x,y,z+h-.01,r*.85,.018,'black')
    m.cyl(x,y,z+h+.16,r*1.45,.16,'gun',20,.035)
    for off in (-.8,.8):m.cyl(x+r*off,y,z+h-.03,.019,.25,'steel')
def tank(m,x,y,z,r,h,k='silver',lid=.25,legs=0):
    if legs:feet(m,x,y,z-legs,r*1.22,r*1.22,legs)
    m.cyl(x,y,z,r,h,k,40)
    for j in range(ceil(h/1.05)+1):
        m.cyl(x,y,z+j*(h-.045)/ceil(h/1.05),r+.026,.05,'steel',40)
        if r>.67 and m.key!='industrial_farm':
            for q in range(32):
                a=tau*q/32
                m.oval(x+(r+.023)*cos(a),y+(r+.023)*sin(a),z+j*(h-.045)/ceil(h/1.05)+.02,.023,.023,.022,'iron',6)
    if lid:
        m.cyl(x,y,z+h,r+.045,lid,k,40,r*.194)
        m.cyl(x,y,z+h+lid,r*.207,.087,'gun',20)
    for i in range(12):
        a=tau*i/12
        m.rod((x+r*cos(a),y+r*sin(a),z),(x+r*cos(a),y+r*sin(a),z+h),.012,'steel',6)
        if lid:m.rod((x+r*cos(a),y+r*sin(a),z+h),(x+r*.19*cos(a),y+r*.19*sin(a),z+h+lid),.016,'galv',6)
