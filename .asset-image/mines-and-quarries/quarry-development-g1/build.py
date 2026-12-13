"""Build the G1 starter quarry. Run in background Blender; all units are metres."""
import ast
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent
mine = base.parent
rng = random.Random(3372)
sin, cos = math.sin, math.cos
bpy.ops.wm.read_factory_settings(use_empty=True)
flat = bpy.context.scene
flat.name = '01 | Level approach'
slope = bpy.data.scenes.new('02 | Hillside approach')
detail = bpy.data.scenes.new('03 | Wedge line')
scenes = [flat, slope, detail]

def reuse(path, names):
    nodes = [n for n in ast.parse(path.read_text()).body
             if isinstance(n, ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), globals())

reuse(mine.parent/'pickups/build_pickup.py', 'setup finish mesh box rod line loft slab')
reuse(mine/'mine-control-g1/build.py', 'material textured collection')
reuse(mine/'mine-control-g2/build.py', 'surface light camera')
steel = surface('Forged steel | worked black',[(.041,.044,.038),(.117,.114,.093),(.24,.20,.145)],7,.60)
reuse(mine/'mine-control-g2/build.py', 'girder masonry')
group = None
asset = collection('Quarry Development G1', *scenes)
asset.asset_mark()
asset.asset_data.description = 'Single exposed limestone face with marked working strip, plug-and-feather split and tool shelter.'
asset['Footprint metres'] = [10,6]

def section(name):
    global coll
    coll = collection(name)
    asset.children.link(coll)

lime = []
for i,k in enumerate((.82,.94,1.03,1.12)):
    lime.append(textured('Bedded limestone '+str(i+1),[(p,tuple(c*k for c in rgb)) for p,rgb in [
        (.18,(.15,.14,.113)),(.37,(.30,.275,.21)),(.47,(.46,.411,.317)),(.53,(.365,.35,.294)),
        (.62,(.54,.507,.405)),(.78,(.69,.647,.532))]],(1.8,2.2,3.6),3.6,dist=.075,distort=.65))
fresh = textured('Newly exposed calcite',[(.22,(.105,.093,.064)),(.40,(.225,.196,.14)),(.49,(.46,.405,.295)),(.57,(.31,.282,.210)),(.74,(.62,.57,.445))],(2,2,4),4,dist=.039)
joint = surface('Weathered joints',[(.105,.091,.067),(.24,.204,.148)],8)
mortar = surface('Recessed lime mortar',[(.20,.186,.15),(.37,.337,.279)],8)
brick = [surface('Fired clay '+str(i),[tuple(k*v for v in rgb) for rgb in ((.115,.049,.031),(.298,.123,.068),(.445,.24,.146))],6) for i,k in enumerate((.76,.91,1,1.10))]
wood = textured('Silvered heartwood',[(.19,(.079,.059,.042)),(.37,(.136,.100,.068)),(.5,(.234,.179,.12)),(.58,(.166,.139,.106)),(.74,(.33,.284,.211))],(8,9,.6),3,dist=.023)
hickory=surface('Worn ash handles',[(.18,.107,.049),(.365,.235,.125),(.49,.36,.208)],3,axes=(9,9,.45))
roof=surface('Red oxide corrugated iron',[(.094,.065,.047),(.28,.117,.061),(.356,.169,.094),(.25,.246,.206)],3.5,.37,.71,(2,.75,1))
chalk=material('Quarry chalk',(.81,.773,.643))
red=material('Survey red ochre',(.52,.086,.039))
grass=[material('Grass '+n,c) for n,c in [('sage',(.173,.177,.060)),('straw',(.322,.287,.124)),('olive',(.121,.145,.043)),('lichen',(.253,.269,.102))]]
earth=textured('Quarry dust and chips',[(.22,(.18,.147,.107)),(.4,(.298,.24,.173)),(.53,(.374,.316,.234)),(.72,(.54,.471,.36))],(1,1,1),9,dist=.05)
meadow=textured('Thin limestone turf',[(.18,(.09,.092,.036)),(.38,(.17,.182,.063)),(.48,(.224,.23,.094)),(.58,(.167,.15,.085)),(.78,(.35,.323,.155))],(1,1,2),1.4,dist=.10)
for mineral in lime+[fresh]:
    tree=mineral.node_tree
    bs=tree.nodes['Principled BSDF']
    shade=bs.inputs['Base Color'].links[0].from_socket
    grain=tree.nodes.new('ShaderNodeTexNoise')
    tree.links.new(next(node for node in tree.nodes if node.type=='TEX_COORD').outputs['Object'],grain.inputs['Vector'])
    grain.inputs['Scale'].default_value=16
    grain.inputs['Detail'].default_value=3.4
    ramp=tree.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.35;ramp.color_ramp.elements[0].color=(.29,.26,.21,1)
    ramp.color_ramp.elements[1].position=.59
    tree.links.new(grain.outputs['Fac'],ramp.inputs[0])
    mix=tree.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.46
    tree.links.new(shade,mix.inputs[1]);tree.links.new(ramp.outputs[0],mix.inputs[2]);tree.links.new(mix.outputs[0],bs.inputs['Base Color'])
