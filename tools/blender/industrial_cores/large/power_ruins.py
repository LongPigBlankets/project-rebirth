"""Central Valley restoration meshes. Local axes and materials match the TL3 plant."""
import sys, random, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from power_extensions import *
from power_grid import control, transformer, store, recovery, bushing, stack
from armouries import Shell
from substation import burnt_bank, empty_bay
from ruin_growth import Growth, thicket
from civic_mesh import export as civic_export

palette.update(oxide='86432A', char='302B2A', split='51493D', lime='C6BCAF', spall='928878')
rng=random.Random(341)
u=rng.uniform

def rubble(m,x,y,z,w,d,h,count):
    for i in range(count):
        a=u(0,tau)
        t=rng.random()**.5
        size=u(.14,.69)*(1.38-t*.62)
        cx=x+w*t*cos(a);cy=y+d*t*sin(a)
        k=rng.choice(['concrete','stone','spall','mortar','split','brick','char'])
        r=size*u(.46,1.05)
        corners=[(r*cos(j*tau/5),size*sin(j*tau/5)) for j in range(5)]
        b=z+h*(1-t)*u(.55,1)
        m.m.solid([[(cx+dx,cy+dy,z) for dx,dy in corners],
                   [(cx+dx*u(.57,1.09)+.08,cy+dy*u(.54,.98),b+size*u(.31,1.22)) for dx,dy in corners]],m.vary(k))
    for i in range(count//14):
        a=u(0,tau);p=x+u(-w*.6,w*.6);q=y+u(-d*.6,d*.6)
        m.tube([(p,q,z),(p+.51*cos(a),q+.5*sin(a),z+.59*h+.35),
                (p+1.58*cos(a),q+1.58*sin(a),z+u(.23,1.26)+h*.58)],.044,'oxide',6)

def shell(m,origin,direction,length,r,paint,thickness=.33,broken=True,hinge=None):
    # A hollow flue with separate soot liner, concrete break faces and torn bars.
    p=Vector(origin); t=Vector(direction).normalized()
    a=Vector((1,0,0));b=t.cross(a).normalized()
    n=56
    def at(j,z,radius):
        return p+t*z+radius*(a*cos(tau*j/n)+b*sin(tau*j/n))
    ends=[(u(-.35,.35) if broken else 0,length+u(-.57,.51)+.33*sin(j*.45)) for j in range(n)]
    # The fractured elbow shares an oblique break plane. With an upright
    # stump and a 30-degree downslope, its slope is tan(60 degrees).
    if hinge:
        for j,(lo,hi) in enumerate(ends):
            dz=sqrt(3)*r*sin(j*tau/n)
            rag=.13*sin(j*2.71)+.08*cos(j*1.36)
            ends[j]=(lo,length+dz+rag) if hinge=='stump' else (-dz+.42+rag,hi)
    for j in range(n):
        k=(j+1)%n
        section=[]
        for i in (j,k):
            lo,hi=ends[i]
            section.append([at(i,lo,r),at(i,lo,r-thickness),at(i,hi,r-thickness),at(i,hi,r)])
        m.m.solid(section,m.vary(paint))
        m.m.finishes[-5:-1]=['spall','char',m.vary('spall'),paint]
        if thickness>.21 and j%3==0:
            h=ends[j][1]
            m.tube([at(j,h-.28,r-.14),at(j,h+.22,r-.14),at(j+u(-2,2),h+u(.33,1.08),r+u(-.28,.25))],.038,'oxide',6)
    for i in range(2 if hinge else 1,round(length/2.6)):
        h=length*i/round(length/2.6)
        for j in range(n):
            m.rod(at(j,h,r),at(j+1,h,r),.046,'steel',6)
    if paint=='railred':
        for j in range(n):
            m.m.solid([[at(i,z,r+.017) for i,z in [(j,1.1),(j+1,1.1),(j+1,2.99),(j,2.99)]],
                       [at(i,z,r+.04) for i,z in [(j,1.1),(j+1,1.1),(j+1,2.99),(j,2.99)]]],'tank')

# Distance along fall, lateral offset, length and radius, all in metres.
# The original stack axis is (10.7, 1.3), with Y north in Blender.
# The first 10.4 m leans down from the footing. The rest lies in the ES bay.
BASE=(10.7,1.3)
FALL=[(10.1,-.16,7.22,2.05),(18.67,.45,7.45,2.01),
      (27.77,.73,5.07,1.98),(34.36,-.35,4.73,1.97),(40.44,-.76,5.13,1.91)]

def on_grass(x,s,z):
    east=BASE[0]+(s+x)/sqrt(2)
    north=BASE[1]+(x-s)/sqrt(2)
    grade=min(1.,max(0.,(east-19.)/4.))
    return (east,north,z+.11+grade*(.005*s-.085))

def collapse(m):
    m.group('Sheared concrete chimney')
    m.cyl(10.7,1.3,.11,3.354,.59,'concrete',64)
    m.cyl(10.7,1.3,.69,3.06,2.57,'concrete',64,2.415)
    m.group('Buckled base')
    shell(m,(0,0,3.12),(0,0,1),4.2,2.07,'tank',broken=False,hinge='stump')
    shell(m,(0,0,7.32),(0,-sqrt(3)/2,-.5),10.4,2.07,'tank',hinge='lean')
    # Bent reinforcing rods remain attached across the opening on the
    # tension side. The crushed toe is buried in the impact rubble.
    for j in range(13):
        a=(j+.5)*pi/13
        x=1.91*cos(a)
        y=1.91*sin(a)
        h=7.32+sqrt(3)*y
        m.tube([(x,y,h-.67),(x,y+.12,h+.26),(x+.14,y-.32,h+.13),
                (x+.08,y-1.47,h-.88)],.046,'oxide',7)
    m.m.vertices=[on_grass(x,-y,z) for x,y,z in m.m.vertices]
    m.group('Fallen shaft')
    for i,(s,x,L,r) in enumerate(FALL):
        h=r+.14
        shell(m,(x,-s,h),(0,-1,.019),L,r,'tank' if i<2 else 'railred')
        rubble(m,x,-s-L-.35,.02,3.74,2.36,1.57,122)
        for j in range(2):
            m.beam((x-1.4,-s-.21,h+1.29+j*.35),(x-1.64,-s-L+.67,h+.81+j*.35),.084,.084,'gun')
        for j in range(int(L*2)-2):
            m.rod((x-1.4-.018*j,-s-.43-j*.5,h+1.29-.034*j),(x-1.4-.018*j,-s-.43-j*.5,h+1.67-.034*j),.04,'steel')
        for j in range(18):
            m.rot(x+u(-2.84,2.84),-s-u(.18,L),.21,u(.24,.92),u(.29,.78),u(.24,.56),m.vary('concrete'),(u(-.36,.36),u(-.33,.38),u(0,pi)))
    rubble(m,0,-9.52,.02,3.7,2.56,1.93,142)
    # Skirts of shattered liner, broken footing and reinforcement flung either side.
    for s,x,w,d,h in [(6,-2.8,2.6,3.4,1.38),(9,3.1,3.2,3.7,1.62),
                      (16,-3.2,2.7,3.6,1.84),(21,3.3,3.2,3.68,.93),
                      (27,-3.45,3.,4.1,1.28),(32,3.18,3.15,3.54,1.67),
                      (39,-3.2,2.78,3.2,1.48),(44,2.85,2.55,2.87,.98)]:
        rubble(m,x,-s,.035,w,d,h,108)
    m.m.vertices=[on_grass(x,-y,z) for x,y,z in m.m.vertices]
    # The transition crosses only the core edge. Nothing lands in EN.
    assert all(0<x<60 and -60<y<0 for x,y,z in m.m.vertices if x>=20)
    assert on_grass(0,0,0)[:2]==BASE
    m.group('Sheared concrete chimney')
    rubble(m,10.5,1.3,.12,4.01,3.6,2.1,145)
    m.group('Spalling and cracks')
    for a,z,reach in [(-1.56,33,13),(-.55,49,12),(.19,31,11),(-.65,13.8,9),(2.67,26,10)]:
        def pos(q,h):return (10.7+2.087*cos(q),-34.2+2.087*sin(q),h)
        for j in range(21):
            h=z-reach/21
            q=a+u(-.19,.23)
            m.rod(pos(a,z),pos(q,h),.055+.087*sin(j*pi/21),'char',6)
            if j in (6,12,15):
                r=q+u(.16,.36)
                m.tube([pos(q,h),pos(r,h-.16),pos(r+.17,h-1.2),pos(r+.28,h-1.86)],.056,'split',6)
            a,z=q,h
    rubble(m,10.75,-34.34,.122,4.13,4.4,.8,77)

def pipes(m):
    m.group('Dropped exhaust pipe')
    # Torn, open mouths on both sides of every break.
    def broken(path,r,k):
        m.roundpipe(path,r,k,r*1.34)
        p=Vector(path[-1]);v=(p-Vector(path[-2])).normalized()
        m.rod(p-.16*v,p+.03*v,r*1.049,'oxide',32)
        m.rod(p,p+.044*v,r*.87,'bore',32)
    for y in ROWS[:1]:
        broken([(11.93,y,6.63 if y>0 else 7.87),(14.81,y,7.2),(14.81,y,5.64)],.64,'silver')
    for start,end,low in [(-34.2,-25,2.7),(-22.1,-11,.94),(-9.3,-6.65,1.24),(3.84,11.3,1.7),(13.09,25.5,2.21),(27.55,40.4,3.36),(42.1,56.45,1.1)]:
        reverse=start in (-9.3,13.09,42.1)
        if reverse:start,end=end,start
        mid=start+(end-start)*.58
        broken([(14.81,start,5.64),(14.81,mid,5.64),(u(14.5,16.4),end,low)],.64,'silver')
        for v in [start+(mid-start)*.14,mid]:
            m.box(14.81,v,.11,.76,.79,.49,'concrete')
            m.box(14.81,v,.6,.26,.26,4.23,'gun')
            m.box(14.81,v,4.79,1.57,.36,.22,'steel')
            m.ring(14.81,v,5.64,.66,.094,'gun','Y',32)
    m.roundpipe([(14.81,56.45,5.64),(13,56.45,5.64),(13,56.45,3.2),(13,59.93,3.2)],.64,'silver',.832)
    for x,z,k in [(15,1.05,'power'),(17,.65,'blue')]:
        broken([(x,59.947,z),(x,52,z),(x+.67,48,.44)],.177,k)
    for i in range(3):
        x=16.24+i*.42
        for y in (-47,-34,-21,5):
            broken([(x,y,.28),(x,y+3,1.46),(x,y+7,1.46),(x+u(-.9,.9),y+11,u(.3,2.21))],.15,'inox')
            for v in (y+3,y+7):m.box(x,v,.12,.15,.21,1.23,'gun')

def split_tank(m):
    # Keep the upper courses and the stair. Tear the first three rings open,
    # with the torn lips peeled outwards and a dark interior behind the split.
    store(m,3.1,19.2,20.4)
    mesh=m.parts['Water storage 3.1']
    keep=[(f,k) for f,k in zip(mesh.faces,mesh.finishes) if min(mesh.vertices[i][2] for i in f)>=6.58 or max(mesh.vertices[i][2] for i in f)<.671]
    mesh.faces,mesh.finishes=map(list,zip(*keep))
    m.group('Ruptured tank')
    m.cyl(3.1,19.2,.668,3.5,6.14,'bore',80)
    # Follow the two torn lips independently, varying the angle of the slit
    # and the distance the metal has peeled out from the cylindrical wall.
    n=80
    def point(i,j,inner):
        t=j/20
        left=.41*(1-t**1.48)+.044*sin(1.93*j)+.03*sin(.64*j)
        right=.22*(1-t)+.16*sin(t*pi)+.051*cos(j*2.6)
        phase=-.6+.162*sin(t*4.8)+.21*t
        a=phase+left+(tau-left-right)*i/n
        edge=min(i,n-i)
        if j==20:a=-.6+tau*i/n
        lift=max(0,1-edge/4)*(1-t**5)
        r=4.934-inner+lift*(.63+.44*sin(7*t+i*.14)+.16*sin(j*4.3))
        z=.67+j*.2969+lift*(.1*sin(j*3.81+i)) if j else .67
        return (3.1+r*cos(a),19.2+r*sin(a),z)
    for j in range(20):
        for i in range(n):
            m.m.solid([[point(k,l,t) for k,l in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]] for t in (.086,0)],'zinc')
            if i in (0,n-1):
                k=0 if i==0 else n
                m.rod(point(k,j,0),point(k,j+1,0),.059,'oxide',6)
    for j in (7,13):
        for i in range(n):m.rod(point(i,j,0),point(i+1,j,0),.054,'steel',6)
    for i in range(5):
        m.oval(8.73+.62*i,16.72-.5*i,.138,1.38+.31*sin(i),1.2,.017,'split',24)
    for j in range(4):
        m.rot(9.1+j*.86,16.24+.34*j,.48+u(0,.18),2.11,1.18,.099,'zinc',(.31,-.11,u(-.85,.13)))
    rubble(m,9.6,16.3,.12,3.15,1.97,.51,48)


