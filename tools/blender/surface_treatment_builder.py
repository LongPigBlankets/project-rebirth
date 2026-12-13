"""Surface Treatment G1. Axes are east, up, south in metres."""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes

assert SPEC['id'] == 'surface_treatment_g1', 'Only the G1 pickling house is modelled'
PIVOTS.clear()
forged = paint('ForgedIron')
lead = paint('LabLead')
water = paint('RinseBath')
pickle_liquor = paint('PickleBath')
lime = paint('LimeBath')
stone = paint('FineConcrete')
for material, finish in [(forged, 'ForgedIron'), (lead, 'SheetGrey'), (stone, 'FineConcrete')]:
    industrial_finishes.bind(material, project, finish)
# Bake the surface colour into local maps so the game and editable source agree.
import numpy as np


exec(compile(Path(project,'tools/blender/surface_treatment_shapes.py').read_text(),'surface_treatment_shapes','exec'))


paver=paint('AcidPaver')
tint_grain(paver,brick,(.84,.68,.53),.105)
oak=paint('PicklingOak')
tint_grain(oak,wood,(.64,.51,.37),.18)
wet_oak=wood
wood=oak

BATH_X = (-2.90, -1.58, -.26)
TRACK_Z = -.16
RINSE_X = 1.08
FLOOR = .23


def block(b, name, at, dims, material):
    ob=b.box(name, at, dims, material, bevel=.009)
    if material in (oak,wet_oak):
        # The grain in this atlas runs along V. Use each board's actual long axis.
        length_axis=max(range(3),key=(dims[0],dims[2],dims[1]).__getitem__)
        uv=ob.data.uv_layers.active.data
        for face in ob.data.polygons:
            normal_axis=max(range(3),key=lambda axis:abs(face.normal[axis]))
            other=[i for i in range(3) if i not in (normal_axis,length_axis)]
            for index in face.loop_indices:
                point=ob.data.vertices[ob.data.loops[index].vertex_index].co
                if normal_axis!=length_axis:
                    uv[index].uv=(point[other[0]]*.48+at[0]*.13,point[length_axis]*.22+at[2]*.23)
    return ob


def pin(b, name, at, radius=.026, axis='z'):
    if b.lod == 'near':
        b.cyl(name, at, radius, .035, forged, axis=axis, n=6)




def masonry(b, name, x, z, bottom, width, depth, height, courses, brick_width):
    parts = []
    for row in range(courses):
        left = -width/2
        first = brick_width/2 if row%2 else brick_width
        while left < width/2-.01:
            span = min(first if left == -width/2 else brick_width, width/2-left)
            parts.append(((x+left+span/2,bottom+(row+.5)*height/courses,z),
                          (span-.009,height/courses-.008,depth)))
            left += span
    boxes(b,name,parts,brick)


def floor_and_transfers(b):
    block(b,'Raft',(0,.085,0),(9.96,.17,5.96),stone)
    paving=[]
    for row in range(lod_pick(b,24,16,10)):
        n=lod_pick(b,24,16,10)
        dz=5.86/n
        start=-4.93
        while start < 4.92:
            span=min((.26 if row%2 and start==-4.93 else .51)*24/n,4.93-start)
            paving.append(((start+span/2,.198,-2.93+(row+.5)*dz),(span-.009,.063,dz-.009)))
            start+=span
    boxes(b,'RunningBond_WetBrickPavers',paving,paver)
    for x in [-4.30,4.25]:
        width=1.4 if x<0 else 1.5
        for z in [-.42,.42]:
            block(b,'RollerDeck_TimberBearer',(x,.64,z),(width,.17,.105),wood)
            for dx in [-width*.36,width*.36]:
                block(b,'RollerDeck_Leg',(x+dx,.435,z),(.12,.41,.12),wood)
                block(b,'RollerDeck_Shoe',(x+dx,.28,z),(.15,.10,.15),forged)
        for i in range(lod_pick(b,11,8,6)):
            n=lod_pick(b,11,8,6)
            xx=x+width*((i+.5)/n-.5)
            b.cyl('RollerDeck_RawIronBar',(xx,.748,0),.051,.86,forged,axis='z',n=lod_pick(b,16,10,8))
            pin(b,'RollerDeck_AxlePin',(xx,.746,.448))
        block(b,'RollerDeck_DripPan',(x,.48,0),(width-.10,.035,.69),lead)
    for name in ['parts_in','parts_out']:
        port_fitting(b,name,own_body=True,width=.79,band_u=.003)




