"""Coolant storage ladder. G2 is the preserved legacy coolant_valve asset.
New grades retain its paired north dock; storage is not free refrigeration.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/electric_condenser_builder.py').read_text()
exec(compile(source.split('\nexport_candidate(build,')[0],'coolant_components','exec'))
from pressure_shapes import dished_vessel
from component_clearance import route_contacts
M.update({n:paint(n) for n in ['PolishedMetal','DarkAlloy','SheetGrey']})
polished=M['PolishedMetal'];alloy=M['DarkAlloy'];sheet=M['SheetGrey']
for m,n in [(polished,'PolishedMetal'),(alloy,'DarkAlloy'),(sheet,'SheetGrey')]:ROLES[m.name]=n
GRADE=SPEC['grade'];BENDS=[];JOINS={}

def route(b,name,points,r=.065,m=None,joins=''):
    m=m or (iron if GRADE==1 else metal)
    for i in range(1,len(points)-1):
        p,q,t=map(Vector,points[i-1:i+2]);ang=(q-p).angle(t-q)
        if ang<1e-5:continue
        bend=min(max(.18,r*2.8)*math.tan(ang/2),(q-p).length*.49,(t-q).length*.49)/math.tan(ang/2)
        assert bend>r*1.05,(name,i,bend,r)
        BENDS.append({'route':name,'bend':i,'radius':bend,'tube_radius':r})
    JOINS[name]={x:'Designed nozzle, branch, inline valve or structural support' for x in joins.split()}
    return run(b,name,points,r,m,max(.18,r*2.8))

def dock(b):
    p=SPEC['ports'][0];f=_PortFrame(b,p);matl=iron if GRADE==1 else metal
    ox,oy,oz=port_position(p)
    for x in [-.16,.16]:
        f.keep(tube(b,f.name+'_paired_socket',[(ox+x,oy,oz+.28),(ox+x,oy,oz)],.105,.035,matl),'body')
        f.keep(annulus(b,f.name+'_band',(ox+x,oy,oz+.22),'z',.106,.128,.065,port_band,n=lod_pick(b,16,12,8)),'band',True)
    _chevron(f,.16,.22,centre=-.16);g=_PortFrame(b,dict(p,kind='in'));_chevron(g,.16,.22,centre=.16)
    PORT_FITTINGS.setdefault(b.lod,{})[p['id']]=f.name;OWN_BODY_PORTS.add(p['id'])
    plate(b,'Dock_support',(ox,oy-.29,oz+.16),(.68,.34,.27),iron)

def ring(b,name,p,axis,r,m=None,width=.07):
    return annulus(b,name,p,axis,r-.014,r+.024,width,m or polished,n=segments(r,b.lod,16))

def flange(b,name,p,axis,r=.09):
    annulus(b,name,p,axis,r*.96,r*1.60,.075,polished,n=segments(r*1.6,b.lod,12))
    bolt_circle(b,name+'_bolt',p,axis,r*1.30,8,.018,.095,iron)

def hand_valve(b,name,p,axis,stem='x',r=.07):
    v=AXES[stem];p=Vector(p)
    cyl(b,name+'_body',tuple(p),r*1.65,.23,iron if GRADE==1 else metal,axis)
    cyl(b,name+'_stem',tuple(p+v*.17),.03,.24,iron if GRADE==1 else polished,stem)
    b.wheel(name+'_wheel',tuple(p+v*.32),.16,axis=stem)

def gauge(b,name,p):
    # Mechanical instrument face; enclosure is opaque, no decorative glow.
    x,y,z=p;cyl(b,name+'_case',(x,y,z),.13,.12,alloy,'z')
    cyl(b,name+'_face',(x,y,z+.065),.105,.018,cabinet_grey,'z')
    b.beam(name+'_needle',(x-.055,y-.045,z+.08),(x+.045,y+.045,z+.08),.014,polished)

def warning(b,x,y,z,w=.5,h=.35):
    plate(b,'Warning_mount',(x,y,z+.025),(w+.05,h+.05,.06),alloy)
    plate(b,'Cold_contents_warning',(x,y,z+.061),(w,h,.012),safety_yellow)
    for dx,dy in [(0,1),(.8,.5),(.8,-.5)]:b.beam('Cold_symbol',(x-dx*w*.23,y-dy*h*.3,z+.072),(x+dx*w*.23,y+dy*h*.3,z+.072),.018,cable_black)

def bind_wood():
    nt=wood.node_tree;bs=nt.nodes.get('Principled BSDF')
    for suffix,slot in [('Color','Base Color'),('Roughness','Roughness'),('Normal','Normal')]:
        im=bpy.data.images.load(str(Path(project,'assets/buildings/storage/timber_storage_Storage_Timber_'+suffix+'.png')),check_existing=True);im.pack();im.colorspace_settings.name='sRGB' if suffix=='Color' else 'Non-Color'
        node=nt.nodes.new('ShaderNodeTexImage');node.image=im
        if suffix=='Normal':
            norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.16;nt.links.new(node.outputs['Color'],norm.inputs['Color']);node=norm
            nt.links.new(node.outputs['Normal'],bs.inputs[slot])
        else:nt.links.new(node.outputs['Color'],bs.inputs[slot])


def wooden(b):
    # Battered legs carry floor joists; cross braces are on separate faces so they do not intersect.
    for x in [-1,1]:
        for z in [-1,1]:
            plate(b,'Masonry_foot',(x*1.02,.125,z*1.02),(.55,.25,.55),concrete)
            b.beam('Timber_leg',(x*1.02,.25,z*1.02),(x*.82,2.28,z*.82),.19,wood)
            plate(b,'Post_shoe',(x*1.01,.30,z*1.01),(.23,.10,.23),iron)
    for z in [-.85,.85]:plate(b,'Bearer',(0,2.23,z),(2.55,.22,.19),wood)
    for x in [-.80,0,.80]:plate(b,'Floor_joist',(x,2.35,0),(.16,.16,2.5),wood)
    for side in [-1,1]:
        b.beam('Tower_brace',(-.99,.45,side*.98),(.83,2.16,side*.84),.12,wood)
        b.beam('Tower_brace',(side*.98,.45,.99),(side*.84,2.16,-.83),.12,wood)
    # Individually coopered staves form a closed wall; hairline seams do not become large gaps.
    count=lod_pick(b,40,32,24)
    for i in range(count):
        a0=i*math.tau/count+.0015;a1=(i+1)*math.tau/count-.0015
        pts=[(r*math.cos(t),y,r*math.sin(t)) for y in [2.44,4.10] for r,t in [(1.01,a0),(1.10,a0),(1.10,a1),(1.01,a1)]]
        surface(b,'Wooden_stave',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],wood)
    cyl(b,'Tank_bottom',(0,2.45,0),1.07,.13,wood)
    for y in [2.57,2.90,3.40,3.96]:
        ring(b,'Iron_hoop',(0,y,0),'y',1.10,iron,.075)
        plate(b,'Hoop_tensioner',(-.10,y,1.135),(.26,.09,.10),iron)
        cyl(b,'Hoop_bolt',(-.10,y,1.20),.025,.32,iron,'x')
    # Conical roof uses radial planks, with a real eave overhang.
    for i in range(count):
        a0=i*math.tau/count;a1=(i+1)*math.tau/count-.003
        pts=[(r*math.cos(t),y,r*math.sin(t)) for y,r,t in [(4.12,1.22,a0),(4.12,1.22,a1),(4.62,.035,a1),(4.62,.035,a0),(4.06,1.22,a0),(4.06,1.22,a1),(4.56,.035,a1),(4.56,.035,a0)]]
        surface(b,'Roof_plank',pts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],wood)
    ring(b,'Eave_band',(0,4.075,0),'y',1.21,iron,.06)
    # Supply comes through the tank floor between joists, then descends in a clear central bay.
    route(b,'Water_supply',[(-.16,2.49,-.45),(-.16,.65,-.45),(-.16,.65,-2.72)],.065,joins='Tank_bottom Supply_valve')
    hand_valve(b,'Supply_valve',(-.16,1.25,-.45),'y')
    route(b,'Water_return',[(.16,.65,-2.72),(.16,.65,-1.8),(1.55,.65,-1.8),(1.55,3.85,-1.8),(1.55,3.85,0),(1.075,3.85,0)],.065,joins='Wooden_stave Return_clamp Return_pipe_bracket')
    for y in [1.0,2.0]:
        b.beam('Return_pipe_bracket',(1.01,y,-1.01),(1.55,y,-1.8),.045,iron)
        ring(b,'Return_clamp',(1.55,y,-1.8),'y',.074,iron,.05)
    # Separate wooden service ladder; stiles stop modestly above the small landing.
    for x in [-1.92,-1.45]:b.beam('Ladder_stile',(x,0,1.22),(x,2.93,1.22),.07,wood)
    for i in range(9):b.beam('Ladder_rung',(-1.92,.25+i*.265,1.22),(-1.45,.25+i*.265,1.22),.045,iron)
    plate(b,'Landing',(-1.65,2.37,.75),(1.10,.13,.85),wood)
    for z in [.38,1.10]:b.beam('Landing_brace',(-.88,1.45,z),(-1.7,2.30,z),.10,wood)
    for x in [-2.12,-1.18]:
        for z in [.38,1.10]:b.beam('Landing_post',(x,2.43,z),(x,3.30,z),.06,wood)
    for y in [2.87,3.30]:
        b.beam('Landing_rail',(-2.12,y,.38),(-1.18,y,.38),.045,wood)
        for x in [-2.12,-1.18]:b.beam('Landing_rail',(x,y,.38),(x,y,1.10),.045,wood)


def slab(b):plate(b,'Concrete_slab',(0,.15,0),(5.6,.30,5.6),concrete)

def jacket(b,name,c,r,length,axis='y',zones=()):
    ob=dished_vessel(b,surface,name,c,r,length,axis,metal,polished,zones)
    for d in [-length/2+.08,length/2-.08]:ring(b,name+'_seam',tuple(Vector(c)+AXES[axis]*d),axis,r,width=.065)
    return ob

def instrument_panel(b,x,y,z,automatic=False):
    plate(b,'Panel_post',(x,.75,z),(.16,.90,.16),iron)
    plate(b,'Instrument_panel',(x,y,z),(.78,.90,.22),cabinet_grey)
    if automatic:
        plate(b,'Display_recess',(x,y+.1,z+.122),(.60,.42,.035),cable_black)
        plate(b,'Status_display',(x,y+.12,z+.145),(.48,.27,.012),led_teal)
    else:
        for dx in [-.20,.20]:gauge(b,'Panel_gauge',(x+dx,y+.15,z+.16))
    for dx in [-.20,.20]:cyl(b,'Panel_control',(x+dx,y-.25,z+.145),.038,.08,iron,'z')

def guards(b):
    for x in [-1.45,0,1.45]:
        plate(b,'Guard_base',(x,.34,2.48),(.20,.08,.20),iron)
        b.beam('Guard_post',(x,.38,2.48),(x,1.34,2.48),.042,safety_yellow)
    for y in [.83,1.34]:b.beam('Guard_rail',(-1.45,y,2.48),(1.45,y,2.48),.038,safety_yellow)


def nitrogen(b):
    slab(b);jacket(b,'Nitrogen_jacket',(0,2.9,.30),1.10,3.8,zones=[(-1.2,-.05,blue)])
    annulus(b,'Tank_skirt',(0,.63,.30),'y',.78,.86,.58,iron,n=segments(.86,b.lod,16))
    annulus(b,'Anchor_ring',(0,.35,.30),'y',.80,1.0,.10,alloy,n=segments(1,b.lod,16))
    bolt_circle(b,'Foundation_bolt',(0,.43,.30),'y',.92,12,.03,.12,polished)
    route(b,'Nitrogen_supply',[(-.16,.65,-2.72),(-.16,.65,-1.80),(-1.65,.65,-1.80),(-1.65,1.25,-1.80),(-1.65,1.25,.30),(-1.075,1.25,.30)],.085,joins='Nitrogen_jacket Supply_valve Supply_flange')
    hand_valve(b,'Supply_valve',(-1.65,1.25,-.60),'z');flange(b,'Supply_flange',(-1.35,1.25,.30),'x',.085)
    route(b,'Nitrogen_return',[(.16,.65,-2.72),(.16,.65,-2.15),(1.65,.65,-2.15),(1.65,3.70,-2.15),(1.65,3.70,.30),(1.075,3.70,.30)],.085,joins='Nitrogen_jacket Return_flange Return_valve')
    flange(b,'Return_flange',(1.35,3.70,.30),'x',.085);hand_valve(b,'Return_valve',(1.65,1.25,-2.15),'y')
    # Pressure-building vaporiser warms a small isolated nitrogen stream, not the delivery coolant.
    for i,x in enumerate([-.46,0,.46]):
        route(b,'Pressure_builder_'+str(i),[(x,1.12,1.95),(x,2.20,1.95)],.037,joins='Pressure_lower Pressure_upper Vaporiser_fin')
        for dx in [-.12,.12]:plate(b,'Vaporiser_fin',(x+dx,1.66,1.95),(.018,.84,.28),metal)
        plate(b,'Vaporiser_fin',(x,1.66,1.95),(.28,.84,.018),metal)
    route(b,'Pressure_lower',[(-.46,1.12,1.95),(.46,1.12,1.95),(.80,1.12,1.95),(.80,1.12,1.04)],.048,joins='Nitrogen_jacket Pressure_builder Pressure_lower_flange Vaporiser_lower_rail')
    route(b,'Pressure_upper',[(-.46,2.20,1.95),(.46,2.20,1.95),(.80,2.20,1.95),(.80,4.50,1.95),(.80,4.50,1.04)],.048,joins='Nitrogen_jacket Pressure_builder Pressure_regulator Vaporiser_riser_clamp')
    cyl(b,'Pressure_regulator',(.8,2.7,1.95),.095,.20,alloy)
    support(b,'Vaporiser_riser_support',.8,2.15,4.6)
    for y in [2.9,4.3]:b.beam('Vaporiser_riser_clamp',(.8,y,2.15),(.8,y,1.95),.028,iron)
    for x in [-.64,.64]:plate(b,'Vaporiser_stand',(x,.67,1.95),(.10,.70,.10),iron)
    plate(b,'Vaporiser_lower_rail',(0,1.06,1.95),(1.38,.08,.36),iron)
    route(b,'Relief_line',[(0,5.26,.3),(0,5.72,.3),(.65,5.72,.3),(.65,6.1,.3)],.043,joins='Nitrogen_jacket Relief_valve Relief_open')
    cyl(b,'Relief_valve',(.33,5.72,.3),.075,.20,alloy,'x');tube(b,'Relief_open',[(.65,6.05,.3),(.65,6.22,.3)],.06,.015,metal)
    # Jacket vacuum tap is capped and distinct from a process outlet.
    cyl(b,'Vacuum_tap',(-.35,1.5,1.39),.075,.23,polished,'z');cyl(b,'Vacuum_cap',(-.35,1.5,1.53),.11,.06,alloy,'z')
    warning(b,0,3.25,1.41,.65,.40);instrument_panel(b,1.85,1.50,1.78);guards(b)
    for x in [-.60,.60]:
        annulus(b,'Tank_lifting_eye',(x,5.25,.3),'z',.055,.11,.065,alloy,n=lod_pick(b,20,12,8))
        plate(b,'Lifting_seat',(x,5.1,.3),(.15,.20,.10),alloy)


def helium(b):
    plate(b,'Concrete_slab',(0,.15,0),(7.6,.30,7.6),concrete)
    jacket(b,'Helium_dewar',(.60,3.40,2.15),1.50,3.2,'x',[(-1.15,-.65,blue),(.65,1.15,blue)])
    for x in [-1.03,1.03]:saddle(b,'Dewar_saddle',x+.60,3.40,2.15,1.50,.48,.30)
    # Four independently isolated nitrogen containers supply the Dewar's thermal shield.
    # Skirts carry the jackets; side nozzles stay above the skirts and away from anchors.
    for i,(x,z) in enumerate([(-1.80,-1.80),(-.20,-1.80),(-1.80,-.20),(-.20,-.20)]):
        tag='Coolant_container_'+str(i+1);sign=1 if x>-1 else -1;hx=-1+sign*1.85
        jacket(b,tag,(x,2.805,z),.64,3.91,zones=[(-1.20,-.10,blue)])
        annulus(b,tag+'_skirt',(x,.57,z),'y',.42,.50,.54,iron,n=segments(.5,b.lod,16))
        annulus(b,tag+'_anchor',(x,.35,z),'y',.43,.58,.10,alloy,n=segments(.58,b.lod,16))
        bolt_circle(b,tag+'_bolt',(x,.43,z),'y',.54,8,.022,.10,polished)
        route(b,tag+'_feed',[(x+sign*.62,1.30,z),(hx,1.30,z)],.055,joins=tag+' '+tag+'_valve Shield_header_'+str(sign))
        hand_valve(b,tag+'_valve',(-1+sign*1.63,1.30,z),'x',stem='y',r=.055)
        route(b,tag+'_relief',[(x,5.03,z),(x,5.53,z)],.035,joins=tag+' '+tag+'_relief_valve '+tag+'_vent')
        cyl(b,tag+'_relief_valve',(x,5.29,z),.065,.16,alloy)
        tube(b,tag+'_vent',[(x,5.47,z),(x,5.63,z)],.05,.012,metal)
        cyl(b,tag+'_gauge_neck',(x,2.15,z+.65),.04,.16,polished,'z')
        gauge(b,tag+'_gauge',(x,2.15,z+.77))
        warning(b,x,3.75,z+.635,.54,.34)
    for sign in [-1,1]:
        tag='Shield_header_'+str(sign);hx=-1+sign*1.85
        route(b,tag,[(hx,1.30,-1.80),(hx,1.30,.55)],.065,
              joins='Coolant_container_1_feed Coolant_container_2_feed Coolant_container_3_feed Coolant_container_4_feed Shield_cross Shield_branch '+tag+'_clamp')
        for z in [-1.3,.25]:
            support(b,tag+'_support',hx,z,1.22)
            plate(b,tag+'_clamp',(hx,1.25,z),(.16,.08,.13),iron)
    # Low cross-header passes in front of the tower skirts and behind the Dewar saddles.
    route(b,'Shield_cross',[(-2.85,1.30,.55),(-2.85,.65,.55),(.85,.65,.55),(.85,1.30,.55)],.065,joins='Shield_header_-1 Shield_header_1')
    route(b,'Shield_branch',[(.85,1.30,.05),(.85,3.40,.05),(.85,3.40,.68)],.055,joins='Shield_header_1 Helium_dewar')
    # Protect the exposed cryogenic bank while leaving central access to the dock and controls.
    for z in [-3.65,3.65]:
        for lo,hi in ([(-3.6,-2.3),(.3,3.6)] if z<0 else [(-3.6,-1.5),(1.5,3.6)]):
            for x in [lo,hi]:
                plate(b,'Bank_guard_foot',(x,.34,z),(.20,.08,.20),iron)
                b.beam('Bank_guard_post',(x,.38,z),(x,1.34,z),.05,safety_yellow)
            for y in [.83,1.34]:b.beam('Bank_guard_rail',(lo,y,z),(hi,y,z),.045,safety_yellow)
    for x in [-3.65,3.65]:
        for z in [-1.8,1.8]:
            plate(b,'Bank_guard_foot',(x,.34,z),(.20,.08,.20),iron)
            b.beam('Bank_guard_post',(x,.38,z),(x,1.34,z),.05,safety_yellow)
        for y in [.83,1.34]:b.beam('Bank_guard_rail',(x,y,-1.8),(x,y,1.8),.045,safety_yellow)
    # Same north edge tile as G1–G3: local centre moves (-1,-1) when the site grows east/south.
    route(b,'Helium_supply',[(-1.16,.65,-3.72),(-1.16,.65,-2.90),(-3.30,.65,-2.90),(-3.30,.65,2.15),(-3.30,3.40,2.15),(-1.65,3.40,2.15)],.095,joins='Helium_dewar Supply_valve Supply_flange')
    route(b,'Helium_return',[(-.84,.65,-3.72),(-.84,.65,-3.20),(3.30,.65,-3.20),(3.30,.65,2.15),(3.30,3.40,2.15),(2.85,3.40,2.15)],.095,joins='Helium_dewar Return_valve Return_flange')
    for name,x in [('Supply',-3.30),('Return',3.30)]:
        hand_valve(b,name+'_valve',(x,1.2,2.15),'y',stem='z',r=.09)
        flange(b,name+'_flange',(-1.95 if x<0 else 3.05,3.4,2.15),'x',.095)
    # Nitrogen shield discharge remains separate from helium recovery and emergency relief.
    route(b,'Shield_vent',[(1.90,4.30,.97),(1.90,4.60,.50),(2.70,4.60,.50),(2.70,6.05,.50)],.035,joins='Helium_dewar Shield_vent_open Shield_vent_clamp')
    support(b,'Shield_vent_support',2.95,.65,6.1)
    for y in [4.8,5.8]:b.beam('Shield_vent_clamp',(2.95,y,.65),(2.70,y,.50),.028,iron)
    tube(b,'Shield_vent_open',[(2.70,6.0,.50),(2.70,6.18,.50)],.05,.012,metal)
    # Large sealed neck houses service bayonets and a distinct capped recovery connection.
    cyl(b,'Service_neck',(.60,5.07,2.15),.28,.56,polished)
    ring(b,'Neck_clamp',(.60,5.32,2.15),'y',.30,width=.09)
    cyl(b,'Vacuum_service_head',(.60,5.54,2.15),.43,.38,metal)
    cyl(b,'Service_lid',(.60,5.77,2.15),.46,.08,polished)
    bolt_circle(b,'Service_lid_bolt',(.60,5.83,2.15),'y',.37,10,.025,.08,iron)
    route(b,'Helium_recovery',[(1.01,5.54,2.15),(3.12,5.54,2.15),(3.12,5.54,2.90),(3.12,1.30,2.90),(3.12,1.30,3.12)],.06,joins='Vacuum_service_head Recovery_block Recovery_cap Recovery_clamp')
    support(b,'Recovery_support',3.38,2.9,5.6)
    for y in [3.4,5.3]:b.beam('Recovery_clamp',(3.38,y,2.90),(3.12,y,2.90),.035,alloy)
    plate(b,'Recovery_block',(3.12,1.30,2.90),(.30,.25,.30),alloy)
    cyl(b,'Recovery_cap',(3.12,1.30,3.15),.10,.05,polished,'z')
    route(b,'Helium_relief',[(.19,5.54,2.15),(-.30,5.54,2.15),(-.30,6.06,2.15)],.04,joins='Vacuum_service_head Helium_relief_valve Helium_relief_open')
    cyl(b,'Helium_relief_valve',(-.30,5.8,2.15),.075,.22,alloy)
    tube(b,'Helium_relief_open',[(-.30,6.03,2.15),(-.30,6.22,2.15)],.055,.014,metal)
    # Vacuum service/pump-off valve sits on warm jacket; protected by a low service rail.
    cyl(b,'Vacuum_neck',(.1,3.4,3.71),.085,.20,polished,'z');flange(b,'Vacuum_flange',(.1,3.4,3.85),'z',.085)
    cyl(b,'Vacuum_blank',(.1,3.4,3.915),.14,.035,alloy,'z')
    warning(b,.6,3.4,3.64,.75,.45);instrument_panel(b,.30,1.5,3.40,True)
    # Distinct pressure/level instruments are connected to service tubing, not floating on shell.
    for x in [-1.05,-.60]:
        cyl(b,'Instrument_neck',(x,2.20,2.93),.04,.30,polished,'z');gauge(b,'Dewar_gauge',(x,2.20,3.12))


def build_tank(b):
    RUNS.clear();BENDS.clear();JOINS.clear();dock(b)
    {1:wooden,3:nitrogen,4:helium}[GRADE](b)
    audit=route_contacts(b.col.objects,JOINS)
    Path(a.output,SPEC['id']+'-contacts-'+b.lod+'.json').write_text(json.dumps(audit,indent=2)+'\n')
    Path(a.output,SPEC['id']+'-bends-'+b.lod+'.json').write_text(json.dumps(BENDS,indent=2)+'\n')
    assert not audit['unexpected'],audit['unexpected']
    records=[]
    def choose(ob,old):
        role=ROLES.get(old.name)
        if old in (polished,alloy,sheet):industrial_finishes.bind(old,project,role)
        records.append({'object':ob.name,'source':old.name,'finish':role or old.get('token')})
        return role
    industrial_finishes.apply(b.col.objects,project,lambda n:M[n],choose,uv_scale=lambda o,m,n:1 if n=='FineConcrete' else 3,weathering_retention=.7 if GRADE==1 else .12)
    Path(a.output,SPEC['id']+'-surfaces-'+b.lod+'.json').write_text(json.dumps(records,indent=2)+'\n')

if GRADE==1:bind_wood()
export_candidate(build_tank,port_markers())