section('01 | Bedrock and exposed face')
# Weathered beds share a bedding profile but fracture at different positions.
levels=[-.08,.63,1.25,1.47,1.83,2.05,2.48,2.70]
def horizon(x,i):
    return levels[i]+.057*sin(x*1.48+i*.19)+.071*sin(x*.71+i*.24)+.023*sin(x*4.1+i*.35)
def front(x,i):
    return .69+.09*sin(x*1.91)+.09*sin(x*.82)+[0,.025,.10,.03,.15,.08,.16,.12][i]

for row in range(len(levels)-1):
    start=-4.80
    while start<4.78:
        end=min(4.80,start+rng.uniform(.68,2.4)*(1.35 if row<2 else 1))
        if 4.80-end<.39: end=4.80
        count=max(2,math.ceil((end-start)/.21))
        verts=[]; bed_faces=[]
        skew=rng.uniform(-.10,.10); protrude=rng.uniform(-.042,.045)
        for i in range(count+1):
            f=i/count
            x=start+(end-start)*f
            edge=min(1, min(i,count-i))
            low,high=horizon(x,row)+.012,horizon(x,row+1)-.010
            d=high-low
            for layer,dy,t in [(0,.062,0),(1,.008,.09),(2,-.02,.42),(3,0,.83),(4,.062,1),(5,0,1),(6,0,0)]:
                xx=x+skew*t*sin(math.pi*max(0,min(1,(x+4.80)/9.60)))+(.009 if i==0 else -.009 if i==count else 0)
                y=front(x,row)+dy+protrude+rng.uniform(-.046,.046)*edge
                if layer in (5,6): y=2.90
                z=low+d*t+rng.uniform(-.023,.023)*edge*(1 if layer in (1,2,3) else .28)
                verts.append((xx,y,z))
        for i in range(count):
            for j in range(7):
                a=i*7+j;b=i*7+(j+1)%7
                bed_faces.extend([(a,a+7,b+7),(a,b+7,b)])
        bed_faces.extend([tuple(range(7)),tuple(reversed(range(count*7,count*7+7)))])
        mesh('Fractured limestone bed %d'%(row+1),verts,bed_faces,rng.choice(lime))
        start=end
box('Shadow stone deep inside fissures',(0,2.09,1.27),(9.61,1.55,2.68),joint,0)

# The lower second cut and the still-attached boss are quarried with straight sides.
box('Shallow sill of first extraction',(.68,.25,.115),(5.59,.98,.235),fresh,.048)
# Individual corner losses expose split facets along the arrises. The base
# remains keyed into the native stone and the top is level at the plug sockets.
outline=[(.745,-.59),(.83,-.704),(1.30,-.715),(1.77,-.721),(2.33,-.708),
         (2.86,-.72),(3.46,-.713),(3.595,-.61),(3.595,.49),(3.50,.575),(.83,.575),(.745,.48)]
rings=[]
for z in [-.033,.16,.69,1.18,1.235]:
    ring=[]
    for i,(x,y) in enumerate(outline):
        inset=rng.uniform(.012,.068) if z==1.235 else rng.uniform(.001,.014)
        dz=0 if z==1.235 else rng.uniform(-.028,.028)
        ring.append((x+inset*(2.17-x),y+inset*(-.075-y),z+dz))
    rings.append(ring)
loft('Partly freed dimension stone | chipped arises and bedded foot',rings,fresh,.003)
for j in range(32):
    x=.81+j*.087+rng.uniform(-.02,.02); z=rng.uniform(.12,.51)
    y=-.718+.006*sin(j*.84)
    mesh('Chisel spall',[(x-.006,y,z),(x+.012,y-.002,z+.032),(x+.017,y,z+rng.uniform(.07,.24))],[(0,1,2)],lime[1])
