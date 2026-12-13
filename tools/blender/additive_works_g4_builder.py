"""TL5 electron-beam additive works. Coordinates are east, up and south in metres."""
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


vx,vz=-2.02,-.08
tx,tz=2.12,-1.03
arm_x,arm_z=.13,.48
rake_z=-.75
sieve_y=2.60

def ring(b,name,at,axis,inside,outside,depth,m=satin):
    return annulus(b,name,at,axis,inside,outside,depth,m,n=lod_pick(b,64,40,32))

def open_shell(b,name,center,profile,axis,material):
    x,y,z=center
    count=lod_pick(b,64,40,32)
    vertices=[]
    for pos,r in profile:
        for i in range(count):
            a=i*math.tau/count
            u,v=r*math.cos(a),r*math.sin(a)
            vertices.append((x+u,y+pos,z+v) if axis=='y' else (x+u,y+v,z+pos))
    faces=[(j*count+i,j*count+(i+1)%count,((j+1)%len(profile))*count+(i+1)%count,((j+1)%len(profile))*count+i)
           for j in range(len(profile)) for i in range(count)]
    return surface(b,name,vertices,faces,material,False)

def cut(b,ob,center,r,length,axis):
    tool=b.cyl('Opening_cutter',center,r,length,alloy,axis=axis,n=lod_pick(b,64,40,32))
    mod=ob.modifiers.new('Machined opening','BOOLEAN')
    mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=tool
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)

def bolted(b,name,at,axis,inner,outer,depth,mat=satin,number=10):
    ring(b,name,at,axis,inner,outer,depth,mat)
    if b.lod=='far':return
    x,y,z=at
    for j in range(number):
        a=j*math.tau/number
        u=(outer-.029)*math.cos(a);v=(outer-.029)*math.sin(a)
        loc={'x':(x+depth*.54,y+u,z+v),'y':(x+u,y+depth*.54,z+v),'z':(x+u,y+v,z+depth*.54)}[axis]
        cyl(b,name+'_nut',loc,.018 if outer<.4 else .030,.035,axis,machined,12)

def route(b,name,points,r,material=satin,bend=.115):
    pipe(b,name,points,r,material,bend=bend,sides=lod_pick(b,24,16,10))

def collar(b,name,start,end,r,material=machined):
    shaft(b,name,start,end,r,material)

def stair(b,name,x,z0,z1,y0,y1,w,steps):
    # Treads ascend in the direction of travel. Both handrails stay outside the opening at the landing.
    dz=(z1-z0)/steps;dy=(y1-y0)/steps
    for i in range(steps):
        z=z0+(i+.5)*dz;y=y0+(i+1)*dy
        panel(b,name+'_tread',(x,y-.035,z),(w,.07,abs(dz)+.02),alloy,.007)
        panel(b,name+'_nosing',(x,y+.002,z-dz*.47),(w,.018,.026),machined,0)
    for side in (-1,1):
        xx=x+side*(w/2-.028)
        b.beam(name+'_stringer',(xx,y0+.019,z0),(xx,y1-.034,z1),.081,satin)
        for t in (0,.5,1):
            zz=z0+t*(z1-z0);y=y0+t*(y1-y0)
            shaft(b,name+'_newel',(xx,y+.023,zz),(xx,y+.82,zz),.024,safety_yellow)
        for h in (.46,.82):
            shaft(b,name+'_rail',(xx,y0+h,z0),(xx,y1+h,z1),.022,safety_yellow)

def roller_table(b,name,x0,x1):
    for zz in (-.35,.35):
        panel(b,name+'_rail',((x0+x1)/2,.685,zz),(x1-x0,.14,.073),blue)
        for xx in (x0+.065,x1-.065):
            panel(b,name+'_leg',(xx,.46,zz),(.073,.47,.073),satin)
            panel(b,name+'_pad',(xx,.229,zz),(.16,.04,.16),alloy)
    n=lod_pick(b,7,5,3)
    for i in range(n):
        xx=x0+(i+.5)*(x1-x0)/n
        cyl(b,name+'_roller',(xx,.75,0),.05,.65,'z',machined)
        if b.lod=='near':cyl(b,name+'_axle',(xx,.75,.397),.027,.032,'z',alloy,12)

def floor(b):
    panel(b,'Concrete_plinth',(0,.096,0),(7.98,.192,5.98),concrete,.036)
    for i in range(4):
        for j in range(3):
            panel(b,'Floor_joint',(i*2-3,.201,j*2-2),(1.988,.018,1.986),concrete,.003)
    for p in SPEC['ports']:port_fitting(b,p,own_body=p['transport_class']=='palletized')
    roller_table(b,'Powder_infeed',-3.96,-3.22);roller_table(b,'Finished_outfeed',3.11,3.96)
    for xx in (-2.91,-1.17):
        for zz in (-.88,.71):
            panel(b,'Anchor_plate',(xx,.251,zz),(.39,.073,.36),satin)
            cyl(b,'Inertia_isolator',(xx,.365,zz),.130,.166,mat=alloy)
            for off in (-.138,.138):
                cyl(b,'Anchor_nut',(xx+off,.30,zz),.030,.046,mat=machined,n=12)
    panel(b,'Hero_Inertia_block',(vx,.59,vz),(2.44,.29,2.23),concrete,.048)
    for xx in (vx-.72,vx+.72):
        for zz in (vz-.66,vz+.66):
            panel(b,'Vessel_stool',(xx,.985,zz),(.16,.51,.16),alloy)
            panel(b,'Stool_sole',(xx,.759,zz),(.33,.047,.31),machined)
    platform(b,'Hatch_catwalk',-3.14,-.97,.98,1.72,1.16,alloy)
    for xx in (-3.0,-1.08):
        panel(b,'Catwalk_leg',(xx,.69,1.58),(.085,.94,.085),satin)
    handrail(b,'Hatch_guard',[(-3.12,1.69),(-3.12,1.01)],1.16,.79,safety_yellow)
    handrail(b,'Hatch_guard',[(-.99,1.01),(-.99,1.69),(-1.98,1.69)],1.16,.79,safety_yellow)
    stair(b,'Hatch_stairs',-2.52,2.89,1.71,.21,1.16,.71,5)

