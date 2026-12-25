"""TL5 gas power plant. Open twin turbines on the existing 40 x 120 m site."""
from plant_power import markers,connectors,transfer_stations
from power_g2_exhaust import *
from power_g2_grid import building
from power_g2_transmission import grid
from equipment import cooling
from polymer_finish import finish as brushed


def front_gas(m):
    m.group('Fuel conditioning skid')
    plinth(m,-3.5,-56.11,2.38,5.31)
    for y in (-57.18,-54.942):
        m.cyl(-3.5,y,.479,.856,.618,'gun',32)
        m.cyl(-3.5,y,1.088,.833,4.567,'stainless',48)
        m.oval(-3.5,y,5.621,.833,.833,.519,'machined',32)
        for h in (1.137,4.838,5.634):collar(m,-3.5,y,h,.856,'steel',.087,12)
        m.roundpipe([(-3.5,y,5.986),(-3.5,y,7.199),(-4.449,y,7.199),(-4.449,y,.143)],.131,'hazard',.341)
        m.rod((-2.832,y,1.687),(-2.361,y,1.687),.181,'hazard')
        m.rod((-3.5,y-.781,3.851),(-3.5,y-.936,3.851),.324,'gun',28)
        m.rod((-3.5,y-.923,3.851),(-3.5,y-1.011,3.851),.274,'stainless',28)
    m.roundpipe([(11,-59.93,.45),(11,-58.994,.45),(-2.361,-58.994,.45),(-2.361,-58.994,1.687),(-2.361,-54.942,1.687)],.156,'hazard',.32)
    for x in (-1,2,5,8,11):m.box(x,-58.994,.11,.268,.286,.212,'graphite')
    for i in range(40):
        m.box(-4.449,-53.18+i*.327,.11,.714,.303,.044,'steel')
    for i in range(10):
        m.box(-4.872+.327*i,-40.37,.11,.304,.719,.044,'gun')
    for u in (-5.086,5.914):
        m.box(u,-40.37,.112,.427,.414,.294,'gun')


def auxiliaries(m):
    # Closed coolant circuit between the generator skids and four-fan bank.
    m.group('Cooler skid / headers')
    for i in range(4):
        u=-12.601+i*3.84
        m.roundpipe([(u,3.869,6.328),(u,3.869,4.84),(u,5.243,4.84),(u,5.243,.124)],.234,'steel')
        collar(m,u,5.243,3.421,.314,'deepblue')
    for x in TRAINS:
        m.group('Generator cooling skid %g'%x)
        plinth(m,x,-5.431,6.528,8.679)
        for s in SIDES:
            u=x+s*1.522
            drum(m,u,-5.243,2.379,1.134,5.689,'stainless','Y',False)
            for y in (-7.123,-3.363):
                m.box(u,y,.477,1.868,.654,1.39,'basalt')
                m.ring(u,y,2.379,1.178,.069,'deepblue','Y',44)
            for j in range(6):m.ring(u,-7.501+j*.891,2.379,1.146,.039,'steel','Y',48)
            m.roundpipe([(u,-5.549,3.412),(u,-5.549,5.441),(u,-10.47,5.441),
                         (u,-10.47,6.369),(u,-12.714,6.369)],.27,'inox',.541)
            union(m,(u,-7.984,5.441),(0,1,0),.27,12)
            m.roundpipe([(u,-1.909,2.379),(u,-1.04,2.379),(u,-1.04,.107)],.204,'inox',.325)
            m.rod((u,-8.536,2.379),(u,-8.836,2.379),.249,'gun',22)
            m.rod((u,-8.821,2.379),(x,-8.821,2.379),.163,'blue')
        m.cyl(x,-8.821,.468,.163,1.911,'blue')
        m.box(x,-5.476,.497,.58,4.366,2.138,'graphite')
    # Insulated fan plenum with louvres on the front face.
    m.group('Cooler skid / air plenums')
    for i in range(4):
        x=-12.601+i*3.84
        m.box(x,5.085,5.24,3.737,3.721,1.661,'basalt',.046)
        for j in range(10):
            m.box(x,3.196,5.39+j*.141,3.472,.149,.066,'galv')
        m.box(x,3.138,5.201,3.768,.197,.146,'steel')
    # Generator protection cabinets above the buried power feeds.
    m.group('Generator protection')
    for x in TRAINS:
        for j in range(3):
            u=x+(j-1)*1.13
            m.box(u,-10.649,.111,1.093,.792,.317,'concrete')
            m.box(u,-10.649,.423,1.071,.774,2.514,'steel',.029)
            m.box(u,-10.247,.511,.973,.061,2.316,'porcelain')
            m.box(u,-10.189,1.98,.673,.085,.365,'gun')
            m.box(u,-10.14,2.046,.549,.027,.242,'teal')
    m.group('Front fuel metering')
    plinth(m,11,-51.461,6.93,7.672)
    for j in range(2):
        x=9.411+j*3.124
        vessel(m,x,-51.34,.479,1.135,4.42,'stainless','deepblue',.478,True)
        m.roundpipe([(x,-51.34,4.706),(x,-51.34,5.762),(x,-49.238,5.762),
                     (x,-49.238,1.752),(11,-49.238,1.752)],.181,'hazard',.398)
        m.roundpipe([(x,-52.361,1.688),(x,-53.922,1.688),(11,-53.922,1.688)],.159,'hazard')
        collar(m,x,-49.238,2.563,.26,'gun')
    m.roundpipe([(11,-49.238,1.752),(11,-49.238,.116)],.216,'gun')
    m.roundpipe([(11,-58.994,.45),(11,-56.372,.45),(11,-56.372,1.688),(11,-53.922,1.688)],.197,'hazard')
    for i in range(6):m.box(8.569+.861*i,-46.389,.119,.797,1.36,.045,'steel')