def vat(b,x,z,w,d,rim,lined):
    name='Hero_Pickle' if lined else 'Rinse'
    bottom=.54
    for zz in [z-d*.32,z+d*.32]:
        masonry(b,'Vat_BrickSleeper',x,zz,FLOOR,w+.05,.24,bottom-FLOOR,3,.29)
    for side in [-1,1]:
        zz=z+side*(d/2-.035)
        count=lod_pick(b,7,5,3)
        for i in range(count):
            block(b,name+'_EndStave',(x+w*((i+.5)/count-.5),(rim+bottom)/2,zz),(w/count-.006,rim-bottom,.075),wet_oak)
        xx=x+side*(w/2-.035)
        count=lod_pick(b,12,8,4)
        for j in range(count):
            block(b,name+'_SideStave',(xx,(rim+bottom)/2,z+(d-.14)*((j+.5)/count-.5)),(.075,rim-bottom,(d-.14)/count-.006),wet_oak)
        for y in [bottom+.12,rim-.32,rim-.09]:
            block(b,name+'_EndHoop',(x,y,zz+side*.044),(w+.033,.069,.021),forged)
            block(b,name+'_SideHoop',(xx+side*.044,y,z),(.021,.069,d),forged)
            for dx in [-w*.39, w*.39]:pin(b,'HoopSquareNut',(x+dx,y,zz+side*.066))
        if lined:
            for pt,dim in [((xx,rim-.11,z),(.102,.24,d)),((x,rim-.11,zz),(w,.24,.103))]:
                block(b,name+'_LeadLiner',pt,dim,lead)
            block(b,name+'_RolledEndLip',(x,rim+.014,zz),(w+.055,.042,.115),lead)
            block(b,name+'_RolledSideLip',(xx,rim+.013,z),(.115,.042,d+.03),lead)
    wet_surface(b,name+'_Liquid',x,z,rim-.145,w-.125,d-.125,pickle_liquor if lined else water)


def lid(b,x,hinge_z):
    # Rear-hinged folding plank leaves are folded together clear of the lift envelope.
    for i in range(lod_pick(b,7,5,4)):
        count=lod_pick(b,7,5,4)
        xx=x+1.13*((i+.5)/count-.5)
        block(b,'Lid_PairedPlanks',(xx,1.98,hinge_z),(1.13/count-.009,.79,.095),wet_oak)
    for dx in [-.37,.37]:
        block(b,'Lid_HingeStrap',(x+dx,1.88,hinge_z+.061),(.07,.53,.025),forged)
        b.cyl('Lid_HingeKnuckle',(x+dx,1.575,hinge_z),.052,.15,forged,axis='x')
        for y in [1.71,2.08]:pin(b,'Lid_Rivet',(x+dx,y,hinge_z+.083))
    block(b,'Lid_FoldingLeafCap',(x,2.36,hinge_z),(1.16,.043,.108),forged)


def lime_tub(b):
    x,z=2.38,TRACK_Z
    b.cyl('LimeTub_Platform',(x,.34,z),.55,.21,stone)
    N=lod_pick(b,28,18,12)
    annulus(b,'LimeTub_WoodenStaves',(x,.91,z),'y',.455,.51,.94,wet_oak,n=N)
    for angle in range(N):
        a0=math.tau*angle/N
        shaft(b,'LimeTub_StaveJoint',(x+.51*math.cos(a0),.45,z+.51*math.sin(a0)),(x+.51*math.cos(a0),1.36,z+.51*math.sin(a0)),.006,forged)
    for y in [.53,1.04,1.33]:annulus(b,'LimeTub_Hoop',(x,y,z),'y',.508,.53,.067,forged,n=N)
    b.cyl('LimeTub_MilkOfLime',(x,1.235,z),.455,.02,lime,n=N)
    block(b,'LimeTub_PaddleRest',(x,1.40,z-.37),(.70,.045,.08),wet_oak)
    shaft(b,'LimeTub_ParkedPaddle',(x-.33,1.43,z-.37),(x+.34,1.47,z-.37),.029,wet_oak)




