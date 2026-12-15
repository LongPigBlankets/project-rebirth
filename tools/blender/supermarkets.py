"""Three retail ruins. Metres, front -Y. Build with ./tools/asset-build ruined_grocery etc."""
import sys
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from factory_ruins import broken, brick_pile, blast_group, heap, remnants, glazed
from factory_weathering import paving, pantiles, CLAY
from ruined_warehouses import F, PLANK, PINE, BRICK, IRON, BLACK, RUST, STONE, EDGE, beam, turn, rubble
from refinery_finish import RefineryFinish
from ruin_growth import Growth

GREEN, TEAL, RED = 'paint_367165', 'paint_3C8380', 'paint_C6442C'
WHITE, STRAW, METAL = 'paint_FDF2D2', 'paint_EAAB39', 'alloy_BABBB4'
FELT, GLASS, BLUE = 'felt_78756C', 'glass_608281', 'paint_4684A4'
TIN = (RED, STRAW, GREEN, WHITE, BLUE, 'paint_D96929')
DUST = ('brick_BB6442', EDGE, RUST, 'brick_874533', STONE, PLANK)
SITES = {}


class RetailFinish(RefineryFinish):
    """Keep grain, chipped paint and oxidised metal at a consistent world scale."""
    local = ()
    centres = {}
    scale = {**RefineryFinish.scale, 'bond':.82, 'felt':.73, 'clay':.72, 'cloth':.52, 'sheet':.71}
    def __init__(self, shell, parts, growth, surfaces):
        self.maps = [(k,p) for k,p in RefineryFinish.maps if k in ('iron','glass')]
        self.maps += [(k,'ruins/'+name+'_color.png') for k,name in surfaces.items()]
        super().__init__(shell,parts,growth)

    def material(self,c):
        if self.label in self.growth: return 'finish'
        if self.label.startswith('Bricks'): return 'brick'
        if c.startswith('wall_'): return 'bond'
        if '_' in c: return c.split('_')[0]
        if c in CLAY: return 'clay'
        if c in (IRON,BLACK,RUST): return 'iron'
        if c in ('78817A','8B9389'): return 'glass'
        if c in ('AF6444','B46443','994F37'): return 'brick'
        if c in (STONE, EDGE, '968C7F') or self.label=='Shell': return 'concrete'
        return 'finish'

    def paint(self,key,rgb,poly,pos,uv):
        if key not in ('bond','felt','paint','cloth','sheet','clay'):
            return super().paint(key,rgb,poly,pos,uv)
        x,y,z=pos
        nx,ny,nz=map(abs,poly.normal)
        u=y if nx>max(ny,nz) else x
        v=z if nz<max(nx,ny) else y
        k=self.contact(poly,pos)*(.66+.34*min(1,z/.96))
        k*=.9+.106*cos(1.2*x+.41*y)+.084*sin(2.75*v+.5*u)
        if key=='bond':
            uv=(u/2.43,(v-F)/1.87)
            rgb=(1.13,.94,.79)
        elif key=='felt':
            uv=(x/4.13,y/4.65)
            rgb=(1.24,1.19,1.06)
        elif key=='clay':
            uv=(x/2.1,y/1.76)
            rgb=tuple(.19+1.7*t for t in rgb)
        elif key=='sheet':
            uv=(u/3.84,v/5.4)
            rgb=(1.54,1.44,1.26)
        else:
            uv=(u/2.1,v/2.45)
            rgb=tuple(.023+(1.52 if key=='paint' else 1.26)*t for t in rgb)
        return uv,tuple(t*k for t in rgb)


def display(m,x,y,w,rows,wood=False):
    frame=PLANK if wood else IRON
    for side in (-1,1):
        m.box(x+side*(w/2-.04),y,F,.08,.65,.45*rows+.13,frame)
    m.box(x,y+.29,F,w,.06,.45*rows+.13,frame)
    for i in range(rows+1):
        m.box(x,y,F+.11+.45*i,w,.69,.053,PINE if wood else EDGE)
        if m.near: m.box(x,y-.35,F+.117+.45*i,w,.035,.042,RED if not wood else PLANK)


def merchandise(m,x,y,z,kind,seed):
    """A removable facing on one shelf or pallet. Leave the rack on depletion."""
    rng=Random(seed)
    col=TIN[seed%len(TIN)]
    if m.far:
        m.box(x,y,z,.66,.42,.26,col)
        return
    if kind in ('tin','bottle'):
        for row in range(2 if m.near else 1):
            for i in range(4):
                a=x-.258+.172*i
                b=y-.11+row*.19
                h=.229 if kind=='tin' else .265
                m.post((a,b,z),(a,b,z+h),.079,col,sides=8 if m.near else 5)
                if m.near:
                    m.post((a,b,z+h),(a,b,z+h+.018),.081,METAL,sides=8)
                    m.box(a,b-.078,z+.069,.103,.009,.072,WHITE)
                if kind=='bottle':
                    m.post((a,b,z+h),(a,b,z+.355),.039,GREEN,sides=6)
                    if m.near: m.box(a,b,z+.35,.064,.064,.03,STRAW)
    else:
        for i in range(3):
            a=x+(i-1)*.223
            h=rng.uniform(.265,.342)
            m.box(a,y,z,.207,.38,h,col,.021 if kind=='bag' else 0)
            if m.near:
                m.box(a,y-.191,z+.067,.157,.012,.09,WHITE)
                m.box(a,y-.193,z+.176,.138,.014,.028,RED)
                if kind=='bag': m.box(a,y,z+h,.172,.066,.025,col)


def trolley(m,x,y,angle=0,nested=False):
    start=len(m.vertices)
    if nested and m.far:
        m.box(x,y,F+.19,.83,.58,.045,IRON)
        m.box(x,y,F+.56,1.08,.58,.42,METAL)
        m.box(x+.53,y,F+1.06,.09,.68,.076,RED)
        turn(m,start,x,y,angle)
        return
    for dx in (-.44,.4):
        for dy in (-.259,.259):
            m.post((x+dx,y+dy-.039,F+.103),(x+dx,y+dy+.039,F+.103),.102,BLACK,sides=9 if m.near else 5)
    for s in (-1,1):
        a=y+s*.293
        beam(m,(x-.44,a,F+.18),(x+.203,a,F+.55),.032,METAL)
        beam(m,(x-.44,a,F+.19),(x+.42,a,F+.19),.032,METAL)
        beam(m,(x+.39,a,F+.18),(x+.61,a,F+1.14),.034,METAL)
        for dz in (.55,.984):
            beam(m,(x-.61,a,F+dz),(x+.46,a,F+dz),.027,METAL)
        if not m.far:
            for j in range(10 if m.near else 4):
                u=x-.59+j*(.114 if m.near else .34)
                beam(m,(u+.079,a,F+.55),(u,a,F+.98),.013,METAL)
    for dz in (.55,.98):
        for u in (-.6,.46):
            beam(m,(x+u,y-.29,F+dz),(x+u,y+.29,F+dz),.025,METAL)
    beam(m,(x+.61,y-.323,F+1.13),(x+.61,y+.323,F+1.13),.046,RED)
    if m.near:
        for j in range(7):
            a=y-.27+j*.09
            beam(m,(x-.6,a,F+.55),(x+.44,a,F+.55),.014,IRON)
            beam(m,(x-.6,a,F+.55),(x-.6,a,F+.98),.014,METAL)
    turn(m,start,x,y,angle)


