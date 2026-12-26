"""Author the twin-train attachment and its removable east-south exhaust bridge.
Run from the project root with blender -b --python tools/blender/industrial_cores/large/turbine_block.py
"""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1]/'production_pass')]
from power_turbines import *
from mathutils.bvhtree import BVHTree

OUT = ROOT/'art_source/industrial_cores/large/power/turbine-block'
CORE = OUT.parent/'power.blend'
BLOCK = OUT/'gas_turbine_block.blend'
ASSEMBLY = OUT/'attached.blend'
LOCATION = Vector((40,-30,0))
TRAINS = (-6.65, 7.15)
HEADER = 7.64
EXIT = 11.04
R = 1.32
palette.update(enamel='217E90', alternator='224572', lagging='CAC5B9')
metals.update(['enamel','alternator','lagging'])


def floor(m):
    m.group('Block / concrete apron')
    m.box(0,0,0,40,60,.094,'mortar')
    for i in range(10):
        for j in range(15):
            m.box(4*i-18,4*j-28,.09,3.971,3.971,.02,m.vary('paving'),.012)
    for u in [-14.4, .25, 14.4]:
        for a,b in [(-28,-2.5),(2.5,24)]:
            m.box(u,(a+b)/2,.11,.101,b-a,.006,'yellow')
    for x in TRAINS:
        for s in SIDES:
            m.box(x+s*5.62,23,.11,.103,1.403,.007,'ivory')
            m.box(x+s*5.03,23.65,.11,1.2,.098,.007,'ivory')
    # Covered cable trench running from the service station to the terminal boxes.
    for i in range(80):
        m.box(-15.84+i*.369,17.8,.112,.355,.94,.038,'steel')
    for i in range(48):
        m.box(-16.45,.24+i*.37,.11,.89,.358,.036,'gun')


def flight(m,x,y,sign,h):
    count=17
    run=4.65
    end=y+sign*run
    for s in SIDES:
        u=x+s*.734
        m.beam((u,y,h-.105),(u,end,.169),.142,.193,'graphite')
        rail(m,(u,y,h),(u,end,.24),1,'hazard')
        m.box(u,end,.11,.29,.35,.143,'steel')
    for j in range(count):
        z=h-(h-.11)*(j+1)/count
        m.box(x,y+sign*run*(j+.5)/count,z+.086,1.47,.287,.084,'galv')
        m.box(x,y+sign*run*(j+.968)/count,z+.167,1.47,.039,.012,'hazard')


def walk(m,x):
    m.group('Service galleries %g'%x)
    h=3.06
    for s in SIDES:
        u=x+s*4.63
        deck(m,u-.758,u+.758,-21.35,18.5,h,'')
        for side in SIDES:
            t=u+side*.738
            if side==s:
                rail(m,(t,-21.35,h),(t,18.5,h),1.06,'hazard')
                m.box(t,-1.425,h,.075,39.85,.128,'yellow')
            else:
                for a,b in [(-21.35,-17.5),(-14,-9),(-5.7,2),(7,11.2),(16.2,18.5)]:
                    rail(m,(t,a,h),(t,b,h),1,'hazard')
            m.box(t,-1.425,h-.301,.105,39.85,.23,'steel')
        for i in range(10):
            v=-21+i*4.34
            m.box(u,v,.11,.73,.64,.322,'concrete',.066)
            m.box(u,v,.43,.229,.222,2.33,'graphite')
            m.box(u,v,2.74,1.57,.24,.187,'gun')
            for t in SIDES:
                m.beam((u,v,1.76),(u+t*.7,v,2.76),.105,.085,'steel')
        flight(m,u,-21.35,-1,h)
        flight(m,u,18.5,1,h)