def basket(b,name,x,y,z):
    N=lod_pick(b,20,14,10)
    for h in [.035,.19,.34,.49]:
        annulus(b,name+'_IronHoop',(x,y+h,z),'y',.30,.324,.032,forged,n=N)
    for i in range(N):
        theta=math.tau*i/N
        xx,zz=x+.31*math.cos(theta),z+.31*math.sin(theta)
        shaft(b,name+'_Bar',(xx,y,zz),(xx,y+.50,zz),.013,forged)
    for i in range(-3,4):
        dx=i*.077;span=math.sqrt(.30**2-dx**2)
        shaft(b,name+'_FloorBar',(x+dx,y,z-span),(x+dx,y,z+span),.018,forged)
    for dx,dz in [(-.12,-.10),(.13,-.035),(-.035,.14)]:
        annulus(b,name+'_ForgedBush',(x+dx,y+.063,z+dz),'y',.041,.077,.082,forged,n=12)


def gantry(b):
    z=TRACK_Z
    for x in [-4.51,4.51]:
        for zz in [-1.99,1.03]:
            block(b,'Gantry_Footstone',(x,.33,zz),(.46,.20,.50),stone)
            block(b,'Gantry_OakColumn',(x,2.36,zz),(.255,3.94,.28),wood)
            for dx in [-.14,.14]:
                block(b,'Post_AnchorShoe',(x+dx,.55,zz),(.036,.27,.30),forged)
                for dz in [-.09,.09]:pin(b,'Post_AnchorBolt',(x+dx,.57,zz+dz),.030,axis='x')
            for y in [.52,3.88,4.24]:
                block(b,'Gantry_PostBand',(x,y,zz),(.27,.11,.30),forged)
                for dx in [-.08,.08]:pin(b,'Gantry_Bolt',(x+dx,y,zz+.16))
            b.beam('Gantry_TransverseKnee',(x,3.62,zz),(x,4.26,zz+(.62 if zz<0 else -.62)),.14,wood)
        # The end portals carry the centre runway through a transverse tie and knee braces.
        for sign in [-1,1]:
            anchor_z=z+sign*.85
            b.beam('Gantry_RunwayDiagonal',(x,4.35,anchor_z),(x,4.72,z),.12,wood)
        block(b,'Gantry_Crosshead',(x,4.34,-.49),(.29,.26,3.43),wood)
        # The rear line resists longitudinal racking. The front face stays open for
        # the travelling chain outrigger, including at both transfer positions.
        rear_z=-1.99
        block(b,'Gantry_EndStringer',(x+(.41 if x<0 else -.41),4.34,rear_z),(1.10,.19,.16),wood)
        b.beam('Gantry_LongKnee',(x,3.58,rear_z),(x+(.85 if x<0 else -.85),4.32,rear_z),.14,wood)
    block(b,'Gantry_RidgeTimber',(0,4.67,z),(9.50,.42,.32),wood)
    for i in range(9):
        xx=-4.22+i*1.055
        block(b,'Gantry_OrangeWeatherCap',(xx,4.90,z),(1.044,.045,.36),blue)
        block(b,'Gantry_IronStrap',(xx-.44,4.66,z),(.079,.48,.343),forged)
        pin(b,'Gantry_RidgePin',(xx-.44,4.59,z+.185))
    for xx in [-3.55,2.91]:
        for zz in [z-.182,z+.182]:
            block(b,'Gantry_SpliceFishplate',(xx,4.67,zz),(.67,.27,.034),forged)
            for dx in [-.24,0,.24]:
                for yy in [4.59,4.74]:pin(b,'Splice_Bolt',(xx+dx,yy,zz+(.026 if zz>z else -.026)),.034)
    block(b,'Hoist_RunningRailWeb',(0,4.43,z),(9.45,.14,.068),forged)
    block(b,'Hoist_RunningFlange',(0,4.355,z),(9.45,.057,.23),forged)
    for xx in [-4.33,4.33]:
        block(b,'Trolley_EndStop',(xx,4.44,z),(.07,.18,.28),forged)
    x=RINSE_X
    def crab():
        for zz in [z-.12,z+.12]:
            block(b,'Trolley_Cheek',(x,4.26,zz),(.44,.33,.045),forged)
            for dx in [-.145,.145]:
                b.cyl('Trolley_FlangedWheel',(x+dx,4.44,zz),.083,.081,forged,axis='z')
                pin(b,'Trolley_Axle',(x+dx,4.44,zz+.051),.035)
        b.cyl('Crab_HoistDrum',(x,4.09,z),.16,.29,forged,axis='z')
        spoked_wheel(b,'Crab_HandWheel',(x,4.09,z+.21),'z',.215,.032,.045,6,m=forged)
        # Operator chain is led to a travelling fairlead at the south side of the rinse.
        block(b,'Crab_Outrigger',(x,4.05,.63),(.10,.12,1.40),forged)
        b.beam('Crab_OutriggerStay',(x,4.37,z+.12),(x,4.09,1.29),.055,forged)
        for dx in [-.18,.18]:
            shaft(b,'Crab_ChainLead',(x+dx,4.09,z+.21),(x+dx,4.09,1.31),.015,forged)
            b.cyl('Crab_Fairlead',(x+dx,4.05,1.31),.06,.085,forged,axis='x')
            hoist_chain(b,'Crab_HandChain',(x+dx,4.05,1.35),(x+dx,1.31,1.35))
        pipe(b,'HandChain_Return',[(x-.18,1.31,1.35),(x-.18,1.17,1.35),(x+.18,1.17,1.35),(x+.18,1.31,1.35)],.017,forged)
    moving(b,'Crab',(x,4.44,z),crab)
    def lifted():
        hoist_chain(b,'LiftChain',(x,4.08,z),(x,2.66,z))
        annulus(b,'Basket_LiftingEye',(x,2.61,z),'z',.038,.072,.035,forged)
        for dx in [-.31,.31]:
            shaft(b,'Basket_Bail',(x,2.59,z),(x+dx,2.19,z),.022,forged)
        basket(b,'SuspendedBasket',x,1.70,z)
    moving(b,'ChainBlock',(x,4.09,z),lifted)


