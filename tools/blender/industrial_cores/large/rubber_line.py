"""A2 continuous rubber sheet lines. X positive faces the plant."""
from oil_services import *
import polymer_stock as stock
from metals_glazed import window
from math import cos,sin,pi,tau,hypot,atan2
palette.update(pinePress='314F40',edgePine='567361', sheet='252933',rimrubber='21262B',
               peacock='324D40',duck='516B58',mill='475C4C',linenPanel='DED7C6',tealmotor='1A6367',
               chromeRoll='C2C8CA',darkRoll='687575',ivoryTrim='C2B9A8')
metals.update('pinePress edgePine linenPanel tealmotor chromeRoll darkRoll ivoryTrim'.split())
LINES=(-20.1,-8.7)
X=8.9
R=1.04
THICK=.092
MID=R+THICK/2
Z=2.58
TOP=Z+7*MID
G=R*2/3+THICK/2

def arc(path,cx,cz,r,start,end,n=24):
    for i in range(n+1):
        a=start+(end-start)*i/n
        p=(cx+r*cos(a),cz+r*sin(a))
        if not path or math.dist(path[-1],p)>.0001:path.append(p)

def web(m,path,y,width,t,k):
    """Sweep the rectangular sheet about its neutral line. Miter across joins."""
    cross=[]
    for j,(x,z) in enumerate(path):
        a=path[max(0,j-1)];b=path[min(len(path)-1,j+1)]
        dx,dz=b[0]-a[0],b[1]-a[1]
        if j and j+1<len(path):
            u=(x-a[0],z-a[1]);v=(b[0]-x,b[1]-z)
            dx=u[0]/hypot(*u)+v[0]/hypot(*v)
            dz=u[1]/hypot(*u)+v[1]/hypot(*v)
        l=hypot(dx,dz)
        cross.append([(x-dz/l*t*s/2,y+q*width/2,z+dx/l*t*s/2) for q,s in ((-1,-1),(1,-1),(1,1),(-1,1))])
    m.m.solid(cross,k)

def folded(m,x,y,z):
    # Five soft bends. The leading cut lifts slightly from the pallet.
    path=[(x-.65,z+.04),(x+.79,z+.04)]
    for i in range(5):
        s=(-1)**i
        arc(path,x+.79*s,z+.11+i*.14,.07,-pi/2,pi/2 if s==1 else -pi*1.5,12)
    path.extend([(x-.28,z+.735),(x-.58,z+.77)])
    start=len(m.m.vertices)
    web(m,path,y,1.54,.076,'sheet')
    for index in range(start,len(m.m.vertices)):
        u,v,w=m.m.vertices[index]
        h=(w-z)/.81
        m.m.vertices[index]=(u+.051*h*sin(h*7)+.03*v,v+.047*h*sin(u*3.7),w+.056*h*sin(u*2.58+v*.8)+.033*h*h*v)

def shelves(m):
    stock.HEIGHT=10.8 if m.g==2 else 6.
    stock.LEVELS=tuple(.43+1.54*i for i in range(7 if m.g==2 else 4))
    centre=16.1 if m.g==2 else 13.28
    stock.BAYS=5
    for i,first in enumerate((3.85,17.52)):
        stock.FIRST=first
        stock.rack_bank(m,centre,'north' if i else 'south')
        if m.g==2:
            m.group('Store / high bay headers')
            for s in SIDES:
                u=centre+1.18*s
                m.box(u,first+5.25,10.79,.27,10.79,.286,'pinePress',.054)
                for j in range(6):
                    v=first+j*2.1
                    m.box(u,v,10.57,.31,.296,.63,'steel',.038)
                    for h in (3.33,6.41,9.49):
                        m.box(u,v,h,.24,.21,.26,'signal',.03)
        m.group('Store / fork guards')
        for s in SIDES:
            m.box(centre+1.59*s,first+5.25,.111,.085,10.8,.011,'yellow')
            for y in (first-.36,first+10.86):
                x=centre+s*1.18
                m.cyl(x,y,.11,.17,.14,'iron')
                m.cyl(x,y,.25,.112,.91,'yellow')
                for z in (.62,.95):m.cyl(x,y,z,.115,.09,'gun')
    stock.skid(m,0,0,2.35,1.8)
    m.group('Rubber / accordion stack')
    folded(m,0,0,.32)
    m.group('Rubber / ring stacks')
    # Rolled edges and a flatter contact patch than a torus, 500 mm OD.
    profile=[(.134,0),(.227,0),(.244,.008),(.25,.027),(.25,.098),(.242,.116),(.226,.125),(.134,.125),(.116,.116),(.111,.098),(.111,.025),(.118,.007)]
    for i in range(4):
        for j in range(3):
            for h in range(3):
                x=(i-1.5)*.555
                y=(j-1)*.548
                z=.32+h*.125
                mesh=m.m
                start=len(mesh.vertices)
                for r,v in profile:
                    mesh.vertices.extend((x+r*cos(tau*l/28),y+r*sin(tau*l/28),z+v) for l in range(28))
                for l in range(len(profile)):
                    a=start+l*28;b=start+((l+1)%len(profile))*28
                    for q in range(28):
                        t=(q+1)%28
                        mesh.face((a+q,a+t,b+t,b+q),'rimrubber')

