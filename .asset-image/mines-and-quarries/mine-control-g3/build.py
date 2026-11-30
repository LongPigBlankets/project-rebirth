"""Build the shared Mine Control G3 and its flat and sloping review sites in metres."""
from pathlib import Path
import ast
import json
import math
import random
import bpy
from mathutils import Vector, noise

base=Path(__file__).resolve().parent
g2=base.parent/'mine-control-g2'/'build.py'
g1=base.parent/'mine-control-g1'/'build.py'
repo=base.parents[2]
rng=random.Random(533)
bpy.ops.wm.read_factory_settings(use_empty=True)
flat=bpy.context.scene
flat.name='01 Flat ground'
hill=bpy.data.scenes.new('02 Hillside')
for scene in (flat,hill):scene.unit_settings.system='METRIC'

def reuse(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','empty setup finish mesh box rod line slab loft')
reuse(g1,'collection material textured')
reuse(g2,'surface section')
structure=collection('Mine Control G3 | radio exchange and dispatch',flat,hill)
structure.asset_mark()
structure.asset_data.description='15 m × 15 m TL3 mine radio and crew dispatch station'
coll=structure
group=empty('Mine Control G3');root=group
steel=surface('Gunmetal rolled structural steel',[(.045,.050,.050),(.095,.112,.107),(.19,.137,.091)],6,.62,.56)
zinc=surface('Weathered galvanised fittings',[(.16,.18,.17),(.33,.36,.34),(.49,.46,.40)],5,.68,.55)
mortar=surface('Lime grey mortar',[(.17,.16,.14),(.34,.33,.30)])
concrete=surface('Bush hammered concrete',[(.16,.16,.145),(.29,.29,.26),(.41,.405,.36)],9)
blocks=[surface('Dense block '+str(i),[tuple(v*k for v in c) for c in ((.19,.185,.167),(.32,.30,.26),(.42,.40,.35))],8) for i,k in enumerate((.82,.94,1.04,1.15))]
bricks=[surface('Reused brick '+str(i),[tuple(v*k for v in c) for c in ((.16,.050,.027),(.32,.118,.061),(.48,.23,.128))],8) for i,k in enumerate((.81,.95,1.10,1.2))]
paint=[surface('Recovered sheet '+str(i),[(.12,.074,.043),(.18,.178,.119),c,tuple(v*1.22 for v in c)],2,.40,.66,(2,2,.30)) for i,c in enumerate(((.23,.28,.18),(.27,.32,.232),(.18,.235,.159),(.26,.30,.236)))]
blue=surface('Dispatch sill | petrol enamel',[(.075,.095,.10),(.14,.23,.231),(.25,.32,.29)],3,.40)
green=paint[1]; cream=material('Aged instrument enamel',(.71,.61,.41))
black=material('Bakelite and cable jackets',(.027,.032,.03),.51)
rubber=material('Lead sheath and cable ties',(.064,.067,.055),.68,.12)
timbermat=surface('Waxed dispatch counter',[(.12,.066,.028),(.30,.18,.08),(.42,.28,.14)],3,axes=(.5,7,7))
glass=material('Factory glazing',(.57,.69,.73),.16,.10)
gt=glass.node_tree;mix=gt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.04
gt.links.new(gt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
gt.links.new(gt.nodes['Principled BSDF'].outputs[0],mix.inputs[2]);gt.links.new(mix.outputs[0],gt.nodes['Material Output'].inputs[0])
amber=material('Lit amber signal glass',(.95,.49,.092),.24,.08)
bs=amber.node_tree.nodes['Principled BSDF'];bs.inputs['Emission Color'].default_value=(1,.49,.105,1);bs.inputs['Emission Strength'].default_value=1.8
dark_amber=material('Unlit honey signal glass',(.34,.17,.041),.29,.12)
roof_mats=[surface('Galvanised sheet '+str(i),[(.11,.105,.084),c,tuple(k*1.35 for k in c)],3,.53,.63,(.7,1.8,.7)) for i,c in enumerate(((.30,.32,.31),(.36,.37,.35),(.21,.25,.25),(.31,.30,.26)))]
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
reuse(g2,'girder masonry rail window door sheetwall light camera bounds paving')
def label(word,x,y,z,size,mat=cream):
    data=bpy.data.curves.new(word,'FONT');data.body=word;data.align_x='CENTER';data.align_y='CENTER';data.size=size
    ob=setup(bpy.data.objects.new(word,data),'Enamel lettering | '+word,mat);ob.location=(x,y,z);ob.rotation_euler.x=math.pi/2
def bolt(x,y,z,r=.036):
    rod('Hex head',(x,y+.005,z),(x,y-.025,z),r,zinc,6)
def path(name,pts,r,mat,rounding=.12):
    pts=[Vector(p) for p in pts];out=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        d=min(rounding,(b-a).length*.44,(c-b).length*.44)
        t1=b+(a-b).normalized()*d;t2=b+(c-b).normalized()*d
        for j in range(9):
            t=j/8;out.append((1-t)**2*t1+2*t*(1-t)*b+t*t*t2)
    out.append(pts[-1]);return line(name,out,r,mat)

section('01 | Bonded piers, steel frame and floors')
level=.18;storey=3.23
west,divide,east=-6.15,-.45,6.05
front,wing_front,back=-3.65,-3.98,4.53
window_centre=(west+divide)/2
window_half_width=3.05/2
walk_z=7.26
def frame(axis,v,a,b,z):
    along=axis=='X'
    for dz,h,w in [(-.115,.04,.38),(0,.19,.15),(.115,.04,.38)]:
        loc=((a+b)/2,v,z+dz) if along else (v,(a+b)/2,z+dz)
        size=(b-a,w,h) if along else (w,b-a,h)
        box('Mill beam and rolled flange',loc,size,steel,.006)
    if along and v<0:
        for x in (a+.20,b-.20):
            box('Bolted web plate',(x,v-.09,z),(.31,.04,.19),steel)
            for xx in (-.09,.09):bolt(x+xx,v-.12,z,.027)
def pier(x,y,z0,z1):
    masonry('Bonded red brick pier','X',y,x-.255,x+.255,z0,z1-.10,.51,bricks,.255,.124)
    box('Cast bearing pad',(x,y,z1-.05),(.59,.59,.10),concrete,.007)
def slab_rect(x0,x1,y0,y1,z,thick=.18):
    box('Floor slab',((x0+x1)/2,(y0+y1)/2,z-thick/2),(x1-x0,y1-y0,thick),concrete,.008)

def wall(axis,v,a,b,z0,z1,finish):
    if z1-z0<.045 or b-a<.02:return
    if finish=='block':masonry('Rock-face block',axis,v,a,b,z0,z1,.20,blocks,.58,.244)
    else:sheetwall(axis,v,a,b,z0,z1)
def bay(axis,v,a,b,z,h,opening,finish):
    lo,hi,sill,head=opening
    wall(axis,v,a,lo,z,z+h,finish);wall(axis,v,hi,b,z,z+h,finish)
    wall(axis,v,lo,hi,z,z+sill,finish);wall(axis,v,lo,hi,z+head,z+h,finish)
    window(axis,v,lo,hi,z+sill,z+head,max(2,round((hi-lo)/.69)),3)
# Tower stairwell stays open through the two upper slabs. Its flights reverse at each landing.
for n in range(3):
    z=level+n*storey
    if n==0:slab_rect(west-.31,divide+.29,front-.32,back+.29,z)
    else:
        for xa,xb,ya,yb in [(west-.31,-5.89,front-.32,back+.29),(-3.13,divide+.29,front-.32,back+.29),(-5.89,-3.13,front-.32,-.93),(-5.89,-3.13,2.89,back+.29)]:
            slab_rect(xa,xb,ya,yb,z)
    high=z+storey-.45
    for x in (west,divide):
        for y in (front,back):pier(x,y,z,high)
        frame('Y',x,front+.19,back-.19,high+.135)
    for y in (front,back):frame('X',y,west-.29,divide+.29,high+.135)
    bay('X',front,west+.255,divide-.255,z,high-z,(window_centre-window_half_width,window_centre+window_half_width,.72,2.43),'block')
    bay('Y',west,front+.255,back-.255,z,high-z,(-1.2,1.82,.95,2.26),'block')
    wall('X',back,west+.255,divide-.255,z,high,'metal')
    if n==2:
        # A real service door from the radio block onto the level roof catwalk.
        wall('Y',divide,front+.255,.72,z,high,'metal');wall('Y',divide,1.88,back-.255,z,high,'metal')
        wall('Y',divide,.72,1.88,z,7.26,'metal');wall('Y',divide,.72,1.88,9.36,high,'metal')
        for y in (.75,1.85):
            box('Balcony door jamb',(divide+.026,y,8.31),(.16,.06,2.10),zinc,.005)
        box('Balcony door head',(divide+.026,1.30,9.34),(.16,1.16,.05),zinc,.005)
        box('Flush weather sill',(divide+.048,1.30,walk_z-.025),(.20,1.16,.05),zinc,.004)
        # Hinged at the front jamb and held open along the inside of the guard.
        frame_group=group
        leaf=empty('Balcony door | working hinge')
        leaf.parent=group
        leaf.location=(divide+.097,.79,walk_z+.012)
        leaf.rotation_euler.z=math.radians(-78)
        group=leaf
        ochre=surface('Reclaimed ochre access door',[(.19,.090,.028),(.39,.235,.088),(.54,.388,.165)],4,.31)
        for lo,hi in [(0,.99),(1.76,2.04)]:
            box('Door skin',(0,.50,(lo+hi)/2),(.058,1.,hi-lo),ochre,.008)
        for y in (.075,.925):
            box('Glazing stile',(0,y,1.375),(.058,.15,.77),ochre,.005)
        window('Y',0,.15,.85,1.0,1.75,1,1)
        for z in (.22,1.79):
            rod('Service door hinge',(0,.0,z),(0,.0,z+.13),.032,steel,12)
        for x in (-.064,.064):
            box('Lever backplate',(x,.85,.90),(.024,.06,.18),steel,.008)
            box('Lever handle',(x*1.48,.79,.92),(.075,.16,.033),zinc,.009)
        group=frame_group
    else:
        for ya,yb in [(front+.255,.78),(2.15,back-.255)]:wall('Y',divide,ya,yb,z,high,'metal')
        wall('Y',divide,.78,2.15,z+2.28,high,'metal')
    if n<2:
        slab_rect(divide+.29,east+.30,wing_front-.30,back+.29,z)
        for x in (divide+.36,east):
            for y in (wing_front,back):pier(x,y,z,high)
        for y in (wing_front,back):frame('X',y,divide+.08,east+.29,high+.135)
        frame('Y',east,wing_front+.19,back-.19,high+.135)
        wall('X',back,divide+.62,east-.255,z,high,'metal')
        bay('Y',east,wing_front+.255,back-.255,z,high-z,(-3.16,.24,.80,2.41),'metal')
        if n==1:
            bay('X',wing_front,divide+.62,east-.255,z,high-z,(.52,5.63,.70,2.50),'metal')
            box('Dispatch bay enamel apron',(3.08,wing_front-.052,z+.32),(5.12,.085,.50),blue)
        else:
            for a,b in [(.17,1.19),(2.39,2.82),(4.66,5.795)]:wall('X',wing_front,a,b,z,high,'metal')
            wall('X',wing_front,1.19,2.39,z+2.26,high,'metal');door(1.79,wing_front,z,1.10,2.17)
            wall('X',wing_front,2.82,4.66,z,z+1.04,'block')
            wall('X',wing_front,2.82,4.66,z+2.29,high,'metal')
            box('Crew hatch sill',(3.74,-4.04,z+1.09),(2.02,.54,.10),timbermat)
            box('Hatch header',(3.74,-4.03,z+2.25),(1.91,.17,.08),steel)
            for x in (2.82,4.66):box('Hatch jamb',(x,-4.02,z+1.66),(.07,.15,1.13),steel)
# Two parallel nine-riser flights per storey with a shared half landing at the back.
for n in range(2):
    z=level+n*storey
    slab_rect(-5.89,-3.13,1.66,2.89,z+storey/2,.12)
    for i,(xa,ya,yb) in enumerate([(-5.20,-.93,1.66),(-3.82,1.66,-.93)]):
        start_z=z+i*storey/2
        for j in range(9):
            y=ya+(yb-ya)*(j+.5)/9;top=start_z+(j+1)*storey/18
            box('Interior stair tread',(xa,y,top-.044),(1.35,abs(yb-ya)/9+.002,.088),timbermat,.006)
            if j in (0,4,8):box('Interior handrail stanchion',(xa-.61,y,top+.45),(.046,.046,.90),steel)
        for x in (xa-.61,xa+.61):
            girder('Stair stringer',(x,ya,start_z+.02),(x,yb,start_z+storey/2-.04),.08,.15)
        girder('Stair handrail',(xa-.61,ya,start_z+1.00),(xa-.61,yb,start_z+storey/2+.90),.054,.058)
# Ring courses close the wall heads and tie the shallow roofs to the main frames.
slab_rect(west-.29,divide+.29,front-.29,back+.29,9.91,.22)
slab_rect(divide+.29,east+.29,wing_front-.29,back+.29,6.67,.21)
section('02 | Ribbed roofs, flashings and inspection deck')
def hiproof(name,x0,x1,y0,y1,eave,pitch):
    # Each face is sheeted from eave to ridge. Clip the ribbed sheets at the hip lines.
    cx=(x0+x1)/2;run=(x1-x0)/2;ridge0=y0+run;ridge1=y1-run
    # The short dispatch roofs have their ridge running east-west.
    transposed=ridge1 < ridge0
    if transposed:
        x0,x1,y0,y1=y0,y1,x0,x1
        cx=(x0+x1)/2;run=(x1-x0)/2;ridge0=y0+run;ridge1=y1-run
    def world(x,y,z):return (y,x,z) if transposed else (x,y,z)
    polygons=[('Y',[(x0,y0),(cx,ridge0),(cx,ridge1),(x0,y1)]),
              ('Y',[(x1,y0),(x1,y1),(cx,ridge1),(cx,ridge0)]),
              ('X',[(x0,y0),(x1,y0),(cx,ridge0)]),('X',[(x0,y1),(cx,ridge1),(x1,y1)])]
    def zfn(x,y):return eave+pitch*min(x-x0,x1-x,y-y0,y1-y)
    for axis,poly in polygons:
        pp=[(x,y) if axis=='X' else (y,x) for x,y in poly]
        low=min(u for u,v in pp);high=max(u for u,v in pp)
        count=math.ceil((high-low)/1.0)
        for i in range(count):
            a=low+i*(high-low)/count;b=low+(i+1)*(high-low)/count
            # Add each change in the clipped boundary to the profile samples.
            us=sorted({a+.0001,b-.0001,*[a+(b-a)*k/64 for k in range(1,64)],*[u for u,v in pp if a<u<b]})
            vs=[];fs=[]
            for j,u in enumerate(us):
                hits=[]
                for (ua,va),(ub,vb) in zip(pp,pp[1:]+pp[:1]):
                    if abs(ub-ua)>1e-7 and min(ua,ub)<=u<=max(ua,ub):hits.append(va+(vb-va)*(u-ua)/(ub-ua))
                for v in (min(hits),max(hits)):
                    x,y=(u,v) if axis=='X' else (v,u)
                    vs.append(world(x,y,zfn(x,y)+.074+.033*math.cos((u-low)*math.tau/.147)))
                if j:fs.append((2*j-2,2*j-1,2*j+1,2*j))
            sheet=mesh(name+' | lapped corrugated sheet',vs,fs,rng.choice(roof_mats))
            sheet.modifiers.new('Hem thickness','SOLIDIFY').thickness=.009
            for f in sheet.data.polygons:f.use_smooth=True
            for j in (14,40):
                a0,b0=Vector(vs[2*j]),Vector(vs[2*j+1])
                for t in (.14,.77):
                    pt=a0.lerp(b0,t);rod('Roof screw with sealing washer',pt,pt+Vector((0,0,.025)),.023,zinc,7)
    for xa,ya,yb in [(x0,y0,ridge0),(x1,y0,ridge0),(x0,y1,ridge1),(x1,y1,ridge1)]:
        girder('Folded hip capping',world(xa,ya,eave+.10),world(cx,yb,zfn(cx,yb)+.10),.13,.07,zinc)
    girder('Galvanised ridge cap',world(cx,ridge0,zfn(cx,ridge0)+.11),world(cx,ridge1,zfn(cx,ridge1)+.11),.16,.065,zinc)
    for a,b in zip([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],[(x1,y0),(x1,y1),(x0,y1),(x0,y0)]):
        girder('Folded eaves fascia',world(*a,eave),world(*b,eave),.12,.15,zinc)
    return (lambda x,y:zfn(y,x)) if transposed else zfn
tower_pitch=.30
wing_pitch=.24
roof_high=hiproof('Radio block',-6.60,-.03,-4.10,5.00,9.91,tower_pitch)
terrace_front,terrace_back=.29,2.31
hiproof('Dispatch wing | fore roof',-.06,6.48,-4.44,terrace_front,6.67,wing_pitch)
hiproof('Dispatch wing | rear roof',-.06,6.48,terrace_back,4.98,6.67,wing_pitch)
# Flat weatherproof roof between the two pitched sections, over the full width of the deck.
membrane=surface('Mineral surfaced flat roof',[(.085,.09,.086),(.155,.16,.15),(.215,.21,.185)],10)
terrace_z=6.75
box('Flat balcony roof',(3.01,1.30,terrace_z-.04),(6.94,terrace_back-terrace_front,.08),membrane,.006)
for y in (terrace_front,terrace_back):
    box('Folded apron at roof transition',(3.21,y,terrace_z+.015),(6.54,.16,.03),zinc,.004)
box('Outboard drip edge',(6.48,1.30,terrace_z-.023),(.07,terrace_back-terrace_front,.10),zinc,.004)
for y in (.57,2.04):
    for x in (-.16,1.69,3.61,5.80):
        box('Sealed gallery footplate',(x,y,terrace_z+.015),(.22,.22,.03),zinc,.004)
        girder('Raised inspection deck foot',(x,y,terrace_z+.03),(x,y,walk_z-.095),.10,.10)
    girder('Walkway side bearer',(-.41,y,walk_z-.075),(5.98,y,walk_z-.075),.12,.13)
for j in range(74):
    x=-.39+j*.086
    box('Galvanised walkway tread',(x,1.30,walk_z-.022),(.068,1.55,.044),zinc,.004)
rail('Inspection rail',(-.32,.53,walk_z),(5.98,.53,walk_z),5)
rail('Inspection rail',(-.32,2.07,walk_z),(5.98,2.07,walk_z),5)
rail('Inspection rail',(5.98,.53,walk_z),(5.98,2.07,walk_z),1)
# Inner steps bridge the sill between the third floor and service gallery.
for i in range(4):
    h=level+2*storey+(i+1)*(walk_z-level-2*storey)/4
    box('Service threshold step',(divide-1.0+(i+.5)*.25,1.30,h-.046),(.25,1.11,.092),concrete)
# Dispatch hatch canopy with a pressed sheet edge and two supported brackets.
for x in (1.08,4.98):
    girder('Canopy tie',(x,-4.0,2.54),(x,-4.93,2.88),.067,.067)
    girder('Canopy rafter',(x,-4.0,3.05),(x,-5.01,2.87),.073,.085)
for i in range(5):
    xa=.93+i*.85;vs=[];fs=[]
    for j in range(55):
        x=xa+.85*j/54;dz=.026*math.cos((x-.93)*math.tau/.115)
        vs.extend([(x,-5.05,2.87+dz),(x,-3.95,3.07+dz)])
        if j:fs.append((2*j-2,2*j,2*j+1,2*j-1))
    mesh('Crew hatch weather canopy',vs,fs,roof_mats[i%4])
# Downpipes are outside pedestrian openings.
for x,y,top in [(-6.27,4.82,9.90),(6.18,-4.28,6.67)]:
    path('Eaves downpipe',[(x,y,top),(x,y,top-.37),(x-.08,y+.11,top-.56),(x-.08,y+.11,.37),(x+.08,y+.10,.22)],.059,zinc)
section('03 | Mast grillage, lattice and aerials')
mx,my=-3.31,-.10
mast_lift=(tower_pitch-.16)*(6.60-.03)/2
base_z=10.84+mast_lift;mast_top=15.24+mast_lift
# Through-roof posts stand on transfer beams between the masonry pier lines.
for x in (mx-.61,mx+.61):
    girder('Mast transfer girder',(x,front,9.76),(x,back,9.76),.19,.26)
    for y in (my-.61,my+.61):
        girder('Mast pedestal',(x,y,9.87),(x,y,base_z-.06),.17,.17)
        foot_z=roof_high(x,y)+.075
        box('Roof penetration flashing',(x,y,foot_z),(.39,.38,.07),zinc)
        box('Bolted mast shoe',(x,y,base_z-.03),(.34,.34,.06),steel)
        for dx in (-.116,.116):
            for dy in (-.116,.116):rod('Mast base anchor',(x+dx,y+dy,base_z),(x+dx,y+dy,base_z+.04),.026,zinc,6)
def nodes(t):
    w=.61-.42*t;z=base_z+(mast_top-base_z)*t
    return [Vector((mx+sx*w,my+sy*w,z)) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
for a,b in zip(nodes(0),nodes(1)):girder('Tapered lattice leg',a,b,.078,.078,zinc)
for i in range(4):
    lower=nodes(i/4);upper=nodes((i+1)/4)
    for k in range(4):
        k1=(k+1)%4
        girder('Mast hoop',lower[k],lower[k1],.05,.05,zinc)
        girder('Lattice diagonal',lower[k],upper[k1],.044,.044,steel)
        girder('Lattice diagonal',lower[k1],upper[k],.036,.036,zinc)
for k in range(4):girder('Mast head frame',nodes(1)[k],nodes(1)[(k+1)%4],.07,.07,steel)
rod('Aerial stub mast',(mx,my,mast_top-.18),(mx,my,16.08+mast_lift),.073,zinc,16)
girder('Yagi boom',(mx-2.14,my,16.05+mast_lift),(mx+2.25,my,16.05+mast_lift),.071,.067,steel)
for i in range(11):
    x=mx-2.01+i*.404;span=.94-i*.04
    box('Element saddle',(x,my,16.09+mast_lift),(.085,.13,.065),black,.008)
    rod('Yagi cross element',(x,my-span,16.13+mast_lift),(x,my+span,16.13+mast_lift),.025,zinc,12)
box('Aerial matching box',(mx-.38,my,15.98+mast_lift),(.20,.18,.12),green)
whip_sockets=[]
for sign in (-1,1):
    x=mx+sign*1.20;y=my-.22
    girder('Whip standoff',(mx+sign*.36,y,13.02+mast_lift),(x,y,13.02+mast_lift),.072,.081,zinc)
    girder('Standoff brace',(mx+sign*.40,y,12.66+mast_lift),(x,y,13.02+mast_lift),.041,.052,steel)
    rod('Whip socket',(x,y,12.98+mast_lift),(x,y,13.30+mast_lift),.067,black)
    rod('Vertical whip',(x,y,13.30+mast_lift),(x,y,14.91+mast_lift),.026,zinc)
    whip_sockets.append((x,y,12.98+mast_lift))
section('04 | Three coax feeders, cable ladder and wall entry')
# Space all three runs across the facade and keep each bend above the roof before turning down.
feed_x=[-5.80,-5.60,-5.40];track_x=[mx-.41,mx-.23,mx-.05]
cab_x=-5.37;cab_y=-4.06;cab_bottom=.89;cab_top=2.12
box('Weatherproof coax entry cabinet',(cab_x,cab_y,(cab_bottom+cab_top)/2),(.88,.47,cab_top-cab_bottom),blue,.033)
box('Cabinet rebated door',(cab_x,cab_y-.25,1.50),(.82,.05,1.15),zinc,.025)
for k in range(7):
    box('Louvred vent',(cab_x+.11,cab_y-.286,1.03+k*.047),(.35,.024,.020),black,.002)
box('Cabinet latch',(cab_x-.29,-4.35,1.53),(.055,.047,.21),steel)
label('RADIO  /  LINE',cab_x,-4.348,1.86,.106,black)
sockets=[whip_sockets[0],(mx-.38,my,15.92+mast_lift),whip_sockets[1]]
jack_x=[]
feeders=[]
receivers=[]
for i in range(3):
    x=feed_x[i];tx=track_x[i];px=cab_x-.25+i*.24;jack_x.append(px)
    zlane=10.79+mast_lift+i*.09;y=-4.30-i*.063
    connector=sockets[i]
    route=[connector,(connector[0],connector[1],connector[2]-.18),(tx,my-.50,connector[2]-.40),(tx,-.68,11.18+mast_lift+i*.09),
           (tx,-1.25,zlane+.16),(x,-2.12,zlane+.01),(x,-3.90,zlane-.19),(x,y,zlane-.37),
           (x,y,2.58),(x-.57,y,2.19),(x-.57,y,.58-i*.085),(px,y,.58-i*.085),(px,-4.07,.69),(px,-4.07,cab_bottom)]
    feeders.append(path('Coax feeder '+str(i+1)+' | antenna to entry',route,.047,black,.21))
    rod('Compression gland',(px,-4.07,cab_bottom-.045),(px,-4.07,cab_bottom+.025),.071,zinc,12)
    # Separate rear bulkhead connection feeds the receivers indoors.
    box('Rear bulkhead fitting',(px,-3.82,1.72+i*.075),(.12,.13,.12),zinc)
    receivers.append(path('Cabinet to receiver '+str(i+1),[(px,-3.82,1.72+i*.075),(px,-3.40,1.72+i*.075),
         (px,-3.34,.53+i*.07),(px,-1.42,.53+i*.07),(window_centre+(i-1)*.91,-1.42,.53+i*.07),
         (window_centre+(i-1)*.91,-1.42,1.55),(window_centre+(i-1)*.91,-1.62,1.55)],.028,rubber,.09))
for x in (-5.98,-5.20):
    girder('Vertical cable ladder spine',(x,-4.20,2.23),(x,-4.20,9.97),.055,.07,zinc)
for z in (2.74,3.38,4.52,5.66,6.78,7.91,9.05,9.91):
    girder('Cable ladder wall bracket',(-5.92,front-.09,z),(-5.92,-4.20,z),.069,.069,steel)
    girder('Cable ladder cross rung',(-5.98,-4.20,z),(-5.18,-4.20,z),.062,.05,zinc)
    for i,x in enumerate(feed_x):
        y=-4.30-i*.063
        # Individual split cleats sit on spacers reaching back to the same rung.
        box('Cable cleat spacer',(x,(-4.20+y)/2,z),(.075,-4.20-y,.074),steel)
        rod('Split cable cleat',(x,y,z-.031),(x,y,z+.031),.060,zinc,12)
def cable_at(feeder,axis,position):
    pts=[Vector(p.co[:3]) for p in feeder.data.splines[0].points]
    for a,b in zip(pts,pts[1:]):
        if abs(a[axis]-b[axis])>.00001 and min(a[axis],b[axis])<=position<=max(a[axis],b[axis]):
            return a.lerp(b,(position-a[axis])/(b[axis]-a[axis]))
    raise ValueError((feeder.name,position))

for y in (-2.35,-3.40):
    contacts=[cable_at(f,1,y) for f in feeders]
    cross_z=min(p.z for p in contacts)-.098
    for x in (-5.97,-5.18):
        foot=roof_high(x,y)
        box('Feeder tray roof shoe',(x,y,foot+.055),(.24,.24,.085),zinc)
        girder('Feeder tray riser',(x,y,foot+.06),(x,y,cross_z),.066,.066,steel)
    girder('Feeder tray crossbar',(-6.01,y,cross_z),(-5.15,y,cross_z),.075,.075,zinc)
    for pt in contacts:
        box('Roof feeder saddle',(pt.x,y,(cross_z+pt.z)/2),(.083,.087,pt.z-cross_z),steel,.004)
        rod('Roof feeder cleat',pt+Vector((0,-.035,-.004)),pt+Vector((0,.035,.004)),.06,zinc,12)
for old_z in (11.45,12.09,12.68):
    z=old_z+mast_lift
    contacts=[cable_at(f,2,z) for f in feeders]
    width=.61-(z-base_z)/(mast_top-base_z)*.42
    girder('Mast feeder crossrail',(mx-width,my-width,z),(mx+width,my-width,z),.055,.055,zinc)
    for pt in contacts:
        girder('Mast cleat stand-off',(pt.x,my-width,z),pt,.035,.038,steel)
        rod('Mast cable cleat',pt-Vector((0,0,.029)),pt+Vector((0,0,.029)),.061,zinc,12)
section('05 | Analogue receivers, crew desks and status lamps')
def dial(x,y,z,r):
    rod('Meter bezel',(x,y+.015,z),(x,y-.020,z),r,steel,20)
    rod('Ivory dial',(x,y-.021,z),(x,y-.029,z),r*.84,cream,20)
    girder('Meter needle',(x,y-.035,z-.017),(x+.038,y-.035,z+r*.50),.008,.011,black)
def rack(x,front_y,z,n):
    w=.77;h=1.76
    box('Rack enclosure',(x,front_y+.245,z+h/2),(w,.49,h),steel,.026)
    for sign in (-1,1):box('Mounting rail',(x+sign*(w/2-.035),front_y-.012,z+h/2),(.055,.058,h-.03),zinc)
    for i in range(4):
        zz=z+.26+i*.395
        box('Radio chassis',(x,front_y-.032,zz),(w-.12,.088,.34),green if (i+n)%2 else blue,.015)
        if (i+n)%3==0:
            dial(x-.143,front_y-.084,zz+.04,.085)
            box('Backlit frequency scale',(x+.106,front_y-.083,zz+.045),(.23,.014,.073),cream)
        elif (i+n)%3==2:
            box('Rack speaker grille',(x-.10,front_y-.083,zz+.039),(.29,.015,.137),black)
            for j in range(5):box('Grille slot',(x-.10,front_y-.095,zz-.006+j*.022),(.258,.006,.006),zinc,.001)
            box('Station selector',(x+.15,front_y-.078,zz+.062),(.16,.018,.072),cream)
        else:
            for j in range(5):box('Receiver cooling slot',(x-.14,front_y-.082,zz-.035+j*.026),(.20,.012,.012),black,.002)
            dial(x+.12,front_y-.084,zz+.06,.069)
        for j in range(3):
            xx=x-.187+j*.153
            rod('Bakelite tuning knob',(xx,front_y-.084,zz-.090),(xx,front_y-.137,zz-.090),.043,black,12)
        rod('Pilot lamp',(x+.244,front_y-.084,zz+.098),(x+.244,front_y-.101,zz+.098),.022,amber,10)
for n in range(3):
    z=level+n*storey
    for j in range(3):rack(window_centre+(j-1)*.91,-2.11,z+.06,n+j)
    # Each rank of equipment is fed from the protected internal riser.
    if n:
        path('Receiver distribution trunk',[(-1.19,-1.42,z+.36),(-1.19,-1.66,z+.36),(window_centre-.91,-1.66,z+.36)],.037,steel)
box('Vertical receiver distribution trunk',(-1.19,-1.42,3.90),(.14,.14,7.40),steel)
path('Cabinet distribution feed',[(jack_x[-1],-3.82,1.88),(jack_x[-1],-3.43,1.88),(jack_x[-1],-3.41,.36),(-1.19,-3.41,.36),(-1.19,-1.42,.36)],.043,steel)
dispatch_z=level+storey
for x in (1.10,5.29):
    for y in (-3.26,-2.52):box('Dispatch desk leg',(x,y,dispatch_z+.46),(.10,.10,.92),steel)
box('Operator desk',(3.17,-2.89,dispatch_z+.94),(4.66,1.05,.096),timbermat)
for x in (1.67,2.61):
    box('Desk transceiver',(x,-2.86,dispatch_z+1.20),(.84,.40,.41),green)
    dial(x-.19,-3.077,dispatch_z+1.22,.086)
    box('Tuning scale',(x+.13,-3.082,dispatch_z+1.25),(.31,.02,.07),cream)
    for j in range(3):rod('Dial knob',(x-.19+j*.18,-3.065,dispatch_z+1.10),(x-.19+j*.18,-3.12,dispatch_z+1.10),.036,black)
box('Desk microphone foot',(3.82,-3.00,dispatch_z+1.02),(.28,.21,.065),black)
path('Gooseneck stem',[(3.82,-3,dispatch_z+1.04),(3.82,-3,dispatch_z+1.22),(3.72,-3.10,dispatch_z+1.37)],.029,black)
rod('Microphone capsule',(3.72,-3.10,dispatch_z+1.34),(3.72,-3.10,dispatch_z+1.49),.076,steel,16)
path('Desk microphone flex',[(3.86,-2.91,dispatch_z+1.02),(3.90,-2.64,dispatch_z+1.01),(3.62,-2.51,dispatch_z+1.01),(2.61,-2.51,dispatch_z+1.01),(2.61,-2.66,dispatch_z+1.15)],.016,black)
box('Shift log book',(4.52,-3.04,dispatch_z+1.01),(.49,.33,.037),cream)
box('Dispatch office rear lining',(3.12,-1.68,dispatch_z+1.40),(5.74,.095,2.8),paint[1])
clock=(4.55,-1.76,dispatch_z+1.65)
x,y,z=clock;rod('Clock case',(x,y+.01,z),(x,y-.079,z),.32,steel,48);rod('Clock face',(x,y-.08,z),(x,y-.09,z),.282,cream,48)
for i in range(12):
    a=math.tau*i/12
    girder('Hour index',(x+.233*math.sin(a),y-.102,z+.233*math.cos(a)),(x+.26*math.sin(a),y-.102,z+.26*math.cos(a)),.018,.012,black)
for dx,dz in ((-.14,.08),(.038,.219)):girder('Clock hand',(x,y-.114,z),(x+dx,y-.114,z+dz),.019,.012,black)
box('Duty roster cabinet',(3.37,-1.79,dispatch_z+1.70),(1.39,.12,.73),timbermat)
for i in range(6):
    xx=2.88+(i%3)*.49;zz=dispatch_z+1.89-(i//3)*.33
    box('Roster slip',(xx,-1.87,zz),(.39,.025,.24),cream)
    for k in range(3):box('Shift ruled line',(xx,-1.885,zz+.046-k*.041),(.27,.004,.010),steel,.001)
for i in range(31):
    xx=.58+i*.164
    box('Folded dispatch bay sill rib',(xx,wing_front-.104,dispatch_z+.32),(.026,.032,.48),blue,.003)
for n in range(3):
    z=level+(n+1)*storey-.32
    for x,y in [(west,front),(divide,front)]+([(divide+.36,wing_front),(east,wing_front)] if n<2 else []):
        box('Girder splice over pier',(x,y-.212,z),(.46,.032,.27),steel,.006)
        for dx in (-.155,.155):
            for dz in (-.078,.078):bolt(x+dx,y-.242,z+dz,.032)
for x in (1.64,4.20):
    box('Dispatch pendant backplate',(x,-2.49,dispatch_z+2.63),(.27,.17,.06),steel)
    rod('Lamp suspension',(x,-2.49,dispatch_z+2.42),(x,-2.49,dispatch_z+2.63),.019,black)
    hood=[[(x+r*math.cos(i*math.tau/24),-2.49+r*math.sin(i*math.tau/24),dispatch_z+z) for i in range(24)] for z,r in [(2.32,.235),(2.43,.067)]]
    loft('Enamel pendant reflector',hood,green)
    rod('Visible warm pendant',(x,-2.49,dispatch_z+2.288),(x,-2.49,dispatch_z+2.324),.155,amber,24)
box('Crew shift-card pigeonholes',(3.75,-3.19,1.59),(1.70,.15,.64),timbermat)
for i in range(3):
    xx=3.24+.51*i
    box('Pocket lip',(xx,-3.36,1.44),(.45,.16,.16),steel)
    box('Filed shift card',(xx,-3.32,1.62),(.34,.045,.32),cream)
    label('0'+str(i+1),xx,-3.35,1.67,.12,black)
box('Six seam annunciator',(5.25,-4.06,1.84),(.91,.22,1.20),steel,.033)
label('SEAMS',5.25,-4.181,2.30,.115)
for i in range(6):
    x=5.045+.41*(i%2);z=2.07-(i//2)*.30
    box('Lamped tile bezel',(x,-4.192,z),(.35,.055,.26),zinc,.016)
    box('Illuminated seam '+str(i+1),(x,-4.23,z),(.286,.036,.199),amber if i in (0,1,3,5) else dark_amber,.021)
    label(str(i+1),x,-4.251,z,.149,black)
box('Bulkhead lamp backplate',(4.98,-4.07,2.61),(.22,.12,.28),steel)
rod('Hatch bulkhead lamp',(4.98,-4.15,2.61),(4.98,-4.24,2.61),.095,amber,16)
for dx in (-.064,0,.064):girder('Bulkhead cage bar',(4.98+dx,-4.244,2.53),(4.98+dx,-4.244,2.69),.011,.012,zinc)
box('Crew dispatch enamel sign',(3.74,-4.049,2.61),(1.96,.061,.265),blue)
label('CREW DISPATCH',3.74,-4.087,2.61,.179)
# The crossed tools reuse the geometry of the approved G2 gable placard.
sign_x=.68;sign_y=-4.06;sign_z=1.60
reuse(g2,'motif')
ink=steel
box('Mine emblem plaque',(sign_x,sign_y,sign_z),(.89,.045,1.00),green)
motif('Pick handle',[(-.019,-.30),(.019,-.30),(.019,.20),(-.019,.20)],-45)
motif('Pick head',[(-.20,.14),(-.12,.22),(0,.26),(.13,.22),(.19,.15),(0,.20)],-45)
motif('Spade handle',[(-.019,-.30),(.019,-.30),(.019,.20),(-.019,.20)],45)
motif('Spade blade',[(-.09,.16),(.09,.16),(.08,.24),(0,.34),(-.08,.24)],45)
for n in range(3):
    z=level+n*storey
    box('Rack room ceiling fitting',(-2.75,-2.23,z+2.59),(1.51,.26,.14),steel)
    box('Warm utility diffuser',(-2.75,-2.23,z+2.50),(1.40,.22,.04),amber)
    light('Exchange work light',(-2.75,-3.04,z+2.40),68,1.4,(1,.76,.45),(-2.75,-1.84,z+1.04))
light('Dispatch work light',(2.71,-3.63,dispatch_z+2.61),88,2.0,(1,.79,.49),(3.1,-2.2,dispatch_z+1.14))

soil=surface('Gravel court',[(.10,.083,.067),(.22,.19,.14),(.34,.30,.23)],13)
earth=surface('Cut rock and soil',[(.11,.092,.074),(.22,.18,.14),(.33,.28,.22)],7)
stone=surface('Fractured grey rock',[(.16,.16,.153),(.26,.25,.22),(.38,.36,.31)],9)
grass=material('Dry verge grass',(.24,.23,.139))
pavers=[concrete,blocks[1],blocks[2]]
def ground(x,y,sloping):
    rough=noise.noise(Vector((x*.60,y*.60,.21)))
    if not sloping:return -.027+.035*rough
    # Flatten the approach at the high eastern edge.
    return min(.14,.14+.205*(x-7.15)+.013*(y+4.6))+.039*rough
def terrain(sloping):
    bottom=-3.34 if sloping else -.33
    n=53;pts=[];fs=[]
    for j in range(n+1):
        for i in range(n+1):
            x=-7.5+15*i/n;y=-7.5+15*j/n
            pts.append((x,y,ground(x,y,sloping)))
            k=len(pts)-1
            if i and j:fs.append((k-n-2,k-n-1,k,k-1))
    mesh('Terrain surface | 15 m square',pts,fs,soil)
    corners=[(-7.5,-7.5),(7.5,-7.5),(7.5,7.5),(-7.5,7.5)]
    for (a,b),(c,d) in zip(corners,corners[1:]+corners[:1]):
        pts=[];fs=[]
        for i in range(n+1):
            t=i/n;x=a+(c-a)*t;y=b+(d-b)*t
            pts.extend([(x,y,bottom),(x,y,ground(x,y,sloping))])
            if i:fs.append((2*i-2,2*i,2*i+1,2*i-1))
        mesh('Earth cut',pts,fs,earth)
    pts=[];fs=[];rocks=[];rf=[]
    for i in range(1250):
        x=rng.uniform(-7.34,7.34);y=rng.uniform(-7.33,7.33)
        if -6.66<x<7.46 and -5.71<y<5.08 or 1.02<x<2.95 and y< -5.45:continue
        z=ground(x,y,sloping)
        if (i+n)%3==0:
            r=rng.uniform(.035,.17)
            k=len(rocks)
            for h,f in [(-.24,1),(.55,.83)]:
                for j in range(6):
                    a=math.tau*j/6;rocks.append((x+r*f*math.cos(a),y+r*f*.77*math.sin(a),z+r*(h+rng.uniform(-.15,.15))))
            rf.extend([(k+j,k+(j+1)%6,k+6+(j+1)%6,k+6+j) for j in range(6)]);rf.append(tuple(k+6+j for j in range(6)))
        else:
            for j in range(9):
                k=len(pts);ang=rng.random()*math.tau;pts.extend([(x-.014,y,z-.01),(x+.014,y,z-.01),(x+.08*math.cos(ang),y+.08*math.sin(ang),z+rng.uniform(.08,.22))]);fs.append((k,k+1,k+2))
    mesh('Angular mine gravel',rocks,rf,stone);mesh('Verge tufts',pts,fs,grass)
    return bottom
section('06 | Structural plinth')
# Camera and terrain furniture are scene-specific. All equipment is shared.
cameras={}
for scene,sloping in [(flat,False),(hill,True)]:
    coll=collection('Foundation and access | '+scene.name,scene);group=None
    bottom=terrain(sloping)
    perimeter=[('X',front,west-.29,divide),('X',wing_front,divide,east+.29),('X',back,west-.29,east+.29),
               ('Y',west,front,back),('Y',east,wing_front,back),('Y',divide,wing_front,front)]
    for axis,v,a,b in perimeter:
        count=math.ceil((b-a)/1.35)
        for i in range(count):
            lo=a+(b-a)*i/count;hi=a+(b-a)*(i+1)/count
            base_z=min(ground(t,v,sloping) if axis=='X' else ground(v,t,sloping) for t in (lo,hi))-.22
            masonry('Stepped structural plinth',axis,v,lo,hi,min(-.30,base_z),.0,.59,blocks,.68,.26)
    paving(.35,7.46,-5.48,-4.07)
    # The public forecourt has a continuous retaining wall under its outside edge.
    for i in range(6):
        xa=.35+i*7.11/6;xb=.35+(i+1)*7.11/6
        z0=min(ground(x,-5.40,sloping) for x in (xa,xb))-.20
        box('Entry retaining block',((xa+xb)/2,-4.775,(.08+z0)/2),(xb-xa,1.41,.08-z0),concrete)
    if sloping:
        rail('Upper landing guard',(.42,-5.43,.164),(1.16,-5.43,.164),1)
        rail('Upper landing guard',(2.71,-5.43,.164),(7.36,-5.43,.164),3)
        rail('End guard',(.42,-5.42,.164),(.42,-4.11,.164),1)
        toe_y=-7.46;end=-5.48
        toe=ground(1.93,toe_y,True);n=7;rise=(.164-toe)/n
        for i in range(n):
            y=toe_y+(i+.5)*(end-toe_y)/n;top=toe+(i+1)*rise
            bottom_step=ground(1.15,y,True)-.12
            box('Downhill public stair',(1.935,y,(top+bottom_step)/2),(1.56,(end-toe_y)/n+.002,top-bottom_step),concrete)
        for x in (1.20,2.67):rail('Stair rail',(x,toe_y+.09,toe+rise),(x,end-.05,.164),3)
    else:
        box('Broad entry step',(1.91,-5.66,.002),(2.28,.37,.134),concrete)
    coll=collection('Photography | '+scene.name,scene)
    box('Neutral studio floor',(0,0,bottom-.09),(200,200,.17),material('Warm grey background '+scene.name,(.36,.34,.315)))
    light('Soft daylight',(-10,-17,22),5700,10,(1,.92,.83),(0,0,5))
    light('Sky fill',(10,-9,13),3400,11,(.79,.88,1),(0,0,5))
    light('Rim daylight',(4,10,20),4600,9,(1,.91,.77),(-1,0,7))
    world=bpy.data.worlds.new('Studio ambient');world.use_nodes=True;scene.world=world
    world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.75,.80,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.40
    scene.camera=camera('Full station | '+scene.name,(0,0,7.1 if not sloping else 6.45),(8.0,-28,7.3),22.2 if not sloping else 23.6)
    if not sloping:
        cameras['balcony']=camera('Balcony door, sill and flat roof span',(1.8,1.10,7.97),(11,-13,5.1),9.9)
        cameras['radios']=camera('Crew dispatch and receivers',(.1,-2.6,3.55),(4.4,-22,1.9),14.1)
        cameras['mast']=camera('Aerials and rooftop feeder rack',(-3.6,-.7,12.56),(8,-16,6.1),10.2)
    scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
    scene.render.resolution_x=1250;scene.render.resolution_y=1320;scene.render.resolution_percentage=100
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.filepath='//renders/mine-control-g3-v2-'+('slope' if sloping else 'flat')+'.png'
bpy.context.window.scene=flat
bpy.context.view_layer.update()
ob_pts=[ob.matrix_world@Vector(p) for ob in structure.objects if ob.type in ('MESH','CURVE','FONT') for p in ob.bound_box]
assert max(max(abs(v.x),abs(v.y)) for v in ob_pts)<7.50
assert all(structure in sc.collection.children[:] for sc in (flat,hill))
assert len([o for o in structure.objects if o.name.startswith('Coax feeder ')])==3
assert len([o for o in structure.objects if o.name.startswith('Illuminated seam ')])==6
for i,(outside,inside) in enumerate(zip(feeders,receivers)):
    pt=outside.data.splines[0].points
    assert (Vector(pt[0].co[:3])-Vector(sockets[i])).length<.001
    assert (Vector(pt[-1].co[:3])-Vector((jack_x[i],-4.07,cab_bottom))).length<.001
    end=Vector(inside.data.splines[0].points[-1].co[:3])
    assert (end-Vector((window_centre+(i-1)*.91,-1.62,1.55))).length<.001
assert abs((walk_z-level-2*storey)/4) < .18
assert 0 < rise < .19
assert abs((window_centre-window_half_width-west-.255)-(divide-.255-window_centre-window_half_width))<1e-5
assert cab_x+.44 < window_centre-window_half_width-.07
assert terrace_front < 1.30-1.55/2 < 1.30+1.55/2 < terrace_back
assert abs(walk_z-(leaf.location.z-.012))<1.e-5
for feeder in feeders:
    for pt in feeder.data.splines[0].points:
        x,y,z=pt.co[:3]
        if -6.60<x<-.03 and -4.10<y<5.00 and z>2.58:  # upper run, before the cabinet entry
            assert z-.047>roof_high(x,y)+.108, (feeder.name,x,y,z)
(base/'measurements-v2.json').write_text(json.dumps({'plot_m':[15,15],'radio_storeys':3,'dispatch_storeys':2,'aerial_tip_m':round(max(v.z for v in ob_pts),2),'public_stair_width_m':1.56,'antenna_feeders':3,'seam_indicators':6,'tower_pitch_degrees':round(math.degrees(math.atan(tower_pitch)),1),'dispatch_pitch_degrees':round(math.degrees(math.atan(wing_pitch)),1),'window_to_pier_each_side_m':round(window_centre-window_half_width-west-.255,3),'flat_balcony_roof_depth_m':terrace_back-terrace_front},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'mine-control-g3-v2.blend'),compress=True)
for scene in (flat,hill):bpy.ops.render.render(write_still=True,scene=scene.name)
for name,cam in cameras.items():
    flat.camera=cam;flat.render.filepath=str(base/'renders'/('mine-control-g3-v2-'+name+'.png'))
    bpy.ops.render.render(write_still=True,scene=flat.name)