def chamber(b):
    # Real pressure shell and door opening; the mechanism is visible through the front sight glass.
    body=open_shell(b,'Hero_Vacuum_barrel',(vx,0,vz),[(1.20,.77),(1.31,.98),(1.57,1.075),(2.18,1.075),(2.84,1.075),(3.08,.96),(3.08,.89),(2.84,.99),(1.58,.99),(1.30,.74)],'y',satin)
    body.data.materials.append(blue)
    for poly in body.data.polygons:
        if poly.center.z>2.18:
            poly.material_index=len(body.data.materials)-1
    cut(b,body,(vx,2.13,vz+.99),.660,.86,'z')
    cut(b,body,(vx,2.08,vz-1.01),.209,.59,'z')
    cut(b,body,(vx+.99,2.10,vz-.08),.208,.75,'x')
    for yy,r in ((1.42,1.018),(2.90,1.057)):
        ring(b,'Jacket_weld',(vx,yy,vz),'y',r-.041,r+.025,.061,machined)
    open_shell(b,'Hero_Painted_dished_head',(vx,0,vz),[(3.025,.978),(3.16,.949),(3.29,.79),(3.40,.45),(3.422,.22),(3.37,.20),(3.285,.74),(3.00,.90)],'y',blue)
    bolted(b,'Closure_flange',(vx,3.045,vz),'y',.921,1.035,.092,alloy,18)
    for k in range(4):
        a=k*math.pi/2+math.pi/4
        xx=vx+.79*math.cos(a);zz=vz+.79*math.sin(a)
        ring(b,'Dished_head_lifting_eye',(xx,3.30,zz),'z',.042,.084,.047,machined)
    bolted(b,'Door_weld_neck',(vx,2.13,vz+.955),'z',.635,.758,.208,alloy,14)
    open_shell(b,'Front_pressure_door',(vx,2.13,vz),[(.999,.717),(1.096,.738),(1.175,.66),(1.206,.29),(1.205,.191),(1.112,.191),(1.087,.52),(1.00,.628)],'z',satin)
    ring(b,'Viewport_gasket',(vx,2.13,vz+1.213),'z',.171,.236,.060,alloy)
    cyl(b,'Leaded_viewport',(vx,2.13,vz+1.220),.177,.023,'z',pane)
    panel(b,'Door_maker_plate',(vx-.31,1.87,vz+1.171),(.199,.067,.020),alloy)
    face=panel(b,'Viewport_escutcheon',(vx,2.13,vz+1.236),(.57,.49,.068),machined,.035)
    cut(b,face,(vx,2.13,vz+1.236),.164,.30,'z')
    studs(b,'Viewport_stud',vx,2.13,vz+1.283,.476,.403)
    for sign in (-1,1):
        panel(b,'Door_mounting_shoe',(vx+sign*.299,2.13,vz+1.146),(.064,.25,.080),machined)
        shaft(b,'Sightglass_guard',(vx+sign*.299,2.004,vz+1.184),(vx+sign*.299,2.256,vz+1.184),.019,alloy)
    for i in range(8):
        a=i*math.tau/8+.13;dx=math.cos(a);dy=math.sin(a)
        shaft(b,'Door_swing_bolt',(vx+dx*.738,2.13+dy*.738,vz+.936),(vx+dx*.70,2.13+dy*.70,vz+1.184),.032,machined)
        shaft(b,'Cam_lock_handle',(vx+dx*.70,2.13+dy*.70,vz+1.183),(vx+dx*.53-dy*.028,2.13+dy*.53+dx*.028,vz+1.198),.025,alloy)
        cyl(b,'Closure_dog',(vx+dx*.70,2.13+dy*.70,vz+1.154),.058,.048,'z',alloy,n=12)
    panel(b,'Door_hinge_spine',(vx-.797,2.14,vz+.995),(.16,.78,.12),alloy)
    for yy in (1.86,2.42):
        panel(b,'Hinge_leaf',(vx-.68,yy,vz+1.02),(.22,.094,.12),alloy)
        cyl(b,'Hinge_barrel',(vx-.775,yy,vz+1.02),.068,.23,mat=machined)
    bolted(b,'Transfer_side_hatch',(vx+1.074,2.10,vz-.08),'x',.160,.266,.13,machined)
    cyl(b,'Transfer_hatch_shutter',(vx+1.102,2.10,vz-.08),.180,.085,'x',alloy)
    # External bed ring and open sleeve allow the build column to descend under the rake.
    ring(b,'Bed_rim',(vx,2.09,vz),'y',.352,.75,.081,alloy)
    ring(b,'Build_well',(vx,1.78,vz),'y',.349,.374,.59,satin)
    cyl(b,'Rake_pivot_seat',(vx,2.355,rake_z),.104,.052,mat=alloy)
    for side in (-1,1):
        x=vx+side*.52
        vessel(b,'Doser_hopper',x,-.52,[(2.44,.058),(2.61,.152),(2.86,.152),(2.90,.173)],satin)
    vessel(b,'Hero_Beam_column',vx,vz,[(3.40,.24),(3.53,.28),(3.65,.20),(4.25,.19),(4.30,.23),(4.55,.23),(4.59,.16),(5.22,.16),(5.28,.11),(5.65,.11),(5.70,.085)],satin)
    vessel(b,'Hero_Column_focus_head',vx,vz,[(5.67,.082),(5.72,.134),(5.82,.145),(5.92,.103),(6.12,.105),(6.19,.142),(6.29,.142),(6.33,.075)],machined)
    bolted(b,'Focus_head_flange',(vx,5.78,vz),'y',.094,.16,.041,alloy,8)
    for yy,rr in ((3.51,.295),(3.75,.217),(4.29,.253),(4.55,.246),(5.22,.198),(5.55,.139)):
        bolted(b,'Lens_flange',(vx,yy,vz),'y',rr-.085,rr,.053,alloy,8)
    for i in range(lod_pick(b,10,6,4)):
        yy=3.85+i*.34/(lod_pick(b,10,6,4)-1)
        cyl(b,'Ceramic_insulator',(vx,yy,vz),.224,.025,mat=refractory)
    ring(b,'Accent_Column_alignment',(vx,4.34,vz),'y',.207,.238,.036,led_teal)
    panel(b,'Emitter_terminal',(vx-.169,5.12,vz),(.142,.240,.157),alloy)

