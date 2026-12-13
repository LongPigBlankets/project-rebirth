"""TL5 automated dry store. Dimensions in metres, east/up/south."""
from pathlib import Path
import sys
import numpy as np

project=Path(sys.argv[sys.argv.index('--project')+1])
for lib in ('candidate_kit.py','surface_treatment_shapes.py'):
    file=Path(project,'tools/blender',lib)
    exec(compile(file.read_text(),str(file),'exec'))
import industrial_finishes

steel=paint('SheetGrey')
galv=paint('SatinSteel')
cast=paint('FineConcrete')
black=paint('ForgedIron')
for m,finish in [(steel,'SheetGrey'),(galv,'SatinSteel'),(cast,'FineConcrete'),(black,'ForgedIron')]:
    industrial_finishes.bind(m,project,finish)
ivory=paint('HighbayIvory')
roof=paint('HighbayMembrane')
solar=paint('HighbaySolar')
rubber=paint('HighbayGasket')
orange=paint('WarehouseRack')
kraft=paint('WarehouseKraft')
drum=paint('WarehouseDrum')
for m,ref,rgb,variation in [(ivory,steel,(.810,.745,.602),.045),(roof,cast,(.290,.270,.207),.13),
        (rubber,cast,(.144,.15,.147),.12),(orange,steel,(.79,.34,.082),.060),
        (kraft,cast,(.648,.478,.323),.095),(drum,steel,(.21,.35,.51),.1)]:
    tint_grain(m,ref,rgb,variation)

HIGH_X=5.18
BACK=-7.05
HIGH_FRONT=1.35
HALL_X=4.22
FRONT=5.68
WINDOW=2.73


inspection_glass=paint('HighbayInspectionGlass')


def block(b,n,p,d,m):
    return b.box(n,p,d,m,bevel=.006)


def batch(b,n,parts,m):
    if parts:return boxes(b,n,parts,m)


def span(b,n,p,q,h,w,m):
    if b.lod=='far':b.beam(n,p,q,h,m)
    else:i_beam(b,n,p,q,h,w,m)


def wall(b,name,axis,face,start,end,bottom,top,kind):
    """Cassette skins with a recessed dark joint, split at true building openings."""
    def part(u,y,w,h,d,plane):
        if axis=='x':return ((u,y,plane),(w,h,d))
        return ((plane,y,u),(d,h,w))
    # The dark continuous backing stops light leaking through the panel joints.
    block(b,name+'Liner',*part((start+end)/2,(bottom+top)/2,end-start,top-bottom,.076,face),rubber)
    rows=max(1,round((top-bottom)/.89))
    rowh=(top-bottom)/rows
    bays=max(1,round((end-start)/4.35))
    pitch=(end-start)/bays
    for i in range(rows):
        material=blue if kind=='hall' or (kind=='tower' and i==rows-1 and top>12.4) else ivory
        panels=[part(start+(j+.5)*pitch,bottom+(i+.5)*rowh,pitch-.021,rowh-.022,.107,face) for j in range(bays)]
        batch(b,name+'InsulatedPanel',panels,material)


def roof_sheet(b, name, x0, x1, z0, z1, height, thickness, material):
    """Folded sheet with a top, underside and closed edges."""
    corners = [(x0,z0),(x0,z1),(x1,z1),(x1,z0)]
    top = [(x,height(x,z),z) for x,z in corners]
    bottom = [(x,y-thickness,z) for x,y,z in top]
    faces = [(0,1,2,3),(7,6,5,4)] + [(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)]
    surface(b,name,top+bottom,faces,material)


