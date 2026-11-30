"""Build one of the two approved Mine Support G1 forms in background Blender."""
import ast
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

base = Path(__file__).resolve().parent
mine = base.parent
repo = mine.parents[1]
variant = sys.argv[sys.argv.index('--') + 1]
title = {'tunnel': 'Tunnel Support', 'quarry': 'Quarry Wall Support'}[variant]
rng = random.Random(324 if variant == 'tunnel' else 542)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.name = '01 | ' + title + ' in place'

def reuse(path, names):
    selected = [n for n in ast.parse(path.read_text()).body
                if isinstance(n, ast.FunctionDef) and n.name in names.split()]
    exec(compile(ast.Module(body=selected, type_ignores=[]), str(path), 'exec'), globals())

reuse(repo/'.asset-image/pickups/build_pickup.py', 'setup finish mesh box rod loft')
reuse(mine/'mine-control-g1/build.py', 'material textured collection')
reuse(mine/'mine-control-g2/build.py', 'surface camera light')
group = None
asset = collection('Mine Support G1 | ' + title, scene)
asset.asset_mark()
asset.asset_data.description = title + ' for a threatened mine face or approach.'
asset['variant'] = title

def section(name):
    global coll
    coll = collection(name)
    asset.children.link(coll)

wood = {}
for axis in range(3):
    stretch = [8, 8, 8]
    stretch[axis] = .5
    for tint, k in enumerate((.76,.95,1.2)):
        wood[axis,tint] = textured('Hewn oak %s %s' % ('XYZ'[axis],tint),
            [(p,tuple(k*v for v in c)) for p,c in [
                (.20,(.054,.036,.023)),(.38,(.117,.073,.043)),(.50,(.215,.146,.083)),
                (.59,(.132,.091,.057)),(.75,(.33,.25,.162))]],stretch,3.6,dist=.022,distort=.65)
iron = surface('Forged iron straps',[(.045,.041,.038),(.116,.10,.077),(.23,.142,.073)],7,.56)
steel = surface('Rubbed hex-head iron',[(.14,.131,.111),(.29,.259,.198)],6,.6)
check = material('Open seasoning check',(.068,.044,.028))
brick = [surface('Fired brick %d'%i,[(.17*k,.068*k,.039*k),(.36*k,.151*k,.078*k)],8)
         for i,k in enumerate((.73,.9,1.07,1.2))]
cement = surface('Weathered cast footing',[(.195,.18,.147),(.36,.335,.275),(.49,.46,.38)],10)
mortar = surface('Mortar joint',[(.142,.134,.11),(.225,.214,.181)])
earth = textured('Quarry dust and gravel',[(.18,(.121,.103,.076)),(.43,(.235,.207,.151)),(.62,(.357,.321,.25)),(.84,(.442,.412,.33))],(1,1,1),5,dist=.043)
stones = [surface('Fractured quarry rock %02d'%i,[tuple(k*v for v in c) for c in colors],5,axes=(1.2,1.1,2.6))
          for i,(k,colors) in enumerate([(k, [( .16,.151,.127),(.36,.339,.285),(.51,.479,.397)]) for k in (.65,.80,1,1.2)] +
          [(1,[(.179,.142,.093),(.33,.272,.182),(.462,.385,.265)]), (1,[(.143,.153,.15),(.27,.29,.277),(.366,.386,.37)])])]
endwood = textured('Exposed end cut',[(.22,(.11,.077,.048)),(.47,(.225,.156,.091)),(.73,(.32,.231,.144))],(5,5,5),4,dist=.019)

