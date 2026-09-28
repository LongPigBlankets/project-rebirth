"""Terminal condenser G3. Same G2 envelope and docks; closed, insulated TL5 plant.
The G2 source is reused only for component helpers, never executed as a build.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/electric_condenser_builder.py').read_text()
exec(compile(source.split('\nexport_candidate(build,')[0],'condenser_components','exec'))
from pressure_shapes import dished_vessel
from component_clearance import route_contacts
M.update({name:paint(name) for name in ['DarkAlloy','PolishedMetal','SheetGrey']})
alloy=M['DarkAlloy'];polished=M['PolishedMetal'];sheet=M['SheetGrey']
ROLES[alloy.name]='DarkAlloy';ROLES[polished.name]='PolishedMetal';ROLES[sheet.name]='SheetGrey'
BENDS=[]

def route(b,name,points,r=.07,m=metal):
    # Reject elbows whose inside radius would collapse. Redesign the route, not the threshold.
    for i in range(1,len(points)-1):
        p,q,t=map(Vector,points[i-1:i+2]);angle=(q-p).angle(t-q)
        if angle<1e-5:continue
        actual=min(max(.16,r*2.8)*math.tan(angle/2),(q-p).length*.49,(t-q).length*.49)/math.tan(angle/2)
        BENDS.append({'route':name,'bend':i,'centerline_radius_m':actual,'outer_radius_m':r})
        assert actual>r*1.05,(name,'pinched elbow',actual,r)
    return run(b,name,points,r,m,bend=max(.16,r*2.8))

def ring(b,name,p,axis,r,width=.05,m=polished):
    return annulus(b,name,p,axis,r-.012,r+.018,width,m,n=segments(r,b.lod,16))

def nozzle(b,name,p,axis,r=.10):
    annulus(b,name,p,axis,r*.96,r*1.65,.075,polished,n=segments(r*1.65,b.lod,12))
    bolt_circle(b,name+'_bolt',p,axis,r*1.36,8,.016,.105,iron)

def actuator(b,name,p,axis,r=.085,stem='y'):
    # Compact electric actuator on a real inline valve body; all controls stay in reach.
    c=Vector(p);v=AXES[stem]
    cyl(b,name+'_valve',p,r*1.6,.24,metal,axis)
    cyl(b,name+'_stem',tuple(c+v*.19),.04,.18,polished,stem)
    plate(b,name+'_actuator',tuple(c+v*.32),(.24,.18,.23),alloy)
    plate(b,name+'_indicator',tuple(c+v*.43),(.13,.035,.085),blue)

def insulated_vessel(b,name,c,r,length,zones):
    ob=dished_vessel(b,surface,name,c,r,length,'y',metal,polished,zones)
    for y in [c[1]-length/2+.10,c[1]+length/2-.10]:ring(b,name+'_seam',(c[0],y,c[2]),'y',r,.055)
    return ob

def base_and_vessels(b):
    plate(b,'Concrete_slab',(0,.15,0),(5.6,.30,5.6),concrete)
    # Slightly inset steel equipment rails; no full slab tint or overlaid paint shells.
    for x in [-2.32,2.32]:plate(b,'Skid_rail',(x,.37,0),(.13,.14,4.70),iron)
    insulated_vessel(b,'Vacuum_coldbox',(-.65,3.60,-.55),1.10,5.0,[(-1.55,-.15,blue)])
    insulated_vessel(b,'Phase_separator',(1.48,3.75,-.55),.65,4.9,[(-1.40,-.15,blue)])
    for name,x,z,r,top in [('Coldbox',-.65,-.55,.85,.95),('Separator',1.48,-.55,.52,1.15)]:
        skirt=annulus(b,name+'_skirt',(x,(.35+top)/2,z),'y',r-.07,r,top-.35,iron,n=segments(r,b.lod,16))
        if name=='Separator':
            # A real clearance aperture through the skirt, not a pipe hidden inside solid steel.
            cutter=b.cyl('Temporary_skirt_opening',(x+.50,.65,z),.13,.65,axis='x',n=24)
            bpy.context.view_layer.objects.active=skirt
            mod=skirt.modifiers.new('Drain_clearance','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
            bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
        annulus(b,name+'_anchor_ring',(x,.35,z),'y',r-.06,r+.16,.10,alloy,n=segments(r+.16,b.lod,16))
        bolt_circle(b,name+'_foundation_bolt',(x,.42,z),'y',r+.08,12,.03,.12,polished)
    # Closed source-only internals explain the cold box; they are omitted from GLB export.
    plate(b,'Internal_Recuperator',(-.65,3.40,-.55),(1.25,3.75,1.0),metal)
    cyl(b,'Internal_Expander',(-.65,4.95,-.55),.25,.55,alloy,'x')
    for x in [-1.35,.05]:
        annulus(b,'Coldbox_lifting_eye',(x,6.62,-.55),'z',.065,.125,.07,alloy,n=lod_pick(b,20,12,8))
        plate(b,'Lug_seat',(x,6.49,-.55),(.16,.22,.11),alloy)
    # Hazard labels on warm jackets warn of cold contents; readable without coating the plant yellow.
    for x,y,z,w,h in [(-.65,4.35,.55,.85,.55),(1.48,4.60,.10,.60,.40)]:
        for dx in [-w*.30,w*.30]:plate(b,'Label_mount',(x+dx,y,z+.012),(.045,h*.6,.12),alloy)
        plate(b,'Warning_backing',(x,y,z+.066),(w+.05,h+.05,.035),alloy)
        plate(b,'Cold_contents_warning',(x,y,z+.087),(w,h,.012),safety_yellow)
        # A simple dark cold-warning asterisk remains visible at game scale.
        b.beam('Warning_symbol',(x,y-h*.30,z+.099),(x,y+h*.30,z+.099),.020,cable_black)
        for dy in [-1,1]:b.beam('Warning_symbol',(x-w*.20,y-dy*h*.22,z+.099),(x+w*.20,y+dy*h*.22,z+.099),.020,cable_black)
    # Front service exchanger has axial process nozzles and a separate coolant circuit.
    dished_vessel(b,surface,'Service_exchanger',(0,1.60,1.50),.45,3.4,'x',metal,polished,[(-.65,.65,blue)])
    for x in [-1.0,1.0]:saddle(b,'Service_saddle',x,1.60,1.50,.45,.42)
    for x in [-1.69,1.69]:
        annulus(b,'Service_bonnet',(x,1.60,1.50),'x',.445,.505,.08,polished,n=segments(.505,b.lod,16))
        bolt_circle(b,'Bonnet_bolt',(x,1.60,1.50),'x',.476,12,.021,.12,iron)
    # Vacuum pumping/service connections on warm outer jackets, no open cold core.
    for name,x,y,z in [('Coldbox',-.65,1.70,.55),('Separator',1.48,1.62,.10)]:
        cyl(b,name+'_vacuum_neck',(x,y,z+.08),.07,.19,polished,'z')
        nozzle(b,name+'_vacuum_flange',(x,y,z+.18),'z',.07)
        cyl(b,name+'_vacuum_cap',(x,y,z+.23),.095,.04,alloy,'z')
        plate(b,name+'_serial_plate',(x,y+.25,z+.015),(.24,.10,.025),alloy)

def process_circuits(b):
    route(b,'Inlet_riser',[port_back('gas_in'),(-2.50,.45,0),(-2.50,1.60,0)],.085)
    route(b,'Warm_feed',[(-2.50,1.60,0),(-2.50,1.60,1.50),(-1.89,1.60,1.50)],.095)
    route(b,'Cold_feed',[(-2.50,1.60,0),(-2.50,2.55,0),(-2.50,2.55,-.55),(-1.73,2.55,-.55)],.13)
    actuator(b,'Warm_isolation',(-2.50,1.60,.70),'z',.09,stem='x')
    actuator(b,'Cold_isolation',(-2.50,2.10,0),'y',.11,stem='x')
    nozzle(b,'Warm_in_nozzle',(-2.04,1.60,1.50),'x',.095)
    nozzle(b,'Cold_in_nozzle',(-1.94,2.55,-.55),'x',.13)
    route(b,'Cold_transfer',[(.43,3.60,-.55),(.845,3.60,-.55)],.13)
    for x in [.55,.73]:nozzle(b,'Transfer_bayonet',(x,3.60,-.55),'x',.13)
    route(b,'Cold_vapour_return',[(.845,5.65,-.55),(.43,5.65,-.55)],.12)
    nozzle(b,'Vapour_return_nozzle',(.63,5.65,-.55),'x',.12)
    route(b,'Recuperated_gas',[(-.65,3.20,.53),(-.65,3.20,.92),(2.50,3.20,.92),(2.50,3.20,0),(2.50,1.60,0)],.095)
    route(b,'Warm_gas_out',[(1.89,1.60,1.50),(2.50,1.60,1.50),(2.50,1.60,0)],.095)
    nozzle(b,'Warm_out_nozzle',(2.04,1.60,1.50),'x',.095)
    route(b,'Common_gas_out',[(2.50,1.60,0),(2.50,.45,0),port_back('gas_out')],.085)
    actuator(b,'Warm_out_isolation',(2.50,1.60,.70),'z',.085)
    route(b,'Cold_product',[(1.48,1.025,-.55),(1.48,.65,-.55),(2.60,.65,-.55)],.075)
    actuator(b,'Cold_product_valve',(2.15,.65,-.55),'x',.075,stem='z')
    route(b,'Warm_drain',[(.70,1.17,1.50),(.70,.65,1.50),(.70,.65,.65),(2.30,.65,.65),(2.30,.65,-.55)],.067)
    actuator(b,'Warm_drain_valve',(1.20,.65,.65),'x',.067,stem='z')
    route(b,'Product_collector',[(2.60,.65,-.55),(2.60,.65,-2.55),(-2,.65,-2.55),port_back('condensate_out')],.075)
    # Warm secondary circuit is internal to the refrigerator, not the external heat-rejection water.
    route(b,'Service_coolant_feed',[(-.65,2.03,1.50),(-.65,2.35,1.50),(-.65,2.35,.53)],.060)
    route(b,'Service_coolant_return',[(.65,2.03,1.50),(.65,2.75,1.50),(-.65,2.75,1.50),(-.65,2.75,.53)],.060)
    for x in [-.65,.65]:nozzle(b,'Service_coolant_nozzle',(x,2.16,1.50),'y',.060)
    # Shoes and pipe stanchions carry the valve banks, without passing through a nozzle throat.
    for x,z in [(-2.50,0),(2.50,0),(2.60,-1.75),(-1.05,-2.55)]:
        plate(b,'Pipe_shoe',(x,.43,z),(.25,.26,.25),iron)
    for x,z in [(-2.5,1.50),(2.5,1.50)]:
        support(b,'Service_pipe_support',x,z,1.49)
        plate(b,'Pipe_saddle_pad',(x,1.50,z),(.24,.06,.28),iron)

def refrigeration(b):
    plate(b,'Warm_package_bed',(.25,.38,-2.03),(3.80,.16,.94),iron)
    # Oil-free warm package: closed precision shells and a coaxial guarded coupling.
    cyl(b,'Drive_motor',(-.40,1.13,-2.03),.31,1.05,blue,'x')
    for x in [-.78,-.55,-.32,-.09]:ring(b,'Motor_cooling_rib',(x,1.13,-2.03),'x',.32,.055,alloy)
    cyl(b,'Compression_casing',(.83,1.13,-2.03),.365,.75,alloy,'x')
    for x in [.46,1.20]:
        ring(b,'Compression_clamp',(x,1.13,-2.03),'x',.375,.095,polished)
        bolt_circle(b,'Compressor_bolt',(x,1.13,-2.03),'x',.33,12,.022,.14,polished)
    cyl(b,'Sealed_coupling',(.28,1.13,-2.03),.20,.35,alloy,'x')
    for x in [-.70,-.12,.68,1.03]:plate(b,'Drive_foot',(x,.64,-2.03),(.23,.36,.52),iron)
    # Discharge cooler has separate water and refrigerant connections on opposite faces.
    plate(b,'Aftercooler_body',(1.42,2.05,-2.03),(.94,.90,.60),metal)
    for x in [1.0,1.84]:plate(b,'Aftercooler_pressure_plate',(x,2.05,-2.03),(.11,1.02,.72),alloy)
    if b.lod!='far':
        for i in range(lod_pick(b,13,8,4)):plate(b,'Plate_pack_seam',(1.08+i*.055,2.38,-1.72),(.017,.15,.025),polished)
    for x in [1.0,1.84]:
        for z in [-2.30,-1.76]:support(b,'Aftercooler_leg',x,z,1.56)
    route(b,'Refrigerant_discharge',[(.83,1.48,-2.03),(.83,1.72,-2.03),(.83,1.72,-2.64),(1.55,1.72,-2.64),(1.55,1.72,-2.32)],.070)
    route(b,'Refrigerant_high',[(1.25,2.35,-2.32),(1.25,2.65,-2.65),(-.65,2.65,-2.65),(-.65,2.65,-1.63)],.075)
    route(b,'Refrigerant_low',[(-.65,2.0,-1.63),(-.65,2.0,-1.94),(-1.95,2.0,-1.94),(-1.95,2.90,-1.94),(2.27,2.90,-1.94),(2.27,1.13,-1.60),(2.27,1.13,-2.03),(1.205,1.13,-2.03)],.090)
    # Local pressure instruments; no unconnected cooling fins or exposed cold expander.
    for x in [.60,1.10]:
        cyl(b,'Pressure_sensor',(x,1.59,-2.03),.045,.22,polished)
        plate(b,'Sensor_head',(x,1.76,-2.03),(.12,.09,.12),alloy)
    for x in [-.9,1.7]:plate(b,'Package_lifting_pad',(x,.5,-2.03),(.16,.10,.82),alloy)

def utilities(b):
    paired_dock(b)
    route(b,'Cooling_water_feed',[(-.16,.65,2.72),(-.16,.65,2.40),(-.40,.65,2.40),(-.40,.65,.60),(.45,.65,.60),(.45,.65,-1.50),(.75,.65,-1.50),(.75,1.80,-1.50),(1.15,1.80,-1.50),(1.15,1.80,-1.72)],.060)
    cyl(b,'Cooling_strainer',(-.40,.86,2.06),.115,.32,metal)
    nozzle(b,'Strainer_cover',(-.40,1.04,2.06),'y',.105)
    route(b,'Cooling_water_return',[(1.65,2.05,-1.72),(1.65,2.05,-1.40),(2.24,2.05,-1.40),(2.24,.90,-1.40),(2.24,.90,.75),(.16,.90,.75),(.16,.90,2.35),(.16,.65,2.35),(.16,.65,2.72)],.060)
    plate(b,'Control_pedestal',(1.55,.45,2.22),(.95,.30,.32),iron)
    plate(b,'Control_cabinet',(1.55,1.30,2.22),(1.30,1.40,.30),cabinet_grey)
    plate(b,'Display_recess',(1.55,1.54,2.377),(.92,.47,.026),cable_black)
    plate(b,'Control_display',(1.55,1.56,2.395),(.76,.33,.012),led_teal)
    for x in [1.25,1.55,1.85]:cyl(b,'Control_button',(x,.89,2.395),.04,.03,alloy,'z')
    for x in [.94,2.16]:plate(b,'Cabinet_seam',(x,1.30,2.38),(.016,1.32,.012),iron)
    plate(b,'Door_handle',(2.12,1.20,2.405),(.028,.18,.035),polished)
    # Cast-in electrical conduit in the slab; only the connection tails are external.
    route(b,'Power_cable',[port_back('electricity_in'),(.40,1.05,-2.74),(.40,.16,-2.74)],.022,cable_black)
    route(b,'Internal_Power_conduit',[(.40,.16,-2.74),(.40,.16,2.22),(1.55,.16,2.22)],.022,cable_black)
    route(b,'Cabinet_supply',[(1.55,.16,2.22),(1.55,.65,2.22)],.022,cable_black)
    route(b,'Internal_Motor_conduit',[(.40,.16,-2.03),(-.40,.16,-2.03)],.022,cable_black)
    route(b,'Motor_supply',[(-.40,.16,-2.03),(-.40,.83,-2.03)],.022,cable_black)
    # Guard protects the accessible front-west valve bank, clear of both old fluid docks.
    for x in [-2.1,-1.52,-.95]:
        plate(b,'Guard_foot',(x,.34,2.47),(.16,.08,.16),iron)
        b.beam('Service_guard_post',(x,.38,2.47),(x,1.14,2.47),.036,safety_yellow)
    for y in [.79,1.14]:b.beam('Service_guard_rail',(-2.1,y,2.47),(-.95,y,2.47),.035,safety_yellow)
    # Pressure protection is independent of normal process outflow, not a decorative steam stack.
    route(b,'Relief_header',[(2.11,5.40,-.55),(2.58,5.40,-.55),(2.58,6.45,-.55)],.042)
    cyl(b,'Relief_valve',(2.30,5.40,-.55),.077,.20,alloy,'x')
    tube(b,'Relief_open_mouth',[(2.58,6.43,-.55),(2.58,6.62,-.55)],.055,.014,metal)
    support(b,'Relief_stanchion',2.40,-.93,6.30)
    for y in [5.8,6.15]:b.beam('Relief_clamp',(2.40,y,-.93),(2.58,y,-.55),.030,iron)
    # Noninvasive level sensing on the phase vessel's outer jacket.
    for y in [1.9,5.0]:
        cyl(b,'Level_transmitter',(1.48,y,.135),.095,.11,alloy,'z')
        ring(b,'Transmitter_bezel',(1.48,y,.20),'z',.08,.026)


def build_g3(b):
    RUNS.clear();BENDS.clear();base_and_vessels(b);process_circuits(b);refrigeration(b);utilities(b)
    # Scene-wide selected-route audit starts with explicit intended component connections.
    joins={
      'Inlet_riser':'Warm_feed Cold_feed Pipe_shoe',
      'Warm_feed':'Inlet_riser Cold_feed Warm_isolation Service_exchanger Warm_in_nozzle Service_pipe_support Pipe_saddle_pad',
      'Cold_feed':'Inlet_riser Warm_feed Cold_isolation Vacuum_coldbox Cold_in_nozzle',
      'Cold_transfer':'Vacuum_coldbox Phase_separator Transfer_bayonet',
      'Cold_vapour_return':'Phase_separator Vacuum_coldbox Vapour_return_nozzle',
      'Recuperated_gas':'Vacuum_coldbox Warm_gas_out Common_gas_out',
      'Warm_gas_out':'Service_exchanger Warm_out_nozzle Warm_out_isolation Recuperated_gas Common_gas_out Service_pipe_support Pipe_saddle_pad',
      'Common_gas_out':'Warm_gas_out Recuperated_gas Pipe_shoe',
      'Cold_product':'Phase_separator Cold_product_valve Product_collector Warm_drain',
      'Warm_drain':'Service_exchanger Warm_drain_valve Cold_product Product_collector',
      'Product_collector':'Cold_product Warm_drain Pipe_shoe',
      'Service_coolant_feed':'Service_exchanger Vacuum_coldbox Service_coolant_nozzle',
      'Service_coolant_return':'Service_exchanger Vacuum_coldbox Service_coolant_nozzle',
      'Refrigerant_discharge':'Compression_casing Aftercooler_body',
      'Refrigerant_high':'Aftercooler_body Vacuum_coldbox',
      'Refrigerant_low':'Vacuum_coldbox Compression_casing Compression_clamp',
      'Cooling_water_feed':'Aftercooler_body Cooling_strainer',
      'Cooling_water_return':'Aftercooler_body',
      'Power_cable':'Concrete_slab Internal_Power_conduit',
      'Cabinet_supply':'Concrete_slab Internal_Power_conduit Control_pedestal Control_cabinet',
      'Motor_supply':'Concrete_slab Internal_Motor_conduit Drive_motor Drive_foot Warm_package_bed',
      'Relief_header':'Phase_separator Relief_valve Relief_open_mouth Relief_stanchion Relief_clamp'}
    audit=route_contacts(b.col.objects,{n:{t:'Designed nozzle, inline component, branch joint or load-bearing shoe' for t in targets.split()} for n,targets in joins.items()})
    Path(a.output,'condenser_g3-contacts-'+b.lod+'.json').write_text(json.dumps(audit,indent=2)+'\n')
    Path(a.output,'condenser_g3-bends-'+b.lod+'.json').write_text(json.dumps(BENDS,indent=2)+'\n')
    assert not audit['unexpected'],audit['unexpected']
    # New geometry must preserve every G2 interface, not merely its nominal footprint.
    g2=json.loads(Path(project,'tools/candidates/condensers.json').read_text())['candidates'][0]
    assert SPEC['ports']==g2['ports'] and SPEC['footprint']==g2['footprint'] and SPEC['height_max']==g2['height_max']
    records=[]
    def choose(ob,old):
        role=ROLES.get(old.name)
        if old in (alloy,polished,sheet):industrial_finishes.bind(old,project,role)
        records.append({'object':ob.name,'source':old.name,'finish':role or old.get('token')})
        return role
    industrial_finishes.apply(b.col.objects,project,lambda n:M[n],choose,uv_scale=3,weathering_retention=.08)
    Path(a.output,'condenser_g3-surfaces-'+b.lod+'.json').write_text(json.dumps(records,indent=2)+'\n')

export_candidate(build_g3,port_markers())