def load_shelves(sc):
    sk=sc.objects[stock.SKID]
    ring=sc.objects['Rubber / ring stacks']
    sheet=sc.objects['Rubber / accordion stack']
    used=set()
    for i,first in enumerate((3.85,17.52)):
        for j in range(5):
            for level,z in enumerate(stock.LEVELS):
                for src in (sk,sheet if (i+j+level)%2==0 else ring):
                    ob=src
                    if src in used:
                        ob=src.copy()
                        sc.collection.objects.link(ob)
                    ob.location=(16.1 if sc['grade']==2 else 13.28,first+(j+.5)*2.1,z-.11)
                    if src==sheet:
                        ob.rotation_euler.z=(-.044,.053,-.014,.019)[(i*5+level+j)%4]+pi*((level//2+j)%2)
                        ob.location.x+=.067*sin(level+2*j)
                    used.add(src)
    bpy.context.view_layer.update()

def console(m,x,y,z):
    m.box(x,y,z,.92,.34,1.53,'linenPanel',.052)
    m.box(x,y,z,.98,.41,.16,'gun')
    m.box(x+.465,y,z+1.05,.054,.25,.29,'iron')
    m.box(x+.497,y,z+1.094,.014,.21,.2,'teal')
    for i,k in enumerate(('green','yellow','red')):m.rod((x+.461,y-.092+i*.095,z+.88),(x+.53,y-.092+i*.095,z+.88),.031,k)
    m.box(x+.47,y,z+.37,.042,.23,.3,'steel')
    for i in range(5):m.box(x+.498,y,z+.396+i*.055,.02,.22,.02,'gun')

def roller(m,x,y,z,w,r,k):
    m.rod((x,y-w/2,z),(x,y+w/2,z),r,k,64)
    for s in SIDES:
        if m.g==2:
            # Asymmetric registration marks on the free shoulders make shaft
            # motion legible without interrupting the rubber contact patch.
            for j,k in ((0,'signal'),(1,'navyGuard')):
                a=.21*j
                m.rot(x+(r+.003)*sin(a),y+s*(w/2-.179),z+(r+.003)*cos(a),
                      .142,.284,.011,k,(0,a,0))
        a=y+s*w/2
        m.rod((x,a,z),(x,a+.085*s,z),r*1.006,'darkRoll',56)
        m.rod((x,a+s*.08,z),(x,a+s*.19,z),r*.93,'silver',56)
        m.rod((x,a+s*.18,z),(x,a+s*.66,z),r*.53,'steel',40)
        m.rod((x,a+s*.32,z),(x,a+s*.43,z),r*.63,'brass',40)
        for i in range(10):
            u=x+r*.785*cos(i*tau/10);v=z+r*.785*sin(i*tau/10)
            m.rod((u,a+s*.19,v),(u,a+s*.235,v),min(.044,r*.085),'gun',6)

def calender(m,i,y):
    line='Calender %d / '%i
    m.group(line+'cast cheeks and bearings')
    for s in SIDES:
        v=y+3.54*s
        m.box(X,v,.11,4.44,1.57,.53,'concrete',.143)
        m.box(X,v,.64,4.19,1.45,.27,'iron',.12)
        m.box(X,v,.91,3.72,1.28,.63,'pinePress',.14,.91)
        for side in SIDES:
            xx=X+1.427*side
            m.box(xx,v,1.48,.56,1.09,8.99,'pinePress',.073)
            m.box(xx+.293*side,v,1.56,.064,.79,8.78,'edgePine')
            m.box(xx-.27*side,v,1.49,.061,1.088,8.97,'steel')
            for t in SIDES:
                m.cyl(X+1.86*side,v+.51*t,.91,.087,.128,'silver',6)
        m.box(X,v,10.12,3.47,1.35,.72,'pinePress',.134)
        for j in (-1,1):
            m.cyl(X+1.21*j,v,10.84,.176,.089,'steel')
            m.cyl(X+1.21*j,v,10.929,.118,.11,'gun',6)
        for row in range(4):
            z=Z+row*MID*2
            m.box(X,v,z-.875,2.3,1.016,1.75,'pinePress',.095)
            for d,r,k in ((.63,.82,'gun'),(.78,.686,'steel'),(.86,.537,'pinePress'),(.926,.448,'darkRoll')):
                m.rod((X,v+.433*s,z),(X,v+d*s,z),r,k,40)
            for q in range(8):
                u=X+.6*cos(tau*q/8);w=z+.6*sin(tau*q/8)
                m.rod((u,v+.765*s,w),(u,v+.83*s,w),.063,'silver',6)
            if m.g==1 and s==-1 and row in (1,3):
                m.rod((X,v-.86,z),(X,v-1.29,z),.108,'brass')
                m.ring(X,v-1.27,z,.48,.059,'silver','Y',32)
                for q in range(5):m.rod((X,v-1.27,z),(X+.47*cos(tau*q/5),v-1.27,z+.47*sin(tau*q/5)),.032,'steel')
        run(m,[(X-1.43,v,10.52),(X-1.43,v,11.45),(X-2.21,v,11.45),(X-2.21,v,.116)],.124)
        for z in (2.2,6.34,10.17):m.rod((X-2.21,v,z),(X-1.61,v,z),.092,'steel')
    # Motor shafts run in X and turn the roll spindles through right-angle gearboxes.
    m.group(line+'drive and infeed')
    for s in SIDES:
        v=y+3.78*s
        m.box(12.31,v,.11,3.32,1.68,1.19,'concrete',.085)
        m.box(12.31,v,1.3,3.34,1.71,.16,'graphite')
        m.box(X+.96,v,1.51,2.17,1.56,1.89,'pinePress',.145)
        drive(m,12.42,v,Z,'tealmotor',2.53,.925)
        m.rod((10.79,v,Z),(11.42,v,Z),.325,'steel')
        for a in SIDES:m.box(12.47,v+a*.57,1.46,2.04,.21,.57,'tealmotor')
    for n in range(4):
        z=Z+n*2*MID
        m.group(line+'drum '+str(n),(X,y,z))
        roller(m,X,y,z,5.52,R,'chromeRoll')
    m.group(line+'guarded feed table')
    for s in SIDES:
        v=y+2.21*s
        m.box(11.82,v,1.018,6.82,.182,.33,'edgePine')
        for a in (9.31,12.1,14.86):
            m.box(a,v,.11,.24,.24,.964,'iron')
            m.box(a,v,.11,.49,.49,.106,'steel')
        deck(m,14.13,15.29,v+.613*s-.57,v+.613*s+.57,.63,'b' if s==1 else 'f')
        for j in range(3):m.box(15.43+j*.26,v+.61*s,.11,.26,1.06,.49-.159*j,'steel')
    for j in range(13):
        a=9.93+j*.4
        m.rod((a,y-2.27,1.25),(a,y+2.27,1.25),.19,'steel',24)
    console(m,14.55,y-3.76,.11)
    for s in SIDES:
        v=y+s*3.78
        for j in range(15):
            a=j*pi/15
            m.rod((13.75,v-.79*cos(a),Z-.79*sin(a)),(13.75,v+.79*cos(a),Z+.79*sin(a)),.013,'galv',8)
        m.ring(13.76,v,Z,.836,.047,'graphite','X',40)
        m.rod((13.72,v,Z),(13.799,v,Z),.181,'tealmotor',24)
        for j in (-1,1):
            m.box(X+j*1.427,v-.24*s,1.568,.644,1.13,.174,'gun')
            m.box(X+j*1.427,v-.24*s,9.954,.63,1.13,.174,'edgePine')
        run(m,[(X+1.63,v,9.45),(X+1.94,v,9.45),(X+1.94,v,4.14),(X+1.43,v,4.14)],.075)
        for h in (4.24,7.51,9.1):
            m.box(X+1.78,v,h,.5,.17,.125,'steel')
        for h in (3.95,7.02):
            m.rod((X+1.54,v,h),(X+2.01,v,h),.141,'gun',20)
            m.ring(X+2.017,v,h,.315,.046,'silver','X',24)
            for j in range(5):
                a=j*tau/5
                m.rod((X+2.017,v,h),(X+2.017,v+.315*cos(a),h+.315*sin(a)),.026,'steel')
    m.rod((15.22,y-2.27,1.242),(15.22,y+2.27,1.242),.2,'chromeRoll',32)
    # Neutral radius accounts for half a web thickness between roll faces.
    path=[(15.19,Z-MID)]
    for j in range(4):
        arc(path,X,Z+2*j*MID,MID,-pi/2,-1.5*pi if j%2==0 else pi/2,36)
    arc(path,5.48,TOP-G,G,pi/2,pi,24)
    arc(path,5.48-2*G,4.39+G,G,0,-pi/2,24)
    path.append((-4.09,4.39))
    m.group(line+'continuous web')
    web(m,path,y,3.96,THICK,'sheet')
    for j,(a,z) in enumerate(((5.48,TOP-G),(5.48-2*G,4.39+G))):
        m.group(line+'guide '+str(j),(a,y,z))
        roller(m,a,y,z,4.58,R*2/3,'darkRoll')
    m.group(line+'guide brackets')
    for s in SIDES:
        for a,z in ((5.48,TOP-G),(5.48-2*G,4.39+G)):
            v=y+s*2.88
            m.box(a,v,.11,.231,.26,z,'graphite')
            m.box(a,v,z-.42,.56,.43,.82,'pinePress')
            m.beam((a,v,z-2.22),(a+1.58,v,z-.29),.16,.15,'steel')
            m.box(a+.805,v,z-.32,1.61,.173,.17,'steel')
        m.rod((8.98,y+s*3.31,10.58),(8.98,y+s*2.85,10.58),.115,'silver')
    m.rod((8.96,y-3.21,10.58),(8.96,y+3.21,10.58),.11,'silver',20)


def platen(m,y,i):
    x=-11.6
    m.group('Hall / press frames')
    m.box(x,y,.59,4.35,4.38,.58,'concrete',.153)
    m.box(x,y,1.17,4,4.08,1.18,'pinePress',.18)
    for s in SIDES:
        for t in SIDES:
            u=x+1.55*s;v=y+1.59*t
            m.cyl(u,v,2.35,.184,6.85,'chromeRoll',24)
            for z in (2.35,7.23,8.92):m.cyl(u,v,z,.343,.267,'gun',24)
    m.box(x,y,2.37,3.98,4.04,.29,'steel')
    m.box(x,y,7.48,4.14,4.14,.85,'pinePress',.152)
    m.box(x,y,7.35,4.19,4.19,.194,'edgePine')
    m.cyl(x,y,8.33,1.07,1.68,'pinePress',48)
    collar(m,x,y,9.97,1.206,'steel',.28)
    run(m,[(x,y,9.98),(x,y,10.64),(-16.36,y,10.64)],.106)
    for j in range(4):
        m.ring(x+(j//2-.5)*1.08,y+(j%2-.5)*1.08,2.771,.405,.102,'rubber')
    console(m,x+2.55,y+1.89,.59)
    m.group('Hall press %d'%i,(x,y,5.08))
    m.cyl(x,y,5.08,.823,4.31,'chromeRoll',40)
    m.box(x,y,4.45,3.63,3.75,.64,'pinePress',.08)
    m.box(x,y,4.26,3.45,3.62,.25,'steel')
    m.box(x,y,4.95,3.7,3.82,.22,'yellow')

def workshop(m):
    lo,hi=-13.54,20.54
    c=(lo+hi)*.5
    mid=-12.6
    m.group('Hall / plinth')
    m.box(mid,c,.11,12,34.64,.48,'concrete',.12)
    for s in SIDES:
        x=mid+5.81*s
        m.group('Hall / ribbed spandrels')
        for z,h in ((.59,.76),(11,1.82)):
            m.box(x,c,z,.32,34.22,h,'linenPanel')
            for j in range(105):m.box(x+s*.175,lo+.2+j*.323,z,.049,.049,h,'ivoryTrim')
        for y in (lo,hi):
            m.box(x,y,.59,.42,.45,12.22,'graphite')
        window(m,x,s,lo+.23,hi-.23,1.35,11,20,3)
        m.group('Hall / rafters and lights')
        for i in range(6):
            y=lo+.23+(hi-lo-.46)*i/5
            m.box(x-.4*s,y,.59,.33,.18,12.18,'graphite')
            m.beam((x,y,12.52),(mid,y,14.82),.21,.29,'gun')
            m.beam((x-s*1.91,y,12.25),(x-.41*s,y,10.37),.146,.159,'steel')
            if i<5:
                m.box(mid+2.98*s,y+3.32,12.07,1.14,5.52,.15,'gun')
                m.box(mid+2.98*s,y+3.32,11.98,.866,5.06,.1,'lamp')
    for side in SIDES:
        y=c+(hi-lo)*.5*side
        m.group('Hall / ends and doors')
        for j in range(36):
            x=mid+(j-17.5)*.32
            base=5.05 if abs(x-mid)<1.92 else .59
            top=14.95-abs(x-mid)*.37
            m.box(x,y,base,.319,.276,top-base,'linenPanel')
            m.box(x+.139,y+side*.154,base,.046,.064,top-base,'ivoryTrim')
        for j in range(22):m.box(mid,y-side*.077,.59+.204*j,3.84,.11,.197,'pinePress')
        for t in SIDES:m.box(mid+t*1.96,y+side*.127,.59,.127,.22,4.85,'graphite')
        m.box(mid,y+.25*side,5.09,4.37,.69,.39,'edgePine')
        for j in range(3):
            m.box(mid,y+side*(.31+j*.28),.11,3.81,.29,.48-.16*j,'concrete')
    m.group('Roof / standing seam')
    slope=.371
    for s in SIDES:
        ang=atan2(s*slope,1)
        for j in range(58):
            y=c+(j-28.5)*.61
            m.rot(mid+s*3.164,y,13.933,6.77,.614,.137,m.vary('pinePress'),(0,ang,0))
            m.rot(mid+s*3.164,y+.294,14.03,6.796,.051,.104,'edgePine',(0,ang,0))
        for t in SIDES:m.rot(mid+s*3.165,c+t*17.718,13.82,6.832,.143,.32,'pinePress',(0,ang,0))
        x=mid+s*6.4
        m.box(x,c,12.51,.37,35.52,.075,'steel')
        for t in SIDES:m.box(x+t*.184,c,12.51,.046,35.54,.248,'galv')
        for i in range(26):m.box(x-s*.286,c+(i-12.5)*1.38,12.462,.974,.07,.07,'gun')
        for t in SIDES:
            y=c+t*16.87
            m.roundpipe([(x,y,12.53),(x,y,11.78),(x-s*.255,y,11.42),(x-s*.255,y,.49),(x,y,.271)],.107,'galv',.18)
            for z in (1,4,7,10):m.box(x-.339*s,y,z,.29,.244,.09,'gun')
            m.box(x,y,.112,.49,.43,.125,'iron')
        m.rot(mid+s*.293,c,15.12,.671,35.5,.1,'galv',(0,ang,0))
    m.group('Roof / ridge vent and flashing')
    m.box(mid,c,14.69,1.76,27.68,1.41,'graphite')
    for s in SIDES:
        for i in range(6):m.rot(mid+s*.922,c,15.068+i*.164,.24,27.6,.044,'galv',(0,s*.51,0))
        for i in range(13):m.box(mid+s*.998,c+(i-6)*2.302,14.815,.102,.104,1.368,'edgePine')
        m.rot(mid+s*.59,c,16.142,1.24,28.02,.168,'pinePress',(0,s*.22,0))
        m.rot(mid+s*.962,c,14.824,.45,27.91,.114,'galv',(0,s*.38,0))
    for i in range(5):platen(m,c+(i-2)*6.68,i)
    m.group('Hall / hydraulic return')
    run(m,[(-16.36,-9.86,10.64),(-16.36,18.63,10.64),(-16.36,18.63,1.4)],.183)
    m.box(-16.36,18.63,.59,2.84,2.8,1.39,'edgePine',.14)
    for y in (-9.86,-3.18,3.5,10.18,16.86):
        m.box(-17.08,y,10.406,1.927,.13,.153,'steel')

def curing(m):
    m.group('Cure / insulated enclosure')
    for y in LINES:
        m.box(-.85,y,.11,6.52,10.92,.38,'concrete',.11)
        for j in range(4):
            v=y+(j-1.5)*2.715
            m.box(-.85,v,.49,6.18,2.71,3.52,'linenPanel',.069)
            m.box(-.85,v,4.81,6.18,2.71,1.45,'linenPanel',.07)
            if j in (0,3):m.box(-.85,v,3.99,6.18,2.71,.84,'linenPanel')
            for a in (-3.97,2.265):
                m.box(a,v,.88,.082,2.37,2.72,'ivoryTrim',.024)
                m.box(a+(.046 if a>0 else -.046),v,.973,.068,2.22,2.52,'linenPanel')
            for s in SIDES:
                a=-.85+3.134*s
                if j==2:
                    m.box(a,v-1.33,.53,.12,.092,3.45,'silver')
                    m.box(a,v-1.33,4.81,.12,.092,1.56,'silver')
                else:
                    m.box(a,v-1.33,.53,.12,.092,5.84,'silver')
                if j in (0,3):m.rod((a,v+.56,1.11),(a+s*.182,v+.56,1.11),.083,'gun')
            m.box(-.85,v,6.26,6.28,2.709,.132,'ivoryTrim')
        for a in (-4.02,2.32):
            for z in (3.939,4.81):m.box(a,y,z,.245,5.62,.14,'galv')
            for s in SIDES:m.box(a,y+s*2.694,4.061,.24,.167,.765,'galv')
        for s in SIDES:
            v=y+3.68*s
            m.box(-.85,v,6.39,2.06,2.27,.162,'steel')
            m.box(-.85,v,6.55,1.63,1.87,.44,'gun')
            for j in range(4):m.box(-.85,v,6.59+.103*j,1.71,1.94,.035,'galv')
            m.box(-.85,v,6.998,1.98,2.16,.081,'ivoryTrim')
        for j in range(9):
            a=1.83-.666*j
            m.rod((a,y-2.69,4.07),(a,y+2.69,4.07),.272,'darkRoll',24)
    m.group('Cure / steam and condensate')
    for z,r,k in ((2.81,.24,'inox'),(1.24,.135,'steel')):
        run(m,[(1.06,-24.53,z),(3.01,-24.53,z),(3.01,-4.51,z),(1.06,-4.51,z)],r,k)
        for v in (-21.5,-17.52,-14.45,-11.28,-7.4):
            run(m,[(3.01,v,z),(1.92,v,z)],r*.62,k)
            m.box(2.699,v,z-r-.103,1.02,.15,.118,'gun')
            if z>2:tee(m,3.01,v,z,r*1.29)
    for i,y in enumerate(LINES):
        m.group('Folder %d / takeoff'%i)
        m.box(-5.21,y,.11,2.11,5.85,.3,'gun')
        for s in SIDES:
            # Cantilever the guide off the tunnel to clear passing folded sheets.
            m.box(-5.21,y+2.36*s,2.64,.271,.17,2.16,'pinePress')
            m.box(-4.52,y+2.36*s,2.65,1.48,.179,.198,'steel')
            m.beam((-5.21,y+2.36*s,3.61),(-3.89,y+2.36*s,2.71),.14,.142,'gun')
        m.rod((-5.18,y-2.48,4.13),(-5.18,y+2.48,4.13),.214,'steel',28)
        m.cyl(-4.73,y,4.48,.087,.51,'gun')
        m.rod((-4.73,y-.044,4.48),(-4.73,y+.044,4.48),.246,'steel',28)
        m.box(-4.31,y,4.91,1.038,.184,.154,'pinePress')
        path=[(-4.09,4.39)]
        arc(path,-5.18,4.13,.26,pi/2,pi,16)
        path.extend([(-5.44,3.44),(-5.78,2.58),(-5.91,2.3)])
        web(m,path,y,3.96,THICK,'sheet')
        for j in range(11):
            for side in SIDES:m.box(-5.23,y+side*.992,.414+.164*j,1.68,1.936,.15,'sheet',.063)
            a=-5.23+(-1)**j*.796
            for side in SIDES:m.rod((a,y+.024*side,.491+.164*j),(a,y+1.96*side,.491+.164*j),.078,'sheet',16)
        m.group('Folder %d / swing guide'%i,(-5.44,y,3.5))
        for s in SIDES:
            m.rod((-5.44+s*.137,y-2.42,3.45),(-5.44+s*.137,y+2.42,3.45),.091,'steel',20)
            m.beam((-5.21,y+2.36*s,3.99),(-5.44,y+2.36*s,3.45),.136,.156,'galv')


def build_bay(m,game=False):
    floor(m,False)
    station(m,False,exposed=True)
    m.window_bays=[]
    if m.g==2:
        import rubber_g2
        rubber_g2.glass_hall(m)
        rubber_g2.extruders(m)
    else:
        workshop(m)
    curing(m)
    for i,y in enumerate(LINES):
        if m.g==2:rubber_g2.large_calender(m,i+1,y)
        else:calender(m,i+1,y)
    shelves(m)
    if m.g==1:mixer(m)
    receiver_skid(m)
    services(m)
    envelope_detail(m)
    rubber_transfer(m,game or m.g==2)

def mixer(m):
    x,y=-11.64,-22.07
    m.group('Mixer / access and supporting steel')
    frame(m,-17.75,-6.41,-25.96,-17.36,[5.52,11.62,15.6],ends=(0,),back=True)
    for z in (5.52,11.62,15.6):
        # Four strips leave a clear path through each floor for the mixer necks.
        deck(m,-17.87,-6.21,-26.23,-25.02,z,'lr')
        deck(m,-17.87,-6.21,-19,-17.18,z,'blr')
        deck(m,-17.87,-14.33,-25.02,-19,z,'l')
        deck(m,-9.31,-6.21,-25.02,-19,z,'r')
        for a in (-14.33,-9.31):m.box(a,-22,z-.31,.2,6.28,.31,'iron')
        for a,b in ((-17.87,-16.83),(-15.54,-8.58),(-7.5,-6.21)):
            rail(m,(a,-26.23,z),(b,-26.23,z))
    # Switchback flights along the outer edge, landings alternate.
    for j in range(6):
        lo,hi=(.11,2.85,5.52,8.56,11.62,13.65,15.6)[j:j+2]
        a,b=(-16.24,-8.04) if j%2==0 else (-8.04,-16.24)
        v=-28.06 if j%2==0 else -26.82
        for s in SIDES:
            u=v+s*.564
            m.beam((a,u,lo+.01),(b,u,hi-.097),.156,.106,'steel')
            rail(m,(a,u,lo+.08),(b,u,hi))
        for q in range(22):
            m.box(a+(b-a)*(q+.5)/22,v,lo+(hi-lo)*(q+1)/22-.066,.39,1.17,.066,'galv')
        end=b+(.61 if j%2==0 else -.61)
        deck(m,end-.61,end+.61,-28.72,-26.22,hi,'frb' if j%2==0 else 'fl')
        for s in SIDES:
            m.beam((end+.43*s,-28.61,hi-.12),(end+.43*s,-26.08,hi-.95),.124,.112,'steel')
    for u in (-17.38,-6.94):
        for v in (-28.61,-26.21):
            m.box(u,v,.11,.49,.49,.34,'concrete')
            m.box(u,v,.45,.19,.19,15.21,'gun')
    for lo,hi in ((.11,5.52),(5.52,11.62),(11.62,15.6)):
        for u in (-17.36,-6.93):
            m.beam((u,-28.6,lo+.25),(u,-26.21,hi-.17),.127,.107,'steel')
    for z in (5.52,11.62,15.6):rail(m,(-8.58,-26.23,z),(-7.5,-26.23,z))
    m.group('Mixer / twin feed hoppers')
    tank='linenPanel'
    for v in (y-1.53,y+1.53):
        m.cyl(x,v,15.23,.57,1.67,tank,48,1.31)
        m.cyl(x,v,16.89,1.31,2.35,tank,48)
        m.cyl(x,v,19.23,1.31,.38,tank,48,.57)
        for z in (17.,19.23):collar(m,x,v,z,1.33,'steel',.145,18)
        m.cyl(x,v,11.17,.555,4.16,'steel',36)
        m.box(x,v,13.47,1.45,1.41,.91,'pinePress',.13)
        drive(m,x+1.14,v,13.94,'tealmotor',.95,.348)
        m.cyl(x,v,19.59,.56,.13,'graphite',36)
    m.group('Mixer / tangential rotors')
    m.box(x,y,6.25,4.95,5.46,5.52,'linenPanel',.42)
    for s in SIDES:
        v=y+1.21*s
        m.rod((x-2.73,v,8.04),(x+2.84,v,8.04),1.388,'ivoryTrim',52)
        for q in range(3):
            a=-8.363
            m.box(a,v+(q-1)*.37,7.61,.093,.057,.82,'edgePine')
        for w,r,k in ((2.92,1.263,'gun'),(3.128,1.1,'steel'),(3.26,.89,'pinePress')):
            m.rod((x+2.82,v,8.04),(x+w,v,8.04),r,k,48)
        for i in range(12):
            vy=v+.991*cos(i*tau/12);z=8.04+.991*sin(i*tau/12)
            m.rod((x+3.09,vy,z),(x+3.22,vy,z),.062,'silver',6)
        drive(m,-15.82,v,8.04,'tealmotor',2.45,.945)
        m.box(-15.81,v,5.52,2.39,1.96,1.66,'graphite',.086)
        m.rod((-14.87,v,8.04),(-13.44,v,8.04),.424,'gun')
        m.box(x,v+1.11*s,5.52,4.96,.59,.86,'gun')
    m.box(x+2.49,y,9.86,.188,3.8,1.33,'steel')
    for i in range(12):m.box(x+2.6,y+(i-5.5)*.29,9.99,.061,.147,1.05,'graphite')
    # Batch-off rollers discharge onto an open pallet at ground level.
    m.box(x,y,3.05,1.86,3.22,3.51,'steel',.14)
    m.box(x,y,2.65,2.52,4.43,.93,'pinePress',.11)
    for v in (y-2.05,y+2.05):
        m.box(x,v,.11,2.49,.47,2.55,'graphite')
        m.box(-9.49,v,.84,6.37,.21,.34,'steel')
        m.box(-6.94,v,.11,.22,.22,.86,'steel')
    for i in range(15):
        a=-11.59+.36*i
        m.rod((a,y-2.13,1.07),(a,y+2.13,1.07),.161,'silver',16)
    m.box(-8.82,y,1.235,4.57,3.65,.12,'sheet',.061)
    console(m,-6.96,-19.37,.11)
    drive(m,-10.76,y-3.573,7.106,'tealmotor',1.866,.645)
    m.box(-10.76,y-3.573,5.52,2.49,1.53,.995,'graphite')
    m.rod((-12.38,y-3.573,7.106),(-11.83,y-3.573,7.106),.236,'steel',20)
    m.box(-12.68,y-3.04,5.52,1.01,2.23,2.15,'pinePress',.14)
    m.group('Mixer / overhead feed')
    run(m,[(x,y-1.53,19.53),(x,y-1.53,21.45),(x,y+1.53,21.45),(x,y+1.53,19.53)],.305)
    for v in (y-1.53,y+1.53):
        run(m,[(x,v,21.45),(-15.91,v,21.45),(-15.91,v,15.44)],.204)
        collar(m,-15.91,v,15.72,.31,'gun')
        m.box(-15.91,v,13.81,1.77,2.06,1.67,'ivoryTrim',.086)
        m.box(-15.91,v,11.62,1.16,1.86,2.19,'graphite')
        m.cyl(-15.91,v,16.1,.306,.127,'steel')
    for v in (y-2.68,y+2.68):
        run(m,[(x+1.84,v,9.63),(x+2.98,v,9.63),(x+2.98,v,11.73),(x+3.55,v,11.73),(x+3.55,v,5.45)],.151)

def receiver_skid(m):
    m.group('Steam skid / receivers')
    tank='polished' if m.g==2 else 'linenPanel'
    for j,a in enumerate((-14.91,-8.68)):
        plinth(m,a,25.46,5.62,5.68)
        vessel(m,a,25.46,.494,2.04,9.87,tank,'steel',legs=.914)
        for z in (2.51,8.25):collar(m,a,25.46,z,2.069,'galv',.103)
        run(m,[(a,25.46,10.22),(a,25.46,11.57),(a,22.46,11.57),(a,22.46,2.16),(a,23.75,2.16)],.154)
        dial(m,a+.71,23.49,4.86,.28)
        m.box(a+.71,23.59,4.44,.093,.29,.51,'gun')
        for z in (3.35,7.16):m.box(a,22.97,z,.17,1.17,.1,'steel')
    run(m,[(-14.91,25.46,11.57),(-8.68,25.46,11.57)],.248)
    m.group('Steam skid / circulation')
    for y in (23.58,26.87):
        pump(m,-2.38,y,'tealmotor',1.14)
        run(m,[(-4.11,y,1.445),(-5.29,y,1.445),(-5.29,y,3.67),(-7.635,y,3.67)],.176)
    if m.g==2:
        from rubber_g2 import ring_presses
        ring_presses(m)
        return
    m.group('Cure / ring tooling and trim')
    for y in (9.44,15.37,21.3):
        plinth(m,4.38,y,6.48,4.67)
        for s in SIDES:
            m.box(4.38,y+s*1.94,.49,5.79,.18,1.11,'pinePress')
            m.box(4.38+s*2.69,y,.49,.25,3.88,1.13,'pinePress')
        m.box(4.38,y,1.6,6.13,4.27,.31,'steel',.095)
        for i in (-1,0,1):
            for j in SIDES:
                x=4.38+i*1.86;v=y+.95*j
                m.cyl(x,v,1.91,.814,.089,'silver',36)
                m.ring(x,v,2,.642,.103,'gun','Z',40)
                m.ring(x,v,2,.335,.103,'gun','Z',40)
                m.ring(x,v,2.065,.49,.087,'rimrubber','Z',40)
        m.box(1.45,y,1.89,.216,4.25,3.15,'graphite')
        for t in SIDES:
            m.rod((1.66,y+1.33*t,1.91),(1.66,y+1.82*t,1.91),.17,'steel',20)
            m.rod((1.548,y+t*1.46,2.81),(1.85,y+t*1.46,2.81),.565,'silver',32)
            m.cyl(7.05,y+t*1.74,1.91,.114,.129,'gun',6)
        m.rod((1.548,y,2.81),(1.85,y,2.81),.565,'silver',32)
        for i in range(14):m.box(1.295,y+(i-6.5)*.28,2.11,.095,.113,2.86,'steel')
        for j in (-1,0,1):m.rod((1.54,y+j*1.46,4.08),(1.85,y+j*1.46,4.08),.565,'steel',32)
        console(m,7.85,y-1.78,.11)

def services(m):
    # Individual utility circuits. Process supply and return split before the
    # steam header, with the two outer services peeling off first.
    for j in range(5):
        y=(j-2)*1.057
        m.group('Utility '+str(j))
        if j<2:
            # Supply and return for jacketed roll frames. The high run
            # clears both feed tables without crossing the rubber ribbon.
            a=13.33+j*1.13
            u=X-2.21-.613*j
            v=LINES[0]+(-1 if not j else 1)*3.54
            run(m,[(16.33,y,3.55),(a,y,3.55),(a,y,6.35),(u,y,6.35),(u,v,6.35)],.167)
            for off in LINES:
                q=off+(1 if j else -1)*3.54
                m.rod((u-.065,q,6.35),(X-2.21+.113,q,6.35),.149,'inox',24)
                if j==1:m.rod((u-.098,q,6.35),(u+.164,q,6.35),.197,'steel')
            for t in (10.31,12.73):
                m.box(t,y,.11,.167,.17,6.064,'graphite')
                m.box(t,y,6.092,.39,.23,.09,'gun')
                m.box(t,y,.11,.42,.4,.21,'concrete')
        elif j==2:
            run(m,[(16.33,y,3.55),(3.01,0,3.55),(3.01,-5.48,3.55),(3.01,-5.48,2.81)],.167)
        elif j==3:
            run(m,[(16.33,y,3.55),(-.19,y,3.55),(-.19,23.58,3.55),(-5.29,23.58,3.55)],.167)
        else:
            run(m,[(16.33,y,3.55),(11.31,y,3.55),(11.31,28.88,3.55),(-8.68,28.88,3.55),
                   (-8.68,28.88,11.57),(-8.68,25.46,11.57)],.167)
    m.group('Utility / racks')
    for v in (-4.18,-10.87,-15.26,-21.13):
        m.box(6.35,v,.11,.15,.18,6.086,'gun')
        m.box(6.35,v,6.057,1.27,.18,.137,'steel')
        m.box(6.35,v,.11,.56,.53,.19,'concrete')
        for d in SIDES:m.beam((6.35,v,5.36),(6.35+d*.46,v,6.069),.062,.06,'steel')
    for x in (5.05,9.45,13.53):
        for y in (-.38,2.57):m.box(x,y,.11,.14,.134,3.25,'gun')
        m.box(x,1.09,3.25,.179,3.21,.147,'steel')
    for x in (-.19,11.31):
        for v in (4.74,10.06,15.28,20.45,23.22,27.8):
            if x<0 and v>23.3:break
            m.box(x,v,.11,.152,.157,3.273,'graphite')
            m.box(x,v,.11,.512,.593,.23,'concrete')
            m.box(x,v,3.287,.42,.2,.092,'steel')
    for x in (6.48,1.73,-3.4,-8.68):
        m.box(x,28.88,.11,.162,.165,3.28,'steel')
        m.box(x,28.88,.11,.46,.4,.21,'concrete')
    run(m,[(3.01,-4.93,1.24),(3.01,-1.11,1.24),(-1.19,-1.11,1.24),(-1.19,-1.11,3.55),(-.19,-1.11,3.55),(-.19,1.057,3.55)],.103)
    for y in (-27.52,-2.94,4.12,28.65):
        m.box(8.11,y,.111,16.13,.087,.01,'yellow')
    for a,b in ((-29,-17.71),(-13.78,-3.39),(3.35,13.72),(17.69,28.99)):
        rail(m,(19.56,a,.11),(19.56,b,.11))
        m.box(19.56,(a+b)*.5,.11,.141,b-a,.132,'iron')
    for y in (-29.58,29.58):
        rail(m,(1.5,y,.11),(19.56,y,.11))
        m.box(10.53,y,.11,18.09,.143,.12,'iron')


def envelope_detail(m):
    m.group('Cure / sealing bands')
    for y in LINES:
        for j in (-1,0,1):
            m.box(-.85,y+j*2.715,6.39,6.31,.113,.064,'galv')
        for s in SIDES:
            a=-.85+s*3.141
            for j in range(4):
                v=y+(j-1.5)*2.715
                for z in (1.37,3.02):
                    m.box(a+.061*s,v-.978,z,.124,.217,.267,'steel')
                m.box(a+.066*s,v+.832,2.26,.156,.092,.448,'gun')
    for y,s in ((LINES[0]-5.43,-1),(LINES[1]+5.43,1)):
        m.box(-.85,y,.56,6.2,.078,5.75,'ivoryTrim')
        for a in (-2.37,.67):
            m.box(a,y+s*.061,.69,2.926,.092,5.501,'linenPanel',.039)
            m.box(a,y+s*.123,4.52,1.94,.091,1.171,'gun')
            for j in range(7):
                m.box(a,y+s*.161,4.53+j*.167,1.994,.132,.077,'galv')
            for z in (1.27,3.78,5.64):
                m.box(a-1.39,y+s*.134,z,.186,.119,.264,'steel')
            m.box(a+1.17,y+s*.156,2.53,.113,.142,.64,'gun')
            m.box(a+1.17,y+s*.248,2.61,.086,.087,.479,'silver')
        for a in (-3.921,-.85,2.221):
            m.box(a,y+s*.093,.51,.106,.213,5.86,'galv')
    m.group('Service hood / rainscreen')
    for s in SIDES:
        m.box(18,s*2.806,.56,3.31,.087,4.21,'pinePress')
        for j in range(14):
            m.box(16.5+j*.23,s*2.871,.55,.041,.053,4.21,'edgePine')
        m.box(18,s*2.864,.52,3.374,.094,.095,'galv')
        m.box(19.64,s*2.8,.51,.241,.242,1.34,'yellow')


# A single high-level material port above the five existing fluid couplings.
BELT_Z=7.52
LIFT_X=-5.21

def roller_bed(m,a,b,y,z):
    """Powered roller table along X, with chain cases outside the working width."""
    n=round((b-a)/.255)
    for j in range(n):
        u=a+(b-a)*(j+.5)/n
        m.rod((u,y-.991,z-.113),(u,y+.991,z-.113),.113,'chromeRoll',20)
        for s in SIDES:
            m.rod((u,y+s*.98,z-.113),(u,y+s*1.097,z-.113),.043,'gun',8)
    for s in SIDES:
        m.box((a+b)/2,y+s*1.028,z-.31,b-a,.115,.277,'pinePress')
        m.box((a+b)/2,y+s*1.028,z-.036,b-a,.139,.046,'yellow')

def rubber_transfer(m,game=False):
    # The slit halves feed lengthwise from the two folding tables into a
    # right-angle pallet lift. The second table doubles as an accumulation zone.
    x=LIFT_X
    m.group('Rubber transfer / collection')
    for start,stop in ((LINES[0]+2.07,LINES[1]-2.07),(LINES[1]+2.07,-1.04)):
        for s in SIDES:
            m.box(x+s*.982,(start+stop)/2,.172,.098,stop-start,.236,'pinePress')
            for y in (start+.13,(start+stop)/2,stop-.13):
                m.box(x+s*.982,y,.11,.157,.196,.139,'steel')
        n=round((stop-start)/.242)
        for j in range(n):
            v=start+(stop-start)*(j+.5)/n
            m.rod((x-.971,v,.304),(x+.971,v,.304),.11,'chromeRoll',16)
        if not game or stop<-2: folded(m,x,(start+stop)/2,.414)
    if game:
        # Shroud where the collection rollers pick up the next folded sheet.
        m.box(x,-5.74,1.42,2.12,2.18,.15,'pinePress')
        for s in SIDES:
            m.box(x+s*.998,-5.74,.34,.111,2.18,1.12,'edgePine')
            m.box(x+s*.998,-4.65,.47,.146,.097,.846,'yellow')
    m.group('Rubber transfer / lift')
    # Four guide columns, carrier chains, overhead cross drive and lower stops.
    for s in SIDES:
        for t in SIDES:
            u=x+s*1.137;v=t*1.226
            m.box(u,v,.11,.291,.292,.18,'steel')
            m.box(u,v,.28,.157,.153,9.46,'pinePress')
            m.box(u,v-t*.083,.3,.112,.053,9.17,'chromeRoll')
            m.rod((u-s*.128,v,.26),(u-s*.128,v,9.51),.038,'iron')
            m.box(u,v,9.23,.274,.266,.378,'yellow')
            m.box(u,v,.29,.182,.175,.52,'yellow')
        m.box(x,s*1.226,9.25,2.48,.203,.367,'pinePress')
        m.rod((x-1.16,s*1.226,9.437),(x+1.16,s*1.226,9.437),.076,'steel')
        m.box(x+s*1.137,0,9.53,.19,2.58,.223,'gun')
    for i in range(4):
        h=.32+2.23*i
        for s in SIDES:
            m.beam((x-1.137,s*1.226,h),(x-1.137,-s*1.226,h+2.23),.069,.063,'steel')
    m.box(x,0,9.74,2.649,2.797,.145,'edgePine')
    m.box(x,0,9.88,1.02,1.48,.51,'tealmotor',.085)
    for j in range(7):m.box(x-.426+.142*j,0,9.917,.046,1.54,.466,'pinePress')
    h=BELT_Z
    if game:m.group('Sheet carriage')
    roller_bed(m,x-1.05,x+1.05,0,h)
    for s in SIDES:
        for t in SIDES:m.box(x+.974*s,t*1.12,h-.31,.16,.267,.34,'yellow')
    if not game:folded(m,x,0,h)
    m.group('Rubber transfer / trestles')
    for a in (-2.51,4.36,10.83,15.72):
        for s in SIDES:
            v=2.668*s
            m.box(a,v,.11,.471,.452,.26,'concrete')
            m.box(a,v,.37,.37,.335,.094,'gun')
            m.box(a,v,.46,.186,.17,h-.957,'pinePress')
            m.box(a,v,.46,.198,.18,.676,'yellow')
            m.beam((a,v,h-1.361),(a,2.44*s,h-.517),.1,.091,'steel')
        m.box(a,0,h-.573,.234,5.81,.203,'gun')
    # Frames sit on the hood columns, spanning the ridge instead of loading the roof.
    for u in (16.36,19.64):
        for s in SIDES:
            m.box(u,s*2.8,5.19,.177,.171,h-5.69,'steel')
            m.box(u,s*2.8,5.012,.328,.301,.181,'gun')
            m.beam((u,s*2.8,5.67),(u,s*1.45,h-.515),.12,.117,'steel')
        m.box(u,0,h-.573,.197,5.821,.203,'gun')
    m.group('Rubber transfer / export belt')
    a=x+1.05;b=20.
    mid=(a+b)/2
    m.box(mid,0,h-.069,b-a,1.921,.069,'graphite')
    m.box(mid,0,h-.293,b-a-.24,1.907,.058,'gun')
    for s in SIDES:
        v=s*1.018
        m.box(mid,v,h-.373,b-a,.127,.398,'pinePress')
        m.box(mid,v,h+.024,b-a,.135,.059,'yellow')
        m.box(mid,v,h+.35,b-a,.063,.062,'galv')
        for i in range(20):
            u=a+.099+(b-a-.198)*i/19
            m.box(u,v,h-.33,.093,.166,.71,'steel')
            m.rod((u,s*1.084,h-.156),(u,s*1.142,h-.156),.055,'silver',8)
    for u in (a+.15,b-.15):
        m.rod((u,-1.09,h-.148),(u,1.09,h-.148),.144,'darkRoll',28)
    for i in range(48):
        u=a+.44+i*(b-a-.88)/47
        m.rod((u,-.986,h-.142),(u,.986,h-.142),.073,'steel')
        if not game:m.box(u,0,h-.001,.029,1.91,.004,'darkRoll')
    if game:
        m.group('Belt cleats')
        for j in range(46):m.box(a+.1+j*.52,0,h-.002,.044,1.91,.017,'darkRoll')
        return
    # Finished bundles are short enough for the lift and the receiving aperture.
    m.group('Rubber transfer / bundles')
    for u in (-1.32,3.33,8.27,13.12,18.04):folded(m,u,0,h)

def receiving_head(m,game=False):
    """Core-side add-on in station-local coordinates, +X pointing into the core."""
    h=BELT_Z
    m.group('Rubber receiver / rollers')
    roller_bed(m,0,3.58,0,h)
    m.group('Rubber receiver / housing')
    for u in (.391,3.621):
        for s in SIDES:
            m.box(u,2.81*s,5.158,.275,.259,.198,'gun')
            m.box(u,2.81*s,5.347,.161,.17,1.78,'pinePress')
            m.beam((u,2.81*s,5.58),(u,1.18*s,h-.445),.111,.109,'steel')
        m.box(u,0,h-.48,.184,5.829,.172,'gun')
    for s in SIDES:
        m.box(2,s*1.21,5.313,3.37,.159,.222,'gun')
        m.box(2,s*1.21,5.522,3.37,.209,.041,'steel')
    m.box(2.59,0,5.53,2.45,2.78,1.49,'edgePine',.049)
    m.box(2.59,0,7.018,2.462,2.81,.119,'yellow')
    for s in SIDES:
        m.box(2.59,s*1.279,7.13,2.45,.194,1.98,'linenPanel')
        for j in range(10):m.box(1.47+.243*j,1.392*s,7.19,.053,.049,1.87,'ivoryTrim')
        m.box(1.342,1.27*s,7.13,.155,.248,1.98,'pinePress')
        m.box(1.342,1.27*s,7.54,.16,.262,.4,'yellow')
    m.box(3.71,0,7.13,.168,2.68,1.98,'gun')
    m.box(2.509,0,9.11,2.788,2.995,.184,'pinePress')
    m.box(1.35,0,8.844,.143,2.759,.267,'edgePine')
    for j in range(10):m.box(2.5,(j-4.5)*.315,9.29,2.79,.041,.046,'edgePine')
    for i in range(4):m.box(1.333,0,8.55+i*.078,.123,2.33,.065,'darkRoll')
    if not game:folded(m,1.29,0,h)