def shopfront(m,x,y,z,w,h,count):
    """Shattered display panes with open sightlines into the shop."""
    for dz in (0,h*.76,h):
        m.box(x,y,z+dz,w,.123,.081,GREEN)
    for j in range(count+1):
        u=x+w*(j/count-.5)
        m.box(u,y,z,.077,.123,h,GREEN)
        if j==count: continue
        b=u+w/count
        if j%3!=1:
            m.poly([(u,y,z+h*.77),(b,y,z+h*.77),(b,y,z+h),(u,y,z+h)],GLASS)
        if not m.far:
            m.poly([(u,y,z),(b,y,z),(b,y,z+h*(.14+.11*sin(j))),
                    (u+.44*(b-u),y,z+.11),(u,y,z+h*(.31+.23*cos(j)))],GLASS)
            if j%2:
                m.poly([(u,y,z+h*.76),(u+.37*(b-u),y,z+h*.43),(b,y,z+h*.76)],GLASS)


def grocery_walls(m,heavy):
    m.box(-5.35,.65,F,.34,7.43,3.77,BRICK)
    m.box(0,4.22,F,10.94,.38,3.77,BRICK)
    m.box(-5.35,-3.04,F,.47,.43,3.77,BRICK)
    for x in (-1.14,1.14):
        m.box(x,-3.01,F,.28,.38,3.61,BRICK)
        for j in range(6 if m.near else 0):
            m.box(x,-3.214,.57+j*.51,.284,.069,.105,'brick_BB653E')
    for x in ([-3.16] if heavy else [-3.16,3.16]):
        m.box(x,-3,F,3.88,.39,.51,BRICK)
        m.box(x,-3.04,.73,3.91,.49,.12,EDGE)
        shopfront(m,x,-3.07,.83,3.88,2.42,4)
    m.box(-1.94 if heavy else 0,-3,3.22,7.15 if heavy else 10.89,.41,.79,BRICK)
    if heavy:
        broken(m,(1.31,-3),(5.21,-3),.92,BRICK,4)
        broken(m,(5.33,-3),(5.33,4.17),2.04,BRICK)
        heap(m,3.46,.65,1.35,1.13,76,BRICK)
    else:
        m.box(5.31,-3,F,.46,.42,3.77,BRICK)
        # A stepped opening exposes the end of the timber roof.
        for j,rise in enumerate([3.57,2.78,2.23,2.51,2.14,3.09,3.56,4.14,4.53,4.36,4.17,3.91]):
            y=-2.6+j*.58
            m.box(5.32,y,F,.37,.58,rise,BRICK)
            if not m.far:
                for k in (-1,1):
                    m.box(5.32,y+.132*k,F+rise,.392,.255,.123*(1+(k+j)%2),'brick_974E37')
        glazed(m,5.53,2.19,1.34,1.61,1.74,True)
        m.box(5.515,2.19,1.29,.045,1.59,1.82,BLACK)
    m.poly([(-5.35,4.29,3.98),(-5.35,.67,6.18),(-5.35,-3.01,3.98)],BRICK)
    for s in (-1,1):
        u=s*.494
        k=len(m.vertices)
        m.box(u,-3,F,.981,.088,.92,GREEN)
        for dx in (-.449,.449): m.box(u+dx,-3,F,.081,.114,2.75,GREEN)
        m.box(u,-3,2.914,.984,.111,.101,GREEN)
        m.box(s*.163,-3.083,1.31,.048,.064,.39,'alloy_D9A559')
        if s>0: turn(m,k,.982,-3,-.84)
    m.box(0,-3.26,.018,2.41,.68,.208,STONE)
    for x in [-3.19,3.17]:
        display(m,x,-2.19,3.27,4,True)
    rubble(m,4.74,-3.57,.83,.83,F,53,DUST)
    rubble(m,-5.22,-3.48,.48,.85,F,23,DUST)


def grocery_roof(m,heavy):
    for j in range(7):
        x=-5.23+j*1.74
        if heavy and j>2:
            beam(m,(x,4.21,3.91),(x-.53,.44,.65),.117,PLANK)
            continue
        beam(m,(x,-3.15,3.94),(x,.67,6.12),.113,PLANK)
        beam(m,(x,4.35,3.94),(x,.67,6.12),.113,PLANK)
        beam(m,(x,-3.08,3.87),(x,4.21,3.87),.101,PLANK)
    for y in [-2.27,-.71,.67,2.6]:
        beam(m,(-5.37,y,6.13-.58*abs(y-.67)),(-1.03 if heavy else 5.25,y,6.13-.58*abs(y-.67)),.084,PLANK)
    if heavy:
        for j in range(5):
            y=1.08+j*.59
            z=.29+j*.39
            beam(m,(-.8,y,z),(3.38,y,z+.17),.072,PLANK)
            for k in range(9-j):
                a=-.72+k*.37
                m.slab(a,a+.362,y-.181,y+.335,lambda u,v:z+.15+.5*(v-y)+.04*u,.068,CLAY[k%6])
        rubble(m,.94,1.35,1.92,1.33,F,69,DUST)
    for x in ([-4.51] if heavy else [-4.51,-.91]):
        m.box(x,1.24,4.87,.57,.62,2.12,BRICK)
        m.box(x,1.24,6.93,.72,.77,.151,EDGE)
        m.box(x,1.24,7.08,.43,.46,.018,BLACK)


def tiles(m,heavy,side):
    k=len(m.vertices)
    pantiles(m,-5.67,(-1.29 if side<0 else .23) if heavy else (3.21 if side<0 else 4.88),
             side*3.96,lambda x,y:6.23-abs(y)*.567,True)
    for i in range(k,len(m.vertices)):
        x,y,z=m.vertices[i]
        m.vertices[i]=(x,y+.67,z)


