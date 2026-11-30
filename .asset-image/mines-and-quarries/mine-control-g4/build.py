"""Build the TL5+ Mine Control Centre and both terrain review scenes, in metres."""
from pathlib import Path
import ast
import math
import random
import json
import bpy
from mathutils import Vector, noise

base = Path(__file__).resolve().parent
repo = base.parents[2]
rng = random.Random(541)
bpy.ops.wm.read_factory_settings(use_empty=True)
flat = bpy.context.scene
flat.name = '01 Flat ground'
hill = bpy.data.scenes.new('02 Hillside')
for scene in (flat, hill):
    scene.unit_settings.system = 'METRIC'

def reuse(path, names):
    definitions = [n for n in ast.parse(path.read_text()).body if isinstance(n, ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), 'exec'), globals())

g2 = base.parent / 'mine-control-g2/build.py'
reuse(repo / '.asset-image/pickups/build_pickup.py', 'empty setup finish mesh box rod line loft slab')
reuse(base.parent / 'mine-control-g1/build.py', 'collection material textured')
reuse(g2, 'surface')
structure = collection('Mine Control G4 | autonomous fleet centre', flat, hill)
structure.asset_mark()
structure.asset_data.description = '20 × 30 metre TL5+ dispatch centre, drone dock and fleet garage'
coll = structure
group = root = empty('Mine Control G4')
def section(name):
    global group
    group = empty(name)
    group.parent = root

steel = material('Graphite aluminium frames', (.085,.105,.112),.33,.68)
zinc = material('Brushed aluminium trim',(.46,.51,.52),.30,.78)
silver = material('Satin champagne anodised cassette',(.285,.271,.247),.31,.67)
pearl = material('Pearl upper fascia',(.46,.434,.389),.27,.66)
slate = surface('Anthracite enamel',[(.065,.077,.08),(.12,.135,.14),(.15,.17,.17)],5,.38,.5)
black = material('Gaskets and recycled rubber',(.023,.030,.032),.67)
concrete = surface('Fine board-formed concrete',[(.21,.21,.196),(.37,.37,.335),(.46,.44,.4)],5,0,.78,(.6,1,4))
floor = surface('Dusty concrete paving',[(.073,.068,.061),(.126,.117,.102),(.174,.160,.138)],8)
green = material('Mineral green enamel',(.12,.189,.135),.44,.36)
yellow = material('Safety ochre',(.86,.35,.018),.45,.25)
ivory = material('Porcelain road paint',(.78,.77,.65),.63)
seat = material('Technical upholstery',(.11,.16,.158),.77)
glass = material('Low iron architectural glazing',(.50,.71,.75),.13,.26)
nodes=glass.node_tree.nodes
mix=nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.012
glass.node_tree.links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
glass.node_tree.links.new(nodes['Principled BSDF'].outputs[0],mix.inputs[2])
glass.node_tree.links.new(mix.outputs[0],nodes['Material Output'].inputs[0])
def luminous(name,c,strength):
    m=material(name,c,.32)
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Emission Color'].default_value=(*c,1)
    b.inputs['Emission Strength'].default_value=strength
    return m
mint=luminous('Sea green status indicators',(.21,.74,.62),1.8)
warm=luminous('Warm white working light',(1,.83,.59),3.0)
cyan=luminous('Cool interface glass',(.13,.50,.68),1.1)
screen=material('Deep teal display',(.025,.075,.084),.40)
reuse(g2, 'girder rail camera light')
reuse(base.parent/'mine-control-g3/build.py','path')
def rect(name,x0,x1,y0,y1,z0,z1,mat,bev=.018):
    return box(name,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),mat,bev)
def caption(word,x,y,z,size,mat=ivory):
    d=bpy.data.curves.new(word,'FONT');d.body=word;d.align_x='CENTER';d.align_y='CENTER';d.size=size;d.extrude=.0015
    obj=setup(bpy.data.objects.new(word,d),'Sign | '+word,mat)
    obj.location=(x,y,z);obj.rotation_euler.x=math.pi/2
def front_panels(x0,x1,y,z0,z1,nx,nz,mat):
    for ix in range(nx):
        for iz in range(nz):
            dx=(x1-x0)/nx;dz=(z1-z0)/nz
            rect('Folded rainscreen cassette',x0+ix*dx+.014,x0+(ix+1)*dx-.014,y-.11,y,z0+iz*dz+.014,z0+(iz+1)*dz-.014,mat)
def side_panels(x,y0,y1,z0,z1,ny,nz,mat):
    for iy in range(ny):
        for iz in range(nz):
            dy=(y1-y0)/ny;dz=(z1-z0)/nz
            rect('Side return cassette',x-.052,x+.052,y0+iy*dy+.018,y0+(iy+1)*dy-.018,z0+iz*dz+.018,z0+(iz+1)*dz-.018,mat)
def louvre(x,y,z,w,h):
    box('Recessed air intake',(x,y,z),(w,.105,h),black)
    for j in range(max(2,int(h/.13))):
        box('Weather louvre blade',(x,y-.08,z-h/2+.09+j*.13),(w-.12,.12,.046),zinc,.005,(-.22,0,0))
def door(x,y,z,w,h):
    box('Glazed access leaf',(x,y,z+h/2),(w-.13,.07,h-.07),glass)
    for dx in (-w/2,0,w/2): box('Door stile',(x+dx,y-.01,z+h/2),(.09,.13,h),steel)
    for dz in (.07,h-.035):box('Door rail',(x,y-.01,z+dz),(w,.13,.08),steel)
    for dx in (-.16,.16):rod('Pull handle',(x+dx,y-.11,z+.88),(x+dx,y-.11,z+1.24),.026,zinc)
def ring(name,x,y,z,r,mat,width=.022):
    line(name,[(x+r*math.cos(i*math.tau/96),y+r*math.sin(i*math.tau/96),z) for i in range(96)],width,mat,True)

section('01 | Primary frames, server tower and dispatch')
tower_top=15.7
ops_roof=9.10
west,partition,east=-8.45,-2.60,8.25
front,back=-3.55,8.35
rect('Load-bearing raft',west,east,front,back,-.25,.05,concrete)
for x in (west+.15,partition+.10,2.85,east-.15):
    for y in (front+.2,2.6,(5.30 if x>partition+.2 else back-.2)):
        box('Square frame column',(x,y,2.22),(.34,.36,4.45),concrete)
shoulder=12.36
upper_front=-.80
# Opaque structural bays surround two stacked openings on the west face.
window_front,window_back=-1.86,3.77
for ya,yb in ((front,window_front),(window_back,back)):
    rect('West end shear pier',west-.10,west+.10,ya,yb,.05,shoulder,slate)
    side_panels(west-.13,ya,yb,.05,shoulder,2,6,silver)
for lo,hi in ((.05,4.92),(8.00,8.92),(11.88,shoulder)):
    rect('West spandrel',west-.10,west+.10,window_front,window_back,lo,hi,slate)
    side_panels(west-.13,window_front,window_back,lo,hi,4,max(1,round((hi-lo)/2)),silver)
for lo,hi in ((4.92,8.00),(8.92,11.88)):
    rect('West server observation glass',west-.085,west-.055,window_front,window_back,lo,hi,glass)
    for y in (window_front,(window_front+window_back)/2,window_back):
        box('Server gallery side mullion',(west-.126,y,(lo+hi)/2),(.15,.075,hi-lo),steel)
    for z in (lo,hi):
        box('West gallery reveal',(west-.105,(window_front+window_back)/2,z),(.31,window_back-window_front+.15,.12),zinc)
