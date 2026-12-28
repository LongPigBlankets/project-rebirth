"""TL4 Polymer Works, B2. +X is the core edge. All dimensions in metres."""
from oil_services import *
from polymer_finish import union
from metals_glazed import window

palette.update(resin='8D2825', lip='712125', panelWhite='E4DBCA', motorblue='225783',
               railred='A94636',peacock='973F38',duck='AD5046',mill='753334',
               basin='4CA9B3',foam='DCF7F3',waterline='338F93',splash='96DAD8')
metals.update(('resin','lip','panelWhite','motorblue'))
LANES=(3.1,10.55)
DRYERS=(-4.55,5.65)
# Move the whole tower towards the south edge, keeping the extruder throats fixed.
TOWER_OFFSET=-2.0
LOCAL_BINS=(-19.45,-14.15)
BINS=tuple(y+TOWER_OFFSET for y in LOCAL_BINS)
INLET_Y=-14.15
AXIS=3.34

def trunk(m,path,r=.19,k='stainless'):
    m.roundpipe(path,r,k,2.25*r)
    for a,b in zip(path,path[1:]):
        v=Vector(b)-Vector(a)
        if v.length>max(2.6,7*r):
            union(m,(Vector(a)+Vector(b))*.5,v,r,8)

def pillar(m,x,y,top,w=.34,z=.11):
    m.box(x,y,z,w+.52,w+.52,.22,'concrete',.04)
    m.box(x,y,z+.22,w+.38,w+.38,.091,'iron')
    for i in SIDES:
        for j in SIDES:
            m.cyl(x+i*(w/2+.098),y+j*(w/2+.098),z+.311,.039,.067,'galv',6)
    m.box(x,y,z+.31,w,.103,top-z-.31,'steel')
    for i in SIDES:m.box(x+i*w*.5,y,z+.31,.071,w,top-z-.31,'graphite')