def awning(m,heavy):
    for j in range(13 if heavy else 24):
        x=-5.18+j*.43
        c='cloth_E6D5A1' if j%2 else 'cloth_537651'
        a=3.36-.029*sin(j*.45)
        b=2.88-.085*sin(j*.77)-(.117*max(0,j-9) if heavy else .08*max(0,j-21))
        y=-4.22+.17*(j in (4,12,20))
        m.poly([(x,y,b),(x+.432,y,b),(x+.432,-3.14,a),(x,-3.14,a)],c)
        for t in range(5):
            def lip(f):
                return (x+.43*f,y-.03,b-.133-.146*sin(pi*f)*(.24 if j in (4,17) else 1))
            m.poly([lip(t/5),lip((t+1)/5),(x+.43*(t+1)/5,y,b),(x+.43*t/5,y,b)],c)
        if j%4==0: beam(m,(x,-3.22,2.19),(x,y,b-.01),.024,IRON)
    for x in ([-3.27] if heavy else [-3.28,3.13]):
        for j in (-1,0,1):
            a=x+.91*j
            for side in [-1,1]:
                m.box(a+side*.39,-3.76,F,.066,.73,.94,PLANK)
            for h in [.14,.74]:
                m.box(a,-3.76,F+h,.84,.78,.08,PINE)
                for dy in (-.38,.38): m.box(a,-3.76,F+h+.07,.83,.062,.176,PLANK)
    trolley(m,4.79,-4.11,-.44)


def grocery(g,heavy):
    g('Masonry',grocery_walls,heavy)
    g('Timbers',grocery_roof,heavy)
    g('FrontTiles',tiles,heavy,-1)
    g('RearTiles',tiles,heavy,1)
    g('Canvas',awning,heavy)


SITES['grocery']=dict(bounds=(6,5,7.45),builder=grocery,front=-3,back=4.22,side=5.32,eave=4,
    stock=[[(-4.23,-2.2,1.76,'tin'),(-3.19,-2.2,1.31,'tin'),(-2.18,-2.2,1.76,'tin'),
            (-3.25,-2.2,2.21,'tin'),(-3.28,-3.76,1.06,'tin')],
           [(2.09,-2.2,1.76,'bag'),(3.14,-2.2,1.31,'box'),(4.21,-2.2,1.76,'bottle'),
            (2.15,-2.2,2.21,'box'),(3.14,-2.2,2.21,'bottle')]],
    piles=[(-3.21,-3.68),(3.11,-3.68)],
    walls=[((-5.31,-2.96),(-5.31,3.87),1.71,(-3.82,2.43,.87,.79)),
           ((-5.33,4.17),(5.28,4.17),1.33,(3.51,2.83,.87,.59))],
    holes=[(-1,.88,1.86,0),(2.75,-.57,1.23,1)])

def condenser(m,x,y,z,angle=0):
    k=len(m.vertices)
    for dx in (-.98,.98):
        m.box(x+dx,y,z,.19,1.86,.18,IRON)
    m.box(x,y,z+.17,2.93,1.69,1.07,'alloy_B99973',.04)
    m.box(x,y,z+1.218,3,1.76,.093,EDGE)
    for a in [x-.69,x+.69]:
        m.post((a,y,z+1.31),(a,y,z+1.39),.604,IRON,end=BLACK,sides=20 if m.near else 10)
        if not m.far:
            for j in range(6):
                t=tau*j/6
                m.poly([(a+r*cos(t+b),y+r*sin(t+b),z+1.394)
                        for r,b in [(.1,0),(.49,.19),(.53,.81),(.32,.7)]],METAL)
            m.post((a,y,z+1.38),(a,y,z+1.439),.118,IRON)
            if m.near:
                for j in range(-5,6):
                    l=(.34-(j*.1)**2)**.5
                    beam(m,(a-l,y+j*.1,z+1.45),(a+l,y+j*.1,z+1.45),.018,IRON)
    for s in (-1,1):
        m.box(x,y+s*.85,z+.31,2.46,.064,.79,BLACK)
        if not m.far:
            for j in range(12): m.box(x,y+s*.89,z+.31+.065*j,2.48,.037,.027,METAL)
    turn(m,k,x,y,angle)


def checkout(m,x,y,angle=0):
    k=len(m.vertices)
    m.box(x,y,F,.94,2.41,.89,TEAL,.06)
    m.box(x,y,F+.84,1.02,2.54,.112,METAL,.046)
    m.box(x,y+.13,F+.947,.78,2.18,.034,BLACK)
    m.box(x-.32,y-.49,F+.982,.58,.58,.33,EDGE,.038)
    m.box(x-.33,y-.55,F+1.32,.39,.141,.267,IRON)
    if not m.far:
        m.box(x-.34,y-.626,F+1.371,.325,.018,.174,GLASS)
        m.box(x-.32,y-.793,F+1.134,.397,.031,.036,BLACK)
        for dy in (-.89,.94):
            m.box(x,y+dy,F+.111,.97,.055,.72,IRON)
        m.box(x,y-1.222,F+.173,.85,.049,.49,'paint_BCC6AA')
        if m.near:
            for i in range(5):
                m.box(x,y-1.26,F+.23+i*.06,.54,.041,.021,IRON)
            m.box(x+.406,y+.99,F+.96,.044,.049,1.34,METAL)
            m.box(x+.406,y+.99,F+2.22,.204,.183,.18,RED)
    turn(m,k,x,y,angle)


def vestibule(m,c,y,w,h,heavy):
    # Recessed sliding glass doors, projecting glazed windbreak and crash posts.
    for s in (-1,1):
        x=c+s*w*.5
        m.box(x,y-.97,F,.196,.199,h,METAL)
        m.box(x,y+.24,F,.172,.179,h,IRON)
        if not heavy or s<0:
            m.poly([(x,y-.98,F),(x,y+.19,F),(x,y+.19,h),(x,y-.98,h*.57)],GLASS)
        m.box(x,y-.93,.33,.61,.07,h-.17,GLASS)
        for a in (-.37,.37):
            m.box(x+a,y-.98,F,.065,.088,h,METAL)
        a=c+s*(w*.5-.96)
        m.box(a,y-.07,F,1.18,.091,h-.21,GLASS)
        for dx in (-.59,.59):
            m.box(a+dx,y-.15,F,.069,.09,h,METAL)
        for dx in (.61,1.53):
            u=x+s*dx
            m.post((u,y-1.71,F),(u,y-1.71,F+1.11),.112,STRAW)
            m.rod((u,y-1.71,F+.93),(u,y-1.71,F+1.016),.119,BLACK)
            m.box(u,y-1.71,F,.34,.32,.098,IRON)
    m.box(c,y-.97,h-.2,w+.14,.21,.43,EDGE)
    m.box(c,y-.37,h+.19,w+.32,1.85,.124,METAL)
    for j in range(8):
        if j==6 or (heavy and j>3): continue
        m.box(c+w*((j+.5)/8-.5),y-.37,h+.308,w/8-.06,1.58,.047,GLASS)
    m.box(c,y-.72,.244,w-.91,1.22,.021,BLACK)


