"""Folded open channels with a fall towards the rear collectors."""
from yard import *

def channel(m,x,lo,hi,top,width,depth,cross=False):
    # Top beads are level, soles fall 3 mm per metre to the outlet.
    length=hi-lo
    def p(u,v,z):return (v,x+u,z) if cross else (x+u,v,z)
    def box(u,v,z,w,l,h,k):
        m.box(*p(u,v,z),l if cross else w,w if cross else l,h,k)
    mid=(lo+hi)/2
    z=top-depth
    drop=.003*length
    # Keep the outlet clear at the low end.
    m.beam(p(0,lo,z+drop),p(0,hi-width*.64,z),width-.027,.032,'iron')
    for side in SIDES:
        u=side*(width-.029)*.5
        box(u,mid,z-.012,.029,length,depth,'steel')
        m.rod(p(u,lo,top),p(u,hi,top),.028,'inox',12)
    box(0,lo,z,width,.043,depth,'galv')
    box(0,hi,z,width,.044,depth,'galv')
    for i in range(ceil(length/1.88)):
        y=lo+.28+i*1.88
        if y>hi-.13:continue
        box(0,y,z-.044,width+.022,.071,.045,'gun')
        for q in SIDES:
            box(q*width/2,y,z,.032,.071,depth-.019,'gun')
    outlet=hi-width*.33
    box(0,outlet,z-.201,width*.84,width*.72,.204,'gun')
    box(0,outlet,z-.045,width*.92,width*.765,.062,'galv')
    return p(0,outlet,z-.19)

def down(m,x,y,h,r):
    m.cyl(x,y,.176,r,h-.172,'galv',20)
    for z in (1.02,3.54,5.71,8.48,10.845):
        if z>h-.23:continue
        m.cyl(x,y,z,r+.026,.083,'gun',20)
        m.box(x,(46+y)*.5,z,.098,y-46,.076,'steel')
    m.cyl(x,y,.11,r*1.34,.541,'gun',20)
    m.cyl(x,y,.64,r*1.435,.112,'steel',20)
    m.box(x,y,.11,.627,.58,.065,'iron')
    for i in range(6):
        m.box(x-.25+i*.1,y,.174,.031,.544,.016,'galv')

def gutters(m,w,bay,slope):
    for side in SIDES:
        start=14 if side<0 else 22
        m.group('Drainage / outer eave %d'%side)
        x,y,h=channel(m,side*(w-.007),start-.29,46.764,11.624,.411,.282)
        u=side*(w-.224)
        m.roundpipe([(x,y,h+.031),(x,y,h-.204),(u,y,h-.411),(u,y,h-.744)],.128,'galv',.088)
        down(m,u,y,h-.681,.128)
        # Narrow upper gutters discharge through shoes onto splash trays.
        for t in SIDES:
            m.group('Drainage / monitor %d %d'%(side,t))
            ridge=side*bay
            z=15.814+(bay-7.9)*slope
            x,y,h=channel(m,ridge+1.637*t,start+1.682,44.474,z-.018,.295,.248)
            roof=11.59+(bay-1.637)*slope
            m.roundpipe([(x,y,h+.043),(x,y,roof+.541),
                         (x+t*.314,y,roof+.283)],.095,'galv',.111)
            m.cyl(x,y,roof+.897,.121,.074,'gun')
            m.box(x-.153*t,y,roof+.9,.35,.084,.058,'steel')
            # The apron follows the same pitch as the sheet below it.
            for q in (0,-1,1):
                m.rot(x+t*.835,y+q*.287,roof+.155-.835*slope+abs(q)*.044,
                      1.61,.593 if not q else .031,.042 if not q else .109,
                      'steel' if q else 'galv',(0,t*atan2(slope,1),0))
    m.group('Drainage / valley')
    x,y,h=channel(m,0,13.72,46.902,11.603,.579,.258)
    down(m,x,y,h+.024,.181)
    # Both loading canopies fall away from the shutter towards the vehicle.
    for s in SIDES:
        m.group('Drainage / canopy %d'%s)
        x=7.89*s
        lo,hi=x-5.175,x+5.175
        if s<0:lo,hi=-hi,-lo
        # Reflect one run so both drain at the outside jamb.
        u,v,h=channel(m,49.901,lo,hi,6.204,.31,.236,True)
        m.roundpipe([(u,v,h+.028),(u,v,h-.305),(u,46.354,h-.454),
                     (u,46.354,h-.74)],.096,'galv',.112)
        down(m,u,46.354,h-.701,.096)
        for j in range(4):m.box(u,46.696+j*.879,5.329,.086,.087,.796,'steel')
        if s<0:
            m.m.vertices=[(-a,b,c) for a,b,c in m.m.vertices]
            m.m.faces=[tuple(reversed(face)) for face in m.m.faces]