# Chalk outlines follow the relief of the natural front; inset sample cut is on a dressed panel.
box('Dressed face left by the first block',(-.53,.90,.695),(2.62,.94,1.40),lime[2],.025)
for z in (.27,1.295):
    line('Horizontal snapped chalk datum',[(-1.34+.16*i,.428,z+rng.uniform(-.006,.006)) for i in range(14)],.0055,chalk)
for x in (-1.32,.70):
    line('Vertical chalk datum',[(x+.004*sin(i),.427,.27+i*.103) for i in range(11)],.0055,chalk)
for i in range(8):
    x=.99+i*.339; y=-.34; top=1.235
    rod('Dark rim of drilled socket',(x,y,top-.001),(x,y,top+.005),.039,steel,20)
    for side in (-1,1):
        girder('Feather cheek',(x,y+side*.023,top+.005),(x,y+side*.034,top+.055),.041,.015,steel)
    h=.075+.023*sin(i*1.19)
    loft('Driven splitting plug',[[(x+a*w,y+b*d,z) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]] for z,w,d in [(top,.013,.009),(top+h,.026,.016),(top+h+.009,.028,.018)]],steel,.001)
line('Split starting through plug sockets',[(.80+i*.112,-.34+.006*sin(i*1.7),1.237) for i in range(25)],.0045,joint)

section('02 | Brick return and hand tool shelter')
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
# A full-height return and sloping buttress close the right end of the cut.
masonry('End pier clay courses','X',.62,3.79,4.75,0,2.58,.43,brick,.268,.105)
box('Limestone coping on return',(4.27,.62,2.635),(1.06,.53,.115),fresh,.018)
for i in range(24):
    front_y=-1.18+i*.073
    masonry('Raking buttress course','Y',4.50,front_y,.80,i*.105,(i+1)*.105,.44,brick,.30,.105)
girder('Inclined buttress weathering cap',(4.50,-1.22,.13),(4.50,.60,2.63),.54,.115,fresh)
sx=(-4.47,-2.66)
for x in sx:
    for y in (-1.19,.45):
        top=2.19+(y+1.19)*.20
        box('Pier footing',(x,y,.09),(.40,.40,.18),lime[0],.02)
        masonry('Shelter pier brick','X',y,x-.167,x+.167,.17,.68,.335,brick,.18,.10)
        box('Post cap stone',(x,y,.704),(.37,.37,.052),fresh,.007)
        girder('Shelter upright',(x,y,.73),(x,y,top),.128,.14,wood)
    girder('Sloping side rafter',(x,-1.40,2.148),(x,.60,2.55),.105,.108,wood)
    girder('Knee brace',(x,-1.19,1.83),(x,-.76,2.25),.072,.079,wood)
for y in (-1.28,-.45,.48):
    z=2.19+(y+1.19)*.20
    girder('Purlin',(-4.64,y,z),(-2.48,y,z),.089,.099,wood)
for j in range(3):
    x0=-4.73+j*.79
    pts=[]; fs=[]
    for i in range(69):
        x=x0+i*.0117
        for y in (-1.51,-.78,.03,.62):
            pts.append((x,y,2.265+(y+1.19)*.20+.023*cos(i*math.tau/9)+.003*j))
    for i in range(68):
        for k in range(3):
            a=i*4+k;fs.append((a,a+4,a+5,a+1))
    panel=mesh('Overlapped corrugated sheet',pts,fs,roof)
    mod=panel.modifiers.new('Sheet gauge','SOLIDIFY');mod.thickness=.007
for x in (-4.50,-4.08,-3.66,-3.24,-2.82,-2.48):
    for y in (-1.28,.48):
        z=2.288+(y+1.19)*.20
        rod('Roof nail and washer',(x,y,z-.025),(x,y,z+.01),.020,steel)
for x in (-4.21,-2.94):
    girder('Raked tool rack standard',(x,-.71,.04),(x,-.36,1.19),.083,.09,wood)
    box('Rack foot',(x,-.48,.069),(.13,.56,.12),wood)
for y,z in [(-.66,.20),(-.412,.97)]:
    box('Tool rack crossbar',(-3.58,y,z),(1.43,.085,.12),wood)
for i in range(5):
    x=-4.09+i*.237; y=-.75; z=1.18+.13*sin(i*1.86)
    rod('Hand tool ash haft',(x,y,.265),(x+.047,-.42,z),.024,hickory)
    if i in (0,2,4):
        box('Forged sledge or lump hammer head',(x+.047,-.42,z),(.208 if i==2 else .145,.083,.085),steel,.014)
    else:
        line('Quarry pick head',[(x-.13,-.42,z-.05),(x-.056,-.42,z+.017),(x+.047,-.42,z+.034),(x+.18,-.42,z+.012),(x+.238,-.42,z-.062)],.020,steel)
