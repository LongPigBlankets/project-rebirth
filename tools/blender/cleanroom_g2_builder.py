"""Positive-pressure cleanroom. All dimensions are metres, in east/up/south axes."""
from pathlib import Path
import math
import sys

project=sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes

PIVOTS.clear()
panel=paint('CleanroomPanel')
case=paint('CleanroomPlantCase')
pane=paint('CleanroomVisionGlass')
gasket=paint('CleanroomGraphite')
membrane=paint('CleanroomMembrane')
industrial_finishes.bind(stainless,project,'SatinSteel')
industrial_finishes.bind(iron,project,'WorkingSteel')
industrial_finishes.bind(concrete,project,'FineConcrete')
W,E,N,S=-8.4,4.8,-7.2,6.0
AHU_END=1.30
DUCT_Z=-5.34
DUCT_Y=6.65

def block(b,name,p,size,mat,bevel=0):
    return b.box(name,p,size,mat,bevel=bevel if b.lod=='near' else 0)

def disk(b,name,p,r,length,axis,mat,n=32):
    return b.cyl(name,p,r,length,mat,axis=axis,n=lod_pick(b,n,max(12,n//2),max(8,n//4)))

def face(b,name,axis,plane,u,y,w,h,depth,mat,bevel=0):
    if axis=='z':return block(b,name,(u,y,plane),(w,h,depth),mat,bevel)
    return block(b,name,(plane,y,u),(depth,h,w),mat,bevel)

def rim(b,name,axis,plane,u,y,w,h,bar,depth,mat):
    for side in (-1,1):
        face(b,name+'_sill',axis,plane,u,y+side*(h-bar)/2,w,bar,depth,mat)
        face(b,name+'_jamb',axis,plane,u+side*(w-bar)/2,y,bar,h-2*bar,depth,mat)

def screw(b,name,axis,plane,u,y,r=.024):
    if b.lod=='near':
        p=(u,y,plane) if axis=='z' else (plane,y,u)
        disk(b,name,p,r,.022,axis,gasket,6)

def grille(b,name,axis,plane,u,y,w,h,mat):
    face(b,name+'_shadow',axis,plane,u,y,w,h,.031,gasket)
    rim(b,name,axis,plane+.028,u,y,w+.05,h+.05,.036,.08,mat)
    for j in range(max(3,round(h/.11))):
        face(b,name+'_blade',axis,plane+.044,u,y-h/2+(j+.5)*h/max(3,round(h/.11)),w-.05,.045,.060,mat)

def dial(b,name,p,r):
    x,y,z=p
    gauge(b,name,p,'z',r,stem=.062,m=gasket,face=panel)
    for j in range(9 if b.lod=='near' else 0):
        a=math.radians(-122+j*30)
        xa,ya=math.sin(a)*r,math.cos(a)*r
        b.beam('Dial_tick',(x+.54*xa,y+.54*ya,z+.042),(x+.73*xa,y+.73*ya,z+.042),.008,gasket)

def slab(b):
    block(b,'Raft',(0,.15,0),(17.6,.30,17.6),concrete,.035)
    for i in range(6):
        for j in range(6):
            step=17.6/6
            block(b,'Poured_bay',(-8.8+(i+.5)*step,.307,-8.8+(j+.5)*step),(step-.013,.018,step-.013),concrete)
    for z in (-7.75,6.52):
        for x in (-7.90,3.99,7.35):
            block(b,'Drain_frame',(x,.323,z),(.23,.016,.68),gasket)
            for i in range(lod_pick(b,12,7,4)):
                block(b,'Drain_bar',(x,.335,z-.29+i*.58/(lod_pick(b,12,7,4)-1)),(.19,.012,.021),iron)

def window(b,axis,plane,u,y,w,h,sign,divide=True):
    rim(b,'Vision_gasket',axis,plane,u,y,w,h,.061,.098,gasket)
    rim(b,'Window_flashing',axis,plane+sign*.054,u,y,w+.05,h+.05,.026,.046,stainless)
    face(b,'Sealed_glass',axis,plane+sign*.015,u,y,w-.116,h-.116,.024,pane)
    if divide:
        face(b,'Transom',axis,plane+sign*.029,u,y+h*.25,w-.08,.034,.052,stainless)
        face(b,'Mullion',axis,plane+sign*.029,u,y,.038,h-.09,.052,stainless)

def wall(b,axis,plane,u0,u1,sign,holes):
    # Every window, personnel door and transfer hatch is an opening in the wall mesh.
    cuts={round(u0+i*(u1-u0)/8,5) for i in range(9)}
    for u,w,lo,hi in holes:cuts.update((round(u-w/2,5),round(u+w/2,5)))
    cuts=sorted(cuts)
    for a,c in zip(cuts,cuts[1:]):
        if c-a<.005:continue
        mid=(a+c)/2
        hole=next((v for v in holes if abs(mid-v[0])<v[1]/2),None)
        for lo,hi in ([(.40,hole[2]),(hole[3],4.73)] if hole else [(.40,4.73)]):
            if hi-lo<.012:continue
            face(b,'Wall_leaf',axis,plane,mid,(lo+hi)/2,c-a-.005,hi-lo,.105,panel)
            for y in (.51,1.36):
                if lo<=y-.06 and y+.06<hi:
                    face(b,'Kick_or_waist_strip',axis,plane+.059*sign,mid,y,c-a-.008,.215 if y>1 else .11,.021,blue if y>1 else stainless)
    for i in range(9):
        u=u0+i*(u1-u0)/8
        hole=next((v for v in holes if abs(u-v[0])<v[1]/2),None)
        for lo,hi in ([(.40,hole[2]),(hole[3],4.73)] if hole else [(.40,4.73)]):
            if hi-lo>.09:
                face(b,'Panel_fold',axis,plane+.060*sign,u,(lo+hi)/2,.031,hi-lo,.025,stainless)
                for y in (lo+.08,hi-.08):screw(b,'Panel_stud',axis,plane+.079*sign,u,y,.018)
    face(b,'Manufacturing_fascia',axis,plane+.07*sign,(u0+u1)/2,4.47,u1-u0,.52,.078,blue)

def shell(b):
    block(b,'Clean_floor',(-1.8,.36,-.60),(13.2,.08,13.2),cabinet_grey)
    fen=[(-7.05,2.28,1.74,3.10),(-2.92,1.28,1.74,3.10),(-1.33,1.66,1.74,3.10),
         (.54,1.06,2.03,2.61),(2.15,1.06,2.03,2.61),(3.78,1.06,2.03,2.61)]
    door=(-4.76,1.08,.40,2.57)
    wall(b,'z',S,W,E,1,fen+[door])
    for x,w,lo,hi in fen:window(b,'z',S+.051,x,(lo+hi)/2,w,hi-lo,1,w>1.2)
    wall(b,'z',N,W,E,-1,[])
    wall(b,'x',W,N,S,-1,[(-4.0,1.00,.77,1.69)])
    wall(b,'x',E,N,S,1,[(-2.0,1.00,.77,1.69)])
    for x in (W,E):
        for z in (N,S):block(b,'Corner_cap',(x,2.60,z),(.148,4.48,.148),stainless)
    for x,z,axis,sign,u in [(W,0,'x',-1,2.05),(0,N,'z',-1,-6.35),(0,N,'z',-1,-2.95),(0,S,'z',1,1.98)]:
        # On the glazed front the bolted bay stops at the sill.
        h,y=(1.33,1.10) if z==S else (3.55,2.40)
        plane=x if axis=='x' else z
        rim(b,'Attachment_blank',axis,plane+sign*.069,u,y,2.96,h,.044,.033,stainless)
        for side in (-1,1):
            for yy in (y-h*.42,y+h*.42):screw(b,'Bay_bolt',axis,plane+sign*.095,u+side*1.43,yy)
    # Interior visible through the front glazing: work surfaces, pressure-room columns and floor return grilles.
    for x in (-7.2,-1.8,3.3):
        for z in (-4.9,.4,3.75):
            block(b,'Column',(x,2.48,z),(.12,4.15,.12),stainless)
        block(b,'Worktop',(x,1.27,3.45),(1.65,.085,.76),stainless)
        for dx in (-.58,.58):block(b,'Bench_pedestal',(x+dx,.83,3.45),(.34,.82,.65),panel)
    for x in (-7.3,-1.4,1.9):
        grille(b,'Low_return','z',S+.063,x,.82,.84,.35,stainless)

def entry(b):
    x=-4.76;front=7.40
    block(b,'Entry_slab',(x,.38,6.71),(2.30,.13,1.54),concrete)
    for z in (6.04,front):
        rim(b,'Lobby_frame','z',z,x,1.53,1.13,2.18,.060,.079,stainless)
        face(b,'Door_bottom','z',z,x,.93,.99,.94,.045,panel)
        for sign in (-1,1):
            face(b,'Door_stile','z',z,x+sign*.398,1.91,.195,1.0,.045,panel)
        face(b,'Door_upper','z',z,x,2.45,.99,.18,.045,panel)
        window(b,'z',z+.02,x,1.87,.60,.98,1,False)
        block(b,'Latch',(x+.38,1.50,z+.061),(.13,.031,.053),iron)
        for sign in (-1,1):
            face(b,'Porch_flank','z',z,x+sign*.76,1.65,.42,2.42,.091,panel)
    for sign in (-1,1):
        xx=x+sign*.95
        window(b,'x',xx,6.72,1.92,1.24,1.03,sign,False)
        for y,h in ((.93,.94),(2.62,.35)):face(b,'Vestibule_cheek','x',xx,6.72,y,1.43,h,.087,panel)
    block(b,'Door_canopy',(x,2.89,7.03),(2.31,.17,2.12),stainless,.03)
    face(b,'Canopy_edge','z',8.09,x,2.87,2.31,.15,.045,blue)
    block(b,'Door_light',(x,2.73,7.56),(.56,.042,.12),panel)
    for j in range(3):
        face(b,'Door_hinge','z',front+.061,x-.518,.66+.79*j,.045,.125,.038,iron)
    block(b,'Bench_top',(x-.68,.89,6.72),(.36,.064,.95),stainless)
    for zz in (6.37,7.05):block(b,'Bench_support',(x-.68,.655,zz),(.068,.41,.068),iron)
    for zz in (6.37,6.65,6.93):block(b,'Gown_hook',(x+.86,2.20,zz),(.13,.026,.026),stainless)
    block(b,'Mat',(x,.339,7.85),(1.30,.029,.73),gasket)
    for xx in (x-.92,x+.92):
        block(b,'Bollard_foot',(xx,.348,7.96),(.23,.066,.23),iron)
        disk(b,'Accent_Bollard',(xx,.73,7.96),.066,.73,'y',safety_yellow)
        disk(b,'Bollard_cap',(xx,1.102,7.96),.067,.027,'y',gasket)
    face(b,'Control_frame','z',S+.091,-3.60,1.60,.47,.34,.093,stainless)
    face(b,'Status_screen','z',S+.146,-3.60,1.62,.343,.20,.017,gasket)
    for i in range(3):face(b,'Readout','z',S+.157,-3.67+i*.067,1.63,.032,.064+i*.017,.009,led_teal)
    dial(b,'Lobby_pressure',(-3.61,2.06,S+.17),.113)

def roof(b):
    cut=-2.91
    edge=4.8
    for z in (S,N):block(b,'Coping',(-1.8,4.79,z),(13.38,.13,.13),stainless)
    for x in (E,W):block(b,'Coping',(x,4.79,-.60),(.13,.13,13.38),stainless)
    lights=[-6.92,-3.51,-.10,3.31]
    start,end=-2.68,5.36
    cuts=[W]+[x+dx for x in lights for dx in (-.45,.45)]+[E]
    for lo,hi in zip(cuts[::2],cuts[1::2]):
        block(b,'Front_roof',((lo+hi)/2,4.70,(S+cut)/2),(hi-lo,.115,S-cut),membrane)
    for x in lights:
        for lo,hi in [(cut,start),(end,S)]:
            block(b,'Skylight_end_roof',(x,4.70,(lo+hi)/2),(.90,.115,hi-lo),membrane)
        for sign in (-1,1):
            xx=x+sign*.462
            block(b,'Skylight_bed',(xx,4.78,(start+end)/2),(.092,.17,end-start+.12),blue)
            block(b,'Extruded_glazing_cap',(xx,4.879,(start+end)/2),(.090,.037,end-start+.15),stainless)
        for z in (start,end):block(b,'Skylight_end_cap',(x,4.82,z),(.99,.14,.081),stainless)
        for j in range(6):
            dz=(end-start)/6;zz=start+(j+.5)*dz
            block(b,'Roof_light',(x,4.856,zz),(.858,.022,dz-.02),pane)
            block(b,'Thermal_break',(x,4.875,zz-dz/2),(.91,.041,.045),iron)
            for dx in (-.31,.31):block(b,'Skylight_well_channel',(x+dx,4.45,zz),(.026,.035,dz),stainless)
            block(b,'Ceiling_diffuser',(x,4.30,zz),(.86,.022,dz-.03),case)
            block(b,'Strip_reflector',(x,4.32,zz),(.17,.028,dz*.65),panel)
    # Weathering joints follow the roof sheet runs; the orange kerb flashing is visible from above.
    for x in lights:
        for sign in (-1,1):
            block(b,'Skylight_apron',(x+sign*.56,4.765,(start+end)/2),(.205,.017,end-start+.21),blue)
    for x in (-7.74,-5.22,-1.81,1.62,4.07):
        block(b,'Membrane_lap',(x,4.762,(S+cut)/2),(.029,.008,S-cut),gasket)
    block(b,'Deck_fascia',(-1.8,4.96,(N+cut)/2),(13.28,.48,cut-N+.07),panel)
    block(b,'Deck_membrane',(-1.8,5.22,(N+cut)/2),(13.30,.055,cut-N+.08),gasket)
    for z in (N,cut):
        block(b,'Deck_edge_band',(-1.8,4.97,z),(13.30,.28,.10),blue)
        block(b,'Parapet_flash',(-1.8,5.259,z),(13.32,.028,.23),blue)
    for x in (W,E):
        block(b,'Deck_edge_band',(x,4.97,(N+cut)/2),(.10,.28,cut-N),blue)
    # Non-slip route past the service-door face and from the ladder to the unit.
    for x0,x1,z0,z1 in [(W+.15,E-.16,-3.76,-3.19),(3.24,4.66,-7.03,-3.76)]:
        block(b,'Deck_walkway',((x0+x1)/2,5.26,(z0+z1)/2),(x1-x0,.042,z1-z0),iron)
        if b.lod!='far':
            count=round((x1-x0)/.15)
            for i in range(count):
                xx=x0+(i+.5)*(x1-x0)/count
                block(b,'Grating_tread',(xx,5.285,(z0+z1)/2),(.025,.010,z1-z0-.02),stainless)
    # Guard openings coincide with the ladder landing and the duct crossing; the latter has a contiguous kerb.
    for a,z1,c,z2 in [(W+.07,N+.07,E-.08,N+.07),(W+.07,N+.07,W+.07,cut-.09),(W+.07,cut-.09,E-.08,cut-.09),
                        (E-.08,N+.07,E-.08,-3.89),(E-.08,-3.07,E-.08,cut-.09)]:
        if math.hypot(c-a,z2-z1)<.18:continue
        handrail(b,'Deck_guard',[(a,z1),(c,z2)],5.27,height=.95,m=safety_yellow,post_spacing=1.55)

def transfer(b,sign):
    wall_x,z=(E,-2) if sign==1 else (W,-4)
    name='East' if sign==1 else 'West'
    pos=wall_x+sign*.116
    rim(b,name+'_transfer_liner','x',wall_x,z,1.235,1.08,1.0,.061,.34,stainless)
    face(b,name+'_sealed_inner','x',wall_x-sign*.18,z,1.23,.94,.84,.043,case)
    for side in (-1,1):
        face(b,name+'_slide_guide','x',pos,z+side*.496,1.64,.041,1.74,.085,iron)
    face(b,name+'_magnetic_lock','x',pos,z,2.55,1.07,.151,.105,case)
    def leaf():
        face(b,name+'_hatch','x',pos,z,1.263,.94,.872,.036,stainless)
        rim(b,name+'_porthole','x',pos+sign*.034,z,1.31,.56,.33,.034,.041,gasket)
        face(b,name+'_inspection_lens','x',pos+sign*.06,z,1.31,.493,.266,.016,pane)
    # Both outer doors slide up relative to the building. The two inner leaves stay closed.
    moving(b,'HatchDoors',(0,0,0),leaf)
    face(b,name+'_indicator','x',pos,z+.64,1.50,.16,.36,.075,gasket)
    disk(b,'Accent_Interlock',(pos+sign*.052,1.59,z+.64),.045,.027,'x',beacon_green)
    if sign<0:return
    lo=wall_x+.19;hi=port_back('parts_out')[0]
    for dz in (-.37,.37):
        block(b,'Roller_side',((lo+hi)/2,.70,z+dz),(hi-lo,.129,.07),stainless)
        for xx in (lo+.20,(lo+hi)/2,hi-.18):
            block(b,'Conveyor_leg',(xx,.52,z+dz),(.065,.40,.071),iron)
            block(b,'Levelling_plate',(xx,.335,z+dz),(.14,.035,.14),stainless)
    count=round((hi-lo)/.14)
    for i in range(count):
        xx=lo+(i+.5)*(hi-lo)/count
        disk(b,'Discharge_roller',(xx,.757,z),.043,.668,'z',stainless)
    face(b,'Pressure_panel','x',wall_x+.087,z,2.88,.48,.48,.074,stainless)
    gauge(b,'Transfer_pressure',(wall_x+.154,2.88,z),'x',.164,stem=.076,m=gasket,face=panel)
    for side in (-1,1):
        if b.lod=='near':
            for j in range(4):
                ang=side*math.radians(18+j*27)
                yy,zz=math.cos(ang),math.sin(ang)
                b.beam('Gauge_tick',(wall_x+.197,2.88+.095*yy,z+.095*zz),(wall_x+.197,2.88+.122*yy,z+.122*zz),.007,gasket)
    for i,zz in enumerate((z+.54,z+.64)):
        top=3.16+i*.07
        px=z-.06+i*.11
        pipe(b,'Instrument_run',[(wall_x+.107,1.48,zz),(wall_x+.107,top,zz),(wall_x+.107,top,px),(wall_x+.107,3.05,px)],.016,iron,bend=.043)
    pipe(b,'Hatch_conduit',[(wall_x+.13,1.52,z+.74),(wall_x+.13,2.94,z+.74),(wall_x+.13,2.94,z-.42),(wall_x+.13,2.43,z-.42)],.024,stainless,bend=.09)

def plant(b):
    # The north half of the roof supports the 5.4 m casing; filter doors face the service walkway.
    x0,x1=-4.10,AHU_END;z0,z1=-6.10,-3.90
    for xx in (-3.83,-1.40,1.01):
        for zz in (-5.92,-4.08):
            block(b,'Plinth_shoe',(xx,5.271,zz),(.34,.07,.34),stainless)
            disk(b,'AHU_isolator',(xx,5.396,zz),.091,.18,'y',gasket)
    for zz in (-5.98,-4.02):
        block(b,'AHU_base_channel',(-1.40,5.52,zz),(5.55,.14,.107),iron)
    block(b,'Hero_AHU_floor',(-1.4,5.59,-5.),(5.40,.055,2.20),case)
    for zz in (z0+.018,z1-.018):
        block(b,'Hero_AHU_skin',(-1.4,6.40,zz),(5.4,1.67,.036),case)
    block(b,'West_fan_wall',(x0,6.40,-5.0),(.06,1.67,2.20),case)
    # Four pieces around an actual clear aperture on the east cabinet face.
    for lo,hi in [(z0,DUCT_Z-.35),(DUCT_Z+.35,z1)]:
        face(b,'East_intake_wall','x',x1-.018,(lo+hi)/2,6.40,hi-lo,1.67,.036,case)
    for lo,hi in [(5.565,DUCT_Y-.27),(DUCT_Y+.27,7.235)]:
        face(b,'East_intake_wall','x',x1-.018,DUCT_Z,(lo+hi)/2,.70,hi-lo,.036,case)
    annulus(b,'Impeller_case',(-4.118,6.41,-5.0),'x',.47,.58,.15,stainless)
    # A continuous acoustic lining chamber occupies the upper part of the packaged handler.
    block(b,'Hero_AHU_top_plenum',(-1.40,7.435,-5.),(5.40,.40,2.20),case,.023)
    block(b,'Hero_AHU_cap',(-1.40,7.658,-5.),(5.50,.068,2.27),stainless,.015)
    for zz in (-6.112,-3.888):block(b,'Plenum_gasket',(-1.4,7.245,zz),(5.39,.030,.026),gasket)
    for i in range(5):
        xx=x0+(i+.5)*(x1-x0)/5
        for sign in (-1,1):
            zz=z1+.018 if sign==1 else z0-.018
            rim(b,'Cabinet_seal','z',zz,xx,6.40,1.031,1.55,.023,.036,gasket)
            face(b,'Service_door','z',zz+sign*.018,xx,6.4,.982,1.49,.04,case,.018)
            for yy in (5.92,6.90):
                disk(b,'Service_hinge',(xx-.423,yy,zz+sign*.057),.027,.125,'y',iron,10)
                face(b,'Cam_lock','z',zz+sign*.062,xx+.393,yy,.056,.13,.038,stainless)
                screw(b,'Casing_rivet','z',zz+sign*.045,xx-.427,yy+.15)
            face(b,'Service_plate','z',zz+sign*.044,xx-.05,6.02,.182,.073,.012,stainless)
        block(b,'Cap_seam',(xx-.54,7.703,-5.0),(.035,.014,2.25),iron)
    # Access panel seams and heat-exchanger fin packs remain readable at the end of the service aisle.
    for xx in (-3.04,-1.96,-.88,.20):
        block(b,'Cap_drip_fold',(xx,7.65,-3.87),(.055,.057,.105),iron)
    for xx in (-3.77,.98):
        for zz in (-5.91,-4.07):
            annulus(b,'Lifting_eye',(xx,7.715,zz),'z',.041,.066,.037,iron,n=lod_pick(b,28,16,10))
    face(b,'Gauge_console','z',-3.817,-1.39,6.73,1.20,.43,.075,stainless)
    for xx in (-1.76,-1.40,-1.04):dial(b,'Filter_meter',(xx,6.75,-3.755),.121)
    for xx in (-2.07,-.77):
        pipe(b,'Coil_header',[(xx,5.26,-4.12),(xx,5.44,-4.12),(xx,5.44,-3.80),(xx,6.06,-3.80),(xx,6.06,-3.91)],.038,stainless,bend=.06)
        disk(b,'Coil_union',(xx,5.80,-3.80),.062,.080,'y',iron)
    grille(b,'Motor_vent','z',-3.851,.73,6.01,.52,.39,case)
    face(b,'Accent_Monitor','z',-3.837,-3.56,6.52,.53,.32,.06,gasket)
    face(b,'Accent_Panel_status','z',-3.797,-3.56,6.52,.43,.22,.019,led_teal)
    block(b,'Supply_drop',(-3.23,5.41,-5.02),(.91,.39,1.08),stainless)
    block(b,'Plenum_curb',(-3.23,5.259,-5.02),(1.06,.076,1.23),iron)
    # Supply fan viewed through a screened inspection port at the west end.
    center=(-4.155,6.41,-5.0)
    disk(b,'Supply_scroll',(-4.112,6.41,-5.),.47,.021,'x',gasket)
    def supply_fan():
        disk(b,'Supply_hub',center,.107,.14,'x',iron)
        for j in range(9):
            a=j*math.tau/9
            b.beam('Supply_impeller',center,(center[0],center[1]+.444*math.sin(a),center[2]+.444*math.cos(a)),.064,case)
    moving(b,'SupplyFan',center,supply_fan)
    for r in (.20,.34,.492):
        annulus(b,'Supply_screen',(-4.257,6.41,-5.),'x',r-.013,r,.027,gasket,n=lod_pick(b,40,28,14))
    for a in range(4):
        an=a*math.pi/4
        b.beam('Fan_guard_bar',(-4.268,6.41-.49*math.sin(an),-5.-.49*math.cos(an)),(-4.268,6.41+.49*math.sin(an),-5.+.49*math.cos(an)),.018,stainless)
    # Smaller pressurisation blower occupies a separate front-side outlet on the east end.
    c=(1.98,6.01,-4.08)
    block(b,'Blower_discharge',(1.52,6.02,-4.23),(.45,.37,.42),case)
    rim(b,'Blower_flange','x',1.33,-4.23,6.02,.52,.49,.041,.067,iron)
    disk(b,'Hero_AHU_pressurisation_scroll',(c[0],c[1],c[2]-.12),.48,.43,'z',case,48)
    disk(b,'Blower_backplate',(c[0],c[1],c[2]+.088),.467,.035,'z',gasket,40)
    fan=(c[0],c[1],c[2]+.122)
    def booster():
        disk(b,'Pressurisation_hub',fan,.108,.057,'z',iron)
        for j in range(10):
            a=j*math.tau/10
            b.beam('Pressed_vane',(fan[0]+.08*math.cos(a),fan[1]+.08*math.sin(a),fan[2]),(fan[0]+.385*math.cos(a+.3),fan[1]+.385*math.sin(a+.3),fan[2]),.062,stainless)
    moving(b,'PressurisationFan',fan,booster)
    for r in (.17,.26,.35,.428):
        annulus(b,'Blower_guard',(fan[0],fan[1],fan[2]+.052),'z',r-.014,r,.026,iron,n=lod_pick(b,42,28,14))
    for xx in (1.73,2.23):block(b,'Blower_saddle',(xx,5.46,-4.19),(.091,.42,.51),iron)

def duct(b):
    # Continuous rectangular skin from the square transition at the east port to the rooftop inlet sleeve.
    back=port_back('air_in')
    start_x=back[0]-.43
    path=rounded_path([(start_x,back[1],back[2]),(5.49,1.05,back[2]),(5.49,DUCT_Y,back[2]),
                       (4.38,DUCT_Y,back[2]),(2.70,DUCT_Y,DUCT_Z),(AHU_END+.18,DUCT_Y,DUCT_Z)],.65,lod_pick(b,12,7,4))
    centres=list(map(Vector,path))
    points=[];rings=[];side=Vector((0,0,-1))
    for j,p in enumerate(centres):
        tangent=(centres[min(j+1,len(centres)-1)]-centres[max(0,j-1)]).normalized()
        lateral=tangent.cross(Vector((0,1,0)))
        if lateral.length>.00001:side=lateral.normalized()
        up=side.cross(tangent).normalized()
        ring=[tuple(p+up*dy+side*dz) for dy,dz in ((-.27,-.35),(.27,-.35),(.27,.35),(-.27,.35))]
        rings.append(ring);points.extend(ring)
    faces=[(4*j+i,4*j+(i+1)%4,4*(j+1)+(i+1)%4,4*(j+1)+i) for j in range(len(path)-1) for i in range(4)]
    surface(b,'East_makeup_duct',points,faces,stainless,False)
    for j in [0,len(rings)//4,len(rings)//2,3*len(rings)//4,len(rings)-1]:
        for k in range(4):
            b.beam('Duct_folded_seam',rings[j][k],rings[j][(k+1)%4],.028,iron)
    # Radial correspondence keeps the loft free of crossed faces; both ends remain open.
    ring0=[];ring1=[]
    for i in range(24):
        a=i*math.tau/24
        yy,zz=math.cos(a),math.sin(a)
        t=1/max(abs(yy),abs(zz))
        ring0.append((back[0],back[1]+.145*yy,back[2]+.145*zz))
        ring1.append((start_x,back[1]+.27*t*yy,back[2]+.35*t*zz))
    surface(b,'Intake_transition',ring0+ring1,[(i,(i+1)%24,24+(i+1)%24,24+i) for i in range(24)],stainless,False)
    for y in (2.06,3.86):
        for dz in (-.39,.39):
            block(b,'Riser_wall_shoe',(E+.079,y,back[2]+dz),(.05,.20,.14),iron)
            block(b,'Riser_standoff',((E+5.49)/2,y,back[2]+dz),(5.49-E,.055,.038),iron)
        for dx in (-.287,.287):
            block(b,'Riser_strap',(5.49+dx,y,back[2]),(.032,.046,.784),iron)
        for dz in (-.375,.375):
            block(b,'Riser_band',(5.49,y,back[2]+dz),(.602,.046,.031),stainless)
    for x in (1.98,):
        rim(b,'Roof_duct_joint','x',x,DUCT_Z,DUCT_Y,.752,.595,.028,.052,stainless)
    for xx,rack_z in ((2.18,DUCT_Z),(4.37,-5.97)):
        for dz in (-.39,.39):
            block(b,'Rack_foot',(xx,5.29,rack_z+dz),(.16,.058,.14),iron)
            block(b,'Trunk_rack',(xx,(5.32+DUCT_Y-.30)/2,rack_z+dz),(.054,DUCT_Y-.30-5.32,.052),stainless)
        block(b,'Support_crossbar',(xx,DUCT_Y-.295,rack_z),(.072,.05,.85),iron)
    for xx,mat in [(AHU_END+.010,iron),(AHU_END+.172,stainless)]:
        rim(b,'Inlet_flange','x',xx,DUCT_Z,DUCT_Y,.84,.68,.065,.045,mat)
        for dy in (-.305,.305):
            for dz in (-.38,0,.38):screw(b,'Intake_flange_bolt','x',xx+.033,DUCT_Z+dz,DUCT_Y+dy)
    rim(b,'Intake_sleeve','x',AHU_END+.09,DUCT_Z,DUCT_Y,.75,.59,.025,.18,gasket)
    # The make-up damper pivots inside the intake bay; a linked external indicator sits above it.
    pivot=(AHU_END-.19,DUCT_Y,DUCT_Z)
    def damper_blade():
        block(b,'Makeup_blade',pivot,(.018,.485,.633),case)
        disk(b,'Makeup_spindle',pivot,.017,.57,'y',iron)
    moving(b,'MakeUpDampers',pivot,damper_blade)
    # Mount and access at the low end of the duct.
    for xx,zz in [(7.85,-6.),(6.51,-6.)]:
        for dz in (-.30,.30):
            block(b,'Intake_foot',(xx,.341,zz+dz),(.14,.046,.14),stainless)
            block(b,'Intake_leg',(xx,.549,zz+dz),(.059,.39,.059),iron)
        block(b,'Intake_bearer',(xx,.756,zz),(.072,.05,.72),iron)

def return_plenum(b):
    # Recirculated air comes up through a second curb and a lined silencer at the north-west corner.
    block(b,'Return_curb',(-5.97,5.34,-6.18),(1.50,.22,1.02),iron)
    block(b,'Return_attenuator',(-5.97,6.15,-6.18),(2.24,1.42,1.30),case,.032)
    block(b,'Silencer_cap',(-5.97,6.89,-6.18),(2.31,.064,1.35),stainless,.016)
    for xx in (-6.51,-5.43):
        rim(b,'Silencer_inspection_door','z',-5.51,xx,6.15,1.02,1.27,.026,.046,stainless)
        face(b,'Access_latch','z',-5.47,xx+.37,6.15,.06,.17,.041,iron)
    # The outlet crosses the rear service strip and turns squarely into the north return port.
    block(b,'Return_outlet',(-4.29,6.32,-6.52),(1.12,.49,.44),stainless)
    block(b,'Box_elbow',(-3.57,6.32,-6.52),(.32,.49,.44),stainless)
    block(b,'Return_inlet',(-3.57,6.32,-6.20),(.32,.49,.21),stainless)
    rim(b,'Return_flange','z',-6.115,-3.57,6.32,.42,.59,.042,.048,iron)
    for xx in (-4.81,-4.13):
        rim(b,'Silencer_joint','x',xx,-6.52,6.32,.50,.55,.031,.043,iron)
    grille(b,'Silencer_service_louvre','x',-4.824,-5.90,6.22,.49,.73,case)

def relief(b):
    x,z=3.66,-4.62
    # Separate relief run from the back of the handler into the base of the weather-capped riser.
    pipe(b,'Relief_branch',[(.42,5.91,-6.10),(.42,5.91,-6.63),(x,5.91,-6.63),(x,5.91,z-.24)],.153,stainless,bend=.17,sides=24)
    flange(b,'Relief_takeoff',(.42,5.91,-6.115),'z',.202,.041,8,iron)
    for xx in (1.10,2.58):
        disk(b,'Relief_line_clip',(xx,5.91,-6.63),.168,.041,'x',iron)
        block(b,'Clip_leg',(xx,5.50,-6.63),(.046,.45,.046),iron)
    disk(b,'Stack_foot',(x,5.30,z),.41,.09,'y',iron)
    disk(b,'Relief_riser',(x,6.37,z),.255,2.16,'y',stainless,48)
    for y in (5.43,6.03,6.75,7.35):
        flange(b,'Stack_union',(x,y,z),'y',.289,.043,8,stainless)
    for zz in (z-.37,z+.39):
        b.beam('Stack_stay',(x-.92,5.28,zz),(x-.20,7.02,z),.035,iron)
    for j in range(4):
        disk(b,'Weather_louvre',(x,7.42+j*.069,z),.34,.031,'y',iron)
    verts=[(x+.47*math.cos(i*math.tau/32),7.68,z+.47*math.sin(i*math.tau/32)) for i in range(32)]+[(x,7.80,z)]
    surface(b,'Weather_cowl',verts,[(i,(i+1)%32,32) for i in range(32)],stainless,True)
    # Relief leaves are coaxial on a common north parapet spindle.
    pin=(-4.60,5.045,N-.125)
    for xx in (-6.26,-4.60,-2.94):
        rim(b,'Relief_frame','z',N-.089,xx,4.93,.92,.31,.03,.067,iron)
    def flaps():
        for xx in (-6.26,-4.60,-2.94):
            face(b,'Relief_leaf','z',pin[2],xx,4.927,.84,.232,.025,case)
            b.beam('Damper_lever',(xx+.33,pin[1],pin[2]),(xx+.33,pin[1]+.067,pin[2]-.10),.024,iron)
    moving(b,'ReliefDampers',pin,flaps)

def access(b):
    # Ladder faces the climb. It lands on the south side of the duct, straight onto the service aisle.
    x,z=5.15,-3.48
    block(b,'Landing_lip',(4.99,5.25,z),(.45,.075,.82),iron)
    for zz in (z-.34,z+.34):
        block(b,'Ladder_extension',(x,3.35,zz),(.052,6.03,.052),safety_yellow)
        for y in (.40,2.28,4.52):
            block(b,'Ladder_strut',((x+E)/2,y,zz),(x-E,.053,.045),iron)
        pipe(b,'Landing_grip',[(x,6.37,zz),(x,6.44,zz),(4.85,6.44,zz),(4.85,6.21,zz)],.024,safety_yellow,bend=.065)
    for j in range(17):disk(b,'Ladder_rung',(x,.53+j*.293,z),.018,.64,'z',iron,12)
    for yy in (2.29,3.07,3.85,4.63,5.41):
        pts=[(x+.405*math.sin(i*math.pi/12),yy,z+.35*math.cos(i*math.pi/12)) for i in range(13)]
        lean_tube(b,'Cage_hoop',pts,.023,8,safety_yellow)
    for i in (2,6,10):
        xx=x+.405*math.sin(i*math.pi/12);zz=z+.35*math.cos(i*math.pi/12)
        block(b,'Cage_vertical',(xx,3.85,zz),(.029,3.15,.029),safety_yellow)

def build(b):
    slab(b)
    shell(b)
    entry(b)
    roof(b)
    transfer(b,-1)
    transfer(b,1)
    plant(b)
    return_plenum(b)
    duct(b)
    relief(b)
    access(b)

export_candidate(build,port_markers())
