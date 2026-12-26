"""Rear product lines. Each receiver feeds a separate +Y pipe at the plot boundary."""
import json
from polymer_finish import *

TANKS=(-15,-11,-7,-3)
SOLIDS=-1
HEIGHT=.65
FACE=60


def dock_markers(scene):
    data={}
    for i,x in enumerate((*TANKS,SOLIDS),1):
        bulk=x==SOLIDS
        name='pipe_out_bulk' if bulk else 'pipe_out_%d'%i
        spec=dict(point=[x,FACE,HEIGHT],mode='bulk' if bulk else 'fluid',
                  source='Solids feeder' if bulk else 'Rear receiver %d'%i)
        data[name]=spec
        ob=bpy.data.objects.new('Dispatch_'+name,None)
        scene.collection.objects.link(ob)
        ob.location=spec['point']
        ob.empty_display_size=.16
        ob['direction']='+Y'
        ob['mode']=spec['mode']
        ob['kind']='out'
    scene['dispatch']=json.dumps(data)
    return data


def mouth(m,x,bulk=False):
    """A hollow, recessed bore with an annular gasket, not a capped cylinder."""
    z=HEIGHT
    color='ochre' if bulk else 'bluecoat'
    bore=.235 if bulk else .185
    r=bore+.061
    def point(j,y,r):
        a=tau*j/40
        return (x+r*cos(a),y,z+r*sin(a))
    # Lay the metal wall over a short dark socket. Only the mating annulus reaches Y=60.
    m.rod((x,59.18,z),(x,59.34,z),r,'graphite',40)
    m.rod((x,59.336,z),(x,59.346,z),bore,'black',40)
    section=[(59.31,r),(59.76,r),(59.76,r+.16),(59.957,r+.16),
             (59.957,r+.043),(FACE,r+.043),(FACE,bore),(59.34,bore)]
    # Revolve the profile with shared rims. The return faces form the inside wall.
    start=len(m.m.vertices)
    for y,w in section:
        m.m.vertices.extend(point(j,y,w) for j in range(40))
    for i,k in enumerate(('stainless','steel',color,'steel','gun','silver','graphite','gun')):
        a=start+i*40
        b=start+((i+1)%len(section))*40
        for j in range(40):
            n=(j+1)%40
            m.m.face((a+j,b+j,b+n,a+n),k)
    for j in range(10):
        a=tau*j/10
        p=x+(r+.099)*cos(a)
        q=z+(r+.099)*sin(a)
        m.rod((p,59.716,q),(p,59.99,q),.034,'silver',6)
    m.box(x,59.413,.11,1.09,.546,.198,'concrete',.042)
    m.box(x,59.413,.308,.357,.311,.224,'graphite')
    m.ring(x,59.438,z,r+.014,.031,'gun','Y',40)


