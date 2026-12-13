"""Build the recessed, two-face TL2 pit workshop and its terrain review views."""
from pathlib import Path
import ast
import json
import math
import random

import bpy
from mathutils import Vector, noise

base=Path(__file__).resolve().parent
repo=base.parents[2]
rng=random.Random(641)
bpy.ops.wm.read_factory_settings(use_empty=True)
flat=bpy.context.scene
flat.name='01 Flat ground'
hill=bpy.data.scenes.new('02 Hillside')
detail=bpy.data.scenes.new('03 House and masonry')
for scene in (flat,hill,detail):
    scene.unit_settings.system='METRIC'

def reuse(path,names):
    defs=[d for d in ast.parse(path.read_text()).body if isinstance(d,ast.FunctionDef) and d.name in names.split()]
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())

g2=base.parent/'mine-control-g2/build.py'
reuse(repo/'.asset-image/pickups/build_pickup.py','empty setup finish box mesh rod line loft slab')
reuse(base.parent/'mine-control-g1/build.py','collection material textured')
reuse(g2,'surface section')
building=collection('Pit Development G1 | two-face workshop',flat,hill,detail)
building.asset_mark()
building.asset_data.description='6 × 8 m TL2 pit development workshop with north and east working faces'
coll=building
group=root=empty('Pit Development G1')
steel=surface('Blackened riveted iron',[(.027,.026,.023),(.060,.067,.066),(.155,.105,.070)],5,.65,.59)
zinc=material('Dull galvanised trim',(.35,.34,.30),.46,.70)
sheets=[surface('Lapped corrugated iron '+str(i),[(.077,.050,.034),(.163*k,.163*k,.140*k),(.265*k,.267*k,.241*k)],2.0,.61,.62,(1.7,.55,1.1)) for i,k in enumerate((.88,1.04,1.13,.94))]
mortar=surface('Recessed lime mortar',[(.16,.151,.128),(.29,.265,.215)],17)
brick=[surface('Fired common brick '+str(i),[(.115*k,.040*k,.021*k),(.30*k,.092*k,.041*k),(.44*k,.172*k,.079*k)],14) for i,k in enumerate((.77,.87,.99,1.08,1.22))]
concrete=surface('Worn concrete',[(.16,.16,.142),(.285,.28,.239),(.39,.38,.33)],8)
blocks=[surface('Cinder aggregate block '+str(i),[(.118*k,.128*k,.121*k),(.246*k,.254*k,.232*k),(.37*k,.37*k,.32*k)],22,0,.90) for i,k in enumerate((.88,.96,1.08,1.14))]
timber=surface('Oiled workbench timber',[(.080,.048,.027),(.215,.135,.068),(.32,.224,.117)],3,0,.72,(2,8,1))
rope=surface('Hemp winding',[(.19,.12,.058),(.43,.31,.15)],12)
black=material('Oxidised iron',(.034,.033,.030),.64,.37)
glass=material('Workshop glazing',(.43,.49,.45),.18,.21)
nt=glass.node_tree
mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.055
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
reuse(g2,'girder masonry window camera light')
def rect(name,xa,xb,ya,yb,za,zb,mat,bevel=.008):
    return box(name,((xa+xb)/2,(ya+yb)/2,(za+zb)/2),(xb-xa,yb-ya,zb-za),mat,bevel)
def folded(name,point,u0,u1,top,bottom,mat):
    # The same rolled profile is used for the pitched canopy, siding and door leaves.
    pp=[];ff=[];count=max(8,math.ceil((u1-u0)/.010))
    for j in range(count+1):
        u=u0+(u1-u0)*j/count
        h=.016*math.cos(u*math.tau/.083)
        pp.extend([point(u,bottom(u),h),point(u,top(u),h)])
        if j:ff.append((2*j-2,2*j,2*j+1,2*j-1))
    ob=mesh(name,pp,ff,mat)
    ob.modifiers.new('Sheet gauge','SOLIDIFY').thickness=.004
    for f in ob.data.polygons:f.use_smooth=True
def siding(axis,v,a,b,z0,z1,name='Wall sheet'):
    # The block piers stand proud of the upper envelope at all four corners.
    v+=.122 if v in (west,front) else -.122
    count=math.ceil((b-a)/.77)
    for j in range(count):
        lo=a+(b-a)*j/count;hi=a+(b-a)*(j+1)/count
        point=(lambda u,z,h:(u,v+h,z)) if axis=='X' else (lambda u,z,h:(v+h,u,z))
        folded(name,point,lo,hi,lambda u:z1,lambda u:z0,sheets[j%4])
        for z in (z0+.09,z1-.10):
            u=lo+(hi-lo)*.45
            pos=Vector(point(u,z,0))
            normal=Vector((0,-1 if v<0 else 1,0)) if axis=='X' else Vector((-1 if v<0 else 1,0,0))
            rod('Washer head fixing',pos,pos+normal*.026,.017,zinc,8)
section('01 | Slab, ring of fired brick and block piers')
west,east,front,back=-2.23,1.02,-1.93,1.09
ridge=(west+east)/2
eave=2.32
pitch=.53
floor_z=.012
brick_top=(floor_z+eave)/2
cladding_base=brick_top+.033
rect('Workshop slab',west-.10,east+.10,front-.10,back+.10,-.16,.012,concrete,.012)
# Wall bricks wrap the outer faces of the inset piers. At each passage the
# foundation continues under a flush sill; the floor stays clear above grade.
south_gap=(-.65,.59);north_gap=(-.77,.49);east_gap=(-.75,.51)
wall_runs=[('South','X',front,west-.10,east+.10,south_gap),
           ('North','X',back,west-.10,east+.10,north_gap),
           ('West','Y',west,front+.10,back-.10,None),
           ('East','Y',east,front+.10,back-.10,east_gap)]