def banks(m):
    for x in (-8.95,4.198):
        m.group('Transformer wreck %g'%x)
        m.box(x,49.52,.11,10.44,7.21,.55,'concrete',.13)
        # Reuse the substation's split radiator, exposed copper windings and empty rails.
        part=Shell('near')
        (burnt_bank if x>0 else empty_bay)(part,x)
        m.m.vertices.extend([(a,b+45.52,z-.3) for a,b,z in part.vertices])
        offset=len(m.m.vertices)-len(part.vertices)
        for f,k in zip(part.faces,part.finishes):m.m.face(tuple(j+offset for j in f),k[-6:])
        for i in range(3):
            a=x+2.37*(i-1)
            m.cyl(a,55.22,.11,.164,8.32,'steel')
            bushing(m,a,55.22,8.43,2.06)
            m.cyl(a,55.22,10.51,.08,2.21,'steel')
            # Disconnected bus tails hang down from the remaining porcelain.
            m.tube([(a,55.22,10.51),(a+.33,54.6,9.4),(a+.4,54.1,7.26),
                    (a+u(-.6,.6),53.87,u(2,5))],.058,'char')
        if x<0:
            for i in range(19):
                m.rot(x-2.8+i*.3,49.6,1.43,.096,3.11,1.66,'gun' if i%4 else 'oxide',(.25,.45-i*.11,.18))
            m.rot(x+1.37,49.8,2.1,3.6,3.98,.24,'sage',(.52,-.18,.38))
            for i in range(3):
                m.rod((x-3.4+i*1.9,47,.78),(x-2.3+i*1.9,48.51,1.2),.24,'power')
        rubble(m,x,49.4,.666,4.46,3.2,1.12,56)

