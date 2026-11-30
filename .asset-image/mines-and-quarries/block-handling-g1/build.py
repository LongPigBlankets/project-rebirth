"""Build the timber quarry derrick, pose its lift and render the review cameras."""
import ast
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent
mine = base.parent
repo = mine.parents[1]
rng = random.Random(152)
V = Vector
rad = math.radians
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "01 | Stone in slings"
scene.unit_settings.system = "METRIC"
scene.frame_start, scene.frame_end = 1, 101

def reuse(path, names):
    defs = [n for n in ast.parse(path.read_text()).body
            if isinstance(n, ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs, type_ignores=[]), str(path), "exec"), globals())

reuse(repo / ".asset-image/pickups/build_pickup.py", "empty setup finish mesh box rod line loft slab")
reuse(mine / "mine-control-g1/build.py", "material textured collection")
reuse(mine / "mine-control-g2/build.py", "surface camera light")
steel = surface("Forged iron with weathered edges", [(.045,.041,.036),(.104,.106,.097),(.20,.124,.072)], 6,.64,.55)
bright = surface("Polished pins and rope grooves", [(.13,.118,.087),(.28,.274,.225),(.42,.38,.28)], 8,.72,.43)
oxide = surface("Brown oxide on forgings", [(.091,.041,.023),(.21,.11,.060),(.30,.201,.11)], 5,.47)
wood = textured("Hewn weathered oak",[(.19,(.034,.024,.016)),(.36,(.078,.043,.022)),(.49,(.161,.094,.045)),(.58,(.089,.063,.035)),(.72,(.28,.194,.104))],(8,8,.40),3,dist=.024,distort=.80)
checks = material("Dark end checks in the timber",(.052,.033,.019))
rock = textured("Broken pale limestone",[(.19,(.25,.212,.161)),(.35,(.42,.363,.28)),(.49,(.62,.553,.429)),(.56,(.50,.446,.355)),(.69,(.78,.725,.596))],(1.7,1.9,1.3),4,dist=.048,distort=.62)
wire = surface("Greased hoist cable",[(.065,.05,.028),(.19,.151,.086),(.28,.24,.15)],8,.45)
web = textured("Woven flax lifting bands",[(.2,(.12,.066,.029)),(.43,(.235,.15,.077)),(.68,(.39,.268,.146))],(12,15,1.4),8,dist=.008)
stitch = material("Worn webbing selvedge",(.34,.259,.153))
concrete = surface("Hand cast quarry concrete",[(.19,.172,.139),(.35,.326,.266),(.45,.43,.363)],8)
mortar = material("Lime mortar",(.238,.213,.173))
brick = [surface("Reclaimed brick "+str(i),[(.16*k,.077*k,.041*k),(.34*k,.163*k,.088*k)],8) for i,k in enumerate((.82,.94,1.06,1.17))]
soil = surface("Compacted quarry fines",[(.17,.15,.121),(.33,.302,.25),(.43,.401,.337)],10)
reuse(mine / "mine-control-g2/build.py","girder")
group = None
asset = collection("Block Handling G1 | complete derrick and cradle", scene)
asset.asset_mark()
asset.asset_data.description = "Hand-wound quarry derrick with guyed mast, slewing jib and twin basket slings."
def section(name):
    global coll
    coll = collection(name)
    asset.children.link(coll)

def pin(name, p, direction, r=.026):
    p, n = V(p), V(direction).normalized()
    rod(name+" washer",p,p+n*.009,r*1.36,steel,20,.001)
    rod(name+" head",p+n*.009,p+n*.028,r,bright,6,.002)

def arc_xz(x,y,z,r,a0,a1,count=27):
    return [(x+r*math.cos(a),y,z+r*math.sin(a)) for a in
            [rad(a0+(a1-a0)*i/(count-1)) for i in range(count)]]

def sheave(name,x,y,z,r):
    for dy,rr,width,mat in [(0,r-.006,.048,bright),(-.035,r+.034,.021,steel),(.035,r+.034,.021,steel)]:
        rod(name,(x,y+dy-width/2,z),(x,y+dy+width/2,z),rr,mat,48,.003)
    rod(name+" axle",(x,y-.148,z),(x,y+.148,z),.047,bright,20,.003)
    for s in (-1,1): pin("Axle nut",(x,y+s*.148,z),(0,s,0),.043)

