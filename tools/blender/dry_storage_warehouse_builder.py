"""Dry Storage G3. Positions are metres, east/up/south, centred on the plot."""
from pathlib import Path
import math
import sys
import numpy as np

project=Path(sys.argv[sys.argv.index('--project')+1])
for library in ('candidate_kit.py','surface_treatment_shapes.py'):
    path=Path(project,'tools/blender',library)
    exec(compile(path.read_text(),str(path),'exec'))

import industrial_finishes

steel=paint('SheetGrey')
galv=paint('SatinSteel')
cast=paint('FineConcrete')
frame=paint('ForgedIron')
for material,finish in [(steel,'SheetGrey'),(galv,'SatinSteel'),(cast,'FineConcrete'),(frame,'ForgedIron')]:
    industrial_finishes.bind(material,project,finish)
siding=paint('WarehouseSiding')
roof_sheet=paint('WarehouseRoof')
drum=paint('WarehouseDrum')
orange=paint('WarehouseRack')
kraft=paint('WarehouseKraft')
rooflight=paint('WarehouseRooflight')
for mat,source,tone,strength in [(siding,steel,(.35,.42,.485),.15),(roof_sheet,steel,(.35,.435,.525),.17),(drum,steel,(.19,.30,.40),.10),
        (orange,steel,(.64,.215,.045),.085),(kraft,cast,(.60,.42,.26),.12),
        (rooflight,steel,(.66,.69,.61),.09)]:
    tint_grain(mat,source,tone,strength)

WEST,EAST,BACK,FRONT=-3.35,3.35,-4.65,3.28
FLOOR,EAVES,RIDGE=1.20,6.15,7.10
BAYS=[(-1.00,2.42),(1.74,2.56)]


def box(b,name,p,size,mat):
    return b.box(name,p,size,mat,bevel=.006)