def bearings(m,x):
    m.group('Turbine foundations %g'%x)
    plinth(m,x,-.94,6.99,39.42)
    for s in SIDES:
        m.box(x+s*2.96,-.94,.49,.315,39.08,.44,'graphite')
        m.box(x+s*2.96,-.94,.926,.451,39.1,.071,'steel')
    for y in [-19.05,-14.16,-9.42,-6.91,-2.51,.46,4.42,8.77,12.32,16.58]:
        for s in SIDES:
            u=x+1.84*s
            m.box(u,y,.49,1.19,1.06,2.72,'concrete',.097,.88)
            m.box(u,y,3.2,1.24,1.13,.257,'gun')
            for dx in [-.48,.48]:
                m.cyl(u+dx,y,3.45,.071,.145,'silver',6)
        m.box(x,y,3.38,4.86,.82,.32,'steel',.068)


def hot_section(m,x):
    # Reuse the core's louvred intake and split, bolted turbine castings.
    inlet(m,x,-3.67)
    m.group('Axial compressor / block %g'%x)
    casing(m,x,0,-22.1,-16,1.993,2.27,'enamel')
    m.group('Injection manifold %g'%x)
    m.rod((x,-16,H),(x,-9.21,H),1.438,'iron',48)
    for j in range(10):
        a=j*tau/10
        def pt(y,r):
            return (x+r*cos(a),y,H+r*sin(a))
        m.rod(pt(-15.69,2.117),pt(-9.42,1.754),.571,'hotcase',32,.41)
        for y in [-15.62,-15.24,-13.83,-10.39,-9.75]:
            radius=2.117-(15.69+y)*.058
            m.rod(pt(y,radius),pt(y+.137,radius-.008),.642-(15.69+y)*.026,'silver',32)
        m.rod(pt(-15.71,2.117),pt(-15.94,2.117),.27,'gun',16)
        m.roundpipe([pt(-15.93,2.117),pt(-16.37,2.117),pt(-16.37,2.985)],.087,'brass')
        m.rod(pt(-15.37,2.681),pt(-10.18,2.269),.039,'inox',10)
    m.ring(x,-16.37,H,2.985,.139,'hazard','Y',64)
    m.roundpipe([(x-2.98,-16.37,H),(x-3.33,-16.37,H),(x-3.33,-16.37,.12)],.127,'hazard')
    collar(m,x-3.33,-16.37,3.17,.19,'gun')
    m.group('HP turbine / block %g'%x)
    casing(m,x,0,-9.46,-6.8,2.04,2.39,'hotcase')
    m.rod((x,-6.8,H),(x,-6.21,H),2.12,'gun',48)
    m.group('LP turbine / block %g'%x)
    casing(m,x,0,-6.26,-1.58,2.453,2.868,'enamel')
    for s in SIDES:
        for v in [-5.61,-2.31]:
            u=x+s*3.3
            m.roundpipe([(x+s*2.22,v,5.26),(u,v,5.26),(u,v,1.37),(x+s*2.04,v,1.37)],.116,'inox')
            m.cyl(u,v,3.7,.177,.59,'brass',16)
        m.rod((x+2.04*s,-5.61,1.37),(x+2.04*s,-2.31,1.37),.161,'steel',20)
        m.box(x+2.04*s,-4,.49,.64,1.2,.895,'steel')
    m.group('Collector %g'%x)
    m.rod((x,-1.58,H),(x,1.82,H),2.864,'lagging',56,2.132)
    for v in [-1.45,-.56,.45,1.51]:
        m.ring(x,v,H,2.864-(v+1.58)*.215,.068,'steel','Y',48)
    m.box(x,0,5.13,4.25,3.64,HEADER+1.77-5.13,'lagging',.257)
    for z in [6.02,HEADER+1.64]:
        m.box(x,0,z,4.31,3.71,.104,'steel',.252)
    for d in [-1,0,1]:
        m.box(x+d*1.306,0,HEADER+1.77,1.282,3.22,.044,'silver',.092)
    for s in SIDES:
        m.box(x+s*1.81,0,.49,.338,.49,5.19,'graphite')
        m.box(x+s*1.81,0,5.043,.497,.66,.144,'gun')



