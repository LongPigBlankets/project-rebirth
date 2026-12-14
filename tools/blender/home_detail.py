"""Architectural details for the individual detached houses, measured in metres."""
from math import sin,cos,pi
from random import Random
from ruined_houses import F,IRON,TAN,WOOD,OAK,AGED,DARK,PALE,beam,turn,rubble


def lamp(m,x,y,z,h):
    m.post((x,y,z),(x,y,z+.043),.13,IRON)
    m.rod((x,y,z),(x,y,z+h-.05),.029,IRON)
    m.post((x,y,z+h-.25),(x,y,z+h),.203,'cloth_E8CC93',tip=.123,sides=12)


def tile_course(m,lo,hi,ccw,palette,rng):
    # Interpolate the two sides of each hipped course. The slates have an
    # exposed nose and a thin dark edge that catches the shadow of the next row.
    n=max(1,round((abs(lo[1][0]-lo[0][0])+abs(lo[1][1]-lo[0][1]))/.308))
    def point(line,t,dz):
        a,b=line
        return (a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[2]+dz)
    for j in range(n):
        a,b=(j+.021)/n,(j+.983)/n
        dz=rng.uniform(.03,.052)
        p,q=point(lo,a,dz),point(lo,b,dz)
        top=[p,q,point(hi,b,.016),point(hi,a,.016)]
        lip=[point(lo,a,0),point(lo,b,0),q,p]
        m.poly(top[::ccw],rng.choice(palette))
        m.poly(lip[::ccw],'slate_373731')


def brick_trim(m):
    # Shallow bay cap and coping, flaunching and a pair of chimney pots.
    for x in (-3.18,3.15):
        m.box(x,2.75,7.96,.638,1.08,.122,'994F37')
        if not m.far:
            m.box(x,2.75,8.09,.737,1.18,.11,'brick_994B34')
            m.box(x,2.75,6.35,.676,1.12,.14,IRON)
            for y in (2.54,2.96):
                m.post((x,y,8.65),(x,y,8.714),.185,'brick_A45F41',sides=12)
    peak=(-1.91,-2.52,6.47)
    eaves=[(-3.21,-2.69,6),(-2.56,-3.56,6),(-1.19,-3.56,6),(-.62,-2.69,6)]
    for i,(a,b) in enumerate(zip(eaves,eaves[1:])):
        m.poly([a,b,peak],'slate_5A5754')
        beam(m,a,b,.048,IRON)
        if not m.far:
            beam(m,a,peak,.043,'slate_777071')
            for k in (1,2,3):
                def pt(v): return tuple(t+(u-t)*k/4 for t,u in zip(v,peak))
                beam(m,pt(a),pt(b),.019,'slate_383B3D')
    # Stone imposts and a brick arch over the entrance.
    if m.far: return
    for s in (-1,1):
        m.box(-.12+s*.59,-2.87,F,.15,.2,2.16,'994F37')
        m.box(-.12+s*.59,-2.87,2.31,.23,.26,.103,TAN)
    for j in range(15):
        a=pi*(j+.5)/15
        x=-.12+.595*cos(a)
        z=2.41+.563*sin(a)
        k=len(m.vertices)
        m.box(x,-2.887,z-.086,.115,.169,.172 if j!=7 else .254,
              'brick_A95F43' if j!=7 else PALE)
        for i in range(k,len(m.vertices)):
            u,v,w=m.vertices[i]
            m.vertices[i]=(x+(u-x)*sin(a)+(w-z)*cos(a),v,z-(u-x)*cos(a)+(w-z)*sin(a))
    for j in (0,1):
        m.box(-.09,-3.49+j*.136,.025+.081*j,1.38,.31,.08,TAN)
    # The exposed floor ends at a load-bearing trimmer and a jagged joist.
    m.box(1.97,-.064,2.724,3.11,.192,.21,AGED)
    beam(m,(3.36,.67,2.15),(3.36,-.18,2.83),.098,WOOD)
    beam(m,(.63,-2.53,.35),(.63,.01,3.09),.107,WOOD)
    for j in range(4):
        y=-2.38+j*.62
        beam(m,(.31,y,5.78+(y+2.91)*.55),(2.18-.13*j,y,5.78+(y+2.91)*.55),.059,AGED)
    beam(m,(3.52,-2.79,5.8),(1.46,-.58,7.29),.105,AGED)
    for x in (-3.62,3.61):
        m.box(x,.31,5.78,.169,6.39,.126,IRON)
        m.rod((x,3.06,.32),(x,3.06,5.83),.068,IRON)
    if not m.near: return
    # Nightstand, pull handles and worn wallpaper behind the bed.
    m.box(2.91,1.86,3.11,.672,.67,.696,WOOD,.04)
    m.box(2.91,1.86,3.81,.75,.741,.06,OAK,.024)
    for j in range(3):
        m.box(2.91,1.51,3.17+j*.199,.576,.062,.175,OAK)
        m.rod((2.91,1.48,3.25+j*.199),(2.91,1.41,3.25+j*.199),.036,IRON)
    lamp(m,2.91,1.86,3.87,.64)
    m.box(1.59,3.304,4.37,1.29,.083,.94,AGED)
    m.box(1.59,3.253,4.46,1.13,.029,.76,'93876B')
    for x in (-2.75,-2.33,-1.9,-1.47,-1.05):
        for z in (.95,3.81):
            m.box(x,-3.44 if -2.6<x<-1.2 else -3.21,z,.057,.094,1.64,'wood_E2DABE')
    for j in range(9):
        m.box(1.88,-2.37+.26*j,.39+.306*j,.043,.05,.852,OAK)
    for j in range(7):
        m.box(3.465,.19-j*.39,[4.3,2.74,2.14,2.05,1.33,.97,.71][j],.26,.253,.128,'brick_97563E')
    rubble(m,2.23,-3.11,1.27,.486,F-.181,46,('brick_9C4C36','brick_B27051',TAN,AGED))
    beam(m,(3.41,-1.04,1.22),(1.92,-3.49,.153),.106,AGED)


