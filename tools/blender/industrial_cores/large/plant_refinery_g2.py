"""TL5–6 petroleum refinery. Run build.py -- refinery_g2 in background Blender."""
from firing import *
from polymer_finish import finish as steel_finish, union
from plant_refinery import build as primary
from refinery_utilities import service_hall, rear_lights
from refinery_g2_heaters import fired_train
from refinery_g2_tanks import storage
from refinery_towers import LEVELS, polar, Y

palette.update(bluecoat='2D6080',relay='164255',anodised='9BA9B4')
metals.update(('bluecoat','relay','anodised'))


def control(m):
    x,y=10.89,-53.66
    f,b=y-4.19,y+4.19
    l,r=x-4.75,x+4.75
    m.group('Process control / concrete and titanium')
    m.box(x,y,.108,9.73,8.61,.476,'concrete',.08)
    for s in SIDES:
        a=x+s*4.75
        open_wall(m,s,a,f,b,.58,10.91,'anodised',
                  [(y,z,7.82,2.11,9,2) for z in (4.77,8.18)])
        m.box(a,y,1.14,.27,5.16,1.73,'graphite')
        for i in range(14):m.box(a+s*.155,y,1.19+i*.118,.108,5.03,.068,'steel')
        for t in SIDES:
            m.box(a,y+t*4.19,.56,.28,.28,10.46,'graphite')
        wall(m,x+s*3.113,f,.58,3.274,3.47,'anodised',False,False)
        m.box(x+s*.73,f,.58,1.44,.14,2.74,'gun')
        m.box(x+s*.73,f-.079,.81,1.29,.035,2.36,'lightglass')
        m.box(x+s*.165,f-.118,1.32,.059,.116,.65,'brass')
        m.box(x+s*1.72,f-.21,2.58,.28,.237,.476,'lamp')
        m.cyl(x+s*1.87,f-.69,.11,.128,1.344,'yellow')
    wall(m,x,f,3.32,2.96,.73,'anodised',False,False)
    open_wall(m,0,f,l,r,4.05,10.91,'anodised',[(x,z,8.94,2.11,10,2) for z in (4.77,8.18)])
    rear_lights(m,b,l,r,.58,10.91,'anodised',[(x,z,8.94,2.11,10,2) for z in (4.77,8.18)])
    m.group('Process control / sunshades')
    for z in (4,7.41,10.82):
        m.box(x,y,z,9.99,8.9,.253,'graphite')
        m.box(x,y,z+.25,9.962,8.87,.069,'silver')
    m.box(x,f-.42,3.37,4.11,1.33,.15,'iron')
    m.box(x,f-.431,.108,3.311,.876,.482,'concrete')
    steps(m,x,f-.84,.59,3.14)
    for z in (4.32,7.73):
        for i in range(5):
            u=x-3.48+i*1.74
            m.box(u,f+1.37,z,1.61,.79,.83,'gun')
            m.box(u,f+1.36,z+.82,1.66,.84,.11,'silver')
            m.box(u,f+1.36,z+.89,.098,.084,.62,'steel')
            m.box(u,f+1.34,z+1.16,1.34,.134,.75,'iron')
            for j in range(5):
                m.box(u-.49+j*.238,f+1.26,z+1.24,.179,.028,.154+.065*((j+i)%5),'cool' if j%2 else 'teal')
        m.lamp(x,f+1.76,z+2.79,267)
        for u in (-3.26,3.26):m.box(x+u,y,z,1.09,3.63,2.28,'navy')
    for s in SIDES:
        rail(m,(l,y+s*4.19,11.14),(r,y+s*4.19,11.14))
        rail(m,(x+s*4.75,f,11.14),(x+s*4.75,b,11.14))
        m.cyl(x+s*4.84,b+.198,.13,.087,11.06,'steel',16)
        for i in range(2):
            u=x+s*2.46
            v=y+(i-.5)*3.14
            m.box(u,v,11.14,2.73,2.57,.21,'iron')
            m.box(u,v,11.35,2.54,2.37,1.23,'shell',.069)
            for j in range(9):m.box(u+s*1.282,v,11.44+.113*j,.075,2.22,.058,'gun')
            vent(m,u,v,12.58,.825)
            m.box(x+s*.95,v,11.52,1.62,1.16,.83,'steel')
    m.box(x,y,11.14,1.18,5.58,1.28,'galv')