def generator(m,x):
    m.group('Block shaft %g'%x,(x,4.66,H))
    m.rod((x,1.42,H),(x,7.635,H),.65,'inox',40)
    for y in [2.62,6.05]:
        flange(m,x,y,H,.872,'steel')
    m.group('Coupling shields %g'%x)
    for y in [1.85,6.24]:
        m.rod((x,y,H),(x,y+1.08,H),1.492,'navy',48)
        flange(m,x,y,H,1.435,'gun')
    m.rod((x,2.91,H),(x,5.77,H),1.126,'steel',48)
    for y in [3.03,5.42]:
        m.rod((x,y,H),(x,y+.211,H),1.158,'hazard',48)
    for y in [3.46,4.88]:
        m.box(x,y,2.98,1.106,.285,.62,'gun')
        m.box(x,y,.49,1.36,.45,2.55,'concrete')
    m.group('Brushless generator %g'%x)
    m.rod((x,7.24,H),(x,8.3,H),1.995,'ivory',56,2.753)
    m.rod((x,8.299,H),(x,11.66,H),2.753,'ivory',56)
    m.rod((x,11.65,H),(x,17.82,H),2.899,'alternator',56)
    for y,r,k in [(7.25,2,'steel'),(8.43,2.729,'ivory'),(11.52,2.821,'navy'),(17.76,2.82,'navy')]:
        flange(m,x,y,H,r,k)
    for j in range(37):
        a=j*pi/36
        m.rot(x+2.948*cos(a),14.75,H+2.948*sin(a),.231,5.497,.092,'alternator',(0,-a,0))
    for y in (12.41,16.81):
        m.ring(x,y,H,3.055,.052,'navy','Y',56)
    m.rod((x,17.8,H),(x,18.54,H),2.68,'navy',48,2.15)
    m.rod((x,18.53,H),(x,18.603,H),2.014,'iron',48)
    for j in range(-10,11):
        m.box(x,18.62,H+j*.175,2*sqrt(4-(j*.175)**2),.134,.069,'steel')
    for s in SIDES:
        m.box(x+2.61*s,12.73,.49,.57,9.44,2.91,'concrete',.035)
        m.box(x+2.62*s,12.73,3.395,.718,9.6,.284,'alternator')
        m.roundpipe([(x+s*2.56,10.63,H),(x+s*3.28,10.63,H),(x+s*3.28,10.63,1.213),(x+s*3.28,7.1,1.213),(x+s*3.28,7.1,.136)],.136,'copper')
    u=x+3.281
    m.box(u,14.18,3.42,1.113,3.72,2.973,'zinc',.076)
    for j in range(3):
        v=12.98+j*1.164
        m.box(u+.56,v,3.61,.046,1.126,2.56,'galv')
        for k in range(8):
            m.box(u+.59,v,5.33+k*.093,.069,.914,.046,'gun')
        m.roundpipe([(u,v,3.61),(u,v,1.143),(u+.149*j,v,1.143),(u+.149*j,v,.122)],.074,'black')
    m.box(u,14.9,.116,.941,5.002,.047,'steel')


def auxiliary(m):
    m.group('Fuel conditioning skid')
    plinth(m,.25,-25.38,5.52,4.83)
    for i in [-1,0,1]:
        x=.25+1.674*i
        vessel(m,x,-25.13,.49,.714,4.55,'inox','steel')
        m.roundpipe([(x,-25.13,4.96),(x,-25.13,5.62),(x,-26.81,5.62),(x,-26.81,1.169)],.117,'hazard')
        valve(m,x,-26.81,2.92,.195,'railred','Z')
    m.rod((-1.43,-26.81,1.169),(1.93,-26.81,1.169),.193,'hazard',24)
    m.roundpipe([(.25,-26.81,1.169),(.25,-27.44,1.169),(.25,-27.44,.11)],.154,'hazard')
    m.group('Oil coolers')
    for y in [-12.46,7.89]:
        x=16.87
        plinth(m,x,y,4.33,6.33)
        for s in SIDES:
            m.box(x+s*1.34,y,.49,.236,5.31,.549,'steel')
        m.box(x,y,1.02,3.21,5.231,2.68,'graphite',.112)
        for j in range(21):
            m.box(x,y-2.49+.249*j,1.04,3.38,.074,2.753,'galv')
        for s in SIDES:
            m.box(x,y+s*2.61,.99,3.465,.187,2.969,'zinc',.065)
            v=y+s*1.11
            m.roundpipe([(x-1.5,v,2.91),(14.221,v,2.91),(14.221,v,1.056),(10.37,v,1.056),(10.37,v,.133)],.136,'brass')
            m.cyl(14.221,v,1.914,.175,.497,'gun',16)


