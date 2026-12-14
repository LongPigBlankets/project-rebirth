"""Overgrowth on the 60 × 48 m refinery. South is -Y, heights in metres."""
from math import sin, cos, tau
from random import Random
from factory_ruins import F
from ruin_growth import creeper, trail, meadow, sapling, spray, thicket, MEADOW

LIMITS = (29.99, 23.99)


def vine(m,width,seed,*path):
    creeper(m,path,width*.89,seed,LIMITS)


def fringe(m,x,y,z,length,width,seed):
    """Several unequal pendant shoots from a south-facing beam."""
    for i,scale in enumerate((.48,1,.67)):
        a=x+(i-1)*width*.69
        bottom=z-scale*length
        path=[(a,y,z),(a+.16*sin(seed+i),y-.26,z-.51),
              (a+.19*cos(seed-i),y-.32,(z+bottom)*.5),(a+.29*sin(i+seed),y-.34,bottom)]
        vine(m,width*(.78 if i!=1 else 1),seed+i,*path)
        if i==1: trail(m,path,width*.82,seed)


def scrub(m,x,y,z,w,d,h,seed):
    """Loose patches of grass along large concrete pours, without a rectangular edge."""
    rng=Random(seed)
    def patch(t):
        r=.72+.19*sin(3*t+seed)+.12*cos(5*t-seed)+rng.uniform(-.07,.07)
        return w*r*cos(t),d*r*sin(t)
    n=24 if m.near else 13 if not m.far else 8
    points=[patch(tau*i/n) for i in range(n)]
    for j in range(1 if m.far else 2):
        m.poly([(x+a*(.77-.21*j),y+b*(.77-.21*j),z+.013+j*.009+.002*sin(seed))
                for a,b in points], 'grass_'+('C0BD8B','DFDB9E')[j])
    for i in range(36 if m.near else 17 if not m.far else 6):
        a,b=patch(i*2.4)
        r=rng.uniform(.33,1.06)
        u,v=x+r*a,y+r*b
        t=i*2.4+seed
        scale=rng.uniform(.47,1.15)*h
        span=min(w,d,1.1)*(.75 if not m.far else 1.32)
        spray(m,(u,v,z+.018),(cos(t)*.33*scale,sin(t)*.33*scale,scale),
              (-span*sin(t),span*cos(t),.02),4+i%4,('FBF59F','E6D889','D0DE90')[i%3])
        if m.near:
            for j in range(3):
                s=t+j*2.1
                p=u+.19*cos(s)
                q=v+.19*sin(s)
                m.poly([(p-.027,q,z),(p+.027,q+.03,z),
                        (p+.28*cos(s),q+.23*sin(s),z+scale*(1+.34*sin(i+j)))],MEADOW[(i+j)%6])


