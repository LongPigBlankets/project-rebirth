"""Western salvage landmark. Build with ./tools/asset-build ruined_garage.
Metres, ground z=.08, open bay facing -Y (south in Godot).
"""
from math import cos, sin, tau
from pathlib import Path
import random
import sys

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export

WALL = 'wall_FFFFFF'
RUST, IRON, STEEL, RIM = '894A31', '433832', '605E57', 'AAA296'
MORTAR, STONE = '958875', 'C6B9A2'
BRICKS = ['944E37','A8593F','B56949','894332','BF7754','A86045']
FLOOR = .16


def masonry(path):
    """Bake one elevation map for the weathered render, showing brick through chips."""
    rng = np.random.default_rng(274)
    n = 1024
    z,x = np.mgrid[0:n,0:n].astype('f')/n
    def noise(cols,rows):
        a = rng.standard_normal((rows+1,cols+1)).astype('f')
        u,v = x*cols,z*rows
        i,j = u.astype(int),v.astype(int)
        fx,fy = u-i,v-j
        return ((1-fx)*a[j,i]+fx*a[j,i+1])*(1-fy)+((1-fx)*a[j+1,i]+fx*a[j+1,i+1])*fy
    grit = noise(768,512)
    chips = noise(110,80)+.63*noise(270,190)+.4*grit
    rain = noise(92,4)
    stain = noise(9,6)+.6*noise(22,15)+.34*rain
    courses = z*32+.035*chips
    bond = x*20+.5*(np.floor(courses)%2)+.017*chips
    shade = rng.uniform(.75,1.12,(33,22))[np.floor(courses).astype(int),np.floor(bond).astype(int)]
    brick = shade[...,None]*[174,92,62]
    mortar = (courses%1<.078) | (bond%1<.044)
    brick[mortar] = [152,132,113]
    dist = z*4
    worn = stain+.43*chips + .98*(abs(x-.5)>.39)+.65*(dist<.4)+.38*(dist>2.56)
    plaster = np.where((dist<1.13+.009*chips)[...,None],[82,115,125],[198,184,157])
    plaster = np.where(((dist<1.24) & (chips>1.52))[...,None],[171,156,137],plaster)
    rgb = np.where((worn>.98)[...,None],brick,plaster)
    rgb *= (1+.063*chips+.047*rain+.05*grit-.19*np.exp(-((worn-.97)/.11)**2)
            -.39*np.clip(1-dist/.61,0,1))[...,None]
    pixels = np.ones((n,n,4),dtype='f')
    pixels[:,:,:3] = np.clip(rgb/255,0,1)
    image = bpy.data.images.new(path.stem,width=n,height=n,alpha=False)
    image.pixels.foreach_set(pixels.ravel())
    image.file_format='PNG'
    image.filepath_raw=str(path)
    image.save()
    bpy.data.images.remove(image)


def floor_and_pallet(m):
    m.box(0,0,0,5.94,5.94,.142,'796D60')
    rng=random.Random(409)
    for i in range(4):
        for j in range(4):
            m.box((i-1.5)*1.48,(j-1.5)*1.48,.14,1.471,1.471,.02,
                  rng.choice(['978877','9B8B7B','938576','A19383']))
    if m.near:
        for x,y in [(-1,-2.95),(2.38,-2.91),(-1.75,.21),(.28,-.02),(-2.44,1.21)]:
            for i in range(7):
                u,v=x+rng.uniform(-.13,.13),y+rng.uniform(.06,.23)
                m.poly([(x-.009,y,.162),(x+.009,y,.162),(u+.007,v,.162),(u-.007,v,.162)],'574E43')
                x,y=u,v
    # The empty pallet remains in the salvaged shell.
    for x in (-.61,-.055,.5):
        m.box(x,-1.32,FLOOR,.113,1.32,.113,'wood_9E795A')
    for j in range(7 if not m.far else 1):
        m.box(-.055,-1.32+(j-3)*.186 if not m.far else -1.32,.273,
              1.32,.16 if not m.far else 1.31,.048,'wood_D2AC7E')
    if m.near:
        for x in (-.61,.50):
            for j in range(7):
                m.box(x,-1.32+(j-3)*.186,.321,.021,.021,.004,IRON)