def broken_hall(m,large):
    # One line of intact columns, a shear fracture and a floor of folded roof panels.
    left,right,y0,y1,h,cut=(-17.84,17.84,15,29.2,11.95,3.1) if large else (-6,12,31,43,8.75,1.6)
    mid=(y0+y1)/2
    m.group('Collapsed hall')
    m.box((left+right)/2,mid,.11,right-left+.62,y1-y0+.48,.4,'concrete')
    m.box((left+cut)/2,mid,h-.41,cut-left+.31,y1-y0+.42,.39,'concrete')
    flat_seams(m,(left+cut)/2,mid,h-.019,cut-left+.34,y1-y0+.45)
    m.group('Masonry courses')
    for side in (y0,y1):
        # Irregular broken masonry ends exposing window openings on the floors below.
        for j in range(int((h-.6)/.27)):
            z=.51+.27*j
            end=cut+u(.2,1.11)+(.91+.22*sin(j*.4))*(h-z)
            at=left
            while at<min(end,right)-.1:
                width=min(.62 if j%2==0 or at!=left else .31,min(end,right)-at)
                if not (1.76<(z-.51)%4.2<3.49 and (at-left)%5.4>1.57 and at<cut):
                    m.box(at+width/2,side,z,width-.016,.34,.258,m.vary('brick'))
                at+=width
        for i in range(int((cut-left)/5.4)):
            for j in range(2):
                a=left+i*5.4+3.51
                if a>cut-1.44:continue
                z=2.11+4.2*j
                m.box(a,side+(.22 if side==y0 else -.22),z,4.27,.087,2.1,'char')
                for k in range(5):
                    if rng.random()>.41:m.box(a-1.58+.8*k,side,z,.073,.112,2.24,'gun')
                m.box(a,side,z+1.2,4.07,.112,.071,'steel')
        m.box((left+cut)/2,side,h-.13,cut-left+.53,.34,.28,'silver')
    # Return the bond around the surviving gable instead of a single flat face.
    for j in range(int((h-.6)/.27)):
        y=y0+.17
        while y<y1-.21:
            length=min(.62 if j%2==0 or y!=y0+.17 else .31,y1-.17-y)
            m.box(left,y+length/2,.51+j*.27,.3,length-.014,.258,m.vary('brick'))
            y+=length
    m.group('Collapsed hall')
    for i in range(5):
        y=y0+.21+i*(y1-y0-.42)/4
        m.box(cut-.34,y,.51,.37,.33,h-.82,'gun')
        m.beam((cut-.29,y,h-.43),(right-.64,y,1.7+u(-.7,1.27)),.25,.36,'oxide')
        m.beam((cut-.27,y,h-1.42),(right-.68,y,.93),.17,.19,'gun')
        for j in range(7):
            t=j/7
            a=cut+t*(right-cut)
            m.beam((a,y,(h-1.6)*(1-t)+.44),(a+1,y,(h-1.6)*(1-t)+.97),.12,.12,'steel')
        m.box(right,y,.51,.32,.31,u(.84,3.42),'frame')
        for j in range(4):
            m.rod((cut-.1,y+.24*j,h-.25),(cut+u(.6,2.02),y+.24*j,h-u(.1,1.3)),.038,'oxide')
    for x in [left+.37,cut-.34]:
        for y in (y0+.3,y1-.3):m.box(x,y,.49,.43,.45,h-.56,'concrete')
    if not large:m.box((left+cut)/2,mid,4.15,cut-left,y1-y0,.24,'concrete')
    rubble(m,(cut+right)/2,mid,.51,(right-cut)*.51,(y1-y0)*.52,3.63,234)
    m.group('Buckled cladding')
    slope=atan2(h-2,right-cut)
    for i in range(11):
        y=y0+.74+i*(y1-y0-1.4)/10
        t=u(.23,.68)
        L=(right-cut)/cos(slope)
        m.rot(cut+(right-cut)*t/2,y,h-(h-2)*t/2-.36,L*t,1.27,.15,'slate' if i%4 else 'oxide',(u(-.17,.17),slope+.04*sin(i),.018))
        for j in range(4):
            m.rot(cut+(right-cut)*t/2+.083,y-.52+.32*j,h-(h-2)*t/2-.29,L*t,.047,.08,'steel',(.0,slope+.04*sin(i),.018))
    m.group('Collapsed hall')
    for i in range(24):
        m.rot(u(cut+3,right-1.6),u(y0+1,y1-1),u(1.12,2.61),u(.94,3.05),u(.74,2.15),.29,
              rng.choice(['zinc','concrete','oxide','gun']), (u(-.62,.62),u(-.52,.62),u(0,3)))
    if large:
        shell(m,(7.12,18.83,4.16),(.0,1,-.12),7.36,1.48,'railred',.15)
        shell(m,(13.34,26.87,3.53),(.0,-1,.14),8.66,1.51,'jacket',.14)
        for y in (18.87,25.52):
            m.rod((10,y,1.35),(14.12,y,2.94),.88,'iron',24)
            rubble(m,12.1,y,.51,4.6,2.07,1.92,88)
    else:
        for y in (33.2,38.1):
            m.box(-2.06,y,h,3.51,3.8,1.04,'zinc',.1)
            m.cyl(-2.1,y,h+1.04,1.22,.09,'gun',32)
            for j in range(-6,7):m.box(-2.1+.17*j,y,h+1.13,.073,2*sqrt(1.47-(.17*j)**2),.058,'steel')