def roof_plate(m,x0,x1,y0,y1,z,loss,seed):
    """Torn cast roof edge. Downturned felt strips cover the exposed aggregate."""
    rng=Random(seed)
    count=max(4,round((x1-x0)/(1.89 if m.far else .67)))
    step=(x1-x0)/count
    for j in range(count):
        a=x0+j*step
        x=a+step/2
        front=y0
        if x>loss:
            t=(x-loss)/(x1-loss)
            front=y0+(y1-y0)*min(.93,.62*t**.48+.14*sin(t*8)+rng.uniform(-.09,.13))
        m.box(x,(front+y1)/2,z-.27,step,y1-front,.261,STONE)
        m.box(x,(front+y1)/2,z-.009,step-.006,y1-front,.039,FELT)
        if x<=loss or m.far: continue
        drop=rng.uniform(.18,.79)
        m.poly([(a,front,z),(a+step,front,z),(a+step*.82,front-.34,z-drop),(a+.083,front-.28,z-drop*.62)],FELT)
        m.rod((x,front+.16,z-.141),(x+.19,front-.62,z-.21-drop),.021,RUST)
        if m.near:
            for k in range(4):
                m.box(a+step*k/4,front-.01,z-.193,step*.24,rng.uniform(.074,.34),rng.uniform(.073,.194),EDGE)


def supermarket_shell(m,heavy):
    m.box(0,7.81,F,23.6,.43,5.32,BRICK)
    m.box(-11.64,1.19,F,.44,13.28,5.32,BRICK)
    for x in [-11.64,-6.51,-1.05]+([] if heavy else [4.34]):
        m.box(x,-5.39,F,.43,.52,5.35,BRICK)
        m.box(x,-5.39,F,.55,.57,.68,STONE)
    end=-.77 if heavy else 6.34
    for x,w in [(-9.06,4.74)]+([] if heavy else [(2.87,7.46)]):
        shopfront(m,x,-5.45,.38,w,3.34,round(w/1.34))
        m.box(x,-5.44,F,w,.362,.19,STONE)
    broken(m,(end,-5.42),(11.58,-5.42),1.27 if not heavy else .84,BRICK,5)
    m.box(11.58,6.68,F,.42,2.44,5.28,BRICK)
    broken(m,(11.58,-5.21),(11.58,5.51),2.97 if heavy else 4.86,BRICK,9)
    if not heavy:
        for i in range(8):
            m.box(11.81,5.37+i*.29,1.11,.09,.282,4.38,'sheet_BDA388')
    w=end+11.95
    x=end-w/2
    m.box(x,-5.52,3.68,w,.59,1.81,RED)
    for z in (3.89,4.098,5.32):
        m.box(x,-5.827,z,w,.047,.097,WHITE)
    m.box(x,-5.52,5.42,w,.72,.126,EDGE)
    m.box(-3.78,-5.91,4.12,5.48,.186,1.32,IRON)
    m.box(-3.78,-6.01,4.21,5.23,.044,1.13,'alloy_A08568')
    if m.near:
        for j in range(9):
            m.box(-6.31+.626*j,-6.05,5.14,.057,.057,.077,RUST)
    vestibule(m,-3.79,-5.63,4.43,3.19,heavy)


def trolley_row(m,heavy):
    for j in range(4 if heavy else 6):
        trolley(m,1.32+.43*j,-7.21,.05*j if heavy else 0,True)
    if heavy: trolley(m,6.13,-6.56,1.11)


def supermarket_roof(m,heavy):
    roof_plate(m,-11.93,2.37 if heavy else 11.91,-5.47,8.15,5.61,-8 if heavy else 4.21,172)
    m.box(-11.75,1.34,5.61,.28,13.64,.33,EDGE)
    m.box(0,8,5.61,23.83,.29,.33,EDGE)
    for x in (-9.08,-3.68,1.45,6.41,10.21):
        m.box(x,7.42,F,.26,.34,5.11,IRON)
        if m.near:
            for y in (6.52,5.91):
                beam(m,(x,7.4,4.06),(x,y,5.26),.065,RUST)
    if not heavy:
        for y in (-.73,1.32,4.38):
            beam(m,(3.14,y,5.25),(11.76,y,5.21 if y>2 else 4.41),.101,RUST)
    else:
        for j in range(3):
            beam(m,(-.62+j*3.2,7.46,5.26),(1.42+j*3.21,3.29,.75),.108,RUST)
    for x in ([-9.76,-6.62] if heavy else [-9.76,-6.62,-.23,4.46,8.72]):
        for y in ([5.38] if heavy or x>4 else [5.38,-1.96]):
            m.box(x,y,5.63,1.24,1.07,.309,METAL)
            m.box(x,y,5.93,1.33,1.17,.09,IRON)
    if not heavy:
        condenser(m,-3.41,3.1,5.64)
        condenser(m,-.32,3.1,5.64)
        for x in [-3.89,-3.54,-3.21]:
            beam(m,(x,3.78,5.89),(x,7.41,5.89),.068,RUST)
    for x in [-7.45,-1.39,4.24,10.29]:
        if not heavy or x<0:
            m.box(x,4.56,F,.289,.31,5.17,IRON)
        if heavy and x>0: beam(m,(x,7.79,5.36),(x-2.44,.11,.44),.142,IRON)
        else: beam(m,(x,7.74,5.27),(x,-5.31,5.22 if x<4.3 else 2.54),.117,IRON)
    if heavy:
        condenser(m,7.6,3.41,F,.52)
        heap(m,3.42,2.1,2.01,1.01,74,BRICK)
        heap(m,8.8,-.98,1.71,1.31,94,BRICK)
        beam(m,(-.96,-5.42,4.81),(8.24,-4.41,1.04),.21,RED)


def supermarket_fitout(m,heavy):
    for x in [-9.19,.93,3.66,6.59]:
        checkout(m,x,-3.37,.23 if heavy and x>3 else 0)
    for x in [-9.03,.97,6.74]:
        display(m,x,-1.31,4.33,4)
        if not heavy or x<0:
            for y in (1.56,4.51):
                k=len(m.vertices)
                display(m,x,y,2.76,4)
                turn(m,k,x,y,pi/2)
    if heavy:
        for i in range(7):
            x=-.52+1.37*i
            y=3.72+1.3*sin(i*3.27)
            m.slab(x,x+1.29,y-1.51,y+1.43,lambda u,v:.71+.21*(v-y)+.08*sin(i),.167,FELT)
            rubble(m,x,y,1.37,1.41,F,21,DUST)
    for j in range(3):
        x=-9.72+2.37*j
        m.box(x,6.42,F,2.29,1.27,2.86,'alloy_A09785')
        for dx in (-.54,.54):
            m.box(x+dx,5.76,F+.25,.961,.079,2.29,GLASS)
            m.box(x+dx+.36,5.69,F+1.01,.051,.072,.64,METAL)
    rubble(m,9.37,-5.69,2.74,1.7,F,117,DUST)
    rubble(m,-10.72,-6.31,1.49,1.11,F,42,DUST)


