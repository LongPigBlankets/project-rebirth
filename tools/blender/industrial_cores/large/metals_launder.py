"""A refractory-lined, gravity-fed launder with a dedicated station mouth."""
from equipment import *

# Each XY turn has a 45 degree intermediate run to avoid square pockets.
LINE = [(9.72,18.76),(9.72,-10.49),(10.55,-11.32),
        (14.66,-11.32),(15.48,-12.14),(15.48,-29.18),(16.30,-30),(20,-30)]
FALL = .039
HALF = .322


def courses(m,points,levels,half=HALF,*,outlet=None,open_bank=None):
    """Swept rectangles with shared miter planes. Z denotes the liquid surface."""
    normals=[]
    for (x,y),(u,v) in zip(points,points[1:]):
        d=hypot(u-x,v-y)
        normals.append(((y-v)/d,(u-x)/d))
    miters=[]
    for (a,b),(c,d) in zip([normals[0]]+normals,normals+[normals[-1]]):
        scale=1/(1+a*c+b*d)
        miters.append(((a+c)*scale,(b+d)*scale))
    def pt(i,l,h):
        x,y=points[i]
        a,b=miters[i]
        return (x+l*a,y+l*b,levels[i]+h)
    for i in range(len(normals)):
        if outlet and i==len(normals)-1:m.group(outlet)
        def strip(l,r,b,t,mat):
            m.m.solid([[pt(i,l,z),pt(i+1,l,z),pt(i+1,r,z),pt(i,r,z)] for z in (b,t)],mat)
        strip(-half-.201,half+.201,-.445,-.307,'gun')
        strip(-half-.152,half+.152,-.307,-.142,'brick')
        for side in (-1,1):
            if open_bank==(i,side):continue
            def edge(a,b,z,h,mat):
                l,r=sorted((side*(half+a),side*(half+b)))
                strip(l,r,z,h,mat)
            edge(.144,.211,-.34,.115,'iron')
            edge(0,.144,-.149,.168,'clay')
            edge(.133,.23,.104,.171,'steel')
            edge(0,.031,-.137,.016,'ember')
        strip(-half+.031,half-.031,-.137,0,'molten')


def support(m,x,y,z,dx,dy):
    base=.445 if x>=16 else (.16 if y<=-29.21 else .11)
    m.box(x,y,base,.562,.552,.184,'concrete')
    m.box(x,y,base+.184,.44,.443,.083,'gun')
    m.box(x,y,base+.267,.22,.22,z-base-.824,'iron')
    m.box(x,y,z-.575,.19+1.03*abs(dy),.19+1.03*abs(dx),.146,'steel')
    for s in (-1,1):
        u,v=x+s*.567*dy,y-s*.567*dx
        m.beam((x,y,z-.883),(u,v,z-.541),.073,.084,'gun')
        m.box(u,v,z-.541,.112,.112,.647,'steel')
        m.box(u,v,z-.189,.126,.126,.088,'oxide')


def launder(m,pot,rows):
    out=m.ends['east_south']
    assert tuple(out[:2])==LINE[-1]
    levels=[out[2]]
    for (x,y),(u,v) in reversed(list(zip(LINE,LINE[1:]))):
        levels.insert(0,levels[0]+FALL*hypot(u-x,v-y))
    m.group('Molten channel / run')
    courses(m,LINE[:-1],levels[:-1])
    # Open at the outboard face so another module can continue the run.
    m.group('Molten channel / station')
    courses(m,LINE[-2:],levels[-2:])
    for i,((x,y),(u,v)) in enumerate(zip(LINE,LINE[1:])):
        length=hypot(u-x,v-y)
        dx,dy=(u-x)/length,(v-y)/length
        if length<1.5:continue
        n=ceil(length/2.37)
        for j in range(n):
            t=(j+.5)*length/n
            support(m,x+dx*t,y+dy*t,levels[i]-FALL*t,dx,dy)
    m.group('Molten channel / head stop')
    x,y=LINE[0]
    m.box(x,y+.062,levels[0]-.366,1.063,.126,.531,'brick')
    m.box(x,y+.156,levels[0]-.42,1.104,.079,.59,'gun')
    # Individual side taps spill over the inner wall. The three weirs sit at
    # different heights, all below bath level and above the descending run.
    for y in rows:
        m.group('Crucible tap %g'%y)
        v=y-1.46
        z=levels[0]-(LINE[0][1]-v)*FALL
        start=pot+1.79
        end=LINE[0][0]-.052
        courses(m,[(start,v),(end,v)],[z+.833,z+.654],.205)
        m.box(end+.019,v,z-.023,.117,.346,.68,'molten')
        for s in SIDES:
            m.box(pot+2.39,v+s*.431,z+.312,.429,.124,.752,'graphite')
            m.rod((pot+2.55,v+s*.431,z+.842),(pot+2.712,v+s*.431,z+.842),.07,'brass',8)
        m.box(pot+2.39,v,z+1.048,.442,.998,.116,'oxide')