def ranch_detail(m):
    rng=Random(311)
    # Roof boards terminate at different joists. Rolls lap around the chimney.
    felt='felt_FFF7E8'
    trim='wood_E9DCCC'
    for x,y,w,d in [(0,1.71,11.78,4.15),(-3.06,-.796,5.65,.9)]:
        m.box(x,y,2.906,w,d,.19,felt)
    m.box(-.16,-1.35,2.908,.84,1.99,.188,felt)
    for x,y,w,d in [(3.05,-.36,5.65,.11),(.22,-1.34,.1,2.03),(5.88,1.71,.096,4.15),
                    (0,3.78,11.86,.1),(-5.87,.13,.11,7.28),(-.17,-2.34,.89,.1)]:
        m.box(x,y,2.848,w,d,.231,trim)
        if not m.far: m.box(x,y,3.075,w+.022,d+.022,.08,TAN)
    for j,length in enumerate([2.43,.87,.27,.08,.24,.09,.54,1.12,1.1]):
        x=-5.59+j*.595
        m.box(x,-1.23-length/2,2.917,.594,length,.172,felt)
        y=-1.19-length
        beam(m,(x,y-rng.uniform(.05,.42),2.78),(x,-.12,2.866),.094,AGED)
        if m.near:
            for t in range(4):
                a=x-.295+t*.147
                b=y-rng.uniform(.04,.34)
                z=2.94-rng.uniform(0,.135)
                m.box(a+.073,y-.059,2.91,.142,.218,.058,WOOD)
                m.poly([(a,b,z),(a+.14,b+.06,z+.049),(a+.146,y+.06,3.1),(a,y+.06,3.1)],felt)
                beam(m,(a,y+.1,2.946),(a+.04,b-.057,z-.07),.025,OAK)
    for a,b in [((-5.43,-2.96,2.86),(-3.99,-2.83,2.81)),((-5.49,-2.37,2.83),(-2.83,-2.29,2.76)),
                ((-3.57,-1.87,2.73),(-1.01,-1.85,2.86)),((-5.54,-1.32,2.85),(-.42,-1.32,2.85))]:
        beam(m,a,b,.074,WOOD)
    m.box(-.51,-1.87,F,.23,.95,2.65,'AC895D')
    m.box(.152,-2.14,F,.07,.07,2.64,trim)
    m.box(.46,-1.29,.01,1.73,2.06,.217,TAN)
    if m.far: return
    for i in range(-4,5):
        m.box(i*1.178,1.702,3.097,.049,4.14,.013,'felt_C9C2B9')
    for i in range(10):
        m.box(-5.31+i*1.18,rng.choice([.51,1.21,2.57]),3.098,1.16,.038,.012,'felt_C6B4A2')
    m.box(-.03,2.53,3.091,1.14,.91,.149,IRON)
    m.post((0,2.53,4.84),(0,2.53,4.906),.184,'brick_B06A4C')
    m.post((0,2.53,4.905),(0,2.53,4.912),.118,DARK)
    m.box(-.03,2.53,4.19,1.021,.78,.105,'BA9866')
    # Details visible through the breach.
    lamp(m,-1.84,-.53,F,1.72)
    m.box(-4.22,.017,F,2.08,.43,1.47,AGED)
    for z in [.33,.71,1.11,1.61]:
        m.box(-4.22,-.237,z,2.13,.55,.058,OAK)
    for i in range(3):
        x=-4.32+i*.65
        m.box(x,-1.24,.71,.639,.56,.09,'cloth_B4905B',.042)
        m.box(x,-.92,.762,.625,.21,.511,'cloth_A8824C',.068)
    if not m.near: return
    for j in range(16):
        for x,w in [(-.097,.57),(1.68,.58),(3.54,3.15)]:
            if x>2 and 5<=j<=12: continue
            m.box(x,-.294,F+j*.166,w,.066,.155,rng.choice(['wood_868956','wood_848862','wood_787D58']))
    for j in range(10):
        z=1.15 if j%2==0 else 2.406
        x=2.12+j*.315
        m.poly([(x-.15,-.19,z),(x+.15,-.19,z),(x+.09,-.19,z+(.34 if j%2==0 else -.59))],'809492')
    for j in range(5):
        for k in range(4):
            m.box(-.18+k*.419,-.45-j*.412,.227,.408,.4,.019,'brick_B79272')
    for j in range(9):
        m.box(-5.271+j*.565,-3.40,F+[.94,.76,.67,.6,.61,.44,.22,.12,.08][j],
              .556,.306,.086,'brick_BD9668')
    for z in [.78,1.18]:
        for i in range(18):
            if rng.random()<.23: continue
            m.box(-5.12+i*.104,-.26,z,.094,.236,rng.uniform(.19,.311),rng.choice(['843B26','62684A','95774B','56666C']))
    for x,y in [(-4.98,-3.17),(-1.58,-3.43),(-1.1,-2.78),(-5.04,-1.78)]:
        rubble(m,x,y,.39,.22,F,9,('brick_A97A55','brick_BB945F',TAN,AGED))
    for j in range(7):
        x=-1.74-j*.079
        beam(m,(x,-3.36,.41),(x+rng.uniform(-.52,.72),-2.47,rng.uniform(.39,.6)),.045,WOOD)
    for x in (2.02,3.285,4.54,5.16):
        m.box(x,-.263,1.15,.039,.104,1.32,trim)
    for x in [-5.36,5.67]:
        m.rod((x,3.61,.1),(x,3.61,2.98),.057,IRON)



