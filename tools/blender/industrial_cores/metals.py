from works import *

def tankhouse(m):
    m.group('Northlight tankhouse')
    f=3.46;d=11.83;w=9.45;l=-6.24;h=9.82
    for side,u in [(-1,l),(1,l+w)]:
        wall(m,u,f+d/2,.115,d,1.32,'brick',True,False)
        open_wall(m,side,u,f,f+d,1.435,h,'ivory',[(f+d*(i+.5)/3,b,3.29,2.41,5,4) for b in [2.06,5.85] for i in range(3)])
        for i in range(4):m.box(u,f+d*i/3,.108,.21,.17,h,'gun')
    wall(m,l+w/2,f+d,.11,w,h-.11,'ivory')
    for i in range(3):
        x=l+w*(i+.5)/3
        open_wall(m,0,f,x-1.575,x+1.575,.11,h,'brick',[(x,1.54,2.72,3.37,5,5),(x,5.46,2.72,4,5,6)])
        m.box(x,f+4,.115,1.55,6.4,2.105,"gun")
        m.box(x,f+4,2.22,1.98,6.4,1.68,'duck')
        m.box(x,f+2,h-.25,1.35,.16,.091,'cool')
        for j in range(28):
            u=x-1.51875+j*.1125;a=h+.13+1.99*(j+.5)/28
            for v in [f,f+d]:
                m.box(u,v,h,.1125,.16,a-h,'ivory')
        for j in range(3):
            a=f+j*d/3
            open_wall(m,1,x+1.575,a,a+d/3,h,h+2.113,'gun',[(a+d/6,h+.29,d/3-.25,1.56,6,2)])
        angle=-atan2(1.99,3.15)
        m.rot(x,f+d/2,h+1.13,3.84,d+.52,.13,'zincpanel',(0,angle,0))
        for j in range(23):
            m.rot(x,f-.22+j*(d+.44)/22,h+1.22,3.84,.051,.077,'galv',(0,angle,0))
        m.box(x-1.536,f+d/2,h+.097,.21,d+.55,.164,'steel')
        m.roundpipe([(x-1.536,f+d,h+.13),(x-1.536,f+d+.32,h+.13),(x-1.536,f+d+.32,.117)],.075,'galv')
        m.box(x-1.52,f-.13,.11,.176,.22,h,'oxide')
    scrubber(m,5.19,11.32, .896,9.05)
    m.roundpipe([(2.73,11.32,8.94),(3.76,11.32,8.94),(3.76,11.32,10.43),(5.19,11.32,10.43),(5.19,11.32,8.86)],.396,'steel',.625)
    for u in [3.76,5.19]:m.cyl(u,11.32,9.19,.43,.13,'gun')
    m.roundpipe([(5.19,12.12,1.81),(5.19,13.74,1.81),(5.19,13.74,.11)],.206)

