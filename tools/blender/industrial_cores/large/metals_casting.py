"""Two dry ingot casting beds. Local +X on either workshop faces the core."""
from equipment import *
import math
from metals_launder import courses, FALL

HEIGHT = 6.27
AXIS = -30.
LANES=(6.6,12.38)
POUR=-3.5
# The original ES iron feed stays at 1.52 m. A second channel on the
# reinforced manifold roof falls in the opposite direction.
def marker(label,point):
    obj=bpy.data.objects.new(label,None)
    bpy.context.scene.collection.objects.link(obj)
    obj.location=point
    obj.empty_display_size=.17

def saddle(m,x,y,z,base):
    for s in SIDES:
        m.box(x,y+s*.78,base,.29,.26,z-base-.59,'iron')
        m.box(x,y+s*.78,base,.38,.39,.078,'steel')
        m.box(x,y+s*.603,z-.57,.22,.104,.76,'gun')
        m.box(x,y+s*.603,z+.114,.27,.158,.098,'ochre')
    m.box(x,y,z-.59,.29,1.85,.145,'steel')

def caster(m,x,tag,k):
    y=POUR
    marker('Station_mould_'+tag,(x,y,2.))
    m.group('Dry casting bed '+tag)
    m.box(x,y+.19,.16,3.53,13.35,.29,'concrete',.055)
    for q in SIDES:
        # Dry splash partitions between adjacent mould lines.
        u=x+q*1.71
        m.box(u,y+.19,.45,.124,13.32,2.13,'brick')
        m.box(u,y+.19,2.58,.155,13.32,.087,'steel')
        for j in range(8):
            m.box(u,y-6.36+j*1.87,.45,.18,.098,2.21,'iron')
        m.box(x+q*.794,y-6.36,.45,1.58,.14,1.977,'brick')
        m.box(x+q*.794,y-6.36,2.412,1.58,.16,.109,'ochre')
        u=x+q*.94
        m.box(u,y+.18,.85,.157,12.72,.336,k)
        for j in range(7):
            m.box(u,y-5.74+j*1.98,.45,.199,.23,.41,'gun')
    for i in range(31):
        v=y+(i-15)*.402
        m.rod((x-1.084,v,1.177),(x+1.084,v,1.177),.155,'steel',16)
        for q in SIDES:
            m.box(x+q*.946,v,1.11,.198,.258,.226,'gun')
            m.rod((x+q*1.071,v,1.177),(x+q*1.138,v,1.177),.091,'brass',10)
    # Reusable open moulds. Hot faces cool progressively toward the north.
    for i in range(-4,5):
        v=y+i*1.424
        m.box(x,v,1.332,1.738,1.251,.22,'iron',.066)
        for q in SIDES:
            m.box(x+.798*q,v,1.55,.14,1.246,.499,'graphite')
            m.box(x,v+.554*q,1.55,1.46,.143,.499,'graphite')
            m.box(x+.882*q,v,1.608,.074,.759,.198,'steel')
        if i>=0:
            m.group(('Pour '+tag) if i==0 else ('Dry casting bed '+tag))
            m.box(x,v,1.55,1.421,.954,.424,['molten','ember','oxide','iron','steel'][i],.064,.935)
            m.group('Dry casting bed '+tag)
    # Tundish and stopper above the indexed mould at the pour point.
    # Set the tundish below the header and above the rollers.
    def box(x,y,z,*args):m.box(x,y,z-.994,*args)
    def cyl(x,y,z,*args):m.cyl(x,y,z-.994,*args)
    m.group('Tundish '+tag)
    for q in SIDES:
        v=y+q*1.65
        for t in SIDES:
            u=x+t*1.296
            m.box(u,v,.45,.283,.32,2.40,k)
            m.box(u,v,.45,.448,.427,.129,'steel')
            m.beam((u,v,1.84),(u-t*.823,v,2.7),.15,.148,'gun')
        box(x,v,3.68,3.14,.25,.234,'gun')
        u=x+q*.953
        box(u,y,3.89,.239,3.688,.191,'iron')
        box(u,y,4.06,.275,3.77,.052,'ochre')
        box(x,y+q*1.4,4.22,2.37,.25,.934,'gun')
        for i in range(7):
            box(x+(i-3)*.351,y+q*1.537,4.28,.085,.05,.882,'steel')
        box(x+q*1.096,y,4.22,.242,2.59,.934,k)
        box(x+q*.922,y,4.22,.144,2.57,.951,'clay')
        box(x,y+q*1.199,4.22,1.741,.151,.951,'clay')
    box(x,y,4.1,2.42,3.03,.167,'iron')
    cyl(x,y,3.59,.335,.552,'clay')
    box(x,y,3.43,1.662,.62,.192,'gun')
    m.rod((x-.778,y,2.525),(x-1.286,y,2.525),.155,k)
    cyl(x,y,3.26,.229,.221,'graphite')
    m.group('Pour '+tag)
    box(x,y,4.27,1.711,2.277,.437,'molten')
    m.cyl(x,y,1.957,.117,.367,'molten',20)

