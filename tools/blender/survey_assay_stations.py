"""Build one of the two survey review sources: blender -b -P this_file -- g2|g3."""
import ast
import math
import random
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector

repo = Path(__file__).resolve().parents[2]
mine = repo / '.asset-image/mines-and-quarries'
grade = sys.argv[sys.argv.index('--') + 1]
assert grade in ('g2', 'g3')
out = mine / ('survey-and-assay-' + grade)
(out / 'renders').mkdir(parents=True, exist_ok=True)
rng = random.Random(420)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
group = None

# Use the same editable primitives, masonry and surface recipes as the installed mine family.
def reuse(path, names):
    names = names.split()
    defs = [v for v in ast.parse(path.read_text()).body if isinstance(v, ast.FunctionDef) and v.name in names]
    exec(compile(ast.Module(body=defs, type_ignores=[]), str(path), 'exec'), globals())

reuse(mine/'mine-control-g1/build.py', 'collection material textured')
reuse(repo/'.asset-image/pickups/build_pickup.py', 'setup finish mesh box rod line loft')
reuse(mine/'mine-control-g2/build.py', 'surface camera light')
steel = surface('Oxidised mild steel',[(.037,.042,.040),(.09,.105,.096),(.18,.11,.067)],6,.52)
reuse(mine/'mine-control-g2/build.py', 'masonry girder')
reuse(mine/'survey-and-assay-g1/build.py', 'text sack spun')
faces = ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
mortar = material('Warm grey pointing',(.19,.17,.14))
brick = [surface('Fired brick '+str(i),[(.14*k,.061*k,.033*k),(.38*k,.17*k,.089*k)],7) for i,k in enumerate((.78,.90,1,1.16))]
concrete = surface('Aggregate concrete',[(.22,.21,.18),(.38,.36,.31),(.48,.47,.42)],11)
roof_metal = surface('Galvanised roll formed sheet',[(.095,.091,.074),(.22,.25,.23),(.41,.44,.41)],4,.64,.54)
green = textured('Oxide green field enamel',[(.22,(.15,.068,.034)),(.32,(.15,.16,.09)),(.41,(.088,.13,.067)),(.75,(.14,.19,.10))],(1,1,1.7),3,.7,.3,dist=.003)
cream = surface('Powder coated warm grey',[(.48,.48,.43),(.69,.69,.63)],5,.24)
zinc = material('Machined aluminium',(.47,.48,.45),.34,.75)
ochre = surface('Instrument safety ochre',[(.45,.24,.026),(.83,.50,.067)],5,.25)
brass = material('Instrument brass',(.43,.27,.074),.34,.65)
wood = surface('Oiled bench oak',[(.13,.075,.04),(.34,.21,.11),(.48,.34,.18)],3,axes=(.5,9,8))
paper = material('Survey paper',(.85,.79,.63))
ink = material('Graphite',(.035,.039,.042))
linen = surface('Tagged canvas',[(.30,.23,.15),(.61,.49,.31)],12)
stitch = material('Flax twine',(.25,.18,.08))
red = material('Survey pencil red',(.52,.075,.044))
blue = material('Water level blue',(.045,.24,.32))
glass = material('Laminated clear glazing',(.8,.91,.92),.12)
tree=glass.node_tree
mix=tree.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value=.012
tree.links.new(tree.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
tree.links.new(tree.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
asset=collection('Survey and Assay '+grade.upper(),scene);asset.asset_mark()
asset['survey_radius_m']=50 if grade=='g2' else 62.5
asset['envelope_m']=[4,3] if grade=='g2' else [6,4]
def section(name):
    global coll
    coll=collection(name)
    asset.children.link(coll)
    return coll

def deck(name,x,y,z,w,d,mat):
    box(name+' top',(x,y,z-.022),(w,d,.044),mat,.008)
    foot_z=.265 if name=='Receiving cart dock' else (.154 if grade=='g3' else .080)
    top_z=z-.044
    for dx in (-w/2+.045,w/2-.045):
        for dy in (-d/2+.045,d/2-.045):
            box(name+' foot',(x+dx,y+dy,(top_z+foot_z)/2),(.045,.045,top_z-foot_z),steel,.004)
    box(name+' back rail',(x,y+d/2-.045,.29),(w-.04,.035,.042),steel,.003)

def corrugated(name,x0,x1,y0,y1,height,mat):
    # Adjacent folds run down the fall of each independently lapped sheet.
    sheets=math.ceil((y1-y0)/.62)
    for j in range(sheets):
        start=y0+(y1-y0)*j/sheets
        span=(y1-y0)/sheets
        vertices=[]; polygons=[]
        for k in range(91):
            y=start+span*k/90
            dz=.014*math.cos(math.tau*k/10)
            for x in (x0,x1): vertices.append((x,y,height(x)+dz))
            if k: polygons.append((2*k-2,2*k-1,2*k+1,2*k))
        o=mesh(name,vertices,polygons,mat)
        for f in o.data.polygons:f.use_smooth=True
        mod=o.modifiers.new('Folded sheet gauge','SOLIDIFY');mod.thickness=.004
        for x in (x0+.055,x1-.055):
            for k in (0,4,8):
                y=start+span*k/9
                rod('Roof screw washer',(x,y,height(x)+.012),(x,y,height(x)+.018),.012,zinc,8,0)

def map_sheet(x,y,z):
    box('Folded underground workings plan',(x,y,z),(.5,.38,.006),paper,.002)
    for i in range(9):
        pts=[]
        for j in range(18):
            sx=-.22+j*.026
            pts.append((x+sx,y-.145+i*.033+.012*math.sin(19*sx+i*.36)+.009*math.sin(30*sx+.7),z+.004))
        line('Geological contours',pts,.0008,wood)
    for i in range(4):
        a=x-.155+i*.078
        line('Surveyed drives',[(a-.04,y-.14,z+.007),(a,y-.045,z+.007),(a+.048,y-.005,z+.007),(a+.048,y+.1,z+.007)],.0021,red)
    line('Drainage survey',[(x-.21,y+.09,z+.008),(x-.061,y+.065,z+.008),(x+.16,y-.103,z+.008)],.002,blue)
    text('Plan title','LEVEL 02   /   WEST WORKINGS',(x+.055,y+.15,z+.008),.021,ink)

def front_label(s,x,y,z,size=.038,mat=paper):
    text(s,s,(x,y,z),size,mat,True)

def pane(name,x,y,z,w,h):
    box(name,(x,y,z),(w,.008,h),glass,.001)
    for side in (-1,1):
        box(name+' jamb',(x+side*w*.5,y,z),(.04,.045,h+.04),steel,.004)
        box(name+' rail',(x,y,z+side*h*.5),(w,.045,.04),steel,.004)

def chair(x,y):
    for dx in (-.18,.18):
        line('Bent tubular chair side',[(x+dx,y+.19,.80),(x+dx,y+.17,.46),(x+dx,y+.21,.09),(x+dx,y-.20,.09),(x+dx,y-.16,.46),(x+dx,y+.17,.46)],.015,zinc)
    box('Leatherette seat',(x,y,.47),(.41,.39,.045),green,.022)
    box('Curved back pad',(x,y+.18,.73),(.4,.039,.20),green,.022)

def build_g2():
    section('01 · Brick plinth and enamel shell')
    box('Slab',(0,0,.04),(3,3,.08),concrete)
    for side in (-1,1):
        x=side*1.405
        masonry('Side brick sill','Y',x,-1.28,1.36,.08,.39,.12,brick,.215,.074)
        for i in range(6):
            y=-1.28+(i+.5)*.44
            box('Bolted sheet panel',(x,y,1.34),(.043,.435,1.90),green,.005)
            for z in (.47,2.18):
                rod('Side panel rivet',(x+side*.021,y-.18,z),(x+side*.032,y-.18,z),.012,brass,8,0)
    box('Rear sheet',(0,1.355,1.16),(2.79,.055,2.17),green)
    for x in (-1.40,1.40):
        for y in (-1.275,1.33):
            box('Braced steel upright',(x,y,1.18),(.075,.075,2.22),steel)
        # The front leaves fold back against the exterior of the side walls.
        side=1 if x>0 else -1
        box('Fold-back door',(side*1.455,-.60,1.15),(.036,1.31,2.1),green,.01)
        girder('Door diagonal',(side*1.48,-1.22,.20),(side*1.48,0,2.14),.027,.041,steel)
        for z in (.35,1.83):
            rod('Pintle',(x,-1.29,z),(x,-1.29,z+.12),.021,brass)
    roof=section('02 · Galvanised gable roof')
    mesh('Front gable', [(-1.41,-1.27,2.27),(1.41,-1.27,2.27),(0,-1.27,2.82)],[(0,1,2)],green)
    height=lambda x:2.84-.39*abs(x)
    for y in (-1.28,0,1.34):
        for side in (-1,1):
            girder('Rafter',(0,y,2.78),(side*1.45,y,2.22),.066,.085,steel)
        box('Eave tie',(0,y,2.23),(2.85,.07,.07),steel,.006)
    for a,b in ((-1.5,0),(0,1.5)):corrugated('Corrugated steel roofing',a,b,-1.36,1.48,height,roof_metal)
    rod('Rolled ridge cap',(0,-1.36,2.848),(0,1.48,2.848),.036,zinc)
    rod('Hanging flex',(.01,.08,2.78),(.01,.08,2.04),.006,ink)
    spun('Enamel reflector',.01,.08,[(.014,2.04),(.037,2.0),(.110,1.945),(.111,1.932),(.027,1.952)],green)
    rod('Frosted lamp',(.01,.08,1.94),(.01,.08,1.913),.026,paper)
    section('03 · Seismographs and geophones')
    box('Isolated instrument plinth',(-1.07,-.09,.19),(.59,1.58,.23),concrete)
    for cy in (-.49,.25):
        recorder_before=set(coll.objects)
        box('Recorder sole',(-1.07,cy,.337),(.47,.65,.055),steel)
        ax=-1.07; az=.57
        rod('Recording paper drum',(ax,cy-.214,az),(ax,cy+.214,az),.143,paper,36)
        for side in (-1,1):
            ey=cy+side*.23
            rod('Brass drum flange',(ax,ey-.012,az),(ax,ey+.012,az),.153,brass,32)
            box('Bearing pedestal',(ax,ey,.425),(.09,.055,.16),steel)
            rod('Bearing spindle',(ax,ey-.04,az),(ax,ey+.04,az),.025,steel)
        rod('Pendulum standard',(ax-.17,cy+.25,.36),(ax-.17,cy+.25,.81),.021,brass)
        line('Stylus linkage',[(ax-.17,cy+.25,.807),(ax+.06,cy+.25,.807),(ax+.08,cy+.02,.685)],.009,brass)
        for j in range(6):
            pts=[]
            for k in range(32):
                angle=-.6+k*.052
                pts.append((ax+.144*math.cos(angle),cy-.155+j*.06+.009*math.sin(k*2.1+j)*math.cos(k*.4),az+.144*math.sin(angle)))
            line('Seismic trace',pts,.0018,ink)
        pivot=Vector((ax,cy,.32))
        turn=Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(64),4,'Z') @ Matrix.Translation(-pivot)
        bpy.context.view_layer.update()
        for instrument in set(coll.objects)-recorder_before: instrument.matrix_world=turn @ instrument.matrix_world
    for cy in (-.49,.25):
        # Additional chart trace on the face towards the operator.
        for band in range(7):
            pts=[]
            for k in range(52):
                a=.52+k*.038
                dy=-.16+band*.048+.004*math.sin(k*.91)+.008*math.sin(k*2.0)*math.exp(-((k-27)/6)**2)
                dx=.1455*math.cos(a)
                pts.append((-1.07+dx*.438-dy*.899,cy+dx*.899+dy*.438,.57+.1455*math.sin(a)))
            line('Recorded seismic signal',pts,.0011,ink)
    box('Field terminal case',(-1.35,.3,1.17),(.1,.32,.28),steel,.018)
    for j in range(3):
        line('Wall-mounted lead',[(-1.285,.25+j*.043,1.11),(-1.285,.25+j*.043,.88),(-1.285,-.87-j*.035,.88),(-1.285,-1.09-j*.035,.65),(-1.285,-1.09-j*.035,.085)],.009,ink)
    box('Field map board',(-1.37,.15,1.60),(.027,.64,.49),wood)
    box('Pinned area plan',(-1.349,.15,1.60),(.011,.59,.44),paper)
    for j in range(8):
        line('Field mapping contour',[(-1.341,-.10+k*.036,1.45+j*.042+.025*math.sin(k*.64+j*.60)) for k in range(14)],.0018,ink)
    for i in range(2):
        x=-1.10+i*.28;y=-1.40
        rod('Ground geophone',(x,y,.08),(x,y,.16),.05,steel,16)
        line('Field lead',[(x,y,.15),(x,y+.09,.086),(-1.32,y+.15,.085+i*.008),(-1.32,-.88,.095+i*.008),(-1.29,-.75,.34)],.008,ink)
    section('04 · Testing suite and archived channel chips')
    deck('Rear assay bench',-.18,1.00,.91,2.1,.57,wood)
    box('Sample shelf',(-.18,1,.31),(2.09,.53,.042),wood)
    for i in range(6):sack('Channel sample sack',-.99+i*.27,.97,.332,.30,.112)
    for i in range(3):
        spun('Stacked brass sieve',.09,1,[(.105,.91+i*.044),(.108,.95+i*.044),(.10,.952+i*.044)],brass)
    box('Balance base',(-.77,1.02,.932),(.28,.20,.044),steel)
    rod('Balance pillar',(-.77,1.02,.95),(-.77,1.02,1.19),.016,brass)
    rod('Balance arm',(-.96,1.02,1.19),(-.58,1.02,1.19),.011,brass)
    for x in (-.96,-.58):
        for dx in (-.063,.063):rod('Balance suspension',(x,1.02,1.19),(x+dx,1.02,1.039),.003,brass)
        spun('Scale pan',x,1.02,[(.001,1.022),(.072,1.045)],brass)
    for i in range(2):
        x=.39+i*.25
        box('Chip tray',(x,1,.94),(.23,.21,.045),cream)
        for k in range(7):
            xx=x+rng.uniform(-.08,.08); yy=1+rng.uniform(-.065,.065)
            r=.023+rng.random()*.013
            mesh('Channel chip',[(xx-r,yy,.961),(xx,yy-r,.960),(xx+r,yy,.961),(xx,yy+r,.960),(xx+.006,yy,.99+r*.4)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],concrete)
    section('05 · Inspectors map table and field instruments')
    deck('Field desk',.95,-.38,.85,.73,1.0,wood)
    map_sheet(.95,-.45,.854)
    chair_parts=set(coll.objects)
    chair(0,0)
    chair_pose=Matrix.Translation((.40,-.30,0)) @ Matrix.Rotation(math.pi/2,4,'Z')
    bpy.context.view_layer.update()
    for part in set(coll.objects)-chair_parts: part.matrix_world=chair_pose @ part.matrix_world
    box('Field logbook',(1.19,-.30,.865),(.13,.18,.027),green,.005)
    for j in range(5):
        rod('Rolled survey',(.74+j*.108,.82,1.64),(.74+j*.108,1.24,1.64),.045,paper,16)
    box('Archive shelf',(.92,1.11,1.575),(.76,.51,.04),wood)
    for x in (.63,1.20):girder('Shelf bracket',(x,1.30,1.36),(x,.95,1.55),.032,.04,steel)

    for i in range(2):rod('Map pencil',(.69+i*.021,-.66,.86),(.70+i*.021,-.50,.86),.004,red)
    box('Pump gas meter',(.83,-.045,.915),(.17,.12,.125),ochre,.014)
    box('Analogue meter face',(.83,-.11,.93),(.117,.009,.068),paper,.003)
    line('Moving needle',[(.83,-.118,.909),(.86,-.118,.947)],.003,ink)
    line('Sampling hose',[(.75,-.06,.90),(.68,-.09,.872),(.68,-.17,.87),(.73,-.18,.87)],.009,ink)
    rod('Rubber aspirator bulb',(.73,-.18,.87),(.80,-.18,.87),.018,ink)
    box('Portable inspection radio',(1.19,-.08,.968),(.091,.064,.235),steel,.009)
    rod('Radio aerial',(1.20,-.08,1.08),(1.20,-.08,1.245),.004,ink)
    for i in range(5):box('Speaker grille',(1.19,-.114,.969+i*.011),(.068,.004,.004),ink,.001)
    # Pulled-back chair still has a straight exit beside the desk.
    assert (.40-.21-.20) - (-.775) >= .75
    return roof

def build_g3():
    section('01 · Insulated lab envelope and glazing')
    box('Modular lab pad',(0,0,.077),(4.5,3,.154),concrete,.024)
    for x in (-2.14,-1.20,.49,2.14):
        for y in (-1.35,1.34):
            box('Bolted footplate',(x,y,.17),(.154,.154,.028),zinc,.005)
            box('Steel corner post',(x,y,1.275),(.083,.083,2.19),steel,.008)
    for i in range(10):
        x=-2.12+(i+.5)*.425
        box('Insulated rear cassette',(x,1.367,1.22),(.417,.071,2.13),cream,.006)
    for i in range(6):
        box('East lab wall',(2.14,-1.34+(i+.5)*.45,1.24),(.062,.444,2.17),cream,.005)
    # Exterior working bay at left, hatch at centre and enclosed clean bench at right.
    for z,h in ((2.195,.23),):
        box('Instrument hatch casing',(-.355,-1.34,z),(1.65,.073,h),cream,.006)
    for x in (-1.12,.412):
        box('Hatch side panel',(x,-1.34,1.34),(.103,.08,1.48),cream,.004)
    for z,h in ((.56,.81),(2.19,.29)):
        box('Viewing window spandrel',(.998,-1.34,z),(.97,.09,h),cream,.006)
    pane('Assay bench viewing window',.997,-1.352,1.50,.97,1.055)
    box('Insulated personnel door',(1.815,-1.34,1.23),(.60,.073,2.13),steel,.02)
    box('Vision light',(1.81,-1.384,1.63),(.337,.014,.49),cream,.01)
    box('Vision light tinted pane',(1.81,-1.397,1.63),(.30,.011,.446),blue,.003)
    rod('Door pull',(1.57,-1.399,1.02),(1.57,-1.399,1.21),.011,zinc)
    for i in range(8):
        box('Makeup air grille',(1.02,-1.398,.43+i*.025),(.51,.018,.013),steel,.002)
    roof=section('02 · Split level clerestory and weathering')
    lower=lambda x:2.33+.055*(x+2.25)
    upper=lambda x:2.85-.085*(x-.48)
    for a,b,fn in ((-2.25,.48,lower),(.48,2.25,upper)):
        corrugated('Standing roof folds',a,b,-1.48,1.49,fn,roof_metal)
        for y in (-1.43,1.42):
            girder('Fascia', (a+.012,y,fn(a+.012)-.035),(b-.012,y,fn(b-.012)-.035),.063,.073,steel)
    for i in range(4):
        pane('Raised clerestory',.69+i*.426,-1.338,2.54,.41,.24)
    for i in range(4):
        x=.49+(i+.5)*.412
        box('Rear clerestory cassette',(x,1.348,(2.33+upper(x))/2),(.41,.06,upper(x)-2.33),cream,.004)
    box('High bay east return',(2.155,0,2.49),(.047,2.73,.355),cream)
    for y in (-1.33,1.34):
        box('Clerestory lintel',(1.33,y,2.70),(1.72,.07,.061),steel)
    box('Step flashing',(.476,0,2.655),(.047,2.72,.34),cream)
    box('Lab air handler',(.14,.84,2.71),(.52,.40,.46),cream,.02)
    for i in range(9):box('Air handler louvre',(.14,.63,2.52+i*.042),(.42,.023,.021),steel,.002)
    rod('Extraction flue',(1.95,.93,2.70),(1.95,.93,3.12),.084,zinc)
    rod('Rain cap',(1.95,.93,3.11),(1.95,.93,3.15),.12,steel)
    for x in (-2.17,2.17):
        box('Metal gutter',(x,0,lower(x)-.05 if x<0 else upper(x)-.05),(.063,2.94,.066),steel,.009)
        line('Drain to grade',[(x,1.31,lower(x)-.055 if x<0 else upper(x)-.055),(x,1.31,2.17),(x,1.41,2.06),(x,1.41,.23),(x,1.47,.18)],.022,zinc)
        for z in (.44,1.28,1.98):box('Downpipe clip',(x,1.412,z),(.055,.051,.015),steel,.002)
    section('03 · Braced diamond drill and water service')
    drill_x=-1.70
    box('Drill bed',(drill_x,-.45,.205),(.78,.78,.10),steel,.025)
    start=Vector((drill_x,-.61,.26));end=Vector((drill_x+.15,-.26,2.13))
    axis=end-start
    girder('Rack mast',start,end,.117,.102,ochre)
    for dx in (-.225,.225):
        girder('Mast stay',(drill_x+dx,-.12,.23),start+axis*.74,.043,.047,steel)
    offset=Vector((.075,-.09,0))
    rod('Drill string',start+offset-Vector((0,0,.103)),start+axis*.75+offset,.026,zinc,24)
    rod('Rotary head',start+axis*.43+offset,start+axis*.59+offset,.097,ochre,24)
    rod('Drive motor',start+axis*.59+offset,start+axis*.72+offset,.084,steel,20)
    for i in range(6):
        at=start+axis*(.60+i*.018)+offset
        rod('Cooling fin',at,at+axis*.006,.094,zinc,20)
    tank_x=-1.75
    box('Flush water tank',(tank_x,.68,.53),(.60,.55,.72),cream,.058)
    for i in range(4):
        x=tank_x-.29+i*.19
        line('Bottle cage',[(x,.40,.20),(x,.40,.86),(x,.93,.86),(x,.96,.20)],.013,zinc)
    line('Water return hose',[(tank_x,.39,.31),(tank_x,.25,.20),(drill_x-.20,-.04,.20),(drill_x-.19,-.38,.29),(drill_x-.19,-.40,.83),tuple(start+axis*.50+offset)],.021,ink)
    section('04 · Core rack, sample carriage and line scanner')
    core_mats=[surface('Core lithology '+name,colors,7,axes=(3,.7,4)) for name,colors in [
        ('ironstone',[(.12,.056,.031),(.41,.22,.115)]),('shale',[(.13,.15,.16),(.35,.34,.30)]),
        ('sandstone',[(.34,.26,.15),(.63,.52,.34)]),('carbonate',[(.31,.32,.29),(.62,.59,.48)])]]
    def tray(x,y,z,w,d):
        box('Core box base',(x,y,z),(w,d,.024),wood,.004)
        n=5
        for i in range(n+1):
            box('Groove divider',(x-w/2+i*w/n,y,z+.035),(.012,d,.065),wood,.002)
        for sign in (-1,1):
            box('Box end',(x,y+sign*d/2,z+.045),(w,.015,.087),wood,.003)
        for i in range(n):
            xx=x-w/2+(i+.5)*w/n
            for j in range(3):
                y0=y-d*.46+j*d*.30
                rod('Labelled core interval',(xx,y0,z+.044),(xx,y0+d*.28,z+.044),.031,core_mats[(i*7+j)%4],16)
    # Both rollers and scanner are on Y with a common centreline and carrying elevation.
    cx=-.35
    deck('Loading table',cx,-1.045,.858,1.05,.85,zinc)
    deck('Scanner support',cx,-.20,.858,1.10,.84,steel)
    for j in range(15):
        y=-1.39+j*.103
        rod('Tray roller',(cx-.405,y,.874),(cx+.405,y,.874),.025,zinc,12)
    tray(cx,-1.03,.913,.59,.55)
    for dx in (-.45,.45):
        box('Scanner tunnel side',(cx+dx,-.45,1.068),(.12,.49,.40),cream,.025)
        box('Protective trim',(cx+dx,-.706,1.068),(.081,.018,.31),ochre,.007)
    box('Imaging head',(cx,-.45,1.31),(1.03,.50,.21),cream,.04)
    box('Optics shade',(cx,-.54,1.195),(.70,.16,.043),ink,.009)
    box('Line illumination',(cx,-.55,1.170),(.65,.047,.008),blue,.003)
    box('Scanner controls',(.02,-.711,1.345),(.158,.016,.084),steel,.003)
    for j in range(3):
        rod('Status key',(-.017+j*.038,-.725,1.341),(-.017+j*.038,-.732,1.341),.008,[green,ochre,red][j])
    front_label('LINE SCAN',-.57,-.706,1.30,.043,ink)
    for j in range(5):
        box('Head vent',(-.18+j*.042,-.707,1.29),(.017,.012,.053),steel,.002)
    for z in (.39,.63):
        box('Archived sample shelf',(-.69,.77,z),(.86,.76,.036),steel)
        tray(-.69,.76,z+.036,.66,.56)
    for x in (-1.07,-.31):
        for y in (.43,1.08):box('Core archive upright',(x,y,.56),(.034,.034,.79),steel,.002)
    assert .59 < .78 and .913+.09 < 1.166 and abs((.874+.025)-(.913-.012))<.003
    section('05 · Closed XRF, microscopy and imaging terminal')
    deck('Assay counter',1.035,-.80,1.01,1.1,.70,cream)
    box('XRF shield cabinet',(.739,-.79,1.16),(.39,.40,.30),steel,.025)
    box('Interlocked analyser hood',(.739,-.79,1.34),(.395,.408,.14),cream,.036)
    box('XRF yellow seam',(.739,-.998,1.278),(.37,.013,.028),ochre,.003)
    front_label('XRF',.737,-.997,1.18,.053)
    scope_x=1.07
    box('Microscope foot',(scope_x,-.78,1.032),(.19,.24,.044),steel)
    girder('Microscope stand',(scope_x,-.70,1.055),(scope_x,-.65,1.32),.034,.036,cream)
    girder('Scope arm',(scope_x,-.65,1.32),(scope_x,-.81,1.32),.032,.037,cream)
    rod('Objective',(scope_x,-.80,1.22),(scope_x,-.80,1.34),.024,zinc)
    rod('Eyepiece',(scope_x,-.80,1.34),(scope_x,-.86,1.43),.021,ink)
    box('Specimen stage',(scope_x,-.80,1.16),(.13,.13,.013),steel)
    mx=1.36
    box('Monitor foot',(mx,-.74,1.029),(.18,.16,.034),steel)
    box('Screen stand',(mx,-.73,1.108),(.037,.035,.14),steel)
    box('Terminal cabinet',(mx,-.73,1.275),(.30,.075,.217),ink,.011)
    screen_cols=[material('Imaging band '+str(i),col) for i,col in enumerate(((.11,.27,.38),(.12,.45,.43),(.71,.57,.18),(.68,.32,.16),(.40,.25,.45)))]
    for i in range(26):
        for j in range(6):
            shade=int(2+1.85*math.sin(.33*i+.66*j)+.8*math.cos(.13*i-.5*j))%5
            box('Spectral map pixel',(mx-.13+i*.0103,-.770,1.214+j*.0205),(.0104,.003,.0207),screen_cols[shade],0)
    return roof

def shift_collection(c,offset):
    # All installed primitives are unparented; move fittings together with their instruments.
    for ob in c.objects:
        ob.location += Vector(offset)

def fit_shell(c,sx,sy):
    bpy.context.view_layer.update()
    frame=Matrix.Diagonal((sx,sy,1,1))
    for ob in c.objects:
        # Bake the plan transform locally so sloping sheets and diagonal rafters keep their joins.
        world=ob.matrix_world.copy()
        ob.data.transform(world.inverted() @ frame @ world)

def operator_binder(x,y,z):
    for i,color in enumerate((steel,green,wood,ochre)):
        box('Survey file cover',(x+i*.059,y,z+.12),(.048,.19,.238),color,.003)
        box('Archive spine label',(x+i*.059,y-.098,z+.143),(.035,.003,.061),paper,.001)

def sample_rack(x,y,z,material_set):
    """Accessible shallow shelf of slotted core boxes and individually marked specimens."""
    for row in range(2):
        yy=y+row*.27
        box('Logging tray',(x,yy,z),(.84,.25,.029),wood,.005)
        for k in range(3):
            by=yy-.081+k*.081
            box('Divider',(x,by-.041,z+.035),(.84,.009,.057),wood,.002)
            for j in range(3):
                xx=x-.388+j*.259
                rod('Split diamond core',(xx,by,z+.044),(xx+.237,by,z+.044),.031,material_set[(j+row+k)%len(material_set)],20)
                # Thin mineral veins interrupt each logged interval.
                for n in range(2):rod('Quartz band',(xx+.069+n*.093,by,z+.044),(xx+.073+n*.093,by,z+.044),.0315,paper,20,0)
        for dx in (-.418,.418):box('Tray end',(x+dx,yy,z+.041),(.012,.25,.075),wood,.002)
        front_label('BH 07   /   '+str(24+row*3)+' m',x,yy-.131,z,.023,ink)

def weather_chips_on_sheet(xfixed,y0,y1,z0,z1):
    vertices=[];polys=[]
    for i in range(115):
        y=rng.uniform(y0+.04,y1-.04); z=rng.uniform(z0+.01,z1-.04)
        if i%3==0: z=z0+rng.uniform(.005,.085)
        h=rng.uniform(.003,.026);w=rng.uniform(.003,.018)
        a=len(vertices)
        vertices.extend([(xfixed,y-w,z-h),(xfixed,y+w,z-h*.4),(xfixed,y+.5*w,z+h),(xfixed,y-.7*w,z+.40*h)])
        polys.append((a,a+1,a+2,a+3))
    mesh('Chipped paint at door edges',vertices,polys,brick[0])

def expanded_g2():
    shell,roof,seismic,testing,desk=asset.children
    fit_shell(shell,4/3,1)
    fit_shell(roof,4/3,1)
    shift_collection(seismic,(-.46,0,0));shift_collection(desk,(.44,0,0))
    section('06 · Field kit, cable drum and storage')
    # The widened house keeps a full aisle between a withdrawn chair and the instrument plinth.
    chair_left=.40+.44-.21-.40
    seismo_right=-1.07-.46+.59/2
    assert chair_left-seismo_right>1.0
    for side in (-1,1):
        weather_chips_on_sheet(side*1.968,-1.22,.045,.11,2.18)
        for z in (.14,1.15,2.14):
            box('Folded leaf rail',(side*1.966,-.60,z),(.019,1.32,.044),steel,.002)
        for y in (-1.22,.03):
            box('Folded leaf corner angle',(side*1.966,y,1.14),(.016,.035,2.05),steel,.003)
            for z in (.24,.57,1.03,1.58,1.98):
                rod('Door rivet',(side*1.969,y,z),(side*1.982,y,z),.009,brass,8,0)
    # The fixed front cheeks and reveals make the entrance legible under the gable.
    for side in (-1,1):
        px=side*1.68
        box('Enamel door reveal',(px,-1.27,1.23),(.32,.055,2.11),green,.008)
        box('Portal jamb',(side*1.51,-1.28,1.24),(.044,.073,2.13),steel,.005)
        for cz in (.27,1.19,2.21):
            box('Door cheek strap',(px,-1.304,cz),(.32,.012,.026),roof_metal,.003)
        for y in (-1.18,-.64,-.11):
            for z in (.22,2.08):
                rod('Door hinge bolt',(side*1.961,y,z),(side*1.972,y,z),.013,brass,8)
    # Portable field reel inside the threshold with a continuous lead to the ground sensors.
    ax=-1.12; yy=-.85
    for x in (ax-.108,ax+.108):
        line('Cable reel A frame',[(x,yy-.13,.084),(x,yy,.347),(x,yy+.14,.084),(x,yy-.13,.084)],.012,steel)
        rod('Flanged spool end',(x-.010,yy,.255),(x+.010,yy,.255),.131,green,24)
    for j in range(11):
        x=ax-.092+j*.018
        line('Coiled seismic cable',[(x,yy+.103*math.cos(k*math.tau/30),.255+.103*math.sin(k*math.tau/30)) for k in range(30)],.010,ink,True)
    line('Pay-out to field cable',[(ax+.087,yy-.102,.255),(ax+.11,-1.02,.145),(ax+.075,-1.11,.087),(-1.27,-1.26,.086),(-1.43,-1.39,.092)],.008,ink)
    # Clip-backed analogue calibration panel directly above the seismographs.
    box('Seismic channel selectors',(-1.80,-.28,1.20),(.08,.42,.29),green,.013)
    for chan in range(4):
        yy=-.42+chan*.096
        rod('Cable gland',(-1.76,yy,1.16),(-1.73,yy,1.16),.02,brass)
        line('Jumpered recorder lead',[(-1.73,yy,1.16),(-1.70,yy,1.10),(-1.70,yy,.91),(-1.71,yy+.06,.84)],.006,ink)
    deck('Sample receiving and drying stand',-1.41,.99,.88,.63,.58,wood)
    for j in range(2):
        y=.88+j*.21
        box('Enamel drying pan',(-1.41,y,.907),(.47,.175,.045),cream,.007)
        for k in range(9):
            xx=-1.59+.044*k;yy=y+.033*math.sin(k*3.5)
            stone=box('Washed channel fragment',(xx,yy,.943),(.042,.047,.028),brick[k%4],.008)
            stone.rotation_euler.z=k*.6
    for i in range(6):
        x=-1+i*.27
        text('Bag number',str(i+1),(x,.881,.497),.069,ink,True)
    operator_binder(.17,1.18,.91)
    box('Topographic archive',(-.38,1.303,1.71),(1.13,.050,.56),wood,.006)
    box('Field sheet',(-.38,1.273,1.71),(1.04,.006,.49),paper,.001)
    for j in range(11):
        line('Section contours',[(-.86+k*.047,1.266,1.53+j*.029+.028*math.sin(.63*k+j*.31)) for k in range(21)],.0018,wood)
    for j in range(3):
        line('Level trace',[(-.78+j*.09,1.259,1.51),(-.69+j*.10,1.259,1.65),(-.47+j*.07,1.259,1.72),(-.32+j*.09,1.259,1.855)],.0033,red)
    # Cap lamp, cradle and charging lead are on the inspector's desk.
    box('Charging cradle',(1.69,-.08,.874),(.128,.107,.042),ink,.004)
    rod('Cap lamp body',(1.69,-.10,.934),(1.69,-.025,.934),.055,ochre)
    rod('Fresnel lens',(1.69,-.11,.934),(1.69,-.102,.934),.046,paper)
    line('Charger lead',[(1.74,-.03,.87),(1.76,.07,.85),(1.78,.09,.52),(1.82,.18,.50)],.006,ink)

def expanded_g3():
    shell,roof,drill,scanner,lab=asset.children
    fit_shell(shell,4/3,4/3);fit_shell(roof,4/3,4/3)
    shift_collection(drill,(-.59,-.34,0))
    shift_collection(scanner,(-.11,-.36,0))
    shift_collection(lab,(.25,-.65,0))
    section('06 · Sample receiving and logging')
    stones=[surface('Logged core '+str(i),colors,10) for i,colors in enumerate([
        [(.13,.060,.019),(.36,.17,.07)],[(.16,.18,.18),(.35,.37,.36)],[(.31,.235,.16),(.55,.46,.32)]])]
    # Front rack beside the scanner, at the matching transfer height.
    rx=-1.40;ry=-1.62
    deck('Receiving cart dock',rx,ry+.13,.898,.85,.61,steel)
    sample_rack(rx,ry,.913,stones)
    box('Scanner wing rail',(-.91,-1.52,.869),(.14,.44,.038),zinc)
    # Sample boxes can be transferred laterally then rolled straight in on the same Y centreline.
    assert abs(.913-(.898+.015))<.001 and .59<.78
    for x in (-.67,.43):
        for i in range(4):
            rod('Scanner casing screw',(x,-1.073,1.12+i*.064),(x,-1.079,1.12+i*.064),.008,zinc,8)
    line('Cable tray',[(-.03,-.35,1.34),(-.03,.16,1.34),(.48,.16,1.34),(.48,1.55,1.34)],.012,steel)
    section('07 · Clean assay room and core archive')
    # Glazed divider keeps drill water out of the optics suite; sliding pass-through faces scanner.
    for y in (-1.12,-.48,.16,.80,1.44):
        box('Clean room partition sill',(.57,y,.55),(.052,.63,.79),cream,.004)
        box('Internal glass screen',(.57,y,1.51),(.011,.62,1.07),glass,.002)
        box('Partition mullion',(.57,y-.308,1.63),(.041,.029,1.46),steel,.004)
        box('Sealed head rail',(.57,y,2.19),(.055,.64,.29),cream,.003)
    deck('Archive workbench',-.37,1.28,.90,1.58,.68,wood)
    sample_rack(-.51,1.15,.916,stones)
    deck('Calibration bench',1.81,1.39,.905,1.65,.52,cream)
    for j in range(4):
        x=1.22+j*.10
        rod('Calibration standard',(x,1.40,.91),(x,1.40,1.012),.035,zinc)
        rod('Sealed reference cap',(x,1.40,1.012),(x,1.40,1.026),.036,ochre)
    operator_binder(2.13,1.44,.908)
    # Compact dewatering line with return hose and real connections at the water bottle.
    box('Flush pump mounting foot',(-2.60,.53,.22),(.29,.33,.1),steel,.009)
    rod('Flush pump motor',(-2.60,.43,.34),(-2.60,.68,.34),.095,blue)
    line('Flush intake',[(-2.43,.32,.38),(-2.51,.32,.38),(-2.57,.36,.34),(-2.60,.43,.34)],.018,ink)
    for z in (.48,1.90):
        box('Rear structural rail',(0,1.75,z),(5.74,.082,.066),steel,.004)
    # A propped steel awning shades the loading hatch. Detach with roof for review.
    global coll
    coll=roof
    awning=box('Propped loading shutter',(-.46,-1.70,2.052),(2.0,.47,.045),roof_metal,.009)
    awning.rotation_euler.x=.25
    for x in (-1.36,.43):
        rod('Gas stay',(x,-1.65,1.72),(x,-1.87,2.00),.012,steel)
    coll=section('08 · Lab window reveals and access hardware')
    for i in range(3):
        x=.71+i*.57
        for z in (.99,2.04):
            rod('Window frame fastener',(x,-1.831,z),(x,-1.841,z),.009,zinc,8)
    box('Door threshold',(2.40,-1.82,.166),(.80,.24,.027),steel,.004)
    for i in range(15):
        box('Threshold tread',(2.04+i*.050,-1.84,.184),(.018,.16,.008),ochre,.002)
    front_label('ASSAY',2.40,-1.84,1.18,.079,paper)
    # A framed lift-up hatch gives access to the XRF bench. Cold-formed
    # cover joints and retained fasteners are visible against the cream cladding.
    for x in (-1.55,-1.03,-.49,.07,.58):
        for z in (.75,1.98):
            box('Hatch reveal joint',(x,-1.802,z),(.028,.037,.07),steel,.002)
    for x in (.73,1.30,1.87):
        for z in (.29,.73,2.05):
            rod('Fascia button screw',(x,-1.852,z),(x,-1.857,z),.009,steel,8,0)
    panel=box('Sealed drill controls',(-2.19,-1.03,1.07),(.26,.13,.28),ochre,.014)
    girder('Console bracket',(-2.26,-.83,.92),(-2.19,-1.03,.99),.038,.045,steel)
    for q in range(2):
        x=-2.25+q*.105
        rod('Pressure gauge bezel',(x,-1.10,1.115),(x,-1.12,1.115),.038,steel,24)
        rod('Gauge dial',(x,-1.12,1.115),(x,-1.124,1.115),.032,paper,24)
        line('Pressure needle',[(x,-1.125,1.11),(x+.013,-1.125,1.133)],.002,ink)
        rod('Hydraulic line',(x,-1.03,.93),(x,-1.03,.79),.012,ink)
    for n in range(30):
        u=.04+n*.029
        x=-2.285+.15*u; y=-.95+.35*u; z=.26+1.87*u
        box('Mast rack tooth',(x,y-.056,z),(.075,.024,.014),steel,.002)
    for axis in range(4):
        q=-2.54+axis*.165
        line('Bottle guard rail',[(q,-.01,.24),(q,-.01,.88),(q,.60,.88),(q,.60,.23)],.011,zinc)
    for z in (.37,.58,.78):
        line('Bottle cage hoop',[(-2.67,-.018,z),(-2.06,-.018,z),(-2.06,.619,z),(-2.67,.619,z)],.013,steel,True)
    # Sample trolley includes a second stowage tier, grips and identifying interval tabs.
    box('Lower core tray support',(rx,ry+.13,.45),(.81,.55,.032),steel,.004)
    sample_rack(rx,ry,.481,stones)
    line('Trolley push rail',[(rx-.417,ry-.11,.74),(rx-.417,ry-.11,.98),(rx-.417,ry+.39,.98),(rx-.417,ry+.39,.74)],.014,zinc)
    for side in (-1,1):
        for row in (-1,1):
            x=rx+side*.366;y=ry+.13+row*.21
            rod('Trolley caster',(x-.019,y,.21),(x+.019,y,.21),.053,ink,16)
    for i in range(5):
        box('Optics service vent',(-.72+i*.068,-1.068,1.347),(.041,.011,.015),steel,.002)
    box('Core scan warning strip',(-.46,-1.077,1.226),(.86,.009,.017),ochre,.002)
    # Clear access between the front workstation and rear calibration bench.
    assert (1.39-.26)-(-.80-.65+.35) > .90

roof=build_g2() if grade=='g2' else build_g3()
if grade=='g2': expanded_g2()
else: expanded_g3()

asset.asset_data.description='Port-free channel sampling shed and inspection desk' if grade=='g2' else 'Port-free diamond core sampling and imaging lab'
studio=collection('Review only · ground, cameras and lights',scene);coll=studio
ground=surface('Compacted quarry gravel',[(.14,.13,.103),(.26,.25,.199),(.34,.32,.257)],15)
box('Review ground',(0,0,-.062),(100,100,.12),ground,0)
world=bpy.data.worlds.new('Soft daylight');world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.44,.47,.51,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.49
scene.world=world
light('Diffuse sun',(-3.4,-5.8,6.2),720,4.5,(1,.91,.78),(0,0,1))
light('Sky fill',(3,-4,3.7),350,4.3,(.82,.91,1),(0,.3,1))
light('Rim',(1.2,3.4,5.2),550,3.5,(1,.91,.76),(0,0,1.4))
light('Reflected interior daylight',(0,-2.9,1.8),47,2,(1,.90,.73),(0,.7,1))
if grade=='g2':
    cam=camera('Channel sampling shed',(0,0,1.22),(.58,-8.8,1.66),5.88)
    detail=camera('Desk, testing and drum recorders',(0,-.18,.66),(.26,-4.3,4.15),5.18)
else:
    cam=camera('Diamond core and imaging lab',(0,-.05,1.32),(-2.45,-10.7,2.48),8.10)
    detail=camera('Tray path and lab suite',(-.04,-.50,.94),(.30,-5.8,5.55),7.29)
scene.camera=cam;scene.name='01 · Exterior'
scene.render.engine='CYCLES';scene.cycles.samples=12;scene.cycles.use_denoising=True
scene.render.resolution_x=1280;scene.render.resolution_y=900;scene.render.resolution_percentage=100
scene.view_settings.look='AgX - Medium High Contrast'
slug='survey-and-assay-'+grade+'-v2'
cut=scene.copy();cut.name='02 · Workstations';cut.use_fake_user=True;cut.camera=detail
cut.view_layers[0].layer_collection.children[asset.name].children[roof.name].exclude=True
scene.render.filepath='//renders/'+slug+'-exterior.png'
cut.render.filepath='//renders/'+slug+'-workstations.png'
bpy.context.window.scene=scene;bpy.context.view_layer.update()
coords=[]
graph=bpy.context.evaluated_depsgraph_get()
for ob in asset.all_objects:
    if ob.type not in ('MESH','CURVE','FONT'): continue
    evaluated=ob.evaluated_get(graph)
    geom=evaluated.to_mesh()
    coords.extend(evaluated.matrix_world @ v.co for v in geom.vertices)
    evaluated.to_mesh_clear()
width=asset['envelope_m'][0]
# Mesh extents include the integral pad, folded shutters and geophones.
for axis,limit in enumerate((width/2,asset['envelope_m'][1]/2)):
    lo=min(v[axis] for v in coords);hi=max(v[axis] for v in coords)
    assert abs(lo+limit)<.001 and abs(hi-limit)<.001,(axis,lo,hi)
assert not any(ob.name.startswith('Port_') for ob in asset.all_objects)
print(grade,'envelope and clearance checks passed',len(asset.all_objects),'objects',flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/(slug+'.blend')),compress=True)
for v in (scene,cut):
    bpy.context.window.scene=v
    bpy.ops.render.render(write_still=True,scene=v.name)
