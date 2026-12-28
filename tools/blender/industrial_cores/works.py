"""Core plant fabrication details. Metric. Front faces -Y."""
from fixtures import *
from envelope import open_wall
palette.update(viridian='2B5448',inox='B6B2AB',oxide='934E36',duck='487976',ivory='EDDFBF',
               graphite='253740',ochre='EDAB20',azure='385F85',frost='D8E5E1')
metals.update('viridian inox oxide duck ivory graphite ochre azure frost'.split())

def collar(m,x,y,z,r,k='viridian',h=.12,count=12):
    m.cyl(x,y,z-h/2,r,h,k,48)
    for dz in [-h/2,h/2]:
        m.cyl(x,y,z+dz-.012,r+.015,.024,'steel',48)
    for i in range(count):
        t=tau*i/count
        m.rod((x+r*.98*cos(t),y+r*.98*sin(t),z),
              (x+(r+.025)*cos(t),y+(r+.025)*sin(t),z),min(.029,h*.28),'brass',6)

def dial(m,x,y,z,r=.115):
    for d,w,k in [(.025,1.18,'iron'),(.05,1,'silver'),(.056,.84,'white')]:
        m.rod((x,y,z),(x,y-d,z),r*w,k,24)
    m.rod((x,y-.06,z),(x+.39*r,y-.06,z+.5*r),.009,'red')
    m.rod((x,y,z-r),(x,y,z-r-.15),.023,'brass')

def vessel(m,x,y,b,r,h,k='inox',band='viridian',legs=.44,details=True):
    """Dished heads, bolted jacket, vent, sight dial and foot plates."""
    z=b+legs
    top=b+h-.16
    a=z+.24*r
    c=top-.48*r
    for i in range(4):
        t=(i+.5)*tau/4
        u=x+.93*r*cos(t);v=y+.93*r*sin(t)
        m.box(u,v,b,.24,.24,.085,'concrete',.016)
        m.box(u,v,b+.084,.18,.18,.04,'gun')
        m.box(u,v,b+.12,.105,.105,a-b,'graphite')
    m.cyl(x,y,a,r,c-a,k,56)
    for p in [1,-1]:
        m.m.solid([[(x+r*cos(t)*cos(q),y+r*cos(t)*sin(q),(c if p>0 else a)+r*(.48 if p>0 else .24)*sin(t))
                  for q in (j*tau/56 for j in range(56))]
                  for t in [p*i*pi/16 for i in (range(8) if p>0 else reversed(range(8)))]],k)
    for i in range(1,ceil((c-a)/.85)):
        m.cyl(x,y,a+(c-a)*i/ceil((c-a)/.85),r+.009,.022,'galv',56)
    collar(m,x,y,c-.12,r+.022,band,.17,16)
    collar(m,x,y,a+.055,r+.014,'steel',.08)
    m.cyl(x,y,top-.08,.14,.18,'gun')
    collar(m,x,y,top+.09,.209,band,.08,8)
    m.cyl(x,y,top+.126,.17,.035,'silver')
    if details:
        d=y-r-.105
        m.roundpipe([(x,y-r+.05,a+.19),(x,d,a+.19),(x,d,c-.33)],.029,'brass')
        dial(m,x,d,c-.33,.092)
        m.rod((x,y-r+.04,a+.19),(x,y-r-.29,a+.19),.063,'gun')
        valve(m,x,y-r-.29,a+.19,.109,band)

def drive(m,x,y,z,k='azure',length=1.24,r=.37):
    """Motor with fins, fan grille and coupling on the -X end."""
    def axle(a,b,rad,col):
        m.rod((x+a,y,z),(x+b,y,z),rad,col,32)
    l=length*.5
    axle(-l,l,r,k)
    for i in range(20):
        t=i*tau/20
        m.rot(x,y+r*cos(t),z+r*sin(t),length*.74,.096,.03,k,(t,0,0))
    for s in [-1,1]:axle(s*l,s*(l-.105),r+.035,'steel')
    axle(l,l+.034,r*.85,'iron')
    for j in range(1,5):m.ring(x+l+.036,y,z,r*.18*j,.012,'galv','X',24)
    axle(-l,-l-.32,r*.36,'gun')
    m.box(x,y,z+r,.32,.32,.135,k,.025)