def station(m):
    m.group('Block / utility station')
    m.box(-18,0,.11,4,6,.32,'concrete',.093)
    m.box(-17.322,0,.424,1.975,5.169,2.46,'zinc',.068)
    for s in SIDES:
        m.box(-18,2.746*s,.429,3.934,.134,.061,'hazard')
        rail(m,(-19.83,2.821*s,.43),(-16.22,2.821*s,.43))
    for i in range(5):
        y=(i-2)*1.057
        m.rod((-20,y,1.52),(-19.815,y,1.52),.296,'gun',24)
        m.rod((-19.816,y,1.52),(-19.741,y,1.52),.304,'hazard',24)
        m.rod((-19.91,y,1.52),(-18.13,y,1.52),.204,'inox',24)
        m.box(-19.365,y,.426,.156,.167,.923,'gun')
        m.box(-18.301,y,2.119,.037,.845,.494,'steel')
        for j in range(4):
            m.box(-18.348,y,2.209+.092*j,.079,.726,.034,'graphite')
    for u in (-17.58,-17.08):
        m.rod((u,-2.51,2.296),(u,-2.742,2.296),.062,'brass')
        dial(m,u,-2.742,2.296,.151)
    # Utility lines split towards conditioning equipment and rear cabling.
    for s in SIDES:
        for i,k in enumerate(['silver','blue','steel']):
            x=-17.998+i*.623
            h=1.579+i*.282
            m.roundpipe([(x,s*2.36,h),(x,s*22.99,h),(x,s*22.99,.11)],.151,k)
            for j in range(5):
                v=s*(3.751+j*4.622)
                m.box(x,v,.11,.168,.199,h-.246,'gun')
                m.rod((x,v-.086,h),(x,v+.086,h),.187,'steel',20)
    for j in range(18):
        m.box(-17.38,3.88+j*1.234,2.428,2.011,1.201,.685,'galv',.071)
    for v in [4,9,14,19,24]:
        for x in [-18.52,-16.24]:
            m.box(x,v,.11,.143,.172,2.166,'graphite')
        m.box(-17.38,v,2.269,2.412,.189,.164,'gun')



def swept(m,start,end,vertical=False):
    # Cosine offset with straight tangents at both flanges, shop seams normal to the run.
    p,q=Vector(start),Vector(end)
    along=Vector((q.x-p.x,0,0))
    cross=q-p-along
    rings=[]
    for j in range(41):
        t=j/40
        c=p+along*t+cross*((1-cos(pi*t))*.5)
        d=(along+cross*(.5*pi*sin(pi*t))).normalized()
        u=Vector((0,1,0)) if vertical else Vector((0,0,1))
        v=d.cross(u)
        rings.append([c+R*(u*cos(a*tau/48)+v*sin(a*tau/48)) for a in range(48)])
        if j in [3,12,20,28,37]:
            m.rod(c-d*.039,c+d*.039,R+.041,'steel',48)
    m.m.solid(rings,'silver')


def join(m,x,y,z,s):
    m.rod((x,y,z),(x+s*.173,y,z),R+.179,'gun',48)
    m.rod((x+s*.17,y,z),(x+s*.327,y,z),R+.072,'steel',48)
    for j in range(24):
        a=j*tau/24
        u=y+(R+.1)*cos(a)
        h=z+(R+.1)*sin(a)
        m.rod((x+s*.162,u,h),(x+s*.234,u,h),.045,'inox',6)


def support(m,x,h,b):
    for s in SIDES:
        v=s*1.8
        m.box(x,v,b,.723,.652,.247,'concrete')
        m.box(x,v,b+.236,.512,.514,.091,'iron')
        m.box(x,v,b+.32,.231,.256,h-R-b-.56,'graphite')
        m.beam((x,v,h-R-1.66),(x,v*.39,h-R-.307),.154,.167,'gun')
    m.box(x,0,h-R-.352,.495,4.053,.335,'steel')
    m.ring(x,0,h,R+.025,.082,'gun','X',48)


