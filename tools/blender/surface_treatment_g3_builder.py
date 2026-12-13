"""TL4 six-station anodising line. West/east transfer, south operator aisle."""
from pathlib import Path
import sys

project = Path(sys.argv[sys.argv.index('--project') + 1])
exec(compile((project / 'tools/blender/surface_treatment_g2_builder.py').read_text(),
             'surface_treatment_g2_builder', 'exec'))

CENTRES = [-2.75, -1.65, -.55, .55, 1.65, 2.75]
LINE_Z = -.12
JIG_X = 1.65
AL = stainless
fluids[3] = paint('AnodisingDye')


def grating(b, name, x, y, z, width, depth):
    pitch = lod_pick(b, .065, .095, .21)
    n = math.ceil(width / pitch)
    boxes(b, name+'_Bars', [((x-width/2+(i+.5)*width/n,y,z),(.021,.040,depth)) for i in range(n)], steel)
    boxes(b, name+'_Ties', [((x,y-.018,z+dz),(width,.028,.027)) for dz in [-depth*.4,0,depth*.4]], forged)


def skid_frame(b,name,x,z,w,d,h):
    for dx in [-w/2,w/2]:
        for dz in [-d/2,d/2]:
            bolted_foot(b,name,x+dx,z+dz,.17,.17)
            box(b,name+'_Post',(x+dx,(h+.25)/2,z+dz),(.068,h-.25,.068),steel)
        for y in [.35,h]:
            box(b,name+'_Crossrail',(x+dx,y,z),(.075,.08,d+.08),steel)
    for dz in [-d/2,d/2]:
        for y in [.35,h]:
            box(b,name+'_Longrail',(x,y,z+dz),(w+.08,.08,.082),steel)


def foundation_g3(b):
    box(b,'CastSlab',(0,.105,0),(9.98,.21,5.98),stone)
    box(b,'ProcessBund',(0,.35,LINE_Z),(6.82,.28,2.24),stone)
    for z in [-1.25,1.00]:
        box(b,'CatchChannel',(0,.504,z),(6.78,.038,.21),lining)
        grating(b,'CatchGrille',0,.545,z,6.78,.20)
        box(b,'BundKerb',(0,.57,z+(-.115 if z<0 else .115)),(6.82,.16,.06),stone)
    for x in [-3.38,3.38]:
        box(b,'PlinthEnd',(x,.56,LINE_Z),(.09,.16,2.28),stone)
    for z in [1.04,1.89]:
        box(b,'WalkStringer',(0,.59,z),(6.83,.12,.079),steel)
        for x in [-3.29,-1.65,0,1.65,3.29]:
            box(b,'WalkPost',(x,.422,z),(.075,.42,.08),steel)
    grating(b,'OperatorWalk',0,.685,1.46,6.84,.90)
    # Open stairs at both ends, approached from the east and west.
    for sign in [-1,1]:
        for i in range(2):
            x=sign*(3.54+.24*i); y=.53-.16*i
            grating(b,'WalkStep',x,y,1.46,.245,.85)
            for z in [1.07,1.85]:
                box(b,'StepSeat',(x,(.21+y)/2,z),(.25,y-.21,.06),steel)
        x=sign*3.98
        b.cyl('Accent_Guardrail_Bollard',(x,.75,1.86),.071,1.05,safety_yellow)
        b.cyl('BollardReflector',(x,1.12,1.86),.074,.064,forged)
    handrail(b,'Accent_Guardrail_South',[(-3.38,1.91),(3.38,1.91)],.70,.94,safety_yellow,post_spacing=1.19)
    box(b,'Accent_Guardrail_Toe',(0,.797,1.91),(6.80,.18,.044),safety_yellow)
    for j in range(6 if b.lod!="far" else 0):
        x=-2.82+j*1.13
        # Welded mesh inserts behind the yellow rails.
        rods=[((x+(i-5)*.092,1.10,1.901),(.011,.49,.014)) for i in range(11)]
        rods += [((x,.91+i*.09,1.901),(1.08,.011,.014)) for i in range(5)]
        boxes(b,'WalkMesh',rods,steel)
    for sign,port in [(-1,'parts_in'),(1,'parts_out')]:
        deck(b,port,sign*4.18,1.61)
        port_fitting(b,port,own_body=True,width=.82,band_u=.01)


def jig(b,name,x,y,z):
    box(b,name+'_TitaniumSpine',(x,y,z),(.637,.065,.10),AL)
    for dx in [-.295,.295]:
        box(b,name+'_TitaniumStile',(x+dx,y-.44,z),(.038,.89,.039),steel)
    for tier in range(3):
        top=y-.18-tier*.255
        box(b,name+'_HangerBar',(x,top,z),(.64,.037,.035),AL)
        for i in range(lod_pick(b,6,5,3)):
            xx=x+(i-(lod_pick(b,6,5,3)-1)/2)*.102
            rod(b,name+'_SpringClip',(xx,top,z),(xx,top-.072,z+.023),.012,steel)
            annulus(b,name+'_AlloyClevis',(xx,top-.115,z+.023),'z',.022,.046,.035,AL,n=lod_pick(b,16,10,7))
            box(b,name+'_MachinedTab',(xx,top-.164,z+.023),(.040,.047,.035),AL)