def supermarket(add,heavy):
    add('Frontage',supermarket_shell,heavy)
    add('Trolleys',trolley_row,heavy)
    add('Roof',supermarket_roof,heavy)
    add('Checkouts',supermarket_fitout,heavy)


def plant_market(g,level):
    g.hanging(-10.11,-5.91,5.69,2.38,.69)
    g.ledge(.74,(-11.66,-4.98,5.81),(-9.14,-4.51,5.69),(-7.49,-4.94,5.68))
    g.vine(.66,(11.79,5.91,F),(11.87,6.48,2.6),(11.82,7.19,4.63),(11.64,7.31,5.59))
    g.shrubs((9.39,-5.97,F,.84),(-1.23,-5.88,F,.54))
    g.beds((8.79,-6.16,F,1.37,.68,.57),(-9.46,-5.58,F,.83,.52,.39),
           (-9.92,6.68,5.65,1.05,.79,.44))
    if level==0:
        g.trees((6.07,6.37,5.65,2.07))
        g.hanging(4.48,-5.88,5.46,1.76,.53)
    else:
        g.trees((7.45,-.47,F,2.86))
        g.beds((3.52,1.94,1.05,1.25,.67,.57))


def stocked_shelf(m,x,y,z,kind,seed):
    merchandise(m,x,y,z,kind,seed)
    # Each salvage group is a full facing across multiple shelf levels.
    for i in range(4):
        h=F+.165+i*.45
        if abs(h-z)<.01 or (seed+i*5)%11==0: continue
        for j in range(3 if m.near else 1):
            a=x+(j-1)*.221 if m.near else x
            w=.214 if m.near else .651
            m.box(a,y-.047,h,w,.457,.281,TIN[(seed+i)%6])
            if m.near:
                m.box(a,y-.278,h+.096,.148,.011,.091,WHITE)


def facing(x,y,types):
    return [(x+(j-2)*.794,y,F+.165+.45*(j%3+1),types[j%len(types)]) for j in range(5)]


SITES['supermarket']=dict(bounds=(13,9,9),builder=supermarket,front=-5.42,back=7.81,side=11.64,eave=5.6,plant=plant_market,
    goods=stocked_shelf,stock=[facing(-9.03,-1.31,['tin']),facing(.97,-1.31,['bottle','box']),facing(6.74,-1.31,['bag','box'])],
    piles=[(-9,-6.14),(-2.86,-6.14),(6.77,-6.14)],
    walls=[((-11.61,-5.44),(-11.61,7.61),2.48,(-9.43,3.9,1.41,1.18)),
           ((-11.68,7.77),(.8,7.77),2.92,(-3.99,5.06,1.66,1.27)),
           ((11.58,-4.8),(11.58,7.76),2.19,(9.01,4.61,1.65,1.43))],
    holes=[(-6.51,-.32,2.37,1),(2.94,2.03,3.31,0),(8.1,-2.23,1.98,3)])


def arcade(m,heavy):
    """Arched steel and glass barrel roof over the hypermarket lobby."""
    n=20 if m.near else 12 if not m.far else 8
    def p(i,y,d=0):
        t=i*pi/n
        return (-4.6-5.92*cos(t),y,6.63+(3.73+d)*sin(t)+d)
    for j in range(5):
        y=-10.14+j*1.83
        for i in range(n):
            if heavy and i/n>.56+j*.056: continue
            beam(m,p(i,y),p(i+1,y),.117 if j==0 else .074,TEAL)
            if j==4: continue
            if (3*i+j)%13 not in (1,5) and not (heavy and i/n>.41):
                m.poly([p(i,y),p(i+1,y),p(i+1,y+1.83),p(i,y+1.83)],'glass_819D9E')
            if i%2==0: beam(m,p(i,y),p(i,y+1.83),.047,METAL)
    # Deep outer frame and a second ring of weathered diagonal bracing.
    for i in range(n):
        if heavy and i/n>.55: break
        beam(m,p(i,-10.29,.055),p(i+1,-10.29,.055),.192,TEAL)
        beam(m,p(i,-10.32,-.31),p(i+1,-10.32,-.31),.106,STRAW)
        if not m.far:
            beam(m,p(i,-10.32,-.31),p(i+1,-10.29,.055),.072,RUST)
            beam(m,p(i,-10.29,.055),p(i,-10.14),.088,TEAL)
    for j in range(12):
        if heavy and j>6: continue
        x=-10.52+j*.987
        a=p(j*n/12,-10.14)
        b=p((j+1)*n/12,-10.14)
        beam(m,(x,-10.14,6.58),b,.058,TEAL)
        if j not in (4,8,10,2,6):
            m.poly([(a[0],a[1],6.53),(b[0],b[1],6.53),b,a],GLASS)
    beam(m,(-10.52,-10.14,6.58),(1.33,-10.14,3.99 if heavy else 6.58),.14,TEAL)


def lobby(m,heavy):
    for x in (-10.69,1.49):
        rise=4.13 if heavy and x>0 else 7.96
        m.box(x,-8.59,F,.73,3.76,rise,EDGE,.065)
        m.box(x,-8.59,F+rise,.81,3.82,.161,WHITE)
        m.box(x,-10.46,F,.84,.241,.92,STONE)
    if heavy:
        for j in range(3):
            beam(m,(-4+j*.39,-10.1,9.96),(1.3+j,-7.21,2.01),.074,TEAL)
    else:
        shopfront(m,-4.6,-7.49,3.72,11.48,2.94,10)
    for x in (-8.81,-.39): shopfront(m,x,-7.49,.44,2.81,3.47,3)
    vestibule(m,-4.6,-7.58,5.55,3.26,heavy)