def frame(m,x1,x2,y1,y2,levels,ends=(0,1),back=True):
    for x in [x1,x2]:
        for y in [y1,y2]:
            m.box(x,y,.1,.51,.51,.32,'concrete',.03)
            m.box(x,y,.42,.38,.38,.07,'steel')
            m.box(x,y,.49,.195,.17,levels[-1]-.49,'graphite')
            for s in [-1,1]:m.box(x,y+s*.1,.49,.24,.038,levels[-1]-.49,'gun')
    for lo,hi in zip([.44]+levels,levels):
        for y in [y1,y2]:
            m.box((x1+x2)/2,y,hi-.21,x2-x1,.15,.21,'graphite')
        for i,x in enumerate([x1,x2]):
            m.box(x,(y1+y2)/2,hi-.21,.16,y2-y1,.21,'graphite')
            for s in [-1,1]:
                if i in ends:m.beam((x+s*.056,y1,(lo if s>0 else hi)-.06),(x+s*.056,y2,(hi if s>0 else lo)-.06),.11,.092,'gun')
                if back and not i:m.beam((x1,y2+s*.055,lo if s>0 else hi),(x2,y2+s*.055,hi if s>0 else lo),.117,.095,'gun')

def deck(m,x1,x2,y1,y2,z,edges='fb'):
    m.box((x1+x2)/2,(y1+y2)/2,z-.14,x2-x1,y2-y1,.14,'gun')
    for j in range(ceil((y2-y1)/.12)):
        m.box((x1+x2)/2,y1+.04+.12*j,z-.005,x2-x1,.043,.015,'galv')
    for e,(u,v),(a,b) in [('f',(x1,y1),(x2,y1)),('b',(x1,y2),(x2,y2)),('l',(x1,y1),(x1,y2)),('r',(x2,y1),(x2,y2))]:
        if e in edges:
            rail(m,(u,v,z),(a,b,z))
            m.beam((u,v,z+.057),(a,b,z+.057),.05,.114,'yellow')

def stairs(m,x,y,z,n=4,sign=1,base=.11,through=False):
    """Alternating parallel flights, open on the inside at the top. x,y is centre."""
    h=(z-base)/n
    run=round(h/.185)*.26
    half=run/2
    for s in [-1,1]:
        for q in [-1,1]:
            m.box(x+s*1.045,y+q*(half+.94),base,.13,.14,z-base-(h if q!=sign else 0),'graphite')
            m.box(x+s*1.045,y+q*(half+.94),base,.34,.34,.28,'concrete')
    for i in range(n):
        s=(-1)**(n-1-i)*sign
        cx=x+s*.52
        lo=base+h*i;hi=lo+h
        a=y-s*half;b=y+s*half
        for u in [cx-.46,cx+.46]:
            m.beam((u,a,lo-.03),(u,b,hi-.12),.085,.145,'iron')
            rail(m,(u,a,lo+.1),(u,b,hi))
        steps=round(h/.185)
        for j in range(1,steps+1):
            m.box(cx,a+s*run*(j-.48)/steps,lo+h*j/steps-.064,.94,.28,.064,'steel')
        deck(m,x-1.08,x+1.08,min(b,b+s),max(b,b+s),hi,
             'lr' if through and s==sign else ('b' if s>0 else 'f')+'r'+('l' if i<n-1 else ''))
        for u in [x-1.045,x+1.045]:
            m.beam((u,b,hi-.14),(u,b+s*.94,hi-min(1,h)),.087,.1,'iron')
        if i==n-1:
            rail(m,(x-sign,b,hi),(x,b,hi))
    return b+sign*.5

