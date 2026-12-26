"""Full-scale works kit. Metres, X east, Y north, local grade at Z=0."""
from works import *
palette.update(peacock='145F68',railred='AC392A',tank='DCD8CA',china='436987',sage='677C5F')
metals.update(['peacock','railred','tank','china','sage'])
SIDES=(-1,1)
def plinth(m,x,y,w,d):
    m.box(x,y,.102,w,d,.32,'concrete',.06)
    m.box(x,y,.42,w-.18,d-.18,.074,'gun')

def rack(m,x,y,stop,z=4.1,n=6,cross=False,offsets=None):
    """Parallel services, supports and union bands. Coordinates start on the first bent."""
    def pt(u,v,h):return (v,u,h) if cross else (u,v,h)
    def box(u,v,h,w,d,t,k):m.box(*pt(u,v,h),d if cross else w,w if cross else d,t,k)
    count=ceil(abs(y-stop)/6.5)
    span=n*.382+.28
    for j in range(count+1):
        v=y+(stop-y)*j/count
        if offsets: v+=offsets.get(j,0.)
        if abs(x)==17.99 and abs(abs(v)-30)<3:v=math.copysign(33.6,v)
        for s in SIDES:
            u=x+s*span/2
            box(u,v,.11,.41,.48,.39,'concrete')
            box(u,v,.5,.14,.179,z-.64,'graphite')
            m.beam(pt(u,v,z-1.02),pt(u-.46*s,v,z-.221),.091,.11,'gun')
        box(x,v,z-.32,span+.33,.22,.208,'graphite')
    for j in range(n):
        u=x+.382*(j-(n-1)*.5);r=[.158,.108,.137,.16][j%4]
        h=z-.112+r
        m.rod(pt(u,y,h),pt(u,stop,h),r,['inox','steel','viridian','silver','brass','inox'][j%6],16)
        for t in range(count):
            v=y+(stop-y)*(t+.56)/count
            m.rod(pt(u,v-.062,h),pt(u,v+.062,h),r+.051,'gun',16)
        for v in [y,stop]:
            m.roundpipe([pt(u,v,h),pt(u,v+(.62 if v==stop else -.62),h),pt(u,v+(.62 if v==stop else -.62),.12)],r,'steel')
            box(u,v+(.62 if v==stop else -.62),.107,.359,.41,.105,'iron')

def stations(m,side_rack=rack):
    m.ends={}
    for s in SIDES:
        m.group('Services / '+('west' if s<0 else 'east'))
        side_rack(m,17.99*s,-56,56,n=5)
        for v in [-30,30]:
            key=('west' if s<0 else 'east')+('_north' if v>0 else '_south')
            m.group('Transfer station / '+key)
            x=s*18
            m.box(x,v,.11,4,6,.258,'concrete',.088)
            m.box(x,v,.37,3.94,5.9,.075,'gun')
            for d in [-2.81,2.81]:
                for u in [-1.64,1.64]:m.box(x+u,v+d,.42,.157,.165,4.6,'graphite')
                m.box(x,v+d,4.84,3.54,.179,.23,'yellow')
            m.box(x,v,5.04,3.85,5.95,.128,'peacock')
            for j in range(10):m.box(x,v-2.83+j*.623,5.158,3.84,.052,.068,'galv')
            for j in range(5):
                # Leave the central opening free for the metal launder.
                if m.name in ('metals','metals_g2') and key=='east_south' and j==2:continue
                y=v+(j-2)*1.057;u=x+(j-2)*.382
                m.roundpipe([(s*19.92,y,1.52),(u,y,1.52),(u,y,4.12)],.157,'inox',.337)
                m.rod((s*19.788,y,1.52),(s*20,y,1.52),.296,'gun',24)
                m.rod((s*19.895,y,1.52),(s*19.958,y,1.52),.321,'yellow',24)
                collar(m,u,y,2.42,.241,'gun',.149,6)
                m.rod((u,y,2.4),(u+s*.32,y,2.4),.039,'brass')
                m.ring(u+s*.32,y,2.4,.176,.031,'red','X',18)
                m.box(s*19.47,y,.433,.135,.16,.97,'steel')
            m.ends[key]=[s*20,v,1.52]
    m.group('Service trenches')
    for y in [-30,30]:
        m.box(0,y,.105,32,1.46,.035,'gun')
        for j in range(80):m.box(-15.8+j*.4,y,.139,.362,1.4,.019,'steel')
        for sign in SIDES:m.box(0,y+.78*sign,.105,31.9,.093,.012,'yellow')