def inbound(m):
    # Elevated catch tray and trussed span over the copper banks. Jog south
    # through the clear space in the west crane runway's diagonal bracing.
    for s,tag in [(-1,'WS'),(1,'ES')]:
        marker('Station_cast_'+tag,(20*s,AXIS,HEIGHT))
        m.group('Ladle run '+tag)
        path=[(-20,-30),(-16.51,-30),(-15.41,-31.1),(-12.64,-31.1),(-11.54,-30),(11.8,-30),(12.73,-30.93),(14.62,-30.93),(15.32,-30.23)] if s<0 else [(20,-30),(15.32,-30)]
        levels=[HEIGHT]
        for a,b in zip(path,path[1:]):
            levels.append(levels[-1]-.013*math.dist(a,b))
        courses(m,path,levels)
        m.cyl(*path[-1],5.21,.17,levels[-1]-5.21,'molten')
        for u in (16.63,19.51):
            saddle(m,u*s,-30,HEIGHT-.013*(20-u),5.226)
            m.box(u*s,-30,5.121,.25,5.6,.105,'gun')
    m.group('Trussed spill deck')
    # The west-to-east run is backed by a continuous steel catch pan,
    # including under both mitres. Truss feet straddle the cell banks.
    for s in SIDES:
        for x in [-15.1,15.12]:
            u=x if x<0 else 14.92
            v=-30+(1.41*s-.5)
            if u>0:v=-30+1.31*s
            m.box(u,v,.16,.614,.56,.34,'concrete')
            m.box(u,v,.5,.329,.28,4.15,'graphite')
            m.box(u,v,4.46,.43,.36,.227,'steel')
    for x in [-15.1,15.05]:
        m.box(x,-30.45,4.67,.42,4.02,.26,'gun')
    for s in SIDES:
        v=-30.53+s*1.23
        for h in [4.91,6.67]:
            m.box(-.56,v,h,28.92,.149,.198,'gun')
        for i in range(20):
            u=-15.02+i*1.443
            m.beam((u,v,5.02),(u+1.443,v,6.68),.102,.109,'ochre')
            m.box(u,v,5,.088,.102,1.714,'steel')
    for i in range(17):
        u=-15.58+1.797*i
        m.box(u,-30.49,5.064,.162,2.68,.17,'iron')
        m.box(u,-30.49,5.22,1.819,2.541,.053,'steel')
        # Wrap insulation around the straight span.
        if -11<u<12:
            z=HEIGHT-(20+u+.91)*.013
            m.box(u,-30,5.25,.177,1.24,z-5.69,'gun')
            for s in SIDES:
                m.box(u,-30+s*.549,z-.42,.132,.087,.599,'steel')
            m.rot(u,-30,z+.254,1.765,1.14,.121,'galv',(0,.013,0))
            m.box(u,-30,z+.31,.117,1.25,.075,'gun')
    # A gated drop to the lower ES outlet still carries direct iron.
    m.group('Molten channel / station')
    courses(m,[(15.335,-30),(20,-30)],[1.702,1.52])
    for x in [15.87,17.1,19.32]:
        m.box(x,-30,.45,.23,1.12,1.52+(20-x)*FALL-.895,'gun')
    m.group('Iron bypass')
    m.cyl(15.55,-30,1.678,.155,3.41,'molten')
    m.group('Split box')
    m.box(15.5,-30,4.95,1.32,1.54,.19,'iron')
    for s in SIDES:
        m.box(15.48+s*.617,-30,5.08,.148,1.54,.615,'clay')
    m.box(15.5,-30.7,5.08,1.18,.12,.617,'clay')
    # Branches run down into the protected mould chambers. No liquid
    # crosses a cooling bath. Only the solid strand leaves a chamber.
    m.group('Casting header')
    courses(m,[(15.48,-30),(15.48,-10.42),(14.62,-9.56),(6.6,-9.56)],
            [5.42,5.15,5.14,5.034])
    for v in [-26,-21.6,-17.2,-12.8]:
        h=5.42-(v+30)*.27/19.58
        m.box(15.48,v,.11,.69,.69,.32,'concrete')
        m.box(15.48,v,.43,.277,.26,h-1.015,'gun')
        m.box(15.48,v,h-.595,1.28,.32,.15,'steel')
    for i,x in enumerate(LANES):
        tag=('WS','ES')[i]
        m.group('Pour '+tag)
        courses(m,[(x,-9.56),(x,POUR)],[4.737,4.66],.247)
        m.cyl(x,-9.56,4.63,.137,.437,'molten')
        m.cyl(x,POUR,3.62,.157,1.06,'molten')
        m.group('Slide gate '+tag)
        for v in (-9.56,-6.9):
            top=4.506 if v<-8 else 4.25
            for s in SIDES:
                m.box(x+s*1.29,v,.43,.194,.29,top-.43,'gun')
            m.box(x,v,top-.18,2.94,.34,.18,'steel')
        m.rod((x-.67,-8.8,5.06),(x+.67,-8.8,5.06),.095,'brass',16)
        m.ring(x+.726,-8.8,5.06,.318,.04,'railred','X',24)
        for s in SIDES:m.box(x+s*.574,-8.8,4.18,.131,.21,1.04,'iron')