for side,axis,v,a,b,gap in wall_runs:
    spans=[(a,b)] if gap is None else [(a,gap[0]),(gap[1],b)]
    for start,end in spans:
        masonry(side+' wall | running bond',axis,v,start,end,.012,brick_top,.19,brick,.230,.079)
        if axis=='X':rect('Wall coping',start,end,v-.105,v+.105,brick_top,brick_top+.033,concrete)
        else:rect('Wall coping',v-.105,v+.105,start,end,brick_top,brick_top+.033,concrete)
    if gap:
        if axis=='X':rect(side+' flush threshold',*gap,v-.16,v+.14,-.15,.014,concrete)
        else:rect(side+' flush threshold',v-.14,v+.15,*gap,-.15,.014,concrete)
piers=[(x,y) for x in (west+.25,east-.19) for y in (front+.25,back-.25)]
for x,y in piers:
    box('Spread footing',(x,y,.054),(.475,.475,.114),concrete,.012)
    h=(eave-.12-.11)/11
    box('Bedded blockwork core',(x,y,(eave-.12+.11)/2),(.389,.389,eave-.12-.11),mortar,.004)
    for row in range(11):
        for s in (-1,1):
            dx,dy=(0,s*.101) if row%2 else (s*.101,0)
            dims=(.396,.193) if row%2 else (.193,.396)
            box('Breeze block | staggered bond',(x+dx,y+dy,.11+(row+.5)*h),(*dims,h-.009),rng.choice(blocks),.005)
    box('Concrete capstone',(x,y,eave-.083),(.433,.433,.074),concrete,.009)
    box('Bolted truss seat',(x,y,eave-.023),(.397,.386,.046),steel,.006)
for x in (west+.25,east-.19):
    girder('Longitudinal eaves beam',(x,front-.09,eave+.066),(x,back+.09,eave+.066),.126,.132,steel)
section('02 | Corrugated envelope and roof trusses')
siding('Y',west,front+.10,back-.10,cladding_base,eave)
# Service exits face the deposit via two openings in the brick ring.
for axis,v,a,b,gap in [('X',back,west,east,north_gap),('Y',east,front+.10,back-.10,east_gap)]:
    for lo,hi in [(a,gap[0]),(gap[1],b)]:
        if hi-lo>.25:siding(axis,v,lo,hi,cladding_base,eave)
window_left,window_right=-1.765,-.82
window_sill=cladding_base+.085
window_head=2.015
for a,b in [(west,window_left),(window_right,south_gap[0]),(south_gap[1],east)]:
    siding('X',front,a,b,cladding_base,eave)
siding('X',front,window_left,window_right,window_head,eave)
window('X',front+.09,window_left,window_right,window_sill,window_head,3,3)
def roof_z(x):
    return eave+.13+pitch*((east-west)/2-abs(x-ridge))
roof_y0,roof_y1=front-.19,back+.19
for y in (front+.25,back-.25,front-.07,back+.07):
    endz=roof_z(west)-.072
    girder('Truss tie',(west,y,endz),(east,y,endz),.073,.105,steel)
    for x in (west,east):
        girder('Angle iron rafter',(x,y,endz),(ridge,y,roof_z(ridge)-.078),.075,.11,steel)
        mid=(x+ridge)/2
        girder('Truss diagonal',(ridge,y,endz),(mid,y,roof_z(mid)-.08),.056,.065,steel)
    girder('King post',(ridge,y,endz),(ridge,y,roof_z(ridge)-.08),.056,.065,steel)
for x in (west+.45,west+1.12,ridge,east-.46,east-1.10):
    girder('Roof purlin',(x,roof_y0,roof_z(x)-.037),(x,roof_y1,roof_z(x)-.037),.059,.075,steel)
for v in (front,back):
    for j in range(5):
        a=west+j*(east-west)/5;b=west+(j+1)*(east-west)/5
        folded('Pressed gable infill',lambda u,z,h:(u,v+h,z),a,b,lambda u:roof_z(u)-.07,lambda u:eave+.04,sheets[j%4])
    for x in (west,east):
        mid=(x+ridge)/2
        for px,pz in ((x,roof_z(x)-.07),(mid,roof_z(mid)-.08),(ridge,roof_z(ridge)-.08)):
            dy=-.13 if v==front else .13
            rod('Gusset rivet',(px,v+dy,pz),(px,v+dy*1.12,pz),.033,zinc,10)
for edge in (west-.13,east+.13):
    count=5
    for j in range(count):
        a=roof_y0+j*(roof_y1-roof_y0)/count;b=roof_y0+(j+1)*(roof_y1-roof_y0)/count
        folded('Corrugated roof pan',lambda u,x,h:(x,u,roof_z(x)+h),a,b,lambda u:max(edge,ridge),lambda u:min(edge,ridge),sheets[(j+int(edge>0))%4])
        for t in (.13,.52,.86):
            x=ridge+(edge-ridge)*t
            for y in (a+.085,b-.085):
                rod('Sealed roofing screw',(x,y,roof_z(x)+.007),(x,y,roof_z(x)+.029),.021,zinc,8)
    for y in (roof_y0,roof_y1):
        girder('Folded verge',(edge,y,roof_z(edge)+.008),(ridge,y,roof_z(ridge)+.008),.075,.062,zinc)