def timber(name, pos, dims, splits=False):
    axis = max(range(3), key=lambda i:dims[i])
    ob = box(name,pos,dims,wood[axis,rng.randrange(3)],min(.014,min(dims)*.10))
    ob.data.materials.append(endwood)
    for face in ob.data.polygons:
        if abs(face.normal[axis])>.9: face.material_index=1
    if splits:
        # Tapered seasoning checks drawn on the exposed end grain.
        for sign in (-1,1):
            a,b = [i for i in range(3) if i!=axis]
            outer = Vector(pos); outer[axis]+=sign*(dims[axis]/2+.001)
            outer[a]+=rng.uniform(-.25,.25)*dims[a]; outer[b]-=dims[b]*.49
            tip=outer.copy(); tip[b]+=dims[b]*rng.uniform(.28,.68);tip[a]+=.016
            side=outer.copy();side[a]+=.009
            mesh('Tapered end check',[outer,side,tip],[(0,1,2)],check)
    return ob

def bolt(p, normal, size=.028):
    p,n=Vector(p),Vector(normal)
    rod('Forged washer',p,p+n*.012,size*1.45,iron,12)
    rod('Square drift head',p+n*.010,p+n*.033,size,steel,4)

def rubble(name, centre, dims, mat):
    # Three irregular polygon rings give each stone broken faces and a stable bed.
    dx,dy,dz=[v/2 for v in dims]
    count=rng.choice((6,7,8))
    phase=rng.uniform(-.36,.36)
    angles=[phase+math.tau*(i+rng.uniform(-.15,.15))/count for i in range(count)]
    sections=[]
    for z,factor in [(-1,.77),(-.12,1.0),(1,.69)]:
        row=[]
        for angle in angles:
            r=factor*rng.uniform(.85,1.1)
            row.append((dx*r*math.cos(angle)+(.08*dx if z>0 else 0),
                        dy*r*math.sin(angle),dz*(z+rng.uniform(-.15,.15))))
        sections.append(row)
    ob=loft(name,sections,mat)
    ob.location=centre
    return ob

def brick_pier(x,y):
    box('Spread footing',(x,y,.085),(.67,.65,.17),cement,.025)
    box('Lime bed',(x,y,.256),(.57,.55,.19),mortar,.004)
    for row in range(2):
        for i in (-1,1):
            for j in (-1,1):
                # Reverse the bond across alternate courses.
                if row==0: pos=(x+i*.149,y+j*.14,.21); dims=(.285,.267,.081)
                else: pos=(x+i*.141,y+j*.148,.306);dims=(.268,.284,.083)
                box('Bearing brick',pos,dims,rng.choice(brick),.008)
    box('Pier cap',(x,y,.383),(.59,.59,.07),cement,.012)

def tunnel():
    section('01 | Three timber portal sets')
    for y in (-2,0,2):
        for sign in (-1,1):
            x=sign*1.58
            brick_pier(x,y)
            timber('Hewn jamb',(x,y,1.615),(.32,.36,2.40),True)
            timber('Sole packer',(x,y,.437),(.40,.42,.04))
            # Mitred shoulders seat the brace on the jamb and against the cap.
            profile=[(1.42,2.13),(1.42,2.39),(.99,2.815),(.735,2.815)]
            loft('Splayed knee', [[(sign*u,y+v,z) for u,z in profile] for v in (-.138,.138)],wood[2,1],.009)
            for z in (.67,2.66):
                box('Jamb strap',(x,y-.185,z),(.269,.013,.084),iron,.003)
                for off in (-.082,.082):bolt((x+off,y-.194,z),(0,-1,0),.016)
            box('Packing behind lower fishplate',(x,y-.1845,2.725),(.135,.011,.18),iron,.002)
            box('Cap joint fishplate',(x,y-.199,2.82),(.135,.021,.34),iron,.006)
            for z in (2.71,2.94):bolt((x,y-.210,z),(0,-1,0))
        timber('Mortised cap beam',(0,y,2.985),(3.80,.396,.34),True)
    section('02 | Side lagging and crown lagging')
    for sign in (-1,1):
        if sign==1: section('03 | Cutaway side and crown boards')
        for j in range(12):
            timber('Rough side lagging',(sign*1.80,0,.49+j*.228),(.121,4.37,.211))
    for j in range(15):
        if j==0: section('04 | Far crown boards')
        if j==7:
            global coll
            coll=asset.children['03 | Cutaway side and crown boards']
        timber('Crown lagging',((j-7)*.246,0,3.22),(.232,4.38,.13))
    asset['central_clear_width_m']=2.49
    asset['central_clear_height_m']=2.13