def build(m):
    tankhouse(m)
    cabin(m,0,-12.44,9.86,3.06,.78,2.97)
    m.group('Runway • stanchions, ties and maintenance path')
    for s in [-1,1]:
        x=s*5.51
        for i in range(5):
            y=-13.67+i*4.13
            m.box(x,y,.109,.87,.93,.59,'concrete',.05)
            m.box(x,y,.69,.64,.71,.125,'gun')
            m.box(x,y,.81,.42,.28,7.26,'graphite')
            for q in [-1,1]:
                m.box(x,y+q*.165,.81,.49,.069,7.26,'gun')
                if 0<=i+q<5:
                    m.beam((x,y,6.06),(x,y+q*1.25,8.07),.18,.18,'graphite')
            if i in [1,3]:
                for q in [-1,1]:m.beam((x+q*.065,y,4.41+q*3.45),(x+q*.065,y+4.13,4.41-q*3.45),.117,.13,'gun')
        m.box(x,-5.52,8,.33,17.3,.58,'graphite')
        for z in [8,8.56]:m.box(x,-5.52,z,.61,17.31,.079,'gun')
        m.box(x,-5.52,8.63,.116,17.29,.109,'silver')
        deck(m,min(x+.32*s,x+1.05*s),max(x+.32*s,x+1.05*s),-14.04,3.08,8.58,'b'+('l' if s<0 else 'fr'))
        for i in range(8):m.box(x+s*.48,-13.66+2.24*i,8.29,1.07,.13,.159,'iron')
        for v in [-13.74,2.87]:m.box(x,v,8.7,.26,.25,.34,'red')
    cage(m,-5.99,-14.26,.11,8.58)
    m.group('Cell access and insulated conductors')
    m.box(0,-3.72,.115,9.59,13.43,.45,'stone')
    for x in [-4.24,0,4.24]:
        deck(m,x-.56,x+.56,-10.39,3.07,1.12,'')
        for y in [-9,-5,-1,2]:m.box(x,y,.54,.89,.28,.56,'graphite')
        if x:rail(m,(x+(.48 if x>0 else -.48),-10.31,1.12),(x+(.48 if x>0 else -.48),2.91,1.12))
    for x in [-2.14,2.14]:
        m.group('Electrolytic cells %.2f'%x)
        edge=1 if x>0 else -1
        for j in range(3):
            y=-8.16+j*4.36
            m.box(x,y,.46,2.67,4.23,1.78,'duck',.063)
            m.box(x,y,2.23,2.64,4.1,.078,'27545B')
            for s in [-1,1]:
                m.box(x+s*1.296,y,2.24,.168,4.24,.163,'gun')
                m.box(x,y+s*2.03,2.24,2.66,.146,.165,'steel')
                for i in range(5):m.box(x+s*1.34,y-2.01+i,.59,.112,.085,1.68,'gun')
            for k in range(11):
                v=y+(k-5)*.352
                if x<0 and j==1 and k in range(1,10):continue
                m.box(x,v,2.3,2.25,.045,.149,'copper')
                m.box(x,v,2.425,2.96,.116,.076,'copper',.033)
                for s in [-1,1]:m.box(x+s*1.276,v,2.39,.107,.144,.145,'brass')
        for i in range(2):
            u=x+edge*(1.42+.13*i)
            m.roundpipe([(u,-10.19,.55),(u,-10.19,2.41),(u,3.56,2.41)],.081,'copper')
            for j in range(7):m.box(u,-9.68+j*2.05,2.21,.16,.167,.13,'ivory')
    # Loaded travelling bridge, cross-travel trolley and four falls of rope.
    m.group('Travelling bridge')
    y=-3.8;x=-2.14
    for s in [-1,1]:
        m.box(s*5.51,y,8.83,.56,4.27,.51,'ochre')
        for v in [y-1.54,y+1.54]:
            m.rod((s*5.51-.23,v,8.97),(s*5.51+.23,v,8.97),.244,'gun',24)
        v=y+s*1.17
        m.box(0,v,9.23,11.42,.52,.83,'ochre')
        for h in [9.2,10.01]:m.box(0,v,h,11.42,.69,.087,'straw')
        for j in range(10):m.box(-5.2+1.16*j,v+.284*s,9.28,.046,.102,.717,'straw')
        m.box(0,v,10.1,11.44,.123,.083,'steel')
    deck(m,-5.26,5.26,y-2.31,y-1.58,9.6,'flr')
    m.box(x,y,10.21,3.13,2.96,.27,'ochre')
    drive(m,x+.63,y,10.94,'graphite',1.23)
    m.box(x-.91,y,10.46,.88,1.23,1.13,'straw',.08)
    for s in [-1,1]:
        m.rod((x-1.36,y+.61*s,10.77),(x+.04,y+.61*s,10.77),.269,'gun',28)
        for j in range(11):m.ring(x-1.32+.118*j,y+.61*s,10.77,.271,.029,'silver','X',20)
    m.group('Copper lift and comb')
    for s in [-1,1]:
        for q in [-1,1]:
            m.rod((x+.89*s,y+q*.63,10.3),(x+s*.78,y+q*.63,6.59),.031,'iron')
            m.rod((x+s*.78,y+q*.63,6.59),(x+s*1.13,y+q*1.44,5.81),.045,'gun')
        m.box(x,y+s*.63,6.41,1.93,.21,.25,'ochre')
        m.box(x+1.15*s,y,5.62,.172,3.36,.21,'yellow')
        m.box(x,y+1.44*s,5.62,2.51,.16,.21,'straw')
    for k in range(9):
        v=y+(k-4)*.352
        m.box(x,v,3.77,2.22,.069,1.55,m.vary('copper'),.022)
        m.box(x,v,5.31,2.93,.089,.086,'copper')
        for s in [-1,1]:m.box(x+1.15*s,v,5.26,.09,.077,.398,'gun')
    sockets(m,[(-1,9,.65,'electrolyser'),(-1,-7,.65,'filter'),(1,9,.65,'settler'),(1,-7,.65,'mixer')])
    m.front=(.358,-1,.484)
    m.detail=((.47,-1,.64),(-1.2,-4.2,5.38),14.6)


    m.group('Access bridge and runway brackets')
    for i in range(3):
        m.box(0,-10.791+i*.159,.12,1.24,.172,.76+.127*i,'gun')
    m.box(0,-10.79,.78,1.31,.48,2.23,'viridian')
    for u in [-4,-2,0,2,4]:
        m.beam((u,y-1.18,9.38),(u,y-2.19,9.43),.15,.16,'gun')
    for s in [-1,1]:
        for q in [-1,1]:
            u=x+s*1.35;v=y+q*1.17
            m.rod((u-.079,v,10.32),(u+.079,v,10.32),.163,'gun',24)
        m.box(x+.61,y+.24*s,10.45,1.12,.126,.277,'graphite')