def compressor(m,y):
    m.group('Compressor train %g'%y)
    plinth(m,8.87,y,9.93,3.63)
    m.box(8.87,y,.485,9.71,3.39,.491,'relay',.078)
    z=2.52
    drive(m,6.38,y,z,'bluecoat',3.57,1.12)
    for s in SIDES:
        m.box(6.36,y+s*.7,.97,3.22,.32,.79,'bluecoat')
        m.box(10.85,y+s*.79,.97,3.61,.36,.82,'gun')
    m.rod((7.98,y,z),(12.61,y,z),.396,'silver',32)
    m.rod((8.21,y,z),(9.24,y,z),.62,'ochre',32)
    for i in range(3):
        u=9.44+i*1.15
        r=1.42-i*.119
        m.rod((u-.55,y,z),(u+.592,y,z),r,'bluecoat',48)
        m.rod((u-.57,y,z),(u-.38,y,z),r+.102,'steel',48)
        for j in range(18):
            t=tau*j/18
            a=y+r*cos(t);h=z+r*sin(t)
            m.rod((u-.632,a,h),(u-.563,a,h),.058,'gun',6)
    m.rod((12.26,y,z),(12.74,y,z),.85,'gun',36)
    m.rod((12.68,y,z),(12.89,y,z),.667,'galv',36)
    # Split casing bolts and the bearing oil lines on the operator side.
    for i in range(3):
        u=9.44+i*1.15
        r=1.42-i*.119
        m.box(u,y-r,z-.088,1.108,.31,.176,'gun')
        for j in (-1,0,1):m.cyl(u+j*.361,y-r-.049,z+.081,.067,.089,'stainless',6)
        m.roundpipe([(u,y-r+.12,z+.331),(u,y-1.76,z+.331),
                     (u,y-1.76,1.36),(u,y-.61,1.36)],.054,'copper',.166)
        dial(m,u,y-1.76,z+.337,.155)
    m.box(6.41,y-1.14,2.14,1.478,.211,.813,'relay',.039)
    for i in range(6):m.box(6.41,y-1.254,2.23+i*.112,1.289,.131,.053,'steel')
    # Discharge into an interstage separator. Suction comes from the west side.
    m.roundpipe([(9.66,y,3.72),(9.66,y,5.33),(4.38,y,5.33),(4.38,y,.95)],.33,'inox',.691)
    m.roundpipe([(11.69,y,3.42),(11.69,y,5.65),(13.5,y,5.65),(13.5,y,4.08)],.27,'stainless',.624)
    vessel(m,13.5,y,.97,.69,3.28,'inox','bluecoat',.34,False)
    for x in (9.66,11.69):collar(m,x,y,4.36,.427,'gun',.156,12)
    m.roundpipe([(13.5,y+.59,2.35),(13.5,y+2.32,2.35),(10.16,y+2.32,2.35),
                 (10.16,y+2.32,8.21)],.195,'stainless',.488)
    union(m,(10.16,y+2.32,4.679),(0,0,1),.195,10)
    m.box(9.05,y+1.477,1.332,.271,.388,1.073,'gun')
    for i in range(4):
        h=1.56+i*.18
        m.rod((9.11,y+1.53,h),(12.48,y+1.53,h),.067,'copper')
        m.rod((12.48,y+1.53,h),(12.48,y,h),.067,'copper')


def exchanger(m,y,z):
    # External floating head, saddles, shell connections and return bends.
    x=12.94
    m.group('Exchanger %g %g'%(y,z))
    for v in (y-2.91,y+2.91):
        m.box(x,v,z-1.79,2.32,.51,1.24,'gun',.069)
        m.box(x,v,z-1.81,2.58,.79,.189,'steel')
    m.rod((x,y-3.79,z),(x,y+3.79,z),1.146,'stainless',52)
    for s in SIDES:
        v=y+3.79*s
        m.oval(x,v,z,1.136,.49,1.136,'shell',32)
        m.rod((x,v-s*.241,z),(x,v+s*.047,z),1.272,'graphite',48)
        for j in range(20):
            a=tau*j/20
            u=x+1.197*cos(a);h=z+1.197*sin(a)
            m.rod((u,v,h),(u,v+s*.147,h),.057,'brass',6)
        m.roundpipe([(x,y+2.57*s,z+.91),(x,y+2.57*s,z+1.74),
                     (10.16,y+2.57*s,z+1.74),(10.16,y+2.57*s,z+.14)],.176,'steel',.482)
        m.rod((x,y+s*1.83,z),(x,y+s*1.91,z),1.16,'steel',48)
    m.box(x+1.161,y,z-.293,.067,1.537,.571,'navy')