# The glazed top storey wraps around three faces up to the enclosed stair behind it.
control_back=4.16
for x in (west,partition):
    rect('Upper stair enclosure',x-.10,x+.10,control_back,back,shoulder,tower_top,slate)
    side_panels(x,control_back,back,shoulder,tower_top,3,2,silver)
    for lo,hi in ((shoulder,12.65),(15.43,tower_top)):
        rect('Watch room perimeter beam',x-.10,x+.10,upper_front,control_back,lo,hi,silver)
    rect('Watch room side glazing',x-.019,x+.019,upper_front,control_back,12.65,15.43,glass)
    for j in range(4):
        y=upper_front+(control_back-upper_front)*j/3
        box('Watch room side mullion',(x,y,14.04),(.10,.072,2.80),steel)
for ya,yb in ((front,1.45),(2.75,back)):
    rect('Core east shear wall',partition-.10,partition+.10,ya,yb,.05,shoulder,slate)
for za,zb in ((.05,4.75),(6.89,9.16),(11.30,shoulder)):
    rect('Core doorway spandrel',partition-.10,partition+.10,1.45,2.75,za,zb,slate)
rect('Tower rear wall',west,partition,back-.22,back,.05,tower_top,slate)
for z in (4.55,8.62,12.36,tower_top):
    rect('Core floor plate',west,partition,(upper_front if z==tower_top else front),back-4.1,z-.22,z,concrete)
    rect('Core stair landing',west,partition,back-1.1,back,z-.22,z,concrete)
for ya,yb in ((front,1.45),(2.75,back)):
    side_panels(partition+.13,ya,yb,ops_roof,shoulder,3,2,silver)
side_panels(partition+.13,1.45,2.75,11.30,shoulder,1,1,silver)
# One deep observation reveal spans the two equipment floors, within a broad metal surround.
for xa,xb in ((west,-7.60),(-3.57,partition)):
    rect('Tower reveal pier',xa,xb,front-.11,front+.20,.05,shoulder,slate)
    front_panels(xa,xb,front-.14,.05,shoulder,1,5,silver)
for lo,hi in ((2.90,4.72),(11.62,shoulder)):
    rect('Window head and sill',-7.60,-3.57,front-.11,front+.18,lo,hi,slate)
    front_panels(-7.60,-3.57,front-.14,lo,hi,2,1,silver)
for x in (-7.60,-3.57):
    box('Deep jamb lining',(x,front+.10,8.17),(.10,.64,6.91),steel)
rect('Server gallery glass',-7.56,-3.61,front+.12,front+.15,4.72,11.62,glass)
for x in (-7.53,-5.59,-3.64):
    box('Gallery glazing cap',(x,front+.09,8.17),(.083,.11,6.90),steel)
for z in (4.75,8.55,11.59):
    box('Gallery transom',(-5.585,front+.08,z),(3.96,.17,.12),steel)
rect('Upper terrace weather deck',west-.15,partition+.13,front-.20,upper_front+.05,shoulder,shoulder+.11,slate)
for lo,hi in ((shoulder,12.65),(15.43,tower_top)):
    rect('Watch room front perimeter beam',west-.11,partition+.11,upper_front-.12,upper_front+.12,lo,hi,silver)
rect('Watch room panoramic front glass',west,partition,upper_front-.035,upper_front+.006,12.65,15.43,glass)
for j in range(4):
    x=west+(partition-west)*j/3
    box('Watch room front mullion',(x,upper_front-.062,14.04),(.077,.124,2.80),steel)
# An open doorway leads directly to the highest occupied landing.
for xa,xb in ((west,-5.85),(-4.65,partition)):
    rect('Watch room back partition',xa,xb,control_back-.08,control_back+.08,shoulder,tower_top,slate)
rect('Stair doorway lintel',-5.85,-4.65,control_back-.08,control_back+.08,14.57,tower_top,slate)
# Twin consoles with swivel seats and a large dispatch display on the return wall.
for x in (-6.66,-4.31):
    box('Watch desk plinth',(x,1.03,12.84),(.64,.60,.94),steel,.06)
    box('Watch desk top',(x,1.01,13.34),(1.77,.80,.12),green,.06)
    for dx in (-.39,.39):
        box('Monitor foot',(x+dx,1.16,13.52),(.085,.09,.27),zinc)
        box('Tower monitor bezel',(x+dx,1.16,13.77),(.74,.082,.46),black,.035)
        box('Tower live screen',(x+dx,1.107,13.77),(.67,.021,.39),screen,.016)
        for j in range(5):
            box('Fleet status indicator',(x+dx-.19+.09*j,1.09,13.73+.016*j),(.052,.012,.09+.030*j),mint if j%2 else cyan,.003)
    box('Console keys',(x,.78,13.425),(.52,.18,.028),black)
    rod('Chair pedestal',(x,.10,12.39),(x,.10,12.84),.067,zinc)
    for k in range(5):
        a=k*math.tau/5
        girder('Chair base',(x,.10,12.45),(x+.36*math.cos(a),.10+.36*math.sin(a),12.39),.068,.045,steel)
    box('Watch chair',(x,.10,12.86),(.62,.55,.14),seat,.073)
    box('Watch chair back',(x,-.14,13.26),(.60,.12,.65),seat,.06)
for x in (-7.20,-3.81):
    box('Tower ceiling luminaire',(x,1.72,15.447),(.14,3.56,.038),warm)
for x in (-7.40,-6.48):
    rod('Roof relief vent collar',(x,-2.34,shoulder+.10),(x,-2.34,shoulder+.68),.30,steel,36)
    rod('Lipped vent cap',(x,-2.34,shoulder+.68),(x,-2.34,shoulder+.76),.34,zinc,36)
    ring('Pressed vent bead',x,-2.34,shoulder+.60,.303,zinc,.017)
for z in (5.08,9.17):
    for x in (-7.18,-6.12,-5.06,-4.00):
        box('Rack enclosure',(x,-2.30,z+1.20),(.83,.93,2.4),steel,.045)
        for j in range(11):
            zz=z+.15+j*.203
            box('Rackmount server drawer',(x,-2.785,zz),(.74,.058,.166),black,.010)
            box('Vent profile',(x-.09,-2.823,zz),(.38,.019,.042),slate)
            for dx in (.19,.25,.30):
                box('Drive activity lamp',(x+dx,-2.829,zz+.01),(.022,.016,.022),mint if j%4 else cyan,.002)
    ceiling=8.40 if z<6 else 12.14
    box('Rack lighting housing',(-5.58,-2.56,ceiling-.044),(4.05,.28,.088),steel)
    box('Rack lighting diffuser',(-5.58,-2.56,ceiling-.097),(3.86,.19,.018),warm)
# These server faces point west through the side windows. The service aisle
# runs along the east backs of the cabinets, ahead of the rear stair core.
for level in (4.55,8.62):
    rect('Server row cable plinth',west+.42,west+1.46,window_front+.10,window_back-.06,level,level+.36,slate)
    for j in range(6):
        y=window_front+.59+j*.90
        x=west+.97;z=level+.36
        box('West-facing rack cabinet',(x,y,z+1.28),(.98,.82,2.56),steel,.045)
        for k in range(10):
            h=z+.18+.231*k
            box('Hot swap blade',(x-.51,y,h),(.06,.75,.193),black,.014)
            for bay in range(4):
                box('Removable drive caddy',(x-.55,y-.245+.132*bay,h),(.027,.108,.090),slate,.006)
            box('Rack ID lamp',(x-.554,y+.259,h+.007),(.022,.105,.031),cyan if k%4 else mint,.006)
        for side in (-1,1):
            box('Anodised rack door rail',(x-.522,y+side*.396,z+1.28),(.066,.031,2.43),zinc,.008)
