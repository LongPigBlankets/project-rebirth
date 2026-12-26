"""The only powered rise on the melt path is the guided ladle.
All dimensions and free surface levels are in metres in workshop space."""
from metal_bay_kit import *
from metals_launder import courses, FALL, HALF
from math import atan2

def conveyor(m,start,end,scrap=False,hood=False,moving=False):
    a,b=Vector(start),Vector(end)
    direction=(b-a).normalized()
    cross=Vector((direction.y,-direction.x,0)).normalized()
    up=cross.cross(direction)
    length=(b-a).length
    yaw=atan2(cross.y,cross.x)
    angle=atan2(direction.z,hypot(direction.x,direction.y))
    def box(t,u,h,w,d,z,k):
        m.rot(*(a+t*direction+cross*u+up*h),w,d,z,k,(angle,0,yaw))
    m.group('Burden conveyor / frame')
    box(length/2,0,-.116,1.81,length,.232,'rubber')
    box(length/2,0,-.65,1.69,length,.088,'gun')
    for s in SIDES:
        box(length/2,s*.971,-.29,.157,length,.72,'steel')
        box(length/2,s*.964,.27,.117,length,.5,'china' if scrap else 'green')
        box(length/2,s*.966,.54,.16,length,.06,'ochre')
    for i in range(ceil(length/.88)+1):
        p=a+direction*(i*length/ceil(length/.88))-up*.402
        m.rod(p-1.11*cross,p+1.11*cross,.164,'iron',16)
        for s in SIDES:m.rod(p+1.08*s*cross,p+1.19*s*cross,.104,'silver',10)
    for t in (0,length):
        p=a+t*direction-up*.35
        m.rod(p-cross*1.08,p+cross*1.08,.341,'graphite',24)
        for s in SIDES:m.rod(p+s*1.08*cross,p+s*1.17*cross,.26,'yellow',16)
    # Removable preheater hoods leave the moving scrap visible in the gaps.
    if hood:
        for i in range(int(length/3)):
            t=1.8+i*3
            box(t,0,1.16,2.26,2.27,.14,'stainless')
            for s in SIDES:
                box(t,s*1.03,.69,.126,2.26,.98,'mill')
                for j in range(6):box(t+j*.31-.8,s*1.105,.74,.067,.106,.81,'steel')
            for j in [-.88,.88]:box(t+j,0,1.26,2.33,.124,.106,'gun')
    if moving:
        m.group('Charge load')
        metals_casting.marker('ChargeStep',direction*.91)
    for i in range(int((length-(1 if moving else 0))/.91)):
        t=i*.91+.43
        box(t-.4,0,.091,1.74,.095,.179,'steel')
        for j in range(11):
            u=m.rand.uniform(-.66,.66)
            p=a+(t+m.rand.uniform(-.23,.23))*direction+u*cross+up*(.329-abs(u)*.21)
            if scrap:
                m.rot(*p,.412,.231,.199,m.vary(['iron','steel','burner','inox'][j%4]),(i,j*.41,i+j))
            else:
                m.oval(*p,.248,.213,.17,m.vary('rock'),7)