def rake(b):
    before=set(b.col.objects)
    cyl(b,'Rake_pivot',(vx,2.295,rake_z),.075,.065,mat=machined)
    panel(b,'Rake_carrier',(vx,2.244,rake_z+.34),(.094,.071,.73),satin)
    panel(b,'Rake_blade',(vx,2.188,rake_z+.66),(.536,.108,.041),copper)

    # Park clear of the raised part. Its working stroke crosses the bed once the build plate lowers.
    from mathutils import Matrix
    pivot=Vector((vx,-rake_z,2.244))
    park=Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-65),4,'Z') @ Matrix.Translation(-pivot)
    bpy.context.view_layer.update()
    for ob in set(b.col.objects)-before:
        ob.matrix_world=park @ ob.matrix_world

def build_column(b):
    cyl(b,'Build_table',(vx,2.086,vz),.318,.078,mat=machined)
    cyl(b,'Build_ram',(vx,1.83,vz),.084,.45,mat=alloy)
    for i in range(5):
        ring(b,'Sintered_lug',(vx,2.146+i*.041,vz),'y',.085,.195-i*.015,.047,ember if i==4 else brown)

def tower(b):
    for x in (1.33,2.91):
        for z in (-1.80,-.26):
            panel(b,'Tower_sole',(x,.25,z),(.32,.082,.30),alloy)
            i_beam(b,'Tower_standard',(x,.28,z),(x,6.50,z),.132,.14,alloy)
            if b.lod!='far':
                for dx in (-.104,.104):
                    cyl(b,'Tower_hold_down',(x+dx,.306,z),.026,.041,mat=machined,n=12)
    for yy in (1.84,3.64,6.41):
        for x in (1.33,2.91):
            i_beam(b,'Tower_ledger',(x,yy,-1.82),(x,yy,-.25),.12,.12,satin)
        for z in (-1.80,-.26):
            i_beam(b,'Tower_transom',(1.30,yy,z),(2.94,yy,z),.12,.12,satin)
    for low,high in ((.4,1.76),(1.91,3.55),(3.89,6.30)):
        for x in (1.33,2.91):
            for z0,z1 in ((-1.76,-.31),(-.31,-1.76)):
                b.beam('Tower_diagonal',(x,low,z0),(x,high,z1),.065,alloy)
        b.beam('Rear_tower_brace',(1.35,low,-1.79),(2.89,high,-1.79),.066,alloy)
        b.beam('Rear_tower_brace',(2.89,low,-1.79),(1.35,high,-1.79),.066,alloy)
    # Three recovery stages on the tower axis, with compliant seals to either side of the vibrating deck.
    vessel(b,'Return_hopper',tx,tz,[(.89,.077),(1.12,.106),(1.71,.41),(2.10,.41),(2.16,.28),(2.22,.127)],satin)
    cyl(b,'Return_meter_housing',(tx,1.925,tz),.416,.245,mat=blue)
    for yy,r in ((1.71,.43),(2.09,.43),(.94,.12)):
        ring(b,'Discharge_clamp',(tx,yy,tz),'y',r-.055,r,.055,machined)
    vessel(b,'Cyclone_underflow',tx,tz,[(3.01,.13),(3.16,.15),(3.53,.29),(3.72,.29),(3.79,.16),(4.07,.13)],satin)
    vessel(b,'Recovery_cyclone',tx,tz,[(4.04,.13),(4.17,.18),(5.50,.59),(6.55,.59),(6.68,.52),(6.73,.32)],satin)
    cyl(b,'Painted_collector_head',(tx,6.21,tz),.61,.87,mat=blue)
    for yy,rr in ((4.11,.201),(5.52,.612),(6.22,.617),(6.62,.625)):
        bolted(b,'Cyclone_split_flange',(tx,yy,tz),'y',rr-.071,rr,.046,alloy,12)
    vessel(b,'Filter_vent',tx,tz,[(6.72,.28),(6.86,.32),(7.48,.32),(7.59,.179),(8.20,.179),(8.23,.206)],satin)
    cyl(b,'Filter_weather_jacket',(tx,7.205,tz),.329,.51,mat=blue)
    for y in (7.03,7.39):ring(b,'Filter_band',(tx,y,tz),'y',.305,.344,.044,alloy)
    for dx in (-.11,.11):
        panel(b,'Vent_cowl_stay',(tx+dx,8.30,tz),(.028,.20,.052),alloy)
    vessel(b,'Vent_cowl',tx,tz,[(8.365,.304),(8.395,.31),(8.53,.048)],machined)
    for yy,r,h in ((2.294,.094,.182),(2.921,.094,.210)):
        ring(b,'Sieve_flexible_seal',(tx,yy,tz),'y',r,r+.037,h,cable_black)
        for dy in (-.055,0,.055):
            ring(b,'Cuff_rib',(tx,yy+dy,tz),'y',r+.01,r+.052,.018,alloy)
    for dx in (-.31,.31):
        for dz in (-.28,.28):
            panel(b,'Spring_mount',(tx+dx,2.31,tz+dz),(.13,.065,.13),satin)
            cyl(b,'Sieve_elastomer',(tx+dx,2.391,tz+dz),.056,.13,mat=alloy)
        panel(b,'Sieve_cross_support',(tx+dx,2.231,tz),(.10,.092,1.48),alloy)
        for zz in (-1.74,-.31):
            panel(b,'Sieve_support_tab',(tx+dx,2.06,zz),(.081,.30,.077),satin)
    # Stairs land on a perimeter walkway; there is no deck through the cyclone or its connections.
    stair(b,'Tower_lower_stair',3.27,2.88,1.02,.21,1.62,.67,8)
    platform(b,'Tower_mid_landing',2.91,3.64,.47,1.03,1.62,alloy)
    handrail(b,'Landing_outer',[(3.61,1.04),(3.61,.47)],1.62,.82,safety_yellow)
    stair(b,'Tower_upper_stair',3.27,.48,-1.89,1.62,3.75,.67,11)
    platform(b,'Tower_arrival',1.05,3.65,-2.51,-1.88,3.75,alloy)
    platform(b,'Tower_west_walk',1.06,1.61,-1.88,-.18,3.75,alloy)
    platform(b,'Tower_east_walk',2.64,2.91,-1.88,-.18,3.75,alloy)
    platform(b,'Tower_front_walk',1.06,2.91,-.37,.18,3.75,alloy)
    handrail(b,'Accent_Tower_upper_guard',[(3.62,-1.90),(3.62,-2.49),(1.08,-2.49),(1.08,.16),(2.89,.16),(2.89,-1.88)],3.75,.84,safety_yellow)
    # Rear ladder: the top stile extensions flank the opening, with no rung across the step-through.
    platform(b,'Cyclone_inspection',1.29,2.91,-2.08,-1.56,6.04,alloy)
    for x in (1.44,1.89):
        shaft(b,'Access_stile',(x,3.77,-2.128),(x,6.80,-2.128),.025,alloy)
        for yy in (4.02,5.06,5.95):
            shaft(b,'Stile_bracket',(x,yy,-2.12),(x,yy,-1.80),.022,satin)
    for i in range(8):
        yy=3.96+i*.27
        shaft(b,'Access_rung',(1.44,yy,-2.128),(1.89,yy,-2.128),.019,machined)
    handrail(b,'Inspection_guard',[(1.91,-2.06),(2.89,-2.06),(2.89,-1.57)],6.04,.77,safety_yellow)
    # Enclosed blast station and a removable return can under the frame.
    panel(b,'Blast_cabinet',(tx,1.10,-.12),(1.10,1.68,.95),satin,.057)
    panel(b,'Blast_front_seal',(tx,1.20,.373),(.96,1.30,.068),alloy)
    panel(b,'Blast_door',(tx,1.20,.418),(.88,1.22,.056),satin)
    panel(b,'Blast_window_bezel',(tx,1.55,.46),(.71,.33,.046),alloy)
    panel(b,'Blast_window',(tx,1.55,.49),(.595,.239,.021),pane)
    for dx in (-.218,.218):
        cyl(b,'Glove_socket',(tx+dx,1.12,.46),.130,.082,'z',alloy)
        ring(b,'Glove_clamp',(tx+dx,1.12,.504),'z',.081,.133,.044,machined)
        cyl(b,'Sealed_gauntlet',(tx+dx,1.105,.524),.077,.083,'z',dark)
    vessel(b,'Reclaim_bin',tx,-1.11,[(.26,.29),(.34,.32),(.76,.32),(.81,.27),(.89,.084)],satin)
    cyl(b,'Bin_band',(tx,.78,-1.11),.332,.048,mat=alloy)
    for xx in (2.96,3.57):
        b.beam('Landing_knee',(xx,1.56,.69),(2.91,.98,-.26),.071,satin)
        b.beam('Arrival_knee',(xx,3.69,-2.23),(2.91,3.10,-1.80),.073,satin)
    for dx in (-.31,.31):
        cyl(b,'Can_trolley_castor',(tx+dx,.28,-1.11),.067,.056,'x',alloy)
    panel(b,'Can_trolley',(tx,.343,-1.11),(.72,.061,.68),satin)
    # Side pipe turns into the cyclone head, perpendicular to its side nozzle.
    route(b,'Route_Cyclone_riser',[(tx-.597,1.75,-.04),(.85,1.75,-.04),(.85,1.75,tz),(.85,6.02,tz),(tx-.659,6.02,tz)],.095,satin,.15)
    for yy in (2.86,4.25,5.65):
        ring(b,'Riser_clip',(.85,yy,tz),'y',.099,.130,.051,alloy)
        shaft(b,'Riser_standoff',(.85,yy,tz-.125),(1.32,yy,-1.79),.027,alloy)
    cyl(b,'Cyclone_inlet',(tx-.623,6.02,tz),.143,.13,'x',machined)
    cyl(b,'Blast_extract_socket',(tx-.55,1.75,-.04),.122,.18,'x',alloy)