def tower(m):
    m.group('Feed tower / portal frames')
    tiers=(6.5,11.5,16.5,21.5,26.5)
    for x in (-17.25,-9.6,-1.95):
        for y in (-22.92,-10.68):pillar(m,x,y,26.5,.46)
    for x in (-17.25,-1.95):pillar(m,x,-16.8,26.5,.38)
    for i,z in enumerate(tiers):
        low=tiers[i-1] if i else .34
        for y in (-22.92,-16.8,-10.68):
            m.box(-9.6,y,z-.54,15.55,.31,.43,'graphite')
            for k in SIDES:m.box(-9.6,y,z-.329+.19*k,15.61,.42,.053,'steel')
        for x in (-17.25,-9.6,-1.95):
            m.box(x,-16.8,z-.54,.38,12.35,.42,'graphite')
            for s in SIDES:
                y=-16.8+6.12*s
                m.beam((x,y,z-2.15),(x,y-1.56*s,z-.31),.194,.19,'gun')
                if x==-17.25:
                    m.beam((x,-16.8,low),(x,y,z-.4),.16,.145,'steel')
        # Split the landings around the cone throats.
        for x in (-16.55,-9.6,-2.65):m.box(x,-16.8,z-.136,1.82,12.65,.136,'gun')
        for y,w in ((-22.37,1.5),(-16.8,.75),(-11.23,1.5)):
            for x in (-13.075,-6.125):m.box(x,y,z-.136,5.13,w,.136,'gun')
        for x in (-17.46,-1.74):
            rail(m,(x,-23,z),(x,-10.53,z))
            m.box(x,-16.8,z,.058,12.6,.12,'yellow')
        rail(m,(-17.46,-10.53,z),(-1.74,-10.53,z))
        rail(m,(-17.46,-23.08,z),(-15.33,-23.08,z))
        rail(m,(-13.63,-23.08,z),(-1.74,-23.08,z))
        for x in (-15.68,-10.52,-8.68,-3.52):
            m.box(x,-16.8,z-.36,.16,12.39,.26,'steel')
        for x in (-13.07,-6.13):
            for y in LOCAL_BINS:
                # Steel collars surrounding each opening, smaller below the feed silos.
                radius=2.12 if i>=2 else 1.31
                # Include the four corners so the collar fills its square deck opening.
                angles=sorted([tau*j/32 for j in range(33)]+
                              [atan2(s*2.27,t*2.58)%tau for s in SIDES for t in SIDES])
                def edge(t):return min(2.58/max(.001,abs(cos(t))),2.27/max(.001,abs(sin(t))))
                for a,b in zip(angles,angles[1:]):
                    m.m.solid([[(x+r*cos(t),y+r*sin(t),h) for r,t in ((radius,a),(edge(a),a),(edge(b),b),(radius,b))]
                               for h in (z-.112,z)],'gun')
    m.group('Feed tower / gravimetric feeders')
    for x in (-13.07,-6.13):
        for y in LOCAL_BINS:
            for z in (6.5,11.5):
                m.cyl(x,y,z-1.62,.34,2.65,'stainless',40,1.57)
                m.cyl(x,y,z+1.03,1.57,1.22,'inox',48)
                collar(m,x,y,z+2.23,1.62,'gun',.15,18)
                m.cyl(x,y,z+2.31,1.57,.43,'stainless',40,.4)
                m.cyl(x,y,z+2.72,.32,1,'gun')
                for s in SIDES:
                    m.box(x+1.48*s,y,z,.21,.72,1.36,'graphite')
                    m.box(x+1.48*s,y,z+.33,.36,.67,.29,'motorblue')
                m.box(x+1.59,y,z+1.41,.2,.72,.58,'panelWhite')
                m.box(x+1.7,y,z+1.56,.035,.55,.25,'navy')
                for j in range(3):m.rod((x+1.7,y-.18+.18*j,z+1.49),(x+1.736,y-.18+.18*j,z+1.49),.045,['red','green','yellow'][j])
            m.cyl(x,y,14.73,.42,3.07,'stainless',48,2.06)
            m.cyl(x,y,17.8,2.06,9.31,'panelWhite',64)
            m.cyl(x,y,27.11,2.06,.51,'jacket',64,.48)
            m.cyl(x,y,27.61,.45,.69,'steel',32)
            for z in (17.87,27.06):collar(m,x,y,z,2.106,'steel',.138,24)
            for z in (18.92,23.54):m.cyl(x,y,z,2.085,.97,'resin',64)
            for z in (18.8,22.72,24.98):m.ring(x,y,z,2.067,.022,'galv',n=56)
            collar(m,x,y,28.09,.55,'steel',.14,12)
            m.cyl(x+.91,y+.63,27.22,.426,.46,'steel',32)
            collar(m,x+.91,y+.63,27.68,.489,'inox',.095,12)
            m.cyl(x+.91,y+.63,27.73,.423,.09,'panelWhite',32)
            for t in SIDES:
                m.box(x+2*t,y,16.46,.32,1,1.54,'gun')
                m.box(x+2*t,y,17.82,.51,1.18,.16,'steel')
            for z in (5,10,14.88):
                m.box(x,y,z-.25,1.14,1.02,.58,'gun',.077)
                drive(m,x+.89,y,z,'motorblue',.67,.26)
    stair(m,tiers)
    for name,part in m.parts.items():
        if name.startswith('Feed tower /'):
            part.vertices=[(x,y+TOWER_OFFSET,z) for x,y,z in part.vertices]

    # Each pair of weigh feeders drops into its own sealed pneumatic receiver.
    for i,y in enumerate(BINS):
        m.group('Dosing / blender '+str(i+1))
        for x in (-13.07,-6.13):
            m.roundpipe([(x,y,4.85),(x,y,3.71),(-9.6,y,3.71)],.247,'inox')
        m.cyl(-9.6,y,2.37,.76,1.56,'brushed',40)
        collar(m,-9.6,y,3.73,.81,'steel',.12)
        for t in SIDES:
            m.box(-9.6,y+t*.56,.11,.74,.19,2.72,'gun')
        m.cyl(-9.6,y,1.44,.28,.94,'stainless',40,.76)
        # Both raised runs turn back towards the fixed extruder inlets.
        x=LANES[i]
        h=7.73+i*.66
        m.roundpipe([(-9.6,y,1.46),(-9.6,y,.82),(-.48,y,.82),(-.48,y,h),
                     (x,y,h),(x,INLET_Y,h),(x,INLET_Y,6.62)],.239,'stainless')
        for z in (1.75,5.76):collar(m,-.48,y,z,.354,'gun',.147,8)
        for u in (-7,-3):
            m.box(u,y,.11,.32,.51,.48,'gun')
        for z in (2.6,5.3):m.box(-1.13,y,z,1.52,.21,.145,'gun')
    m.group('Dosing / overhead bridge')
    for u in (1.18,8.22):
        pillar(m,u,BINS[1],8.17,.23)
        m.box(u,BINS[1],8.058,.24,1.04,.103,'gun')
    m.box(4.95,BINS[1],8.04,11.23,.15,.117,'steel')
    m.box(1.28,BINS[0],7.38,3.66,.28,.122,'gun')
    m.beam((-.48,BINS[0],5.93),(2.97,BINS[0],7.415),.163,.143,'steel')


