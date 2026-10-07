"""G2 low-head precision casting carousel. Godot metres, shared TL4 finishes."""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
from curved_shapes import segments
from carbon_finishes import _guarded_apply
ROLES={concrete.name:'FineConcrete',iron.name:'DarkAlloy',stainless.name:'SatinSteel',blue.name:'CleanEnamel',cabinet_grey.name:'SheetGrey',dark.name:'DarkAlloy'}
polish=mat('Precision_polish',(.6,.6,.6),.2,1);ROLES[polish.name]='PolishedMetal'
work=mat('Precision_working',(.4,.4,.4),.3,1);ROLES[work.name]='WorkingSteel'
air_band=paint('AirBand')
CENTER=(0,.20,-.15)
def cyl(b,name,p,r,h,m=stainless,axis='y'):
    return b.cyl(name,p,r,h,m,axis=axis,n=segments(r,b.lod,10))
def box(b,name,p,s,m=iron):return plate(b,name,p,s,m)
def turn(p,theta):
    x,y,z=p;return (x*math.cos(theta)+z*math.sin(theta),y,-x*math.sin(theta)+z*math.cos(theta)-.15)
def station(b,i,fn):
    before=set(b.col.objects);fn()
    rotation=mathutils.Matrix.Rotation(i*math.tau/6,4,'Z')
    # Godot positive yaw is Blender positive Z rotation with this basis.
    for ob in set(b.col.objects)-before:
        ob.matrix_world=mathutils.Matrix.Translation((0,.15,0))@rotation@ob.matrix_world

def half_insert(b,name,side,m):
    n=lod_pick(b,16,10,6);verts=[]
    for y in [.285,.545]:
        for r in [.18,.295]:
            for j in range(n+1):
                t=(0 if side>0 else math.pi)+j*math.pi/n
                verts.append((r*math.cos(t),y,1.0+r*math.sin(t)))
    stride=2*(n+1);at=lambda k,r,j:k*stride+r*(n+1)+j
    faces=[]
    for j in range(n):
        for r in [0,1]:faces.append((at(0,r,j),at(0,r,j+1),at(1,r,j+1),at(1,r,j)))
        for k in [0,1]:faces.append((at(k,0,j),at(k,1,j),at(k,1,j+1),at(k,0,j+1)))
    for j in [0,n]:faces.append((at(0,0,j),at(1,0,j),at(1,1,j),at(0,1,j)))
    surface(b,name,verts,faces,m,False)

def mould_fixed(b,i):
    def contents():
        box(b,'Die_carrier',(0,.25,1),(.70,.09,.69),iron)
        half_insert(b,'Mould_precision_insert_fixed',-1,refractory)
        cyl(b,'Mould_ejector_pad',(0,.33,1),.175,.08,refractory)
        box(b,'Die_fixed_back',(0,.405,.72),(.66,.28,.12),work)
        for x in [-.25,.25]:
            cyl(b,'Die_guide_rod',(x,.37,1.04),.022,.82,polish,'z')
            box(b,'Die_guide_mount',(x,.37,.70),(.075,.14,.12),iron)
        box(b,'Die_hydraulic_mount',(0,.40,1.44),(.25,.22,.17),iron)
        cyl(b,'Die_clamp_cylinder',(0,.40,1.36),.075,.24,stainless,'z')
        if b.lod!='far':
            for x in [-.25,.25]:cyl(b,'Die_bolt',(x,.555,.74),.025,.045,polish)
    station(b,i,contents)
def mould_jaw(b,i):
    def contents():
        half_insert(b,'Mould_precision_insert_moving',1,refractory)
        box(b,'Die_sliding_back',(0,.405,1.28),(.66,.28,.12),work)
        cyl(b,'Die_clamp_rod',(0,.40,1.31),.025,.19,work,'z')
    station(b,i,contents)

def rotor(b):
    cyl(b,'Carousel_deck',CENTER,1.54,.08,iron)
    annulus(b,'Carousel_rim',CENTER,'y',1.47,1.55,.10,stainless,n=segments(1.55,b.lod,24))
    cyl(b,'Carousel_central_boss',(0,.33,-.15),.27,.18,stainless)
    for i in range(6):mould_fixed(b,i)