def footing(name,x,y,w,d,height):
    box(name+" sole",(x,y,.035),(w+.13,d+.13,.09),concrete,.022)
    box(name+" core",(x,y,height/2),(w-.04,d-.04,height-.02),mortar,.008)
    for course in range(3):
        z = .075+(height-.12)/3*(course+.5)
        for side in (-1,1):
            for axis in (0,1):
                length = w if axis==0 else d-.16
                count = max(2,round(length/.26))
                for i in range(count):
                    along = (i+.5)*length/count-length/2
                    pos=(x+along,y+side*(d/2-.034),z) if axis==0 else (x+side*(w/2-.035),y+along,z)
                    dims=(length/count-.012,.068,(height-.12)/3-.012)
                    box("Exposed brick",pos,dims if axis==0 else (dims[1],dims[0],dims[2]),rng.choice(brick),.007)
    box(name+" cap",(x,y,height-.022),(w+.035,d+.035,.063),concrete,.014)

section("01 | Masonry seats, fixed mast and backstays")
box("Winch and operator plinth",(-.40,-.58,.104),(2.58,2.32,.205),concrete,.035)
footing("Mast pier",0,0,.95,.94,.54)
for x in (-.20,.20):
    for y in (-.20,.20):
        box("Built-up mast stave",(x,y,2.93),(.236,.236,4.88),wood,.018)
        box("Chamfered mast shoe",(x,y,.61),(.255,.255,.12),oxide,.012)
        # Sparse, tapered checks lie on the front face of each hewn stave.
        for h in (.93,2.01,3.34,4.60):
            dx=rng.uniform(-.065,.060);length=rng.uniform(.18,.47)
            pts=[(x+dx-.004,y-.119,h),(x+dx+.004,y-.119,h+.06),(x+dx+.010,y-.119,h+length),(x+dx+.001,y-.119,h+.07)]
            mesh("Weather check in oak",pts,[(0,1,2,3)],checks)
# Open centre carries the hoist rope on the slew axis.
def mast_band(z,height):
    for side in (-1,1):
        box("Mast binding face",(0,side*.33,z),(.677,.034,height),steel,.006)
        box("Mast binding return",(side*.33,0,z),(.034,.63,height),steel,.006)
        for x in (-.20,.20):pin("Binding bolt",(x,side*.348,z),(0,side,0))
for z in (.64,1.72,2.54,3.03,4.37,5.17):
    mast_band(z,.135)
for y in (-.57,1.05):
    footing("Raking shore bearing",-1.30,y,.60,.62,.43)
    a=(-1.30,y,.45); b=(-.235,.20 if y>0 else -.20,3.15)
    girder("Fixed raking oak shore",a,b,.225,.215,wood)
    girder("Toe tie to mast",a,(-.20,.18 if y>0 else -.18,.67),.138,.14,wood)
for x,y in [(-3.30,.16),(-2.82,2.04),(-2.90,-1.64)]:
    footing("Guy anchorage",x,y,.61,.61,.39)
    p=V((x,y,.46)); q=V((-.28,.22 if y>0 else -.22,4.95))
    n=(q-p).normalized()
    box("Guy anchor shoe",(x,y,.407),(.27,.22,.055),steel,.006)
    rod("Anchor shank",p-n*.05,p+n*.23,.049,steel,16)
    rod("Galvanised backstay",p+n*.19,q,.018,bright,12)
    girder("Upper guy strap",q+V((.085,0,.13)),q-V((.05,0,.065)),.086,.075,steel)
    pin("Upper guy pin",q,(0,1 if y>0 else -1,0),.031)
    for dist in (.33,.62):
        rod("Turnbuckle neck",p+n*dist,p+n*(dist+.11),.033,oxide,12)
    side=n.cross(V((0,1,0))).normalized()
    for sign in (-1,1):
        line("Open turnbuckle jaw",[p+n*.37,p+n*.44+sign*side*.046,p+n*.62+sign*side*.046,p+n*.69],.017,steel)
    for s in (-1,1): pin("Base anchor",(x+s*.095,y,.438),(0,0,1),.017)

section("02 | Fixed hand winch and mast lead-in")
wy=-1.02; wz=.94; drumr=.195
def shaft_x(name,x,y,z,r,length,mat):
    return rod(name,(x-length/2,y,z),(x+length/2,y,z),r,mat,48,.003)
for x in (-.31,.31):
    box("Winch bed foot",(x,wy,.26),(.16,.88,.095),steel)
    for s in (-1,1):
        girder("Winch A-frame leg",(x,wy+s*.36,.30),(x,wy+s*.034,wz+.032),.087,.095,steel)
        pin("Winch holding down bolt",(x,wy+s*.355,.31),(0,0,1),.025)
    box("Drum pillow block",(x,wy,wz),(.12,.20,.126),oxide,.026)
