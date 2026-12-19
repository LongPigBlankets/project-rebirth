"""Southwest office row. The civic office, courtyard headquarters and curtain wall tower."""
import sys
from pathlib import Path
from math import sin, cos, pi, atan2, hypot
from random import Random

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from supermarkets import RetailFinish, Growth, paving, brick_pile, blast_group, remnants
from ruined_warehouses import F, IRON, BLACK, RUST, STONE, EDGE, BRICK, PINE, beam, turn, rubble
from tower_detail import block_pile
from factory_ruins import heap

# Half dimensions in metres, floors, storey height
TYPES={'municipal_office':(8,7,3,3.32),'headquarters':(12,9,6,3.52),'office_tower':(9,8,12,3.36)}
FRAME='alloy_BAB7AD'
FELT='felt_79736B'
DUST=[STONE,EDGE,'887C69','59544B','A09784',IRON]
GLASS=[['565A54','403E38','65655A','707365'],['463C33','60554A','746151','3A3837'],['457282','478695','4D7580','396474','6995A0']]


def local(m,a,b,fn):
    x,y=a
    start=len(m.vertices)
    fn(hypot(b[0]-x,b[1]-y))
    turn(m,start,0,0,atan2(b[1]-y,b[0]-x))
    for i in range(start,len(m.vertices)):
        u,v,z=m.vertices[i]
        m.vertices[i]=(u+x,v+y,z)


def ribbon(m,kind,floor,z,h,length,face,broken,seed):
    rng=Random(seed)
    pitch=(1.48,1.85,1.61)[kind]
    n=max(1,round(length/(pitch*(3.2 if m.far else 1))))
    w=length/n
    steel=FRAME if kind==2 else IRON
    for j in range(n):
        t=(j+.5)/n
        x=length*t
        if broken(t):
            if m.near and rng.random()<.34:
                beam(m,(x,0,z+h-.22),(x+.13,-.23,z+h-1.38),.037,steel)
            continue
        hole=rng.random()<(.1 if face==0 else .055)
        base=(.86,.62,.03)[kind]
        span=h-base-(.54 if kind==0 else .29)
        if kind<2:
            m.box(x,0,z,w,.29,base,BRICK if not kind else STONE)
            m.box(x,0,z+h-.49,w,.31,.31,EDGE)
            if not m.far: m.box(x,-.06,z+base-.09,w,.39,.09,EDGE)
        else:
            m.box(x,0,z+h-.53,w,.16,.56,'glass_41646D')
        if not hole:
            m.box(x,-.04,z+base,w-.034,.067,span,'glass_'+rng.choice(GLASS[kind]))
        elif not m.far:
            for a in [-1,1]:
                p=x+a*(w/2-.025)
                m.poly([(p,-.06,z+base),(p,-.06,z+base+span*rng.uniform(.2,.92)),
                        (p-a*.16,-.06,z+base+.31),(p-a*w*.34,-.06,z+base)],'glass_658284')
        if not m.far or kind==2:
            m.box(j*w,-.101,z,.068,.125,h,steel)
            if not m.far:
                m.box(x,-.109,z+h-.51,w,.067,.052,steel)
                if kind!=2: m.box(x,-.125,z+base+span*.75,w,.071,.045,IRON)
        if kind==1:
            m.box(j*w,-.25,z,.26,.64,h,EDGE,.03)
            if m.near: m.box(j*w,-.57,z+.01,.155,.024,h-.02,'D9CCAC')
        if not kind and (j%3==0 or j==n-1):
            m.box(j*w,-.03,z,.33,.32,h,BRICK)
        if m.near and not hole and rng.random()<.3:
            for k in range(rng.randint(2,7)):
                m.box(x,-.086,z+base+span-.09-.083*k,w-.13,.022,.06,'887D67')