def sieve(b):
    vessel(b,'Vibratory_sieve',tx,tz,[(2.363,.093),(2.40,.15),(2.48,.423),(2.69,.423),(2.76,.381),(2.82,.140),(2.85,.097)],satin)
    for yy in (2.49,2.68):
        ring(b,'Sieve_band',(tx,yy,tz),'y',.395,.448,.057,machined)
    for dx in (-.31,.31):
        panel(b,'Sieve_foot',(tx+dx,2.464,tz),(.12,.040,.67),alloy)
    cyl(b,'Sieve_drive',(tx+.40,2.58,tz),.089,.193,'x',alloy)

def robot(b):
    # All moving cables are downstream of the base rotary union and follow the same slew as the arm.
    x,z=arm_x,arm_z
    cyl(b,'Robot_slew',(x,1.231,z),.227,.134,mat=alloy)
    cyl(b,'Accent_Robot_turret',(x,1.348,z),.19,.146,mat=robot_orange)
    p=(x,1.57,z);q=(x-.354,2.16,z);r=(x-.882,1.88,z);w=(x-1.053,1.782,z)
    panel(b,'Shoulder_yoke',(x,1.49,z),(.21,.25,.22),robot_orange,.036)
    for i,(start,end,size) in enumerate(((p,q,.166),(q,r,.142),(r,w,.101))):
        b.beam('Robot_link',start,end,size,robot_orange)
        s,e=Vector(start),Vector(end)
        shaft(b,'Link_spine',s.lerp(e,.12),s.lerp(e,.87),size*.56,robot_orange)
    for pos,rad in ((p,.141),(q,.127),(r,.099),(w,.071)):
        cyl(b,'Joint_motor',pos,rad,.248,'z',robot_orange)
        cyl(b,'Joint_cover',(pos[0],pos[1],z+.142),rad*.81,.040,'z',alloy)
        cyl(b,'Encoder_cap',(pos[0],pos[1],z+.169),rad*.39,.028,'z',machined)
    panel(b,'Gripper_wrist',(w[0],1.718,z),(.13,.14,.13),alloy)
    panel(b,'Gripper_slide',(w[0],1.630,z),(.178,.072,.25),satin)
    for dz in (-.104,.104):
        panel(b,'Gripper_jaw',(w[0],1.532,z+dz),(.078,.145,.047),alloy)
    route(b,'Route_Arm_dress',[(x+.208,1.37,z),(x+.245,1.42,z),(x+.244,1.57,z+.216),(x+.11,1.75,z+.221),(q[0]+.045,2.27,z+.221),(q[0]-.11,2.26,z+.221),(r[0]-.065,1.95,z+.210),(w[0]-.10,1.90,z+.239),(w[0]-.10,1.633,z+.235),(w[0],1.633,z+.205),(w[0],1.633,z+.150)],.021,cable_black,.071)
    cyl(b,'Robot_output_gland',(x+.196,1.37,z),.035,.070,'x',machined)
    cyl(b,'Gripper_gland',(w[0],1.633,z+.143),.030,.058,'z',machined)

