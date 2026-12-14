"""Fixed architectural details. All dimensions in metres, Z up."""
from random import Random
from math import sin,cos,pi
from ruined_warehouses import F,IRON,RUST,BLACK,STONE,EDGE,GOLD,PLANK,OAK,beam,turn,rubble


def tiled_roof(m,height):
    rng=Random(441)
    clay=['clay_914733','clay_9D5941','clay_824530','clay_B56B4D','clay_985434']
    for side,lo,hi,reach in [(-1,-5.72,5.83,5.88),(1,2.35,5.83,5.84),(1,-5.72,2.35,1.61)]:
        n=round((hi-lo)/.298) if m.near else 12 if not m.far else 2
        for j in range(n):
            a=lo+(hi-lo)*j/n
            b=lo+(hi-lo)*(j+1)/n
            end=reach-(rng.choice([.03,.42,.36,.75,.91]) if reach<2 else 0)
            m.slab(min(0,side*end),max(0,side*end),a,b,height,.122,clay[j%5])
            if not m.near: continue
            for i in range(round(end/.327)):
                x0=side*i*.327
                x1=side*min(end,(i+1)*.327)
                if reach<2 and abs(x1)>end-.28 and j%4==1: break
                shade=rng.choice(clay)
                # Crown, rolled edge and shadow at each overlapping nose.
                p=[(x0,a,height(x0,a)+.02),(x1,a,height(x1,a)+.082),
                   (x1,b-.009,height(x1,b)+.082),(x0,b-.009,height(x0,b)+.02)]
                m.poly(p[::side],shade)
                m.poly([p[1],(x1,a,p[1][2]-.078),(x1,b-.009,p[2][2]-.078),p[2]][::side],clay[2])
                m.poly([p[0],p[1],(x1,a+.05,p[1][2]+.036),(x0,a+.05,p[0][2]+.027)][::side],shade)
    n=29 if m.near else 1
    for j in range(n):
        y=-5.76+11.59*j/n
        m.post((0,y,7.88),(0,y+11.59/n,7.88),.154,clay[j%5],sides=8,tip=.125)
    for y in (-5.37,-3.78,-2.18,-.49,1.12):
        beam(m,(.71,y,7.35),(1.71,y,6.82),.08,PLANK)


def depot_detail(m):
    if m.far: return
    rng=Random(113)
    for x in [-2.82,-.39]:
        m.box(x,-5.864,3.26,.109,.101,.53,RUST)
        m.post((x,-5.89,3.82),(x,-5.982,3.82),.124,IRON)
    for j in range(-3,4):
        m.box(0,-5.768,5.93+j*.16,1.17-abs(j)*.13,.06,.038,'wood_97A78A')
    for x in [-5.31,-3.93,2.76]:
        m.box(x,-5.72,3.71,.145,.17,.32,RUST)
    beam(m,(-5.81,-5.69,4.7),(0,-5.69,7.72),.109,PLANK)
    for x in [.58,1.02,1.41]:
        beam(m,(x,-5.42,7.7-.53*x),(x,-2.44+x*.36,7.7-.53*x),.068,OAK)
    beam(m,(1.57,2.41,6.91),(5.69,2.41,4.67),.119,PLANK)
    for x in [-4.9,-2.53,-.16,2.21,4.58]:
        beam(m,(x,3.45,.49),(x,5.16,3.93),.068,PLANK)
    for j in range(11):
        y=-5.04+j*.686
        x=4.96+rng.uniform(-.28,.21)
        rubble(m,x,y,.36,.33,F,5,('9F563C','8C573F',STONE))
    if not m.near: return
    for j in range(28):
        a,b=j*pi/14,(j+1)*pi/14
        m.poly([(r*cos(t),-5.709,5.94+r*sin(t)) for r,t in
                [(.686,a),(.884,a),(.884,b-.018),(.686,b-.018)]],'brick_AD694B')
    for j in range(29):
        x,y=3.39+rng.uniform(-.074,.046),-5.47
        m.box(x,y,2.32+j*.122,.174,.334,.116,rng.choice(['9F563C','8C573F']))
    for x in [-3.36,-1.78,-.13]:
        for z in [.41,3.45]:
            m.post((x,-5.904,z),(x,-5.956,z),.041,RUST)
    for j in range(21):
        x,y=rng.uniform(3.36,5.25),rng.uniform(-4.98,1.37)
        k=len(m.vertices)
        m.box(x,y,F,.175,.306,rng.uniform(.04,.137),rng.choice(['9F563C',STONE,'clay_A65B42']))
        turn(m,k,x,y,rng.random()*pi)
    for x in [-5.77,5.78]:
        a=2.43 if x>0 else -5.51
        m.rod((x,a,4.63),(x,5.72,4.63),.079,IRON)
        m.rod((x,5.46,.21),(x,5.46,4.63),.069,RUST)