for x in (-2.98,-2.84):
    rod('Loose jumper drill',(x,-.96,.02),(x-.11,-.54,1.46),.02,steel)

section('03 | Working strip, chips and witness stakes')
# Mesh batches keep the gravel and grass editable without thousands of objects.
def scatter_stones(name,points,palette):
    batches=[([],[]) for _ in palette]
    for x,y,z,r in points:
        v,f=rng.choice(batches); start=len(v); n=rng.randint(5,8)
        a=rng.random()*6.28; outline=[]
        for j in range(n):
            t=a+j*math.tau/n
            outline.append((cos(t)*r*rng.uniform(.78,1.19),sin(t)*r*rng.uniform(.5,.94)))
        for scale,h in [(1,-.09),(.87,.31),(.51,.77)]:
            for dx,dy in outline:
                v.append((x+dx*scale,y+dy*scale,z+r*(h+rng.uniform(-.09,.10))))
        for k in range(2):
            for j in range(n):
                b=start+k*n; jj=(j+1)%n
                f.extend([(b+j,b+jj,b+n+jj),(b+j,b+n+jj,b+n+j)])
        f.append(tuple(range(start+2*n,start+3*n)))
    for m,(vs,fs) in zip(palette,batches):
        if vs:mesh(name,vs,fs,m)

box('Level quarry working strip',(0,-1.10,-.073),(9.86,3.76,.148),earth,.025)
rubble=[]
for a,b in [(-2.5,-1.48),(-1.2,.60),(3.66,4.24)]:
    for _ in range(65):
        x=rng.uniform(a,b); y=rng.uniform(-.90,.32); rubble.append((x,y,.009,rng.uniform(.026,.17)))
for _ in range(510):
    rubble.append((rng.uniform(-4.80,4.80),rng.uniform(-2.85,-.82),.005,rng.uniform(.008,.046)))
for i in range(44):
    x=-4.65+i*.213
    if -1.70<x<.60:continue
    rubble.append((x+rng.uniform(-.03,.03),-2.73+rng.uniform(-.08,.07),.010,rng.uniform(.09,.185)))
scatter_stones('Split rubble and knapped chips',rubble,lime+[fresh])
for x in (-4.59,-1.70,.60,4.63):
    box('Strip witness stake',(x,-2.74,.28),(.05,.055,.56),wood,.005)
    box('Red ochre dip',(x,-2.74,.562),(.052,.057,.13),red,.004)
# No obstacles may occupy the marked gap into the level apron.
asset['Clear entry between stake faces m']=.60-(-1.70)-.052
bpy.context.view_layer.update()
for ob in asset.all_objects:
    for v in ob.bound_box:
        p=ob.matrix_world@Vector(v)
        assert abs(p.x)<=5.001 and abs(p.y)<=3.001,(ob.name,tuple(p))
assert asset['Clear entry between stake faces m']>2.2

# Both review settings have the same crest at the face. Beyond the crest one
# falls back to a level field; the other continues to climb into the hillside.
def crown(x):
    return horizon(x,7)+.04
def ground(x,y,hill):
    edge=max(0,abs(x)-4.55)
    scale=math.exp(-.44*edge*edge)
    crest=crown(max(-4.8,min(4.8,x)))
    if y<.82:
        ramp_width=max(.001,min(2.3,(abs(x)-4.70)*1.6))
        bank=crest*max(0,1-(.82-y)/ramp_width)
    elif y<3:
        bank=crest
    else:
        bank=crest*(math.exp(-.149*(y-3)**2) if not hill else 1)
    if hill:
        extra=max(0,y-2.88)*.36
        side=(1-scale)*max(0,(y+1.1)*.30+.43)
    else:extra=side=0
    noise=.062*sin(x*1.7+y*.79)+.042*sin(x*2.7-y*1.2)
    return -.0015+bank*scale+extra+side+noise*min(1,max(0,edge,y-2.8))