def cell(b):
    x,z=arm_x,arm_z
    panel(b,'Arm_pedestal_sole',(x,.26,z),(.66,.092,.60),alloy)
    vessel(b,'Arm_pedestal',x,z,[(.31,.25),(.40,.24),(.99,.17),(1.12,.223),(1.14,.223)],satin)
    ring(b,'Rotary_union',(x,1.146,z),'y',.082,.202,.032,machined)
    # Chamber, recovery and trolley nests lie on the same transfer radius and datum.
    for xx,zz in ((x-1.053,z),(x+1.053,z),(x,z+1.053)):
        panel(b,'Transfer_nest',(xx,1.385,zz),(.282,.071,.295),machined)
        if xx==x:
            for off in (-.189,.189):
                panel(b,'Cart_track',(xx+off,.253,zz),(.074,.070,.74),alloy)
                for dz in (-.18,.18):
                    cyl(b,'Transfer_cart_wheel',(xx+off,.367,zz+dz),.081,.074,'x',machined)
            panel(b,'Transfer_cart_chassis',(xx,.474,zz),(.47,.126,.54),alloy)
            for side in (-1,1):
                panel(b,'Cart_upright',(xx+side*.16,.95,zz),(.068,.85,.094),satin)
            panel(b,'Trolley_upper_tray',(xx,1.32,zz),(.43,.068,.42),satin)
        else:
            panel(b,'Nest_post',(xx,.83,zz),(.085,1.04,.089),alloy)
            panel(b,'Nest_sole',(xx,.245,zz),(.26,.07,.25),machined)
        for side in (-1,1):
            panel(b,'Nest_locator',(xx,1.427,zz+side*.112),(.112,.032,.031),satin)
    # Fixed roller bridges connect the chamber lift and recovery cabinet with the two robot nests.
    panel(b,'Hatch_lift_mast',(-1.112,1.72,-.136),(.077,.70,.095),alloy)
    panel(b,'Hatch_lift_slide',(-1.028,1.407,-.12),(.245,.085,.31),satin)
    for xx in (-1.079,-.84):
        panel(b,'Hatch_transfer_rail',(xx,1.338,.164),(.046,.064,.65),alloy)
    for i in range(5):
        cyl(b,'Hatch_transfer_roller',(-.960,1.389,-.068+i*.10),.026,.225,'x',machined)
    for zz in (.376,.579):
        panel(b,'Recovery_dock_rail',(1.39,1.335,zz),(.49,.072,.038),alloy)
    for i in range(4):
        cyl(b,'Recovery_dock_roller',(1.319+i*.063,1.387,.48),.025,.18,'z',machined)
    for zz in (-.19,.19):
        panel(b,'Outfeed_bridge',(2.905,.70,zz),(.49,.086,.047),alloy)
    for i in range(5):
        cyl(b,'Outfeed_bridge_roller',(2.71+i*.084,.757,0),.044,.35,'z',machined)
    panels=[((-.82,1.94),(-.30,1.94)),((-.29,1.94),(.53,1.94)),((.54,1.94),(1.35,1.94)),((1.35,1.94),(1.35,.82))]
    for j,(a,d) in enumerate(panels):
        start=Vector((a[0],0,a[1]));end=Vector((d[0],0,d[1]));axis=(end-start).normalized();length=(end-start).length
        for pt in (start,end):
            panel(b,'Fence_stanchion',(pt.x,.986,pt.z),(.050,1.55,.051),alloy)
        for yy in (.37,1.72):
            shaft(b,'Fence_rail',start+Vector((0,yy,0)),end+Vector((0,yy,0)),.023,alloy)
        if b.lod!='far':
            n=math.ceil(length/(.069 if b.lod=='near' else .118))
            for i in range(1,n):
                pt=start.lerp(end,i/n)
                shaft(b,'Mesh_vertical',(pt.x,.38,pt.z),(pt.x,1.71,pt.z),.007,iron)
            for i in range(1,lod_pick(b,18,11,1)):
                yy=.37+i*1.34/lod_pick(b,18,11,1)
                shaft(b,'Mesh_horizontal',start+Vector((0,yy,0)),end+Vector((0,yy,0)),.007,iron)
        if j==1:
            for sx in (start.x+.026,end.x-.026):
                panel(b,'Gate_frame',(sx,1.05,1.94),(.037,1.36,.037),safety_yellow)
            panel(b,'Accent_Gate_interlock',(end.x,1.32,1.97),(.084,.15,.095),alloy)
            panel(b,'Gate_status',(end.x,1.35,2.027),(.026,.045,.016),led_teal)
    panel(b,'Gate_pendant',(.85,1.33,1.986),(.295,.291,.095),cabinet_grey)
    panel(b,'Pendant_bezel',(.85,1.365,2.042),(.201,.109,.023),alloy)
    for i in range(4):
        panel(b,'Pendant_bar',(.78+i*.034,1.356,2.058),(.012,.027+i*.012,.008),led_teal)
    cyl(b,'Gate_stop',(.93,1.237,2.044),.032,.034,'z',signal_red)
    stack_light(b,'Accent_Status_light',(1.34,1.74,1.94),('green','amber','red'),.36)