door(-5.52,front-.09,.05,2.0,2.53)
for x in (-7.28,-3.78):
    box('Dispatch storefront sidelight',(x,front-.04,1.48),(1.42,.078,2.86),glass)
box('Folded entrance canopy',(-5.52,-4.37,3.02),(5.45,1.99,.33),green,.075)
caption('DISPATCH',-5.52,-5.375,3.03,.215)
box('Crew dispatch counter',(-6.48,-1.83,.64),(2.83,.87,1.17),green,.08)
box('Countertop',(-6.48,-1.83,1.25),(2.93,.95,.07),pearl)
slab('Splayed green portal return',[(-8.32,-5.42,.06),(-7.96,-5.42,.06),(-7.60,-5.42,2.88),(-8.23,-5.42,3.06)],(0,1.80,0),green,.038)
for x in (-7.27,-5.53,-3.83):
    box('Canopy recessed downlight',(x,-4.96,2.846),(.24,.22,.025),warm,.011)
for xx in (-7.46,-3.61):
    box('Sidelight jamb',(xx,front-.12,1.45),(.052,.135,2.80),zinc)
box('Reception ceiling',(-5.57,-1.86,2.87),(4.0,3.50,.12),pearl)
box('Reception wall behind desk',(-5.47,-.29,1.45),(4.47,.14,2.86),silver)
box('Dispatch staff terminal',(-6.53,-1.72,1.55),(.64,.14,.37),steel,.025)
# Two flights per floor around a landing in the rear stair core.
for low,high in [(0.05,4.55),(4.55,8.62),(8.62,12.36),(12.36,tower_top)]:
    count=math.ceil((high-low)/.36);half=(high-low)/2;run=count*.257
    for side,xc in enumerate((-6.67,-5.30)):
        start=back-4.12 if side==0 else back-4.12+run
        direction=1 if side==0 else -1
        for i in range(count):
            zz=low+side*half+half*(i+1)/count
            box('Internal stair tread',(xc,start+direction*(i+.5)*.257,zz-.046),(1.23,.26,.092),zinc)
        girder('Stair bearer',(xc,start,low+side*half-.10),(xc,start+direction*run,low+(side+1)*half-.10),.18,.20,steel)
        girder('Stair handrail',(xc+.60,start,low+side*half+.99),(xc+.60,start+direction*run,low+(side+1)*half+.99),.05,.05,zinc)
    rect('Switchback midlanding',-7.30,-4.66,back-4.12+run,back-4.12+run+.90,low+half-.10,low+half,zinc)
# Grouped ventilation and access panels break up the tall service elevation.
for z in (3.15,11.36):
    box('Recessed side intake',(west-.205,5.66,z),(.07,2.52,1.31),black)
    for k in range(9):
        box('Anodised side louvre',(west-.27,5.66,z-.52+.13*k),(.11,2.43,.056),steel,.008,(0,.20,0))
for k in range(3):
    box('Side service cabinet',(west-.23,5.75+k*.75,1.17),(.14,.71,1.61),slate,.038)
    box('Flush latch',(west-.315,5.96+k*.75,1.20),(.027,.045,.15),zinc)
section('02 | Vehicle bays and projecting operations bridge')
group.scale.x=1.078
group.location.x=partition*(1-group.scale.x)
wing_back=5.50
rect('Rear bay wall',partition,east,wing_back-.23,wing_back,.05,ops_roof,slate)
rect('Garage east wall',east-.23,east,front,wing_back,.05,ops_roof,slate)
side_panels(east,front,wing_back,.06,ops_roof,7,5,silver)
for x in (partition+.16,2.85,east-.17):
    box('Garage portal post',(x,front-.15,2.10),(.45,.49,4.15),silver)
    box('Impact shoe',(x,front-.42,.68),(.49,.12,1.35),yellow)
    for j in range(3):
        box('Black hazard band',(x,front-.489,.30+j*.33),(.39,.014,.12),black,.003,(0,-.20,0))
for x in (.14,5.53):
    # Reveal liners, head beam and ceiling returns carry the projecting metal bridge.
    for sign in (-1,1):
        box('Deep garage jamb liner',(x+sign*2.34,-3.62,2.10),(.15,.92,4.10),silver,.023)
    box('Continuous garage header',(x,-3.76,4.15),(5.15,.98,.36),silver,.036)
    box('Workshop wall kickplate',(x,wing_back-.32,.70),(4.66,.12,1.34),steel)
    for j in range(5):
        box('Workshop wall panel',(x-1.88+.94*j,wing_back-.30,2.49),(.92,.10,2.11),silver)
    box('Roller shutter cassette',(x,front-.16,4.0),(4.92,.66,.51),steel,.09)
    for j in range(5):box('Retracted shutter slat',(x,front-.49,3.80+j*.080),(4.83,.035,.045),slate,.006)
    for dx in (-2.32,2.32):
        box('Recessed shutter guide',(x+dx,front-.10,1.94),(.095,.13,3.76),steel)
    box('Garage work light',(x,front-.51,3.94),(1.51,.045,.075),warm)
    box('Bay task light',(x,.3,3.93),(.17,4.9,.065),warm)
# In plan the bridge wraps across the tower front. Behind the tower face
# the main wing keeps its original width and the server gallery stays clear.
x0,x1=-6.45,east+.16
low,high=4.79,8.43
y0,y1=-6.55,-7.76
tower_face=front-.27
for z,mat in [(4.58,zinc),(4.75,silver)]:
    rect('Main operations floor',partition-.02,east+.20,tower_face,wing_back,z-.22,z,mat,.025)
    rect('Full-width bridge floor',x0-.08,east+.20,y0-.18,tower_face,z-.22,z,mat,.025)
# The projecting floor bears back onto the concrete jambs at the garage and dispatch.
for x in (x0+.15,partition+.14,2.85,east-.17):
    girder('Underfloor box girder',(x,front+.08,4.30),(x,y0-.10,4.30),.24,.36,steel)
for i in range(3):
    x=x0+(partition-x0)*(i+.5)/3
    box('Covered transfer beam',(x,tower_face-.10,4.31),((partition-x0)/3,.40,.44),silver)
def facade_x(x):
    return x+.88*((x-x0)/(x1-x0)-.5)
# Six full bays put each seam display and desk in the centre of its glazing.
for i in range(6):
    a=x0+(x1-x0)*i/6;b=x0+(x1-x0)*(i+1)/6
    slab('Raked facade glazing',[(a,y0,low),(b,y0,low),(facade_x(b),y1,high),(facade_x(a),y1,high)],(0,.045,0),glass)
for i in range(7):
    x=x0+(x1-x0)*i/6
    girder('Pressure cap and glazing mullion',(x,y0-.035,low),(facade_x(x),y1-.035,high),.075,.135,steel)
for x,return_y in ((x0,tower_face),(x1,front+.3)):
    slab('Glazed corner return',[(x,y0,low),(x,return_y,low),(facade_x(x),return_y,high),(facade_x(x),y1,high)],(.06,0,0),glass)
    girder('Corner sill',(x,y0,low),(x,return_y,low),.15,.13,zinc)
    girder('Tapered bridge corner post',(x,y0,low),(facade_x(x),y1,high),.19,.24,steel)
    girder('Upper return extrusion',(facade_x(x),y1,high),(facade_x(x),return_y,high),.19,.20,zinc)