def stair(m,tiers):
    m.group('Feed tower / switchback flights')
    for x in (-15.38,-3.82):
        for y in (-26.43,-23.44):pillar(m,x,y,tiers[-1],.18)
    for level,top in enumerate(tiers):
        bottom=tiers[level-1] if level else .11
        mid=(top+bottom)*.5
        for i,(lo,hi) in enumerate(((bottom,mid),(mid,top))):
            s=1-2*i
            x0,x1=-9.6-s*4,-9.6+s*4
            y=-25.85 if not i else -24.24
            for t in SIDES:
                m.beam((x0,y+t*.69,lo+.028),(x1,y+t*.69,hi-.08),.12,.195,'graphite')
                rail(m,(x0,y+t*.69,lo+.04),(x1,y+t*.69,hi+.04))
            n=ceil((hi-lo)/.176)
            for j in range(1,n+1):
                x=x0+(x1-x0)*(j-.5)/n
                h=lo+(hi-lo)*j/n
                m.box(x,y,h-.086,8/n+.012,1.43,.086,'galv')
                m.box(x-s*3.78/n,y,h-.06,.044,1.42,.065,'yellow')
            u=x1+s*.9
            m.box(u,-24.95,hi-.18,1.85,3.91,.18,'steel')
            m.box(u,-25.03,hi-.33,1.75,3.36,.18,'gun')
            rail(m,(u+s*.89,-26.82,hi),(u+s*.89,-23.08,hi))
            rail(m,(x1,-26.82,hi),(u+s*.89,-26.82,hi))
            if i==0:rail(m,(x1,-23.1,hi),(u+s*.89,-23.1,hi))