def pouring(b):
    # Continuous gravity path: port .8, receiving launder .74, bath .72,
    # nozzle mouth .62, shallow precision insert lip .545.
    verts=[(-.34,.73,-3),(.34,.73,-3),(.34,.67,-1.58),(-.34,.67,-1.58),(-.34,.67,-3),(.34,.67,-3),(.34,.61,-1.58),(-.34,.61,-1.58)]
    surface(b,'Launder_bed',verts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(3,2,6,7)],refractory,False)
    for x in [-.39,.39]:b.beam('Launder_wall',(x,.80,-2.98),(x,.74,-1.6),.13,refractory)
    box(b,'Tundish_floor',(0,.635,-1.52),(.92,.09,.68),refractory)
    for x in [-.49,.49]:box(b,'Tundish_cheek',(x,.73,-1.52),(.10,.22,.77),refractory)
    box(b,'Tundish_end',(0,.73,-1.12),(.98,.22,.07),refractory)
    box(b,'Tundish_filtered_bath',(0,.713,-1.48),(.77,.018,.59),ember)
    for x in [-.64,.64]:
        column(b,'Tundish_stool',x,-2.10,.14,.63,.10,iron)
        b.beam('Tundish_brace',(x,.20,-2.30),(x,.61,-1.90),.055,iron)
        b.beam('Tundish_bearing_rail',(x,.625,-2.1),(x,.625,-1.20),.06,iron)
        b.beam('Tundish_bearing_cross',(x,.625,-1.6),(x*.7,.625,-1.6),.06,iron)
    # Outlet over the northern die; its short open spout descends to the basin.
    box(b,'Pour_spout_bed',(0,.595,-1.19),(.20,.05,.30),refractory)
    for x in [-.115,.115]:box(b,'Pour_spout_cheek',(x,.645,-1.19),(.03,.12,.30),refractory)
    b.beam('Stopper_support',(.63,.15,-1.90),(.63,1.28,-1.90),.09,iron)
    b.beam('Stopper_crossarm',(.63,1.28,-1.90),(0,1.28,-1.21),.07,iron)
    moving(b,'StopperRod',(0,.72,-1.21),lambda:cyl(b,'Ceramic_stopper',(0,.925,-1.21),.038,.58,refractory))
    box(b,'Filter_access',(.35,.84,-1.5),(.22,.06,.3),stainless)
    for z in [-2.6,-2.1]:column(b,'Inlet_stand',0,z,.14,.64,.13,iron)
    port_fitting(b,'molten',own_body=True,width=.90)