def chamber(m,x,k,advanced):
    m.group('Casting chamber %g'%x)
    # Open machinery doors reveal the stopper, moulds and shielded rollers.
    for s in SIDES:
        u=x+s*2.24
        for v in (-8.67,-5.96,-1.08,2.72):
            m.box(u,v,.12,.594,.607,.34,'concrete')
            m.box(u,v,.46,.245,.235,7.46,k)
            m.box(u,v,.46,.43,.392,.145,'gun')
            for t in SIDES:
                m.box(u+.123*t,v,.56,.056,.326,7.22,'steel')
            m.beam((u,v,6.62),(u-s*1.12,v,7.78),.155,.15,'gun')
        m.box(u,-2.93,7.52,.38,11.91,.465,k)
        m.box(u,-2.93,7.98,.43,11.91,.093,'steel')
        for v,d in [(-7.34,2.43),(.894,3.53)]:
            m.box(u,v,.59,.213,d,6.92,'zincpanel')
            for i in range(int(d/.27)):
                m.box(u+s*.124,v-d/2+.16+.27*i,.61,.062,.082,6.87,'zincfold')
            m.box(u+s*.14,v,5.64,.074,d,.59,k)
        m.box(u,-3.53,5.97,.27,4.85,1.58,'graphite')
        for i in range(10):
            m.rot(u+s*.151,-3.53,6.09+.149*i,.14,4.63,.054,'steel',(0,.38,0))
        deck(m,u-.389,u+.389,-5.43,-1.55,5.892,'r' if s>0 else 'l')
        for j in range(8):
            m.rot(u+.165*s,-5.58+.57*j,5.89,.042,.21,.344,'yellow',(.48,0,0))
        m.box(u,-5.68,2.33,.457,.457,2.29,k)
        for j,col in enumerate(['green','ochre','red']):
            m.rod((u,-5.83,2.69+j*.345),(u,-5.98,2.69+j*.345),.099,col,16)
        for v in [-8.67,2.72]:
            m.box(x,v,7.64,4.53,.263,.396,'gun')
    for v,d in [(-7.11,3.4),(.52,4.61)]:
        m.box(x,v,8.,4.867,d,.281,'galv')
        for i in range(15):m.box(x+(i-7)*.32,v,8.272,.073,d,.089,'steel')
    m.box(x,-3.6,7.92,4.913,3.97,.26,'iron')
    m.box(x,-3.6,8.169,4.77,3.88,2.07,'inox',.21,.42)
    m.box(x,-3.6,10.2,2.07,1.77,.272,'gun')
    for s in SIDES:
        for q in range(-2,3):
            m.beam((x+q*.976,-3.6+s*1.96,8.18),(x+q*.402,-3.6+s*.80,10.24),.067,.09,'steel')
    if advanced:
        join=[(6.94,.45,19.84)] if x>9 else [(6.94,.45,26.3)]
        m.roundpipe([(x,-3.6,10.43),(x,-3.6,13.42),(x,.45,13.42),(x,.45,19.84)]+join,.61,'inox',.76)
        for z in [14.85,17.66,18.62]:collar(m,x,.45,z,.68,'gun',.174)
    else:
        m.cyl(x,-3.6,10.46,.675,4.28,'inox',36)
        for z in [10.77,12.97,14.46]:collar(m,x,-3.6,z,.756,'gun',.167)
        m.cyl(x,-3.6,14.74,.891,.26,'iron',36)
        m.cyl(x,-3.6,15,.781,.58,'oxide',36)
        m.cyl(x,-3.6,15.576,.786,.016,'graphite',36)
    # Solid stripper and transfer rolls.
    for v in (2.37,3.03,3.69):
        m.rod((x-1.42,v,2.19),(x+1.42,v,2.19),.215,'steel',28)
        for s in SIDES:
            m.box(x+s*1.18,v,1.06,.339,.39,1.47,k)
            m.rod((x+s*1.413,v,2.19),(x+s*1.586,v,2.19),.175,'gun',20)
    m.box(x,2.5,1.51,1.358,2.44,.439,'iron',.051)