def extruder(m,i,x):
    z=AXIS
    def shaft(a,b,r,k,n=48):
        m.rod((x,a,z),(x,b,z),r,k,n)
    m.group('Line %d / foundation and rails'%(i+1))
    m.box(x,-9.45,.11,4.5,27.12,.48,'concrete',.12)
    for t in SIDES:
        m.box(x+1.33*t,-9.46,.59,.47,26.8,.29,'graphite')
        for y in (-22.24,-20.8,-18.53,-16.8,-15.5,-12.1,-8.8,-5.5,-2.2,.55,3.09):
            m.box(x+1.33*t,y,.88,.7,.63,.11,'gun')
            for a in SIDES:m.cyl(x+1.33*t+a*.226,y,.99,.059,.1,'galv',6)
            m.box(x+1.33*t,y,.99,.29,.35,.82,'steel')
            m.box(x+1.33*t,y,1.807,.42,.52,.14,'gun')
        m.box(x+1.33*t,-9.45,1.91,.41,26.79,.24,'graphite')
    m.group('Line %d / ribbed electric drive'%(i+1))
    m.box(x,-20,.985,3.08,4.68,.39,'motorblue')
    for t in SIDES:m.box(x+t*.87,-20,1.3,.56,4.15,1.24,'motorblue')
    shaft(-22.6,-17.85,1.64,'motorblue',64)
    for j in range(54):
        t=tau*j/54
        m.rot(x+1.7*cos(t),-20.26,z+1.7*sin(t),.19,3.67,.061,'motorblue',(0,-t,0))
    for a in (-22.37,-18.26):shaft(a,a+.17,1.78,'motorblue')
    shaft(-22.74,-22.51,1.37,'gun')
    for r in (.31,.52,.73,.94,1.15,1.35):m.ring(x,-22.74,z,r,.027,'steel','Y',32)
    for j in range(12):
        a=tau*j/12
        m.rod((x,-22.74,z),(x+1.366*cos(a),-22.74,z+1.366*sin(a)),.031,'motorblue')
    m.box(x,-20.62,z+1.62,1,1.14,.51,'motorblue',.112)
    shaft(-17.92,-17.47,.76,'gun')
    m.group('Line %d / shaft coupling'%(i+1),(x,-17.68,z))
    for j in range(9):
        a=tau*j/9
        m.rod((x+.76*cos(a),-17.9,z+.76*sin(a)),(x+.76*cos(a),-17.43,z+.76*sin(a)),.079,'brass',8)
    m.group('Line %d / gearbox and inlet'%(i+1))
    m.box(x,-16.47,1.67,3.2,2.09,3.42,'panelWhite',.32)
    for t in SIDES:
        m.box(x+1.602*t,-16.45,2.43,.132,1.38,1.61,'brushed',.053)
        for j in range(7):m.box(x+1.68*t,-16.45,2.67+.171*j,.047,1.07,.069,'graphite')
    shaft(-15.61,-12.98,1.13,'brushed')
    m.cyl(x,INLET_Y,4.21,.451,.78,'steel')
    m.cyl(x,INLET_Y,4.98,.442,1.45,'stainless',48,1.34)
    collar(m,x,INLET_Y,6.43,1.37,'steel',.135,18)
    m.cyl(x,INLET_Y,6.5,1.35,.21,'brushed',48,.37)
    collar(m,x,INLET_Y,6.7,.389,'steel')
    m.group('Line %d / heated twin screw barrel'%(i+1))
    shaft(-13.16,1.16,1.144,'iron')
    for j in range(8):
        y=-13.03+1.75*j
        shaft(y,y+1.74,1.21,'resin',64)
        for v in (y+.045,y+1.684):
            shaft(v-.053,v+.053,1.28,'stainless')
            for k in range(14):
                t=k*tau/14
                m.rod((x+1.24*cos(t),v-.062,z+1.24*sin(t)),(x+1.24*cos(t),v+.073,z+1.24*sin(t)),.035,'gun',6)
        m.box(x+1.226,y+.862,z-.37,.46,.82,.69,'panelWhite',.057)
        for h in (-.24,.19):
            for t in SIDES:
                m.rod((x+1.42,y+.862+t*.319,z+h),(x+1.501,y+.862+t*.319,z+h),.027,'gun',6)
        for t in SIDES:
            v=y+.86+t*.17
            m.roundpipe([(x+1.28,v,z-.28),(x+1.28,v,2.38),(x+1.77,v,2.38),(x+1.77,v,1.45)],.046,'rubber')
        m.rod((x,y+.7,z+1.16),(x,y+.7,z+1.49),.089,'steel')
        m.roundpipe([(x,y+.7,z+1.48),(x,y+.7,z+1.614),(x-.81,y+.7,z+1.614)],.049,'gun')
        m.roundpipe([(x-.45,y+.72,z+1.03),(x-.45,y+.72,z+1.72),(x-.81,y+.72,z+1.72)],.08,'steel')
        if j%2==0:m.box(x,y+.87,1.59,2.59,.58,.69,'gun',.08)
    m.box(x+1.77,-8.34,1.31,.292,17.65,.24,'gun')
    m.roundpipe([(x-.81,.53,4.22),(x-.81,.53,z+1.72),(x-.81,-15.13,z+1.72),(x-.81,-15.13,z+.59)],.147,'inox')
    m.group('Line %d / underwater cutting head'%(i+1))
    shaft(.93,1.31,1.64,'steel')
    shaft(1.31,3.71,1.54,'stainless')
    shaft(3.7,3.89,1.62,'gun')
    shaft(3.89,4.3,1.31,'brushed')
    shaft(4.27,4.66,.84,'motorblue')
    m.box(x,2.44,1,3.12,2.65,1.21,'steel',.18)
    for j in range(24):
        a=tau*j/24
        for t in (1,3.64):
            m.rod((x+1.53*cos(a),t,z+1.53*sin(a)),(x+1.53*cos(a),t+.36,z+1.53*sin(a)),.067,'graphite',6)
    m.cyl(x,2.38,z+1.21,.713,.84,'steel',36)
    collar(m,x,2.38,5.33,.871,'gun',.16,16)
    # One sealed slurry path from each die to a different centrifugal dryer.
    v=DRYERS[i]
    m.group('Line %d / slurry to dryer'%(i+1))
    trunk(m,[(x,2.38,5.3),(x,2.38,8.4),(x,v,8.4),(-6.35,v,8.4)],.539)
    m.rod((-1.93,v,8.4),(-1.34,v,8.4),.743,'graphite',40)
    union(m,(-1.41,v,8.4),(1,0,0),.525,12)
    for u in ([1.06] if i==0 else [1.06,7.29]):
        pillar(m,u,v,7.79,.214)
        m.box(u,v,7.694,.64,1.51,.174,'gun')
        m.ring(u,v,8.4,.57,.043,'steel','X',24)
    if not i:
        # Bracket over the barrel, anchored to the machine skid.
        for t in SIDES:
            u=x+t*1.85
            m.box(u,-1.55,.59,.163,.19,7.16,'gun')
        m.box(x,-1.55,7.63,3.93,.19,.21,'steel')
    m.group('Line %d / cutter cooling'%(i+1))
    # Pumped cooling water connects to the cutter on its free end.
    m.roundpipe([(x,3.56,2.43),(x,6.89,2.43),(x,6.89,1.25),(7.44 if not i else 9.86,6.89,1.25)],.224,'stainless')
    union(m,(x,5.44,2.43),(0,1,0),.224)
    for u in ((x,5.3,7.44) if not i else (x,)):m.box(u,6.89,.11,.32,.4,.93,'gun')


