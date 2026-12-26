"""TL6 computing galleries, freight lift and rooftop plant. Metres in Z-up."""
from fabrication import *
from electronics_hall import glass
import electronics_hall as ea

palette.update(servo='FA7014',bodygold='FF991F',safetylight='FFB520',screen='235EAB',live='91F1FF',
               ventblack='101926',frameblue='30455C',leafpaint='899444',lab='EBE9DB',wallpanel='DADBD8',
               membrane='797B81',service='FDB238',rubberbelt='264D55',grille='19232B')
metals.update(('servo','leafpaint','frameblue','wallpanel','bodygold','lab','service'))
P=5.56
TOP=.11+P*5
LEFT=-12.4
BACK=21.25
PORTS=(-6.3925,13.6325)
def light(x,y,z,w,d):
    light=bpy.data.lights.new('Shop strip','AREA')
    light.shape='RECTANGLE';light.size=w;light.size_y=d
    light.energy=820;light.color=(1,.80,.58)
    o=bpy.data.objects.new('Shop strip',light)
    bpy.context.scene.collection.objects.link(o)
    o.location=(x,y,z)

def gallery(m,side,panes):
    # Local u follows the glazing, v is depth into the gallery.
    lo,hi,n,depth=(-26.45,BACK,12,7.24) if side else (-12.4,19.64,8,8.42)
    step=(hi-lo)/n
    def pt(u,v,z):return (LEFT-v,u,z) if side else (u,BACK+v,z)
    def b(u,v,z,w,d,h,k,cut=0):
        m.box(*pt(u,v,z),d if side else w,w if side else d,h,k,cut)
    def pane(u,v,z,w,d,h):
        glass(m,*pt(u,v,z),d if side else w,w if side else d,h)
    for f in range(5):
        z=.11+f*P
        label=('West' if side else 'North')+' level '+str(f+1)
        m.group(label+' frame')
        b((lo+hi)/2,depth/2,z,hi-lo,depth,.245,'casing')
        b((lo+hi)/2,.01,z,hi-lo,.36,.29,'frameblue')
        b((lo+hi)/2,-.188,z+.063,hi-lo,.083,.051,'steel')
        b((lo+hi)/2,depth/2,z+P-.13,hi-lo,depth,.13,'lab')
        b((lo+hi)/2,depth-.23,z+.245,hi-lo,.23,P-.375,'casing')
        for i in range(n+1):
            u=lo+i*step
            b(u,.04,z+.29,.14,.35,P-.29,'sill')
            b(u,-.14,z+.29,.067,.042,P-.29,'frameblue')
            b(u,depth-.42,z+.25,.16,.18,P-.38,'steel')
        for i in range(n):
            u=lo+(i+.5)*step
            m.group(label+' frame')
            b(u,0,z+P-.19,step-.14,.23,.19,'ink')
            b(u,-.03,z+.29,step-.14,.2,.095,'graphite')
            b(u,0,z+P-.88,step-.14,.13,.068,'steel')
            b(u,1,z+P-.32,step-.08,.22,.161,'steel')
            b(u,1,z+P-.37,step-.28,.19,.055,'lamp')
            if i%2==0:light(*pt(u+step*.5,1.2,z+P-.47),.62 if side else 6.9,6.9 if side else .62)
            if not side and f==0 and i in (1,6):
                x=PORTS[int(i==6)]
                # Recessed insulated jambs and clear overhead roller shutter.
                b(u,.21,z+.38,step-.14,.48,1.01,'graphite')
                for a,h in [(u-step/2+.07,x-1.535),(x+1.535,u+step/2-.07)]:
                    b((a+h)*.5,.155,z+.38,h-a,.45,4.16,'steel')
                for s in SIDES:b(x+s*1.511,-.103,1.41,.084,.165,3.216,'safetylight')
                b(x,0,4.587,3.12,.24,.128,'lamp')
                b(u,.08,4.71,step-.14,.42,.78,'frameblue')
                continue
            if side and f==0 and i==10:
                b(u,.15,.404,step-.14,.14,5,'wallpanel')
                b(u,0,.405,1.9,.26,3.1,'ink')
                b(u,-.143,.41,1.71,.083,2.98,'steel')
                b(u,-.2,1.58,1.27,.04,1.44,'glass')
                b(u,-.22,1.4,1.43,.06,.083,'inox')
                b(u,-.17,3.67,1.25,.2,.14,'lamp')
                b(u,-.51,.11,2.44,.94,.18,'paving')
                continue
            pane(u,.088,z+.385,step-.14,.018,P-.575)
            panes[side].append(pt(u,-.42,z+1.85))
            base=z+.245
            if f in (2,4) or (f==0 and i%3==0):
                m.group(label+' server cabinets')
                b(u,2.1,base,step-.44,1.79,.168,'steel')
                b(u,2.11,base+3.81,step,.49,.116,'yellow')
                for s in SIDES:b(u+s*1.18,2.11,base+3.91,.041,.04,1.181,'gun')
                for j in (-1,0,1):
                    c=u+j*1.105
                    b(c,2.10,base+.164,1.023,1.584,3.11,'ink',.046)
                    b(c,1.273,base+.287,.918,.112,2.88,'ventblack')
                    for s in SIDES:
                        b(c+s*.471,1.19,base+.239,.043,.055,2.947,'galv')
                        b(c+s*.208,2.11,base+3.25,.093,.083,.58,'frameblue' if s==1 else 'brass')
                    for k in range(9):
                        a=base+.4+k*.307
                        b(c,1.205,a,.856,.064,.12,'grille' if k%4 else 'sill')
                        b(c,1.158,a+.104,.841,.021,.022,'steel')
                        b(c-.311,1.158,a+.032,.092,.022,.045,('live','teal','service')[(k+j+i)%3])
                        if k%3==0:b(c+.18,1.158,a+.032,.28,.022,.041,'blue')
                b(u,depth-1.36,base,step-.47,1.42,3.42,'grille',.04)
            else:
                m.group(label+' consoles')
                # Operator is between the desk and the courtyard glazing.
                b(u,2.86,base+1.12,3.54,1.37,.13,'casework',.063)
                for s in SIDES:
                    b(u+s*1.41,3,base,.51,1.,1.13,'sill')
                    for k in range(3):b(u+s*1.41,2.49,base+.105+k*.32,.44,.06,.265,'steel')
                for j in (-1,0,1):
                    c=u+j*1.075
                    b(c,3.14,base+1.25,.106,.17,.584,'steel')
                    b(c,3.01,base+1.49,1.05,.119,.824,'ink',.033)
                    b(c,2.944,base+1.554,.937,.022,.692,'screen')
                    for t in range(4):
                        b(c-.338+.171*t,2.928,base+1.65,.092,.013,.09+.096*((t+j+i)%5),'live')
                b(u,2.466,base+1.25,1.093,.43,.067,'graphite')
                b(u,1.496,base+.586,.85,.794,.157,'ink',.089)
                b(u,1.153,base+.68,.83,.142,.949,'frameblue',.064)
                b(u,1.496,base,.184,.184,.59,'gun')
                b(u,1.496,base,.836,.63,.096,'steel',.08)
                if i%3!=0:
                    b(u,depth-.68,base+1.57,3.57,.227,2.27,'ink')
                    b(u,depth-.81,base+1.68,3.33,.056,2.037,'screen')
                    for t in range(8):
                        b(u-1.36+t*.38,depth-.847,base+1.91,.196,.018,.19+((i+t)%6)*.224,'live')
                else:
                    for k in range(4):
                        b(u,depth-1.37,base+.36+k*.901,3.3,1.02,.107,'steel')
                        for s in SIDES:b(u+s*.71,depth-1.37,base+.47+k*.901,1.21,.73,.48,'binblue' if k%2 else 'accent')
                    for s in SIDES:b(u+s*1.56,depth-1.37,base,.092,.87,3.39,'gun')

