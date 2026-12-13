"""Underground Ventilation G1. Build the standalone asset and shaft-side review scenes."""
from pathlib import Path
import ast
import math
import random
import bpy
from mathutils import Vector
from mathutils.geometry import interpolate_bezier

base=Path(__file__).resolve().parent
mine=base.parent
repo=base.parents[2]
rng=random.Random(1147)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='01 | Surface blower and exhaust'
scene.unit_settings.system='METRIC'

def reuse(path,names):
    defs=[n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','setup empty finish box rod mesh line loft slab')
reuse(mine/'mine-control-g1/build.py','collection material textured')
reuse(mine/'mine-control-g2/build.py','surface camera light')
metal=textured('Blackened riveted boilerplate',[(.2,(.060,.038,.024)),(.37,(.20,.088,.038)),(.405,(.09,.065,.040)),(.455,(.062,.071,.07)),(.71,(.132,.143,.136)),(.79,(.24,.155,.08))],(1,1,1),11.8,.64,.47)
steel=surface('Rolled structural iron',[(.037,.039,.038),(.089,.092,.083),(.20,.13,.073)],6,.60,.59)
bright=surface('Machined rim and fasteners',[(.12,.112,.089),(.30,.29,.24),(.40,.39,.34)],7,.70,.43)
rust=surface('Oxide primer and red lead',[(.095,.038,.021),(.235,.081,.04),(.35,.155,.074)],5,.41,.63)
zinc=textured('Weathered galvanised sheet',[(.26,(.27,.127,.060)),(.39,(.26,.236,.186)),(.51,(.30,.322,.302)),(.77,(.47,.469,.418))],(1,1,1),3,.63,.54)
sage=surface('Recovered green motor enamel',[(.072,.084,.065),(.16,.21,.159),(.243,.251,.18)],4,.36,.59)
concrete=surface('Grit and aggregate footings',[(.19,.172,.142),(.35,.331,.277),(.47,.444,.371)],8)
mortar=material('Repointed grey mortar',(.182,.168,.143))
brick=[surface('Old brick '+str(i),[(.16*k,.064*k,.033*k),(.38*k,.171*k,.089*k)],7) for i,k in enumerate((.75,.91,1,1.15))]
canvas=surface('Waxed flax canvas',[(.088,.062,.038),(.25,.178,.100),(.40,.316,.203)],7,0,.89)
# Fine crossed threads sit above the coarse dirt in the cloth normal.
tree=canvas.node_tree
uv=tree.nodes.new('ShaderNodeTexCoord')
waves=[]
for axis,scale in [('X',132),('Y',52)]:
    wave=tree.nodes.new('ShaderNodeTexWave');wave.bands_direction=axis
    wave.inputs['Scale'].default_value=scale;tree.links.new(uv.outputs['UV'],wave.inputs[0]);waves.append(wave)
mix=tree.nodes.new('ShaderNodeMath');mix.operation='MULTIPLY'
for j,w in enumerate(waves):tree.links.new(w.outputs['Fac'],mix.inputs[j])
bump=tree.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0018;bump.inputs['Strength'].default_value=.25
tree.links.new(mix.outputs[0],bump.inputs['Height'])
bs=tree.nodes.get('Principled BSDF')
tree.links.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);tree.links.new(bump.outputs[0],bs.inputs['Normal'])
hemp=material('Waxed seam cord',(.42,.33,.195),.88)
belt=material('Transmission belting',(.040,.033,.023),.73)
cream=material('Warm enamel lettering',(.78,.71,.51),.55)
earth=surface('Gravel bench',[(.115,.099,.074),(.27,.231,.173),(.39,.343,.26)],8)
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
reuse(mine/'mine-control-g2/build.py','girder masonry')
reuse(mine/'shaft-depth-works-g1/build.py','bolt label')
group=None
asset=collection('Underground Ventilation G1 | complete standalone module',scene)
asset.asset_mark()
asset.asset_data.description='Single-face blower, canvas delivery airway and separate return riser. No gameplay sockets.'
def section(name):
    global coll
    coll=collection(name)
    asset.children.link(coll)
    return coll
def circle(name,c,u,v,r,wire,mat):
    c,u,v=Vector(c),Vector(u),Vector(v)
    return line(name,[c+r*(u*math.cos(a*math.tau/64)+v*math.sin(a*math.tau/64)) for a in range(64)],wire,mat,True)
def rings_mesh(name,rings,mat,smooth=True,thickness=0):
    m=len(rings[0])
    faces=[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(len(rings)-1) for j in range(m)]
    obj=mesh(name,[v for ring in rings for v in ring],faces,mat)
    tex=obj.data.uv_layers.new(name='Cloth and plate layout')
    for i,poly in enumerate(obj.data.polygons):
        row,col=divmod(i,m)
        for li,(x,y) in zip(poly.loop_indices,[(col,row),(col+1,row),(col+1,row+1),(col,row+1)]):
            tex.data[li].uv=(x/m,y/(len(rings)-1))
        poly.use_smooth=smooth
    if thickness:
        mod=obj.modifiers.new('Sheet gauge','SOLIDIFY');mod.thickness=thickness
    return obj