def office(m,x,y,z,index):
    start=len(m.vertices)
    col=['paint_657978','paint_75786C','paint_73645E'][index%3]
    m.box(x,y,z+.71,1.58,.74,.075,PINE)
    for dx in [-.66,.66]: m.box(x+dx,y,z,.087,.63,.71,col)
    m.box(x+.14,y,z+.79,.28,.22,.14,IRON)
    m.box(x+.14,y,z+.92,.59,.14,.39,BLACK)
    if m.near:
        m.box(x+.14,y-.074,z+.96,.49,.022,.31,'glass_466168')
        m.box(x-.36,y-.17,z+.79,.38,.26,.046,'D9CCB1')
        m.box(x,y+.39,z,1.85,.067,1.29,col)
        m.box(x-.61,y+.39,z, .06,1.2,1.31,col)
        m.rod((x,y-.69,z),(x,y-.69,z+.44),.056,IRON)
        m.box(x,y-.69,z+.44,.45,.46,.07,col)
        m.box(x,y-.91,z+.46,.43,.066,.45,col)
    turn(m,start,x,y,.19*sin(index))


def supplies(m,x,y,z,i,j):
    x+=(j-2)*.72
    if j<3:
        h=(1.37,1.11,1.48)[j]
        m.box(x,y,z,.61,.54,h,'paint_7A7C6C',.017)
        if m.near:
            for k in range(4):
                m.box(x,y-.28,z+.03+k*h/4,.55,.052,h/4-.044,'paint_999886')
                m.box(x,y-.317,z+.17+k*h/4,.23,.05,.052,IRON)
    else:
        m.box(x,y,z,.58,.62,.68,IRON)
        m.box(x,y,z+.7,.52,.53,.56,'paint_B4AE9A')
        m.box(x,y-.27,z+.74,.42,.047,.41,'glass_253537')
        if m.near:
            for k in range(7): m.box(x,y-.32,z+.06+k*.079,.53,.033,.032,BLACK)


def roof_plant(m,x,y,z,kind):
    if kind==0:
        for a in [-.72,.72]:
            for b in [-.72,.72]: m.box(x+a,y+b,z,.1,.1,1.33,RUST)
            beam(m,(x+a,y-.72,z),(x+a,y+.72,z+1.33),.04,IRON)
        m.box(x,y,z+1.28,2.24,2.24,.16,IRON)
        m.rod((x,y,z+1.44),(x,y,z+3.03),1.04,'paint_845B41')
        for dz in [1.53,2.28,2.98]: m.rod((x,y,z+dz),(x,y,z+dz+.076),1.087,IRON)
        m.rod((x,y,z+3.06),(x,y,z+3.17),1.12,STONE)
    else:
        m.box(x,y,z,3.49,2.63,2.01,STONE)
        m.box(x,y,z+2.01,3.74,2.78,.125,EDGE)
        m.box(x-.37,y-1.32,z+.05,1.09,.12,1.88,IRON)
        for i in range(2):
            u=x-3.1-i*2.05
            m.box(u,y,z,1.86,1.64,1.21,FRAME,.046)
            m.rod((u,y,z+1.21),(u,y,z+1.29),.66,BLACK)
            if not m.far:
                for j in range(6):
                    a=j*pi/3
                    beam(m,(u,y,z+1.31),(u+.55*cos(a),y+.55*sin(a),z+1.31),.077,IRON)
                for k in range(10): m.box(u,y-.83,z+.12+.093*k,1.57,.05,.045,IRON)
        for dx in [-1.21,-.37]:
            m.box(x+dx,y-2.21,z+.51,.64,1.82,.56,FRAME)
            m.box(x+dx-2.3,y-3.15,z+.51,5.23,.62,.56,FRAME)
            m.box(x+dx-4.61,y-2.16,z+.51,.62,1.76,.56,FRAME)
            if m.near:
                for i in range(6): m.box(x+dx-.51-.76*i,y-3.15,z+.47,.057,.69,.65,IRON)
        if kind==2:
            m.rod((x+.91,y,z+2.12),(x+.91,y,z+4.84),.059,IRON)
            for k in [-1,1]:
                beam(m,(x+.91,y,z+4.11),(x+.91+k*.61,y,z+4.11),.058,FRAME)
                m.box(x+.91+k*.61,y,z+3.57,.17,.19,1.07,EDGE)


