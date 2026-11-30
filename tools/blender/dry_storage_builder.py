"""Two-storey, hand-worked dry store. Coordinates are east, up, south in metres."""
from pathlib import Path
import sys

project = Path(sys.argv[sys.argv.index('--project') + 1])
for library in ('candidate_kit.py', 'surface_treatment_shapes.py'):
    source = Path(project) / 'tools/blender' / library
    exec(compile(source.read_text(), str(source), 'exec'))

slate = paint('GranarySlate')
light_slate = paint('GranaryWeatheredSlate')
cast_block = paint('GranaryBlock')
frame_iron = paint('ForgedIron')
import industrial_finishes
industrial_finishes.bind(frame_iron, project, 'ForgedIron')
clay = paint('GranaryClay')
hemp = paint('GranaryHemp')
oak = paint('GranaryOak')
fired_clay = paint('GranaryFiredBrick')


def bake_finishes():
    # Embedded tileable colour in the GLB and the editable source. The grain
    # runs up the loft boards and the finer bands follow the slate cleavage.
    import numpy as np
    from storage_rustic import noise_grid
    rng = np.random.default_rng(939)
    n = 256
    y,x = np.indices((n,n))
    broad = noise_grid(n,9,8,rng)-.5
    cleft = noise_grid(n,16,90,rng)-.5
    grain = noise_grid(n,100,5,rng)-.5
    speckle = rng.random((n,n))-.5
    rings = np.sin(x*np.pi*.43 + 1.4*np.sin(y*2*np.pi/n)+broad*3.6)
    finishes = [
        (oak,(.39,.28,.187), .41*grain+.14*rings+.19*broad),
        (hemp,(.59,.48,.34),.06*np.cos(x*np.pi/2)+.07*np.cos(y*np.pi/3)+.18*broad),
        (slate,(.35,.368,.39),.40*cleft+.24*broad+.09*speckle),
        (light_slate,(.40,.42,.44),.38*cleft+.22*broad+.11*speckle),
        (clay,(.56,.34,.237),.30*broad+.22*speckle),
        (fired_clay,(.49,.29,.205),.30*broad+.22*speckle),
        (cast_block,(.79,.775,.738),.20*broad+.30*speckle+.09*cleft)]
    for mat,rgb,grain_map in finishes:
        img = bpy.data.images.new(mat.name+'_Color',width=n,height=n,alpha=False)
        pixels=np.ones((n,n,4),dtype=np.float32)
        pixels[:,:,:3]=np.clip(np.array(rgb)*(1+grain_map[:,:,None]),0,1)
        img.pixels.foreach_set(pixels.ravel())
        img.pack()
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image=img
        mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])


bake_finishes()
FRONT, BACK, HALF = 1.4, -2.65, 2.55
LOFT, EAVES = 2.75, 4.98


def block(b, name, center, size, mat):
    ob = b.box(name, (0,0,0), size, mat, bevel=.007)
    ob.location = xyz(center)
    return ob


def front_boards(b, name, x0, x1, bottom, top, z, pitch=.19):
    n = math.ceil((x1-x0)/pitch)
    w = (x1-x0)/n
    parts = []
    for i in range(n):
        x = x0+(i+.5)*w
        high = top(x) if callable(top) else top
        parts.append(((x,(bottom+high)/2,z), (w-.008,high-bottom,.072)))
    boxes(b,name,parts,oak)


def masonry(b, name, a, c, y0, y1, face, axis, blocks=False):
    """Mortared masonry, with coarse blocks at the base and fine brick above."""
    def place(u,y,v,w,h,d):
        if axis=='x': return ((u,y,v),(w,h,d))
        return ((v,y,u),(d,h,w))

    center, size = place((a+c)/2,(y0+y1)/2,face,c-a,y1-y0,.15)
    if b.lod=='far' or (b.lod=='medium' and not blocks):
        block(b,name+'Bond',center,size,cast_block if blocks else brick)
        return
    block(b,name+'Mortar',center,size,concrete)
    rows=max(1,round((y1-y0)/(.355 if blocks else .118)))
    height=(y1-y0)/rows
    pitch=.74 if blocks else .315
    batches=[[],[]]
    for row in range(rows):
        pos=a-(row%2)*pitch/2
        while pos<c:
            left=max(a,pos); right=min(c,pos+pitch)
            if right-left>.028:
                joint=.014 if blocks else .009
                depth=random.uniform(.179,.20) if blocks else random.uniform(.165,.18)
                batch=0 if blocks or random.random()<.83 else 1
                batches[batch].append(place((left+right)/2,y0+(row+.5)*height,face,
                                            right-left-joint,height-joint,depth))
            pos+=pitch
    for parts,mat in zip(batches,(cast_block if blocks else clay,fired_clay)):
        if parts:
            ob=boxes(b,name+'Courses',parts,mat)
            if blocks and b.lod=='near':
                bevel=ob.modifiers.new('Knocked arrises','BEVEL')
                bevel.width=.009
                bevel.segments=1
                bpy.context.view_layer.objects.active=ob
                bpy.ops.object.modifier_apply(modifier=bevel.name)