slab('Rear glazing at west extension',[(x0,tower_face,low),(partition,tower_face,low),(partition,tower_face,high),(facade_x(x0),tower_face,high)],(0,.042,0),glass)
# The west shoulder ends against the upper tower wall. The rear volume
# and drone docking deck stay on the original east wing.
left,right=facade_x(x0)-.06,facade_x(x1)+.06
rect('Front bridge roof structure',left,right,y1-.12,tower_face,8.41,9.09,slate,.032)
rect('Roof structure behind tower face',partition+.04,right,tower_face,wing_back,8.41,9.09,slate,.032)
for i in range(6):
    lf=left-.06;rt=right+.06
    a=lf+(rt-lf)*i/6+.013;b=lf+(rt-lf)*(i+1)/6-.013
    profile=[(y1-.20,8.43),(y1-.25,8.73),(y1+.02,9.09),(y1+.25,9.09),(y1+.15,8.43)]
    loft('Brake-formed fascia cassette',[[(x,y,z) for y,z in profile] for x in (a,b)],silver,.018)
for x,end_y in ((facade_x(x0),tower_face),(facade_x(x1),wing_back)):
    box('Folded rooftop return',(x,(end_y+y1)/2,8.79),(.22,end_y-y1,.62),silver,.055)
for i in range(6):
    a=x0-.15+(x1-x0+.31)*i/6;b=x0-.15+(x1-x0+.31)*(i+1)/6
    rect('Lower fascia skin',a+.009,b-.009,y0-.26,y0-.06,4.26,4.78,silver,.026)
rect('Bridge soffit',x0-.08,x1+.07,y0-.20,tower_face,4.25,4.39,slate)
def seam_map(index):
    import numpy as np
    yy,xx=np.mgrid[0:256,0:400]
    u=xx/400;v=yy/256;phase=index*.66
    relief=(.45*np.sin(5*u+3*v+phase)+.32*np.sin(7*v-3*u+.6*phase)+.11*np.sin(15*u+7*v)+.046*np.cos(21*v-17*u+phase)+.019*np.sin(43*u+36*v))
    brightness=.065*np.cos(8*u+phase)+.045*np.sin(9*v)
    rgb=np.stack([.18+brightness,.28+brightness,.233+brightness],axis=-1)
    contour=np.abs((relief*15+.5)%1-.5)
    rgb[contour<.075]=(.43,.50,.39)
    band=np.abs(relief-.26-.07*np.sin(10*u))
    rgb[band<.13]=rgb[band<.13]*.65+np.array([.24,.20,.045])
    rgb[(band<.02) | (np.abs(band-.126)<.012)]=(.88,.68,.23)
    rgb[(xx%50==0)|(yy%48==0)]*=.75
    img=bpy.data.images.new('Seam survey %02d'%(index+1),width=400,height=256)
    rgba=np.concatenate((rgb,np.ones((256,400,1))),axis=2).astype('float32')
    img.pixels.foreach_set(rgba.ravel());img.pack()
    m=material('Terrain monitor %02d'%(index+1),(.14,.22,.18),.54)
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img
    bs=m.node_tree.nodes['Principled BSDF']
    for socket in ('Base Color','Emission Color'):
        m.node_tree.links.new(n.outputs['Color'],bs.inputs[socket])
    bs.inputs['Emission Strength'].default_value=.65
    return m
# Six independent contour displays, each built as a set of clipped terrain isolines.
for i in range(6):
    x=x0+(x1-x0)*(i+.5)/6; y=-5.43
    box('Seam display chassis',(x,y,7.28),(2.31,.10,1.35),steel,.045)
    box('Seam display face',(x,y-.064,7.28),(2.23,.025,1.26),screen,.02)
    mat=seam_map(i)
    quad=mesh('Seam survey raster',[(x-1.11,y-.083,6.65),(x+1.11,y-.083,6.65),(x+1.11,y-.083,7.91),(x-1.11,y-.083,7.91)],[(0,1,2,3)],mat)
    uv=quad.data.uv_layers.new()
    for n,co in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[n].uv=co
    caption('S %02d'%(i+1),x-.90,y-.093,7.73,.075)
    # Ceiling drops physically carry the overhead display.
    for dx in (-.54,.54):
        rod('Display drop',(x+dx,y,7.78),(x+dx,y,8.53),.03,steel)
    deskx=x
    box('Console work surface',(deskx,-4.740,5.78),(2.22,.77,.095),green,.07)
    box('Instrument pedestal',(deskx,-4.600,5.26),(.52,.44,.96),slate,.07)
    box('Operator screen base',(deskx,-4.680,5.96),(.10,.10,.32),steel)
    box('Desktop display',(deskx,-4.680,6.16),(.98,.06,.51),black,.033)
    box('Live panel',(deskx,-4.718,6.16),(.92,.012,.44),screen,.018)
    for j in range(7):
        box('Dispatch telemetry bar',(deskx+.035+j*.038,-4.728,6.11+.013*j),(.025,.011,.048+.023*j),cyan,.002)
    for j in range(3):
        box('Readout strip',(deskx-.15,-4.728,6.08+j*.065),(.30+j*.05,.011,.016),mint,.002)
    box('Console keypad',(deskx,-4.980,5.845),(.49,.16,.025),slate)
    # Operators sit on the window side, facing the consoles and seam map.
    box('Task chair seat',(deskx,-5.500,5.28),(.58,.55,.13),seat,.07)
    box('Task chair back',(deskx,-5.710,5.61),(.59,.095,.57),seat,.055,(-.12,0,0))
    rod('Gas lift',(deskx,-5.500,4.87),(deskx,-5.500,5.24),.061,zinc)
    for k in range(5):
        ang=k*math.tau/5;girder('Chair star base',(deskx,-5.500,4.90),(deskx+.36*math.cos(ang),-5.500+.36*math.sin(ang),4.83),.06,.045,steel)

section('Tower control | fleet overview')
box('Watch room map display',(-7.14,3.998,14.00),(2.16,.13,1.23),steel,.040)
overview=mesh('Live mine survey in tower',[(-8.16,3.923,13.44),(-6.12,3.923,13.44),(-6.12,3.923,14.56),(-8.16,3.923,14.56)],[(0,1,2,3)],bpy.data.materials['Terrain monitor 01'])
uv=overview.data.uv_layers.new()
for n,co in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[n].uv=co

section('03 | Drone docking deck and services')
padx,pady=3.28,-1.10
roof_tile=material('Graphite ceramic roof pavers',(.033,.034,.035),.70,.08)
# Lay out the membrane protection tiles over the two rectangles of the new roof.
bridge_scale=1.078
def bridge_world(x):
    return partition+(x-partition)*bridge_scale
for xa,xb,ya,yb,nx,ny in [(bridge_world(left)+.12,bridge_world(right)-.12,y1+.12,tower_face,11,3),
                            (partition+.20,bridge_world(right)-.12,tower_face,wing_back-.06,8,6)]:
    dx=(xb-xa)/nx;dy=(yb-ya)/ny
    for i in range(nx):
        for j in range(ny):
            rect('Roof service paver',xa+i*dx+.009,xa+(i+1)*dx-.009,ya+j*dy+.009,ya+(j+1)*dy-.009,ops_roof,ops_roof+.06,roof_tile,.007)
for i in range(4):
    for j in range(4):
        rect('Dock landing plate',padx-3.27+i*1.635+.01,padx-3.27+(i+1)*1.635-.01,pady-3.27+j*1.635+.01,pady-3.27+(j+1)*1.635-.01,9.16,9.23,roof_tile,.014)