def shell(m):
    # Sections stop at the broken courses. The right-hand window is a real opening.
    m.box(0,2.73,FLOOR,5.72,.26,3.06,WALL)
    m.box(-2.73,-.13,FLOOR,.26,5.46,2.94,WALL)
    m.box(-2.51,-2.73,FLOOR,.7,.26,2.68,WALL)
    m.box(2.73,.535,FLOOR,.26,2.55,1.01,WALL)
    m.box(2.73,.535,2.76,.26,2.55,.41,WALL)
    m.box(2.73,2.205,FLOOR,.26,.79,3.01,WALL)
    m.box(2.73,-1.80,FLOOR,.26,2.12,1.54,WALL)
    rng=random.Random(331)
    if m.far:
        m.box(2.73,-1.11,1.70,.26,.74,.88,'AD8770')
        m.box(2.73,-1.94,1.70,.26,.92,.32,'A4583D')
    else:
        for j,count in enumerate([7,6,4,3,2,2,1]):
            for i in range(count):
                m.box(2.73,-.74-(i+.5)*.30,1.70+j*.123,.27,.291,.121,
                      rng.choice(BRICKS),.008)
        for x,y,h,step,n in [(2.73,-.74,3.17,.295,11),(-2.73,-2.6,3.1,.305,17)]:
            if m.near:
                for i in range(n):
                    m.box(x,y+(i+.5)*step,h,.266,step-.012,rng.uniform(.075,.125),rng.choice(BRICKS),.011)
            else:
                m.box(x,y+step*n*.5,h,.266,step*n,.102,'A35C40')
    m.box(2.741,.535,1.12,.403,2.72,.103,STONE,.02)
    m.box(2.73,.535,2.74,.32,2.81,.124,MORTAR,.01)
    for i in range(5):
        m.box(2.751,-.74+i*.6375,1.21,.076,.057,1.54,IRON)
    for i in range(4):
        m.box(2.751,.535,1.19+i*.507,.081,2.55,.047,STEEL)
    if not m.far:
        for i,j in [(0,0),(0,2),(1,1),(2,2),(3,0),(3,1),(3,2)]:
            y,z=-.74+i*.6375,1.21+j*.507
            outline=[(0,0),(.62,0),(.62,.48),(.47,.20),(.29,.31),(.14,.12),(0,.47)]
            m.poly([(2.755,y+u,z+v) for u,v in outline],'67797B')
    # Torn shutter and shortened lintel on the remaining pier.
    m.box(-1.81,-2.722,2.84,2.10,.34,.285,STONE,.03)
    m.rod((-2.41,-2.57,2.19),(-1.29,-2.57,2.84),.055,RUST)
    m.post((-2.22,-2.72,2.675),(-.83,-2.72,2.675),.142,RUST,sides=10 if m.near else 5)
    m.box(-2.16,-2.758,FLOOR,.084,.136,2.52,IRON)
    if m.far:
        m.box(-1.66,-2.72,1.57,.98,.08,1.03,'42718B')
    else:
        for i in range(12):
            length=1.25-i*.075+rng.uniform(-.073,.073)
            z=2.49-.106*i
            m.box(-2.15+length/2,-2.747,z,length,.067,.108,'436984')
            m.box(-2.15+length/2,-2.784,z,length,.032,.022,'7192A3')
            if m.near: m.box(-2.163+length,-2.778,z,.046,.035,.101,RUST)