def rolled_beam(b,name,p,q,depth,width):
    if b.lod=='far':
        b.beam(name,p,q,depth,frame_iron)
    else:
        i_beam(b,name,p,q,depth,width,frame_iron)


def post(b,x,z,top,foot=.22):
    block(b,'PostBearingPlate',(x,foot+.034,z),(.29,.068,.31),frame_iron)
    rolled_beam(b,'Hero_IronColumn',(x,foot+.068,z),(x,top,z),.17,.19)
    if b.lod!='far':
        block(b,'ColumnSplice',(x,2.64,z),(.215,.40,.198),frame_iron)
    if b.lod=='near':
        for side in [-1,1]:
            for y in [2.51,2.77]:
                for dz in [-.050,.050]:
                    b.cyl('HotRivet',(x+side*.109,y,z+dz),.022,.019,iron,axis='x',n=8)


def shutters(b, x, y, z, width=.72, height=.78):
    # On a side wall. Louver boards project over a recessed shadow box.
    sign=1 if x>0 else -1
    block(b,'VentRecess',(x,y,z),(.10,height,width),dark)
    for edge in [-1,1]:
        block(b,'VentJamb',(x+sign*.075,y,z+edge*width/2),(.09,height+.09,.065),wood)
        block(b,'VentHeadOrSill',(x+sign*.08,y+edge*height/2,z),(.13,.075,width+.11),wood)
    n=3 if b.lod=='far' else 6
    for j in range(n):
        ob=block(b,'FixedVentLouvre',(x+sign*.073,y-height*.40+j*height*.80/(n-1),z),
                 (.095,.048,width-.05),wood)
        ob.rotation_euler.y=sign*.34


def elevations(b):
    for x in [-HALF+.08,HALF-.08]:
        masonry(b,'BlockSide',BACK,FRONT,.22,2.60,x,'z',blocks=True)
        masonry(b,'Hero_BrickLoft',BACK,FRONT,2.76,4.91,x,'z')
    masonry(b,'BlockBack',-HALF,HALF,.22,2.60,BACK+.08,'x',blocks=True)
    for sign in [-1,1]:
        ends=sorted([sign*1.175,sign*HALF])
        masonry(b,'BlockLoadingPier',*ends,.22,2.60,FRONT-.08,'x',blocks=True)
    for sign in [-1,1]:
        x=sign*HALF
        for z in [BACK+.055,-.62,FRONT-.055]:
            post(b,x,z,4.96)
        for h in [2.68,4.97]:
            rolled_beam(b,'Hero_SideGirder',(x,h,BACK-.07),(x,h,FRONT+.07),.205,.213)
        for z in [-1.95,.70]:
            shutters(b,sign*(HALF+.035),4.27,z)
        for z in [-1.8,.60]:
            shutters(b,sign*(HALF+.016),1.58,z,.63,.50)
    for z,sign in [(FRONT,1),(BACK,-1)]:
        def peak(x):return 6.49-abs(x)*.592
        face=z-sign*.072
        if sign==1:
            for left,right in [(-HALF,-.82),(.82,HALF)]:
                masonry(b,'Hero_BrickSpandrel',left,right,2.76,4.91,face,'x')
            masonry(b,'HoistDoorHead',-.82,.82,4.66,4.91,face,'x')
            rolled_beam(b,'HoistDoorLintel',(-.93,4.65,z),(.93,4.65,z),.13,.23)
            for side in [-1,1]:
                post(b,side*1.26,z-sign*.018,2.58)
                rolled_beam(b,'HoistDoorJamb',(side*.84,2.75,z),(side*.84,4.66,z),.14,.15)
        else:
            masonry(b,'RearBrickLoft',-HALF,HALF,2.76,4.91,face,'x')
        for h in [2.68,4.97]:
            rolled_beam(b,'Hero_GableGirder',(-HALF-.05,h,z),(HALF+.05,h,z),.205,.23)
        front_boards(b,'GableTimber',-HALF,HALF,4.99,peak,z)
        for side in [-1,1]:
            b.beam('GableAngle',(0,6.45,z),(side*2.54,4.97,z),.113,frame_iron)
        block(b,'GableKingpost',(0,5.73,z),(.14,1.46,.15),frame_iron)