def feed(m,grade,alloy):
    if grade==1:
        if alloy:
            bin_set(m,-6.18,28.22,3.02,3.69)
            conveyor(m,(-6.18,28.19,1.38),(-13.79,28.19,3.36),moving=True)
            conveyor(m,(-13.79,28.2,2.95),(-13.79,23.85,2.73))
            for u in [-9.1,-13.78]:stand(m,u,28.22,.37,1.36 if u>-12 else 2.14)
        else:
            conveyor(m,(-7.48,-21,2.31),(-7.48,.2,22.3),moving=True)
        return
    # Incline from the scrap pocket, split to both hearths along their outer edge.
    conveyor(m,(-11.33,-23.74,2.42),(-12.09,-15.63,8.29),True,False,True)
    conveyor(m,(-12.09,-15.63,8.15),(-12.09,1.5,7.94),True,True)
    m.group('Preheater / supports')
    for v in (-20.52,-16.33,-8.34,-1.24):
        z=(2.42+(v+23.74)*.724 if v<-15.63 else 8.15-(v+15.63)*.0123)-.72
        for u in (-13.19,-10.99):
            if v<-15.63 or v==-1.24:stand(m,u,v,.28,z)
        m.box(-12.09,v,z-.13,2.61,.21,.186,'gun')
        if v==-8.34:m.beam((-13.19,v,z),(-14,v+.61,4.1),.23,.28,'steel')
    for v,h in [(-14.09,8.08),(.92,7.94)]:
        # Steel-lined side inlets bypass the shared electrode mast.
        tip=(-10.38,v+.9,6.99)
        for j in [-1,1]:
            m.beam((-11.69,v+j*.48,h), (tip[0],tip[1]+j*.48,tip[2]),.13,.58,'iron')
        m.beam((-11.75,v,h-.26),(tip[0],tip[1],tip[2]-.26),1.12,.16,'steel')
        m.box(-11.92,v,8.13,.32,1.78,.51,'ochre')
        for i in range(6):
            t=i/6
            m.rot(-11.56+t*1.14,v+.89*t,h-t*.99,.35,.27,.21,m.vary('steel'),(i,i*.6,1))

def channel(m,label,xy,levels,open_bank=None):
    assert all(a>b for a,b in zip(levels,levels[1:])),(label,levels)
    m.group(label)
    courses(m,xy,levels,open_bank=open_bank)
    m.routes[label]=[(*p,z) for p,z in zip(xy,levels)]
    # Separate saddle bands, away from the coupling plane.
    m.group('Runner jackets')
    for (a,b),(p,q),z,w in zip(xy,xy[1:],levels,levels[1:]):
        d=hypot(p-a,q-b)
        for j in range(int(d/1.32)):
            t=(j+.5)/int(d/1.32)
            x,y,h=a+t*(p-a),b+t*(q-b),z+t*(w-z)
            for s in SIDES:
                m.rot(x+s*.567*(q-b)/d,y-s*.567*(p-a)/d,h-.143,.132,.074,.62,'gun',(0,0,atan2(q-b,p-a)))
            m.rot(x,y,h-.466,.14,1.194,.07,'steel',(0,0,atan2(q-b,p-a)))
    return levels

def slope(xy,end,rate):
    levels=[end]
    for (x,y),(u,v) in reversed(list(zip(xy,xy[1:]))):
        levels.insert(0,levels[0]+hypot(u-x,v-y)*rate)
    return levels

def lift(m,x,y,h,along_y):
    # The ladle docks beside the spout, with no fixed trough inside its travel.
    low=3.18
    m.stroke=h-low
    offset=0 if along_y or x<0 else 1.01
    metals_casting.marker('LadleStroke',(x,y,m.stroke))
    m.group('Lift guides')
    m.box(x,y,.115,3.94,3.39,.253,'concrete',.11)
    for s in SIDES:
        u,v=(x+1.86*s,y) if along_y else (x+s*offset,y+s*1.97)
        stand(m,u,v,.421,h+1.32)
        for j in SIDES:
            m.cyl(u+j*.135,v,.65,.078,h+.39,'inox',16)
        for z in range(1,int(h),2):
            m.box(u,v,z,.56,.53,.095,'gun')
        m.cyl(u,v,h+1.29,.312,.35,'ochre',20)
    if along_y:m.box(x,y,h+1.16,4.25,.56,.401,'mill')
    else:m.beam((x-offset,y-2.16,h+1.36),(x+offset,y+2.16,h+1.36),.55,.41,'mill')
    for s in SIDES:
        m.box(x+s*.691,y,h+1.56,.41,.59,.29,'steel')
    m.group('Ladle carriage')
    m.box(x,y,h-2.52,3.43,3.24,.262,'mill',.12)
    pot(m,x,y,h-2.26,1.27,2.53,h)
    for s in SIDES:
        u,v=(x+1.86*s,y) if along_y else (x+s*offset,y+s*1.97)
        m.box(u,v,h-2.44,.693,.691,1.94,'steel',.058)
        for k in [-2.24,-1.02]:
            m.box(u,v,h+k,.756,.751,.19,'yellow')
        m.box(x+1.55*s,y,h-2.31,.31,.56,1.38,'gun')
    a,b=(0,1) if along_y else (1,0)
    m.rod((x+.94*a,y+.94*b,h-.158),(x+1.82*a,y+1.82*b,h-.178),.267,'clay',24)
    m.group('Upper pour')
    m.tube([(x+(1.8+.636*t/12)*a,y+(1.8+.636*t/12)*b,h-.164-.665*(t/12)**2)
            for t in range(13)],.124,'molten',16)

