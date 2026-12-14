"""Stylised terrain props, built with ./tools/asset-build trap_g1 or trap_g2."""
import math
import random
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from civic_mesh import export
from armouries import LAMP


def earth(m):
    # Author above the exporter's datum. The game aligns the turf lip to y=0.
    rng = random.Random(413)
    n = 16 if m.near else 8 if not m.far else 4
    m.box(0, 0, 0, 3.02, 3.02, .085, '815939')
    # Offsets around a square, counterclockwise so walls face inward.
    def ring(radius, z, rough, ripple):
        pts = []
        for side in range(4):
            for i in range(n):
                d = rng.uniform(-rough, rough) if i else 0
                a, b = radius*(2*i/n-1), -radius+d
                x, y = [(a,b),(-b,a),(-a,-b),(b,-a)][side]
                pts.append((x,y,z+rng.uniform(-ripple,ripple)))
        return pts
    bands = [(.0,1.31,0,0),(.21,1.35,.04,.027),(.44,1.39,.025,.03),
             (.53,1.4,.04,.034),(.85,1.43,.04,.04),(1.03,1.45,.02,.022),
             (1.21,1.41,.068,.03),(1.244,1.56,.035,.031),(1.12,1.66,.03,.012)]
    palette = ['67412D','956541','BB895B','956242','7E5033','513724','798039','707538']
    prev = None
    for j, layer in enumerate(bands):
        z, r, rough, ripple = layer
        row = ring(r,z,rough,ripple)
        if prev:
            for i in range(len(row)):
                m.poly([prev[i-1],row[i-1],row[i],prev[i]],palette[j-1])
        prev = row
    if m.far:
        return
    for i in range(82 if m.near else 27):
        a, b = rng.uniform(-1.22,1.22), rng.uniform(-1.22,1.22)
        if i%2:
            z = rng.uniform(.25,1.02)
            b = (1 if i%4==1 else -1)*(1.32+.126*z)
            if i%3: a,b=b,a
        else:
            z = .072
        size = rng.uniform(.026,.092)
        m.block(a,b,z,size*1.44,size,size*.69,rng.choice(['917052','AD906A','76614D']),.01,.64)
    # Ragged grass silhouette and exposed root wisps at the rim.
    for i in range(350 if m.near else 95):
        a, b = rng.uniform(-1.51,1.51), rng.choice([-1,1])*rng.uniform(1.415,1.59)
        if i%2: a,b=b,a
        for j in range(3 if m.near else 1):
            dx, dy = rng.uniform(-.068,.068),rng.uniform(-.06,.06)
            p = [(a-dx*.51,b-dy*.51,1.18),(a+dx*.51,b+dy*.51,1.18),
                 (a+dy*1.7,b-dx*1.7,rng.uniform(1.28,1.4))]
            color = rng.choice(['9DA14F','7A8837','C0AE55','657334'])
            m.poly(p,color)


def points(m):
    rng = random.Random(24)
    for i in range(16):
        x = (i%4-1.5)*.601+rng.uniform(-.095,.095)
        y = (i//4-1.5)*.601+rng.uniform(-.095,.095)
        tip = rng.uniform(.79,1.16)
        dx,dy = rng.uniform(-.083,.083),rng.uniform(-.083,.083)
        width = rng.uniform(.082,.123)
        count = 9 if m.near else 6 if not m.far else 4
        def ring(z,r,lean):
            return [(x+dx*lean+r*math.cos(k*math.tau/count),y+dy*lean+r*math.sin(k*math.tau/count),z)
                    for k in range(count)]
        base = ring(.05,width,0)
        split = ring(tip-.25,width*.92,.77)
        top = ring(tip,.006,1)
        for j in range(count):
            m.poly([base[j-1],base[j],split[j],split[j-1]],rng.choice(['wood_936247','wood_BA8666','wood_AC7D5F']))
            m.poly([split[j-1],split[j],top[j],top[j-1]],rng.choice(['FFD68C','F4C27D','EBB372']))
        m.poly(top,'FFDB9D')


# Five exaggerated miniature game tokens, matching the concept sheet.
TOKENS = [(-2.8,-2.85,.18),(2.96,-2.74,-.2),(-.12,.2,.08),(-2.8,2.68,.25),(2.91,2.67,-.16)]


def field(m):
    for x in (-4.91,4.91):
        for y in (-4.91,4.91):
            m.block(x,y,0,.18,.18,.76,'DEA328',.019,.94,'FFDA69')
            if not m.far:
                m.box(x,y,.23,.18,.18,.07,'735C32',.02)
                m.box(x,y,.66,.175,.175,.055,'FFDA6B',.019)
    for x,y,angle in TOKENS:
        start = len(m.vertices)
        n = 10 if m.near else 6 if not m.far else 4
        def arc(width, depth, z):
            pts = []
            for i in range(n+1):
                t = i*2/n-1
                pts.append((t*width,.168*t*t-depth,z))
            return pts + [(u,v+2*depth,h) for u,v,h in reversed(pts)]
        m.solid([arc(.60,.11,.08),arc(.63,.15,.255),arc(.63,.15,.58),
                 arc(.575,.107,.66)],'677047','92955E')
        if not m.far:
            m.solid([arc(.625,.151,.31),arc(.625,.151,.335)],'474C36')
            m.solid([arc(.562,.111,.66),arc(.538,.091,.696)],'485037','92955E')
            for side in [-1,1]:
                m.box(side*.28,.038,.68,.127,.117,.066,'495037',.023)
                if m.near:
                    m.box(side*.53,.12,.318,.063,.266,.255,'545B3A',.018)
        m.box(0,-.075,.52,.325,.28,.226,'444B35',.048)
        m.post((0,-.186,.628),(0,-.241,.628),.126,'312D26',sides=10 if m.near else 6)
        for i in range(start,len(m.vertices)):
            u,v,z=m.vertices[i]
            m.vertices[i]=(x+u*math.cos(angle)-v*math.sin(angle),y+u*math.sin(angle)+v*math.cos(angle),z)


def glow(m):
    for x,y,a in TOKENS:
        cx,cy=x+.24*math.sin(a),y-.24*math.cos(a)
        n=10 if m.near else 6
        m.solid([[(cx+r*math.cos(k*math.tau/n),cy+r*math.sin(k*math.tau/n),z)
                  for k in range(n)] for z,r in [(.55,.051),(.625,.099),(.699,.064)]],LAMP)


if __name__ == "__main__":
    project,output,kind=[sys.argv[sys.argv.index(k)+1] for k in ('--project','--output','--kind')]
    pit=kind=='trap_g1'
    export(Path(project),Path(output),kind,'Trap','Pit' if pit else 'Field',earth if pit else field,
           (1.71,1.71,1.4) if pit else (5,5,.8),wood=pit,lamps=not pit,
           parts=[('Points' if pit else 'Lights',(0,0,0),points if pit else glow)],
           markers=[] if pit else [('Glow%d'%i,(x+.24*math.sin(a),y-.24*math.cos(a),.63))
                                   for i,(x,y,a) in enumerate(TOKENS)],
           lamp_color=(1,.014,.001,1))