def drained_roof(b, name, half_width, back, front, crown, edge, outlet, lip):
    """Both roof slopes drain into folded, open gutters along the eaves."""
    for side in (-1,1):
        wall_x = side*half_width
        def roof_height(x,z):
            return crown + (edge-crown)*abs(x)/half_width
        roof_sheet(b,name+'Deck',min(0,wall_x),max(0,wall_x),back,front,roof_height,.055,roof)
        for seam in range(1,int(half_width)):
            x = side*seam
            block(b,name+'MembraneSeam',(x,roof_height(x,0)+.003,(back+front)/2),(.014,.006,front-back),roof)
        end_lip = half_width+.47
        inner, outer = half_width+.065, half_width+.255
        def invert(z):
            return edge-.105+.009*abs(z-outlet)
        def strip(label,u,v,z0,z1,height,material):
            xx = sorted((side*u,side*v))
            roof_sheet(b,name+label,*xx,z0,z1,lambda x,z:height(abs(x),z),.024,material)
        strip('DripEdge',half_width,inner,back,front,
              lambda u,z:edge+(invert(z)-edge)*(u-half_width)/(inner-half_width),steel)
        for z0,z1 in [(back,outlet-.095),(outlet+.095,front)]:
            strip('GutterInvert',inner,outer,z0,z1,lambda u,z:invert(z),galv)
        strip('UpsweptEave',outer,end_lip,back,front,
              lambda u,z:invert(z)+(lip-invert(z))*(u-outer)/(end_lip-outer),steel)
        block(b,name+'Hem',(side*end_lip,lip,(back+front)/2),(.060,.045,front-back+.025),black)
        # The gully opening leads straight into a hopper and rainwater leader.
        cx=side*(inner+outer)/2
        ring=[(side*inner,outlet-.095),(side*inner,outlet+.095),(side*outer,outlet+.095),(side*outer,outlet-.095)]
        neck=[(cx+(x-cx)*.68,outlet+(z-outlet)*.68) for x,z in ring]
        surface(b,name+'Hopper',[(x,invert(z)-.019,z) for x,z in ring]+
                [(x,invert(outlet)-.21,z) for x,z in neck],[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],galv)
        for z in (back,front):
            section=[(half_width,edge),(inner,invert(z)),(outer,invert(z)),(end_lip,lip),(half_width,lip)]
            surface(b,name+'GutterStop',[(side*u,y,z) for u,y in section],[(0,1,2,3,4)],steel)
        for z in np.linspace(back+.24,front-.24,max(3,round((front-back)/lod_pick(b,1.35,1.65,2.8)))):
            b.beam(name+'EaveBracket',(side*(half_width-.04),edge-.30,z),(side*(end_lip-.052),lip-.09,z),.043,black)
    for z in (back,front):
        block(b,name+'EndFlashing',(0,crown-.037,z),(2*half_width,.099,.081),black)


def rooftop_power(b):
    # Four rows of low-tilt modules. The west strip stays clear for roof access.
    for row in range(4):
        z=-5.81+row*1.68
        for dz in (-.43,.43):
            depth=z+dz
            rail_y=13.053-.105*dz-.055
            block(b,'PVCarrier',(0.49,rail_y,depth),(7.94,.044,.060),steel)
            for x in (-3.16,.49,4.12):
                deck=12.90-.065*abs(x)/5.23
                h=rail_y-.022-deck
                block(b,'PVBallast',(x,deck+.020,depth),(.41,.040,.23),rubber)
                block(b,'PVMount',(x,deck+h/2,depth),(.09,h,.083),galv)
        for col in range(4):
            x=-2.47+col*1.97
            def face_height(xx,zz):
                return 13.053-.105*(zz-z)
            roof_sheet(b,'PVFrame',x-.953,x+.953,z-.603,z+.603,face_height,.035,black)
            roof_sheet(b,'PVLaminate',x-.929,x+.929,z-.58,z+.58,
                       lambda xx,zz:face_height(xx,zz)+.003,.005,solar)
            if b.lod!='far':
                # The grid follows the module pitch and stays inside its frame.
                for i in range(-4,5):
                    xx=x+i*.1858
                    roof_sheet(b,'PVCellDivider',xx-.0045,xx+.0045,z-.57,z+.57,
                               lambda xx,zz:face_height(xx,zz)+.006,.002,rubber)
                for i in range(-2,3):
                    zz=z+i*.193
                    block(b,'PVCellInterconnect',(x,face_height(x,zz)+.006,zz),(1.848,.004,.009),rubber)
        # Each carrier wires into a common conduit along the west side of the array.
        lean_tube(b,'PVStringConduit',[(-3.38,13.002,z+.37),(-3.53,12.955,z+.37),
                  (-3.76,12.925,z+.37)],.025,8,black)
    block(b,'PVCableTray',(-3.76,12.92,-2.28),(.13,.073,6.82),steel)
    block(b,'PVCableGland',(-3.76,12.916,1.10),(.235,.12,.23),rubber)
    x,z=-2.89,2.38
    block(b,'CabinetPlinth',(x,4.48,z),(1.65,.16,.70),black)
    block(b,'RoofElectricalCabinet',(x,5.25,z),(1.56,1.40,.62),steel)
    block(b,'CabinetWeatherCap',(x,5.98,z),(1.66,.071,.73),black)
    for dx in [-.385,.385]:
        block(b,'CabinetDoor',(x+dx,5.25,z+.32),(.746,1.30,.046),blue)
        block(b,'CabinetLatch',(x+dx+.25,5.23,z+.363),(.036,.194,.042),black)
        for j in range(0,5,lod_pick(b,1,1,2)):
            block(b,'CabinetVent',(x+dx,4.82+j*.049,z+.35),(.44,.018,.044),black)
    block(b,'PVIsolator',(x-.385,5.53,z+.359),(.185,.21,.035),safety_yellow)
    b.cyl('IsolatorDial',(x-.385,5.53,z+.395),.052,.044,signal_red,axis='z')
    # The line passes through the upper roof gland and exits the opaque front pier.
    lean_tube(b,'PVFeeder',[(-3.76,12.92,1.10),(-3.76,12.73,1.10),(-3.76,12.73,1.51),
              (-3.76,4.86,1.51),(-3.76,4.76,1.65),(-3.76,4.76,z),(-3.65,4.76,z)],.050,10,galv)
    for h in (5.60,7.15,8.7,10.25,11.8):
        block(b,'PVFeederSaddle',(-3.76,h,1.45),(.145,.045,.15),steel)


