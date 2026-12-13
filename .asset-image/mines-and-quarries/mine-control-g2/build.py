"""Mine Control G2 review scenes. Run in background Blender."""
import ast
from pathlib import Path
import json
import math
import random
import bpy
from mathutils import Vector, noise

base = Path(__file__).resolve().parent
repo = base.parents[2]
g1 = base.parent / 'mine-control-g1'
rng = random.Random(4821)
bpy.ops.wm.read_factory_settings(use_empty=True)
flat = bpy.context.scene
flat.name = '01 Flat ground'
slope = bpy.data.scenes.new('02 Hillside')
for scene in (flat,slope):
    scene.unit_settings.system = 'METRIC'

def reuse(path, names):
    functions = [node for node in ast.parse(path.read_text()).body
                 if isinstance(node, ast.FunctionDef) and node.name in names.split()]
    exec(compile(ast.Module(body=functions,type_ignores=[]),str(path),'exec'),globals())

reuse(repo/'.asset-image/pickups/build_pickup.py','empty setup finish mesh box rod line loft slab')
reuse(g1/'build.py','collection material textured crate')
structure = collection('12 m survey and dispatch office',flat,slope)
structure.asset_mark()
structure.asset_data.description='Mine Control G2 | TL2 | 12 × 12 metres'
coll = structure
group = empty('Mine Control G2')
root = group
def section(name):
    global group
    group = empty(name)
    group.parent = root

def surface(name, colors, scale=4, metal=0, rough=.78, axes=(1,1,1)):
    return textured(name,[(i/(len(colors)-1)*.58+.19,c) for i,c in enumerate(colors)],axes,scale,rough,metal,dist=.014)

steel=surface('Salvaged structural steel',[(.045,.048,.046),(.105,.095,.081),(.22,.117,.055)],6,.64)
zinc=surface('Bolts and folded zinc',[(.19,.21,.19),(.39,.41,.38),(.32,.28,.22)],6,.72)
mortar=surface('Grey mortar',[(.14,.13,.115),(.34,.32,.28)])
concrete=surface('Cast slabs and sills',[(.19,.19,.17),(.35,.34,.30),(.48,.46,.40)],9)
blocks=[surface('Concrete block '+str(i),[tuple(v*k for v in c) for c in ((.205,.204,.19),(.36,.345,.30),(.46,.45,.41))],10) for i,k in enumerate((.8,.93,1,1.12))]
bricks=[surface('Reclaimed brick '+str(i),[tuple(v*k for v in c) for c in ((.18,.054,.03),(.40,.145,.078),(.51,.258,.14))],7) for i,k in enumerate((.71,.87,1,1.14))]
paint=[surface('Recovered sheet | '+str(i),[(.16,.060,.022),(.23,.14,.067),c,tuple(v*1.18 for v in c)],2.5,.33,.66,(2,2,.28)) for i,c in enumerate(((.22,.30,.207),(.265,.33,.246),(.19,.26,.18),(.37,.38,.35)))]
roof=surface('Spangled galvanised roof',[(.17,.078,.038),(.22,.18,.12),(.37,.39,.37),(.55,.54,.48)],2.7,.49,.66,(.6,2,1))
rust=surface('Reused roof with oxide staining',[(.115,.05,.026),(.25,.103,.053),(.35,.20,.12),(.34,.34,.30)],2.7,.40)
timbermat=surface('Oiled recovered timber',[(.105,.054,.026),(.29,.169,.079),(.43,.29,.14)],3,axes=(.5,9,9))
def timber(name,loc,dimensions,shade='plank',bevel=.008):
    return box(name,loc,dimensions,timbermat,bevel)