def drain():
    # The concrete is built up to a semicircular through-opening; the channel is hollow.
    x=1.94; outer=.235; radius=.160; spring=.073
    for side in (-1,1):
        lo,hi=sorted((side*outer,side*radius))
        box('Culvert jamb',(x+(lo+hi)/2,0,spring/2),(hi-lo,1.63,spring),cement,.004)
    for i in range(16):
        a,b=math.pi*i/16,math.pi*(i+1)/16
        for y0,y1 in [(-.815,.815)]:
            outline=[(x+r*math.cos(t),spring+r*math.sin(t)) for r,t in [(radius,a),(outer,a),(outer,b),(radius,b)]]
            loft('Cast arch segment',[[(xx,y,z) for xx,z in outline] for y in (y0,y1)],cement)
    for lo,hi in [(-3.13,x-outer),(x+outer,3.13)]:
        box('Continuous crib sill',((lo+hi)/2,0,.1525),(hi-lo,1.62,.305),cement,.014)
    # Spandrels follow the arch up to the flat timber seat.
    for i in range(16):
        a,b=math.pi*i/16,math.pi*(i+1)/16
        x0,z0=x+outer*math.cos(a),spring+outer*math.sin(a)
        x1,z1=x+outer*math.cos(b),spring+outer*math.sin(b)
        outline=[(x0,z0),(x1,z1),(x1,.311),(x0,.311)]
        loft('Arch spandrel',[[(xx,y,z) for xx,z in outline] for y in (-.80,.80)],cement)
    box('Drain invert',(x,0,.012),(.328,1.67,.024),cement,.004)
    box('Splash stone',(x,-.99,.027),(.46,.34,.054),cement,.009)

def quarry():
    section('01 | Strip footing and open toe drain')
    drain()
    section('02 | First stretcher course')
    # Caps bear on headers, which span between the front and rear stretchers.
    cross=(-2.78,-.93,.93,2.78)
    z=.305
    for course in range(9):
        if course==1: section('03 | Interlocked crib courses')
        if course%2==0:
            for y in (-.60,.60):
                timber('Continuous stretcher',(0,y,z+.105),(6.15,.258,.21),True)
            z+=.21
        else:
            for x in cross:
                timber('Through header',(x,0,z+.125),(.26,1.63,.25),True)
            z+=.25
    section('04 | Crown fastenings')
    for x in cross:
        for y in (-.60,.60):
            bolt((x,y,z),(0,0,1),.036)
    section('05 | Keeper straps')
    for x in (cross[0],cross[-1]):
        for zbolt in (.89,1.81):
            box('Forged keeper strap',(x,-.736,zbolt),(.092,.020,.23),iron,.003)
            for dz in (-.065,.064):bolt((x,-.747,zbolt+dz),(0,-1,0),.018)
    for layer in range(7):
        if layer in (0,1): section('06 | First fill course' if layer==0 else '07 | Graded stone packing')
        for bay in range(3):
            lo,hi=cross[bay]+.126,cross[bay+1]-.126
            for row in range(3):
                n=4 if (layer+row)%2 else 5
                boundaries=[lo]+[lo+(hi-lo)*(i+rng.uniform(-.23,.23))/n for i in range(1,n)]+[hi]
                for left,right in zip(boundaries,boundaries[1:]):
                    rubble('Packed angular stone',((left+right)/2,(row-1)*.405+rng.uniform(-.028,.028),
                           .444+layer*.285+rng.uniform(-.021,.021)),((right-left)*1.19,.51,.354),rng.choice(stones))

if variant=='tunnel': tunnel()
else: quarry()