def rainwater_storage(b,side):
    # Each narrow cistern sits inside the side setback clear of its pallet portal.
    x=side*5.59
    block(b,'CisternPlinth',(x,.212,-.14),(.73,.151,3.28),cast)
    # Pressed slimline tank with rounded ends, a tapered shoulder and rolled bands.
    def tank_shell(name, rings, material):
        segments=lod_pick(b,10,7,4)
        vertices=[]
        for height,radius in rings:
            for end in (1,-1):
                for k in range(segments+1):
                    theta=math.pi*k/segments + (math.pi if end<0 else 0)
                    vertices.append((x+radius*math.cos(theta),height,
                                     -.14+end*1.245+radius*math.sin(theta)))
        count=2*(segments+1)
        faces=[tuple(range(count)),tuple(reversed(range(len(vertices)-count,len(vertices))))]
        for level in range(len(rings)-1):
            for k in range(count):
                a=level*count+k
                c=level*count+(k+1)%count
                faces.append((a,a+count,c+count,c))
        surface(b,name,vertices,faces,material)
    tank_shell('CisternBody',[(.287,.28),(.37,.325),(2.95,.325),(3.074,.265)],blue)
    for h in ((.39,1.58,2.91) if b.lod=='far' else (.39,.96,1.58,2.20,2.91)):
        if b.lod!='far':
            tank_shell('CisternBand',[(h-.024,.324),(h-.015,.339),(h+.018,.339),(h+.025,.324)],steel)
        else:
            block(b,'CisternSideBand',(x+side*.327,h,-.14),(.016,.045,2.49),steel)
    tank_shell('CisternCover',[(3.07,.271),(3.130,.265)],steel)
    b.cyl('CisternInspectionCap',(x,3.155,-.71),.222,.077,black)
    for z in (-1.26,-.80,-.10,.60,1.04):
        block(b,'CisternRib',(x+side*.326,1.68,z),(.046,2.67,.054),steel)
    sx=side*5.39
    lean_tube(b,'UpperRainLeader',[(sx,12.535,1.18),(sx,12.26,1.18),
              (side*5.48,12.07,1.18),(side*5.48,3.64,1.18),(x,3.49,1.18),(x,3.12,1.18)],.081,12,galv)
    for h in (4.13,6.14,8.15,10.16,11.79):
        block(b,'LeaderSaddle',(side*5.355,h,1.18),(.255,.052,.20),steel)
    b.cyl('CisternFillCollar',(x,3.145,1.18),.128,.097,black)
    # The low roof discharges around the front corner, joining the same downpipe.
    lean_tube(b,'LowerRainLeader',[(side*4.435,4.095,1.65),(side*4.435,3.98,1.65),
              (side*4.56,3.87,1.65),(side*5.33,3.81,1.65),
              (side*5.48,3.75,1.52),(side*5.48,3.71,1.18)],.066,12,galv)
    b.cyl('BranchCollar',(side*5.48,3.71,1.18),.098,.16,galv)
    for h in (.63,2.62):
        block(b,'SightGaugeStand',(x+side*.343,h,.83),(.052,.072,.113),black)
    shaft(b,'CisternSightGauge',(x+side*.38,.63,.83),(x+side*.38,2.62,.83),.017,galv)
    lean_tube(b,'CisternDrawOff',[(x,.59,-1.65),(x,.59,-1.84),(x,.45,-1.93)],.048,10,galv)
    lean_tube(b,'CisternOverflow',[(x,2.79,1.36),(x,2.79,1.59),(x,2.66,1.72),
              (x,.39,1.72),(x,.27,1.84)],.050,10,galv)
    block(b,'OverflowDrain',(x,.143,1.84),(.29,.014,.30),black)
    for dz in (-.095,-.048,0,.048,.095):
        block(b,'OverflowGrate',(x,.153,1.84+dz),(.255,.010,.014),galv)
    block(b,'DrawOffHandle',(x,.70,-1.80),(.18,.033,.044),black)


