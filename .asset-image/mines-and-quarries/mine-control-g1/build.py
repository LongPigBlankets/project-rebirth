"""Build both placements of the Mine Control G1 review model in metres, Blender Z up."""
from pathlib import Path
import ast
import json
import math
import random
import bpy
from mathutils import Vector, noise

base=Path(__file__).resolve().parent
repo=base.parents[2]
rng=random.Random(916)
bpy.ops.wm.read_factory_settings(use_empty=True)
flat=bpy.context.scene
flat.name='01 Flat ground'
slope=bpy.data.scenes.new('02 Hillside')
for scene in (flat,slope):scene.unit_settings.system='METRIC'
def collection(name,*scenes):
    c=bpy.data.collections.new(name)
    for scene in scenes:scene.collection.children.link(c)
    return c
building=collection('Mine Control G1 | shared building',flat,slope)
building.asset_mark()
building.asset_data.description='8 × 8 m mine dispatch, stores and tool shed'
coll=building
src=repo/'.asset-image/pickups/build_pickup.py'
names={'empty','setup','finish','mesh','box','rod','line','loft','slab'}
defs=[n for n in ast.parse(src.read_text()).body if isinstance(n,ast.FunctionDef) and n.name in names]
exec(compile(ast.Module(body=defs,type_ignores=[]),str(src),'exec'))
group=empty('Mine Control G1')
building_root=group
def section(name):
    global group
    group=empty(name)
    group.parent=building_root
    return group