shaft_x("Winch drum",0,wy,wz,drumr-.015,.48,steel)
shaft_x("Drum axle",0,wy,wz,.073,.91,bright)
for x in (-.233,.233):shaft_x("Drum flange",x,wy,wz,drumr+.055,.033,steel)
turns=11
coil=[]
for i in range(turns*48+1):
    a=i*math.tau/48
    coil.append((-.21+.21*i/(turns*48),wy+drumr*math.sin(a),wz+drumr*math.cos(a)))
line("Wound hoist cable",coil,.013,wire)
# Drum at top tangent, then under the fixed return sheave to the vertical axis.
lead_r=.145; lead_z=wz+drumr+lead_r
line("Drum to mast through fixed lead sheave",[(0,wy,wz+drumr)]+[(0,-lead_r+lead_r*math.sin(math.pi*i/48),lead_z-lead_r*math.cos(math.pi*i/48)) for i in range(25)]+[(0,0,4.99)],.013,wire)
shaft_x("Lower lead sheave",0,-lead_r,lead_z,lead_r-.009,.062,steel)
for x in (-.06,.06):
    shaft_x("Lower lead flange",x,-lead_r,lead_z,lead_r+.020,.015,bright)
    girder("Sheave cheek mounting",(x,-.22,1.07),(x,-lead_r,lead_z),.065,.05,steel)
def geared_wheel(x,y,z,r,teeth):
    outline=[]
    for i in range(teeth*4):
        a=i*math.tau/(teeth*4)
        rr=r+(.024 if i%4 in (1,2) else 0)
        outline.append((x-.030,y+rr*math.cos(a),z+rr*math.sin(a)))
    slab("Cut iron winch gear",outline,(.060,0,0),steel)
geared_wheel(.387,wy,wz,.287,30)
drive_y=wy-.234; drive_z=wz+.365
geared_wheel(.387,drive_y,drive_z,.126,14)
for x in (-.31,.31):
    girder("Pinion bearing standard",(x,wy,.86),(x,drive_y,drive_z),.082,.112,steel)
shaft_x("Handwheel pinion shaft",0,drive_y,drive_z,.043,.99,bright)
for s in (-1,1):
    shaft_x("Bearing bush",s*.315,drive_y,drive_z,.077,.11,oxide)
    pin("Pedestal cap bolt",(s*.318,drive_y-.057,drive_z+.052),(0,0,1),.016)
wheelx=-.477
rim=[(wheelx,drive_y+.275*math.sin(i*math.tau/64),drive_z+.275*math.cos(i*math.tau/64)) for i in range(64)]
line("Cast crank wheel rim",rim,.029,steel,True)
for j in range(5):
    a=j*math.tau/5
    rod("Crank wheel spoke",(wheelx,drive_y,drive_z),(wheelx,drive_y+.27*math.sin(a),drive_z+.27*math.cos(a)),.019,steel)
grip=(wheelx-.13,drive_y,drive_z+.275)
shaft_x("Wooden rotating hand grip",*grip,.031,.22,wood)
girder("Brake lever",(.42,wy+.15,wz+.09),(.42,wy+.41,wz+.61),.038,.052,steel)

section("03 | Slewing jib, head blocks and running hoist")
group=empty("Slew bearing | about vertical hoist line")
slew=group
# The slewing collars wrap the fixed mast with room for its corners.
def collar(z):
    n=64; vs=[]; fs=[]
    for i in range(n):
        a=math.tau*i/n
        for r,h in [(.49,-.081),(.54,-.081),(.54,.081),(.49,.081)]:
            vs.append((r*math.cos(a),r*math.sin(a),z+h))
    for i in range(n):
        for k in range(4): fs.append((4*i+k,4*((i+1)%n)+k,4*((i+1)%n)+(k+1)%4,4*i+(k+1)%4))
    mesh("Split slewing collar",vs,fs,steel,.004)
    for j in range(12):
        a=j*math.tau/12
        pin("Collar fastener",(.515*math.cos(a),.515*math.sin(a),z+.084),(0,0,1),.014)
for z in (.82,2.58,5.18):
    collar(z)
    # Fixed bearing pads transfer lateral loads from collar to the mast.
    group=None
    for x in (-1,1):
        for y in (-1,1):
            box("Corner bearing slipper",(x*.318,y*.318,z),(.060,.060,.139),bright,.008)
    for z_offset in (-.114,.114):
        # Four fixed jaws capture the revolving ring vertically.
        for s in (-1,1):
            box("Collar retaining jaw",(s*.399,0,z+z_offset),(.167,.16,.046),oxide,.006)
            box("Collar retaining lip",(s*.48,0,z+z_offset),(.114,.16,.040),steel,.006)
    group=slew
tipx=3.94; topz=5.48; head_r=.185
heel=V((.51,0,2.59)); tip=V((tipx,0,topz-.20)); jib=(tip-heel).normalized()
girder("Hewn oak jib",heel,tip,.298,.337,wood)
def cheek_plate(name,outline,y,thickness):
    return slab(name,[(x,y,z) for x,z in outline],(0,thickness,0),steel,.008)