def geometry(m,kind,w,d,floors,h,heavy,part):
    x=w-1.05
    y=-d+2.64
    b=d-1
    glass=kind==2
    lobby=2.46 if kind==1 else 0
    front=y+4.78 if kind==1 else y
    # Plan edge order describes the two returns of the L or the chamfered corner.
    plan=[(-x,y),(x,y),(x,b),(-x,b)]
    if kind==1: plan=[(-x,y),(-2,y),(-2,front),(x,front),(x,b),(-x,b)]
    if glass: plan=[(-x+2.8,y),(x,y),(x,b),(-x,b),(-x,y+2.8)]
    for k in ([part] if part>=0 else []):
        z=F+k*h
        rng=Random(819+17*k+kind)
        scar=(.08+.39*sin((k+1)*pi/(floors+1))+.098*cos(k*4)) if not glass else max(0,.68-abs(k-8)*.145+.07*sin(4*k))
        if heavy: scar+=.18
        if not k: scar*=.52
        cut=scar*(x*1.33 if glass else x*.95)
        if heavy: cut+=.82*k
        if glass: cut=min(cut,2*x-4)
        if kind==1: cut=min(cut,x-3.6)
        # Stepped spalled concrete floor edges, leaving space for the window returns.
        if k:
            start=-x if glass else -x+cut
            end=x-cut if glass else x
            rear=y+max(2.8 if glass else 0,min(3.7,cut*.58))
            full=max(rear,front) if kind==1 else rear
            m.box(0,(b+full)/2,z-.21,2*x,b-full,.21,STONE)
            if kind==1 and full>rear:
                m.box((-x-2)/2,(full+rear)/2,z-.21,x-2,full-rear,.21,STONE)
            if rear>y:
                for i in range(6):
                    v=y+(rear-y)*(i+.5)/6
                    u=start-(start+x)*(i+.3)/6 if not glass else -x+max(0,2.8-(v-y))
                    t=end+(x-end)*(i+.1)/6 if glass else (-2 if kind==1 else x)
                    if glass and cut>0: t-=.26+.21*cos(k*33+i*3.3)
                    if not glass: u+=.31+.28*sin(k*38+i*2.6)
                    if t>u: m.box((u+t)/2,v,z-.21,t-u,(rear-y)/6,.21,EDGE)
                    # Exposed aggregate and strips of dangling wire on the broken face.
                    if (not glass or cut>.3) and not m.far and t-u>.22:
                        edge=t if glass else u
                        m.box(edge,v,z-.24,.24,(rear-y)/6,.13+.17*rng.random(),rng.choice(DUST))
                        if m.near and i%2:
                            beam(m,(edge,v,z-.15),(edge+.06,v-.08,z-.42-.73*rng.random()),.016,RUST)
                    if m.near:
                        dx=t if glass else u
                        if abs(dx)<x-.56:
                            beam(m,(dx,v,z-.1),(dx+(.47 if glass else -.46),v-.17,z-.39),.021,RUST)
        for face,(p,q) in enumerate(zip(plan,plan[1:]+plan[:1])):
            def omit(t):
                u=p[0]+(q[0]-p[0])*t
                v=p[1]+(q[1]-p[1])*t
                if abs(v-front)<.001 and abs(u-lobby)<2.54 and k<(1 if not kind else 2): return True
                if glass: return cut>0 and x-u+.86*(v-y)<cut+1.31
                return u+x+.85*(v-y)<cut+1.39
            local(m,p,q,lambda span:ribbon(m,kind,k,z,h,span,face,omit,k*197+face*7))
        # Continuous core, corner columns and open meeting rooms.
        m.box(x-2.41,b-1.97,z,3.7,3.22,h,STONE)
        for u,v in [(-x+.35,b-.34),(-x+.35,y+4.92),(x-.35,front+4.22),(-1.85,b-.42)]:
            m.box(u,v,z,.46,.46,h,EDGE)
        if not m.far:
            for i in range(3):
                u=(-x+1.76+2.24*i) if not glass else x-1.76-2.24*i
                v=y+max(2.04,min(4.91,cut*.56+1.1))
                if kind==1 and i>1: continue
                if i==0 and cut>3 and k: v=max(v,y+4.48)
                if glass and k>3 and i==1: m.box(u,v,z,1.81,.93,.77,PINE)
                else: office(m,u,v,z,k*8+i)
            if m.near:
                u=x-2 if glass else -x+2
                rubble(m,u,y+2.65,1.15,.62,z,16,DUST)
                for j in range(6):
                    u=x-1.41-rng.random()*2.8 if glass else -x+1.41+rng.random()*2.8
                    beam(m,(u,y+3.86,z+h-.22),(u+.36,y+2.3,z+h-rng.uniform(.51,2.25)),.028,FRAME)
    if part>=0: return
    cut=2.8 if glass else 1.8
    roof=F+h*floors
    if part==-1:
        v=front if kind==1 else y+(min(3.48,cut*.6) if heavy else 0)
        # Follow the chamfer of the curtain wall up to the roof.
        if glass:
            points=[(-x+max(0,2.8-(v-y)),v),(x,v),(x,b),(-x,b),(-x,y+2.8)]
            m.solid([[(u,r,z) for u,r in points] for z in (roof-.24,roof)],FELT)
        else:
            m.box(0,(v+b)/2,roof-.24,2*x,b-v,.24,FELT,.09)
        if not m.far:
            for i in range(3):
                u=-x+1.74+i*1.24
                m.box(u,b-3.75,roof,.91,1.08,.15,IRON)
                m.box(u,b-3.75,roof+.15,.82,.97,.23,'glass_687574')
                if m.near:
                    for j in range(4):
                        m.box(u,b-4.18+.28*j,roof+.38,.86,.032,.036,FRAME)
            for u in [-x+.59,x-.48]:
                m.box(u,b-.92,roof,.27,.36,.97,STONE)
                m.box(u,b-.92,roof+.96,.38,.41,.08,IRON)
        if kind==1 and not heavy: m.box((-x-2)/2,(front+y)/2,roof-.24,x-2,front-y,.24,FELT)
        for p,q in zip(plan,plan[1:]+plan[:1]):
            if heavy and p[1]<front+.2: continue
            local(m,p,q,lambda l:m.box(l/2,0,roof,l,.24,.38,EDGE))
            if glass and not m.far:
                l=hypot(q[0]-p[0],q[1]-p[1])
                for i in range(round(l/2)):
                    t=i/round(l/2)
                    u=p[0]+(q[0]-p[0])*t
                    r=p[1]+(q[1]-p[1])*t
                    m.box(u,r,roof+.38,.05,.05,.61,FRAME)
                beam(m,(*p,roof+.99),(*q,roof+.99),.036,FRAME)
        roof_plant(m,x-2.57,b-2.04,roof,kind)
        return
    # Public entrance, paired doors and cantilevered porch.
    top=3.06 if kind==0 else 5.6
    for i in range(3):
        m.box(lobby,front-1.31+i*.38,.04+i*.094,5.43-i*.2,1.91-i*.24,.103,EDGE)
    for i in [-2,-1,0,1,2]:
        m.box(lobby+i,front+.1,F+.09,.958,.097,top-.14,'glass_365154')
        m.box(lobby+i-.5,front,F+.09,.069,.16,top-.14,FRAME)
    m.box(lobby,front,F+2.43,5.11,.17,.11,FRAME)
    m.box(lobby,front-.84,3.02,5.48,2.14,.18,'glass_639694' if glass else EDGE)
    for i in [-1,1]:
        m.box(lobby+i*2.34,front-1.71,F,.17,.19,2.82,FRAME if glass else STONE)
        m.box(lobby+i*.24,front-.1,F+.8,.047,.067,.53,FRAME)
    rubble(m,x-1.42 if glass else -x+1.43,y-.86,1.34,.82,F,39,DUST)


