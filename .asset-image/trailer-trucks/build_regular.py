"""Build the regular articulated flatbed review scene in Blender."""
from pathlib import Path
import ast
import math
import random
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

BASE=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
coll=bpy.data.collections.new('Articulated truck | regular')
scene.collection.children.link(coll)
# The pickup's metre-scale mesh and material helpers keep the vehicle finishes consistent.
tree=ast.parse((BASE.parent/'pickups/build_pickup.py').read_text())
wanted={'empty','setup','finish','mesh','box','rod','line','loft','slab','mat'}
exec(compile(ast.Module(body=[f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name in wanted],type_ignores=[]),'vehicle primitives','exec'))
V=Vector
rng=random.Random(609)
root=empty('Flatbed_regular')
root['forward_blender']='-Y'
group=root
tractor=empty('Tractor');tractor.parent=root
trailer=empty('Trailer | kingpin pivot');trailer.parent=root
group=tractor
def weather(name,tone,metal,rough,scale=3,chips=None):
    palette=[(.18,tuple(c*.72 for c in tone)),(.51,tone),(.80,tuple(min(1,c*1.09) for c in tone))]
    if chips:
        palette=[(.2,tuple(c*.87 for c in tone)),(.58,tone),(.64,tuple(c*.91 for c in tone)),(.687,chips),(.72,tuple(c*.64 for c in chips))]
    return mat(name,tone,metal,rough,palette,scale,.12)