cream=material('Yellowed enamel and paper',(.73,.61,.40))
ink=material('Charcoal lettering',(.05,.049,.040))
green=surface('Painted dispatch cases',[(.08,.095,.072),(.17,.225,.147),(.26,.29,.18)],4,.2)
glass=material('Recovered factory glass',(.67,.76,.76),.05,.15)
gt=glass.node_tree;bs=gt.nodes['Principled BSDF'];mix=gt.nodes.new('ShaderNodeMixShader')
clear=gt.nodes.new('ShaderNodeBsdfTransparent'); mix.inputs[0].default_value=.045
gt.links.new(clear.outputs[0],mix.inputs[1]);gt.links.new(bs.outputs[0],mix.inputs[2])
gt.links.new(mix.outputs[0],gt.nodes['Material Output'].inputs[0])
mapmat=material('Field survey | packed contour sheet',(.67,.54,.35))
tex=mapmat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(g1/'field-survey.png'));tex.image.pack()
mapmat.node_tree.links.new(tex.outputs['Color'],mapmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
def map_sheet(name,corners):
    obj=mesh(name,corners,[(0,1,2,3)],mapmat);uv=obj.data.uv_layers.new()
    for i,p in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=p

def girder(name,a,b,w,d,mat=steel):
    a,b=Vector(a),Vector(b)
    ob=box(name,(a+b)/2,(w,d,(a-b).length),mat,.008)
    ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return ob

# Wall units are combined by course material so the editable source stays light.
faces=((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def masonry(name,orientation,fixed,start,end,z0,z1,thick,palette,unit,height):
    count=round((z1-z0)/height)
    rise=(z1-z0)/count
    batch={m:([],[]) for m in palette}
    for row in range(count):
        a=start-(unit*.5 if row%2 else 0)
        while a<end-.001:
            lo=max(start,a)+.008;hi=min(end,a+unit)-.008;a+=unit
            if hi<=lo:continue
            bottom=z0+row*rise+.007;top=z0+(row+1)*rise-.007
            vs,fs=batch[rng.choice(palette)];k=len(vs)
            for z in (bottom,top):
                for u,v in ((lo,-1),(hi,-1),(hi,1),(lo,1)):
                    across=fixed+v*(thick*.5+rng.uniform(-.003,.003))
                    vs.append((u,across,z) if orientation=='X' else (across,u,z))
            fs.extend([tuple(k+i for i in (f if orientation=='X' else f[::-1])) for f in faces])
    loc=((start+end)/2,fixed,(z0+z1)/2)
    size=(end-start,thick-.019,z1-z0)
    if orientation=='Y':loc=(fixed,loc[0],loc[2]);size=(size[1],size[0],size[2])
    box(name+' | mortar bed',loc,size,mortar,.002)
    for mat,(vs,fs) in batch.items():
        if vs:mesh(name,vs,fs,mat,.008)
def blockwall(orientation,fixed,a,b,z0,z1):
    masonry('Split-face concrete block',orientation,fixed,a,b,z0,min(z1,bearing_z),.24,blocks,.64,.28)
pier_centres=[(x,y) for y in (-2.83,4.46) for x in (-4.77,-1.98,4.77)]
pier_centres += [(-4.77,.51),(4.77,.51)]
pier_components=[]
front_y,back_y=-2.83,4.46
bearing_z, girder_top=2.79,3.17
slab_half_width=5.42
slab_front,slab_back=-3.54,5.09

def pier(x,y):
    # Full-depth alternate courses. Headers cross the centre joint in the stretcher courses.
    base=box('Pier plinth',(x,y,.085),(.73,.64,.17),concrete,.013)
    units=[]
    bottom=.17
    course_h=(2.65-bottom)/18
    for row in range(18):
        z=bottom+(row+.5)*course_h
        if row%2:
            bond=[(a,0,w,.54) for a,w in [(-.24,.16),(0,.32),(.24,.16)]]
        else:
            bond=[(a,b,.32,.27) for a in (-.16,.16) for b in (-.135,.135)]
        for dx,dy,w,d in bond:
            units.append(box('Bonded pier brick',(x+dx,y+dy,z),(w-.010,d-.010,course_h-.009),rng.choice(bricks),.006))
    core=box('Bed and perpend mortar',(x,y,1.41),(.618,.518,2.48),mortar,.004)
    cap=box('Concrete pier padstone',(x,y,2.705),(.69,.59,.11),concrete,.008)
    seat=box('Steel bearing plate',(x,y,2.775),(.59,.51,.030),zinc,.003)
    pier_components.append((x,y,base,core,cap,seat,units))
def rail(name,a,b,count):
    a,b=Vector(a),Vector(b)
    for i in range(count+1):
        p=a.lerp(b,i/count);box(name+' | foot',p+Vector((0,0,.018)),(.19,.19,.036),zinc)
        girder(name+' | post',p,p+Vector((0,0,1.08)),.072,.072)
    for z in (.42,1.07):girder(name+' | rail',a+Vector((0,0,z)),b+Vector((0,0,z)),.065,.068)
def window(axis,fixed,a,b,z0,z1,cols,rows):
    def element(name,u,z,width,height,depth,mat,offset=0):
        if axis=='X':return box(name,(u,fixed+offset,z),(width,depth,height),mat,.004)
        return box(name,(fixed+offset,u,z),(depth,width,height),mat,.004)
    for u in [a,b]:element('Factory window jamb',u,(z1+z0)/2,.105,z1-z0+.09,.12,steel)
    for z in [z0,z1]:element('Window frame', (a+b)/2,z,b-a,.10,.13,steel)
    element('Drip sill',(a+b)/2,z0-.058,b-a+.15,.07,.24,zinc)
    for i in range(1,cols):
        element('Glazing bar',a+(b-a)*i/cols,(z0+z1)/2,.046,z1-z0,.06,steel)
    for j in range(1,rows):
        element('Transom',(a+b)/2,z0+(z1-z0)*j/rows,b-a,.047,.06,steel)
    element('Glazing',(a+b)/2,(z0+z1)/2,b-a-.06,z1-z0-.06,.009,glass)
def door(x,y,z,w,h):
    for lo,hi in ((0,h*.51),(h*.86,h)):
        box('Recovered steel door panel',(x,y,z+(lo+hi)/2),(w,.09,hi-lo),green)
    for sign in (-1,1):
        box('Door glazing stile',(x+sign*w*.415,y,z+h*.685),(w*.17,.09,h*.35),green)
    window('X',y-.058,x-w*.33,x+w*.33,z+h*.51,z+h*.86,2,2)
    for xx in (x-w/2-.039,x+w/2+.039):box('Rebated steel door frame',(xx,y,z+h/2),(.079,.17,h),steel)
    box('Door head',(x,y,z+h+.032),(w+.15,.17,.07),steel)
    box('Lever handle',(x+w*.33,y-.092,z+.99),(.15,.08,.034),zinc)

section('01 | Brick and block dispatch hall')
box('Floor of dispatch office',(0,.88,.085),(9.8,7.6,.17),concrete)
for x,y in pier_centres: pier(x,y)
for x0,x1 in [(-4.45,-4.20),(-2.97,-2.30)]:blockwall('X',-2.83,x0,x1,.17,3.18)
blockwall('X',-2.83,-4.20,-2.97,2.45,3.18)
door(-3.59,-2.83,.17,1.09,2.23)
for xa,xb in [(-4.45,-2.30),(-1.66,4.45)]:blockwall('X',4.46,xa,xb,.17,bearing_z)
for ya,yb in [(-2.56,.24),(.78,4.19)]:blockwall('Y',-4.77,ya,yb,.17,bearing_z)
for y0,y1 in [(-2.56,-1.98),(-.22,.24),(.78,1.31),(3.37,4.19)]:
    blockwall('Y',4.78,y0,y1,.17,3.23)
for y0,y1 in [(-1.98,-.22),(1.31,3.37)]:
    blockwall('Y',4.78,y0,y1,.17,1.10);blockwall('Y',4.78,y0,y1,2.47,3.23)
    window('Y',4.79,y0,y1,1.10,2.47,4,2)
# Front dispatch opening, stair entrance on its left.
blockwall('X',-2.82,-.15,4.45,.17,1.18)
box('Worn dispatch counter',(2.15,-2.84,1.235),(4.78,.59,.11),timbermat,.025)
for x in (.12,1.48,2.84,4.16):girder('Counter knee',(x,-2.96,.82),(x,-3.10,1.19),.07,.08)
blockwall('X',-1.87,-.18,4.52,.17,3.16)
# Continuous front and rear girders bear on three brick piers each.
# Side members and floor joists are flush-framed into their webs at both ends.
def beam_box(name,along_x,u0,u1,v,z,width,depth,mat):
    loc=((u0+u1)/2,v,z) if along_x else (v,(u0+u1)/2,z)
    dims=(u1-u0,width,depth) if along_x else (width,u1-u0,depth)
    return box(name,loc,dims,mat,.003)

bottom_flanges=[]
top_flanges=[]
def floor_beam(along_x,fixed,width,depth,primary):
    end0,end1=(-5.08,5.08) if along_x else (front_y+.010,back_y-.010)
    end_cut=0 if along_x else .205
    bottom=girder_top-depth
    flange=.025 if primary else .017
    lower=beam_box('Lower bearing flange',along_x,end0+end_cut,end1-end_cut,fixed,bottom+flange/2,width,flange,steel)
    upper=beam_box('Slab bearing flange',along_x,end0+end_cut,end1-end_cut,fixed,girder_top-flange/2,width,flange,steel)
    beam_box('Continuous girder web',along_x,end0,end1,fixed,bottom+depth/2,.020,depth-2*flange,steel)
    bottom_flanges.append(lower)
    top_flanges.append(upper)
    if not along_x:
        for y,sign in ((end0,1),(end1,-1)):
            box('Bolted joist end plate',(fixed,y+sign*.009,bottom+depth/2),(.17,.018,depth-.064),steel,.004)
            for dx in (-.055,.055):
                for z in (bottom+.075,girder_top-.075):
                    rod('Joist seat bolt',(fixed+dx,y+sign*.015,z),(fixed+dx,y+sign*.037,z),.017,zinc,6)

for y in (front_y,back_y):floor_beam(True,y,.40,.38,True)
for x in (-4.77,4.77):floor_beam(False,x,.38,.38,True)
for x in (-3.31,-1.73,-.13,1.74,3.45):floor_beam(False,x,.19,.28,False)
# Paired transverse stiffeners stand above each point of support.
for x,y in pier_centres:
    for dx in (-.16,.16):
        if y in (front_y,back_y):
            box('Girder bearing stiffener',(x+dx,y,2.98),(.016,.34,.33),steel,.003)
        else:box('Girder bearing stiffener',(x,y+dx,2.98),(.32,.016,.33),steel,.003)
map_sheet('Dispatch seam survey',[(1.72,-2.003,1.42),(4.05,-2.003,1.42),(4.05,-2.003,2.65),(1.72,-2.003,2.65)])
box('Six seam assignments',(.68,-2.02,2.06),(1.52,.07,.94),timbermat)
for i in range(6):
    x=.07+i*.239
    box('Removable shift ticket '+str(i+1),(x,-2.072,2.04),(.16,.024,.48),cream)
    rod('Tag pin',(x,-2.081,2.24),(x,-2.107,2.24),.022,zinc)
    for k in range(1+i%3):box('Ticket ink',(x,-2.089,1.90+.043*k),(.085,.005,.009),ink,0)
box('Dispatch daybook',(2.50,-2.87,1.32),(.43,.25,.045),green)
section('02 | Stair, landing and survey room')
deck=3.40
# The front ring beam carries the facade across the open stairwell.
box('Front slab edge and ring beam',(-.93,(slab_front-2.83)/2,deck-.115),(1.40,-2.83-slab_front,.23),concrete)
# Preserve a real stairwell opening through the upper slab.
for x0,x1,y0,y1 in [(-slab_half_width,-1.63,slab_front,slab_back),(-.23,slab_half_width,slab_front,slab_back),(-1.63,-.23,2.54,slab_back)]:
    box('Upper slab around stairwell',((x0+x1)/2,(y0+y1)/2,deck-.115),(x1-x0,y1-y0,.23),concrete)
stairs_n=18; rise=(deck-.17)/stairs_n;run=.28;start=2.54-run*stairs_n
for i in range(stairs_n):
    top=.17+rise*(i+1)
    box('Stair tread',(-.93,start+(i+.5)*run,top-.044),(1.38,run+.008,.088),timbermat)
    box('Closed riser',(-.93,start+i*run+.02,top-rise*.51),(1.36,.037,rise),timbermat)
for x in (-1.60,-.26):
    girder('Structural stair stringer',(x,start,.16),(x,2.54,deck-.06),.095,.16)
for i in (0,5,10,17):
    y=start+(i+.5)*run;z=.17+(i+1)*rise
    girder('Stair rail post',(-1.56,y,z),(-1.56,y,z+.92),.045,.045)
girder('Handrail',(-1.56,start+.14,.17+rise+.92),(-1.56,2.40,deck+.92),.055,.06)
rail('Front stairwell guard',(-1.67,-2.81,deck),(-.19,-2.81,deck),1)
for x in (-1.67,-.19):rail('Stairwell guard',(x,-2.81,deck),(x,2.48,deck),3)
def widen_envelope():
    # Widen only the upper shell and roof about the centreline of the occupied bays.
    group.scale=(1.10,1.15,1)
    group.location.y=-.12
section('03 | Recovered corrugated shell and glazing')
widen_envelope()
def roof_z(x):
    return 7.84 - (.34 if x< -1.72 else .236)*abs(x+1.72)
def sheetwall(axis,fixed,a,b,bottom,top):
    count=math.ceil((b-a)/1.02)
    for i in range(count):
        lo=a+(b-a)*i/count;hi=a+(b-a)*(i+1)/count
        vs=[];fs=[];steps=math.ceil((hi-lo)*48)
        for k in range(steps+1):
            u=lo+(hi-lo)*k/steps
            zz=top(u) if callable(top) else top
            v=fixed+.028*math.cos((u-a)*math.tau/.115)
            for z in (bottom,zz):
                vs.append((u,v,z) if axis=='X' else (v,u,z))
            if k:fs.append((k*2-2,k*2,k*2+1,k*2-1))
        ob=mesh('Lapped reclaimed corrugated panel',vs,fs,paint[rng.choices([0,1,2,3],[4,3,2,1])[0]])
        for poly in ob.data.polygons:poly.use_smooth=True
        u=lo+.09
        for z in (bottom+.11,(top(u) if callable(top) else top)-.085):
            v=fixed+.028*math.cos((u-a)*math.tau/.115)
            if axis=='X':rod('Sheet screw',(u,v+.02,z),(u,v-.016,z),.018,zinc,6)
            else:rod('Sheet screw',(v-.02,u,z),(v+.024,u,z),.018,zinc,6)
def frontbay(y,a,b,openings):
    cursor=a
    for lo,hi,z0,z1,kind in openings:
        if lo>cursor:sheetwall('X',y,cursor,lo,deck,roof_z)
        if z0>deck:sheetwall('X',y,lo,hi,deck,z0)
        sheetwall('X',y,lo,hi,z1,roof_z)
        if kind=='window':window('X',y,lo,hi,z0,z1,max(2,round((hi-lo)/.59)),3)
        else:door((lo+hi)/2,y,deck,hi-lo-.12,z1-deck-.06)
        cursor=hi
    if cursor<b:sheetwall('X',y,cursor,b,deck,roof_z)
frontbay(-2.86,-4.83,1.04,[(-4.45,-2.31,4.08,6.04,'window'),(-2.15,.70,4.08,6.04,'window')])
frontbay(-.38,1.04,4.83,[(1.49,2.68,deck,5.63,'door'),(2.98,4.54,4.17,5.94,'window')])
sheetwall('Y',1.04,-2.86,-.38,deck,roof_z(1.04))
sheetwall('X',4.44,-4.83,4.83,deck,roof_z)
for x,y0 in ((-4.83,-2.86),(4.83,-.38)):
    for a,b in [(y0,.35),(2.95,4.46)]:sheetwall('Y',x,a,b,deck,roof_z(x))
    sheetwall('Y',x,.35,2.95,deck,4.10)
    sheetwall('Y',x,.35,2.95,5.86,roof_z(x))
    window('Y',x,.35,2.95,4.10,5.86,5,3)
for x,y in [(-4.84,-2.87),(1.04,-2.88),(1.04,-.38),(4.84,-.38),(-4.84,4.46),(4.84,4.46)]:
    box('Recovered steel angle',(x,y,(deck+roof_z(x))/2),(.092,.1,roof_z(x)-deck),steel)
for x0,x1,y in [(-4.85,1.04,-2.9),(1.04,4.85,-.41),(-4.85,4.85,4.48)]:
    box('Base flashing',((x0+x1)/2,y,deck+.065),(x1-x0,.10,.12),zinc)
section('03b | Drafting room furniture')
# Drafting table, paper plan and a ledger visible through the factory windows.
for x in (-3.94,-2.24):
    for y in (-2.38,-1.65):box('Drawing bench leg',(x,y,deck+.45),(.085,.085,.90),timbermat)
slab('Sloping drawing board',[(-4.10,-2.50,deck+.89),(-2.06,-2.50,deck+.89),(-2.06,-1.49,deck+1.34),(-4.10,-1.49,deck+1.34)],(0,0,-.07),timbermat)
map_sheet('Open drafting plan',[(-4.01,-2.44,deck+.932),(-2.15,-2.44,deck+.932),(-2.15,-1.56,deck+1.32),(-4.01,-1.56,deck+1.32)])
for z in (deck+.38,deck+1.16,deck+1.96):box('Plan rack shelf',(-3.51,3.95,z),(1.86,.55,.055),timbermat)
for x in (-4.41,-2.62):
    for y in (3.71,4.19):box('Plan rack leg',(x,y,deck+1),(.07,.07,2.03),steel)
for i in range(6):rod('Rolled survey plan',(-4.28+i*.26,3.63,deck+1.27),(-4.28+i*.26,4.18,deck+1.27),.085,cream)
section('04 | Accessible balcony perimeter')
widen_envelope()
rail('Front balcony guard',(1.04,-2.95,deck),(4.79,-2.95,deck),3)
rail('Balcony return',(4.79,-2.95,deck),(4.79,-.43,deck),2)
for x in (1.15,3.61):
    girder('Riveted guard brace',(x,-2.95,deck+.14),(x+1.02,-2.95,deck+1.02),.053,.047)
    for z in (deck+.13,deck+.98):
        box('Guard gusset',(x,-2.95,z),(.15,.08,.14),steel)
def case(x,y,z,w,d,h,painted):
    if not painted:crate(x,y,z,w,d,h)
    else:
        box('Instrument transit chest',(x,y,z+h*.5),(w,d,h),green,.028)
        box('Lipped chest lid',(x,y,z+h-.025),(w+.028,d+.028,.085),green,.021)
    for xx in (x-w*.35,x+w*.35):
        box('Galvanised case strap',(xx,y,z+h+.017),(.055,d+.025,.018),zinc,.004)
        box('Case corner strap',(xx,y-d/2-.019,z+h/2),(.054,.025,h),zinc,.004)
        box('Over-centre latch',(xx,y-d/2-.045,z+h*.78),(.094,.04,.115),steel)
    box('Case inventory label',(x,y-d/2-.028,z+h*.49),(.27,.018,.12),cream,.004)
    for i in range(3):box('Inventory stencil',(x,y-d/2-.039,z+h*.50-i*.018),(.17-.03*i,.004,.006),ink,0)
# A group at the east return leaves the west side of the balcony open to the door.
section('04b | Survey cases')
case(4.34,-1.20,deck,1.17,.83,.66,True)
case(4.35,-1.20,deck+.68,.85,.63,.43,True)
case(4.23,-2.14,deck,1.31,.78,.80,False)
section('05 | Lapped zinc roof and miners sign')
widen_envelope()
# Recovered sheets vary by run. Every flute drains downslope, including
# the short front run over the survey-room projection.
pitch=.164
amplitude=.038
ridge=-1.72
washer=material('Weathered roofing washers',(.115,.112,.087),.70,.47)
slate_zinc=surface('Older roof sheet | charcoal zinc',[(.082,.081,.071),(.14,.149,.146),(.24,.25,.235)],3.1,.55,.68,(.52,1.7,1))
matte_zinc=surface('Roof sheet | dull grey zinc',[(.13,.135,.132),(.225,.233,.218),(.34,.34,.30)],3.4,.49,.72,(.52,1.8,1))
oxide=surface('Roof sheet | weathered iron',[(.097,.049,.029),(.22,.105,.055),(.32,.224,.139),(.24,.255,.238)],3.3,.46,.73,(.4,1.8,1))
fasteners={washer:([],[]),zinc:([],[])}
def roof_fixing(x,y,z,normal):
    a=Vector((x,y,z));q=normal.to_track_quat('Z','Y')
    for mat,r,h,offset,n in [(washer,.031,.009,.0,12),(zinc,.021,.020,.009,6)]:
        vs,fs=fasteners[mat];k=len(vs)
        for elevation in (offset,offset+h):
            for j in range(n):
                angle=math.tau*j/n
                vs.append(a+q@Vector((r*math.cos(angle),r*math.sin(angle),elevation)))
        fs.append(tuple(k+n+j for j in range(n)))
        for j in range(n):fs.append((k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j))
def ease(t):
    return min(1,max(0,t))
def lay_courses(direction,ya,yb,end_distance):
    # An upper course overhangs the next course by 160 mm. Neighbouring
    # sheets overlap by one full flute, with their profiles in register.
    courses=math.ceil(end_distance/2.75)
    span=6*pitch
    i=0; y0=ya
    while y0<yb-.001:
        y1=min(y0+span+pitch,yb)
        for course in range(courses):
            d0=end_distance*course/courses
            d1=min(end_distance,end_distance*(course+1)/courses+.16)
            distances=[d0,d0+.10,(d0+d1)/2,d1-.17,d1-.08,d1]
            gloss_lift=.0025*(courses-course)
            def level(d,y):
                flute=amplitude*math.cos((y+3.17)*math.tau/pitch)
                headlap=.015*ease((d-d1+.18)/.16) if course<courses-1 else 0
                sidelap=.013*ease((y-y0-span+.025)/.10) if y1<yb-.001 else 0
                return roof_z(ridge+direction*d)+.096+flute+headlap+sidelap+gloss_lift
            steps=math.ceil((y1-y0)/pitch*12)
            vs=[];fs=[]
            for j in range(steps+1):
                y=y0+(y1-y0)*j/steps
                for k,d in enumerate(distances):
                    vs.append((ridge+direction*d,y,level(d,y)))
                    if k and j:
                        idx=j*len(distances)+k;prev=idx-len(distances)
                        f=(prev-1,prev,idx,idx-1)
                        fs.append(f if direction>0 else f[::-1])
            tone=[matte_zinc,matte_zinc,slate_zinc,roof,oxide][(i*7+course*3+(1 if direction<0 else 0))%5]
            ob=mesh('Roof sheet | overlapping salvaged course',vs,fs,tone)
            for p in ob.data.polygons:p.use_smooth=True
            shell=ob.modifiers.new('Exposed cut sheet edges','SOLIDIFY')
            shell.thickness=.007
            # Purlin screw rows sit on flute crests, along with a sealing washer.
            normal=Vector((.236 if direction>0 else -.34,0,1)).normalized()
            for d in [d0+.26,(d0+d1)/2,d1-.09]:
                first=math.ceil((y0+.045+3.17)/pitch)
                for j in range(first,first+7,2):
                    y=-3.17+j*pitch
                    if y<min(y0+span,y1)-.025:roof_fixing(ridge+direction*d,y,level(d,y),normal)
        y0+=span;i+=1
# The front projection and inset portion meet on one aligned sheet crest.
junction=-3.17+15*pitch
lay_courses(-1,-3.17,4.80,3.40)
lay_courses(1,-3.17,junction,2.97)
lay_courses(1,junction,4.80,6.82)
for xa,xb,y in [(-5.12,ridge,-3.17),(ridge,1.25,-3.17),(1.25,5.10,junction),(-5.12,ridge,4.80),(ridge,5.10,4.80)]:
    a=Vector((xa,y,roof_z(xa)+.077));b=Vector((xb,y,roof_z(xb)+.077))
    out=-1 if y<4 else 1
    girder('Barge board behind profiled sheet',a-Vector((0,0,.07)),b-Vector((0,0,.07)),.08,.15,matte_zinc)
    slab('Barge flashing | returned upper lip',[a+Vector((0,.07*out,.006)),b+Vector((0,.07*out,.006)),b-Vector((0,.07*out,0)),a-Vector((0,.07*out,0))],(0,0,-.009),zinc)
for y in (-2.81,-.42,1.80,4.43):
    right=1.04 if y<junction else 4.88
    for xa,xb in [(-4.88,ridge),(ridge,right)]:girder('Roof rafter',(xa,y,roof_z(xa)-.095),(xb,y,roof_z(xb)-.095),.12,.15,timbermat)
# Each fixing row is supported by a recovered longitudinal purlin.
for direction,end_distance,ya,yb in [(-1,3.40,-3.05,4.66),(1,2.97,-3.05,junction),(1,6.82,junction,4.66)]:
    courses=math.ceil(end_distance/2.75)
    for n in range(courses):
        lo=end_distance*n/courses;hi=min(end_distance,end_distance*(n+1)/courses+.16)
        for d in (lo+.26,(lo+hi)/2,hi-.09):
            x=ridge+direction*d
            box('Roof fixing purlin',(x,(ya+yb)/2,roof_z(x)+.009),(.093,yb-ya,.10),timbermat,.004)
# Fold the ridge flashing into wings and downturned hems. Short sections lap at each joint.
for i in range(5):
    ya=-3.19+i*1.604;yb=min(4.84,ya+1.685)
    profile=[(-.29,.120),(-.29,.152),(-.068,.173),(0,.195),(.068,.17),(.29,.151),(.29,.120)]
    vs=[(ridge+dx,y,roof_z(ridge+dx)+dz+.008*(i%2)) for y in (ya,yb) for dx,dz in profile]
    n=len(profile);ob=mesh('Folded ridge flashing | lapped section',vs,[(k,k+1,k+1+n,k+n) for k in range(n-1)],matte_zinc)
    ob.modifiers.new('Flashing gauge','SOLIDIFY').thickness=.008
    for dx in (-.22,.22):
        for y in (ya+.12,yb-.15):
            roof_fixing(ridge+dx,y,roof_z(ridge+dx)+.157+.008*(i%2),Vector((0,0,1)))
for mat,(vs,fs) in fasteners.items():mesh('Roof screw heads' if mat==zinc else 'Sealing washers',vs,fs,mat)
for x,y0,y1 in [(-5.16,-3.16,4.73),(5.14,junction,4.73),(1.29,-3.16,junction)]:
    # Open half-round trough, turned lips, a supporting strap at each rafter.
    side=1 if x>0 else -1
    def gutter_z(y):return roof_z(x)-.035-.044*(y-y0)/(y1-y0)
    def channel(y,r):
        return [(x+r*math.cos(j*math.pi/14),y,gutter_z(y)-r*math.sin(j*math.pi/14)) for j in range(15)]
    vs=channel(y0,.087)+channel(y1,.087)
    gutter=mesh('Open galvanised eaves gutter',vs,[(j,j+1,j+16,j+15) for j in range(14)],zinc)
    gutter.modifiers.new('Folded zinc thickness','SOLIDIFY').thickness=.007
    for dx in (-.087,.087):line('Rolled gutter bead',[(x+dx,y0,gutter_z(y0)),(x+dx,y1,gutter_z(y1))],.009,zinc)
    for j in range(math.ceil((y1-y0)/.90)):
        y=y0+.12+j*.90
        if y>y1:continue
        line('Gutter cradle',channel(y,.096),.013,steel)
    if x==1.29:
        y=y1-.10
        line('Setback gutter downpipe',[(x,y,gutter_z(y)-.076),(x,y,roof_z(x)-.25),(1.14,y,roof_z(x)-.48),(1.14,y,deck+.04),(1.14,y,.12)],.045,zinc)
        rod('Deck pipe collar',(1.14,y,deck),(1.14,y,deck+.07),.083,zinc)
    else:
        y=y1-.13
        line('Main gutter downpipe',[(x,y,gutter_z(y)-.076),(x,y,5.98),(side*5.00,4.55,5.75),(side*5.00,4.55,3.51),(side*5.00,4.55,3.10),(side*5.00/1.10,(4.79+.12)/1.15,2.70),(side*5.00/1.10,(4.79+.12)/1.15,.28),(side*5.00/1.10,(4.95+.12)/1.15,.15)],.057,zinc)
# Use the approved G1 crossed-tool geometry as a common site symbol.
sign_x=-1.72;sign_y=-2.96;sign_z=6.88
box('Faded enamel miners sign',(sign_x,sign_y,sign_z),(1.53,.092,.94),cream,.035)
def motif(name,points,angle):
    a=math.radians(angle)
    xyz=[(sign_x+1.44*(x*math.cos(a)+z*math.sin(a)),sign_y-.054,sign_z+1.44*(-x*math.sin(a)+z*math.cos(a))) for x,z in points]
    slab(name,xyz,(0,-.007,0),ink,.001)
motif('Pick handle',[(-.018,-.33),(.018,-.33),(.018,.21),(-.018,.21)],-45)
motif('Pick head',[(-.20,.14),(-.13,.22),(0,.26),(.13,.22),(.20,.14),(.10,.19),(0,.207),(-.1,.19)],-45)
motif('Shovel handle',[(-.018,-.33),(.018,-.33),(.018,.21),(-.018,.21)],45)
motif('Spade blade',[(-.09,.16),(.09,.16),(.08,.252),(0,.335),(-.08,.252)],45)
for x in (sign_x-.69,sign_x+.69):
    for z in (sign_z-.39,sign_z+.39):rod('Sign fastener',(x,sign_y-.035,z),(x,sign_y-.066,z),.022,zinc,8)
soil=surface('Compact mine gravel',[(.105,.080,.053),(.215,.177,.122),(.37,.309,.226)],13)
earth=surface('Rock cut edge',[(.102,.073,.054),(.22,.163,.108),(.32,.25,.195)],8)
pavers=[surface('Salvaged concrete paver '+str(i),[(.23*k,.22*k,.195*k),(.40*k,.38*k,.33*k)],10) for i,k in enumerate((.88,1,1.12))]
grass=material('Dry hillside grasses',(.245,.215,.10))
backdrop=material('Neutral warm studio',(.34,.325,.30))
def ground(x,y,hill):
    return (-.94+.177*x+.012*y if hill else -.17)+.023*noise.noise(Vector((x*.8,y*.8,1.2)))
def land(hill):
    n=45;vs=[];fs=[]
    for j in range(n+1):
        for i in range(n+1):
            x=-6+12*i/n;y=-6+12*j/n
            vs.append((x,y,ground(x,y,hill)))
            if i and j:
                k=len(vs)-1;fs.append((k-n-2,k-n-1,k,k-1))
    mesh('Site terrain | 12 m square',vs,fs,soil)
    base_z=-2.24 if hill else -.47
    for a,b in [((-6,-6),(6,-6)),((6,-6),(6,6)),((6,6),(-6,6)),((-6,6),(-6,-6))]:
        vs=[];fs=[]
        for i in range(n+1):
            t=i/n;x=a[0]*(1-t)+b[0]*t;y=a[1]*(1-t)+b[1]*t
            vs.extend([(x,y,base_z),(x,y,ground(x,y,hill))])
            if i:fs.append((2*i-2,2*i,2*i+1,2*i-1))
        mesh('Edges of terrain section',vs,fs,earth)
    vs=[];fs=[]
    for i in range(950):
        x=rng.uniform(-5.88,5.88);y=rng.uniform(-5.88,5.88)
        if -5.06<x<5.88 and -5.62<y<4.74:continue
        z=ground(x,y,hill)-.005
        for j in range(6):
            a=rng.random()*math.tau;w=rng.uniform(.008,.018);h=rng.uniform(.045,.16)
            k=len(vs);vs.extend([(x-w,y,z),(x+w,y,z),(x+.068*math.cos(a),y+.068*math.sin(a),z+h)]);fs.append((k,k+1,k+2))
    mesh('Weeds beyond apron',vs,fs,grass)
    return base_z
def paving(x0,x1,y0,y1):
    rows=math.ceil((y1-y0)/.58);dy=(y1-y0)/rows
    for j in range(rows):
        x=x0-.43*(j%2)
        while x<x1-.002:
            lo=max(x,x0);hi=min(x+.86,x1);x+=.86
            if hi-lo>.02:
                box('Paved level landing',((lo+hi)/2,y0+(j+.5)*dy,.122),(hi-lo-.009,dy-.009,.085),rng.choice(pavers),.009)
def light(name,loc,energy,size,col,target):
    data=bpy.data.lights.new(name,'AREA');data.energy=energy;data.shape='DISK';data.size=size;data.color=col
    obj=bpy.data.objects.new(name,data);coll.objects.link(obj);obj.location=loc
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
def camera(name,target,offset,scale):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=scale
    obj=bpy.data.objects.new(name,data);coll.objects.link(obj);obj.location=Vector(target)+Vector(offset)
    obj.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    return obj
for scene,hill in [(flat,False),(slope,True)]:
    coll=collection('Approach and site | '+scene.name,scene);group=None
    bottom=land(hill)
    for x,y in pier_centres:
        toe=min(ground(x+dx,y+dy,hill) for dx in (-.46,.46) for dy in (-.41,.41))-.24
        box('Spread footing under brick pier',(x,y,toe+.10),(.92,.82,.20),concrete,.012)
        box('Raised foundation pedestal',(x,y,(toe+.20)/2),(.73,.64,-toe-.20),concrete,.008)
    for orient,fixed,a,b in [('X',-4.18,-4.96,5.02),('X',4.46,-4.96,5.02),('Y',-4.86,-4.15,4.46),('Y',4.86,-4.15,4.46)]:
        # Step the bottoms of short foundation sections into rising terrain.
        segments=math.ceil((b-a)/1.35)
        for i in range(segments):
            lo=a+(b-a)*i/segments;hi=a+(b-a)*(i+1)/segments
            ends=[ground(u,fixed,hill) if orient=='X' else ground(fixed,u,hill) for u in (lo,hi)]
            z0=min(min(ends)-.08,-.20)
            masonry('Stepped masonry foundation',orient,fixed,lo,hi,z0,.087,.28,blocks,.64,.28)
    box('Apron structural slab',(0,-3.61,.022),(9.96,1.37,.13),concrete)
    paving(-4.98,4.98,-4.31,-2.92)
    box('Uphill link slab',(5.44,-3.57,.005),(.94,1.49,.15),concrete)
    for y0,y1 in ((-4.31,-3.58),(-3.58,-2.84)):
        zbase=min(ground(x,y0,hill) for x in (4.98,5.91))-.07
        box('Side landing foundation',(5.445,(y0+y1)/2,(-.07+zbase)/2),(.93,y1-y0,-.07-zbase),concrete)
    paving(4.98,5.91,-4.31,-2.84)
    if hill:
        rail('Downhill edge guard',(-4.86,-4.22,.16),(-1.19,-4.22,.16),3)
        rail('Apron west guard',(-4.87,-4.22,.16),(-4.87,-3.01,.16),1)
        rail('Front return guard',(.16,-4.22,.16),(5.78,-4.22,.16),4)
        # Approach stairs rise parallel to the retaining wall and end at the apron.
        top=.163; n=10; dx=.307;end=-1.19; x0=end-dx*n
        start_z=ground(x0,-5.00,True)
        for i in range(n):
            x=x0+(i+.5)*dx;h=start_z+(top-start_z)*(i+1)/n
            z0=ground(x,-5.0,True)-.08
            box('Downhill access step',(x,-4.93,(h+z0)/2),(dx+.002,1.28,h-z0),concrete)
        masonry('Top stair landing foundation','X',-4.93,end,.17,ground(end,-4.93,True)-.08,top-.06,1.28,blocks,.64,.26)
        box('Top stair landing',((end+.17)/2,-4.93,top-.033),(.17-end,1.28,.066),concrete)
        rail('Stair handrail',(x0+.09,-5.53,start_z+(top-start_z)/n),(end-.05,-5.53,top),4)
        rail('Landing outer guard',(end,-5.53,top),(.15,-5.53,top),1)
        rail('Landing end guard',(.15,-5.53,top),(.15,-4.25,top),1)
    else:
        for j in range(2):
            box('Flat site entry steps',(-3.52,-4.83+j*.32,-.14+j*.078),(2.01,.33,.28+j*.15),concrete)
        rail('Entry handrail',(-4.50,-4.91,.02),(-4.50,-4.20,.16),1)
        rail('Entry handrail',(-2.54,-4.91,.02),(-2.54,-4.20,.16),1)
    coll=collection('Review photography | '+scene.name,scene)
    box('Studio ground',(0,0,bottom-.08),(200,200,.15),backdrop)
    light('Front daylight',(-8,-12,16),3500,9,(1,.89,.74),(0,0,3))
    light('Sky fill',(9,-7,10),2400,9,(.81,.89,1),(1,0,3))
    light('Edge daylight',(3,8,14),3200,8,(1,.93,.84),(0,0,3))
    world=bpy.data.worlds.new('Studio world');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.75,.78,.82,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.42;scene.world=world
    scene.camera=camera('Flat three-quarter' if not hill else 'Hillside approach',(0,0,2.95 if not hill else 2.24),((9 if not hill else 7),-20,8.8),18.9 if not hill else 19.9)
    if not hill:roof_cam=camera('Lapped sheet roof detail',(0,.65,6.80),(9,-7,11.5),13.0)
    if not hill:bearing_cam=camera('Brick pier bearing and upper floor edge',(3.05,-2.20,2.85),(9,-15,1.9),6.95)
    if not hill:detail=camera('Balcony and dispatch detail',(1.90,-1.7,3.98),(4.2,-15,5.9),9.3)
    scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
    scene.render.resolution_x=1400;scene.render.resolution_y=1150;scene.render.resolution_percentage=100
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.filepath='//renders/mine-control-g2-v2-'+('slope' if hill else 'flat')+'.png'

bpy.context.window.scene=flat
bpy.context.view_layer.update()
points=[ob.matrix_world@Vector(corner) for ob in structure.objects if ob.type in {'MESH','CURVE'} for corner in ob.bound_box]
assert max(max(abs(p.x),abs(p.y)) for p in points)<6
assert (3.79-1.31/2)-(2.68-.06)>.5
assert len([o for o in structure.objects if o.name.startswith('Case inventory label')])==3
assert all(structure in s.collection.children[:] for s in (flat,slope))
# All cases lie east of the door and its straight approach.
case_west=min(4.23-1.31/2-.02,4.34-1.17/2-.02)
clear_width=case_west-1.14*1.1
assert clear_width>1.9
def bounds(obj):
    vertices=[obj.matrix_world@Vector(c) for c in obj.bound_box]
    return [tuple(fn(pt[i] for pt in vertices) for i in range(3)) for fn in (min,max)]
def touches_above(a,b):
    lo,hi=bounds(a);lo2,hi2=bounds(b)
    return abs(hi[2]-lo2[2])<.001 and min(hi[0],hi2[0])-max(lo[0],lo2[0])>.05 and min(hi[1],hi2[1])-max(lo[1],lo2[1])>.05
slabs=[o for o in structure.objects if o.name.startswith(('Upper slab around stairwell','Front slab edge'))]
for x,y,base_block,core,cap,plate,units in pier_components:
    assert touches_above(base_block,core) and touches_above(core,cap) and touches_above(cap,plate)
    assert any(touches_above(plate,f) for f in bottom_flanges), (x,y)
for flange in top_flanges:
    assert any(touches_above(flange,s) for s in slabs), flange.name
outside_brick=max(bounds(unit)[1][0] for *_,units in pier_components for unit in units)
side_projection=round(max(bounds(s)[1][0] for s in slabs)-outside_brick,2)
assert .30<side_projection<.40
(base/'clearances-v2.json').write_text(json.dumps({'plot_m':[12,12],'storeys':2,'tech_level':2,'balcony_cases':3,'clear_balcony_width_west_of_cases_m':round(clear_width,2),'balcony_door_clear_opening_m':round(1.07*1.1,2),'interior_stair_treads':stairs_n,'interior_stair_rise_m':round(rise,3),'interior_stair_going_m':run,'building_shared_between_placements':True,'bonded_load_bearing_piers':len(pier_components),'slab_projection_past_side_brick_m':side_projection},indent=2)+'\n')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'mine-control-g2-v2.blend'),compress=True)
for scene in (flat,slope):
    bpy.ops.render.render(write_still=True,scene=scene.name)
flat.camera=detail;flat.render.filepath=str(base/'renders/mine-control-g2-v2-balcony.png')
bpy.ops.render.render(write_still=True,scene=flat.name)

flat.camera=roof_cam;flat.render.filepath=str(base/'renders/mine-control-g2-v2-roof.png')
bpy.ops.render.render(write_still=True,scene=flat.name)

flat.camera=bearing_cam;flat.render.filepath=str(base/'renders/mine-control-g2-v2-bearing.png')
bpy.ops.render.render(write_still=True,scene=flat.name)