def roof(m):
    # Through truss to the lintel and shortened return on the window side.
    for x,front in [(-1.98,-2.58),(1.60,.04)]:
        length=2.68-front
        mid=front+length/2
        for h in (2.825,3.215):
            m.box(x,mid,h,.135,length,.105,RUST)
        n=round(length/.45)
        if not m.far:
            for j in range(n):
                a,b=(2.9,3.235) if j%2==0 else (3.235,2.9)
                m.post((x,front+j*length/n,a),(x,front+(j+1)*length/n,b),.046,IRON,sides=4)
        for y in (front+.05,2.62):
            m.box(x,y,2.82,.153,.097,.50,IRON)
    m.box(2.185,.105,2.81,1.33,.124,.113,RUST)
    m.box(0,1.67,3.22,5.71,.09,.23,IRON)
    m.box(0,2.74,3.22,5.71,.15,.136,IRON)
    rng=random.Random(41)
    n=108 if m.near else 48 if not m.far else 12
    for i in range(n):
        u=i/n
        x=-2.92+5.84*u
        front=1.43+.14*sin(u*27)+.07*sin(u*93)
        if .22<u<.29 or .71<u<.77: front=1.92
        z=3.355+(.052 if i%2 else 0)
        def profile(a,b):
            return z+.052*(a-x)*n/5.84*(-1 if i%2 else 1)+.088*(2.94-b)
        if m.near:
            split=rng.uniform(1.95,2.75)
            m.slab(x,x+5.84/n,front,split,profile,.024,rng.choice(['7A6A5F','8B7F72','7E6957','8C6146','8A664F','8C8980']))
            front=split
        m.slab(x,x+5.84/n,front,2.943,profile,.024,rng.choice(['877974','966746','93877C']))
    m.box(0,2.933,3.244,5.88,.128,.123,STEEL)
    m.rod((2.91,2.93,3.28),(2.91,2.48,2.99),.066,RUST)
    m.rod((2.91,2.48,3.0),(2.91,2.48,.38),.06,STEEL)
    if m.near:
        for z in (.42,1.9,2.91): m.box(2.91,2.48,z,.152,.15,.052,RUST,.018)


def clutter(m):
    # Rear tool chest, wheel and loose bricks.
    m.box(-.78,2.24,.16,1.11,.54,1.08,'783E30',.035)
    m.box(-.78,2.24,1.24,1.16,.60,.055,'633F36',.018)
    if not m.far:
        for i in range(5):
            h=.23+i*.193
            m.box(-.78,1.948,h,1.03,.069,.17,'A44938',.01)
            m.box(-.78,1.9,h+.096,.86,.044,.031,RIM)
        m.post((-.93,2.20,1.29),(-.93,2.20,1.52),.111,STEEL,end=IRON)
        m.box(-.52,2.24,1.29,.22,.21,.154,MORTAR)
        n=22 if m.near else 12
        for i in range(n):
            a,b=tau*i/n,tau*(i+1)/n
            def tyre(angle):
                return [(-1.94+cos(angle)*r,2.31+d,.576+sin(angle)*r)
                        for r,d in [(.235,-.11),(.36,-.11),(.414,-.064),(.414,.086),(.34,.127),(.235,.116)]]
            m.solid([tyre(a),tyre(b)],'312E29')
        rng=random.Random(77)
        for x,y in [(-1.25,1.4),(-.87,1.24),(-.99,1.63),(2.26,-1.4),
                    (-2.23,-1.83),(-2.24,-1.37),(2.05,2.33),(2.21,2.06)]:
            begin=len(m.vertices)
            m.box(x,y,FLOOR,.26,.15,rng.uniform(.081,.125),rng.choice(BRICKS),.012)
            angle=rng.uniform(-1,1)
            for i in range(begin,len(m.vertices)):
                u,v,z=m.vertices[i]
                m.vertices[i]=(x+(u-x)*cos(angle)-(v-y)*sin(angle),
                               y+(u-x)*sin(angle)+(v-y)*cos(angle),z)
    else:
        m.post((-1.94,2.20,.56),(-1.94,2.41,.56),.40,'302C28',sides=8)


