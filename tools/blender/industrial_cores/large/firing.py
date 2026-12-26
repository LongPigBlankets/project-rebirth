from equipment import *

def heater(m,x,y,flue=45,large=True):
    """Raised radiant box, convective bank, duct hood and a lined flue."""
    m.group('Furnace %.1f %.1f'%(x,y))
    r=6.33 if large else 4.27
    base=4.69 if large else 3.12
    top=17.11 if large else 11.12
    frame(m,x-r+.25,x+r-.25,y-r+.25,y+r-.25,[base],ends=(0,1))
    m.box(x,y,base-.283,r*2+.291,r*2+.291,.446,'graphite')
    for side in SIDES:
        for u in (-r*.3,r*.3):
            m.box(x+u,y+side*(r-.29),.117,.56,.55,base-.117,'gun')
            m.box(x+u,y+side*(r-.29),.117,.91,.88,.53,'concrete')
    m.box(x,y,base,r*2,r*2,top-base,'oxide' if large else 'steel')
    m.box(x,y,top,r*2,r*2,1.05,'power' if large else 'galv',.092,.935)
    for s in SIDES:
        for j in range(7):
            u=(j/3-1)*r
            for a,b in [(u,r*s),(r*s,u)]:
                m.box(x+a,y+b,base,.241,.245,top-base+.16,'power' if large else 'gun')
        for j in range(5):
            h=base+(top-base)*j/4
            m.box(x,y+s*r,h,2*r+.23,.228,.149,'power' if large else 'gun')
            m.box(x+s*r,y,h,.228,2*r+.23,.149,'power' if large else 'gun')
    for i in range(6):
        u=x+(i-2.5)*r/3
        for h in [base+1.33,top-1.49]:
            m.rod((u,y-r+.01,h),(u,y-r-.235,h),.506,'graphite',28)
            m.rod((u,y-r-.232,h),(u,y-r-.314,h),.407,'steel',24)
            m.rod((u,y-r-.308,h),(u,y-r-.321,h),.298,'gun',24)
        for a in [-1,1]:
            m.cyl(u,y+r*.58*a,base-1.01,.294,.797,'steel')
            m.cyl(u,y+r*.58*a,base-1.04,.36,.14,'gun')
        m.roundpipe([(u,y-r*.58,base-.69),(u,y-r*.58,base-1.48),(u,y+r*.58,base-1.48),(u,y+r*.58,base-.69)],.135,'galv')
        u=x+(i-2.5)*r/3.88
        m.roundpipe([(u,y-r*.76,top+.92),(u,y-r*.76,top+3.29),(u,y-.58,top+3.29)],.225,'inox',.772)
        collar(m,u,y-r*.76,top+1.51,.33,'steel')
    m.box(x,y+1.174,top+1.05,r*1.595,4.67,4.57,'graphite')
    for j in range(24):
        m.box(x+(j-11.5)*r*.065,y-1.18,top+1.1,.112,.173,4.46,'galv')
    m.box(x,y+1.174,top+5.62,r*1.612,4.76,3.16,'steel',.114,.355)
    p=y+1.174;h=top+8.78
    m.cyl(x,p,h,1.169,flue-h,'ivory',48)
    for j in range(2,int(flue-h),2):
        m.cyl(x,p,h+j,1.183,.049,'galv',48)
    for j in [flue-3.42,flue-7.35,flue-11.28]:
        if j>h:m.cyl(x,p,j,1.185,1.878,'railred',48)
    m.cyl(x,p,flue-.19,1.238,.225,'graphite',48)
    for i in range(48):
        a=i*tau/48
        m.rot(x+1.146*cos(a),p+1.146*sin(a),flue+.22,.145,.158,.396,'gun',(0,0,a))
    m.cyl(x,p,flue+.034,1.064,.011,'black',48)
    m.ring(x,p,flue+.437,1.169,.113,'steel','Z',40)
    balcony(m,x,p,h+.72,1.169,1.18,.27)
    for z in [base,top-2.71]:
        deck(m,x-r-.28,x+r+.27,y-r-1.526,y-r-.178,z,'fr' if not large else '')
        if large:
            rail(m,(x-r-.28,y-r-1.526,z),(x-2.65,y-r-1.526,z))
            rail(m,(x-1.69,y-r-1.526,z),(x+r+.27,y-r-1.526,z))
            if x>0:rail(m,(x+r+.27,y-r-1.526,z),(x+r+.27,y-r-.178,z))
        for j in range(5):
            u=x+(j-2)*r*.449
            m.beam((u,y-r,z-1.46),(u,y-r-1.34,z-.149),.167,.155,'gun')
        m.box(x-r-.383,y-r-.77,z-.26,.748,.17,.13,'gun')
    cage(m,x-r-.64,y-r-.71,.107,top-2.71)
    m.roundpipe([(x-r+.17,y-r-.514,.11),(x-r+.17,y-r-.514,top-4.17),(x+r-.17,y-r-.514,top-4.17),(x+r-.17,y-r-.514,.11)],.228,'inox',.728)
    for i in range(6):
        u=x+(i-2.5)*r/3
        m.rod((u,y-r-.514,top-4.17),(u,y-r+.23,top-4.17),.162,'steel')
    m.rod((x-r*.967,y,base-1.48),(x+r*.967,y,base-1.48),.178,'yellow')