def receiver(m,i,x):
    m.group('Rear receiver %d'%i)
    z=2.622
    drum(m,x,50,z,1.534,10.43,'shell','Y',True)
    for v in (45.85,47.87,50,52.13,54.15):
        m.ring(x,v,z,1.543,.025,'steel','Y',48)
    for v in (46.51,53.49):
        m.rod((x,v-.097,z),(x,v+.097,z),1.578,'bluecoat',48)
        for s in SIDES:
            m.box(x+s*1.268,v,.392,.163,.418,1.508,'gun')
            m.cyl(x+s*1.266,v+.242,.388,.071,.121,'brass',6)
    # Branch into a different product line for each receiver.
    v=42.247+.382*(i-2.5)
    h=6.61-.112+(.158,.108,.137,.16)[i-1]
    m.roundpipe([(x,v,h),(x,v,7.81),(x,46.51,7.81),(x,46.51,4.021)],.174,'inox',.611)
    for a,b in ((46.51,4.36),(46.51,5.99)):
        union(m,(x,a,b),(0,0,1),.174,10)
    m.box(x,46.51,5.093,.489,.452,.442,'bluecoat',.049)
    m.cyl(x,50,4.003,.432,.379,'steel',36)
    collar(m,x,50,4.419,.519,'bluecoat',.114,16)
    m.cyl(x,50,4.486,.385,.067,'galv',36)
    m.roundpipe([(x-.158,50,4.538),(x-.158,50,4.71),(x+.158,50,4.71),
                 (x+.158,50,4.538)],.033,'gun',.077)
    # Two safety valves and a pressure instrument on each vessel.
    for s in SIDES:
        a=x+.385*s
        m.cyl(a,53.49,4.042,.106,.627,'steel')
        collar(m,a,53.49,4.319,.166,'gun',.088,8)
        m.cyl(a,53.49,4.656,.157,.274,'oxide')
        m.cyl(a,53.49,4.918,.187,.055,'gun')
    m.rod((x,55.831,z),(x,56.193,z),.33,'steel',32)
    union(m,(x,56.129,z),(0,1,0),.229,12)
    m.roundpipe([(x,56.11,z),(x,57.18,z),(x,57.18,HEIGHT),(x,59.29,HEIGHT)],.246,'stainless',.527)
    union(m,(x,57.18,1.741),(0,0,1),.246,12)
    m.box(x,58.42,.366,.632,.576,.627,'bluecoat',.102)
    for v in (57.954,58.859):union(m,(x,v,HEIGHT),(0,1,0),.228,12)
    m.cyl(x,58.42,.966,.079,.482,'brass')
    m.ring(x,58.42,1.432,.322,.041,'red','Z',28)
    for j in range(4):
        a=j*pi/2
        m.rod((x,58.42,1.432),(x+.322*cos(a),58.42+.322*sin(a),1.432),.026,'red')
    m.cyl(x,56.669,2.761,.041,.411,'brass')
    for v,r,k in [(56.742,.186,'gun'),(56.762,.147,'ivory')]:
        m.rod((x,56.61,3.227),(x,v,3.227),r,k,28)
    m.rod((x,56.77,3.227),(x+.084,56.77,3.289),.014,'red')
    mouth(m,x)


def solids(m):
    # Pneumatic conveying line beneath a conical receiver, isolated from the four fluid lines.
    m.group('Solids feeder')
    x,y=SOLIDS,57.95
    for s in SIDES:
        for t in SIDES:
            a=x+.725*s
            b=y+.725*t
            m.box(a,b,.107,.364,.364,.252,'concrete')
            m.box(a,b,.354,.129,.129,2.678,'gun')
            m.beam((a,b,2.074),(a,y,2.993),.097,.114,'steel')
        m.box(x+.725*s,y,2.957,.147,1.604,.171,'gun')
        m.box(x,y+.725*s,2.957,1.605,.146,.171,'gun')
    m.cyl(x,y,1.679,.21,1.543,'stainless',48,.945)
    m.cyl(x,y,3.222,.945,1.801,'chinaivory',48)
    for h in (3.249,4.081,4.993):collar(m,x,y,h,.961,'ochre',.107,16)
    m.cyl(x,y,5.046,.94,.396,'steel',48,.281)
    m.roundpipe([(x,55.18,.139),(x,55.18,6.43),(x,y,6.43),(x,y,5.349)],.156,'steel',.438)
    m.box(x,55.18,.105,.618,.618,.293,'concrete')
    for z in (.564,3.404,5.487):union(m,(x,55.18,z),(0,0,1),.156)
    m.cyl(x,y,HEIGHT,.201,1.068,'gun')
    for h in (1.003,1.644):collar(m,x,y,h,.302,'ochre',.094,8)
    m.rod((x-.385,y,1.318),(x+.383,y,1.318),.313,'steel',32)
    m.rod((x+.383,y,1.318),(x+.893,y,1.318),.229,'motorblue',24)
    for i in range(7):m.ring(x+.459+.061*i,y,1.318,.239,.017,'gun','X',20)
    m.roundpipe([(x,56.621,.139),(x,56.621,HEIGHT),(x,59.279,HEIGHT)],.296,'inox',.37)
    m.box(x,56.621,.106,.77,.76,.191,'concrete')
    union(m,(x,58.668,HEIGHT),(0,1,0),.272,12)
    mouth(m,x,True)


def dispatch(m):
    m.group('Receiver pipe rack')
    rack(m,42.247,-15.791,-2.241,6.61,4,True)
    for i,x in enumerate(TANKS,1):receiver(m,i,x)
    solids(m)
