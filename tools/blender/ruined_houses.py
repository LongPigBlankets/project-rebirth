"""Detached ruins. Metres, Z up, entrance on -Y. Run ./tools/asset-build ruined_house_1 etc."""
from pathlib import Path
from math import cos, sin, pi
import sys


HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export

WALL = "wall_FFFFFF"
BRICK, CLAY, TAN, PALE = "994F37", "B46443", "B0A28C", "D6CEB3"
WOOD, OAK, AGED = "wood_936B47", "wood_B38A5D", "wood_736050"
DARK, IRON, TEAL, GREEN = "302923", "454748", "71958A", "768358"
F = .24
HOUSES = {}


def beam(m,a,b,r,c=WOOD):
    m.post(a,b,r,c,sides=4)


def turn(m, start, x, y, angle):
    for i in range(start,len(m.vertices)):
        u,v,z=m.vertices[i]
        m.vertices[i]=(x+(u-x)*cos(angle)-(v-y)*sin(angle),
                       y+(v-y)*cos(angle)+(u-x)*sin(angle),z)


def floor(m,x,y,w,d,z=0,c=WOOD):
    m.box(x,y,z,w,d,F-.025,'776C60')
    n=round(d/.24) if m.near else 1
    for j in range(n):
        m.box(x,y-d/2+(j+.5)*d/n,z+F-.026,w-.01,d/n-.008,.026,
              m.rng.choice([OAK,WOOD,'wood_936D4D','wood_987753']) if c==WOOD and m.near else c)


def door(m,x,y,z=F,c=GREEN):
    # Door leaf in an open frame.
    for s in [-1,1]:
        m.box(x+s*.547,y,z,.09,.24,2.16,TAN)
    m.box(x,y,z+2.12,1.2,.245,.105,PALE)
    i=len(m.vertices)
    m.box(x,y,z,.99,.078,2.1,c)
    if not m.far:
        for h in [.14,1.06]:
            for s in [-1,1]:
                m.box(x+s*.211,y-.047,z+h,.32,.024,.78,c)
        m.box(x+.37,y-.088,z+1,.1,.1,.055,'BA9250')
    turn(m,i,x-.48,y,.39)
    m.box(x,y-.36,z-.20,1.42,.69,.20,TAN,.03)


def window(m,x,y,z,w,h,c=PALE,cols=3):
    for t in [0,h]:
        m.box(x,y,z+t-.046,w+.13,.19,.092,c)
    for i in range(cols+1):
        if m.far and i not in (0,cols): continue
        m.box(x-w/2+i*w/cols,y,z,.065,.107,h,c)
    if m.far: return
    m.box(x,y,z+h*.64,w,.118,.056,c)
    m.box(x,y,z-.131,w+.25,.32,.098,TAN)
    for i in range(cols):
        a=x-w/2+i*w/cols
        b=a+w/cols
        if m.near:
            m.poly([(a,y,z),(b,y,z),(b,y,z+h*.21),(.5*(a+b),y,z+.075),
                    (a,y,z+h*m.rng.uniform(.14,.55))],"78817A")
        if i%2==0:
            m.poly([(a,y,z+h*.65),(b,y,z+h*.65),(b,y,z+h),(a,y,z+h)],'8B9389')