def panel(b,name,point,width,low,high,mat,pitch=.135):
    """Trapezoidal folds span a panel; clip each rib at the actual roof/door line."""
    count=max(1,round(width/(pitch*lod_pick(b,1,1.5,2.45))))
    verts=[]; faces=[]
    for n in range(count):
        for frac,rise in [(0,0),(.10,.034),(.23,.034),(.34,0),(1,0)]:
            u=(n+frac)*width/count
            a=low(u) if callable(low) else low
            c=high(u) if callable(high) else high
            verts.extend([point(u,a,rise),point(u,c,rise)])
    for i in range(0,len(verts)-2,2):
        if (i//2)%5!=4: faces.append((i,i+1,i+3,i+2))
    return surface(b,name,verts,faces,mat)


def end_sheet(b,name,z,x0,x1,low,high,mat):
    sign=1 if z>0 else -1
    panel(b,name,lambda u,y,r:(x0+u,y,z+sign*r),x1-x0,low,high,mat)


def span(b,name,p,q,depth=.15,width=.10,mat=None):
    if b.lod=='far':
        b.beam(name,p,q,depth,mat or frame)
    else:
        i_beam(b,name,p,q,depth,width,mat or frame)


def plinth(b):
    # Two slab pockets leave space for the low transfer tables; the stair occupies
    # the SW corner down to grade. Neither clearance is filled by a solid podium.
    def slab(x0,x1,z0,z1):
        box(b,'SlabOnFill',((x0+x1)/2,.60,(z0+z1)/2),(x1-x0,FLOOR,z1-z0),cast)
    slab(-3.46,3.46,-4.77,-.72)
    slab(-2.1,2.1,-.72,.72)
    slab(-3.46,3.46,.72,2.95)
    slab(-2.15,3.46,2.95,4.77)
    # Recessed personnel landing has over 0.85 m depth before the first nosing.
    slab(-3.46,-2.15,2.95,3.43)
    for i in range(7):
        z=3.43+(i+.5)*.218
        h=FLOOR*(7-i)/7
        box(b,'StairCasting',(-2.805,h/2,z),(1.25,h,.218),cast)
        box(b,'Accent_DockStepNose',(-2.805,h+.006,z+.085),(1.21,.011,.032),safety_yellow)
    for x in [-3.425,-2.18]:
        pts=[(x,2.15,2.67),(x,2.15,3.51),(x,.97,4.91)]
        lean_tube(b,'StairHandrail',pts,.031,10,galv)
        for z,h in [(2.82,1.20),(3.52,1.20),(4.18,.69),(4.84,.17)]:
            shaft(b,'HandrailBaluster',(x,h,z),(x,h+.91,z),.023,galv)
    for cx,w in BAYS:
        box(b,'DockRecess',(cx,1.202,4.05),(1.91,.014,1.38),frame)
        def deck():
            box(b,'SteelDockLeveller',(cx,1.223,4.04),(1.79,.031,1.34),steel)
            box(b,'HingedApronLip',(cx,1.224,4.70),(1.79,.038,.16),galv)
            if b.lod=='near':
                boxes(b,'DeckGrip',[((cx+(i-7)*.109,1.241,3.52+j*.14),(.046,.007,.019))
                                     for i in range(15) for j in range(8)],galv)
        if cx>0: moving(b,'DockLeveller',(cx,1.22,3.40),deck)
        else: deck()
        for dx in [-1.02,1.02]:
            box(b,'DockRubberBumper',(cx+dx,.91,4.79),(.16,.47,.16),dark)
            for y in [.76,1.06]:
                b.cyl('BumperPin',(cx+dx,y,4.872),.028,.016,galv,axis='z',n=8)
        for dx in [-.94,.94]:
            box(b,'Accent_DockLane',(cx+dx,1.213,4.02),(.074,.016,1.40),safety_yellow)
    # A yellow rub rail traces the raised dock edge between, and behind,
    # its two impact bumpers. The leveller lips remain bare tread plate.
    for a,c in [(-2.14,-1.94),(-.055,.81),(2.68,3.45)]:
        box(b,'Accent_DockEdge',((a+c)/2,1.095,4.78),(c-a,.18,.055),safety_yellow)
    for x in [-3.48,3.48]:
        for z0,z1 in [(1.30,2.84),(-4.67,-1.32)]:
            box(b,'CollisionRail',(x,.97,(z0+z1)/2),(.10,.18,z1-z0),safety_yellow)
    for x in [-3.2,-1.55,.08,1.70,3.2]:
        if x<-2.15:continue
        box(b,'FormTieJoint',(x,.62,4.775),(.012,1.14,.016),siding)
    for x in [-1.92,-1.37,-.80,-.23,.34,.91,1.48,2.05,2.62,3.19]:
        for y in [.32,.71]:
            b.cyl('ConcreteFormTie',(x,y,4.776),.023,.020,siding,axis='z',n=8)
    for x in [-1.0,1.72]:
        box(b,'DockDrainFace',(x,.16,4.786),(.44,.14,.019),frame)
        boxes(b,'DrainGrille',[((x+(i-3)*.055,.16,4.802),(.014,.11,.018)) for i in range(7)],galv)


def framing(b):
    for z in [BACK,-2.72,-.78,1.16,FRONT]:
        for s in [-1,1]:
            x=s*3.26
            # At the front, the personnel lobby is recessed, leaving its outer post on grade.
            base=0 if x<0 and z==FRONT else FLOOR
            box(b,'ColumnBase',(x,base+.044,z),(.29,.088,.31),galv)
            span(b,'Hero_PortalStanchion',(x,base+.087,z),(x,EAVES,z),.20,.16)
            b.beam('Hero_PortalRafter',(x,EAVES-.185,z),(0,RIDGE-.185,z),.19,steel)
            b.beam('PortalHaunch',(x,5.70,z),(x*.75,6.29,z),.18,frame)
            if b.lod!='far':
                box(b,'KneeCleat',(x,5.96,z+.082),(.22,.34,.042),galv)
                for dx in [-.061,.061]:
                    for h in [5.87,6.05]:
                        b.cyl('HaunchBolt',(x+dx,h,z+.11),.026,.035,frame,axis='z',n=6)
    for z in [-2.65,1.30]:
        box(b,'LampSuspension',(.2,6.47,z),(.032,1.22,.035),galv)
        box(b,'HighBayFixture',(.2,5.80,z),(.75,.094,.25),steel)
        box(b,'HighBayDiffuser',(.2,5.735,z),(.68,.036,.199),rooflight)
    for s in [-1,1]:
        x=s*3.28
        for y in [2.23,4.36,6.07]:
            span(b,'SideGirt',(x,y,BACK),(x,y,FRONT),.095,.10,steel)
        for t in [.25,.60,.93]:
            b.beam('RoofPurlin',(s*t*3.35,RIDGE-.95*t-.064,BACK),(s*t*3.35,RIDGE-.95*t-.064,FRONT),.093,steel)
        for z0,z1 in [(BACK,-2.72),(.76,2.46)]:
            b.beam('WindTie',(x,1.32,z0),(x,5.98,z1),.046,galv)
            b.beam('WindTie',(x,5.98,z0),(x,1.32,z1),.046,galv)


def envelope(b):
    for s in [-1,1]:
        x=s*3.35
        def wall(z0,z1,lo,hi,mat):
            panel(b,'FoldedWallSheet',lambda u,y,r:(x+s*r,y,z0+u),z1-z0,lo,hi,mat)
        for z0,z1 in [(BACK,-.60),(.60,FRONT)]:
            wall(z0,z1,1.17,4.97,siding)
        wall(-.60,.60,2.56,4.97,siding)
        wall(BACK,FRONT,4.97,EAVES,blue)
        # External galvanized ties and connection plates stiffen each wall bay.
        for z0,z1 in [(BACK+.18,-.82),(.80,FRONT-.19)]:
            for a,c in [(z0,z1),(z1,z0)]:
                b.beam('SideWallTie',(x+s*.061,1.40,a),(x+s*.061,4.87,c),.052,steel)
            if b.lod!='far':
                for y in [1.40,4.87]:
                    for z in [z0,z1]:
                        box(b,'TieGusset',(x+s*.071,y,z),(.027,.17,.21),galv)
        # Reinforced low port openings sit clear above the pallet at roller height.
        for z in [-.61,.61]:
            box(b,'PortalJamb',(x,1.57,z),(.13,1.84,.086),galv)
        box(b,'TransferHeader',(x,2.57,0),(.23,.105,1.37),steel)
        for z in [BACK,FRONT]:
            box(b,'FoldedCornerCap',(x,3.72,z),(.12,4.96,.11),steel)
    end_sheet(b,'NorthCladding',BACK,WEST,EAST,FLOOR,4.97,siding)
    for z in [BACK,FRONT]:
        end_sheet(b,'GablePaintBand',z,WEST,EAST,4.97,lambda u:RIDGE-.95*abs(WEST+u)/3.35,blue)
    # Doors are actual openings in the front shell. A recessed lobby frees the stair landing.
    for xa,xb in [(-2.285,-2.21),(.21,.46),(3.02,3.35)]:
        end_sheet(b,'ShutterPier',FRONT,xa,xb,FLOOR,4.97,siding)
    end_sheet(b,'FrontSpandrel',FRONT,-2.29,3.35,4.78,4.97,siding)
    end_sheet(b,'LobbyHead',FRONT,WEST,-2.29,3.40,4.97,siding)
    box(b,'LobbySide',(-2.26,2.34,2.79),(.08,2.29,1.05),siding)
    box(b,'LobbyRear',(-2.81,2.31,2.51),(1.09,2.22,.09),siding)
    box(b,'PersonnelDoor',(-2.83,2.24,2.574),(.875,2.04,.055),steel)
    box(b,'DoorVisionGasket',(-2.83,2.54,2.61),(.36,.55,.023),dark)
    box(b,'DoorVisionGlass',(-2.83,2.54,2.629),(.31,.50,.012),rooflight)
    b.beam('PersonnelPull',(-2.50,2.03,2.65),(-2.50,2.25,2.65),.029,galv)
    for cx,w in BAYS:
        for s in [-1,1]:
            x=cx+s*w/2
            box(b,'ShutterGuide',(x,2.97,FRONT+.04),(.080,3.58,.14),frame)
            box(b,'Accent_DockJamb',(x,1.83,FRONT+.111),(.12,1.26,.080),safety_yellow)
            for j in range(4):
                b.beam('JambHazardStripe',(x-.059,1.33+j*.296,FRONT+.16),
                       (x+.059,1.43+j*.296,FRONT+.16),.052,frame)
        box(b,'ShutterHood',(cx,4.84,FRONT+.09),(w+.20,.22,.32),steel)
        block_bottom=4.16 if cx>0 else FLOOR+.04
        def curtain():
            box(b,'ShutterCurtain',(cx,(4.75+block_bottom)/2,FRONT-.023),(w-.075,4.75-block_bottom,.079),steel)
            n=round((4.75-block_bottom)/lod_pick(b,.105,.16,.27))
            boxes(b,'InterlockedShutterLaths',[((cx,block_bottom+(j+.5)*(4.75-block_bottom)/n,FRONT+.022),
                    (w-.10,.022,.022)) for j in range(n)],galv)
            box(b,'WeatherSeal',(cx,block_bottom+.018,FRONT+.015),(w-.07,.045,.081),dark)
        if cx>0:moving(b,'Shutter',(cx,4.81,FRONT),curtain)
        else:curtain()
        # The manual override chain drops alongside the shutter, outside its guide.
        chain_x=cx+w/2+.025
        lean_tube(b,'ChainLoop',[(chain_x,4.58,3.45),(chain_x,2.85,3.45),
                (chain_x+.037,2.78,3.45),(chain_x+.074,2.85,3.45),(chain_x+.074,4.58,3.45)],.012,7,frame)
        box(b,'LocalDoorSwitch',(chain_x,2.34,3.43),(.126,.21,.11),cabinet_grey)
        for j,m in enumerate([beacon_green,signal_red]):
            b.cyl('SwitchButton',(chain_x,2.29+j*.092,3.495),.028,.023,m,axis='z')
        box(b,'DockLampHousing',(cx,5.12,FRONT+.10),(.46,.18,.19),frame)
        box(b,'LampLens',(cx,5.105,FRONT+.205),(.36,.105,.021),rooflight)
    for x in [-1.99,.34,3.17]:
        b.cyl('BollardFoot',(x,1.23,4.30),.13,.06,frame)
        b.cyl('Accent_DockBollard',(x,1.58,4.30),.075,.70,safety_yellow)
        b.cyl('BollardCap',(x,1.945,4.30),.077,.044,galv)


def roof_plant(b):
    for s in [-1,1]:
        def roof_y(x):return RIDGE-.95*x/3.35
        # Two rooflight strips cross the roof slope between opaque corrugated panels.
        strips=[(BACK-.12,-2.82,roof_sheet),(-2.82,-2.11,rooflight),(-2.11,.22,roof_sheet),
                (.22,.93,rooflight),(.93,FRONT+.15,roof_sheet)]
        for z0,z1,mat in strips:
            panel(b,'ProfiledRooflight' if mat==rooflight else 'ProfiledRoofSheet',
                  lambda u,v,r:(s*v,roof_y(v)+r,z0+u),z1-z0,0,3.46,mat,.16)
        span(b,'EaveChannel',(s*3.43,6.10,BACK-.13),(s*3.43,6.10,FRONT+.15),.13,.12,galv)
        for z in [BACK+.17,FRONT-.17]:
            lean_tube(b,'RainPipe',[(s*3.43,6.09,z),(s*3.48,5.92,z),(s*3.48,.23,z),
                                    (s*3.57,.13,z)],.057,10,galv)
            for h in [1.45,3.28,5.28]:
                box(b,'DownpipeClip',(s*3.46,h,z),(.14,.038,.14),frame)
    for s in [-1,1]:
        box(b,'MonitorCheek',(s*.48,7.38,-.69),(.10,.68,7.35),frame)
        for j in range(lod_pick(b,8,6,4)):
            n=lod_pick(b,8,6,4)
            box(b,'MonitorLouvre',(s*.54,7.12+j*.48/(n-1),-.69),(.12,.033,7.25),steel)
        for z in [-4.31,-2.86,-1.40,.12,1.55,2.95]:
            box(b,'MonitorMullion',(s*.56,7.39,z),(.075,.67,.068),galv)
    for z in [-4.34,2.98]:
        box(b,'MonitorEnd',(0,7.39,z),(1.08,.66,.07),blue)
        for j in range(5):
            box(b,'EndLouvre',(0,7.22+j*.085,z+(.046 if z>0 else -.046)),(.79,.033,.056),steel)
    box(b,'MonitorCap',(0,7.75,-.68),(1.22,.11,7.57),galv)
    # Access to the monitor, cowls and mast runs along the east roof slope.
    for z in [-4.53,-3.24,-1.92,-.60,.72,1.98]:
        roof_at_lane=RIDGE-.95*.99/3.35
        box(b,'CatwalkStand',(.99,(roof_at_lane+7.19)/2,z),(.14,7.19-roof_at_lane,.14),galv)
    box(b,'ServiceGrating',(.99,7.19,-1.28),(.74,.081,6.70),steel)
    box(b,'Accent_MastKickplate',(1.36,7.29,-1.28),(.042,.17,6.70),safety_yellow)
    handrail(b,'ServiceGuard',[(1.35,-4.62),(1.35,2.02),(.65,2.02)],7.23,.93,safety_yellow)
    for x in [.70,1.24]:
        box(b,'LadderStile',(x,4.10,-4.89),(.047,7.91,.054),safety_yellow)
        for y in [1.50,3.7,5.85,7.09]:
            b.beam('WallBracket',(x,y,-4.68),(x,y,-4.89),.045,galv)
    for j in range(24):
        b.beam('LadderRung',(.70,.33+j*.298,-4.89),(1.24,.33+j*.298,-4.89),.039,galv)
    box(b,'LadderLanding',(.97,7.19,-4.73),(.70,.08,.30),steel)
    for z in [-2.89,-.64,1.68]:
        b.cyl('FanCurb',(0,7.84,z),.28,.12,galv)
        b.cyl('RainCowlNeck',(0,7.965,z),.21,.16,frame)
        for dx in [-.17,.17]:
            box(b,'CowlStrut',(dx,7.977,z),(.027,.135,.042),galv)
        b.cyl('CowledExtractor',(0,8.08,z),.32,.095,galv)
    def impeller():
        for angle in [0,math.pi/2]:
            ob=b.box('ImpellerBlade',(0,0,0),(.36,.036,.07),steel)
            ob.location=xyz((0,7.96,-.64));ob.rotation_euler.z=angle
    moving(b,'RoofExtract',(0,7.96,-.64),impeller)
    x,z=.98,-3.85
    box(b,'MastFoot',(x,7.268,z),(.27,.076,.30),frame)
    b.cyl('PivotTowerBase',(x,7.78,z),.083,.95,frame)
    b.cyl('FoldDownPivot',(x,8.26,z),.105,.25,galv,axis='x')
    for dx in [-.092,.092]:
        box(b,'TiltHingeEar',(x+dx,8.24,z),(.038,.27,.19),steel)
    shaft(b,'RemovableLockPin',(x-.14,8.17,z+.073),(x+.14,8.17,z+.073),.023,frame)
    box(b,'MastServiceCradle',(x,7.74,-1.70),(.10,.98,.10),frame)
    for dx in [-.086,.086]:
        box(b,'CradleLip',(x+dx,8.256,-1.70),(.039,.14,.14),galv)
    lean_tube(b,'HingeCableSlack',[(x+.10,7.88,z),(x+.17,7.97,z+.10),(x+.17,8.10,z+.16),
                                  (x+.14,8.31,z+.14),(x+.08,8.39,z)],.019,8,cable_black)
    b.cyl('BeaconMast',(x,9.20,z),.074,2.02,galv)
    for h in [8.49,9.43,10.05]:
        b.cyl('PoleClamp',(x,h,z),.084,.048,frame)
    lean_tube(b,'MastConduit',[(x+.08,8.39,z),(x+.08,10.07,z),(x+.38,10.07,z)],.021,8,cable_black)
    for h in [10.20,10.36]:
        b.cyl('Accent_MastLamp',(x,h,z),.093,.125,beacon_amber)
        b.cyl('MastCollar',(x,h+.069,z),.098,.023,frame)
    b.beam('YardLampArm',(x,10.04,z),(x+.44,10.04,z),.055,galv)
    box(b,'FloodlightCase',(x+.42,9.95,z),(.35,.23,.21),frame)
    box(b,'FloodlightGlass',(x+.42,9.94,z+.112),(.291,.166,.018),rooflight)


def pallet(b,x,y,z,kind):
    if b.lod=='far':
        box(b,'PalletBase',(x,y+.093,z),(.87,.165,.96),wood)
        if kind=='drums':
            for dz in [-.205,.205]:
                b.cyl('BulkDrum',(x,y+.49,z+dz),.196,.645,drum)
        else:
            box(b,'PackedLoad',(x,y+.451,z),(.827,.568,.77),kraft)
        return
    for dx in [-.34,0,.34]:
        box(b,'PalletRunner',(x+dx,y+.062,z),(.105,.124,.96),wood)
    n=lod_pick(b,6,4,2)
    boxes(b,'PalletBattens',[((x,y+.145,z+(j+.5)*.96/n-.48),(.87,.043,.96/n-.015)) for j in range(n)],wood)
    if kind=='drums':
        for dz in [-.205,.205]:
            b.cyl('SteelDrum',(x,y+.49,z+dz),.196,.645,drum)
            for h in [.25,.62,.79]:b.cyl('DrumChime',(x,y+h,z+dz),.20,.022,galv)
    else:
        for dx in [-.209,.209]:
            for level in range(2):
                box(b,'KraftCarton',(x+dx,y+.31+level*.285,z),(.401,.279,.77),kraft)
        if b.lod=='near':
            for dx in [-.209,.209]:
                box(b,'CartonLabel',(x+dx,y+.60,z+.39),(.15,.084,.009),rooflight)
                boxes(b,'HandlingMarks',[((x+dx+(j-2)*.018,y+.605,z+.397),(.007,.045,.004)) for j in range(5)],frame)
        for dz in [-.24,.24]:
            box(b,'PackingBand',(x,y+.736,z+dz),(.825,.012,.028),wood)
            for dx in [-.409,.409]:box(b,'VerticalBand',(x+dx,y+.445,z+dz),(.014,.57,.028),wood)


def racks(b):
    # Racks flank the east dock lane, with a cross aisle at both side transfer pockets.
    for x in [-2.46,2.62]:
        for start,stop in ([(-4.26,-.86)] if x<0 else [(-4.26,-.86),(.90,1.98)]):
            count=2 if start<0 else 1
            for i in range(count+1):
                z=start+(stop-start)*i/count
                for dx in [-.47,.47]:
                    box(b,'RackUpright',(x+dx,3.17,z),(.075,3.93,.08),frame)
                    box(b,'Accent_RackFootGuard',(x+dx,1.47,z),(.123,.53,.14),safety_yellow)
                b.beam('RackEndBrace',(x-.46,1.33,z),(x+.46,2.68,z),.039,galv)
                b.beam('RackEndBrace',(x+.46,2.68,z),(x-.46,4.08,z),.039,galv)
            for level,y in enumerate([1.34,2.58,3.83]):
                for dx in [-.46,.46]:
                    box(b,'EnamelRackBeam',(x+dx,y,(start+stop)/2),(.092,.13,stop-start),orange)
                box(b,'RackGrid',(x,y+.049,(start+stop)/2),(.91,.037,stop-start),galv)
                for j in range(count):
                    if x<0 and level==2 and j==0:continue
                    pallet(b,x,y+.075,start+(j+.5)*(stop-start)/count,'drums' if (level+j)%3==1 else 'cartons')
    # The end rack faces the receiving lane, leaving a turning area at its foot.
    for x in [-1.49,-.05,1.58]:
        for z in [-4.43,-3.44]:
            box(b,'EndRackUpright',(x,3.12,z),(.084,3.82,.080),frame)
            box(b,'Accent_RackHeel',(x,1.43,z),(.135,.42,.13),safety_yellow)
    for level,y in enumerate([1.34,2.58,3.83]):
        for z in [-4.43,-3.44]:
            box(b,'EndRackBeam',(.045,y,z),(3.15,.137,.09),orange)
        box(b,'EndRackDeck',(.045,y+.051,-3.94),(3.13,.046,.97),steel)
        for x in [-.76,.79]:
            pallet(b,x,y+.076,-3.94,'drums' if level==1 and x<0 else 'cartons')
    for x in [.53,2.35]:
        box(b,'AisleLine',(x,1.205,1.91),(.055,.01,2.21),safety_yellow)


def transfers(b):
    for s,name in [(-1,'InfeedRollers'),(1,'OutfeedRollers')]:
        extent=port_back('goods_in' if s<0 else 'goods_out')[0]
        inside=s*2.74
        for dz in [-.397,.397]:
            box(b,'ConveyorChannel',((extent+inside)/2,.716,dz),(abs(extent-inside),.128,.060),steel)
        for x in [s*3.64,s*2.78]:
            for dz in [-.35,.35]:
                box(b,'MachineFoot',(x,.036,dz),(.17,.071,.16),cast)
                box(b,'ConveyorLeg',(x,.355,dz),(.087,.64,.083),frame)
        def rolls():
            for j in range(lod_pick(b,7,5,3)):
                f=(j+.5)/lod_pick(b,7,5,3)
                b.cyl('DrivenRoller',(extent*(1-f)+inside*f,.752,0),.048,.73,galv,axis='z')
        moving(b,name,((extent+inside)/2,.752,0),rolls)
        # A low scissor table spans the remaining gap to the 1.20 m floor.
        cx=s*2.42
        box(b,'LiftBed',(cx,.18,0),(.68,.11,1.02),frame)
        for dz in [-.34,.34]:
            for d in [-1,1]:
                b.beam('ScissorArm',(cx-d*.24,.28,dz),(cx+d*.24,.67,dz),.058,steel)
        box(b,'TransferDeck',(cx,.755,0),(.67,.088,.92),galv)
        for dz in [-.46,.46]:
            box(b,'TransferGuard',(s*3.04,.925,dz),(.89,.16,.035),galv)
            box(b,'Accent_TransferLiftEdge',(s*2.44,.84,dz),(.61,.105,.042),safety_yellow)
        b.cyl('DriveMotor',(s*3.25,.57,.47),.141,.34,siding,axis='x')
        for j in range(5):
            b.cyl('CoolingRib',(s*3.25+(j-2)*.049,.57,.47),.148,.016,steel,axis='x')
        box(b,'MotorSwitch',(s*3.39,1.16,.68),(.14,.26,.19),cabinet_grey)
        # Side endplates make the transfer class visible from the yard while
        # leaving the roller crown and the pallet opening clear.
        port=next(p for p in SPEC['ports'] if p['id']==('goods_in' if s<0 else 'goods_out'))
        port_fitting(b,port)
        fit=_PortFrame(b,port)
        for side in [-1,1]:
            fit.box('band',.012,.46,side*.454-.016,side*.454+.016,-.146,.028,port_band,True)
    pallet(b,-3.37,.81,0,'cartons')


def build(b):
    plinth(b)
    framing(b)
    envelope(b)
    roof_plant(b)
    racks(b)
    transfers(b)

export_candidate(build,port_markers())
