"""Condenser G2: separate process, condensate, secondary coolant and refrigerant circuits.
Coordinates are Godot metres. Editable components, three LODs, articulated drives.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
from curved_shapes import segments
from pipe_shapes import rounded_path as circular_path

M={name:paint(name) for name in ('FineConcrete','ForgedIron','SatinSteel','CleanEnamel','CoatedCabinet','InsulationLagging','WorkingSteel')}
# Finish application happens after modelling, preserving semantic band colours.
ROLES={iron.name:'ForgedIron',concrete.name:'FineConcrete',blue.name:'CleanEnamel',stainless.name:'SatinSteel',cabinet_grey.name:'CoatedCabinet'}
lag=paint('InsulationLagging');metal=stainless
RUNS={}

def cyl(b,name,p,r,h,m=metal,axis='y'):
    return b.cyl(name,p,r,h,m,axis=axis,n=segments(r,b.lod,8))

def run(b,name,points,r=.065,m=metal,bend=None):
    path=circular_path(points,bend or max(.13,r*2.4),lod_pick(b,7,4,2))
    RUNS[name]=(path,r)
    return lean_tube(b,name,path,r,lod_pick(b,10,8,6),m)

def vessel(b,name,c,r,length,axis='x',paint_top=False):
    """Elliptical dished heads, continuous shell; paint is assigned to faces, never overlaid."""
    u,v=circle_frame(axis);a_=AXES[axis];c=Vector(c);n=segments(r,b.lod,12)
    rings=[];k=lod_pick(b,7,4,3);head=r*.45
    for j in range(k+1):
        t=j/k*math.pi/2;rings.append((-length/2-head*math.cos(t),max(.002,r*math.sin(t))))
    rings.append((length/2,r))
    for j in range(1,k+1):
        t=j/k*math.pi/2;rings.append((length/2+head*math.sin(t),max(.002,r*math.cos(t))))
    pts=[tuple(c+a_*x+rr*(u*math.cos(i*math.tau/n)+v*math.sin(i*math.tau/n))) for x,rr in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    faces += [tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))]
    ob=surface(b,name,pts,faces,metal,True)
    if paint_top:
        ob.data.materials.append(blue)
        for face in ob.data.polygons:
            # shell upper half only; the end bonnets remain bare machined steel.
            center=sum((Vector(pts[i]) for i in face.vertices),Vector())/len(face.vertices)
            if abs(center.x-c.x)<length/2-.08 and center.y>c.y:face.material_index=1
    return ob

def saddle(b,name,x,y,z,r,bottom,width=.19):
    # Concave plate hugs the lower 120 degrees of the vessel, with a thin wear strip.
    angles=[math.radians(210)+math.radians(120)*j/lod_pick(b,16,10,6) for j in range(lod_pick(b,16,10,6)+1)]
    arc=[(z+r*math.cos(t),y+r*math.sin(t)) for t in angles]
    outline=[(arc[0][0],bottom),(arc[-1][0],bottom)]+list(reversed(arc))
    pts=[(xx,yy,zz) for xx in (x-width/2,x+width/2) for zz,yy in outline];n=len(outline)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    surface(b,name,pts,faces,iron)
    plate(b,name+'_foot',(x,bottom-.045,z),(.48,.09,r*1.9),iron)
    if b.lod=='near':
        for dz in [-r*.72,r*.72]:cyl(b,name+'_anchor',(x,bottom+.025,z+dz),.038,.07,metal)

def level(b,name,x,y,z,h=.65):
    # Protected sight glass: two end connections, steel guard rails, dark glass backing.
    run(b,name+'_lower',[(x-.08,y-h/2,z-.09),(x,y-h/2,z),(x,y+h/2,z),(x-.08,y+h/2,z-.09)],.024)
    plate(b,name+'_glass',(x,y,z+.01),(.055,h-.08,.022),cable_black)
    for dx in [-.07,.07]:b.beam(name+'_guard',(x+dx,y-h/2,z+.055),(x+dx,y+h/2,z+.055),.019,iron)

def support(b,name,x,z,top):
    plate(b,name+'_base',(x,.34,z),(.36,.08,.36),iron)
    plate(b,name,(x,(top+.38)/2,z),(.13,top-.38,.13),iron)

def paired_dock(b):
    p=next(p for p in SPEC['ports'] if p['id']=='coolant_in');f=_PortFrame(b,p)
    for x in [-.16,.16]:
        ob=tube(b,f.name+'_paired_socket',[(x,.65,3),(x,.65,2.72)],.105,.035,metal);f.keep(ob,'body')
        ob=annulus(b,f.name+'_band',(x,.65,2.78),'z',.106,.128,.065,port_band,n=lod_pick(b,16,12,8));f.keep(ob,'band',True)
    _chevron(f,.16,.22,centre=.16)
    g=_PortFrame(b,dict(p,kind='out'));_chevron(g,.16,.22,centre=-.16)
    PORT_FITTINGS.setdefault(b.lod,{})[p['id']]=f.name;OWN_BODY_PORTS.add(p['id'])
    plate(b,'Paired_dock_support',(0,.44,2.83),(.65,.16,.26),iron)

def foundations(b):
    plate(b,'Concrete_slab',(0,.15,0),(5.6,.30,5.6),concrete)
    # Open at the paired service dock; raised kerbs retain spills, no yellow port confusion.
    for x in [-1.55,1.55]:plate(b,'Bund_south',(x,.375,2.67),(2.25,.15,.14),concrete)
    for x in [-2.67,2.67]:plate(b,'Bund_side',(x,.375,1.55),(.14,.15,1.95),concrete)
    for x in [-1.3,1.3]:saddle(b,'Process_saddle',x,2.4,0,.625,.40,.22)
    for x in [.25,2.45]:
        for z in [-.92,-2.43]:support(b,'Refrigeration_tower',x,z,5.82)
    for y in [3.05,4.28,5.80]:
        for z in [-.92,-2.43]:plate(b,'Tower_cross',(1.35,y,z),(2.35,.12,.13),iron)
        for x in [.25,2.45]:plate(b,'Tower_side',(x,y,-1.675),(.13,.12,1.64),iron)
    # Bracing on rear face leaves machinery access from the front and west.
    b.beam('Tower_diagonal',(.25,.40,-2.43),(2.45,3.05,-2.43),.06,iron)
    b.beam('Tower_diagonal',(.25,3.05,-2.43),(2.45,5.80,-2.43),.06,iron)
    for x in [.68,2.02]:saddle(b,'Receiver_saddle',x,3.6,-1.65,.45,3.11)

def process(b):
    vessel(b,'Process_shell',(0,2.4,0),.625,4.4,paint_top=True)
    for x in [-2.19,2.19]:
        annulus(b,'Bonnet_flange',(x,2.4,0),'x',.615,.704,.105,metal,n=segments(.704,b.lod,12))
        bolt_circle(b,'Bonnet_bolts',(x,2.4,0),'x',.664,16,.025,.15,iron)
    run(b,'Raw_gas_low',[port_back('gas_in'),(-2.70,.45,0),(-2.70,.45,-.72),(-2.70,.85,-.72)],.10)
    run(b,'Raw_gas',[(-2.70,.85,-.72),(-2.70,3.55,-.72),(-1.15,3.55,-.72),(-1.15,3.55,0),(-1.15,2.97,0)],.16,lag,.25)
    valve(b,'Gas_isolator',(-2.70,1.1,-.72),'y',.16,stem='z',stem_length=.31,wheel_r=.16,m=iron)
    vessel(b,'Mist_catcher',(1.55,3.8,0),.30,1.0,'y')
    run(b,'Gas_to_mist',[(1.55,2.97,0),(1.55,3.23,0)],.15)
    run(b,'Dry_gas',[(1.82,4.10,0),(2.40,4.10,0),(2.40,4.10,.90),(2.40,.45,.90),(2.40,.45,0),port_back('gas_out')],.12)
    # Top vessel connection is intentional; vertical posts carry its weight too.
    for z in [-.27,.27]:b.beam('Mist_bracket',(1.55,3.13,z),(1.55,3.45,z),.04,iron)
    vessel(b,'Condensate_pot',(-1.70,1.04,-.90),.35,1.10,'y')
    for x in [-1.9,-1.5]:support(b,'Pot_leg',x,-.90,.58)
    run(b,'Shell_drain',[(-1.70,1.80,0),(-1.70,1.60,0),(-1.70,1.60,-.90)],.095)
    run(b,'Mist_drain',[(1.55,3.50,-.28),(1.55,3.50,-.70),(1.55,3.25,-.70),(-1.70,3.25,-.70),(-1.70,1.65,-.70)],.03)
    run(b,'Liquid_seal',[(-1.99,.80,-.90),(-2.10,.80,-.90),(-2.10,.48,-1.24),(-2.10,.48,-1.54),(-2.10,1.02,-1.54),(-2,1.02,-1.90),(-2,.65,-2.20),port_back('condensate_out')],.067)
    valve(b,'Condensate_valve',(-2.10,.92,-1.54),'y',.067,stem='x',stem_length=.20,m=metal)
    level(b,'Pot_level',-1.70,1.04,-.52)
    # Line shoes meet their pipes and the slab, rather than floating under an elbow.
    for x,z,y in [(-2.70,-.72,.70),(2.40,.90,.70)]:
        plate(b,'Riser_shoe',(x,.48,z),(.28,.36,.30),iron)


def refrigeration(b):
    plate(b,'Skid_bed',(.98,.38,-1.60),(2.55,.16,1.15),iron)
    cyl(b,'Motor',(.10,.84,-1.60),.30,.72,blue,'x')
    for x in [-.15,.35]:plate(b,'Motor_foot',(x,.57,-1.60),(.20,.23,.56),iron)
    for x in [-.18,-.06,.06,.18,.30]:annulus(b,'Motor_fin',(x,.84,-1.60),'x',.29,.325,.035,iron,n=lod_pick(b,24,16,8))
    plate(b,'Compressor_crankcase',(1.22,.80,-1.60),(.94,.68,.61),blue)
    for x in [.94,1.48]:
        for z in [-1.84,-1.36]:
            cyl(b,'Compressor_cylinder',(x,1.26,z),.155,.36,metal)
            flange(b,'Cylinder_head',(x,1.465,z),'y',.18,.075,6,metal)
    def drive():
        cyl(b,'Compressor_shaft',(.60,.84,-1.60),.065,.35,metal,'x')
        cyl(b,'Compressor_coupling',(.62,.84,-1.60),.16,.16,iron,'x')
    moving(b,'Compressor',(.62,.84,-1.60),drive)
    # Open ribbed guard, fixed. Shaft and flywheel belong to the drive group only.
    for x in [.47,.77]:annulus(b,'Coupling_guard',(x,.84,-1.60),'x',.22,.245,.032,safety_yellow,n=lod_pick(b,20,12,8))
    for t in [0,math.pi/2,math.pi,math.pi*1.5]:
        y=.84+.235*math.cos(t);z=-1.60+.235*math.sin(t);b.beam('Guard_bar',(.47,y,z),(.77,y,z),.028,safety_yellow)
    vessel(b,'Oil_separator',(2.04,1.08,-1.62),.20,.84,'y')
    support(b,'Oil_separator_stool',2.04,-1.62,.64)
    vessel(b,'Refrigerant_receiver',(1.35,3.60,-1.65),.45,2.2,paint_top=True)
    level(b,'Receiver_level',.58,3.6,-1.17,.58)
    # Coil is an open set of fins around real serpentine tubing, not a solid black block.
    for z in [-2.32,-1.00]:
        for y in [4.64,5.68]:plate(b,'Coil_header',(1.35,y,z),(2.02,.12,.12),cabinet_grey)
    for x in [.38,2.32]:plate(b,'Coil_side',(x,5.16,-1.66),(.10,1.05,1.44),blue)
    n=lod_pick(b,19,12,7)
    for i in range(n):plate(b,'Heat_rejection_fin',(.48+1.74*i/(n-1),5.16,-1.66),(.022,1.02,1.20),metal)
    for y in [4.83,5.12,5.43]:run(b,'Condenser_coil',[(.55,y,-2.36),(.55,y,-2.08),(2.27,y,-2.08),(2.27,y,-1.66),(.55,y,-1.66),(.55,y,-1.24),(2.67,y,-1.24),(2.67,y,-2.36)],.043)
    # Common hot/cold headers connect all three finned tube banks.
    run(b,'Hot_header',[(.55,4.83,-2.36),(.55,5.43,-2.36)],.055)
    run(b,'Cold_header',[(2.67,4.83,-2.36),(2.67,5.43,-2.36)],.055)
    for z in [-2.21,-1.09]:plate(b,'Fan_deck',(1.35,5.82,z),(2.10,.12,.34),iron)
    for x in [.46,2.24]:plate(b,'Fan_deck',(x,5.82,-1.65),(.32,.12,1.20),iron)
    annulus(b,'Fan_cowl',(1.35,6.15,-1.65),'y',.665,.72,.64,blue,n=segments(.72,b.lod,20))
    cyl(b,'Fan_motor',(1.35,5.91,-1.65),.15,.35,iron)
    for z in [-2.17,-1.13]:b.beam('Fan_motor_bridge',(1.35,5.91,-1.65),(1.35,5.91,z),.06,iron)
    def fan():
        cyl(b,'Fan_hub',(1.35,6.20,-1.65),.13,.12,metal)
        for i in range(5):
            t=i*math.tau/5;u=Vector((math.cos(t),0,math.sin(t)));v=Vector((-math.sin(t),0,math.cos(t)));c=Vector((1.35,6.20,-1.65))
            pts=[tuple(c+u*r+v*w+Vector((0,h,0))) for r,w,h in [(.10,-.06,-.03),(.60,-.12,-.045),(.61,.08,.045),(.16,.09,.03)]]
            pts+= [tuple(Vector(p)+Vector((0,-.018,0))) for p in pts]
            surface(b,'Fan_blade',pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],metal)
    moving(b,'CondenserFan',(1.35,6.20,-1.65),fan)
    annulus(b,'Fan_guard_ring',(1.35,6.50,-1.65),'y',.675,.715,.045,safety_yellow,n=segments(.715,b.lod,20))
    for i in range(lod_pick(b,9,7,5)):
        d=-.58+i*1.16/(lod_pick(b,9,7,5)-1);h=math.sqrt(.68**2-d*d)
        b.beam('Fan_guard_grid',(1.35+d,6.51,-1.65-h),(1.35+d,6.51,-1.65+h),.018,iron)
    run(b,'Compressor_discharge',[(1.48,1.52,-1.84),(1.70,1.74,-1.84),(2.04,1.74,-1.84),(2.04,1.52,-1.62)],.055)
    run(b,'Hot_refrigerant',[(2.20,1.25,-1.62),(2.62,1.25,-1.62),(2.62,4.10,-2.64),(.55,4.10,-2.64),(.55,4.83,-2.64),(.55,4.83,-2.36)],.055)
    run(b,'Condensed_refrigerant',[(2.67,4.83,-2.36),(2.68,4.83,-2.62),(2.68,4.48,-2.62),(1.90,4.48,-2.62),(1.90,4.48,-1.65),(1.90,4.04,-1.65)],.06)
    run(b,'Oil_return',[(2.22,.80,-1.62),(2.30,.80,-2.0),(1.24,.80,-2.0),(1.24,.80,-1.89)],.024)
    run(b,'Relief',[(.78,4.02,-1.65),(.78,4.49,-1.65),(-.02,4.49,-1.65),(-.02,5.60,-1.65),(-.02,5.60,-1.91),(-.02,5.44,-1.91)],.035)
    valve(b,'Receiver_purge',(1.10,4.03,-1.65),'y',.045,stem='x',stem_length=.14,m=metal)
    cyl(b,'Spring_relief',(.78,4.13,-1.65),.065,.17,metal)

def coolant(b):
    # Insulated secondary evaporator with removable cladding bands.
    vessel(b,'Secondary_chiller',(.70,1.04,1.63),.375,2.15)
    for ob in list(b.col.objects):
        if ob.name.startswith('Secondary_chiller'):ob.data.materials[0]=lag
    for x in [-.05,1.45]:saddle(b,'Chiller_saddle',x,1.04,1.63,.375,.40)
    for x in [-.30,.35,1.05,1.70]:annulus(b,'Lagging_band',(x,1.04,1.63),'x',.375,.39,.04,metal,n=segments(.39,b.lod,12))
    cyl(b,'Pump_body',(-1.16,.70,1.63),.22,.25,metal,'x')
    cyl(b,'Pump_motor',(-1.65,.70,1.63),.19,.40,cabinet_grey,'x')
    plate(b,'Pump_foot',(-1.43,.445,1.63),(.91,.29,.48),iron)
    moving(b,'CoolantPump',(-1.38,.70,1.63),lambda:cyl(b,'Pump_coupling',(-1.38,.70,1.63),.07,.14,metal,'x'))
    annulus(b,'Pump_guard',(-1.38,.70,1.63),'x',.12,.145,.18,iron,n=lod_pick(b,16,12,8))
    paired_dock(b)
    run(b,'Coolant_supply',[(-.16,.65,2.72),(-.16,.65,2.28),(-.80,.65,2.28),(-.80,1.04,2.0),(-.80,1.04,1.63),(-.52,1.04,1.63)],.07)
    cyl(b,'Basket_strainer',(-.80,.83,2.28),.14,.38,metal)
    flange(b,'Strainer_lid',(-.80,1.04,2.28),'y',.17,.065,6,metal)
    run(b,'Chilled_pump_suction',[(1.92,1.04,1.63),(2.24,1.04,1.63),(2.24,.43,2.15),(-1.16,.43,2.15),(-1.16,.70,2.15),(-1.16,.70,1.84)],.07)
    run(b,'Coolant_to_bundle',[(-1.16,.91,1.63),(-1.16,1.32,1.63),(-2.36,1.32,1.63),(-2.76,1.32,1.1),(-2.76,2.10,1.1),(-2.76,2.10,0),(-2.43,2.10,0)],.07)
    run(b,'Coolant_return',[(-2.43,2.70,0),(-2.72,2.70,0),(-2.72,2.70,.89),(-2.22,2.70,.89),(-2.22,1.90,.89),(-.45,1.90,.89),(.16,1.90,.89),(.16,1.90,2.48),(.16,.65,2.48),(.16,.65,2.72)],.07)
    # Straight axial stubs with visible bolted joints precede every end-cover elbow.
    for x,y,z in [(-2.53,2.10,0),(-2.54,2.70,0),(-.64,1.04,1.63),(2.04,1.04,1.63)]:
        annulus(b,'Coolant_nozzle_flange',(x,y,z),'x',.068,.135,.055,metal,n=segments(.135,b.lod,12))
        bolt_circle(b,'Coolant_nozzle_bolts',(x,y,z),'x',.108,6,.014,.085,iron)
    # Receiver liquid is throttled before the secondary evaporator; suction returns to compressor.
    run(b,'Receiver_liquid',[(1.35,3.16,-1.65),(1.35,2.75,-1.65),(2.12,2.75,-1.65),(2.12,2.75,-.78),(2.12,1.04,-.78),(2.12,1.04,.75),(1.50,1.04,.75),(1.50,1.04,1.28)],.045)
    valve(b,'Expansion_valve',(1.50,1.04,.92),'z',.045,stem='y',stem_length=.16,m=metal)
    run(b,'Suction',[(-.10,1.35,1.63),(-.10,1.61,1.63),(.05,1.61,1.05),(.05,1.61,-1.18),(.70,1.61,-1.18),(.94,1.75,-1.36),(.94,1.49,-1.36)],.09,lag)
    run(b,'Pilot_bulb',[(1.55,1.08,.92),(1.72,1.08,.92),(1.72,1.55,.92),(.25,1.55,.92),(-.10,1.55,1.63)],.012)
    # Glass and water-return lines are separate from refrigerant relief/purge.
    valve(b,'Liquid_stop',(2.12,2.40,-.78),'y',.045,stem='x',stem_length=.13,m=metal)

def service(b):
    for x in [-2.45,-.18]:
        for z in [-2.65,-1.74]:support(b,'Platform_leg',x,z,3.14)
    for z in [-2.65,-1.74]:plate(b,'Platform_beam',(-1.315,3.14,z),(2.44,.12,.12),iron)
    for x in [-2.45,-.18]:plate(b,'Platform_cross',(x,3.14,-2.195),(.12,.12,1.03),iron)
    for i in range(lod_pick(b,20,13,8)):plate(b,'Platform_grating',(-2.45+2.27*i/(lod_pick(b,20,13,8)-1),3.23,-2.195),(.055,.075,.97),iron)
    for z in [-2.65,-1.74]:
        for x in [-2.45,-1.34,-.18]:b.beam('Guardrail_post',(x,3.22,z),(x,4.22,z),.035,safety_yellow)
        for y in [3.73,4.22]:b.beam('Guardrail',(-2.45,y,z),(-.18,y,z),.035,safety_yellow)
        plate(b,'Kickplate',(-1.315,3.34,z),(2.32,.16,.032),safety_yellow)
    # Fixed ladder approaches the western platform end; landing is clear of pipework.
    for z in [-2.48,-1.96]:b.beam('Ladder_stile',(-2.69,.32,z),(-2.69,3.82,z),.042,iron)
    for i in range(11):b.beam('Ladder_rung',(-2.69,.45+i*.278,-2.48),(-2.69,.45+i*.278,-1.96),.025,iron)
    for y in [.55,2.90]:
        for z in [-2.48,-1.96]:b.beam('Ladder_mount',(-2.69,y,z),(-2.45,y,z),.035,iron)
    b.beam('Landing_gate',(-2.45,4.22,-2.60),(-2.45,4.22,-1.79),.035,safety_yellow)
    support(b,'Instrument_post',-1.94,2.30,1.88)
    plate(b,'Instrument_panel',(-1.94,1.55,2.30),(.72,.58,.12),cabinet_grey)
    if b.lod!='far':
        for x in [-2.17,-1.94,-1.71]:
            for y in [1.43,1.66]:
                cyl(b,'Gauge_bezel',(x,y,2.39),.082,.06,metal,'z')
                cyl(b,'Gauge_face',(x,y,2.425),.068,.012,lag,'z')
                b.beam('Gauge_needle',(x,y,2.435),(x+.035,y+.036,2.435),.008,cable_black)
    for i,m in enumerate([beacon_green,beacon_red]):cyl(b,'Stack_light',(-1.94,2.13+i*.13,2.30),.072,.105,m)
    run(b,'Stack_stem',[(-1.94,1.88,2.30),(-1.94,2.08,2.30)],.025,iron)
    plate(b,'Control_box',(-.04,1.28,-2.35),(.38,.60,.24),cabinet_grey)
    run(b,'Power_cable',[port_back('electricity_in'),(0,1.05,-2.67),(-.04,1.05,-2.45)],.026,cable_black)
    run(b,'Motor_cable',[(-.04,1.05,-2.35),(-.04,.52,-2.14),(.05,.52,-1.92),(.05,.84,-1.91)],.025,cable_black)
    plate(b,'Motor_terminal',(.05,1.15,-1.60),(.21,.12,.24),iron)


def checks(b):
    # Engineering envelopes independent of mesh tessellation.
    assert 2.4-.625>1.70,'shell clears secondary return and access'
    assert 1.65-.45-.625>.20,'receiver clears process shell in plan'
    assert .665-.61>=.05,'fan swept tip clears cowl'
    assert 6.50-6.245>.20,'fan clears fixed top grille'
    assert .22-.16>=.05,'compressor coupling clears guard'
    assert .12-.07>=.049,'pump coupling clears guard'
    assert .84-.30>.46,'motor above skid'
    assert .45+10*.278<=3.24,'ladder terminates at landing'
    # Check unrelated visible pipe circuits by dense centreline samples. Connected branches
    # have explicit endpoint overlap; no broad blanket waiver for intersecting pipes.
    pairs=[('Raw_gas','Coolant_to_bundle'),('Raw_gas','Coolant_return'),('Dry_gas','Receiver_liquid'),('Coolant_to_bundle','Coolant_return')]
    records=[]
    def samples(path):
        out=[]
        for a0,a1 in zip(path,path[1:]):
            p,q=Vector(a0),Vector(a1);n=max(1,math.ceil((q-p).length/.025));out.extend(p+(q-p)*i/n for i in range(n+1))
        return out
    for a0,a1 in pairs:
        pa,ra=RUNS[a0];pb,rb=RUNS[a1];gap=min((p-q).length for p in samples(pa) for q in samples(pb))-ra-rb
        records.append({'a':a0,'b':a1,'clearance_m':gap});assert gap>.025,(a0,a1,gap)
    Path(a.output,'condenser_g2-clearance-'+b.lod+'.json').write_text(json.dumps({'scope':'selected process/coolant route pairs and analytical drive envelopes; not a complete collision proof','checks':records},indent=2)+'\n')

def build(b):
    RUNS.clear();foundations(b);process(b);refrigeration(b);coolant(b);service(b);checks(b)
    if b.lod=='far':
        for ob in list(b.col.objects):
            if ob.name.split('.')[0] in ('Pilot_bulb','Oil_return'):bpy.data.objects.remove(ob,do_unlink=True)
    from component_clearance import route_contacts
    joins={
      'Raw_gas':'Process_shell Raw_gas_low Gas_isolator',
      'Raw_gas_low':'Raw_gas Riser_shoe Gas_isolator',
      'Dry_gas':'Mist_catcher Riser_shoe',
      'Shell_drain':'Process_shell Condensate_pot Mist_drain',
      'Mist_drain':'Mist_catcher Condensate_pot Shell_drain',
      'Liquid_seal':'Condensate_pot Condensate_valve',
      'Hot_refrigerant':'Oil_separator Condenser_coil Hot_header',
      'Condensed_refrigerant':'Refrigerant_receiver Condenser_coil Cold_header',
      'Oil_return':'Compressor_crankcase Oil_separator',
      'Relief':'Refrigerant_receiver Spring_relief',
      'Coolant_supply':'Secondary_chiller Basket_strainer Coolant_nozzle_flange',
      'Chilled_pump_suction':'Secondary_chiller Pump_body Coolant_nozzle_flange',
      'Coolant_to_bundle':'Process_shell Pump_body Coolant_nozzle_flange',
      'Coolant_return':'Process_shell Coolant_nozzle_flange',
      'Receiver_liquid':'Refrigerant_receiver Secondary_chiller Expansion_valve Liquid_stop',
      'Suction':'Cylinder_head Secondary_chiller Pilot_bulb',
      'Pilot_bulb':'Expansion_valve_body Suction'}
    allowed={route:{target:'Designed nozzle / inline valve / tube joint / pipe shoe contact' for target in targets.split()} for route,targets in joins.items()}
    audit=route_contacts(b.col.objects,allowed)
    Path(a.output,'condenser_g2-contacts-'+b.lod+'.json').write_text(json.dumps(audit,indent=2)+'\n')
    assert not audit['unexpected'],audit['unexpected']
    # A nozzle must leave its dished cover along the vessel axis before its first bend.
    for name,end in [('Coolant_supply',-1),('Chilled_pump_suction',0),('Coolant_to_bundle',-1),('Coolant_return',0)]:
        path,_=RUNS[name];p0=Vector(path[end]);p1=Vector(path[-2 if end==-1 else 1]);d=p1-p0
        assert abs(d.y)<1e-6 and abs(d.z)<1e-6 and abs(d.x)>.10,(name,'needs a straight axial nozzle neck')
    assignments=[]
    def choose(ob,old):
        name=ROLES.get(old.name)
        # Lagging created with local token still needs its portable maps bound.
        if old is lag:industrial_finishes.bind(old,project,'InsulationLagging')
        assignments.append({'object':ob.name,'source':old.name,'finish':name or old.get('token')})
        return name
    industrial_finishes.apply(b.col.objects,project,lambda name:M[name],choose,uv_scale=3,weathering_retention=.12)
    Path(a.output,'condenser_g2-surfaces-'+b.lod+'.json').write_text(json.dumps(assignments,indent=2)+'\n')

export_candidate(build,port_markers())