def tanks(m,heavy):
    # Keep the ruptures open. The eastern tank loses more of its shoulder in
    # the second ruin, so take the vine around the opposite side of the rim.
    top=5.11 if heavy else 9.51
    for i,x in enumerate((-24.6,-15.04)):
        def p(t,z): return (x+4.39*cos(t),-15.6+4.39*sin(t),z)
        for j,(start,finish) in enumerate([(-3.08,-1.61),(-1.4,.29)]):
            vine(m,.97,27+i*4+j,*[p(start+(finish-start)*k/9,1.06+.33*cos(k+j)) for k in range(10)])
        start=-2.69 if heavy or i else -2.24
        finish=-2.12 if i else -2.76 if heavy else -1.1
        vine(m,1.18,64+i,*[p(start+(finish-start)*k/9+.12*sin(k),.65+(top-.38)*k/9) for k in range(10)])
        a,b=((-3.08,-2.55) if not i else (-3.04,-2.08)) if heavy else ((-3.1,-.18) if not i else (-3,-1.78))
        vine(m,1.05,82+i,*[p(a+(b-a)*k/9,top+.13+.16*sin(k)) for k in range(10)])
        for j,t in enumerate([a+.11,b-.09]):
            vine(m,.83,28+i*2+j,p(t,top+.07),p(t+.03,top-.56),
                 p(t-.02,top*.76),p(t+.11,top*(.63 if j else .38)))
        # Lateral offshoots follow the weld and split at the torn blue band.
        for j,angle in enumerate((-2.42,-1.69,-.63)):
            reach=(.41,.62,.39)[j]
            vine(m,1.02,142+i*3+j,*[p(angle+reach*k/6,1.11+(top*.45-1)*k/6+.14*sin(k+j)) for k in range(7)])
        vine(m,1.27,103+i,*[p(-2.72+.17*k,top*.43+.44*cos(k*.64)) for k in range(8)])
        if not heavy and not i:
            vine(m,1.28,127,*[p(-1.29-.07*k+.12*sin(k),top-.91*k) for k in range(8)])
            thicket(m,x-1.87,-17.32,top+.07,1.37,1.04,73)
        if i:
            vine(m,.94,162,p(-.06,top-.27),p(-.13,top*.83),p(-.27,top*.58),p(-.21,top*.26))
        vine(m,.79,33+i,*[p(.5+.22*sin(k),.81+k*(top-.61)/6) for k in range(7)])
    vine(m,1.07,18,(-29.24,-22.62,.64),(-27,-22.66,1.67),(-24,-22.64,1.52),
         (-22.36,-22.64,1.27),(-20.21,-22.63,1.71),(-18.59,-22.64,.31))
    vine(m,.96,21,(-15.78,-22.61,.43),(-14.17,-22.62,1.34),(-10.36,-22.59,1.52),
         (-10.1,-20.44,1.68),(-10.15,-18.76,.28))


def columns(m,heavy):
    # Climb the outside of each column, bending around the circular landings.
    for i,(x,y,h,r) in enumerate([(-18,2,26,2.23),(-24,11,20,1.67),(-24,-2,15,1.35),(-15,16,17,1.48)]):
        if heavy: h=(11,7,10,8)[i]
        path=[]
        for k in range(h+1):
            radius=r+(.96 if k>=4 and (h-2-k)%6 in (0,5) else .14)
            t=-1.45+.77*sin(.39*k+i)+.15*cos(k)
            path.append((x+radius*cos(t),y+radius*sin(t),.34+k))
        vine(m,.99 if not i else .83,i+7,*path)
        for z in range(h-2,3,-6):
            vine(m,.85,2*z+i,*[(x+(r+.91)*cos(a),y+(r+.91)*sin(a),z+.26+.23*sin(4*a))
                               for a in [-2.77,-2.45,-2.1,-1.76,-1.42,-1.1,-.73]])
    z=6.94 if heavy else 10.24
    for x in (-27.9,-19,-10.9):
        vine(m,1.19,int(-x), (x,-6,.28),(x+.23,-5.93,3.26),(x-.23,-6.12,5.75),(x,-6.38,z))
    vine(m,1.04,61,(-26,-6.44,z-.28),(-21.62,-6.51,z+.39),(-18,-6.46,z+.17),(-16.24,-6.53,z-.26))
    for k in range(2 if heavy else 3):
        a,b=(-17.6,-12.6) if k%2==0 else (-12.6,-17.6)
        vine(m,.72,16+k,(a,-7.5,1.3+3.3*k),((a+b)/2,-7.54,3+3.3*k),(b,-7.53,4.6+3.3*k))