def extraction(b):
    column(b,'Extractor_column',1.95,2.04,.14,2.0,.22,blue)
    i_beam(b,'Extractor_cantilever',(1.95,1.62,2.04),(.55,1.62,2.04),.22,.16,blue)
    i_beam(b,'Extractor_side_support',(.55,1.62,.65),(.55,1.62,2.55),.20,.12,blue)
    for z in [.65,2.55]:i_beam(b,'Extractor_end_support',(-.32,1.62,z),(.55,1.62,z),.20,.12,blue)
    for x in [-.22,.22]:
        cyl(b,'Extractor_slide_rail',(x,1.84,1.60),.045,1.90,polish,'z')
        for z in [.65,2.55]:box(b,'Extractor_rail_end',(x,1.80,z),(.12,.26,.12),iron)
    def shuttle():
        box(b,'Extractor_head',(0,1.86,2.20),(.55,.22,.24),blue)
        cyl(b,'Extractor_lift_cylinder',(0,2.10,2.20),.085,1.0,stainless)
    moving(b,'ExtractionShuttle',(0,1.84,2.20),shuttle)
    def lift():
        cyl(b,'Extractor_lift_rod',(0,1.74,2.20),.042,1.30,polish)
        for x in [-.06,.06]:
            box(b,'Extractor_tong',(x,1.22,2.20),(.028,.27,.09),work)
            box(b,'Extractor_finger',(x*.82,1.105,2.20),(.08,.04,.09),work)
    moving(b,'ExtractionLift',(0,1.2,2.2),lift)
    def casting():
        annulus(b,'Hot_precision_housing',(0,.44,.85),'y',.09,.165,.14,ember,n=segments(.17,b.lod,12))
    moving(b,'HotCasting',(0,.44,.85),casting)
    # Output deck maintains the exact G1 0.8m dock.
    for x in [-.44,.44]:
        box(b,'Output_stringer',(x,.67,2.20),(.11,.18,1.56),blue)
        for z in [1.56,2.72]:column(b,'Output_leg',x,z,.14,.65,.09,iron)
    for z in [1.53,1.76,1.99,2.22,2.45,2.68,2.90]:cyl(b,'Output_roller',(0,.73,z),.07,.79,work,'x')
    port_fitting(b,'casting',own_body=True,width=.90)
    box(b,'Gate_trim_table',(1.07,.80,2.32),(.60,.08,.67),stainless)
    for x in [.85,1.29]:column(b,'Trim_press_leg',x,2.32,.14,.77,.08,iron)
    box(b,'Trim_press_Cframe',(1.40,1.10,2.32),(.18,.66,.50),blue)
    box(b,'Trim_press_head',(1.13,1.40,2.32),(.72,.14,.40),blue)
    cyl(b,'Trim_ram',(1.05,1.21,2.32),.065,.28,polish)
    box(b,'Gate_scrap_bin',(1.05,.33,2.42),(.47,.36,.42),cabinet_grey)

def utilities(b):
    box(b,'Hydraulic_reservoir',(2.27,.46,.48),(.76,.55,.73),blue)
    cyl(b,'Pump_motor',(2.25,.88,.48),.16,.46,iron,'z')
    if b.lod!='far':
        for z in [.32,.40,.48,.56,.64]:annulus(b,'Motor_fin',(2.25,.88,z),'z',.145,.181,.024,iron,n=segments(.18,b.lod,10))
    for x in [2.06,2.17]:pipe(b,'Hydraulic_line',[(x,.72,.2),(x,.38,-.1),(1.65,.38,-.1)],.026,stainless)
    cyl(b,'Dressing_reservoir',(2.22,1.20,-.48),.25,.68,stainless)
    column(b,'Service_post',1.92,-.44,.14,1.25,.10,iron)
    box(b,'Reservoir_support',(2.14,.85,-.48),(.62,.065,.46),iron)
    annulus(b,'Reservoir_lid_seam',(2.22,1.53,-.48),'y',.244,.269,.04,stainless,n=segments(.27,b.lod,16))
    moving(b,'SprayBar',(1.92,1.13,-.44),lambda:pipe(b,'Spray_arm',[(1.92,1.13,-.44),(1.70,1.13,-.44),(1.45,.85,-.44)],.038,polish))
    for z in [-.55,-.44,-.33]:cyl(b,'Air_nozzle',(1.53,.84,z),.020,.12,stainless,'x')
    pipe(b,'Air_header',[(2.25,.95,-.50),(1.66,.95,-.50),(1.66,.95,.2)],.045,stainless)
    for z in [-.2,.0]:annulus(b,'Air_identification',(1.66,.95,z),'z',.045,.051,.05,air_band,n=12)
    # Dry die service is shown; no water jet near liquid metal.
    box(b,'Controls',(-2.14,1.10,1.86),(.78,1.80,.44),cabinet_grey)
    box(b,'Control_header',(-2.14,1.86,2.09),(.68,.20,.03),blue)
    for x in [-2.34,-2.08]:
        gauge(b,'Temperature_dial',(x,1.53,2.10),'z',.08,0,stainless)
    for x in [-2.34,-2.14,-1.94]:cyl(b,'Control_button',(x,1.25,2.115),.03,.025,safety_yellow,'z')
    stack_light(b,'Status',(-2.14,2.04,1.85),pole=.18)
    pipe(b,'Cable_trunk',[(-2.14,.19,1.65),(-2.14,.19,.4),(-1.66,.19,.4)],.045,cable_black)