for s in (-1,1):
    # Plates pivot with the jib at heel and crown.
    box("Heel clevis plate",(.51,s*.177,2.59),(.37,.045,.31),steel,.018)
    pin("Boom heel pin",(.54,s*.205,2.59),(0,s,0),.073)
    cheek_plate("Jib scarf reinforcement",[(.56,2.47),(1.18,2.97),(1.24,3.15),(.55,2.72)],s*.175,s*.025)
    for x,z in [(.68,2.68),(.94,2.89),(1.12,3.03)]:
        pin("Scarf through bolt",(x,s*.203,z),(0,s,0),.030)
    girder("Jib head side plate",(tipx-.22,s*.108,topz-.37),(tipx,s*.108,topz+.022),.135,.048,steel)
    for f in (.22,.54,.81):
        at=heel.lerp(tip,f)
        if s==1:
            band=box("Forged jib binding",at,(.325,.363,.115),steel,.009)
            band.rotation_euler=jib.to_track_quat('Z','Y').to_euler()
        pin("Jib binding stud",(at.x,s*.181,at.z),(0,s,0),.024)
    girder("Crown lug",(.37,s*.18,5.18),(.41,s*.18,5.41),.106,.08,steel)
    rod("Twin boom stay",(.41,s*.18,5.40),(tipx-.12,s*.14,topz-.15),.022,wire,16)
    for x,z in [(.41,5.40),(tipx-.12,topz-.15)]:
        pin("Stay clevis",(x,s*.165,z),(0,s,0),.033)
# A greased, curved bearing on the pier supports the foot of the jib strut
# throughout the working arc. The shoe and clevis turn with the lower collar.
def bearing_sector(name,inner,outer,low,high,start,end,mat):
    steps=math.ceil((end-start)/3)
    rings=[]
    for i in range(steps+1):
        a=rad(start+(end-start)*i/steps)
        rings.append([(r*math.cos(a),r*math.sin(a),z)
                      for r,z in ((inner,low),(inner,high),(outer,high),(outer,low))])
    return loft(name,rings,mat,.003)

group=None
bearing_sector("Pier extension | concrete foundation",.42,.91,.01,.12,-57,69,concrete)
for course in range(3):
    breaks=[-55]+list(range(-46+(course%2)*8,64,16))+[67]
    for i,(a,b) in enumerate(zip(breaks,breaks[1:])):
        bearing_sector("Curved brick plinth",.43,.875,.121+course*.116,.231+course*.116,
                       a+.25,b-.25,brick[(i+course)%len(brick)])
bearing_sector("Cast bearing sill",.43,.90,.46,.55,-56,68,concrete)
bearing_sector("Fixed iron thrust track",.59,.865,.55,.61,-54,66,steel)
for a in (-50,-22,6,34,62):
    pin("Track hold-down",(.84*math.cos(rad(a)),.84*math.sin(rad(a)),.61),(0,0,1),.014)

group=slew
shoe=bearing_sector("Travelling bronze slipper",.62,.802,.61,.66,-12,12,bright)
box("Strut heel sole plate",(.703,0,.68),(.22,.31,.04),steel,.006)
box("Radial yoke to lower collar",(.61,0,.80),(.22,.19,.094),steel,.007)
toe=V((.728,0,.82))
saddle=heel.lerp(tip,.69)
underside=V((jib.z,0,-jib.x))
# Jib local Y is its depth in the vertical plane. Seat a steel plate flush
# against that face and cut the oak head parallel to the steel.
seat_top=saddle+underside*(.337/2)
plate_thickness=.041
seat_bottom=seat_top+underside*plate_thickness
side_axis=V((0,1,0))
def saddle_face(center):
    return [center+jib*(u*.48)+side_axis*(v*.187) for u,v in ((-1,-1),(-1,1),(1,1),(1,-1))]