def hood_and_drying_hearth(b):
    # Capture behind the folded covers. Keep the centre of every bath open to the trolley.
    x,z=-1.58,-1.57
    for xx in [x-1.67,x+1.67]:
        for zz in [z-.30,z+.20]:
            block(b,'Hood_Stanchion',(xx,1.44,zz),(.09,2.42,.09),forged)
    block(b,'Hood_ShutterLip',(x,2.54,z+.30),(3.81,.20,.09),blue)
    block(b,'Hood_DarkIntakeSlot',(x,2.49,z+.349),(3.62,.105,.032),forged)
    for dx in [-1.68,-.84,0,.84,1.68]:
        block(b,'Hood_IntakeDivider',(x+dx,2.49,z+.367),(.028,.105,.038),lead)
    levels=[(2.55,3.85,.76),(2.99,3.55,.36)]
    verts=[(x+i*w/2,y,z+j*d/2) for y,w,d in levels for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    surface(b,'Hood_OrangeCanopy',verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],blue)
    for dx in [-1.73,-.90,0,.90,1.73]:
        b.beam('Hood_FoldedSeam',(x+dx,2.55,z+.39),(x+dx*.923,2.99,z+.19),.029,forged)
        for y in [2.60,2.75,2.92]:pin(b,'Hood_SeamRivet',(x+dx*(1-.077*(y-2.55)/.44),y,z+.39-.20*(y-2.55)/.44))
    port=port_back('fume_out')
    pipe(b,'Fume_Duct',[(-.18,2.97,z),(-.18,3.20,z),(0,3.20,z),(0,3.20,port[2])],.205,lead,bend=.12)
    flange(b,'Hood_Takeoff',(-.18,3.005,z),'y',.252,.052,8,forged)
    for zz in [-1.95,-2.49]:annulus(b,'Fume_Joint',(0,3.2,zz),'z',.205,.231,.052,forged)
    for xx in [-2.98,-.13]:
        b.beam('Hood_TieStay',(xx,2.95,z-.09),(xx-.38,3.34,-1.97),.032,forged)
        block(b,'Hood_TieWallBracket',(xx-.38,1.79,-1.97),(.075,3.12,.075),forged)
    x,z=3.75,-1.43
    masonry(b,'DryingHearth_Brickwork',x,z,FLOOR,1.44,.90,.88,8,.29)
    block(b,'DryingHearth_Hotplate',(x,1.14,z),(1.50,.09,.96),forged)
    for yy,h,w in [(.53,.24,.55),(.85,.24,.75)]:
        block(b,'Hearth_CastDoorFrame',(x,yy,z+.46),(w+.08,h+.08,.045),forged)
        block(b,'Hearth_AshDoor',(x,yy,z+.49),(w,h,.036),lead)
        block(b,'Hearth_Latch',(x+.18,yy,z+.52),(.19,.035,.043),forged)
        if yy<.6:
            for i in range(7):block(b,'Hearth_GrateSlit',(x-.19+i*.063,yy,z+.517),(.027,.097,.012),ember)
    masonry(b,'Hearth_StandaloneChimney',x+.45,z-.27,1.19,.36,.33,1.40,13,.18)
    for xx,zz,w,d in [(x+.45,z-.44,.46,.075),(x+.45,z-.10,.46,.075),(x+.25,z-.27,.068,.28),(x+.65,z-.27,.068,.28)]:
        block(b,'Chimney_OpenCoping',(xx,2.625,zz),(w,.085,d),stone)
    x,z=4.18,1.81
    for dx in [-.63,.63]:
        for dz in [-.32,.32]:
            block(b,'Stillage_TimberUpright',(x+dx,.99,z+dz),(.075,1.52,.075),wood)
    for y in [.41,.99,1.62]:
        for i in range(4):
            block(b,'Stillage_SeasonedSlats',(x,y,z-.26+i*.175),(1.36,.057,.155),wood)
        if y<1.5:
            for i in range(lod_pick(b,5,3,2)):
                annulus(b,'Stillage_CleanBush',(x-.48+i*.21,y+.09,z),'y',.05,.084,.11,lead,n=lod_pick(b,20,12,8))