def quench(m,x,k,advanced):
    m.group('Cooling bath %g'%x)
    v=8.7
    m.box(x,v,.11,4.66,9.37,.41,'concrete',.18)
    m.box(x,v,.52,4.1,9.11,.44,'gun',.116)
    for s in SIDES:
        u=x+s*1.91
        m.box(u,v,.85,.29,9.09,1.84,k)
        m.box(u,v,2.674,.383,9.151,.099,'inox')
        m.box(x,v+s*4.43,.83,3.582,.215,1.21,'steel')
        for i in range(10):
            a=v-4.28+i*.947
            m.box(u+s*.167,a,.53,.144,.133,2.13,'steel')
            for z in [1.07,2.35]:
                m.rod((u+s*.19,a,z),(u+s*.284,a,z),.052,'brass',6)
        for z in [1.09,2.34]:m.box(u+s*.263,v,z,.098,9.013,.116,'gun')
        m.roundpipe([(u,v+4.08,.36),(u,v+4.08,3.14),(u,v-4.06,3.14),
                     (u,v-4.06,.77)],.128,'inox',.29)
        for j in range(5):
            a=v-3.37+1.67*j
            m.ring(u,a,3.14,.15,.036,'iron','Y',20)
            m.rod((u,a,3.14),(u-s*.586,a,3.14),.087,'gun')
            m.cyl(u-s*.59,a,2.93,.143,.217,'brass',16,.079)
    for j in range(23):
        a=v-4.98+j*.453
        m.rod((x-1.83,a,1.65),(x+1.83,a,1.65),.187,'iron',16)
    m.group('Cooling water %g'%x)
    m.box(x,v,1.83,3.524,8.66,.14,'bath')
    for j in range(5):
        a=v-3.48+j*1.74
        m.box(x,a,1.857,1.376,1.071,.351,'steel',.074)
        for s in SIDES:
            for r in [.147,.259,.318]:
                m.ring(x+s*1.292,a,1.973,r,.015,'frost',n=20)
    m.group('Discharge table %g'%x)
    for s in SIDES:
        m.box(x+s*1.66,16.58,.11,.33,6.26,1.51,k)
        m.box(x+s*1.66,16.58,1.62,.38,6.26,.122,'gun')
        rail(m,(x+s*1.66,13.59,1.752),(x+s*1.66,19.5,1.752))
    for j in range(14):
        a=13.49+j*.447
        m.rod((x-1.767,a,1.647),(x+1.767,a,1.647),.188,'inox',20)
    for j in range(4):
        m.box(x,13.94+j*1.53,1.835,1.384,1.101,.35,'silver',.051,.87)
    if advanced:
        for v in (14.26,18.36):
            for s in SIDES:
                m.box(x+1.979*s,v,.111,.365,.463,4.62,'azure')
                m.box(x+1.979*s,v,4.44,.398,.48,.138,'ochre')
            m.box(x,v,4.72,4.53,.53,.335,'gun')
            for j in range(-2,3):
                m.box(x+j*.514,v,4.369,.417,.417,.36,'silver')
                m.cyl(x+j*.514,v,4.231,.123,.171,'graphite')

