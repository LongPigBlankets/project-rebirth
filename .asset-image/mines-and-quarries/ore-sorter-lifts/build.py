"""Build editable lift revisions from the three approved, installed sorter sources."""
import ast
import math
import sys
from pathlib import Path
import bmesh
import bpy
from mathutils import Vector

base=Path(__file__).resolve().parent
mine=base.parent
repo=mine.parents[1]
grade=int(sys.argv[sys.argv.index('--')+1])
H={1:10,2:15,3:25}[grade]
big=grade==3
original_end=8 if big else 6
end={1:6,2:12,3:32}[grade]
shift=end-original_end
half_width=5 if big else 2
in_y=0 if big else 1
hx=(-7.25 if big else -5.32)-shift
cx={1:-3.78,2:-3.60,3:-5.72}[grade]-shift
lane_width=.32 if big else .235
hand=1 if big else -1
xw=-end+.20
xe=cx+(1.56 if big else 1.16)
ys=-1.78
yn=2.64 if big else 1.78
slab_rise=.20 if grade>1 else 0.
out=base/('slab' if grade>1 else 'straight')/f'g{grade}'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name=f'01 | G{grade} complete'
scene.unit_settings.system='METRIC'
source=repo/'art_source/ore_sorter'/f'ore_sorter_g{grade}.blend'
with bpy.data.libraries.load(str(source),link=False) as (src,dst):
    dst.collections=[next(n for n in src.collections if n.startswith(f'Ore Sorter G{grade} |'))]
asset=dst.collections[0]
scene.collection.children.link(asset)
bpy.context.view_layer.update()
group=None

def reuse(path,names):
    ns=set(names.split())
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in ns]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','empty setup finish mesh box rod line loft slab')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface camera light')
steel=surface('Lift | structural iron',[(.039,.048,.046),(.099,.113,.116),(.17,.146,.109)],5,.57,.53)
reuse(mine/'mine-control-g2/build.py','girder')
reuse(mine/'pit-development-g1/build.py','folded')
cast=surface('Lift | worn chute liners',[(.105,.079,.056),(.25,.20,.15),(.35,.32,.26)],6,.53)
reuse(mine/'ore-sorter-g1/build.py','trough')
green=surface('Lift | machine enamel',[(.034,.10,.066),(.086,.215,.143)],4,.36)
iron=green if grade>1 else steel
wood=surface('Lift | oiled timber',[(.09,.050,.027),(.30,.19,.10)],5,axes=(2,2,.4))
zinc=surface('Lift | galvanised sheet',[(.19,.21,.205),(.37,.39,.36)],5,.55)
bright=material('Lift | bright wear edge',(.45,.46,.42),.36,.64)
brick=surface('Lift | dark red brick',[(.15,.056,.033),(.33,.13,.072)],9)
conc=surface('Lift | concrete',[(.21,.21,.19),(.35,.34,.30)],8)
yellow=material('Lift | rail ochre',(.74,.40,.035),.43,.25) if grade>1 else steel
ink=material('Lift | chain graphite',(.027,.033,.032),.53,.49)
glaze=material('Lift | blue smoked glazing',(.087,.18,.20),.18,.42)
fine=material('Lift | fines edge',(.12,.39,.37),.45,.31)
coarse=material('Lift | coarse edge',(.58,.29,.080),.48,.27)

def bounds(o):
    return [o.matrix_world@Vector(p) for p in o.bound_box]
def remove(o):
    bpy.data.objects.remove(o,do_unlink=True)
def crop_roof(c,edge):
    # Shorten the old lower canopy at the tower face, including its continuous purlins.
    for o in list(c.objects):
        if o.type not in ('MESH','CURVE'):continue
        vs=bounds(o);left=min(p.x for p in vs);right=max(p.x for p in vs)
        if right<edge+.001:remove(o);continue
        if left>edge or o.type!='MESH':continue
        bm=bmesh.new();bm.from_mesh(o.data)
        inv=o.matrix_world.inverted()
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
            plane_co=inv@Vector((edge,0,0)),plane_no=(o.matrix_world.to_3x3().transposed()@Vector((1,0,0))).normalized(),clear_inner=True,dist=.00001)
        bm.to_mesh(o.data);bm.free();o.data.update()
def centre(o):
    pts=bounds(o)
    return sum(pts,Vector())/8

if grade==1:
    old=bpy.data.objects['Mixed feed hopper and slatted elevator']
    for o in list(old.children):remove(o)
    for o in list(asset.all_objects):
        if o.name.startswith('Lift takeoff') or (o.type=='MESH' and o.name.startswith(('Red primary','Grey host rock')) and centre(o).x<-4.8):
            remove(o)
    crop_roof(bpy.data.collections['Lift-off shelter | trusses and corrugated roof'],xe+.13)
elif grade==2:
    for o in list(bpy.data.collections['02 | Infeed and powered elevator'].objects):remove(o)
    for o in list(bpy.data.collections['07 | Representative feed and discharge'].objects):
        if centre(o).x<-4.85:remove(o)
    crop_roof(bpy.data.collections['08 | Open steel shelter, roof and lighting'],-2.44)
else:
    # Keep the two original splitter branches and the entire downstream gate bank.
    feed=bpy.data.collections['02 | Feed lift and twin gravity splitter']
    lift=bpy.data.objects['Pocket elevator']
    for o in list(lift.children):remove(o)
    remove(lift)
    for o in list(feed.objects):
        if o.name.startswith(('West bulk receiving shoe','Elevator sideboard')):remove(o)
    for o in list(bpy.data.collections['01 | Foundations and conveyor trestles'].objects):
        if o.type=='MESH' and centre(o).x<-4.56:remove(o)
    for o in list(asset.all_objects):
        if o.name.startswith('Lift pocket contents'):remove(o)
    marks=bpy.data.collections['11 | Section key and flow arrows (review only)']
    asset.children.unlink(marks)

# Reposition the original finishing machinery rigidly so bearings, gates and ports stay aligned.
if shift:
    roots=[o for o in asset.all_objects if o.parent is None]
    for ob in roots:ob.location.x+=shift
    inlet=bpy.data.objects['Port_mixed_in']
    inlet.location.x-=2*shift
    if grade==2:
        for ob in asset.all_objects:
            if ob.name.startswith('Coupling cheek') and centre(ob).x< -5.7:
                ob.location.x-=2*shift
    bpy.context.view_layer.update()
    for ob in asset.all_objects:
        if ob.name.startswith('Port_'):
            pos=ob.matrix_world.translation
            ob['tile_offset']=[min(int(end)-1,max(0,int((pos.x+end)/2))),min(int(half_width)-1,max(0,int((half_width-pos.y)/2)))]
            assert abs(pos.z-.8)<.001
    assert abs(inlet.matrix_world.translation.x+end)<.001
asset['footprint_m']=[2*end,2*half_width]

def section(name):
    global coll
    coll=collection(name);asset.children.link(coll)
    return coll
def beam(name,a,b,width,depth=None,mat=None):
    return girder(name,a,b,width,depth or width,mat or steel)
def shaft(name,a,b,r,mat=steel):
    return rod(name,a,b,r,mat,18,.001)
def hoop(name,x,y,z,r,mat):
    line(name,[(x+r*math.cos(i*math.tau/40),y,z+r*math.sin(i*math.tau/40)) for i in range(40)],.021,mat,True)