def steps_tower(m,x,y,z):
    n=ceil(z/2.91)
    land=stairs(m,x,y,z,n)
    for i in range(1,n):
        h=.11+i*(z-.11)/n
        for s in SIDES:
            m.box(x+s*1.04,y,h-.15,.135,2*(land-y)+.97,.157,'graphite')
    return land

def pump(m,x,y,k='china',size=1):
    plinth(m,x,y,4.32*size,1.87*size)
    z=.51+.82*size
    drive(m,x+.56*size,y,z,k,2.365*size,.706*size)
    for v in SIDES:m.box(x+.56*size,y+.413*size*v,.484,1.94*size,.228,.434*size,k)
    m.rod((x-1.86*size,y,z),(x-.78*size,y,z),.751*size,'gun',32)
    m.roundpipe([(x-1.29*size,y,z),(x-1.29*size,y,z+1.47*size),(x-1.29*size,y+1.32*size,z+1.47*size),(x-1.29*size,y+1.32*size,.117)],.167*size,'inox')
    collar(m,x-1.29*size,y,z+.91*size,.226*size,'steel',.103,8)
    m.roundpipe([(x-1.78*size,y,z),(x-2.28*size,y,z),(x-2.28*size,y,.11)],.132*size,'steel')
    m.rod((x-.7*size,y,z),(x-.7*size,y,z+.91*size),.046,'brass')
    dial(m,x-.7*size,y,z+.97*size)

def padfloor(m):
    m.group('Expansion joint slab')
    m.box(0,0,0,40,120,.093,'mortar',.05)
    for i in range(10):
        for j in range(30):m.box(i*4-18,j*4-58,.09,3.973,3.973,.019,m.vary('paving'),.012)

def sphere(m,x,y,r):
    h=r+2.31
    m.oval(x,y,h,r,r,r,'tank',56)
    for a in [-.51,0,.51]:
        m.ring(x,y,h+r*sin(a),r*cos(a),.041,'steel','Z',56)
    for j in range(8):
        t=j*pi/4
        u=x+.917*r*cos(t);v=y+.917*r*sin(t)
        m.cyl(u,v,.11,.457,.52,'concrete')
        m.cyl(u,v,.63,.17,h-r*.227-.63,'graphite',16)
        m.beam((u,v,.77),(x+.917*r*cos(t+.7854),y+.917*r*sin(t+.7854),h*.565),.106,.13,'steel')
    m.cyl(x,y,h+r-.18,.546,.58,'silver')
    m.ring(x,y,h+r+.96,1.14,.041,'yellow')
    for j in range(8):
        a=j*pi/4;m.cyl(x+1.14*cos(a),y+1.14*sin(a),h+r-.25,.035,1.21,'yellow',8)
    m.roundpipe([(x,y,h+r+.226),(x,y,h+r+1.51),(x+r+.355,y,h+r+1.51),(x+r+.355,y,.108)],.126,'galv',.52)
    m.roundpipe([(x,y,2.65),(x,y,.99),(x,y-r,.99),(x,y-r,.121)],.15,'steel')
    m.box(x+r+.157,y,h,.44,.138,.16,'graphite')


    # Independent caged approach to the top of the sphere.
    v=y-r-.462
    cage(m,x,v,.11,h+r+.37)
    deck(m,x-.48,x+.48,v+.02,y-.96,h+r+.231,'lr')
    for j in SIDES:m.beam((x+j*.431,y-r+.284,h+1.01),(x+j*.431,v+.29,h+r+.137),.125,.11,'steel')
    valve(m,x,y-r-.154,.96,.28,'red')