slab("Underslung load-spreading plate",saddle_face(seat_top),underside*plate_thickness,steel,.006)
direction=(seat_bottom-toe).normalized()
cross=V((direction.z,0,-direction.x))
beam_length=(seat_bottom-toe).length
# Keep the grain aligned with the post and scribe its head to the inclined seat.
corners=[(-.135,-.121),(.135,-.121),(.135,.121),(-.135,.121)]
lower=[(u,v,0) for u,v in corners]
upper=[(u,v,beam_length-u*cross.dot(underside)/direction.dot(underside)) for u,v in corners]
brace=loft("Full-length oak compression strut",[lower,upper],wood,.009)
brace.location=toe
brace.rotation_euler.y=math.atan2(direction.x,direction.z)
for s in (-1,1):
    points=[(.57,.70),(.82,.70),(.92,.95),(.83,1.015),(.67,.88)]
    cheek_plate("Foot clevis",points,s*.124,s*.027)
    pin("Strut foot cross-pin",(.752,s*.153,.862),(0,s,0),.043)
    outline=[seat_top+jib*u-underside*v for u,v in ((-.44,0),(.44,0),(.40,.203),(-.40,.203))]
    cheek_plate("Jib saddle cheek",[(p.x,p.z) for p in outline],s*.151,s*.030)
    for u in (-.31,.31):
        p=seat_top+jib*u-underside*.11
        pin("Saddle through bolt",(p.x,s*.182,p.z),(0,s,0),.030)
    strap=[seat_bottom+jib*u for u in (-.21,.21)]
    strap.extend([seat_bottom-direction*.37+cross*.082,seat_bottom-direction*.37-cross*.082])
    cheek_plate("Strut head strap",[(p.x,p.z) for p in strap],s*.122,s*.023)
    head_pin=seat_bottom-direction*.27
    pin("Strut head cross-pin",(head_pin.x,s*.145,head_pin.z),(0,s,0),.032)
crown_r=.165; crown_x=crown_r; crown_z=topz+head_r-crown_r
for side in (-1,1):
    girder("Crown swivel saddle",(.37,side*.107,5.18),(crown_x,side*.107,crown_z),.11,.051,steel)
sheave("Crown guide",crown_x,0,crown_z,crown_r)
sheave("Jib head sheave",tipx,0,topz,head_r)
line("Running rope over crown and jib",[(0,0,4.99)]+arc_xz(crown_x,0,crown_z,crown_r,180,90)+arc_xz(tipx,0,topz,head_r,90,0),.013,wire)
trav_r=.108
loadx=tipx+head_r-trav_r
fall_x=(loadx+trav_r,loadx-trav_r)
dead_z=topz-.29
rod("Dead end becket",(fall_x[1],0,dead_z-.012),(fall_x[1],0,dead_z+.12),.035,bright)
girder("Becket tang",(fall_x[1],0,dead_z+.10),(tipx-.07,0,topz-.20),.078,.075,steel)

# Each fall extends from its own fixed upper tangent to the moving lower block.
falls=[]
for x,high in zip(fall_x,(topz,dead_z)):
    falls.append(rod("Adjustable rope fall",(x,0,high),(x,0,high-1),.013,wire,12,0))
hanger=empty("Hook block, basket slings and limestone")
hanger.parent=slew
hanger.location.x=loadx
group=hanger
sheave("Travelling pulley",0,0,0,trav_r)
line("Running rope under travelling block",arc_xz(0,0,0,trav_r,0,-180),.013,wire)
for s in (-1,1):
    poly=[(-.135,s*.081,.035),(-.11,s*.081,-.095),(-.044,s*.081,-.205),(.045,s*.081,-.205),(.11,s*.081,-.095),(.135,s*.081,.035),(.076,s*.081,.096),(-.076,s*.081,.096)]
    slab("Forged hook block cheek",poly,(0,s*.022,0),steel,.012)
rod("Hook swivel stem",(0,0,-.17),(0,0,-.258),.041,bright)
line("Forged lifting hook",[(0,0,-.25),(.048,0,-.28),(.087,0,-.338),(.077,0,-.404),(.039,0,-.44),(-.035,0,-.434),(-.070,0,-.404),(-.074,0,-.347)],.033,steel)
line("Hook keeper",[(-.069,0,-.351),(.033,0,-.286)],.009,bright)
line("Oval master link",[(.082*math.sin(i*math.tau/64),0,-.516+.094*math.cos(i*math.tau/64)) for i in range(64)],.021,bright,True)

bottom=-2.26; top=-1.44; half_y=.485
def limestone():
    # Broken corners and a shallow, irregular dressing on each quarry face.
    # The sling seats retain their width and the underside stays level on the crib.
    import bmesh
    block=box("Rough dressed limestone block",(0,0,(top+bottom)/2),(1.70,2*half_y,top-bottom),rock,0)
    bm=bmesh.new(); bm.from_mesh(block.data)
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.060,segments=2,affect='EDGES')
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
    bm.normal_update()
    for v in bm.verts:
        if v.co.z > -(top-bottom)/2+.002:
            v.co += v.normal*rng.uniform(-.021,.003)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(block.data); bm.free(); block.data.update()