def crossing(m,heavy):
    # No growth below the truss in the vehicle envelope. Long curtains
    # hang from the outer bays only.
    for side in [-1,1]:
        x=side*11
        for y in (2.8,8.8):
            vine(m,1.03,int(16+x+y),(x,y-.44,F),(x-.34,y-.41,2.78),
                 (x+.24,y-.39,5.03),(x-.25,y-.37,6.73),(x,y-.33,8.87))
        vine(m,1.1,30+side,(x,2.48,8.91),(x*.81,2.54,9.16),(x*.57,2.47,8.65),(x*.32,2.49,9.08))
        fringe(m,x*.84,2.42,8.96,5.42 if side==-1 else 4.44,.91,56+side)
    vine(m,.91,81,(-5.32,2.47,8.75),(-2.37,2.56,8.97),(.3,2.49,8.56),(2.71,2.54,8.94),(4.34,2.49,8.87))
    for i,x in enumerate([-6.81,-3.39,.93,5.59]):
        fringe(m,x,2.49,8.79,[2.58,1.64,2.34,1.88][i],.66,86+i)
    vine(m,.88,111,(-10.88,8.94,8.81),(-7.1,9,9.24),(-3.11,8.94,8.72),(-2.68,8.94,7.21))
    for i,x in enumerate([-8.56,-6.87,6.93,8.16]):
        fringe(m,x,2.39,8.81,3.36+.71*cos(i),.65,123+i)
    for j,x in enumerate((-9.74,-7.39,-2.61,3.66,7.85,10.26)):
        thicket(m,x,2.86,8.67,1.31,.98+.38*sin(j*2.37),101+j)
    vine(m,1.02,97,(-10.68,2.53,6.62),(-7.67,2.51,6.78),(-6.31,2.51,6.64),(-4.43,2.51,7.99),(-2.51,2.49,6.79))
    vine(m,1.13,101,(5.33,2.51,8.66),(6.41,2.47,6.65),(9.64,2.41,6.81),(10.95,2.42,6.44))
    if heavy:
        vine(m,.87,11,(10.97,5.77,9.48),(7.3,5.72,9.81),(6.04,5.65,9.69),(3.24,5.72,7.53))


def fan_hall(m,heavy):
    h=10 if heavy else 15
    for i,x in enumerate((11,17,29)):
        end=h if i==0 else (4 if heavy else h-2)
        vine(m,1.26,i+8,*[(x+.31*cos(k),1.69,.43+(end-.28)*k/6) for k in range(7)])
    vine(m,1.06,152,(10.62,2,h-.34),(10.58,4.9,h+.24),(10.61,9.24,h+.11),
         (10.57,12.73,h-.13),(10.55,17.46,h+.27),(10.6,19.98,h-.34))
    vine(m,1.16,38,(10.57,1.71,h+.03),(12.34,1.69,h+.24),(15.31,1.69,h-.15),(16.96,1.72,h+.14))
    fringe(m,12.82,1.64,h+.22,3.53,.81,31)
    fringe(m,16.75,1.73,h+.31,5.89,.98,81)
    # The double row of fans gives way to a ripped deck. Colonise surviving
    # strips of roof, leaving the impellers and tilted fan in the breach clear.
    y=14.21 if heavy else 8.08
    vine(m,.89,83,*[(x,y+.21*sin(x),h+.23*cos(x*.58)) for x in (16.32,18,20.3,23.1,25.2,27.1,29)])
    if heavy:
        vine(m,.99,87,(17.1,14,10.1),(16.84,11.61,10.19),(17,8.43,10.05),(16.98,8.29,7.13))
        fringe(m,23.02,14.13,10.22,3.01,.86,53)
    else:
        vine(m,.79,36,(26.1,8.2,15.23),(26.21,6.7,14.63),(26.24,4.27,13.72),(26.09,3.24,10.85))
    for j,y in enumerate((10.13,14.62,19.45)):
        vine(m,1.07,62+j,(29.49,y,1.38),(29.46,y-1.39,h*.28),(29.49,y-2.81,h*.42),
             (29.5,y-2.03,h*.61),(29.54,y-.81,h*.71))
        vine(m,1.02,65+j,(29.48,y,h-.38),(29.43,y+1.69,h-1.66),(29.53,y+2.29,h-3.48))
        vine(m,1.27,51+j,*[(29.5,y+.68*sin(k*1.54+j),.58+(h-.38)*k/7) for k in range(8)])
    vine(m,1.23,78,(29.44,8.13,h-.42),(29.37,11.94,h+.17),(29.48,15.43,h+.32),
         (29.41,18.86,h+.12),(29.21,20.33,h-.11),(26.31,20.39,h+.28),(24.1,20.38,h-.12))