def tap(m,points,h,index=0,open_bank=None):
    # One burner/arc tap can open at a time. The second shell is preheating.
    levels=slope(points,h,.046)
    channel(m,'Furnace runner '+str(index),points,levels,open_bank)
    x,y=points[-1]
    a,b=points[-2]
    d=hypot(x-a,y-b)
    m.group('Lower pour '+str(index))
    m.tube([(x+(x-a)/d*1.91*t/20,y+(y-b)/d*1.91*t/20,h-.076-(h-3.045)*(t/20)**2)
            for t in range(21)],.143,'molten',20)
    return levels

def return_run(m,points,rate):
    levels=slope(points,metals_casting.HEIGHT,rate)
    channel(m,'Ladle run out',points,levels)
    m.group('Port saddles')
    for u in [16.58,19.51]:
        metals_casting.saddle(m,u,0,levels[-1]+rate*(20-u),5.27)
        m.box(u,0,5.168,.25,5.6,.102,'gun')
    return levels

def support(m,x,y,z):
    m.group('Runner trestles')
    stand(m,x,y,.31,z-.51)
    m.box(x,y,z-.57,1.21,1.21,.13,'steel')
    for s in SIDES:
        m.beam((x,y,z-1.41),(x+s*.47,y,z-.56),.11,.11,'iron')