def build(root,out,key,level):
    kind=list(TYPES).index(key)
    w,d,n,h=TYPES[key]
    floors=n if not level else [2,4,8][kind]
    height=F+floors*h
    x,y,b=w-1.05,-d+2.64,d-1
    parts=[]
    def add(label,fn,*args):
        parts.append((label,(0,0,0),lambda m:fn(m,*args)))
    def shell(m): paving(m,0,0,w*2-.26,d*2-.26,level,compact=True)
    growth=Growth(w,d)
    growth.beds((-x+.71,y-.96,F,.79,.51,.61),(x-.9,y-.62,F,.89,.71,.53),
                (-x+.88,b-.68,F,.7,.58,.63))
    growth.shrubs((-x+.55,y-.81,F,.67),(x-.77,b-.29,F,.79))
    if level==2:
        walls=[((-x,y),(-x,b),2.61,(-x+1.87,b-1.82,1.34,1.37)),
               ((-x,b),(x,b),3.36,(x-1.87,b-1.92,1.26,1.96)),
               ((x,b),(x,y),1.84,(x-1.98,y+1.98,1.36,1.39))]
        add('Remnants',remnants,walls,BRICK if not kind else STONE,89+kind)
        add('Scars',blast_group,[(-x*.36,1,2.1,kind),(.34*x,-1.38,1.25,kind+1)])
        for i in range(2):
            for j in range(3): add(('Blocks' if kind else 'Bricks')+'%dPile%d'%(i,j+1),block_pile if kind else brick_pile,((2*i-1)*x*.51,y-.55),i,j)
        growth.beds((.85,1,F,1.06,.63,.79),(-x*.54,y+.5,F,1.2,.68,.68))
        growth.trees((-x+1.62,b-1.41,F,2.22))
    else:
        for k in range(-2,floors):
            add('Floor%d'%(k+1) if k>=0 else ('Crown' if k==-1 else 'Lobby'),geometry,kind,w,d,floors,h,bool(level),k)
        if level:
            add('Debris',heap,x-2.43 if kind==2 else -x+2.53,y+2.29,1.87,1.45,67+kind,STONE)
        for i in range(2):
            for j in range(5): add('Bay%d%s%d'%(i,'A' if j<3 else 'B',j%3+1),supplies,(2*i-1)*(x-2.23),y+.47,F,i,j)
        front=y+4.78 if kind==1 else y
        for u,v in [(-x+.22,y-.35),(x-.62,front-.24),(-x+.82,b+.19)]:
            if kind==2 and u<0 and v<0: u+=2.83
            growth.vine(.68,(u,v,F),(u+.33,v,.31*height),(u-.13,v,.74*height),(u,v,height+.19))
            growth.hanging(u+.31,v,height+.24,height*.44,.61)
            growth.ledge(.58,(u,v,height+.18),(u+.48,v,height+.12),(u+.74,v,height-.47))
        u=-x+4.83 if kind==0 else -.82 if kind==2 else -1.74
        if level and kind!=1: front+=1.68 if kind==2 else 1.08
        growth.hanging(u,front-.42,height+.14,height*.39,.73,group='Curtains')
        growth.hanging(u+2.35,front-.32,height+.16,height*.16,.42,group='Curtains')
        growth.ledge(.66,(u,front-.12,height+.17),(u+.55,front-.21,height+.39),(u+1.94,front-.26,height+.28),group='Curtains')
        growth.beds((u+.59,front+.38,height,.98,.58,.5),group='RoofBeds')
        growth.beds((-x+1.55,b-1.51,height,.86,.67,.49),(x-1.38,b-4.57,height,.95,.64,.53),group='RoofBeds')
        growth.shrubs((-x+1.54,b-1.51,height,.79))
    layers=growth.layers()
    maps=dict(concrete='walkup_concrete',brick='bungalow_brick',bond='walkup_bond',
              felt='walkup_felt',paint='refinery_paint',alloy='refinery_alloy')
    name='ruined_'+key+('','_damaged','_foundation')[level]
    export(root,out,name,'Office','Shell',shell,(w,d,height+5.2),wood=True,lamps=False,
           tint_all=True,parts=parts,growth=layers,surfaces=RetailFinish(shell,parts,layers,maps))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    key=sys.argv[sys.argv.index('--kind')+1].removeprefix('ruined_')
    for level in range(3): build(root,out,key,level)
