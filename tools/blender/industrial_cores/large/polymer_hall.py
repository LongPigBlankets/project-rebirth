"""Packaging and dispatch hall. Truck access from the north boundary."""
from math import atan, tan
from polymer_dock import *

def north_lights(m,axis,l,r,windows,top=13.27):
    # Mirror the new gable only, including the reveals and the sash winding.
    offsets={k:(len(v.vertices),len(v.faces)) for k,v in m.parts.items()}
    first=len(m.window_bays)
    open_wall(m,0,axis,l,r,6,top,'ivory',windows)
    for k,part in m.parts.items():
        i,j=offsets.get(k,(0,0))
        part.vertices[i:]=[(x,2*axis-y,z) for x,y,z in part.vertices[i:]]
        part.faces[j:]=[f[::-1] for f in part.faces[j:]]
    for i in range(first,len(m.window_bays)):
        y,_,*dims=m.window_bays[i]
        m.window_bays[i]=(y,2,*dims)

def packaging_hall(m,*,upgrade=None):
    x=-4.965
    half=10.805
    l=x-half
    r=x+half
    extension=upgrade.EXTENSION if upgrade else 0
    length=24+extension
    f=31.275-extension
    a=55.275
    y=(a+f)/2
    z=17.27 if upgrade else 13.27
    grade=3.44/half
    p=atan(grade)
    def height(dx):return z+(half-abs(dx))*grade
    # Same pitch on both roofs. The raised sides retain their full glazing.
    ridge=height(0)+2.082
    m.group('Dispatch hall / floor and feed')
    m.box(x,y,.108,half*2,length,.056,'concrete')
    for u in [-10.93,-9.81,-.25,1.63]:
        m.rod((u,26.855-extension,6.266),(u,f+.884,6.266),.105,'stainless',20)
        union(m,(u,29.22-extension,6.266),(0,1,0),.111)
        m.rod((u,f-.215,6.266),(u,f+.087,6.266),.179,'enamel',20)
        m.roundpipe([(u,f+.79,6.266),(u,f+1.64,6.266),(u,f+1.64,3.49)],.105,'stainless')
        m.box(u,29.93-extension,.11,.152,.151,6.056,'gun')
        m.box(u,29.93-extension,6.083,.319,.183,.086,'steel')
    if upgrade:
        upgrade.lines(m,r,f)
    else:
        # Clear central aisle. Two enclosed lines outboard of the loading lane.
        for s in SIDES:
            u=x+6.1*s
            m.box(u,f+3.16,.165,4.582,4.97,3.67,'enamel',.142)
            for v in [f+7.38,f+13]+([f+18.62] if s>0 else []):
                drum(m,u,v,2.02,1.17,3.91,'steel','Y')
            m.box(x+s*2.584,y,.165,.094,24,.009,'yellow')

    m.group('Dispatch hall / envelope')
    wall(m,x,f,.16,2*half,2.89,'brick',False,False)
    open_wall(m,0,f,l,r,3.05,z,'ivory',[(x+j*6.82,8.27,5.91,3.06,8,4) for j in [-1,0,1]])
    north_lights(m,a,l,r,[(x+j*6.82,8.27,5.91,6.08 if upgrade else 3.06,8,4) for j in [-1,0,1]],z)
    for s in SIDES:
        u=x+s*half
        if upgrade:
            upgrade.glass_wall(m,s,u,f,a,z)
        else:
            wall(m,u,y,.164,24,2.886,'brick',True,False)
            open_wall(m,s,u,f,a,3.05,z,'ivory',[(f+2+j*4,b,3.43,2.246,5,3) for j in range(6) for b in [3.69,9.283]])
            for b in [2.93,6.195,11.82]:m.box(u,y,b,.278,24,.183,'enamel')
        span=12 if upgrade else 4
        for j in range(length//span+1):
            v=f+span*j
            m.box(u,v,.165,.356,.49 if j in (0,length//span) else .265,z-.165,'gun')
            cap=.151 if upgrade and s<0 else .191
            m.box(u+s*cap,v,.164,.107,.385,z-.164,'enamel')
            m.beam((u,v,z-.19),(x,v,height(0)-.19),.193,.29,'graphite')
            brace=max(f+.214,min(a-.214,v))
            m.beam((u,brace,z-2.64),(u-s*3.02,brace,z+.67),.189,.207,'gun')
            m.box(x+s*1.93,v,height(1.93)-.29,.186,.162,2.335,'gun')
        # Open ridge section above the truss, with real glass along both sides.
        b=height(1.93)
        open_wall(m,s,x+s*1.93,f,a,b-.069,b+2.082,'enamel',
                  [(f+2+4*j,b+.309,3.624,1.402,5,2) for j in range(length//4)])
    for v in [f,a]:
        sign=-1 if v==f else 1
        for b in [6.02,z-1.45,z-.241]:m.box(x,v,b,half*2,.282,.193,'enamel')
        for dx in [-10.435,-3.412,3.412,10.435]:
            base=2.353 if v==a and dx==3.412 else .168
            wall(m,x+dx,v+sign*.094,base,.518,z-.192-base,'brick',False,False)
            m.box(x+dx,v+sign*.088,z-.5,.664,.373,.282,'concrete')
        # Ribbed infill up to each rafter and above it under the ridge cap.
        for i in range(124):
            dx=(i-61.5)*half/62
            top=height(dx) if abs(dx)>1.93 else ridge-abs(dx)*grade-.031
            m.box(x+dx,v,z-.069,half/62,.206,top-z+.069,'patina')
            m.box(x+dx,v,z-.069,.033,.251,top-z+.069,'enamel')
        for s in SIDES:
            m.beam((x+s*half,v,z),(x+s*1.91,v,height(1.91)),.293,.23,'galv')
            m.beam((x,v,ridge),(x+s*2.195,v,ridge-2.195*grade),.295,.193,'galv')
    dispatch(m,x,a,l,r)
    m.group('Dispatch hall / roof, vent curbs and drainage')
    for s in SIDES:
        for offset,end,base,angle in [(1.93,half+.36,height(1.93),p),(0,2.195,ridge,p)]:
            mid=(offset+end)/2
            q=base-(mid-offset)*tan(angle)
            for j in range(length):
                v=f-.22+(j+.5)*(length+.44)/length
                rot=(0,s*angle,0)
                m.rot(x+s*mid,v,q,(end-offset)/cos(angle),1.023,.142,'patina' if j%4 else 'patina:0.94',rot)
                m.rot(x+s*mid,v-.5,q+.096,(end-offset)/cos(angle),.054,.091,'enamel',rot)
        if upgrade and s==1:
            upgrade.roof_coolers(m,x+6.285,y,height(6.285),grade)
            m.group('Dispatch hall / roof, vent curbs and drainage')
        for j in range(0 if upgrade and s==1 else length//6):
            v=f+3+6*j
            u=x+s*6.285
            b=height(6.285)
            m.rot(u,v,b+.119,2.036,1.946,.156,'galv',(0,s*p,0))
            m.box(u,v,b-.327,1.544,1.514,.986,'steel')
            vent(m,u,v,b+.651,.679)
        u=x+s*(half+.418)
        m.box(u,y,z-.327,.274,length+.59,.137,'gun')
        for t in SIDES:m.box(u+t*.141,y,z-.212,.031,length+.59,.186,'galv')
        for v in [f+.52,a-.52]:
            m.roundpipe([(u,v,z-.218),(u,v,.49),(u,v+(.437 if v<a-1 else -.437),.261)],.093,'steel',.18)
            for j in range(8 if upgrade else 6):
                m.box(u-s*.153,v,1.57+2.06*j,.374,.098,.103,'gun')
                m.cyl(u,v,1.57+2.06*j,.116,.113,'gun')
            m.box(u,v+(.382 if v<a-1 else -.382),.11,.413,.523,.048,'iron')
    m.box(x,y,ridge+.042,.306,length+.487,.091,'galv')