def slate_pitch(b,name,w,z0,z1,ridge,slope):
    """Laid courses with a staggered bond, clipped corners and irregular tails."""
    rng=random.Random(624+round(w*100))
    rows=max(3,round(w/lod_pick(b,.235,.32,.49)))
    depth=w/rows
    for sign in [-1,1]:
        deck=[(0,ridge-.035,z0),(0,ridge-.035,z1),
              (sign*w,ridge-slope*w-.035,z1),(sign*w,ridge-slope*w-.035,z0)]
        surface(b,name+'Sarking',deck,[(0,1,2,3)],slate)
        verts=[[],[]]; faces=[[],[]]
        for row in range(rows):
            outer=w-row*depth
            inner=max(0,outer-depth-.055)
            pitch=lod_pick(b,.365,.46,z1-z0)
            z=z0-(pitch*(row%2)*.5 if b.lod!='far' else 0)
            while z<z1-.015:
                l=max(z,z0)+.003; r=min(z+pitch,z1)-.003
                if r-l>.032:
                    nose=outer+rng.uniform(-.013,.013)
                    offset=.017
                    corners=[(inner,l),(nose-.028,l),(nose,l+.024),(nose,r-.018),(nose-.021,r),(inner,r)]
                    k=1 if rng.random()<.24 else 0
                    i=len(verts[k])
                    for level in [-.043,0]:
                        for u,v in corners:
                            lap=offset+.071*(u-inner)/(outer-inner)
                            verts[k].append((sign*u,ridge-slope*u+lap+level,v))
                    faces[k].extend([tuple(i+h for h in range(6)),tuple(i+6+h for h in range(6))])
                    faces[k].extend((i+h,i+(h+1)%6,i+6+(h+1)%6,i+6+h) for h in range(6))
                z+=pitch
        for k,m in enumerate([slate,light_slate]):
            if verts[k]: surface(b,name+'SlateCourses',verts[k],faces[k],m)
        b.beam(name+'EaveFascia',(sign*w,ridge-w*slope-.058,z0),(sign*w,ridge-w*slope-.058,z1),.11,wood)
        for z in [z0,z1]:
            b.beam(name+'Bargeboard',(0,ridge-.125,z),(sign*w,ridge-w*slope-.125,z),.12,wood)
    # Narrow overlapping stone saddles shelter the ridge joint.
    n=math.ceil((z1-z0)/.47)
    for j in range(n):
        block(b,name+'RidgeCap',(0,ridge+.069,z0+(j+.5)*(z1-z0)/n),
              (.166,.085,(z1-z0)/n-.005),light_slate)


def foundations_and_stair(b):
    block(b,'RubbleFooting',(0,.108,-.625),(5.45,.216,4.39),cast_block)
    block(b,'RaisedGoodsFloor',(0,.26,-.625),(5.10,.12,4.05),wood)
    # Back stair rises eastwards. The upper deck wraps around its entire well.
    block(b,'LoftDeck',(0,2.67,-.02),(4.98,.16,2.85),wood)
    for x,w in [(-2.19,.60),(1.96,1.06)]:
        block(b,'StairLanding',(x,2.67,-1.98),(w,.16,1.14),wood)
    for j in range(14):
        x=-1.94+(j+.5)*.24
        top=.32+(j+1)*(LOFT-.32)/14
        block(b,'HandCutStairTread',(x,top-.052,-1.97),(.25,.104,.91),wood)
    for z in [-2.47,-1.48]:
        b.beam('CutStringer',(-1.99,.22,z),(1.44,2.65,z),.14,wood)
        b.beam('StairHandrail',(-1.99,1.20,z),(1.44,3.63,z),.068,wood)
        for j in [0,4,8,13]:
            x=-1.94+(j+.5)*.24; y=.32+(j+1)*(LOFT-.32)/14
            block(b,'StairBaluster',(x,y+.41,z),(.057,.82,.057),wood)
    handrail(b,'WellGuard',[(-1.89,-1.41),(1.36,-1.41)],2.75,.89,wood)

    # Open-front quay with two stone risers and a side for staging sacks.
    for x in [-1.90,0,1.90]:
        block(b,'DockSleeper',(x,.132,1.88),(.23,.26,1.03),cast_block)
    for j in range(6):
        block(b,'DockPlank',(0,.277,1.47+j*.177),(4.66,.086,.171),wood)
    for j in range(2):
        top=.106*(j+1)
        block(b,'WornDoorstep',(1.32,top/2,2.78-j*.235),(1.68,top,.245),refractory)