def envelope(b):
    block(b,'Apron',(0,.068,0),(12,.136,15),cast)
    block(b,'HighBaySlab',(0,.19,(BACK+HIGH_FRONT)/2),(10.40,.11,HIGH_FRONT-BACK),cast)
    block(b,'DispatchSlab',(0,.19,(HIGH_FRONT+FRONT)/2),(8.47,.11,FRONT-HIGH_FRONT),cast)
    for sign in [-1,1]:
        x=sign*HIGH_X
        wall(b,'HighSide','z',x,BACK,HIGH_FRONT,.62,12.81,'tower')
        block(b,'HighPlinth',(x,.38,(BACK+HIGH_FRONT)/2),(.21,.49,HIGH_FRONT-BACK),cast)
        for z in [BACK+.13,HIGH_FRONT-.13]:
            block(b,'FoldedCorner',(x,6.70,z),(.17,12.42,.11),steel)
        for a,c in [(-HIGH_X,-WINDOW),(WINDOW,HIGH_X)]:
            if sign<0:
                wall(b,'WindowPier','x',HIGH_FRONT,a,c,.62,12.91,'tower')
                block(b,'PierBase',((a+c)/2,.38,HIGH_FRONT),(c-a,.48,.17),cast)
        x=sign*HALL_X
        for a,c in [(HIGH_FRONT,2.13),(3.87,FRONT)]:
            wall(b,'DispatchSide','z',x,a,c,.61,4.36,'hall')
            block(b,'HallBase',(x,.37,(a+c)/2),(.15,.47,c-a),cast)
        wall(b,'PortHead','z',x,2.13,3.87,2.42,4.36,'hall')
    wall(b,'RearWall','x',BACK,-HIGH_X,HIGH_X,.62,12.91,'tower')
    block(b,'RearBase',(0,.37,BACK),(10.42,.47,.17),cast)
    wall(b,'UpperLintel','x',HIGH_FRONT,-WINDOW,WINDOW,12.46,12.91,'plain')
    # A header separates the ground-level machine opening from the facade glazing.
    block(b,'AisleHeader',(0,4.56,HIGH_FRONT),(2*WINDOW,.19,.23),black)
    for a,c in [(-HALL_X,-1.61),(1.61,2.47),(3.55,HALL_X)]:
        wall(b,'FrontHall','x',FRONT,a,c,.63,4.48,'hall')
        block(b,'HallPlinth',((a+c)/2,.384,FRONT),(c-a,.50,.21),cast)
    wall(b,'DockHead','x',FRONT,-1.61,1.61,3.63,4.48,'hall')
    wall(b,'StaffHead','x',FRONT,2.47,3.55,2.56,4.48,'hall')
    drained_roof(b,'TowerRoof',5.23,-7.13,1.42,12.90,12.835,1.18,13.17)
    drained_roof(b,'DispatchRoof',4.275,1.42,5.77,4.416,4.385,1.65,4.73)
    for x in [-WINDOW,.85,WINDOW]:
        block(b,'InspectionMullion',(x,8.52,HIGH_FRONT+.075),(.078,7.84,.118),black)
    for y in [4.64,8.48,12.44]:
        block(b,'InspectionTransom',(0,y,HIGH_FRONT+.081),(5.53,.087,.126),black)
    # Single faces avoid unnecessarily stacking the glass shader along the sightline.
    for x0,x1 in [(-WINDOW,.85),(.85,WINDOW)]:
        for lo,hi in [(4.65,8.48),(8.48,12.44)]:
            z=HIGH_FRONT+.049
            surface(b,'InspectionGlass',[(x0+.034,lo+.029,z),(x1-.034,lo+.029,z),
                    (x1-.034,hi-.029,z),(x0+.034,hi-.029,z)],[(0,1,2,3)],inspection_glass)