def hood(b):
    from fabricated_ducts import sheet,ring,rectangle_to_round
    from mathutils import Vector
    # A sheet-metal canopy carried by a real perimeter frame and knee brackets.
    for x in [-1.90,1.90]:
        for z in [-2.35,-.65]:
            column(b,'Hood_column',x,z,.14,3.20,.10,iron)
            b.beam('Hood_knee',(x,2.80,z),(x-math.copysign(.28,x),3.13,z),.065,iron)
        i_beam(b,'Hood_support',(x,3.13,-2.35),(x,3.13,-.30),.12,.10,iron)
    for z in [-2.35,-.30]:i_beam(b,'Hood_cross_support',(-1.90,3.13,z),(1.90,3.13,z),.12,.10,iron)
    low=[(-1.58,3.25,-2.35),(1.58,3.25,-2.35),(1.58,3.25,-.30),(-1.58,3.25,-.30)]
    high=[(-1.0,3.75,-1.95),(1.0,3.75,-1.95),(1.0,3.75,-.70),(-1.0,3.75,-.70)]
    throat=[(-.15,3.75,-1.85),(.75,3.75,-1.85),(.75,3.75,-1.15),(-.15,3.75,-1.15)]
    for i in range(4):
        j=(i+1)%4;L=Vector(low[i]);R=Vector(low[j]);U=Vector(high[i]);V=Vector(high[j])
        # Three formed panels per slope; seams are raised ribs, not a flat texture.
        for k in range(3):
            t=k/3;q=(k+1)/3
            sheet(b,surface,'Hood_formed_panel',[L.lerp(R,t),L.lerp(R,q),U.lerp(V,q),U.lerp(V,t)],blue)
        for t in [0,1/3,2/3]:
            a=L.lerp(R,t)+Vector((0,.014,0));c=U.lerp(V,t)+Vector((0,.014,0))
            b.beam('Hood_stiffening_rib',tuple(a),tuple(c),.035,stainless)
        bottom=3.04 if i==2 else 3.00
        sheet(b,surface,'Hood_vertical_skirt',[(L.x,bottom,L.z),(R.x,bottom,R.z),R,L],blue)
        b.beam('Hood_folded_edge',(L.x,bottom,L.z),(R.x,bottom,R.z),.045,stainless)
        b.beam('Hood_upper_seam',tuple(U+Vector((0,.012,0))),tuple(V+Vector((0,.012,0))),.028,stainless)
        # Four top panels surround the open rectangular take-off, with no cap across it.
        sheet(b,surface,'Hood_top_panel',[high[i],high[j],throat[j],throat[i]],blue)
        p=throat[i];q=throat[j]
        sheet(b,surface,'Hood_outlet_curb',[p,q,(q[0],3.83,q[2]),(p[0],3.83,p[2])],stainless)
        b.beam('Hood_outlet_flange',(p[0],3.80,p[2]),(q[0],3.80,q[2]),.055,stainless)
    rectangle_to_round(b,surface,'Hood_tapered_takeoff',(.30,-1.50),3.83,4.08,.90,.70,.225,stainless)
    # A removable inspection panel on the front skirt; attached latch and hinges.
    box(b,'Hood_inspection_rim',(-.88,3.15,-.281),(.61,.21,.036),iron)
    box(b,'Hood_inspection_cover',(-.88,3.15,-.255),(.54,.16,.025),cabinet_grey)
    for x in [-1.06,-.70]:box(b,'Hood_hatch_hinge',(x,3.23,-.244),(.07,.025,.035),work)
    b.beam('Hood_hatch_handle',(-.96,3.14,-.226),(-.80,3.14,-.226),.022,work)
    # True circular elbows, rather than a quadratic tube with an arbitrary S bend.
    A=Vector((.30,4.23,-1.50));B=Vector((2.35,4.58,-2.10));up=Vector((0,1,0))
    direction=Vector((B.x-A.x,0,B.z-A.z)).normalized();radius=.35
    steps=lod_pick(b,12,8,5)
    first=[A+direction*radius*(1-math.cos(t*math.pi/2))+up*radius*math.sin(t*math.pi/2) for t in [i/steps for i in range(steps+1)]]
    last=[B-direction*radius+direction*radius*math.sin(t*math.pi/2)+up*radius*(1-math.cos(t*math.pi/2)) for t in [i/steps for i in range(steps+1)]]
    path=[(.30,4.08,-1.50)]+[tuple(v) for v in first]+[tuple(v) for v in last]+[(2.35,4.98,-2.10)]
    tube(b,'Fume_hollow_duct',path,.225,.012,stainless)
    for p,axis in [((.30,4.115,-1.50),(0,1,0)),(tuple(first[-1]+direction*.20),tuple(direction)),(tuple(last[0]-direction*.20),tuple(direction)),((2.35,4.96,-2.10),(0,1,0))]:
        ring(b,surface,'Duct_joint_front',Vector(p)-Vector(axis)*.022,axis,.213,.277,.032,stainless)
        ring(b,surface,'Duct_joint_back',Vector(p)+Vector(axis)*.022,axis,.213,.277,.032,stainless)
        if b.lod=='near':
            a=Vector(axis);u=a.cross(up)
            if u.length<.01:u=a.cross(Vector((1,0,0)))
            u.normalize();v=a.cross(u)
            for i in range(8):
                c=Vector(p)+.252*(u*math.cos(i*math.tau/8)+v*math.sin(i*math.tau/8))
                b.beam('Duct_flange_fastener',tuple(c-a*.047),tuple(c+a*.047),.026,work)
    if b.lod!='far':
        for curve in [first,last]:
            for fraction in [.25,.50,.75]:
                i=round(fraction*steps);axis=(curve[i+1]-curve[i-1]).normalized()
                ring(b,surface,'Elbow_fabrication_seam',curve[i],axis,.224,.230,.014,work)
    # Damper shaft and lever on the riser, accessible from the raised service landing.
    cyl(b,'Damper_shaft',(2.35,4.84,-2.29),.025,.27,work,'z')
    b.beam('Damper_lever',(2.35,4.84,-2.43),(2.16,4.74,-2.43),.035,safety_yellow)
    # Inline direct-drive axial extraction fan: hollow casing, internal hub/blades and
    # support spiders. This is stationary authored equipment, not a simulated airflow claim.
    tube(b,'Extraction_fan_casing',[(2.35,4.98,-2.10),(2.35,5.48,-2.10)],.32,.014,blue)
    for y0,y1,r0,r1 in [(4.93,4.98,.225,.32),(5.48,5.54,.32,.225)]:
        n=segments(.32,b.lod,24);verts=[(2.35+r*math.cos(i*math.tau/n),y,-2.10+r*math.sin(i*math.tau/n)) for y,r in [(y0,r0),(y1,r1),(y0,r0-.012),(y1,r1-.012)] for i in range(n)]
        faces=[(a*n+i,a*n+(i+1)%n,c*n+(i+1)%n,c*n+i) for a,c in [(0,1),(2,3),(0,2),(1,3)] for i in range(n)]
        surface(b,'Fan_reducer',verts,faces,stainless,True)
    for y in [4.99,5.47]:ring(b,surface,'Fan_service_flange',(2.35,y,-2.10),(0,1,0),.306,.35,.035,stainless)
    cyl(b,'Fan_motor_hub',(2.35,5.29,-2.10),.09,.26,iron)
    for i in range(3):
        t=i*math.tau/3;b.beam('Fan_motor_spider',(2.35+.08*math.cos(t),5.38,-2.10+.08*math.sin(t)),(2.35+.307*math.cos(t),5.38,-2.10+.307*math.sin(t)),.022,work)
    for i in range(7):
        t=i*math.tau/7;pts=[]
        for r,a,y in [(.075,t-.22,5.16),(.28,t-.12,5.13),(.28,t+.30,5.18),(.075,t+.35,5.20)]:pts.append((2.35+r*math.cos(a),y,-2.10+r*math.sin(a)))
        sheet(b,surface,'Fan_impeller_blade',pts,work,.005)
    box(b,'Fan_terminal_box',(2.69,5.22,-2.10),(.11,.18,.17),cabinet_grey)
    tube(b,'Fume_stack',[(2.35,5.54,-2.10),(2.35,5.745,-2.10)],.225,.012,stainless)
    ring(b,surface,'Stack_open_rim',(2.35,5.72,-2.10),(0,1,0),.213,.25,.05,stainless)
    column(b,'Stack_support_mast',2.82,-2.10,.14,5.45,.11,iron)
    for y in [5.02,5.43]:
        b.beam('Fan_support_bracket',(2.82,y,-2.10),(2.69,y,-2.10),.07,iron)
        ring(b,surface,'Fan_mount_collar',(2.35,y,-2.10),(0,1,0),.319,.346,.055,iron)
    # Duct saddle stands on the hood frame, never on unsupported sheet skin.
    point=first[-1]+direction*.65
    b.beam('Duct_saddle_column',(1.90,3.20,-.65),(1.90,4.28,-.65),.085,iron)
    b.beam('Duct_saddle_crossbar',(1.90,4.28,-.65),(point.x,4.28,point.z),.07,iron)
    b.beam('Duct_saddle_brace',(1.90,3.87,-.65),(point.x,4.28,point.z),.055,iron)
    b.beam('Duct_saddle_stem',(point.x,4.28,point.z),(point.x,point.y-.245,point.z),.065,iron)
    ring(b,surface,'Duct_saddle_clamp',point,direction,.224,.25,.08,iron)
    pipe(b,'Fan_electrical_conduit',[(2.74,5.20,-2.10),(2.82,5.20,-2.10),(2.82,.20,-2.10),(2.25,.20,.48)],.022,cable_black)
    platform(b,'Damper_landing',1.75,2.65,-2.80,-2.20,3.55,iron)
    for x in [1.78,2.62]:
        for z in [-2.74,-2.26]:column(b,'Landing_support',x,z,.14,3.55,.065,iron)
    handrail(b,'Landing_rail',[(1.75,-2.20),(1.75,-2.80),(2.65,-2.80),(2.65,-2.20)],3.55,.90,safety_yellow)
    ladder(b,'Hood_ladder',1.95,-2.06,.14,3.55,width=.44,m=iron)