# Geology is staged in its own collection and can be switched off for placement review.
terrain=collection('Review | surrounding mine geology',scene)
coll=terrain
def tunnel_face():
    # Sweep a continuous rock lining behind the lagging and open the approach through the face.
    mouth=[(-1.88,-.14),(-1.89,.65),(-1.90,1.35),(-1.89,2.08),(-1.91,2.76),(-1.90,3.22),(-1.39,3.29),(-.75,3.29),(0,3.30),(.72,3.30),(1.43,3.29),(1.91,3.22),(1.91,2.72),(1.90,2.05),(1.91,1.31),(1.9,.62),(1.89,-.14)]
    verts=[];faces=[]
    for row in range(8):
        for i,(x,z) in enumerate(mouth):
            dx=x;dz=z-1.42
            xx=x+dx*.32*row+rng.uniform(-.07,.07)*min(1,row)
            zz=max(-.19,z+dz*.36*row+rng.uniform(-.09,.09)*min(1,row))
            verts.append((xx,-1.83+row*.24+rng.uniform(-.24,.24)*min(1,row),zz))
            if row and i:
                k=len(verts)-1;n=len(mouth)
                faces.extend([(k-n-1,k-n,k),(k-n-1,k,k-1)])
    geology=mesh('Fractured face around the adit',verts,faces,stones[1])
    for m in stones: geology.data.materials.append(m)
    for f in geology.data.polygons:f.material_index=rng.choice((0,0,0,1,2,3))
    verts=[];faces=[]
    for row in range(17):
        for i,(x,z) in enumerate(mouth):
            v=len(verts);verts.append((x+rng.uniform(-.019,.019),-1.83+row*.64,z+rng.uniform(-.02,.02)))
            if row and i:
                n=len(mouth);faces.extend([(v-n-1,v-1,v),(v-n-1,v,v-n)])
    mesh('Exposed underground stone',verts,faces,stones[1])
    box('Receding gallery shadow',(0,8.45,1.6),(4.6,.3,3.8),stones[0])
    # Pieces of the exposed outcrop break up the portal silhouette and follow the bedding.
    for layer in range(10):
        for sign in (-1,1):
            x=1.95 if layer<7 else 0
            while x<6.4:
                span=rng.uniform(.55,1.68)
                z=layer*.49 + .071*x + rng.uniform(-.09,.08)
                piece=rubble('Projecting portal outcrop',(sign*(x+span/2),-1.69+min(x-1.95,3)*.18,z),
                             (span*1.16,rng.uniform(.54,1.05),rng.uniform(.54,.83)),rng.choice(stones))
                piece.rotation_euler.y=sign*rng.uniform(-.14,.02)
                x+=span*.90
    for j in range(150):
        side=rng.choice((-1,1));x=side*rng.uniform(1.96,6.8);y=rng.uniform(-3.4,-1.10)
        r=rng.uniform(.05,.34)
        rubble('Portal scree',(x,y,r*.17),(r*1.4,r,r*.80),rng.choice(stones))
def quarry_face():
    # Stepped, fractured strata with a battered toe behind the crib.
    for layer in range(11):
        x=-9
        while x<9:
            w=rng.uniform(.85,2.7)
            y=.89+layer*.30+.22*math.sin(x*.87+layer*.72)+rng.uniform(-.18,.18)
            z=-.24+layer*.47 + .25*math.sin(x*.63+layer*.24)
            dx=rng.uniform(-.43,.43); lift=rng.uniform(-.33,.28)
            front=[(x,y,z),(x+w,y+.10,z+lift),(x+w+dx,y+.27,z+.61+lift),(x+dx,y+.16,z+.59)]
            back=[(a,b+2.7,c+.18) for a,b,c in front]
            loft('Exposed bedding plane',[front,back],rng.choice(stones),.024)
            outcrop=rubble('Fractured ledge',(x+w*.43,y+.11,z+.22),(w*1.30,rng.uniform(.56,1.22),rng.uniform(.64,.99)),rng.choice(stones))
            outcrop.rotation_euler.y=rng.uniform(-.22,.23)
            x+=w-.10
    for j in range(140):
        x=rng.choice((-1,1))*rng.uniform(3.14,7)
        r=rng.uniform(.035,.29)
        rubble('Toe scree',(x,rng.uniform(-1.05,1.48),r*.19),(r*1.7,r*1.2,r),rng.choice(stones))