def dock(m,heavy):
    h=4.69 if heavy else 8.49
    vine(m,1.1,105,(29.17,-3.12,.35),(29.27,-3.84,2.42),(29.19,-6.21,3.17),
         (29.24,-8.32,4.54),(29.26,-10.33,4.48))
    vine(m,.98,108,(29.26,-9.41,.29),(29.27,-8.26,1.28),(29.22,-7.94,2.58),
         (29.28,-5.34,3.02),(29.28,-4.91,h))
    for i,x in enumerate((7,26)):
        vine(m,.79,72+i,(x,-16.94,F),(x+.16,-17.02,1.38),(x-.17,-16.93,3.29),(x,-17.47,4.92))
    for i,(a,b) in enumerate([(6.34,10.01 if heavy else 11.49),(23.93 if heavy else 22.08,26.93)]):
        vine(m,1.08,53+i,(a,-17.53,4.87),((a+b)/2,-17.52,5.14),(b,-17.5,4.82),(b,-15.1,4.98),(b,-12.16,5.07))
        fringe(m,a+.8,-17.56,4.98,2.53 if i==0 else 1.98,.76,94+i)
    vine(m,.86,33,(7,-17.45,.38),(8.1,-17.42,1.26),(10.1,-17.4,1.17),(11.31,-17.42,.46))
    vine(m,.92,93,(18.85,-17.48,.42),(19.63,-17.38,1.25),(21.1,-17.38,1.21),(22.63,-17.46,.64))
    vine(m,1.15,71,(29.16,-10.74,.41),(29.33,-10.69,2.3),(29.19,-10.96,4.51),(29.23,-10.84,h))
    vine(m,1.15,72,(29.22,-8.57,h-.32),(29.26,-6.4,h+.28),(29.29,-2.91,h+.07),(29.21,.03,h+.31),(26.17,.18,h-.18))
    vine(m,1.05,73,(28.91,-1.24,.31),(29.25,-.81,2.48),(29.31,-1.69,4.39),(29.26,-1.21,h+.21))
    vine(m,.95,96,(29.16,-11.16,h-.18),(26.41,-11.23,h+.11),(24.59,-11.22,h+.21),(22.38,-11.12,h-.11))
    if not heavy:
        fringe(m,23.02,-11.22,h,2.92,.79,97)
        vine(m,.93,87,(15.14,-5.28,8.51),(17.21,-5.37,8.56),(19.7,-5.41,8.32),(20.43,-5.22,7.11))
    vine(m,1.09,88,(14.84,-1.97,F),(14.76,-2.22,2.53),(14.73,-1.93,4.33),(14.81,-2.16,h+.21))


def roof_beds(m,heavy):
    h=4.69 if heavy else 8.49
    for i,(x,y,z,w,d) in enumerate([
        (8.61,-15.96,4.94,1.52,1.04),(8.12,-12.78,4.94,1.34,1.37),
        (25.11,-14.67,4.94,1.39,2.13),(24.01,-9.91,h,1.65,1.16),
        (28.14,-5.44,h,.83,1.76),(17.1,-3.48,h,1.88,1.53),
        (22.82,-1.09,h,2.45,.89),(19,-8.46,5.07 if heavy else 5.12,1.74,1.22)]):
        meadow(m,x,y,z,w,d,.49+.13*cos(i*3),13+i)
    h=10 if heavy else 15
    for i,(x,y) in enumerate([(11.28,14.1),(16.99,18.91),(22.84,15.77),(27.94,19.73),
                              (11.49,3.36),(13.88,8.08),(16.21,6.92)]):
        scrub(m,x,y,h+.05,1.22,.81,.61,69+i)
    if not heavy:
        for i,x in enumerate([17,23,28.61]): scrub(m,x,11.6,h+.05,.81,2.39,.67,52+i)
    else:
        thicket(m,23.19,13.93,9.83,1.29,1.18,55)
    birch(m,16.9,19.26,h+.01,4.18,87)
    birch(m,11.34,13.97,h+.01,3.36,23)
    if not heavy: birch(m,22.96,15,h+.01,3.71,19)