pump_z=-1.45
def vacuum_skid(b):
    # The rotor sits inside a true annular case. The bearings and rear cover have axial bores.
    for z,r in ((-1.15,.286),(-1.25,.273),(-1.67,.273)):
        bolted(b,'Turbo_flange',(vx,2.08,z),'z',.215,r,.065,alloy)
    ring(b,'Turbo_case',(vx,2.08,-1.43),'z',.225,.258,.46,satin)
    ring(b,'Turbo_back_cover',(vx,2.08,-1.68),'z',.058,.252,.063,satin)
    ring(b,'Turbo_drive',(vx,2.08,-1.785),'z',.053,.113,.18,alloy)
    for i in range(6):
        ring(b,'Turbo_cooling_fin',(vx,2.08,-1.33-i*.053),'z',.25,.272,.017,alloy)
    x,z=-.48,-1.56
    panel(b,'Vacuum_pump_pad',(x,.29,z),(1.16,.16,.83),concrete)
    for dx in (-.39,.39):
        for dz in (-.26,.26):
            cyl(b,'Backing_isolator',(x+dx,.432,z+dz),.076,.12,mat=alloy)
    panel(b,'Backing_pump_base',(x,.535,z),(1.0,.105,.69),alloy)
    cyl(b,'Backing_motor',(x+.245,.79,z),.183,.45,'x',satin)
    for i in range(8):
        cyl(b,'Motor_fin',(x+.06+i*.05,.79,z),.205,.018,'x',alloy)
    panel(b,'Vane_pump_body',(x-.233,.832,z),(.47,.46,.51),satin,.046)
    panel(b,'Oil_level_lens',(x-.23,.84,z+.266),(.108,.135,.022),glass)
    route(b,'Route_Foreline',[(vx+.292,2.08,-1.50),(-1.31,2.08,-1.50),(-1.23,1.97,-1.68),(-1.23,1.34,-1.68),(x-.24,1.34,-1.68),(x-.24,1.065,-1.68)],.077,satin,.115)
    cyl(b,'Foreline_outlet',(vx+.274,2.08,-1.50),.109,.082,'x',machined)
    cyl(b,'Foreline_intake',(x-.24,1.081,-1.68),.105,.078,mat=machined)
    cyl(b,'Mist_filter',(x-.36,1.25,-1.40),.083,.42,mat=satin)
    cyl(b,'Mist_filter_cap',(x-.36,1.48,-1.40),.103,.043,mat=alloy)
    # Three gauges are fed off a common manifold by short individual necks.
    panel(b,'Accent_Vacuum_gauge_board',(-.46,1.64,-1.50),(.64,.47,.089),cabinet_grey)
    panel(b,'Gauge_stand',(-.43,1.12,-1.54),(.056,.83,.078),alloy)
    route(b,'Instrument_header',[(-.75,1.565,-1.395),(-.15,1.565,-1.395)],.024,machined,.04)
    for j in range(3):
        xx=-.685+j*.225
        cyl(b,'Gauge_manifold_neck',(xx,1.613,-1.395),.014,.106,mat=machined)
        gauge(b,'Vacuum_dial',(xx,1.73,-1.412),'z',.083,m=alloy,face=satin)
    panel(b,'Vacuum_readout',(-.45,1.50,-1.442),(.241,.063,.021),led_teal)
    for i in range(3):
        ring(b,'Foreline_union',(-1.23,1.50+i*.13,-1.68),'y',.077,.097,.034,alloy)

