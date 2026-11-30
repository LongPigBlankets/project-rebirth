"""Build editable pickup review scenes. Run with blender -b -P build_pickup.py -- regular."""
import math
import random
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parent
state = sys.argv[sys.argv.index('--') + 1]
assert state in ('regular', 'damaged', 'destroyed', 'enhanced')
proportion_pass = state == 'regular' and '--proportion-pass' in sys.argv
mockup_pass = state == 'regular' and ('--mockup-pass' in sys.argv or proportion_pass)
asset_name = 'pickup-regular-v2' if mockup_pass else 'pickup-' + state
if proportion_pass:
    asset_name = 'pickup-regular-v3'
front_pass = state == 'enhanced' and '--front-pass' in sys.argv
crew_pass = state == 'enhanced' and ('--crew-pass' in sys.argv or front_pass)
if crew_pass:
    asset_name = 'pickup-enhanced-v11' if front_pass else 'pickup-enhanced-v2'
wreck = state == 'destroyed'
hurt = state == 'damaged'
modern = state == 'enhanced'
rng = random.Random(301)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
coll = bpy.data.collections.new('Pickup | ' + state)
scene.collection.children.link(coll)
def empty(name):
    obj = bpy.data.objects.new(name, None)
    coll.objects.link(obj)
    obj.empty_display_size = .08
    return obj
root = empty('Pickup_' + state)
root['forward_blender'] = '-Y'
group = root
def setup(obj, name, mat):
    obj.name = name
    for c in list(obj.users_collection):
        if c != coll:
            c.objects.unlink(obj)
    if coll not in list(obj.users_collection):
        coll.objects.link(obj)
    obj.parent = group
    if mat:
        obj.data.materials.append(mat)
    return obj
def finish(obj, amount):
    if amount:
        mod = obj.modifiers.new('Pressed edges','BEVEL')
        mod.width = amount
        mod.segments = 3
        mod = obj.modifiers.new('Face normals','WEIGHTED_NORMAL')
        mod.keep_sharp = True
    return obj
def mesh(name, vs, fs, mat, bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vs, [], fs)
    data.update()
    obj = bpy.data.objects.new(name, data)
    return finish(setup(obj, name, mat), bevel)
def box(name, loc, dims, mat, bevel=.015, rot=None):
    x,y,z = (d/2 for d in dims)
    vs = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    obj = mesh(name,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,bevel)
    obj.location = loc
    if rot: obj.rotation_euler = rot
    return obj