def footings(m):
    for j,(x,y,r) in enumerate([(-24.6,-15.6,4.34),(-15.04,-15.6,4.34),(-18,2,2.12),(-24,11,1.59)]):
        for i,angle in enumerate((-.31,2.86)):
            vine(m,1.13,32+3*j+i,*[(x+r*cos(angle+k*.32),y+r*sin(angle+k*.32),
                                     .69+.13*cos(k)) for k in range(8)])
        a=-.59 if j%2 else 2.7
        scrub(m,x+.51*r*cos(a),y+.5*r*sin(a),.76,r*.39,r*.52,.78,13+j)
        thicket(m,x+.78*r*cos(a),y+.78*r*sin(a),.76,r*.33,1.1,38+j)
        if j<2:
            vine(m,1.31,207+j,*[(x+r*cos(a+t*.18),y+r*sin(a+t*.18),.84+.17*cos(t)) for t in range(12)])
    for i,x in enumerate([-21.91,-19.26,-17.84]):
        vine(m,.99,13+i,(x,-5.89,.71),(x+1.34,-3.69,1.06),(x+3.38,.55,.94),(x+6.68,6.44,1.52))
    for j,x in enumerate((-24.6,-15.04)):
        vine(m,.86,44+j,(x-3.21,-17.46,.87),(x-1.8,-16.89,1.06),(x-.43,-16.34,.94),(x+1,-15.29,.9))
    vine(m,.83,13,(13.71,-17.1,.56),(16.7,-17.14,.72),(19.01,-17.1,.71),(21.3,-17.1,.34))


def ruins(m):
    for i,(x,y,h) in enumerate([(-29,-22,1.86),(28,-10,3.81)]):
        vine(m,1.08,i,(x,y,.41),(x,y+.31,h),(x,y+2,h*.43),(x,y+4.2,.94),
             (x,y+6.61,1.23),(x,y+9.5,.61))
    for i,(x,y) in enumerate([(-28,20.81),(13,19.81)]):
        vine(m,1.27,42+i,*[(x+j*1.96,y,1.06+.63*cos(j*1.75+i)) for j in range(8)])
    for i,(x,y) in enumerate([(11,2),(17,2),(23,10),(29,10),(11,19),(29,19)]):
        vine(m,1.08,92+i,(x-1.36,y-.61,.32),(x-.38,y-.72,.88),(x+.27,y-.44,1.62),
             (x+.39,y+.31,1.04),(x+.56,y+.81,.32))
    for i,x in enumerate((12,16,18)):
        vine(m,.87,85+i,(x,14,1.54),(x+2.13,10,1.14),(x+4.18,5.64,.91),(x+6,2,.68))


