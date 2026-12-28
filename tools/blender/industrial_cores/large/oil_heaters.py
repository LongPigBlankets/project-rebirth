"""Cracker cells and the hydrogen reformer's common firebox.
The inlet, flame ports and collector stay on the established heater datums.
"""
from equipment import *

def box_heater(m,x,y,height,reforming):
    m.group('Reforming firebox' if reforming else 'Cracker cell %g'%x)
    r=6.33
    base=4.69
    top=17.11
    frame(m,x-6.03,x+6.03,y-6.02,y+6.02,[base])
    m.box(x,y,base-.31,12.98,12.98,.42,'graphite')
    paint='fuelblue' if reforming else 'enamel'
    shell='lagging' if reforming else 'brushed'
    # Recessed refractory lining, panels with folded edges and a broad firing belt.
    m.box(x,y,base,12.55,12.55,top-base,'ironScale',.16)
    for s in SIDES:
        for side in [False,True]:
            def panel(u,z,width,h,d,k):
                a,b=(r*s,u) if side else (u,r*s)
                m.box(x+a,y+b,z,d if side else width,width if side else d,h,k)
            for j in range(6):
                u=(j-2.5)*2.11
                panel(u,base+.15,2.075,2.47,.147,'refractory')
                panel(u,top-2.52,2.075,2.5,.148,'refractory' if not reforming else paint)
                for i in range(3):
                    panel(u,base+2.77+i*2.32,2.075,2.27,.156,m.vary(shell))
                # Narrow joint clips over the vertical courses.
                for z in [8.3,12.3]:
                    panel(u+.84,z,.11,.24,.221,'gun')
            for u in [-6.3,-2.11,2.11,6.3]:
                panel(u,base,.24,top-base,.31,paint)
            for z in [base,base+2.55,top-2.66,top-.1]:
                panel(0,z,12.93,.21,.29,paint)
            if reforming and side:
                for a in (-4.22,0,4.22):
                    m.beam((x+6.49*s,y+a-2,7.39),(x+6.49*s,y+a+2,14.47),.19,.2,'fuelblue')
                    m.beam((x+6.5*s,y+a+2,7.39),(x+6.5*s,y+a-2,14.47),.16,.17,'steel')
    for j in range(6):
        u=x+(j-2.5)*2.11
        for z in [6.02,15.62]:
            m.rod((u,y-r,z),(u,y-r-.28,z),.48,'gun',24)
            m.rod((u,y-r-.28,z),(u,y-r-.32,z),.31,'iron',24)
            m.ring(u,y-r-.31,z,.38,.048,'brass','Y',24)
        for s in SIDES:
            m.cyl(u,y+s*3.5,3.59,.31,.87,'gun')
        m.roundpipe([(u,y-3.5,3.82),(u,y-3.5,3.07),(u,y+3.5,3.07),(u,y+3.5,3.82)],.15,'galv')
    for z in [4.69,14.32]:
        deck(m,x-6.59,x+6.59,y-7.83,y-6.52,z,'fr')
        for dx in [-5.56,-2.11,2.11,5.56]:
            m.beam((x+dx,y-r,z-1.45),(x+dx,y-7.68,z-.1),.18,.163,'steel')
    cage(m,x-6.81,y-7.18,.11,14.32)
    m.box(x,y,top,12.93,12.93,1.05,paint,.14,.944)
    for i in range(13):
        m.box(x+(i-6)*.94,y,18.16,.065,11.88,.045,'gun')
    # Combustion-gas boxes, either two small recuperators or one large plenum.
    for offset in ([0] if reforming else [-3.11,3.11]):
        u=x+offset
        v=y+1.81
        w=10.75 if reforming else 5.67
        h=6.42 if reforming else 4.17
        m.box(u,v,18.16,w,5.8,h,'graphite',.19)
        for s in SIDES:
            for i in range(12):
                m.box(u+s*(w/2),v,18.37+i*(h-.43)/12,.14,5.48,.111,'steel')
            for j in range(12 if reforming else 7):
                m.box(u+((j+.5)/(12 if reforming else 7)-.5)*w,v+s*2.9,18.24,.165,.18,h-.08,paint)
            for z in [18.22,18+h]:
                m.box(u,v+s*2.9,z,w,.24,.22,'brushed')
        if reforming:
            # Three 1.44 m flues share the existing header and service walk.
            # Even the widest flange is narrower than a cracker stack outlet.
            m.box(u,v,24.58,w,5.8,3.45,'jacket',.4,.51)
            m.box(u,v,28.03,8.14,2.68,.47,'fuelblue',.15)
            deck(m,u-4.05,u+4.05,v-2.73,v-1.40,29.73,'flr')
            for dx in (-2.88,0,2.88):
                a=u+dx
                m.beam((a,v-1.19,28.14),(a,v-2.63,29.58),.18,.148,'steel')
                m.cyl(a,v,28.5,.838,.39,'gun',40)
                m.cyl(a,v,28.89,.72,height-28.89,'fuelblue',40,.612)
                for z in (28.92,30.36,32.08,33.8,35.52):
                    radius=.72-.108*(z-28.89)/(height-28.89)
                    m.cyl(a,v,z,radius+.042,.132,'brushed',40)
                m.cyl(a,v,height-.82,.66,.81,'graphite',40)
                m.ring(a,v,height,.632,.052,'galv',n=40)
                m.cyl(a,v,height-.01,.59,.012,'black',40)
            cage(m,u-3.67,v-2.13,24.58,29.73)
        else:
            m.box(u,v,22.33,w,5.8,3.1,'jacket',.42,.454)
            m.cyl(u,v,25.43,1.23,height-25.43,'brushed',48,.854)
            for j in range(7):
                z=25.52+j*1.95
                radius=1.27-(z-25.43)*.376/(height-25.43)
                m.cyl(u,v,z,radius,.153,'gun',48)
            for z in (26.28,height-3.8):m.cyl(u,v,z,1.31-(z-25.43)*.03,1.41,paint,48)
            m.cyl(u,v,height-.56,.969,.56,'graphite',48)
            m.ring(u,v,height,.939,.079,'galv',n=44)
            m.cyl(u,v,height,.87,.012,'black',44)
            balcony(m,u,v,26.19,1.24,.926,.24)
            cage(m,u-1.72,v,22.34,26.19)
    if not reforming:
        deck(m,x-.98,x+.98,y+1.15,y+2.56,26.19,'fb')