def services(b):
    # Three independently valved drops share the acid header only. Water feeds an open break tank.
    acid=port_back('liquor_area__acid_in')
    rinse=port_back('liquor_area__water_in')
    pipe(b,'Acid_StandSupply',[acid,(acid[0],acid[1],2.45),(acid[0],1.08,2.45),(-2.86,1.08,2.45)],.045,lead)
    for dx in [-2.95,-1.3]:
        for zz in [2.35,2.64]:
            block(b,'ValveStand_CastLeg',(dx,.68,zz),(.07,.90,.07),forged)
    block(b,'ValveStand_DripTray',(-2.13,1.02,2.46),(1.79,.045,.43),lead)
    for i,xx in enumerate(BATH_X):
        vx=-2.77+i*.47
        yy=.071+i*.048
        pipe(b,'Acid_IndependentBranch',[(vx,1.08,2.45),(vx,1.08,2.22),(vx,yy,2.22),(vx,yy,2.04-i*.11),(xx,yy,2.04-i*.11),(xx,yy,.89),(xx,1.76,.89),(xx,1.76,.58),(xx,1.61,.58)],.031,lead)
        valve(b,'Accent_ValveStand_Gate',(vx,1.08,2.31),'z',.031,stem='y',stem_length=.13,wheel_r=.10,m=brass)
        flange(b,'Vat_SpoutCollar',(xx,1.56,.89),'y',.055,.04,4,forged)
    pipe(b,'ValveStand_GaugeTakeoff',[(-1.49,1.08,2.45),(-1.49,1.22,2.45)],.021,brass)
    for valve_x in [-2.77,-2.30,-1.83]:
        b.cyl('ValveStand_ManifoldTee',(valve_x,1.08,2.45),.058,.12,lead,axis='x')
    gauge(b,'Accent_ValveStand_Indicator',(-1.49,1.26,2.45),'z',.10,m=brass)
    # Flush access covers over the buried distribution lines keep the operator aisle level.
    for xx in BATH_X:
        block(b,'ServiceChannel_FlushCover',(xx,.239,1.26),(.38,.015,.62),forged)
        for dx in [-.13,.13]:
            for dz in [-.22,.22]:pin(b,'Cover_RetainingHead',(xx+dx,.251,1.26+dz),.014,axis='y')
    x,z=.56,1.00
    # Water supply runs below walking surface inside the service channel, then rises on its own stand.
    pipe(b,'Water_SupplyToBreakTank',[rinse,(rinse[0],rinse[1],2.72),(rinse[0],.18,2.72),(x,.18,2.72),(x,.18,z+.32),(x,1.84,z+.32),(x,1.84,z+.08),(x,1.74,z+.08)],.036,lead)
    for dx in [-.26,.26]:
        for dz in [-.17,.17]:
            block(b,'BreakTank_AngleLeg',(x+dx,.72,z+dz),(.044,.99,.044),forged)
        block(b,'BreakTank_Side',(x+dx,1.42,z),(.035,.42,.38),lead)
    for dz in [-.185,.185]:block(b,'BreakTank_End',(x,1.42,z+dz),(.54,.42,.035),lead)
    block(b,'BreakTank_Base',(x,1.21,z),(.54,.035,.40),lead)
    wet_surface(b,'BreakTank_Water',x,z,1.52,.48,.31,water)
    pipe(b,'Water_GravityOutlet',[(x+.265,1.50,z),(RINSE_X,1.50,z),(RINSE_X,1.50,.51)],.038,lead)
    for xx in [RINSE_X-.116,RINSE_X+.116]:block(b,'RinseLaunder_Side',(xx,1.39,.57),(.023,.10,.43),lead)
    block(b,'RinseLaunder_Bed',(RINSE_X,1.35,.57),(.23,.024,.43),lead)
    pipe(b,'Rinse_OverflowDownpipe',[(RINSE_X+.61,1.22,.26),(RINSE_X+.72,1.22,.26),(RINSE_X+.72,.33,.26),(RINSE_X+.72,.33,1.62),(RINSE_X+.72,.25,1.62)],.042,lead)
    flange(b,'Rinse_OverflowBoss',(RINSE_X+.62,1.22,.26),'x',.074,.04,6,lead)
    # Open grating covers the continuous floor channel which falls east, then north to the sump.
    for cx,cz,w,d in [(-.42,1.62,7.60,.17),(3.36,-.33,.17,3.90)]:
        block(b,'DrainChannel_DarkInvert',(cx,.232,cz),(w,.019,d),forged)
        count=round(max(w,d)/lod_pick(b,.085,.14,.24))
        grate=[((cx+(i+.5-count/2)*w/count if w>d else cx,.253,cz+(i+.5-count/2)*d/count if d>w else cz),(.027 if w>d else w,.020,.027 if d>w else d)) for i in range(count)]
        boxes(b,'DrainChannel_Grate',grate,lead)
    x,z=3.60,-2.30
    block(b,'Sump_BrickKerb',(x,.33,z),(1.22,.21,.92),brick)
    block(b,'Sump_Shadow',(x,.443,z),(1.08,.023,.80),forged)
    boxes(b,'Sump_Grating',[((x-.50+i*.065,.47,z),(.026,.032,.80)) for i in range(16)],lead)
    b.cyl('HandPump_Barrel',(x,.79,z),.115,.59,forged)
    for y in [.51,.99,1.09]:flange(b,'HandPump_Gland',(x,y,z),'y',.157,.047,6,forged)
    block(b,'PumpLever_Bracket',(x-.10,1.11,z),(.12,.28,.15),forged)
    def lever():
        shaft(b,'PumpLever_WoodGrip',(x-.69,1.33,z),(x-.31,1.245,z),.043,wood)
        b.beam('PumpLever_CastArm',(x-.37,1.26,z),(x+.12,1.15,z),.059,forged)
        b.cyl('PumpLever_Fulcrum',(x-.10,1.20,z),.054,.20,lead,axis='z')
    moving(b,'PumpLever',(x-.10,1.20,z),lever)
    shaft(b,'PlungerRod',(x,1.05,z),(x,1.177,z),.026,lead)
    end=port_back('spent_out')
    pipe(b,'SpentLiquor_Discharge',[(x,.73,z),(end[0],.73,z),(end[0],end[1],z),(end[0],end[1],end[2])],.055,lead)
    block(b,'Accent_FloatGauge_Board',(x+.38,.80,z+.23),(.11,.70,.043),wood)
    block(b,'Accent_FloatGauge_Scale',(x+.38,.82,z+.26),(.064,.51,.012),brass)
    for i in range(8):block(b,'Accent_FloatGauge_Tick',(x+.38,.62+i*.052,z+.269),(.039,.009,.007),forged)


def build(b):
    floor_and_transfers(b)
    for x in BATH_X:
        vat(b,x,TRACK_Z,1.22,1.92,1.58,True)
    moving(b,'VatLids',(BATH_X[0],1.58,-1.12),lambda:[lid(b,x,-1.12) for x in BATH_X])
    vat(b,RINSE_X,TRACK_Z,1.22,1.56,1.34,False)
    lime_tub(b)
    gantry(b)
    hood_and_drying_hearth(b)
    services(b)
    for xx in [-4.39,-3.65]:
        block(b,'Infeed_CradleStop',(xx,.843,TRACK_Z),(.05,.085,.55),forged)
    basket(b,'Infeed_CradledBasket',-4.02,.81,TRACK_Z)
    for ob in b.col.objects:
        if ob.type=='MESH' and stone in list(ob.data.materials):
            industrial_finishes.concrete_uv(ob)


export_candidate(build,port_markers(),parents={'ChainBlock':'Crab'})