def deckbox(x0,x1,y0,y1,z,mat):
    if x1>x0:box('Grated service landing',((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.065),mat,.005)

# Heights refer to the portion carried at this support and to the common mine bench.
# Keep the primary section uninterrupted; the two bolt-on channels are separate bars.
support_records=[]
channel_metal=surface('Base channels | rolled steel',[(.12,.13,.12),(.21,.22,.20)],5,.57,.50)
def base_channels(name,x,y,seat_z,width,carried_z):
    if grade==1:return
    bars=[]
    if carried_z>5.0:
        stop_z=2.0
        assert 0<=seat_z<stop_z
        half=width*.49
        depth=width*.42
        gauge=max(.005,width*.09)
        # The web lies against the post face and the two flanges face outward.
        outline=[(-half,0),(half,0),(half,depth),(half-gauge,depth),
                 (half-gauge,gauge),(-half+gauge,gauge),(-half+gauge,depth),(-half,depth)]
        for side in (-1,1):
            ring=[(x+u,y+side*(width/2+v),seat_z) for u,v in outline]
            if side<0:ring.reverse()
            bar=slab(name+' | base channel',ring,(0,0,stop_z-seat_z),channel_metal,.001)
            bar['supported_elevation_m']=carried_z
            bars.append(bar)
            for z in (seat_z+.11,(seat_z+stop_z)*.5,stop_z-.09):
                yy=y+side*(width/2+gauge)
                rod('Channel fixing',(x,yy,z),(x,yy+side*gauge*.90,z),max(.009,width*.10),bright,6,.001)
    support_records.append((name,carried_z,bars))

section('Lift 01 | Footings, braced bents and access')
beam_w=[.125,.16,.235][grade-1]
levels=grade+2 if grade<3 else 6
base_z=.36
top=H+.28
for x in (xw,xe):
    for y in (ys,yn):
        shared=grade==2 and x==xe and y==yn
        footing_y=(yn+in_y+.55)/2 if shared else y
        depth=.60 if shared else max(.39,beam_w*1.86+.06)
        # Seat the close G2 jamb and corner on one rectangular foundation.
        footing_x=x-.035 if shared else x
        box('Independent spread footing',(footing_x,footing_y,.115),(.39,depth,.23),conc,.009)
        box('Grouted pier' if grade>1 else 'Masonry plinth',(x,footing_y,.37),
            (.34,depth-.05,.33),conc if grade>1 else brick)
        box('Anchor plate',(x,footing_y,.548),(.32,depth-.07,.031),steel,.002)
        beam('Tower corner column',(x,y,.56),(x,y,top+.1),beam_w,mat=wood if grade==1 else steel)
        base_channels('Lift tower',x,y,.564,beam_w,top)
        for dx in (-1,1):
            for dy in (-1,1):
                xx=x+dx*(.14 if big else .12); yy=y+dy*(.17 if big else .12)
                shaft('Anchor stud',(xx,yy,.55),(xx,yy,.597),.016,bright)
for yy in (in_y-.55,in_y+.55):
    seat=.564 if grade==2 and yy>in_y else .36
    if seat==.36:box('Portal pier',(xe,yy,.18),(.31,.29,.36),conc)
    beam('Discharge portal jamb',(xe,yy,seat),(xe,yy,top),.083)
    base_channels('Discharge jamb',xe,yy,seat,.083,top)
if grade>1:
    # Knees at the first girt leave the lower ladder approach and the west intake open.
    joint=.59+(top-.59)/levels
    for y in (ys,yn):
        for x,direction in ((xw,1),(xe,-1)):
            beam('First-floor haunch',(x,y,joint-1.18),(x+direction*.80,y,joint),beam_w*.66,.11)
for k in range(levels):
    z0=.59+(top-.59)*k/levels;z1=.59+(top-.59)*(k+1)/levels
    for y in (ys,yn):
        beam('Horizontal wall girt',(xw,y,z1),(xe,y,z1),beam_w,.12)
        # The access face has an open bay at the foot.
        if y==yn or k>0:
            a,b=(xw,xe) if k%2 else (xe,xw)
            beam('Wind brace',(a,y,z0),(b,y,z1),beam_w*.56,.084,wood if grade==1 else steel)
    for x in (xw,xe):
        if x==xe:
            # Clear portal for the two downhill chutes.
            for a,b in ((ys,in_y-.55),(in_y+.55,yn)):
                beam('Portal side girt',(x,a,z1),(x,b,z1),beam_w,.12)
        else:beam('Transverse tie',(x,ys,z1),(x,yn,z1),beam_w,.12)
        if k>0 and x!=xe:
            a,b=(ys,yn) if k%2 else (yn,ys)
            beam('End bracing',(x,a,z0),(x,b,z1),beam_w*.52,.070)
    for x in (xw,xe):
        for y in (ys,yn):
            box('Bolted column splice',(x,y,z1-.18),(beam_w+.038,beam_w+.038,.29),steel,.005)
# Separate ladder flights on the south service strip. Each enters through a cut-out in its landing.
lx0=xw+.17;lx1=xe-.13; ly=ys+.25;back=ys+.89
flight_top=H-.68
for i in range(levels):
    lx=xw+(.76 if i%2==0 else 1.57)
    z0=.14+(flight_top-.14)*i/levels;z1=.14+(flight_top-.14)*(i+1)/levels
    for dx in (-.25,.25):
        shaft('Ladder stile',(lx+dx,ly,z0),(lx+dx,ly,z1+.97),.027,steel)
    steps=math.ceil((z1-z0)/.28)
    for j in range(1,steps+1):
        z=z0+(z1-z0)*j/steps-.03
        shaft('Non-slip ladder rung',(lx-.25,ly,z),(lx+.25,ly,z),.019,bright)
    deckbox(lx0,lx-.32,ys+.045,back,z1,steel);deckbox(lx+.32,lx1,ys+.045,back,z1,steel)
    deckbox(lx-.32,lx+.32,ly+.20,back,z1,steel)
    for y in (ys+.045,back):
        beam('Landing carrier',(lx0,y,z1-.085),(lx1,y,z1-.085),.067)
    for xx in (lx0,lx1):
        beam('Landing knee',(xx,ys,z1-.54),(xx,back,z1-.06),.055)
        shaft('Guard post',(xx,ys+.04,z1+.01),(xx,ys+.04,z1+.96),.024,yellow)
    for h in (.50,.96):
        shaft('Service guardrail',(lx0,ys+.04,z1+h),(lx1,ys+.04,z1+h),.024,yellow)

section('Lift 02 | Chain elevator, buckets and drive')
r=.28 if not big else .34
boot=.37 if not big else .43
ax=H-r
shaft('Head axle',(hx,in_y-.48,ax),(hx,in_y+.59,ax),.080,bright)
shaft('Boot axle',(hx,in_y-.47,boot),(hx,in_y+.50,boot),.063,bright)
for z in (ax,boot):
    for yy in (in_y-.27,in_y+.27):
        rod('Chain wheel',(hx,yy-.027,z),(hx,yy+.027,z),r,steel,36)
    for yy in (in_y-.44,in_y+.44):
        box('Shaft bearing',(hx,yy,z),(.25,.14,.23),green)
        beam('Bearing bearer',(xw,yy,z-.14),(hx+.48,yy,z-.14),.10)
for yy in (in_y-.27,in_y+.27):
    pts=[]
    for x,z,sign in ((hx,ax,1),(hx,boot,-1)):
        for i in range(25):
            a=i*math.pi/24
            pts.append((x-sign*r*math.cos(a),yy,z+sign*r*math.sin(a)))
    line('Twin lift chain',pts,.022,ink,True)
def bucket(x,z,angle):
    global group
    mount=empty('Scoop attachment');mount.location=(x,in_y,z);mount.rotation_euler.y=angle;group=mount
    # Open scoops face forward on the rising leg, invert after passing over the head.
    outline=[(0,-.14),(-.18,-.13),(-.27,.10),(-.04,.15)]
    for i in (0,1,3):
        j=(i+1)%4;a,h=outline[i];b,k=outline[j]
        slab('Bucket wear plate',[(a,-.27,h),(a,.27,h),(b,.27,k),(b,-.27,k)],(.009,0,-.007),cast,.002)
    for yy in (-.27,.27):slab('Bucket cheek',[(a,yy,h) for a,h in outline],(0,.014,0),steel,.001)
    group=None
for j in range(math.ceil((ax-boot)/.58)):
    z=boot+(j+.3)*(ax-boot)/math.ceil((ax-boot)/.58)
    bucket(hx-r,z,0);bucket(hx+r,z,math.pi)
bucket(hx,H,math.pi/2)
# Single low receiving shoe meets the rising buckets above their return bend.
trough('West intake',(-end,in_y,.80-slab_rise),(hx-r-.16,in_y,boot+.12),.60,.58,.21)
for yy in (in_y-.43,in_y+.43):
    beam('Elevator guide',(hx,yy,boot+.25),(hx,yy,ax-.22),.075)
if grade==1:
    shaft('Ground geared drive shaft',(hx,in_y-.83,boot),(hx,in_y-.44,boot),.041,bright)
    for rr in (.15,.32):hoop('Hand-chain wheel',hx,in_y-.83,boot+.09,rr,steel)
    for i in range(6):
        a=i*math.pi/3
        beam('Drive wheel spoke',(hx,in_y-.83,boot+.09),(hx+.30*math.cos(a),in_y-.83,boot+.09+.30*math.sin(a)),.043)
    box('Reduction housing',(hx,in_y-.60,boot+.04),(.38,.30,.36),steel,.025)
    shaft('Crank grip',(hx+.30,in_y-.84,boot+.09),(hx+.30,in_y-1.03,boot+.09),.028,wood)
else:
    box('Head bevel reducer',(hx,in_y+.55,ax),(.33,.29,.37),green,.025)
    shaft('Drive motor body',(hx-.25,in_y+.51,ax+.29),(hx+.18,in_y+.51,ax+.29),.17,green)
    for i in range(9):
        xx=hx-.2+i*.041
        rod('Drive motor fin',(xx,in_y+.51,ax+.29),(xx+.010,in_y+.51,ax+.29),.187,steel,20)
    box('Motor feet',(hx,in_y+.51,ax+.13),(.46,.26,.055),steel)
    line('Protected motor feeder',[(hx,in_y+.61,ax+.37),(hx,in_y+.70,ax+.50),(xw+.16,in_y+.70,ax+.50),(xw+.16,in_y+.70,.60)],.030,ink)

section('Lift 03 | Fixed grizzly, fines pan and divided gravity chute')
x0=hx+.27
x1=cx-.28
trough('Head discharge hood',(hx+.14,in_y,H+.015),(x0+.015,in_y,H-.145),.54,.51,.13)
for j in range(-4,5):
    yy=in_y+j*.060
    beam('Downhill grizzly bar',(x0,yy,H-.16),(x1,yy,H-.74),.028,.048,bright)
for frac in (.05,.57,.95):
    x=x0+(x1-x0)*frac;z=H-.16-.58*frac-.053
    beam('Grizzly cross bearer',(x,in_y-.30,z),(x,in_y+.30,z),.058)
for sign in (-1,1):
    yy=in_y+sign*.27
    slab('Screen cheek',[(x0,yy,H-.16),(x1,yy,H-.74),(x1,yy,H-.59),(x0,yy,H+.03)],(0,sign*.019,0),iron)
trough('Undersize catch pan',(x0-.02,in_y,H-.44),(x1,in_y+hand*.055,H-1.03),.57,.27,.09)
trough('Fines feed',(x1,in_y+hand*.055,H-1.03),(cx,in_y+hand*lane_width/2,H-1.29),.27,lane_width-.016,.09)
trough('Oversize lip',(x1,in_y,H-.75),(cx,in_y-hand*lane_width/2,H-1.29),.52,lane_width-.016,.13)
# The elevator and the divided drop are separate, straight, stationary axes.
# Alternating ledges in each drop box arrest the rock before the inclined gallery.
target_x={1:-3.12,2:-2.04,3:-4.68}[grade]+shift
target_z={1:1.57,2:2.35,3:5.02}[grade]+.03
knee_z={1:2.36,2:9.28,3:20.58}[grade]
landing_x={1:target_x,2:-.88,3:-7.55}[grade]
belt_z=target_z+.52
lip_z=target_z if grade==1 else belt_z+.16
upper=H-1.30
rear=cx-.09;front=cx+.40
for j in range(2):
    a=in_y+(j-1)*lane_width;b=a+lane_width
    ztop=upper+.10
    if j==0:
        box('Back of divided drop',((front+rear)/2,a,(ztop+knee_z)/2),(front-rear,.021,ztop-knee_z),steel)
    box('Drop side or separator',((front+rear)/2,b,(ztop+knee_z)/2),(front-rear,.021,ztop-knee_z),cast)
    box('Vertical wear liner',(rear,(a+b)/2,(ztop+knee_z)/2),(.022,b-a,ztop-knee_z),iron)
    shelves=math.ceil((upper-knee_z)/1.05)
    for n in range(shelves):
        z=upper-(n+.50)*(upper-knee_z)/shelves
        start=front if n%2==0 else rear;inside=start+(-.19 if n%2==0 else .19)
        slab('Rock box impact ledge',[(start,a,z+.08),(inside,a,z),(inside,b,z),(start,b,z+.08)],(0,0,-.025),cast)
        if n%2==0:box('Impact door',(front,(a+b)/2,z+.12),(.025,b-a,.26),green)
    trough('Drop box discharge',(rear,(a+b)/2,knee_z+.38),(front,(a+b)/2,knee_z),lane_width-.006,lane_width-.006,.23)
for xx in (rear,front):
    for yy in (in_y-lane_width-.024,in_y+lane_width+.024):
        beam('Drop box upright',(xx,yy,.32),(xx,yy,upper+.12),.049)
        base_channels('Drop box',xx,yy,.32,.049,upper+.12)
        box('Drop pedestal',(xx,yy,.16),(.14,.14,.32),conc)
for k in range(math.ceil((upper-knee_z)/1.55)+1):
    z=knee_z+(upper-knee_z)*k/math.ceil((upper-knee_z)/1.55)
    beam('Drop clamp',(rear,in_y-lane_width-.03,z),(rear,in_y+lane_width+.03,z),.055)
for sign in (-1,1):
    yy=in_y+sign*lane_width/2
    out_y=in_y+sign*(.21 if grade==1 else .22)
    trough('Straight gravity race',(front,yy,knee_z),(landing_x,out_y,lip_z),lane_width-.008,.33 if grade==1 else .40,.15)
    line('Inspection edge',[(front,yy+sign*lane_width/2,knee_z+.15),(landing_x,out_y+sign*.18,lip_z+.15)],.017,coarse if sign==1 else fine)
assert front<landing_x and H>upper>knee_z>lip_z
def trestle_row(x0,x1,z0,z1,spacing,spread,base_y,deck_offset):
    spans=math.ceil((x1-x0)/spacing)
    for i in range(spans+1):
        t=i/spans;x=x0+(x1-x0)*t;z=z0+(z1-z0)*t
        for sy in (-1,1):
            y=base_y+sy*spread
            width=.14 if big else .10
            box('Trestle foundation',(x,y,.12),(.43,.40,.24),conc)
            beam('Trestle column',(x,y,.24),(x,y,z),width)
            base_channels('Conveyor trestle',x,y,.24,width,z+deck_offset)
        beam('Cross-saddle',(x,base_y-spread,z),(x,base_y+spread,z),.14)
        levels=math.ceil(z/3.5)
        for k in range(levels):
            za=.34+(z-.55)*k/levels;zb=.34+(z-.55)*(k+1)/levels
            d=1 if k%2 else -1
            beam('Transverse stiffener',(x,base_y-spread*d,za),(x,base_y+spread*d,zb),.075)
        if i<spans:
            nx=x+(x1-x0)/spans;nz=z+(z1-z0)/spans
            for sy in (-1,1):
                y=base_y+sy*spread
                beam('Longitudinal head girder',(x,y,z),(nx,y,nz),.15,.22)
                beam('Lower chord',(x,y,z-.72),(nx,y,nz-.72),.10)
                if i%2==0:
                    tiers=math.ceil(min(z,nz)/3.7)
                    for k in range(tiers):
                        a=.30+(z-1.10)*k/tiers
                        b=.30+(nz-1.10)*(k+1)/tiers
                        beam('Longitudinal pier brace',(x,y,a),(nx,y,b),.092)
                        beam('Pier tie',(x,y,a),(nx,y,.30+(nz-1.10)*k/tiers),.075)
                for k in range(4):
                    u=k/4;v=(k+1)/4
                    beam('Gallery truss web',(x+(nx-x)*u,y,z+(nz-z)*u-(k%2)*.72),(x+(nx-x)*v,y,z+(nz-z)*v-((k+1)%2)*.72),.069)
if grade>1:
    start=xe+.38
    trestle_row(start,landing_x-.18,knee_z+(lip_z-knee_z)*(start-front)/(landing_x-front)-.12,lip_z-.13,4.6,.54,in_y,.13)
    section('Lift 05 | Powered transfer gallery')
    reuse(mine/'ore-sorter-g2/build.py','conveyor motor')
    reuse(mine/'ore-sorter-g3/build.py','built_belt span')
    belt=ink
    head_x=target_x-.50;tail_x=landing_x-.46
    built_belt('Level transfer conveyor',(tail_x,in_y,belt_z-.12),(head_x,in_y,belt_z-.12),.98,.12)
    beam('Centre divider on carry run',(tail_x,in_y,belt_z+.087),(head_x,in_y,belt_z+.087),.025,.117)
    for sy in (-1,1):
        yy=in_y+sy*.50
        beam('Skirt plate',(tail_x,yy,belt_z+.04),(head_x,yy,belt_z+.04),.03,.14,green)
        y0=in_y+sy*.23;y1=in_y+sy*(.25 if big else .21)
        trough('Discharge to finishing line',(head_x+.05,y0,belt_z-.01),(target_x,y1,target_z),.46,.27,.11)
    trestle_row(tail_x+.14,head_x-.18,belt_z-.34,belt_z-.34,4.5,.64,in_y,.34)
    if big:
        # A service gallery runs beside the long transfer belt, with a landing ladder.
        n=math.ceil((head_x-tail_x)/3)
        for j in range(n+1):
            xx=tail_x+(head_x-tail_x)*j/n
            beam('Walkway outrigger',(xx,in_y-.59,belt_z-.39),(xx,in_y-1.52,belt_z-.39),.094)
            shaft('Safety stanchion',(xx,in_y-1.46,belt_z-.31),(xx,in_y-1.46,belt_z+.68),.03,yellow)
        for h in (.20,.68):
            shaft('Gallery rail',(tail_x,in_y-1.46,belt_z+h),(head_x,in_y-1.46,belt_z+h),.027,yellow)
        box('Galvanised maintenance deck',((tail_x+head_x)/2,in_y-1.06,belt_z-.32),(head_x-tail_x,.85,.072),zinc)
        for yy in (in_y-1.32,in_y-.83):
            shaft('End access ladder stile',(tail_x-.16,yy,.12),(tail_x-.16,yy,belt_z+.65),.029,steel)
        for j in range(1,math.ceil((belt_z-.32)/.28)):
            z=j*.28;shaft('Access rung',(tail_x-.16,in_y-1.32,z),(tail_x-.16,in_y-.83,z),.023,bright)
        for i in range(n):
            if i%4 in (1,2):
                xx=tail_x+(i+.5)*(head_x-tail_x)/n
                for sx in (-1,1):
                    for sy in (-1,1):
                        beam('Gallery cover stanchion',(xx+sx*1.04,in_y+sy*.58,belt_z-.26),(xx+sx*1.04,in_y+sy*.58,belt_z+1.03),.059)
                for sy in (-1,1):
                    folded('Pitched inspection hood',lambda x,y,h:(x,y,belt_z+1.26-.29*abs(y-in_y)+h),xx-1.25,xx+1.25,lambda _:in_y+max(0,sy*.66),lambda _:in_y+min(0,sy*.66),zinc)
if grade<3:
    j=xe+.15 if grade==1 else shift-2.44;ridge=3.18 if grade==1 else 3.76;eave=ridge-.65
    for sy in (-1.73,1.73):
        beam('Low shed transition post',(j,sy,.12),(j,sy,eave),.091)
        beam('Cut-end rafter',(j,sy,eave),(j,0,ridge),.093)

skin=section('Lift 04 | Sectionable headhouse walls and roof')
height=[1.33,2.16,3.48][grade-1];bottom=H-height
clad=zinc if grade==1 else iron
for j in range(4):
    a=xw+(xe-xw)*j/4;b=xw+(xe-xw)*(j+1)/4
    folded('Rear headhouse cladding',lambda u,v,h:(u,yn+.028+h,v),a,b,lambda _:H+.32,lambda _:bottom,clad)
    # Open viewing bay at the front, flanked by two sheeted spandrels.
    if j in (0,3):
        folded('Front weather panel',lambda u,v,h:(u,ys-.026-h,v),a,b,lambda _:H+.30,lambda _:bottom,clad)
    if grade>1:
        box('Clerestory pane',((a+b)/2,ys-.038,H+.10),(b-a-.04,.042,.32),glaze)
        box('Window mullion',(a,ys-.071,H+.10),(.054,.060,.38),steel)
for xx in (xw,xe):
    for j in range(3):
        a=ys+(yn-ys)*j/3;b=ys+(yn-ys)*(j+1)/3
        folded('End wall',lambda u,v,h:(xx+h,u,v),a,b,lambda _:H+.29,lambda _:bottom,clad)
    beam('Head sill',(xx,ys,bottom),(xx,yn,bottom),.13)
for yy in (ys,yn):
    beam('Head sill',(xw,yy,bottom),(xe,yy,bottom),.13)
    beam('Eaves rail',(xw-.08,yy,H+.34),(xe+.09,yy,H+.34),.12)
ridge_y=(ys+yn)/2
for a,b in ((ys-.12,ridge_y),(ridge_y,yn+.12)):
    def roof(x,y,h):
        return (x,y,H+.37+.16*((yn-ys)/2+.12-abs(y-ridge_y))+h)
    folded('Pitched corrugated cap',roof,xw-.10,xe+.12,lambda _:b,lambda _:a,zinc)
    for xx in (xw,xe):
        beam('Gable rafter',roof(xx,a,-.05),roof(xx,b,-.05),.094)
if grade==3:
    for j in range(7):
        z=bottom+.23+j*.42
        for xx in (xw,xe):
            beam('Insulated cassette seam',(xx-.020,ys,z),(xx-.020,yn,z),.035,.030,bright)

if grade>1:
    reuse(mine/'shaft-depth-works-g1/build.py','elbow_run')
    reuse(mine/'concentrate-beneficiation-g2/build.py','profile')
    shell=surface('Dust plant | warm grey enamel',[(.25,.27,.24),(.45,.48,.43)],5,.33)
    rubber=material('Dust plant | dust seals',(.045,.040,.032),.84)
    def duct(name,points,r,mat=zinc):
        elbow_run(name,points,r,mat,r*2.1)
        for p,q in zip(points,points[1:]):
            a,b=Vector(p),Vector(q);v=(b-a).normalized()
            if (b-a).length>r*5:
                c=(a+b)/2
                rod('Bolted duct joint',c-v*.032,c+v*.032,r+.033,steel,28)
    def grate_hood(x):
        # The open base straddles both runs. Its sloping bottom seats against the chute cheeks.
        def race_z(u):
            return knee_z+(lip_z-knee_z)*(u-front)/(landing_x-front)
        dx=1.02 if big else .62
        bottom=[(x+i*dx,in_y+j*.46,race_z(x+i*dx)+.135) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        h=race_z(x-dx)+.47
        throat=.24 if big else .17
        top=[(x+i*throat,in_y+j*throat,h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        mesh('Open extraction hood',bottom+top,[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],green)
        line('Rolled hood base',bottom,.029,bright,True)
        return (x,in_y,h)
    def fan(x,y,scale):
        """Direct-driven fan with a radial casing, axial inlet and tangential discharge."""
        S=scale; z=1.22*S; extent=.27*S
        def pc(dx,dy,dz):return (x+dx*S,y+dy*S,z+dz*S)
        box('Fan inertia plinth',(x+.12*S,y-.16*S,.13*S),(2.02*S,1.89*S,.26*S),conc)
        for dx in (-.40,.39):
            box('Fan pedestal',pc(dx,0,-.70),(.12*S,.52*S,.86*S),steel)
        outline=[]
        for i in range(61):
            a=math.pi*.5-i*math.tau/60;r=(.62+.29*i/60)*S
            outline.append((x+r*math.cos(a),z+r*math.sin(a)))
        outline.extend([(x+.99*S,z+.91*S),(x+.99*S,z+.62*S)])
        loft('Scroll fan casing',[[(px,y+dy,pz) for px,pz in outline] for dy in (-extent,extent)],green,.013)
        for dy in (-extent,extent):
            line('Bolted scroll flange',[(px,y+dy,pz) for px,pz in outline],.023*S,bright,True)
        eye=pc(0,.54,0)
        rod('Suction eye',pc(0,.22,0),eye,.24*S,zinc,36)
        shaft('Drive coupling',pc(0,-.27,0),pc(0,-.48,0),.11*S,bright)
        rod('Electric motor',pc(0,-.45,0),pc(0,-1.01,0),.29*S,green,36)
        for j in range(8):
            a=-.49-.063*j
            rod('Motor cooling fin',pc(0,a,0),pc(0,a-.019,0),.315*S,steel,28)
        box('Motor pedestal',pc(0,-.71,-.66),(.45*S,.49*S,.83*S),steel)
        for j in range(-2,3):
            dx=.078*j;dz=math.sqrt(.25**2-dx*dx)
            shaft('Motor endshield grille',pc(dx,-1.016,-dz),pc(dx,-1.016,dz),.014*S,ink)
        box('Motor terminal box',pc(0,-.72,.29),(.24*S,.29*S,.15*S),green)
        nose=pc(.99,0,.765)
        duct('Clean air discharge',[nose,pc(1.37,0,.765),pc(1.37,0,2.05)],.19*S)
        for j in range(3):
            yy=(j-1)*.091*S
            shaft('Discharge grille bar',pc(1.23,yy/S,2.06),pc(1.51,yy/S,2.06),.012*S,steel)
        return eye
    def footing(x,y,z,carried_z):
        base_channels('Plant support',x,y,.305,.107,carried_z)
        box('Bolted plant footing',(x,y,.13),(.33,.33,.26),conc)
        box('Column sole plate',(x,y,.28),(.29,.29,.047),steel,.008)
        beam('Equipment support',(x,y,.30),(x,y,z),.107)
    def sealed_bin(x,y,h,r):
        profile('Lidded fines drum',x,y,[(.12,r*.91),(.18,r),(h-.09,r),(h,r*.96)],green)
        for z in (.20,h*.57,h-.055):
            rod('Rolled drum band',(x,y,z-.025),(x,y,z+.025),r+.022,steel,40)
    if grade==2:
        section('Dust plant | TL3 cyclone, catch drum and induced-draught fan')
        x,y=-6.84,-.59
        sealed_bin(x,y,1.04,.43)
        profile('Cyclone cone and barrel',x,y,[(1.04,.15),(1.27,.15),(3.19,.70),(4.41,.70),(4.57,.32)],zinc)
        for z,r in ((1.21,.175),(3.2,.73),(4.40,.73)):
            rod('Cyclone shell flange',(x,y,z-.035),(x,y,z+.035),r,steel,40)
        for dx in (-.55,.55):
            for dy in (-.55,.55):
                footing(x+dx,y+dy,3.30,4.57)
                beam('Cyclone saddle bracket',(x+dx,y+dy,3.22),(x+dx*.72,y+dy*.72,3.28),.10)
        for sy in (-1,1):
            beam('Collector frame knee',(x-.55,y+sy*.55,2.30),(x+.55,y+sy*.55,3.16),.064)
        hood=grate_hood(-5.43); px,_,pz=hood
        duct('Dust pickup to tangential cyclone inlet',[hood,(px,in_y,pz+.40),(px,-1.13,pz+.40),(px,-1.13,4.11),(x+.33,-1.13,4.11)],.16)
        eye=fan(-3.42,-.76,.88)
        duct('Vortex finder to induced-draught fan',[(x,y,4.52),(x,y,5.25),(x+.97,y,5.25),(x+1.40,.14,5.25),(eye[0],.14,5.25),(eye[0],.14,eye[2]),eye],.201)
        # Service the cyclone inspection cover from its own landing.
        deck_z=2.46
        box('Cyclone landing',(-5.95,-1.18,deck_z),(.80,.92,.075),zinc)
        for yy in (-1.54,-.81):
            beam('Landing cantilever',(-6.40,yy,deck_z-.56),(-5.56,yy,deck_z-.065),.063)
        for xx in (-6.32,-5.57):
            for yy in (-1.60,-.81):
                shaft('Landing upright',(xx,yy,deck_z),(xx,yy,deck_z+.94),.022,yellow)
            for h in (.47,.94):
                shaft('Landing side rail',(xx,-1.60,deck_z+h),(xx,-.81,deck_z+h),.022,yellow)
        for xx in (-6.19,-5.72):
            shaft('Inspection ladder stile',(xx,-1.77,.14),(xx,-1.77,deck_z+.94),.026,steel)
            for z in (.35,deck_z):beam('Ladder stand-off',(xx,-1.77,z),(xx,-1.57,z),.044)
        for i in range(1,10):
            shaft('Ladder rung',(-6.19,-1.77,i*.26),(-5.72,-1.77,i*.26),.019,bright)
        rod('Cyclone cleanout door',(x+.36,y-.36,3.24),(x+.50,y-.50,3.24),.24,cast,28)
        xx=-4.56
        beam('Duct saddle arm',(xx,.46,4.87),(xx,.14,5.03),.064)
        beam('Pickup duct support',(px,-1.13,4.78),(xx,.46,4.10),.063)
        # Differential head across the plant is read at ground level.
        box('Local gauge board',(-6.28,-1.19,1.48),(.29,.07,.45),steel)
        for z in (1.36,1.56):
            rod('Analogue pressure dial',(-6.28,-1.22,z),(-6.28,-1.26,z),.074,shell,28)
            line('Gauge needle',[(-6.28,-1.265,z),(-6.24,-1.265,z+.034)],.006,ink)
    else:
        section('Dust plant | TL4 three-compartment pulse-jet baghouse')
        x,y=-22.15,-2.71
        length=7.2; width=2.48;lo=4.45;hi=8.90
        box('Filter casing',(x,y,(lo+hi)/2),(length,width,hi-lo),shell,.065)
        for i in range(3):
            xx=x+(i-1)*2.4
            def rect_ring(z,dx,dy):
                return [(xx+a*dx,y+b*dy,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
            loft('Tapered filter hopper',[rect_ring(1.82,.23,.23),rect_ring(lo,1.175,1.205)],green,.023)
            sealed_bin(xx,y,1.29,.57)
            rod('Rotary airlock barrel',(xx-.30,y,1.58),(xx+.30,y,1.58),.25,cast,28)
            box('Airlock discharge boot',(xx,y,1.40),(.42,.40,.31),steel)
            box('Hopper neck',(xx,y,1.78),(.45,.43,.23),cast)
            rod('Airlock geared drive',(xx+.29,y,1.58),(xx+.54,y,1.58),.13,green,24)
            for sx in (-.73,.73):
                box('Filter access leaf',(xx+sx*.72,y-width/2-.023,6.50),(.96,.067,3.15),green,.035)
                box('Filter access handle',(xx+sx*.72+.30,y-width/2-.087,6.45),(.042,.10,.32),yellow,.012)
            box('Filter roof hatch',(xx,y,hi+.05),(2.21,1.77,.12),zinc,.04)
            for dx in (-.88,.88):
                box('Hatch hinge',(xx+dx,y+.74,hi+.138),(.16,.19,.056),steel)
            for sy in (-1,1):
                xx0=xx-1.19
                footing(xx0,y+sy*1.04,lo,hi)
                beam('Hopper-frame knee',(xx0,y+sy*1.04,lo-1.28),(xx0+.86,y+sy*1.04,lo-.05),.092)
                beam('Shell stiffener',(xx0,y+sy*1.26,lo),(xx0,y+sy*1.26,hi),.108)
        for sy in (-1,1):
            footing(x+3.57,y+sy*1.04,lo,hi)
            for z in (lo,7.90,hi):
                beam('Filter horizontal rail',(x-3.61,y+sy*1.26,z),(x+3.61,y+sy*1.26,z),.12,.16)
        px=-23.95;hood=grate_hood(px)
        duct('Hood to dirty air plenum',[hood,(px,0,hood[2]+.64),(px,-2.30,hood[2]+.64),(px,-2.30,11.0),(-26.49,-2.30,11.0),(-26.49,-2.30,5.30),(x-3.57,-2.30,5.30)],.34)
        for z in (6.2,8.3):
            beam('Dirty duct wall bracket',(-26.49,-2.30,z),(x-3.58,-2.30,z),.10)
        # A service fitter can stand in front of each door and climb on to the hatch deck.
        walk_z=4.70
        yfront=y-width/2
        xs=[x-3.57+i*1.19 for i in range(7)]
        front_rail=yfront-.91
        for xx in xs:
            beam('Service deck outrigger',(xx,yfront+.08,walk_z-.11),(xx,front_rail,walk_z-.11),.115)
            beam('Deck knee',(xx,yfront+.17,walk_z-.84),(xx,front_rail,walk_z-.13),.081)
            shaft('Service stanchion',(xx,front_rail,walk_z),(xx,front_rail,walk_z+1.00),.028,yellow)
        for a,b in zip(xs,xs[1:]):
            box('Galvanised service tread',((a+b)/2,front_rail+.46,walk_z),(b-a-.013,.92,.073),zinc)
        for h in (.5,1.0):
            shaft('Front crash rail',(xs[0],front_rail,walk_z+h),(xs[-1],front_rail,walk_z+h),.028,yellow)
        beam('Deck toe board',(xs[0],front_rail,walk_z+.08),(xs[-1],front_rail,walk_z+.08),.043,.16,green)
        lx=xs[-1]+.20
        for yy in (front_rail+.19,front_rail+.68):
            shaft('Service ladder stile',(lx,yy,.10),(lx,yy,walk_z+1.03),.033,steel)
            for h in (walk_z-.10,):
                beam('Ladder bracket',(lx,yy,h),(xs[-1],yy,h),.058)
        box('Service ladder footing',(lx,front_rail+.43,.09),(.30,.81,.18),conc)
        for j in range(1,18):
            shaft('Service ladder rung',(lx,front_rail+.19,j*.27),(lx,front_rail+.68,j*.27),.022,bright)
        upper_x=x-3.26
        for xx in (upper_x-.24,upper_x+.24):
            shaft('Roof access stile',(xx,yfront-.19,walk_z+.10),(xx,yfront-.19,hi+1.0),.029,steel)
            for h in (walk_z+.20,6.7,hi-.12):
                beam('Roof ladder stand-off',(xx,yfront-.19,h),(xx,yfront+.02,h),.048)
        for j in range(1,16):
            shaft('Roof access rung',(upper_x-.24,yfront-.19,walk_z+j*.27),(upper_x+.24,yfront-.19,walk_z+j*.27),.019,bright)
        for xx in xs[1:]:
            shaft('Roof rail stanchion',(xx,yfront,hi),(xx,yfront,hi+.96),.024,yellow)
        for z in (hi+.47,hi+.96):
            shaft('Roof rail',(upper_x+.34,yfront,z),(xs[-1],yfront,z),.023,yellow)
        # Restrain the high pickup riser to its adjacent gallery bent.
        for z in (12.2,15.0):
            beam('Collector inlet stay',(px,-2.30,z),(-23.76,-.54,z-.34),.090)
        # The receiver and compressor supply the pulse header above the bag bank.
        section('Dust plant | compressed air skid and pulse valves')
        rx,ry=-15.74,-2.95
        box('Compressor skid plinth',(rx,ry,.17),(3.75,1.67,.34),conc)
        for xx in (rx-.91,rx+.91):
            box('Receiver saddle',(xx,ry,.63),(.21,1.02,.60),steel)
        rings=[]
        for dx,r in [(-1.54,.08),(-1.48,.32),(-1.31,.54),(-1.09,.63),(1.09,.63),(1.31,.54),(1.48,.32),(1.54,.08)]:
            rings.append([(rx+dx,ry+r*math.cos(j*math.tau/40),1.42+r*math.sin(j*math.tau/40)) for j in range(40)])
        loft('Horizontal air receiver',rings,shell,.012)
        box('Compressor base',(rx,ry,2.05),(1.62,.58,.12),steel)
        box('Compressor enclosure',(rx,ry,2.49),(1.49,.71,.80),green,.048)
        for j in range(8):
            box('Cooler louvre',(rx-.59+j*.102,ry-.37,2.49),(.043,.034,.45),ink,.006)
        duct('Compressor delivery',[(rx+.64,ry,2.70),(rx+1.07,ry,2.70),(rx+1.07,ry,1.98)],.066,bright)
        hdr_y=y-.79
        duct('Pulse air main',[(rx-1.22,ry,1.86),(rx-1.22,ry,3.14),(x+3.88,ry,3.14),(x+3.88,ry,9.34),(x+3.88,hdr_y,9.34),(x-3.38,hdr_y,9.34)],.126,green)
        for i in range(6):
            xx=x-3.03+i*1.20
            duct('Pulse tube',[(xx,hdr_y,9.34),(xx,y+.15,9.34),(xx,y+.15,hi+.11)],.071,bright)
            box('Pulse valve solenoid',(xx,hdr_y+.20,9.45),(.15,.20,.17),ink)
        for xx in (x-3.08,x,x+3.10):
            beam('Header support',(xx,hdr_y,hi+.10),(xx,hdr_y,9.24),.061)
        # An accessible local control panel and hard conduit to the valve bank.
        box('Control pedestal',(rx+1.36,ry-.34,.82),(.15,.15,1.02),steel)
        box('Filter controller',(rx+1.36,ry-.40,1.64),(.62,.33,.74),shell,.025)
        box('Differential pressure readout',(rx+1.36,ry-.573,1.74),(.39,.027,.19),glaze)
        for i,mat in enumerate((green,yellow,coarse)):
            shaft('Status lamp',(rx+1.17+i*.14,ry-.58,1.49),(rx+1.17+i*.14,ry-.60,1.49),.031,mat)
        duct('Control conduit',[(rx+1.36,ry-.40,1.33),(rx+1.36,ry-.40,.46),(rx+1.36,ry+.65,.46),(x+3.82,ry+.65,.46),(x+3.82,ry+.65,9.07),(x+3.82,hdr_y+.20,9.07),(x-3.05,hdr_y+.20,9.07)],.034,steel)
        section('Dust plant | clean-air fan and silencer')
        eye=fan(-11.93,-2.97,1.42)
        duct('Clean air plenum to fan',[(x+3.57,-2.02,8.45),(x+4.24,-2.02,8.45),(x+4.24,-1.28,8.45),(eye[0],-1.28,8.45),(eye[0],-1.28,eye[2]),eye],.34)
        for xx in (-16.65,-12.72):
            footing(xx,-1.27,8.10,8.45)
        # Attenuator surrounds the upturned discharge and vents through a screened cap.
        fx,fy=-11.93+1.37*1.42,-2.97
        profile('Discharge silencer',fx,fy,[(4.51,.275),(4.80,.51),(6.75,.51),(6.99,.40)],zinc)
        for z in (4.84,6.70):
            rod('Silencer band',(fx,fy,z-.025),(fx,fy,z+.025),.54,steel,40)
        for sy in (-.47,.47):footing(fx,fy+sy,4.94,6.99)
        for j in range(5):
            yy=(j-2)*.13;dx=math.sqrt(.38**2-yy**2)
            shaft('Silencer outlet guard',(fx-dx,fy+yy,7.0),(fx+dx,fy+yy,7.0),.017,steel)

if big:
    section('Lower supports | optical tracks')
    # Load paths in the existing finishing line: the first pair of portal bents carries
    # the feed forks, and the two succeeding pairs carry the scanner cowls.
    for ob in list(asset.all_objects):
        if ob.name.startswith('Portal leg web'):
            p=ob.matrix_world.translation
            if min(abs(p.x-shift-u) for u in (-4.15,-2.45,-.10))<.01:
                base_channels('Optical track',p.x,p.y,.243,.150,5.35 if p.x-shift<-3 else 5.29)
for name,carried_z,bars in support_records:
    assert len(bars)==(2 if carried_z>5.0 else 0)
    for bar in bars:
        vs=bar.data.vertices
        n=len(vs)//2
        for i in range(n):
            low,high=vs[i].co,vs[i+n].co
            assert abs(low.x-high.x)<1e-6 and abs(low.y-high.y)<1e-6 and abs(high.z-2)<1e-6
if support_records:
    print('Straight stock check:',sum(bool(bars) for _,_,bars in support_records),
          'reinforced stations;',sum(not bars for _,_,bars in support_records),'below threshold',flush=True)
if grade>1:
    # Raise each root once. Gates, chains, collectors and their parented parts move together.
    bpy.context.view_layer.update()
    ports={o.name:o.matrix_world.translation.copy() for o in asset.all_objects if o.name.startswith('Port_')}
    for o in asset.all_objects:
        if o.parent is None:o.location.z+=slab_rise
    bpy.context.view_layer.update()
    for name,original in ports.items():
        ob=bpy.data.objects[name]
        matrix=ob.matrix_world.copy();matrix.translation=original;ob.matrix_world=matrix
    # Pitch only the short discharge fittings. The running conveyors retain their alignment.
    def fraction(v,a,b):return min(1.,max(0.,(v-a)/(b-a)))
    def outlet_correction(p,north):
        if north:return fraction(p.y,4.10 if big else .46,half_width)*slab_rise
        return fraction(p.x,(7.29 if big else 5.105)+shift,end)*slab_rise
    def follow_chute(obj,north,attachment=None):
        world=obj.matrix_world.copy();inv=world.inverted()
        if obj.data.users>1:obj.data=obj.data.copy()
        if obj.type=='MESH':points=obj.data.vertices
        else:points=[p for spline in obj.data.splines for p in spline.points]
        for v in points:
            p=world@Vector(v.co[:3])
            weight=attachment(p) if attachment else 1.
            p.z-=outlet_correction(p,north)*weight
            q=inv@p
            if obj.type=='CURVE':v.co=(*q,v.co.w)
            else:v.co=q
        if obj.type=='MESH':obj.data.update()
    for ob in asset.all_objects:
        n=ob.name
        if n.startswith(('Underbelt reject crossing','Common reject lip')):
            follow_chute(ob,True)
        elif n.startswith(('Primary ore lined discharge','Open ore ')):
            follow_chute(ob,False)
        elif n.startswith(('Discharge knee','Chute bracket')):
            follow_chute(ob,False)
        elif n.startswith('Reject hanger'):
            follow_chute(ob,True,lambda p:fraction(p.z-slab_rise,.11,1.02))
        elif n.startswith('Liner nameplate bracket'):
            follow_chute(ob,False,lambda p:1-fraction(p.y,1.33,1.394))
        elif n.startswith(('Lip tag mounting tab','Underlip','Product stencil','Reject stencil',
                           'Reject board bracket','Coupling cheek')):
            ob.location.z-=slab_rise
        elif not big and n.startswith(('Iron-bearing rock','Grey reject')):
            c=centre(ob)
            if c.x>shift+5.18:ob.location.z-=outlet_correction(c,False)
            elif abs(c.x-shift-3)<.25 and c.y>1.55 and c.z<1.25:
                ob.location.z-=outlet_correction(c,True)
    coll=section('Civil works | 200 mm reinforced concrete slab')
    # A single solid pour footprint joins the separate machine footings. The narrowed
    # waist of G3 follows its gallery, widening again under the existing finishing bench.
    breaks=([(-end,-5.,3.02),(-7.30,-5.,3.02),(-5.30,-1.90,1.09),
             (14.15,-1.90,1.09),(16.,-5.,5.),(end,-5.,5.)] if big else
            [(-end,-2.,2.),(end,-2.,2.)])
    verts=[];faces=[]
    for j,(xx,ya,yb) in enumerate(breaks):
        verts.extend([(xx,ya,0),(xx,yb,0),(xx,yb,slab_rise),(xx,ya,slab_rise)])
        if j:
            k=4*j
            faces.extend((k-4+i,k-4+(i+1)%4,k+(i+1)%4,k+i) for i in range(4))
    faces.extend([(0,3,2,1),tuple(range(len(verts)-4,len(verts)))])
    slab_obj=mesh('Continuous cast slab',verts,faces,conc,.008)
    slab_obj['thickness_m']=slab_rise
    def slab_edges(x):
        for (x0,a0,b0),(x1,a1,b1) in zip(breaks,breaks[1:]):
            if x0-.005<=x<=x1+.005:
                u=fraction(x,x0,x1)
                return a0+(a1-a0)*u,b0+(b1-b0)*u
        raise AssertionError(x)
    seam=material('Foundation | saw-cut concrete joint',(.095,.092,.079),.97)
    for x in range(int(-end)+4,int(shift-original_end),4):
        a,b=slab_edges(x)
        box('Concrete control joint',(x,(a+b)/2,slab_rise+.0006),(.014,b-a-.04,.001),seam,0)
    bpy.context.view_layer.update()
    for name,z in ports.items():
        assert (bpy.data.objects[name].matrix_world.translation-z).length<1e-4
    for ob in asset.all_objects:
        if ob.name.startswith(('Independent spread footing','Trestle foundation','Drop pedestal',
                              'Bolted plant footing','Fan inertia plinth','Compressor skid plinth',
                              'Service ladder footing','Bench foundation','16 x 10 metre bench')):
            for pt in bounds(ob):
                a,b=slab_edges(pt.x)
                assert a-.004<=pt.y<=b+.004,(ob.name,tuple(pt))
            assert abs(min(p.z for p in bounds(ob))-slab_rise)<.002,ob.name
    # Measure the physical liner surface at each boundary against its saved game socket.
    liners={'Port_mixed_in':'West intake liner','Port_reject_out':'Common reject lip liner' if big else 'Underbelt reject crossing liner',
            'Port_primary_ore_out':'Open ore 1 discharge liner' if big else 'Primary ore lined discharge liner'}
    if big:liners.update({'Port_ore_2_out':'Open ore 2 discharge liner','Port_ore_3_out':'Open ore 3 discharge liner'})
    for name,liner in liners.items():
        obj=bpy.data.objects[liner];p=ports[name];idx=1 if name=='Port_reject_out' else 0
        vs=[obj.matrix_world@v.co for v in obj.data.vertices]
        edge=[v for v in vs if abs(v[idx]-p[idx])<.001 and abs(v.z-p.z)<.001]
        assert len(edge)==2 and ((edge[0]+edge[1])/2-p).length<.001,(name,edge,p)
    asset['foundation_rise_m']=slab_rise
    print('SLAB verified all footing contacts and',len(liners),'physical mouths at 0.80 m',flush=True)

asset['lift_turnover_m']=H
asset['process']='Vertical bucket elevator, fixed bar screen, straight divided drop, downhill races and low finishing line'
# Check the complete evaluated geometry, including overhangs and newly added parts.
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
hi=[-1e4]*3;lo=[1e4]*3
for o in asset.all_objects:
    if o.type not in {'MESH','CURVE','FONT'}:continue
    ev=o.evaluated_get(deps);geo=ev.to_mesh()
    for v in geo.vertices:
        p=ev.matrix_world@v.co
        for k in range(3):
            hi[k]=max(hi[k],p[k]);lo[k]=min(lo[k],p[k])
        assert abs(p.x)<=end+.031 and abs(p.y)<=half_width+.031,(o.name,tuple(p))
    ev.to_mesh_clear()
print('MEASURED',grade,H,lo,hi,flush=True)
coll=collection('Review | Floor, cameras and lights',scene)
ground=material('Review | warm grey ground',(.32,.32,.29),.88)
box('Studio floor',(0,0,-.145),(450,450,.22),ground,0)
world=bpy.data.worlds.new('Overcast sky');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.74,.81,.91,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.71
scene.world=world
sun=bpy.data.lights.new('Afternoon light','SUN');sun.energy=2.8;sun.angle=math.radians(14)
ob=bpy.data.objects.new('Afternoon light',sun);coll.objects.link(ob)
ob.rotation_euler=Vector((.62,.48,-.94)).to_track_quat('-Z','Y').to_euler()
light('Front softbox',(1,-15,H*.72),1700,12,(1,.89,.77),(0,0,H*.43))
scene.render.engine='CYCLES';scene.cycles.samples=8;scene.cycles.use_denoising=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.threads_mode='FIXED';scene.render.threads=6
cam=camera('Three-quarter | complete',(0,0,H*.50),(12,-48,14),{1:21.7,2:31.5,3:76}[grade])
scene.camera=cam;scene.render.resolution_x=1500;scene.render.resolution_y=980
scene.render.filepath='//whole.png'
side_cam=camera('Side elevation',(0,0,H*.53),(0,-72,0),{1:20.5,2:29,3:70}[grade])
cut_cam=camera('Open headhouse | gravity path',((xw+xe)/2,in_y*.45,H*.51),(5,-36,7),H*1.19+1.4)
side=scene.copy();side.name='02 | Side elevation';side.camera=side_cam
side.render.resolution_x=1600;side.render.resolution_y=1000;side.render.filepath='//side.png'
cut=scene.copy();cut.name='03 | Gravity section';cut.camera=cut_cam
cut.render.resolution_x=730;cut.render.resolution_y=1080;cut.render.filepath='//gravity.png'
layer=cut.view_layers[0].layer_collection.children[asset.name]
layer.children[skin.name].exclude=True
# Omit access equipment in the sectional review so the two channels are visible.
layer.children['Lift 01 | Footings, braced bents and access'].exclude=True
views=[scene,side,cut]
if grade>1:
    detail=scene.copy();detail.name='04 | Equipment beneath gravity gallery'
    focus=(-5.06,-.2,3.64) if grade==2 else (-18.7,-1.4,6.2)
    detail.camera=camera('Dust plant review',focus,(6,-30,9),13.2 if grade==2 else 27.5)
    detail.render.resolution_x=1550;detail.render.resolution_y=1060
    detail.render.filepath='//equipment.png';views.append(detail)
    base_view=scene.copy();base_view.name='05 | Lower tower and descending bents'
    focus=(xw+2.4,.25,2.18) if grade==2 else (xw+5.1,.15,3.0)
    base_view.camera=camera('Receiving-side foundations',focus,(-10,26,6),10.7 if grade==2 else 18.9)
    base_view.render.resolution_x=1500;base_view.render.resolution_y=840
    base_view.render.filepath='//supports.png';views.append(base_view)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/f'ore-sorter-g{grade}-lift.blend'),compress=True)
for sc in views:
    bpy.ops.render.render(write_still=True,scene=sc.name)