def bank(m,y):
    # Three independent floors, with open compressor service space at grade.
    m.group('Blue rack %g'%y)
    a,b=3.3,14.81
    c,d=y-5.76,y+5.76
    frame(m,a,b,c,d,[6.41,10.61,14.93],ends=(0,),back=False)
    for x in (a,b):
        for v in (c,d):
            m.box(x,v,.446,.336,.386,14.5,'relay')
            for h in (6.41,10.61,14.93):
                m.box(x,v,h-.428,.58,.591,.432,'bluecoat')
                m.beam((x,v,h-1.64),(x+(1 if x==a else -1)*1.47,v,h-.21),.215,.232,'bluecoat')
    for z in (6.41,10.61,14.93):
        for s in SIDES:
            m.box(9.05,y+s*5.76,z-.572,11.79,.348,.583,'bluecoat')
            m.box(9.055+s*5.755,y,z-.545,.245,11.75,.558,'relay')
        for v in [y-2.91,y,y+2.91]:
            m.box(9.05,v,z-.466,11.65,.287,.46,'relay')
        m.box(9.05,y,z-.117,11.56,11.49,.123,'gun')
    for u in (6.32,11.84):
        for v in (y-3.99,y+3.99):
            m.lamp(u,v,6.03,380,'cool')
    for z in (10.22,14.55):
        for v in (y-1.44,y+1.44):
            m.lamp(4.09,v,z,117,'cool')
    compressor(m,y)
    for z in [8.21,12.41]:
        exchanger(m,y,z)
        m.group('Process filters %g %g'%(y,z))
        for i in range(3):
            v=y+(i-1)*3.14
            vessel(m,6.11,v,z-1.8,1.04,3.38,'inox','bluecoat',.44,False)
            m.roundpipe([(6.9,v,z+.26),(8.18,v,z+.26),(8.18,v,z+1.37),
                         (10.15,v,z+1.37),(10.15,v,z)],.173,'inox',.455)
        m.rod((10.16,y-3.97,z),(10.16,y+3.97,z),.251,'galv',24)
        for s in SIDES:
            v=y+4.55*s
            m.roundpipe([(10.16,y+s*3.97,z),(10.16,v,z),(10.16,v,z-1.91)],.251,'steel',.436)
        # Return header and illuminated service-side indicators.
        m.rod((4.14,y-3.34,z),(4.14,y+3.34,z),.17,'steel',18)
        for j in (-1,0,1):
            v=y+j*3.14
            m.rod((4.14,v,z),(5.27,v,z),.159,'galv')
            union(m,(4.61,v,z),(1,0,0),.159)
            m.box(5.01,v,z+.211,.19,.56,.53,'relay')
            m.box(4.9,v,z+.317,.047,.39,.22,'teal')
        for s in SIDES:
            v=y+5.69*s
            rail(m,(3.33,v,z-1.8),(14.81,v,z-1.8))
        rail(m,(14.78,c,z-1.8),(14.78,d,z-1.8))
    m.cyl(4.14,y+1.47,.114,.17,12.296,'galv')
    for s in SIDES:
        v=y+s*4.55
        m.cyl(10.16,v,6.28,.251,4.37,'steel')
        m.roundpipe([(10.16,v,6.28),(10.16,v,4.87),(10.16,y+2.32,4.87)],.169,'steel',.393)
    m.group('Air cooler headers %g'%y)
    for i in range(19):
        m.rod((a,y+(i-9)*.592,15.109),(b,y+(i-9)*.592,15.109),.152,'steel',12)
    for x in (a,b):m.rod((x,y-5.47,15.109),(x,y+5.47,15.109),.214,'galv',20)
    for s in SIDES:
        v=y+s*5.47
        m.roundpipe([(a,v,15.14),(b-.53,v,15.14),(b-.53,v,12.41),(10.16,v,12.41),
                     (10.16,v-.92*s,12.41)],.202,'inox',.6)
    for i in (-1,0,1):
        for j in (-1,0,1):fan(m,9.05+3.84*i,y+3.84*j,15.88)
    m.group('Maintenance gallery %g'%y)
    deck(m,14.99,16.02,c,d,15.91,'rf')
    cage(m,15.42,d+.092,.11,15.91,1)
    for i in range(5):
        v=c+.16+i*2.79
        m.beam((14.76,v,14.03),(15.976,v,15.82),.145,.176,'gun')
    for z in [6.4,10.6]:
        deck(m,2.17,3.19,c,d,z,'l')
        for i in range(5):
            v=c+.13+i*2.74
            m.beam((3.32,v,z-1.21),(2.2,v,z-.12),.14,.155,'gun')