def understory(m,level):
    # Avoid all six rows of removable goods and the southern dock stairs.
    points=[(-28.2,-21.47),(-23.31,-21.29),(-13.54,-21.18),(-10.83,-11.09),
            (-19.96,-9.49),(-28.51,-4),(-22.31,.51),(-12.18,3.31),(-15.31,7.72),
            (-28.12,16.7),(-20.4,19.94),(-12.84,20.74),(10.51,.32),(12.96,-6.53),
            (16.17,1),(24.35,1.54),(28.27,5.23),(28.41,-12.6),(26.48,-17.96),
            (19.71,-18.41),(9.49,21.13),(23.41,21.36),(13.6,21.24)]
    if level:
        points += [(-12.66,15.14),(-23.16,8.78),(-17.24,11.91),(12.24,4.38),(28.04,12.67),(20.2,7.11)]
    if level==2:
        points += [(-18.07,-15.16),(-26.48,-10.96),(21.46,-13.26),(14.36,-11.35),
                   (-24.48,20.46),(-23.21,-3.02),(21.62,19.26),(24.11,-8.38),(14.36,11.91)]
    for i,(x,y) in enumerate(points):
        z=F
        if level==2:
            if (x+15.04)**2+(y+15.6)**2 < 4.32**2: z=.76
            elif 13.5<x<26.5 and -17<y<-11: z=.69
        thicket(m,x,y,z,1.09+.32*cos(i*3.54),1.19+.52*sin(i*2.94),i+21)


def birch(m,x,y,z,h,seed):
    """Keep a forked silhouette at distance without modelling every twig."""
    if m.near:
        sapling(m,x,y,z,h,seed)
        return
    fork=(x+.066*h,y+.022*h,z+.53*h)
    m.post((x,y,z),fork,.022*h,'BCB7A2',tip=.014*h,sides=4)
    for i in range(3 if m.far else 5):
        a=seed+i*2.41
        r=(.055+.12*(i!=0))*h
        u=x+r*cos(a)
        v=y+r*sin(a)
        w=z+h*(.93-.064*i)
        m.post(fork,(u,v,w),.012*h,'675438',tip=.005*h,sides=3)
        for j in range(7 if m.far else 13):
            t=j*2.4
            d=h*(.29+.07*cos(j))
            spray(m,(u+.23*d*cos(t),v+.23*d*sin(t),w-.46*d),
                  (.54*d*cos(t),.54*d*sin(t),d),(-d*sin(t),d*cos(t),.02),4+j%4,'FFFFC0')


def pioneers(m,level):
    plants=[(-26.34,18.71,4.92),(27.17,21.44,4.53),(-12.04,-9.71,3.82),(13.57,-2.51,3.52)]
    if level: plants += [(-16.71,10.52,5.68),(24.37,1.43,4.48),(-22.49,-3.51,4.49)]
    if level==2:
        plants += [(-25.47,-9.41,5.59),(-11.81,3.42,4.73),(14.85,8.44,5.86),
                   (26.11,-9.39,4.96),(20.13,-16.42,3.91),(-23.74,14.46,3.89)]
    for i,(x,y,h) in enumerate(plants):
        slab=level==2 and 13.5<x<26.5 and -17<y<-11
        birch(m,x,y,.69 if slab else F,h,19+i)


def meadow_edges(m,level):
    beds=[(-26.34,-21.47),(-16.37,-21.46),(-11.22,-12.26),(-27.07,1.23),(-11.84,8.91),
          (-18.1,21.44),(-25.96,20.59),(11.84,-8.46),(14.98,.47),(26.71,2.87),
          (27.88,-15.11),(21,-18.41),(11.72,-18.56),(24.14,21.66),(16.99,21.37)]
    if level: beds.extend([(-20.44,12.39),(20.34,6.99),(27,14.87),(-12.13,14.4)])
    for i,(x,y) in enumerate(beds):
        meadow(m,x,y,F+(.033 if y<-17.4 and x>6 and level!=2 else 0),
               1.39+.34*cos(i),1.17+.29*sin(i),.63+.23*cos(i*1.65),14+i)