def ivy(m):
    rng=random.Random(39)
    leaves=['505C25','8B943D','797F33','475922','B0AF4D','64712A']
    # Folded clusters trail over the front left pier and return onto the lintel.
    count=575 if m.near else 106 if not m.far else 33
    for i in range(count):
        t=i/count
        if t<.60:
            z=.26+t*4.8
            x=-2.63+.08*sin(5*z)+rng.uniform(-.21,.21)
            y=rng.uniform(-2.936,-2.875)
        elif t<.85:
            x=-2.77+(t-.6)*5.2
            y=rng.uniform(-2.93,-2.60)
            z=3.16+.044*sin(10*x)+rng.uniform(-.02,.052)
            if y< -2.9: z-=rng.uniform(.02,.36)
        else:
            x=-2.902
            y=-2.77+rng.uniform(0,1.12)
            z=3.03-rng.uniform(0,1.7)
        size=rng.uniform(.090,.172) if m.near else .158 if not m.far else .20
        color=rng.choice(leaves)
        a=rng.uniform(-1,1)
        dx,dy=(size*.44*cos(a),size*.32*sin(a)) if t<.85 else (0,size*.45)
        ridge=(x+.021,y-.021,z+.014)
        # Two visible facets per leaf.
        for s in [-1,1]:
            start=(x,y,z+.46*size)
            edge=(x+s*dx,y+s*dy,z+.3*size)
            tip=(x+size*.21,y-.018,z-size*.62)
            m.poly([start,edge,tip,ridge] if s<0 else [start,ridge,tip,edge],color)
    if m.near:
        for i in range(95):
            a=rng.uniform(-2.83,2.83)
            x,y=(a,-2.84) if i%2 else (2.51,a)
            if y==-2.84 and abs(x)<1.57: continue
            for j in range(4):
                m.poly([(x-.016,y,.142),(x+.016,y,.142),
                        (x+rng.uniform(-.06,.06),y+rng.uniform(-.1,.1),rng.uniform(.23,.39))],
                       rng.choice(leaves))


def salvage(m):
    # Compact engine on its timber skid. The teal cover and pulleys face the player.
    m.box(-.06,-1.30,.321,.53,.915,.227,'413B34',.06)
    m.box(-.06,-1.30,.545,.717,.94,.381,'665849',.064)
    m.box(-.06,-1.30,.92,.744,1.00,.087,'9C9584',.04)
    m.box(-.06,-1.30,1.007,.56,.971,.202,'437989',.074)
    m.box(-.06,-1.30,1.203,.442,.847,.022,'6297A2',.04)
    if not m.far:
        m.post((-.11,-1.59,1.22),(-.11,-1.59,1.27),.073,IRON)
        m.post((-.424,-1.675,1.066),(-.424,-.905,1.066),.074,STEEL)
        m.post((.52,-1.696,.60),(.52,-.9,.60),.073,RUST)
        for i in range(4):
            y=-1.62+i*.211
            m.post((.27,y,.883),(.479,y,.842),.061,'9A6444')
            m.post((.469,y,.849),(.52,y,.596),.062,'946047')
            if m.near:
                for x in [-.275,.155]:
                    m.post((x,y,1.198),(x,y,1.23),.022,RIM,sides=6)
                m.post((-.40,y,1.05),(-.28,y,1.18),.032,IRON)
        for x,z,r in [(-.07,.582,.185),(.155,.916,.103),(-.264,.898,.123)]:
            for y,radius,c in [(-1.836,r,IRON),(-1.895,r*.77,STEEL),(-1.932,r*.32,RIM)]:
                m.post((x,y+.074,z),(x,y,z),radius,c,sides=14 if m.near else 8)
        for x in [-.245,.106]:
            m.rod((x,-1.877,.59),(x+.064,-1.877,.929),.021,'332F2D')
    for y in [-1.65,-1.10]:
        x=.847
        m.box(x,y,FLOOR,.26,.45,.565,'A53D2B',.034)
        m.block(x,y,.72,.26,.45,.07,'A84933',.036,.87)
        m.box(x,y,.78,.074,.29,.09,IRON)
        if m.far: continue
        m.box(x,y,.854,.098,.329,.045,'BB543A',.013)
        m.box(x,y,.789,.08,.175,.065,'392D26')
        m.post((x,y-.154,.776),(x,y-.154,.839),.052,STEEL)
        for s in [-1,1]:
            m.rod((x+.129,y-.147,.438+s*.175),(x+.129,y+.147,.438-s*.175),.014,'D46548')
        for z in [.186,.671]:
            m.box(x,y,z,.272,.462,.024,'7A3123',.035)


def garage(m):
    floor_and_pallet(m)
    shell(m)
    roof(m)
    clutter(m)
    ivy(m)


if __name__ == '__main__':
    project,output=[Path(sys.argv[sys.argv.index(k)+1]) for k in ('--project','--output')]
    wall=output/'garage_masonry.png'
    masonry(wall)
    export(project,output,'ruined_garage','Garage','Shell',garage,(3,3,3.65),
           wood=True,lamps=False,parts=[('Salvage',(0,0,0),salvage)],wall_map=wall)
