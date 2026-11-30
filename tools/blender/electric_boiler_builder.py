"""Owner-approved horizontal Boiler G2. Godot metres; staged editable three-LOD source.

Immersion heaters, independent relief, G1 fluid docks. Articulation is not gameplay animation.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
from curved_shapes import segments
from pipe_shapes import rounded_path as circular_path

M={name:paint(name) for name in ('FineConcrete','DarkAlloy','SatinSteel','CleanEnamel','CoatedCabinet','InsulationLagging','WorkingSteel')}
lag=paint('InsulationLagging')
ROLES={iron.name:'DarkAlloy',concrete.name:'FineConcrete',blue.name:'CleanEnamel',stainless.name:'SatinSteel',cabinet_grey.name:'CoatedCabinet'}
RUNS={}
Y,Z,R=1.70,.10,1.08

def cyl(b,name,p,r,h,m=stainless,axis='y'):
    return b.cyl(name,p,r,h,m,axis=axis,n=segments(r,b.lod,8))

def run(b,name,points,r=.055,m=stainless,bend=None):
    path=circular_path(points,bend or max(.10,r*2.2),lod_pick(b,6,3,2))
    RUNS[name]=(path,r)
    return lean_tube(b,name,path,r,lod_pick(b,12,8,6),m)

def shell(b,name,c,r,barrel,head,m=lag,painted=False,axis='x'):
    """One continuous horizontal shell with ellipsoidal ends and face-assigned cladding."""
    c=Vector(c);n=segments(r,b.lod,lod_pick(b,40,24,16));k=lod_pick(b,7,4,3)
    rings=[]
    for j in range(k+1):
        t=j/k*math.pi/2;rings.append((-barrel/2-head*math.cos(t),max(.001,r*math.sin(t))))
    rings.append((barrel/2,r))
    for j in range(1,k+1):
        t=j/k*math.pi/2;rings.append((barrel/2+head*math.sin(t),max(.001,r*math.cos(t))))
    pts=[((c.x+x,c.y+rr*math.cos(i*math.tau/n),c.z+rr*math.sin(i*math.tau/n)) if axis=='x' else (c.x+rr*math.cos(i*math.tau/n),c.y+x,c.z+rr*math.sin(i*math.tau/n))) for x,rr in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    faces += [tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))]
    ob=surface(b,name,pts,faces,m,True)
    if painted:
        ob.data.materials.append(blue)
        for face in ob.data.polygons:
            p=sum((Vector(pts[i]) for i in face.vertices),Vector())/len(face.vertices)
            selected=(p.y>3.30) if axis=='y' else (p.x<c.x-barrel/2-1e-5 or abs(math.atan2(p.z-c.z,p.y-c.y))<math.acos(.38/r))
            if selected:face.material_index=1
    return ob

def saddle(b,name,x,y,z,r,bottom,width=.20):
    count=lod_pick(b,20,12,8)
    arc=[(z+r*math.cos(t),y+r*math.sin(t)) for t in [math.radians(210)+math.radians(120)*j/count for j in range(count+1)]]
    outline=[(arc[0][0],bottom),(arc[-1][0],bottom)]+list(reversed(arc));n=len(outline)
    pts=[(xx,yy,zz) for xx in (x-width/2,x+width/2) for zz,yy in outline]
    surface(b,name,pts,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],iron)
    plate(b,name+'_foot',(x,bottom-.04,z),(.48,.08,r*1.95),iron)
    if b.lod=='near':
        for dx in [-.15,.15]:
            for dz in [-r*.73,r*.73]:cyl(b,name+'_anchor',(x+dx,bottom+.025,z+dz),.027,.065,stainless)

def footing(b,name,x,z,top):
    plate(b,name+'_foot',(x,.24,z),(.28,.08,.28),iron)
    plate(b,name,(x,(.28+top)/2,z),(.075,top-.28,.075),iron)

def foundations(b):
    plate(b,'Foundation',(0,.10,0),(5.6,.20,3.92),concrete)
    for x in [-1.05,1.05]:saddle(b,'Main_saddle',x,Y,Z,R,.29,.23)
    for x in [-1.05,1.05]:
        for z in [-.68,.88]:b.beam('Saddle_gusset',(x-.18,.30,z),(x-.18,.78,z),.065,iron)
    # Drain grate has real slots and is inset at slab-top height.
    plate(b,'Drain_recess',(-.35,.201,1.53),(1.35,.005,.15),cable_black)
    for i in range(lod_pick(b,20,12,7)):plate(b,'Drain_grate',(-.98+1.26*i/(lod_pick(b,20,12,7)-1),.214,1.53),(.025,.024,.15),iron)

def main_vessel(b):
    shell(b,'Main_shell',(0,Y,Z),R,2.8,.5,painted=True)
    for x in [-1.38,-.50,.50,1.38]:
        annulus(b,'Cladding_band',(x,Y,Z),'x',R+.001,R+.022,.045,stainless,n=segments(R,b.lod,16))
        plate(b,'Band_latch',(x,2.04,1.145),(.10,.09,.055),stainless)
        if b.lod=='near':
            for dz in [-.035,.035]:cyl(b,'Band_latch_bolt',(x,2.04,1.18+dz),.012,.025,iron,'z')
    # End cover is an inspection manway; no throat, tray or furnace door.
    cyl(b,'Manway_neck',(-1.89,1.36,.1),.30,.18,iron,'x')
    flange(b,'Manway_cover',(-2.015,1.36,.1),'x',.345,.07,12,stainless)
    cyl(b,'Manway_face',(-2.06,1.36,.1),.285,.025,iron,'x')
    for z in [-.02,.22]:b.beam('Manway_handle',(-2.095,1.28,z),(-2.095,1.45,z),.022,stainless)
    for y,z in [(1.94,.38),(1.74,-.40)]:
        run(b,'Gauge_tap',[(-1.67,y,z),(-2.05,y,z)],.024)
        gauge(b,'West_gauge',(-2.09,y,z),'-x',.125,stem=.12,m=stainless)
        if b.lod=='near':
            for i in range(11):
                t=math.radians(-130+i*26)
                b.beam('Gauge_tick',(-2.133,y+.078*math.cos(t),z+.078*math.sin(t)),(-2.133,y+.095*math.cos(t),z+.095*math.sin(t)),.004,iron)
    # Level glass is a separate instrument with two connected taps and guards.
    for y in [1.03,2.03]:run(b,'Level_tap',[(-1.64,y,-.50),(-2.03,y,-.50)],.025)
    run(b,'Level_column',[(-2.03,1.03,-.50),(-2.03,2.03,-.50)],.036,cable_black)
    plate(b,'Level_glass',(-2.072,1.53,-.50),(.015,.86,.038),refractory)
    for z in [-.56,-.44]:b.beam('Level_guard',(-2.09,.99,z),(-2.09,2.07,z),.015,stainless)
    handwheel(b,'Level_isolator',(-2.14,1.04,-.50),'x',.075,iron)
    # Internal heater tubes are editable but omitted from opaque runtime GLB.
    for y in [1.35,1.95]:
        for x in [.53,.65,.77]:run(b,'Internal_heater',[(x,y,1.10),(x,y,-.62),(x+.04,y,-.62),(x+.04,y,1.10)],.018,stainless)

def steam_and_relief(b):
    run(b,'Steam_header',[(0,2.76,.10),(0,3.08,.10),(0,3.08,-1),port_back('steam_out')],.12,lag)
    for x in [-2.56,-.65]:
        footing(b,'Steam_post',x,-1,2.94)
        plate(b,'Steam_shoe',(x,2.95,-1),(.21,.08,.25),iron)
    flange(b,'Steam_joint',(-.85,3.08,-1),'x',.17,.065,8,stainless)
    # Reach rod keeps the raised main valve operable from ground.
    cyl(b,'Steam_stop_body',(-1.65,3.08,-1),.16,.27,stainless,'x')
    run(b,'Steam_reach_rod',[(-1.65,3.08,-1),(-2.23,3.08,-1),(-2.23,1.42,-1)],.018,iron)
    handwheel(b,'Steam_stop_wheel',(-2.23,1.42,-1),'y',.13,iron)
    # Independent safety takeoff: narrow open relief pipe, no chimney hood.
    run(b,'Relief_inlet',[(.7,2.76,.10),(.7,2.97,.10)],.045)
    cyl(b,'Relief_spring_body',(.7,2.99,.10),.075,.22,stainless)
    moving(b,'SafetyValve',(.7,3.02,.10),lambda:b.beam('Relief_lever',(.7,3.02,.10),(.91,3.05,.10),.024,signal_red))
    run(b,'Relief_discharge',[(.7,3.01,.10),(.7,3.24,.10),(.30,3.24,.10),(.30,3.24,-1.65),(.30,3.90,-1.65)],.055)
    tube(b,'Relief_open_mouth',[(.30,3.86,-1.65),(.30,4.10,-1.65)],.065,.014,stainless)
    footing(b,'Relief_post',.57,-1.65,3.86)
    for y in [3.82]:b.beam('Relief_brace',(.57,y,-1.65),(.30,y,-1.65),.03,iron)

def standing_feedtank(b):
    # Vented receiver distinguishes G2 without changing the horizontal primary boiler.
    # 0.84 m finished diameter, lower head .45 m, upper head 3.90 m.
    shell(b,'Feedtank_shell',(1.35,2.175,-1.50),.42,3.03,.21,painted=True,axis='y')
    for y in [1.05,2.25,3.30]:
        annulus(b,'Feedtank_band',(1.35,y,-1.50),'y',.421,.438,.040,stainless,n=segments(.438,b.lod,12))
    for t in [0,math.tau/3,2*math.tau/3]:
        x=1.35+.30*math.cos(t);z=-1.50+.30*math.sin(t)
        plate(b,'Feedtank_foot',(x,.24,z),(.15,.08,.15),iron)
        b.beam('Feedtank_leg',(x,.28,z),(x,.60,z),.065,iron)
    # Accessible inspection neck and a connected external level column on its west side.
    cyl(b,'Feedtank_inspection_neck',(.93,1.35,-1.5),.11,.12,stainless,'x')
    flange(b,'Feedtank_inspection_cover',(.86,1.35,-1.5),'x',.14,.045,6,stainless)
    for y in [1.15,2.65]:run(b,'Feedtank_level_tap',[(.94,y,-1.5),(.82,y,-1.5)],.018)
    run(b,'Feedtank_level',[(.82,1.15,-1.5),(.82,2.65,-1.5)],.025,cable_black)
    plate(b,'Feedtank_level_face',(.79,1.90,-1.5),(.012,1.34,.028),refractory)
    # Open atmospheric vent; never connected to the pressure relief main.
    run(b,'Feedtank_vent',[(1.35,3.88,-1.5),(1.35,4.07,-1.5),(1.55,4.07,-1.5),(1.55,4.00,-1.5)],.035)
    tube(b,'Feedtank_vent_mouth',[(1.55,4.02,-1.5),(1.55,3.94,-1.5)],.037,.008,stainless)
    # The make-up feed rises outside the cabinet and crosses above its service envelope.
    run(b,'Water_supply',[port_back('water_in'),(2,1.05,1.65),(2.83,1.05,1.65),(2.83,2.95,1.65),(2.83,2.95,-1.50),(1.75,2.95,-1.50)],.055)
    valve(b,'Feed_isolator',(2.40,1.05,1.65),'x',.055,stem='y',stem_length=.15,wheel_r=.10,m=stainless)
    footing(b,'Feed_riser_post',2.65,1.45,2.89)
    b.beam('Feed_riser_bracket',(2.65,2.87,1.45),(2.83,2.87,1.65),.035,iron)
    # Low tank outlet supplies the existing pump; no extra external port or gameplay buffer.
    run(b,'Feedtank_suction',[(1.35,.47,-1.50),(1.35,.38,-1.50),(1.35,.38,-1.15),(1.75,.38,-1.15),(1.75,.38,1.05),(1.75,.52,1.05),(1.30,.52,1.05),(1.30,.52,1.31)],.075)
    # Overflow uses an unvalved water seal and discharges over an inset drain grate.
    run(b,'Feedtank_overflow',[(1.66,3.40,-1.78),(1.88,3.40,-1.78),(1.88,.65,-1.78),(1.88,.65,-1.91),(1.88,1.15,-1.91),(1.99,1.15,-1.91),(1.99,.28,-1.91)],.028)
    plate(b,'Feedtank_drain_recess',(1.99,.202,-1.85),(.16,.005,.22),cable_black)
    for i in range(lod_pick(b,5,4,3)):plate(b,'Feedtank_drain_grate',(1.93+i*.12/(lod_pick(b,5,4,3)-1),.214,-1.85),(.012,.020,.22),iron)
    run(b,'Feedtank_drain',[(1.10,.57,-1.66),(1.10,.49,-1.85),(1.99,.49,-1.85),(1.99,.25,-1.85)],.022)

def water_and_calorifier(b):
    # Compact feed pump fits in the south-east bay and leaves the south dock open.
    plate(b,'Pump_base',(1.55,.28,1.48),(1.05,.16,.46),iron)
    cyl(b,'Pump_body',(1.20,.52,1.48),.18,.26,stainless,'x')
    cyl(b,'Pump_motor',(1.83,.52,1.48),.17,.44,cabinet_grey,'x')
    for x in [1.67,1.98]:plate(b,'Pump_motor_foot',(x,.38,1.48),(.11,.12,.32),iron)
    for x in [1.68,1.76,1.84,1.92,2.00]:annulus(b,'Motor_fin',(x,.52,1.48),'x',.17,.185,.018,iron,n=lod_pick(b,20,12,8))
    moving(b,'FeedPump',(1.51,.52,1.48),lambda:cyl(b,'Pump_coupling',(1.51,.52,1.48),.055,.24,stainless,'x'))
    annulus(b,'Pump_guard',(1.51,.52,1.48),'x',.09,.115,.25,iron,n=lod_pick(b,16,10,8))
    run(b,'Feed_delivery',[(1.20,.69,1.48),(1.20,.85,1.48),(1.27,.85,1.48),(1.27,1.05,1.48),(1.27,1.05,.95)],.067)
    cyl(b,'Feed_check',(1.27,1.05,1.27),.095,.16,stainless,'z')
    shell(b,'Calorifier',(-.3,1.05,-1.42),.20,1.2,.09)
    for x in [-.75,.15]:saddle(b,'Calorifier_saddle',x,1.05,-1.42,.20,.29,.12)
    for x in [-.90,.30]:annulus(b,'Calorifier_band',(x,1.05,-1.42),'x',.201,.218,.035,stainless,n=lod_pick(b,20,12,8))
    run(b,'Calorifier_cold',[(2.20,1.05,1.65),(2.20,1.05,1.79),(2.20,.40,1.79),(.55,.40,1.79),(.55,.40,-1.42),(.55,1.05,-1.42),(.39,1.05,-1.42)],.045)
    run(b,'Calorifier_hot',[(0,1.05,-1.60),port_back('hot_water_out')],.065)
    run(b,'Calorifier_steam',[(-.40,3.08,-1),(-.40,3.08,-1.42),(-.40,1.24,-1.42)],.040,lag)
    run(b,'Condensate_return',[(-.70,.86,-1.42),(-.70,.46,-1.42),(.35,.46,-1.42),(.35,.46,.10),(.35,.64,.10)],.032)
    cyl(b,'Condensate_trap',(-.70,.63,-1.42),.075,.16,stainless)
    # Individual circuit supports terminate at the actual pipe underside.
    for x,z,y in [(2.20,1.79,.35),(.55,.50,.35),(.35,-.60,.41)]:
        plate(b,'Small_pipe_stool',(x,(.20+y)/2,z),(.13,y-.20,.15),iron)
    run(b,'Blowdown',[(.72,.64,.10),(.72,.28,.10),(.72,.28,1.35),(.30,.28,1.35)],.032)
    valve(b,'Blowdown_valve',(.72,.28,1.0),'z',.032,stem='y',stem_length=.16,wheel_r=.07,m=stainless)
    run(b,'Blowdown_drain',[(.30,.28,1.35),(.30,.25,1.35),(.30,.25,1.53)],.032)

def electrics(b):
    # Cabinet opens north into a clear 0.7 m service strip.
    plate(b,'Control_cabinet',(2.38,1.28,-.86),(.70,2.00,.55),cabinet_grey)
    for x in [2.15,2.61]:plate(b,'Cabinet_foot',(x,.24,-.86),(.13,.08,.42),iron)
    plate(b,'Cabinet_door',(2.38,1.28,-1.15),(.63,1.89,.032),cabinet_grey)
    b.beam('Cabinet_handle',(2.60,.90,-1.19),(2.60,1.12,-1.19),.022,cable_black)
    for y in [1.45,1.55,1.65,1.75]:plate(b,'Cabinet_louvre',(2.26,y,-1.175),(.24,.018,.014),iron)
    for x,m in [(2.31,beacon_green),(2.44,beacon_amber),(2.57,beacon_red)]:cyl(b,'Status_lens',(x,1.28,-1.181),.027,.018,m,'z')
    cyl(b,'Control_switch',(2.40,.96,-1.19),.043,.032,cable_black,'z')
    # Side-mounted flanged heater banks read clearly from the G1 operator camera.
    # Their long elements withdraw south during shutdown into temporary service space.
    for y in [1.35,1.95]:
        cyl(b,'Heater_neck',(.65,y,1.14),.17,.24,stainless,'z')
        flange(b,'Heater_flange',(.65,y,1.275),'z',.205,.065,8,stainless)
        plate(b,'Heater_terminal',(.65,y,1.39),(.38,.35,.17),cabinet_grey)
        for dy in [-.10,0,.10]:
            run(b,'Heater_cable',[(.84,y+dy,1.39),(2.43,y+dy,1.39),(2.43,y+dy,-.58)],.027,cable_black)
        if b.lod=='near':
            for dx in [-.14,.14]:
                for dy in [-.12,.12]:cyl(b,'Terminal_screw',(.65+dx,y+dy,1.49),.014,.025,stainless,'z')
    # Cleats and carriers support the heater conduits instead of leaving a floating rack.
    footing(b,'Cable_carrier',2.50,.75,2.11)
    b.beam('Cable_cleat_rail',(1.50,1.18,1.44),(1.50,2.12,1.44),.025,iron)
    for y in [1.20,2.10]:b.beam('Cable_crossarm',(2.50,y,.75),(2.43,y,.75),.025,iron)
    for y in [1.35,1.95]:
        b.beam('Cable_tank_bracket',(1.38,y,1.08),(1.50,y,1.44),.028,iron)
        if b.lod!='far':
            for dy in [-.10,0,.10]:
                annulus(b,'Cable_cleat',(1.50,y+dy,1.39),'x',.027,.038,.035,iron,n=lod_pick(b,12,8,6))
                annulus(b,'Cable_cleat',(2.43,y+dy,.75),'z',.027,.038,.035,iron,n=lod_pick(b,12,8,6))
    run(b,'Pump_cable',[(2.36,.50,-.58),(2.36,.43,-.58),(2.36,.43,1.48),(1.92,.43,1.48),(1.92,.44,1.48)],.023,cable_black)

def checks(b):
    expected={'Port_water_in':(2,1.05,2),'Port_steam_out':(-3,3.08,-1),'Port_hot_water_out':(0,1.05,-2)}
    assert port_markers()==expected,'G1 fluid contract drift'
    assert .09-.055>=.035-1e-9,'Pump coupling/guard radial clearance'
    assert 1.48-.185-(Z+R)>.10,'Pump separates from vessel'
    assert -1.15-(-1.98)>.70,'North cabinet access strip'
    assert .7+R<3 and Y+R<3.08,'Main vessel stays below raised header'
    assert -1.50+.438 < Z-R-.06,'Standing tank separates from main shell'
    assert 1.35+.438 < 2.38-.35-.20,'Standing tank clears cabinet'
    # Explicit route-pair sampling: these circuits must not cut through one another.
    pairs=[('Calorifier_cold','Condensate_return'),('Pump_cable','Calorifier_cold'),('Feed_delivery','Heater_cable')]
    records=[]
    def samples(path):
        out=[]
        for a0,a1 in zip(path,path[1:]):
            p,q=Vector(a0),Vector(a1);n=max(1,math.ceil((q-p).length/.04));out.extend(p+(q-p)*i/n for i in range(n+1))
        return out
    for first,second in pairs:
        pa,ra=RUNS[first];pb,rb=RUNS[second]
        gap=min((p-q).length for p in samples(pa) for q in samples(pb))-ra-rb
        records.append({'first':first,'second':second,'clearance_m':gap})
        assert gap>.015,(first,second,gap)
    Path(a.output,'boiler_g2-clearances-'+b.lod+'.json').write_text(json.dumps({'scope':'G1 anchors, analytical cabinet/pump envelopes and selected unrelated pipe pairs; not a full collision proof','checks':records},indent=2)+'\n')

def build(b):
    RUNS.clear();foundations(b);main_vessel(b);steam_and_relief(b);water_and_calorifier(b);standing_feedtank(b);electrics(b);checks(b)
    assignments=[]
    def choose(ob,old):
        role=ROLES.get(old.name)
        if old is lag:industrial_finishes.bind(old,project,'InsulationLagging')
        assignments.append({'object':ob.name,'source':old.name,'finish':role or old.get('token')})
        return role
    industrial_finishes.apply(b.col.objects,project,lambda name:M[name],choose,uv_scale=2.5,weathering_retention=.10)
    Path(a.output,'boiler_g2-surfaces-'+b.lod+'.json').write_text(json.dumps(assignments,indent=2)+'\n')

export_candidate(build,port_markers())
