"""Shared process services for the three petroleum bays. Local Z is up."""
from metal_bay_kit import *
from firing import heater
from oil_heaters import box_heater

palette.update(jacket='D4D2C5',brushed='A4ADAF',lagging='D6CBB4',debris='332E2A',stain='7C7364',
               enamel='236A6A',fuelblue='295D82',hearth='FF7A28',refractory='99563C',
               cokeShell='64544A',clinker='766355')
metals.update(['jacket','brushed','enamel','fuelblue','cokeShell'])

def finish_materials():
    # Nominal lobe at the centre of each textured response. Texture variation
    # in the game is supplied by the shared grain and weather shader.
    for key,mat in matcache.items():
        name=key.split(':')[0]
        spec=(.06,.59) if name in metals else (0.,.78)
        if name in ('steel','galv','gun','iron','graphite','ironScale','cokeShell'):spec=(.52,.47)
        if name in ('silver','brass','copper'):spec=(.72,.29)
        if name in ('brushed','stainless'):spec=(.56,.32)
        if name=='inox':spec=(.46,.36)
        if name=='jacket':spec=(.43,.39)
        if name in ('concrete','paving','stain','mortar','debris'):spec=(0.,.9)
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Metallic'].default_value,bs.inputs['Roughness'].default_value=spec
        if name=='hearth':
            bs.inputs['Emission Color'].default_value=(1,.11,.004,1)
            bs.inputs['Emission Strength'].default_value=1.9

def run(m,path,r=.25,k='inox'):
    m.roundpipe(path,r,k,r*2.25)
    # Couplings sit back from elbows.
    for a,b in zip(path,path[1:]):
        a,b=Vector(a),Vector(b)
        if (b-a).length<6*r:continue
        axis=(b-a).normalized()
        n=max(1,int((b-a).length/4.5))
        for j in range(n):
            c=a.lerp(b,(j+.5)/n)
            m.rod(c-axis*.089,c+axis*.089,r*1.165,'gun',20)
            m.rod(c-axis*.031,c+axis*.031,r*1.19,'galv',20)

def tee(m,x,y,z,r=.3):
    m.oval(x,y,z,r,r,r,'steel',20)
    m.cyl(x,y,z+r*.68,.064,.41,'brass')
    m.ring(x,y,z+r*.68+.41,.23,.038,'railred',n=16)
    for s in SIDES:m.rod((x,y,z+r*.68+.41),(x+s*.23,y,z+r*.68+.41),.018,'gun')

def trestle(m,x,y,h,w=1.9):
    for s in SIDES:
        u=x+w*.5*s
        m.box(u,y,.11,.44,.48,.33,'concrete')
        m.box(u,y,.44,.17,.155,h-.44,'graphite')
        m.beam((u,y,h-.82),(u-s*.55,y,h-.16),.109,.1,'steel')
    m.box(x,y,h-.17,w+.21,.2,.17,'gun')

def utilities(m,product,feed,gas,water_y=10.55,*,coker=False):
    # The outer two services turn out first. The inner pair pass inside their
    # bends. Keep a clear aisle to the canopy on the east, including its drain.
    station(m,False,exposed=True)
    cooling(m,9.23,-16.82,3,2,6.3)
    if not coker:m.group('Transfer manifold')
    branches=[
        [(15.24,-2.114,3.55),(15.24,-23.14,3.55),(12.52,-23.14,3.55),(12.52,-23.14,3.36),(11.15,-23.14,3.36)],
        [(14.46,-1.057,3.55),(14.46,-8.2,3.55),(14.46,-8.2,7.8)]+feed,
        gas,
        [(14.46,1.057,3.55),(14.46,8.1,3.55),(14.46,8.1,9.8)]+product,
        [(15.24,2.114,3.55),(15.24,water_y,3.55),(15.24,water_y,6.65),(1.8,water_y,6.65),(1.8,water_y,.11)]]
    if coker:
        branches[0]=[(15.24,-2.114,3.55),(15.24,-19.75,3.55),(15.24,-23.15,3.36),(11.15,-23.15,3.36)]
        branches[4]=branches[4][:3]
    for i,(path,k) in enumerate(zip(branches,['china','viridian','inox','enamel','steel'])):
        if coker:m.group('Service run %d'%i)
        y=(i-2)*1.057
        run(m,[(16.25,y,3.55)]+path,.167,k)
        tee(m,16.5,y,3.55,.205)
    if coker:m.group('Transfer manifold')
    for y in [-6.3,5.9]:trestle(m,14.85,y,3.38,1.46)
    if coker:trestle(m,15.24,14.07,6.4)
    else:trestle(m,8.25,water_y,6.48)
    for y in (-12.6,-19.75):trestle(m,15.24,y,3.38,1.02)
    if coker:m.group("Cooling header")
    # Tops of both fan banks return to one common header.
    y=-23.15 if coker else -23.14
    run(m,[(11.15,y,3.36),(7.31,y,3.36)],.18,'china')
    m.group('Apron drainage and bund')
    for x,y,w in [(-3,-28.4,16),(10,-24.1,7),(-6,29.26,15)]:
        m.box(x,y,.111,w,.48,.025,'iron')
        for j in range(int(w/.15)):m.box(x-w/2+.075+.15*j,y,.136,.055,.45,.016,'galv')
        for s in SIDES:m.box(x,y+s*.29,.111,w,.082,.035,'stain')
    for x in [-18.24,18.24]:
        for y in [-14,14]:
            m.box(x,y,.11,.22,19,.14,'concrete')
            for j in range(-9,10,3):m.box(x,y+j,.251,.22,.8,.015,'yellow')

def furnace(m,x,y,flue,large=True,reforming=False):
    if large:box_heater(m,x,y,flue,reforming)
    else:heater(m,x,y,flue,False)
    m.group('Burner ports')
    r,lo,hi=(6.33,4.69,17.11) if large else (4.27,3.12,11.12)
    for j in range(6):
        u=x+(j-2.5)*r/3
        for z in [lo+1.33,hi-1.49]:
            m.rod((u,y-r-.32,z),(u,y-r-.34,z),.206,'hearth',20)

def compressor(m,x,y):
    m.group('Compression skid')
    plinth(m,x,y,10.8,4.9)
    drive(m,x+2.95,y,2.17,'fuelblue',3.79,1.23)
    m.box(x+2.95,y,.49,3.7,2.06,.82,'china')
    m.rod((x-4.66,y,2.17),(x+1,y,2.17),.44,'gun',32)
    for i in range(3):
        u=x-3.7+i*1.55
        r=1.41-i*.17
        m.rod((u-.7,y,2.17),(u+.7,y,2.17),r,'brushed',40)
        m.ring(u,y,2.17,r,.103,'enamel','X')
        m.box(u,y,.49,.93,1.7,1.12,'gun')
        run(m,[(u,y,3),(u,y,4.48),(u,y-1.94,4.48),(u,y-1.94,1.72)],.194,'inox')
        dial(m,u,y-r,2.17,.21)
    run(m,[(x-4.6,y-1.94,1.72),(x+.54,y-1.94,1.72),(x+.54,y,1.72),(x+.54,y,2.17)],.232,'china')
    m.group('Compressor coupling',(x+.54,y,2.17))
    for j in range(8):
        a=j*pi/4
        m.rod((x+.31,y+.49*cos(a),2.17+.49*sin(a)),(x+.75,y+.49*cos(a),2.17+.49*sin(a)),.063,'brass')
    m.ring(x+.54,y,2.17,.55,.085,'steel','X')