def pipe(name,path,r,mat,anchor=(0,1,0),thickness=.014):
    pts=list(map(Vector,path));rings=[]
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u=(Vector(anchor)-t*t.dot(Vector(anchor))).normalized();v=t.cross(u)
        rings.append([p+r*(u*math.cos(j*math.tau/48)+v*math.sin(j*math.tau/48)) for j in range(48)])
    return rings_mesh(name,rings,mat,True,thickness)
def annulus(name,x,y,z,ro,ri,depth,mat):
    rings=[]
    for r,yy in [(ri,y-depth/2),(ro,y-depth/2),(ro,y+depth/2),(ri,y+depth/2),(ri,y-depth/2)]:
        rings.append([(x+r*math.cos(j*math.tau/64),yy,z+r*math.sin(j*math.tau/64)) for j in range(64)])
    return rings_mesh(name,rings,mat,False)
def disc(name,x,y,z,r,w,mat):
    return rod(name,(x,y-w/2,z),(x,y+w/2,z),r,mat,48,.004)
def i_beam(name,x,y,z,length,along_x=True):
    for dz in (-.079,.079):
        box(name+' flange',(x,y,z+dz),(length,.135,.026) if along_x else (.135,length,.026),metal,.004)
    box(name+' web',(x,y,z),(length,.038,.14) if along_x else (.038,length,.14),metal,.003)
def plaque(txt,x,y,z,w,mat):
    box('Enamel identification plate',(x,y,z),(w,.024,.145),mat,.008)
    label(txt,x,y-.015,z,.083,cream)
    for xx in (x-w/2+.035,x+w/2-.035):bolt((xx,y-.016,z),(0,-1,0),.010)

section('01 | Skid and masonry feet')
for x in (-2.66,-.85,.52):
    for y in (-.82,1.02):
        box('Cast foot',(x,y,.105),(.51,.48,.21),concrete,.028)
        masonry('Brick pier','X',y,x-.221,x+.221,.21,.435,.397,brick,.212,.075)
        box('Anchor plate',(x,y,.447),(.405,.36,.031),rust,.005)
        for dx in (-.15,.15):bolt((x+dx,y-.122,.465),(0,0,1),.022)
    i_beam('Cross bearer',x,.10,.545,1.98,False)
for y in (-.82,1.02):i_beam('Long chassis rail',-1.05,y,.672,3.66)
for x in (-2.66,-1.73,-.85,.52):
    for y in (-.82,1.02):
        box('Web splice',(x,y-.03,.667),(.214,.034,.147),steel)
        for dx in (-.073,.073):bolt((x+dx,y-.055,.67),(0,-1,0),.021)
for x in (-2.27,-1.21,-.15,.41):i_beam('Machine bed',x,.1,.718,1.87,False)
plaque('VENTILATION  /  01',-1.28,-.905,.675,1.17,steel)

section('02 | Riveted centrifugal blower')
cx=-1.73;cz=1.91; front=-.38;rear=.44
# Spiral grows towards a tangent at twelve o'clock. The tongue and outlet are open.
N=96
def scroll(a):
    r=.84+.43*a/math.tau
    return (cx+r*math.sin(a),cz+r*math.cos(a))
for i in range(8):
    a0=i*math.tau/8;a1=(i+1)*math.tau/8
    rows=[]
    for j in range(13):
        a=a0+(a1-a0)*j/12;x,z=scroll(a)
        rows.extend([(x,front,z),(x,rear,z)])
    skin=mesh('Rolled scroll wrapper',rows,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(12)],metal)
    for f in skin.data.polygons:f.use_smooth=True
    x,z=scroll(a0)
    girder('Folded wrapper joint',(x,front-.014,z),(x,rear+.014,z),.035,.043,bright)
    for y in (front+.08,.01,rear-.08):
        bolt((x,y,z),(math.sin(a0),0,math.cos(a0)),.018)
for y in (front,rear):
    verts=[];fs=[]
    for j in range(N+1):
        a=math.tau*j/N;x,z=scroll(a)
        verts.extend([(x,y,z),(cx+.675*math.sin(a),y,cz+.675*math.cos(a))])
        if j:fs.append((2*j-2,2*j-1,2*j+1,2*j))
        if j%3==0:
            bolt((x-.044*math.sin(a),y, z-.044*math.cos(a)),(0,-1 if y==front else 1,0),.023)
    plate=mesh('Scroll cheek',verts,fs,metal)
    plate.modifiers.new('Cheek plate thickness','SOLIDIFY').thickness=.021
    line('Wrapper rolled lip',[(scroll(j*math.tau/N)[0],y,scroll(j*math.tau/N)[1]) for j in range(N+1)],.019,steel)
disc('Back closure',cx,rear,cz,.70,.041,metal)
for x in (cx-.45,cx+.46):
    box('Fan foot bracket',(x,.03,.812),(.235,.98,.096),rust)
    girder('Scroll cradle',(x,.035,.82),(x,.035,cz-.38),.14,.64,steel)
    for y in (-.369,.438):bolt((x,y,.86),(0,0,1))