def door(b,name,x,y,z,w,h,angle):
    # Build around the actual west hinge pin. Boards and hardware share one rest pose.
    def point(d,up,thick):
        return (x+d*math.cos(angle)-thick*math.sin(angle),y+up,z+d*math.sin(angle)+thick*math.cos(angle))
    def leaf():
        n=math.ceil(w/.17)
        for j in range(n):
            ob=block(b,name+'Plank',point((j+.5)*w/n,h/2,0),(w/n-.008,h,.059),wood)
            ob.rotation_euler.z=-angle
        for level in [.16,h-.20]:
            ob=block(b,name+'HingeStrap',point(w*.35,level,.046),(.70*w,.071,.026),iron)
            ob.rotation_euler.z=-angle
            for j in range(3):
                b.cyl(name+'StrapPin',point(.095+j*.22,level,.047),.029,.083,iron)
        b.beam(name+'Diagonal',point(.09,.21,-.05),point(w-.09,h-.23,-.05),.074,wood)
        b.beam(name+'LatchPull',point(w-.12,h*.47,.07),point(w-.12,h*.57,.07),.042,iron)
    moving(b,name,(x,y,z),leaf)


def sack(b,x,y,z,scale=1):
    rng=random.Random(round((x+4*z)*207))
    n=lod_pick(b,16,12,8)
    verts=[]; faces=[]
    profile=[(0,.68),(.06,.92),(.15,1),(.38,.89),(.50,.65),(.55,.22),(.60,.18),(.63,.26)]
    for j,(h,r) in enumerate(profile):
        for i in range(n):
            a=i*math.tau/n
            d=(1+.06*math.sin(a*5+j*.45)+rng.uniform(-.03,.03))*r*scale
            verts.append((x+math.cos(a)*d*.29,y+scale*h,z+math.sin(a)*d*.23))
    for j in range(len(profile)-1):
        for i in range(n):
            a=j*n+i; c=j*n+(i+1)%n;faces.append((a,c,c+n,a+n))
    faces.extend([tuple(range(n)),tuple(range(len(verts)-n,len(verts)))])
    surface(b,'FilledHessianSack',verts,faces,hemp,True)
    b.cyl('TwineAtNeck',(x,y+.567*scale,z),.064*scale,.019*scale,wood,n=10)