def yard(b):
    # Jointed dock hardstanding, trench drains, and a separate marked footway.
    for x in [-4.5,-2.15,.05,2.20,4.52]:
        block(b,'SawcutJoint',(x,.140,6.62),(.014,.006,1.70),roof)
    for x in [-1.73,1.73,3.66]:
        block(b,'DockTrafficMark',(x,.143,6.60),(.063,.009,1.69),safety_yellow)
    for x in [-1.93,1.93]:
        b.cyl('BollardShoe',(x,.163,6.05),.139,.055,black)
        b.cyl('Accent_DockBollard',(x,.61,6.05),.088,.858,safety_yellow)
        b.cyl('BollardCap',(x,1.046,6.05),.090,.034,galv)
    block(b,'TrenchDrain',(0,.143,7.25),(8.69,.016,.104),black)
    n=lod_pick(b,98,46,20)
    batch(b,'DrainGrid',[(((j+.5-n/2)*8.67/n,.155,7.25),(.023,.012,.109)) for j in range(n)],galv)
    for sx in [-1,1]:
        x=sx*1.63
        block(b,'DockFrame',(x,1.96,FRONT+.068),(.19,3.58,.29),steel)
        block(b,'RubberDockSeal',(x,1.99,FRONT+.21),(.214,3.46,.30),rubber)
        block(b,'DockAlignmentStripe',(x,.97,FRONT+.365),(.037,.76,.011),ivory)
    block(b,'DockSealHead',(0,3.65,FRONT+.19),(3.47,.30,.34),rubber)
    def shutter():
        for a,c in [(-1.54,-.94),(-.40,.40),(.94,1.54)]:
            block(b,'DoorLightRail',((a+c)/2,1.59,FRONT-.045),(c-a,.28,.065),steel)
        for x in [-.67,.67]:
            block(b,'ShutterVision',(x,1.59,FRONT-.05),(.54,.26,.027),glass)
        for lo,hi in [(.255,1.45),(1.73,3.54)]:
            block(b,'InsulatedDoor',(0,(lo+hi)/2,FRONT-.061),(3.08,hi-lo,.087),black)
            n=max(2,round((hi-lo)/.19))
            batch(b,'SectionalLath',[((0,lo+j*(hi-lo)/n,FRONT-.009),(3.05,.016,.022)) for j in range(n)],black)
        block(b,'DoorBottomSeal',(0,.25,FRONT-.038),(3.10,.045,.108),rubber)
    moving(b,'DockShutter',(0,3.52,FRONT-.06),shutter)
    for x in [-1.14,0,1.14]:
        shaft(b,'BridgeHinge',(x-.22,.244,5.77),(x+.22,.244,5.77),.033,galv)
    p=[(-1.42,.247,5.77),(1.42,.247,5.77),(1.42,.15,6.43),(-1.42,.15,6.43)]
    surface(b,'DockBridge',p,[(0,1,2,3)],steel)
    if b.lod!='far':
        batch(b,'BridgeTraction',[((-.99+i*.094,.239-j*.018,5.84+j*.12),(.048,.008,.023))
                                  for j in range(5) for i in range(22)],galv)
    block(b,'StaffDoor',(3.01,1.37,FRONT+.028),(.999,2.31,.077),black)
    for x in [2.48,3.54]:
        block(b,'DoorTrack',(x,1.39,FRONT+.067),(.07,2.37,.10),black)
    boxpos=(3.29,1.23,FRONT+.093)
    block(b,'LeverBackplate',boxpos,(.055,.18,.030),black)
    b.beam('DoorLever',(3.29,1.25,FRONT+.145),(3.17,1.25,FRONT+.145),.024,galv)
    block(b,'DoorCanopy',(3.0,2.77,FRONT+.34),(1.60,.092,.79),steel)
    for x in [2.43,3.57]:
        shaft(b,'CanopyTie',(x,2.79,FRONT+.65),(x,3.15,FRONT+.06),.017,galv)
    for x,h in [(0,3.98),(3.02,2.59)]:
        block(b,'WorkLampCase',(x,h,FRONT+.11),(.48,.115,.19),black)
        block(b,'WorkLampLens',(x,h-.012,FRONT+.211),(.38,.060,.015),ivory)


def cargo(b,n,x,y,z,barrels=False):
    # y is the underside of the pallet. Fork channels remain open between skids.
    runners=(-1,1) if b.lod=='far' and n=='RackCargo' else (-1,0,1)
    batch(b,n+'Skids',[((x,y+.060,z+k*.425),(.99,.12,.095)) for k in runners],wood)
    count=lod_pick(b,7,5,1)
    batch(b,n+'PalletTop',[((x+(j+.5-count/2)*.99/count,y+.142,z),
                              (.99/count-.012,.045,1.03)) for j in range(count)],wood)
    if barrels:
        for k in [-1,1]:
            zz=z+k*.252
            b.cyl(n+'BlueDrum',(x,y+.62,zz),.245,.91,drum)
            if b.lod!='far':
                for h in [.24,.54,.80,1.064]:
                    b.cyl(n+'RolledChime',(x,y+h,zz),.248,.022,steel)
        return
    if b.lod=='far':
        block(b,n+'Load',(x,y+.65,z),(.96,.97,.98),kraft)
        return
    batch(b,n+'Cartons',[((x+sx*.241,y+.421+h*.499,z+sz*.247),(.465,.484,.479))
                         for sx in [-1,1] for sz in [-1,1] for h in [0,1]],kraft)
    for dx in [-.29,.29]:
        block(b,n+'BandTop',(x+dx,y+1.168,z),(.025,.010,.97),rubber)
        block(b,n+'BandFace',(x+dx,y+.664,z+.490),(.025,1.00,.011),rubber)
    block(b,n+'Label',(x-.086,y+.87,z+.495),(.19,.126,.011),ivory)
    if b.lod=='near':
        batch(b,n+'Barcode',[((x-.144+i*.018,y+.887,z+.504),(.007,.056,.005)) for i in range(7)],black)


