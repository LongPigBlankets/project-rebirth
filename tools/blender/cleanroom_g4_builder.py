"""30 m vibration-isolated fab. Coordinates are metres in east/up/south order."""
from pathlib import Path
import math
import sys

project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes

PIVOTS.clear()
panel=paint('CleanroomPanel')
case=paint('CleanroomPlantCase')
glass=paint('CleanroomVisionGlass')
graphite=paint('CleanroomGraphite')
roof_sheet=paint('CleanroomRoofSheet')
industrial_finishes.bind(roof_sheet,project,'SatinSteel')
# Use the steel micrograin with the grey coating's own colour and roughness values.
roof_shader=roof_sheet.node_tree.nodes.get('Principled BSDF')
for channel in ('Base Color','Roughness'):
    for link in list(roof_shader.inputs[channel].links):roof_sheet.node_tree.links.remove(link)
industrial_finishes.bind(stainless,project,'SatinSteel')
industrial_finishes.bind(iron,project,'WorkingSteel')
industrial_finishes.bind(concrete,project,'FineConcrete')
W,E,N,S=-14.20,11.00,-14.45,10.75
FLOOR,ROOF=2.40,7.43
CW,CE,CM=-12.78,-8.54,-10.66
CN,CS,CC=6.74,11.07,9.08
UNITS=(-5.77,-3.65,-1.53)
def box(b,n,p,dim,m):
    if b.lod=='far' and n in {'Panel_fastener','Panel_lock','Roof_fold','Inertia_cast_joint','Paving_bay','Tool_upright','Tool_level_pad','Roof_access_fastener','Header_union','Garment_cubby','Garment_front','Window_post','Cabinet_hinge','Drain_grate','Luminous_ceiling','Levelling_boss','Tower_diagonal','Roof_service_label','Skylight_bar','Access_fastener','Tool_screen','Monitor_trace','Well_diffuser','Stage_drive'}:return
    return b.box(n,p,dim,m)