# Open eye, swept impeller vanes and recessed square-wire guard.
annulus('Flared intake flange',cx,front-.028,cz,.81,.653,.085,metal)
pipe('Intake bellmouth',[(cx,-.664,cz),(cx,-.405,cz)],.66,metal,(1,0,0))
annulus('Rolled intake rim',cx,-.674,cz,.719,.634,.047,bright)
for j in range(16):
    a=math.tau*j/16
    bolt((cx+.758*math.sin(a),front-.076,cz+.758*math.cos(a)),(0,-1,0),.022)
for j in range(11):
    a=j*math.tau/11;vs=[];fs=[]
    for k in range(8):
        t=k/7;b=a-.56*t;r=.16+.54*t
        vs.extend([(cx+r*math.cos(b+twist),y,cz+r*math.sin(b+twist)) for y,twist in [(-.236,.38*(1-.4*t)),(.22,0)]])
        if k:fs.append((2*k-2,2*k-1,2*k+1,2*k))
    vane=mesh('Swept impeller vane',vs,fs,bright);vane.modifiers.new('Vane thickness','SOLIDIFY').thickness=.018
disc('Impeller spinner',cx,-.237,cz,.154,.135,rust)
for j in range(-6,7):
    v=j*.096;d=math.sqrt(.646**2-v*v)
    rod('Inlet grille vertical',(cx+v,-.638,cz-d),(cx+v,-.638,cz+d),.011,bright,8,0)
    rod('Inlet grille crosswire',(cx-d,-.617,cz+v),(cx+d,-.617,cz+v),.010,steel,8,0)
# Taper the rectangular discharge into the round canvas collar.
def rect_profile(x,w,h,mid,y):
    result=[]
    for j in range(64):
        a=j*math.tau/64;c=math.cos(a);s=math.sin(a)
        f=1/max(abs(c),abs(s))
        result.append((x,y+w*c*f,mid+h*s*f))
    return result
yline=(front+rear)/2;mid=cz+1.055;rduct=.424
def round_x(x,y,z,r):
    return [(x,y+r*math.cos(j*math.tau/64),z+r*math.sin(j*math.tau/64)) for j in range(64)]
rings_mesh('Tangential discharge throat',[rect_profile(cx,.410,.215,mid,yline),rect_profile(-.82,.410,.215,mid,yline)],metal,False,.02)
rings_mesh('Segmented square-to-round adapter',[rect_profile(-.82,.410,.215,mid,yline),round_x(-.18,yline,mid,rduct)],metal,False,.021)
for x in (cx,-.82):
    line('Angle-iron duct flange',rect_profile(x,.425,.23,mid,yline),.024,bright,True)
    for yy in (-.31,0,.31):bolt((x,yy,mid+.236),(0,0,1),.021)
section('03 | Motor, pulleys and belt drive')
mx=.00;mz=1.36
# Motor shaft, front flywheel and rear drive pulley share a single axis.
box('Motor slide plate',(mx,.26,.818),(.91,1.17,.115),steel)
for x in (-.27,.27):
    box('Motor mounting foot',(x,.23,.927),(.14,.78,.145),sage)
    for y in (-.11,.53):bolt((x,y,1.002),(0,0,1))
disc('Motor body',mx,.31,mz,.344,.72,sage)
for j in range(22):
    a=j*math.tau/22
    box('Motor cooling rib',(mx+.347*math.cos(a),.30,mz+.347*math.sin(a)),(.029,.61,.067),sage,.004,(0,math.pi/2-a,0))
disc('Motor shaft',mx,.17,mz,.082,1.69,bright)
disc('Fan shaft',cx,.66,cz,.072,.56,bright)
for x,z,r in [(mx,mz,.25),(cx,cz,.379)]:
    disc('Rear drive pulley',x,.882,z,r,.134,steel)
    for y in (.811,.955):annulus('Belt retaining lip',x,y,z,r+.019,r-.035,.018,bright)
    box('Pillow block base',(x,.70,.868),(.33,.23,.10),rust)
    box('Bearing standard',(x,.70,(.92+z)/2),(.226,.16,z-.92),steel)
    box('Bearing cap',(x,.70,z+.008),(.25,.21,.181),rust,.026)
# External tangents and wrapped arcs form one continuous flat belt at the back.
def belt_path(xa,za,ra,xb,zb,rb):
    da=math.atan2(zb-za,xb-xa);beta=math.acos((ra-rb)/math.hypot(xb-xa,zb-za))
    upper,lower=da+beta,da-beta
    def point(x,z,r,a):return (x+r*math.cos(a),z+r*math.sin(a))
    pts=[point(xa,za,ra,upper)]
    pts.extend(point(xb,zb,rb,upper+(lower-upper)*i/42) for i in range(43))
    pts.extend(point(xa,za,ra,lower+(upper-math.tau-lower)*i/42) for i in range(43))
    return pts