def machine_room(b):
    # Two accessible single-deep banks; end-of-aisle nests lie south of all rack bays.
    for side in [-1,1]:
        cx=side*1.86
        for i in range(5):
            z=-6.46+i*1.72
            for dx in [-.61,.61]:
                x=cx+dx
                block(b,'Hero_RackUpright',(x,6.36,z),(.076,12.22,.084),steel)
                block(b,'RackFoot',(x,.28,z),(.17,.065,.17),black)
            for h in [.46,3.16,5.86,8.56,11.26]:
                b.beam('RackCrossBrace',(cx-.59,h,z),(cx+.59,h+1.10,z),.042,galv)
        for level in range(7):
            y=.72+level*1.70
            for dx in [-.59,.59]:
                block(b,'Hero_RackLongitudinal',(cx+dx,y,-3.02),(.095,.14,6.96),steel)
            for i in range(4):
                z=-5.60+i*1.72
                for off in [-.39,.39]:
                    block(b,'RackBearing',(cx,y+.049,z+off),(1.22,.075,.093),steel)
                if (level*3+i+(side+1))%9==0:continue
                cargo(b,'RackCargo',cx,y+.09,z,(level+i+side)%4==0)
    # Uprights of the enclosing structure also support the top guide over the aisle.
    for z in [-6.58,-3.11,.50]:
        span(b,'HighBayHeader',(-4.74,12.54,z),(4.74,12.54,z),.22,.16,steel)
        for x in [-4.72,4.72]:
            span(b,'FrameColumn',(x,.25,z),(x,12.47,z),.24,.19,black)
    span(b,'TravelRail',(0,.332,-6.69),(0,.332,2.50),.144,.115,galv)
    span(b,'TopGuide',(0,12.36,-6.69),(0,12.36,1.23),.121,.114,galv)
    for z in np.arange(-6.40,2.3,.70):
        block(b,'RailClip',(0,.268,float(z)),(.25,.045,.15),black)
    # The machine is posed at the first rack bay; all child pivots use world metres.
    zc=-.70; lifted=7.25
    def travel():
        block(b,'TravelChassis',(0,.634,zc),(.62,.30,1.74),orange)
        for dz in [-.68,.68]:
            b.cyl('FlangedTravelWheel',(0,.50,zc+dz),.105,.14,black,axis='x')
        for x in [-.50,-.22]:
            block(b,'StackerMast',(x,6.50,zc-.35),(.129,11.53,.245),orange)
            block(b,'HardenedGuide',(x+.056,6.49,zc-.212),(.040,11.36,.033),galv)
        batch(b,'MastTies',[((-.36,1.22+i*.75,zc-.35),(.32,.078,.185)) for i in range(15)],orange)
        block(b,'MastHead',(-.17,12.24,zc-.35),(.86,.16,.40),orange)
        for x in [-.089,.089]:
            b.cyl('GuideFollower',(x,12.34,zc-.35),.057,.088,black)
        for x in [-.45,-.27]:
            shaft(b,'HoistBelt',(x,.92,zc-.15),(x,12.16,zc-.15),.021,rubber)
        b.cyl('LiftDrive',(-.18,.96,zc+.29),.172,.47,steel,axis='x')
        block(b,'ServoCabinet',(.21,1.32,zc-.50),(.28,.89,.42),ivory)
    moving(b,'StackerTravel',(0,.332,zc),travel)
    def carriage():
        block(b,'LiftPlatform',(0,lifted,zc+.26),(1.09,.16,1.28),orange)
        block(b,'CarriageUpright',(-.36,lifted+.26,zc-.239),(.45,.77,.18),orange)
        for x in [-.50,-.22]:
            for dy in [-.21,.43]:
                b.cyl('CarriageWheel',(x,lifted+dy,zc-.19),.074,.061,black,axis='x')
        block(b,'Accent_CarriageEncoder',(.43,lifted+.035,zc+.915),(.135,.056,.023),led_teal)
    moving(b,'LiftCarriage',(0,lifted,zc+.26),carriage)
    def forks():
        for dz in [-.245,.245]:
            block(b,'ForkSlide',(0,lifted+.131,zc+.26+dz),(1.08,.065,.131),black)
            block(b,'TelescopicTine',(.095,lifted+.188,zc+.26+dz),(1.06,.045,.10),galv)
        cargo(b,'CarriedPallet',.094,lifted+.091,zc+.26)
    moving(b,'TelescopicFork',(0,lifted+.113,zc+.26),forks)