def cyl(b,n,p,r,h,axis,m,nseg=24):
    return b.cyl(n,p,r,h,m,axis=axis,n=lod_pick(b,nseg,max(8,nseg//2),max(6,nseg//3)))
def face(b,name,axis,plane,u,y,width,height,depth,mat):
    if mat==glass:
        corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
        pts=[(u+i*width/2,y+j*height/2,plane) if axis=='z' else (plane,y+j*height/2,u+i*width/2) for i,j in corners]
        return surface(b,name,pts,[(0,1,2,3)],mat,False)
    if axis=='z':return box(b,name,(u,y,plane),(width,height,depth),mat)
    return box(b,name,(plane,y,u),(depth,height,width),mat)
def frame(b,name,axis,plane,u,y,w,h,bar,depth,m):
    for side in (-1,1):
        face(b,name+'_rail',axis,plane,u,y+side*(h-bar)/2,w,bar,depth,m)
        face(b,name+'_jamb',axis,plane,u+side*(w-bar)/2,y,bar,h-2*bar,depth,m)
def fan_grille(b,name,axis,p,u,y,w,h):
    face(b,name+'_recess',axis,p,u,y,w,h,.044,graphite)
    frame(b,name+'_rim',axis,p+.02,u,y,w,h,.045,.082,stainless)
    count=lod_pick(b,9,5,3)
    for i in range(count):
        face(b,name+'_blade',axis,p+.038,u,y-h*.41+(i+.5)*h*.82/count,w-.10,.037,.057,case)
def curved(b,n,points,r,m):
    return pipe(b,n,points,r,m,bend=max(.11,1.6*r),sides=lod_pick(b,10,8,6))
def spring(b,n,x,z,base,top,r):
    if b.lod=='far':
        cyl(b,n+'_damper',(x,(base+top)/2,z),r*.74,top-base,'y',iron,12)
        for yy in (base+.055,top-.055):
            cyl(b,n+'_cap',(x,yy,z),r*1.24,.11,'y',stainless,12)
        return
    cyl(b,n+'_seat',(x,base+.039,z),r*1.33,.078,'y',iron)
    cyl(b,n+'_cap',(x,top-.034,z),r*1.32,.068,'y',stainless)
    cyl(b,n+'_damper',(x,(base+top)/2,z),r*.40,top-base-.08,'y',graphite)
    # The damper is visible through the coils. Both spring ends bear on their own seats.
    turns=3.18;count=lod_pick(b,26,15,12);wire=r*.23
    points=[(x+r*math.cos(math.tau*turns*i/count),base+.076+wire+(top-base-.14-2*wire)*i/count,z+r*math.sin(math.tau*turns*i/count)) for i in range(count+1)]
    lean_tube(b,n+'_helix',points,wire,lod_pick(b,6,4,3),stainless)
def bearings():
    xs=[W+.19+i*(E-W-.38)/8 for i in range(9)]
    zs=[N+.20+i*(S-N-.40)/7 for i in range(8)]
    return [(x,z) for x in xs for z in (zs[0],zs[-1])]+[(x,z) for x in (xs[0],xs[-1]) for z in zs[1:-1]]+[(x,z) for x in xs[2:-1:3] for z in zs[2:-1:3]]
def foundation(b):
    box(b,'Site_raft',(0,.15,0),(29.6,.30,29.6),concrete)
    if b.lod=='far':box(b,'Paved_apron',(0,.317,0),(29.6,.034,29.6),concrete)
    for i in range(9 if b.lod!='far' else 0):
        for j in range(9):
            step=29.6/9
            box(b,'Paving_bay',(-14.8+(i+.5)*step,.317,-14.8+(j+.5)*step),(step-.022,.034,step-.022),concrete)
    for x,z in [(14.2,12.6),(13.8,-13.9),(-13.9,13.5),(-8,-13.94)]:
        box(b,'Drain_pocket',(x,.338,z),(.51,.017,.37),graphite)
        for j in range(lod_pick(b,8,5,3)):box(b,'Drain_grate',(x-.21+j*.42/(lod_pick(b,8,5,3)-1),.35,z),(.027,.017,.33),stainless)
    for x,z in bearings():
        box(b,'Isolator_foot',(x,.408,z),(.84,.148,.84),concrete)
        spring(b,'Hall_bearing',x,z,.482,1.19,.30)
    for x,z in [(-14.49,14.41),(14.42,14.39),(14.42,-14.41)]:
        cyl(b,'Corner_marker',(x,.74,z),.079,.80,'y',safety_yellow,12)
        for y in (.61,.89):cyl(b,'Marker_band',(x,y,z),.081,.12,'y',graphite,12)
def isolated_floor(b):
    for name,outset,yy,hh,material in [('Hero_Inertia_block',.20,1.50,.62,concrete),('Waffle_plenum',.02,2.08,.54,case),('Clean_tool_floor',0,2.372,.056,stainless)]:
        west,east,north,south=W-outset,E+outset,N-outset,S+outset
        inner=W+.64
        if name=='Waffle_plenum':
            # The return chases see the actual void in the coffer layer.
            for zz in (north,south):box(b,'Coffer_fascia',((east+west)/2,yy,zz),(east-west,hh,.070),material)
            for a,c in ((north,-10.55),(-9.45,south)):
                box(b,'Coffer_fascia',(west,yy,(a+c)/2),(.068,hh,c-a),material)
            edges=[north]+[edge for zz in UNITS for edge in (zz-.30,zz+.30)]+[south]
            for a,c in zip(edges[::2],edges[1::2]):
                box(b,'Coffer_fascia',(east,yy,(a+c)/2),(.068,hh,c-a),material)
            for i in range(7):
                xx=west+1.4+i*3.60
                box(b,'Coffer_crossrib',(xx,yy,(north+south)/2),(.13,hh,south-north-.14),concrete)
            continue
        if name=='Clean_tool_floor':
            # Flush, open return grilles along the viewing aisle. Keep the four suite cells on a solid floor.
            for a,c in [(north,9.14),(9.62,south)]:
                box(b,name,((inner+east)/2,yy,(a+c)/2),(east-inner,hh,c-a),material)
            gaps=[inner]+[v for i in range(8) for v in (-7.35+i*2.32-.775,-7.35+i*2.32+.775)]+[east]
            for a,c in zip(gaps[::2],gaps[1::2]):
                box(b,name,((a+c)/2,yy,9.38),(c-a,hh,.48),material)
            for a,c in [(north,-10.55),(-9.45,south)]:
                box(b,name,((west+inner)/2,yy,(a+c)/2),(inner-west,hh,c-a),material)
            continue
        for x0,x1,z0,z1 in [(inner,east,north,south),(west,inner,north,-10.55),(west,inner,-9.45,south)]:
            box(b,name,((x0+x1)/2,yy,(z0+z1)/2),(x1-x0,hh,z1-z0),material)

    for axis,plane,lo,hi in [('z',S+.21,W-.20,E+.20),('z',N-.21,W-.20,E+.20),('x',W-.21,N-.20,S+.20),('x',E+.21,N-.20,S+.20)]:
        runs=[(lo,hi)] if not (axis=='x' and plane<W) else [(lo,-10.55),(-9.45,hi)]
        for a,c in runs:face(b,'Accent_Gap_stripe',axis,plane,(a+c)/2,1.75,c-a,.055,.023,safety_yellow)
        cnt=round((hi-lo)/1.45)
        for i in range(cnt):
            face(b,'Inertia_cast_joint',axis,plane,lo+(i+.5)*(hi-lo)/cnt,1.42,.022,.39,.018,graphite)
    # Recessed coffer return grilles face the glazed process bays.
    for i in range(8):
        x=-7.35+i*2.32
        box(b,'Floor_return',(x,2.350,9.38),(1.55,.021,.47),graphite)
        for j in range(lod_pick(b,7,4,2)):
            box(b,'Floor_grating',(x-.66+j*1.32/(lod_pick(b,7,4,2)-1),2.391,9.38),(.045,.018,.44),stainless)
def shell(b):
    for axis,plane,lo,hi,sign in [('z',S,W,E,1),('z',N,W,E,-1),('x',W,N,S,-1),('x',E,N,S,1)]:
        bays=6 if b.lod=='far' else 12
        cuts={lo+i*(hi-lo)/bays for i in range(bays+1)}
        openings=[]
        if axis=='z' and sign==1:openings=[(CW,CE,'annex')]
        if axis=='x':
            hatch=-10. if sign<0 else -8.
            openings=[(hatch-.50,hatch+.50,'hatch')]
            if sign>0:openings.extend((z-.34,z+.34,'boot') for z in UNITS)
        for a,c,_ in openings:cuts.update((a,c))
        for a,c in zip(sorted(cuts),sorted(cuts)[1:]):
            if c-a<.013:continue
            u=(a+c)/2;w=c-a
            opening=next((label for left,right,label in openings if left<u<right),None)
            def layer(n,low,high,mat,t=.105):
                face(b,n,axis,plane,u,(low+high)/2,w-.012,high-low,t,mat)
            if axis=='z' and sign==1:
                if opening!='annex':
                    layer('Front_plinth',2.40,3.19,panel)
                    layer('Sill_enamel',3.19,3.41,blue)
                    layer('Observation_band',3.41,5.80,glass,.043)
                    face(b,'Window_post',axis,plane,a+.026,4.605,.052,2.39,.125,stainless)
                    for y in (3.42,5.79):face(b,'Vision_gasket',axis,plane,u,y,w,.048,.094,graphite)
                else:layer('Annex_overlight',5.42,5.80,glass,.043)
            elif opening=='hatch':
                layer('Hatch_header',3.52,5.8,panel)
            else:
                if opening=='boot':layer('Chase_middle_panel',2.53,5.80,panel)
                else:
                    layer('Lower_wall_panel',2.40,2.68,panel)
                    layer('Service_belt',2.68,3.22,blue)
                    layer('Wall_cassette',3.22,5.80,panel)
                face(b,'Panel_lock',axis,plane+sign*.063,u,3.10,.062,.11,.019,graphite)
            for bot,top,mat in [(5.80,6.01,graphite),(6.01,6.77,panel),(6.77,7.19,blue),(7.19,7.40,case)]:
                if opening=='boot' and 6.01<=bot<7.19:continue
                layer('Upper_panel',bot,top,mat)
            if b.lod=='near':
                for y in (6.13,7.27):face(b,'Panel_fastener',axis,plane+sign*.061,a+.075,y,.046,.046,.018,stainless)
    for x in (W,E):
        for z in (N,S):
            box(b,'Corner_fold',(x,4.85,z),(.145,4.88,.15),stainless)
def roof(b):
    # Four uninterrupted north–south strips, as drawn in the revised concept.
    strips=[W+3.15+i*6.30 for i in range(4)]
    edges=[W]+[v for x in strips for v in (x-.52,x+.52)]+[E]
    for a,c in zip(edges[::2],edges[1::2]):
        if b.lod=='far':
            box(b,'Roof_sheet',((a+c)/2,7.36,(N+S)/2),(c-a,.14,S-N),roof_sheet)
            continue
        for j in range(12):
            z=N+(j+.5)*2.10
            box(b,'Roof_sheet',((a+c)/2,7.36,z),(c-a,.14,2.10-.014),roof_sheet)
            if j<11:
                box(b,'Roof_fold',((a+c)/2,7.431,z+1.05),(c-a,.019,.032),graphite)
            if c-a>3.5:
                box(b,'Roof_seam',((a+c)/2,7.444,z),(.029,.031,2.09),case)
    for k,x in enumerate(strips,1):
        for z in (N+.32,S-.32):box(b,'Roof_end_sheet',(x,7.36,z),(1.04,.14,.64),roof_sheet)
        for side in (-1,1):
            xx=x+side*.50
            box(b,'Lightwell_reveal',(xx,7.04,(S+N)/2),(.036,.78,23.94),stainless)
            box(b,'Kerb_flashing',(xx+side*.12,7.439,(S+N)/2),(.265,.018,23.99),blue)
            box(b,'Skylight_curb',(xx,7.445,(S+N)/2),(.092,.077,23.99),blue)
            box(b,'Skylight_bead',(xx,7.494,(S+N)/2),(.085,.034,24.0),stainless)
        panes=4 if b.lod=='far' else 12
        pitch=(25.2-1.28)/panes
        for j in range(panes):
            z=N+.64+(j+.5)*pitch
            pane=[(x+dx*.46,7.47,z+dz*(pitch-.020)/2) for dx,dz in [(-1,-1),(-1,1),(1,1),(1,-1)]]
            surface(b,'Skylight_strip_'+str(k),pane,[(0,1,2,3)],glass,False)
            box(b,'Skylight_bar',(x,7.493,z-.99),(1.04,.042,.046),stainless)
            box(b,'Well_diffuser',(x,6.54,z),(.89,.038,1.95),panel)
            box(b,'Ceiling_fixture',(x,6.57,z),(.21,.024,.89),led_teal)
            if b.lod=='near':
                for side in (-1,1):
                    box(b,'Glass_setting_clip',(x+side*.48,7.518,z),(.12,.028,.09),iron)
    for xx in (W+.19,E-.19):box(b,'Roof_perimeter_flashing',(xx,7.442,(N+S)/2),(.34,.022,25.14),blue)
    for zz in (N+.19,S-.19):box(b,'Roof_perimeter_flashing',((W+E)/2,7.441,zz),(24.43,.020,.34),blue)
    for x in (W,E):box(b,'Parapet_cap',(x,7.465,(N+S)/2),(.15,.075,25.26),stainless)
    for z in (N,S):box(b,'Parapet_cap',((W+E)/2,7.465,z),(25.28,.075,.15),stainless)
def ballroom(b):
    # Sized for the south viewing band: inspection stations with aligners, tool windows and services.
    for i in range(8):
        x=-7.35+i*2.32;z=8.18-(i%2)*.42
        box(b,'Tool_level_pad',(x,2.455,z),(1.50,.11,1.36),iron)
        for dx in (-.55,.55):
            for dz in (-.43,.43):cyl(b,'Levelling_boss',(x+dx,2.58,z+dz),.083,.19,'y',stainless,12)
        box(b,'Process_tool',(x,3.12,z),(1.32,.96,1.02),panel)
        box(b,'Instrument_stage',(x,3.65,z),(1.41,.087,1.10),stainless)
        for dx in (-.58,.58):box(b,'Tool_upright',(x+dx,4.14,z-.26),(.074,1.00,.077),stainless)
        box(b,'Clean_tool_head',(x,4.66,z-.22),(1.25,.19,.58),case)
        box(b,'Stage_drive',(x+.21,4.12,z-.19),(.25,.90,.29),case)
        cyl(b,'Wafer_stage',(x-.15,3.74,z+.11),.27,.064,'y',stainless,20)
        box(b,'Readout',(x+.38,3.35,z+.522),(.34,.24,.03),graphite)
        box(b,'Tool_screen',(x+.38,3.36,z+.545),(.25,.15,.018),led_teal)
        if b.lod!='far':
            # Alternate an open aligner, an inspection hood and a process vessel along the viewing aisle.
            if i%3==0:
                cyl(b,'Aligner_carousel',(x-.12,3.81,z+.15),.32,.08,'y',iron,16)
                for side in (-1,1):
                    box(b,'Probe_slide',(x+side*.43,3.84,z+.14),(.22,.12,.12),case)
                cyl(b,'Objective',(x+.21,3.94,z-.19),.079,.25,'y',iron,12)
            elif i%3==1:
                box(b,'Inspection_hood',(x,4.13,z-.03),(.88,.66,.63),case)
                face(b,'Tool_view_frame','z',z+.304,x,4.13,.67,.43,.041,graphite)
                face(b,'Tool_view','z',z+.334,x,4.13,.52,.30,.018,glass)
            else:
                cyl(b,'Process_pot',(x-.14,4.03,z+.12),.232,.62,'y',stainless,20)
                cyl(b,'Clamped_lid',(x-.14,4.36,z+.12),.27,.062,'y',iron,16)
                curved(b,'Instrument_line',[(x-.14,4.39,z+.12),(x-.14,4.54,z+.12),(x+.18,4.54,z+.12),(x+.18,4.54,z-.16)],.030,stainless)
            face(b,'Cabinet_seam','z',z+.519,x-.12,3.11,.021,.78,.018,graphite)
            face(b,'Cabinet_pull','z',z+.546,x-.24,3.23,.042,.18,.043,iron)
            for j in range(3):face(b,'Supply_slot','z',z+.527,x-.42,2.89+j*.073,.29,.022,.023,graphite)
            box(b,'HMI_bracket',(x+.54,3.89,z+.47),(.088,.40,.09),iron)
            face(b,'Station_HMI','z',z+.48,x+.54,4.10,.36,.26,.088,graphite)
            face(b,'Station_HMI_screen','z',z+.53,x+.54,4.11,.26,.16,.018,led_teal)
        box(b,'Luminous_ceiling',(x,5.83,z),(1.5,.045,.32),panel)
    for x in (W+1,E-1):
        for z in (N+2,N+9,N+16,S-1):box(b,'Ballroom_column',(x,4.40,z),(.17,4.0,.17),stainless)
    for axis,plane,u in [('z',N-.08,-11.67),('z',N-.08,-8.20),('x',W-.08,-6.72),('z',S+.086,8.98)]:
        # South bay stays glazed at eye level with the attachment fixing points below its sill.
        h= .52 if plane>S else 2.77
        y=2.84 if plane>S else 4.20
        frame(b,'Attachment_flange',axis,plane,u,y,2.88,h,.042,.054,stainless)
        if plane<=S:
            for j in range(3):
                pos=(u+.55+j*.26,3.23,plane-.06) if axis=='z' else (plane-.06,3.23,u+.55+j*.26)
                cyl(b,'Capped_service',pos,.070,.12,axis,case,16)
    face(b,'Accent_Monitor_bezel','z',S+.082,-6.82,3.01,.73,.47,.092,graphite)
    face(b,'Monitor_LCD','z',S+.14,-6.82,3.01,.61,.35,.025,led_teal)

def suite_door(b,group,axis,plane,start,end,u,sign):
    width=1.00;mid=FLOOR+1.07;head=FLOOR+2.14
    for a,c in [(start,u-width/2),(u+width/2,end)]:
        if c>a:
            face(b,'Suite_jamb_kick',axis,plane,(a+c)/2,FLOOR+.31,c-a,.62,.085,case)
            face(b,'Suite_jamb_glass',axis,plane,(a+c)/2,FLOOR+1.43,c-a,1.62,.034,glass)
            face(b,'Suite_jamb_head',axis,plane,(a+c)/2,4.86,c-a,.43,.085,panel)
    face(b,'Suite_lintel',axis,plane,u,(head+5.075)/2,width,5.075-head,.09,panel)
    track=plane+sign*.085
    for edge in (-1,1):
        face(b,'Suite_rebate',axis,plane,u+edge*.507,mid,.044,2.14,.117,stainless)
    face(b,'Suite_operator',axis,track,u+(.48 if axis=='z' else -.48),4.62,2.03,.115,.134,case)
    def leaf():
        frame(b,'Suite_slider_frame',axis,track,u,mid,.99,2.14,.063,.058,stainless)
        face(b,'Suite_slider_window',axis,track,u,mid+.21,.862,1.58,.029,glass)
        face(b,'Suite_slider_kick',axis,track,u,2.65,.86,.38,.047,stainless)
    moving(b,group,(0,0,0),leaf)
    face(b,'Accent_Gown_status',axis,plane+sign*.081,u-.66,4.29,.21,.10,.04,beacon_green)
def airlock(b):
    xmid=(CW+CE)/2;zmid=(CN+CS)/2
    box(b,'Cantilever_tray',(xmid,2.31,(S+CS)/2),(CE-CW+.20,.18,CS-S+.12),case)
    for x in (CW+.19,CE-.19):
        b.beam('Suite_cantilever',(x,1.72,S-.07),(x,2.24,CS+.04),.119,stainless)
    for xx in (CW,CE):
        if xx==CW:
            face(b,'Suite_edge', 'x',xx,zmid,3.70,CS-CN,2.59,.097,panel)
        else:
            face(b,'Suite_inner_edge','x',xx,(CN+CC)/2,3.70,CC-CN,2.59,.095,panel)
            suite_door(b,'RoomDoor','x',xx,CC,CS,9.86,1)
    suite_door(b,'EntryDoor','z',CS,CW,CM,-11.80,1)
    frame(b,'Suite_fixed_glazing','z',CS,(CM+CE)/2,3.73,CE-CM,2.64,.080,.14,stainless)
    face(b,'Suite_fixed_pane','z',CS,(CM+CE)/2,3.75,CE-CM-.15,2.40,.044,glass)
    suite_door(b,'ChangeDoor','z',CC,CW,CM,-12.23,1)
    suite_door(b,'ShowerDoor','x',CM,CN,CC,8.40,1)
    face(b,'Suite_centre_wall','x',CM,(CC+CS)/2,3.74,CS-CC,2.68,.102,panel)
    suite_door(b,'VestibuleDoor','z',CC,CM,CE,-10.14,1)
    face(b,'Suite_back','z',CN,xmid,3.74,CE-CW,2.68,.106,panel)
    for xx in (CW,CM,CE):
        for zz in (CN,CS):box(b,'Suite_corner',(xx,3.74,zz),(.105,2.68,.122),stainless)
    for i in range(4):
        xx=CW+(i+.5)*(CE-CW)/4
        box(b,'Suite_roof_sheet',(xx,5.16,zmid),((CE-CW)/4-.018,.145,CS-CN+.27),stainless)
    box(b,'Suite_roof_fascia',(xmid,5.12,CS+.16),(CE-CW+.20,.28,.099),blue)
    box(b,'Suite_boot_bench',(CW+.29,2.88,10.04),(.36,.096,.92),case)
    for zz in (9.68,10.40):box(b,'Suite_boot_leg',(CW+.29,2.63,zz),(.25,.46,.085),stainless)
    for xx in (-12.31,-11.94,-11.57):
        box(b,'Garment_cubby',(xx,3.52,CN+.22),(.32,1.66,.33),case)
        box(b,'Garment_front',(xx,3.66,CN+.40),(.26,1.28,.023),glass)
        box(b,'Hanging_gown',(xx,3.65,CN+.31),(.20,.78,.10),panel)
    for zz in (7.55,8.23,8.82):box(b,'Shower_column',(CE-.075,3.53,zz),(.125,1.77,.23),case)
    def spray():
        for zz in (7.55,8.23,8.82):
            for yy in (3.03,3.53,4.07):
                cyl(b,'Sweeping_nozzle',(CE-.169,yy,zz),.070,.08,'x',stainless,14)
                cyl(b,'Nozzle_throat',(CE-.218,yy,zz),.032,.022,'x',graphite,10)
    moving(b,'AirShowerNozzles',(0,0,0),spray)
    for x in (-11.77,-9.62):
        for z in (8.02,10.01):box(b,'Suite_light',(x,4.99,z),(.64,.031,.13),led_teal)
def entry_stair(b):
    x=-11.80;z0=14.73;z1=11.99;width=1.43;bottom=.335;rise=FLOOR-bottom
    for i in range(11):
        z=z0+(i+.5)*(z1-z0)/11;y=bottom+(i+1)*rise/11
        box(b,'Entry_tread',(x,y-.036,z),(width,.072,(z0-z1)/11),iron)
        box(b,'Entry_nose',(x,y+.001,z+(z0-z1)/22-.021),(width,.019,.042),safety_yellow)
    box(b,'Free_standing_landing',(x,FLOOR-.054,(11.18+z1)/2),(width,.108,z1-11.18),iron)
    box(b,'Flexible_threshold',(x,FLOOR-.018,11.125),(1.02,.031,.125),graphite)
    for side in (-1,1):
        xx=x+side*(width/2-.037)
        b.beam('Entry_stringer',(xx,bottom+.02,z0),(xx,FLOOR-.09,z1),.118,stainless)
        for zz in (11.28,z1-.10):box(b,'Landing_foot',(xx,1.33,zz),(.09,1.99,.093),iron)
        for f in (0,.5,1):
            zz=z0+(z1-z0)*f;yy=bottom+rise*f
            box(b,'Stair_post',(xx,yy+.515,zz),(.047,1.03,.047),safety_yellow)
        for h in (.53,1.03):
            b.beam('Stair_handrail',(xx,bottom+h,z0),(xx,FLOOR+h,z1),.049,safety_yellow)
            b.beam('Landing_guard',(xx,FLOOR+h,z1),(xx,FLOOR+h,11.23),.049,safety_yellow)
        box(b,'Landing_endpost',(xx,FLOOR+.51,11.23),(.049,1.02,.049),safety_yellow)

def bellows(b,n,x0,x1,y,z,r):
    # Continuous ridged fabric between two independent bolted end frames, normal to both faces.
    count=lod_pick(b,8,5,2);segments=lod_pick(b,18,10,6);verts=[];faces=[]
    for j in range(2*count+1):
        xx=x0+(x1-x0)*j/(2*count);rr=r*(1. if j%2==0 else .84)
        verts.extend((xx,y+rr*math.cos(k*math.tau/segments),z+rr*math.sin(k*math.tau/segments)) for k in range(segments))
    for j in range(2*count):
        for k in range(segments):
            a=j*segments+k;c=j*segments+(k+1)%segments;faces.append((a,c,c+segments,a+segments))
    surface(b,n+'_fabric',verts,faces,graphite,False)
    for xx in (x0,x1):
        annulus(b,n+'_clamp',(xx,y,z),'x',r*.82,r*1.13,.063,stainless,n=segments)
def goods_tower(b,sign):
    east=sign>0;wall,z=(E,-8.0) if east else (W,-10.0)
    # The compact west tower is recessed into the block, clear of the west plot port.
    x=wall+.57 if east else wall+.26;width=.92 if east else .63
    out=x+sign*width/2
    for zz in (z-.49,z+.49):
        for xx in (x-width*.42,x+width*.42):
            box(b,'Transfer_tower_post',(xx,2.47,zz),(.068,3.87,.066),stainless)
        for yy in (.62,1.78,3.25,4.38):
            box(b,'Tower_tie',(x,yy,zz),(width,.085,.075),case)
        if east:
            b.beam('Tower_diagonal',(x-width*.42,1.79,zz),(x+width*.42,3.23,zz),.048,iron)
    box(b,'Tower_cover',(x,4.42,z),(width+.09,.105,1.10),case)
    face(b,'Tower_back','x',x-sign*width*.44,z,2.52,.94,3.68,.055,case)
    for yy in (1.16,2.80):
        frame(b,'Hatch_pressing','x',out,z,yy,.99,.79,.072,.093,stainless)
        face(b,'Hatch_leaf','x',out,z,yy,.84,.64,.039,case)
        face(b,'Hatch_lens','x',out+sign*.043,z,yy+.06,.58,.27,.02,glass)
    for zz in (z-.44,z+.44):cyl(b,'Lift_guide',(x,2.43,zz),.038,3.33,'y',stainless,12)
    box(b,'Lift_drive',(x,4.12,z),(.42,.39,.51),panel)
    face(b,'Accent_Transfer_lamp','x',out+sign*.083,z+.38,1.69,.135,.13,.035,beacon_green)
    for zz in (z-.37,z+.37):
        b.beam('Hanging_tower_cleat',(wall-sign*.10,1.60,zz),(x,1.81,zz),.095,iron)
    moving(b,'GoodsLifts',(0,0,0),lambda:box(b,'Lift_table',(x,.765,z),(width*.73,.069,.80),iron))
def conveyors(b,sign):
    east=sign>0;z=-8 if east else -10
    outer=(E+.57+.46) if east else (W+.26-.315)
    stub=outer+sign*(.35 if east else .16)
    # A square fabric-lipped transfer seal has an open centre for the pallet.
    for j in range(4):
        xx=outer+(stub-outer)*(j+.5)/4
        frame(b,'Pallet_bellows','x',xx,z,1.19,.91,.82,.045,abs(stub-outer)/4,graphite if j%2 else case)
    dest=port_back('parts_out' if east else 'parts_in')[0];lo,hi=sorted((stub,dest))
    if hi-lo<=.025:return
    for side in (-1,1):
        box(b,'Conveyor_sill',((lo+hi)/2,.69,z+side*.37),(hi-lo,.101,.073),case)
        for xx in (lo+.045,hi-.045):box(b,'Conveyor_foot',(xx,.51,z+side*.37),(.067,.35,.069),iron)
    count=max(1,int((hi-lo)/.17))
    for j in range(count):
        cyl(b,'Pallet_roller',(lo+(j+.5)*(hi-lo)/count,.755,z),.045,.68,'z',stainless,18)
def tote(b):
    box(b,'Shuttle_rail',(-1.90,4.88,-8.71),(5.25,.16,.16),iron)
    for xx in (-4.34,.54):box(b,'Shuttle_hanger',(xx,5.65,-8.71),(.085,1.50,.085),stainless)
    def load():
        box(b,'Shuttle_trolley',(-3.82,4.72,-8.71),(.56,.15,.30),blue)
        box(b,'Tote_cradle',(-3.82,4.45,-8.71),(.67,.37,.50),stainless)
    moving(b,'ToteShuttle',(0,0,0),load)

def plant_pad(b):
    box(b,'Independent_plant_pad',(13.39,.418,-3.65),(2.82,.17,6.76),concrete)
    for x in (12.49,13.89):
        for z in (-6.57,-4.60,-2.68,-.72):
            spring(b,'Skid_isolator',x,z,.503,1.03,.14)
    for x in (12.42,13.93):box(b,'Plant_skid_girder',(x,1.116,-3.65),(.13,.17,6.49),iron)
    box(b,'Plant_skid',(13.16,1.255,-3.65),(1.78,.11,6.48),blue)
    for xx in (12.05,14.71):box(b,'Plant_pad_mark',(xx,.514,-3.65),(.047,.021,6.65),safety_yellow)
    for zz in (-6.97,-.33):box(b,'Plant_pad_mark',(13.38,.514,zz),(2.70,.021,.047),safety_yellow)
    for z in UNITS:
        box(b,'Air_wall_pad',(11.66,.45,z),(.68,.23,2.10),concrete)
        # Separate chase stands free of the projecting inertia block. Split its side sheets
        # around the actual apertures; neither an opaque cabinet nor a rigid pipe closes the boots.
        inner,outer=11.33,11.93
        for side in (-1,1):
            if z==UNITS[-1] and side==1:
                for bottom,top in ((.58,1.76),(2.32,4.28),(4.84,7.00)):
                    box(b,'Chase_end',((inner+outer)/2,(bottom+top)/2,z+1.012),(outer-inner,top-bottom,.052),case)
            else:box(b,'Chase_end',((inner+outer)/2,3.79,z+side*1.012),(outer-inner,6.42,.052),case)
        for yy in (.61,6.99):box(b,'Chase_cover',((inner+outer)/2,yy,z),(outer-inner,.068,2.07),case)
        for xx,heights in [(inner,(2.10,6.62)),(outer,(2.04,4.56) if z!=UNITS[-1] else ())]:
            prior=.63
            for yy in heights:
                size=.74
                if yy-size/2>prior:
                    box(b,'Chase_sheet',(xx,(prior+yy-size/2)/2,z),(.04,yy-size/2-prior,2.04),case)
                for side in (-1,1):
                    box(b,'Chase_cheek',(xx,yy,z+side*.695),(.04,size,.65),case)
                annulus(b,'Chase_grommet',(xx,yy,z),'x',.285,.395,.050,graphite,n=lod_pick(b,18,12,8))
                prior=yy+size/2
            if prior<6.99:box(b,'Chase_sheet',(xx,(prior+6.99)/2,z),(.04,6.99-prior,2.04),case)
        for yy in (2.10,6.62):
            bellows(b,'Room_flexible_boot',E+.018,inner,yy,z,.236 if yy<3.0 else .32)
        fan_grille(b,'Return_coil','x',outer+.03,z,3.35,1.53,1.26)
        for yy in (2.04,4.56):
            if z!=UNITS[-1]:
                bellows(b,'Plant_flexible_boot',outer,12.35,yy,z,.34)
                continue
            # Exposed south end of the bank. Rigid elbows stay on their own machines
            # and terminate normal to a single flexible, axially clamped span.
            nose=.28
            for path in [[(11.63,yy,z+.97),(11.63,yy,nose),(12.06,yy,nose)],
                         [(13.27,yy,nose),(13.56,yy,nose),(13.56,yy,z+.94)]]:
                lean_tube(b,'Skid_end_elbow',rounded_path(path,.36,lod_pick(b,5,3,2)),.265,lod_pick(b,16,10,8),stainless,caps=False)
            bellows(b,'Plant_flexible_boot',12.06,13.27,yy,nose,.27)
            for xx in (11.63,13.56):
                annulus(b,'End_header_flange',(xx,yy,z+1.023),'z',.253,.31,.062,case,n=lod_pick(b,16,10,8))
    # Joined only to the skid units. The suction line reaches the measured east port.
    px,py,pz=port_back('air_in')
    curved(b,'Makeup_riser',[(px,py,pz),(14.22,py,pz),(14.22,1.94,pz),(14.22,1.94,-7.13),(13.51,1.94,-7.13),(13.51,1.94,-6.70)],.145,stainless)
    for zz in (-10.30,-7.55):
        cyl(b,'Makeup_union',(14.22,1.94,zz),.17,.09,'z',blue)
        box(b,'Pipe_stool',(14.22,1.05,zz),(.075,1.46,.079),iron)
def air_handler(b,index,z):
    left,right=12.35,13.96;x=(left+right)/2
    # Sealed sections with a glazed top inspection port over each recirculating plug fan.
    for zz in (z-.98,z+.98):
        if index==2 and zz>z:
            for lo,hi in ((1.315,1.75),(2.33,4.27),(4.85,5.265)):
                box(b,'AHU_endwall',(x,(lo+hi)/2,zz),(right-left,hi-lo,.084),panel)
            for yy in (2.04,4.56):
                for a,c in ((left,13.27),(13.85,right)):
                    box(b,'Header_cheek',((a+c)/2,yy,zz),(c-a,.58,.084),panel)
        else:box(b,'AHU_endwall',(x,3.29,zz),(right-left,3.95,.084),panel)
        box(b,'AHU_corner',(right+.007,3.30,zz),(.09,3.99,.083),stainless)
    box(b,'AHU_base_rail',(x,1.42,z),(right-left+.045,.16,2.02),blue)
    for xx in (left,right):box(b,'AHU_top_rail',(xx,5.26,z),(.08,.16,2.02),case)
    for yy in (2.09,3.98):
        face(b,'Filter_door','x',right,z,yy,1.94,1.18 if yy<3 else 2.47,.102,panel)
        for zz in (z-.90,z+.90):
            face(b,'Cabinet_hinge','x',right+.075,zz,yy,.059,.19,.051,stainless)
    face(b,'Door_reveal','x',right-.052,z,3.31,1.95,3.8,.075,graphite)
    fan_grille(b,'Filter_louvres','x',right+.066,z,2.09,1.46,.80)
    fan_grille(b,'Coil_access','x',right+.066,z,4.68,1.48,.66)
    face(b,'Cam_latch','x',right+.108,z+.75,3.36,.067,.32,.074,graphite)
    gauge(b,'Filter_gauge',(right+.105,3.04,z-.55),'x',.133,stem=.08,m=graphite,face=panel)
    face(b,'Plant_tag','x',right+.072,z,3.74,.30,.094,.024,led_teal)
    # Only the flexible connections penetrate the isolated building. Openings are cut in the skid's west panel.
    for yy,h in (((3.30,3.98),) if index==2 else ((1.52,.42),(3.29,1.78),(5.03,.37))):
        face(b,'AHU_west_wall','x',left,z,yy,1.98,h,.074,panel)
    for yy in (() if index==2 else (2.04,4.56)):
        for side in (-1,1):face(b,'Inlet_cheek','x',left,z+side*.66,yy,.67,.71,.074,panel)
    for zz in (z-.72,z+.72):box(b,'Roof_access_sheet',(x,5.35,zz),(right-left+.020,.082,.59),case)
    for x0,x1 in ((left,x-.44),(x+.44,right)):box(b,'Roof_access_sheet',((x0+x1)/2,5.35,z),(x1-x0,.082,.88),case)
    cyl(b,'Fan_sightglass',(x,5.375,z),.455,.030,'y',glass,32)
    annulus(b,'Fan_sightglass_ring',(x,5.39,z),'y',.438,.495,.056,stainless,n=lod_pick(b,28,16,10))
    def fan():
        cyl(b,'Plug_fan_boss',(x,5.20,z),.112,.12,'y',iron,16)
        for j in range(7):
            t=math.tau*j/7
            p=(x+.09*math.cos(t),5.23,z+.09*math.sin(t));q=(x+.40*math.cos(t+.34),5.18,z+.40*math.sin(t+.34))
            b.beam('Impeller_vane',p,q,.088,stainless)
    moving(b,['PlantFanA','PlantFanB','PlantFanC'][index],(x,5.20,z),fan)
    for zz in (z-.72,z+.72):
        for xx in (left+.09,right-.09):cyl(b,'Access_fastener',(xx,5.41,zz),.034,.026,'y',iron,8)
    if index==2:
        for j in range(2):
            xx=12.56+j*.30
            curved(b,'Coil_header',[(xx,1.32,z+.72),(xx,1.78,z+.72),(xx,1.78,z+1.20),(xx,3.46+j*.33,z+1.20),(xx,3.46+j*.33,z+.975)],.077,stainless)
            cyl(b,'Header_union',(xx,2.63,z+1.20),.106,.11,'y',blue)
def skid_access(b):
    # Independently grounded walkway, leaving 80 mm to the spring-borne skid edge.
    inner,outer=14.13,14.92
    x=(inner+outer)/2
    box(b,'Service_walkway',(x,1.294,-3.26),(outer-inner,.078,7.16),iron)
    for zz in (-6.68,-4.38,-2.08,.18):
        for xx in (inner+.10,outer-.13):
            box(b,'Walkway_leg',(xx,.861,zz),(.066,.805,.071),case)
            box(b,'Walkway_shoe',(xx,.496,zz),(.129,.052,.14),stainless)
    for zz in (-6.78,-5.01,-3.24,-1.47,.29):
        box(b,'Service_guard_post',(outer-.024,1.84,zz),(.044,1.02,.045),safety_yellow)
    for yy in (1.83,2.36):
        box(b,'Service_guard_rail',(outer-.024,yy,-3.25),(.045,.045,7.10),safety_yellow)
        box(b,'Walkway_end_guard',(x,yy,-6.78),(outer-inner,.045,.043),safety_yellow)
    box(b,'Walkway_end_post',(inner+.03,1.84,-6.78),(.043,1.02,.044),safety_yellow)
    box(b,'Toe_board',(outer-.035,1.412,-3.26),(.040,.16,7.14),case)
    z0,z1=1.79,.32
    for i in range(6):
        yy=.334+(i+1)*(.999/6);zz=z0+(z1-z0)*(i+.5)/6
        box(b,'Service_stair_tread',(x,yy-.032,zz),(.79,.064,.245),iron)
        box(b,'Service_nosing',(x,yy+.006,zz+.10),(.79,.019,.035),safety_yellow)
    for xx in (inner+.026,outer-.026):
        b.beam('Skid_stair_stringer',(xx,.344,z0),(xx,1.25,z1),.083,case)
        for f in (0,1):
            zz=z0+(z1-z0)*f;yy=.334+.999*f
            box(b,'Service_stair_post',(xx,yy+.51,zz),(.043,1.02,.043),safety_yellow)
        for h in (.52,1.02):b.beam('Service_stair_rail',(xx,.334+h,z0),(xx,1.333+h,z1),.041,safety_yellow)

def relief(b):
    x,z=12.13,-12.08
    for xx in (11.51,12.77):
        for zz in (-12.85,-11.21):
            box(b,'Relief_foot',(xx,.42,zz),(.39,.17,.40),concrete)
            box(b,'Mast_column',(xx,4.19,zz),(.138,7.40,.138),stainless)
    for zz in (-12.85,-11.21):
        for low,high in ((.62,3.15),(3.15,5.55),(5.55,7.76)):
            b.beam('Mast_diagonal',(11.51,low,zz),(12.77,high,zz),.074,iron)
            b.beam('Mast_diagonal',(12.77,low,zz),(11.51,high,zz),.074,iron)
    for yy in (1.23,5.54):
        for zz in (-12.71,z):
            box(b,'Stack_crossmember',(x,yy,zz),(1.38,.115,.13),case)
    # Split platform around the stack. East walk-off aligns with the ladder, south of the pipe.
    for xx in (11.55,12.86):box(b,'Relief_platform',(xx,7.82,z),(.55,.12,2.49),iron)
    for zz in (z-.855,z+.855):box(b,'Relief_platform',(12.20,7.82,zz),(.78,.12,.78),iron)
    for pts in [[(11.28,z-1.22),(13.13,z-1.22)],[(11.28,z-1.22),(11.28,z+1.22)],[(11.28,z+1.22),(13.13,z+1.22)],[(13.13,z-1.22),(13.13,z+.32)]]:
        handrail(b,'Platform_guard',pts,7.88,height=.97,m=safety_yellow,post_spacing=1.5)
    cyl(b,'Relief_stack',(x,5.32,z),.32,8.06,'y',stainless,32)
    for yy in (2.18,4.06,6.02,7.46,8.66,9.29):
        cyl(b,'Relief_joint',(x,yy,z),.355,.082,'y',case)
    annulus(b,'Relief_discharge',(x,9.41,z),'y',.262,.358,.16,stainless,n=lod_pick(b,28,16,10))
    def damper():
        cyl(b,'Damper_disc',(x,9.49,z),.243,.043,'y',iron,20)
    moving(b,'ReliefDamper',(x,9.49,z),damper)
    for side in (-1,1):box(b,'Cowl_stay',(x+side*.233,9.76,z),(.036,.58,.040),stainless)
    def cap(name,x,z,y,r):
        count=lod_pick(b,24,14,8);pts=[(x+r*math.cos(i*math.tau/count),y,z+r*math.sin(i*math.tau/count)) for i in range(count)]+[(x,y+.145,z)]
        surface(b,name,pts,[tuple(range(count))]+[(i,(i+1)%count,count) for i in range(count)],stainless,False)
    cap('Rain_cowl',x,z,10.05,.50)
    for j,(xx,zz) in enumerate(((11.71,-12.71),(12.48,-12.71))):
        height=8.78+j*.34
        cyl(b,'Process_riser',(xx,(1.12+height)/2,zz),.135,height-1.12,'y',stainless,20)
        for yy in (2.7,5.6,height-.22):cyl(b,'Riser_union',(xx,yy,zz),.157,.075,'y',case,16)
        cap('Process_cap',xx,zz,height,.208)
    # Discharge and capped services are carried by the independent chase/skid zone.
    curved(b,'Relief_takeoff',[(11.56,5.76,UNITS[0]-.95),(11.56,5.76,-10.29),(x,5.76,-10.29),(x,5.76,z)],.188,stainless)
    for zz in (-7.02,-9.02):
        cyl(b,'Relief_clamp',(11.56,5.76,zz),.214,.10,'z',case)
    ladder_z=z+.77;ladder_x=13.28
    for zz in (ladder_z-.29,ladder_z+.29):
        box(b,'Ladder_rail',(ladder_x,4.55,zz),(.045,8.46,.050),safety_yellow)
        for yy in (.65,3.06,5.62,7.73):
            b.beam('Ladder_bracket',(12.77,yy,-11.21),(ladder_x,yy,zz),.066,stainless)
    for j in range(25):cyl(b,'Ladder_rung',(ladder_x,.50+j*.303,ladder_z),.022,.562,'z',iron,12)
    for k in range(8):
        yy=2.12+.83*k
        pts=[(ladder_x+.39*math.sin(i*math.pi/10),yy,ladder_z+.32*math.cos(i*math.pi/10)) for i in range(11)]
        lean_tube(b,'Cage_hoop',pts,.019,6,safety_yellow)
    for i in (2,5,8):
        xx=ladder_x+.39*math.sin(i*math.pi/10);zz=ladder_z+.32*math.cos(i*math.pi/10)
        box(b,'Cage_bar',(xx,5.02,zz),(.029,5.85,.029),safety_yellow)
    stack_light(b,'Accent_Beacon',(11.36,7.88,-12.96),pole=.27)
def build(b):
    foundation(b)
    plant_pad(b)
    skid_access(b)
    for i,z in enumerate(UNITS):air_handler(b,i,z)
    relief(b)
    entry_stair(b)
    conveyors(b,-1)
    conveyors(b,1)
    # All building-side components share the same four-millimetre settlement.
    # Child mechanisms remain individually articulated about their local pivots.
    before=set(b.col.objects)
    isolated_floor(b)
    shell(b)
    roof(b)
    ballroom(b)
    airlock(b)
    goods_tower(b,-1)
    goods_tower(b,1)
    tote(b)
    PIVOTS['SpringBlock']=(0,0,0)
    for ob in set(b.col.objects)-before:
        if ob.get('assembly','Static')=='Static':ob['assembly']='SpringBlock'
children=['GoodsLifts','ToteShuttle','AirShowerNozzles','EntryDoor','ChangeDoor','ShowerDoor','VestibuleDoor','RoomDoor']
export_candidate(build,port_markers(),parents={n:'SpringBlock' for n in children})