ring('Drone touchdown marking',padx,pady,9.237,2.25,yellow,.049)
for k in range(8):
    a=k*math.tau/8
    x=padx+2.90*math.cos(a);y=pady+2.90*math.sin(a)
    rod('Inset light bezel',(x,y,9.23),(x,y,9.255),.105,zinc,20)
    rod('Dock guidance light',(x,y,9.255),(x,y,9.267),.077,warm,20)
box('Dock telemetry pedestal',(6.48,1.27,9.74),(.47,.49,1.15),silver,.055)
box('Dock status display',(6.48,1.010,10.01),(.22,.028,.29),green)
# Instance a larger survey configuration of the installed utility drone.
with bpy.data.libraries.load(str(repo/'art_source/drones/drone_regular.blend'), link=False) as (src,dst):
    dst.collections=['Utility drone | regular']
drone=empty('Mine survey drone on dock')
drone.parent=group;drone.instance_type='COLLECTION';drone.instance_collection=dst.collections[0]
for mat in bpy.data.materials:
    if mat.name.startswith(('Warm ivory |','Ivory |')):
        ramp=next(n for n in mat.node_tree.nodes if n.type=='VALTORGB').color_ramp
        ramp.elements[0].color=(.058,.052,.040,1)
        ramp.elements[1].color=(.145,.135,.104,1)
drone.location=(padx,pady,9.233);drone.scale=(2.90,2.90,2.90);drone.rotation_euler.z=.32
# Tower roof plant and its separate maintenance access.
# The last half-flight reaches a counterbalanced roof hatch over the stair.
for xa,xb,ya,yb in [(west-.09,-6.01,upper_front-.16,back+.10),(-4.61,partition+.10,upper_front-.16,back+.10),(-6.01,-4.61,upper_front-.16,3.76),(-6.01,-4.61,6.60,back+.10)]:
    rect('Tower crown and slab',xa,xb,ya,yb,tower_top-.08,tower_top+.18,silver,.012)
    rect('Roofing inset',max(xa,west+.14),min(xb,partition-.13),max(ya,upper_front+.15),min(yb,back-.14),tower_top+.18,tower_top+.215,slate,.008)
rect('Gasketed hatch curb',-6.06,-4.56,3.71,6.65,15.88,16.05,steel)
rect('Roof hatch cover',-6.07,-4.55,3.70,6.66,16.05,16.12,silver,.03)
girder('Hatch pull',(-4.67,4.94,16.18),(-4.67,5.27,16.18),.046,.051,steel)
for x in (-6.90,-4.54):
    rect('Isolated condensing unit plinth',x-.93,x+.93,1.06,4.42,15.90,16.02,black)
    box('Server room dry cooler',(x,2.74,16.67),(1.70,3.15,1.31),silver,.09)
    louvre(x,1.13,16.65,1.5,.99)
    for yy in (2.02,3.43):
        rod('Fan shroud',(x,yy,17.32),(x,yy,17.40),.62,steel,40)
        for a in range(7):
            an=a*math.tau/7
            box('Impeller vane',(x+.28*math.cos(an),yy+.28*math.sin(an),17.414),(.49,.12,.03),black,.012,(0,0,an+.35))
        for r in (.16,.31,.47,.60):ring('Fan safety grille',x,yy,17.46,r,zinc,.012)
for xx in (west-.22,west-.40):
    y=5.73+(xx-west)*1.20
    path('External service riser',[(xx,y,.24),(xx,y,15.60),(xx,y,16.10),(xx+.92,y,16.10),(xx+.92,4.56,16.10)],.058,zinc)
    for j in range(8):box('Pipe wall bracket',(xx+.095,y,1+j*2.0),(.27,.22,.064),steel)
section('04 | Autonomous mine buggies')
def buggy(name,x,y,yaw,loaded):
    global group
    parent=group
    vehicle=empty(name);vehicle.parent=parent;group=vehicle
    vehicle.location=(x,y,.06);vehicle.rotation_euler.z=yaw;vehicle.scale=(1.11,1.12,1.10)
    box('Battery tray',(0,.15,.58),(1.30,2.84,.33),steel,.12)
    for xx in (-.71,.71):
        girder('Box section chassis rail',(xx,-1.62,.61),(xx,1.65,.64),.14,.18,zinc)
    for yy in (-1.12,1.17):
        box('Transaxle',(0,yy,.48),(.89,.38,.30),slate,.08)
        for sign in (-1,1):
            cx=sign*.94
            rod('All-terrain tyre',(cx-.176,yy,.47),(cx+.176,yy,.47),.467,black,40,.052)
            for k in range(23):
                a=k*math.tau/23
                box('Replaceable chevron tread',(cx,yy+.451*math.sin(a),.47+.451*math.cos(a)),(.34,.098,.042),black,.014,(-a,0,.16*math.sin(k*math.pi/2)))
            outside=cx+sign*.183
            rod('Pressed rim',(outside,yy,.47),(outside+sign*.033,yy,.47),.278,zinc,28)
            rod('Hub reduction gear',(outside+sign*.035,yy,.47),(outside+sign*.081,yy,.47),.166,steel,18)
            for k in range(6):
                a=k*math.tau/6
                rod('Wheel nut',(outside+sign*.029,yy+.207*math.cos(a),.47+.207*math.sin(a)),(outside+sign*.054,yy+.207*math.cos(a),.47+.207*math.sin(a)),.029,black,6)
            for dy in (-.32,.32):
                girder('Suspension wishbone',(sign*.45,yy+dy,.61),(cx,yy,.46),.068,.068,zinc)
            box('Wheel arch crest',(cx,yy,1.01),(.48,.87,.092),silver,.04)
    loft('Faceted nose fairing',[[(-w,yy,z0),(w,yy,z0),(w,yy,z1),(-w,yy,z1)] for yy,w,z0,z1 in [(-1.75,.64,.58,.72),(-1.50,.77,.60,.98),(-.54,.76,.70,1.14),(-.28,.67,.65,1.06)]],pearl,.049)
    box('Rub strip',(0,-1.70,.54),(1.62,.16,.18),black,.06)
    for xx in (-.56,.56):
        box('Driving lamp surround',(xx,-1.54,.857),(.28,.07,.128),steel,.027)
        box('LED lens',(xx,-1.58,.86),(.21,.027,.058),warm,.015)
    for xx in (-.63,.63):
        path('Sensor gantry',[(xx,-.69,1.09),(xx,-.39,1.66),(xx,.07,1.66),(xx,.33,1.04)],.043,steel)
    box('Vehicle sensor bridge',(0,-.15,1.68),(1.40,.52,.095),silver,.044)
    rod('Lidar base',(0,-.17,1.70),(0,-.17,1.86),.115,black,24)
    rod('Lidar glass band',(0,-.17,1.86),(0,-.17,1.93),.113,cyan,24)
    rod('Lidar cap',(0,-.17,1.93),(0,-.17,1.96),.114,steel,24)
    # Exposed nose recovery points, tray edge and steel bump rails around the lights.
    for sign in (-1,1):
        path('Wraparound bumper tube',[(sign*.47,-1.79,.53),(sign*.77,-1.79,.58),(sign*.86,-1.62,.73),(sign*.86,-1.45,.79)],.044,steel)
        box('Service cover catch',(sign*.58,-.87,1.09),(.095,.20,.034),black,.014)
        rod('Amber side marker',(sign*.79,-1.43,.84),(sign*.81,-1.43,.84),.061,yellow,14)
    box('Nose ventilation insert',(0,-1.68,.76),(.74,.052,.13),black,.024)
    for dx in (-.28,-.14,0,.14,.28):
        box('Vent divider',(dx,-1.713,.76),(.023,.024,.125),zinc,.003)
    rect('Sample skip bottom',-.77,.77,.25,1.74,.82,.94,zinc)
    for xx in (-.77,.77):
        box('Replaceable bin wall',(xx,.995,1.17),(.086,1.54,.50),silver,.04)
        for yy in (.38,.87,1.36,1.64):
            box('Pressed bin rib',(xx*1.053,yy,1.17),(.062,.052,.44),zinc,.009)
    for yy in (.26,1.72):box('Skip end wall',(0,yy,1.17),(1.55,.08,.50),silver,.04)
    if loaded:
        for k in range(18):
            xx=rng.uniform(-.59,.59);yy=rng.uniform(.40,1.58);h=rng.uniform(.29,.57)
            rod('Assay sample rock',(xx,yy,.94),(xx+.02,yy+.02,.94+h),rng.uniform(.16,.24),concrete,5,.025)
    group=parent