def lift(m):
    m.group('Lift tower')
    m.box(-17.88,-28.064,.11,3.68,3.32,TOP,'casing')
    for j in range(5):
        h=.11+j*P
        m.box(-17.92,-29.759,h,3.42,.124,P-.056,'wallpanel')
        m.box(-17.82,-29.842,h+.36,1.34,.054,2.14,'graphite')
        for k in range(10):m.box(-17.82,-29.894,h+.48+.186*k,1.31,.095,.056,'steel')
        m.box(-14.23,-27.95,h,3.74,3.55,.201,'frameblue')
        m.box(-14.23,-26.38,h+.2,3.6,.214,3.43,'steel')
        m.box(-14.23,-26.5,h+.36,2.4,.092,2.865,'gun')
        for s in SIDES:
            m.box(-14.23+.58*s,-26.56,h+.427,1.13,.055,2.733,'galv')
            for y in (-26.49,-29.72):m.box(-14.23+s*1.738,y,h,.19,.22,P,'frameblue')
        for x in (-14.887,-13.573):m.box(x,-29.756,h+.186,.059,.102,P-.16,'steel')
        glass(m,-14.23,-29.702,h+.195,3.32,.016,P-.195)
        glass(m,-12.56,-28.1,h+.195,.016,3.05,P-.195)
        m.box(-14.23,-29.8,h+P-.476,1.61,.131,.092,'lamp')
    m.box(-14.23,-29.772,.11,2.8,.185,3.51,'ink')
    m.box(-14.23,-29.88,.11,2.32,.086,3.285,'steel')
    m.box(-14.23,-29.93,.12,.027,.023,3.27,'gun')
    m.box(-14.23,-29.945,3.617,1.807,.057,.123,'lamp')
    for x in (-16.45,-16.75,-19.28):
        m.cyl(x,-29.882,.11,.071,TOP,'inox')
        for j in range(10):m.cyl(x,-29.882,.31+j*P/2,.105,.119,'gun')
    m.group('Elevator car')
    m.box(-14.23,-28.14,0,3.111,2.896,3.62,'steel',.1)
    m.box(-14.23,-29.604,.22,2.901,.052,3.148,'glass')
    m.box(-14.23,-29.637,3.273,2.847,.035,.077,'lamp')