def hall(m,x,y,w,d,h,rise=1.08,skin='ivory',roof='steel',trim='viridian',monitor=True,lights=1.95,rear_panel=None,pass_through=False):
    """Front roll-up door in its own opening. Factory lights cut through both side walls."""
    f=y-d/2;l=x-w/2;right=x+w/2
    m.group('Loading hall • plinth and walls')
    m.box(x,y,.1,w,d,.065,'stone')
    hole=min(3.18,w*.65); tall=min(3.31,h-.46)
    for s in [-1,1]:
        u=x+s*w/2
        wall(m,u,y,.15,d,1.05,'brick',True,False)
        n=max(1,int(d/3.45))
        open_wall(m,s,u,f,f+d,1.2,h,skin,[(f+(i+.5)*d/n,b,d/n-.63,min(h-2,lights),max(3,int(d/n/.7)),3) for i in range(n) for b in ([1.64,h-3.3] if h>7 else [1.64])])
        for j in range(n+1):
            v=f+j*d/n
            m.box(u,v,.15,.229,.14,h-.15,'gun')
            m.box(u-s*.22,v,.15,.15,.17,h-.15,'iron')
        for z,t,k in [(.15,1.05,'brick'),(1.2,tall-1.2,skin)]:wall(m,x+s*(hole+w)/4,f,z,(w-hole)/2,t,k,False,False)
        m.box(x+s*hole/2,f-.1,.15,.12,.17,tall,'gun')
        m.box(x+s*(hole/2+.11),f-.21,.15,.14,.13,1.1,'yellow')
        for i in range(4):m.rot(x+s*(hole/2+.11),f-.28,.29+i*.24,.18,.016,.087,'iron',(0,.62,0))
        m.box(x+s*hole/2,f-1.03,.107,.075,1.8,.005,'yellow')
    m.box(x,f-1.91,.107,hole+.07,.08,.005,'yellow')
    if h>7:
        open_wall(m,0,f,l,right,tall,h,skin,[(x+i*w/3,h-3.3,w/3-.73,2.17,5,3) for i in [-1,0,1]])
    else:wall(m,x,f,tall,w,h-tall,skin)
    if rear_panel:rear_panel(m,x,y+d/2,w,h,skin)
    else:wall(m,x,y+d/2,.15,w,h-.15,skin)
    m.group('Loading hall • shutter and flashing')
    if pass_through:m.group('Caster blank / feed shutter')
    m.box(x,f+.05,.15,hole,.074,tall-.13,trim)
    for i in range(int(hole/.125)):m.box(x-hole/2+.06+i*.125,f,.16,.031,.055,tall-.17,trim)
    m.group("Loading hall • shutter and flashing")
    m.rot(x,f-.29,tall+.04,hole+.35,.69,.062,roof,(.26,0,0))
    for s in [-1,1]:
        m.beam((x+s*hole*.48,f,tall-.56),(x+s*hole*.48,f-.55,tall-.06),.055,.056,'gun')
    m.group('Loading hall • standing seams and roof drainage')
    for v in [f,f+d]:
        for j in range(ceil(w/.121)):
            step=w/ceil(w/.121);u=(j+.5)*step-w/2
            m.box(x+u,v,h-.04,step,.18,rise*(1-2*abs(u)/w)+.04,skin)
    slope=atan2(rise,w*.5);span=hypot(w*.5,rise)+.24
    for s in [-1,1]:
        u=x+s*span*cos(slope)*.5;z=h+rise-span*sin(slope)*.5
        m.rot(u,y,z,span,d+.43,.11,roof,(0,s*slope,0))
        count=ceil((d+.42)/.51)
        for j in range(count+1):
            m.rot(u,y+(d+.42)*(j/count-.5),z+.075,span,.036,.072,'galv',(0,s*slope,0))
        e=x+s*(w/2+.23)
        m.box(e,y,h-.19,.16,d+.48,.15,'galv')
        m.roundpipe([(e,f,h-.14),(e,f-.23,h-.14),(e,f-.23,.29),(e,f-.4,.24)],.053,'steel')
    m.box(x,y,h+rise+.037,.19,d+.54,.1,'galv')
    if monitor:
        b=h+rise
        for s in [-1,1]:
            m.box(x+s*.52,y,b-.33,.087,d*.67,.65,'iron')
            for j in range(ceil(d*.67/.57)):
                v=y+d*.67*((j+.5)/ceil(d*.67/.57)-.5)
                m.rot(x+s*.292,v,b+.26,.66,d*.67/ceil(d*.67/.57)-.04,.056,'northlight',(0,s*.38,0))
            m.beam((x+s*.575,y-d*.34,b+.14),(x+s*.575,y+d*.34,b+.14),.079,.08,'galv')
        m.box(x,y,b-.31,1,d*.67,.46,skin)
        m.box(x,y,b+.361,.096,d*.69,.08,'steel')
    m.group('Caster blank / stock' if pass_through else 'Loading hall • interior')
    for i in range(int(d/3)):
        m.box(x,f+1.4+i*3,.17,w*.48,1.42,1.71,'gun',.08)
        m.box(x,f+1.4+i*3,h-.32,w*.72,.14,.086,'cool')