grass=surface('Dry grass at the rock toe',[(.069,.073,.032),(.17,.157,.071),(.29,.216,.105)],4)
if variant=='quarry':
    for j in range(38):
        x=rng.choice((-1,1))*rng.uniform(3.1,7)
        y=rng.uniform(-.95,.72)
        for blade in range(rng.randint(4,10)):
            h=rng.uniform(.055,.23); u=rng.uniform(-.13,.13);v=rng.uniform(-.09,.09)
            mesh('Dry bent blade',[(x-.012,y,.003),(x+.014,y,.003),(x+u*.38+.008,y+v*.4,h*.66),(x+u,y+v,h),(x+u*.38-.007,y+v*.4,h*.65)],[(0,1,2,4),(4,2,3)],grass)
if variant=='tunnel': tunnel_face()
else: quarry_face()
for j in range(120):
    x,y=rng.uniform(-5,5),rng.uniform(-4.4,-1)
    r=rng.uniform(.012,.058)
    rubble('Scattered chips',(x,y,0),(r*1.85,r,r*.80),rng.choice(stones))
studio=collection('Review | lights, floor and cameras',scene);coll=studio
box('Review floor',(0,0,-.101),(100,100,.20),earth)
world=bpy.data.worlds.new('Soft open sky');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.50,.53,.55,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.48
scene.world=world
light('Sunlit opening',(-4,-6,8),2200,5.2,(1,.86,.70),(0,0,1.3))
light('Cool bounce',(4,-4,5),1080,5.6,(.78,.87,1),(0,0,1.4))
light('Roof bounce',(-1,3,6),1050,4,(1,.9,.71),(0,0,1.5))
if variant=='tunnel':
    light('Portal daylight reflected into first bay',(0,-1.63,2.68),42,1.55,(1,.87,.70),(0,1.9,1.2))
    light('Reflected gallery light',(.78,.75,2.65),16,1.05,(1,.83,.63),(-.5,2.05,1.1))
    hero=camera('Approach to portal line',(0,-.5,1.52),(2.7,-10,1.58),6.85)
    isolated=camera('Three sets and crown lagging',(0,0,1.47),(5.2,-8,3.2),7.85)
else:
    hero=camera('At the quarry toe',(0,0,1.37),(4.7,-10,3.35),8.65)
    isolated=camera('Header ties and fill from above',(0,0,1.09),(4.8,-7,5.4),8.25)
scene.camera=hero
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=1280;scene.render.resolution_y=880;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-1.55
clean=scene.copy();clean.name='02 | Isolated construction';clean.use_fake_user=True
clean.view_layers[0].layer_collection.children[terrain.name].exclude=True
if variant=='tunnel':
    clean.view_layers[0].layer_collection.children[asset.name].children['03 | Cutaway side and crown boards'].exclude=True
clean.camera=isolated
stem=title.lower().replace(' ','-')+'-g1'
scene.render.filepath='//renders/'+stem+'-site.png'
clean.render.filepath='//renders/'+stem+'-construction.png'
bpy.context.window.scene=scene
bpy.context.view_layer.update()
assert len(asset.all_objects)>100
print(title,'asset pieces',len(asset.all_objects),flush=True)
render_scenes = [scene,clean]
if variant=='quarry':
    exec(compile((base/'quarry_stack.py').read_text(),str(base/'quarry_stack.py'),'exec'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/(stem+'.blend')),compress=True)
for sc in render_scenes:
    bpy.context.window.scene=sc
    bpy.ops.render.render(write_still=True,scene=sc.name)