def fence(b,n,a,c,top=1.96):
    """Welded mesh between posts with foot plates. Endpoints lie in the XZ plane."""
    x,z=a; dx=c[0]-x; dz=c[1]-z
    length=math.hypot(dx,dz)
    def pt(t,h):return (x+t*dx,h,z+t*dz)
    for t in [0,1]:
        block(b,n+'Foot',pt(t,.163),(.163,.054,.16),steel)
        block(b,n+'Post',pt(t,(.18+top)/2),(.069,top-.18,.069),black)
    for h in [.31,top-.035]:
        b.beam(n+'Frame',pt(0,h),pt(1,h),.041,black)
    # Use batched wire lengths. All fences here are aligned with a building axis.
    v=max(2,round(length/lod_pick(b,.081,.14,.25)))
    hrows=lod_pick(b,13,8,4)
    wire=[(pt(i/v,(.32+top)/2),(.012,top-.34,.012)) for i in range(1,v)]
    for i in range(1,hrows):
        wire.append((pt(.5,.32+(top-.36)*i/hrows),(max(.012,abs(dx)),.012,max(.012,abs(dz)))))
    batch(b,n+'Weldmesh',wire,black)


def transfer(b,s):
    pid='goods_in' if s<0 else 'goods_out'
    end=abs(port_back(pid)[0])
    nest=1.86
    for dz in [-.454,.454]:
        block(b,'TransferChannel',(s*(end+nest)/2,.717,3+dz),(end-nest,.148,.052),steel)
        block(b,'WearStrip',(s*(end+nest)/2,.785,3+dz),(end-nest,.027,.060),black)
    count=lod_pick(b,27,17,10)
    for j in range(count):
        x=s*(nest+(j+.5)*(end-nest)/count)
        b.cyl('CrossConveyorRoller',(x,.753,3),.047,.847,galv,axis='z',n=10)
    for xx in [2.27,3.74,5.29]:
        for zz in [2.60,3.40]:
            block(b,'ConveyorFoot',(s*xx,.164,zz),(.180,.052,.166),cast)
            block(b,'ConveyorLeg',(s*xx,.456,zz),(.083,.55,.083),steel)
    # Right-angle transfer chains take the pallet to its fork-accessible pick station.
    for dx in [-.36,.36]:
        x=s*nest+dx
        block(b,'NestStringer',(x,.68,2.02),(.108,.115,2.20),galv)
        block(b,'NestChain',(x,.782,2.02),(.062,.036,2.23),black)
        for z in [1.06,2.64]:
            block(b,'NestPedestal',(x,.46,z),(.089,.47,.102),steel)
    for dz in [-.47,.47]:
        block(b,'NestForkBearing',(s*nest,.772,1.18+dz),(.99,.056,.069),galv)
    b.cyl('TransferDriveMotor',(s*4.49,.56,3.48),.126,.27,black,axis='x')
    for j in range(5):
        b.cyl('MotorFin',(s*4.49+(j-2)*.043,.56,3.48),.133,.014,steel,axis='x')
    for z in [2.38,3.62]:
        block(b,'ScannerColumn',(s*4.78,1.49,z),(.117,2.67,.12),steel)
        block(b,'OpticBlack',(s*4.85,1.59,z),(.051,.46,.116),rubber)
        block(b,'Accent_ScanStrip',(s*4.883,1.59,z),(.016,.31,.071),led_teal)
        fence(b,'SafetyGuard',(s*4.29,z+(z-3)*.2),(s*5.54,z+(z-3)*.2))
    block(b,'ScanHead',(s*4.78,2.78,3),(.23,.17,1.40),steel)
    block(b,'Accent_GateLight',(s*4.906,2.79,3),(.021,.072,.31),led_teal)
    block(b,'ReaderHousing',(s*4.78,2.64,2.86),(.16,.12,.29),black)
    box_x=s*4.75
    block(b,'ControlPost',(box_x,.74,3.91),(.082,1.16,.083),galv)
    block(b,'Accent_ControlStopBox',(box_x,1.33,3.91),(.214,.295,.13),safety_yellow)
    b.cyl('MushroomStop',(box_x,1.33,3.995),.057,.051,signal_red,axis='z')
    port=next(p for p in SPEC['ports'] if p['id']==pid)
    port_fitting(b,port)
    fit=_PortFrame(b,port)
    for side in [-1,1]:
        fit.box('band',.008,.48,side*.465-.015,side*.465+.015,-.154,.028,port_band,True)
    if s<0:cargo(b,'ReceivingLoad',-5.24,.805,3)