def header(m):
    m.group('Common exhaust / expansion joints')
    a,b=TRAINS
    m.rod((a+1.92,0,HEADER),(b-1.92,0,HEADER),R,'silver',48)
    for x in [-4.36,-2.21,2.543,4.85]:
        m.rod((x-.052,0,HEADER),(x+.052,0,HEADER),R+.063,'steel',48)
    for j in range(7):
        m.ring(-3.64+j*.132,0,HEADER,R+.008,.058,'gun','X',48)
    support(m,.25,HEADER,.11)
    m.group('Block / exhaust outlet')
    m.rod((-10.14,0,HEADER),(a-1.978,0,HEADER),R,'silver',48)
    swept(m,(-18.24,0,EXIT),(-10.14,0,HEADER),True)
    m.rod((-19.85,0,EXIT),(-18.24,0,EXIT),R,'silver',48)
    join(m,-20,0,EXIT,1)
    m.group('Block / header support')
    # Brace the long columns on the cabinet roof, clear of all five couplings.
    support(m,-17.77,EXIT,2.884)
    for s in SIDES:
        m.beam((-17.77,s*1.8,3.32),(-17.77,-s*1.8,8.74),.124,.137,'gun')
        m.box(-17.77,s*1.8,5.61,.358,.365,.14,'steel')
    m.box(-17.77,0,5.61,.17,3.66,.14,'steel')
    for y in (-1.8,1.8):
        for x in (-18.34,-16.315):
            m.box(x,y,.43,.14,.171,2.455,'graphite')
        m.box(-17.32,y,2.876,2.247,.384,.134,'gun')


def adapter(m,height=EXIT,name='Return'):
    # Only fitted in the occupied bay. World coordinates match the unchanged core file.
    m.group(name+' / raised offset')
    join(m,20,-30,height,-1)
    m.rod((19.2,-30,height),(19.85,-30,height),R,'silver',48)
    swept(m,(13.26,-34.2,height),(19.2,-30,height))
    m.rod((13.21,-34.2,height),(13.26,-34.2,height),R,'silver',48)
    m.group(name+' / stack saddle')
    # Fish-mouth the saddle to the actual 64-sided stack shell.
    def saddle(radius,extra):
        ring=[]
        for i in range(48):
            a=tau*i/48
            y=radius*cos(a)
            j=math.floor(math.asin(y/2.067)*64/tau)
            t=(j+.5)*tau/64
            x=(2.067*cos(pi/64)-y*sin(t))/cos(t)
            ring.append((10.7+x+extra,-34.2+y,height+radius*sin(a)))
        return ring
    m.m.solid([saddle(R,-.008),[(13.24,y,z) for x,y,z in saddle(R,0)]],'steel')
    m.m.solid([saddle(1.49,-.008),saddle(1.49,.12)],'gun')
    m.rod((13,-34.2,height),(13.16,-34.2,height),1.496,'graphite',48)
    for j in range(24):
        a=tau*j/24
        y=-34.2+1.41*cos(a)
        h=height+1.41*sin(a)
        m.rod((12.975,y,h),(13.218,y,h),.047,'inox',6)



def library(path,names):
    with bpy.data.libraries.load(str(path),link=True,relative=True) as (data,dst):
        dst.objects=[name for name in data.objects if names(name)]
    return dst.objects


def view(sc,name,center,look,scale,size):
    cam=bpy.data.cameras.new(name)
    cam.type='ORTHO'
    cam.clip_end=560
    cam.ortho_scale=scale
    obj=bpy.data.objects.new(name,cam)
    sc.collection.objects.link(obj)
    v=Vector(look).normalized()
    obj.location=Vector(center)+240*v
    obj.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    sc.camera=obj
    sc.render.resolution_x,sc.render.resolution_y=size
    sc.render.filepath='//'+name+'.png'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.region_3d.view_distance=scale
            sp.region_3d.view_rotation=obj.rotation_euler.to_quaternion()
            sp.region_3d.view_location=Vector(center)
            sp.shading.color_type='MATERIAL'
            sp.overlay.show_extras=False
    return obj