def hyper_walls(m,heavy):
    m.box(-1.95,14.51,F,41.14,.5,7.38,BRICK)
    m.box(-22.34,3.63,F,.39,22.11,7.43,BRICK)
    for x,w in [(-16.95,11.24)]+([] if heavy else [(3.68,3.74)]):
        shopfront(m,x,-7.45,.55,w,3.47,max(3,round(w/1.58)))
        m.box(x,-7.43,F,w,.41,.33,STONE)
        m.box(x,-7.46,3.87,w,.55,.93,TEAL)
        m.box(x,-7.42,4.78,w,.44,2.97,'sheet_EFC498')
        for j in range(round(w/.48)):
            m.box(x-w*.5+j*.48,-7.66,4.79,.055,.059,2.93,EDGE)
        m.box(x,-7.47,7.64,w,.64,.186,EDGE)
        for a in (-.48,.48): m.box(x+w*a,-7.48,F,.29,.53,7.42,EDGE)
    broken(m,(2.01 if heavy else 5.51,-7.41),(18.53,-7.41),.99 if heavy else 1.26,BRICK,94)
    if heavy:
        broken(m,(18.54,-7.41),(18.54,14.48),4.19,BRICK,53)
    else:
        broken(m,(18.54,-7.41),(18.54,-3.51),3.92,BRICK,69)
        m.box(18.52,5.49,F,.43,18.11,3.86,BRICK)
        m.box(18.53,5.49,4.09,.44,18.11,3.66,'sheet_DDD8C2')
        m.box(18.76,5.49,3.88,.067,18.11,.96,TEAL)
        m.box(18.53,5.49,7.61,.61,18.11,.219,EDGE)
        if not m.far:
            for j in range(39):
                m.box(18.762,-3.45+j*.46,4.84,.062,.041,2.83,EDGE)
    for x in (-22.55,18.81):
        m.rod((x,13.51,F),(x,13.51,7.76 if not heavy or x<0 else 2.46),.117,RUST)
    for x in [-19.81,-12.12,-3.01,5.94,14.63]:
        m.box(x,14.83,F,.44,.35,7.42,EDGE)


def trusses(m,heavy):
    for j,y in enumerate([-6.81,-.27,6.18,13.03]):
        if m.far and j in (1,3): continue
        for x in (-21.74,-11.41,3.61,18.16):
            if x>0 and heavy and j<3: continue
            m.box(x,y,F,.204,.25,7.17,IRON)
            m.box(x,y,F,.57,.6,.57,STONE)
        def z(x):
            return 7.29-(min(5.38,max(0,x+9.5)*.26) if heavy and j<3 else .15*cos(x*.59+j))
        for i in range(12):
            a=-21.74+i*3.325
            b=a+3.325
            if heavy and j==0 and i in (6,7,8): continue
            for dz in (0,-1.17):
                beam(m,(a,y,z(a)+dz),(b,y,z(b)+dz),.106,RUST)
            beam(m,(a,y,z(a)-1.17*(i%2)),(b,y,z(b)-1.17*((i+1)%2)),.077,RUST)
            if not m.far: beam(m,(a,y,z(a)),(a,y,z(a)-1.17),.058,IRON)
        if heavy and j<3: beam(m,(18.16,y,F),(18.16,y,z(18.16)),.147,IRON)


def hyper_roof(m,heavy):
    roof_plate(m,-22.61,-10.4,-7.61,14.84,7.76,-20.2 if heavy else -9.0,41)
    roof_plate(m,-10.4,1.49,-2.76,14.84,7.76,-10.29 if heavy else 2,89)
    if not heavy:
        roof_plate(m,1.49,18.87,-7.61,14.84,7.76,5.74,14)
    else:
        roof_plate(m,1.49,18.87,9.2,14.84,7.76,1.54,46)
    m.box(-1.93,14.66,7.75,41.55,.223,.39,EDGE)
    m.box(-22.5,3.59,7.75,.221,22.43,.4,EDGE)
    for x in [-8.22,-1.63]+([] if heavy else [5.48,12.16]):
        for j in range(4):
            y=7.43+j*1.46
            if heavy and j<3: continue
            if x==12.16 and j<2: continue
            m.box(x,y,7.79,2.46,1.47,.22,EDGE)
            if j==1 and x>-10:
                m.box(x,y,8.01,2.23,1.26,.029,BLACK)
            else:
                m.box(x,y,8.01,2.23,1.26,.032,GLASS)
            m.box(x,y,8.04,.08,1.33,.07,IRON)


def rooftop_plant(m,heavy):
    for j in range(2 if heavy else 4):
        y=(7.92 if heavy else 2.72)+j*2.59
        if m.far: m.box(-18.56,y,7.79,2.94,1.69,1.29,METAL)
        else: condenser(m,-18.56,y,7.79)
    if not m.far:
        for dx in (-.3,0,.3):
            beam(m,(-16.56+dx,2.96,8.06),(-16.56+dx,12.23,8.06),.079,RUST)
            beam(m,(-16.56+dx,12.23,8.06),(-16.56+dx,12.23,7.76),.081,IRON)
    if heavy:
        for j in range(7):
            x=-9.38+j*3.36
            m.slab(x,x+3.3,4.76,9.35,lambda u,v:.62+.48*(v-4.76)+.31*cos(u),.186,FELT)


def loading(m,heavy):
    # Roller shutter, elevated receiving platform and a sloped access to the yard.
    m.box(21.12,4.78,F,4.93,15.69,1.09,STONE)
    m.slab(18.66,23.58,-9.12,-3.04,lambda u,v:1.33+.178*(v+3.04),.163,EDGE)
    m.box(21.17,7.66,1.33,4.85,9.68,3.9,'sheet_BDA788')
    m.box(21.17,2.71,1.33,3.54,.31,3.37,IRON)
    for j in range(16 if m.near else 5):
        h=2.97/(16 if m.near else 5)
        m.box(21.17,2.53,1.44+j*h,3.31,.067,h-.009,METAL)
    m.box(21.16,7.23,5.21,5.11,10.86,.21,FELT)
    m.box(21.16,2.14,4.76,5.07,1.49,.237,TEAL)
    for x in (18.96,23.42):
        for j in range(6):
            y=-8.78+2.03*j
            z=min(1.33,1.33+.178*(y+3.04))
            m.box(x,y,z,.079,.079,1.07,STRAW)
            if j>0:
                beam(m,(x,y-2.03,min(1.33,1.33+.178*(y-2.03+3.04))+1.05),(x,y,z+1.05),.05,STRAW)
    if heavy:
        beam(m,(19,2.38,4.54),(23.3,-1.37,1.42),.114,RUST)


def carpark(m,heavy):
    m.box(-2.47,-12.44,.231,41.36,6.43,.037,'asphalt_83837D')
    for j in range(15):
        x=-21.54+j*2.76
        if -9<x<-.43 or (heavy and j%3==0): continue
        for i in range(6):
            if (7*j+5*i)%13==0: continue
            m.box(x,-15.23+i*.81,.272,.123,.798,.012,WHITE)
        m.box(x+.99,-10.93,.276,1.8,.27,.147,EDGE,.03)
    rng=Random(643)
    for i in range(53 if m.near else 17):
        a=rng.uniform(-22.54,16.02)
        y=rng.uniform(-14.84,-9.86)
        m.poly([(a,y,.28),(a+.46,y+.17,.28),(a+1.31,y-.14,.28),(a+.42,y+.1,.28)],BLACK)
    rubble(m,13.6,-8.47,3.76,1.94,F,119,DUST)
    rubble(m,-21.09,-7.73,1.72,1.46,F,74,DUST)