beltpts=belt_path(cx,cz,.385,mx,mz,.256)
vs=[(x,y,z) for x,z in beltpts for y in (.826,.934)]
fs=[(2*j,2*j+1,2*j+3,2*j+2) for j in range(len(beltpts)-1)]
drive=mesh('Continuous flat drive belt',vs,fs,belt);drive.modifiers.new('Belt thickness','SOLIDIFY').thickness=.014
# A perforated guard stands outboard of the belt, bolted to the bearing support.
for x,z in ((cx,cz),(mx,mz)):
    girder('Belt guard lug',(x,.7,z-.10),(x,1.09,z-.10),.045,.045,steel)
guard=[(cx-.42,1.084,cz-.37),(mx+.335,1.084,mz-.34),(mx+.335,1.084,mz+.33),(cx-.42,1.084,cz+.43)]
line('Rear belt guard frame',guard,.03,steel,True)
for j in range(31):
    t=j/30;x=cx-.42+t*(mx+.335-cx+.42)
    line('Guard screen rod',[(x,1.084,(cz-.37)*(1-t)+(mz-.34)*t),(x,1.084,(cz+.43)*(1-t)+(mz+.33)*t)],.007,bright)
for j in range(9):
    t=j/8
    line('Guard screen wire',[(cx-.42,1.092,cz-.37+.80*t),(mx+.335,1.092,mz-.34+.67*t)],.007,bright)
disc('Flywheel hub',mx,-.49,mz,.119,.21,metal)
annulus('Cast flywheel rim',mx,-.49,mz,.504,.431,.11,metal)
for i in range(6):
    a=i*math.tau/6+.16
    girder('Flywheel spoke',(mx+.09*math.cos(a),-.49,mz+.09*math.sin(a)),(mx+.457*math.cos(a),-.49,mz+.457*math.sin(a)),.065,.075,steel)
annulus('Machined flywheel tyre',mx,-.496,mz,.51,.489,.105,bright)
box('Front bearing standard',(mx,-.685,1.065),(.19,.16,.53),steel)
box('Front journal cap',(mx,-.685,mz),(.218,.191,.177),rust,.02)
disc('Grease cap',mx,-.805,mz,.070,.054,bright)
# Folded motor guard covers the top half. Service access stays open at the back.
rings=[]
for y in (-.31,.66):
    rings.append([(mx+.414*math.cos(j*math.pi/40),y,mz+.421*math.sin(j*math.pi/40)) for j in range(41)])
vs=rings[0]+rings[1]
mesh('Rolled motor bonnet',vs,[(j,j+1,j+42,j+41) for j in range(40)],metal)
for y in (-.32,.66):line('Motor bonnet beaded lip',[(mx+.414*math.cos(j*math.pi/40),y,mz+.421*math.sin(j*math.pi/40)) for j in range(41)],.015,bright)
for y in (-.25,.49):
    box('Bonnet strap lug',(.398,y,mz-.09),(.031,.08,.23),rust)
    bolt((.416,y,mz-.14),(1,0,0),.019)
box('Motor isolator box',(.354,.16,1.143),(.128,.293,.221),sage)
rod('Rotary disconnect',(.422,.16,1.14),(.458,.16,1.14),.035,rust,12)
line('Motor feed in armoured conduit',[(.408,.17,1.036),(.408,.17,.925),(.403,.19,.897),(.37,.22,.868),(.15,.23,.859),(.15,.23,.81)],.019,steel)

# Curved removable inspection door on the volute and wing-dog fasteners.
for y in (front+.10,rear-.10):
    pts=[]
    for k in range(15):
        a=1.38+k*.62/14;x,z=scroll(a)
        pts.append((x+.018*math.sin(a),y,z+.018*math.cos(a)))
    line('Inspection plate rolled edge',pts,.012,bright)
for a in (1.38,2.0):
    x,z=scroll(a);n=Vector((math.sin(a),0,math.cos(a)))
    p=Vector((x+.018*n.x,0,z+.018*n.z))
    line('Inspection plate closing seam',[(p.x,front+.10,p.z),(p.x,rear-.10,p.z)],.015,bright)
    for y in (-.12,.19):
        v=Vector((x,y,z));rod('Access hatch dog',v+n*.015,v+n*.065,.031,bright,8)
        girder('Wing fastener',v+n*.062-Vector((0,.044,0)),v+n*.062+Vector((0,.044,0)),.019,.022,steel)
section('04 | Formed galvanised intake visor')
# Cut a rounded bill from one sheet rolled across its width. Its centre projects
# furthest; the sides curl down and sweep back towards the fan cheek.
def visor_point(angle, reach):
    width = math.sin(angle)
    projection = .23 + .90 * math.cos(angle)
    x = cx + .95 * width
    y = front - .036 - reach * projection
    z = cz + 1.04 - .36 * width**2 - .10 * reach * projection
    return Vector((x, y, z))

angles = [math.pi * (i / 64 - .5) for i in range(65)]
vertices = [visor_point(angle, reach) for angle in angles for reach in (0, 1)]
panels = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(64)]
visor = mesh('One-piece rolled galvanised visor', vertices, panels, zinc)
for panel in visor.data.polygons:
    panel.use_smooth = True