def turbo_rotor(b):
    cyl(b,'Turbo_spindle',(vx,2.08,pump_z-.083),.039,.59,'z',machined)
    for j in range(3):
        zz=pump_z-.10+j*.10
        cyl(b,'Rotor_hub',(vx,2.08,zz),.070,.047,'z',machined)
        n=lod_pick(b,12,9,6)
        for i in range(n):
            a=math.tau*i/n+.08*j
            b.beam('Rotor_vane',(vx+.058*math.cos(a),2.08+.058*math.sin(a),zz-.012),
                   (vx+.191*math.cos(a+.24),2.08+.191*math.sin(a+.24),zz+.012),.029,satin)

def service_cabinet(b,name,x,z,w,d,h):
    panel(b,name+'_plinth',(x,.270,z),(w+.061,.115,d+.061),alloy)
    panel(b,name+'_case',(x,.328+h/2,z),(w,h,d),blue,.033)
    for side in (-1,1):
        face=z+side*(d/2+.02)
        panel(b,name+'_access_seam',(x,.34+h/2,face),(w-.079,h-.109,.032),alloy)
        panel(b,name+'_door',(x,.34+h/2,face+side*.022),(w-.105,h-.143,.033),cabinet_grey)
        for i in range(lod_pick(b,10,7,4)):
            yy=.55+i*.47/(lod_pick(b,10,7,4)-1)
            panel(b,name+'_louvre',(x,yy,face+side*.045),(w*.65,.027,.032),alloy,.003)
        panel(b,name+'_handle',(x+w*.28,h+.10,face+side*.046),(.037,.14,.033),machined)