paint=weather('Fleet petrol blue | chalking enamel',(.039,.111,.132),.35,.51,15,(.091,.085,.067))
darkpaint=weather('Shadow teal | pressings',(.038,.103,.118),.38,.49)
bumper=weather('Charcoal bumper and mudguards',(.068,.071,.07),.22,.58,9,(.124,.099,.076))
iron=weather('Chassis | dark iron',(.043,.046,.045),.64,.51,9,(.132,.072,.043))
steel=weather('Brushed galvanised rail',(.32,.308,.281),.71,.48,6,(.22,.11,.056))
bright=weather('Fasteners and machined lips',(.44,.432,.394),.81,.34)
rim=weather('Used satin wheel steel',(.32,.294,.246),.71,.46,11,(.157,.101,.064))
dark=mat('Deep recess and window seals',(.015,.019,.02),.08,.66)
rubber=weather('Road rubber',(.031,.032,.032),.02,.80,22)
tread=weather('Raised rubber tread',(.041,.040,.038),.02,.80,29)
glass=mat('Smoke grey safety glass',(.23,.315,.327),.22,.16)
bs=glass.node_tree.nodes.get('Principled BSDF')
bs.inputs['Transmission Weight'].default_value=.63
bs.inputs['IOR'].default_value=1.45
gl_tree=glass.node_tree
transparent=gl_tree.nodes.new('ShaderNodeBsdfTransparent')
transparent.inputs[0].default_value=(.85,.90,.88,1)
laminate=gl_tree.nodes.new('ShaderNodeMixShader');laminate.inputs[0].default_value=.80
gl_tree.links.new(bs.outputs[0],laminate.inputs[1])
gl_tree.links.new(transparent.outputs[0],laminate.inputs[2])
gl_tree.links.new(laminate.outputs[0],next(n for n in gl_tree.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
lamp=mat('Ribbed headlamp polycarbonate',(.69,.72,.67),.22,.19)
amber=mat('Amber marker',(.80,.305,.034),.19,.25)
red=mat('Stop lamp',(.47,.029,.016),.14,.26)
seat=weather('Graphite woven upholstery',(.062,.071,.073),0,.90)
floor=weather('Studio floor',(.29,.264,.239),0,.84,.65)
def rect(a,b,c):
    return [(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
def bevelstrip(name,points,r,material):
    return line(name,points,r,material)
def panel(name,pts,offset,m,bev=.014):
    return slab(name,pts,offset,m,bev)
def bolt(name,p,normal,r=.018,m=bright):
    p=V(p);n=V(normal).normalized()
    return rod(name,p,p+n*.011,r,m,6,.001)
def disk(name,x,y,z,profile,material,smooth=True,segments=64):
    rings=[[(x+d,y+r*math.cos(i*math.tau/segments),z+r*math.sin(i*math.tau/segments)) for i in range(segments)] for d,r in profile]
    obj=loft(name,rings,material)
    if smooth:
        for f in list(obj.data.polygons)[1:-1]:f.use_smooth=True
    return obj
def beam(name,a,b,w,h,m):
    a,b=V(a),V(b);direction=(b-a).normalized()
    up=V((0,0,1)) if abs(direction.z)<.95 else V((0,1,0))
    side=up.cross(direction).normalized();normal=direction.cross(side)
    return loft(name,[[p+side*x+normal*y for x,y in rect(w/2,h/2,min(.008,w/8,h/8))] for p in (a,b)],m,.003)
def side_panel(name,s,x,pts,m,depth=.03,bevel=.018):
    return panel(name,[(s*x,y,z) for y,z in pts],(-s*depth,0,0),m,bevel)
def rounded_ring(name,x,y,z,R,r,m):
    return line(name,[(x,y+R*math.cos(i*math.tau/64),z+R*math.sin(i*math.tau/64)) for i in range(64)],r,m,True)
def arc_fender(s,x,y,z,r,w,lower,upper,m,name):
    pts=[]
    for i in range(35):
        a=math.radians(lower+(upper-lower)*i/34)
        pts.append((y+r*math.cos(a),z+r*math.sin(a)))
    for i in reversed(range(35)):
        a=math.radians(lower+(upper-lower)*i/34)
        pts.append((y+(r-.042)*math.cos(a),z+(r-.042)*math.sin(a)))
    return side_panel(name,s,x,pts,m,w,.009)
# Wheel groups pivot exactly at the hubs. Form pierced wheel discs from annular
# sectors around each ventilation hole, so the holes remain open from either side.
def wheel_pair(y,is_steer,dual,label):
    global group
    holder=group
    for s in (-1,1):
        pivot=empty(label+(' | left wheel' if s<0 else ' | right wheel'))
        pivot.parent=holder
        pivot.location=(s*1.037,y,.515)
        group=pivot
        tireprof=[(-.144,.285),(-.15,.358),(-.154,.433),(-.135,.488),(-.11,.510),(-.095,.515)]
        for band in (-.059,-.022,.022,.059):
            tireprof.extend([(band-.006,.515),(band-.004,.504),(band+.004,.504),(band+.006,.515)])
        tireprof.extend([(.095,.515),(.11,.510),(.135,.488),(.154,.433),(.15,.358),(.144,.285),(-.144,.285)])
        for xo in ([0,-s*.306] if dual else [0]):
            disk('Pneumatic casing | grooves',xo,0,0,tireprof,rubber)
            vs=[];fs=[]
            for side in (-1,1):
                for j in range(68):
                    a=(j+.5*(side==1))*math.tau/68
                    ids=[]
                    for dx,da,R in [(.084,-.014,.514),(.112,-.001,.509),(.140,.003,.480),(.140,.027,.480),(.112,.028,.509),(.084,.003,.514)]:
                        ids.append(len(vs));vs.append((xo+side*dx,R*math.cos(a+da),R*math.sin(a+da)))
                    fs.append(ids)
            mesh('Staggered shoulder tread',vs,fs,tread)
        for R,r in [(.432,.0028),(.401,.002),(.337,.004)]:
            rounded_ring('Sidewall mould rib',s*.153,0,0,R,r,tread)
        disk('Recessed steel rim barrel',0,0,0,[(s*a,b) for a,b in [(-.14,.286),(.14,.286),(.153,.296),(.159,.307),(.168,.307),(.166,.283),(.143,.266),(.080,.245),(.043,.22)]],rim)
        disk('Inner brake drum',0,0,0,[(s*.032,.214),(s*.043,.213)],iron)
        vertices=[];faces=[]
        for j in range(10):
            angle=j*math.tau/10
            # Perimeter of one annulus sector and matching rounded vent.
            outer=[]
            for rr,delta in [(.140,-.31),(.140,0),(.140,.31),(.192,.314),(.248,.314),(.248,0),(.248,-.314),(.192,-.314)]:
                outer.append((rr*math.cos(angle+delta),rr*math.sin(angle+delta)))
            center=V((.197*math.cos(angle),.197*math.sin(angle)))
            start=len(vertices)
            for k,(yy,zz) in enumerate(outer):
                dep=.115 if k in (0,1,2) else .085
                vertices.append((s*dep,yy,zz))
            for yy,zz in outer:
                vec=(V((yy,zz))-center).normalized()
                pt=center+vec*.024
                vertices.append((s*.091,*pt))
            for k in range(8):faces.append(tuple(start+i for i in [k,(k+1)%8,8+(k+1)%8,8+k]))
        mesh('Pierced ten-vent pressed wheel disc',vertices,faces,rim,.0015)
        disk('Flanged wheel hub',0,0,0,[(s*a,b) for a,b in [(.08,.145),(.115,.145),(.152,.125),(.171,.093),(.188,.086)]],rim)
        for j in range(10):
            ang=j*math.tau/10+.13
            bolt('Wheel nut',(s*.148,.116*math.cos(ang),.116*math.sin(ang)),(s,0,0),.018,bright)
        for R in (.284,.30):rounded_ring('Rolled rim lip',s*.161,0,0,R,.004,bright)
    group=holder
    rod('Axle housing',(-1.035,y,.515),(1.035,y,.515),.077,iron,20)
    for x in (-.56,.56):
        for off in (-.21,.21):
            rod('Air spring bellows',(x,y+off,.52),(x,y+off,.78),.097,dark,20)
wheel_pair(1.46,True,False,'Steer axle')
for i,y in enumerate((4.56,5.82)):wheel_pair(y,False,True,'Drive axle '+str(i+1))
for s in (-1,1):
    box('Ladder frame longitudinal',(s*.49,3.29,.83),(.17,6.24,.25),iron,.025)
for y in [.40,1.52,2.43,3.65,4.80,6.27]:
    box('Frame crossmember',(0,y,.84),(.97,.14,.19),iron,.015)
# Front body panels use a crowned centre and swept corners in horizontal section.
def front_y(x,z):
    return .025+.064*(abs(x)/1.18)**3 + max(0,z-1.98)*.113
def front_pt(x,z,offset=0):return (x,front_y(x,z)+offset,z)
def frontsheet(name,zlevels,halfwidths,m,offset=0):
    rings=[]
    for z,w in zip(zlevels,halfwidths):
        rings.append([front_pt(w*k/12,z,offset) for k in range(-12,13)])
    n=len(rings[0]); vs=sum(rings,[]); fs=[]
    for i in range(len(rings)-1):
        for j in range(n-1):
            k=i*n+j;fs.append((k,k+1,k+1+n,k+n))
    ob=mesh(name,vs,fs,m);sol=ob.modifiers.new('Panel thickness','SOLIDIFY');sol.thickness=.018
    return ob
frontsheet('Cab face | apron beneath windscreen',[1.12,1.24,1.88,2.06],[1.03,1.18,1.205,1.174],paint)
# Cab sides carry an actual cut-out around the steering wheel.
wheel_y=1.46
for s in (-1,1):
    # A continuous folded corner joins the crowned nose and the side door recess.
    rings=[]
    for z,w,fy,sy in [(1.13,1.035,.087,.157),(1.24,1.18,.088,.17),(1.88,1.205,.092,.225),(2.06,1.174,.098,.24)]:
        rings.append([(s*(w-.014),fy,z),(s*w,fy+.025,z),(s*1.201,sy,z),(s*1.19,sy+.055,z)])
    vs=sum(rings,[])
    mesh('Formed front corner | cab skin',vs,[(i*4+j,i*4+j+1,i*4+j+5,i*4+j+4) for i in range(3) for j in range(3)],paint,.009)
    arc=[(wheel_y+.603*math.cos(math.pi-i*math.pi/30),.515+.603*math.sin(math.pi-i*math.pi/30)) for i in range(31)]
    pts=[(.12,1.86),(.12,1.14),(.21,.99),(.81,.96)]+[(y,max(z,1.025)) for y,z in arc if z>1.02]+[(2.15,1.04),(2.46,1.09),(2.46,2.08),(.23,2.08)]
    side_panel('Lower cab side | wheel opening',s,1.20,pts,paint,.085,.028)
    # Baseline at the top of the charcoal arch. Grey step box fills the nose.
    arc_fender(s,1.219,wheel_y,.515,.645,.22,7,171,bumper,'Moulded front wheelarch')
    side_panel('Rear return of front mudguard',s,1.20,[(1.91,.98),(2.42,1.08),(2.47,.99),(2.38,.77),(2.08,.68)],bumper,.22)
    side_panel('Access stair backing',s,1.115,[(.12,.22),(.81,.22),(.94,.64),(.83,1.10),(.14,1.11)],bumper,.25,.05)
    for j in range(3):
        z=.26+j*.273;y=.41+j*.040
        box('Access step | bright nosing',(s*1.159,y,z),(.168,.45,.05),steel,.015)
        for k in range(8):box('Step tread grip',(s*1.167,y-.182+k*.052,z+.027),(.118,.015,.008),dark,.003)
    # Door reveal follows the wheelarch at the bottom, with integrated flush handle.
    door=[(.255,2.075),(.32,1.19),(.95,1.14),(1.18,1.225),(1.72,1.235),(1.70,2.08)]
    side_panel('Door lower pressing',s,1.215,door,paint,.025)
    line('Door aperture | lower shut line',[(s*1.217,y,z) for y,z in door],.006,dark)
    side_panel('Handle recess',s,1.227,[(1.40,1.39),(1.60,1.40),(1.60,1.48),(1.42,1.48)],dark,.014,.012)
    box('Pull handle',(s*1.237,1.51,1.452),(.021,.145,.024),bumper,.009)
    side_panel('Rear wall of day cab',s,1.186,[(1.684,2.015),(2.46,2.055),(2.43,3.42),(2.32,3.53),(1.67,3.49)],paint,.09,.036)
    side_panel('Sleeper side inset',s,1.204,[(1.83,2.13),(2.32,2.15),(2.32,3.26),(2.25,3.36),(1.83,3.34)],darkpaint,.022,.036)
    side_panel('Sleeper side outer skin',s,1.210,[(1.85,2.15),(2.30,2.17),(2.30,3.253),(2.238,3.335),(1.85,3.323)],paint,.015,.03)
    window=[(.235,2.05),(.385,3.35),(.474,3.405),(1.63,3.401),(1.71,3.34),(1.69,2.37),(1.31,2.19),(.66,2.045)]
    side_panel('Cab door window',s,1.182,window,glass,.008,.009)
    line('Door glass rubber channel',[(s*1.187,y,z) for y,z in window],.026,dark,True)
    side_panel('Door swept waist shoulder',s,1.201,[(.24,1.99),(1.70,2.01),(1.70,2.38),(1.31,2.21),(.65,2.069),(.24,2.078)],paint,.048)
    beam('Door rear pillar',(s*1.163,1.701,2.29),(s*1.156,1.685,3.445),.077,.064,paint)
    panel('Swept windscreen A pillar',[front_pt(s*1.142,2.03),front_pt(s*1.122,3.404),(s*1.18,.405,3.405),(s*1.20,.265,2.03)],(0,.034,0),paint,.014)
# Gently curved, continuous windshield with a perimeter gasket.
frontsheet('Single curved windscreen',[2.07,2.115,2.75,3.32,3.398],[1.128,1.165,1.157,1.141,1.103],glass)
wind_outline=[front_pt(-1.128,2.07),front_pt(0,2.07),front_pt(1.128,2.07),front_pt(1.165,2.115),front_pt(1.141,3.32),front_pt(1.103,3.398),front_pt(0,3.398),front_pt(-1.103,3.398),front_pt(-1.141,3.32),front_pt(-1.165,2.115)]
line('Windscreen perimeter gasket',wind_outline,.025,dark,True)
box('Cab rear bulkhead',(0,2.415,2.15),(2.32,.093,2.47),paint,.055)
box('Interior floor',(0,1.25,1.33),(2.29,2.17,.18),bumper,.06)
box('Curved dash top',(0,.50,1.981),(2.17,.59,.155),dark,.072)
for s in (-1,1):
    box('Seat squab',(s*.64,1.25,1.68),(.55,.53,.14),seat,.06)
    box('Contoured seat back',(s*.64,1.46,2.005),(.53,.18,.65),seat,.069,rot=(-.10,0,0))
    box('Head restraint',(s*.64,1.49,2.41),(.35,.15,.22),seat,.05)
line('Steering wheel',[(.62+.214*math.cos(i*math.tau/40),.60+.13*math.sin(i*math.tau/40),2.13+.162*math.sin(i*math.tau/40)) for i in range(40)],.018,dark,True)
for x in (-.66,.38):
    rod('Parked wiper arm',front_pt(x,2.11,-.047),front_pt(x+.34,2.184,-.048),.012,iron)
    line('Wiper blade',[front_pt(x+.02,2.159,-.05),front_pt(x+.63,2.195,-.05)],.014,dark)
def roof_ring(w,f,b,z,cut):
    return [(x,(f+b)/2+y,z) for x,y in rect(w,(b-f)/2,cut)]
loft('Pressed raised cab roof',[roof_ring(*r) for r in [(1.187,.153,2.47,3.40,.12),(1.207,.175,2.47,3.52,.14),(1.152,.245,2.43,3.72,.16),(1.064,.387,2.33,3.84,.17),(.974,.50,2.24,3.87,.18)]],paint,.047)
frontsheet('Charcoal sun visor',[3.352,3.40,3.46],[1.153,1.175,1.175],bumper,-.055)
box('Roof vent perimeter',(0,1.40,3.87),(1.15,.83,.019),dark,.04)
box('Raised ventilation hatch',(0,1.40,3.892),(1.124,.80,.034),darkpaint,.034)
rod('Antenna whip',(.36,.84,3.86),(.36,.946,4.085),.008,iron,9)
for s in (-1,1):
    for z in (2.22,3.23):
        line('Mirror support stalk',[(s*1.17,.42,z),(s*1.25,.35,z),(s*1.38,.36,z-.029)],.026,bumper)
    rod('Mirror carrier spine',(s*1.374,.375,2.18),(s*1.374,.375,3.219),.027,bumper,16)
    for z,h in [(2.88,.46),(2.48,.255)]:
        box('Mirror black casing',(s*1.376,.387,z),(.16,.154,h),bumper,.05)
        box('Mirror inset',(s*1.38,.46,z),(.134,.014,h-.035),glass,.014)
    side_panel('Roof clearance lamp',s,1.157,[(.325,3.51),(.55,3.52),(.61,3.63),(.431,3.64)],lamp,.022,.01)
# Recessed radiator slots and ribbed mesh in a broad two-piece bumper.
def face_trim(name,coords,y,m,bev=.015):
    return panel(name,[(x,y,z) for x,z in coords],(0,.042,0),m,bev)
face_trim('Deep impact bumper',[(-1.21,.31),(-1.15,.226),(-.96,.197),(.96,.197),(1.15,.226),(1.21,.31),(1.21,1.12),(1.12,1.215),(-1.12,1.215),(-1.21,1.12)],.013,bumper,.049)
# A broad inset radiator with a narrow cell core and three softly angled shutter blades.
def grille(name,coords,y):
    cx=sum(a for a,b in coords)/len(coords);cz=sum(b for a,b in coords)/len(coords)
    rings=[]
    for scale,depth in [(1.0,.012),(.99,-.002),(.91,.005)]:
        rings.append([(cx+(x-cx)*scale,y+depth,cz+(z-cz)*scale) for x,z in coords])
    vs=sum(rings,[]);n=len(coords)
    mesh(name+' | formed recess',vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(2) for j in range(n)],bumper,.004)
    face_trim(name+' | radiator core',[(cx+(x-cx)*.918,cz+(z-cz)*.918) for x,z in coords],y+.009,dark,.008)
    cells=[];faces=[]
    zs=[b for a,b in coords];ws=[abs(a) for a,b in coords]
    for j in range(int((max(zs)-min(zs))/.045)-1):
        zz=min(zs)+.044+j*.043
        frac=(zz-min(zs))/(max(zs)-min(zs))
        width=(min(ws)+(max(ws)-min(ws))*frac)*.89
        for k in range(int((width*2-.04)/.052)):
            xx=-width+.035+k*.052+(j%2)*.025
            off=len(cells)
            for rad in (.026,.021):
                for h in range(6):
                    a=h*math.tau/6
                    cells.append((xx+rad*math.cos(a),y+.005,zz+rad*.84*math.sin(a)))
            faces.extend([(off+h,off+(h+1)%6,off+(h+1)%6+6,off+h+6) for h in range(6)])
    if cells:mesh(name+' | mesh cells',cells,faces,iron)
grille('Upper cooling intake',[(-.71,1.055),(.71,1.055),(.89,1.55),(.865,1.58),(-.865,1.58),(-.89,1.55)],-.025)
for zz,ww in [(1.20,.755),(1.373,.822)]:
    face_trim('Contoured grille crossbar',[(-ww+.027,zz-.012),(ww-.027,zz-.012),(ww,zz+.026),(-ww,zz+.026)],-.044,bumper,.009)
grille('Bumper cooling mouth',[(-.64,.435),(.64,.435),(.744,.620),(-.744,.620)],-.021)
for s in (-1,1):
    x=s*.996
    box('Headlight socket',(x,-.004,.81),(.325,.09,.325),dark,.027)
    box('Polished lamp reflector',(x,-.048,.827),(.298,.027,.275),steel,.02)
    for k in (-1,1):
        rod('Circular lamp optics',(x+k*.072,-.057,.834),(x+k*.072,-.073,.834),.058,lamp,32,.003)
    # Ribbing and twin bright reflector bowls are visible through the clear lens.
    for j in range(8):
        box('Prismatic headlamp rib',(x-.123+j*.035,-.075,.817),(.003,.005,.194),lamp,.001)
    clear=glass.copy();clear.name='Clear pressed headlamp lens'
    clear.node_tree.nodes.get('Mix Shader').inputs[0].default_value=.94
    clear.node_tree.nodes.get('Transparent BSDF').inputs[0].default_value=(1,1,1,1)
    box('Headlight pane',(x,-.079,.827),(.292,.012,.266),clear,.009)
    box('Turn signal',(x+s*.095,-.085,.91),(.064,.014,.040),amber,.004)
    box('Lower fog lamp',(x,-.015,.392),(.198,.06,.067),lamp,.014)

# Bumper wings follow the front corners into the steps; the grille frame sits in a pressed recess.
for s in (-1,1):
    prof=[(s*x,y) for x,y in [(1.01,.010),(1.17,.024),(1.218,.079),(1.221,.25),(1.173,.30),(1.113,.24),(1.097,.105),(1.01,.082)]]
    loft('Impact bumper wraparound corner',[[(x,y,z) for x,y in prof] for z in (.25,.77,1.131)],bumper,.033)
    face_trim('Body pressed cheek at grille corner',[(s*.848,1.22),(s*1.065,1.205),(s*1.15,1.67),(s*1.047,1.64)],.034,paint,.019)
    lamppts=[(s*1.007,3.493),(s*1.16,3.492),(s*1.13,3.625),(s*1.045,3.61)]
    panel('Clear upper running light',[front_pt(x,z,-.03) for x,z in lamppts],(0,.025,0),lamp,.011)
    for j in range(4):
        x=s*(1.033+j*.025)
        rod('Reflector flute',front_pt(x,3.514,-.041),front_pt(x,3.582,-.041),.0038,steel,8,.0006)
    line('Cab arch swage',[(s*1.203,2.13,1.123),(s*1.203,2.30,1.15),(s*1.202,2.44,1.18)],.010,darkpaint)
    for y in (.196,2.32):
        bolt('Lower wing fastener',(s*1.213,y,1.17),(s,0,0),.011,steel)
# Tank, battery cabinet and the service catwalk occupy the gap ahead of the drive bogie.
for s in (-1,1):
    box('Fuel tank | rounded pressed aluminium',(s*.916,3.40,.697),(.574,1.14,.64),steel,.112)
    for y in (3.03,3.77):
        box('Tank retaining strap',(s*.916,y,.697),(.59,.060,.65),iron,.055)
    rod('Filler neck',(s*1.083,3.14,.994),(s*1.111,3.14,1.052),.056,steel)
    box('Battery cabinet',(s*.937,2.615,.662),(.548,.40,.60),bumper,.034)
    side_panel('Cabinet lid recess',s,1.22,[(2.47,.425),(2.76,.425),(2.76,.884),(2.47,.884)],dark,.012,.012)
    box('Cabinet service hatch',(s*1.229,2.617,.651),(.022,.267,.412),bumper,.012)
    for y in (4.56,5.82):
        arc_fender(s,1.223,y,.515,.602,.528,-4,184,bumper,'Rear drive | pressed wheel cover')
    box('Rear drive mudflap',(s*.97,6.40,.405),(.50,.036,.43),dark,.012)
box('Coupling service walkway',(0,2.99,1.083),(1.49,.80,.067),steel,.022)
for i in range(16):
    for j in range(7):
        box('Catwalk traction louvre',(-.65+i*.087,2.679+j*.098,1.119),(.043,.012,.006),iron,.002)
king_y=4.99
rod('Oscillating fifth wheel trunnion',(-.47,king_y,1.025),(.47,king_y,1.025),.09,iron)
for s in (-1,1):
    box('Fifth wheel mounting shoe',(s*.39,king_y,1.018),(.155,.49,.21),iron,.03)
# Two horseshoe jaws with an open, rearward-facing throat.
for s in (-1,1):
    panel('Fifth wheel bearing plate',[(s*x,king_y+y,1.114) for x,y in [(.018,-.42),(.34,-.38),(.47,-.21),(.47,.26),(.34,.39),(.11,.095),(.017,-.046)]],(0,0,-.053),iron,.018)
# Three coiled umbilicals span between the back-of-cab board and trailer headboard.
for i,col in enumerate([dark,iron,dark]):
    x=-.46+i*.195
    rod('Tractor service socket',(x,2.46,1.53),(x,2.52,1.53),.035,steel)
    points=[(x,2.5,1.53)]
    for k in range(141):
        t=k/140;phi=math.tau*8*t
        env=min(1,t*10,(1-t)*10)
        points.append((x+.21*t+.034*math.cos(phi)*env,2.52+.73*t,1.53+.15*t-.15*math.sin(math.pi*t)+.034*math.sin(phi)*env))
    line('Coiled trailer service lead',points,.012,col)

# Trailer is modelled in place first, then rebased exactly to the kingpin below.
group=trailer
front=3.26; rear=16.00; length=rear-front
deck_z=1.488
rod('Kingpin through fifth wheel',(0,king_y,1.035),(0,king_y,1.232),.039,bright,28)
box('Kingpin rubbing plate',(0,king_y,1.129),(1.20,1.42,.034),iron,.052)
for s in (-1,1):
    # Deep centre frame steps down after clearing the tractor's fifth wheel and tyres.
    prof=[(front+.045,1.37),(rear-.08,1.37),(rear-.08,.94),(11.84,.94),(10.75,.75),(7.02,.75),(6.55,1.149),(front+.045,1.149)]
    side_panel('Main tapered trailer beam',s,.563,prof,iron,.054,.016)
    for z in (.795,1.32):
        box('Web reinforcing flange',(s*.54,8.90,z),(.162,3.76,.034),iron,.005)
    box('Continuous steel rub rail',(s*1.253,(front+rear)/2,1.396),(.044,length,.169),steel,.012)
    box('Bed perimeter upper rolled edge',(s*1.256,(front+rear)/2,1.475),(.038,length,.024),steel,.008)
    for j in range(15):
        y=front+.235+j*.869
        box('Lashing pocket | recessed opening',(s*1.277,y,1.412),(.009,.098,.052),dark,.008)
        line('Welded lip on tie pocket',[(s*1.284,y-.062,1.435),(s*1.284,y-.062,1.389),(s*1.284,y+.061,1.389),(s*1.284,y+.061,1.435)],.006,steel)
        for oy in (-.116,.116):bolt('Rub rail rivet',(s*1.275,y+oy,1.37),(s,0,0),.008,steel)
    for y in [front+.14,6.86,9.79,12.0,rear-.16]:
        box('Side marker rubber seal',(s*1.280,y,1.392),(.015,.074,.039),dark,.007)
        box('Amber side marker',(s*1.29,y,1.392),(.010,.054,.027),amber,.004)
for j in range(22):
    y=front+.14+j*(length-.28)/21
    box('Deck transverse joist',(0,y,1.333),(2.46,.079,.15),iron,.009)
# Long planks use wood fibres stretched along the trailer, with staggered board ends.
woods=[]
for k in range(5):
    tone=[(.139,.092,.054),(.159,.111,.073),(.116,.087,.064),(.184,.128,.081),(.143,.100,.065)][k]
    m=mat('Weathered hardwood | plank '+str(k),tone,.025,.76,[(.23,tuple(c*.27 for c in tone)),(.39,tuple(c*.64 for c in tone)),(.54,tone),(.75,tuple(c*1.46 for c in tone))],7,.25)
    tree=m.node_tree
    coord=next(n for n in tree.nodes if n.type=='TEX_COORD')
    for n in [n for n in tree.nodes if n.type=='TEX_NOISE']:
        scale=tree.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value=(3.9,.28,2)
        tree.links.new(coord.outputs['Object'],scale.inputs[0]);tree.links.new(scale.outputs['Vector'],n.inputs['Vector'])
    woods.append(m)
for i in range(13):
    pitch=2.449/13; x=-1.2245+(i+.5)*pitch
    breaks=[front+.047,front+3.2+(i%3)*.66,front+7.6+((i*2)%3)*.54,rear-.047]
    for j,(a,b) in enumerate(zip(breaks,breaks[1:])):
        box('Weathered deck plank',(x,(a+b)/2,deck_z-.043),(pitch-.004,b-a-.008,.086),woods[(2*i+3*j)%5],.0038)
        for y in [a+.057,b-.055]:
            rod('Countersunk deck fixing',(x,y,deck_z-.0007),(x,y,deck_z+.0006),.009,iron,10,0)
for k in range(75):
    x=rng.uniform(-1.19,1.19); y=rng.uniform(front+.12,rear-.70); span=rng.uniform(.09,.68)
    mesh('Fine deck grain check',[(x-.002,y,deck_z+.0008),(x+.0028,y+.27*span,deck_z+.0008),(x+.002,y+span,deck_z+.0008)],[(0,1,2)],iron)
# Fork and pallet wear runs along the board fibres, with dark split ends and shallow knots.
wear=mat('Weathered timber | compressed dark grain',(.083,.061,.044),.02,.85)
for i in range(126):
    x=rng.uniform(-1.205,1.205); y=rng.uniform(front+.105,rear-.98)
    width=rng.uniform(.0011,.005); distance=rng.uniform(.12,.88)
    pts=[(x-width,y,deck_z+.0015),(x+width,y+.23*distance,deck_z+.0015),(x+width*.44,y+.77*distance,deck_z+.0015),(x-.002,y+distance,deck_z+.0015),(x-width*.47,y+.34*distance,deck_z+.0015)]
    mesh('Lengthwise deck scoring',pts,[tuple(range(5))],wear)
for i in range(39):
    x=rng.uniform(-1.19,1.19);y=rng.uniform(front+.19,rear-.23)
    a=rng.uniform(.004,.011);b=rng.uniform(.028,.073)
    pts=[(x+a*math.cos(k*math.tau/14),y+b*math.sin(k*math.tau/14),deck_z+.00181) for k in range(14)]
    line('Elongated timber knot',pts,.0017,wear,True)
# Low headboard, pressed return channels, rear bar and trucking equipment.
box('Headboard folded steel panel',(0,front+.035,1.924),(2.44,.057,.863),steel,.024)
for x in [-1.225,-.49,.49,1.225]:
    box('Headboard stiffener',(x,front+.018,1.927),(.045,.096,.889),steel,.010)
for z in [1.52,2.352]:
    box('Headboard folded edge',(0,front+.032,z),(2.51,.108,.043),steel,.011)
for s in (-1,1):
    line('Headboard tie eye',[(s*1.221,front+.031,2.339),(s*1.221,front+.031,2.405),(s*1.161,front+.031,2.405),(s*1.161,front+.031,2.347)],.011,bright)
    for z in [1.58,1.84,2.27]:bolt('Headboard rivet',(s*1.216,front-.038,z),(0,-1,0),.014)
    for y in [7.55,9.12,10.65]:
        beam('Side guard hanger',(s*1.07,y,1.33),(s*1.13,y,.47),.072,.055,steel)
    for z in [.457,.824]:
        box('Intact underrun rail',(s*1.147,9.06,z),(.063,3.62,.096),steel,.014)
    leg_y=7.03
    box('Landing leg housing',(s*.90,leg_y,1.029),(.127,.17,.63),iron,.019)
    box('Retracted jack',(s*.90,leg_y,.67),(.091,.117,.32),steel,.012)
    box('Retracted foot plate',(s*.90,leg_y,.497),(.236,.25,.035),iron,.015)
    beam('Landing leg brace',(s*.895,leg_y,.937),(s*.57,leg_y+.70,1.31),.055,.055,iron)
    line('Folding crank',( (s*.98,leg_y,1.10),(s*1.057,leg_y,1.10),(s*1.057,leg_y+.116,.997),(s*1.105,leg_y+.116,.997)),.014,steel)
for i,y in enumerate((12.43,13.72,15.01)):
    wheel_pair(y,False,False,'Trailer axle '+str(i+1))
    for s in (-1,1):
        arc_fender(s,1.22,y,.515,.590,.369,8,172,bumper,'Trailer splashguard')
for s in (-1,1):
    box('Hanging rubber mudflap',(s*1.018,15.608,.48),(.393,.03,.49),dark,.012)
    box('Rear underride post',(s*.82,15.823,.855),(.116,.103,.71),iron,.013)
    box('Tail cluster',(s*.91,15.971,1.093),(.49,.071,.112),dark,.013)
    for j,col in enumerate([red,red,amber]):
        box('Tail signal lens',(s*(.765+j*.131),16.009,1.093),(.108,.012,.081),col,.008)
box('Rear underride bumper',(0,15.94,.533),(2.35,.102,.126),steel,.023)
box('Deck rear sill',(0,rear-.026,1.40),(2.54,.085,.162),steel,.014)
rod('Compressed air reservoir',(-.37,8.32,.961),(-.37,9.23,.961),.176,bumper,32,.025)
for y in (8.46,9.09):
    rod('Air bottle retaining band',(-.37,y-.016,.961),(-.37,y+.016,.961),.179,iron,32)
# All authored component coordinates are currently in the same metre-space.
# Relocate the hinge and the vehicle origin while retaining the assembled pose.
king=V((0,king_y,1.114));trailer.location=king
for ob in trailer.children:ob.location-=king
centre=(1.46+5.82)/2
tractor.location.y-=centre
trailer.location.y-=centre
root['axles_m_from_front']=[1.46,4.56,5.82,12.43,13.72,15.01]
trailer['joint']='local Z | kingpin'

studio=bpy.data.collections.new('Review studio');scene.collection.children.link(studio)
def stage(ob):
    for c in list(ob.users_collection):c.objects.unlink(ob)
    studio.objects.link(ob);ob.parent=None
    return ob
group=root
stage(box('Studio floor',(0,4,-.051),(400,400,.10),floor,0))
def aim(ob,pt):
    ob.rotation_euler=(V(pt)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,location,energy,size,target,tint):
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=tint
    ob=bpy.data.objects.new(name,data);studio.objects.link(ob);ob.location=location;aim(ob,target)
light('Overcast key',(-4,-6,13),2150,11,(0,2,1.2),(1,.91,.80))
light('Large side fill',(8,1,7.8),1480,9,(0,3,1.4),(.87,.92,1))
light('Rear edge light',(-3,13,10),1900,8,(0,6,1),(1,.94,.83))
world=bpy.data.worlds.new('Neutral workshop daylight');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.63,.67,.70,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.51
camdata=bpy.data.cameras.new('Truck review lens');cam=bpy.data.objects.new('Front three-quarter | full flatbed',camdata)
studio.objects.link(cam);scene.camera=cam
target=V((0,3.93,1.55));cam.location=target+V((39,-30,7.55));aim(cam,target)
scene.render.engine='CYCLES';scene.cycles.samples=46;scene.cycles.use_denoising=True
scene.render.resolution_x=2172;scene.render.resolution_y=850;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG'
# Fit visible vehicle geometry while preserving the long-lens reference angle.
camdata.lens=55
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
allpoints=[];envelope=[]
for ob in coll.objects:
    if ob.type not in ('MESH','CURVE'):continue
    e=ob.evaluated_get(deps); me=e.to_mesh()
    if me.vertices:
        pts=[e.matrix_world@v.co for v in me.vertices]
        allpoints.extend([min(pts,key=lambda p:p[k]) for k in range(3)]+[max(pts,key=lambda p:p[k]) for k in range(3)])
        envelope.extend(allpoints[-6:])
    e.to_mesh_clear()
def bounds():
    co=[world_to_camera_view(scene,cam,p) for p in allpoints]
    return (min(p.x for p in co),max(p.x for p in co),min(p.y for p in co),max(p.y for p in co))
for _ in range(2):
    a,b,c,d=bounds()
    camdata.lens*=min(.944/(b-a),.87/(d-c))
    bpy.context.view_layer.update()
    a,b,c,d=bounds()
    camdata.shift_x+=(a+b)/2-.5
    camdata.shift_y+=((c+d)/2-.5)*scene.render.resolution_y/scene.render.resolution_x
    bpy.context.view_layer.update()
print('PHOTO',bounds(),'SIZE',[(min(p[k] for p in envelope),max(p[k] for p in envelope)) for k in range(3)],flush=True)
print('WHEEL PIVOTS',len([o for o in coll.objects if o.type=='EMPTY' and o.name.endswith(' wheel')]),flush=True)
assert len([o for o in coll.objects if o.type=='EMPTY' and o.name.endswith(' wheel')])==12
assert abs(min(p.z for p in envelope))<.003
assert abs((max(p.y for p in envelope)-min(p.y for p in envelope))-16)<.2
assert abs(trailer.location.y-(king_y-centre))<.0001
scene.render.filepath='//../renders/flatbed-regular-v1.png'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(BASE/'builds/flatbed-regular-v1.blend'),compress=True)
bpy.ops.render.render(write_still=True)