def sockets(m,locations):
    """Flush blind flange faces. Routing past the pad is internal to the service trench."""
    m.ends={}
    for side,y,z,label in locations:
        m.group('Header • '+label)
        x=side*7
        m.roundpipe([(x-side*.246,y,.106),(x-side*.246,y,z),(x,y,z)],.097,'steel')
        m.box(x-side*.246,y,.105,.306,.45,.076,'iron',.02)
        m.rod((x-side*.106,y,z),(x,y,z),.183,'silver',32)
        m.rod((x-side*.141,y,z),(x-side*.078,y,z),.191,'gun',32)
        for j in range(8):
            a=j*tau/8
            m.rod((x-side*.072,y+.15*cos(a),z+.15*sin(a)),(x-side*.012,y+.15*cos(a),z+.15*sin(a)),.02,'brass',6)
        m.ends[label]=[x,y,z]


def steps(m,x,y,z,w=1.45):
    n=ceil((z-.11)/.181)
    for i in range(n):
        m.box(x,y-(n-i-.5)*.281,.105,w,.285,(i+1)*(z-.105)/n,'concrete',.014)
    for u in [x-w*.47,x+w*.47]:rail(m,(u,y-n*.281,.2),(u,y,z))

def cabin(m,x,y,w,d,z=.77,h=3.52):
    m.group('Control room • brick and insulated panels')
    f=y-d/2
    m.box(x,y,.102,w,d,z-.082,'brick')
    wall(m,x,f,.1,w,z+.51,'brick')
    for s in [-1,1]:
        wall(m,x+s*w/2,y,.1,d,z+.51,'brick',True,False)
        open_wall(m,s,x+s*w/2,f,f+d,z+.61,z+h,'ivory',[(y,z+1,d-.82,1.74,max(3,int(d/.61)),3)])
    wall(m,x,y+d/2,z,w,h,'ivory')
    door=x if w>6 else x+w/2-.85
    for a,b in [(x-w/2,door-.59),(door+.59,x+w/2)]:
        open_wall(m,0,f,a,b,z+.61,z+h,'ivory',[((a+b)/2,z+1,b-a-.48,1.74,max(3,int(b-a)*2),3)] if b-a>1.1 else [])
    m.box(door,f-.107,z,1.22,.096,2.4,'iron')
    m.box(door,f-.16,z+.012,1.11,.032,2.31,'viridian')
    m.box(door,f-.184,z+1.39,.66,.031,.69,'glass')
    m.box(door+.35,f-.21,z+1,.143,.052,.036,'brass')
    wall(m,door,f,z+2.4,1.18,h-2.4,'ivory',False,False)
    m.box(x,y,z+h,w+.27,d+.27,.132,'gun')
    for j in range(int(d/.51)):m.box(x,f+.24+j*.51,z+h+.13,w+.23,.044,.049,'galv')
    m.box(x-.61,y,z,.86,.6,.92,'gun')
    panel(m,x-.61,y-.31,z+.93,.71,.45)
    m.box(x,y,z+h-.08,.98,.17,.09,'cool')
    if m.key=='refinery':
        height=z+h+.15
        for s in [-1,1]:
            m.rot(x+s*w*.271,y,height+.319,w*.58,d+.4,.118,'steel',(0,s*.361,0))
            for i in range(14):m.rot(x+s*w*.271,f-.166+i*(d+.332)/13,height+.401,w*.58,.053,.047,'galv',(0,s*.361,0))
            m.box(x+s*w*.539,y,height-.111,.125,d+.372,.117,'galv')
            m.roundpipe([(x+s*w*.539,f,height-.091),(x+s*w*.539,f-.21,height-.091),(x+s*w*.539,f-.21,.116)],.043,'steel')
            for j in range(26):
                dx=(j-12.5)*w/26
                m.box(x+dx,y+s*d/2,height-.014,w/26,.152,.63-.38*abs(dx),'ivory')
        m.box(x,y,height+.628,.164,d+.43,.107,'gun')
    else:
        m.box(x-.58,y,z+h+.13,1.25,.98,.59,'galv',.052)
        for i in range(7):m.box(x-.58,y-.5,z+h+.19+.066*i,1.09,.043,.034,'gun')
    steps(m,door,f-.119,z)
    m.roundpipe([(door,f,z+2.91),(door,f-.41,z+2.91),(door,f-.41,z+2.77)],.027,'gun')
    m.lamp(door,f-.41,z+2.55,12)