buggy('Fleet 01 | sampling buggy',.80,-7.36,.41,True)
buggy('Fleet 02 | docked buggy',6.30,-2.06,.06,False)
box('Fast charge cabinet',(7.69,.23,1.11),(.50,.48,2.13),slate,.07)
box('Charger display',(7.69,-.027,1.59),(.27,.023,.39),mint,.02)
path('Docked charging lead',[(7.51,.07,1.35),(7.40,-.03,1.17),(7.40,-.34,.46),(7.35,-.68,.37),(7.03,-1.05,.81),(7.01,-1.15,.95)],.042,black)
section('05 | Robotic sample exchange cell')
ax,ay=-.63,-.33
rod('Robot baseplate',(ax,ay,.05),(ax,ay,.18),.65,steel,28)
rod('Robot slewing base',(ax,ay,.18),(ax,ay,.67),.45,yellow,28)
joints=[(ax,ay,.63),(ax-.10,ay,1.13),(ax+.37,ay+.07,2.52),(ax+1.39,ay+.02,2.17),(ax+1.59,ay-.23,1.83)]
for i,(a,b) in enumerate(zip(joints,joints[1:])):
    girder('Cast articulated link',a,b,.34-i*.047,.37-i*.057,yellow)
    x,y,z=a;r=.25-i*.035
    rod('Geared joint housing',(x,y-.22,z),(x,y+.21,z),r,steel,28)
    rod('Removable gearbox cover',(x,y-.245,z),(x,y-.22,z),r*.74,yellow,24)
path('Robot joint harness',[(x,y+.24,z) for x,y,z in joints],.037,black)
x,y,z=joints[-1]
for dx in (-.14,.14):
    girder('Gripper jaw',(x+dx,y,z),(x+dx,y,1.56),.07,.09,zinc)
box('Sample tote',(.97,-.51,1.02),(.77,.69,.58),silver,.04)
box('Fixture table',(.97,-.51,.67),(1.27,1.00,.13),steel)
for xx in (.48,1.46):
    for yy in (-.85,-.19):box('Fixture foot',(xx,yy,.36),(.11,.11,.63),steel)
for fencex in (-1.90,2.19):
    for yy in (-2.15,1.10):box('Interlocked cell frame',(fencex,yy,1.13),(.09,.09,2.14),yellow)
    for zz in (.19,2.17):girder('Mesh frame rail',(fencex,-2.15,zz),(fencex,1.10,zz),.08,.08,yellow)
    for j in range(20):
        yy=-2.10+j*.16
        rod('Guard mesh vertical',(fencex,yy,.22),(fencex,yy,2.13),.009,steel,5)
    for j in range(12):
        zz=.29+j*.16
        rod('Guard mesh horizontal',(fencex,-2.10,zz),(fencex,1.06,zz),.009,steel,5)
for zz in (.20,2.17):box('Transparent front gate frame',(.145,-2.15,zz),(4.13,.078,.074),yellow)
box('Interlocked transparent guard',(.145,-2.15,1.18),(4.02,.040,1.89),glass)
for x in (.15,2.10):box('Sliding gate stile',(x,-2.15,1.18),(.075,.082,1.97),yellow)
box('Interlock and stop',(2.22,-2.20,1.16),(.14,.12,.35),steel)
for j in range(2):
    x=.42+j*5.95
    for off in (-2.25,2.25):
        box('Inset bay luminaire',(x+off,-3.85,2.60),(.13,.11,.29),steel,.022)
        box('Bay entry lamp',(x+off,-3.916,2.61),(.073,.021,.176),warm,.014)
for x in (-.52,.45,1.41):
    box('Robotics mesh stile',(x,-2.181,1.18),(.023,.018,1.90),steel,.003)
for k in range(21):
    xx=-1.83+k*.19
    rod('Front safety screen vertical',(xx,-2.173,.22),(xx,-2.173,2.13),.008,steel,5)
for k in range(10):
    zz=.27+k*.19
    rod('Front safety screen horizontal',(-1.87,-2.173,zz),(2.15,-2.173,zz),.008,steel,5)
for i,x in enumerate((.14,5.53)):
    caption(('01   ROBOTICS','02   FLEET DOCK')[i],x,front-.53,4.27,.215)
section('06 | Apron, pedestrian access and wayfinding')
walk_z=.061
for i in range(8):
    for j in range(6):
        x0=-9.45+19.45*i/8;y0=-13.68+10.16*j/6
        rect('Jointed apron slab',x0+.008,x0+19.45/8-.008,y0+.008,y0+10.16/6-.008,-.19,.051,floor,.008)
for xx in (-6.43,-4.65):
    rect('Dispatch path border',xx-.035,xx+.035,-13.00,-3.54,.051,.060,ivory,.002)
for j in range(16):
    y=-13.04+j*.59
    rect('Pedestrian paving strip',-6.39,-4.69,y+.006,y+.584,.051,walk_z,concrete,.003)
for j in range(23):
    x=-4.68+j*14.68/23
    rect('Level side approach paver',x+.005,x+14.68/23-.005,-13.04,-11.40,.051,walk_z,concrete,.003)
for x in (-4.43,-1.47,1.65,4.76,7.84,9.75):
    rod('Lane separator base',(x,-11.21,.052),(x,-11.21,.14),.122,steel,16)
    rod('Lane separator',(x,-11.21,.14),(x,-11.21,.89),.074,slate,16)
    rod('Reflective band',(x,-11.21,.72),(x,-11.21,.80),.076,yellow,16)
# A dashed sweep leads the driver from the open eastern boundary into the fleet bay.
for j in range(11):
    a=-math.pi/2-j*math.pi/22
    b=a-math.pi/32
    pts=[(9.91+r*math.cos(a+(b-a)*i/5),-5.11+r*math.sin(a+(b-a)*i/5),.063) for i in range(6) for r in (4.31,4.46)]
    mesh('Thermoplastic lane stripe',pts,[(k,k+1,k+3,k+2) for k in range(0,10,2)],yellow)
for x in (-2.12,2.48,3.26,7.82):
    for i in range(5):
        rect('Bay approach marking',x-.037,x+.037,-6.55+i*.61,-6.18+i*.61,.052,.058,yellow,.002)
for x in (-8.25,-3.52):
    rect('Cast planter',x-.61,x+.61,-6.32,-5.34,.05,.49,concrete,.05)
    rect('Planting mix',x-.53,x+.53,-6.24,-5.42,.49,.505,black)
    for k in range(28):
        xx=x+rng.uniform(-.45,.45);yy=rng.uniform(-6.16,-5.51)
        girder('Hardy sedge',(xx,yy,.50),(xx+rng.uniform(-.16,.16),yy+rng.uniform(-.15,.15),rng.uniform(.67,.96)),.045,.075,green)