def tuft_mesh(points):
    batches=[([],[]) for _ in grass]
    for x,y,z,size in points:
        for _ in range(rng.randint(5,12)):
            v,f=rng.choice(batches);i=len(v)
            a=rng.uniform(0,math.tau);r=rng.uniform(0,.085)
            dx,dy=cos(a),sin(a);xx=x+dx*r;yy=y+dy*r
            h=size*rng.uniform(.50,1.4);w=h*rng.uniform(.045,.12)
            v.extend([(xx-dy*w,yy+dx*w,z-.021),(xx+dy*w,yy-dx*w,z-.021),(xx+dx*h*.20+dy*w*.35,yy+dy*h*.20-dx*w*.35,z+h*.69),(xx+dx*h*.56,yy+dy*h*.56,z+h)])
            f.extend([(i,i+1,i+2),(i,i+2,i+3)])
    for m,(vs,fs) in zip(grass,batches):mesh('Dry grasses and low crest growth',vs,fs,m)

for hill,views in [(False,[flat,detail]),(True,[slope])]:
    coll=collection('Review ground | '+('hillside' if hill else 'level field'),*views)
    xs=[-15+i*.25 for i in range(121)]
    ys=[-12+i*.25 for i in range(52)]+[.82,1.0]+[1.25+i*.25 for i in range(60)]
    v=[(x,y,ground(x,y,hill)) for y in ys for x in xs]
    fs=[];ids=[]
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            a=j*len(xs)+i;x=xs[i]+.125;y=(ys[j]+ys[j+1])/2
            if .75<y<.82 and abs(x)<4.79:continue
            fs.append((a,a+1,a+1+len(xs),a+len(xs)))
            ids.append(int(abs(y+2.35+.15*sin(x*.77))<1.49+.16*cos(x*2.4) or (abs(x)<4.68 and y<.82 and y>-2.91)))
    land=mesh('Field, crown and unsurfaced haul track',v,fs,meadow)
    land.data.materials.append(earth)
    for face,idx in zip(land.data.polygons,ids):face.material_index=idx
    pts=[];chips=[]
    for _ in range(19000):
        x=rng.uniform(-12,12);y=rng.uniform(-10,13)
        if (abs(x)<4.99 and -3<y<1.06) or abs(y+2.35+.15*sin(x*.77))<1.62:continue
        z=ground(x,y,hill)
        if abs(x)<4.8 and .82<y<2.90:z=horizon(x,7)+.034
        pts.append((x,y,z,rng.uniform(.035,.125)))
        if rng.random()<.019:chips.append((x,y,z,rng.uniform(.04,.25)))
    tuft_mesh(pts)
    scatter_stones('Exposed limestone in turf',chips,lime)
    # A thin, ragged skin of soil ties the bench crest to the meadow.
    vs=[];fs=[]
    for i in range(97):
        x=-4.79+i*(9.58/96);yf=front(x,6)+.14+.06*sin(3.7*x);z=horizon(x,7)
        for y,zz in [(yf,z-.052),(yf+.045,z+.018),(yf+.20,z+.045),(2.89,z+.040)]:
            vs.append((x,y,zz))
    for i in range(96):
        for j in range(3):
            a=i*4+j;fs.append((a,a+4,a+5,a+1))
    mesh('Grass and soil over lip of exposed bed',vs,fs,meadow)

coll=collection('Review | daylight and cameras',*scenes)
world=bpy.data.worlds.new('Soft warm sky');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.58,.64,.68,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.40
light('Late morning key',(-5,-6,10),1900,5,(1,.866,.69),(0,0,0))
light('Open sky bounce',(6,-4,8),850,8,(.78,.89,1),(0,0,1))
sun=bpy.data.lights.new('Low raking sun','SUN');sun.energy=1.5;sun.angle=.12
ob=bpy.data.objects.new('Sun across dressed face',sun);coll.objects.link(ob)
ob.rotation_euler=Vector((.54,.63,-.92)).to_track_quat('-Z','Y').to_euler()
for sc,target,offset,scale,slug in [
    (flat,(0,-.12,1.00),(-5.9,-12,5.15),12.15,'flat'),
    (slope,(0,.55,1.44),(11.4,-15,5.6),15.4,'hillside'),
    (detail,(1.46,-.09,.98),(-3.10,-7,3.70),6.15,'bench')]:
    sc.world=world;sc.unit_settings.system='METRIC';sc.camera=camera(slug,target,offset,scale)
    sc.render.engine='CYCLES';sc.cycles.samples=14;sc.cycles.use_denoising=True
    sc.render.resolution_x=1440;sc.render.resolution_y=900;sc.render.resolution_percentage=100
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath='//renders/quarry-development-g1-'+slug+'.png'
bpy.context.window.scene=flat
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'quarry-development-g1.blend'),compress=True)
for sc in scenes:bpy.ops.render.render(write_still=True,scene=sc.name)