def cell_line(b):
    for i,x in enumerate(CENTRES):
        for sign in [-1,1]:
            for xx,z,w,d in [(x,LINE_Z+sign*.90,1.01,.052),(x+sign*.481,LINE_Z,.052,1.80)]:
                box(b,'Hero_CellShell',(xx,1.16,z),(w,1.32,d),steel)
                box(b,'Hero_OrangePanels',(xx,1.425,z),(w+.018,.72,d+.018),blue)
                box(b,'Hero_RubberLip',(xx,1.81,z),(w+.04,.09,d+.04),lining)
                box(b,'Hero_FoldedLip',(xx,1.883,z),(w+.068,.052,d+.069),AL)
            for dx in [-.438,.438]:
                xx=x+dx;zz=LINE_Z+sign*.939
                box(b,'Tank_Stiffener',(xx,1.22,zz),(.043,1.29,.031),steel)
                for yy in [.66,.97,1.33,1.68]:stud(b,'Tank_Stud',(xx,yy,zz+sign*.024),'z',.017)
        liquid=[fluids[0],fluids[1],fluids[2],fluids[2],fluids[3],fluids[4]][i]
        wet_surface(b,'ProcessLiquid',x,LINE_Z,1.766,.905,1.735,liquid)
        if i<5:
            xx=x+.55
            box(b,'DragoutTray',(xx,1.60,LINE_Z),(.083,.027,1.70),AL)
            for dx in [-.040,.040]:box(b,'TrayFlange',(xx+dx,1.635,LINE_Z),(.012,.068,1.70),steel)
        if i in (2,3):
            # Thin, irregular bright crests above the two active spargers.
            if b.lod!='far':
                for j in range(lod_pick(b,24,10,0)):
                    xx=x-.18+.074*math.sin(j*1.93)
                    zz=LINE_Z-.72+(j+.5)*1.44/lod_pick(b,24,10,1)
                    ring=.023+.013*(.5+.5*math.sin(j*2.31))
                    annulus(b,'AgitationCrest',(xx,1.779,zz),'y',ring*.79,ring,.004,fluids[1],n=10)
            for sign in [-1,1]:
                side=x+sign*.393
                box(b,'CathodeRail',(side,1.979,LINE_Z),(.055,.065,1.77),AL)
                for j in range(5):
                    zz=LINE_Z-.66+j*.33
                    box(b,'CathodePlate',(side,1.60,zz),(.026,.66,.239),AL)
                    box(b,'PlateClamp',(side,1.939,zz),(.065,.10,.075),AL)
                    stud(b,'ClampNut',(side,1.998,zz),r=.022)
            for sign,mat in [(-1,AL),(1,porcelain)]:
                xx=x+sign*.259
                box(b,'SocketCeramicBase',(x+sign*.369,1.93,LINE_Z),(.265,.075,.14),porcelain)
                box(b,'RackRest',(xx,2.00,LINE_Z),(.104,.07,.13),mat)
            if i==2:jig(b,'ImmersedAnodeRack',x,2.065,LINE_Z)
        if i==5:
            for zz in [-.73,-.34,.05,.44]:
                box(b,'SealJacketBand',(x+.519,1.17,zz),(.026,1.18,.05),AL)
            flange(b,'HeaterFlange',(x+.26,1.925,.68),'y',.110,.056,6,AL)
            box(b,'HeaterHousing',(x+.26,2.04,.68),(.19,.18,.165),cabinet_grey)
            pipe_run(b,'HeaterConduit',[(x+.26,2.06,.755),(x+.26,2.06,.86),(x+.26,.80,.86),(x+.26,.80,.812)],.028,cable_black)
            box(b,'HeaterTerminal',(x+.26,.80,.818),(.22,.20,.09),steel)