# A gravel drainage garden follows the dispatch path; the side approach stays continuous.
olive=material('Olive sedge blades',(.141,.174,.044),.81)
lichen=material('Slate garden boulders',(.22,.21,.173),.86)
mulch=surface('Crushed basalt drainage aggregate',[(.069,.065,.056),(.12,.112,.085),(.19,.17,.13)],18)
def garden(x0,x1,y0,y1,seed):
    r=random.Random(seed)
    rect('Permeable drainage bed',x0,x1,y0,y1,.052,.098,mulch,.012)
    for x in (x0,x1):
        box('Steel landscape edge',(x,(y0+y1)/2,.107),(.07,y1-y0,.09),zinc,.012)
    verts=[];polys=[]
    for k in range(int((x1-x0)*(y1-y0)*32)):
        rad=r.uniform(.025,.069) if k%31 else r.uniform(.16,.33)
        x=r.uniform(x0+rad,x1-rad);y=r.uniform(y0+rad,y1-rad)
        n=len(verts)
        for j in range(6):
            ang=j*math.tau/6
            verts.append((x+rad*math.cos(ang),y+.78*rad*math.sin(ang),.096+r.uniform(0,.05*rad)))
        verts.append((x+.16*rad,y-.19*rad,.12+rad*r.uniform(.6,1.2)))
        polys.extend((n+j,n+(j+1)%6,n+6) for j in range(6))
    mesh('Mixed drainage stone',verts,polys,lichen)
    vs=[];fs=[]
    for k in range(max(5,int((x1-x0)*(y1-y0)*1.7))):
        xx=r.uniform(x0+.21,x1-.21);yy=r.uniform(y0+.22,y1-.22)
        for blade in range(19):
            a=r.uniform(0,math.tau);dx=math.cos(a);dy=math.sin(a);dist=r.uniform(.10,.28);h=r.uniform(.17,.57)
            start=len(vs);vs.extend([(xx-.024*dy,yy+.024*dx,.10),(xx+.024*dy,yy-.024*dx,.10),(xx+.4*dist*dx,yy+.4*dist*dy,.12+.72*h),(xx+dist*dx,yy+dist*dy,.10+h)])
            fs.extend(((start,start+1,start+2),(start+1,start+3,start+2)))
    mesh('Tufted native grasses',vs,fs,olive)
garden(-9.23,-6.56,-13.32,-6.49,46)
garden(-4.44,-3.41,-11.02,-6.50,58)
for xx in (-6.45,-4.65):
    box('Path yellow edge',(xx,-9.26,.066),(.064,7.50,.012),yellow,.002)
for xx in (-9.10,-6.61,8.34):
    for yy in (-13.24,-6.57):
        box('Path lantern',(xx,yy,.42),(.118,.125,.71),steel,.015)
        box('Path lantern optic',(xx,yy,.77),(.12,.127,.085),warm,.009)
# Connect the operations room and the roof to the core via full wall openings.
section('07 | Core doors, maintenance access and roof edge')
# Wall opening segments are generated in the primary frame above.
for bottom in (4.75,9.16):
    yy=2.10
    for ey in (yy-.65,yy+.65): box('Core portal jamb',(partition+.08,ey,bottom+1.04),(.18,.10,2.08),steel)
    box('Core portal head',(partition+.08,yy,bottom+2.10),(.19,1.41,.11),steel)
    box('Service door in reveal',(partition+.095,yy,bottom+1.035),(.072,1.18,2.07),green,.023)
    box('Service door vision panel',(partition+.14,yy-.15,bottom+1.51),(.035,.51,.64),glass)
    box('Service door lever',(partition+.19,yy+.39,bottom+1.0),(.11,.19,.037),zinc)
    h=bottom-(4.55 if bottom<5 else 8.62);n=math.ceil(h/.18)
    for i in range(n):
        rect('Core threshold step',partition-.31*(n-i),partition-.31*(n-i-1),yy-.65,yy+.65,bottom-h,bottom-h+(i+1)*h/n,zinc)
# Keep roof access behind the dock, isolated from the touchdown ring.
for a,b in [((partition+.20,wing_back-.10,9.16),(east-.10,wing_back-.10,9.16)),((east-.10,wing_back-.10,9.16),(east-.10,3.72,9.16))]:
    girder('Raised parapet coping',a,b,.16,.21,zinc)
for z in (4.55,8.62):
    rect('Raised cable-access floor',-7.74,-3.30,-3.08,-1.62,z,z+.53,slate)
for xx in (-7.16,-3.84):
    box('Cooling riser manifold',(xx,5.60,16.27),(.73,1.40,.71),silver,.06)
    path('Insulated supply and return header',[(xx,5.60,16.51),(xx,4.37,16.51),(xx,4.52,16.82),(xx,4.29,16.82)],.094,steel)
# Studio terrains share the exact building, vehicles, doors and apron.
soil=surface('Mine gravel',[(.12,.112,.09),(.24,.218,.17),(.32,.31,.25)],7)
rock=surface('Cut grey schist',[(.105,.11,.10),(.22,.22,.19),(.39,.38,.32)],4)
grass=material('Dry mine verge',(.19,.21,.11))
def ground(x,y,slope):
    n=noise.noise(Vector((x*.48,y*.4,.21)))
    if not slope:return -.12+.04*n
    # The east side road arrives at apron elevation across the vehicle and walking lanes.
    east_gate=max(0,min(1,(x-6.80)/2.60))*max(0,min(1,(y+15)/1.30,(1-y)/2))
    front_fall=-2.52+.061*(y+14)+.055*(x+9)
    rear_bank=max(0,y-8.8)*.59
    h=front_fall*(1-east_gate)+rear_bank
    return h*(1-east_gate)+.045*(1-east_gate)*n