def corral(m,heavy):
    for x in (-13.37,-10.55):
        for y in (-15.18,-13.1,-11.02):
            m.box(x,y,.27,.083,.085,2.23,TEAL)
        for z in (.37,.99):
            beam(m,(x,-15.18,z),(x,-11.02,z),.053,STRAW)
    for j in range(7):
        a=pi*j/7
        b=pi*(j+1)/7
        def p(t,y): return (-11.96-1.41*cos(t),y,2.46+.71*sin(t))
        for y in (-15.18,-13.1,-11.02): beam(m,p(a,y),p(b,y),.041,TEAL)
        if j!=4 and not (heavy and j>2):
            m.poly([p(a,-15.18),p(b,-15.18),p(b,-11.01),p(a,-11.01)],GLASS)
    for j in range(4 if heavy else 6):
        trolley(m,-11.94,-14.49+.51*j,-pi/2,True)


def aisle(m,c,heavy):
    for j in range(3):
        x=c+(j-1)*2.22
        for i in range(3 if not heavy else 2):
            y=.29+i*2.83
            k=len(m.vertices)
            display(m,x,y,2.78,5)
            turn(m,k,x,y,pi/2)
        display(m,x,-1.48,1.54,5)
        checkout(m,x,-4.77,.1*sin(j+c) if heavy else 0)


def hyper_goods(m,x,y,z,kind,seed):
    if kind=='machinery':
        m.box(x,y,F,1.38,1.11,.159,PLANK)
        m.post((x-.56,y,F+.64),(x+.56,y,F+.64),.441,TEAL,end=IRON,sides=12)
        for dx in (-.39,.39):
            m.post((x+dx,y,F+.64),(x+dx+.048,y,F+.64),.456,METAL,sides=12)
        m.box(x,y,F+1.03,.77,.56,.353,IRON)
        if not m.far:
            for dx in [-.33,-.17,.03,.19,.35]:
                m.box(x+dx,y,F+1.31,.024,.58,.17,RUST)
    elif kind=='crate':
        m.box(x,y,F,1.17,1.03,.88,PLANK)
        for h in (F+.12,F+.74): m.box(x,y,h,1.212,1.062,.104,METAL)
    else:
        stocked_shelf(m,x,y,z,kind,seed)
        # Packed faces down each side of the aisle.
        if seed%5>=3: return
        centre=x+(.36 if seed%5<2 else 0)
        for r in range(5 if m.near else 3):
            for s in (-1,1):
                a=centre+(.34 if s>0 else -.34)
                col=TIN[(seed+r)%6]
                m.box(a,.59,F+.165+.45*r,.198,2.71,.307,col)
                if m.near:
                    for j in range(9):
                        m.box(a+s*.11,-.59+.287*j,F+.239+.45*r,.037,.194,.138,WHITE)


def atrium_remains(m):
    # Broken entrance fins, a sprung canopy rib and loading-bay thresholds.
    for x,h in ((-10.69,2.84),(1.49,1.17)):
        m.box(x,-8.59,F,.73,3.76,h,EDGE)
        m.box(x,-7.91,F+h,.71,1.49,.48,STONE)
        if not m.far:
            for j in range(5):
                y=-9.93+.61*j
                m.rod((x,y,F+h),(x+.36*sin(j),y-.27,F+h+.81),.039,RUST)
    for y in [-8.96,-8.19]:
        def bent(i):
            return (-10.69+.89*i,y+.19*sin(i*.79),.41+2.48*(1-i/10)+.43*sin(i*.92))
        for i in range(10):
            beam(m,bent(i),bent(i+1),.149,IRON)
            if y<-8.9: beam(m,bent(i),(bent(i)[0],bent(i)[1]+.77,bent(i)[2]),.087,RUST)
    m.box(21.02,6.98,F,4.53,9.48,.53,STONE)
    m.box(21.02,2.36,F,4.53,.36,.67,EDGE)
    rubble(m,20.74,4.97,1.63,2.17,F+.53,54,DUST)
    rubble(m,-7.82,-8.54,4.52,1.76,F,86,DUST)


def hypermarket(add,heavy):
    add('Atrium',arcade,heavy)
    add('Lobby',lobby,heavy)
    add('Facade',hyper_walls,heavy)
    add('Steel',trusses,heavy)
    add('Membrane',hyper_roof,heavy)
    add('Condensers',rooftop_plant,heavy)
    add('Receiving',loading,heavy)
    add('Parking',carpark,heavy)
    add('Carts',corral,heavy)
    for i,x in enumerate((-15.31,5.91,13.68)): add('Aisle%d'%i,aisle,x,heavy)
    if heavy:
        for j,(x,y) in enumerate([(-8.48,1.38),(-2.86,5.17),(10.05,6.47),(15.19,8.44)]):
            add('Rubble%d'%j,heap,x,y,2.06,1.71,j*9,BRICK)


def plant_hyper(g,level):
    for i,(a,b) in enumerate([(-20.1,4.72),(-14.91,12.16),(-9.53,12.43),(9.5,13.16)]):
        g.beds((a,b,7.84,1.21,.91,.54),group='RoofGrass')
    g.trees((-14.42,12.31,7.83,3.42),(-20.86,2.77,7.84,2.66))
    for j,x in enumerate((-21.44,-18.67,-14.09,-10.24,.43,3.26,8.79,11.59,17.07)):
        g.beds((x,-10.64-.43*(j%3),.29,.53,1.35,.42),group='Kerbs')
    g.vine(1.21,(-22.19,-7.91,F),(-21.9,-7.92,2.21),(-21.21,-7.87,3.31),(-21.75,-7.92,6.12),(-21.39,-7.89,7.71))
    g.hanging(-19.81,-7.84,7.79,2.85,.97,group='FrontIvy')
    g.hanging(-11.77,-7.82,7.79,3.92,.66,group='FrontIvy')
    for x in [-22.06,-16.54,-10.73,1.65,16.7,21.84]:
        g.beds((x,-12.83,F,.74,1.18,.61),group='Carpark')
    g.vine(.94,(-10.99,-10.49,.28),(-10.84,-10.59,2.11),(-10.35,-10.61,3.1),(-10.67,-10.57,5.61),(-10.59,-10.58,7.91))
    g.hanging(-10.56,-10.61,7.89,3.58,.71)
    g.hanging(-21.4,-7.81,7.81,4.73,.91)
    g.hanging(22.91,2.01,5.21,2.31,.61)
    g.ledge(.87,(18.6,13.17,.27),(18.66,14.63,3.08),(18.72,14.43,6.19),(18.13,14.47,7.86))
    g.shrubs((14.36,-8.94,F,1.17),(-16.29,-10.23,F,.93))
    if level: g.trees((10.72,6.61,1.45,3.22),(-2.47,4.39,1.34,3.57))
    else: g.hanging(4.01,-7.91,7.75,2.79,.71)