slab('Weathered ridge flashing',[(ridge-.12,roof_y0,roof_z(ridge)-.04),(ridge,roof_y0,roof_z(ridge)+.049),(ridge+.12,roof_y0,roof_z(ridge)-.04)],(0,roof_y1-roof_y0,0),zinc)
# Galvanising survives in patches between lengthwise iron-oxide streaks.
roof_skin=textured('Streaked galvanised pans',[(.17,(.082,.044,.030)),(.35,(.189,.088,.044)),(.415,(.243,.156,.101)),(.46,(.182,.185,.169)),(.57,(.295,.303,.282)),(.79,(.38,.369,.329))],(.7,10,1.2),3.5,.68,.42,dist=.012)
for ob in building.objects:
    if ob.name.startswith('Corrugated roof pan'):
        ob.data.materials[0]=roof_skin
strap=surface('Weathered iron strapping',[(.065,.044,.032),(.135,.122,.098),(.25,.22,.17)],5,.54)
bolt=material('Domed rivet heads',(.24,.21,.16),.55,.55)
def face_rivet(x,y,z,r=.019):
    rod('Domed rivet',(x,y+.006,z),(x,y-.013,z),r,bolt,12,.004)
for edge in (west-.13,east+.13):
    joint=ridge+.53*(edge-ridge)
    for i in range(5):
        ya=roof_y0+i*(roof_y1-roof_y0)/5;yb=roof_y0+(i+1)*(roof_y1-roof_y0)/5
        folded('Stepped roof sheet lap',lambda u,x,h:(x,u,roof_z(x)+h+.012),ya,yb,
               lambda u:max(joint,joint+.055*(1 if edge>ridge else -1)),lambda u:min(joint,joint+.055*(1 if edge>ridge else -1)),roof_skin)
        for j in range(4):
            y=ya+(j+.5)*(yb-ya)/4
            rod('Lapped seam fixing',(joint,y,roof_z(joint)+.008),(joint,y,roof_z(joint)+.035),.016,zinc,8)
# Front connection plates and fasteners follow the truss members.
v=front-.114
endz=roof_z(west)-.072
for x in (west,east):
    mid=(x+ridge)/2
    for (xa,za),(xb,zb) in [((x,endz),(ridge,roof_z(ridge)-.078)),((ridge,endz),(mid,roof_z(mid)-.08))]:
        for i in range(1,8):
            t=i/8
            face_rivet(xa+(xb-xa)*t,v,za+(zb-za)*t,.018)
for x,z in [(west+.07,endz),(east-.07,endz),(ridge,endz),(ridge,roof_z(ridge)-.078)]:
    box('Truss gusset plate',(x,v+.004,z),(.125,.024,.090),strap,.007)
    for dx in (-.038,.038):face_rivet(x+dx,v-.010,z,.015)
for i in range(17):face_rivet(west+.10+i*(east-west-.20)/16,v,endz)
# One full-width leaf slides in front of the facade. Fixed stops, guides and track
# stay on the house. All moving hardware shares the animated carriage parent.
left,right=south_gap
width=right-left
door_y=front-.137
door_head=2.085
travel=width+.045
closed_center=(left+right)/2
for u,sgn in ((left,-1),(right,1)):
    box('Rebated cart jamb',(u+sgn*.032,front+.018,door_head/2),(.064,.10,door_head),strap,.004)
box('Cart opening head',(closed_center,front+.02,(eave+door_head)/2),(width,.13,eave-door_head),sheets[2])
track_start=left-travel-.05;track_end=right+.055;track_z=2.18
for u in (track_start+.065,-1.35,-.57,.49):
    box('Track standoff foot',(u,front+.040,track_z-.07),(.10,.21,.18),steel,.004)
    box('Track arm',(u,front-.071,track_z-.072),(.075,.23,.05),strap,.004)
    face_rivet(u,front-.067,track_z-.109)
box('Exposed runner rail',((track_start+track_end)/2,door_y,track_z-.018),(track_end-track_start,.032,.036),steel,.004)
for u in (track_start,track_end):
    box('Travel end stop',(u,door_y,track_z+.012),(.032,.070,.098),strap,.004)
for u in (left-.012,):
    box('Fixed bottom guide bracket',(u,door_y-.016,.031),(.072,.160,.026),steel,.003)
    for dy in (-.070,.038):box('Guide cheeks',(u,door_y+dy,.063),(.072,.014,.068),strap,.002)
parent_section=group
carriage=group=empty('Sliding cart door | frame 1 open, 31 closed')
carriage.parent=parent_section
# All local X dimensions are measured from the centre of the leaf.
v=door_y
dl,dr=-width/2,width/2
folded('Full width rolled steel leaf',lambda u,z,h:(u,v+h,z),dl+.026,dr-.026,lambda u:door_head+.006,lambda u:.057,sheets[2])
for u in (dl+.026,dr-.026):
    box('Full height door stile',(u,v-.018,(door_head+.046)/2),(.052,.047,door_head-.046),strap,.005)
for z in (.078,1.045,door_head-.021):
    box('Panel cross strap',(0,v-.027,z),(width-.042,.039,.059),strap,.004)
for u1,z1,u2,z2 in ((dl+.042,.088,dr-.042,1.04),(dr-.042,1.04,dl+.042,door_head-.044)):
    girder('Diagonal flat strap',(u1,v-.046,z1),(u2,v-.046,z2),.057,.019,strap)
    for i in range(1,7):
        t=i/7;face_rivet(u1+(u2-u1)*t,v-.059,z1+(z2-z1)*t,.013)