def loading(b):
    door(b,'GroundDoor',-1.175,.326,FRONT-.10,2.32,2.08,-math.pi/2)
    door(b,'UpperDoor',-.76,2.758,FRONT+.151,1.49,1.81,math.pi)
    block(b,'HoistDoorSill',(0,2.72,1.48),(1.76,.16,.38),wood)
    # A hinged receiving leaf lowers to make a bridge below the hook.
    for j in range(7):
        block(b,'ReceivingBoard',((j-3)*.161,2.707,2.036),(.156,.084,.99),wood)
    for x in [-.50,.50]:
        shaft(b,'ReceivingBoardHinge',(x-.08,2.73,1.56),(x+.08,2.73,1.56),.033,iron)
        lean_tube(b,'Stay',[(x,3.49,1.48),(x,2.76,2.51)],.018,8,iron)
    # Projecting lucam with a sheltered hoist beam. The line leads from drum to
    # sheave and drops just outside the leaf, allowing the load to be hauled in.
    for x in [-.68,.68]:
        block(b,'LucamSole',(x,4.95,1.94),(.16,.21,1.19),frame_iron)
        jamb=math.copysign(.84,x)
        block(b,'HoistKneeSeat',(jamb,4.64,1.48),(.22,.64,.085),frame_iron)
        b.beam('LucamKnee',(jamb,4.40,1.51),(x,4.89,2.41),.114,frame_iron)
        if b.lod=='near':
            for dz in [1.40,2.34]:
                block(b,'KneeCleat',(x,4.92,dz),(.205,.25,.075),frame_iron)
                for dx in [-.065,.065]:
                    b.cyl('BracketRivet',(x+dx,4.94,dz+.045),.025,.024,iron,axis='z',n=8)
        block(b,'LucamPost',(x,5.51,2.44),(.125,1.05,.125),frame_iron)
        block(b,'LucamPanel',(x,5.59,1.93),(.07,.67,1.07),wood)
    b.beam('HoistHeadTie',(-.73,5.12,2.43),(.73,5.12,2.43),.13,frame_iron)
    front_boards(b,'LucamGable',-.76,.76,5.91,lambda x:6.38-.61*abs(x),2.48,.125)
    slate_pitch(b,'Lucam',.88,1.39,2.64,6.40,.62)
    # Suspend the runway below two transverse headers; the rope passes
    # underneath, while the cheeks carry the sheave axle from the lower flange.
    for z in [1.40,2.44]:
        rolled_beam(b,'HoistHeader',(-.74,5.80,z),(.74,5.80,z),.15,.16)
        for x in [-.12,.12]:
            block(b,'RunwayHanger',(x,5.69,z),(.035,.295,.13),frame_iron)
        block(b,'RunwaySeat',(0,5.503,z),(.281,.04,.15),frame_iron)
    rolled_beam(b,'HoistCantilever',(0,5.62,.605),(0,5.62,2.675),.22,.20)
    for x in [-.14,.14]:
        block(b,'SheaveCheek',(x,5.40,2.47),(.056,.45,.28),iron)
    b.cyl('OuterSheave',(0,5.28,2.47),.181,.16,wood,axis='x')
    shaft(b,'SheavePin',(-.20,5.28,2.47),(.20,5.28,2.47),.046,iron)
    axle=(0,3.76,.64)
    for x in [-.34,.34]:
        block(b,'WindlassStandard',(x,3.27,.64),(.135,1.03,.16),wood)
        block(b,'WindlassBearing',(x,3.75,.64),(.15,.15,.20),iron)
    def windlass():
        b.cyl('OakWinchDrum',axle,.14,.70,wood,axis='x')
        for x in [-.29,.29]:
            b.cyl('DrumFlange',(x,3.76,.64),.194,.055,iron,axis='x')
        b.beam('CrankArm',(.44,3.76,.64),(.44,3.53,.74),.050,iron)
        shaft(b,'HandGrip',(.43,3.53,.74),(.62,3.53,.74),.037,wood)
    moving(b,'SackHoist',axle,windlass)
    b.cyl('Accent_Oiler',(-.34,3.89,.64),.051,.112,brass)
    b.cyl('Accent_OilerCap',(-.34,3.953,.64),.059,.027,brass)
    # Rope passes under the gable tie through the loft opening then over the wheel.
    lean_tube(b,'HaulLine',[(0,3.89,.62),(0,5.40,2.34),(0,5.45,2.47),(0,5.40,2.59),
                             (0,5.28,2.64),(0,1.45,2.64)],.019,8,hemp)
    lean_tube(b,'ForgedHook',[(0,1.46,2.64),(0,1.33,2.64),(.044,1.29,2.64),
                              (.093,1.315,2.64),(.102,1.37,2.64)],.018,8,iron)
    for x,z,s in [(-1.92,1.80,1),(-1.57,2.06,.79),(1.88,1.80,.91),(.80,.78,.91),(.53,.21,1)]:
        sack(b,x,.322,z,s)
    for x,z in [(1.70,-.1),(1.23,.40),(1.88,.46)]:
        sack(b,x,LOFT,z)
    for x in [-1.86,1.84]:
        block(b,'DunnageCrate',(x,.56,-.39),(.74,.48,.70),wood)
        for v in [-.26,.26]:
            block(b,'CrateCleat',(x+v,.57,-.025),(.069,.48,.034),wood)


def build(b):
    foundations_and_stair(b)
    elevations(b)
    slate_pitch(b,'MainRoof',2.77,-2.86,1.56,6.49,.59)
    loading(b)


export_candidate(build,port_markers())