limestone()
for side in (-1,1):
    # One continuous band beneath each end, with the two eyes at the master link.
    path=[(.058,-.011,-.588),(.104,-.077,-.66),(.527,-.475,top+.032),
          (.54,-.496,top-.046),(.54,-.496,bottom+.051),(.54,-.455,bottom-.009),
          (.54,.455,bottom-.009),(.54,.496,bottom+.051),(.54,.496,top-.046),
          (.527,.475,top+.032),(.104,.077,-.66),(.058,.011,-.588)]
    path=[V((side*x,y,z)) for x,y,z in path]
    verts=[];edges=[[],[]]
    for i,v in enumerate(path):
        t=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        cross=(V((1,0,0))-t*t.x).normalized()
        width=.060 if i in (0,len(path)-1) else .083
        for j,s in enumerate((-1,1)):
            verts.append(v+cross*s*width)
            edges[j].append(v+cross*s*(width-.005))
    strap=mesh("Flax basket sling",verts,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(path)-1)],web)
    strap.modifiers.new("Webbing thickness","SOLIDIFY").thickness=.012
    for edge in edges:line("Woven sling edge",edge,.006,stitch)
    for s in (-1,1):
        eye=[(side*.055,s*(.01+.038*math.sin(i*math.tau/32)),-.603+.05*math.cos(i*math.tau/32)) for i in range(32)]
        line("Bound sling eye",eye,.017,web,True)

group=None
section("04 | Timber set-down cradle")
start_angle=43; end_angle=-32
def on_arc(angle,r=loadx):
    return V((r*math.cos(rad(angle)),r*math.sin(rad(angle)),0))
cradle=empty("Set-down cradle | aligned with final jib heading")
cradle.location=on_arc(end_angle); cradle.rotation_euler.z=rad(end_angle)
group=cradle
box("Paved set-down foundation",(0,0,.058),(2.22,1.91,.115),mortar,.025)
for row in range(6):
    for col in range(7):
        x=(col-3)*.31; y=(row-2.5)*.307
        box("Flush quarry paving",(x,y,.117),(.301,.295,.052),rng.choice(brick) if col in (0,6) or row in (0,5) else concrete,.009)
for y in (-.60,.60):
    girder("Long crib sill",(-.94,y,.228),(.94,y,.228),.17,.17,wood)
for x in (-.32,.32):
    girder("Transverse stone bearer",(x,-.70,.312),(x,.70,.312),.185,.185,wood)
    for y in (-.60,.60):
        pin("Recessed crib dog",(x,y,.4045),(0,0,1),.016)
for x in (-.83,.83):
    girder("End tie clear of sling", (x,-.66,.223),(x,.66,.223),.15,.14,wood)
group=None
for frame,angle,clear_bottom in [(1,start_angle,.20),(25,start_angle,1.58),(75,end_angle,1.58),(101,end_angle,.405)]:
    slew.rotation_euler.z=rad(angle)
    slew.keyframe_insert(data_path="rotation_euler",index=2,frame=frame)
    hz=clear_bottom-bottom
    hanger.location.z=hz;hanger.keyframe_insert(data_path="location",index=2,frame=frame)
    for ob,high in zip(falls,(topz,dead_z)):
        ob.scale.z=high-hz;ob.keyframe_insert(data_path="scale",index=2,frame=frame)
for frame,label in ((1,"Pick from quarry bed"),(25,"Clear the bed"),(75,"Over the cradle"),(101,"Stone seated")):
    scene.timeline_markers.new(label,frame=frame)

# Review context is separate so the character, quarry bed and plan marks can
# be hidden or excluded when the player places the module.
coll=collection("Review | quarry bench and pick bed",scene)
box("Compacted stone bench",(0,0,-.19),(100,100,.36),soil,.02)
bed=empty("Pick bed"); bed.location=on_arc(start_angle);bed.rotation_euler.z=rad(start_angle)
group=bed
for x in (-.28,.28):
    girder("Temporary quarry sleeper",(x,-.59,.10),(x,.59,.10),.20,.20,wood)
for i in range(58):
    x=rng.uniform(-1.05,1.05);y=rng.uniform(-.90,.90)
    if abs(x)<.75 and abs(y)<.5: continue
    size=rng.uniform(.024,.084)
    mesh("Loose limestone spall",[(x-size,y,0),(x+.6*size,y-size*.8,0),(x+size,y+.9*size,0),(x,y+.25*size,size*.61)],[(0,2,1),(0,1,3),(1,2,3),(2,0,3)],rock)
group=None
coll=collection("Review | winch operator",scene)
jacket=surface("Faded blue-grey work jacket",[(.087,.105,.105),(.19,.225,.212)],6)
trousers=surface("Coal-grey work trousers",[(.044,.043,.038),(.118,.113,.092)],6)
boot=material("Oiled leather boots",(.069,.045,.027))
skin=material("Sun-weathered skin",(.41,.244,.143))
cap=surface("Washed olive work cap",[(.104,.111,.074),(.205,.207,.146)],5)
def ell(name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=loc)
    ob=setup(bpy.context.object,name,mat);ob.scale=scale
    for poly in ob.data.polygons:poly.use_smooth=True
    return ob