def lifting_station(b):
    z=LINE_Z
    for x in [-4.23,4.23]:
        for zz in [-.96,.79]:
            bolted_foot(b,'ColumnFoot',x,zz,.43,.40)
            i_beam(b,'HandlingPortal',(x,.28,zz),(x,6.10,zz),.21,.22,steel)
            for j in range(4):
                box(b,'Accent_Hazard_Sleeve',(x,2.30+j*.225,zz),(.226,.116,.228),safety_yellow)
            for y in [2.54,4.71,5.88]:
                box(b,'ColumnGusset',(x,y,zz+.118),(.20,.31,.028),steel)
                for dx in [-.066,.066]:
                    for dy in [-.096,.096]:stud(b,'GussetBolt',(x+dx,y+dy,zz+.14),'z',.023)
            inner=x+(.85 if x<0 else -.85)
            b.beam('PortalKnee',(x,4.91,zz),(inner,6.05,zz),.132,steel)
        for zz in [-.96,.79]:
            box(b,'KneeLongitudinalSeat',(x+(.42 if x<0 else -.42),6.05,zz),(1.05,.15,.16),steel)
        i_beam(b,'Portal_Header',(x,6.09,-1.13),(x,6.09,.94),.25,.21,steel)
    box(b,'Hero_RunwayWeb',(0,6.32,z),(8.58,.43,.13),blue)
    for y in [6.105,6.55]:
        box(b,'Hero_RunwayFlange',(0,y,z),(8.64,.083,.37),blue)
    for xx in [-4.17,4.17]:
        box(b,'TrolleyEndStop',(xx,6.62,z),(.11,.13,.37),forged)
    for xx in [-4.23,-2.0,0,2.0,4.23]:
        box(b,'MessengerBracket',(xx,6.48,z+.32),(.068,.089,.56),steel)
    rod(b,'Messenger',(-4.23,6.48,z+.57),(4.23,6.48,z+.57),.035,steel)
    pitch=(JIG_X+4.23)/7
    for j in range(7):
        left=-4.23+j*pitch
        pts=[(left+pitch*i/12,6.48-.97*math.sin(math.pi*i/12),z+.57) for i in range(13)]
        lean_tube(b,'Accent_Festoon_Drop',pts,.039,lod_pick(b,9,7,5),cable_black)
        b.cyl('FestoonRunner',(left,6.52,z+.57),.061,.095,steel,axis='z')
    pipe_run(b,'FestoonPowerIn',[(-4.23,6.48,z+.57),(-4.23,6.48,.79),(-4.23,1.55,.79)],.035,cable_black)
    box(b,'SupplyDisconnect',(-4.23,1.54,.89),(.23,.32,.17),cabinet_grey)
    x=JIG_X
    def trolley():
        for dz in [-.26,.26]:
            box(b,'TrolleyCheeks',(x,6.63,z+dz),(.88,.63,.10),blue)
            for dx in [-.29,.29]:
                b.cyl('Wheel',(x+dx,6.749,z+dz*.57),.155,.086,steel,axis='z')
                b.cyl('WheelBearing',(x+dx,6.749,z+dz*1.22),.09,.098,forged,axis='z')
        box(b,'CarriageCap',(x,6.977,z),(.98,.090,.81),blue)
        finned_machine(b,'TravelGearedMotor',x+.22,6.82,z+.49,.165,.49)
        for dx in [-.29,.29]:
            box(b,'StationaryOuterGuide',(x+dx,5.82,z+.34),(.143,1.76,.155),steel)
            for yy in [4.98,5.35,6.13]:
                box(b,'GuideRollerShoe',(x+dx,yy,z+.35),(.192,.135,.207),forged)
        # Guarded ribbon hoist drive on the carriage, above the telescoping section.
        box(b,'LiftGearEnclosure',(x,5.710,z+.23),(.83,.640,.34),blue)
        # The upper casting steps around the fixed runway flange.
        box(b,'LiftGearUpperCasting',(x,6.210,z+.315),(.83,.360,.170),blue)
        box(b,'RemovableGearCover',(x,5.89,z+.414),(.73,.87,.036),steel)
        for xx in [x-.302,x+.302]:
            for yy in [5.54,6.24]:stud(b,'CoverFastener',(xx,yy,z+.444),'z',.025)
        boxes(b,'GearcaseLouvres',[((x,5.73+j*.083,z+.447),(.49,.028,.022)) for j in range(5)],forged)
        b.cyl('LiftDrum',(x,6.69,z+.36),.135,.47,forged,axis='x')
        pipe_run(b,'FestoonTail',[(x,6.48,z+.57),(x+.28,6.05,z+.57),(x+.28,6.33,z+.30)],.035,cable_black)
        pipe_run(b,'MastSupplyLoop',[(x-.33,6.96,z),(x-.33,7.14,z),(x-.09,7.14,z),(x-.09,6.96,z)],.034,cable_black)
    moving(b,'HoistCarriage',(x,6.70,z),trolley)
    def mast():
        for dx in [-.29,.29]:
            box(b,'TelescopingGuide',(x+dx,4.61,z+.34),(.086,2.60,.089),AL)
            box(b,'SpreaderReturn',(x+dx,3.35,z+.16),(.097,.113,.46),steel)
            rod(b,'LiftRope',(x+dx*.62,6.68,z+.39),(x+dx*.62,3.38,z+.39),.018,steel)
            box(b,'InsulatedPickup',(x+dx,3.22,z),(.11,.22,.102),porcelain)
        box(b,'LoadEqualizer',(x,3.37,z+.36),(.76,.121,.129),steel)
        jig(b,'LiftedAnodeJig',x,3.106,z)
    moving(b,'HoistMast',(x,3.37,z),mast)