def material(name,color,rough=.78,metal=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
    return m
def textured(name,colors,axes=(1,1,1),scale=4,rough=.77,metal=0,dist=.018,distort=.25):
    m=material(name,colors[len(colors)//2][1],rough,metal);t=m.node_tree
    co=t.nodes.new('ShaderNodeTexCoord');v=t.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY'
    t.links.new(co.outputs['Object'],v.inputs[0]);v.inputs[1].default_value=axes
    info=t.nodes.new('ShaderNodeObjectInfo');n=t.nodes.new('ShaderNodeTexNoise');n.noise_dimensions='4D';t.links.new(info.outputs['Random'],n.inputs['W'])
    t.links.new(v.outputs['Vector'],n.inputs['Vector']);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=4.5;n.inputs['Distortion'].default_value=distort
    ramp=t.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp
    for i,(pos,c) in enumerate(colors):
        el=r.elements[i] if i<2 else r.elements.new(pos);el.position=pos;el.color=(*c,1)
    t.links.new(n.outputs['Fac'],ramp.inputs[0]);bs=t.nodes['Principled BSDF'];t.links.new(ramp.outputs[0],bs.inputs['Base Color'])
    b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.24;b.inputs['Distance'].default_value=dist
    t.links.new(n.outputs['Fac'],b.inputs['Height']);t.links.new(b.outputs[0],bs.inputs['Normal'])
    return m
wood={}
for shade,factor in [('plank',1),('frame',.76),('cut',1.29),('grey',.92)]:
    for axis in range(3):
        dims=[10,10,10];dims[axis]=.44
        colors=[(.23,(.076,.041,.024)),(.40,(.179,.095,.048)),(.54,(.305,.186,.095)),(.61,(.206,.129,.066)),(.74,(.42,.30,.18))]
        if shade=='grey':colors=[(p,tuple((k+sum(c)/3)*.5 for k in c)) for p,c in colors]
        wood[shade,axis]=textured('Timber | '+shade+' / '+'XYZ'[axis],[(p,tuple(x*factor for x in c)) for p,c in colors],dims,2.8,dist=.023,distort=.85)
def timber(name,loc,dimensions,shade='plank',bevel=.009):
    axis=max(range(3),key=lambda i:dimensions[i])
    return box(name,loc,dimensions,wood[shade,axis],bevel)
def beam(name,a,b,width,depth,shade='frame'):
    a,b=Vector(a),Vector(b)
    ob=timber(name,(a+b)*.5,(width,depth,(b-a).length),shade)
    ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();return ob
iron=textured('Black iron and worn strap edges',[(.24,(.052,.043,.031)),(.48,(.079,.081,.075)),(.76,(.198,.183,.146))],scale=8,metal=.71,rough=.54)
roof=textured('Dull zinc | patches of oxide',[(.20,(.088,.047,.022)),(.36,(.161,.071,.034)),(.435,(.18,.13,.09)),(.46,(.13,.16,.16)),(.60,(.26,.29,.28)),(.78,(.21,.23,.22))],(1.8,.8,1),2,rough=.63,metal=.53)
stone=textured('Ochre fieldstone',[(.2,(.14,.092,.056)),(.48,(.29,.225,.155)),(.76,(.46,.383,.262))],scale=6,dist=.043)
soil=textured('Compacted gravel and dirt',[(.20,(.134,.102,.071)),(.47,(.191,.152,.108)),(.78,(.253,.210,.159))],scale=16,dist=.075)
subsoil=textured('Exposed soil edge',[(.25,(.102,.066,.041)),(.76,(.268,.176,.101))],scale=7)
paper=material('Cream survey paper',(.68,.51,.29));page=material('Ledger paper',(.73,.632,.412))
brass=material('Ochre enamel tally tags',(.69,.345,.055),.58,.34);ink=material('Survey ink',(.106,.082,.055))
leather=material('Ledger cloth',(.15,.075,.042));canvas=textured('Hessian sackcloth',[(.2,(.21,.144,.077)),(.74,(.43,.33,.182))],(5,5,6),14)
leaf=material('Rim grass',(.22,.213,.083));stonesmall=textured('Weathered gravel',[(.2,(.117,.085,.059)),(.52,(.228,.181,.130)),(.79,(.32,.262,.184))],scale=14)
def nail(x,y,z,r=.018):
    return rod('Forged nail or bolt',(x,y+.016,z),(x,y-.008,z),r,iron,8)
def upr(x,y,z1,z0=.0,w=.15):
    timber('Braced upright',(x,y,(z1+z0)/2),(w,w,z1-z0),'frame')
    if y<.5 and z1-z0>.42:
        box('Foot strap',(x,y,z0+.22),(w+.01,w+.012,.075),iron,.005)
        nail(x,y-w*.5-.012,z0+.22)
def joinery(x,y,z,w):
    box('Header strap',(x,y-.012,z),(w,.034,.102),iron,.009)
    for dx in (-w*.32,w*.32):nail(x+dx,y-.040,z)
def wall(x0,x1,y0,y1,top,across,base_z=0):
    # Board faces are flush with the prescribed inner room planes.
    height=top-base_z;count=math.ceil(height/.183);h=height/count
    for j in range(count):
        shade=rng.choice(['plank','plank','grey','cut'])
        timber('Sawn weatherboard',((x0+x1)/2,(y0+y1)/2,base_z+h*(j+.5)),(x1-x0,y1-y0,h-.003),shade)
def sloping_roof(name,x0,x1,y0,y1,zfn,across):
    # Ridges run down the fall. Separate overlapping metal sheets make the laps readable.
    cross0,cross1=(y0,y1) if across else (x0,x1)
    n=math.ceil((cross1-cross0)/.78)
    for i in range(n):
        lo=cross0+(cross1-cross0)*i/n;hi=cross0+(cross1-cross0)*(i+1)/n+.012
        vs=[];fs=[];steps=72
        for j in range(steps+1):
            t=lo+(hi-lo)*j/steps;offset=.019*math.cos((t-cross0)*math.tau/.113)+.002*i
            for end in ((x0,x1) if across else (y0,y1)):
                x,y=(end,t) if across else (t,end);vs.append((x,y,zfn(x,y)+offset))
            if j:fs.append((2*j-2,2*j-1,2*j+1,2*j))
        ob=mesh(name+' | corrugated sheet',vs,fs,roof)
        mod=ob.modifiers.new('Folded sheet edge','SOLIDIFY');mod.thickness=.007
    for x in (x0+.12,x1-.12):
        for k in range(7):
            y=y0+.14+(y1-y0-.28)*k/6
            rod('Roof fixing',(x,y,zfn(x,y)-.01),(x,y,zfn(x,y)+.032),.022,iron,8)
def floor(x0,x1,y0,y1,z,name):
    n=math.ceil((x1-x0)/.19);w=(x1-x0)/n
    for j in range(n):
        timber(name,(x0+(j+.5)*w,(y0+y1)/2,z-.035),(w-.006,y1-y0,.07),rng.choice(['plank','grey','cut']))
store=section('01 | Supply store, 3 × 2 × 2 m clear shell')
floor(-3.75,-.65,-.04,2.13,0,'Store floorboards')
wall(-3.77,-3.7,-.03,2.09,2,False);wall(-.70,-.63,-.03,2.09,2,False)
wall(-3.7,-.70,2.05,2.12,2,True)
# The doorway opens within the front plane. Clear shell boundaries exclude removable furnishings.
hingex=-2.93;doorw=1.18;hingey=-.074
wall(-3.70,hingex-.045,-.024,.05,2,True)
wall(hingex+doorw+.05,-.70,-.024,.05,2,True)
timber('Door lintel',(-2.34,.013,1.964),(1.34,.075,.072),'frame')
for x in (hingex-.063,hingex+doorw+.066):timber('Door jamb',(x,-.035,.963),(.085,.12,1.926),'frame')
for side in (hingex-.063,hingex+doorw+.066):
    for zz in (.23,1.65):nail(side,-.103,zz,.014)
for j in range(13):
    timber('Store ceiling',(-3.7+(j+.5)*3/13,1.05,2.032),(3/13,2,.064),'grey')
def leftroof(x,y):return 2.25+.17*(x+3.87)
def rightroof(x,y):return 2.76-.22*(x-1.68)
for x in (-3.79,-.60):
    for y in (-.11,2.15):upr(x,y,leftroof(x,y)-.09,w=.12)
for y in (-.16,1.03,2.18):
    beam('Store roof rafter',(-3.82,y,leftroof(-3.82,y)-.07),(-.56,y,leftroof(-.56,y)-.07),.11,.12)
for x in (-3.7,-2.7,-1.7,-.67):
    timber('Store roof purlin',(x,1.02,leftroof(x,1)-.041),(.06,2.65,.068),'grey')
for i in range(22):
    x=-3.75+(i+.5)*3.13/22;h=leftroof(x,0)-2.08
    timber('Store upper infill',(x,.025,2+h/2),(3.13/22-.003,.06,h),'grey')
beam('Store front fascia',(-3.90,-.314,leftroof(-3.9,0)-.07),(-.57,-.314,leftroof(-.57,0)-.07),.093,.118,'grey')
sloping_roof('Store roof',-3.96,-.635,-.38,2.42,leftroof,True)
pivot=empty('Store door | left hinge')
pivot.parent=store;pivot.location=(hingex,hingey,0);group=pivot
for j in range(7):
    timber('Door vertical plank',(doorw*(j+.5)/7,0,.998),(doorw/7-.004,.048,1.86),rng.choice(['plank','grey']))
for z in (.27,1.61):
    box('Hand-forged strap hinge',(.32,-.032,z),(.64,.023,.074),iron,.008)
    rod('Hinge knuckle',(0,0,z-.056),(0,0,z+.056),.034,iron,16)
    for xx in (.08,.31,.58):nail(xx,-.05,z)
    timber('Door back rail',(.59,.036,z),(1.13,.039,.083),'frame')
beam('Door diagonal brace',(.11,.052,.31),(1.06,.052,1.56),.075,.039)
line('Latch pull',[(1.047,-.033,1.01),(1.047,-.101,1.01),(1.047,-.101,.89),(1.047,-.033,.89)],.014,iron)
pivot.rotation_euler.z=math.radians(-102)
group=store
def crate(cx,cy,cz,w,d,h):
    for j in range(4):
        for sy in (-1,1):
            timber('Packing case slats',(cx,cy+sy*d*.49,cz+h*(j+.5)/4),(w,.036,h/4-.007),'cut')
        for sx in (-1,1):
            timber('Packing case end',(cx+sx*w*.49,cy,cz+h*(j+.5)/4),(.035,d,h/4-.006),'grey')
    for j in range(5):
        timber('Case lid',(cx-w*.5+w*(j+.5)/5,cy,cz+h),(w/5-.004,d,.034),'plank')
    for sx in (-1,1):
        for sy in (-1,1):timber('Case cleat',(cx+sx*(w*.5-.06),cy+sy*(d*.5+.02),cz+h*.5),(.067,.036,h),'cut')
def sack(x,y,z,r,h):
    rings=[]
    for height,k,dx in ((0,.78,0),(.16,1,0),(.49,1.04,.02),(.79,.88,0),(.95,.25,.04),(1,.29,.047)):
        rings.append([(x+dx+r*k*math.cos(j*math.tau/20)*(1+.042*math.sin(j*4.7)),y+r*.80*k*math.sin(j*math.tau/20),z+h*height+.009*math.sin(j*2.2)) for j in range(20)])
    ob=loft('Tied hessian sack',rings,canvas,.008)
    for poly in ob.data.polygons:poly.use_smooth=True
    rod('Sack tie',(x+.04,y,z+h*.94),(x+.04,y,z+h*.97),r*.24,leather,16)
for z in (.15,.86):
    timber('Dunnage shelving',(-2.52,1.54,z),(2.14,.69,.073),'frame')
for x in (-3.48,-1.55):
    for y in (1.25,1.83):upr(x,y,.93,0,.073)
crate(-2.26,1.50,.897,.71,.49,.37);crate(-1.47,.65,.02,.55,.63,.47)
for xx,zz in [(-2.89,.192),(-2.24,.192),(-3.11,.898)]:sack(xx,1.47,zz,.28,.40)
section('02 | Dispatch shelter')
wall(-.56,1.74,1.59,1.67,2.88,True)
floor(-.57,1.75,-.15,1.68,.0,'Dispatch floorboard')
# A shallow gable sheds to the left and right of the dispatch entry.
roof_left,roof_right=-1.02,2.21
roof_front,roof_back=-1.09,2.85
front_post,rear_post=-.74,2.60
ridge_x=(roof_left+roof_right)/2
roof_angle=math.radians(12)
def centreroof(x,y):
    return 2.98+(ridge_x-roof_left-abs(x-ridge_x))*math.tan(roof_angle)
def canopy_member(name,a,b,offset,width,depth,shade='frame'):
    xa,ya=a;xb,yb=b
    return beam(name,(xa,ya,centreroof(xa,ya)-offset),
                (xb,yb,centreroof(xb,yb)-offset),width,depth,shade)
for x,inside in ((-.54,1),(1.73,-1)):
    canopy_member('Side bearing plate',(x,front_post-.08),(x,rear_post+.08),.34,.16,.18)
    for y,along in ((front_post,1),(rear_post,-1)):
        bearing=centreroof(x,y)-.31
        upr(x,y,bearing-.045,w=.184)
        # Both forks end outside the adjoining lean-to roof's front or rear edge.
        assert y+.09<-.42 or y-.09>2.42
        for dx,label,drop in ((.45*inside,'inboard',.46),(-.385*inside,'outboard',.40)):
            beam('Transverse post brace | '+label,(x,y,bearing-drop),
                 (x+dx,y,bearing+.03),.104,.13,'cut')
        reach_y=y+along*.49
        beam('Side frame post brace',(x,y,bearing-.46),
             (x,reach_y,centreroof(x,reach_y)-.34),.125,.111,'cut')
        joinery(x,y-.096,bearing-.40,.184)
def gable_infill(x_left,x_right,y0,base_z,depth):
    for xa,xb in ((x_left,ridge_x),(ridge_x,x_right)):
        count=math.ceil((xb-xa)/.145)
        for i in range(count):
            x0=xa+i*(xb-xa)/count;x1=xa+(i+1)*(xb-xa)/count
            slab('Tapered gable board',[(x0,y0,base_z),(x1,y0,base_z),
                 (x1,y0,centreroof(x1,y0)-.048),(x0,y0,centreroof(x0,y0)-.048)],
                 (0,depth,0),wood['grey',2],.002)
tie_height=centreroof(-.54,front_post)-.285
for y in (front_post,rear_post):
    beam('Level gable tie',(roof_left+.055,y,tie_height),(roof_right-.055,y,tie_height),.17,.17)
for y in (roof_front+.055,front_post,.38,1.49,rear_post,roof_back-.055):
    for eave in (roof_left,roof_right):
        canopy_member('Gable rafter',(eave,y),(ridge_x,y),.115,.10,.15)
for x in (roof_left+.08,-.29,ridge_x-.08,ridge_x+.08,1.48,roof_right-.08):
    canopy_member('Roof purlin',(x,roof_front+.015),(x,roof_back-.015),.041,.075,.069,'grey')
for y in (roof_front+.018,roof_back-.018):
    for eave in (roof_left,roof_right):
        canopy_member('Raking bargeboard',(eave,y),(ridge_x,y),.088,.075,.135,'grey')
for label,x0,x1 in (('Left',roof_left,ridge_x),('Right',ridge_x,roof_right)):
    sloping_roof('Dispatch gable '+label,x0,x1,roof_front,roof_back,centreroof,True)
cap_width=.14
for side in (-1,1):
    x=ridge_x+side*cap_width
    slab('Folded ridge cap',[(ridge_x,roof_front-.018,centreroof(ridge_x,0)+.043),
         (x,roof_front-.018,centreroof(x,0)+.025),(x,roof_back+.018,centreroof(x,0)+.025),
         (ridge_x,roof_back+.018,centreroof(ridge_x,0)+.043)],(0,0,.008),roof,.002)
gable_infill(roof_left+.052,roof_right-.052,front_post-.085,tie_height,.060)
# Painted wayfinding shield, secured to the front gable tie on two timber blocks.
sign_y=roof_front-.075
sign_z=3.14
sign_face=material('Placard | deep green mineral paint',(.044,.092,.072),.81)
sign_trim=material('Placard | dulled ochre rim',(.48,.30,.103),.63,.22)
sign_cream=material('Placard | bone paint',(.90,.79,.51),.77)
def badge(name,pts,y,depth,mat):
    return slab(name,[(ridge_x+x,y,sign_z+z) for x,z in pts],(0,depth,0),mat,.004)
outline=[(-.53,-.23),(-.44,-.31),(0,-.36),(.44,-.31),(.53,-.23),(.53,.245),(.41,.315),(-.41,.315),(-.53,.245)]
for dx in (-.34,.34):
    timber('Placard mounting block',(ridge_x+dx,(sign_y+front_post)/2,tie_height+.04),
           (.092,front_post-sign_y,.15),'frame')
badge('Dispatch placard | edge',outline,sign_y,.058,sign_trim)
badge('Dispatch placard | painted face',[(x*.966,z*.941) for x,z in outline],sign_y-.008,.010,sign_face)
for dx in (-.461,.461):
    for dz in (-.183,.18):nail(ridge_x+dx,sign_y-.018,sign_z+dz,.012)
# Make the two silhouettes from flat signwriter's motifs in the board plane.
def emblem(name,outline,angle,layer=0):
    c=math.cos(angle);s=math.sin(angle)
    points=[(x*c+z*s,-x*s+z*c) for x,z in outline]
    return badge(name,points,sign_y-.022-layer,.007,sign_cream)
pick_angle=math.radians(-47);spade_angle=math.radians(47)
emblem('Pick | haft',[(-.019,-.316),(.019,-.316),(.019,.225),(-.019,.225)],pick_angle)
emblem('Pick | curved double-ended head',[(-.175,.156),(-.131,.223),(-.047,.261),(.005,.267),(.095,.242),(.17,.186),(.195,.145),(.099,.201),(.03,.215),(-.044,.217),(-.106,.201)],pick_angle)
emblem('Shovel | handle',[(-.018,-.29),(.018,-.29),(.018,.175),(-.018,.175)],spade_angle,.009)
emblem('Shovel | broad pointed blade',[(-.088,.16),(.088,.16),(.083,.249),(.048,.294),(0,.326),(-.053,.296),(-.083,.259)],spade_angle,.009)
# Flared handle end makes the shovel readable as a separate crossed tool.
emblem('Shovel | grip',[(-.052,-.30),(.052,-.30),(.052,-.275),(-.052,-.275)],spade_angle,.009)
# Close the sides from the dispatch floor to the cover, using overlapping boards.
# The front section stays open for access. Flashing kicks out onto each wing roof.
side_start,side_end=-.24,1.68
for x,outward,wing in ((-.54,-1,leftroof),(1.73,1,rightroof)):
    for j in range(12):
        y0=side_start+j*(side_end-side_start)/12
        y1=side_start+(j+1)*(side_end-side_start)/12
        # Overlap on the exterior face with narrow cover battens over the board joints.
        top0,top1=centreroof(x,y0)-.025,centreroof(x,y1)-.025
        slab('Dispatch side sheathing',[(x,y0,0),(x,y1,0),(x,y1,top1),(x,y0,top0)],
             (.048*outward,0,0),wood['grey',2],.002)
        if j:
            timber('Side weather batten',(x+.059*outward,y0,top0/2),(.024,.032,top0),'plank',.002)
    wall_face=x+.074*outward
    outer=wall_face+.23*outward
    for y0,y1 in ((-.33,.99),(.94,2.24)):
        seam=wing(wall_face,y0)+.046
        tip=wing(outer,y0)+.028
        for (xa,za),(xb,zb) in zip(((wall_face,seam+.11),(wall_face,seam)),
                                    ((wall_face,seam),(outer,tip))):
            slab('Zinc apron flashing',[(xa,y0,za),(xb,y0,zb),(xb,y1,zb),(xa,y1,za)],(0,0,.006),roof,.001)
gable_infill(-.54,1.73,1.59,2.88,.08)
# Map and six movable seam tags at a human working height.
timber('Map and tag backboard',(.59,1.536,1.68),(2.08,.074,1.12),'grey')
mapmat=material('Pinned survey | hand drawn contour sheet',(.66,.50,.30))
node=mapmat.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(base/'field-survey.png'));node.image.pack()
mapmat.node_tree.links.new(node.outputs['Color'],mapmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
x0,x1=-.36,.998;z0,z1=1.23,2.13
corners=[(x0,1.482,z0),(x1,1.482,z0+.01),(x1-.015,1.482,z1),(x0+.01,1.482,z1-.012)]
ob=mesh('Survey sheet pinned at corners',corners,[(0,1,2,3)],mapmat)
uv=ob.data.uv_layers.new()
for i,st in enumerate(((0,0),(1,0),(1,1),(0,1))):uv.data[i].uv=st
for x,y,z in corners:nail(x+(.027 if x<.2 else -.027),y,z+(.029 if z<1.8 else -.029),.014)
for row in range(2):
    for col in range(3):
        x=1.15+.167*col;z=1.77-.28*row
        pts=[(x-.064,1.463,z-.11),(x+.064,1.463,z-.11),(x+.064,1.463,z+.056),(x+.034,1.463,z+.099),(x-.034,1.463,z+.099),(x-.064,1.463,z+.056)]
        slab('Moveable tally tag '+str(1+row*3+col),pts,(0,.016,0),brass,.006)
        nail(x,1.454,z+.066,.012)
        for j in range(col+1):box('Punched tally',(x-.025+j*.02,1.46,z-.028),(.007,.008,.056),ink,.001)
for x in (-.32,1.53):
    for y in (.97,1.48):upr(x,y,.88,w=.075)
for j in range(4):timber('Ledger writing bench',(.60,1.006+j*.142,.918),(2.02,.138,.07),'cut')
timber('Desk apron',(.60,.971,.82),(1.94,.071,.126),'frame')
# Open book with arched leaves and handwritten ruled shift entries.
box('Ledger cover',(.46,1.19,.966),(.51,.305,.023),leather,.007)
for sign in (-1,1):
    vv=[];ff=[]
    for j in range(9):
        t=j/8;xx=.46+sign*t*.236;zz=.987+.033*math.sin(math.pi*t)-.008*t
        vv.extend([(xx,1.053,zz),(xx,1.334,zz)])
        if j:ff.append((2*j-2,2*j,2*j+1,2*j-1))
    ob=mesh('Curled ledger leaves',vv,ff,page)
    for j in range(9):
        y=1.08+j*.026;end=rng.uniform(.64,.91)
        line('Ledger entry',[(.46+sign*.236*t,y,.990+.033*math.sin(math.pi*t)-.008*t) for t in (.11,.27,.47,end)],.0015,ink)
rod('Carpenters pencil',(1.01,1.07,.967),(1.19,1.10,.967),.008,brass,6)
toolroom=section('03 | Tool shed and bench')
floor(1.83,3.78,-.18,2.11,.0,'Tool room floorboards')
for j in range(20):
    x=1.85+(j+.5)*1.92/20;h=rightroof(x,0)-.09
    timber('Tool room rear board',(x,1.98,h*.5),(1.92/20-.004,.071,h),'grey')
wall(3.73,3.80,-.16,1.98,2.17,False)
for x in (1.86,3.78):
    for y in (-.21,2.07):upr(x,y,rightroof(x,y)-.10,w=.109)
for y in (-.21,.91,2.08):beam('Tool shed rafter',(1.79,y,rightroof(1.79,y)-.063),(3.86,y,rightroof(3.86,y)-.063),.103,.099)
for x in (1.85,2.77,3.77):timber('Tool roof fixing batten',(x,.93,rightroof(x,0)-.04),(.063,2.66,.073),'cut')
beam('Tool shed front fascia',(1.76,-.34,rightroof(1.76,0)-.074),(3.91,-.34,rightroof(3.91,0)-.074),.094,.119,'grey')
sloping_roof('Tool shed roof',1.825,3.97,-.42,2.31,rightroof,True)
# Freestanding rack towards the doorway, clear of the bench.
group=empty('Tool rack, implements and bench');group.parent=toolroom;group.location.y=-.35
for x in (2.04,3.55):upr(x,1.26,2.04,0,.087)
for j in range(7):timber('Tool rack backing',(2.80,1.262,1.08+j*.147),(1.60,.068,.143),rng.choice(['grey','plank']))
for x in (2.07,3.53):
    for y in (.72,1.24):upr(x,y,.81,w=.074)
for j in range(4):timber('Tool workbench top',(2.80,.734+.145*j,.849),(1.66,.142,.071),'cut')
def toolhandle(x,z0,z1):
    rod('Oiled ash handle',(x,1.14,z0),(x+.028,1.14,z1),.026,wood['cut',2],16,.008)
    line('Rack iron hook',[(x-.04,1.228,z1-.17),(x-.04,1.104,z1-.17),(x+.04,1.104,z1-.17),(x+.04,1.103,z1-.12)],.009,iron)
toolhandle(2.28,1.00,1.93)
# Forged pick head with points curving down from the haft.
pts=[(1.99,1.83),(2.03,1.89),(2.25,1.99),(2.37,1.99),(2.57,1.91),(2.61,1.85),(2.39,1.93),(2.27,1.93),(2.09,1.87)]
slab('Two-ended miners pick',[(x,1.103,z) for x,z in pts],(0,.063,0),iron,.011)
toolhandle(2.86,1.27,1.91)
line('Spade D grip',[(2.88,1.14,1.88),(2.794,1.14,1.998),(2.80,1.14,2.034),(2.966,1.14,2.034),(2.97,1.14,2),(2.88,1.14,1.88)],.017,iron)
outline=[(2.73,1.34),(2.98,1.34),(2.97,1.10),(2.92,1.04),(2.85,1.00),(2.77,1.045),(2.726,1.135)]
vs=[(x,1.106,z) for x,z in outline]+[(2.855,1.071,1.18)]
mesh('Dished shovel blade',vs,[(i,(i+1)%7,7) for i in range(7)],iron)
toolhandle(3.29,1.21,1.75)
box('Sledgehammer head',(3.30,1.14,1.77),(.26,.112,.10),iron,.015)
crate(3.20,.96,.02,.51,.46,.36)
# Tapered open pail with wire bail.
rings=[[(2.24+r*math.cos(i*math.tau/24),.96+r*math.sin(i*math.tau/24),z) for i in range(24)] for z,r in ((.04,.113),(.31,.154),(.32,.146),(.052,.105))]
loft('Galvanised water pail',rings,roof,.002)
line('Wire pail bail',[(2.24+.149*math.cos(i*math.pi/16),.96,.28+.153*math.sin(i*math.pi/16)) for i in range(17)],.007,iron)
# Both scenes share the preceding collection. Only the foundations and terrain differ.
def height(x,y,hill):
    n=noise.noise(Vector((x*1.3,y*1.3,.62)))
    if hill:return -.138-.217*(x+3.80)+.039*(y+1.9)+.022*n
    return -.077+.026*n+.008*math.sin(2*x+y)
def earthwork(hill):
    bottom=-2.32 if hill else -.38
    verts=[];faces=[];N=67
    for j in range(N+1):
        for i in range(N+1):
            x=-4+i*8/N;y=-4+j*8/N
            if 0<i<N:x+=rng.uniform(-.022,.022)
            if 0<j<N:y+=rng.uniform(-.022,.022)
            verts.append((x,y,height(x,y,hill)))
    for j in range(N):
        for i in range(N):
            k=j*(N+1)+i
            faces.extend([(k,k+1,k+N+2),(k,k+N+2,k+N+1)])
    mesh('Local ground | 8 m square',verts,faces,soil)
    edge=list(range(N+1))+[i*(N+1)+N for i in range(1,N+1)]+[N*(N+1)+i for i in range(N-1,-1,-1)]+[i*(N+1) for i in range(N-1,0,-1)]
    points=[verts[i] for i in edge];m=len(points)
    mesh('Cut earth edge',points+[(x,y,bottom) for x,y,z in points],[(i,m+i,m+(i+1)%m,(i+1)%m) for i in range(m)]+[tuple(range(2*m-1,m-1,-1))],subsoil)
    # Small aggregate with a lower density on the walk-in route.
    verts=[];faces=[]
    for i in range(8000):
        x=rng.uniform(-3.92,3.92);y=rng.uniform(-3.92,3.92)
        exposed=x>3.76 or x< -3.80 or y<-.33 or y>2.24
        if not exposed or hill and -3.83<x<3.83 and -2.83<y<2.23:continue
        edge=abs(x)>3.6 or y>2.55 or y< -3.27
        r=rng.uniform(.012,.074) if edge else rng.uniform(.007,.029)
        if edge and rng.random()<.052:r*=2.4
        if max(abs(x),abs(y))+r*1.25>4:continue
        z=height(x,y,hill)-r*.11;k=len(verts);a=rng.random()*math.tau
        for u in range(6):
            b=a+u*math.tau/6
            verts.append((x+r*math.cos(b),y+r*.81*math.sin(b),z+r*rng.uniform(0,.26)))
        verts.append((x+.14*r,y+.11*r,z+r*.71))
        faces.extend([(k+u,k+(u+1)%6,k+6) for u in range(6)])
    mesh('Screened gravel with occasional larger stones',verts,faces,stonesmall)
    verts=[];faces=[]
    for i in range(100):
        x=rng.uniform(-3.72,3.72);y=rng.choice([rng.uniform(-3.75,-3.05),rng.uniform(2.55,3.72)])
        if y<0 and abs(x)<2.4:continue
        for j in range(27):
            xx=x+rng.gauss(0,.047);yy=y+rng.gauss(0,.048);zz=height(xx,yy,hill);k=len(verts)
            verts.extend([(xx-.007,yy,zz),(xx+.007,yy+.003,zz),(xx+rng.uniform(-.08,.08),yy+rng.uniform(-.08,.08),zz+rng.uniform(.043,.17))])
            faces.append((k,k+1,k+2))
    mesh('Tussocks at the edge of the yard',verts,faces,leaf)
    return bottom
def block(name,x,y,z,w,d,h):
    rings=[]
    for level,offset in ((0,.96),(.16,1.0),(.85,1.0),(1,.94)):
        rr=[]
        for xx,yy in [(-.44,-.5),(.42,-.5),(.5,-.38),(.5,.42),(.40,.5),(-.42,.5),(-.5,.38),(-.5,-.38)]:
            rr.append((x+xx*w*offset+rng.uniform(-.008,.008),y+yy*d*offset+rng.uniform(-.008,.008),z+h*level))
        rings.append(rr)
    return loft(name,rings,stone,.010)
def support(x,y,hill):
    land=height(x,y,hill)
    if hill:
        n=2 if land<-.58 else 1
        plinth=min(.34,-land-.12)
        if plinth>.055:
            for j in range(n):block('Stepped dry stone pier',x,y,land-.036+j*plinth/n,.38-.035*j,.40-.035*j,plinth/n-.003)
        a=land+max(0,plinth)-.04
        if a<-.225:upr(x,y,-.205,a,.155)
        return a
    block('Shallow stone footing',x,y,land-.028,.255,.255,-land+.03)
def guard_segment(a,b,skip_first=False):
    a,b=Vector(a),Vector(b)
    length=(a-b).length;count=math.ceil(length/1.35)
    for j in range(1 if skip_first else 0,count+1):
        v=a.lerp(b,j/count);upr(v.x,v.y,.96,-.11,.095)
    for z in (.41,.91):
        v=Vector((0,0,z));beam('Timber guard rail',a+v,b+v,.077,.095,'grey')
placements={}
for scene,hill in ((flat,False),(slope,True)):
    coll=collection('Terrain and footings | '+scene.name,scene)
    placements[hill]=coll;group=None
    bottom=earthwork(hill)
    if hill:
        xposts=(-3.63,-2.06,-.54,1.73,3.67);yposts=(-2.68,-.21,1.98)
        for y in yposts:
            timber('Deck bearer',(0,y,-.154),(7.62,.155,.142),'frame')
            for x in xposts:support(x,y,True)
        for x in [-3.65+i*.455 for i in range(17)]:
            timber('Deck floor joist',(x,-.35,-.081),(.081,4.81,.091),'frame')
        # Walkway runs right across the front. The uphill end at x=-3.82 is the public entrance.
        for j in range(20):
            a=-2.80+j*2.68/20
            timber('Forecourt deck plank',(0,a+.067,-.033),(7.64,.130,.066),rng.choice(['plank','grey','cut']))
        for x0,x1 in zip(xposts,xposts[1:]):
            if height(x1,-2.68,True)<-.66:
                beam('Forecourt diagonal brace',(x0+.04,-2.68,-.23),(x1-.055,-2.68,height(x1,-2.68,True)+.37),.09,.105)
        guard_segment((3.76,-2.74,0),(3.76,-.38,0))
        guard_segment((3.76,-2.74,0),(1.76,-2.74,0),skip_first=True)
        # Seat the short uphill approach on gravel with a gentle transition to the deck.
        p=[(-3.997,-2.79,-.064),(-3.82,-2.79,0),(-3.82,-1.46,0),(-3.997,-1.46,-.064)]
        slab('Uphill landing sill',p,(0,0,-.093),stone,.006)
    else:
        for x in (-3.79,-.60,1.86,3.78):
            for y in (-.19,2.04):support(x,y,False)
    for x in (-.54,1.73):
        for y in (front_post,rear_post):
            if hill:
                support(x,y,True)
                top=-.066 if y==front_post else 0
                timber('Canopy pier cap',(x,y,(top-.205)/2),(.24,.24,top+.205),'frame')
            else:
                support(x,y,False)
    coll=collection('Photography | '+scene.name,scene);group=None
    neutral=material('Backdrop | '+scene.name,(.222,.205,.183))
    box('Studio floor',(0,0,bottom-.061),(200,200,.116),neutral)
    if hill:
        # Surround the placement with the continuation of the hillside for the review camera.
        # Its top shares the plot's perimeter. It belongs to the photographic set.
        apron=[];quads=[];steps=64
        for j in range(7):
            f=j/6
            for side in range(4):
                for k in range(steps):
                    t=k/steps
                    x,y=((-4+t*8,-4),(4,-4+t*8),(4-t*8,4),(-4,4-t*8))[side]
                    shape=1+.26*math.sin(3*x+2*y)+.13*math.cos(x-1.9*y)
                    xx=x*(1+.31*f*shape);yy=y*(1+.25*f*shape)
                    z=(1-f*f)*height(xx,yy,True)+f*f*(bottom+.018)
                    apron.append((xx,yy,z))
        ring=4*steps
        for j in range(6):
            for k in range(ring):
                idx=j*ring+k;nxt=j*ring+(k+1)%ring
                quads.append((idx,idx+ring,nxt+ring,nxt))
        mesh('Adjacent hillside | review terrain',apron,quads,soil)
    def area(name,loc,energy,size,col,focus=(0,0,1)):
        data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=col
        ob=bpy.data.objects.new(name,data);coll.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(focus)-ob.location).to_track_quat('-Z','Y').to_euler()
    area('Daylight from front left',(-5.2,-6.1,9),1350,5,(1,.84,.66))
    area('Open-sky fill',(4,-5,4.6),610,6,(.81,.88,1))
    area('Bounce into the stores',(-2.8,-3.8,2.35),115,2.8,(1,.92,.80),(-2.4,1.4,1.02))
    area('Rim light',(2.8,4.5,8.3),1100,5,(1,.94,.82))
    world=bpy.data.worlds.new('Studio sky | '+scene.name);world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.77,.8,1);world.node_tree.nodes['Background'].inputs[1].default_value=.36;scene.world=world
    def cam(name,target,offset,scale):
        d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale
        ob=bpy.data.objects.new(name,d);coll.objects.link(ob);ob.location=Vector(target)+Vector(offset);ob.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler();return ob
    scene.camera=cam('Mine Control | '+scene.name,(0,0.20,.73 if hill else .94),(1.65,-16,4.45),11.35 if hill else 10.95)
    if not hill:frame_cam=cam('Front gable and miners placard',(.59,-.6,2.60),(2.5,-13,2.6),4.15)
    if hill:landing_cam=cam('Uphill entrance detail',(-1.47,-.37,1.08),(-6.1,-12,7.7),6.6)
    scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
    scene.render.resolution_x=1640;scene.render.resolution_y=1220;scene.render.resolution_percentage=100
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.filepath='//renders/mine-control-g1-v4-'+('slope' if hill else 'flat')+'.png'
# Check the authored mesh, including door hardware, against the reserved landing for every degree.
bpy.context.window.scene=slope
door_parts=list(pivot.children)
landing_ymax=-1.46
front_edge=0
for step in range(103):
    pivot.rotation_euler.z=math.radians(-step)
    bpy.context.view_layer.update()
    for o in door_parts:
        for v in o.bound_box:
            point=o.matrix_world@Vector(v)
            front_edge=min(front_edge,point.y)
gap=front_edge-landing_ymax
assert gap>.15,(gap,front_edge)
bpy.context.view_layer.update()
for c in (building,placements[False],placements[True]):
    for o in c.objects:
        if o.type not in ('MESH','CURVE'):continue
        # Flat placement is not present in the slope dependency graph; its ground meshes use world-space vertices.
        pts=[o.matrix_world@Vector(v) for v in o.bound_box]
        assert max(max(abs(v.x),abs(v.y)) for v in pts)<=4.0005,(o.name,pts)
# Use inner wall faces, back/front and floor/ceiling rather than props as measuring datums.
def bounds(name,pred):
    return [(o,[o.matrix_world@Vector(v) for v in o.bound_box]) for o in store.children if o.name.startswith(name) and o.type=='MESH' and pred(o)]
weather=bounds('Sawn weatherboard',lambda o:True)
west=max(v.x for o,pts in weather if o.location.x < -3.70 for v in pts)
east=min(v.x for o,pts in weather if o.location.x > -.70 for v in pts)
front=max(v.y for o,pts in weather if -.02<o.location.y<.05 for v in pts)
back=min(v.y for o,pts in weather if o.location.y>2.05 for v in pts)
floor_z=max(v.z for _,pts in bounds('Store floorboards',lambda o:True) for v in pts)
ceiling_z=min(v.z for _,pts in bounds('Store ceiling',lambda o:True) for v in pts)
dims=[round(n,4) for n in (east-west,back-front,ceiling_z-floor_z)]
assert dims==[3.,2.,2.],dims
report={'footprint_metres':[8,8],'clear_store_shell_metres':dims,'landing_clear_width_m':1.33,'full_door_swing_degrees':[0,102],'minimum_fore_aft_gap_between_door_hardware_and_landing_m':round(gap,3),'superstructure_shared':building in flat.collection.children[:] and building in slope.collection.children[:]}
assert report['superstructure_shared']
rise=centreroof(ridge_x,0)-centreroof(roof_left,0)
assert abs(rise-(centreroof(ridge_x,0)-centreroof(roof_right,0)))<1e-6
report['roof_pitch_degrees']=round(math.degrees(math.atan(rise/(ridge_x-roof_left))),1)
report['roof_height_m']={'eaves':2.98,'ridge_under_cap':round(centreroof(ridge_x,0),3)}
report['desk_front_setback_from_eave_m']=round(.971-.071/2-roof_front,3)
assert len([o for o in building.objects if o.name.startswith('Transverse post brace')])==8
assert len([o for o in building.objects if o.name.startswith('Side frame post brace')])==4
(base/'clearances-v4.json').write_text(json.dumps(report,indent=2)+'\n')
bpy.context.window.scene=flat
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'mine-control-g1-v4.blend'),compress=True)
for scene in (flat,slope):
    bpy.ops.render.render(write_still=True,scene=scene.name)
slope.camera=landing_cam;slope.render.filepath=str(base/'renders/mine-control-g1-v4-landing.png')
bpy.ops.render.render(write_still=True,scene=slope.name)
flat.camera=frame_cam
flat.render.filepath=str(base/'renders/mine-control-g1-v4-framing.png')
bpy.ops.render.render(write_still=True,scene=flat.name)
print(report)