for side in (dl+.028,dr-.028):
    for i in range(8):face_rivet(side,v-.044,.105+i*.272,.014)
for j in range(6):face_rivet(dl+.095+j*(width-.19)/5,v-.051,1.045,.014)
for u in (dl+.17,dr-.17):
    box('Roller hanger strap',(u,v-.058,2.134),(.070,.024,.262),steel,.006)
    for z in (2.035,2.085):face_rivet(u,v-.074,z)
    rod('Cast roller',(u,v-.037,track_z+.065),(u,v+.026,track_z+.065),.065,black,30)
    rod('Outer roller flange',(u,v-.040,track_z+.065),(u,v-.033,track_z+.065),.075,steel,30)
    rod('Roller axle',(u,v-.082,track_z+.065),(u,v+.029,track_z+.065),.025,zinc,12)
u=dr-.135
line('Bent iron door pull',[(u,v-.054,.82),(u,v-.101,.85),(u,v-.101,1.00),(u,v-.054,1.03)],.015,steel)
group=parent_section
for frame,x in ((1,closed_center-travel),(31,closed_center)):
    carriage.location.x=x
    carriage.keyframe_insert(data_path='location',index=0,frame=frame)
for sc in (flat,hill,detail):
    sc.frame_end=31
    sc.timeline_markers.new('Fully open',frame=1);sc.timeline_markers.new('Closed',frame=31)
    sc.frame_set(1)
section('03 | Hand winch and workshop fittings')
cx,cy=-1.77,-2.314
box('Winch anchor pad',(cx,cy,-.0255),(.84,.368,.269),concrete)
for x in (cx-.275,cx+.275):
    for d in (-.145,.145):
        girder('Drum pedestal stay',(x,cy+d,.11),(x,cy,.47),.055,.054,steel)
        rod('Foundation bolt',(x,cy+d,.11),(x,cy+d,.146),.034,zinc,6)
rod('Winch spindle',(cx-.32,cy,.46),(cx+.37,cy,.46),.049,black)
rod('Cast winch drum',(cx-.225,cy,.46),(cx+.225,cy,.46),.13,steel,44)
for x in (cx-.234,cx+.221):
    rod('Drum flange',(x,cy,.46),(x+.018,cy,.46),.173,steel,44)
spiral=[]
for k in range(15*20+1):
    t=k/(15*20)
    spiral.append((cx-.21+.42*t,cy+.139*math.sin(t*math.tau*15),.46+.139*math.cos(t*math.tau*15)))
line('Hemp wound onto barrel',spiral,.014,rope)
rod('Winch crank',(cx+.355,cy,.46),(cx+.355,cy-.113,.29),.026,steel)
rod('Hand grip',(cx+.354,cy-.113,.29),(cx+.451,cy-.113,.29),.031,timber)
for x in (-1.96,-1.60):
    for y in (-1.29,-.17):box('Bench leg',(x,y,.395),(.075,.078,.77),timber)
for j in range(3):box('Bench top board',(-1.98+j*.16,-.73,.82),(.155,1.3,.08),timber,.007)
box('Tool rail',(-2.01,-.64,1.38),(.10,1.29,.087),timber)
for j,y in enumerate((-1.09,-.78,-.45)):
    rod('Hickory tool handle',(-1.92,y,.97),(-1.92,y,1.79),.022,timber)
    box('Tool hook',(-1.96,y,1.42),(.13,.062,.044),steel)
    if j==0:
        slab('Spade blade',[(-1.92,y-.103,1.74),(-1.92,y+.103,1.74),(-1.92,y+.093,1.91),(-1.92,y,1.98),(-1.92,y-.093,1.91)],(.027,0,0),steel)
    else:
        line('Forged pick head',[(-1.92,y-.17,1.72),(-1.92,y-.07,1.79),(-1.92,y,1.81),(-1.92,y+.15,1.75)],.027,steel)
for j in range(5):box('Chest plank',(-1.41+j*.095,.60,.29),(.092,.65,.50),timber,.004)
box('Chest lid',(-1.22,.60,.563),(.51,.69,.059),timber)
for y in (.39,.81):box('Chest strap',(-1.22,y,.601),(.51,.037,.017),black)
ore=surface('Ironstone nodules',[(.10,.048,.025),(.27,.10,.042),(.43,.19,.085)],7)
xc,yc=-1.08,-.65
for x in (xc-.24,xc+.24):
    for y in (yc-.24,yc+.24):
        for xx in (x-.020,x+.020):
            line('Cast wheel rim',[(xx,y+.110*math.cos(j*math.tau/36),.134+.110*math.sin(j*math.tau/36)) for j in range(36)],.014,steel,True)
        for j in range(6):
            a=j*math.tau/6
            rod('Cast wheel spoke',(x,y,.134),(x,y+.103*math.cos(a),.134+.103*math.sin(a)),.012,steel)
        rod('Axle cap',(x-.036,y,.134),(x+.036,y,.134),.045,zinc)