def build(m,grade,alloy):
    m.routes={}
    feed(m,grade,alloy)
    if grade==1 and not alloy:
        # Pass over the wind main, then descend between stove and stair.
        tap(m,[(2,-3.07),(2,-9.51)],5.29)
        support(m,2,-8.32,5.345)
        support(m,2,-4.9,5.502)
        path=[(4.12,-11.7),(5.51,-11.7),(6.82,-10.39),(6.82,-7.42),
              (7.81,-6.43),(11.68,-6.43),(12.77,-5.34),(12.77,-1.24),(14.01,0),(20,0)]
        levels=return_run(m,path,.145)
        lift(m,2,-11.7,levels[0]+.68,False)
        for j in (1,3,5,7):support(m,*path[j],levels[j])
    if grade==2:
        # Two gated spouts. The long channel runs along the former rail axis.
        y=8.22 if alloy else -2.19
        axis=-.78 if alloy else 0
        run=[(-4.24,-9.31),(axis-.84,-9.31),(axis,-8.47),(axis,y)]
        h=4.94-sum(hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(run,run[1:]))*.046
        if alloy:run[-1:-1]=[(axis,4.5),(axis,5.2)]
        levels=tap(m,run,h,open_bank=(3,1) if alloy else None)
        for v in [-8.37,-3.42]+([1.71,7.53] if alloy else []):
            support(m,axis,v,h+(y-v)*.046)
        if alloy:
            # Branch valve meets the first runner at its local elevation.
            z=h+(y-4.85)*.046
            channel(m,'Shell B branch',[(-4.24,4.85),(axis-.289,4.85)],[4.94,z+.025])
        else:
            tap(m,[(-4.24,4.85),(-.84,4.85),(0,4.01),(0,2.19)],4.654,1)
            support(m,0,3.86,4.73)
            levels=return_run(m,[(2.12,0),(20,0)],.069)
            for u in (3.11,7.43,11.6,14.06):support(m,u,0,6.27+.069*(20-u))
            lift(m,0,0,levels[0]+.68,False)
    if not alloy:return
    if grade==1:
        tap(m,[(-9.3,11.62),(-9.3,9.99),(-8.33,9.02),(-5.45,9.02)],4.11)
        support(m,-7.61,9.02,4.21)
        lift(m,-3.26,9.02,13.92,False)
        points=[(-1.14,9.02),(3.41,9.02),(4.34,9.95),(4.34,14.81)]
        chamber=[13.24,13.01,12.94,12.81]
        support(m,-.46,9.02,13.2)
        m.group('Chamber inlet / bracket')
        m.beam((1.5,11.82,10.52),(4.34,9.95,12.39),.24,.26,'mill')
        m.beam((4.34,9.94,12.39),(4.34,12.14,12.31),.29,.28,'iron')
        path=[(6.63,12.36),(6.63,7.65)]
        pool=12.18
    else:
        lift(m,-.78,10.41,19.96,True)
        points=[(-.78,12.53),(-.78,16.56)]
        chamber=[19.28,19.095]
        path=[(4.05,14.23),(6.63,11.65),(6.63,7.65)]
        pool=18.32
    channel(m,'Chamber inlet',points,chamber)
    m.group('Chamber spill')
    m.cyl(*points[-1],pool-.036,.207,chamber[-1]-pool+.042,'molten',24)
    path.extend([(7.59,6.69),(11.72,6.69),(12.79,5.62),(12.79,1.04),(13.83,0),(20,0)])
    levels=return_run(m,path,.076)
    # A side tap, away from the trunnion ring. Its fall is independent of
    # the height of the top-charge lip. Support on the edges of the ladle pit.
    m.group('Chamber tap block')
    dx,dy=(0,-1) if grade==1 else (.707107,-.707107)
    for d,r,k in [(-.59,.94,'iron'),(-.16,.81,'steel'),(.12,.696,'clay')]:
        m.rod((path[0][0]+dx*(d-.51),path[0][1]+dy*(d-.51),levels[0]-.047),
              (path[0][0]+dx*d,path[0][1]+dy*d,levels[0]-.047),r,k,40)
    m.group('Hot bridge over receiving well')
    for u in [1.49,14.53]:
        stand(m,u,6.69,.414,6.16)
    for z in (5.36,6.07):m.box(8.01,6.69,z,13.41,.45,.184,'iron')
    for i in range(12):
        x=1.49+i*1.085
        m.beam((x,6.69,5.44+i%2*.69),(x+1.085,6.69,6.13-i%2*.69),.153,.151,'mill')
    for x in [7.63,11.68]:
        m.box(x,6.69,6.24,.28,.29,levels[-6]-.076*(x-7.59)-6.68,'gun')
    for v in (1.23,4.97):
        top=levels[-3]+.076*(v-1.04)-.45
        m.box(13.84,v,top-.16,2.54,.21,.16,'iron')
        m.beam((13.84,v,top-2.12),(12.79,v,top-.16),.166,.16,'gun')
        m.box(13.84,v,.13,.17,.22,top-.27,'mill')
    m.box(6.63,10.67,.112,.46,.46,levels[0]-.81,'mill')

def audit(m,sc):
    assert sum(ob.name=='Ladle carriage' for ob in sc.objects)==1
    # In the saved review pose the ladle has risen and is discharging.
    # The game switches these streams on only at the low stop.
    for ob in sc.objects:
        if ob.name.startswith('Lower pour'):ob.hide_render=True
    for label,stations in m.routes.items():
        ob=sc.objects[label]
        lip=[v.co for v in ob.data.vertices if abs(v.co.z-metals_casting.HEIGHT)<.00001]
        if label=='Ladle run out':
            assert len([p for p in lip if abs(p.x-20)<.00001])==2
        # A miter shifts each bank symmetrically about the station.
        for x,y,z in stations:
            bank={v.co.copy().freeze() for v in ob.data.vertices if abs(v.co.z-z)<.00001 and hypot(v.co.x-x,v.co.y-y)<.55}
            assert len(bank)==2 and (sum(bank,Vector())*.5-Vector((x,y,z))).length<.0001,(label,bank)
    return dict(stroke=m.stroke,channels=m.routes)