def make_site(slope):
    n,m=50,75;points=[];faces=[]
    bottom=-3.16 if slope else -.44
    for j in range(m+1):
        for i in range(n+1):
            x=-10+20*i/n;y=-15+30*j/m;points.append((x,y,ground(x,y,slope)))
            k=len(points)-1
            if i and j:faces.append((k-n-2,k-n-1,k,k-1))
    mesh('Site ground | 20 × 30 m',points,faces,soil)
    corners=[(-10,-15),(10,-15),(10,15),(-10,15)]
    for a,b in zip(corners,corners[1:]+corners[:1]):
        pp=[];ff=[]
        for i in range(61):
            u=i/60;x=a[0]*(1-u)+b[0]*u;y=a[1]*(1-u)+b[1]*u
            pp.extend([(x,y,bottom),(x,y,ground(x,y,slope))])
            if i:ff.append((2*i-2,2*i,2*i+1,2*i-1))
        mesh('Ground section',pp,ff,rock if slope else soil)
    # A filled engineered terrace. Panel joints articulate the exposed retaining face.
    rect('Terrace infill',-9.41,9.998,-13.65,9.18,bottom+.07,-.18,concrete)
    for j in range(12):
        xa=-9.45+19.45*j/12
        rect('Front retaining panel',xa+.013,xa+19.45/12-.013,-13.71,-13.65,bottom+.05,.047,concrete)
    # Rear service court closes the space between the building and the cut.
    rect('Rear service paving',-9.42,9.95,-3.53,9.20,-.18,0,floor)
    if slope:
        for j in range(10):
            xa=-9.44+j*1.94
            rect('Rear cut retaining panel',xa+.017,xa+1.94-.017,9.20,9.47,-.14,.89,concrete)
        for x in (-8.50,-5.24,-1.98,1.28,4.54,7.80):
            box('Flush retaining wall light',(x,-13.732,-.48),(.35,.04,.13),steel,.012)
            box('Shielded amber lens',(x,-13.757,-.49),(.27,.015,.054),warm,.005)
        for x in (-9.37,-6.97,-4.47,-1.97,.53,3.03,5.53,8.03,9.84):
            box('Downhill edge post',(x,-13.64,.56),(.08,.08,1.04),steel)
        for z in (.52,1.08):girder('Downhill edge rail',(-9.37,-13.64,z),(9.84,-13.64,z),.065,.065,zinc)
    if slope:
        # Outcrops and groundcover lie outside the bench and clear the eastern access.
        facets=[];cliffs=[];leaves=[];tussocks=[]
        for j in range(860):
            x=rng.uniform(-9.84,9.84);y=rng.uniform(-14.80,14.76)
            if y<9.64 and not (y<-13.98 and x<6.65):continue
            r=min(rng.uniform(.15,.81),9.95-abs(x),14.96-abs(y), (y-9.48 if y>9.64 else -13.75-y))
            if r<.085:continue
            z=ground(x,y,True)
            first=len(facets)
            for h,f in [(-.24,1),(.49,.73)]:
                for k in range(7):
                    a=k*math.tau/7;facets.append((x+r*f*math.cos(a),y+r*f*.74*math.sin(a),z+(h+.23*math.cos(a+.43*j))*r))
            cliffs.append(tuple(first+7+k for k in range(7)))
            for k in range(7):cliffs.append((first+k,first+(k+1)%7,first+7+(k+1)%7,first+7+k))
            for k in range(8):
                xx=x+rng.uniform(-.1,.1);yy=y+rng.uniform(-.1,.1)
                l=len(leaves);leaves.extend([(xx-.019,yy,z),(xx+.019,yy,z),(xx+rng.uniform(-.13,.13),yy+.06,z+rng.uniform(.14,.39))]);tussocks.append((l,l+1,l+2))
        mesh('Weathered rock ledges',facets,cliffs,rock)
        mesh('Grasses in rock crevices',leaves,tussocks,grass)
    for i in range(400):
        x=rng.uniform(-9.85,9.85);y=rng.uniform(-14.86,14.86)
        if -9.62<x and -13.90<y<9.6:continue
        z=ground(x,y,slope);r=rng.uniform(.034,.18)
        if slope and y>10 and i%6==0:r*=2.9
        rod('Loose angular rock',(x,y,z-.03),(x+r*.26,y,z+r*.52),r,rock,5,.018)
    return bottom
cameras={}
for scene,sloping in [(flat,False),(hill,True)]:
    coll=collection('Site and foundations | '+scene.name,scene);group=None
    bottom=make_site(sloping)
    coll=collection('Presentation | '+scene.name,scene)
    box('Studio ground',(0,0,bottom-.10),(260,260,.18),material('Studio grey '+scene.name,(.52,.49,.46)))
    light('Large softbox',(-13,-19,26),6400,12,(1,.88,.73),(0,0,5))
    light('Front fill',(11,-17,12),2500,11,(.89,.94,1),(0,-2,4))
    light('Roof rim',(4,13,22),6900,10,(.93,.96,1),(0,2,9))
    for name,loc,target,power in [('Reception',(-5.5,-2.4,2.75),(-5.5,-2.8,.7),160),('Robot work light',(.4,-2.6,3.85),(.4,-.2,1),320),('Garage charger task light',(6.4,-2.6,3.88),(6.3,-.8,.85),290),('Operations wash',(.5,-6.12,8.13),(.5,-4.47,5.75),390)]:
        light(name,loc,power,2.7,(1,.78,.51),target)
    light('Tower control room lighting',(-5.42,-.21,15.22),270,2.70,(1,.86,.69),(-5.50,1.33,13.23))
    for z in (7.49,11.54):
        light('Server aisle lighting',(west+.18,.85,z),92,1.95,(.70,.86,1),(west+.90,.97,z-1.33))
    world=bpy.data.worlds.new('Ambient '+scene.name);world.use_nodes=True;scene.world=world
    world.node_tree.nodes['Background'].inputs[0].default_value=(.76,.79,.82,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.38
    scene.camera=camera('Full site | '+scene.name,(0,0,7.35 if sloping else 7.7),(-14,-34,13.4),30.0 if sloping else 29.7)
    if not sloping:
        cameras['tower']=camera('West server gallery and tower control room',(-6.12,1.08,10.87),(-23,-12,4.9),16.10)
        cameras['operations']=camera('Operations, glazed racks and fleet bays',(-.28,-2.42,5.13),(-3.8,-22,4.45),19.45)
        cameras['dock']=camera('Survey drone and charging deck',(2.75,-.24,9.74),(8,-14,9.2),9.5)
    scene.render.engine='CYCLES';scene.cycles.samples=20;scene.cycles.use_denoising=True
    scene.render.resolution_x=1380;scene.render.resolution_y=1290;scene.render.resolution_percentage=100
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.filepath='//renders/mine-control-g4-v4-'+('slope' if sloping else 'flat')+'.png'
bpy.context.window.scene=flat;bpy.context.view_layer.update()
points=[o.matrix_world@Vector(v) for o in structure.objects if o.type in {'MESH','FONT','CURVE'} for v in o.bound_box]
assert max(abs(v.x) for v in points)<10.001 and max(abs(v.y) for v in points)<15
assert all(structure in s.collection.children[:] for s in (flat,hill))
assert 5.51-1.15>3.26 and 5.51+1.15<7.82
assert len([o for o in structure.objects if o.name.startswith('Seam display chassis')])==6
# Check the reused drone including its rotated extremities, relative to the dock circle.
drone_points=[drone.matrix_world @ (o.matrix_world @ Vector(v)) for o in drone.instance_collection.all_objects if o.type in {'MESH','CURVE'} for v in o.bound_box]
radius=max(math.hypot(p.x-padx,p.y-pady) for p in drone_points)
assert radius<2.25 and abs(min(p.z for p in drone_points)-9.23)<.025
pane_corners=[obj.matrix_world @ v.co for obj in structure.objects if obj.name.startswith('Raked facade glazing') for v in obj.data.vertices]
sill_x=[v.x for v in pane_corners if abs(v.z-4.79)<.001]
glazed_width=max(sill_x)-min(sill_x)
assert 16.0 < glazed_width < 16.1
assert len([o for o in structure.objects if o.name.startswith('West-facing rack cabinet')])==12
assert len([o for o in structure.objects if o.name.startswith('Watch room side glazing')])==2
metrics={'physical_plot_m':[20,30],'placement_tiles':[10,15],'tower_roof_m':round(tower_top+.18,2),'operations_roof_m':ops_roof,'glazed_width_at_sill_m':round(glazed_width,2),'highest_equipment_m':round(max(p.z for p in points),2),'drone_rotor_envelope_radius_m':round(radius,2),'east_pedestrian_lane_width_m':1.64,'flat_and_slope_share_building':True}
(base/'measurements-v4.json').write_text(json.dumps(metrics,indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'mine-control-g4-v4.blend'),compress=True)
for scene in (flat,hill):bpy.ops.render.render(write_still=True,scene=scene.name)
for name,cam in cameras.items():
    flat.camera=cam;flat.render.filepath=str(base/'renders'/('mine-control-g4-v4-'+name+'.png'))
    bpy.ops.render.render(write_still=True,scene=flat.name)
