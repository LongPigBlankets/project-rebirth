"""Filtered room on the 12 m square plot. Positions are east, up, south in metres."""
from pathlib import Path
import sys
import math

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes
PIVOTS.clear()
enamel = paint('CleanroomEnamel')
membrane = paint('CleanroomMembrane')
graphite = paint('CleanroomGraphite')
industrial_finishes.bind(stainless, project, 'SatinSteel')
industrial_finishes.bind(iron, project, 'WorkingSteel')
industrial_finishes.bind(concrete, project, 'FineConcrete')
west, east, north, south = -5.4,1.8,-4.2,3.0

def box(b,name,at,size,material,edge=0):
    return b.box(name,at,size,material,bevel=edge if b.lod=='near' else 0)

def drum(b,name,at,r,length,axis,material,n=24):
    return b.cyl(name,at,r,length,material,axis=axis,n=lod_pick(b,n,max(10,n//2),max(6,n//4)))

def plate(b,name,axis,wall,u,y,width,height,thick,material,edge=0):
    pos=(wall,y,u) if axis=='x' else (u,y,wall)
    dims=(thick,height,width) if axis=='x' else (width,height,thick)
    return box(b,name,pos,dims,material,edge)

def frame(b,name,axis,wall,u,y,w,h,bar,depth,material):
    for f in (-1,1):
        plate(b,name+'_jamb',axis,wall,u+f*(w-bar)/2,y,bar,h,depth,material)
        plate(b,name+'_lintel',axis,wall,u,y+f*(h-bar)/2,w-2*bar,bar,depth,material)

def bolt(b,name,axis,wall,u,y):
    if b.lod!='near':return
    drum(b,name,(wall,y,u) if axis=='x' else (u,y,wall),.032,.024,axis,graphite,6)

def dial_marks(b,x,y,z,r):
    if b.lod!='near':return
    for j in range(11):
        angle=math.radians(-125+25*j)
        ux,uy=math.sin(angle),math.cos(angle)
        start=r*(.52 if j%5==0 else .61)
        b.beam('Dial_graduation',(x+start*ux,y+start*uy,z),(x+r*.74*ux,y+r*.74*uy,z),.007,graphite)
    drum(b,'Dial_pivot',(x,y,z+.003),.013,.01,'z',graphite,10)

def foundation(b):
    box(b,'Raft',(0,.13,0),(11.6,.26,11.6),concrete,.045)
    for x in range(-5,6,2):
        for z in range(-5,6,2):
            x0,x1=max(-5.8,x-1),min(5.8,x+1)
            z0,z1=max(-5.8,z-1),min(5.8,z+1)
            box(b,'Concrete_pour',((x0+x1)/2,.27,(z0+z1)/2),(x1-x0-.012,.022,z1-z0-.012),concrete)
    for x,z in ((-5.65,4.72),(2.35,4.72),(5.32,-.03)):
        box(b,'Drain_seat',(x,.286,z),(.22,.012,.62),iron)
        for i in range(lod_pick(b,11,8,4)):
            box(b,'Drain_slot',(x,.294,z-.25+i*.5/(lod_pick(b,11,8,4)-1)),(.166,.006,.022),dark)

def elevation(b,axis,wall,u0,u1,sign,opening=None):
    """Make panels around each actual opening, retaining the panel seam and fasteners."""
    xs={u0+i*(u1-u0)/6 for i in range(7)}
    if opening:xs.update(opening[:2])
    cuts=sorted(xs)
    for lo,hi in zip(cuts,cuts[1:]):
        if hi-lo<.015:continue
        gap=opening and opening[0] <= (lo+hi)/2 <= opening[1]
        spans=[(.35,opening[2]),(opening[3],4.48)] if gap else [(.35,4.48)]
        for bottom,top in spans:
            if top-bottom <.02:continue
            plate(b,'Enamel_panel',axis,wall,(lo+hi)/2,(bottom+top)/2,hi-lo-.009,top-bottom,.078,enamel)
            if hi-lo>.25:
                for u in (lo+.057,hi-.057):
                    for y in (bottom+.09,top-.09):bolt(b,'Panel_fastener',axis,wall+sign*.047,u,y)
        plate(b,'Folded_panel_joint',axis,wall+sign*.043,lo,4.00,.022,.83,.012,stainless)
    # The high eave and lower kickplate carry the warm manufacturing colour.
    plate(b,'Eave_fascia',axis,wall+sign*.055,(u0+u1)/2,4.38,u1-u0,.25,.055,blue)
    for lo,hi in zip(cuts,cuts[1:]):
        if opening and opening[2]<.51 and opening[0]<=(hi+lo)/2<=opening[1]:continue
        plate(b,'Painted_kickplate',axis,wall+sign*.048,(lo+hi)/2,.43,hi-lo,.145,.033,blue)

def room(b):
    box(b,'Sealed_floor',(-1.8,.317,-.6),(7.28,.072,7.28),cabinet_grey)
    elevation(b,'x',east,north,south,1,(.53,1.47,.78,1.61))
    elevation(b,'x',west,north,south,-1,(-1.47,-.53,.78,1.61))
    elevation(b,'z',south,west,east,1,(-.92,.12,.35,2.53))
    elevation(b,'z',north,west,east,-1)
    for x in (west,east):
        for z in (north,south):
            box(b,'Corner_flashing',(x,2.43,z),(.135,4.18,.135),stainless)
    for axis,wall,u,sign in [('z',north,-3.65,-1),('z',north,-.25,-1),('z',south,-3.7,1),('x',west,1.30,-1)]:
        frame(b,'Bolted_blank_bay',axis,wall+sign*.052,u,2.28,2.90,3.47,.038,.034,stainless)
        for du in (-1.41,1.41):
            for y in (.70,1.74,2.84,3.86):bolt(b,'Bay_frame_bolt',axis,wall+sign*.081,u+du,y)
        pos=(wall+sign*.072,.96,u+1.05) if axis=='x' else (u+1.05,.96,wall+sign*.072)
        drum(b,'Capped_bay_service',pos,.095,.09,axis,iron)
    for x in (-4.4,-2.8,-1.2,.4):
        for z in (-3.,1.7):
            box(b,'Ceiling_tie',(x,4.17,z),(.076,.09,1.75),stainless)
    for xx in (west,east):
        for zz in (north,south):box(b,'Parapet_corner_cap',(xx,4.71,zz),(.15,.027,.15),stainless)
    # Roof strips end at real kerbs; the sealed skylights span openings in the membrane.
    bands=[-3.,-1.4,.2,1.8]
    bounds=[north-.035]+[edge for z in bands for edge in (z-.39,z+.39)]+[south+.035]
    for lo,hi in zip(bounds[::2],bounds[1::2]):
        box(b,'Roof_membrane',(-1.8,4.49,(lo+hi)/2),(7.26,.12,hi-lo),membrane)
    for z in bands:
        for x in (-5.2,1.6):
            box(b,'Roof_end_strip',(x,4.49,z),(.4,.12,.78),membrane)
        for x in (-5.06,1.46):
            box(b,'Skylight_seal',(x,4.645,z),(.036,.06,.83),graphite)
        for dz in (-.415,.415):
            box(b,'Skylight_kerb',(-1.8,4.57,z+dz),(6.46,.19,.071),blue)
            box(b,'Kerb_cap',(-1.8,4.676,z+dz),(6.49,.026,.091),stainless)
        for x in (-5.01,1.41):box(b,'Skylight_end',(x,4.59,z),(.069,.19,.87),stainless)
        for k in range(5):
            x=-5.+(k+.5)*1.28
            box(b,'Wired_skylight',(x,4.644,z),(1.267,.018,.767),glass)
            box(b,'Cell_diffuser',(x,4.44,z),(1.25,.013,.755),graphite)
            box(b,'Glazing_bar',(x-.64,4.66,z),(.039,.045,.82),stainless)
            if b.lod=='near':
                for dx in (-.31,0,.31):box(b,'Glazing_wire',(x+dx,4.64,z),(.007,.009,.74),iron)
                for dz in (-.20,0,.20):box(b,'Cross_wire',(x,4.64,z+dz),(1.24,.009,.007),iron)
    for z in (north,south):box(b,'Folded_coping',(-1.8,4.62,z),(7.37,.17,.12),stainless)
    for x in (west,east):box(b,'Folded_coping',(x,4.62,-.6),(.12,.17,7.37),stainless)

def entry(b):
    x=-.4;front=4.57
    frame(b,'Interior_door_frame','z',south+.014,x,1.43,1.06,2.18,.055,.07,stainless)
    plate(b,'Inner_door','z',south+.019,x,1.43,.95,2.04,.037,enamel)
    plate(b,'Inner_vision','z',south+.044,x,1.76,.40,.58,.014,glass)
    box(b,'Changing_bench',(x-.73,.92,3.75),(.34,.066,.91),stainless)
    for zz in (3.41,4.09):
        box(b,'Bench_leg',(x-.73,.75,zz),(.06,.31,.055),iron)
    for zz in (3.30,3.60,3.90):
        box(b,'Garment_hook',(x+.90,2.07,zz),(.11,.031,.023),stainless)
    box(b,'Lobby_floor',(x,.44,3.79),(2.01,.32,1.58),concrete)
    for side in (-1,1):
        xx=x+side*.985
        for z in (3.13,4.44):box(b,'Vestibule_post',(xx,1.72,z),(.069,2.30,.088),stainless)
        box(b,'Glazed_lobby_side',(xx,1.89,3.79),(.048,1.19,1.50),glass)
        for y,h in ((.94,.69),(2.66,.32)):box(b,'Lobby_side_panel',(xx,y,3.79),(.075,h,1.51),enamel)
        for y in (1.28,2.49):box(b,'Side_window_rebate',(xx,y,3.79),(.09,.045,1.53),stainless)
        s=x+side*.775
        frame(b,'Sidelight','z',front,s,1.88,.45,1.20,.040,.083,stainless)
        plate(b,'Sidelight_glass','z',front,s,1.88,.37,1.115,.028,glass)
        plate(b,'Sidelight_apron','z',front,s,.94,.47,.68,.082,enamel)
    plate(b,'Door_header','z',front,x,2.68,2.04,.33,.11,enamel)
    frame(b,'Entry_frame','z',front+.016,x,1.62,1.06,2.08,.066,.096,stainless)
    # Rails and stiles around a true opening reveal the vestibule behind the vision pane.
    for side in (-1,1):
        plate(b,'Door_stile','z',front+.026,x+side*.360,1.62,.195,1.95,.076,blue)
    plate(b,'Door_lower_panel','z',front+.026,x,1.08,.53,.87,.076,blue)
    plate(b,'Door_upper_panel','z',front+.026,x,2.45,.53,.29,.076,blue)
    frame(b,'Door_window_bead','z',front+.075,x,1.91,.56,.82,.032,.035,stainless)
    plate(b,'Door_vision','z',front+.084,x,1.91,.495,.75,.015,glass)
    plate(b,'Door_kick','z',front+.068,x,.78,.82,.27,.018,stainless)
    box(b,'Door_latch',(x+.33,1.51,front+.094),(.063,.23,.045),stainless)
    box(b,'Lever_handle',(x+.27,1.54,front+.137),(.145,.031,.051),iron)
    for y in (.80,1.65,2.46):drum(b,'Entry_hinge',(x-.459,y,front+.072),.022,.111,'y',iron,10)
    box(b,'Vestibule_roof',(x,2.90,3.81),(2.17,.14,1.68),stainless,.022)
    box(b,'Lobby_cap_sheet',(x,2.975,3.81),(2.10,.023,1.60),membrane)
    drum(b,'Door_lamp_base',(x,2.67,front+.072),.103,.062,'z',iron)
    drum(b,'Amber_lens',(x,2.67,front+.126),.067,.070,'z',beacon_amber)
    for dx in (-.073,.073):
        box(b,'Lamp_guard',(x+dx,2.67,front+.169),(.014,.169,.016),iron)
    # Threshold at 0.60 m meets the vestibule; toe at 0.29 m meets the slab.
    ramp=[(x+dx,y,z) for dx in (-.65,.65) for y,z in ((.282,4.61),(.605,4.61),(.289,5.75),(.282,5.75))]
    surface(b,'Entry_ramp',ramp,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],cabinet_grey,False)
    for side in (-1,1):
        xx=x+side*.61
        for z,h in ((4.67,.589),(5.63,.323)):
            shaft(b,'Ramp_post',(xx,h,z),(xx,h+.88,z),.027,safety_yellow)
        for h in (.46,.90):
            pipe(b,'Ramp_rail',[(xx,.60+h,4.63),(xx,.58+h,4.70),(xx,.32+h,5.64),(xx,.32+h,5.73)],.026,safety_yellow,bend=.044)
    for i in range(12):
        f=(i+.5)/12;z=4.65+1.05*f;y=.605-(z-4.61)*.316/1.14
        box(b,'Grip_strip',(x,y+.002,z),(1.10,.007,.016),iron)
    box(b,'Pressure_board',(-2.23,1.67,3.106),(1.16,.68,.13),cabinet_grey,.03)
    for i in range(3):
        xx=-2.61+i*.38
        gauge(b,'Differential_dial',(xx,1.72,3.21),'z',.157,stem=.075,m=iron,face=enamel)
        dial_marks(b,xx,1.72,3.253,.157)
        pipe(b,'Pressure_line',[(xx,1.56,3.185),(xx,1.25,3.185),(xx-.08,1.20,3.14),(xx-.08,1.20,3.035)],.015,copper,bend=.035)
    for x0 in (-4.85,-4.24):
        frame(b,'Return_grille','z',3.074,x0,.84,.46,.35,.03,.032,stainless)
        for j in range(5):box(b,'Return_slats',(x0,.72+j*.055,3.099),(.39,.031,.029),iron)

def roller_hatch(b,side):
    wall,z,direction,label=(east,1,1,'East') if side=='east' else (west,-1,-1,'West')
    nose=wall+direction*.17
    frame(b,label+'_hatch_body','x',wall,z,1.215,1.02,.91,.061,.35,stainless)
    # A second, closed leaf is visible behind the exterior one when the latter swings up.
    plate(b,label+'_inner_leaf','x',wall-direction*.17,z,1.22,.88,.79,.046,cabinet_grey)
    frame(b,label+'_hatch_flashing','x',nose,z,1.22,1.10,.97,.055,.056,blue)
    pin=(nose+direction*.040,1.666,z)
    if side=='east':
        drum(b,label+'_hinge_pin',pin,.026,1.04,'z',iron)
        for dz in (-.45,.45):
            drum(b,label+'_hinge_block',(pin[0],pin[1],z+dz),.046,.096,'z',stainless)
    else:
        for dz in (-.48,.48):
            plate(b,'Infeed_shutter_guide','x',pin[0],z+dz,1.70,.045,1.8,.10,stainless)
        plate(b,'Infeed_shutter_drive','x',pin[0],z,2.58,1.03,.13,.13,iron)
    def leaf():
        plate(b,label+'_outer_hatch','x',pin[0],z,1.233,.91,.811,.043,stainless)
        frame(b,label+'_hatch_rebate','x',pin[0]+direction*.029,z,1.32,.48,.23,.035,.033,iron)
        plate(b,label+'_hatch_lens','x',pin[0]+direction*.042,z,1.32,.41,.16,.021,glass)
        plate(b,label+'_hatch_grip','x',pin[0]+direction*.055,z,1.014,.31,.036,.054,iron)
    moving(b,label+'Hatch',pin,leaf)
    plate(b,label+'_interlock_plate','x',wall+direction*.092,z+.66,1.47,.14,.32,.09,iron)
    drum(b,'Accent_'+label+'_release',(wall+direction*.15,1.54,z+.66),.046,.035,'x',beacon_green)
    back=port_back('parts_out' if side=='east' else 'parts_in')[0]
    # West has a short throat under the leaf; the standard edge fitting supplies its rollers.
    if side=='west':return
    lo=nose+.08;hi=back
    for dz in (-.366,.366):
        box(b,'Transfer_channel',((lo+hi)/2,.713,z+dz),(hi-lo,.135,.062),stainless)
        box(b,'Channel_lip',((lo+hi)/2,.763,z+dz),(hi-lo,.029,.077),blue)
        for xx in (lo+.19,(lo+hi)/2,hi-.18):
            box(b,'Roller_leg',(xx,.50,z+dz),(.065,.44,.065),iron)
            box(b,'Roller_foot',(xx,.306,z+dz),(.15,.055,.15),stainless)
    count=round((hi-lo)/.14)
    for j in range(count):
        xx=lo+(j+.5)*(hi-lo)/count
        drum(b,'Transfer_roller',(xx,.757,z),.043,.665,'z',stainless)
        if b.lod=='near':drum(b,'Captive_axle',(xx,.756,z+.399),.022,.028,'z',iron,8)

def square_elbow(b):
    # True quarter-circle with rectangular sections tangent to a vertical plenum and horizontal wall sleeve.
    x0,y0,z=3.62,3.18,-1.68
    centres=[(x0,y0,0),(x0,3.49,0)]
    for j in range(1,lod_pick(b,13,8,5)+1):
        a=math.pi*.5*j/lod_pick(b,13,8,5)
        centres.append((x0-.76+.76*math.cos(a),3.49+.76*math.sin(a),a))
    centres.extend([(2.55,4.25,math.pi/2),(east+.04,4.25,math.pi/2)])
    pts=[]
    for x,y,a in centres:
        for q,t in ((-.30,-.35),(.30,-.35),(.30,.35),(-.30,.35)):
            pts.append((x+q*math.cos(a),y+q*math.sin(a),z+t))
    faces=[(j*4+i,j*4+(i+1)%4,(j+1)*4+(i+1)%4,(j+1)*4+i) for j in range(len(centres)-1) for i in range(4)]
    surface(b,'Supply_elbow',pts,faces,stainless,False)
    for dz in (-.36,.36):
        box(b,'AHU_duct_curb',(x0,3.207,z+dz),(.70,.051,.04),iron)
    for dx in (-.33,.33):
        box(b,'AHU_duct_curb',(x0+dx,3.207,z),(.04,.051,.72),iron)
    frame(b,'Wall_duct_flange','x',east+.071,z,4.25,.84,.71,.053,.07,iron)
    for index in (1,len(centres)//2,len(centres)-2):
        quad=pts[index*4:index*4+4]
        for j in range(4):b.beam('Duct_fold',quad[j],quad[(j+1)%4],.024,iron)
    for dz in (-.37,.37):
        for dy in (-.30,.30):bolt(b,'Sleeve_bolt','x',east+.118,z+dz,4.25+dy)

def stack(b):
    x,z=4.,-4.35
    for xx in (x-.37,x+.37):
        for zz in (z-.37,z+.37):
            box(b,'Stack_base',(xx,.316,zz),(.215,.07,.215),stainless)
            box(b,'Stack_frame',(xx,3.25,zz),(.065,5.86,.065),iron)
    box(b,'Relief_riser',(x,3.21,z),(.65,5.77,.65),stainless,.018)
    for y in (1.45,3.06,4.65):
        for f in (-1,1):
            b.beam('Stack_lattice',(x-.37,y,z+f*.389),(x+.37,y+1.36,z+f*.389),.041,iron)
            b.beam('Stack_lattice',(x+.37,y,z+f*.389),(x-.37,y+1.36,z+f*.389),.041,iron)
            b.beam('Stack_lattice',(x+f*.389,y,z-.37),(x+f*.389,y+1.36,z+.37),.041,iron)
        box(b,'Stack_band',(x,y,z),(.806,.057,.806),stainless)
    box(b,'Vent_base',(x,6.105,z),(.99,.093,.99),iron)
    for j in range(4):
        box(b,'Weather_louvre',(x,6.18+.084*j,z),(.94,.043,.94),stainless)
    for xx in (x-.40,x+.40):
        for zz in (z-.40,z+.40):box(b,'Vent_post',(xx,6.28,zz),(.037,.35,.037),iron)
    verts=[(x+dx,6.48,z+dz) for dx,dz in ((-.55,-.55),(.55,-.55),(.55,.55),(-.55,.55))]+[(x,6.60,z)]
    surface(b,'Weather_hood',verts,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],stainless,False)
    box(b,'Relief_branch',(x,2.60,-3.91),(.48,.50,.46),stainless)
    pin=(x+.42,5.20,z)
    drum(b,'Damper_bearing',pin,.076,.14,'x',iron)
    def flap():
        b.beam('Flap_lever',(x+.50,5.2,z),(x+.50,5.04,z+.23),.045,stainless)
        drum(b,'Flap_balance',(x+.50,5.04,z+.23),.080,.055,'x',iron)
        box(b,'Relief_blade',(x,5.20,z),(.54,.036,.51),iron)
    moving(b,'ReliefFlap',pin,flap)

def ahu(b):
    x,z=4.10,-2.00
    for xx in (3.31,4.89):
        for zz in (-3.69,-2.00,-.31):
            box(b,'Plinth_shoe',(xx,.327,zz),(.27,.09,.27),concrete)
            box(b,'Stand_foot',(xx,.393,zz),(.21,.045,.21),iron)
            box(b,'Stand_leg',(xx,.659,zz),(.092,.51,.092),iron)
        box(b,'Stand_runner',(xx,.938,z),(.12,.16,3.68),iron)
    for zz in (-3.69,-2.,-.31):
        box(b,'Stand_crossbar',(x,.90,zz),(1.72,.12,.09),stainless)
    box(b,'Hero_AHU_chassis',(x,2.07,z),(1.80,2.14,3.60),stainless,.035)
    box(b,'AHU_top',(x,3.163,z),(1.85,.067,3.66),blue,.019)
    for i in range(3):
        zz=-3.19+1.19*i
        plate(b,'Hero_AHU_door','x',5.024,zz,2.07,1.116,1.95,.056,stainless,.018)
        frame(b,'Filter_door_seam','x',5.058,zz,2.07,1.12,1.96,.018,.013,iron)
        for y in (1.36,2.74):
            box(b,'Door_latch',(5.079,y,zz+.43),(.047,.145,.044),iron)
            drum(b,'Service_hinge',(5.061,y,zz-.50),.029,.163,'y',iron,10)
        for du in (-.47,.47):
            for y in (1.19,2.95):bolt(b,'Door_screw','x',5.076,zz+du,y)
        box(b,'Service_label',(5.078,2.56,zz+.21),(.012,.074,.18),cabinet_grey)
    # An open guard protects the external drive; the shaft penetrates the cabinet through a bearing.
    fan=(4.28,1.72,-.11)
    drum(b,'Fan_bearing',(fan[0],fan[1],-.185),.115,.11,'z',iron)
    def rotor():
        drum(b,'Fan_hub',fan,.113,.09,'z',stainless)
        annulus(b,'Drive_pulley',fan,'z',.225,.265,.052,iron,n=lod_pick(b,36,20,12))
        for j in range(8):
            a=j*math.tau/8
            b.beam('Fan_spoke',fan,(fan[0]+.245*math.cos(a),fan[1]+.245*math.sin(a),fan[2]),.036,stainless)
    moving(b,'SupplyFan',fan,rotor)
    motor=(3.72,1.56,-.11)
    drum(b,'Drive_motor',motor,.122,.092,'z',iron)
    belt(b,'Fan_belt',fan,.266,motor,.127,'z',.034,.018,m=cable_black)
    frame(b,'Accent_Belt_guard','z',-.032,4.01,1.68,1.12,.75,.051,.055,safety_yellow)
    n=lod_pick(b,20,12,7)
    for i in range(n):
        xx=3.49+i*1.04/(n-1)
        box(b,'Guard_mesh_vertical',(xx,1.68,-.02),(.013,.653,.014),safety_yellow)
    for i in range(lod_pick(b,12,8,5)):
        yy=1.36+i*.64/(lod_pick(b,12,8,5)-1)
        box(b,'Guard_mesh_horizontal',(4.01,yy,-.014),(1.045,.012,.014),safety_yellow)
    for xx in (3.57,4.63):
        for yy in (1.35,2.01):box(b,'Guard_standoff',(xx,yy,-.113),(.038,.038,.17),iron)
    box(b,'AHU_gauge_plate',(4.07,2.59,-.156),(1.28,.54,.084),cabinet_grey)
    for xx in (3.79,4.35):
        gauge(b,'Filter_gauge',(xx,2.62,-.076),'z',.177,.060,iron,enamel)
        dial_marks(b,xx,2.62,-.033,.177)
        pipe(b,'Filter_impulse_line',[(xx,2.45,-.087),(xx,2.22,-.087),(xx+.09,2.22,-.087),(xx+.09,2.22,-.201)],.015,copper,.045)
    for zz in (-2.59,-1.40):
        box(b,'Case_division',(5.015,2.07,zz),(.020,2.05,.025),graphite)
    for zz in (-3.2,-2.0,-.8):
        box(b,'Lifting_eye_lug',(4.88,3.25,zz),(.075,.145,.08),stainless)
    for xx in (3.91,4.05):
        pipe(b,'Coil_service_line',[(xx,1.006,-.48),(xx,.70,-.48),(xx,.70,-.147),(xx,1.10,-.147),(xx,1.10,-.20)],.028,copper,.06)
        box(b,'Valve_block',(xx,.70,-.48),(.083,.083,.083),iron)
        drum(b,'Return_union',(xx,1.10,-.19),.058,.070,'z',stainless)
    # Make-up duct, meter and control spindle share the air port centreline at z=-3.
    ax,ay,az=port_back('air_in')
    pipe(b,'Makeup_spool',[(5.,ay,az),(ax,ay,az)],.147,stainless,sides=24)
    for xx in (5.13,5.49):
        flange(b,'Spool_flange',(xx,ay,az),'x',.181,.047,8,iron)
    drum(b,'Damper_spindle',(5.33,ay+.13,az),.031,.15,'y',iron)
    def damper():
        drum(b,'Damper_disk',(5.33,ay,az),.135,.012,'x',iron)
        b.beam('Damper_indicator',(5.33,ay+.213,az),(5.33,ay+.213,az+.13),.020,iron)
    moving(b,'MakeUpDamper',(5.33,ay,az),damper)
    square_elbow(b)
    stack(b)

def build(b):
    foundation(b)
    room(b)
    entry(b)
    roller_hatch(b,'west')
    roller_hatch(b,'east')
    ahu(b)

export_candidate(build,port_markers())