def rubble(m,x,y,rx,ry,z=F,n=18,colours=(BRICK,CLAY,'8C573F',TAN)):
    for j in range(n if m.near else n//3 if not m.far else 2):
        a=m.rng.random()*2*pi
        d=m.rng.random()
        u,v=x+rx*d*cos(a),y+ry*d*sin(a)
        i=len(m.vertices)
        m.box(u,v,z,.32,.174,.064+.16*(1-d),m.rng.choice(colours))
        turn(m,i,u,v,2*pi*m.rng.random())


def ivy(m,x,y,h,z=F):
    if m.far: return
    for i in range(165 if m.near else 42):
        t=m.rng.random()
        a=x+.14*sin(11*t)+m.rng.uniform(-.26,.26)
        b=y-m.rng.uniform(.01,.10)
        c=z+.15+(h-.15)*t
        r=m.rng.uniform(.06,.145) if m.near else .165
        m.poly([(a-r,b,c),(a,b-.04,c-r*1.43),(a+r,b,c+.025),(a,b+.014,c+r)],
               m.rng.choice(['707831','8E9B46','565F24','464F22','919B37']))


def seat(m,x,y,z,w,c):
    m.box(x,y,z,w,.91,.33,'68533E',.08)
    m.box(x,y+.368,z+.25,w,.24,.82,c,.09)
    m.box(x,y-.055,z+.31,w-.16,.68,.19,c,.07)
    for s in [-1,1]:
        m.box(x+s*(w/2-.09),y,z+.23,.19,.89,.48,c,.065)
    if m.near:
        for i in range(4):
            m.box(x-w*.33+i*w*.22,y+.24,z+.84,.034,.026,.034,'714936')


def kitchen(m,x,y,z,w=2.8):
    m.box(x,y,z,w,.64,.86,TEAL)
    m.box(x,y,z+.86,w+.06,.69,.066,PALE,.022)
    if m.far: return
    m.box(x,y-.1,z+.928,.83,.5,.04,IRON)
    if m.near:
        for i in range(5):
            a=x+(i-2)*w/5
            m.box(a,y-.334,z+.09,w/5-.022,.049,.725,'829C87',.014)
            m.box(a+.14,y-.378,z+.68,.08,.043,.039,DARK)
        beam(m,(x,y+.18,z+.924),(x,y+.18,z+1.25),.038,IRON)
        beam(m,(x,y+.18,z+1.23),(x,y-.07,z+1.23),.04,IRON)


def roof_tiles(m,x0,x1,y0,y1,profile,colors,broken=False):
    """Overlapping courses terminate on irregular battens at the failure edge."""
    n=round((y1-y0)/.325) if not m.far else 2
    for j in range(n):
        a=y0+j*(y1-y0)/n
        b=a+(y1-y0)/n
        end=x1-(.21*((j*7+3)%4) if broken and not m.far else 0)
        m.slab(x0,end,a,b,profile,.115,colors[j%len(colors)])
        if m.near:
            k=round((end-x0)/.29)
            for i in range(k):
                u=x0+i*(end-x0)/k
                v=u+(end-x0)/k-.012
                m.poly([(s,t,profile(s,t)+p) for s,t,p in
                        [(u,a,.044),(v,a,.044),(v,b-.012,.008),(u,b-.012,.008)]],
                       m.rng.choice(colors))


def bottles(m,x,y,z):
    for i in range(3):
        a=x+i*.18
        m.post((a,y,z),(a,y,z+.28),.078,'4C7267',sides=6)
        if not m.far:
            m.post((a,y,z+.28),(a,y,z+.39),.036,'84916A',sides=6)


def bungalow(m):
    from bungalow_detail import hearth,roof
    render='plaster_FFFFFF'
    floor(m,0,.18,9.38,6.84)
    # Left front, recessed timber door, and through wall carrying the gable.
    for x,w in [(-4.27,.82),(-1.95,1.02),(-.34,.24)]:
        m.box(x,-3.107,F,w,.24,2.76,render)
    m.box(-3.16,-3.107,F,1.4,.24,.81,render)
    m.box(-3.16,-3.107,2.52,1.4,.24,.48,render)
    window(m,-3.16,-3.111,1.05,1.4,1.47)
    m.box(-.95,-3.107,2.405,1.2,.24,.595,render)
    door(m,-.914,-3.11,c='637251')
    if not m.far:
        m.box(-3.16,-3.286,.89,1.78,.35,.124,'concrete_DCCBA8',.025)
        m.box(-.917,-3.304,2.43,1.42,.18,.115,WOOD)
        m.box(-.92,-3.718,.045,1.53,.446,.1,'concrete_B6B59A',.043)
        for x in (-3.854,-2.46,-1.535,-.32):
            m.box(x,-3.25,1.03 if x<-2 else .22,.087,.114,1.58 if x<-2 else 2.22,AGED)
    m.box(-4.56,.236,F,.24,6.48,2.76,render)
    m.box(-.31,-1.35,F,.21,3.56,2.76,render)
    # A true opening behind the kitchen, with a shattered return pane.
    m.box(-1.295,3.47,F,6.77,.24,2.76,render)
    m.box(4.355,3.47,F,.65,.24,2.76,render)
    m.box(3.06,3.47,F,1.94,.24,1.15,render)
    m.box(3.06,3.47,2.52,1.94,.24,.48,render)
    # The hearth backs onto the kitchen partition.
    m.box(.46,.43,F,2.25,.23,2.76,render)
    m.box(3.675,.43,F,2,.23,1.36,render)
    # The fractured lintel ends on a stripped timber doorpost.
    m.box(2.126,.43,2.43,1.13,.23,.35,render)
    m.box(2.66,.43,1.47,.137,.235,1.06,AGED)
    m.box(2.13,.43,2.33,1.31,.25,.12,WOOD)
    if not m.far:
        m.box(1.72,.43,2.77,.43,.245,.17,'brick_A35D38')
        m.box(2.43,.43,2.77,.48,.245,.103,'brick_9E6D4B')
    m.box(4.55,2.03,F,.24,2.83,2.71,render)
    side_wall=[.53,.4,.28,.41,.48,.31,.33,.67,1.14,1.84]
    front_wall=[.91,.56,.28,.12,.1,.14,.17,.31,.56]
    for i,h in enumerate(side_wall):
        m.box(4.55,-3.04+i*.385,F,.24,.387,h,render)
    for i,h in enumerate(front_wall):
        m.box(.058+i*.51,-3.096,F,.509,.25,h,render)
    kitchen(m,3.04,2.99,F,2.63)
    window(m,3.06,3.216,1.39,1.94,1.13,TEAL)
    hearth(m)
    roof(m)
    for x in [-4.56,-.31]:
        for y in [-3.19,3.53]:
            m.poly([(x,y,2.99),(x,.17,2.99),(x,.17,5.075)],render)
    if m.near:
        for i,h in enumerate(side_wall):
            y=-3.04+i*.385
            m.box(4.55,y,F+h,.252,.365,.106,'brick_B27659',.027)
            if i>6:
                m.box(4.55,y+.069,F+h+.11,.246,.199,.112,'brick_A66042',.019)
        for i,h in enumerate(front_wall):
            for j in [-1,1]:
                m.box(.058+i*.51+j*.126,-3.096,F+h,.239,.25,.102,'brick_985736',.026)
        # Fallen battens, slivers of tile and a chipped stone threshold.
        beam(m,(.66,-2.86,.32),(1.79,-2.67,.37),.066,AGED)
        beam(m,(2.44,-3.33,.23),(3.65,-2.71,.54),.082,OAK)
        for x,y in [(.32,-2.59),(2.58,-1.72),(3.26,-.69),(-1.43,-3.61)]:
            for k in range(11):
                u=x+m.rng.uniform(-.23,.23)
                v=y+m.rng.uniform(-.19,.19)
                mark=len(m.vertices)
                m.box(u,v,.241 if y>-3 else .13,.05+k*.012,.045,.031+k*.004,
                      m.rng.choice(['clay_BA6D41','735D49','87865D','6F6F43']))
                turn(m,mark,u,v,k*1.04)
        rubble(m,3.08,-.93,.65,.43,n=12,colours=('brick_A46243','86765C','brick_9E6D53'))
    rubble(m,2.77,-2.91,1.27,.26)
    beam(m,(3.99,.35,1.26),(2.94,-2.71,.34),.115,WOOD)
    beam(m,(4.07,.26,1.21),(3.82,-2.05,.34),.102,OAK)


def bungalow_loot(m):
    start=len(m.vertices)
    seat(m,.345,-1.21,F,1.01,'796C3B')
    if m.near:
        for x in (-.073,.76):
            m.box(x,-1.25,F+.7,.18,.74,.073,'52462C',.055)
        m.box(.345,-1.24,F+.323,.69,.629,.197,'887B48',.06)
        for x in (.08,.32,.58):
            m.box(x,-.969,F+.76,.037,.04,.039,'3B3024')
    turn(m,start,.345,-1.21,.26)
    m.box(1.75,-1.69,F,1.36,1.63,.024,'744133')
    if not m.far:
        m.box(1.75,-1.69,F+.024,1.22,1.47,.01,'95744C')
        m.box(1.75,-1.69,F+.034,1.11,1.36,.01,'754338')
        if m.near:
            for k in range(5):
                m.box(1.75,-2.29+.29*k,F+.045,.21,.21,.007,'9F754D',.079)
    bottles(m,2.16,2.89,F+.93)
    for i in range(5):
        m.box(3.91,-1.94,F+.079*i,.43,.53,.077,'clay_BE7650' if i%2 else 'clay_A85B37')


HOUSES[1] = ((5,4,6.3),bungalow,bungalow_loot)


def bed(m):
    m.box(1.54,1.28,3.11,1.62,2.21,.31,WOOD)
    m.box(1.54,1.28,3.42,1.58,2.19,.24,'C5AC82',.104)
    m.box(1.54,.94,3.65,1.61,1.51,.12,'836754',.051)
    for x in [1.18,1.9]:
        m.box(x,2,3.64,.62,.52,.176,PALE,.093)
    if not m.far:
        for x in (.72,2.36):
            m.box(x,2.37,3.11,.072,.091,1.19,AGED)
            m.box(x,.18,3.11,.09,.089,.86,WOOD)
        for i in range(10):
            m.box(.8+.16*i,2.37,3.63,.067,.068,.55,OAK)
        m.box(1.54,2.37,4.18,1.69,.113,.078,WOOD)
        m.box(1.54,.18,3.88,1.69,.11,.082,WOOD)
        m.box(1.43,.156,3.41,.702,.13,.389,'cloth_907762')
    # Neatly folded clothing left on the bed.
    for i,c in enumerate(['61727D','947756','536774']):
        m.box(1.90,.56,3.77+i*.08,.65,.41,.082,c,.042)
    for j in range(3):
        for k in range(3):
            m.box(2.25+k*.33,-2.69,F+j*.144,.312,.217,.14,BRICK)


def brick_house(m):
    from home_detail import brick_trim, tile_course
    from random import Random
    slates=Random(219)
    floor(m,0,.35,7.22,6.44)
    floor(m,-1.55,.35,4.05,6.42,2.87)
    floor(m,2.01,1.73,3.11,3.62,2.87)
    m.box(-3.47,.35,F,.23,6.38,5.58,'934F37')
    m.box(0,3.44,F,7.18,.215,5.58,WALL)
    m.box(3.476,1.96,F,.23,2.96,5.58,'9F5036')
    m.box(.34,.53,F,.22,5.71,5.58,WALL)
    m.box(-3.17,-2.72,F,.84,.23,5.58,BRICK)
    m.box(-.85,-2.72,F,.35,.23,5.58,BRICK)
    m.box(-.142,-2.72,2.41,1.16,.23,1.24,BRICK)
    m.box(-.142,-2.72,5.13,1.16,.23,.69,BRICK)
    window(m,-.12,-2.72,3.65,1.11,1.48,PALE,2)
    door(m,-.12,-2.72)
    # Faceted bay, with angled returns on both storeys.
    for z in [F,3.11]:
        for x,y,w,a in [(-2.78,-3.02,.81,-.91),(-1.9,-3.34,1.29,0),(-1.02,-3.02,.81,.91)]:
            i=len(m.vertices)
            m.box(x,y,z,w,.19,.70,BRICK)
            window(m,x,y,z+.7,w,1.64,PALE,2 if w>1 else 1)
            m.box(x,y,z+2.34,w,.2,.38,BRICK)
            turn(m,i,x,y,a)
    m.box(-1.9,-3.04,0,2.49,.90,.24,TAN,.17)
    m.box(-1.9,-3.04,2.943,2.49,.90,.172,TAN,.17)
    m.box(-1.9,-3.04,5.818,2.55,.94,.16,IRON,.20)
    for i in range(6):
        m.box(3.466,.235-i*.51,F,.229,.51,[4.15,2.53,1.83,1.08,.65,.31][i],BRICK)
    for j in range(15 if not m.far else 6):
        n=15 if not m.far else 6
        m.box(1.25,-2.43+(j+.5)*2.41/n,F+j*2.87/n,1.21,2.41/n,.19 if not m.far else .48,OAK)
    beam(m,(1.88,-2.44,.38),(1.88,-.048,3.05),.109,WOOD)
    beam(m,(1.88,-2.44,1.21),(1.88,-.048,3.94),.071,OAK)
    if not m.far:
        for j in range(8):
            m.box(1.88,-2.42+j*.338,.35+j*.38,.062,.062,.93,WOOD)
        for k in range(4):
            beam(m,(.85+k*.69,-.58+(k%2)*.26,2.962),(.85+k*.69,.58,2.962),.1,OAK)
    for x in [-3.18,3.15]:
        m.box(x,2.75,5.72,.54,.98,2.56,BRICK)
        m.box(x,2.75,8.19,.69,1.16,.18,TAN)
        for y in [2.54,2.96]:
            m.post((x,y,8.37),(x,y,8.75),.156,CLAY)
            if not m.far: m.post((x,y,8.75),(x,y,8.77),.114,DARK)
    # Truncated hip planes around a split in the front slope.
    colors=['535555','5C5A56','484B4E','6F6862','5C6061']
    for side in [-1,1]:
        for axis in [0,1]:
            n=12 if m.near else 5 if not m.far else 2
            for j in range(n):
                a,b=j/n,(j+1)/n
                def edge(t):
                    u=3.83-3.26*t
                    v=3.39*(1-t)
                    if axis:
                        return [(side*u,.36-(v if side<0 else v*.19),5.92+2*t),(side*u,.36+v,5.92+2*t)]
                    end=u if side>0 else min(u,.37+(j%3)*.26)
                    return [(-u,.36+side*v,5.92+t*2),(end,.36+side*v,5.92+t*2)]
                if m.near and b<1:
                    tile_course(m,edge(a),edge(b),-1 if (side<0)==bool(axis) else 1,colors,slates)
                line=edge(a)+edge(b)[::-1]
                if (side<0)==bool(axis): line.reverse()
                if axis and b==1: line=line[:3] if side>0 else line[1:]
                m.solid([[(x,y,z+s) for x,y,z in line] for s in [-.132,0]],colors[j%5])
    for j in range(2):
        x=.61+j*.89
        beam(m,(x,-2.91,5.79),(x,.36-(x-.56)*1.039,7.83-(x-.56)*.614),.113,OAK)
    beam(m,(.28,-2.84,5.79),(3.67,-2.84,5.79),.128,WOOD)
    beam(m,(3.55,-2.76,5.76),(3.55,.68,5.76),.123,WOOD)
    # Retain the corner pier below the surviving eaves.
    m.box(3.47,-2.704,F,.27,.27,5.55,BRICK)
    brick_trim(m)
    rubble(m,2.78,-1.63,.62,1.04,n=39)
    rubble(m,2.72,.44,.49,.31,3.11)


HOUSES[2] = ((4,4,8.8),brick_house,bed)


def ranch(m):
    floor(m,0,1.67,11.34,3.9)
    floor(m,-3.03,-1.92,5.28,3.28)
    m.box(0,3.49,F,11.31,.23,2.67,'B09A6A')
    m.box(-5.54,.025,F,.22,7.11,2.67,'AC8B5F')
    m.box(5.54,1.64,F,.22,3.71,2.67,'B9A070')
    m.box(-3.02,.44,F,5.12,.22,2.62,'938C63')
    m.box(-.495,.137,F,.24,3.19,2.64,WALL)
    m.box(-.09,-.15,F,.62,.235,2.66,'747345')
    door(m,.79,-.16,c="wood_83896B")
    m.box(.79,-.154,2.41,1.18,.24,.48,'6D7151')
    m.box(1.67,-.15,F,.61,.23,2.65,'747345')
    m.box(3.54,-.15,F,3.21,.23,.91,'A88C5F')
    m.box(3.54,-.15,2.44,3.21,.23,.48,'71784A')
    m.box(5.39,-.15,F,.5,.23,2.67,'B99F70')
    window(m,3.55,-.15,1.15,3.16,1.29,PALE,5)
    from home_detail import ranch_detail
    ranch_detail(m)
    m.box(-.03,2.53,2.94,.96,.72,1.44,'BA9866')
    m.box(-.03,2.53,4.34,1.09,.88,.154,TAN)
    m.post((0,2.53,4.49),(0,2.53,4.88),.145,BRICK)
    for j in range(9):
        m.box(-5.271+j*.565,-3.40,F,.567,.26,[.94,.76,.67,.6,.61,.44,.22,.12,.08][j],'AC895D')
    # Planter on the return, porch with an unobstructed approach.
    m.box(3.42,-.764,0,2.8,.79,.48,'AD8354')
    m.box(3.42,-.764,.46,2.87,.86,.04,'BB9867')
    m.box(3.42,-.764,.48,2.61,.66,.026,'4E4033')
    seat(m,-3.67,-1.13,F,2.38,'BA8B48')
    rubble(m,-1.465,-2.94,.73,.39)
    beam(m,(-.46,-1.47,2.33),(-2.27,-2.702,.34),.125,AGED)



def ranch_loot(m):
    for i in range(4):
        m.box(-3.56,-2.546,F+i*.099,2.14,.39,.096,OAK if i%2 else WOOD)
    m.box(-1.98,-1.92,F,.82,.68,.35,WOOD)
    for i in range(3):
        for j in range(2):
            a,b=-2.249+i*.268,-2.06+j*.27
            m.post((a,b,.59),(a,b,.88),.116,['A34A32','AA873C','808545'][i])
            m.post((a,b,.88),(a,b,.91),.12,'BCB6A4')


HOUSES[3] = ((6,4,4.92),ranch,ranch_loot)


def eco(m):
    floor(m,0,.57,7.05,5.94)
    floor(m,0,2.04,6.75,2.84,2.94)
    from home_detail import gable_detail
    gable_detail(m)
    def pitch(x,y): return 8.02-1.014*abs(x)
    m.box(0,3.42,F,7.02,.19,4.05,WALL)
    for s in [-1,1]:
        if s<0:
            m.box(s*3.412,.539,F,.214,5.82,2.74,WALL)
        else:
            m.box(3.412,-1.737,F,.214,1.265,2.74,WALL)
            m.box(3.412,2.427,F,.214,2.044,2.74,WALL)
            m.box(3.412,.15,F,.214,2.51,.93,WALL)
            m.box(3.412,.15,2.51,.214,2.51,.47,WALL)
            start=len(m.vertices)
            window(m,3.412,.15,1.17,2.51,1.34,IRON)
            turn(m,start,3.412,.15,pi/2)
        m.box(s*3.412,.539,2.98,.21,5.82,1.31,AGED)
        beam(m,(0,-2.61,8.01),(s*3.737,-2.61,4.21),.145,OAK)
        beam(m,(0,3.48,8.01),(s*3.525,3.48,4.42),.137,WOOD)
        if m.near:
            for j in range(33):
                m.box(s*3.532,-2.28+j*.176,2.98,.053,.164,1.37,
                      m.rng.choice([AGED,'wood_968678','wood_877462']))
        n=11 if not m.far else 4
        for j in range(n):
            a,b=sorted((3.74*j*s/n,3.74*(j+1)*s/n))
            end=3.686
            if s>0 and j>=n*.44:
                end=(2.49,1.97,2.15,1.74,1.37,.66)[j-5] if n==11 else 1.9
            m.slab(a,b,-2.687,end,pitch,.164,'45494D' if j%2 else '505052')
            if not m.far:
                # Standing seams run from the ridge down to the eaves.
                for k in range(12 if m.near else 6):
                    y=-2.63+k*(.555 if m.near else 1.11)
                    if y<end:
                        beam(m,(a,y,pitch(a,0)+.021),(b,y,pitch(b,0)+.021),.021,'iron_4E4B48')
    if not m.far:
        for y in [2.16,2.78,3.32]:
            beam(m,(1.16,y,6.64),(3.5,y,4.26),.107,OAK)
    m.poly([(-3.49,3.425,4.29),(0,3.425,7.98),(3.49,3.425,4.29)],AGED)
    # Cedar around the entry. Tall broken glazed facade opens onto the staircase.
    m.box(-3.19,-2.305,F,.61,.21,2.74,WALL)
    door(m,-2.31,-2.31,c=OAK)
    m.box(-1.53,-2.305,F,.43,.21,2.74,WALL)
    m.box(-2.41,-2.305,2.41,2.19,.21,.565,WALL)
    m.box(-2.41,-2.61,2.50,2.31,.92,.12,TAN)
    m.slab(-3.485,-1.31,-2.411,-2.214,pitch,0.14,AGED)
    m.box(-2.395,-2.305,2.973,2.17,.19,1.367,AGED)
    if m.near:
        for j in range(13):
            x=-3.39+j*.162
            m.box(x,-2.414,2.97,.147,.036,pitch(x,0)-3.08,m.rng.choice([AGED,WOOD,'wood_968678']))
    m.poly([(-3.48,-2.4,4.34),(-1.31,-2.4,4.34),(-1.31,-2.4,6.58)],AGED)
    for x in [-1.28,0,1.19,2.35,3.39]:
        m.box(x,-2.31,F,.099,.14,pitch(x,0)-.39,IRON)
    for h,w in [(3.14,4.71),(4.29,4.71),(5.77,3.35)]:
        m.box(-1.28+w/2,-2.31,h,w,.14,.10,IRON)
    if not m.far:
        for x,w,h in [(-1.26,1.23,4.38),(0,1.17,5.86),(1.21,1.12,3.23),(2.38,1,3.23)]:
            m.poly([(x,-2.31,h),(x+w,-2.31,h),(x+w,-2.31,h+.22),
                    (x+.34,-2.31,h+.11),(x,-2.31,h+.92)],'809492')
    kitchen(m,1.91,2.93,F)
    for j in range(12 if not m.far else 5):
        n=12 if not m.far else 5
        m.box(-.72,-1.83+j*2.53/n,F+j*2.94/n,.93,2.55/n,2.94/n,OAK)
    beam(m,(-.24,-1.9,1.24),(-.24,.62,4.12),.053,IRON)
    for j in range(5):
        m.box(-.24,-1.89+j*.625,.37+j*.723,.05,.05,.93,IRON)
        m.box(-.18+j*.85,.65,3.17,.05,.05,.94,IRON)
    beam(m,(-.22,.65,4.11),(3.36,.65,4.11),.051,IRON)
    rubble(m,2.64,-1.71,.52,.32,colours=(IRON,AGED,'777D78'))
    beam(m,(2.38,-2.33,.39),(3.13,-3.53,.124),.094,AGED)


def solar_loot(m):
    # The damaged array comes down with the battery and recoverable wire.
    def slope(x,y): return 8.17-1.014*x
    for j in range(3):
        a=-1.85+j*1.13
        m.slab(.61,2.24,a,a+1.115,slope,.133,'929DA2')
        m.slab(.64,2.21,a+.03,a+1.085,lambda x,y: slope(x,y)+.015,.014,'2C4059')
        if not m.far:
            for k in range(1,7):
                x=.64+k*.225
                beam(m,(x,a+.04,slope(x,0)+.018),(x,a+1.07,slope(x,0)+.018),.011,'83919B')
            for k in range(1,5):
                y=a+.03+k*.211
                beam(m,(.64,y,slope(.64,0)+.018),(2.21,y,slope(2.21,0)+.018),.009,'929FA5')
    if m.near:
        for x,y in [(.72,-.51),(1.27,.21),(2,-.49),(1.74,-.71)]:
            a,b=1.49,-.25
            for i in range(1,5):
                u=1.49+(x-1.49)*i/4
                v=-.25+(y+.25)*i/4+(.047 if i%2 else 0)
                beam(m,(a,b,slope(a,0)+.03),(u,v,slope(u,0)+.03),.009,PALE)
                a,b=u,v
    start=len(m.vertices)
    m.box(1.38,-1.31,F,1.01,.61,.72,'4B5459',.06)
    m.box(1.38,-1.31,.96,1.04,.64,.11,'B6B4AB',.04)
    for x,c in [(1.04,BRICK),(1.72,DARK)]:
        m.post((x,-1.39,1.06),(x,-1.39,1.18),.073,c)


    if m.near:
        for i in range(7):
            m.box(1.38,-1.634,.38+i*.065,.665,.032,.018,IRON)
        for x,dx in [(1.04,.15),(1.72,.08)]:
            for a,b in [((x,-1.39,1.18),(x+dx,-1.01,1.31)),((x+dx,-1.01,1.31),(x+dx,-.87,.32))]:
                m.rod(a,b,.023,DARK)
    turn(m,start,1.38,-1.31,-.19)
    for i in range(start,len(m.vertices)):
        x,y,z=m.vertices[i]
        m.vertices[i]=(x+1.29,y+1.87,z)


HOUSES[4] = ((4,4,8.3),eco,solar_loot)


def villa(m):
    stone='C8C1B2'
    floor(m,0,.65,11.45,7.67,c='AFA79A')
    # Left core and a set-back upper floor. The broken terrace spans the lounge.
    m.box(-5.59,.66,F,.26,7.62,3.09,stone)
    m.box(0,4.31,F,11.4,.28,6.19,WALL)
    m.box(5.56,2.78,F,.28,2.99,6.19,stone)
    m.box(-4.86,-3.04,F,1.69,.28,3.09,stone)
    m.box(-2.05,-3.04,F,1.81,.28,3.09,stone)
    door(m,-3.56,-3.03,c=WOOD)
    m.box(-3.56,-3.04,2.401,1.17,.28,.93,stone)
    m.box(-1.49,.56,F,.36,7.25,3.09,WALL)
    m.box(-4.88,-3.19,.95,.62,.043,1.58,IRON)
    window(m,-4.88,-3.23,.95,.62,1.58,IRON,1)
    m.box(-2.15,.65,3.31,7.16,7.74,.29,stone)
    m.box(3.57,2.79,3.31,4.29,3.46,.29,stone)
    m.box(-5.02,2.12,3.58,.28,4.72,2.87,WALL)
    m.box(-4.32,-.09,3.58,1.36,.26,2.88,stone)
    for x in [-3.62,-2.01,-.4,1.21]:
        m.box(x,-.118,3.6,.107,.134,2.854,IRON)
    m.box(1.27,1.78,3.59,.36,3.68,2.92,IRON)
    m.box(-1.88,2.12,6.43,6.94,5.05,.32,stone)
    m.box(3.68,2.74,6.43,4.18,3.81,.32,stone)
    for x,y,w,d in [(-1.88,2.12,6.94,5.05),(3.68,2.74,4.18,3.81)]:
        m.box(x,y,6.75,w-.21,d-.21,.018,'77716A')
        for s in [-1,1]:
            m.box(x,y+s*(d/2-.051),6.75,w,.1,.176,stone)
            m.box(x+s*(w/2-.051),y,6.75,.1,d,.176,stone)
    # A concrete slab hanging from the remaining facade and a fallen fragment.
    edge=[(1.43,-.77),(2.03,-.94),(2.19,-1.26),(2.64,-1.13),(2.71,-1.71),
          (3.31,-1.62),(3.62,-2.31),(4.43,-2.69),(4.84,-2.61),(4.84,1.04),(1.43,1.04)]
    m.solid([[(x,y,3.56-(x-1.43)*.858+dz) for x,y in edge]
             for dz in [-.25,0]],'A39785')
    from home_detail import villa_detail
    villa_detail(m,edge)
    for j in range(6):
        x=-5.39+j*1.294
        m.box(x,-2.97,3.59,.053,.054,.94,IRON)
        if j<4 and not m.far:
            m.poly([(x,-2.97,3.62),(x+1.26,-2.97,3.62),(x+1.26,-2.97,4.51),
                    (x+(.33,.89,.18,.76)[j],-2.97,(4.31,3.89,4.42,4.18)[j]),(x,-2.97,4.51)],'849490')
    beam(m,(-5.37,-2.97,4.54),(.98,-2.97,4.54),.038,IRON)
    if not m.far:
        for x in [2.12,2.68,3.71,4.33]:
            m.box(x,.85,6.29,.153,.24,.145,TAN)
            beam(m,(x,.83,6.31),(x+.31,.41,5.74),.026,'875439')
        rubble(m,2.83,-2.51,.86,.46,n=32,colours=(TAN,PALE,'847E75',stone))
    seat(m,-1.27,.99,3.6,2.4,'AA9074')
    kitchen(m,.29,3.796,F)
    m.box(.09,-.78,F,2.13,.84,.93,AGED)
    m.box(.09,-.78,1.17,2.27,.97,.078,stone)
    for x in [-.42,.55]:
        m.post((x,-1.68,F),(x,-1.68,.91),.058,IRON)
        m.post((x,-1.68,.91),(x,-1.68,1.02),.247,OAK)
    rubble(m,4.33,-2.14,1.17,.913,n=39,colours=(TAN,PALE,'847E75',stone))


def villa_loot(m):
    # Loose window fittings and the home's electrical cabinet.
    m.box(-2.04,-3.324,.25,1.01,.28,1.6,IRON,.045)
    for i in range(3):
        m.box(-2.04,-3.49,.36+i*.44,.87,.083,.362,'BBB8A9')
        if not m.far:
            for j in range(4):
                m.box(-2.31+j*.18,-3.55,.48+i*.44,.12,.072,.15,TEAL if j else BRICK)
    for j in range(3):
        m.box(1.1,-2.72,F+j*.091,1.25,.26,.089,'B7B2A7')
        m.box(1.39,-2.872,F+j*.091,.31,.074,.052,IRON)


HOUSES[5] = ((6,5,7.55),villa,villa_loot)

if __name__ == '__main__':
    name=sys.argv[sys.argv.index('--kind')+1]
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    from house_growth import BUILDERS
    number=int(name.split('_')[-1])
    bounds,shell,loot=HOUSES[number]
    if number==1:
        from bungalow_finish import BungalowFinish
        surfaces=BungalowFinish(out)
    else:
        from home_finish import HomeFinish
        surfaces=HomeFinish(number,shell)
    export(root,out,name,'House','Shell',shell,bounds,wood=True,lamps=False,
           surfaces=surfaces,tint_all=True,parts=[('Salvage',(0,0,0),loot)],growth=BUILDERS[number]())