def hangar_detail(m,arc,steps):
    rng=Random(821)
    # Concrete cheeks at the entrance protect the runners on the sliding doors.
    for s in [-1,1]:
        m.box(s*3.696,-12.762,F,1.73,.285,1.22,STONE)
        m.box(s*3.696,-12.752,1.44,1.788,.304,.081,EDGE)
        m.box(s*.215,-12.872,1.67,.063,.077,.57,IRON)
    if m.far: return
    for y in [-8.24,-4.35,0,3.82,7.38]:
        m.box(4.583,y,F,.53,.52,.25,STONE)
        m.box(4.583,y,.482,.429,.414,.085,RUST)
        if m.near:
            for j in range(0,steps//2,3):
                p=arc(j,y,4.57)
                m.box(p[0],y,p[2]-.12,.18,.26,.24,RUST)
    for a in [.16,.335,.491]:
        t=steps*a
        beam(m,arc(t,-8.24,4.481),arc(t,-4.35,4.481),.064,RUST)
        beam(m,arc(t,3.82,4.481),arc(t,7.38,4.481),.064,RUST)
    for x in [-2.39,-.49,.51,2.39]:
        m.post((x,-12.86,4.134),(x,-12.975,4.134),.126,IRON)
        m.box(x,-12.931,3.81,.112,.067,.35,RUST)
    # Loose sheets buckle across their width and curl away from the slab.
    for j,y in enumerate([-7.29,-5.79,5.39,6.87]):
        n=18 if m.near else 3
        for k in range(n):
            def point(i,t):
                v=y+1.39*(i/n-.5)
                rise=.026*(i%2)+.072*sin(4*v+j)
                return (2.67+2.08*t+.11*cos(v*4)+(rng.uniform(-.095,.064) if t==1 else 0),
                        v+.21*t,F+.196+rise+.29*(1-t)**2+.035*sin(v*8))
            a,b=point(k,0),point(k+1,0)
            for t in [.33,.74,1] if m.near else [1]:
                c,d=point(k,t),point(k+1,t)
                m.poly([a,c,d,b],RUST if k%9==0 else 'sheet_888888')
                a,b=c,d
    if not m.near: return
    for x in [-2.51,-.18,.21,2.5]:
        m.box(x,-12.924,F,.093,.048,3.73,RUST)
    for x in [-1.33,1.34]:
        for z in [.51,3.87]:
            m.box(x,-12.924,z,2.31,.052,.081,RUST)
        m.box(x,-12.938,2.51,.41,.031,.247,EDGE)
    for j in range(steps//2):
        for s in [-1,1]:
            y=-8.05+(j%4)*.43 if s<0 else 7.33-(j%3)*.61
            for k in range(6):
                t=j+k/6
                p=arc(t,y,4.691)
                q=arc(t+.168,y,4.691)
                end=y-s*rng.uniform(.12,.66)
                r=arc(t,end,4.528+rng.uniform(-.22,.14))
                u=arc(t+.163,end-.044,4.566)
                m.poly([p,r,u,q][::-s],RUST if k in [2,5] else 'sheet_848484')
    for y in [-12.73,-8.24,7.38,12.74]:
        for t in range(steps):
            beam(m,arc(t,y,4.807),arc(t+1,y,4.807),.04,IRON)
    for y in [-10.42,9.94]:
        for j in range(8):
            m.box(4.741,y-1.95+.506*j,.42,.03,.017,.87,'concrete_715E49')


def wall_lamp(m,x,y,z):
    m.box(x,y,z-.41,.087,.101,.44,IRON)
    m.rod((x,y,z),(x,y-.33,z),.046,IRON)
    m.post((x,y-.32,z-.208),(x,y-.32,z),.187,IRON,tip=.087)
    m.rod((x,y-.32,z-.256),(x,y-.32,z-.201),.119,EDGE)


def freight_detail(m):
    # Side lights and end gable. Everything along the yard edge stays on the apron.
    for s in [-1,1]:
        m.poly([(s*12.788,3.24,5.27),(s*12.788,10.79,5.27),(s*12.788,7,7.25)][::s],'wall_DDB778')
    m.box(12.8,7.08,1.47,.061,4.51,2.65,IRON)
    m.box(3.81,3.199,5.26,17.53,.121,.141,IRON)
    m.box(-5.12,-3.64,5.261,.105,13.89,.154,IRON)
    if m.far: return
    for x in [-4.71,5.22,12.39]:
        m.rod((x,3.239,F),(x,3.239,5.33),.074,RUST)
        if m.near:
            for z in [1.37,3.74]:
                m.box(x,3.224,z,.228,.211,.067,IRON)
    for y in [-10.39,-6.78,-2.49,2.62]:
        m.rod((-5.124,y,F),(-5.124,y,5.32),.067,IRON)
    for x in [1.69,8.68]:
        m.box(x,3.282,4.52,5.04,.274,.341,EDGE)
        for s in [-1,1]:
            m.box(x+s*2.474,3.257,F,.252,.267,.13,IRON)
    for x in [-12.48,-9,-5.56]:
        m.box(x,-10.378,5.14,.311,.23,.248,RUST)
    for y in [-10.41,-6.69]:
        for x in [-11.11,-9,-6.89]:
            m.box(x,y,5.21,.263,.17,.257,IRON)
    if not m.near: return
    wall_lamp(m,-2.88,3.393,3.93)
    for x in [-.96,4.34,6.07,11.36]:
        m.box(x,3.346,3.991,.195,.159,.401,IRON)
    # Torn lips on exposed blue panels.
    rng=Random(687)
    def slope(x): return 7.34-abs(x+9)*1.93/3.92
    for j,dy in enumerate([1.2,4.4,5.5,4.92,3.6,1.81,.5]):
        y=-10.73+dy
        for k in range(7):
            x=-11.94+.98*j+.14*k
            v=y-rng.uniform(.11,.47)
            a,b=slope(x),slope(x+.14)
            m.poly([(x,v,a-.22),(x+.14,v+.076,b-.13),(x+.14,y+.015,b),(x,y+.015,a)],
                   'zinc_547587' if k%3 else RUST)
    # Frame and surviving panes on the eastern end.
    for j in range(7):
        y=4.89+j*.63
        m.box(12.86,y,1.477,.054,.048,2.659,IRON)
        for k in range(3):
            z=1.545+k*.836
            if (j+k)%6:
                m.poly([(12.843,y,z),(12.843,y+.61,z),(12.843,y+.61,z+.781),
                        (12.843,y+.14,z+(.418 if j%2 else .785))],'78817A')
    for z in [1.48,2.32,3.16,4.04]:
        m.box(12.864,7.09,z,.089,4.579,.055,IRON)
    for x in [1.69,8.68]:
        for s in [-1,1]:
            for j in range(3):
                a=x+s*2.47
                beam(m,(a-.078,3.141,.49+j*.31),(a+.079,3.141,.589+j*.31),.044,BLACK)
    for y in [-9.88,-7.92,-5.84,-3.97]:
        for z in [F,F+1.86]:
            beam(m,(-12.09,y,z),(-10.34,y,z+1.73),.049,IRON)
    for x in [-12.21,-5.81]:
        for j in range(13):
            start=len(m.vertices)
            m.box(x,-10.22+j*.198,F,.35,.139,rng.uniform(.072,.232),'B57B44')
            turn(m,start,x,-10.22+j*.198,j*1.74)


def dock_detail(m,damage):
    rng=Random(440)
    # The front gable has peeled back from the first portal.
    for i in range(9 if not m.far else 3):
        w=.41 if not m.far else 1.23
        a=.096+i*w
        b=a+w
        z=7.52+.324*a
        bottom=[3.82,4.11,4.01,3.91,4.19,4.01,3.32,2.29,1.05][i if not m.far else i*3]
        dy=rng.uniform(-.238,.21)
        m.poly([(a,-10.514+dy,bottom),(b,-10.56+dy,bottom+.31),
                (b,-10.54,z+.132),(a,-10.54,z)],'sheet_E2D8C8')
        if bottom<4.53:
            def stripe(x,y,low,top,t):
                return (x,y+(-10.54-y)*(t-low)/(top-low)-.027,t)
            m.poly([stripe(a,-10.514+dy,bottom,z,4.53),stripe(b,-10.56+dy,bottom+.31,z+.132,4.53),
                    stripe(b,-10.56+dy,bottom+.31,z+.132,5.41),stripe(a,-10.514+dy,bottom,z,5.41)],GOLD)
    if m.far: return
    for x in [-11.82,-7.36,-2.93]:
        for sign in [-1,1]:
            m.box(x+sign*1.81,-7.268,1.31,.244,.54,3.58,IRON)
        m.box(x,-7.271,4.68,3.89,.57,.353,IRON)
    for h in [.49,1.05]:
        beam(m,(.136,-10.77,F+h),(.136,-6.77,1.25+h),.061,GOLD)
    for i in [0,2,4]:
        m.box(.136,-10.77+i,F+1.01*i/4,.072,.072,1.08,GOLD)
    m.box(-7.94,-10.783,1.201,15.596,.134,.082,EDGE)
    for x in [-15.47,-.28]:
        m.rod((x,-6.709,1.26),(x,-6.709,7.5),.093,RUST)
    for x in [3.38,6.78,10.78,13.91]:
        z=10.01-abs(x-7.84)*.333
        beam(m,(x,-10.43,z),(x,-5.06,z),.084,RUST)
    if not m.near: return
    wall_lamp(m,-14.74,-6.766,4.446)
    m.box(-14.389,-6.809,2.398,.11,.139,.178,IRON)
    for i,x in enumerate([-11.82,-7.36,-2.93]):
        for sign in [-1,1]:
            m.box(x+sign*1.82,-7.577,1.35,.119,.084,1.33,GOLD)
            m.box(x+sign*1.829,-7.477,1.29,.312,.298,.121,BLACK)
            for j in range(4):
                m.box(x+sign*1.39,-10.958,.612+j*.12,.626,.056,.052,IRON)
            beam(m,(x+sign*1.65,-7.57,4.72),(x+sign*1.86,-7.57,4.52),.037,EDGE)
        # Distinct bay markings and recessed dock plates.
        for j in range(i+1):
            m.box(x+(j-i/2)*.137,-7.571,4.761,.076,.029,.189,EDGE)
        m.box(x,-8.53,1.252,2.991,2.201,.031,'steel_777775')
        for sign in [-1,1]:
            m.box(x+sign*1.493,-8.54,1.282,.069,2.23,.021,GOLD)
    m.box(1.39,-6.7,1.26,1.88,.125,2.946,IRON)
    m.box(1.39,-6.79,1.26,1.65,.124,2.73,'steel_627985')
    m.box(1.39,-6.875,2.66,1.397,.062,.957,'82A1A2')
    m.box(2.037,-6.921,2.21,.144,.125,.071,EDGE)
    for j in range(12):
        y=-10.67+j*.331
        m.box(1.29,y,F+(y+10.83)*.235,2.47,.073,.024,IRON)
    for j in range(26):
        m.box(-15.397+j*.597,-10.824,.18,.016,.033,.994,STONE)
    # Folds and tears at the broken end of each surviving sheet.
    def slope(u): return 10.35-abs(u-7.84)*2.73/7.94
    for j in range(1,12):
        if j==5: continue
        y=-10.67+damage[j]
        for k in range(7):
            a=-.1+(j+k/7)*15.88/12
            b=a+.189
            reach=rng.uniform(.28,.91)
            z=rng.uniform(.23,.76)
            m.poly([(a,y-reach,slope(a)-z),(b,y-reach+.093,slope(b)-z-.052),
                    (b,y+.021,slope(b)),(a,y+.021,slope(a))],
                   RUST if k==0 else 'sheet_D4CBB8')
    for y in [-10.47,-5.05,.27]:
        for x in [3.98,7.84,11.72]:
            m.box(x,y,7.251,.44,.319,.401,RUST)
        for x in [.19,15.49]:
            m.box(x,y,7.136,.498,.413,.419,IRON)
            for z in [1.02,5.6]:
                m.box(x,y,z,.308,.332,.136,IRON)
    for i in range(11):
        y=-9.66+i*.749
        x=15.47
        h=[.61,.22,1.02,1.26,2.48,3.27,3.05,2.64,1.62,.97,.41][i]
        u=x+rng.uniform(-.77,.29)
        for j in range(5):
            v=y+.143*j
            m.poly([(u,v-.09,7.38-h),(u+.072,v+.057,7.19-h),
                    (x,v+.141,7.43),(x,v,7.43)],'sheet_D4CBB8' if j else RUST)
    for j in range(12):
        x,y=rng.choice([(6.26,-9.88),(13.98,-7.49),(14.23,-4.11)])
        x+=rng.uniform(-.84,.84)
        y+=rng.uniform(-.27,.32)
        idx=len(m.vertices)
        for k in range(7):
            y0=y+(k-3)*.096
            z=F+.057+.041*(k%2)+.016*j
            m.poly([(x-.59,y0,z),(x+.57,y0,z+.12),(x+.59,y0+.096,z+.159),
                    (x-.61,y0+.096,z+.048)],'sheet_D4CBB8' if k!=2 else RUST)
        turn(m,idx,x,y,rng.random()*pi)
    for x,y in [(5.1,.63),(9.92,.63),(12.92,6.46)]:
        for s in [-1,1]:
            for j in range(3):
                z=F+j*1.86
                beam(m,(x+s*2.28,y-.97,z),(x+s*2.28,y+.97,z+1.77),.049,IRON)
                m.box(x+s*2.28,y-.971,z,.217,.24,.251,GOLD)
    for y in [2.27,7.51]:
        m.box(15.79,y,1.23,.08,3.51,2.09,IRON)
        for i in range(6):
            for j in range(2):
                u=y-1.69+.57*i
                z=1.29+.978*j
                if (i+j)%5==1: continue
                m.poly([(15.84,u,z),(15.84,u+.516,z),(15.84,u+.516,z+.91),
                        (15.84,u,z+.91)],'82A1A2')