def shell(m):
    m.group('Envelope')
    m.box(-16.14,25.47,.11,7.38,8.41,TOP-.11,'steel')
    for x,y,w,d in [(-19.726,.01,.199,59.46),(-.01,29.726,39.529,.199),(19.712,25.475,.212,8.56)]:
        m.box(x,y,.11,w,d,TOP-.11,'gun')
        wide=w>d
        count=16 if wide else (24 if d>10 else 4)
        gap=max(w,d)/count
        for i in range(count):
            u=(i-(count-1)/2)*gap
            for j in range(10):
                m.box(x+(u if wide else 0),y+(0 if wide else u),.11+j*P/2,gap-.043 if wide else .288,.288 if wide else gap-.043,P/2-.056,'wallpanel' if i%5 else 'casing')
    for x in [-19.825,19.825]:
        for y in (23,29.31):
            m.cyl(x,y,.13,.109,TOP+.16,'gun')
            for j in range(10):m.cyl(x,y,.45+j*P*.5,.139,.079,'steel')
    m.group('Warm membrane roof')
    for x,y,w,d,n in [(0,25.433,39.65,8.666,16),(-16.085,-4.36,7.48,50.92,3)]:
        m.box(x,y,TOP,w,d,.178,'ink')
        for j in range(n):
            u=x+w*((j+.5)/n-.5)
            m.box(u,y,TOP+.178,w/n-.016,d,.032,m.vary('membrane'))
            m.box(u-w/(2*n)+.038,y,TOP+.207,.063,d,.026,'sill')
    m.group('Parapet and drainage')
    a=[(-19.68,-29.66),(-12.49,-29.66),(-12.49,21.25),(19.68,21.25),(19.68,29.59),(-19.68,29.59),(-19.68,-29.66)]
    for (x,y),(u,v) in zip(a,a[1:]):
        def p(i,h):return x+(u-x)*i,y+(v-y)*i,TOP+h
        m.beam(p(0,.331),p(1,.331),.281,.46,'frameblue')
        m.beam(p(0,.565),p(1,.565),.324,.071,'galv')
        for h in (1.117,1.705):m.rod(p(0,h),p(1,h),.042,'gantry',8)
        for j in range(n:=ceil(hypot(u-x,v-y)/2.04)):
            m.rod(p(j/n,.58),p(j/n,1.721),.045,'gantry',8)
    for x,y in [(-19.18,-22),(-19.18,23),(19.18,23),(19.18,29.31),(-19.18,29.31)]:
        m.box(x,y,TOP+.198,.566,.65,.055,'ink')
        for j in range(6):m.box(x-.232+j*.093,y,TOP+.25,.033,.58,.023,'steel')
    # Rotate the proven twin fan assembly across the side wing.
    old=ea.TOP
    ea.TOP=TOP
    for i,(x,y,rot) in enumerate([(-10,25.44,0),(9,25.44,0),(-16.1,-18,pi/2),(-16.1,6,pi/2)]):
        ea.air_handling(m,0)
        part=m.parts.pop('Air handlers')
        M=Matrix.Rotation(rot,3,'Z')
        part.vertices=[M@(Vector(v)-Vector((0,22.449,0)))+Vector((x,y,0)) for v in part.vertices]
        m.parts['Twin fan bank '+str(i+1)]=part
    ea.TOP=old
    m.group('Chilled water manifold')
    for i,k in enumerate(['steel','inox','gun']):
        x=-16.89+i*.77
        z=TOP+.21
        for y in (-11.58,-.56,12.62,18.42):m.box(x,y,z,.52,.51,.28,'gun')
        for y,b in [(-12,-.1),(12,19.21)]:
            m.roundpipe([(x,y,z+.19),(x,y,z+.83),(x,b,z+.83),(x,b,z+.22)],.137,k,.46)
            for y1 in (y+.7,b-.7):m.rod((x,y1,z+.83),(x,y1+.124,z+.83),.193,'steel')
        m.roundpipe([(-5,25+i*.67,z+.19),(-5,25+i*.67,z+.85),(4,25+i*.67,z+.85),(4,25+i*.67,z+.19)],.165,k,.45)
    for y in (-8,16):
        m.box(-16.12,y,TOP+.21,3.354,.241,.692,'gun')
    for x in (-2,1):m.box(x,25.5,TOP+.21,.2,3,.74,'gun')