def pendant(m,x,y,z,top):
    m.rod((x,y,z),(x,y,top),.015,IRON)
    m.post((x,y,z),(x,y,z+.187),.216,'E3C69D',tip=.084,sides=10)
    m.rod((x,y,z-.035),(x,y,z+.052),.074,PALE)


def gable_detail(m):
    rng=Random(412)
    # An open deck. The snapped boards expose the last two bearers.
    for y in [-3.62,-3.08,-2.48]:
        m.box(-.41,y,.07,6.18,.125,.14,AGED)
        for x in [-3.26,-1.18,1.75]: m.box(x,y,0,.15,.15,.08,TAN)
    for j in range(27 if not m.far else 1):
        x=-3.393+j*.231 if not m.far else -.53
        length=1.314 if j<22 else [1.13,.67,.33,.52,.135][j-22]
        m.box(x,-2.409-length/2,.206,.221 if not m.far else 5.95,length,.058,
              rng.choice([AGED,WOOD,'wood_977A5C']))
    m.box(-2.32,-3.823,.012,1.69,.34,.119,TAN)
    m.box(-2.32,-3.654,.128,1.64,.31,.105,WOOD)
    beam(m,(0,-2.71,8.02),(0,3.716,8.02),.087,'alloy_4A4948')
    beam(m,(-1.31,-2.51,6.58),(0,-2.51,7.92),.081,AGED)
    # Dining area sits behind the shattered facade.
    m.box(1.27,-1.19,.973,1.5,.82,.078,OAK,.032)
    for x in [.66,1.88]:
        for y in [-1.49,-.89]: m.box(x,y,F,.065,.065,.74,WOOD)
    if m.far: return
    pendant(m,.75,-1.01,3.63,7.13)
    for x in [1.55,2.11]: pendant(m,x,2.43,1.95,2.963)
    for x,y,theta in [(.89,-1.76,.26),(1.74,-1.71,-.15),(.86,-.61,3.2),(2.25,-1.12,1.77)]:
        start=len(m.vertices)
        m.box(x,y,.676,.424,.408,.052,OAK)
        m.box(x,y-.19,1.012,.426,.05,.126,OAK)
        if m.near:
            for a in [-.17,.17]:
                for b in [-.164,.164]:
                    m.box(x+a,y+b,F,.045,.045,.873 if b<0 else .442,WOOD)
        else: m.box(x,y,F,.31,.31,.438,AGED)
        turn(m,start,x,y,theta)
    # Guard rails follow the actual slope and terminate at the mezzanine.
    for h in [.44,.81]:
        beam(m,(-.24,-1.87,h),(-.24,.62,h+2.88),.021,IRON)
        beam(m,(-.22,.65,h+2.96),(3.36,.65,h+2.96),.018,IRON)
    for x in [-1.17,-.298]:
        beam(m,(x,-1.93,F),(x,.72,3.12),.09,WOOD)
    m.box(1.52,.571,3.026,3.69,.16,.159,AGED)
    for y in [2.21,2.84,3.49]:
        beam(m,(1.59,y,6.304),(3.72,y,4.16),.074,AGED)
    for x in [2.17,2.86,3.43]:
        beam(m,(x,1.21,7.857-1.014*x),(x,3.6,7.857-1.014*x),.065,WOOD)
    for x,b,w,h in [(-1.24,5.87,1.18,.74),(.06,5.88,1.08,.83),(1.25,4.4,.68,.59),
                    (-1.22,.27,1.16,.79),(.05,.27,1.07,.29),(2.42,.27,.91,.71)]:
        m.poly([(x,-2.33,b),(x+w,-2.33,b),(x+w,-2.33,b+.33*h),
                (x+w*.62,-2.33,b+.18*h),(x+.23*w,-2.33,b+.73*h),(x,-2.33,b+h)],'849490')
    if not m.near: return
    for x in [-.99,-.724,-.459,-.194,.071,.336,.601,.866,1.131]:
        beam(m,(x,-2.316,7.83-1.014*abs(x)),(x+.17,-2.319,7.8-1.014*abs(x+.17)),.025,IRON)
    for x,z,h in [(-1.23,5.784,.42),(.05,5.78,.3),(1.25,5.77,.76),(2.4,4.28,.55),(-1.22,3.14,.46)]:
        m.poly([(x,-2.33,z),(x,-2.33,z-h),(x+.19,-2.33,z-h*.46),
                (x+.41,-2.33,z-.16),(x+.74,-2.33,z-h*.65),(x+.86,-2.33,z)],'78817A')
    for j in range(12):
        m.box(-.72,-1.944+j*2.53/12,F+(j+1)*2.94/12-.035,.946,.04,.035,AGED)
        x=-.18+j*.29
        m.box(x,.649,3.19,.023,.026,.907,IRON)
    for x in [-2.84,-1.78]:
        m.box(x,-2.431,F,.083,.096,2.18,IRON)
    m.box(-2.31,-2.43,2.399,1.14,.126,.08,IRON)
    for j in range(6):
        m.box(-2.717+j*.156,-2.408+.066*j,.276,.147,.043,1.998,'wood_D69F58')
    m.rod((-1.959,-2.199,.94),(-1.959,-2.199,1.63),.022,IRON)
    for x in [-3.19,-1.51]:
        beam(m,(x,-2.942,2.52),(x,-2.412,2.86),.035,IRON)
    # Recessed upper casement beside the exposed rafters.
    m.box(3.568,.68,3.045,.076,1.49,1.19,IRON)
    for y in [.33,1.03]:
        m.box(3.611,y,3.12,.021,.62,1.056,'809492')
    m.box(3.608,.68,3.01,.213,1.62,.077,AGED)
    for i in range(14):
        x=rng.uniform(2.12,3.42)
        y=rng.uniform(-3.61,-2.08)
        beam(m,(x,y,.082),(x-rng.uniform(.08,.67),y+.37,.275),.04,AGED if i%4 else 'scale_845D49')
    m.rod((1.29,-1.19,1.046),(1.29,-1.19,1.239),.081,TAN)
    for j in range(5):
        m.box(.91+j*.5,3.063,1.81,.48,.437,.757,'wood_80664F')
        m.box(1.08+j*.5,2.813,1.91,.036,.067,.12,IRON)
    m.box(1.71,2.75,3.185,2.37,.35,1.34,WOOD)
    for j in range(4):
        m.box(1.71,2.53,3.21+j*.413,2.41,.45,.043,OAK)
    for i in range(50):
        x=.61+i%20*.112
        if i%9>5 or x>2.38: continue
        m.box(x,2.467,3.252+(i//20)*.413,.092,.203,rng.uniform(.18,.338),rng.choice([IRON,OAK,'613D32','504A34']))



def curtain(m,x,y,bottom,top,width):
    count=12 if m.near else 6
    m.rod((x-width*.63,y,top),(x+width*.63,y,top),.025,IRON)
    for i in range(count):
        def point(j,t):
            u=j/count-.5
            return (x+u*width*(1-.19*t)+.05*sin(4*t),
                    y+.054*(-1)**j+.041*cos(t*5+u),
                    bottom+t*(top-bottom)+.045*cos(j)*(1-t))
        for a,b in [(0,.39),(.39,1)]:
            m.poly([point(i,a),point(i+1,a),point(i+1,b),point(i,b)],
                   'cloth_C2B299' if i%2 else 'cloth_E9D5B5')


def terrace_break(m,edge):
    rng=Random(503)
    # Torn front edge of the cantilever and the hanging return at right.
    def height(y): return 6.68-(1.22-y)*.97
    def fall(x): return 3.56-(x-1.43)*.858
    plan=[(4.76,1.22),(4.71,.63),(4.86,.42),(4.68,-.17),(4.83,-.43),
          (4.71,-1.31),(4.9,-1.58),(4.64,-2.44),(4.71,-2.85),(4.95,-2.66),
          (5.07,-2.9),(5.24,-2.76),(5.52,-2.81),(5.58,-.59),(5.55,1.22)]
    m.solid([[(x,y,height(y)+dz) for x,y in plan] for dz in [-.314,0]],'C8C1B2')
    for x,y,w,d,h in [(3.99,-2.23,.89,.65,.39),(4.83,-1.84,.76,.51,.35),(3.62,-1.71,.67,.61,.24)]:
        m.box(x,y,F,w,d,h,'847E75',.125)
    if m.far: return
    for points,side in [(edge[:9],False),(plan[:13],True)]:
        for j,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
            z=height(y) if side else fall(x)
            dx=rng.uniform(-.38,.11) if side else rng.uniform(-.14,.32)
            dy=rng.uniform(-.54,-.22)
            a=(x,y,z-.159)
            b=(x+dx*.61,y+dy*.63,z-.208)
            c=(x+dx,y+dy,max(.28,z-rng.uniform(.48,1.31)))
            if j%3 or not side:
                beam(m,a,b,.026,'875439')
                beam(m,b,c,.019,'875439')
            if not m.near: continue
            for k in range(6):
                t=rng.random()
                xx=x+(u-x)*t
                yy=y+(v-y)*t
                zz=height(yy) if side else fall(xx)
                w=rng.uniform(.079,.237)
                i=len(m.vertices)
                m.box(xx,yy,zz-rng.uniform(.123,.317),w,w*.84,w*.92,
                      rng.choice([TAN,'847E75','A39785','C8C1B2']),w*.21)
                turn(m,i,xx,yy,rng.random()*pi)
    for i in range(7):
        x=1.86+.41*i
        m.box(x,1.072,3.311,.374,.17+.082*(i%3),.177+.046*(i%4),'847E75',.076)
        beam(m,(x,1.14,3.43),(x-.081,.81,3.27-rng.random()*.32),.023,'875439')
    if not m.near: return
    for i in range(22):
        x=rng.uniform(1.18,5.26)
        y=rng.uniform(-3.02,-2.25)
        k=len(m.vertices)
        w=rng.uniform(.12,.58)
        m.box(x,y,F,w,.55*w,.53*w,'847E75' if i%3 else TAN,.05)
        turn(m,k,x,y,rng.random()*pi)
    # Break up the white top faces with aggregate, rust and stepped cracks.
    for row in range(2):
        for j in range(3):
            x=2.07+j*1.05
            y=.34-row*.91
            seam=[]
            for k in range(7):
                u=x+(k-3)*.149
                v=y+rng.uniform(-.127,.127)+.117*(k-3)
                seam.append((u,v,fall(u)+.008))
            for a,b in zip(seam,seam[1:]): beam(m,a,b,.014,IRON)
    for y in [-1.92,-.84,.22]:
        beam(m,(4.78,y,height(y)+.013),(5.56,y+.18,height(y+.18)+.013),.021,'847E75')
    for j in range(54):
        x=rng.uniform(1.63,4.72)
        y=rng.uniform(-.77,.87)
        if j%3:
            x=rng.uniform(4.77,5.5)
            y=rng.uniform(-2.57,.97)
            z=height(y)
        else: z=fall(x)
        r=rng.uniform(.047,.153)
        k=len(m.vertices)
        m.box(x,y,z-.048,r,r*1.31,r*.89,rng.choice(['847E75',TAN,'776C60','A39785']),.019)
        turn(m,k,x,y,rng.random()*pi)
    for x in [4.83,5.16,5.31]:
        beam(m,(x,-2.57,2.86),(x+.17,-2.94,2.51),.022,'875439')
        beam(m,(x+.17,-2.94,2.51),(x-.05,-3.27,1.58+rng.random()*.43),.02,'875439')


def villa_detail(m,edge):
    terrace_break(m,edge)
    # Dark reveals set off the shuttered concrete and timber pivot door.
    for x in [-4.071,-3.017]:
        m.box(x,-3.203,F,.131,.116,2.35,IRON)
    m.box(-3.55,-3.19,2.52,1.17,.117,.133,IRON)
    m.box(-3.56,-3.65,.117,1.76,.89,.117,TAN)
    for x,y in [(5.46,-2.76),(5.46,-.81),(-1.18,-2.98)]:
        m.box(x,y,F,.107,.127,2.49 if x>0 else 3.09,IRON)
    for x in [1.63,3.16,4.66,5.49]:
        m.box(x,1.29,3.58,.092,.123,2.82,IRON)
    m.box(.42,-.22,3.6,1.21,.159,2.83,'alloy_5D5853')
    m.box(-1.21,-.129,6.21,4.9,.16,.205,IRON)
    m.box(4.21,3.74,3.6,2.67,.47,2.48,AGED)
    if m.far: return
    rng=Random(523)
    for x,y,z,h,w in [(-3.28,.017,3.63,6.3,.54),(-.37,.02,3.63,6.3,.31),
                      (1.97,1.399,3.61,6.31,.49),(-.79,-2.851,.26,3.25,.59),
                      (5.22,.83,.3,3.29,.47)]:
        curtain(m,x,y,z,h,w)
    for x,y,z,h,w in [(-3.61,-.118,3.61,.82,1.55),(-1.94,-.118,3.61,.36,1.46),
                      (1.69,1.297,3.6,.68,1.38),(3.19,1.297,3.6,1.24,1.426),
                      (-.09,-2.98,3.61,.41,1.13)]:
        m.poly([(x,y,z),(x+w,y,z),(x+w,y,z+h),(x+.68*w,y,z+.37*h),
                (x+.36*w,y,z+.28*h),(x+.19*w,y,z+.58*h),(x,y,z+.397*h)],'78817A')
    # Lounge reading corner and kitchen.
    m.box(-2.83,.96,3.61,.61,.59,.61,WOOD)
    lamp(m,-2.84,.941,4.22,.64)
    for x in [-.42,.55]:
        m.rod((x,-1.68,F),(x,-1.68,.302),.204,IRON)
        m.box(x,-1.841,.562,.332,.047,.039,IRON)
    m.box(.091,-.78,1.241,.73,.46,.025,IRON)
    pendant(m,.41,-.68,2.29,3.324)
    for j in range(9):
        for k in range(2):
            x,y=-4.982+j*1.217,-3.6-k*.753
            i=len(m.vertices)
            m.box(x,y,0,1.188,.725,rng.uniform(.087,.122),'A59D89',.033)
            turn(m,i,x,y,rng.uniform(-.024,.024))
    # A toppled planter with a dark hollow and rolled lip.
    m.post((-.86,-3.997,.392),(-1.08,-4.42,.409),.18,'A95B35',tip=.272,sides=12)
    m.post((-1.044,-4.369,.408),(-1.09,-4.446,.413),.297,'AE653D',sides=12)
    m.post((-1.09,-4.445,.413),(-1.094,-4.453,.413),.24,DARK,sides=12)
    if not m.near: return
    for j in range(6):
        m.box(-3.97+j*.152,-3.133+j*.064,.28,.144,.038,2.02,'wood_C78F56')
    m.rod((-3.21,-2.94,.958),(-3.21,-2.94,1.72),.025,IRON)
    for j in range(5):
        m.box(-.77+j*.422,-1.211,.318,.407,.037,.843,WOOD)
        m.box(-.74+j*.422,-1.245,1.023,.22,.041,.04,IRON)
    for j in range(8):
        m.box(-.12+.147*j,-.316,3.631,.137,.044,2.772,'alloy_5B5752')
    for x in [-2.04,-1.37,-.69]:
        m.box(x,.803,4.08,.647,.583,.096,'cloth_C1AC8B',.043)
    for j in range(5):
        m.box(4.21,3.413,3.92+j*.45,2.72,.38,.062,WOOD)
        for k in range(15):
            if rng.random()<.39: continue
            m.box(3.05+k*.16,3.35,3.982+j*.45,.141,.197,rng.uniform(.164,.351),rng.choice([AGED,IRON,'994937']))
    m.box(1.41,-3.11,.317,.172,.16,1.14,IRON)
    beam(m,(1.41,-3.11,1.437),(2.32,-3.01,.366),.04,IRON)
    for x in [-5.54,-4.23,-2.86,-1.47]:
        m.box(x,-3.188,F,.013,.017,3.035,'847E75')
        for z in [.453,1.649,3.088]:
            m.post((x+.075,-3.183,z),(x+.075,-3.201,z),.028,DARK)
    for x in [-4.87,-2.96,-.81,.92]:
        m.box(x,2.12,6.77,.053,4.47,.015,'77716A')