def limb(name,a,b,r0,r1,mat):
    a,b=V(a),V(b); delta=b-a
    rings=[[(r*math.cos(i*math.tau/12),r*math.sin(i*math.tau/12),f*delta.length) for i in range(12)]
           for f,r in ((0,r0*.85),(.12,r0),(.85,r1),(1,r1*.85))]
    ob=loft(name,rings,mat,.007);ob.location=a;ob.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
    for poly in list(ob.data.polygons)[2:]:poly.use_smooth=True
ox=-1.07; oy=-1.28; ground=.214
for s in (-1,1):
    hip=(ox,oy+s*.10,1.08);knee=(ox+.05+s*.055,oy+s*.115,.68);ank=(ox+s*.09,oy+s*.137,.34)
    limb("Work trouser thigh",hip,knee,.105,.081,trousers)
    limb("Work trouser shin",knee,ank,.083,.065,trousers)
    ell("Laced boot",(ank[0]+.042,ank[1],ground+.078),(.139,.083,.08),boot)
    ell("Boot welt",(ank[0]+.045,ank[1],ground+.023),(.143,.087,.023),steel)
    for j in range(3):
        rod("Boot lace",(ank[0]+.037+j*.025,ank[1]-.043,ground+.14-j*.01),(ank[0]+.045+j*.025,ank[1]+.043,ground+.14-j*.01),.005,web)
rings=[]
for z,x,depth,w in [(1.01,0,.135,.16),(1.12,0,.135,.17),(1.38,.022,.146,.197),(1.54,.04,.136,.191),(1.61,.066,.109,.117)]:
    rings.append([(ox+x+depth*math.cos(i*math.tau/20),oy+w*math.sin(i*math.tau/20),z) for i in range(20)])
body=loft("Buttoned quarryman's jacket",rings,jacket,.014)
for poly in body.data.polygons:poly.use_smooth=True
ell("Jacket belt",(ox,oy,1.10),(.142,.174,.038),boot)
for i in range(4):ell("Horn button",(ox+.148+i*.009,oy,1.18+i*.09),(.011,.010,.012),boot)
ell("Neck",(ox+.074,oy,1.61),(.065,.073,.12),skin)
ell("Operator head",(ox+.078,oy,1.752),(.103,.100,.146),skin)
ell("Nose",(ox+.178,oy,1.75),(.030,.026,.035),skin)
for s in (-1,1):
    ell("Ear",(ox+.07,oy+s*.098,1.75),(.028,.017,.042),skin)
    ell("Eye",(ox+.163,oy+s*.043,1.779),(.009,.011,.006),trousers)
ell("Cloth cap",(ox+.07,oy,1.843),(.125,.116,.071),cap)
ell("Cap peak",(ox+.161,oy,1.829),(.091,.102,.014),cap)
for s in (-1,1):
    shoulder=(ox+.038,oy+s*.17,1.50)
    elbow=(ox+.161,oy+s*.23,1.277 if s<0 else 1.36)
    hand=(grip[0]-.036,grip[1]-.012,grip[2]) if s>0 else (ox+.23,oy-.147,1.105)
    limb("Jacket upper sleeve",shoulder,elbow,.084,.067,jacket)
    limb("Jacket forearm",elbow,hand,.064,.043,jacket)
    ell("Leather work glove",hand,(.059,.045,.046),web)

# Check a conservative horizontal envelope for all the operator's geometry and
# the entire load assembly, including the webbing and the hook block.
from mathutils.geometry import convex_hull_2d, intersect_line_line_2d
def footprint(objects):
    pts=[(ob.matrix_world@V(corner)).xy for ob in objects for corner in ob.bound_box]
    return [pts[i] for i in convex_hull_2d(pts)]
def hull_distance(a,b):
    gaps=[]
    for shape,other in ((a,b),(b,a)):
        for p in shape:
            for i,q in enumerate(other):
                d=other[(i+1)%len(other)]-q
                t=max(0,min(1,(p-q).dot(d)/d.length_squared))
                gaps.append((p-q-d*t).length)
    for i,p in enumerate(a):
        for j,q in enumerate(b):
            assert intersect_line_line_2d(p,a[(i+1)%len(a)],q,b[(j+1)%len(b)]) is None
    return min(gaps)
scene.frame_set(1)
operator=footprint(list(coll.objects))
moving_load=list(hanger.children)
gap=math.inf
for frame in range(1,102):
    scene.frame_set(frame)
    gap=min(gap,hull_distance(operator,footprint(moving_load)))