visor.modifiers.new('Folded sheet thickness', 'SOLIDIFY').thickness = .006
line('Rolled leading hem', [visor_point(a, 1) for a in angles], .013, bright)
for side in (-1, 1):
    # Stay feet share the intake flange. Each stay picks up a riveted strip
    # beneath the sheet and terminates behind the rolled leading edge.
    angle = side * math.asin(.60 / .95)
    strip_angles = [math.asin((side * .60 + dx) / .95) for dx in (-.03, .03)]
    strip_vertices = [visor_point(a, reach) - Vector((0, 0, .006))
                      for a in strip_angles for reach in (0, .78)]
    strip = mesh('Under-bill stiffening strip', strip_vertices, [(0, 1, 3, 2)], steel)
    strip.modifiers.new('Flat bar thickness', 'SOLIDIFY').thickness = .018
    strip_b = visor_point(angle, .78) - Vector((0, 0, .022))
    foot = Vector((cx + side * .60, front - .082, cz + .465))
    box('Visor stay mounting plate', foot, (.12, .036, .095), steel, .005)
    bolt(foot - Vector((0, .018, 0)), (0, -1, 0), .023)
    girder('Pressed visor stay', foot, strip_b, .038, .038, steel)
    for reach in (.08, .39, .73):
        bolt(visor_point(angle, reach), (0, 0, 1), .014)
section('05 | Canvas supply and dedicated downcast')
endx=1.62
start=Vector((-.18,yline,mid))
p1=Vector((.88,yline,mid+.06))
p2=Vector((endx,yline,mid-.84))
arr=Vector((endx,yline,.33))
route=interpolate_bezier(start,p1,p2,arr,193)
lengths=[0.]
for a,b in zip(route,route[1:]):lengths.append(lengths[-1]+(b-a).length)
import bisect
def canvas_frame(s):
    s=min(max(0,s),lengths[-1]);j=min(len(route)-2,max(0,bisect.bisect_right(lengths,s)-1))
    delta=route[j+1]-route[j];p=route[j]+delta*((s-lengths[j])/(lengths[j+1]-lengths[j]))
    t=delta.normalized();u=Vector((0,1,0));v=t.cross(u)
    return p,t,u,v
def cloth_point(s,a,rad):
    p,t,u,v=canvas_frame(s)
    return p+rad*(u*math.cos(a)+v*math.sin(a))
pitch=lengths[-1]/6
def cloth_radius(s,a):
    f=(s/pitch)%1
    fold=math.sin(math.pi*f)**2
    wav=.013*math.cos(7*a+2.6*s)+.012*math.sin(3*a-4*s)+.007*math.cos(15*a+5*s)
    crease=.009*math.cos(math.tau*(3*f+.24*math.sin(5*a+1.4*s)))
    return rduct+.018*fold+fold*(wav+crease)
for j in range(6):
    ss=[(j+k/23)*pitch for k in range(24)]
    rings=[[cloth_point(s,math.tau*k/64,cloth_radius(s,math.tau*k/64)) for k in range(64)] for s in ss]
    rings_mesh('Waxed canvas gore '+str(j+1),rings,canvas,True,.010)
    a=2.63+(j%2)*.11
    line('Felled and stitched canvas seam',[cloth_point(s,a,cloth_radius(s,a)+.006) for s in ss],.011,hemp)
    # Eyelet lacing near the longitudinal closure of each sleeve.
    for k in range(8):
        s=(j+.12+k*.103)*pitch
        p=cloth_point(s,a-.046,cloth_radius(s,a-.046)+.009)
        q=cloth_point(s+.032,a+.056,cloth_radius(s+.032,a+.056)+.009)
        rod('Cross stitch',p,q,.005,hemp,6,0)
# A sewn canvas repair follows the duct curvature on the near flank.
patchmat=surface('Tarred repair canvas',[(.103,.074,.046),(.23,.169,.103),(.33,.252,.157)],9,0,.90)
def patch_point(f,g):
    s=(2.20+.56*f)*pitch
    a=2.67+.69*g+.04*math.sin(f*math.pi*2)
    return cloth_point(s,a,cloth_radius(s,a)+.010)
vs=[patch_point(f/12,g/10) for f in range(13) for g in range(11)]
mesh('Darned canvas patch',vs,[(k,k+1,k+12,k+11) for f in range(12) for g in range(10) for k in [f*11+g]],patchmat)
for side in (0,1):
    line('Patch bound edge',[patch_point(side,t/16) for t in range(17)],.006,hemp)
    line('Patch bound edge',[patch_point(t/16,side) for t in range(17)],.006,hemp)