def rod(name,a,b,r,mat,n=12,edge=.001):
    a,b=Vector(a),Vector(b)
    vs=[(r*math.cos(j*math.tau/n),r*math.sin(j*math.tau/n),z) for z in (0,(b-a).length) for j in range(n)]
    fs=[tuple(reversed(range(n))),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    obj=mesh(name,vs,fs,mat,edge)
    obj.location=a
    obj.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    for poly in obj.data.polygons:
        poly.use_smooth = len(poly.vertices)==4
    return obj
def line(name,pts,r,mat,closed=False):
    data=bpy.data.curves.new(name,'CURVE')
    data.dimensions='3D'
    data.resolution_u=1
    data.bevel_depth=r
    data.bevel_resolution=2
    data.use_fill_caps=True
    p=data.splines.new('POLY')
    p.points.add(len(pts)-1)
    for v,co in zip(p.points,pts): v.co=(*co,1)
    p.use_cyclic_u=closed
    return setup(bpy.data.objects.new(name,data),name,mat)
def loft(name, rings, mat, bevel=0):
    n=len(rings[0]); k=len(rings)
    fs=[tuple(reversed(range(n))),tuple(range((k-1)*n,k*n))]
    fs += [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    return mesh(name,[v for ring in rings for v in ring],fs,mat,bevel)
def slab(name, points, direction, mat, bevel=.004):
    return loft(name,[points,[tuple(Vector(v)+Vector(direction)) for v in points]],mat,bevel)
def mat(name,color,metal=0,rough=.52,palette=None,scale=5,grain=.0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    tree=m.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    if palette or grain:
        coords=tree.nodes.new('ShaderNodeTexCoord')
        coords.object=root
        noise=tree.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=scale
        noise.inputs['Detail'].default_value=5
        tree.links.new(coords.outputs['Object'],noise.inputs[0])
        if palette:
            ramp=tree.nodes.new('ShaderNodeValToRGB')
            rr=ramp.color_ramp
            for i,(val,col) in enumerate(palette):
                pt=rr.elements[i] if i<2 else rr.elements.new(val)
                pt.position=val
                pt.color=(*col,1)
            tree.links.new(noise.outputs['Fac'],ramp.inputs[0])
            tree.links.new(ramp.outputs[0],bs.inputs['Base Color'])
        if grain:
            detail=tree.nodes.new('ShaderNodeTexNoise')
            detail.inputs['Scale'].default_value=145
            tree.links.new(coords.outputs['Object'],detail.inputs[0])
            bump=tree.nodes.new('ShaderNodeBump')
            bump.inputs['Strength'].default_value=grain
            bump.inputs['Distance'].default_value=.008
            tree.links.new(detail.outputs['Fac'],bump.inputs['Height'])
            tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m
blue=(.146,.209,.262) if not modern else (.09,.145,.197)
rust=(.23,.083,.03)
paint=mat('Enamel | faded blue-grey' if not modern else 'Graphite blue metallic',blue,.48,.4 if modern else .53,
 [(0.18,(.072,.088,.103)),(.34,tuple(c*.81 for c in blue)),(.55,blue),(.80,tuple(c*1.12 for c in blue))] if not wreck else
 [(.12,(.035,.019,.012)),(.36,(.11,.035,.014)),(.50,rust),(.53,(.33,.15,.06)),(.565,(.065,.075,.079)),(.60,blue),(.84,(.19,.24,.26))],3.8 if wreck else 2.8,.28 if wreck else .13)
oxid=mat('Fractured oxide',rust,.25,.88,[(.23,(.059,.023,.011)),(.58,rust),(.77,(.37,.157,.055))],11,.55)
dark=mat('Blackened hardware',(.029,.035,.036),.64,.49)
black=mat('Graphite rubber',(.026,.028,.028),.02,.83,grain=.32)
tread=mat('Tread shoulders',(.033,.034,.033),.03,.79,grain=.28)
trim=mat('Satin charcoal trim',(.046,.049,.048),.27,.43)
steel=mat('Brushed galvanised steel',(.36,.38,.37),.8,.39,[(.18,(.14,.15,.15)),(.77,(.44,.46,.44))],10,.19)
bright=mat('Bright machined edges',(.55,.57,.54),.83,.29)
cloth=mat('Cab upholstery',(.055,.063,.065),0,.91,grain=.26)
lamp=mat('Prismatic sealed lamp',(.69,.72,.66),.46,.23)
amber=mat('Amber turn lens',(.75,.246,.031),.24,.26)
red=mat('Red stop lens',(.38,.028,.014),.18,.27)
glass=mat('Cab glazing',(.76,.84,.85),0,.085)
glass.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=1
glass.node_tree.nodes.get('Principled BSDF').inputs['IOR'].default_value=1.46
# Lower panels collect road dust. A noisy height boundary keeps wear local to the sills.
if not wreck:
    tree=paint.node_tree
    base=tree.nodes.get('Principled BSDF')
    colour=base.inputs['Base Color'].links[0].from_socket
    coords=tree.nodes.new('ShaderNodeTexCoord')
    coords.object=root
    split=tree.nodes.new('ShaderNodeSeparateXYZ')
    tree.links.new(coords.outputs['Object'],split.inputs[0])
    noise=tree.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=18
    noise.inputs['Detail'].default_value=5
    tree.links.new(coords.outputs['Object'],noise.inputs[0])
    def mathnode(op,left,right):
        node=tree.nodes.new('ShaderNodeMath')
        node.operation=op
        for idx,val in enumerate([left,right]):
            if isinstance(val,(float,int)): node.inputs[idx].default_value=val
            else: tree.links.new(val,node.inputs[idx])
        return node.outputs[0]
    grit=mathnode('MULTIPLY',noise.outputs['Fac'],.255)
    height=mathnode('SUBTRACT',split.outputs['Z'],grit)
    wear=mathnode('MULTIPLY',mathnode('SUBTRACT',.542,height),6.2 if hurt else 4.6)
    mix=tree.nodes.new('ShaderNodeMixRGB')
    tree.links.new(wear,mix.inputs[0]); tree.links.new(colour,mix.inputs[1])
    mix.inputs[2].default_value=(.162,.103,.065,1) if hurt else (.124,.103,.084,1)
    tree.links.new(mix.outputs[0],base.inputs['Base Color'])
def section(name,pts,material=paint,bevel=.015):
    # Sections run from front to rear. Outline rises from sill to shoulder.
    rings=[]
    for y,w,bottom,top in pts:
        rings.append([(-w+.04,y,bottom),(-w,y,bottom+.09),(-w,y,top-.045),(-w+.055,y,top),(w-.055,y,top),(w,y,top-.045),(w,y,bottom+.09),(w-.04,y,bottom)])
    return loft(name,rings,material,bevel)
front_axle=-1.43 if not modern else -1.61
rear_axle=-front_axle
nose=-2.27 if not modern else -2.65
tail=2.27 if not modern else 2.68
firewall=-.90 if not modern else -1.20
cabend=.30 if not modern else .77
width=.935 if not modern else .985
radius=.356 if not modern else .391
wheelz=radius
belt=1.16 if not modern else 1.28
roof=1.87 if not modern else 1.96
if mockup_pass:
    firewall = -1.00
    cabend = .39
    roof = 1.89
if proportion_pass:
    # Stations measured along the chassis, relative to the wheelbase midpoint.
    nose, firewall, cabend, tail = -2.075, -.915, .185, 2.57
if crew_pass:
    nose, firewall, cabend = -2.49, -1.22, .95
    radius = wheelz = .414
bed_extension=.66 if front_pass else 0
tail+=bed_extension
rear_axle+=bed_extension*.60
# Frame and suspension
for side in (-1,1):
    box('Box-section chassis rail',(side*.54,(tail+nose)/2,.465),(.12,tail-nose-.36,.14),dark)
    box('Cab entry tread',(side*(width+.01),(firewall+cabend)/2,.477),(.14,cabend-firewall-.04,.07),steel if not modern else dark,.022)
    for i in range(3):
        box('Step traction ridge',(side*(width-.03+i*.035),(firewall+cabend)/2,.518),(.014,cabend-firewall-.13,.009),trim,.002)
for y in (front_axle,rear_axle):
    rod('Axle housing',(-.85,y,.365),(.85,y,.365),.063,dark)
    for s in (-1,1):
        line('Leaf spring',[(s*.54,y-.42,.465),(s*.54,y-.24,.39),(s*.54,y,.336),(s*.54,y+.24,.39),(s*.54,y+.42,.465)],.024,dark)
    box('Differential',(0,y,.36),(.27,.20,.19),dark,.07)
rod('Propeller shaft',(0,front_axle,.36),(0,rear_axle,.36),.035,dark)
def revolve_x(name, xc, yc, zc, profile, material, seg=64):
    rings=[[(xc+x,yc+r*math.cos(a*math.tau/seg),zc+r*math.sin(a*math.tau/seg)) for a in range(seg)] for x,r in profile]
    vs=[p for ring in rings for p in ring]
    fs=[(k*seg+j,k*seg+(j+1)%seg,((k+1)%len(rings))*seg+(j+1)%seg,((k+1)%len(rings))*seg+j) for k in range(len(rings)) for j in range(seg)]
    ob=mesh(name,vs,fs,material)
    for f in ob.data.polygons: f.use_smooth=True
    return ob
def wheel(s,y):
    global group
    x=s*(width-.134)
    g=empty(('Front' if y<0 else 'Rear')+(' right' if s>0 else ' left')+' wheel pivot')
    g.parent=root; group=g
    bare=wreck and y<0 and s>0
    r=radius; z=wheelz
    if not bare:
        revolve_x('Moulded tyre casing',x,y,z,[(-.126,.183),(-.140,r*.74),(-.128,r*.91),(-.087,r*.977),(.087,r*.977),(.128,r*.91),(.140,r*.74),(.126,.183)],black)
        # Individual shallow chevrons grouped in one mesh per tyre.
        vs=[]; fs=[]
        for i in range(52):
            for half in (-1,1):
                base=len(vs); angle=math.tau*i/52 + (.024 if half>0 else 0)
                for rad in (r*.963,r):
                    for xx,da in [(half*.009,-.039),(half*.11,-.065),(half*.115,.010),(half*.009,.043)]:
                        vs.append((x+xx,y+rad*math.cos(angle+da),z+rad*math.sin(angle+da)))
                fs.extend([tuple(base+j for j in f) for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]])
        mesh('Chevron tyre tread',vs,fs,tread,.001)
    rim=oxid if bare else (dark if modern else steel)
    face=x+s*.145
    revolve_x('Rolled wheel rim',x,y,z,[(s*a,b) for a,b in [(-.095,.178),(-.09,.202),(.12,.20),(.144,.19),(.135,.169),(.093,.157),(.079,.119),(.093,.078),(.064,.043),(-.086,.05)]],rim)
    rod('Wheel centre disc',(x+s*.070,y,z),(x+s*.088,y,z),.159,rim,40)
    for j in range(8):
        a=j*math.tau/8
        yy=y+.137*math.cos(a); zz=z+.137*math.sin(a)
        rod('Stamped rim vent',(x+s*.089,yy,zz),(x+s*.093,yy,zz),.025,black,12)
        if modern:
            line('Alloy wheel spoke',[(x+s*.105,y+.069*math.cos(a),z+.069*math.sin(a)),(face,y+.172*math.cos(a+.16),z+.172*math.sin(a+.16))],.013,steel)
    rod('Wheel hub',(x+s*.077,y,z),(face,y,z),.065,rim,24)
    for j in range(6):
        a=j*math.tau/6
        yy=y+.079*math.cos(a); zz=z+.079*math.sin(a)
        rod('Lug nut',(x+s*.092,yy,zz),(x+s*.11,yy,zz),.012,bright,6)
    # Move the pivot to the axle while keeping geometry in place.
    centre=Vector((x,y,z))
    for ob in list(g.children): ob.location-=centre
    g.location=centre
    group=root
for y in (front_axle,rear_axle):
    for side in (-1,1): wheel(side,y)
# Pressed outer skins with genuine wheel openings. Samples are shared by the
# arch lip and the panel so the rolled edge follows the actual cutout.
bedsides={}
def skin(side,start,end,axle=None):
    sill=.51 if not modern else .555
    ar=radius+.091
    def lower(y):
        d=abs(y-axle) if axle is not None else 99
        return max(sill,wheelz+.065+math.sqrt(max(0,ar**2-d**2))) if d<ar else sill
    ys=sorted(set([start,end]+([axle+ar*math.cos(i*math.pi/32) for i in range(33) if start<axle+ar*math.cos(i*math.pi/32)<end] if axle is not None else [])))
    if (hurt or wreck) and end==firewall and side==1:
        ys=sorted(set(ys+[start+(end-start)*i/15 for i in range(1,15)]))
    rows=[]; lip=[]
    for y in ys:
        z=lower(y)
        folded=(hurt or wreck) and axle==front_axle and side==1
        d=(math.sin(16*y)*.035+math.cos(9*y)*.047) if folded else 0
        taper=max(0,(nose+.27-y)/.27)*(.105 if modern else .054)+max(0,(y-tail+.16)/.16)*.045
        w=width-taper
        top=belt + (.052 if modern and y>cabend else 0) + d
        if modern and y<firewall: top-=.105*(firewall-y)/(firewall-nose)
        if wreck and axle==front_axle: top-=.16*(firewall-y)/(firewall-nose)
        rows.append([(side*(w-.054),y,z+d),(side*(w-.020+d),y,z+.04+d),(side*(w+.008+d),y,max(z+.067,top-.255)),(side*(w+.004+d),y,top-.218),(side*(w-.018+d),y,top-.039),(side*(w-.057+d),y,top),(side*(w-.095+d),y,top-.014),(side*(w-.095),y,z+.01)])
        if axle is not None and abs(y-axle)<=ar+.00001: lip.append((side*(w-.006+d),y,z+.019+d))
    ob=loft('Pressed bedside' if start>0 else 'Cab or wing pressed skin',rows,paint,.009)
    if start>0: bedsides[side]=ob
    if lip:
        line('Rolled wheel opening',lip,.021 if modern else .013,trim if modern else (oxid if wreck else paint))
for side in (-1,1):
    skin(side,nose,firewall,front_axle)
    skin(side,firewall+.012,cabend)
    skin(side,cabend+.044,tail,rear_axle)
# True open bed with corrugated galvanised floor, inside wheel tubs and stake caps.
bedstart=cabend+.08
bedlen=tail-bedstart
bedfloor=.759 if not modern else .835
box('Load bed floor',(0,(tail+bedstart)/2,bedfloor),(2*width-.17,bedlen,.084),oxid if wreck else steel)
for i in range(16):
    box('Longitudinal press rib',((i-7.5)*.101,(tail+bedstart)/2,bedfloor+.047),(.044,bedlen-.12,.018),oxid if wreck and i%3 else steel,.007)
for y in (bedstart,tail-.038):
    gate=box('Bed headboard' if y==bedstart else 'Tailgate pressing',(0,y,(belt+bedfloor)/2),(2*width-.11,.075,belt-bedfloor+.02),paint,.026)
    for i in range(3):
        box('Tailgate swage',(0,y+(.040 if y>1 else -.04),bedfloor+.077+i*.109),(width*1.70,.014,.029),paint,.012)
box('Recessed tailgate latch',(0,tail+.004,belt-.09),(.215,.022,.057),dark,.013)
for s in (-1,1):
    box('Bed rail crown',(s*(width-.062),(tail+bedstart)/2,belt+(.052 if modern else 0)),(.085,bedlen,.03),oxid if wreck else steel,.013)
    for i in range(12):
        yy=bedstart+.075+(bedlen-.15)*i/11
        box('Bedside inner stamp',(s*(width-.101),yy,(belt+bedfloor)/2),(.027,.041,belt-bedfloor-.035),paint if modern else (oxid if wreck else steel),.01)
    pts=[(s*(width-.095),rear_axle+.443*math.cos(t*math.pi/24),bedfloor+.20*math.sin(t*math.pi/24)) for t in range(25)]
    slab('Inner wheelhouse',pts,(-s*.255,0,0),paint if modern else (oxid if wreck else steel),.024)
    for j in range(2):
        box('Rear lamp surround',(s*(width-.08),tail-.007,belt-.15-j*.125),(.13,.056,.14),trim)
        box('Rear combination lamp',(s*(width-.08),tail+.027,belt-.15-j*.125),(.108,.02,.107),red if j==0 else amber,.014)
box('Rear bumper',(0,tail+.049,.55),(width*2+.018,.142,.105),dark if modern else (oxid if wreck else steel),.028)
# Cab floor, seating, dashboard and wheel can be seen through real glazing.
box('Cab floor pan',(0,(cabend+firewall)/2,.66),(width*1.85,cabend-firewall,.14),dark)
section('Scuttle',[(firewall,width-.032,.67,belt),(firewall+.16,width-.045,.72,belt+.01)],paint)
box('Cab rear panel',(0,cabend-.032,(belt+.65)/2),(width*1.88,.071,belt-.65),paint)
seatrows=[-.35,.42] if modern else [-.12]
for yy in seatrows:
    for s in (-1,1):
        box('Seat cushion',(s*.436,yy,.87),(.53,.46,.136),cloth,.06)
        box('Seat back',(s*.436,yy+.171,1.191 if front_pass else 1.076),(.52,.127,.653 if front_pass else .433),cloth,.052,(-.13,0,0))
        box('Seat head restraint',(s*.436,yy+.18,1.613 if front_pass else 1.358),(.275,.106,.159),cloth,.041)
box('Dashboard',(0,firewall+.211,belt-.033),(width*1.74,.29,.18),trim,.05)
steer=(.432,firewall+.417,belt-.005)
line('Steering wheel',[(steer[0]+.171*math.cos(i*math.tau/40),steer[1]+.082*math.sin(i*math.tau/40),steer[2]+.15*math.sin(i*math.tau/40)) for i in range(40)],.015,black,True)
for dx in (-.14,.14): line('Steering wheel spoke',[steer,(steer[0]+dx,steer[1],steer[2])],.014,trim)
rod('Column',(.432,firewall+.18,belt-.18),steer,.045,trim)
# Greenhouse with tapered A-pillars, proper daylight openings and crowned roof.
basew=width-.061
topw=width-.169
rf=firewall+(.51 if modern else .374)
rr=cabend-.098
def sink(x,y):
    if not wreck: return 0
    return .11+.27*(1-abs(x/topw))*(.68+.32*math.cos(y*8))+.111*max(0,x/topw)+.062*math.sin(y*14+x*8)
def roofpt(x,y,z): return (x,y,z-sink(x,y))
roofrings=[]
for i in range(10):
    t=i/9; y=rf-.044+(rr-rf+.104)*t
    w=topw+.032-.034*abs(2*t-1)**4
    crown=.025*(1-abs(2*t-1)**3)
    roofrings.append([roofpt(w*f,y,roof+z+crown) for f,z in [(-1,-.078),(-1,-.033),(-.92,0),(-.52,.028),(0,.039),(.52,.028),(.92,0),(1,-.033),(1,-.078),(0,-.057)]])
loft('Folded cab roof' if wreck else 'Crowned roof skin',roofrings,paint,.014)
def pane(name,pts):
    slab(name,pts,(0,.003,0),glass,.001)
    line(name+' rubber seal',pts,.016,black,True)
aL=(-basew,firewall+.02,belt+.012); aR=(basew,firewall+.02,belt+.012)
tL=roofpt(-topw,rf,roof-.061); tR=roofpt(topw,rf,roof-.061)
if not wreck:
    pane('Laminated windshield',[aL,aR,tR,tL])
    pane('Backlight',[(-basew+.10,cabend-.024,belt+.105),(basew-.10,cabend-.024,belt+.105),roofpt(topw-.095,rr+.063,roof-.12),roofpt(-topw+.095,rr+.063,roof-.12)])
for s in (-1,1):
    a=(s*basew,firewall+.020,belt+.012)
    b=roofpt(s*topw,rf,roof-.061)
    c=roofpt(s*topw,rr+.036,roof-.061)
    d=(s*basew,cabend-.035,belt+.014)
    def at(u,v):
        bottom=Vector(a).lerp(Vector(d),u)
        top=Vector(b).lerp(Vector(c),u)
        return tuple(bottom.lerp(top,v))
    slab('A pillar',[a,b,at(.072,1),at(.059,0)],(-s*.028,0,0),paint,.01)
    slab('Rear cab pillar',[d,c,at(.84 if not modern else .923,1),at(.845 if not modern else .923,0)],(-s*.033,0,0),paint,.013)
    line('Roof drip rail',[b,c],.018,paint)
    if not wreck:
        spans=[(.062,.851)] if not modern else [(.053,.515),(.569,.924)]
        for low,high in spans:
            pts=[at(low,.06),at(high,.06),at(high,.957),at(low,.957)]
            slab('Side glazing',pts,(-s*.003,0,0),glass,.001)
            line('Window run channel',pts,.015,black,True)
        if modern:
            slab('B pillar',[at(.51,0),at(.57,0),at(.57,1),at(.51,1)],(-s*.024,0,0),trim)
    line('Window belt moulding',[a,d],.022,trim)
    doors=[(firewall+.067,cabend-.13)] if not modern else [(firewall+.071,-.13),(-.106,cabend-.108)]
    for begin,end in doors:
        x=s*(width+.006)
        line('Door shut line',[(x,begin,belt-.083),(x,begin+.048,.637),(x,begin+.106,.58),(x,end-.068,.58),(x,end,.643),(x,end,belt-.048)],.0065,black)
        box('Recessed handle cup',(x,end-.143,belt-.091),(.015,.153,.052),trim,.014)
        box('Pull handle',(s*(width+.028),end-.143,belt-.079),(.043,.136,.024),bright if not modern else paint,.009)
    yy=firewall+.215
    line('Mirror bracket',[(s*(width-.044),yy,belt+.039),(s*(width+.081),yy+.024,belt+.082)],.024,trim)
    box('Door mirror',(s*(width+.105),yy,belt+.134),(.119,.175,.117),paint if modern else trim,.032)
    box('Mirror glass',(s*(width+.105),yy+.087,belt+.134),(.103,.009,.089),steel,.015)
    if not modern:
        for k in range(5):
            p=at(.94,.19+.052*k)
            box('Cab extractor vent',p,(.022,.069,.014),trim,.003)
if not wreck:
    for xx in (-.47,.34):
        p=(xx,firewall+.012,belt+.051)
        q=(xx+.245,firewall+.067,belt+.151)
        line('Wiper crank',[p,q],.008,dark)
        line('Wiper blade',[(q[0]-.19,q[1]-.023,q[2]-.043),(q[0]+.15,q[1]+.018,q[2]+.033)],.009,black)
if hurt:
    centre=Vector((.48,firewall+.02+(rf-firewall-.02)*.25-.009,belt+.012+(roof-.061-belt-.012)*.25))
    for j in range(8):
        t=j*math.tau/8; v=Vector((math.cos(t),.48*math.sin(t),.86*math.sin(t)))
        line('Impact crack in windscreen',[centre,centre+v*.054,centre+v*(.105+.052*rng.random())+Vector((.014,0,0))],.0027,lamp)
# Bonnet, front mask, lights and cooling opening.
nosew=width-(.11 if modern else .058)
fronttop=belt-(.103 if modern else .015)
def bonnet_height(x,y):
    t=(y-nose)/(firewall-nose)
    z=fronttop+.067*t+.025*(1-(abs(x)/width)**2)
    if hurt:
        z+=max(0,x/width)*(.068*math.sin(y*13)+.029*math.cos(y*26))+.048*(x/width)**2
    if modern: z+=.034*math.exp(-((abs(x)/width-.63)/.13)**2)
    return z
if not wreck:
    rows=[]
    for i in range(13):
        t=i/12; y=nose+.023+(firewall-nose-.04)*t
        w=nosew-.005+.047*min(1,3*t)
        xs=[w*f for f in (-1,-.92,-.72,-.62,-.48,0,.48,.62,.72,.92,1)]
        rows.append([(x,y,bonnet_height(x,y)) for x in xs]+[(w,y,bonnet_height(w,y)-.04),(-w,y,bonnet_height(-w,y)-.04)])
    loft('Sculpted bonnet pressing',rows,paint,.011)
    for s in (-1,1):
        line('Bonnet edge seam',[(r[0 if s<0 else 10][0],r[0][1],r[0 if s<0 else 10][2]-.017) for r in rows],.0065,black)
else:
    box('Engine bay shadow',(0,(nose+firewall)/2,.669),(1.57,firewall-nose,.12),dark)
    box('Powertrain casting',(.03,front_axle,.857),(.51,.68,.32),dark,.064)
    box('Ribbed rocker cover',(.04,front_axle,.998),(.37,.52,.094),steel,.039)
    for i in range(7): box('Casting rib',(.04,front_axle-.223+i*.072,1.052),(.284,.022,.013),dark,.005)
    box('Battery case',(.628,firewall-.25,.859),(.23,.301,.224),trim)
    rod('Air cleaner canister',(-.33,front_axle,.875),(-.33,front_axle,1.015),.18,oxid,36)
    for i in range(4):
        line('Engine bay hose',[(-.28+i*.16,front_axle-.24,.93),(-.264+i*.16,front_axle-.37,1.03),(-.28+i*.15,nose+.22,.88)],.018,black)
    box('Exposed radiator',(0,nose+.162,.84),(1.21,.107,.308),dark)
    for i in range(27): box('Radiator corrugation',((i-13)*.042,nose+.098,.835),(.014,.02,.267),steel,.002)
    line('Bent radiator top rail',[(-.81,nose+.15,.963),(-.36,nose+.12,.982),(.17,nose+.21,.869),(.79,nose+.12,.945)],.027,oxid)
facez=fronttop-.174-(.15 if wreck else 0)
if modern:
    # A hexagonal grille and swept lenses give the crew cab its later model year.
    shape=[(-.73,.09),(-.64,.147),(.64,.147),(.73,.09),(.57,-.13),(-.57,-.13)]
    outline=[(x,nose-.02,facez+z) for x,z in shape]
    slab('Hexagonal grille aperture',outline,(0,.078,0),black,.018)
    line('Grille perimeter',outline,.023,steel,True)
    for i in range(3):
        box('Grille blade',(0,nose-.044,facez-.07+i*.074),(1.12+i*.064,.035,.021),dark if i==1 else steel,.01)
    box('Unbadged grille centre',(0,nose-.062,facez+.027),(.19,.032,.078),trim,.026)
else:
    section('Stamped front header',[(nose-.015,nosew,.73-(.105 if wreck else 0),fronttop-(.17 if wreck else 0)),(nose+.079,nosew+.012,.70,fronttop-(.16 if wreck else 0))],paint)
    box('Inset radiator grille',(0,nose-.044,facez),(.99,.063,.252),black,.014)
    for k in range(13):
        box('Grille fin',((k-6)*.073,nose-.082,facez),(.013,.02,.219),dark,.003)
    for k in range(4):
        line('Horizontal grille bar',[(-.511,nose-.09,facez-.126+k*.079),(0,nose-.092,facez-.126+k*.079-(.063 if wreck else 0)),(.511,nose-.09,facez-.126+k*.079)],.011,steel if k in (0,3) else trim)
for s in (-1,1):
    if modern:
        pts=[(s*x,y,z+facez) for x,y,z in [(.60,nose-.032,.12),(.904,nose+.037,.174),(.966,nose+.26,.167),(.929,nose+.207,.082),(.751,nose-.026,-.005)]]
        slab('Swept headlamp housing',pts,(0,.025,-.018),trim,.012)
        line('Daytime light guide',pts[:3],.014,lamp)
        line('Lower headlamp reflector',[pts[-1],pts[-2],pts[2]],.013,bright)
        for j in range(2): box('Projector lens',(s*(.772+.075*j),nose+.017+j*.012,facez+.087),(.071,.051,.075),lamp,.024)
    else:
        lx=s*.695
        dz=-.061 if (hurt or wreck) and s>0 else 0
        box('Sealed beam bezel',(lx,nose-.055,facez+dz),(.302,.08,.263),steel,.023)
        box('Headlight gasket',(lx,nose-.099,facez+.022+dz),(.253,.022,.168),black,.014)
        box('Headlamp lens',(lx,nose-.116,facez+.022+dz),(.218,.033,.136),lamp,.021)
        for j in range(7): box('Fluted lamp glass',(lx+(j-3)*.026,nose-.135,facez+.024+dz),(.006,.006,.107),bright,.002)
        box('Turn indicator',(lx,nose-.107,facez-.105+dz),(.208,.028,.045),amber,.008)
bumperz=.563 if not modern else .672
bsections=[]
for x in (-width,-width+.081,-.59,-.16,.24,.63,width-.08,width):
    t=abs(x)/width
    y=nose-.109+.098*t**5
    z=bumperz-(.127 if wreck else .058 if hurt else 0)*((x/width+1)/2)**1.5
    bsections.append([(x,y,z-.053),(x,y-.025,z+.04),(x,y+.004,z+.094),(x,y+.127,z+.086),(x,y+.13,z-.048)])
loft('Wraparound bumper',bsections,trim if modern else (oxid if wreck else steel),.019)
if modern:
    box('Lower air intake',(0,nose-.065,.792),(1.43,.068,.19),trim,.046)
    box('Skid trim',(0,nose-.126,.647),(1.18,.044,.096),steel,.022)
    for s in (-1,1):
        box('Front bumper corner',(s*.801,nose+.043,.815),(.245,.32,.208),paint,.058)
        box('Fog lamp',(s*.803,nose-.123,.817),(.107,.019,.072),lamp,.019)
else:
    box('Cab fuel access plate',(width+.006,cabend+.312,belt-.139),(.017,.222,.17),steel if not wreck else oxid,.018)
if hurt:
    for s in (-1,1):
        box('Riveted bedside repair',(s*(width+.008),tail-.273,belt-.194),(.023,.448,.243),steel,.01)
        for dy in (-.183,.183):
            for dz in (-.09,.09):
                rod('Patch rivet',(s*(width+.018),tail-.273+dy,belt-.194+dz),(s*(width+.029),tail-.273+dy,belt-.194+dz),.011,dark)
if wreck:
    # Drill the skins, leave a ragged bare-metal lip and retain a dark interior.
    def cut_puncture(panel,a,b,r):
        cutter=rod('Puncture tool',a,b,r,None,13,0)
        for obj in (panel,cutter):
            bm=bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(obj.data)
            bm.free()
        bpy.context.view_layer.update()
        mod=panel.modifiers.new('Perforation','BOOLEAN')
        mod.operation='DIFFERENCE'
        mod.object=cutter
        bpy.context.view_layer.objects.active=panel
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
    for sy in (-1,1):
        for yy,zz,r in [(.65,.83,.045),(.83,.948,.035),(1.16,1.065,.043),(1.86,1.039,.044),(2.034,.899,.037)]:
            cut_puncture(bedsides[sy],(sy*(width-.16),yy,zz),(sy*(width+.096),yy,zz),r)
            xx=width-(.007 if zz<1 else .011)
            pts=[(sy*xx,yy+r*math.cos(j*math.tau/13),zz+r*math.sin(j*math.tau/13)) for j in range(13)]
            line('Exposed puncture lip',pts,.004,oxid,True)
            rod('Dark interior behind perforation',(sy*(width-.146),yy,zz),(sy*(width-.14),yy,zz),r*1.24,black,16)
    for xx,zz in [(.61,.987),(.43,1.04),(-.36,.975)]:
        cut_puncture(gate,(xx,tail-.14,zz),(xx,tail+.08,zz),.034)
    # Set the chassis nose-down while the surviving front tyre has collapsed.
    slope=.051
    for ob in list(root.children):
        if 'wheel pivot' in ob.name:
            if ob.location.y<0:
                if ob.location.x>0: ob.location.z=.202
                else:
                    ob.scale.z=.69; ob.location.z=wheelz*.69
            continue
        ob.matrix_local=Matrix.Translation((0,0,-rear_axle*slope)) @ Matrix.Rotation(slope,4,'X') @ ob.matrix_basis
    for i in range(13):
        x=rng.uniform(.38,1.07); y=rng.uniform(nose-.27,front_axle-.14)
        ob=slab('Detached bodywork flake',[(x,y,.012),(x+.045,y-.018,.019),(x+.106,y+.028,.008),(x+.043,y+.063,.017)],(0,0,.006),oxid)
    box('Fallen grille remnant',(.58,nose-.259,.029),(.285,.121,.029),trim,.006,(.04,0,.21))
if modern:
    oak=mat('Freight case plywood',(.30,.17,.072),.03,.67,[(.23,(.16,.084,.034)),(.75,(.37,.231,.111))],8,.3)
    canvas=mat('Olive canvas',(.121,.127,.073),.015,.92,grain=.48)
    strap=mat('Faded ochre webbing',(.40,.258,.105),0,.82,grain=.3)
    racktop=2.032
    for s in (-1,1):
        for yy in (bedstart+.06,(bedstart+tail)/2,tail-.082):
            box('Rack upright',(s*.899,yy,(belt+racktop)/2),(.055,.058,racktop-belt),dark,.01)
            box('Rack foot',(s*.899,yy,belt+.064),(.111,.111,.045),steel)
        for zz in (1.45,1.68,racktop-.018):
            box('Cargo rack side rail',(s*.899,(tail+bedstart)/2,zz),(.055,bedlen-.062,.053),dark,.012)
        for yy in (bedstart+.46,tail-.50):
            box('Side locker',(s*(width+.04),yy,1.178),(.16,.73,.227),steel,.028)
            box('Locker lid',(s*(width+.044),yy,1.299),(.177,.755,.029),trim,.01)
            for dy in (-.241,.241):
                box('Locker clasp',(s*(width+.126),yy+dy,1.225),(.016,.054,.069),bright,.004)
    for yy in (bedstart+.06,tail-.082):
        for zz in (1.45,racktop-.018):
            box('End cross rail',(0,yy,zz),(1.82,.055,.053),dark)
    for i,(xx,yy,z,dx,dy,dz) in enumerate([(-.355,1.43,1.19,.69,.88,.62),(.38,1.47,1.2,.69,.91,.64),(0,2.18,1.18,1.45,.60,.62),(.25,1.43,1.71,.90,.83,.39)]):
        box('Stacked supply chest',(xx,yy,z),(dx,dy,dz),oak,.029)
        box('Crate lid lip',(xx,yy,z+dz/2-.023),(dx+.015,dy+.014,.049),oak,.01)
        for sign in (-1,1):
            yb=yy+dy*.328*sign
            line('Chest band',[(xx-dx*.5-.004,yb,z-dz/2+.01),(xx-dx*.5-.004,yb,z+dz/2+.005),(xx+dx*.5+.004,yb,z+dz/2+.005),(xx+dx*.5+.004,yb,z-dz/2+.01)],.016,trim)
    cargo=[]
    for i in range(13):
        yy=1.794+i*.062
        factor=.91+.077*math.sin(i*2.1)
        cargo.append([(xx*factor,yy,zz+.021*math.cos(i*1.9+xx*3)) for xx,zz in [(-.69,1.55),(-.72,1.82),(-.61,1.99),(-.32,2.063),(.23,2.066),(.59,2.015),(.71,1.88),(.69,1.55)]])
    loft('Canvas-wrapped load',cargo,canvas,.033)
    for j in (2,9):
        ring=cargo[j]
        pts=[(-.84,ring[0][1],1.413)]+[(x*1.022,y,z+.019) for x,y,z in ring[1:-1]]+[(.84,ring[0][1],1.413)]
        loft('Tiedown webbing',[[(x,y,z),(x,y+.046,z),(x,y+.046,z+.007),(x,y,z+.007)] for x,y,z in pts],strap,.002)
    # Single exterior game prop, with an opaque shell and fixed display pose.
    for xx in (-.42,.42):
        box('Roof accessory runner',(xx,-.114,roof+.061),(.07,.75,.048),dark)
    box('Roof pod plinth',(0,-.119,roof+.112),(.62,.54,.094),trim,.031)
    rod('Pod base',(0,-.12,roof+.144),(0,-.12,roof+.228),.20,dark,32)
    section('Roof weapon exterior',[(-.43,.16,roof+.265,roof+.399),(-.31,.237,roof+.21,roof+.486),(.082,.228,roof+.236,roof+.477),(.163,.166,roof+.28,roof+.426)],dark,.038)
    rod('Short barrel silhouette',(.055,-.381,roof+.334),(.055,-.841,roof+.334),.032,dark,16)
    box('Optic window',(-.084,-.43,roof+.346),(.084,.022,.061),glass,.013)
# Place chips and salt scuffs in the wheel spray zone, with a narrow worn edge at the bed lip.
scuff=mat('Primer at stone chips',(.172,.159,.138),.39,.71)
for sy in (-1,1):
    for axle in (front_axle,rear_axle):
        if not wreck:
            box('Rear splash flap',(sy*(width-.15),axle+radius+.12,.455),(.23,.031,.253),black,.008)
    for k in range(0 if wreck else 62 if hurt else 27 if not modern else 16):
        yy=rng.uniform(firewall+.13,cabend-.05) if k%2 else rng.uniform(cabend+.15,rear_axle-radius-.08)
        zz=rng.uniform(.568,.717)
        x=sy*(width-.020+.028*min(1,(zz-.55)/.326))
        slab('Local sill chip',[(x,yy,zz),(x,yy+rng.uniform(.018,.069),zz+.005),(x,yy+.011,zz+.009)],(sy*.001,0,0),oxid if hurt and k%4==0 else scuff,.0001)
    if hurt:
        for k in range(13):
            yy=rng.uniform(nose+.16,firewall-.16); zz=belt-.041+rng.uniform(-.024,.034)
            xx=sy*(width-.005+(.035*math.sin(16*yy)+.047*math.cos(9*yy) if sy==1 else 0))
            line('Crease abrasion',[(xx,yy,zz),(xx,yy+.026,zz+.014),(xx-.002,yy+.054,zz+.016)],.003,scuff)
if modern:
    section('Sculpted nose fascia',[(nose+.008,nosew-.009,.742,fronttop-.012),(nose+.104,nosew+.035,.718,fronttop+.012),(nose+.259,width-.013,.719,fronttop+.023)],paint,.025)
    for sy in (-1,1):
        # The faceted lens follows the front corner into the wing.
        outline=[(sy*x,y,z) for x,y,z in [(.634,nose-.051,1.155),(.863,nose-.014,1.174),(.958,nose+.136,1.185),(.954,nose+.166,1.126),(.856,nose-.009,1.055),(.733,nose-.047,1.047)]]
        slab('Headlight dark recess',outline,(0,.02,0),black,.008)
        q=[(x,y-.011,z) for x,y,z in outline]
        line('Bright headlamp perimeter',q,.008,bright,True)
        for j in range(2):
            box('Projector reflector',(sy*(.759+.075*j),nose-.055+j*.014,1.112),(.066,.025,.056),lamp,.018)
        line('Headlight brow',[q[0],q[1],q[2]],.014,lamp)
        line('Side indicator',[q[2],q[3]],.014,amber)
    for sy in (-1,1):
        for yy in (bedstart+.06,tail-.082):
            slab('Rack gusset',[(sy*.91,yy,1.40),(sy*.91,yy+(.095 if yy<2 else -.095),1.40),(sy*.91,yy,1.55)],(sy*.014,0,0),steel,.007)
# Inner fender liners close the sightline through each wheel arch.
for sy in (-1,1):
    for axle in (front_axle,rear_axle):
        if wreck and axle==front_axle: continue
        profile=[(sy*(width-.05),axle+.458*math.cos(j*math.pi/32),wheelz+.065+.458*math.sin(j*math.pi/32)) for j in range(33)]
        inner=[(sy*(width-.36),y,z) for x,y,z in profile]
        mesh('Inner arch liner',profile+inner,[(j,j+1,j+34,j+33) for j in range(32)],black)
        slab('Inboard splash shield',inner,(-sy*.015,0,0),trim,.003)
if not modern and not wreck:
    box('Front lower valance',(0,nose+.012,.693),(1.71,.087,.149),paint,.028)
    box('Lower cooling slot',(0,nose-.037,.69),(1.05,.022,.054),black,.016)
if mockup_pass:
    # The refinement uses the same vehicle coordinates and modelling primitives.
    import runpy
    runpy.run_path(str(ROOT / 'refine_regular.py'), init_globals=globals())
if proportion_pass:
    runpy.run_path(str(ROOT / 'regular_proportions.py'), init_globals=globals())
if crew_pass:
    import runpy
    runpy.run_path(str(ROOT / 'refine_enhanced.py'), init_globals=globals())
# Consistent outward normals matter especially on refractive closed glass.
for ob in coll.objects:
    if ob.type=='MESH':
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(ob.data)
        bm.free()
# Review studio stays in a separate collection for convenient asset selection.
studio=bpy.data.collections.new('Review studio')
scene.collection.children.link(studio)
def studio_obj(ob):
    for cc in list(ob.users_collection): cc.objects.unlink(ob)
    studio.objects.link(ob)
    ob.parent=None
    return ob
floor=mat('Studio warm grey',(.28,.26,.24),0,.92)
studio_obj(box('Ground',(0,0,-.072),(200,200,.14),floor,.0))
def aim(obj,pt):
    obj.rotation_euler=(Vector(pt)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(name,loc,power,size,target):
    data=bpy.data.lights.new(name,'AREA'); data.energy=power; data.shape='DISK'; data.size=size
    obj=bpy.data.objects.new(name,data); studio.objects.link(obj); obj.location=loc; aim(obj,target)
light('Overcast key',(-3.1,-4.5,7.4),820,5.3,(0,0,.72))
light('Long side reflection',(4.8,.2,5.7),690,5.0,(0,0,.9))
light('Rim skylight',(-2,4,5),900,4.8,(0,0,.7))
world=bpy.data.worlds.new('Soft daylight'); world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.67,.72,.80,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.42
scene.world=world
data=bpy.data.cameras.new('Review lens')
cam=bpy.data.objects.new('Front three-quarter',data)
studio.objects.link(cam)
target=(0,0,1.02)
cam.location=(6.4,-5.0,3.83); aim(cam,target)
data.type='ORTHO'; data.ortho_scale=6.65; scene.camera=cam
if mockup_pass or crew_pass:
    target=(0,-.02,.94)
    cam.location=(17.0,-15.05,5.70)
    aim(cam,target)
    data.type='PERSP'
    data.lens=160
    bpy.data.lights['Long side reflection'].energy=510
    light('Soft headlamp reflection',(0,-5.6,2.7),135,3.1,(0,nose,.93))
    floorbs=floor.node_tree.nodes.get('Principled BSDF')
    floorbs.inputs['Base Color'].default_value=(.30,.262,.25,1)
    floorbs.inputs['Emission Color'].default_value=(.28,.238,.219,1)
    floorbs.inputs['Emission Strength'].default_value=.34
    bpy.data.lights['Rim skylight'].energy=630
    world.node_tree.nodes['Background'].inputs[1].default_value=.32
if proportion_pass:
    # Match the reference's near-side axle spacing and view down into the box.
    target=(0,.245,.955)
    cam.location=Vector(target)+Vector((25.7,-18.1,7.45))
    aim(cam,target)
    cam.rotation_euler.rotate_axis('Z',-.032)
    data.lens=226.5
    data.shift_x=-.003
    data.shift_y=-.033
if crew_pass:
    target=(0,.04,1.24)
    cam.location=Vector(target)+Vector((21.2,-15.2,5.75))
    aim(cam,target)
    data.lens=163
if front_pass:
    target=(0,-.08+bed_extension*.37,1.20)
    cam.location=Vector(target)+Vector((11.,-8.75,2.39))
    aim(cam,target)
    data.lens=79
    # Keep the studio disks out of transmission rays through the cab. A softer
    # specular fill still describes the bonnet and the curved side windows.
    for studio_light in studio.objects:
        if studio_light.type=='LIGHT':
            studio_light.visible_glossy=False
            studio_light.visible_transmission=False
            studio_light.data.specular_factor=.24
    # A curved studio sweep keeps the horizon out of the low review view.
    away=Vector((-11.,8.75,0)).normalized()
    side=Vector((away.y,-away.x,0))
    vertices=[]
    for j in range(33):
        angle=j*math.pi/64
        pos=away*(7+5*math.sin(angle))+Vector((0,0,-.003+5*(1-math.cos(angle))))
        vertices.extend([pos-side*30,pos+side*30])
    vertices.extend([away*12-side*30+Vector((0,0,20)),away*12+side*30+Vector((0,0,20))])
    sweep=studio_obj(mesh('Studio sweep',vertices,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(33)],floor))
    for face in sweep.data.polygons: face.use_smooth=True
scene.render.engine='CYCLES'; scene.cycles.samples=18
scene.cycles.use_denoising=True
scene.render.resolution_x=1152; scene.render.resolution_y=768; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
if mockup_pass or crew_pass:
    scene.cycles.samples=64
    scene.render.resolution_x=1536
    scene.render.resolution_y=1024
scene.render.filepath='//../renders/'+asset_name+'.png'
bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT')
root.select_set(True); bpy.context.view_layer.objects.active=root
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'builds'/(asset_name+'.blend')))
scene.render.filepath=str(ROOT/'renders'/(asset_name+'.png'))
bpy.ops.render.render(write_still=True)

if proportion_pass:
    data.type='ORTHO'
    data.ortho_scale=5.66
    data.shift_x=data.shift_y=0
    bpy.data.objects["Ground"].hide_render=True
    cam.location=(8,.245,1.0)
    aim(cam,(0,.245,1.0))
    scene.render.filepath=str(ROOT/'renders'/'pickup-regular-v3-side.png')
    bpy.ops.render.render(write_still=True)

if wreck:
    cam.location=(4.1,6.2,3.29)
    aim(cam,(0,.26,.90))
    scene.render.filepath=str(ROOT/'renders'/'pickup-destroyed-rear.png')
    bpy.ops.render.render(write_still=True)