assert gap>2.0, "Operator enters the load sweep"
assert abs(hanger.location.z+bottom-.4045)<.002
assert (hanger.matrix_world.translation.xy-cradle.matrix_world.translation.xy).length < .001
for frame in range(1,102):
    scene.frame_set(frame)
    for ob,s in zip(falls,(1,-1)):
        lower=ob.matrix_world@V((0,0,1))
        contact=hanger.matrix_world@V((s*trav_r,0,0))
        assert (lower-contact).length<.001, "Fall missed the travelling sheave"
print("Minimum horizontal operator-to-load envelope gap:",round(gap,3),flush=True)
asset["Operator clearance across 101 frames m"]=round(gap,3)
asset["Hook radius m"]=loadx
asset["Swing angle degrees"]=start_angle-end_angle
asset["Set-down bearer top m"]=.4045

plan=collection("Review | plan key and swing path",scene);coll=plan
paint=material("Plan ivory",(.88,.80,.62))
tagmat=material("Plan charcoal",(.042,.054,.053))
gold=material("Plan golden ochre",(.91,.57,.165))
for i in range(15):
    a=start_angle-(start_angle-end_angle)*i/15
    line("Plan | dashed hook centreline",[on_arc(a-j*.48)+V((0,0,.037)) for j in range(7)],.036,gold)
for a in (26,-13):
    p=on_arc(a); tangent=V((math.sin(rad(a)),-math.cos(rad(a)),0))
    side=V((-tangent.y,tangent.x,0))
    mesh("Plan | direction of swing",[p+tangent*.15+V((0,0,.060)),p-tangent*.13+side*.11+V((0,0,.060)),p-tangent*.13-side*.11+V((0,0,.060))],[(0,1,2)],gold)
def plan_label(text,center,width,anchor):
    x,y=center
    endx=x+width/2 if anchor[0]>x else x-width/2
    line("Plan | leader",[(endx,y,.046),((endx+anchor[0])/2,y,.046),(anchor[0],anchor[1],.046)],.015,paint)
    box("Plan | legend panel",(x,y,.065),(width,.35,.034),tagmat,.018)
    font=bpy.data.curves.new("Plan lettering","FONT")
    font.body=text; font.align_x='CENTER';font.align_y='CENTER';font.size=.222
    mark=setup(bpy.data.objects.new(text,font),text,paint);mark.location=(x,y,.086)
plan_label("PICK BED",(1.12,3.62),1.27,(2.63,3.00))
plan_label("SET-DOWN CRADLE",(.22,-3.34),2.29,(2.73,-2.60))
plan_label("WINCH OPERATOR",(-2.58,-2.65),2.10,(ox,oy-.21))

studio=collection("Review | cameras and lighting",scene);coll=studio
world=bpy.data.worlds.new("Warm quarry daylight");world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.46,.43,.37,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.66
scene.world=world
for name,loc,power,size,col in [("Sky softbox",(-4,-6,9),1850,7,(1,.91,.80)),("Quarry bounce",(5,-3,7),1150,6,(.84,.91,1)),("Rim daylight",(2,5,8),1750,5,(1,.92,.78))]:
    light(name,loc,power,size,col,(0,0,1.9))
hero=camera("Suspended block and hand winch",(0.41,-.04,2.34),(4.6,-14.8,4.9),11.18)
over=camera("Swing from pick bed to cradle",(.35,.17,0),(0,0,15),12.48)
over.rotation_euler=(0,0,0)
seat=camera("Load seated between the sling channels",tuple(on_arc(end_angle)+V((-.46,0,.95))),(4.6,-7.0,3.0),5.12)
scene.camera=hero;scene.render.engine="CYCLES";scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.view_settings.look="AgX - Medium High Contrast"
views=[(scene,hero,48,"lift"),(scene.copy(),over,48,"overhead"),(scene.copy(),seat,101,"set-down")]
for sc,cam,f,slug in views:
    sc.name={"lift":"01 | Stone in slings","overhead":"02 | Overhead swing plan","set-down":"03 | Seated on the cradle"}[slug]
    sc.use_fake_user=True;sc.camera=cam;sc.frame_set(f)
    sc.view_layers[0].layer_collection.children[plan.name].exclude=slug!="overhead"
    sc.render.filepath="//renders/block-handling-g1-"+slug+".png"
bpy.context.window.scene=scene
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/"block-handling-g1.blend"),compress=True)
for sc,cam,f,slug in views:
    bpy.context.window.scene=sc;sc.frame_set(f)
    bpy.ops.render.render(write_still=True,scene=sc.name)