def ring(dx,dy,z):
    return [(xc+a*dx,yc+b*dy,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
low=ring(.22,.27,.224);top=ring(.295,.386,.69)
slab('Bin floor',low,(0,0,.025),steel)
for i in range(4):
    j=(i+1)%4
    slab('Flared ore cart side',[low[i],low[j],top[j],top[i]],(0,0,.012),sheets[0])
line('Rolled cart lip',top,.019,steel,True)
def rock(name,x,y,z,rx,ry,rz,mat):
    n=7;vertices=[(x,y,z+rz)]
    for k in range(n):
        a=math.tau*k/n;r=rng.uniform(.80,1.1)
        vertices.append((x+r*rx*math.cos(a),y+r*ry*math.sin(a),z+rz*rng.uniform(-.3,.2)))
    vertices.append((x,y,z-rz))
    fs=[f for i in range(n) for f in [(0,i+1,(i+1)%n+1),(n+1,(i+1)%n+1,i+1)]]
    return mesh(name,vertices,fs,mat)
for j in range(25):
    rock('Broken ore in cart',xc+rng.uniform(-.20,.20),yc+rng.uniform(-.28,.28),.61,.08,.089,.09,ore)
# A hooded service light above the bench illuminates the interior.
amber=material('Amber workshop lamp',(.74,.38,.11),.38)
lampbs=amber.node_tree.nodes['Principled BSDF']
lampbs.inputs['Emission Color'].default_value=(1,.45,.14,1)
lampbs.inputs['Emission Strength'].default_value=2.8
rod('Lamp bracket',(-2.02,-.72,1.88),(-1.79,-.72,1.88),.022,steel)
rod('Lamp cap',(-1.79,-.72,1.79),(-1.79,-.72,1.89),.080,steel)
rod('Amber lens',(-1.79,-.72,1.69),(-1.79,-.72,1.79),.061,amber,20)
for i in range(4):
    a=i*math.pi/2
    rod('Wire lens guard',(-1.79+.065*math.cos(a),-.72+.065*math.sin(a),1.68),(-1.79+.065*math.cos(a),-.72+.065*math.sin(a),1.81),.007,steel)
# Cast lugs and strapwork at the hand-operated winch and supply chest.
for x in (cx-.275,cx+.275):
    box('Pedestal sole plate',(x,cy,.121),(.101,.334,.025),strap,.003)
    rod('Journal hub',(x-.042,cy,.46),(x+.042,cy,.46),.076,steel,24)
for y in (.39,.81):
    box('Chest iron return',(-.964,y,.422),(.019,.039,.348),black,.004)
box('Hasp leaf',(-.958,.60,.52),(.025,.071,.128),strap,.003)
rod('Hasp pin',(-.944,.554,.512),(-.944,.646,.512),.014,zinc)
section('04 | Cart receiving hopper and raw-ore transfer')
# Material leaves on the centreline of the southernmost east edge tile.
import sys
sys.path.insert(0,str(repo/'tools'))
import asset_contract
footprint=[3,4]
port={'id':'raw_ore_out','kind':'out','direction':'east','offset':[2,3],
      'transport_class':'bulk','height':.8}
gx,gz,gy=asset_contract.position(port,footprint)
out_x,out_y,out_z=gx,-gy,gz
assert (out_x,out_y,out_z)==(3,-3,.8)
root['footprint_tiles']=footprint
root['plot_m']=[6,8]
socket=empty('Port_raw_ore_out')
socket.parent=root;socket.location=(out_x,out_y,out_z)
for k in ('kind','direction','transport_class'):socket[k]=port[k]
socket['material_stream']='run-of-mine ore and host rock'
socket.empty_display_type='ARROWS';socket.empty_display_size=.16
# A level apron joins the threshold to the southern site boundary.
rect('Haul apron | flush cart lane',-.86,.76,-4,front-.10,-.16,.012,concrete,.004)
rect('Transfer plinth',.76,3,-3.89,-2.26,-.16,.012,concrete,.004)
for y in (-3.83,-2.37):
    rect('Transfer skid runner',.81,2.88,y-.047,y+.047,.011,.115,steel)
# Continuous surface around two equal end rollers. Top material run rises to east.
ax,az=1.10,.252
bx,bz=2.49,1.16
radius=.13
run=math.hypot(bx-ax,bz-az);dx=(bx-ax)/run;dz=(bz-az)/run
nx,nz=-dz,dx
def run_point(t,offset=0):
    return ax+t*dx+offset*nx,az+t*dz+offset*nz
for x in (.98,2.43):
    for y in (-3.40,-2.60):
        post_z=az+(x-ax)*dz/dx
        rect('Bearing spreader',x-.116,x+.116,y-.075,y+.075,.011,.115,steel)
        rect('Trestle leg',x-.039,x+.039,y-.037,y+.037,.115,post_z,steel)
    box('Trestle crossbeam',(x,-3,post_z-.04),(.094,.91,.085),steel)
for y in (-3.40,-2.60):
    girder('Incline stringer',(ax-.12,y,az-.064),(bx+.088,y,bz-.064),.078,.102,steel)
    girder('Trestle diagonal',(.98,y,.145),(2.43,y,.79),.047,.049,strap)
for x in (.98,2.43):
    box('Skid cross tie',(x,-3.10,.095),(.082,1.54,.056),steel)
for y in (-3.30,-2.70):
    girder('Discharge bracket',(2.43,y,.40),(2.89,y,.818),.055,.058,steel)
def plate_strip(name,coords,width,mat,cy=out_y):
    ob=mesh(name,[(x,cy+s*width/2,z) for x,z in coords for s in (-1,1)],
            [(2*i,2*i+1,2*((i+1)%len(coords))+1,2*((i+1)%len(coords))) for i in range(len(coords))],mat)
    ob.modifiers.new('Carcass thickness','SOLIDIFY').thickness=.011
track=[run_point(0,radius),run_point(run,radius)]
for i in range(1,19):
    t=math.pi*i/18
    track.append((bx+radius*(nx*math.cos(t)+dx*math.sin(t)),bz+radius*(nz*math.cos(t)+dz*math.sin(t))))
track.append(run_point(0,-radius))
for i in range(1,18):
    t=math.pi*i/18
    track.append((ax-radius*(nx*math.cos(t)+dx*math.sin(t)),az-radius*(nz*math.cos(t)+dz*math.sin(t))))
plate_strip('Reinforced apron backing',track,.625,black)
for i in range(20):
    for side in (-1,1):
        x,z=run_point((i+.3)*run/20,side*(radius+.009))
        box('Riveted transverse feed slat',(x,out_y,z),(.054,.625,.021),strap,.004,(0,-math.atan2(dz,dx),0))
    if i%3==0:
        x,z=run_point((i+.3)*run/20,radius+.054)
        box('Ore lifting flight',(x,out_y,z),(.021,.592,.091),steel,.004,(0,-math.atan2(dz,dx),0))
for x,z in ((ax,az),(bx,bz)):
    rod('Feed drum',(x,-3.323,z),(x,-2.677,z),radius-.012,black,36)
    rod('Shaft',(x,-3.47,z),(x,-2.53,z),.043,steel,18)
    for y in (-3.40,-2.60):
        box('Pillow block',(x,y,z),(.135,.084,.149),steel)
for sign in (-1,1):
    y=out_y+sign*.338
    p0=run_point(.21,radius-.068);p1=run_point(run-.05,radius-.068)
    slab('Raised ore sideboard',[(p0[0],y,p0[1]),(p1[0],y,p1[1]),(p1[0],y,p1[1]+.214),(p0[0],y,p0[1]+.214)],(0,.023*sign,0),sheets[0])
# Broad, shovel-height hopper above the tail. Its open underside feeds the slats.
def hopper_ring(xa,xb,half,z):
    return [(xa,out_y-half,z),(xb,out_y-half,z),(xb,out_y+half,z),(xa,out_y+half,z)]
top=hopper_ring(.79,1.54,.49,.775);throat=hopper_ring(1.06,1.33,.25,.528)
for i in range(4):
    j=(i+1)%4
    # Leave daylight over the ascending load path on the downstream side.
    if i!=1:slab('Flared hopper plate',[top[i],top[j],throat[j],throat[i]],(0,0,-.015),sheets[0])
    else:slab('Downstream hopper brow',[top[i],top[j],(1.52,top[j][1],.745),(1.52,top[i][1],.745)],(-.014,0,0),steel)
line('Rolled hopper rim',top,.021,strap,True)
for y in (-3.454,-2.546):
    girder('Hopper bracket',(.94,y,.114),(.86,y,.72),.04,.04,steel)
# Manual crank turns the head shaft through a small enclosed reduction gear.
rod('Gearcase around head shaft',(bx,-3.535,bz),(bx,-3.445,bz),.186,steel,28)
crx,crz=bx-.192,bz-.10
rod('Input gearcase',(crx,-3.529,crz),(crx,-3.449,crz),.093,steel,24)
rod('Low-speed crank spindle',(crx,-3.60,crz),(crx,-3.47,crz),.034,zinc,16)
rod('Crank throw',(crx,-3.584,crz),(crx-.095,-3.584,crz+.198),.025,strap)
rod('Rotating timber grip',(crx-.095,-3.75,crz+.198),(crx-.095,-3.575,crz+.198),.030,timber)
for j in range(8):
    a=j*math.tau/8
    rod('Case bolt',(bx+.152*math.cos(a),-3.545,bz+.152*math.sin(a)),(bx+.152*math.cos(a),-3.531,bz+.152*math.sin(a)),.015,zinc,6)
# Discharge falls off the head onto a tapering open chute. The 600 mm mouth
# and the directional markings terminate exactly on the plot edge.
fitting=empty('PortFitting_raw_ore_out_out');fitting.parent=group
group=fitting
chute=[(2.53,1.005,.354),(2.70,.926,.348),(3.0,.8,.30)]
# Scoop under the drum has room beneath the moving return run.
for (x0,z0,w0),(x1,z1,w1) in zip(chute,chute[1:]):
    slab('Discharge wear plate',[(x0,out_y-w0,z0),(x1,out_y-w1,z1),(x1,out_y+w1,z1),(x0,out_y+w0,z0)],(0,0,-.023),strap)
    for s in (-1,1):
        y0=out_y+s*w0;y1=out_y+s*w1
        slab('Chute side flange',[(x0,y0,z0),(x1,y1,z1),(x1,y1,z1+.18),(x0,y0,z0+.18)],(0,s*.022,0),steel)
bulk_band=material('Bulk port band | sage',tuple(((int('a0ad92'[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)),.68,.12)
for s in (-1,1):
    slab('Bulk class band',[(2.94,out_y+s*.311,.818),(3,out_y+s*.301,.8),(3,out_y+s*.301,.98),(2.94,out_y+s*.311,.998)],(0,s*.027,0),bulk_band)
    # Direction arrows painted directly on the tapered side face.
    path=[(2.69,.938),(2.76,.938),(2.76,.913),(2.83,.959),(2.76,1.01),(2.76,.981),(2.69,.981)]
    pts=[(x,out_y+s*(.348-(x-2.70)*.16+.024),z) for x,z in path]
    slab('Outward feed arrow',pts,(0,s*.002,0),bulk_band,.0005)
# Sample charge on the working run, behind successive cleats.
for j in range(31):
    t=rng.uniform(.36,run-.18);r=rng.uniform(.024,.059)
    x,z=run_point(t,radius+.019+r*.66)
    rock('Run-of-mine charge',x,out_y+rng.uniform(-.195,.195),z,r*1.4,r,r*.86,ore if j%3 else concrete)
group=root

# Field, exposed strata and haul ramp form interchangeable terrain previews.
grass=surface('Short dry turf',[(.064,.079,.030),(.15,.17,.068),(.27,.26,.103)],4)
soil=surface('Topsoil',[(.07,.042,.023),(.20,.132,.066)],9)
stone=surface('Bedded grey host rock',[(.09,.085,.073),(.21,.205,.178),(.32,.30,.25)],11)
shale=surface('Dark shale bands',[(.064,.061,.057),(.18,.174,.15)],12)
yard=surface('Compacted stone dust',[(.19,.17,.13),(.32,.29,.22),(.38,.34,.28)],8)
studio=material('Warm neutral studio',(.30,.30,.29),.88,0)
def smooth(x):
    t=max(0,min(1,x))
    return t*t*(3-2*t)
def site(x,y,hillside):
    # A cut into two adjoining faces, with a narrow ramp to the south.
    wav=.042*math.sin(y*4.5)+.023*math.sin(x*4.3+y*2.2)
    rim=max(x-2.28+wav,y-2.29+wav,-2.53-x+wav)
    pinch=smooth((-3.0-y)/.86)
    rim=max(rim,(abs(x+.27)-1.28+.045*math.sin(y*3))*pinch-.50*(1-pinch))
    # Leave a level pad all the way to the east boundary, including receiving clearance.
    bypass=max(-1.86-y,0)
    side_cut=smooth((x-.45)/.56)*smooth(bypass/.38)
    cut=smooth(rim/.43)*(1-side_cut)
    basez=1.19+(.30*x+.40*y+.61 if hillside else 0)+.039*math.sin(x*2+y*.9)
    ramp=0.0
    grain=noise.noise_vector(Vector((x*4,y*4,.33))).z
    z=(-.028+ramp)*(1-cut)+basez*cut+.035*grain*(.16+cut)
    return z,cut,basez
def landscape(hillside):
    nx,ny=145,185
    pp=[];ff=[];indices=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=-2.997+i*5.994/nx;y=-3.997+j*7.994/ny
            if 0<i<nx and 0<j<ny:
                x+=rng.uniform(-.008,.008);y+=rng.uniform(-.008,.008)
            pp.append((x,y,site(x,y,hillside)[0]))
    for j in range(ny):
        for i in range(nx):
            k=j*(nx+1)+i
            for f in ((k,k+1,k+nx+2),(k,k+nx+2,k+nx+1)):
                x,y,z=(sum(pp[v][d] for v in f)/3 for d in range(3))
                _,c,basez=site(x,y,hillside)
                band=z-.11*math.sin(x*1.5+y*.76)-.06*x+.017*math.sin(y*6)
                idx=0 if c<.012 else 1 if c>.98 else 2 if basez-z<.18 else 4 if .33<band%1.24<.55 else 5 if band%.60<.13 else 3
                ff.append(f);indices.append(idx)
    border=[i for i in range(nx+1)]+[j*(nx+1)+nx for j in range(1,ny+1)]+[ny*(nx+1)+i for i in reversed(range(nx))]+[j*(nx+1) for j in reversed(range(1,ny))]
    start=len(pp);bottom=min(-.60,min(v[2] for v in pp)-.12)
    for v in border:pp.append((*pp[v][:2],bottom))
    for i,v in enumerate(border):
        j=(i+1)%len(border);ff.append((v,start+i,start+j,border[j]));indices.append(3)
    ff.append(tuple(reversed(range(start,len(pp)))));indices.append(3)
    ob=mesh('Excavated host rock and approach',pp,ff,yard)
    for m in (grass,soil,stone,ore,shale):ob.data.materials.append(m)
    for p,idx in zip(ob.data.polygons,indices):p.material_index=idx
    for face in range(2):
        for j in range(24):
            u=rng.uniform(-1.9,2.20);q=rng.uniform(2.31,2.57)
            x,y=(u,q) if face==0 else (q,u)
            z,c,b=site(x,y,hillside);band=z-.11*math.sin(x*1.5+y*.76)-.06*x
            rx,ry=(.16,.052) if face==0 else (.052,.16)
            rock('Fractured deposit face',x,y,z,rx,ry,.065,ore if .32<band%1.24<.57 else stone)
    # Splice-plated iron wale along the back cut, seated on deep pads.
    ends=(-1.47,1.91);by=2.19
    rail_z=min(site(x,2.83,hillside)[0] for x in ends)-.17
    for x in ends:
        box('Retaining post pad',(x,by,.054),(.30,.30,.16),concrete,.012)
        box('Column base flange',(x,by,.154),(.22,.22,.040),strap)
        rod('Cut face shore',(x,by,.17),(x,by,rail_z-.070),.075,steel,16)
        box('Shore capital',(x,by,rail_z-.077),(.22,.21,.046),strap)
    box('Retaining wale',(.22,by,rail_z),(3.60,.14,.12),steel)
    for z in (rail_z-.059,rail_z+.059):
        box('Wale flange',(.22,by,z),(3.60,.19,.023),strap)
    for x in (ends[0],.24,ends[1]):
        box('Retaining splice',(x,by-.077,rail_z),(.245,.021,.108),strap,.002)
        for dx in (-.085,.085):face_rivet(x+dx,by-.091,rail_z,.015)
    # The low retaining kerbs follow the ramp profile down to the cart threshold.
    for x in (-.94,):
        coords=[(x+d,y,site(x,y,hillside)[0]+z) for y in (-4+j*1.65/20 for j in range(21)) for d,z in ((-.052,-.032),(.052,-.032),(.052,.12),(-.052,.12))]
        sides=[(i*4+k,i*4+(k+1)%4,(i+1)*4+(k+1)%4,(i+1)*4+k) for i in range(20) for k in range(4)]
        mesh('Concrete ramp cheek',coords,[(3,2,1,0),*sides,(80,81,82,83)],concrete,.006)
    for j in range(110):
        x=rng.uniform(-2.9,2.9);y=rng.uniform(-3.90,3.82);z,c,_=site(x,y,hillside)
        if y < -2.22 and x > -.98 or west-.12<x<east+.12 and front-.25<y<back+.13 or c>.97 or abs(x)<.61 and y<back:continue
        a=rng.uniform(.018,.071)
        rock('Spoil at foot of cut',x,y,z+.004,a,a*.80,a*.48,shale if j%4 else ore)
    # Flush outfall grate sits beside the travelled width.
    box('Drain surround',(.80,-2.26,-.001),(.26,.44,.034),concrete,.003)
    box('Drain recess',(.80,-2.26,.016),(.205,.37,.01),black,.002)
    for i in range(7):box('Cast grate web',(.80,-2.42+i*.053,.028),(.208,.015,.013),steel,.002)
    vs=[];fs=[]
    for _ in range(1350):
        x=rng.uniform(-2.99,2.99);y=rng.uniform(-3.99,3.99);z,c,_=site(x,y,hillside)
        if c<.995:continue
        for j in range(3):
            ang=rng.uniform(0,math.tau);dx=.012*math.cos(ang);dy=.012*math.sin(ang);k=len(vs)
            vs.extend([(x-dx,y-dy,z-.014),(x+dx,y+dy,z-.014),(x+2*dy,y-2*dx,z+rng.uniform(.042,.115))])
            fs.append((k,k+1,k+2))
    mesh('Grass at crest',vs,fs,grass)
    return bottom
renders=base/'renders';renders.mkdir(exist_ok=True)
for sc,key in ((flat,'flat'),(hill,'slope'),(detail,'reverse')):
    coll=collection('Review | '+key,sc);group=None
    if sc!=detail:
        floor=landscape(sc==hill)
        target=(.0,-.10,1.05 if sc==flat else 1.32)
        cam=camera('View '+key,target,(7.4,-13.2,8.3),10.9)
    else:
        floor=-.165
        cam=camera('View '+key,(-.6,-.40,1.51),(6.4,8.4,4.1),6.37)
    box('Review ground',(0,0,floor-.055),(200,200,.10),studio,0)
    if sc==detail:
        transfer_cam=camera('Ore handoff from cart to east outlet',(.58,-2.16,1.19),(6.4,-11.5,6.0),6.65)
    sc.camera=cam
    lampdata=bpy.data.lights.new('Working lamp','POINT');lampdata.energy=31;lampdata.color=(1,.62,.29);lampdata.shadow_soft_size=.14
    lampob=bpy.data.objects.new('Workshop practical',lampdata);coll.objects.link(lampob);lampob.location=(-1.70,-.72,1.64)
    for name,position,power,size,color in [('Overcast sun',(-4,-6,9),900,5,(1,.91,.78)),('Sky fill',(5,-3,7),650,6,(.82,.91,1)),('Rear light',(3,6,8),850,5,(1,.94,.84))]:
        light(name,position,power,size,color,(0,0,.8))
    world=bpy.data.worlds.new('Daylight '+key);world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.74,.79,.87,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.55;sc.world=world
    sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
    sc.render.resolution_x=1280;sc.render.resolution_y=1080;sc.render.resolution_percentage=100
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath='//renders/pit-development-g1-v3-'+key+'.png'
bpy.context.window.scene=flat;bpy.context.view_layer.update()
assert len([o for o in building.objects if o.name.startswith('Breeze block |')])==88
assert all(any(o.name.startswith(side+' wall | running bond') for o in building.objects) for side,*_ in wall_runs)
assert all(building in sc.collection.children[:] for sc in (flat,hill,detail))
pts=[ob.matrix_world@Vector(v) for ob in building.objects if ob.type in {'CURVE','MESH'} for v in ob.bound_box]
assert all(abs(v.x)<=3.001 and abs(v.y)<=4.001 for v in pts)
assert abs(socket.matrix_world.translation.x-3)<.0001
assert all(site(3,-3+d,site_slope)[0] < .03 for d in (-.50,0,.50) for site_slope in (False,True))
assert .79>right+.16 and .76>right+.16
# Check the actual door jambs and outer stile edges at each stop.
stiles=[o for o in building.objects if o.name.startswith('Full height door stile')]
def door_edges():
    xs=[(o.matrix_world@Vector(pt)).x for o in stiles for pt in o.bound_box]
    return min(xs),max(xs)
flat.frame_set(31);bpy.context.view_layer.update()
assert all(abs(a-b)<.0001 for a,b in zip(door_edges(),south_gap))
flat.frame_set(1);bpy.context.view_layer.update()
assert door_edges()[1] < left-.04
assert abs((brick_top-floor_z)/(eave-floor_z)-.5)<.000001
assert door_y+.02 < front-.105 and cy+.173 < door_y-.050
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'pit-development-g1-v3.blend'),compress=True)
for sc in (flat,hill,detail):
    bpy.ops.render.render(write_still=True,scene=sc.name)

bpy.context.window.scene=detail
detail.camera=transfer_cam
detail.render.filepath=str(renders/'pit-development-g1-v3-transfer.png')
bpy.ops.render.render(write_still=True,scene=detail.name)