def build(m):
    panes=[[],[]]
    gallery(m,False,panes)
    gallery(m,True,panes)
    lift(m)
    shell(m)
    return panes

def details(m):
    # Supply, return and vent risers recessed into the rear panel band.
    m.group('Facade services')
    for x in (-16.51,-6.42,6.7,16.41):
        for f in range(5):
            z=.11+f*P
            m.box(x,29.895,z+1.968,2.272,.072,1.653,'grille')
            for i in range(9):m.box(x,29.946,z+2.061+i*.175,2.18,.085,.062,'steel')
        for i,k in enumerate(('graphite','inox')):
            u=x+1.38+.24*i
            m.cyl(u,29.885,.11,.088,TOP,k,12)
            for j in range(10):m.cyl(u,29.887,.322+j*P/2,.111,.102,'sill',12)
    for x in (-1.08,11):
        m.box(x,29.9,.14,2.423,.096,3.22,'ink')
        for s in SIDES:
            m.box(x+s*.569,29.959,.144,1.09,.046,3.123,'steel')
            m.box(x+s*.569,29.982,1.276,.91,.025,.089,'gantry')
    for y in (-19,-6,7,17.48):
        for j,k in enumerate(('gun','galv','steel')):
            m.cyl(-19.888,y+j*.384,.13,.086,TOP,k,14)
            for f in range(10):m.cyl(-19.889,y+j*.384,.51+f*P/2,.107,.128,'sill',12)
    m.group('Lift rails')
    for x in (-15.845,-12.609):
        for z in [0,.41]:
            m.box(x,-28.3+z,.11,.094,.115,TOP,'gun')
    for y in (-29.39,-29.63):
        for x in (-15.61,-12.84):
            m.cyl(x,y,.11,.033,TOP,'graphite',10)
    m.group('Fixture canopy')
    for x in PORTS:
        for j in range(4):m.box(x,21.078,4.809+j*.12,3.473,.088,.054,'silver')
        for s in SIDES:
            m.box(x+s*1.766,21.047,1.533,.121,.207,2.322,'gun')
            m.box(x+s*1.766,20.902,3.429,.078,.159,.336,'teal')