def services(b):
    # A roof hatch reaches a clear walkway behind the louvred plant screen.
    block(b,'RoofHatch',(0,4.48,2.34),(1.04,.22,.89),steel)
    for x in [-.41,.41]:
        block(b,'HatchHinge',(x,4.60,2.02),(.09,.045,.12),black)
    for x in [1.72,2.99]:
        for z in [2.30,3.28]:
            block(b,'IsolationFoot',(x,4.454,z),(.88,.09,.14),rubber)
        block(b,'AirUnit',(x,4.92,2.79),(.99,.85,1.38),ivory)
        block(b,'ServiceCover',(x,4.92,3.495),(.78,.65,.033),steel)
        b.cyl('CondenserFan',(x,5.366,2.79),.365,.056,black)
        for rr in [.12,.22,.32]:
            annulus(b,'FanRing',(x,5.399,2.79),'y',rr-.011,rr,.016,galv,n=lod_pick(b,26,16,10))
        for i in [-1,1]:
            b.beam('FanGuard',(x-.243,5.412,2.79-i*.243),(x+.243,5.412,2.79+i*.243),.017,galv)
    for x in [1.01,2.33,3.71]:
        block(b,'LouvreUpright',(x,4.92,3.71),(.065,1.10,.081),black)
    for j in range(lod_pick(b,8,6,4)):
        n=lod_pick(b,8,6,4)
        h=4.54+j*.80/(n-1)
        block(b,'PlantScreen',(2.36,h,3.71),(2.78,.046,.11),steel)
        block(b,'PlantScreenReturn',(3.71,h,2.88),(.11,.046,1.69),steel)
    for dx in [0,.14]:
        lean_tube(b,'RefrigerantRun',[(1.53+dx,4.72,2.15),(1.53+dx,4.52,2.05),
                  (.87+dx,4.52,2.05),(.87+dx,4.52,1.55),(.87+dx,4.78,1.44)],.028,9,galv)
    for x,z in [(-3.25,2.04),(-3.25,4.14)]:
        block(b,'RoofDrain',(x,4.421,z),(.26,.028,.23),black)
    for sign in [-1,1]:
        x=sign*HIGH_X
        for z in [-5.08,-1.35]:
            block(b,'UtilityLight',(x+sign*.135,3.74,z),(.16,.153,.37),black)
            block(b,'UtilityDiffuser',(x+sign*.17,3.66,z),(.12,.023,.3),ivory)
    block(b,'RearAccessDoor',(-3.30,1.40,BACK-.082),(1.04,2.34,.094),steel)
    for x in [-3.83,-2.77]:
        block(b,'RearDoorTrim',(x,1.40,BACK-.115),(.060,2.42,.093),black)
    block(b,'RearPushset',(-3.64,1.29,BACK-.15),(.23,.043,.047),galv)
    for x in [3.52,4.38]:
        block(b,'ElectricalEnclosure',(x,1.37,BACK-.18),(.74,1.60,.28),steel)
        block(b,'SwitchHandle',(x+.21,1.31,BACK-.335),(.056,.19,.039),black)
        lean_tube(b,'ServiceConduit',[(x,.59,BACK-.19),(x,.34,BACK-.19),(x,.26,BACK+.02)],.036,9,galv)
    # Actual overhead rail service luminaire housings in the rack bay.
    for z in [-5.63,-2.55,.16]:
        for x in [-1.10,1.10]:
            block(b,'AisleLight',(x,12.50,z),(.17,.084,1.0),galv)
            block(b,'AisleDiffuser',(x,12.451,z),(.14,.022,.92),ivory)


def build(b):
    envelope(b)
    yard(b)
    machine_room(b)
    for side in [-1,1]:transfer(b,side)
    services(b)
    rooftop_power(b)
    for side in (-1,1):
        rainwater_storage(b,side)


export_candidate(build,port_markers(),parents={'LiftCarriage':'StackerTravel','TelescopicFork':'LiftCarriage'})