def hall(m):
    m.group('Hall / concrete kicker and columns')
    m.box(-9.7,9.17,.11,16.75,39.3,.48,'concrete',.14)
    for x in (-17.73,-1.65):
        for y in (-10.16,-1.21,9.68,16.49,28.49):
            # Face uprights stand behind the mullions.
            m.box(x+(.36 if x<-10 else -.36),y,.59,.318,.259,17.66,'gun')
    for x in (-17.73,-1.65):
        for z,h in ((.59,.48),(7.48,1.84),(15.59,2.65)):
            m.box(x,3.14,z,.29,26.6,h,'panelWhite' if z!=7.48 else 'graphite')
            for i in range(66):
                m.box(x+math.copysign(.151,x+10),-9.81+i*.398,z,.053,.044,h,'galv' if z==7.48 else 'jacket')
        for y in (-10.06,16.35):m.box(x,y,.59,.38,.39,17.7,'graphite')
        for lo,hi in ((1.07,7.48),(9.32,15.59)):
            if x<-10 and lo==1.07:
                m.box(x,3.145,lo,.26,26.13,hi-lo,'panelWhite')
                for j in range(80):m.box(x-.15,-9.875+j*.329,lo,.049,.046,hi-lo,'jacket')
            else: window(m,x,1 if x>-10 else -1,-9.91,16.2,lo,hi,12,2)
        m.group('Hall / folded ivory cladding')
        m.box(x,22.42,.59,.25,12.14,17.67,'panelWhite')
        for j in range(37):
            m.box(x+math.copysign(.132,x+10),16.49+j*.33,.59,.083,.055,17.67,'jacket')
    for y in (-10.16,28.49):
        m.group('Hall / sheet gables')
        for i in range(48):
            x=-17.57+i*.335
            h=21.62-.43*abs(x+9.69)
            m.box(x,y,.59,.335,.231,h-.59,m.vary('panelWhite'))
            m.box(x-.16,y,.59,.053,.29,h-.59,'jacket')
        for z in (.57,17.76):m.box(-9.69,y,z,16.36,.353,.21,'gun')
        for x in (-17.72,-1.65):m.box(x,y,.59,.37,.43,17.68,'lip')
    for x in (-5.35,-14.33):
        m.box(x,28.67,.58,4.52,.22,5.12,'iron')
        for i in range(18):m.box(x,28.82,.64+i*.27,4.19,.105,.244,'steel')
        m.box(x,29,5.73,5.22,.99,.136,'lip')
        m.box(x,29.2,.115,4.36,1.52,.21,'concrete')
    # Real skylight apertures in both slopes. Projected seam coordinates follow
    # the same pitch as the face sheets, including the flashing.
    slope=.43
    ratio=hypot(1,slope)
    for s in SIDES:
        m.group('Hall / slope '+str(s))
        def sheet(a,b,y,w,t,k,dz=0):
            u=(a+b)/2
            m.rot(-9.69+s*u,y,21.85-slope*u+dz,(b-a)*ratio,w,t,k,(0,s*atan2(slope,1),0))
        for j in range(90):
            y=-10.86+(j+.5)*.445
            aperture=j%18 in (7,8,9,10)
            for a,b in ([(0,2.93),(5.98,8.57)] if aperture else [(0,8.57)]):
                sheet(a,b,y,.445,.17,m.vary('resin'))
                sheet(a,b,y-.203,.052,.14,'lip',.13)
            if j%18==7:
                v=y+.6675
                for a in (2.97,5.94):
                    sheet(a-.093,a+.093,v,2.082,.211,'steel',.122)
                for t in (-.87,0,.87):sheet(2.92,6.01,v+t,.118,.23,'brushed',.123)
                m.group('Skylights / laminated glass')
                sheet(2.99,5.92,v,1.74,.048,'clear',.138)
                m.group('Hall / slope '+str(s))
        for y in (-10.86,29.19):sheet(0,8.62,y,.176,.327,'lip',-.034)
        for y in (-10, -2,6,14,22,28.35):
            sheet(.03,8.23,y,.275,.42,'graphite',-.336)
            m.box(-9.69,y,17.39,16.18,.251,.37,'gun')
            for i in range(4):
                x=-9.69+s*i*1.93
                m.beam((x,y,17.65),(x+s*1.9,y,21.32-.43*(i+1)*1.93),.17,.165,'steel')
        x=-9.69+8.59*s
        m.box(x,9.16,17.78,.46,40.12,.088,'galv')
        for t in SIDES:m.box(x+t*.205,9.16,17.78,.056,40.09,.305,'brushed')
        for y in (-9.96,28.39):
            m.roundpipe([(x,y,17.82),(x,y,16.71),(x-.34*s,y,16.15),(x-.34*s,y,.26)],.126,'galv')
            for z in (2.34,6,11,15):collar(m,x-.34*s,y,z,.162,'gun',.085,6)
            m.cyl(x-.34*s,y,.11,.216,.39,'graphite')
    m.box(-9.69,9.16,21.776,.68,40.3,.17,'lip')
    m.box(-9.69,9.16,21.943,.37,40.26,.043,'resin')
    # Rear wall service cabinets and conduit give depth behind the curtain wall.
    m.group('Hall / dryer switchgear')
    for j in range(10):
        v=-7.74+2.14*j
        m.box(-16.38,v,.59,1.47,1.97,3.48,'gun')
        m.box(-15.62,v,.83,.089,1.83,3.08,'panelWhite')
        m.box(-15.55,v,2.76,.067,1.11,.62,'navy')
        for i in range(6):
            m.box(-15.56,v,1.094+i*.161,.062,1.08,.068,'steel')
            m.rod((-15.52,v-.57+i*.22,2.38),(-15.46,v-.57+i*.22,2.38),.037,'red' if i%2 else 'green',8)
        m.roundpipe([(-16.29,v,4.06),(-16.29,v,5.38),(-17.51,v,5.38)],.098,'steel')
    for u in (-9.6,-3.2):
        for v in (-6,2,10,18,26):
            m.box(u,v,16.9,2.56,.41,.09,'cool')
            for t in SIDES:m.cyl(u+t,v,16.97,.033,.67,'gun')
    for y in (-7.62,2.66,13.13):
        m.box(-1.34,y,16.71,.62,2.25,.28,'gun')
        m.box(-1.19,y,16.64,.37,1.87,.105,'cool')
    for y in (-6,2,10,18,26):
        for x in (-13.5,-5.95):
            m.lamp(x,y,17.02,862,'cool')
            m.box(x,y,17.05,3.27,.29,.124,'cool')
            m.box(x,y,17.18,3.33,.31,.19,'gun')

