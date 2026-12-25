"""North face. Vehicle berths to the east and four independent belt handoffs to the west."""
from manufacturing_line import *
import polymer_dock as dock

NORTH=55.29
SHIFT=18.785
BELTS=(-5,-9,-13,-17)
BAYS={name:(x+SHIFT,h,w,span) for name,(x,h,w,span) in dock.BAYS.items()}

def markers(sc):
    ports={name:dict(point=[x,dock.STOP,dock.GRADE+h],mode=name,bed_m=h)
           for name,(x,h,w,span) in BAYS.items()}
    for i,x in enumerate(BELTS,1):
        ports['belt_out_%s'%i]=dict(point=[x,60,.8],mode='bulk')
    for name,spec in ports.items():
        ob=bpy.data.objects.new('Dispatch_'+name,None)
        sc.collection.objects.link(ob)
        ob.location=spec['point']
        ob['direction']='+Y'
        ob['mode']=spec['mode']
        ob['kind']='out'
        ob.empty_display_size=.16
    sc['dispatch']=json.dumps(ports)

def place(m,fn,dx,*args,**kwargs):
    # The established kit uses absolute plant coordinates. Translate each
    # newly authored assembly together, including stairs, hoists and guides.
    start=set(m.parts)
    fn(m,*args,**kwargs)
    for name in set(m.parts)-start:
        mesh=m.parts[name]
        mesh.vertices=[(x+dx,y,z) for x,y,z in mesh.vertices]
        paint={'enamel':'cobalt','patina':'housing','brick':'porcelain'}
        mesh.finishes=[paint.get(k,k) for k in mesh.finishes]
        if name=='Dispatch / belt out':
            m.parts['Dispatch / belt out %d'%(BELTS.index(dx+dock.BELT)+1)]=m.parts.pop(name)

def build(m):
    a=NORTH
    m.group('Dispatch / outbound face')
    # Only infill between apertures. The dock kit adds its own lintels.
    cursor=-19.82
    for x in sorted(BELTS):
        left=x-.793
        m.box((left+cursor)/2,a,.11,left-cursor,.31,6.37,'porcelain')
        m.box(x,a,2.119,1.586,.31,4.361,'porcelain')
        cursor=x+.793
        for side in SIDES:
            m.box(x+side*.97,a+.166,.132,.135,.118,2.244,'cobalt')
        m.box(x,a+.171,2.357,2.09,.12,.159,'cobalt')
        m.box(x,a+.25,2.65,.616,.18,.288,'ink')
        for t in SIDES:
            m.rod((x+t*.152,a+.331,2.791),(x+t*.152,a+.394,2.791),.083,'teal' if t>0 else 'railred',16)
    for x,h,w,span in BAYS.values():
        left=x-w/2
        m.box((left+cursor)/2,a,.11,left-cursor,.31,6.37,'porcelain')
        m.box(x,a,6,w,.31,.48,'porcelain')
        cursor=x+w/2
    m.box((cursor+19.82)/2,a,.11,19.82-cursor,.31,6.37,'porcelain')
    # Common cable carrier with independent control drops at all four outlets.
    m.box(-11,a+.26,4.56,16.11,.34,.19,'cobalt')
    for x in BELTS:
        m.box(x,a+.188,3.004,.097,.103,1.62,'steel')
        m.box(x,a+.262,3.93,.916,.236,.14,'gun')
        m.box(x,a+.329,3.862,.799,.171,.072,'cool')
        for i in range(4):
            u=x-.63+i*.42
            for z in (3.14,5.11):
                m.box(u,a+.161,z,.045,.034,.719,'rib')
    for x in (-19,-15,-11,-7,-3,2,18):
        m.box(x,a+.213,.109,.29,.311,6.34,'cobalt')
        m.box(x,a+.213,.109,.39,.39,.45,'steel')
    m.box(0,a+.163,6.193,39.7,.34,.274,'cobalt')
    # An inspection aisle separates the vehicle and belt equipment.
    m.box(-.47,a+.17,.11,1.66,.12,2.675,'cobalt')
    m.box(-.47,a+.246,1.31,1.242,.05,1.193,'glass')
    m.box(-1.062,a+.305,1.17,.317,.084,.061,'silver')
    m.box(-.47,a+.562,2.86,2.26,1.04,.146,'housing')
    for i in range(7):m.box(-.47,56.37+i*.506,.11,1.65,.21,.016,'ivory')
    for s in SIDES:
        guard_x=-.47+s*1.2
        dock.rail(m,(guard_x,56,.11),(guard_x,59.76,.11))
    for name,(x,h,w,span) in BAYS.items():
        place(m,dock.dock,SHIFT,name,a)
        m.group('Dispatch / test bench '+name)
        rollers(m,x,44.39,3.36,12.81)
        for i in range(2):motor(m,x,41.5+i*5,1.03,4)
    place(m,dock.canopy,SHIFT,a)
    for x,loads in zip(BELTS,((56.25,58.61),(57.23,),(),(56.99,59.28))):
        place(m,dock.belt,x-dock.BELT,a,loads=loads)
        m.group('Dispatch / belt feed %d'%x)
        rollers(m,x,45.93,1.12,15.68,.8)
        for i in range(4):
            v=40.88+i*3.61
            crate(m,x,v,.802,.774,.68,.58)
            for s in SIDES:m.box(x+s*.237,v,.802,.038,.719,.619,'cobalt')