def balcony(m,x,y,z,r,extra=.86,skip=0,rear=False):
    inner=r+.02;outer=r+extra
    for j in range(40):
        a=tau*(j+.5)/40
        u,v=cos(a),sin(a)
        if skip and not rear and abs(v)<skip and u<0:continue
        m.rot(x+u*(inner+outer)/2,y+v*(inner+outer)/2,z-.069,outer-inner,2*pi*outer/40+.008,.115,'gun',(0,0,a))
        if j%5==0:m.beam((x+r*u,y+r*v,z-.74),(x+outer*u,y+outer*v,z-.1),.096,.091,'steel')
        if skip and rear and abs(u)<skip and v>0:continue
        for b in [.47,.98]:
            m.rod((x+outer*cos(a-pi/40),y+outer*sin(a-pi/40),z+b),(x+outer*cos(a+pi/40),y+outer*sin(a+pi/40),z+b),.033,'yellow')
        if j%2==0:m.cyl(x+outer*u,y+outer*v,z-.069,.035,1.08,'yellow',8)

def cage(m,x,y,b,z,side=-1):
    ladder(m,x,y,b,z+.91)
    for i in range(max(0,int((z-b-1.4)/.74))):
        h=b+1.92+i*.74
        for j in range(12):
            a=j*pi/12
            m.rod((x+.39*cos(a),y+side*.42*sin(a),h),(x+.39*cos(a+pi/12),y+side*.42*sin(a+pi/12),h),.025,'yellow')
    for a in [pi*.27,pi*.5,pi*.73]:
        if z-b>2:m.cyl(x+.39*cos(a),y+side*.42*sin(a),b+1.92,.019,z-b-1.1,'yellow',8)

def drum(m,x,y,z,r,length,k='inox',axis='X',feet=True):
    def p(u,h=z):return (x+u,y,h) if axis=='X' else (x,y+u,h)
    l=length/2
    m.rod(p(-l),p(l),r,k,48)
    for s in [-1,1]:
        m.oval(*p(s*l),r*(.44 if axis=='X' else 1),r*(.44 if axis=='Y' else 1),r,k,32)
        m.rod(p(s*(l-.09)),p(s*(l+.06)),r+.046,'steel',48)
        m.rod(p(s*l),p(s*(l+r*.51)),r*.264,'gun',24)
        m.rod(p(s*(l+r*.49)),p(s*(l+r*.56)),r*.33,'galv',24)
        a,b,_=p(s*l*.67)
        if feet:
            m.box(a,b,.105,.42 if axis=='X' else r*1.64,.42 if axis=='Y' else r*1.64,z-r*.45-.105,'gun')
            m.box(a,b,.109,.69 if axis=='X' else r*1.89,.69 if axis=='Y' else r*1.89,.28,'concrete')
        m.ring(*p(s*l*.67),r+.018,.034,'gun',axis,40)

def scrubber(m,x,y,r,h,k='green'):
    m.group('Vent extraction and wash column')
    m.cyl(x,y,.11,r+.21,.37,'concrete')
    m.cyl(x,y,.48,r,h-1.34,k,48)
    m.cyl(x,y,h-.86,r,.86,k,48,.43)
    for z in [.53,h-.83,h*.53]:collar(m,x,y,z,r+.047,'gun',.089,16)
    for z in [1.73,h*.61]:
        m.rod((x,y-r+.03,z),(x,y-r-.14,z),.323,'steel',32)
        m.rod((x,y-r-.14,z),(x,y-r-.16,z),.264,'graphite',32)
    balcony(m,x,y,h*.53,r,.8,.315)
    cage(m,x-r-.48,y,.13,h*.53)
    for b in [1,h*.53-.26]:
        m.box(x-r-.25,y,b,.57,.089,.119,'gun')