def road(m,level):
    # Low, sparse shoots along the paint and asphalt cracks. Keep the central
    # wheel paths open and both ends of the north–south route unobstructed.
    z=F if level==2 else F+.047
    rng=Random(802)
    for s in (-1,1):
        # Interrupted seams follow the fractured verge, with short runners
        # extending obliquely across the paint. No repeated lane pattern.
        for j in range(12):
            if rng.random()<(.42 if not level else .29): continue
            y=-20.3+3.67*j+rng.uniform(-1.14,1.14)
            x=s*rng.uniform(4.29,6.08)
            scrub(m,x,y,z,rng.uniform(.71,1.51),rng.uniform(1.09,2.34),.37+.1*level,j+17*s)
            if j%3:
                scrub(m,x-.87*s,y+.93,z,1.07,.56,.32,j+74*s)
    for i,(x,y) in enumerate([(-2.77,-19.83),(2.93,-10.36),(-1.54,-6.03),(-3.41,4.47),(2.39,16.22)]):
        scrub(m,x,y,z,1.02,.32,.16+.043*level,17+i)
    if level:
        for i,(x,y) in enumerate([(-2.93,-1.16),(3,8.32),(-3.16,18.19),(.43,-14.82)]):
            scrub(m,x,y,z,1.43,.59,.24,i+47)


def verges(m,level):
    for i,(x,y,w,d) in enumerate([
        (-27.9,-8.38,1.75,2.47),(-22.84,-7.89,2.84,1.17),(-11.35,-2.16,1.32,3.31),
        (-27.92,8.41,1.74,3.5),(-15.32,21.45,3.11,1.47),(-23.1,21.16,3.36,1.64),
        (-9.94,12.23,1.06,2.74),(-8.17,-9.94,1.74,1.87),(-8.2,-21.83,1.93,1.57),
        (9.44,-21.79,2.87,1.56),(17.71,-18.7,3.94,1.19),(27.69,-20.67,1.68,2.57),
        (28.16,-11.53,1.42,3.58),(28.31,.67,1.35,3.12),(22.01,1.08,3.44,1.12),
        (11.43,-3.57,1.86,2.83),(8.39,7.11,1.51,2.91),(18.81,21.73,4.74,1.57),
        (26.92,21.62,2.29,1.72),(10.47,21.61,2.94,1.41)]):
        scrub(m,x,y,F+(.029 if level!=2 and x>6 and y<-17.4 else 0),w,d,.61+.18*sin(i),i+23)


def reclaimed(m):
    # Drift across broken paving between the impact lips. Leave the centres
    # dark, with the surviving circular tank bases and brick stacks legible.
    for i,(x,y,w,d) in enumerate([
        (-27.81,-16.37,1.41,3.74),(-19.76,-14.47,1.56,4.13),(-14.17,-10.83,3.24,1.37),
        (-20.46,-4.19,4.3,2.28),(-13.54,-1.61,3.91,2.74),(-22.67,5.49,1.56,3.13),
        (-28.11,11.56,1.4,3.68),(-18.86,13.84,2.84,2.91),(-11.6,15.34,2.19,2.48),
        (-17.81,6.99,3.26,2.37),(9.59,-11.88,2.17,1.18),(12.94,-6.73,1.44,4.73),
        (21.77,-5.94,2.08,4.44),(16.24,-.63,4.82,2.23),(25.33,4.39,3.61,3.21),
        (11.61,11.57,2.51,2.73),(17.3,9.06,2.61,3.12),(20.17,16.18,2.13,2.76),
        (27.43,11.84,1.97,3.6),(14.7,18.01,2.11,2.54),(19.96,-14.71,4.68,1.94)]):
        scrub(m,x,y,.69 if i==20 else F,w,d,.77+.23*sin(i*2.33),i+42)