def build(m):
    m.window_bays=[]
    for x in TRAINS:train_g2(m,x)
    front_gas(m)
    exhaust(m)
    store(m,-9.2,19.2,22)
    store(m,3.1,19.2,20.4)
    m.group('Water circulation')
    for x in (-10,-3,4):
        pump(m,x,11.75,'china',.895)
        m.roundpipe([(x-1.5,11.75,1.24),(x-2.43,11.75,1.24),(x-2.43,10.59,1.24)],.174,'blue')
    m.rod((-12.43,10.59,1.24),(1.57,10.59,1.24),.198,'blue',24)
    for x in range(-12,2,3):m.box(x,10.59,.11,.177,.307,1.01,'steel')
    cooling(m,-6.841,5.085,n=1,w=4,z=7.917)
    auxiliaries(m)
    building(m)
    grid(m)
    recovery(m)
    circulation(m)
    connectors(m)
    m.front=(1.156,-1,.582)


def finish():
    brushed()
    for key in ('cobalt','deepblue','skytrim'):
        bs=material(key).node_tree.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value=.44
        bs.inputs['Roughness'].default_value=.306
    for node in material('clear').node_tree.nodes:
        if node.type=='MIX_SHADER':node.inputs[0].default_value=.233
        if node.type=='BSDF_TRANSPARENT':node.inputs[0].default_value=(.665,.881,.979,1)


def cameras(scene,draft):
    scene.render.resolution_x,scene.render.resolution_y=(1190,830) if draft else (2100,1466)
    scene.cycles.samples=3 if draft else 7
    stage=bpy.data.collections['Review studio']
    for name,direction,focus,width in [
            ('front',(1.156,-1,.582),(0,0,24.2),130),
            ('turbines',(.579,-1,.876),(-3.7,-39.33,5.8),56),
            ('burners',(.82,-.51,.672),(.3,-39,6.42),24.4),
            ('control',(1,-.65,.608),(3.51,37,9.525),41),
            ('grid',(-.479,1,.357),(-2.5,54.5,22.5),78),
            ('banks',(-.517,1,.501),(-3,51.19,7.61),36),
            ('takeoff',(.336,1,.19),(-3,58.59,35.6),41),
            ('rear',(-1.34,1,.823),(0,0,25),152),
            ('plan',(0,0,1),(0,0,12),132)]:
        ob=scene.objects.get(name)
        if not ob:
            ob=bpy.data.objects.new(name,bpy.data.cameras.new(name))
            stage.objects.link(ob)
        ob.data.type='ORTHO'
        ob.data.ortho_scale=width
        ob.data.clip_end=600
        ob.location=Vector(focus)+Vector(direction).normalized()*240
        ob.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
        if name=='plan':ob.rotation_euler=(0,0,pi/2)
    scene['review']='docs/asset-workflow/reviews/industrial-cores/large/grade-two/power-brief.md'
    return os.environ.get('POWER_VIEWS','front turbines control grid banks takeoff' if draft else 'front turbines burners control grid banks takeoff rear plan').split()