def damaged_core(m):
    collapse(m)
    split_tank(m)
    banks(m)
    broken_hall(m,False)
    pipes(m)
    m.group('Sheared turbine outlets')
    for x in AXES:transition(m,x,1.3,7.38)
    m.box(7.39,1.3,9.66,.063,2.27,2.49,'char')
    m.box(7.39,1.3,3.79,.063,2.22,2.79,'char')
    for i in range(6):m.rot(7.4,1.3,9.78+.42*i,.27,2.29,.081,'gun',(0,u(-.77,.22),0))

def damaged_filter(m):
    # Four flues still stand above the surviving portion of the hall.
    filter_hall(m)
    m.parts={k:v for k,v in m.parts.items() if k.startswith(('Hall flue -11.87','Hall flue 0 '))}
    for name,mesh in m.parts.items():
        if name=='Hall flue 0 25':
            mesh.vertices=[(x+.21*max(0,z-12),y-.08*max(0,z-12),z) for x,y,z in mesh.vertices]
    control_house(m)
    m.parts.pop("Control house")
    broken_hall(m,True)
    m.group('Burst scrubber loop')
    for x,h in [(-7,27),(7,32)]:
        m.roundpipe([(x,0,h+2.2),(x,0,h+4.41),(x,3.8,h+4.41),(x+.85,5,h+3.2)],.667,'silver',1.16)
        m.roundpipe([(x,10.43,20.4),(x,10.43,h+1.18),(x-1.18,7.65,h+.37)],.667,'oxide',1.)
        for d in SIDES:
            a=x+d*5.92
            m.roundpipe([(x+d*2.6,0,3.1),(a,0,3.1),(a,3.81,1.73),(a+d*.64,4.1,.64)],.33,'blue')
            m.roundpipe([(a,6.11,1.38),(a,10.43,3.1),(x+d*2.4,10.43,3.1)],.33,'blue')
        rubble(m,x,14.68,.114,4.5,1.82,1.35,60)


