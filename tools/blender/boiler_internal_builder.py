"""Internally fired boiler: west fuel/steam and instruments, south water, north hot water.
Editable internal furnace/coil geometry is retained; no external brick oven.
Visual/connection contract, not a certified pressure vessel or thermal design.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
boiler_source=Path(project,'tools/blender/boiler_builder.py').read_text()
exec(compile(boiler_source.split('\nruntime=')[0],'boiler_shared','exec'))
H=1.80
Z=.65
MARKERS={'Port_fuel_in':(-3,1.30,1),'Port_water_in':(2,1.05,2),
         'Port_steam_out':(-3,3.08,-1),'Port_hot_water_out':(0,1.05,-2),
         'Entry_dial_large':(-1.80,2.22,.36),'Entry_dial_small':(-1.80,2.17,.81),
         'Stoke_handle':(-2.43,1.33,.73),'Cold_control':(2,1.24,1.40),
         'Hot_control':(0,1.25,-1.25),'Chimney_tip':(1.98,3.98,.52)}

def vessel(b):
    n={'near':40,'medium':24,'far':16}[b.lod]
    profile=[(-1.66,.96),(-1.59,1),(-1.46,1.03),(1.20,1.03),(1.36,1),(1.46,.96)]
    points=[(x,H+r*math.sin(i*math.tau/n),Z+r*math.cos(i*math.tau/n)) for x,r in profile for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    faces += [tuple(reversed(range(n))),tuple((len(profile)-1)*n+i for i in range(n))]
    body=surface(b,'Water_jacket_and_steam_shell',points,faces,shell,True)
    # The loading throat actually penetrates the end plate into the dry furnace.
    bore(b,body,(-1.70,1.30,1),.31,1.1,'x')
    for x in [-1.36,-.1,1.14]:
        tube(b,'Riveted_shell_band',[(x-.04,H,Z),(x+.04,H,Z)],1.052,.027,iron)
        if b.lod=='near':
            for i in range(16):
                t=i*math.tau/16; b.lump('Band_rivet',(x,H+1.057*math.sin(t),Z+1.057*math.cos(t)),(.023,.023,.023),iron)

def dock(b,name,p,axis,r):
    axis_v=Vector((1,0,0)) if axis=='x' else Vector((0,0,1))
    if axis=='x' and p[0]<0: axis_v=-axis_v
    point=Vector(p); tube(b,name,[tuple(point-axis_v*.10),tuple(point)],r+.065,.055,iron)

def boiler(b):
    plate(b,'Foundation',(0,.10,0),(5.72,.20,3.74),refractory)
    # Low support piers, not a second oven: all firing happens inside the shell.
    for x in [-1.08,1.02]:
        plate(b,'Low_support_pier',(x,.35,Z),(.42,.30,1.70),brick)
        for z in [Z-.75,Z+.75]:
            b.beam('Cradle_leg',(x,.48,z),(x,1.16,z),.13,iron)
            b.beam('Cradle_gusset',(x,.50,Z),(x,1.16,z),.09,iron)
    vessel(b)
    tube(b,'Furnace_loading_throat',[(-2.24,1.30,1),(-1.20,1.30,1)],.35,.045,iron)
    # The dry furnace and return tubes are isolated from the surrounding water.
    # Retained as editable geometry for future cutaways; hidden by opaque shell.
    tube(b,'Internal_dry_furnace',[(-1.25,1.30,1),(1.26,1.30,1)],.35,.045,iron)
    for z in [.38,.66,.94]: tube(b,'Internal_return_flue',[(-1.20,1.92,z),(1.48,1.92,z)],.065,.015,iron)
    for z in [.81,.93,1.05,1.17]:
        b.beam('Fuel_grate',(-2.15,1.18,z),(.85,1.18,z),.035,iron)
    plate(b,'Cold_fuel_bed',(-1.70,1.21,1),(.78,.035,.48),dark)
    plate(b,'Ash_cleanout',(-2.22,.93,1),(.08,.17,.47),iron)
    # Open hinged fire door exposes the actual loading passage; no permanent glow.
    door=plate(b,'Hinged_fire_door',(0,0,0),(.07,.68,.70),shell)
    door.rotation_euler.z=math.radians(55)
    door.location=xyz((-2.24-.35*math.sin(math.radians(55)),1.30,.63+.35*math.cos(math.radians(55))))
    b.cyl('Fire_door_hinge',(-2.24,1.30,.63),.045,.76,iron)
    b.beam('Door_latch',(-2.49,1.31,.73),(-2.49,1.44,.73),.035,iron)
    plate(b,'Fuel_loading_tray',(-2.62,.91,1),(.74,.08,.88),iron)
    for z in [.58,1.42]: plate(b,'Fuel_tray_cheek',(-2.62,1.01,z),(.74,.16,.04),iron)
    for x in [-2.86,-2.30]: b.beam('Fuel_tray_leg',(x,.20,1),(x,.88,1),.075,iron)
    # Dedicated flue chamber at the opposite end. It alone feeds the dark stack.
    b.cyl('Rear_smokebox',(1.60,1.69,Z),.76,.30,shell,axis='x',n=b.n)
    pipe(b,'Combustion_flue',[(1.65,2.10,.52),(1.98,2.10,.52),(1.98,3.76,.52)],.20,shell)
    tube(b,'Sooted_chimney_mouth',[(1.98,3.61,.52),(1.98,3.76,.52)],.204,.03,dark)
    for y in [2.22,3.58]: tube(b,'Stack_band',[(1.98,y-.045,.52),(1.98,y+.045,.52)],.23,.035,iron)
    for x in [1.83,2.13]: b.beam('Raincap_stay',(x,3.68,.52),(x,3.88,.52),.024,iron)
    n=16 if b.lod=='near' else 8
    surface(b,'Open_chimney_raincap',[(1.98,3.98,.52)]+[(1.98+.30*math.cos(i*math.tau/n),3.86,.52+.30*math.sin(i*math.tau/n)) for i in range(n)],[(0,i+1,(i+1)%n+1) for i in range(n)],shell,True)
    # Steam is taken from the TOP space and exits the west loading face.
    # Offset north of the fuel opening so the header/supports leave access clear.
    pipe(b,'Steam_crown_and_entry_header',[(.05,2.75,Z),(.05,3.08,Z),(.05,3.08,-1),(-3,3.08,-1)],.105)
    b.cyl('Steam_crown_valve',(.05,2.93,Z),.15,.17,iron)
    # Ground-reachable geared extension for the elevated steam valve.
    shaft(b,'Steam_valve_extension',(.05,2.95,.84),(.05,1.35,1.55),.023,iron)
    b.wheel('Steam_valve_handwheel',(.05,1.35,1.55),.13)
    dock(b,'Steam_out_flange',(-3,3.08,-1),'x',.105)
    for x in [-.80,-2.63]:
        b.beam('Steam_header_post',(x,.20,-1),(x,2.93,-1),.07,iron)
        plate(b,'Steam_header_saddle',(x,2.96,-1),(.22,.075,.28),iron)
    # South supply branches to boiler make-up and an isolated hot-water coil.
    pipe(b,'South_water_inlet',[(2,1.05,2),(2,1.05,1.02),(1.32,1.05,Z)],.067)
    dock(b,'Water_in_flange',(2,1.05,2),'z',.067)
    b.cyl('Feed_check_valve',(2,1.05,1.15),.11,.18,iron,axis='z')
    shaft(b,'Feed_valve_stem',(2,1.05,1.40),(2,1.24,1.40),.025,iron)
    b.wheel('Cold_handwheel',(2,1.24,1.40),.11)
    # Heat-exchanger coil: separate clean-water circuit, not a boiler blowdown tap.
    coil=[]
    for i in range(49 if b.lod=='near' else 25):
        count=48 if b.lod=='near' else 24; t=i/count
        coil.append((1.15-1.15*t,1.70+.20*math.sin(t*math.tau*3),.13+.20*math.cos(t*math.tau*3)))
    pipe(b,'Internal_hot_water_coil',coil,.025)
    pipe(b,'Internal_coil_supply',[(1.32,1.05,Z),(1.15,1.40,.33),(1.15,1.70,.33)],.035)
    pipe(b,'North_hot_water_outlet',[(0,1.70,.33),(0,1.70,-.65),(0,1.05,-.95),(0,1.05,-2)],.065)
    dock(b,'Hot_water_out_flange',(0,1.05,-1.90),'z',.065)
    b.cyl('Hot_water_valve',(0,1.05,-1.25),.10,.19,iron,axis='z')
    shaft(b,'Hot_valve_stem',(0,1.05,-1.25),(0,1.25,-1.25),.026,iron)
    b.wheel('Hot_handwheel',(0,1.25,-1.25),.11)
    for p in [(2,.66,1.4),(0,.65,-1.50)]:
        plate(b,'Water_pipe_support',p,(.14,.88,.18),iron)
    # Independent pressure relief; not connected to the steam production header.
    pipe(b,'Independent_relief',[(-.78,2.73,Z),(-.78,3.27,Z),(-.78,3.27,.28)],.045)
    b.cyl('Safety_relief_body',(-.78,2.96,Z),.085,.22,iron)
    # Both dial faces point west above the fire door, not along the barrel side.
    for z,y,r in [(.36,2.22,.13),(.81,2.17,.10)]:
        pipe(b,'Entry_gauge_siphon',[(-1.62,y,z),(-1.71,y+.14,z),(-1.75,y,z)],.018)
        b.cyl('Entry_gauge_case',(-1.76,y,z),r,.065,iron,axis='x')
        b.cyl('Entry_gauge_face',(-1.80,y,z),r*.84,.012,dial,axis='x')
        if b.lod=='near': b.beam('Entry_gauge_needle',(-1.813,y,z),(-1.813,y+.05,z+.05),.009,dark)
    for y in [1.66,2.34]: pipe(b,'Entry_level_gauge_tap',[(-1.62,y,-.02),(-1.80,y,-.02)],.023)
    shaft(b,'Entry_level_column',(-1.80,1.66,-.02),(-1.80,2.34,-.02),.023,dial)
    for z in [-.08,.04]: b.beam('Entry_level_guard',(-1.83,1.60,z),(-1.83,2.40,z),.016,iron)
    pipe(b,'Maintenance_blowdown',[(.8,.80,Z),(.8,.40,Z),(.8,.40,.06)],.035)

footer=boiler_source[boiler_source.index('\nruntime='):]
start=footer.index('for name,p in '); end=footer.index('.items():',start)
footer=footer[:start]+'for name,p in MARKERS'+footer[end:]
# Internal coil/furnace tubes remain in editable Blender source, not opaque runtime.
footer=footer.replace('for original in b.col.objects:\n        ob=',"for original in b.col.objects:\n        if original.name.startswith('Internal_'): continue\n        ob=")
exec(compile(footer,'boiler_export','exec'))