def endcaps(x,kind):
    return [(x+shift,-1.48,F+.165+.45*(1+j%3),kind)
            for j,shift in enumerate((-2.58,-.36,2.22,-1.86,.36))]


SITES['hypermarket']=dict(bounds=(24,16,14),builder=hypermarket,entrance=atrium_remains,front=-7.45,back=14.52,side=22.34,eave=7.75,
    goods=hyper_goods,plant=plant_hyper,
    stock=[endcaps(-15.31,'bag'),endcaps(5.91,'bottle'),endcaps(13.68,'box'),
           [(x,y,F,kind) for x,y,kind in [(16.81,-5.4,'crate'),(16.84,-4.22,'crate'),(16.84,-2.92,'crate'),
                                         (16.83,-1.51,'machinery'),(16.82,.12,'machinery')]]],
    piles=[(-15.17,-6.93),(-4.51,-7.94),(7.41,-7.09),(20.41,-4.41)],
    walls=[((-22.31,-7.25),(-22.31,14.31),3.14,(-18.1,8.48,2.29,2.36)),
           ((-22.26,14.45),(-3.1,14.45),3.39,(-7.64,10.59,2.61,1.76)),
           ((4.6,14.44),(18.52,14.44),2.93,(11.23,10.35,2.47,2.11)),
           ((18.58,-6.48),(18.58,14.44),3.14,(15.11,1.56,2.09,1.64))],
    holes=[(-12.44,-1.3,3.72,0),(-1.34,4.27,3.93,1),(8.69,-2.14,2.7,3),(-2.06,-11.53,1.89,2)])


def growth(site,level):
    w,d,_=site['bounds']
    g=Growth(w,d)
    x,y,b,h=site['side'],site['front'],site['back'],site['eave']
    for i,(start,end,height,(a,c,r,t)) in enumerate(site['walls']):
        if level==2:
            u,v=start
            e,f=end
            def wall(q,z): return (u+(e-u)*q,v+(f-v)*q,z)
            g.vine(.54,wall(.02,F),wall(.08,F+.44),wall(.19,.51),wall(.29,.42+height*.27),wall(.34,.35))
            g.ledge(.59,wall(.47,.39),wall(.61,.44),wall(.73,height*.31+.26),wall(.82,F))
            g.shrubs((a,c,F,.55))
            g.beds((a,c,F,r,r*.68,.49))
    for i,(a,c) in enumerate([(-x+.59,y-.36),(x-.83,y-.48),(-x+.74,b-1.34),(x-1.08,b-1)]):
        g.beds((a,c,F,.44,.59,.47))
    g.shrubs((-x+.52,y-.39,F,.49),(x-.58,b-.96,F,.59))
    if level==2:
        for i,(u,v,r,s) in enumerate(site['holes']):
            g.beds((u-r*.77,v,F,r*.43,r*.56,.53))
            g.shrubs((u+r*.79,v+.24,F,.67))
        g.trees((-x+1.62,b-1.61,F,2.05))
        if site.get('entrance'):
            g.beds((-9.82,-9.37,F,1.73,1.69,.73),(1.51,-7.51,F,1.27,2.63,.58),
                   (-19.26,3.66,F,1.34,4.26,.68),(18.96,4.71,F,.88,2.43,.88),
                   (6.84,11.38,F,2.86,1.42,.66),group='Apron')
            g.shrubs((-10.37,-9.45,F,1.21),(17.43,6.32,F,1.17))
            g.trees((-6.52,9.58,F,4.12),(16.94,-5.38,F,3.32),group='Saplings')
    else:
        g.vine(.73,(-x,y-.19,F),(-x+.32,y-.32,1.38),(-x,y-.36,h*.68),(-x,y-.21,h),(-x+.96,y-.24,h-.17))
        g.hanging(-x+.19,y-.32,h-.15,h*.77,.48)
        g.vine(.61,(-x-.23,b-2.31,F),(-x-.25,b-2.73,h*.48),(-x-.19,b-1.39,h-.16),(-x+.58,b-.89,h))
        g.ledge(.51,(-x+.33,b-.18,h),(-x+1.38,b,h+.04),(-x+2.22,b+.17,h-.48))
        if w==6:
            if not level: g.vine(.49,(5.57,3.06,F),(5.58,3.71,1.23),(5.54,3.81,2.7),(5.54,3.17,3.83))
            g.ledge(.53,(-4.37,-3.36,4.19),(-3.89,-2.61,4.53),(-3.58,-1.45,5.23),(-3.03,-.45,5.73))
            g.ledge(.44,(-5.46,-3.1,3.97),(-5.38,-2.26,4.69),(-5.06,-1.01,5.42),(-4.65,-.4,5.76))
            if level==1: g.shrubs((3.58,.55,1.21,.74))
        else:
            site['plant'](g,level)
    return g.layers()


def build(root,out,key,level):
    site=SITES[key]
    w,d,h=site['bounds']
    parts=[]
    def add(label,fn,*args):
        parts.append((label,(0,0,0),lambda m:fn(m,*args)))
    if level==2:
        for i,wall in enumerate(site['walls']):
            add('Wall%d'%i,remnants,[wall],BRICK,i+21)
        add('Scars',blast_group,site['holes'])
        if site.get('entrance'):
            add('Vestiges',site['entrance'])
            add('Collapse',heap,-7.71,-8.46,2.28,1.49,27,BRICK)
        for i,point in enumerate(site['piles']):
            for j in range(3): add('Bricks%dPile%d'%(i,j+1),brick_pile,point,i,j)
    else:
        site['builder'](add,level==1)
        for i,bay in enumerate(site['stock']):
            assert len(bay)==5
            for j,lot in enumerate(bay):
                add('Bay%d%s%d'%(i,'A' if j<3 else 'B',j%3+1),site.get('goods',merchandise),*lot,i*5+j)
    def shell(m): paving(m,0,0,2*w-.19,2*d-.19,level,compact=True)
    layers=growth(site,level)
    surfaces=dict(concrete='walkup_concrete',brick='bungalow_brick',bond='walkup_bond')
    if level!=2:
        surfaces.update(paint='refinery_paint',alloy='refinery_alloy')
        if key=='grocery': surfaces.update(clay='bungalow_clay',cloth='mill_cotton')
        else: surfaces.update(felt='walkup_felt',sheet='works_sheet',asphalt='refinery_asphalt')
    name='ruined_'+key+('','_damaged','_foundation')[level]
    export(root,out,name,'Retail','Shell',shell,(w,d,h),wood=True,lamps=False,
           tint_all=True,parts=parts,growth=layers,surfaces=RetailFinish(shell,parts,layers,surfaces))


if __name__=='__main__':
    root,out=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    key=sys.argv[sys.argv.index('--kind')+1].removeprefix('ruined_')
    for level in range(3): build(root,out,key,level)