def vegetation(plant):
    # Same atlas, grass patches and three detail levels as the broken substation.
    d=60 if plant else 30
    width=60 if plant else 20
    g=Growth(width,d)
    def vines(points):
        for i,(x,y,h) in enumerate(points):
            g.vine(.95,(x,y,.14),(x+.21,y,.36*h),(x-.19,y+.1,.77*h),(x+.13,y,h),group='Climbers%d'%(i//8))
    if plant:
        for i,(x,y) in enumerate([(10.7,-34.2),(3.1,19.2),(-9.2,19.2),(10.7,1.3)]):
            for j in range(12):
                h=u(6.5,13.6) if not i else u(2.11,5.85)
                pts=[]
                for k in range(9):
                    z=.16+h*k/8
                    a=j*.526+.19*sin(k*.72+j)
                    r=4.99 if i in (1,2) else 2.16+max(0,3.45-z)*.35
                    pts.append((x+r*cos(a),y+r*sin(a),z))
                if (i==1 and j in (10,11)) or (i==3 and j in (10,11)):continue
                g.vine(u(.88,1.54),*pts,group='Tank%dside%d'%(i,j//6))
        vines([(x,y,u(2.4,5.13)) for y in (-44.2,-8.78) for x in [-11.36,-5.54,-.45,4.87]]+
              [(x,30.74,u(3,7.61)) for x in (-5.7,-4.56,-1.6,.41,2.2,6.47)]+
              [(x,47.1,u(2.04,3.22)) for x in (1.1,3.27,6,7.27)]+[(14.81,y,4.96) for y in (-28.86,-15.65,18.91,34.99)])
        for i,(s,x,L,r) in enumerate(FALL):
            # Unequal shoots follow one side of the cylinder from the turf.
            # Use a separate stream so edits to the shaft leave the yard stable.
            runner=random.Random(8921+i)
            for j in range([1,2,0,1,2][i]):
                side=runner.choice((-1,1))
                start=runner.uniform(.13,.85)*L
                lean=runner.uniform(-.32,.47)
                end=runner.uniform(.39,2.28)
                path=[]
                for k in range(11):
                    a=-1.27+(end+1.27)*k/10
                    t=min(L-.3,max(.26,start+lean*(a+1.27)+.26*sin(a*3+j)))
                    path.append(on_grass(x+side*(r+.09)*cos(a),s+t,r+.14+.019*t+(r+.09)*sin(a)))
                g.vine(runner.uniform(1.11,1.98),*path,group='Ruinedflue%d'%(i//2))
            for j in range(10):
                p=on_grass(x+rng.choice([-1,1])*u(1.78,3.12),s+u(0,L),.084)
                g.add('Groundivy%d'%(i//3),thicket,*p,u(.61,1.31),u(.51,1.31),g.seed)
        beds=[(x+u(-1.7,1.7),u(-56,56)) for x in (-16,-12,-3,6,16) for _ in range(19)]
        for i,(x,y) in enumerate([(14.8,-14.87),(14.8,20.3),(14.8,35.02),(14.8,-28.86)]):
            g.vine(.92,(x,y,.16),(x+.09,y+.05,4.31),(x+.55,y,5.96),(x+.5,y-1.24,6.16),(x+.33,y-3.71,6.25),group='Pipevine')
        for i,y in enumerate((-35.6,-1.4)):
            for j,x in enumerate((-8.4,2.25)):
                for side in (-1,1):
                    a=x+side*2.98
                    g.vine(1.32,(a,y-1,.12),(a,y-.87,3.63),(a-side*.56,y-1.8,6.34),(a-side*2.85,y-2.63,7.6),
                           (x-side*.9,y-3.91,7.01),group='Barrel%d'%i)
        for i,x in enumerate([-11,-6,1.7,6.7]):
            g.vine(1.23,(x,46.31,.13),(x+.3,47.29,.92),(x+.5,48,2.3),(x+.93,49,2.74 if i<2 else 4.6),group='Coils')
        beds.extend((u(8.6,12.84),y) for y in range(-30,3,4))
    else:
        vines([(x,14.76,u(2.28,9.1)) for x in (-16,-13,-9,-6,-2,1,4,7,12,16)]+
              [(x,y,u(2.32,6)) for y in (0,9.95) for x in (-10.34,-3.58,3.54,10.37)])
        beds=[(x+u(-2.5,2.5),u(-26,26)) for x in (-16,-11,-4,2,10,16) for _ in range(12)]
    # Root at fractured edges, then spread along the parapet and torn sheets.
    # Both ruined halls have lost the right-hand bays.
    left,cut,front,back,high=(-6,1.6,31,43,8.75) if plant else (-17.84,3.1,15,29.2,11.95)
    for i,(wall,sign) in enumerate([(front,-1),(back,1)]):
        face=wall+.23*sign
        for j,x in enumerate([left+.31,cut-1.1,cut+2.8]+([] if plant else [-12.1,-6.38])):
            top=high+.16 if j!=2 else high-3.6
            g.vine(u(1.19,1.85),(x,face,.19),(x+.12,face,1.9),(x-.26,face,top*.55),
                   (x+.4,face,top*.79),(x,face,top),group='Wall%d'%i)
            if j!=2:
                g.vine(1.24,(x,face,top),(x+.32,wall-sign*.88,top),(x-.2,wall-sign*2.7,top+.04),group='Eaves%d'%i)
            beds.append((x,wall+sign*.79))
        g.hanging(1.08,face,high+.14,3.64,1.49,group='Trailing%d'%i)
        g.vine(1.45,(left-.14,face,high+.15),(left+2.41,face,high+.07),(left+5.21,face,high+.18),
               (left+6.8,face,high-.58),group='Eaves%d'%i)
    for j in range(3 if plant else 5):
        x=left+1.23+j*(cut-left-1.8)/(2 if plant else 4)
        g.beds((x,front+u(.76,1.82),high+.065,1.17,.77,.46),group='Roofweeds')
    for i in range(4):
        y=front+1.2+3*i
        g.vine(1.57,(left-.22,y,.12),(left-.21,y-.37,3.4),(left-.24,y+.28,high*.66),
               (left-.29,y,high+.05),(left+1.05,y+.47,high+.09),group='Westwall')
        beds.append((left-.44,y))
    if plant:
        # Trail the fallen shaft lengthwise, bridging the broken mouths and
        # leaving the iron liner visible. Rooted tufts anchor it to the grass.
        for i,(s,x,L,r) in enumerate(FALL):
            for side in (-1,1):
                path=[]
                runner=random.Random(6936+i*7+side)
                runner_side=runner.choice((-1,1))
                a=runner.uniform(-.67,.77)
                reach=runner.uniform(.34,.88)
                for j in range(7):
                    a=max(-.89,min(1.04,a+runner.uniform(-.36,.42)))
                    t=.23+(L-.46)*reach*j/6
                    if runner_side<0: t=L-t
                    path.append(on_grass(x+side*(r+.09)*cos(a),s+t,r+.14+.019*t+(r+.09)*sin(a)))
                g.vine(u(1.06,1.64),*path,group='Shaftivy%d'%(i//2))
                for j in range(3):
                    p=on_grass(x+side*u(2.1,4.3),s+u(0,L),.1)
                    g.beds((*p,u(1.09,2.22),u(1.1,2.18),u(.55,1.07)),group='Shaftgrass%d'%i)
        for x in [-12.6,-9.3,-4.87,1.23,5.8,8.7]:
            beds.extend((x+u(-.5,.5),y+u(-.64,.64)) for y in [46.5,52.3])
        for i,y in enumerate([-19.7,-12.22,4.39,16.85,31.3]):
            g.vine(1.48,(14.91,y,.17),(14.97,y+.33,2.2),(14.72,y,5.92),
                   (14.88,y+1.89,6.35),(14.64,y+4.13,6.32),group='Rack%d'%(i//3))
    else:
        # The wash train has continuous lines of weeds in the drainage joints.
        for x in [-14.,-1.,13.]:
            beds.extend((x+u(-.71,.71),y+u(-.86,.86)) for y in range(-16,16,3))
    # Catch debris in the two tears at the eaves. The short remaining
    # sheets stop at different heights so only trail over the first metre.
    for i,y in enumerate([front+1.7,front+3.05,back-1.34,back-2.5]):
        fall=(high-2)/(8.9 if plant else 14.74)
        g.vine(1.34,(cut-1.17,y,high+.09),(cut-.16,y+.16,high+.08),
               (cut+.22,y,high-.36),(cut+1.37,y+.3,high-.23-fall*1.37),group='Foldedroof')
    end=12 if plant else 17.84
    for i in range(11):
        x=end-u(.33,2.76)
        y=u(front+.92,back-.92)
        g.add('Breakshrubs',thicket,x,y,.5,u(.87,1.47),u(1.16,2.96),g.seed)
    if not plant:
        for j in range(4):
            y=front+.53+3.3*j
            g.vine(1.58,(17.93,y,.15),(17.9,y+.27,1.37),(16.47,y+.41,1.6),
                   (15.15,y-.09,2.14),group='Brokenwall')
    for i,(x,y) in enumerate(beds):
        x=max(-16.38,min(16.38,x+u(-.71,.71))); y=max(3.74-d,min(d-3.74,y+u(-.92,.92)))
        g.beds((x,y,.132,u(1.61,2.54),u(1.66,2.61),u(.56,1.21)),group='Weeds%d'%(i//12))
        for j in range(rng.choice([0,1,2,3,3,4])):
            g.add('Understory%d'%(i//14),thicket,x+u(-.84,.84),y+u(-1.2,1.2),.17,u(.81,1.54),u(.57,2.64),g.seed)
    name='valley_'+('power' if plant else 'scrubber')+'_growth'
    dest=ROOT/'assets/buildings/power'
    layers=g.layers()
    model,fn=layers.pop(0)
    civic_export(ROOT,dest,name,'Valley',model,fn,(width,d,15),lamps=False,tint_all=True,growth=layers)
    shutil.move(str(dest/(name+'.blend')),str(OUT/(name+'.blend')))

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for name,fn,depth in [('valley_power',damaged_core,120),('valley_scrubber',damaged_filter,60)]:
        rng.seed(312 if depth==120 else 481)
        if not args or name in args:
            PLAN.append(dict(id=name,grades=[[3]],plot=[40,depth,55],motion='Fixed'))
            m=Studio(name,1)
            fn(m)
            m.finish()
            sc=studio(False)
            sc['model']=name
            bpy.context.view_layer.update()
            print('Ruin bounds',bounds([o for o in sc.objects if o.type=='MESH' and o.name!='Ground']),flush=True)
            path=OUT/(name+'.blend')
            save(path)
            export(path)
        if not args or name+'_growth' in args:
            rng.seed(depth)
            vegetation(depth==120)

        if not args or name in args or name+'_contact' in args:
            from power_contact import bake
            bake(ROOT/'assets/buildings',depth==120)