for j in range(7):
    s=j*pitch;p,t,u,v=canvas_frame(s)
    for ds in (-.028,.028):
        circle('Band rolled edge',p+t*ds,u,v,rduct+.013,.012,bright)
    rings=[[p+t*ds+(rduct+.011)*(u*math.cos(k*math.tau/64)+v*math.sin(k*math.tau/64)) for k in range(64)] for ds in (-.027,.027)]
    rings_mesh('Clamp band around canvas',rings,metal,True,.012)
    a=2.18;pos=cloth_point(s,a,rduct+.025);rod('Drawbolt barrel',pos-t*.044,pos+t*.044,.023,rust)
# Reinforcement at the foot. The fabric and the downcast continue on the same centreline.
pipe('Lower steel spigot',[(endx,yline,.45),(endx,yline,-.22)],rduct+.007,metal)
def curb(x,y,r):
    for dx in (-1,1):
        box('Airway concrete cheek',(x+dx*(r+.108),y,.105),(.17,2*r+.35,.30),concrete,.015)
    for dy in (-1,1):
        box('Airway concrete cheek',(x,y+dy*(r+.108),.105),(2*r+.052,.17,.30),concrete,.015)
    # Flat flashing with a circular opening.
    rings=[]
    for sq in (1,0):
        ring=[]
        for j in range(64):
            a=j*math.tau/64;c,s=math.cos(a),math.sin(a)
            rr=(r+.19)/max(abs(c),abs(s)) if sq else r+.012
            ring.append((x+rr*c,y+rr*s,.272))
        rings.append(ring)
    rings_mesh('Square to round throat flashing',rings,steel,False,.025)
    for dx in (-1,1):
        for dy in (-1,1):bolt((x+dx*(r+.106),y+dy*(r+.106),.279),(0,0,1),.026)
curb(endx,yline,rduct+.018)
# Sectional galvanised downcast with an open-ended sweep toward the working face.
down=[(endx,yline,-.20),(endx,yline,-2.48)]
for k in range(1,25):
    a=k*math.pi/48;down.append((endx,yline-.65*(1-math.cos(a)),-2.48-.65*math.sin(a)))
down.append((endx,-1.94,-3.13))
pipe('Supply airway to face',down,rduct, zinc,(1,0,0))
circle('Open supply mouth',(endx,-1.94,-3.13),(1,0,0),(0,0,1),rduct,.026,bright)
section('06 | Separate return airway and exhaust stack')
ex=2.01;ey=2.02;er=.305
# The fresh-air fan pressurises the face; this independent upcast is its return path.
# Its underground mouth looks toward the return side, away from the supply mouth.
ret=[(ex,ey+1.79,-3.18),(ex,ey+.60,-3.18)]
for k in range(1,25):
    a=k*math.pi/48
    ret.append((ex,ey+.60-.60*math.sin(a),-2.58-.60*math.cos(a)))
ret.append((ex,ey,2.80))
pipe('Independent return riser',ret,er,zinc,(1,0,0))
circle('Underground return pickup lip',ret[0],(1,0,0),(0,0,1),er,.023,bright)
for j in range(-3,4):
    v=j*.074;h=math.sqrt((er-.008)**2-v*v)
    rod('Pickup debris grille',(ex+v,ret[0][1]-.012,-3.18-h),(ex+v,ret[0][1]-.012,-3.18+h),.008,steel,8)
curb(ex,ey,er+.014)
# Rolled return pipe seams, removable inspection hatch, bolts and directional cowl.
for i,(x,y,r,levels) in enumerate([(endx,yline,rduct,[-.46,-1.38,-2.32]),(ex,ey,er,[-2.30,-1.29,-.29,.49,1.23,2.01,2.79])]):
    for j,z in enumerate(levels):
        pipe('Flanged duct joint',[(x,y,z-.026),(x,y,z+.026)],r+.033,steel if i==0 else metal,(1,0,0),.02)
        for k in range(8):
            a=math.tau*k/8
            bolt((x+(r+.022)*math.cos(a),y+(r+.022)*math.sin(a),z+.025),(0,0,1),.014)
    for z in (-.91,-2.07):
        for side in (-1,1):
            box('Duct bearer end',(x+side*(r+.105),y,z),(.18,.158,.069),metal)
        circle('Suspension collar',(x,y,z),(1,0,0),(0,1,0),r+.006,.023,metal)
for z in (.72,2.20):
    pipe('Red oxide return identification band',[(ex,ey,z),(ex,ey,z+.105)],er+.009,rust,(1,0,0),.009)
box('Exhaust cleanout cover',(ex,ey-.297,1.09),(.25,.067,.321),metal,.029)
for dx in (-.10,.10):
    for zz in (.964,1.212):bolt((ex+dx,ey-.332,zz),(0,-1,0),.017)
# Weather-shedding discharge points to the rear and above the inlet awning.
cowl=[]
for j in range(39):
    a=math.radians(68)*j/38
    cowl.append(Vector((ex,ey+.49*(1-math.cos(a)),2.80+.49*math.sin(a))))
tip=cowl[-1]+Vector((0,.34*math.sin(a),.34*math.cos(a)))
cowl.append(tip)
pipe('Rear-facing high exhaust cowl',cowl,er+.002,metal,(1,0,0),.018)
for j in (0,9,18,27,38):
    p=cowl[j];ang=math.radians(68)*j/38
    circle('Pressed cowl gore seam',p,(1,0,0),(0,math.cos(ang),-math.sin(ang)),er+.007,.012,bright)