def cabinet_and_bus(b):
    x,z=-3.89,-2.00
    box(b,'RectifierPlinth',(x,.30,z),(1.65,.18,1.10),stone)
    box(b,'RectifierEnclosure',(x,1.46,z),(1.55,2.15,.93),cabinet_grey)
    for i in [-1,1]:
        xx=x+i*.38
        box(b,'RectifierDoor',(xx,1.46,z+.481),(.731,1.99,.041),steel if i<0 else cabinet_grey)
        if i<0:
            boxes(b,'RectifierLouvres',[((xx,.71+j*.092,z+.518),(.58,.048,.055)) for j in range(18)],lining)
        else:
            for dx in [-.164,.164]:
                box(b,'InstrumentBezel',(xx+dx,2.13,z+.514),(.258,.21,.041),forged)
                gauge(b,'Accent_Instruments_DC',(xx+dx,2.13,z+.548),'z',.087,face=porcelain)
            for j in range(3):
                b.cyl('RampTimer',(xx-.23+j*.217,1.76,z+.54),.060,.095,forged,axis='z')
            box(b,'IsolatorLever',(xx,1.32,z+.557),(.065,.215,.08),signal_red)
        for yy in [.72,2.2]:box(b,'CabinetHinge',(xx-.32,yy,z+.516),(.046,.12,.04),steel)
    boxes(b,'RectifierCoolingFins',[((x-.65+.073*i,1.50,z-.52),(.028,1.74,.14)) for i in range(19)],AL)
    for k in [0,1]:
        zz=-1.055-k*.18; h=2.24+k*.20
        for xx in [-1.18,.05,1.13]:
            # Separate end fittings leave a solid ceramic section between bar and frame.
            seat=h-.29
            y0=.51
            box(b,'BusFoot',(xx,y0,zz),(.21,.06,.18),steel)
            box(b,'BusBracket',(xx,(y0+seat)/2,zz),(.057,seat-y0,.062),steel)
            box(b,'BusSeat',(xx,seat,zz),(.18,.038,.15),steel)
            b.cyl('InsulatorLowerCap',(xx,seat+.034,zz),.067,.035,steel)
            b.cyl('InsulatorCore',(xx,h-.149,zz),.060,.197,porcelain)
            for j in range(4):
                b.cyl('BusPorcelainShed',(xx,h-.22+j*.047,zz),.087,.028,porcelain)
            b.cyl('InsulatorUpperCap',(xx,h-.061,zz),.069,.032,AL)
        box(b,'BareAluminiumBus',(0,h,zz),(2.6,.095,.091),AL)
        for xx in [-1.18,.05,1.13]:
            box(b,'BarSplice',(xx,h+.055,zz),(.22,.029,.13),AL)
            for dx in [-.063,.063]:stud(b,'BarBolt',(xx+dx,h+.085,zz),r=.023)
        yy=2.05+k*.32
        for d in [-.054,.054]:
            pipe_run(b,'Accent_DCLeads_ToBus',[(x+.25+k*.30,2.525,z+d),(x+.25+k*.30,2.68+.13*k,z+d),(x+.25+k*.30,2.68+.13*k,zz+d),(x+.25+k*.30,h,zz+d),(-1.26,h,zz+d),(-1.26,h,zz)],.031,cable_black)
    for x in CENTRES[2:4]:
        # Positive feed on an insulated shelf below the negative side rails.
        xx=x-.259
        pipe_run(b,'PositiveWorkContact',[(xx,2.24,-1.055),(xx,2.24,-.967),(xx,2.00,-.967),(xx,2.00,LINE_Z)],.026,AL)
        for side in [x-.393,x+.393]:
            pipe_run(b,'NegativeCathodeFeed',[(side,2.44,-1.235),(side,2.44,-1.35),(side,1.979,-1.35),(side,1.979,-.99)],.027,AL)