def dryers(m):
    for i,y in enumerate(DRYERS):
        x=-7.2
        m.group('Dryer %d / centrifuge and screen'%(i+1))
        m.cyl(x,y,3.61,.49,2.91,'stainless',56,2.08)
        m.cyl(x,y,6.52,2.08,6.51,'stainless',56)
        for h in (6.5,9.64,13.02):collar(m,x,y,h,2.15,'gun',.123,24)
        m.cyl(x,y,13.07,2.07,.54,'brushed',48,.75)
        m.cyl(x,y,13.56,.91,2.21,'motorblue',40)
        for j in range(32):
            t=tau*j/32
            m.rot(x+.956*cos(t),y+.956*sin(t),14.58,.18,.062,1.58,'motorblue',(0,0,t))
        for h in (13.72,15.51):collar(m,x,y,h,1.04,'steel',.14)
        for a in (-1,1):
            for b in (-1,1):pillar(m,x+a*1.43,y+b*1.43,11.18,.215,.59)
        for j in range(48):
            a,b=tau*j/48,tau*(j+1)/48
            if 21<=j<=26:continue
            m.m.solid([[(x+r*cos(t),y+r*sin(t),h) for r,t in ((2.09,a),(3.24,a),(3.24,b),(2.09,b))]
                       for h in (10.96,11.14)],'steel')
            for z in (11.68,12.24):m.rod((x+3.18*cos(a),y+3.18*sin(a),z),(x+3.18*cos(b),y+3.18*sin(b),z),.047,'yellow')
            if j%3==0:m.cyl(x+3.18*cos(a),y+3.18*sin(a),11.11,.052,1.15,'yellow')
        m.box(-11.12,y,10.96,3.87,2.4,.18,'steel')
        for t in SIDES:rail(m,(-13,y+t*1.15,11.14),(-9.46,y+t*1.15,11.14))
        # Separate water drains from the common dry pellet transfer.
        trunk(m,[(x,y,3.73),(x,y,2.15),(-11.4,y,2.15)],.29)
        trunk(m,[(x,y,12.45),(-12.45,y,12.45)],.26)
        for z in (5.5,14.8):m.lamp(-3.34,y,z,264,'cool')
    m.group('Dryers / maintenance bridge')
    m.box(-14,4.4,10.94,2.08,21.7,.2,'gun')
    rail(m,(-15,-6.42,11.14),(-15,15.22,11.14))
    for y in (-5,3,11,15):
        pillar(m,-14,y,10.95,.24,.59)
    stairs(m,-14,19.14,11.14,4,-1)
    trunk(m,[(-12.45,DRYERS[0],12.45),(-12.45,12.08,12.45),(-6.1,12.08,12.45),(-6.1,12.08,11.95)],.31)
    trunk(m,[(-11.4,DRYERS[0],2.15),(-11.4,26.33,2.15),(-3.77,26.33,2.15),(-3.77,26.33,3.72),(2.04,26.33,3.72),(2.04,26.33,3.07)],.305)
    for h in (2.15,12.45):
        for y in (-4.55,5.65,11.77):
            m.box(-12 if h>5 else -11.4,y,h-.5,2.362,.18,.2,'gun')
            if h<5:m.box(-11.4,y,.59,.18,.181,1.09,'steel')
            else:m.box(-12.56,y,11.01,.186,.17,1.03,'gun')
    m.group('Bagging / classifier and weigh chute')
    m.cyl(-6.1,12.08,7.12,.29,2.44,'inox',42,1.52)
    m.cyl(-6.1,12.08,9.56,1.52,2.57,'brushed',48)
    for z in (9.56,12.05):collar(m,-6.1,12.08,z,1.59,'gun',.134,16)
    m.cyl(-6.1,12.08,3.88,.269,3.43,'steel')
    for u in (-7.5,-4.7):
        for v in (10.7,13.46):pillar(m,u,v,10.11,.19,.59)
    m.box(-6.1,12.08,5.23,3.07,3.07,.29,'steel')
    m.box(-6.1,12.08,4.6,1.16,1.22,.75,'motorblue')
    m.box(-6.1,15.65,1.37,2.34,11.45,.42,'gun')
    for j in range(45):
        v=10.1+j*.25
        m.rod((-7.17,v,1.79),(-5.03,v,1.79),.115,'galv',16)
        if j%9==0:
            for x in (-7,-5.2):m.box(x,v,.59,.26,.32,.81,'gun')
    for j in range(4):
        v=12.08+j*2.45
        m.box(-6.1,v,1.905,1.56,1.61,1.61,'linen',.22,.93)
        m.cyl(-6.1,v,3.51,.621,.258,'linen',24,.211)
        m.cyl(-6.1,v,3.76,.194,.148,'linen',24)
        for t in SIDES:
            for s in SIDES:
                u=-6.1+t*.57
                m.roundpipe([(u-.11,v+s*.6,3.42),(u-.11,v+s*.6,3.89),(u+.11,v+s*.6,3.89),(u+.11,v+s*.6,3.42)],.046,'linen')