def drifts(m,level):
    # Grass colonises displaced seams in long, broken fans. At the entrance
    # and on the main road only the short shoots between cracks survive.
    paths=[
        (-28.03,-22.45,12,.84),(-17.62,-22.37,6.1,.06),(7.72,-22.51,8.51,1.18),
        (18.06,-21.39,9.19,-.61),(-28.11,2.42,7.06,-1.88),
        (-26.13,22.26,12.72,-1.13),(11.71,22.07,14.7,-.31),
        (26.62,-12.36,1.43,7.08),(11.35,-8.66,.38,8.45)]
    if level==2:
        paths+= [(-10.12,-18.27,-1.14,11.21),(-27.1,-8.15,12.8,1.71),(-19.73,-6.48,5.68,10.23),
                 (-26.46,9.46,9.31,8.75),(-13.71,2.87,3.28,11.37),(10.86,-9.22,13.7,-.97),
                 (16.11,-1.35,8.24,5.21),(12.71,4.38,7.4,9.75),(28.06,4.82,-.21,13.94),
                 (11.86,17.09,12.51,-1.86),(-9.76,21.76,11.16,-3.58),(-6.46,-7.25,12.52,4.06),
                 (-5.92,7.41,8.91,2.45),(-4.16,-16.61,9.77,3.76),(4.22,18.17,8.31,4.1)]
    elif level==1:
        paths+=[(-11.28,-11.41,.98,9.76),(-24.61,9.33,6.11,4.78),(12.33,1.84,6.72,2.55)]
    rng=Random(419)
    for j,(x,y,dx,dy) in enumerate(paths):
        count=9 if m.near else 6 if not m.far else 3
        for i in range(count):
            t=i/count
            u=x+t*dx+.46*sin(j+7*t)
            v=y+t*dy+.48*cos(11*t+j)
            z=F+(.037 if level!=2 and u>6 and v<-17 else 0)
            size=rng.uniform(.57,1.36)
            h=(.24 if abs(u)<5.84 else .81)*size
            for k in range(9 if m.near else 5 if not m.far else 3):
                a=k*2.4+1.18*i
                r=rng.uniform(.14,.67)*size
                w=rng.uniform(.27,.63)*size
                spray(m,(u+r*cos(a),v+r*sin(a),z+.015),(.26*cos(a),.26*sin(a),rng.uniform(.56,1.17)*h),
                      (-w*sin(a),w*cos(a),.02),4+k%4,('F9FBBA','EFE28D','E2ED93')[k%3])


def crowns(m,heavy):
    for i,(x,y,z,r) in enumerate([(-18,2,11 if heavy else 26,2.23),(-24,11,7 if heavy else 20,1.67),
                                  (-24,-2,10 if heavy else 15,1.35),(-15,16,8 if heavy else 17,1.48)]):
        path=[]
        for k in range(9):
            a=-.62-.31*sin(k+i)-k*.064
            path.append((x+(r+.27)*cos(a),y+(r+.25)*sin(a),z+.34-z*k/9))
        vine(m,1.14,46+i,*path)
        for h in range(z-2,3,-6):
            thicket(m,x-.69*r,y-.71*r,h+.23,1.34,.91,73+h)
            trail(m,[(x-.69*r,y-.77*r-.62,h+.29),(x-.79*r,y-.81*r-.52,h-1.04),
                     (x-.61*r,y-.81*r-.43,h-2.47)],.71,92+h)
    for x in (-26.89,-21.43,-11.33):
        fringe(m,x,-6.53,6.96 if heavy else 10.18,3.38,.85,int(-x))


def vegetation(level):
    parts=[('Drifts',lambda m:drifts(m,level)),('Understory',lambda m:understory(m,level)),('Meadow',lambda m:meadow_edges(m,level)),
           ('Pioneers',lambda m:pioneers(m,level)),('Roadside',lambda m:road(m,level)),
           ('Verges',lambda m:verges(m,level))]
    if level==2:
        return parts+[('Vines',footings),('Ledges',ruins),('Paving',reclaimed)]
    return parts+[(name,lambda m,fn=fn:fn(m,level==1)) for name,fn in
                  [('Vines',tanks),('Ledges',crossing),('Risers',columns),('Crowns',crowns),
                   ('FanHall',fan_hall),('Dock',dock),('RoofBeds',roof_beds)]]