def studio(attached):
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    sc.render.engine='CYCLES'
    sc.render.resolution_percentage=100
    sc.cycles.use_denoising=True
    sc.cycles.samples=8
    sc.cycles.max_bounces=4
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('Overcast')
    sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.8,.87,1,1)
    bg.inputs[1].default_value=.54
    host=bpy.data.collections.new('Installed gas power plant')
    if attached:
        sc.collection.children.link(host)
    stage=bpy.data.collections.new('Review studio')
    sc.collection.children.link(stage)
    lights={'Day','Front strip','Silver rim','Skylight','Ground'}
    for obj in library(CORE,lambda n: attached or n in lights):
        if obj.name in lights:
            stage.objects.link(obj)
        elif obj.type in ('MESH','EMPTY'):
            host.objects.link(obj)
    bpy.context.view_layer.update()
    return sc


def save(path):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=True,compress=True)


def build():
    OUT.mkdir(parents=True,exist_ok=True)
    key='gas_turbine_block'
    PLAN.append(dict(id=key,grades=[[3]],plot=[40,60,40],motion='Power shaft rotation'))
    m=Studio(key,1)
    floor(m)
    for x in TRAINS:
        bearings(m,x)
        hot_section(m,x)
        walk(m,x)
        generator(m,x)
    auxiliary(m)
    station(m)
    header(m)
    tris=m.finish()
    sc=studio(False)
    sc['model']='block'
    for i in range(-2,3):
        marker=bpy.data.objects.new('Port_service_'+str(i+2),None)
        sc.collection.objects.link(marker)
        marker.location=(-20,i*1.057,1.52)
    marker=bpy.data.objects.new('Port_return',None)
    sc.collection.objects.link(marker)
    marker.location=(-20,0,EXIT)
    sc['footprint_m']=[40,60]
    sc['triangles']=tris
    sc['block_mount']=[-20,0,1.52]
    sc['exhaust_m']=[-20,0,EXIT]
    view(sc,'standalone',(0,0,3.74),(.39,-1,1.01),75,(1740,1856))
    save(BLOCK)
    m=Studio(key,1)
    adapter(m)
    m.finish()
    sc=studio(True)
    root=bpy.data.objects.new('East south block',None)
    sc.collection.objects.link(root)
    root.location=LOCATION
    with bpy.data.libraries.load(str(BLOCK),link=True,relative=True) as (data,dst):
        dst.objects=[n for n in data.objects if n not in ('standalone','Day','Front strip','Silver rim','Skylight','Ground')]
    bank=bpy.data.collections.new('Gas turbine block')
    # Only the translated instance should be visible. Linking bank to the scene
    # directly would also render a second copy at the core origin.
    for item in dst.objects:
        if item.type=='MESH':
            bank.objects.link(item)
    root.instance_type='COLLECTION'
    root.instance_collection=bank
    view(sc,'connections',(17,-31.6,5.91),(.42,-1,.49),23,(1920,1280))
    view(sc,'trains',(38,-33,4.7),(.61,-1,.763),64,(1920,1600))
    view(sc,'attached',(16,0,8.2),(.63,-1,1.5),157,(2496,2190))
    save(ASSEMBLY)


def render(names,draft):
    for name in names:
        path=BLOCK if name=='standalone' else ASSEMBLY
        if bpy.data.filepath!=str(path):
            bpy.ops.wm.open_mainfile(filepath=str(path))
        sc=bpy.context.scene
        sc.camera=sc.objects[name]
        sc.render.resolution_x,sc.render.resolution_y={'standalone':(1740,1856),'attached':(2496,2190),
            'connections':(1920,1280),'trains':(1920,1600)}[name]
        sc.cycles.samples=2 if draft else 8
        sc.render.resolution_percentage=49 if draft else 100
        sc.render.filepath=str(OUT/(name+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'render' not in args:
        build()
    render([a for a in args if a in {'standalone','attached','connections','trains'}] or
           ['standalone','attached','connections','trains'],'draft' in args)