def utilities(b):
    hx,hz=-3.25,-1.94
    panel(b,'Oil_bund',(hx,.271,hz),(1.01,.12,1.02),alloy)
    vessel(b,'High_voltage_tank',hx,hz,[(.34,.277),(.41,.363),(1.46,.363),(1.56,.302),(1.60,.19)],satin)
    bolted(b,'HV_tank_lid',(hx,1.49,hz),'y',.295,.385,.053,alloy)
    for j in range(5):
        cyl(b,'Tank_bushing',(hx,1.65+j*.055,hz),.089,.031,mat=refractory)
    service_cabinet(b,'HV_switchgear',-2.20,-2.30,.74,.65,1.41)
    # Cable rises on its own braced mast, then enters the top column box through a side-facing gland.
    route(b,'Route_HV',[(hx,1.91,hz),(hx,2.12,hz),(-3.31,2.26,-1.63),(-3.31,4.83,-1.63),(-3.31,5.12,-1.42),(-3.31,5.12,vz),(-2.289,5.12,vz)],.048,cable_black,.175)
    cyl(b,'HV_bushing_gland',(hx,1.91,hz),.072,.101,mat=alloy)
    cyl(b,'Beam_feedthrough',(-2.255,5.12,vz),.074,.118,'x',alloy)
    panel(b,'Cable_mast',(-3.46,2.55,-1.66),(.062,4.59,.068),alloy)
    for yy in (2.59,3.51,4.49):
        ring(b,'Mast_clip',(-3.31,yy,-1.63),'y',.054,.074,.037,machined)
        shaft(b,'Clip_stud',(-3.46,yy,-1.66),(-3.375,yy,-1.63),.019,satin)
    # Brackets fasten the overhead supplies to the column and the rear pipe rack.
    for xx in (-.85,-1.68):
        panel(b,'Header_rack_post',(xx,1.48,-2.387),(.061,2.48,.062),alloy)
        panel(b,'Header_rack_foot',(xx,.246,-2.387),(.20,.063,.19),satin)
        ring(b,'Header_clip',(xx,2.81,-2.477),'x',.041,.055,.043,machined)
        b.beam('Header_bracket',(xx,2.702,-2.387),(xx,2.758,-2.477),.03,alloy)
    ring(b,'Emitter_cable_clip',(-2.73,5.12,vz),'x',.054,.074,.046,machined)
    b.beam('Emitter_cantilever',(vx-.17,4.64,vz),(-2.73,5.049,vz),.046,alloy)
    ring(b,'Helium_pipe_clip',(-2.72,3.85,-.56),'z',.043,.062,.048,machined)
    b.beam('Header_stay',(-2.66,3.23,-.52),(-2.72,3.792,-.56),.039,alloy)
    # Rear manifold mounted between the two edge stubs. Independent delivery lines retain normal entries.
    panel(b,'Gas_panel',(.66,1.27,-2.604),(1.02,.96,.078),cabinet_grey)
    for x in (.24,1.08):panel(b,'Gas_panel_leg',(x,.57,-2.604),(.071,.70,.068),alloy)
    vessel(b,'Purge_receiver',.30,-1.92,[(.30,.18),(.37,.239),(1.49,.239),(1.59,.16),(1.62,.082)],satin)
    for p in SPEC['ports']:
        if p['transport_class']!='gas':continue
        x,y,z=port_back(p);is_argon=p['id'].endswith('__backfill_argon')
        route(b,'Route_Feed_'+p['id'],[(x,y,z),(x,y,-2.750),(x,.70,-2.75),(x,.70,-2.477),(x,1.223,-2.477)],.033,machined,.035)
        cyl(b,'Regulator',(x,1.29,-2.477),.075,.12,'z',alloy)
        gauge(b,'Pressure_dial',(x,1.50,-2.431),'z',.076,m=alloy,face=satin)
        panel(b,'Flow_sensor',(x+.097,1.094,-2.398),(.138,.066,.051),alloy)
        panel(b,'Flow_display',(x+.097,1.094,-2.365),(.083,.030,.018),led_teal)
        if is_argon:
            route(b,'Route_Argon',[(x-.063,1.29,-2.477),(x-.20,1.29,-2.477),(x-.20,1.76,-2.477),(.30,1.76,-2.477),(.30,1.76,-1.92),(.30,1.626,-1.92)],.032,satin,.068)
        else:
            route(b,'Route_Helium',[(x+.063,1.29,-2.477),(x+.17,1.29,-2.477),(x+.17,2.81,-2.477),(-2.72,2.81,-2.477),(-2.72,2.81,-1.71),(-2.72,3.85,-1.71),(-2.72,3.85,vz),(-2.274,3.85,vz)],.035,satin,.106)
    cyl(b,'Helium_coupling',(-2.256,3.85,vz),.059,.13,'x',machined)
    cyl(b,'Receiver_inlet',(.30,1.641,-1.92),.055,.08,mat=machined)
    route(b,'Route_Backfill',[(.083,1.37,-1.92),(-.032,1.37,-1.92),(-.032,2.58,-1.92),(-1.50,2.58,-1.92),(-1.50,2.58,-1.078)],.034,satin,.10)
    cyl(b,'Backfill_nozzle',(-1.50,2.58,-1.05),.066,.138,'z',machined)
    # The west docking head is above the last infeed roller; the bellows terminates at a sidewall union.
    cyl(b,'Powder_dock',(-3.41,1.12,0),.14,.24,mat=alloy)
    panel(b,'Dock_bracket',(-3.30,.98,-.18),(.083,.34,.29),satin)
    route(b,'Route_Powder_dock',[(-3.41,1.225,0),(-3.41,1.47,0),(-3.41,1.64,-.41),(-3.41,2.41,-.41),(-3.128,2.41,-.41)],.067,satin,.083)
    cyl(b,'Powder_inlet',(-3.089,2.41,-.41),.101,.166,'x',machined)
    cyl(b,'West_powder_can',(-3.77,.973,0),.137,.299,mat=satin)
    cyl(b,'Powder_can_seal',(-3.77,1.123,0),.146,.032,mat=alloy)
    panel(b,'Parts_stillage',(3.60,.847,0),(.52,.08,.49),alloy)
    for dz in (-.125,.125):
        ring(b,'Finished_lug',(3.60,1.004,dz),'z',.059,.113,.065,satin)
        panel(b,'Lug_base',(3.60,.912,dz),(.285,.047,.106),satin)
    for yy in (1.82,2.14):
        ring(b,'Dock_pipe_clip',(-3.41,yy,-.41),'y',.069,.093,.037,alloy)

def build(b):
    floor(b)
    chamber(b)
    moving(b,'Rake',(vx,2.244,rake_z),lambda:rake(b))
    moving(b,'BuildColumn',(vx,2.086,vz),lambda:build_column(b))
    tower(b)
    moving(b,'SieveDeck',(tx,sieve_y,tz),lambda:sieve(b))
    cell(b)
    moving(b,'HandlingArm',(arm_x,1.20,arm_z),lambda:robot(b))
    vacuum_skid(b)
    moving(b,'TurboPump',(vx,2.08,pump_z),lambda:turbo_rotor(b))
    utilities(b)

export_candidate(build,port_markers())
