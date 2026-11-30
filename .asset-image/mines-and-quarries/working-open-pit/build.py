"""Modular open-pit ore mine, three assets in an assembled review scene; metres, Z-up."""
from pathlib import Path
import ast, math, random
from math import sin,cos,pi,tau,exp,sqrt
import bpy
from mathutils import Vector as V, Matrix, noise, kdtree
base=Path(__file__).resolve().parent
repo=base.parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.unit_settings.system='METRIC'
def collnew(name):
    c=bpy.data.collections.new(name);scene.collection.children.link(c);return c
coll=collnew('01 | Pit and haul road')
def helpers(file,names):
    body=[n for n in ast.parse(file.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
    exec(compile(ast.Module(body=body,type_ignores=[]),str(file),'exec'),globals())
Vector=V
helpers(repo/'.asset-image/pickups/build_pickup.py',{'empty','setup','finish','mesh','box','rod','line','slab','loft','mat'})
root=group=empty('Pit | excavation'); pit=root
rng=random.Random(6086)
def finishmat(name,col,metal=0,rough=.74,freq=2.2,wear=.0):
    ramp=[(.20,tuple(t*.63 for t in col)),(.54,col),(.79,tuple(min(t*1.24,1) for t in col))]
    if wear:ramp=[(.23,(.089,.047,.026)),(wear,(.22,.104,.051)),(wear+.025,tuple(t*.8 for t in col)),(.70,col)]
    return mat(name,col,metal,rough,ramp,freq,.21)
steel=finishmat('Ironwork | graphite mill scale',(.107,.116,.117),.6,.52,6,.36)
zinc=finishmat('Weathered galvanised sheet',(.41,.427,.422),.62,.49,8,.33)
yellow=finishmat('Ochre safety enamel',(.72,.392,.057),.43,.48,7,.38)
stone=finishmat('Poured concrete | worn',(.41,.35,.283),0,.85,5)
belt=finishmat('Belt rubber',(.034,.032,.030),.035,.8,7)
rust=finishmat('Chute liner | scoured iron',(.201,.122,.084),.63,.53,4)
glass=mat('Dusty blue cab glazing',(.068,.118,.139),.49,.26)
ivory=finishmat('Warm grey engine cowling',(.358,.335,.264),.37,.51,6,.35)
rubber=finishmat('Work tyres',(.044,.039,.035),.03,.85,6)
ore=finishmat('Ore fragments | hematite',(.092,.055,.063),.28,.77,4)
reject=finishmat('Pale reject rock',(.57,.467,.362),.03,.84,4)
roadmat=finishmat('Compacted red dirt',(.345,.170,.093),.015,.89,1.9)
track=finishmat('Compacted tyre ruts',(.257,.13,.077),.012,.90,5)
earth=finishmat('Dusty bench surfaces',(.300,.126,.067),.015,.9,1.6)
rock=finishmat('Fractured ferruginous rock',(.35,.135,.062),.025,.84,.59)
# Texture the working faces with dipping hematite lenses and an irregular joint network.
nt=rock.node_tree;bs=nt.nodes['Principled BSDF'];raw=bs.inputs['Base Color'].links[0].from_socket
coords=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
def shader_math(op,a,b):
    n=nt.nodes.new('ShaderNodeMath');n.operation=op
    for i,val in enumerate((a,b)):
        if isinstance(val,(float,int)):n.inputs[i].default_value=val
        else:nt.links.new(val,n.inputs[i])
    return n.outputs[0]
def mixmat(a,b,factor):
    n=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(a,n.inputs[1]);nt.links.new(factor,n.inputs[0])
    if isinstance(b,tuple):n.inputs[2].default_value=(*b,1)
    else:nt.links.new(b,n.inputs[2])
    return n.outputs[0]
axes=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(coords,axes.inputs[0])
def texnoise(scale,detail):
    node=nt.nodes.new('ShaderNodeTexNoise');node.inputs['Scale'].default_value=scale;node.inputs['Detail'].default_value=detail;nt.links.new(coords,node.inputs['Vector']);return node.outputs['Fac']
fold=shader_math('ADD',shader_math('MULTIPLY',axes.outputs['X'],.067),shader_math('MULTIPLY',texnoise(.29,4),1.53))
elevation=shader_math('ADD',axes.outputs['Z'],fold)
def band(z,width):
    diff=shader_math('ABSOLUTE',shader_math('SUBTRACT',elevation,z),0)
    return shader_math('MINIMUM',1,shader_math('MAXIMUM',0,shader_math('MULTIPLY',shader_math('SUBTRACT',width,diff),8)))
shade=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(texnoise(.74,5),shade.inputs[0])
for point,threshold,col in zip(shade.color_ramp.elements,(.24,.74),((.115,.034,.018,1),(.44,.156,.066,1))):
    point.position=threshold;point.color=col
orecolor=mixmat(shade.outputs[0],(.065,.047,.059),shader_math('MAXIMUM',band(4.0,.56),band(9.35,.73)))
voro=nt.nodes.new('ShaderNodeTexVoronoi');voro.feature='DISTANCE_TO_EDGE';voro.inputs['Scale'].default_value=1.2;nt.links.new(coords,voro.inputs[0])
crack=shader_math('MULTIPLY',shader_math('MAXIMUM',0,shader_math('SUBTRACT',.072,voro.outputs['Distance'])),7)
nt.links.new(mixmat(orecolor,(.079,.042,.028),crack),bs.inputs['Base Color'])
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.48;bump.inputs['Distance'].default_value=.19
nt.links.new(shader_math('ADD',texnoise(4,5),shader_math('MULTIPLY',voro.outputs['Distance'],2)),bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
def beam(name,a,b,w,h,m):
    a,b=V(a),V(b);ob=box(name,(a+b)*.5,(w,h,(b-a).length),m,min(w,h)*.07);ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return ob
def smooth(x):
    t=max(0,min(1,x));return t*t*(3-2*t)
def irregular(x,y,s):
    return noise.noise_vector(V((x*s,y*s,2.4)))[0]
# Continuous road chain; the same centreline controls the terrain cut, surface and berms.
keys=[(-15,18.6),(-23.1,17.2),(-29.0,14.4),(-29.3,10.7),(-26.5,8.4),(-19.8,7.3),(-15.2,5.9),(-13.7,3.7),(-14.8,1.6),(-20.5,-.8),(-24.6,-3.6),(-25.0,-7.0),(-21.6,-10.3),(-15.3,-12.2),(-7.5,-12.2),(-1.5,-10.2),(3.8,-8.1)]
keys=list(map(V,keys))
road=[]
for j in range(len(keys)-1):
    a,b,c,d=keys[max(j-1,0)],keys[j],keys[j+1],keys[min(j+2,len(keys)-1)]
    for k in range(32):
        t=k/32;road.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
road.append(keys[-1]);lens=[0]
for a,b in zip(road,road[1:]):lens.append(lens[-1]+(b-a).length)
def rz(i):return 12*(1-smooth((lens[i]-1)/(lens[-1]-10)))+.065
kd=kdtree.KDTree(len(road))
for i,p in enumerate(road):kd.insert((p.x,p.y,0),i)
kd.balance()
def natural(x,y):
    n=irregular(x,y,.09);fine=irregular(x,y,.70)
    radius=(abs((x-2.4)/31)**2.75+abs((y+8.7)/20.7)**2.75)**(1/2.75)
    # Open the near side of the section down to the active floor.
    radius-=.49*smooth((-y-8)/10)*max(.0,1-abs(x)/36)
    radius+=n*.037+.011*fine+.014*sin(x*.34+y*.17)
    h=0;wall=0
    for threshold,rise,span in ((.44,3.72,.060),(.704,4.03,.052),(.947,4.25,.067)):
        t=(radius-threshold)/span;h+=rise*smooth(t)
        if 0<t<1:wall=max(wall,sin(t*pi))
    pad=smooth((y-9.1)/2.40)
    h+=(.105*n+.11*fine+wall*(.42*n+.24*fine))*(1-pad)
    h=h*(1-pad)+12*pad
    # Raised outcrops mark the site's irregular boundary and break up the level rim.
    shoulder=max(smooth((abs(x)-27)/5.3),smooth((y-20.7)/2.3),.34*smooth((-y-16.9)/2.3))
    h+=shoulder*(1.7+1.2*n+.65*irregular(x,y,.39)+.52*fine)
    h+=wall*(.45*irregular(x,y,.95)+.16*irregular(x,y,2.2))
    return h,wall*(1-pad)
def inside(x,y):
    fy=abs((y-1.9)/21.2)
    return fy<.958 and abs(x)<33.3*(1-fy**5*.68)**.21-1.0
def ground(x,y):
    nat,wall=natural(x,y)
    _,i,dist=kd.find((x,y,0))
    edge=1.70 if i<len(road)-15 else 1.75
    t=smooth((dist-edge)/1.62)
    return (rz(i)*(1-t)+nat*t,dist,wall*t)
N,M=328,208
vs=[];tags=[]
for j in range(M+1):
    fy=j/M; ybase=-19.3+42.4*fy
    half=33.3*(max(.0001,1-abs(2*fy-1)**5*.68))**.21
    for i in range(N+1):
        u=2*i/N-1;x=u*half;y=ybase
        if i not in (0,N):x+=rng.uniform(-.048,.048)
        if j not in (0,M):y+=rng.uniform(-.048,.048)
        y+=.60*sin(x*.32+1.3)*(abs(2*fy-1)**12);x+=.43*sin(y*.47)*(abs(u)**12)
        z,dist,wall=ground(x,y)
        vs.append((x,y,z));tags.append((dist,wall,y))
faces=[];mats=[]
for j in range(M):
    for i in range(N):
        k=j*(N+1)+i
        pair=[(k,k+1,k+N+2),(k,k+N+2,k+N+1)] if (i+j)%2==0 else [(k,k+1,k+N+1),(k+1,k+N+2,k+N+1)]
        for f in pair:
            d,wall,yy=[sum(tags[k][h] for k in f)/3 for h in range(3)]
            faces.append(f);mats.append(2 if d<1.77 else 0 if wall>.19 else 3 if yy>10.9 else 1)
padmat=finishmat('Rim yard | crushed hardcore',(.35,.278,.200),.02,.9,2)
terrain=mesh('Three excavation benches and continuous switchback',vs,faces,rock)
for m in (earth,roadmat,padmat):terrain.data.materials.append(m)
terrain.data.polygons.foreach_set('material_index',mats)
# A chipped vertical rock edge closes the terrain section, including the low foreground.
edge=(list(range(N+1))+[j*(N+1)+N for j in range(1,M+1)]+[M*(N+1)+i for i in range(N-1,-1,-1)]+[j*(N+1) for j in range(M-1,0,-1)])
per=[vs[k] for k in edge];layers=14;vv=[];ff=[]
for j in range(layers+1):
    f=j/layers
    for x,y,z in per:
        off=sin(f*pi)*(.19*irregular(x+f*4,y,.71)+.07*sin(x+y+f*29))
        vv.append((x+off*x/34,y+off*y/22,z*(1-f)-.70*f))
for j in range(layers):
    for i in range(len(per)):
        a=j*len(per)+i;b=j*len(per)+(i+1)%len(per);ff.append((a,a+len(per),b+len(per),b))
ff.append(tuple(reversed(range(layers*len(per),(layers+1)*len(per)))))
mesh('Cut rock perimeter',vv,ff,rock)
def sideways(i):
    d=(road[min(i+1,len(road)-1)]-road[max(0,i-1)]).normalized();return V((-d.y,d.x))
for offset in (-1.20,-.79,.79,1.20):
    vv=[];ff=[]
    for i,p in enumerate(road):
        side=sideways(i);v=p+side*(offset+.032*sin(i*.043))
        for delta in (-.045,.045):
            x,y=v+side*delta;vv.append((x,y,rz(i)+.040))
        if i:ff.append((2*i-2,2*i-1,2*i+1,2*i))
    mesh('Twin wheel tracks on haul ramp',vv,ff,track)
# Batch field stones and talus into single meshes; irregular angular facets catch the side light.
rocktones=[finishmat('Talus | '+str(i),c,.03,.83,3) for i,c in enumerate([(.258,.098,.051),(.385,.176,.090),(.467,.226,.129),(.214,.113,.077),(.151,.085,.067)])]
def stones(name,items,palette):
    vv=[];ff=[];mi=[]
    for x,y,z,rx,ry,rz_,slot in items:
        start=len(vv);a=rng.random()*tau;n=rng.choice((5,6,7))
        for layer in (0,1):
            for k in range(n):
                ang=a+tau*k/n;rad=rng.uniform(.78,1.2)*(1 if not layer else .69)
                vv.append((x+rx*(rad*cos(ang)+.10*layer),y+ry*rad*sin(ang),z+rz_*(.08+rng.uniform(-.14,.18) if not layer else .63+rng.uniform(-.17,.18))))
        vv.append((x+rx*.13,y-ry*.13,z+rz_))
        for k in range(n):
            nxt=(k+1)%n
            ff.extend([(start+k,start+nxt,start+n+nxt),(start+k,start+n+nxt,start+n+k),(start+n+k,start+n+nxt,start+2*n)])
            mi.extend([slot]*3)
    if not vv:return
    ob=mesh(name,vv,ff,palette[0])
    for m in palette[1:]:ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index',mi)
items=[]
for _ in range(12400):
    x=rng.uniform(-31,31);y=rng.uniform(-18.4,21.5)
    z,d,w=ground(x,y)
    if not inside(x,y) or d<1.84 or (y>10.3 and -20<x<28):continue
    if rng.random()>(.76 if w>.16 else .25):continue
    s=rng.uniform(.035,.36)*(1.3 if w>.22 else .77)
    items.append((x,y,z-.19*s,s*rng.uniform(.75,1.35),s,s*rng.uniform(.5,1.9),rng.randrange(5)))
for i in range(0,len(road)-55,2):
    p=road[i]+sideways(i)*(1.94+rng.uniform(-.15,.15));z=ground(*p)[0];s=rng.uniform(.11,.30)
    items.append((*p,z-.05,s*1.4,s,s*.9,rng.randrange(5)))
stones('Fractured face plates, toe rubble and ramp berm',items,rocktones)
for i in range(25,len(road)-30,43):
    p=road[i]+sideways(i)*1.91;z=ground(*p)[0]
    rod('Bench edge marker',(*p,z-.05),(*p,z+.69),.040,zinc)
    rod('Red marker band',(*p,z+.46),(*p,z+.60),.042,rust)
# Floor equipment is grouped inside the pit so the loading scene can be repositioned.
def child(name,loc,parent):
    o=empty(name);o.parent=parent;o.location=loc;return o
def cable(name,a,b,r,m):return rod(name,a,b,r,m,12)
def ram(a,b):
    a,b=V(a),V(b);k=a.lerp(b,.57)
    rod('Hydraulic barrel',a,k,.093,steel,16);rod('Polished ram',k,b,.052,zinc,16)
def axlewheel(x,y,z,r,w):
    sg=1 if x>0 else -1
    rod('Dusty quarry tyre',(x-w/2,y,z),(x+w/2,y,z),r,rubber,32,.05)
    xx=x+sg*w*.50
    rod('Recessed wheel disc',(xx-sg*.015,y,z),(xx+sg*.029,y,z),r*.58,steel,24,.025)
    rod('Hub cap',(xx,y,z),(xx+sg*.083,y,z),r*.26,rust,20)
truck=child('Haul truck | loading', (3.6,-8.0,.115),pit);truck.rotation_euler.z=-.15;group=truck
box('Rigid truck chassis',(0,.16,.88),(1.5,4.55,.37),steel,.07)
for y in (-1.48,1.18):
    for x in (-.91,.91):axlewheel(x,y,.59,.59,.42)
box('Short quarry cab',(0,-1.34,1.40),(1.83,1.44,1.12),yellow,.105)
box('Windshield across cab',(0,-2.055,1.72),(1.62,.033,.58),glass,.035)
for s in (-1,1):
    box('Cab side window',(s*.916,-1.37,1.74),(.026,.91,.49),glass,.032)
    box('Quarry headlamp',(s*.66,-2.068,1.17),(.32,.051,.18),ivory,.02)
box('Yellow cab roof',(0,-1.35,2.068),(1.98,1.55,.14),yellow,.042)
box('Tipper bed floor',(0,1,1.24),(2.04,3.08,.15),rust,.028)
for s in (-1,1):
    slab('Tapered dump body',[(s*.98,-.55,1.28),(s*.98,2.54,1.28),(s*1.14,2.68,2.16),(s*1.14,-.68,2.30)],(-s*.067,0,0),ivory,.03)
    for y in (-.40,.35,1.1,1.85,2.49):beam('Bed pressing',(s*.99,y,1.29),(s*1.15,y+.04,2.19),.09,.07,rust)
for y in (-.55,2.55):box('Bed end',(0,y,1.70),(2.09,.1,.82),ivory,.045)
stones('First bucket of ore',[(rng.uniform(-.82,.82),rng.uniform(-.36,2.40),1.35,rng.uniform(.14,.25),.18,rng.uniform(.1,.42),0) for _ in range(150)],[ore])
exc=child('Tracked excavator | digging',(-3.4,-7,.11),pit);group=exc
for y in (-.73,.73):
    box('Track belt',(0,y,.43),(3.38,.48,.74),belt,.28)
    for i in range(21):
        box('Crawler shoe',(-1.53+i*.153,y,.77),(.12,.53,.063),rust,.012)
    for x in (-1.25,-.83,-.41,0,.41,.83,1.25):
        rod('Track roller',(x,y-.245,.43),(x,y+.245,.43),.29,steel,20)
box('Excavator carriage',(0,0,.76),(2.8,1.58,.33),steel,.1)
rod('Slew bearing',(0,0,.82),(0,0,1.14),.75,rust,40)
box('Rounded engine housing',(-.49,0,1.56),(2.35,1.80,.94),ivory,.25)
for i in range(14):box('Engine louvre',(-1.42+i*.075,-.905,1.66),(.041,.027,.31),steel,.008)
box('Operator cab',(.61,.46,2.13),(1.22,.84,1.49),yellow,.10)
for y in (.035,.892):box('Side glass',(.64,y,2.37),(.99,.033,.77),glass,.045)
box('Operator front glass',(1.219,.46,2.37),(.04,.66,.76),glass,.03)
def link_arm(name,profile,y,w,material):
    return slab(name,[(x,y-w/2,z) for x,z in profile],(0,w,0),material,.045)
link_arm('Box boom',[(.22,1.45),(.50,1.48),(1.79,3.79),(3.92,4.70),(4.09,4.97),(3.67,5.10),(1.53,4.31)],-.30,.41,ivory)
link_arm('Dipper arm',[(3.54,4.87),(3.88,5.11),(4.44,4.96),(5.61,3.04),(5.35,2.85),(4.09,4.55)],-.30,.32,ivory)
link_arm('Curled excavator bucket',[(5.25,3.10),(5.56,3.28),(5.96,3.00),(6.14,2.60),(5.95,2.33),(5.37,2.25),(5.12,2.13),(5.39,2.70)],-.30,.91,rust)
for x,z in ((.44,1.56),(3.91,4.84),(5.43,3.04)):
    rod('Greased boom pivot',(x,-.61,z),(x,.01,z),.15,steel,24)
ram((.63,-.58,1.40),(1.80,-.58,3.82));ram((2.17,-.30,4.43),(4.25,-.30,5.08));ram((4.47,-.30,4.47),(5.71,-.30,3.04))
# Small sparse tufts along the plateau edge.
group=pit
sage=finishmat('Dry mineral-site scrub',(.157,.151,.060),0,.9,4)
stems=[];fs=[]
for i in range(1250):
    x=rng.uniform(-30,30);y=rng.uniform(-18,22)
    h,d,wall=ground(x,y)
    if not inside(x,y) or d<2.6 or (abs(x)<26 and y<21) or wall>.1:continue
    for j in range(44):
        xx=x+rng.gauss(0,.22);yy=y+rng.gauss(0,.20);zz=ground(xx,yy)[0];k=len(stems)
        stems.extend([(xx-.03,yy,zz),(xx+.03,yy+.01,zz),(xx+rng.uniform(-.15,.15),yy+rng.uniform(-.16,.16),zz+rng.uniform(.18,.64))]);fs.append((k,k+1,k+2))
mesh('Rim grasses',stems,fs,sage)
def module(name):
    global coll,group
    coll=collnew(name);group=empty(name.split(' | ')[1]);return group
plant=module('02 | Sorting plant')
Z=12
def rectring(x,y,z,w,l):
    return [(x-w/2,y-l/2,z),(x+w/2,y-l/2,z),(x+w/2,y+l/2,z),(x-w/2,y+l/2,z)]
def chute(name,top,bot,m):
    # Open folded skin with visible sheet thickness.
    ob=mesh(name,top+bot,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
    mod=ob.modifiers.new('Wear plate thickness','SOLIDIFY');mod.thickness=.06
    return ob
def rail(a,b):
    a,b=V(a),V(b)
    for h in (.52,1.02):beam('Guardrail',a+V((0,0,h)),b+V((0,0,h)),.035,.038,yellow)
    n=max(1,math.ceil((a-b).length/1.7))
    for i in range(n+1):
        p=a.lerp(b,i/n);beam('Guardrail stanchion',p,p+V((0,0,1.04)),.047,.047,yellow)
def conveyor(name,x0,x1,y,z0,z1,width):
    for s in (-1,1):
        a=(x0,y+s*(width/2+.09),z0);b=(x1,y+s*(width/2+.09),z1)
        beam(name+' side channel',a,b,.13,.16,steel)
        beam('Safety yellow return guard',(x0,a[1],z0-.36),(x1,a[1],z1-.36),.055,.08,yellow)
    beam('Carrying belt',(x0,y,z0+.041),(x1,y,z1+.041),width,.075,belt)
    beam('Return belt',(x0,y,z0-.32),(x1,y,z1-.32),width,.043,belt)
    for i in range(math.ceil((x1-x0)/.85)+1):
        t=i/math.ceil((x1-x0)/.85);x=x0+t*(x1-x0);z=z0+t*(z1-z0)
        rod('Roller station',(x,y-width*.57,z-.07),(x,y+width*.57,z-.07),.094,rust,12)
        for s in (-1,1):beam('Stand-off guard',(x,y+s*(width*.51),z-.32),(x,y+s*(width*.51),z),.05,.05,steel)
    for x,z in ((x0,z0),(x1,z1)):
        rod('Conveyor end drum',(x,y-width*.55,z-.14),(x,y+width*.55,z-.14),.21,steel,24)
        box('Drive cover',(x,y-width*.65,z-.12),(.49,.24,.56),yellow,.08)
box('Feed and services pad',(-10,18,12.035),(14,6.5,.18),stone,.12)
chute('Run-of-mine feed hopper',rectring(-14.6,18.3,14.46,3.7,3.15),rectring(-14.6,18.3,13.33,1.3,.98),rust)
for dx in (-1.35,1.35):
    for dy in (-1.1,1.1):beam('Feed bin legs',(-14.6+dx,18.3+dy,12.1),(-14.6+dx,18.3+dy,14.22),.16,.16,steel)
# The truck reverses up a compacted approach and tips over the bin lip.
approach=[]
for xx,yy,zz in ((-26,16.1,12.08),(-16.48,18.3,13.86)):
    for side in (-1,1):approach.append((xx,yy+side*1.72,zz))
slab('Tipping approach with retained sides',[approach[i] for i in (0,2,3,1)],(0,0,-.18),roadmat)
for side in (-1,1):
    yy=18.3+side*1.7
    slab('Hopper approach retaining cheek',[(-26,16.1+side*1.7,12.07),(-16.48,yy,12.07),(-16.48,yy,13.85)],(0,side*.14,0),stone)
    box('Rear tyre stop',(-16.69,18.3+side*.94,13.93),(.26,.55,.18),yellow,.025)
conveyor('Rising feed conveyor',-15.2,2.1,18.3,12.95,17.46,1.03)
for sy in (-1,1):
    rail((-14.4,18.3+sy*.65,13.0),(1.65,18.3+sy*.65,17.2))
for x in (-11,-5.0,.65):
    z=12.95+(x+15.2)*4.51/17.3
    for s in (-1,1):
        y=18.3+s*.73
        box('Trestle pad',(x,y,12.18),(.9,.85,.3),stone)
        beam('Trestle upright',(x,y,12.25),(x,y,z-.25),.16,.16,steel)
    beam('Cross brace',(x,17.57,12.35),(x,19.03,z-.3),.085,.085,steel)
# Service water, electrical cabin and manifolds.
box('Electrical cabin',(-8.2,14.50,13.22),(3.65,2.36,2.35),zinc,.05)
for k in range(33):box('Pressed cabin rib',(-9.94+k*.11,13.31,13.22),(.034,.047,2.22),ivory,.01)
box('Cabin roof',(-8.2,14.50,14.46),(3.98,2.63,.14),zinc)
box('Access door',(-8.05,13.25,13.1),(.87,.075,1.99),steel,.025)
rod('Service tank',(-12.25,14.95,12.22),(-12.25,14.95,15.23),.96,zinc,48,.07)
for z in (12.48,13.59,15.13):
    line('Tank seam',[(-12.25+.96*cos(i*tau/48),14.95+.96*sin(i*tau/48),z) for i in range(48)],.027,steel,True)
line('Service water header',[(-12.25,13.98,12.53),(-12.25,13.0,12.53),(-11.95,12.7,12.53),(-4.2,12.7,12.53),(-3.95,12.95,12.53),(-3.95,14.1,12.53)],.10,zinc)
for xx in (-11.3,-10.6):
    box('Water pump foot',(xx,13.65,12.2),(.43,.7,.24),steel)
    rod('Service pump motor',(xx,13.42,12.54),(xx,13.85,12.54),.23,ivory,24)
    line('Pump branch',[(xx,13.45,12.54),(xx,13.19,12.54),(xx,12.72,12.53)],.07,zinc)
for xx in (-9.45,-6.91):
    box('Service cabinet vent',(xx,13.26,13.65),(.77,.12,.54),steel)
    for k in range(7):box('Vent louvre',(xx,13.18,13.43+k*.066),(.70,.10,.038),zinc)
# Roofed sorting line; apron and loose product are deliberately in the third module.
for x in (1.4,6.3,11.2,16.1):
    for y in (16.0,20.5):
        box('Post footing',(x,y,12.19),(.85,.81,.42),stone)
        beam('Portal frame stanchion',(x,y,12.37),(x,y,19.82),.21,.21,steel)
    beam('Portal roof tie',(x,15.7,19.78),(x,20.8,19.78),.13,.16,steel)
    for y in (16,20.5):beam('Portal knee brace',(x,y,18.78),(x,18.24+(y-18.24)*.44,19.80),.12,.12,steel)
for y in (15.7,20.75):
    beam('Main walkway bearer',(1.2,y,15.83),(16.35,y,15.83),.22,.27,steel)
box('Sorting deck',(8.75,18.23,16.02),(15.23,5.16,.21),steel,.04)
conveyor('Picking belt',1.6,15.84,18.30,16.94,16.98,1.36)
stones('Mixed feed on picking belt',[(x:=rng.uniform(1.7,15.8),18.3+rng.uniform(-.52,.52),17.03,.12,.12,rng.uniform(.075,.19),rng.randrange(2)) for _ in range(320)],[ore,reject])
for a,b in [((1.2,15.75,16.13),(16.30,15.75,16.13)),((1.2,20.76,16.13),(16.30,20.76,16.13)),((16.30,15.75,16.13),(16.30,20.76,16.13))]:rail(a,b)
for y in (16.18,17.14):
    beam('Stair stringer',(-3.77,y,12.19),(1.30,y,16.07),.135,.12,steel)
    rail((-3.77,y,12.27),(1.3,y,16.15))
for j in range(21):
    t=(j+1)/21;box('Serrated stair tread',(-3.77+5.07*t,16.66,12.1+3.97*t),(.27,1.04,.085),zinc)
for y0,y1,h0,h1 in ((15.55,18.25,19.96,20.72),(18.25,21.00,20.72,19.96)):
    vv=[];ff=[]
    for j in range(240):
        x=.86+j*15.85/239;h=.035*cos(j*pi/2)
        vv.extend([(x,y0,h0+h),(x,y1,h1+h)])
        if j:ff.append((2*j-2,2*j,2*j+1,2*j-1))
    mesh('Corrugated galvanised roof',vv,ff,zinc)
for x in (5.4,12.9):
    chute('Picking line discharge throat',rectring(x,17.19,17.15,1.74,1.27),rectring(x,15.43,16.34,1.28,.82),yellow)
    chute('Lined delivery spout',rectring(x,15.43,16.34,1.28,.82),rectring(x,14.53,15.21,1.04,.67),rust)
    for y in (19.95,):
        box('Selector drive cabinet',(x,y,16.72),(.72,.46,1.14),ivory,.035)
loadout=module('03 | Loadout and product bays')
box('Drive-through loading apron',(10.4,13.98,12.045),(24.6,5.82,.17),padmat,.095)
for x in (1.65,9.15,16.65):
    outline=[(11.13,12.12),(16.12,12.12),(16.12,15.08),(13.26,15.08),(11.13,13.64)]
    slab('Tapered bay dividing wall',[(x-.14,y,z) for y,z in outline],(.28,0,0),stone,.055)
    for y in (11.6,14.2,15.8):box('Cast panel expansion joint',(x+.143,y,12.81),(.013,.022,1.33),rust,.007)
for x,product,accent in ((5.40,ore,rocktones[-1]),(12.90,reject,stone)):
    box('Bay rear retaining wall',(x,16.09,13.53),(7.24,.29,2.82),stone,.042)
    zbase=12.14;vv=[];ff=[];Nring=84
    def mound(t,a):
        radius=t*(1+.036*sin(a*5+.8)+.02*cos(a*7))
        return (x+3.42*radius*cos(a),14.53+2.0*radius*sin(a)-.86*t*t,
                zbase+(1-t)**.84*2.91+(.084*irregular(5*t*cos(a),5*t*sin(a),1.92))*min(1,t*5)*(1-.4*t))
    for j in range(1,28):
        for i in range(Nring):vv.append(mound(j/27,tau*i/Nring))
    vv.append((x,14.53,zbase+2.91));peak=len(vv)-1
    for i in range(Nring):ff.append((peak,i,(i+1)%Nring))
    for j in range(26):
        for i in range(Nring):
            k=j*Nring+i;kn=j*Nring+(i+1)%Nring;ff.append((k,k+Nring,kn+Nring,kn))
    mesh('Coarse sorted product heap',vv,ff,product)
    gravel=[]
    for i in range(2300):
        t=sqrt(rng.random());a=rng.uniform(0,tau);xx,yy,zz=mound(t,a);s=rng.uniform(.033,.119)
        gravel.append((xx,yy,zz-.22*s,s,s*rng.uniform(.68,1.2),s*rng.uniform(.65,1.22),1 if rng.random()<.13 else 0))
    stones('Loose aggregate at discharge',gravel,[product,accent])
for x in (5.4,12.9):
    # Co-located connection markers keep the plant exits aligned with the loadout receiving points.
    a=child('Outlet | '+str(x),(x,14.53,15.21),plant)
    loadout.users_collection[0].objects.unlink(a)
    plant.users_collection[0].objects.link(a)
    b=child('Intake | '+str(x),(x,14.53,15.21),loadout)
# Same installed regular pickup used elsewhere in the settlement.
with bpy.data.libraries.load(str(repo/'art_source/pickups/pickup_regular.blend'),link=False) as (src,dst):
    dst.collections=[c for c in src.collections if c=='Pickup | regular']
if not dst.collections:raise ValueError('Missing approved pickup collection')
pickup=empty('Pickup | loadout scale reference');pickup.parent=loadout;pickup.instance_type='COLLECTION';pickup.instance_collection=dst.collections[0]
pickup.location=(20.4,14.1,12.132);pickup.rotation_euler.z=-.76
# Rebase detachable modules on the rim. Child geometry retains its assembled world pose.
for ob,origin in ((plant,(-15.2,18.3,12)),(loadout,(1.65,11.13,12))):
    ob.location=origin
    for kid in ob.children:kid.matrix_parent_inverse=Matrix.Translation(-V(origin))
    ob.users_collection[0].instance_offset=origin
# Keep each asset independent when a single collection is appended.
for material in bpy.data.materials:
    if material.node_tree:
        for node in material.node_tree.nodes:
            if node.type=='TEX_COORD' and node.object==pit:node.object=None
for obj in (pit,plant,loadout):
    c=obj.users_collection[0];c.asset_mark();c.asset_data.description='Working open pit | independently placeable '+obj.name
bpy.context.view_layer.update()
for x in (5.4,12.9):
    a=bpy.data.objects['Outlet | '+str(x)];b=bpy.data.objects['Intake | '+str(x)]
    assert (a.matrix_world.translation-b.matrix_world.translation).length<.001
assert all(rz(i+1)<=rz(i)+.00001 for i in range(len(road)-1))
assert min(lens[i+1]-lens[i] for i in range(len(lens)-1))>0
print('Module asset collections verified, chutes aligned; haul road length',round(lens[-1],1),'m; elevation change',round(rz(0)-rz(len(road)-1),1),'m')
coll=collnew('Studio | review only');group=None
studio=mat('Studio | taupe',(.225,.20,.182),0,.91)
box('Ground',(0,0,-.823),(1500,1500,.22),studio,.01)
def area(name,loc,power,size,color):
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(name,d);coll.objects.link(o);o.location=loc;o.rotation_euler=(V((0,0,4))-o.location).to_track_quat('-Z','Y').to_euler()
area('Daylight softbox',(-26,-35,58),32000,24,(1,.87,.73))
area('Sky reflection',(34,18,37),15000,32,(.77,.86,1))
sun=bpy.data.lights.new('Low afternoon sun','SUN');sun.energy=2.05;sun.angle=.105;sun.color=(1,.90,.81)
so=bpy.data.objects.new('Low afternoon sun',sun);coll.objects.link(so);so.rotation_euler=(V((16,23,-41))).to_track_quat('-Z','Y').to_euler()
world=bpy.data.worlds.new('Overcast fill');scene.world=world;world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.67,.72,.77,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.38
d=bpy.data.cameras.new('Site review');cam=bpy.data.objects.new('Site review',d);coll.objects.link(cam);scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
def camera(target,offset,scale,res):
    t=V(target);cam.location=t+V(offset);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
    d.type='ORTHO';d.ortho_scale=scale;d.clip_end=1000
    scene.render.resolution_x,scene.render.resolution_y=res
    bpy.context.view_layer.update()
def render(name):
    scene.render.filepath=str(base/'renders'/('open-pit-v1-'+name+'.png'));bpy.ops.render.render(write_still=True)
scene.view_settings.look='AgX - Medium High Contrast'
camera((0,2,7),(17,-109,54),79,(1860,1150))
scene.render.filepath='//../renders/open-pit-v1-site.png'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'builds/working-open-pit-v1.blend'),compress=True)
bpy.ops.render.render(write_still=True)
camera((3.2,16.3,15.7),(30,-62,27),45.6,(1700,890))
render('surface')
camera((0,.5,5),(0,-39,155),73,(1660,1140))
render('layout')

pit.users_collection[0].hide_render=True
loadout.users_collection[0].hide_render=True
bpy.data.objects['Ground'].location.z=11.87
camera((-4.4,17.8,15.7),(15,-70,29),50,(1560,720))
render('sorting')
plant.users_collection[0].hide_render=True
loadout.users_collection[0].hide_render=False
camera((10.4,13.98,13.7),(12,-55,28),30,(1450,760))
render('loadout')