circle('Open exhaust discharge lip',tip,(1,0,0),(0,math.cos(a),-math.sin(a)),er+.006,.024,bright)
for j in range(-2,3):
    offset=j*.089;h=math.sqrt((er-.01)**2-offset**2)
    center=tip+Vector((offset,-.028*math.sin(a),-.028*math.cos(a)))
    side=Vector((0,math.cos(a),-math.sin(a)))*h
    rod('Cowl bird guard',center-side,center+side,.009,bright,8)
for sign in (-1,1):
    girder('Braced stack shoe',(ex+sign*.42,ey+.19,.285),(ex+sign*.27,ey+.09,1.05),.044,.045,steel)
    box('Stack brace foot',(ex+sign*.42,ey+.19,.288),(.107,.102,.035),steel)
plaque('EXHAUST',ex,ey-er-.022,1.67,.481,rust)
section('07 | Working-level airway linings')
for x,y,r in [(endx,yline,rduct),(ex,ey,er)]:
    for side in (-1,1):
        # Lining pier on each side, with wind bracing and pipe supports across the back.
        box('Guide angle for duct bearer',(x+side*(r+.16),y,-1.48),(.074,.109,3.02),steel,.004)
        for z in (-.91,-2.07):
            box('Wall anchor plate',(x+side*(r+.16),y,z),(.123,.179,.123),bright,.006)
    box('Lined airway back wall',(x,y+r+.185,-1.32),(2*r+.43,.17,2.66),concrete,.012)
    for side in (-1,1):
        for z in (-.91,-2.07):
            girder('Bracket to airway wall',(x+side*(r+.16),y,z),(x+side*(r+.16),y+r+.105,z),.052,.068,steel)
# Stencilled flow arrows identify the two vertical services in the cutaway.
for x,y,r,z,direction,m in [(endx,yline,rduct,-1.05,-1,sage),(ex,ey,er,-1.42,1,rust)]:
    outline=[(-.045,-.17),(.045,-.17),(.045,.025),(.103,.025),(0,.171),(-.103,.025),(-.045,.025)]
    vs=[(x+xx,y-math.sqrt((r+.012)**2-xx**2)-.004,z+sign*direction) for xx,sign in outline]
    slab('Stencilled direction of air',vs,(0,-.002,0),m,0)
# Shaft context belongs only to the siting and section scenes; the asset can be used alone.
shaft_x=5.75
shaft_context=collection('Review | installed Shaft Development G1',scene)
shaft_skin=collection('Review | foreground shaft lining',scene)
with bpy.data.libraries.load(str(repo/'art_source/shaft_development/shaft_development_g1.blend')) as (src,data):
    data.collections=['Shaft | permanent works','Shaft | foreground lining removed for section','Shaft | starter cage and ore tram']
for i,c in enumerate(data.collections):
    ob=bpy.data.objects.new('Installed shaft '+str(i+1),None)
    (shaft_skin if i==1 else shaft_context).objects.link(ob)
    ob.instance_type='COLLECTION';ob.instance_collection=c;ob.location=(shaft_x,0,0)

# Strip only the foreground cladding in the section illustration so the ladder,
# open gate and lowered cart remain legible from the same angle as the two airways.
section_context=collection('Review | shaft cut for ladder and cage visibility',scene)
cut_core=collection('Review only | exposed shaft frames')
for ob in data.collections[0].objects:
    if not ob.name.startswith(('Partition slat','Partition girt','Crosscut east lagging','East wall lagging','East lining beside goods door','East set wale')):
        cut_core.objects.link(ob)
for c in (cut_core,data.collections[2]):
    instance=bpy.data.objects.new('Cut shaft reference',None)
    section_context.objects.link(instance)
    instance.instance_type='COLLECTION';instance.instance_collection=c;instance.location=(shaft_x,0,0)
# All 60 poses of the installed shaft are considered, including the swinging gate
# and loaded cart crossing the surface rails. X gaps separate their swept volumes.
check_scene=bpy.data.scenes.new('Temporary shaft clearance measurement')
for col in data.collections:check_scene.collection.children.link(col)
bpy.context.window.scene=scene;bpy.context.view_layer.update()
geometry=[o for o in asset.all_objects if o.type in ('MESH','CURVE','FONT')]
east=max((o.matrix_world@Vector(v)).x for o in geometry for v in o.bound_box)
assert east<shaft_x-2.5, 'Ventilation geometry enters the shaft plot'
targets={'cage':[],'landing':[],'cart and rails':[]}
for col in data.collections:
    for o in col.objects:
        if o.type not in ('MESH','CURVE','FONT'):continue
        if o.name.startswith(('Cage','Guide shoe')):targets['cage'].append(o)
        if o.name.startswith(('Ladder','Iron ladder','Step-through','First landing','Landing','Crosscut','Gate')):targets['landing'].append(o)
        if o.name.startswith(('Station rail','Cart','Mine wheel','Tram tub','Wheel flange','Tub rolled')):targets['cart and rails'].append(o)
