"""TL4 isolated quench baths, Cartesian hoist and heat-removal service. Godot metres."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
from carbon_finishes import _guarded_apply
from curved_shapes import segments
from fabricated_ducts import sheet
ROLES={concrete.name:'FineConcrete',iron.name:'DarkAlloy',stainless.name:'SatinSteel',blue.name:'CleanEnamel',cabinet_grey.name:'SheetGrey'}
work=paint('WorkingSteel');polish=paint('PolishedMetal');ROLES[work.name]='WorkingSteel';ROLES[polish.name]='PolishedMetal'
oil=paint('QuenchOil');polymer=paint('QuenchPolymer')
def box(b,n,p,s,m=iron):return plate(b,n,p,s,m)
def cyl(b,n,p,r,h,m=stainless,axis='y'):return b.cyl(n,p,r,h,m,axis=axis,n=segments(r,b.lod,12))
def rail(b,n,p,q):
    for y in [.60,1.05]:b.beam(n+'_bar',(p[0],p[1]+y,p[2]),(q[0],q[1]+y,q[2]),.035,safety_yellow)
    for a in [p,q]:column(b,n+'_post',a[0],a[2],a[1],a[1]+1.08,.035,safety_yellow,False)
    b.beam(n+'_toe',(p[0],p[1]+.09,p[2]),(q[0],q[1]+.09,q[2]),.08,safety_yellow)
def grate(b,n,x,y,z,w,d,m=iron):
    for dx in [-w/2,w/2]:box(b,n+'_edge',(x+dx,y,z),(.045,.06,d),m)
    for dz in [-d/2,d/2]:box(b,n+'_end',(x,y,z+dz),(w,.06,.045),m)
    count=lod_pick(b,max(4,int(d/.12)),max(3,int(d/.2)),4)
    for i in range(count):box(b,n+'_bar',(x,y,z-d/2+d*i/(count-1)),(w,.025,.028),m)
def foundation(b):
    # Separate slab strips leave actual openings around both recessed tanks.
    for x,w in [(-2.32,.96),(2.28,1.04)]:box(b,'Bund_slab',(x,.13,0),(w,.26,5.60),concrete)
    box(b,'Bund_north',(0,.13,-2.25),(3.65,.26,1.1),concrete)
    box(b,'Bund_south',(0,.13,2.08),(3.65,.26,1.44),concrete)
    box(b,'Bund_divider',(.05,.13,-.17),(.18,.26,2.92),concrete)
    box(b,'Bund_east_mid',(.94,.13,.63),(1.66,.26,1.43),concrete)
    for x in [-1.76,-.02]:box(b,'Oil_pit_curb',(x,.40,-.10),(.11,.28,2.65),concrete)
    for z in [-1.43,1.23]:box(b,'Oil_pit_curb',(-.89,.40,z),(1.85,.28,.11),concrete)
    # Individual containment edges; no connection mixing quench media.
    for x in [.51,1.87]:box(b,'Polymer_pit_curb',(x,.38,-.90),(.09,.24,1.82),concrete)
    for z in [-1.81,.01]:box(b,'Polymer_pit_curb',(1.19,.38,z),(1.45,.24,.09),concrete)

def tank(b,n,x,z,w,d,bottom,top,m,liquid):
    box(b,n+'_floor',(x,bottom+.035,z),(w,.07,d),stainless)
    for dx in [-w/2,w/2]:box(b,n+'_wall',(x+dx,(top+bottom)/2,z),(.07,top-bottom,d),m)
    for dz in [-d/2,d/2]:box(b,n+'_end',(x,(top+bottom)/2,z+dz),(w,.07+top-bottom,.07),m)
    for dx in [-w/2,w/2]:box(b,n+'_rim',(x+dx,top,z),(.12,.065,d+.10),stainless)
    for dz in [-d/2,d/2]:box(b,n+'_rim',(x,top,z+dz),(w+.1,.065,.12),stainless)
    box(b,n+'_liquid',(x,top-.23,z),(w-.11,.014,d-.11),liquid)
    for dz in [-d*.37,0,d*.37]:
        for dx in [-w/2-.045,w/2+.045]:box(b,n+'_stiffener',(x+dx,(top+.26)/2,z+dz),(.05,top-.26,.07),m)

def baths(b):
    tank(b,'Oil',-.88,-.10,1.60,2.40,-.60,1.20,blue,oil)
    tank(b,'Polymer',1.19,-.90,1.20,1.60,-.30,1.10,stainless,polymer)
    # Service bridge confined to the west margin, leaving an unobstructed basket well.
    grate(b,'Oil_agitator_bridge',-1.48,1.43,-.10,.30,2.42,stainless)
    for z in [-1.28,1.08]:column(b,'Oil_bridge_post',-1.48,z,1.2,1.43,.07,iron,False)
    for i,z in enumerate([-.90,-.10,.70]):
        cyl(b,'Oil_agitator_motor',(-1.48,1.67,z),.115,.36,blue)
        cyl(b,'Oil_agitator_gear',(-1.48,1.46,z),.13,.09,iron)
        def prop(z=z):
            cyl(b,'Oil_prop_shaft',(-1.48,.55,z),.025,1.68,polish)
            cyl(b,'Oil_prop_hub',(-1.48,-.23,z),.065,.11,stainless)
            for ang in [0,math.tau/3,2*math.tau/3]:
                pts=[(-1.48+r*math.cos(ang)-t*math.sin(ang),-.23+t*.45,z+r*math.sin(ang)+t*math.cos(ang)) for r,t in [(.035,-.04),(.19,-.04),(.19,.04),(.035,.04)]]
                sheet(b,surface,'Oil_prop_blade',pts,stainless,.016)
        moving(b,'OilProp'+str(i),(-1.48,-.23,z),prop)
        annulus(b,'Oil_draft_tube',(-1.48,-.15,z),'y',.205,.23,.58,stainless,n=segments(.23,b.lod,16))
    # Polymer side-entry shaft shown at the east end; separate circuit and pump.
    box(b,'Polymer_drive_bridge',(1.19,1.16,-1.58),(.30,.08,.40),stainless)
    cyl(b,'Polymer_drive_flange',(1.19,1.23,-1.49),.14,.08,iron)
    cyl(b,'Polymer_drive',(1.19,1.41,-1.49),.11,.30,blue)
    moving(b,'PolyProp',(1.19,-.10,-1.49),lambda:(cyl(b,'Polymer_prop_shaft',(1.19,.55,-1.49),.025,1.38,polish),box(b,'Polymer_prop',(1.19,-.10,-1.49),(.35,.025,.08),stainless)))
    pipe(b,'Oil_motor_cable',[(-1.48,1.48,-1.2),(-1.48,1.48,1.0)],.018,cable_black)
    pipe(b,'Polymer_sample',[(1.82,.93,-.5),(2.01,.93,-.5),(2.01,.82,-.5)],.025,stainless)
    cyl(b,'Polymer_sample_handle',(2.01,1.00,-.5),.065,.03,safety_yellow)

def roller_table(b,n,z,length):
    for x in [-.48,.48]:
        box(b,n+'_frame',(x,.68,z),(.1,.16,length),iron)
        for zz in [z-length*.33,z+length*.33]:column(b,n+'_leg',x,zz,.26,.66,.08,iron)
    count=lod_pick(b,8,6,5)
    for i in range(count):cyl(b,n+'_roller',(0,.73,z-length/2+.10+(length-.20)*i/(count-1)),.07,.88,work,'x')

def handling(b):
    roller_table(b,'Charge',-2.35,1.30);roller_table(b,'Exit',2.30,1.40)
    for x in [-1.99,1.99]:
        for z in [-2.64,2.64]:column(b,'Gantry_column',x,z,.26,3.44,.16,iron)
        i_beam(b,'Gantry_runway',(x,3.35,-2.65),(x,3.35,2.65),.24,.18,iron)
        cyl(b,'Gantry_Z_guide',(x,3.51,0),.034,5.30,polish,'z')
    def bridge():
        for zz in [-2.63,-2.07]:
            i_beam(b,'Gantry_crossbeam',(-2.08,3.67,zz),(2.08,3.67,zz),.17,.11,iron)
            cyl(b,'Gantry_X_guide',(0,3.79,zz),.025,3.90,polish,'x')
        for x in [-1.99,1.99]:box(b,'Gantry_truck',(x,3.56,-2.35),(.23,.14,.56),stainless)
    moving(b,'GantryBridge',(0,3.67,-2.35),bridge)
    def crab():
        box(b,'Hoist_crab',(0,3.87,-2.35),(.53,.12,.55),stainless)
        cyl(b,'Hoist_drum',(0,3.48,-2.35),.15,.44,blue,'x')
        for x in [-.25,.25]:box(b,'Hoist_drum_mount',(x,3.63,-2.35),(.06,.48,.31),iron)
        cyl(b,'Hoist_motor',(.38,3.48,-2.35),.12,.20,iron,'x')
        cyl(b,'Hoist_coupling',(.25,3.48,-2.35),.06,.10,work,'x')
        for x in [-.15,.15]:
            for z in [-2.45,-2.25]:cyl(b,'Hoist_fairlead',(x,3.32,z),.024,.06,work)
    moving(b,'HoistCrab',(0,3.87,-2.35),crab)
    def ropes():
        for x in [-.15,.15]:
            for z in [-2.45,-2.25]:cyl(b,'Hoist_fall',(x,2.85,z),.013,.90,cable_black)
    moving(b,'HoistRopes',(0,3.3,-2.35),ropes)
    def block():
        box(b,'Hoist_block',(0,2.4,-2.35),(.43,.12,.34),safety_yellow)
        for x in [-.13,0,.13]:box(b,'Hoist_hazard',(x,2.40,-2.174),(.05,.10,.012),cable_black)
        # Open undercut grab engages basket's lifting eye; narrow enough to lift clear.
        cyl(b,'Hoist_pin',(0,2.34,-2.35),.025,.12,work,'x')
    moving(b,'HoistBlock',(0,2.4,-2.35),block)
    def basket():
        grate(b,'Basket_base',0,.82,-2.35,.68,.80,stainless)
        for x in [-.34,.34]:
            for z in [-2.75,-1.95]:
                column(b,'Basket_corner',x,z,.82,1.16,.025,stainless,False)
                b.beam('Basket_sling',(x,1.16,z),(0,1.58,-2.35),.015,work)
            for y in [.95,1.15]:box(b,'Basket_side',(x,y,-2.35),(.025,.025,.8),stainless)
        for z in [-2.75,-1.95]:box(b,'Basket_end',(0,1.15,z),(.68,.025,.025),stainless)
        annulus(b,'Basket_lifting_eye',(0,1.59,-2.35),'x',.038,.06,.04,work,n=16)
    moving(b,'QuenchBasket',(0,.8,-2.35),basket)
    for name,m in [('HotLoad',ember),('CooledLoad',work)]:
        moving(b,name,(0,.92,-2.35),lambda m=m:annulus(b,'Load_ring',(0,.97,-2.35),'y',.10,.25,.23,m,n=segments(.25,b.lod,20)))
    for x in [.78,1.72]:
        for z in [.63,1.87]:column(b,'Rack_leg',x,z,.26,1.75,.065,iron)
    for y in [.54,1.1,1.70]:grate(b,'Drip_rack',1.25,y,1.25,.96,1.24,stainless)
    box(b,'Drip_pan',(1.25,.40,1.25),(1.07,.07,1.37),stainless)
    # Dedicated collection pot prevents oil carry-over into the polymer bath.
    cyl(b,'Drip_collection_pot',(1.25,.54,2.20),.32,.56,stainless)
    pipe(b,'Drip_line',[(1.25,.39,1.79),(1.25,.39,2.20)],.03,stainless)
    for port in ['casting','steel']:port_fitting(b,port,own_body=True,width=1.05)

def rack_wash(b):
    # Side manifolds leave the gantry's complete vertical loading field open.
    # Wash runoff has its own sump; never return oily wash water to a quench bath.
    box(b,'Rack_wash_tray',(1.25,1.64,1.25),(1.06,.04,1.36),stainless)
    for x in [.72,1.78]:
        box(b,'Rack_wash_splash_side',(x,1.92,1.25),(.025,.52,1.36),stainless)
    box(b,'Rack_wash_splash_back',(1.25,1.92,.58),(1.08,.52,.025),stainless)
    box(b,'Rack_wash_tray_lip',(1.25,1.69,1.92),(1.08,.12,.025),stainless)
    pipe(b,'Rack_wash_drain',[(1.65,1.64,1.88),(1.91,1.64,1.88),(1.91,.71,2.20),(1.55,.71,2.20)],.035,stainless,bend=.08)
    box(b,'Rack_wash_pump_foot',(1.83,.30,2.32),(.46,.08,.35),iron)
    box(b,'Rack_wash_pump_pedestal',(1.83,.37,2.32),(.34,.06,.18),iron)
    cyl(b,'Rack_wash_pump',(1.78,.49,2.32),.12,.18,stainless,'x')
    cyl(b,'Rack_wash_motor',(1.98,.49,2.32),.105,.20,iron,'x')
    pipe(b,'Rack_wash_suction',[(1.53,.49,2.32),(1.70,.49,2.32)],.035,stainless)
    pipe(b,'Rack_wash_supply',[(1.78,.59,2.32),(1.81,.89,2.32),(1.81,.89,1.98),(.69,.89,1.98)],.028,stainless,bend=.06)
    for x in [.69,1.81]:
        pipe(b,'Rack_wash_manifold',[(x,.89,1.98),(x,.89,1.79),(x,2.24,1.79),(x,2.24,.76)],.028,stainless,bend=.06)
        for z in [.70,1.80]:
            column(b,'Rack_wash_manifold_support',x,z,1.73,2.24,.025,stainless,False)
            b.beam('Rack_wash_bracket',(x,1.73,z),(.78 if x<1 else 1.72,1.73,z),.035,stainless)
        for z in [.98,1.25,1.52]:
            endx=.83 if x<1 else 1.67
            pipe(b,'Rack_wash_nozzle',[(x,2.24,z),(endx,2.18,z)],.021,polish)
    cyl(b,'Rack_wash_fill_cap',(1.25,.835,2.20),.085,.03,stainless)
    def spray_fans():
        for x in [.83,1.67]:
            for z in [.98,1.25,1.52]:
                start=Vector((x,2.18,z));end=Vector((1.25,1.93,z))
                # Crossed fans carry UVs consumed by the shared progress-driven water shader.
                direction=(end-start).normalized()
                for side in [Vector((0,0,1)),direction.cross(Vector((0,0,1))).normalized()]:
                    points=[start-side*.012,start+side*.012,end+side*.15,end-side*.15]
                    ob=surface(b,'Rack_wash_fan',[tuple(v) for v in points],[(0,1,2,3)],stainless,False)
                    for li,coord in enumerate([(0,0),(1,0),(1,1),(0,1)]):ob.data.uv_layers.active.data[li].uv=coord
    moving(b,'RackSpray',(0,0,0),spray_fans)

def services(b):
    # Two distinct plate packs and closed quenchant circuits share only service water.
    for label,z in [('Oil',-.70),('Polymer',.68)]:
        box(b,label+'_cooler_foot',(-2.36,.30,z),(.67,.08,.64),iron)
        for zz in [z-.28,z+.28]:box(b,label+'_cooler_frame',(-2.36,.94,zz),(.65,1.16,.07),blue)
        for i in range(lod_pick(b,13,8,5)):box(b,label+'_cooler_plate',(-2.36,.94,z-.21+i*.42/(lod_pick(b,13,8,5)-1)),(.52,1.0,.018),stainless)
        for x in [-2.58,-2.14]:
            for y in [.55,1.31]:cyl(b,label+'_cooler_tie',(x,y,z),.018,.70,work,'z')
        cyl(b,label+'_pump_motor',(-2.37,.55,z+.51),.11,.27,iron,'x')
        cyl(b,label+'_pump_volute',(-2.17,.55,z+.51),.14,.12,stainless,'x')
        box(b,label+'_pump_support',(-2.36,.35,z+.51),(.55,.12,.27),iron)
        gauge(b,label+'_temperature',(-2.69,1.33,z),'x',.065,0,stainless)
    # West supply and return attach to distinct ports. Fluid media never share a header.
    pipe(b,'Service_water_supply',[port_back('coolant_in'),(-2.79,.65,0),(-2.79,.65,-1.00),(-2.60,.65,-1.00)],.045,stainless)
    pipe(b,'Service_water_branch',[(-2.79,.65,0),(-2.79,.65,.40),(-2.60,.65,.40)],.045,stainless)
    pipe(b,'Service_water_return',[port_back('coolant_return'),(-2.72,.65,2),(-2.72,1.16,2),(-2.72,1.16,-.98),(-2.60,1.16,-.98)],.045,stainless)
    pipe(b,'Service_water_return_branch',[(-2.72,1.16,.40),(-2.60,1.16,.40)],.045,stainless)
    pipe(b,'Oil_circuit_out',[(-1.71,.50,-.5),(-1.95,.50,-.5),(-1.95,.55,-.19),(-2.11,.55,-.19)],.04,stainless)
    pipe(b,'Oil_circuit_return',[(-2.13,1.18,-.98),(-1.93,1.18,-.98),(-1.93,.83,-.98),(-1.71,.83,-.98)],.04,stainless)
    # Polymer circuit travels on the north service strip, below the charge rollers.
    pipe(b,'Polymer_circuit_out',[(.57,.49,-1.40),(.33,.49,-1.40),(.33,.49,-1.85),(-1.92,.49,-1.85),(-1.92,.55,1.19),(-2.11,.55,1.19)],.035,stainless)
    pipe(b,'Polymer_circuit_return',[(-2.13,1.18,.40),(-1.87,1.18,.40),(-1.87,.68,.40),(-1.87,.68,-1.93),(.42,.68,-1.93),(.42,.68,-1.22),(.57,.68,-1.22)],.035,stainless)
    box(b,'Control_cabinet',(-1.28,1.09,2.30),(.74,1.64,.46),cabinet_grey)
    box(b,'Control_header',(-1.28,1.73,2.546),(.66,.20,.018),blue)
    for x in [-1.48,-1.25,-1.02]:gauge(b,'Bath_controller',(x,1.48,2.55),'z',.07,0,stainless)
    box(b,'Recorder_window',(-1.28,1.13,2.546),(.43,.29,.018),dark)
    for x in [-1.44,-1.15]:cyl(b,'Control_switch',(x,.82,2.57),.035,.028,safety_yellow,'z')
    stack_light(b,'Status',(-1.28,1.97,2.3),pole=.25)
    pipe(b,'Control_trunk',[(-1.28,.32,2.1),(-1.85,.32,2.1),(-1.85,.32,1.15),(-1.48,1.45,1.15)],.035,cable_black)

def extraction(b):
    # Rim-side extraction keeps the entire overhead lifting field open.
    for label,x,z,length,axis in [('Oil',.08,-.10,2.40,'z'),('Polymer',1.19,-1.82,1.32,'x')]:
        if axis=='z':
            box(b,label+'_hood_back',(x+.12,1.43,z),(.045,.34,length),cabinet_grey)
            box(b,label+'_hood_top',(x,1.61,z),(.28,.035,length),stainless)
            box(b,label+'_hood_lower',(x,1.25,z),(.28,.035,length),stainless)
            for zz in [z-length/2,z+length/2]:box(b,label+'_hood_end',(x,1.43,zz),(.28,.36,.03),stainless)
        else:
            box(b,label+'_hood_back',(x,1.37,z-.08),(length,.28,.04),cabinet_grey)
            box(b,label+'_hood_top',(x,1.53,z),(length,.035,.20),stainless)
            box(b,label+'_hood_lower',(x,1.21,z),(length,.035,.20),stainless)
            for xx in [x-length/2,x+length/2]:box(b,label+'_hood_end',(xx,1.37,z),(.025,.32,.20),stainless)
    pipe(b,'Oil_extract_branch',[(.20,1.43,-1.15),(.55,1.43,-1.95),(.55,1.90,-1.95),(2.57,1.90,-1.95),(2.57,2.15,-2.05)],.115,stainless,bend=.18)
    pipe(b,'Polymer_extract_branch',[(1.66,1.37,-1.91),(1.66,1.85,-2.05),(2.57,1.85,-2.05)],.10,stainless,bend=.15)
    for z in [-2.39,-1.71]:column(b,'Stack_support',2.57,z,.26,2.50,.08,iron)
    cyl(b,'Extraction_fan',(2.57,2.37,-2.05),.28,.42,stainless)
    cyl(b,'Mist_stack',(2.57,3.1,-2.05),.22,1.04,stainless)
    cyl(b,'Mist_stack_painted',(2.57,4.02,-2.05),.22,.80,blue)
    cyl(b,'Mist_eliminator',(2.57,4.75,-2.05),.32,.60,blue)
    for y in [2.14,2.58,3.59,4.44,5.06]:annulus(b,'Stack_flange',(2.57,y,-2.05),'y',.205,.285,.055,stainless,n=segments(.28,b.lod,16))
    pipe(b,'Open_stack',[(2.57,5.06,-2.05),(2.57,5.43,-2.05)],.22,blue,hollow=True,wall=.025)
    for x in [2.37,2.77]:column(b,'Cowl_spacer',x,-2.05,5.35,5.51,.025,stainless,False)
    cyl(b,'Rain_cowl',(2.57,5.52,-2.05),.33,.055,blue)
    pipe(b,'Mist_drain',[(2.80,4.48,-2.05),(2.80,.40,-2.05),(2.39,.40,-2.05)],.025,stainless)
    cyl(b,'Condensate_pot',(2.40,.40,-2.05),.12,.24,stainless)

def access(b):
    # Side access to the west-edge agitator drives, away from the load travel field.
    grate(b,'Service_platform',-1.30,1.43,-1.69,1.0,.50,iron)
    for x in [-1.72,-.88]:column(b,'Platform_leg',x,-1.69,.26,1.40,.07,iron)
    for i in range(5):
        y=.38+i*.21;z=-2.65+i*.18
        box(b,'Stair_tread',(-1.30,y,z),(.60,.055,.21),iron)
        box(b,'Stair_nosing',(-1.30,y+.032,z-.10),(.60,.015,.025),safety_yellow)
    for x in [-1.62,-.98]:b.beam('Stair_stringer',(x,.28,-2.78),(x,1.40,-1.63),.065,iron)
    rail(b,'Platform_guard',(-1.81,1.44,-1.95),(-1.81,1.44,-1.44))
    rail(b,'Polymer_east_guard',(1.92,.26,-1.60),(1.92,.26,0))
    rail(b,'Polymer_guard',(.65,.26,.12),(1.75,.26,.12))
    rail(b,'Bund_south_guard',(-1.76,.26,1.34),(-.32,.26,1.34))
    for x in [-1.63,-.97]:
        b.beam('Stair_handrail',(x,1.17,-2.68),(x,2.37,-1.68),.035,safety_yellow)
        column(b,'Stair_handrail_post',x,-2.68,.38,1.17,.035,safety_yellow,False)
        column(b,'Stair_handrail_post',x,-1.68,1.43,2.37,.035,safety_yellow,False)

def build(b):
    foundation(b);baths(b);handling(b);rack_wash(b);services(b);extraction(b);access(b)
    for p in SPEC['ports']:port_fitting(b,p)
    _guarded_apply(b,project,a.output,SPEC['id'],4,lambda o,m:None if o.name.startswith('Rack_wash_fan') else ROLES.get(m.name),family='cooling')
parents={'HoistCrab':'GantryBridge','HoistBlock':'HoistCrab','HoistRopes':'HoistCrab','HotLoad':'QuenchBasket','CooledLoad':'QuenchBasket'}
export_candidate(build,port_markers(),parents=parents,below_ground=SPEC['below_ground'])