def wing(m,grade):
    palette.update(bath='277D82')
    inbound(m)
    for x,tag in zip(LANES,['WS','ES']):
        paint='viridian' if grade==1 else 'azure'
        caster(m,x,tag,paint)
        chamber(m,x,paint,grade==2)
        quench(m,x,paint,grade==2)
    delivery(m,grade,paint)
    if grade==1:
        cooling(m,9.24,26.75,1,3,5.1)
        m.group('Cooling supply')
        for i,x in enumerate(LANES):
            u=x+2.275
            m.roundpipe([(x+1.91,12.39,3.14),(u,12.39,3.14),(u,24.26,3.14),
                         (9.24+3.84*(i*2-1),24.26,3.14),(9.24+3.84*(i*2-1),24.26,3.5)],.154,'inox',.22)
            for v in [13.9,17.77,21.33]:
                m.box(u,v,.11,.157,.17,2.92,'gun')
                m.ring(u,v,3.14,.166,.035,'steel','Y',16)
    m.group('Cooling circulation')
    for v in [4.47,6.63,9.12,11.48]:
        pump(m,15.62,v,paint,.64)
        m.roundpipe([(15.64,v,1.),(15.64,v+1.12,1.),(14.29,v+1.12,1.)],.118,'inox',.24)


def delivery(m,grade,k):
    # Two gravity tables, then rising chains between rollers. The pickup
    # and lorry use the same bundle size at the far end of the hall.
    from metals_dispatch import bundle
    row,door,x,end=(23.70,1.555,-7.98,59.64) if grade==1 else (22.62,3.4,0.,42.28)
    z=1.22
    def table(u,a,b,high):
        count=ceil((b-a)/.32)
        for i in range(count):
            v=a+(i+.5)*(b-a)/count
            h=high+(z-high)*(v-a)/(b-a)
            m.rod((u-.88,v,h-.11),(u+.88,v,h-.11),.108,'galv',16)
        for s in SIDES:
            t=u+s*.92
            m.beam((t,a,high-.16),(t,b,z-.16),.18,.33,'gun')
            m.beam((t,a,high+.02),(t,b,z+.02),.16,.066,'ochre')
            for j in range(ceil((b-a)/2)):
                p=(j+.5)/ceil((b-a)/2)
                v=a+p*(b-a)
                m.box(t,v,.17,.17,.18,high+(z-high)*p-.41,k)
                m.box(t,v,.12,.31,.34,.09,'steel')
    for u in LANES:
        m.group('Cascade rollers %g'%u)
        table(u,19.55,row-.94,1.835)
        v=(19.55+row-.94)*.5
        m.rot(u,v,1.696,1.38,1.09,.34,'silver',(-math.atan2(.615,row-.94-19.55),0,0))
    m.group('Walking beam / cross transfer')
    for u in (x,*LANES):
        m.box(u,row,.13,2.08,1.88,.34,k,.09)
        for delta in (-.82,-.595,-.178,.145,.605,.83):
            v=row+delta
            m.rod((u-.97,v,z-.11),(u+.97,v,z-.11),.107,'inox',16)
        for s in SIDES:
            m.box(u+s*.92,row,.46,.16,1.87,.59,'gun')
            m.box(u+s*.92,row,.99,.16,1.87,.076,'ochre')
            m.cyl(u+s*.68,row,.46,.14,.39,'steel')
        m.box(u,row,.74,1.46,1.38,.123,'steel')
    for s in SIDES:
        v=row+s*.39
        m.box((x+LANES[1])/2,v,.868,LANES[1]-x+1.48,.18,.19,k)
        for i in range(ceil((LANES[1]-x+1.48)/.23)):
            m.box(x-.635+i*.23,v,1.058,.201,.136,.15,'iron')
        for u in (x-.68,LANES[1]+.68):
            m.rod((u,v-.092,1.01),(u,v+.092,1.01),.194,'brass',16)
    for a,b in [(x,LANES[0]),LANES]:
        for s in SIDES:
            v=row+s*.82
            m.box((a+b)*.5,v,.817,b-a-2,.16,.37,k)
            m.box((a+b)*.5,v,1.187,b-a-2,.17,.082,'yellow')
            for i in range(ceil((b-a-2)/2.2)):
                u=a+1.36+i*2.1
                m.box(u,v,.11,.147,.183,.71,'steel')
                m.box(u,row,.74,.16,1.74,.118,'gun')
    for u in (LANES[1],9.6,4.93,x):
        m.box(u,row,1.223,1.317,1.067,.35,'silver',.069,.88)
    for u in LANES:
        m.box(u,row+1.021,.11,2.19,.141,1.48,'iron')
        m.box(u,row+.937,1.25,2.19,.105,.248,'ochre')
    m.group('Hall / conveyor throat')
    for s in SIDES:
        v=row+s*1.203
        m.box(door+.19,v,.11,.36,.14,1.93,'gun')
        for i in range(4):m.box(door+.381,v,.33+.42*i,.052,.165,.197,'yellow')
    m.box(door+.22,row,1.99,.42,2.68,.127,'iron')
    if grade==2:
        for i in range(6):m.box(door,row,2.11+i*.183,.32,2.43,.184,'china')
    m.group('Shipping rollers / through hall')
    table(x,row+.94,end,z)
    for v in (v for v in range(26,int(end),3) if v<end-1):
        bundle(m,x,v,z,'inox')
    if grade==1:
        for u in (26.51,42.625,58.315):
            for s in SIDES:
                m.box(x+s*1.2,u,.165,.132,.4,2.92,'gun')
            m.box(x,u,2.94,2.57,.42,.19,k)
            for j in range(3 if u<58 else 15):
                m.box(x,u,3.126+j*.157,2.5 if u<58 else 4.6,.18,.145,'viridian')
        bundle(m,x,58.66,z,'inox')
        m.box(x,end,.86,2.07,.2,.6,'iron')
        for s in SIDES:
            m.box(x+s*1.7,58.99,.11,1.18,1.79,1.064,'concrete')
            m.box(x+s*1.7,58.99,1.17,1.2,1.81,.08,'steel')
            m.box(x+s*1.7,59.91,.59,.73,.15,.53,'rubber')
    marker('Roller_merge',(x,row,z))
    marker('Roller_dispatch',(x,end,z))