def distillation(m):
    # Instrumented reflux returns, sampling points and distributed valve banks
    # at the fraction takeoffs. Keep sightlines through both crossovers.
    for s in SIDES:
        x=s*8.38
        m.group('Reflux control %g'%x)
        for i in (-1,0,1):
            angle=-pi/2+s*(.452+.094*i)
            u,v,_=polar(x,angle,7.64,0)
            m.cyl(u,v,1.33,.176,44.11,'inox' if i else 'bluecoat',20)
            m.roundpipe([(u,v,2.5),(u,v,.87),(u, -21.62,.87),(u,-21.62,5.13+.644*(i+1)),(u,-23.54,5.13+.644*(i+1))],.176,'steel',.536)
            m.roundpipe([(u,v,45.44),(u,v,46.45),polar(x,angle,5.51,46.45)],.176,'inox',.46)
            for z in LEVELS[:-1]:
                m.beam(polar(x,angle,6.83,z-.36),polar(x,angle,7.87,z-.36),.144,.166,'gun')
                collar(m,u,v,z+.32,.217,'steel',.125,6)
                if not i:
                    m.cyl(u,v,z+1,.329,.553,'bluecoat')
                    m.rod((u,v,z+1.29),(u,v-.625,z+1.29),.107,'steel')
                    m.box(u,v-.63,z+1.06,.449,.21,.444,'ivory',.036)
                    m.box(u,v-.748,z+1.145,.32,.039,.23,'teal')
        # Continuous analyzer enclosures on each of the six side draws.
        for i,z in enumerate(LEVELS[:-1]):
            u=x+s*(i-2.5)*.717
            v=Y-7.729
            collar(m,u,v,z+1.02,.234,'stainless',.105,8)
            m.cyl(u,v,z+1.07,.241,.53,'bluecoat')
            m.rod((u,v,z+1.34),(u,v-.395,z+1.34),.094,'gun')
            m.box(u,v-.447,z+1.11,.467,.278,.472,'graphite',.027)
            m.box(u,v-.589,z+1.187,.329,.037,.264,'teal')
        for a in (-1.16,-.258) if s>0 else (-1.98,-2.883):
            for z in LEVELS[:-1]:
                u,v,h=polar(x,a,6.01,z+1.691)
                q=polar(x,a,6.394,h)
                m.rod((u,v,h),q,.192,'steel',20)
                m.rot(*q,.157,.58,.66,'navy',(0,0,a))
                m.rot(*polar(x,a,6.483,h),.036,.39,.28,'teal',(0,0,a))


def equipment(m):
    control(m)
    service_hall(m)
    for y in (13.44,26.32,39.26):bank(m,y)
    m.group('Interstage supply')
    for j in range(3):
        v=11.37+j*12.91
        m.roundpipe([(11.51,v,7.02),(11.51,v,8.21),(10.16,v,8.21)],.148,'inox',.34)
    for y in (42.2,53.89):fired_train(m,-9.24,y)


def build(m):
    primary(m,equipment,storage_builder=storage,front_tanks=True)
    distillation(m)
    m.front=(1.65,-1,.71)


def finish():
    steel_finish()
    glass=material('clear')
    for node in glass.node_tree.nodes:
        if node.type=='MIX_SHADER':node.inputs[0].default_value=.17
        if node.type=='BSDF_TRANSPARENT':node.inputs[0].default_value=(.69,.86,1,1)


def cameras(scene,draft):
    scene.render.resolution_x,scene.render.resolution_y=(1180,840) if draft else (2080,1480)
    scene.cycles.samples=3 if draft else 7
    stage=bpy.data.collections['Review studio']
    for name,direction,focus,width in [
            ('front',(2.15,-1,1.04),(0,0,30),151),
            ('rear',(-1.68,1,.71),(0,0,35),153),
            ('elevation',(1,-.34,0),(0,0,36),137),
            ('tanks',(.43,-1,.55),(0,-36.18,57.6),54),
            ('inlet',(.29,-1,.52),(0,-39.18,8),53),
            ('stacks',(-.71,1,.48),(-9.24,48,16),56),
            ('compression',(1,-.32,.268),(10.82,21.29,8.56),32),
            ('drive',(.146,-1,.072),(9.37,13.44,3.47),11.89),
            ('filters',(-1,-.051,.073),(7.98,13.44,10.47),14.65),
            ('control',(.61,-1,.49),(9.66,-52.33,5.86),23),
            ('separation',(1.32,-1,.58),(3,-11.85,35.2),51)]:
        ob=scene.objects.get(name)
        if not ob:
            ob=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            stage.objects.link(ob)
        ob.data.type='ORTHO'
        ob.data.ortho_scale=width
        ob.data.clip_end=600
        # Section cameras look down the maintenance aisle, inside the pipe racks.
        if name in ('drive','filters'):ob.data.clip_start=234.77
        ob.location=Vector(focus)+Vector(direction).normalized()*240
        ob.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    scene['review']='docs/asset-workflow/reviews/industrial-cores/large/grade-two/brief.md'
    return ['front','rear','tanks','inlet'] if draft else ['front','rear','tanks','inlet','stacks','compression','control','separation','drive','filters','elevation']