def build(b):
    box(b,'Shared_concrete_base',(0,.07,0),(5.65,.14,5.65),concrete)
    cyl(b,'Carousel_bearing',(0,.15,-.15),.42,.16,iron)
    moving(b,'CarouselDeck',CENTER,lambda:rotor(b))
    for i in range(6):moving(b,'DieJaw'+str(i),turn((0,.40,1),i*math.tau/6),lambda i=i:mould_jaw(b,i))
    pouring(b);extraction(b);utilities(b);hood(b)
    for z in [-.7,.15,.95]:
        column(b,'West_guard_post',-1.72,z,.14,1.12,.045,safety_yellow,base=False)
    box(b,'West_splash_guard',(-1.72,.48,.12),(.035,.60,1.65),safety_yellow)
    box(b,'Trim_operator_guard',(1.38,1.08,2.69),(.50,.42,.045),safety_yellow)
    for y in [.52,1.08]:b.beam('West_guard_rail',(-1.72,y,-.72),(-1.72,y,.97),.035,safety_yellow)
    for z in [-.5,-.1,.3,.7]:b.beam('West_mesh_upright',(-1.72,.25,z),(-1.72,1.07,z),.012,iron)
    for port in SPEC['ports']:port_fitting(b,port)
    _guarded_apply(b,project,a.output,SPEC['id'],4,lambda ob,old:ROLES.get(old.name),family='casting_precision')

import mathutils
export_candidate(build,port_markers(),parents={**{'DieJaw'+str(i):'CarouselDeck' for i in range(6)},'ExtractionLift':'ExtractionShuttle'})