def chiller(b):
    x,z=-1.83,-2.26
    skid_frame(b,'ChillerSkid',x,z,2.13,1.10,2.10)
    for xx in [x-.81,x-.23]:
        b.cyl('RefrigerantReceiver',(xx,.87,z),.198,.75,AL,axis='z')
        for dz in [-.26,.26]:
            annulus(b,'ReceiverBand',(xx,.87,z+dz),'z',.19,.215,.046,steel,n=20)
            box(b,'ReceiverFoot',(xx,.60,z+dz),(.19,.46,.089),steel)
    xx=x+.47
    box(b,'CompressorBed',(xx,.47,z),(.74,.18,.72),steel)
    finned_machine(b,'ScrollCompressor',xx,.86,z,.235,.54,material=lining)
    for i in range(2):
        px=x-.85+i*.40
        pipe_run(b,'RefrigerantBend',[(xx,1.04,z+i*.09),(xx,1.45+i*.13,z+i*.09),(px,1.45+i*.13,z+i*.09),(px,1.05,z+i*.09)],.030,copper)
    box(b,'AirCondenserCase',(x,2.23,z),(2.22,.34,1.18),steel)
    for sign in [-1,1]:
        boxes(b,'AirCondenserLouvres',[((x,2.115+j*.064,z+sign*.600),(2.11,.025,.039)) for j in range(5)],lining)
    fx=x-.29
    b.cyl('FanRecess',(fx,2.418,z),.457,.03,forged)
    annulus(b,'CondenserShroud',(fx,2.488,z),'y',.426,.465,.15,AL,n=lod_pick(b,64,36,20))
    def fanwheel():
        b.cyl('CondenserHub',(fx,2.493,z),.091,.077,steel)
        for j in range(7):
            angle=math.tau*j/7
            pts=[(.075,-.08),(.388,.13),(.41,.48),(.15,.57)]
            verts=[(fx+r*math.cos(angle+a),2.475+.055*(i%2),z+r*math.sin(angle+a)) for i,(r,a) in enumerate(pts)]
            verts += [(vx,vy+.014,vz) for vx,vy,vz in verts]
            faces=[(0,3,2,1),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
            surface(b,'CondenserVane',verts,faces,steel,False)
    moving(b,'CondenserFan',(fx,2.493,z),fanwheel)
    for rad in [.15,.27,.39]:
        annulus(b,'WireFanGuard',(fx,2.574,z),'y',rad-.006,rad+.006,.011,forged,n=lod_pick(b,48,28,14))
    for j in range(4):
        aa=math.pi*j/4
        rod(b,'FanGuardStay',(fx-.457*math.cos(aa),2.575,z-.457*math.sin(aa)),(fx+.457*math.cos(aa),2.575,z+.457*math.sin(aa)),.009,steel)
    for i in range(13):
        box(b,'PlateExchangerLeaves',(x+.77,.95,z+.24+i*.019),(.41,.72,.013),AL)
    liquid_drive(b,'ChilledWaterPump',x+.47,.59,z-.30)
    pipe_run(b,'PlateOutletToPump',[(x+.78,.70,z+.35),(x+.78,.70,z+.01),(x+.39,.70,z+.01),(x+.39,.59,z-.30),(x+.42,.59,z-.30)],.043,steel)
    for i in [0,1]:
        zz=-1.64-i*.16; yy=1.30+i*.21
        start=(x+.47,.69,z-.30) if i==0 else (x+.77,1.20,z+.37)
        pipe_run(b,'CoolingHeader',[start,(start[0],yy,start[2]),(start[0],yy,zz),(1.02,yy,zz)],.049,AL)
        for xx in [-.88,-.25,.34,.91]:
            b.cyl('ChilledLineBand',(xx,yy,zz),.052,.086,fluids[1],axis='x')
        for tx in CENTRES[2:4]:
            side=tx+.257
            pipe_run(b,'BathCoilBranch',[(side,yy,zz),(side,yy,-1.52+i*.1),(side,1.91+i*.08,-1.52+i*.1),(side,1.91+i*.08,-.87+i*.13),(side,1.24,-.87+i*.13)],.025,AL)
    for tx in CENTRES[2:4]:
        xx=tx+.257
        pipe_run(b,'ImmersedCoil',[(xx,1.24,-.87),(xx,1.05,-.87),(xx,1.05,.51),(xx,.91,.51),(xx,.91,-.74),(xx,1.24,-.74)],.025,AL)
    box(b,'AcousticBlower',(.46,.74,-2.33),(1.02,.92,.87),steel)
    boxes(b,'BlowerAirIntake',[((.46,.53+i*.073,-2.787),(.72,.032,.047)) for i in range(7)],forged)
    pipe_run(b,'AirAgitationHeader',[(.46,1.13,-2.33),(.46,1.70,-2.33),(1.22,1.70,-2.33),(1.22,1.70,-1.50),(-.82,1.70,-1.50)],.049,AL)
    for tx in CENTRES[2:4]:
        xx=tx-.18
        pipe_run(b,'AirSpargeTube',[(xx,1.70,-1.5),(xx,1.96,-1.5),(xx,1.96,-.84),(xx,.69,-.84),(xx,.69,.64)],.025,steel)


def extraction(b):
    x,z=3.12,-2.17
    for xx in [-2.81,-.96,1.08,2.89]:
        box(b,'HoodStandard',(xx,1.55,-1.38),(.074,2.25,.075),steel)
    # A continuous slot beneath the folded intake lip. Short risers join the plenum to the trunk.
    box(b,'HoodPlenum',(0,2.79,-1.40),(6.45,.62,.53),steel)
    box(b,'HoodSlot',(0,2.59,-1.122),(6.36,.091,.04),forged)
    box(b,'HoodLowerLip',(0,2.53,-1.12),(6.42,.054,.102),AL)
    for xx in [-3.1,-2.07,-1.03,0,1.03,2.07,3.10]:
        box(b,'HoodSeam',(xx,2.80,-1.115),(.036,.52,.028),AL)
        for yy in [2.64,2.98]:stud(b,'HoodRivet',(xx,yy,-1.088),'z',.019)
    for xx in [-1.48,.0,1.47]:
        b.cyl('ExtractorTakeoff',(xx,3.26,-1.41),.178,.34,AL)
        flange(b,'TakeoffCollar',(xx,3.10,-1.41),'y',.214,.039,6,steel)
    pipe(b,'AcidFumeTrunk',[(-1.69,3.44,-1.41),(2.17,3.44,-1.41),(2.17,3.44,z),(2.17,2.13,z),(x-.42,2.13,z)],.222,AL,bend=.29)
    for xx in [-1.43,-.85,-.27,.31,.89,1.47,1.94]:
        annulus(b,'DuctSlipJoint',(xx,3.44,-1.41),'x',.215,.235,.038,steel,n=lod_pick(b,40,24,14))
    b.cyl('ScrubberPlinth',(x,.35,z),.62,.28,stone)
    b.cyl('PackedTower',(x,2.11,z),.477,3.20,steel)
    b.cyl('ScrubberOrangeCrown',(x,3.33,z),.491,.98,blue)
    for y in [.57,.77,1.56,2.47,2.85,3.80]:
        flange(b,'ScrubberRing',(x,y,z),'y',.511,.051,10,AL)
    for yy in [1.04,2.21]:
        flange(b,'ScrubberAccessPlate',(x,yy,z+.466),'z',.16,.060,8,steel)
    xx=x+.39
    for yy in [1.06,2.43]:
        pipe_run(b,'SightGlassElbow',[(xx,yy,z+.20),(xx,yy,z+.40)],.035,steel)
    rod(b,'SightGlass',(xx,1.06,z+.4),(xx,2.43,z+.4),.037,fluids[1])
    px=x+.75
    liquid_drive(b,'SprayPumpBody',px,.67,z-.12)
    def drive():
        b.cyl('SprayPumpShaft',(px+.15,.67,z-.12),.051,.14,AL,axis='x')
    moving(b,'ScrubberPump',(px+.15,.67,z-.12),drive)
    pipe_run(b,'ScrubberPumpSuction',[(x+.39,.76,z),(px-.13,.76,z),(px-.13,.67,z-.12),(px-.06,.67,z-.12)],.047,steel)
    pipe_run(b,'SprayRiser',[(px,.73,z-.12),(px,3.49,z-.12),(x+.44,3.49,z-.12)],.045,steel)
    # Bolted demister cassette above the packing, with its own lift-off lid.
    b.cyl('MistEliminatorCase',(x,4.09,z),.465,.57,blue)
    flange(b,'MistEliminatorLid',(x,4.39,z),'y',.494,.064,12,AL)
    for dx in [-.29,.29]:
        pipe_run(b,'DemisterLiftingEye',[(x+dx-.045,4.41,z),(x+dx-.045,4.52,z),(x+dx+.045,4.52,z),(x+dx+.045,4.41,z)],.018,steel)
    flange(b,'ScrubberOutlet',(x,4.43,z),'y',.248,.09,8,AL)
    # Axial fan on the clean outlet has a flanged suction and a duct on the discharge.
    pipe(b,'CleanSideSwanNeck',[(x,4.43,z),(x,4.93,z),(2.11,4.93,z),(2.11,4.29,z),(1.52,4.29,z)],.210,AL,bend=.32)
    b.cyl('ExtractFanHousing',(1.27,4.29,z),.253,.54,steel,axis='x')
    for xx in [1.02,1.52]:flange(b,'FanCoupling',(xx,4.29,z),'x',.276,.044,8,AL)
    target=port_back('fume_out')
    pipe(b,'CleanDischarge',[(1.02,4.29,z),(.61,4.29,z),(.61,3.2,z),(target[0],3.2,z),target],.211,AL,bend=.27)
    for xx in [1.25,2.05]:
        box(b,'FanPipeStool',(xx,2.10,z),(.093,3.75,.087),steel)
        box(b,'FanSaddle',(xx,4.06,z),(.28,.12,.34),steel)


def services(b):
    # Four independently piped service sockets, with metering and two shut spare positions.
    bx,bz=.05,2.45
    skid_frame(b,'ValvePanel',bx,bz,1.83,.26,1.56)
    box(b,'PanelBack',(bx,1.17,bz),(1.79,.77,.063),AL)
    for i,(key,tx,mat) in enumerate([('alkali_in',CENTRES[0],steel),('acid_in',CENTRES[2],signal_red),('dye_in',CENTRES[4],fluids[3]),('water_in',1.31,fluids[1])]):
        xx=bx-.74+i*.346;zz=2.66+i*.060
        port=port_back('liquor_area__'+key)
        # Individual elevations keep lateral pipes separated within the service rail.
        y=.53+i*.108; feedz=bz+.12
        pipe_run(b,'IsolatedSocketLead',[port,(port[0],port[1],zz),(port[0],y,zz),(xx,y,zz),(xx,y,feedz),(xx,1.47,feedz)],.026,steel)
        valve(b,'MeterIsolation',(xx,.84,feedz),'y',.029,stem='z',stem_length=.062,wheel_r=.055,m=mat)
        b.cyl('MeterGlass',(xx,1.11,feedz),.045,.238,fluids[1])
        for yy in [.98,1.24]:
            b.cyl('MeterUnion',(xx,yy,feedz),.055,.048,AL)
        gauge(b,'Accent_Instruments_Flow',(xx,1.405,feedz+.034),'z',.077,m=forged,face=porcelain)
        if key=='water_in':
            pipe_run(b,'FreshWaterFill',[(xx,1.47,feedz),(xx,1.87,feedz),(1.32,1.87,feedz),(1.32,1.87,2.38),(1.32,1.75,2.38)],.028,steel)
        elif key=='dye_in':
            pipe_run(b,'DyeSupplyToPot',[(xx,1.47,feedz),(xx,1.68,feedz),(xx,1.68,2.85),(2.08,1.68,2.85),(2.08,1.68,2.46),(2.08,1.54,2.46)],.026,AL)
        else:
            lane=.295+i*.079; drop_z=.93-i*.07
            pipe_run(b,'DosingDelivery',[(xx,1.47,feedz),(xx,1.55,feedz),(xx,1.55,bz-.08),(xx,lane,bz-.08),(tx+.15,lane,bz-.08),(tx+.15,lane,drop_z),(tx+.15,2.0,drop_z),(tx+.15,2.0,.60),(tx+.15,1.89,.60)],.026,AL)
            if key=='acid_in':
                pipe_run(b,'DesmutAcidFeed',[(tx+.15,lane,1.99),(-1.49,lane,1.99),(-1.49,lane,.89),(-1.49,2.0,.89),(-1.49,2,.65),(-1.49,1.89,.65)],.026,AL)
                valve(b,'DesmutMeter',(-1.49,1.06,.89),'y',.026,stem='z',stem_length=.045,wheel_r=.057,m=steel)
                pipe_run(b,'SecondAcidBathBranch',[(tx+.15,lane,.93),(CENTRES[3]+.15,lane,.93),(CENTRES[3]+.15,2.0,.93),(CENTRES[3]+.15,2.0,.60),(CENTRES[3]+.15,1.89,.60)],.026,AL)
    for xx in [bx+.57,bx+.76]:flange(b,'BlankMeterSocket',(xx,1.12,bz+.065),'z',.076,.04,6,steel)
    x,z=1.45,2.45
    skid_frame(b,'BreakTankStand',x,z,.60,.48,1.19)
    for sign in [-1,1]:
        box(b,'BreakTankWall',(x+sign*.32,1.42,z),(.039,.43,.52),AL)
        box(b,'BreakTankWall',(x,1.42,z+sign*.247),(.64,.43,.03),AL)
    box(b,'BreakTankBottom',(x,1.21,z),(.64,.04,.51),AL)
    wet_surface(b,'BreakTankWater',x,z,1.55,.606,.46,fluids[1])
    liquid_drive(b,'RinseDeliveryPump',1.35,.61,2.34)
    pipe_run(b,'FloodedSuction',[(1.38,1.21,2.33),(1.38,.91,2.33),(1.23,.91,2.33),(1.23,.61,2.34),(1.30,.61,2.34)],.037,steel)
    pipe_run(b,'RinseDelivery',[(1.35,.68,2.34),(1.35,.74,2.34),(1.35,.74,2.12),(1.35,.32,2.12),(-2.20,.32,2.12),(-2.20,.32,.81),(-2.20,2.01,.81),(-2.20,2.01,.51),(-2.20,1.91,.51)],.038,AL)
    # Dye colour is stirred in an open pot and pumped over the fifth station.
    px,pz=2.18,2.50
    skid_frame(b,'DyeStand',px,pz,.44,.46,.88)
    b.cyl('DyePotBottom',(px,.93,pz),.251,.061,AL)
    annulus(b,'DyePotWall',(px,1.19,pz),'y',.233,.252,.52,AL,n=lod_pick(b,40,22,14))
    b.cyl('DyeSolution',(px,1.36,pz),.232,.022,fluids[3])
    box(b,'MixerBearingBridge',(px,1.47,pz+.070),(.51,.046,.10),steel)
    b.cyl('DyeStirrerMotor',(px,1.60,pz+.067),.071,.23,steel)
    rod(b,'AgitatorSpindle',(px,1.01,pz+.067),(px,1.52,pz+.067),.014,AL)
    box(b,'AgitatorPaddle',(px,1.06,pz+.067),(.27,.066,.026),AL)
    liquid_drive(b,'DyeMeteringPump',2.07,.58,2.12)
    pipe_run(b,'DyePotSuction',[(px,.92,pz),(px,.72,pz),(1.98,.72,pz),(1.98,.58,2.12),(2.02,.58,2.12)],.026,AL)
    pipe_run(b,'DyeBathDelivery',[(2.07,.65,2.12),(2.07,.71,2.12),(2.07,.71,2.00),(2.07,.40,2.00),(1.79,.40,2.00),(1.79,.40,.87),(1.79,2.0,.87),(1.79,2.0,.60),(1.79,1.89,.60)],.026,AL)
    # Removable grating over sump and a separately supported vertical spindle pump.
    x,z=3.29,2.48
    box(b,'SumpCurb',(x,.425,z),(1.53,.42,.90),stone)
    box(b,'SumpRecess',(x,.638,z),(1.41,.018,.78),forged)
    grating(b,'SumpGrid',x,.678,z,1.41,.78)
    box(b,'SumpEdgeGutter',(3.43,.495,1.29),(.12,.037,1.55),lining)
    b.cyl('SumpSpindle',(x,1.04,z),.099,.76,AL)
    flange(b,'SumpMount',(x,.73,z),'y',.204,.071,8,steel)
    b.cyl('SumpMotor',(x,1.61,z),.154,.41,steel)
    for j in range(5):
        annulus(b,'VerticalMotorFins',(x,1.48+j*.064,z),'y',.149,.169,.023,forged,n=18)
    moving(b,'SumpPump',(x,1.36,z),lambda:b.cyl('SumpSpindleCoupling',(x,1.36,z),.076,.19,AL))
    tip=port_back('spent_out')
    pipe_run(b,'SpentLiquorDelivery',[(x,.93,z),(4.69,.93,z),(4.69,.37,z),(4.69,.37,-2.51),(tip[0],.37,-2.51),(tip[0],tip[1],-2.51),tip],.051,steel)
    # Beneath the transfer deck, the delivery crosses transversely under the rolls.
    pipe_run(b,'ScrubberBlowdown',[(3.47,.79,-1.91),(3.61,.79,-1.69),(3.61,.39,-1.69),(3.61,.39,2.31)],.029,lining)
    box(b,'pHMeterPost',(3.96,1.07,z),(.079,1.66,.08),steel)
    box(b,'Accent_Instruments_pH',(3.96,1.81,z),(.35,.31,.18),cabinet_grey)
    gauge(b,'Meter',(3.96,1.81,z+.09),'z',.101,face=porcelain)


def accessories(b):
    x,z=-3.95,2.44
    skid_frame(b,'JigStore',x,z,1.37,.64,1.99)
    for xx in [x-.47,x+.47]:
        box(b,'StoreRail',(xx,1.96,z),(.061,.065,.69),steel)
    for off in ([-.21,.02,.24] if b.lod!="far" else [.24]):
        jig(b,'StoredTitaniumJig',x,1.93,z+off)
        for dx in [-.33,.33]:
            box(b,'JigStoreTab',(x+dx*1.17,1.882,z+off),(.22,.039,.078),steel)
    # Centre the receiving saddle inside each trolley buffer.
    for sx in [-3.61,3.61]:
        # Longitudinal pallet runners bridge several rollers beneath both cross-feet.
        for dz in [-.17,.17]:
            box(b,'TransferPalletRunner',(sx,.817,LINE_Z+dz),(.87,.041,.081),steel)
        for dx in [-.27,.27]:
            box(b,'TransferFoot',(sx+dx,.854,LINE_Z),(.13,.095,.49),forged)
            for dz in [-.16,.16]:
                box(b,'CradleStile',(sx+dx,1.39,LINE_Z+dz),(.041,1.03,.048),steel)
            box(b,'CradleSeat',(sx+dx,1.928,LINE_Z),(.13,.064,.41),porcelain)
        if sx>0:jig(b,'FinishedBatch',sx,1.991,LINE_Z)
    x,z=4.61,1.37
    bolted_foot(b,'SignalPost',x,z,.28,.27)
    b.cyl('SignalPost',(x,1.80,z),.052,3.10,steel)
    for i,material in enumerate([beacon_green,beacon_amber,signal_red]):
        yy=3.30+i*.145
        b.cyl('Accent_Signal_Lens',(x,yy,z),.085,.128,material)
        b.cyl('SignalLip',(x,yy+.067,z),.091,.022,forged)
    b.cyl('HornBell',(x,2.95,z+.10),.09,.16,forged,axis='z')


def build_g3(b):
    foundation_g3(b)
    cell_line(b)
    lifting_station(b)
    cabinet_and_bus(b)
    chiller(b)
    extraction(b)
    services(b)
    accessories(b)
    for obj in b.col.objects:
        if obj.type=='MESH' and stone in list(obj.data.materials):
            industrial_finishes.concrete_uv(obj)


export_candidate(build_g3,port_markers(),parents={'HoistMast':'HoistCarriage'})
