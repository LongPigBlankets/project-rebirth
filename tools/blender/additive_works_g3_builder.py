"""Sealed TL5 powder-bed cell, with separate operator and powder-service aisles."""
import math
import sys
from pathlib import Path

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes

PIVOTS.clear()
satin, alloy, machined = [paint(k) for k in ('SatinSteel','DarkAlloy','WorkingSteel')]
pane = paint('FusionViewportGlass')
for material, finish in [(satin,'SatinSteel'),(alloy,'DarkAlloy'),(machined,'WorkingSteel'),
                         (iron,'ForgedIron'),(brown,'SheetGrey'),(concrete,'FineConcrete')]:
    industrial_finishes.bind(material,project,finish)

def panel(b,name,at,size,mat=satin,r=.018):
    return b.box(name,at,size,mat,bevel=r if b.lod=='near' else 0)

def cyl(b,name,at,r,length,axis='y',mat=satin,n=40):
    return b.cyl(name,at,r,length,mat,axis=axis,n=lod_pick(b,n,max(12,n//2),max(8,n//4)))

def studs(b,name,x,y,z,w,h,mat=machined):
    if b.lod=='far': return
    for sx in (-1,1):
        for sy in (-1,1):
            cyl(b,name,(x+sx*w/2,y+sy*h/2,z),.023,.021,'z',mat,6)

def vessel(b,name,x,z,levels,mat=satin):
    n=lod_pick(b,48,28,16)
    coords=[(x+r*math.cos(i*math.tau/n),y,z+r*math.sin(i*math.tau/n)) for y,r in levels for i in range(n)]
    faces=[tuple(range(n)),tuple(reversed(range(len(coords)-n,len(coords))))]
    faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(levels)-1) for i in range(n))
    return surface(b,name,coords,faces,mat,False)

def door_frame(b,name,x,y,z,w,h,edge,depth,mat):
    def corners(width,height,cut):
        a,d=width/2,height/2
        return [(-a+cut,-d),(a-cut,-d),(a,-d+cut),(a,d-cut),(a-cut,d),(-a+cut,d),(-a,d-cut),(-a,-d+cut)]
    loops=[(w,h,.145,-depth/2),(w,h,.145,depth/2),(w-2*edge,h-2*edge,.093,depth/2),(w-2*edge,h-2*edge,.093,-depth/2)]
    verts=[(x+u,y+v,z+t) for width,height,cut,t in loops for u,v in corners(width,height,cut)]
    faces=[(j*8+i,j*8+(i+1)%8,((j+1)%4)*8+(i+1)%8,((j+1)%4)*8+i) for j in range(4) for i in range(8)]
    return surface(b,name,verts,faces,mat,False)

def duct(b,name,points,r,mat=satin):
    pipe(b,name,points,r,mat,bend=min(.32,1.7*r),sides=lod_pick(b,32,20,12))
    for a1,a2 in zip(points,points[1:]):
        start,end=Vector(a1),Vector(a2)
        if (end-start).length < 4*r:continue
        axis=(end-start).normalized()
        for t in (.22,.78):
            c=start.lerp(end,t)
            shaft(b,name+'_rolled_joint',c-axis*.024,c+axis*.024,r+.023,alloy)

def access_panel(b,name,x,y,z,w,h,mat=satin):
    panel(b,name+'_seal',(x,y,z),(w,.1+h,.055),alloy,.024)
    panel(b,name,(x,y,z+.032),(w-.042,h,.05),mat,.022)
    studs(b,name+'_captive_screw',x,y,z+.065,w-.13,h-.12)
    panel(b,name+'_latch',(x+w*.32,y+h*.32,z+.072),(.107,.062,.023),machined)

def roller_table(b,name,x0,x1):
    for z in (-.50,.50):
        panel(b,name+'_channel',((x0+x1)/2,.704,z),(x1-x0,.175,.10),blue)
        for x in (x0+.095,x1-.095):
            panel(b,name+'_leg',(x,.48,z),(.116,.54,.105),satin)
            panel(b,name+'_adjuster',(x,.228,z),(.25,.055,.22),alloy)
    count=lod_pick(b,13,9,6)
    for j in range(count):
        x=x0+(j+.5)*(x1-x0)/count
        cyl(b,name+'_roll',(x,.746,0),.054,.94,'z',machined)
        if b.lod=='near':cyl(b,name+'_bearing',(x,.746,.565),.032,.03,'z',alloy,6)

def floor(b):
    panel(b,'Foundation',(0,.10,0),(9.98,.20,9.98),concrete,.045)
    for ix in range(5):
        for iz in range(5):
            panel(b,'Slab_joint',(ix*2-4,.205,iz*2-4),(1.988,.012,1.988),concrete,.003)
    for x in (-2.63,2.38):
        for j in range(5):
            z=-3.25+j*1.51
            panel(b,'Service_trench',(x,.220,z),(.32,.018,1.46),alloy)
            for k in range(lod_pick(b,18,10,5)):
                zz=z-.67+1.34*k/(lod_pick(b,18,10,5)-1)
                panel(b,'Trench_grating',(x,.235,zz),(.30,.015,.032),satin,0)
    for p in SPEC['ports']:port_fitting(b,p,own_body=p['transport_class']=='palletized')
    roller_table(b,'Powder_infeed',-4.96,-3.06)
    roller_table(b,'Parts_outfeed',3.05,4.96)
    # A sealed feed tote and two nested flanged brackets distinguish the transfer ends.
    for x in (-4.14,4.02):
        for z in (-.29,.29):panel(b,'Pallet_runner',(x,.852,z),(.99,.103,.12),alloy)
        panel(b,'Pallet_top',(x,.934,0),(1.05,.073,.80),satin)
    panel(b,'Lidded_powder_tote',(-4.14,1.17,0),(.72,.40,.65),brown,.035)
    panel(b,'Tote_clamping_rim',(-4.14,1.40,0),(.78,.08,.70),machined)
    for xx in (3.78,4.24):
        panel(b,'Bracket_foot',(xx,1.00,0),(.36,.07,.59),satin)
        for zz in (-.17,.17):
            annulus(b,'Finished_bearing_bracket',(xx,1.16,zz),'z',.079,.161,.093,satin)
            for side in (-1,1):
                b.beam('Printed_bracket_web',(xx+side*.14,1.04,zz),(xx+side*.092,1.21,zz),.055,satin)

def piston_openings(b, solid):
    # Cut the actual sealed base, floor and tray. The mating wells remain open through every LOD.
    for xx in (-.69,.24):
        cutter=b.cyl('Temporary_piston_bore',(xx,1.56,.59),.375,1.60,alloy,axis='y',n=lod_pick(b,64,40,32))
        modifier=solid.modifiers.new('Piston well','BOOLEAN')
        modifier.operation='DIFFERENCE'
        modifier.solver='EXACT'
        modifier.object=cutter
        bpy.context.view_layer.objects.active=solid
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        bpy.data.objects.remove(cutter,do_unlink=True)

def chamber(b):
    # The front has an actual opening. The gasket and pane sit in front of a furnished chamber.
    x=-.20
    for xx in (-2.30,1.90):
        for zz in (-2.05,.98):
            cyl(b,'Level_foot',(xx,.28,zz),.155,.12,mat=alloy)
            cyl(b,'Levelling_screw',(xx,.39,zz),.072,.13,mat=machined)
    piston_openings(b,panel(b,'Hero_Sealed_base',(x,.89,-.49),(4.60,.94,3.40),alloy,.08))
    piston_openings(b,panel(b,'Hero_Chamber_floor',(x,1.46,-.49),(4.60,.23,3.40),satin))
    panel(b,'Hero_Chamber_roof',(x,3.68,-.49),(4.60,.34,3.40),satin,.065)
    panel(b,'Back_liner',(x,2.55,-2.13),(4.54,2.05,.11),brown)
    for xx in (-2.44,2.04):
        panel(b,'Hero_Side_shell',(xx,2.52,-.49),(.112,2.05,3.38),satin)
        for k in range(3):
            zz=-1.62+k*1.11
            panel(b,'Side_panel_seam',(xx+(-.058 if xx<0 else .058),2.46,zz),(.018,1.78,1.074),alloy)
            outside=xx+(-.075 if xx<0 else .075)
            panel(b,'Removable_side_panel',(outside,2.46,zz),(.033,1.74,1.037),satin)
            for yy in (1.68,3.23):
                for dz in (-.42,.42):
                    cyl(b,'Side_fastener',(outside+(-.023 if xx<0 else .023),yy,zz+dz),.023,.022,'x',machined,6)
    for xx,w in [(-2.032,.935),(1.605,.985)]:
        panel(b,'Front_service_pillar',(xx,2.52,1.16),(w,1.99,.12),satin)
        access_panel(b,'Instrument_service',xx,2.55,1.237,w-.095,1.80)
    panel(b,'Door_lintel',(-.23,3.466,1.17),(2.73,.20,.14),satin)
    panel(b,'Door_sill',(-.23,1.655,1.17),(2.73,.20,.14),satin)
    door_frame(b,'Chamber_pressure_door',-.23,2.55,1.265,2.85,1.96,.20,.155,machined)
    door_frame(b,'Viewport_gasket',-.23,2.55,1.36,2.52,1.63,.090,.079,alloy)
    panel(b,'Amber_viewport',(-.23,2.55,1.365),(2.372,1.477,.029),pane,.045)
    for yy in (1.99,3.11):
        cyl(b,'Pressure_door_hinge',(-1.69,yy,1.34),.076,.31,mat=alloy)
        cyl(b,'Hinge_pin',(-1.69,yy,1.34),.032,.348,mat=machined)
    pipe(b,'Bayonet_handle',[(1.154,2.25,1.335),(1.154,2.25,1.51),(1.154,2.83,1.51),(1.154,2.83,1.335)],.034,machined,bend=.085)
    # A dark liner and warm internal finish make the moving mechanisms readable through the pane.
    panel(b,'Internal_chamber_back',(-.23,2.55,-.02),(2.89,1.89,.11),alloy)
    piston_openings(b,panel(b,'Powder_bed_tray',(-.23,1.82,.58),(2.68,.15,1.19),alloy))
    piston_openings(b,panel(b,'Spread_powder',(-.23,1.91,.58),(2.55,.044,1.10),brown))
    panel(b,'Carriage_axis_backplate',(-.23,2.72,.15),(2.50,.35,.12),brown)
    for xx in (-.69,.24):
        annulus(b,'Powder_well_liner',(xx,1.40,.59),'y',.336,.371,1.05,satin,n=lod_pick(b,64,40,32))
        annulus(b,'Powder_well_lip',(xx,1.918,.59),'y',.336,.39,.026,machined,n=lod_pick(b,64,40,32))
    shaft(b,'Traverse_screw',(-1.45,2.68,.34),(.98,2.68,.34),.030,machined)
    for xx in (-1.36,.89):
        panel(b,'Linear_end_stop',(xx,2.68,.291),(.082,.20,.19),copper)
    for zz in (.15,1.00):
        shaft(b,'Recoater_guide',(-1.45,2.27,zz),(.98,2.27,zz),.045,machined)
        for xx in (-1.41,.94):
            panel(b,'Guide_end_mount',(xx,2.27,zz),(.085,.16,.15),alloy)
    for yy in (1.67,3.40):
        panel(b,'Inspection_light',(-.22,yy,1.065),(2.1,.030,.044),beacon_amber)
    for xx in (-1.81,1.44):
        access_panel(b,'Lower_service',xx,.979,1.231,1.17,.81)
    door_frame(b,'Transfer_lock',-.22,.985,1.261,1.81,.92,.13,.14,satin)
    panel(b,'Transfer_shutter',(-.22,.985,1.27),(1.57,.65,.043),alloy)
    for j in range(6):
        panel(b,'Shutter_slat',(-.22,.73+j*.10,1.30),(1.49,.073,.022),iron,.002)
    for xx in (-1.15,.73):
        panel(b,'Transfer_interlock',(xx,1.11,1.34),(.072,.24,.05),beacon_amber)
    # Roof-mounted optics cover with sloping flanks, hinges and separate removable covers.
    outline=[(-1.91,3.84),(1.44,3.84),(1.44,4.09),(1.22,4.49),(-1.62,4.49),(-1.91,4.04)]
    n=len(outline)
    verts=[(xx,yy,zz) for zz in (-1.67,.72) for xx,yy in outline]
    surface(b,'Hero_Optics_cover',verts,[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],blue,False)
    for i in range(3):
        xx=-1.10+i*.91
        panel(b,'Optics_lid',(xx,4.50,-.47),(.87,.042,2.25),blue)
        if b.lod!='far':
            for zz in (-1.47,.54):
                for dx in (-.35,.35):cyl(b,'Optics_lid_stud',(xx+dx,4.533,zz),.021,.018,mat=machined,n=6)
        panel(b,'Optics_draw_latch',(xx,4.01,.744),(.10,.16,.057),alloy)
    for i in range(11):
        panel(b,'Optics_louvre',(-1.535+i*.09,4.22,.729),(.054,.165,.022),alloy,.004)
    # Rear panel line and paint on the upper belt give the enclosure a distinct strategy silhouette.
    for zz in (-2.18,1.18):
        panel(b,'Hero_Shoulder_band',(-.20,3.65,zz),(4.49,.34,.095),blue)
    for xx in (-2.43,2.03):
        panel(b,'Hero_Shoulder_return',(xx,3.65,-.49),(.14,.34,3.28),blue)
    for j in range(3):
        xx=-1.67+j*1.46
        panel(b,'Rear_access_seal',(xx,1.94,-2.218),(1.36,2.21,.059),alloy)
        panel(b,'Rear_access',(xx,1.94,-2.256),(1.31,2.155,.049),satin)
        panel(b,'Rear_latch',(xx+.46,2.42,-2.293),(.070,.19,.039),alloy)
        studs(b,'Rear_screw',xx,1.94,-2.289,1.15,1.98)
    panel(b,'Accent_Pane_screen', (1.61,2.72,1.335),(.69,.51,.10),alloy)
    panel(b,'HMI_LCD',(1.61,2.74,1.399),(.51,.322,.030),dark)
    for i,h in enumerate((.075,.112,.083,.174,.127,.198)):
        panel(b,'HMI_trace',(1.43+i*.047,2.635+h/2,1.42),(.021,h,.008),led_teal,0)
    for xx,mat in ((1.39,machined),(1.55,machined),(1.76,signal_red)):
        cyl(b,'Panel_selector',(xx,2.39,1.343),.046,.087,'z',mat)
    panel(b,'Accent_Pane_plinth_light',(-.2,.43,1.22),(2.82,.032,.054),led_teal)
    stack_light(b,'Accent_Status_beacon',(1.82,3.84,-1.78),('amber','green','red'),.24)

def recoater(b):
    x=-1.13
    for z in (.15,1.00):
        annulus(b,'Recoater_bushing',(x,2.27,z),'x',.054,.099,.20,machined,n=lod_pick(b,48,32,24))
        panel(b,'Bushing_saddle',(x,2.365,z),(.18,.046,.118),alloy)
    annulus(b,'Traverse_nut',(x,2.68,.34),'x',.037,.080,.21,copper,n=lod_pick(b,48,32,24))
    panel(b,'Recoater_head',(x,2.551,.445),(.26,.34,.085),satin,.020)
    panel(b,'Recoater_drive_cover',(x,2.562,.503),(.204,.19,.043),copper)
    panel(b,'Recoater_bridge',(x,2.404,.575),(.18,.108,.93),satin)
    panel(b,'Recoater_blade',(x,2.150,.575),(.045,.428,.728),copper)

def piston(b,x,part):
    y=1.955 if part else 1.885
    cyl(b,'Piston_crown',(x,y,.59),.31,.08,mat=machined)
    cyl(b,'Piston_stem',(x,y-.26,.59),.085,.45,mat=alloy)
    if part:
        for i,r in enumerate((.279,.272,.268,.233,.211,.195,.171)):
            annulus(b,'Stepped_fused_blank',(x,2.010+i*.060,.59),'y',.087,r,.060,satin)

def filter_skid(b):
    x,z=2.76,-2.56
    panel(b,'Gas_skid',(x,.33,z),(1.54,.20,1.69),alloy)
    for xx in (x-.56,x+.56):
        for zz in (z-.58,z+.58):
            panel(b,'Filter_stanchion',(xx,1.25,zz),(.089,1.8,.092),satin)
        b.beam('Filter_X_brace',(xx,.45,z-.58),(xx,1.99,z+.58),.072,satin)
        b.beam('Filter_X_brace',(xx,.45,z+.58),(xx,1.99,z-.58),.072,satin)
    vessel(b,'Argon_filter_shell',x,z,[(1.15,.23),(1.28,.42),(1.55,.53),(4.93,.53),(5.12,.48),(5.25,.30),(5.30,.19)],satin)
    for y in (1.61,2.21,3.88,4.99):
        cyl(b,'Filter_lock_ring',(x,y,z),.555,.091,mat=machined)
    flange(b,'Filter_head_flange',(x,5.03,z),'y',.565,.072,12,alloy)
    vessel(b,'Vented_stack',x,z,[(5.25,.23),(5.46,.25),(5.55,.172),(7.05,.172),(7.09,.215),(7.16,.215)],machined)
    for y in (5.48,6.02,6.70,7.04):
        cyl(b,'Vent_union',(x,y,z),.201,.046,mat=satin)
    for dx in (-.10,.10):
        panel(b,'Cowl_stay',(x+dx,7.21,z),(.025,.18,.045),alloy)
    vessel(b,'Weather_cowl',x,z,[(7.27,.305),(7.30,.305),(7.395,.032)],satin)
    panel(b,'Filter_controller',(x+.46,3.36,z+.33),(.46,.72,.29),cabinet_grey,.036)
    for i in range(3):
        dx=.34+i*.085
        dy=2.91-i*.132
        face_z=math.sqrt(.53**2-dx**2)
        pipe(b,'Instrument_capillary',[(x+dx,3.004,z+.45),(x+dx,dy,z+.45),(x+dx,dy,z+face_z+.051)],.014,alloy,bend=.035)
        cyl(b,'Sensor_union',(x+dx,dy,z+face_z+.021),.034,.108,'z',machined,8)
    flange(b,'Return_intake',(x-.51,4.44,z),'x',.235,.078,8,machined)
    # Parallel lines meet normal to both the optics roof and the two separate filter nozzles.
    for xx,zz,yhigh,yy in [(-.86,-1.12,5.24,4.44),(.45,-.15,4.98,4.25)]:
        if xx<0:
            route=[(xx,4.50,zz),(xx,yhigh,zz),(1.58,yhigh,zz),(1.58,yhigh,z),(1.58,yy,z),(x-.50,yy,z)]
        else:
            route=[(xx,4.50,zz),(xx,yhigh,zz),(x,yhigh,zz),(x,yy,zz),(x,yy,z+.50)]
            flange(b,'Secondary_filter_inlet',(x,yy,z+.52),'z',.223,.072,8,machined)
        flange(b,'Optics_roof_collar',(xx,4.54,zz),'y',.246,.076,8,alloy)
        duct(b,'Accent_Optics_recirculation',route,.139 if xx<0 else .119)
    for xx,zz,yhigh,r in ((1.58,-1.63,5.24,.139),(1.78,-.15,4.98,.119)):
        panel(b,'Pipe_bridge_foot',(xx,3.89,zz),(.26,.08,.23),alloy)
        underside=yhigh-r
        panel(b,'Pipe_bridge_stay',(xx,(underside-.050+3.93)/2,zz),(.068,underside-.050-3.93,.075),satin)
        panel(b,'Pipe_saddle',(xx,underside-.025,zz),(.20,.06,.19),alloy)
    # The front-facing drum withdraws between the stanchions.
    cyl(b,'Safe_change_drum',(x,1.09,z+.53),.308,.82,'z',alloy)
    flange(b,'Safe_change_cover',(x,1.09,z+.955),'z',.326,.051,10,machined)
    blower_x=x-.85
    blower_z=z-.55
    annulus(b,'Blower_volute',(blower_x,.94,blower_z),'z',.262,.343,.37,alloy,n=lod_pick(b,48,32,24))
    annulus(b,'Blower_back_cover',(blower_x,.94,blower_z-.195),'z',.065,.34,.046,satin,n=lod_pick(b,48,32,24))
    annulus(b,'Blower_drive_bearing',(blower_x,.94,blower_z-.24),'z',.054,.118,.088,machined,n=lod_pick(b,48,32,24))
    annulus(b,'Blower_motor_case',(blower_x,.94,blower_z-.44),'z',.077,.18,.32,alloy,n=lod_pick(b,48,32,24))
    cyl(b,'Blower_motor_end',(blower_x,.94,blower_z-.605),.177,.032,'z',satin)
    panel(b,'Blower_motor_feet',(blower_x,.61,blower_z-.46),(.23,.36,.19),alloy)
    annulus(b,'Blower_intake',(blower_x,.94,blower_z+.21),'z',.245,.31,.071,satin,n=lod_pick(b,48,32,24))
    for dx in (-.20,.20):
        panel(b,'Blower_pedestal',(blower_x+dx,.524,blower_z),(.106,.49,.30),alloy)
    duct(b,'Blower_outlet',[(blower_x,1.253,blower_z),(blower_x,1.80,blower_z),(blower_x,1.80,z),(x-.485,1.80,z)],.095)
    for p in SPEC['ports']:
        if p['transport_class']!='gas': continue
        xx,yy,zz=port_back(p)
        face_z=-4.035
        duct(b,'Gas_feed_'+p['id'],[(xx,yy,zz),(xx,yy,-4.60),(xx,.535,-4.60),(xx,.535,face_z),(xx,1.43,face_z)],.039)
        cyl(b,'Meter_body',(xx,1.53,face_z),.105,.18,'z',machined)
        gauge(b,'Gas_regulator',(xx,1.75,face_z+.098),'z',.092,m=alloy,face=cabinet_grey)
        if p['id'].endswith('__shield_argon'):
            discharge=[(xx-.096,1.53,face_z),(xx-.22,1.53,face_z),(xx-.22,2.30,face_z),(xx-.22,2.30,-3.62),(x,2.30,-3.62),(x,2.30,z-.575)]
            cyl(b,'Argon_inlet_boss',(x,2.30,z-.54),.077,.119,'z',machined,8)
        else:
            discharge=[(xx+.096,1.53,face_z),(xx+.21,1.53,face_z),(xx+.21,1.75,face_z),(xx+.21,1.75,-3.40),(-1.17,1.75,-3.40),(-1.17,1.75,-2.342)]
            cyl(b,'Purge_inlet_boss',(-1.17,1.75,-2.302),.077,.135,'z',machined,8)
        pipe(b,'Regulated_gas',discharge,.032,satin,bend=.069)
    panel(b,'Regulator_board',(-.30,1.50,-4.25),(1.36,.94,.09),brown)
    for xx in (-.86,.26):
        panel(b,'Gas_board_post',(xx,.80,-4.25),(.089,1.13,.093),alloy)

def gas_blower(b):
    x,y,z=1.91,.94,-3.055
    cyl(b,'Impeller_shaft',(x,y,z-.229),.041,.449,'z',machined)
    cyl(b,'Impeller_eye',(x,y,z),.081,.09,'z',machined)
    for i in range(9):
        a=i*math.tau/9
        b.beam('Impeller_vane',(x+.078*math.cos(a),y+.078*math.sin(a),z),(x+.21*math.cos(a+.32),y+.21*math.sin(a+.32),z),.039,satin)

def cabinet(b,name,x,z,w,d,h):
    panel(b,name+'_feet',(x,.304,z),(w+.09,.16,d+.09),alloy)
    panel(b,name+'_case',(x,.40+h/2,z),(w,h,d),cabinet_grey,.039)
    face=z+d/2+.014
    panel(b,name+'_grille_recess',(x,.41+h*.49,face),(w*.85,h*.79,.052),alloy)
    count=lod_pick(b,18,11,7)
    for i in range(count):
        panel(b,name+'_louvre',(x,.41+h*.14+i*h*.70/(count-1),face+.044),(w*.80,.042,.078),satin,.007)
    cyl(b,name+'_fan_recess',(x,h+.413,z),min(w,d)*.35,.037,mat=alloy)
    for j in range(-3,4):
        rr=min(w,d)*.32; off=j*rr*.24
        panel(b,name+'_fan_guard',(x,h+.442,z+off),(2*math.sqrt(rr**2-off**2),.011,.015),machined,0)
    for side in (-1,1):
        for yy in (.51,h+.28):
            cyl(b,'Chiller_screw',(x+side*w*.44,yy,face+.035),.025,.03,'z',machined,6)

def utilities(b):
    # The powder receiver and sieve share the operator side with the inlet conveyor.
    x,z=-3.48,1.33
    panel(b,'Powder_receiver_base',(x,.32,z),(1.22,.19,1.26),alloy)
    for dx in (-.42,.42):
        for dz in (-.37,.37):
            panel(b,'Vessel_leg',(x+dx,.62,z+dz),(.081,.56,.084),satin)
    vessel(b,'Powder_receiver',x,z,[(.65,.27),(.79,.45),(.93,.52),(2.30,.52),(2.43,.46),(2.52,.28),(2.54,.15)],satin)
    flange(b,'Receiver_lid',(x,2.33,z),'y',.55,.063,10,machined)
    panel(b,'Level_indicator',(x,1.65,z+.505),(.12,.83,.052),alloy)
    panel(b,'Level_sightglass',(x,1.67,z+.54),(.038,.69,.023),glass)
    duct(b,'Sealed_tote_dock',[(-3.24,.96,.12),(-3.24,1.13,.12),(-3.48,1.13,.37),(-3.48,1.13,.88)],.14)
    cyl(b,'Tote_docking_socket',(-3.24,.94,.12),.201,.095,mat=machined)
    duct(b,'Powder_transfer',[(x,2.50,z),(x,2.91,z),(-2.92,2.91,z),(-2.92,2.91,.33),(-2.565,2.91,.33)],.075)
    cyl(b,'Powder_transfer_union',(-2.525,2.91,.33),.122,.140,'x',machined,8)
    cabinet(b,'Laser_chiller',-2.35,2.94,1.06,1.19,1.79)
    for j in range(2):
        xx=-2.62+.27*j
        yy=1.77+.21*j
        dock_z=.90-.29*j
        duct(b,'Accent_Utility_chiller_line',[(xx,yy,2.333),(xx,yy,2.06-j*.19),(-2.76-.09*j,yy,2.06-j*.19),(-2.76-.09*j,yy,dock_z),(-2.550,yy,dock_z)],.036,satin)
        cyl(b,'Chiller_outlet',(xx,yy,2.34),.063,.070,'z',machined,8)
        cyl(b,'Chamber_coolant_union',(-2.517,yy,dock_z),.066,.101,'x',machined,8)
    for j in range(2):
        zz=-2.46-j*1.36
        cabinet(b,'Fibre_source',-3.28,zz,1.18,1.12,1.73)
        cyl(b,'Cable_gland',(-3.70,2.15,zz+.36),.082,.095,mat=alloy,n=8)
        riser_x=-3.14+.27*j
        dock_z=-.76-j*.64
        yy=4.025+j*.11
        pipe(b,'Armoured_fibre_conduit',[(-3.70,2.171,zz+.36),(-3.70,2.55+j*.19,zz+.36),(riser_x,2.55+j*.19,zz+.36),(riser_x,yy,zz+.36),(riser_x,yy,dock_z),(-2.0,yy,dock_z)],.049,cable_black,bend=.18)
        # Secure the vertical conduit to the source skid and the final horizontal run to the chamber roof.
        clamp_y=3.40
        panel(b,'Riser_post_base',(riser_x+.155,2.151,zz+.36),(.17,.044,.17),alloy)
        panel(b,'Riser_clip_post',(riser_x+.155,(2.17+clamp_y)/2,zz+.36),(.043,clamp_y-2.17,.045),satin)
        shaft(b,'Riser_clip_stud',(riser_x+.063,clamp_y,zz+.36),(riser_x+.155,clamp_y,zz+.36),.015,machined)
        annulus(b,'Riser_clip',(riser_x,clamp_y,zz+.36),'y',.055,.073,.048,machined)
        annulus(b,'Roof_conduit_clip',(-2.30,yy,dock_z),'x',.055,.073,.048,machined)
        panel(b,'Roof_clip_standoff',(-2.30,(3.849+yy-.068)/2,dock_z),(.047,yy-.068-3.849,.048),satin)
        panel(b,'Roof_clip_sole',(-2.30,3.859,dock_z),(.12,.026,.14),alloy)
        box_x=-1.908 if j==0 else -1.856
        cyl(b,'Fibre_bulkhead',((box_x-2.04)/2,yy,dock_z),.083,box_x+2.04+.09,'x',alloy,8)
        panel(b,'Fibre_socket_pad',(box_x+.037,yy,dock_z),(.16,.21,.24),satin)
        panel(b,'Accent_Utility_status',(-3.27,.39,zz+.572),(.80,.029,.042),led_teal)
    # A sealed rear unpacking station opens onto the east transfer table.
    x,z=3.63,-1.39
    panel(b,'Unpacking_foot',(x,.31,z),(1.35,.19,1.24),alloy)
    panel(b,'Unpacking_cabinet',(x,1.32,z),(1.27,1.85,1.13),satin,.044)
    panel(b,'Glovebox_window_frame',(x,1.95,z+.575),(1.05,.41,.076),alloy)
    panel(b,'Glovebox_window',(x,1.96,z+.622),(.92,.29,.030),pane)
    for dx in (-.28,.28):
        cyl(b,'Gauntlet_recess',(x+dx,1.52,z+.60),.128,.095,'z',alloy)
        annulus(b,'Gauntlet_ring',(x+dx,1.52,z+.67),'z',.094,.143,.055,machined)
        pipe(b,'Gauntlet_cuff',[(x+dx,1.52,z+.64),(x+dx,1.51,z+.73),(x+dx,1.44,z+.77)],.077,dark,bend=.060)

def sieve(b):
    x,z=-3.56,2.68
    vessel(b,'Sieve_cassette',x,z,[(1.01,.21),(1.17,.37),(1.33,.43),(1.58,.43),(1.67,.34),(1.73,.10)],satin)
    cyl(b,'Sieve_mount_flange',(x,1.132,z),.427,.045,mat=satin)
    cyl(b,'Sieve_flex_spigot',(x-.19,1.686,z-.27),.056,.113,mat=machined)
    for yy in (1.22,1.51):cyl(b,'Sieve_clamps',(x,yy,z),.453,.057,mat=machined)
    pipe(b,'Lid_handle',[(x-.15,1.69,z),(x-.15,1.79,z),(x+.15,1.79,z),(x+.15,1.69,z)],.023,alloy,bend=.038)

def sieve_support(b):
    x,z=-3.56,2.68
    panel(b,'Reclaim_stand',(x,.63,z),(.83,.65,.81),brown)
    for dx in (-.28,.28):
        for dz in (-.26,.26):
            cyl(b,'Sieve_elastomer',(x+dx,1.035,z+dz),.056,.166,mat=alloy)
    for j in range(6):
        annulus(b,'Sieve_flex_cuff',(x-.19,1.756+j*.024,z-.27),'y',.046,.063+(j%2)*.008,.030,alloy)
    duct(b,'Powder_recovery',[(x-.19,1.865,z-.27),(x-.19,1.99,z-.27),(x-.19,1.99,1.83)],.046)
    cyl(b,'Reclaim_return_boss',(x-.19,1.99,1.79),.077,.14,'z',machined,8)
    for zz in (1.75,3.35):
        cyl(b,'Accent_Powder_bollard',(3.45,.63,zz),.089,.78,mat=safety_yellow)
        cyl(b,'Bollard_foot',(3.45,.26,zz),.17,.075,mat=alloy)

def operator_access(b):
    # Two deck wings flank the trolley opening. The west wing has an unobstructed frontal stair.
    for x0,x1 in ((-1.78,-1.04),(.60,2.22)):
        platform(b,'Operator_deck',x0,x1,1.30,2.71,.92,alloy,.105)
        for xx in (x0+.10,x1-.10):
            for zz in (1.42,2.58):
                panel(b,'Deck_leg',(xx,.556,zz),(.078,.64,.081),satin)
                panel(b,'Deck_foot',(xx,.248,zz),(.18,.057,.18),alloy)
        if b.lod=='near':
            for j in range(16):
                zz=1.37+j*.085
                panel(b,'Anti_slip',( (x0+x1)/2,.927,zz),(x1-x0-.065,.009,.017),satin,0)
    handrail(b,'Access_guard',[(-1.77,1.39),(-1.77,2.68)],.92,.85,safety_yellow)
    handrail(b,'Console_guard',[(2.20,1.38),(2.20,2.68),(1.58,2.68)],.92,.85,safety_yellow)
    # The same number of risers on the console wing provides direct access to the HMI.
    for xx in (-1.41,1.14):
        for j in range(4):
            yy=.335+j*.15; zz=3.61-j*.255
            panel(b,'Stair_tread',(xx,yy-.045,zz),(.715,.09,.284),alloy)
            panel(b,'Stair_nosing',(xx,yy,zz+.127),(.715,.017,.037),machined)
        for side in (-1,1):
            dx=xx+side*.335
            b.beam('Stair_stringer',(dx,.248,3.71),(dx,.823,2.68),.075,satin)
        dx=xx+(-.342 if xx<0 else .342)
        for zz,yy in ((3.69,.34),(2.68,.92)):
            shaft(b,'Stair_newel',(dx,yy,zz),(dx,yy+.85,zz),.027,safety_yellow)
        shaft(b,'Stair_handrail',(dx,1.19,3.69),(dx,1.77,2.68),.030,safety_yellow)
    x,z=-.22,2.87
    for zz in (z-.57,z+.57):
        for dx in (-.42,.42):
            cyl(b,'Trolley_castor',(x+dx,.338,zz),.121,.08,'x',alloy)
            panel(b,'Castor_yoke',(x+dx,.44,zz),(.11,.17,.085),satin)
    panel(b,'Trolley_chassis',(x,.564,z),(1.12,.145,1.42),alloy)
    panel(b,'Removable_build_bin',(x,.914,z),(1.03,.56,1.28),satin,.044)
    for yy in (.71,1.19):
        panel(b,'Bin_lock_band',(x,yy,z),(1.09,.058,1.33),machined)
    for dx in (-.36,.36):
        panel(b,'Toggle_clamp',(x+dx,1.03,z+.664),(.066,.141,.041),alloy)
    pipe(b,'Trolley_pushbar',[(x-.45,.58,z+.62),(x-.45,1.37,z+.77),(x+.45,1.37,z+.77),(x+.45,.58,z+.62)],.032,machined,bend=.070)

def build(b):
    floor(b)
    chamber(b)
    moving(b,'Recoater',(-1.13,2.27,.58),lambda:recoater(b))
    moving(b,'BuildPiston',(.24,1.91,.59),lambda:piston(b,.24,True))
    moving(b,'DispenserPiston',(-.69,1.91,.59),lambda:piston(b,-.69,False))
    filter_skid(b)
    moving(b,'GasBlower',(1.91,.94,-3.055),lambda:gas_blower(b))
    utilities(b)
    sieve_support(b)
    moving(b,'SieveDeck',(-3.56,1.16,2.68),lambda:sieve(b))
    operator_access(b)

export_candidate(build,port_markers())