bpy.context.window.scene=check_scene
for key,objects in targets.items():
    assert objects,key
    gap=1e9
    for frame in range(1,61):
        check_scene.frame_set(frame)
        west=min((o.matrix_world@Vector(v)).x+shaft_x for o in objects for v in o.bound_box)
        gap=min(gap,west-east)
    assert gap>0,key
    asset['Minimum X separation m | '+key]=round(gap,3)
    print('Measured separation:',key,round(gap,3),'m',flush=True)
asset['Gap to 5 m shaft plot m']=round(shaft_x-2.5-east,3)
bpy.context.window.scene=scene
bpy.data.scenes.remove(check_scene)
scene.frame_set(1)
# Two ground presentations. The working bench ends at the real shaft lining in context.
coll=collection('Review | working bench',scene)
def ground(x0,x1,y0,y1):
    box('Quarry gravel',((x0+x1)/2,(y0+y1)/2,-.22),(x1-x0,y1-y0,.40),earth,.005)
# Continuous grade except where the two curb flashings and the shaft lining cover holes.
holes=[(endx-.443,endx+.443,yline-.443,yline+.443),(ex-.32,ex+.32,ey-.32,ey+.32),(shaft_x-1.57,shaft_x+1.46,-1.28,1.37)]
ys=sorted({-70.,70.,*(v for h in holes for v in h[2:])})
for ya,yb in zip(ys,ys[1:]):
    left=-80.
    for xa,xb,_,_ in sorted(h for h in holes if h[2]<(ya+yb)/2<h[3]):
        ground(left,xa,ya,yb);left=xb
    ground(left,80.,ya,yb)
solo_patch=collection('Review | ground beneath hidden shaft',scene)
coll=solo_patch;ground(shaft_x-1.58,shaft_x+1.47,-1.29,1.38)
strata=collection('Review | cut bench beneath blower',scene);coll=strata
rock=surface('Bedded quarry subsoil',[(.12,.102,.077),(.20,.164,.111),(.28,.234,.169)],2,0,.92,(.75,.8,7))
# Cut only beneath the machine feet to leave both airways and shaft landings exposed.
box('Rock beneath isolated machine plinth',(-1.07,.12,-1.91),(3.80,2.44,3.62),rock,.065)
box('Gravel overburden',(-1.07,.12,-.093),(3.82,2.45,.178),earth,.028)
coll=collection('Studio | cameras and lighting',scene)
world=bpy.data.worlds.new('Quarry skylight');world.use_nodes=True
bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.395,.368,.322,1);bg.inputs[1].default_value=.67
scene.world=world
for name,origin,power,size,color in [('Warm broad daylight',(-4,-6,7),1080,6,(1,.90,.78)),('Overcast sky',(3,-2,7),720,5,(.85,.92,1)),('Edge light',(1,5,7),1100,5,(1,.94,.84))]:
    light(name,origin,power,size,color,(0,0,1))
hero=camera('Intake and return stack',(-.12,.40,1.69),(3.45,-10.9,3.35),8.08)
rear_cam=camera('Drive guard and exhaust mouth',(-.15,.58,1.48),(-5,10.1,3.95),8.35)
pair_cam=camera('Shaft-side placement',(2.05,.20,1.33),(4.7,-14.2,8.5),14.35)
section_cam=camera('Separate air routes and first landing',(2.28,.42,-.56),(6.7,-14.6,3.65),14.55)
scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=True
scene.render.resolution_x=1440;scene.render.resolution_y=960;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
scene.camera=hero
views=[(scene,'surface',hero),(scene.copy(),'maintenance',rear_cam),(scene.copy(),'shaft-side',pair_cam),(scene.copy(),'cutaway',section_cam)]
for sc,key,cam in views:
    sc.name={'surface':'01 | Surface blower and exhaust','maintenance':'02 | Drive and exhaust','shaft-side':'03 | Shaft-side installation study','cutaway':'04 | Working-level airways'}[key]
    sc.use_fake_user=True
    sc.camera=cam;sc.frame_set(31 if key=='cutaway' else 1)
    layer=sc.view_layers[0].layer_collection.children
    if key in ('surface','maintenance'):
        layer[shaft_context.name].exclude=True;layer[shaft_skin.name].exclude=True
    else:layer[solo_patch.name].exclude=True
    if key!='cutaway':
        layer[strata.name].exclude=True;layer[section_context.name].exclude=True
    if key=='cutaway':
        layer['Review | working bench'].exclude=True;layer[shaft_skin.name].exclude=True
        layer[shaft_context.name].exclude=True;sc.render.resolution_y=1090
    sc.render.filepath='//renders/underground-ventilation-g1-'+key+'.png'
bpy.context.window.scene=scene
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'underground-ventilation-g1.blend'),compress=True)
for sc,key,cam in views:
    bpy.context.window.scene=sc
    bpy.ops.render.render(write_still=True,scene=sc.name)
