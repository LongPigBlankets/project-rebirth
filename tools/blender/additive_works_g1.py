"""TL3 press-and-sinter line. Design axes are east, up and south, in metres."""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project') + 1]
exec(compile(Path(project,'tools/blender/candidate_kit.py').read_text(),'candidate_kit','exec'))
import industrial_finishes

PIVOTS.clear()
industrial_finishes.bind(iron,project,'ForgedIron')
industrial_finishes.bind(brown,project,'SheetGrey')
industrial_finishes.bind(concrete,project,'FineConcrete')

# This local token retains its packed cast skin when the Godot factory sets metal finishes.
cast_grey=paint('AdditiveCastGrey')
cast_shader=cast_grey.node_tree.nodes.get('Principled BSDF')
for suffix,input_name in [('color','Base Color'),('roughness','Roughness'),('normal','Normal')]:
    path=Path(project,'assets/materials/industrial',f'AdditiveCastGrey_{suffix}.png')
    tex=cast_grey.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(path),check_existing=True)
    tex.image.colorspace_settings.name='sRGB' if suffix=='color' else 'Non-Color'
    tex.image.pack()
    output=tex.outputs['Color']
    if suffix=='normal':
        bump=cast_grey.node_tree.nodes.new('ShaderNodeNormalMap')
        bump.inputs['Strength'].default_value=.43
        cast_grey.node_tree.links.new(output,bump.inputs['Color'])
        output=bump.outputs['Normal']
    cast_grey.node_tree.links.new(output,cast_shader.inputs[input_name])

def finish_castings(b):
    # Box projection gives custom extrusions, rims and the stack the same scale of casting grain.
    bpy.context.view_layer.update()
    for ob in b.col.objects:
        if ob.type!='MESH' or cast_grey.name not in ob.data.materials:continue
        mesh=ob.data
        uv=mesh.uv_layers.active or mesh.uv_layers.new(name='Surface')
        transform=ob.matrix_world
        normal_transform=transform.to_3x3().inverted().transposed()
        for poly in mesh.polygons:
            if mesh.materials[poly.material_index]!=cast_grey:continue
            normal=normal_transform@poly.normal
            axes=[ax for ax in range(3) if ax!=max(range(3),key=lambda i:abs(normal[i]))]
            for li in poly.loop_indices:
                pt=transform@mesh.vertices[mesh.loops[li].vertex_index].co
                uv.data[li].uv=(pt[axes[0]]*1.65,pt[axes[1]]*1.65)


def plate(b,name,at,size,material=iron,bevel=.014):
    return b.box(name,at,size,material,bevel=bevel if b.lod=='near' else 0)

def turn(b,name,at,r,length,axis='y',material=iron,n=32):
    return b.cyl(name,at,r,length,material,axis=axis,n=lod_pick(b,n,max(10,n//2),8))

def frustum(b,name,x,z,y0,y1,lower,upper,material,open_top=False):
    vertices=[(x+u*w/2,y,z+v*d/2) for y,(w,d) in ((y0,lower),(y1,upper))
              for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    faces=[(3,2,1,0)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    if not open_top: faces.append((4,5,6,7))
    return surface(b,name,vertices,faces,material,False)

def rolled(b,name,x,z,levels,material):
    count=lod_pick(b,40,24,14)
    vertices=[(x+r*math.cos(i*math.tau/count),y,z+r*math.sin(i*math.tau/count))
              for y,r in levels for i in range(count)]
    faces=[(k*count+i,k*count+(i+1)%count,(k+1)*count+(i+1)%count,(k+1)*count+i)
           for k in range(len(levels)-1) for i in range(count)]
    return surface(b,name,vertices,faces,material,True)

def casting(b,name,outline,z,width,m):
    n=len(outline)
    points=[(x,y,z+t*width/2) for t in (-1,1) for x,y in outline]
    return surface(b,name,points,[tuple(reversed(range(n))),tuple(range(n,n*2))]+
                   [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,False)

def anchors(b,x,z,w,d,top=.29):
    plate(b,'Mounting_sole',(x,top-.045,z),(w,.09,d))
    if b.lod=='near':
        for u in (-.36,.36):
            for v in (-.34,.34):turn(b,'Foundation_nut',(x+u*w,top+.022,z+v*d),.029,.044,n=6)

def rollers(b,name,x0,x1,z,y,width):
    for zz in (z-width/2-.025,z+width/2+.025):
        plate(b,name+'_channel',((x0+x1)/2,y-.10,zz),(x1-x0,.12,.06))
        for x in (x0+.09,x1-.09):
            anchors(b,x,zz,.16,.18)
            plate(b,name+'_leg',(x,(y+.20)/2,zz),(.072,y-.30,.072))
    count=max(3,round((x1-x0)/lod_pick(b,.125,.17,.22)))
    for j in range(count):
        x=x0+(j+.5)*(x1-x0)/count
        turn(b,name+'_bare_roller',(x,y-.045,z),.045,width,'z')
        if b.lod=='near':turn(b,name+'_bearing_cap',(x,y-.045,z+width/2+.06),.035,.032,'z',n=6)

def base(b):
    plate(b,'Foundation',(0,.10,0),(7.98,.20,5.98),concrete,.025)
    for x in range(8):
        for z in range(6):
            plate(b,'Slab_paving',(x-3.5,.207,z-2.5),(.987,.014,.987),concrete,.002)
    for x in (-1.96,.18,2.32):
        plate(b,'Trench_channel',(x,.224,1.68),(1.92,.02,.30),dark)
        for n in range(lod_pick(b,24,14,8)):
            plate(b,'Drain_grate',(x-.91+n*1.82/(lod_pick(b,24,14,8)-1),.24,1.68),(.026,.022,.28),iron,0)
    port_fitting(b,'feedstock_in',own_body=True)
    port_fitting(b,'parts_out',own_body=True)
    port_fitting(b,'gas_in')
    rollers(b,'Keg_infeed',-3.94,-2.96,0,.80,.74)
    rollers(b,'Parts_outfeed',3.02,3.94,0,.80,.74)
    for xx in (3.27,3.52,3.75):
        annulus(b,'Finished_bush',(xx,.90,.03),'y',.042,.083,.18,iron,n=lod_pick(b,28,16,10))

def intake(b):
    # The geared cradle tips toward the hopper. The powder screw rises to the press feed shoe.
    for z in (-.12,.56):
        anchors(b,-3.06,z,.50,.24)
        casting(b,'Tipper_standard',[(-3.28,.29),(-2.84,.29),(-2.98,1.17),(-3.16,1.17)],z,.11,cast_grey)
    shaft(b,'Tipper_trunnion',(-3.07,1.12,-.24),(-3.07,1.12,.72),.080,iron)
    # Open rolled keg, with its low lip above the hopper and a closed back.
    p=Vector((-3.33,1.76,-.10)); q=Vector((-2.64,1.46,.43)); a=(q-p).normalized()
    u=a.cross(Vector((0,1,0))).normalized(); v=a.cross(u)
    count=lod_pick(b,40,22,12)
    pts=[tuple(c+r*(u*math.cos(i*math.tau/count)+v*math.sin(i*math.tau/count)))
         for c,r in ((p,.350),(q,.350),(q,.328),(p+a*.03,.328)) for i in range(count)]
    faces=[(j*count+i,j*count+(i+1)%count,(j+1)*count+(i+1)%count,(j+1)*count+i)
           for j in range(3) for i in range(count)]
    surface(b,'Tipping_keg_shell',pts,faces,cast_grey,True)
    shaft(b,'Keg_back',p-a*.016,p+a*.018,.35,cast_grey)
    for t in (.06,.82):
        c=p.lerp(q,t)
        for i in range(count):
            mid=math.tau*i/count; nxt=math.tau*(i+1)/count
            b.beam('Keg_reinforcing_band',c+.358*(u*math.cos(mid)+v*math.sin(mid)),
                   c+.358*(u*math.cos(nxt)+v*math.sin(nxt)),.022,iron)
    for direction in (-1,1):
        b.beam('Cradle_arm',(-3.07,1.12,.22+direction*.28),(-3.01,1.48,.16+direction*.26),.10,cast_grey)
    # Hand pinion and sector wheel on the outside of the tilt cradle.
    for x,y,r,teeth in ((-3.07,1.12,.254,32),(-3.39,1.12,.066,8)):
        turn(b,'Tipper_gear_web',(x,y,.68),r*.90,.065,'z',cast_grey)
        for j in range(teeth):
            t=j*math.tau/teeth
            b.beam('Spur_tooth',(x+r*.86*math.cos(t),y+r*.86*math.sin(t),.68),
                   (x+r*math.cos(t),y+r*math.sin(t),.68),.038,iron)
    turn(b,'Handshaft_boss',(-3.39,1.12,.73),.062,.14,'z',cast_grey)
    handwheel(b,'Tipper_handwheel',(-3.39,1.12,.84),'z',.235)
    b.beam('Winding_handle',(-3.39,1.355,.84),(-3.39,1.355,.96),.035,iron)
    hx=-2.55;hz=.53
    frustum(b,'Keg_hopper',hx,hz,.69,1.31,(.27,.25),(.80,.82),cast_grey,True)
    rim=[(hx+u*.40,1.31,hz+v*.41) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    for i in range(4):b.beam('Hopper_rolled_edge',rim[i],rim[(i+1)%4],.040,iron)
    pipe(b,'Metering_screw',[(hx,.69,hz),(hx,.69,-.11),(-1.68,1.23,-1.28)],.105,cast_grey,bend=.12)
    plate(b,'Screw_gearbox',(hx,.69,hz+.15),(.27,.23,.24),cabinet_grey)
    for zz in (.24,.84):
        plate(b,'Hopper_foot',(hx,.46,zz),(.10,.46,.095),cast_grey)
        anchors(b,hx,zz,.22,.20)

def press(b):
    x=-1.87;z=-1.35
    anchors(b,x,z,1.46,1.25)
    plate(b,'Press_bolster_base',(x,.63,z),(1.22,.67,.98),cast_grey)
    # The cheek webs carry the crown load around an open throat. Leave the crank visible.
    left=[(-.70,.35),(-.37,.35),(-.37,2.22),(-.53,2.85),(-.53,3.54),(-.40,3.71),
          (-.40,3.91),(-.59,3.86),(-.70,3.67)]
    right=[(.50,.35),(.70,.35),(.70,3.69),(.55,3.87),(.39,3.91),(.39,3.67),
           (.50,3.53),(.50,2.39),(.37,2.22),(.37,1.91),(.50,1.91)]
    for zz in (z-.27,z+.27):
        for web in (left,right):
            casting(b,'Cast_press_cheek',[(x+xx,y) for xx,y in web],zz,.22,cast_grey)
    face=[(-.71,3.52),(-.55,3.52),(-.49,3.64),(-.37,3.69),(.34,3.69),
          (.44,3.65),(.50,3.55),(.50,3.50),(.69,3.50),(.69,3.83),(.65,4.00),
          (.54,4.12),(.40,4.17),(-.44,4.17),(-.58,4.12),(-.68,4.01),(-.71,3.87)]
    casting(b,'Press_orange_crown',[(x+xx,y) for xx,y in face],z,.91,blue)
    for dx in (-.49,.43):
        for dz in (-.34,.34):turn(b,'Crown_nut',(x+dx,4.19,z+dz),.048,.06,n=6)
    for dx in (-.61,.60):
        plate(b,'Crank_plummer_foot',(x+dx,2.96,z),(.23,.12,.51),cast_grey)
        turn(b,'Crank_bearing_cap',(x+dx,3.24,z),.224,.19,'x',cast_grey)
    for dx in (-.56,.55):
        for yy in (.54,.83,2.91,3.80):
            turn(b,'Cheek_tie_nut',(x+dx,yy,z+.40),.045,.048,'z',n=6)
    for dx in (-.37,.40):
        turn(b,'Oiler_stem',(x+dx,4.23,z),.027,.10)
        turn(b,'Grease_reservoir',(x+dx,4.33,z),.051,.13,'y',copper)
        turn(b,'Grease_cap',(x+dx,4.41,z),.058,.026,'y',iron)
    pivot=(x-.87,3.24,z)
    def wheel():
        spoked_wheel(b,'Press_flywheel',pivot,'x',.84,.12,.16,7,hub_r=.19,spoke_w=.099,m=cast_grey)
        shaft(b,'Crankshaft',(x-1.01,3.24,z),(x+.31,3.24,z),.105,brown)
        for xx in (x+.03,x+.29):
            turn(b,'Crank_counterweight',(xx,3.24,z),.245,.11,'x',cast_grey)
        shaft(b,'Eccentric_pin',(x-.025,3.22,z+.146),(x+.35,3.22,z+.146),.075,brown)
        annulus(b,'Keeper_ring',pivot,'x',.16,.22,.18,iron)
        turn(b,'Flywheel_retaining_nut',(x-1.01,3.24,z),.108,.095,'x',cast_grey,n=6)
    moving(b,'Flywheel',pivot,wheel)
    wx,wy,wz=pivot
    for xx in (wx-.14,wx+.13):
        annulus(b,'Flywheel_guard_hoop',(xx,wy,wz),'x',.867,.895,.036,iron,n=lod_pick(b,64,32,18))
    count=lod_pick(b,22,14,8)
    for i in range(1,count):
        offset=-.872+1.744*i/count;span=math.sqrt(.872**2-offset**2)
        b.beam('Guard_wire',(wx-.14,wy-span,wz+offset),(wx-.14,wy+span,wz+offset),.010,iron)
        b.beam('Guard_wire',(wx-.142,wy+offset,wz-span),(wx-.142,wy+offset,wz+span),.010,iron)
    for i in range(lod_pick(b,40,22,14)):
        t=i*math.tau/lod_pick(b,40,22,14)
        y0=wy+.876*math.cos(t);z0=wz+.876*math.sin(t)
        b.beam('Guard_rim_wire',(wx-.14,y0,z0),(wx+.13,y0,z0),.013,iron)
    for side in (-1,1):
        b.beam('Guard_stay',(wx-.14,wy-.59,wz+side*.64),(x-.59,1.01,z+side*.36),.04,iron)
    plate(b,'Die_table',(x+.24,1.04,z),(.80,.17,.74))
    turn(b,'Die_insert',(x+.24,1.17,z),.18,.09)
    def ram():
        plate(b,'Press_ram',(x+.24,1.98,z),(.32,.55,.34),cast_grey)
        turn(b,'Upper_punch',(x+.24,1.59,z),.105,.28,'y',brown)
        # Split big end and two-pin rod join the eccentric to the slide.
        b.beam('Pitman_shank',(x+.16,2.16,z+.055),(x+.16,3.21,z+.146),.118,cast_grey)
        turn(b,'Pitman_big_end',(x+.16,3.22,z+.146),.145,.14,'x',cast_grey)
        turn(b,'Wrist_pin',(x+.16,2.17,z+.055),.095,.31,'x',iron)
        plate(b,'Ram_gland',(x+.24,1.76,z),(.38,.085,.39),cast_grey)
    moving(b,'Ram',(x+.24,2.32,z),ram)
    for xx in (x+.04,x+.44):plate(b,'Ram_gib',(xx,2.15,z),(.07,.45,.40))
    for dx in (-.07,.54):
        plate(b,'Slide_guide_block',(x+dx,2.10,z),(.12,.51,.39),cast_grey)
        for yy in (1.93,2.26):turn(b,'Gib_adjuster',(x+dx,yy,z+.205),.036,.035,'z',n=6)
    plate(b,'Lower_die_shoe',(x+.24,1.12,z),(.53,.13,.54),cast_grey)
    for dx in (-.30,.72):
        plate(b,'Die_hold_down',(x+dx,1.135,z+.05),(.14,.074,.27),iron)
        turn(b,'Die_hold_down_stud',(x+dx,1.20,z+.06),.041,.08,n=6)
    # A die-height slide feeds the furnace transversely, beneath its hood.
    for xx in (x+.02,x+.48):
        plate(b,'Transfer_guide',(xx,1.06,-.69),(.07,.11,1.40))
    plate(b,'Transfer_table',(x+.25,1.035,-.68),(.51,.08,1.43))
    moving(b,'TransferSlide',(x+.25,1.13,-1.09),lambda:plate(b,'Transfer_shoe',(x+.25,1.13,-1.09),(.42,.09,.25)))
    plate(b,'Press_motor_mount',(x,.70,z-.81),(.95,.18,.60))
    turn(b,'Drive_motor',(x,1.02,z-.85),.25,.65,'x',cabinet_grey)
    for dx in (-.24,-.13,-.02,.09,.20):turn(b,'Cooling_fin',(x+dx,1.02,z-.85),.27,.032,'x')

def jacket(b,name,x0,x1,z,base_y,radius,rise,mat):
    # Closed extruded barrel roof, with a narrow vertical edge where it seats.
    n=lod_pick(b,12,8,5)
    arc=[(base_y+rise*math.sin(math.pi*i/n),z-radius*math.cos(math.pi*i/n)) for i in range(n+1)]
    section=[(base_y-.035,z-radius)]+arc+[(base_y-.035,z+radius)]
    points=[(x,yy,zz) for x in (x0,x1) for yy,zz in section]
    m=len(section)
    faces=[tuple(reversed(range(m))),tuple(range(m,2*m))]+[(i,(i+1)%m,(i+1)%m+m,i+m) for i in range(m)]
    return surface(b,name,points,faces,mat,False)

def furnace(b):
    z=.22
    for x in (-1.07,-.12,.86,1.78,2.22):
        for zz in (-.32,.76):
            anchors(b,x,zz,.29,.28)
            plate(b,'Oven_leg',(x,.53,zz),(.13,.55,.14))
    plate(b,'Hero_Furnace_sill',(.28,.80,z),(3.42,.16,1.24))
    # The entry throat remains hollow around the moving belt.
    for zz in (-.35,.79):
        plate(b,'Hero_Muffle_side',(.35,1.46,zz),(3.18,1.20,.13),brown)
    plate(b,'Muffle_soffit',(.35,2.01,z),(3.18,.16,1.23),iron)
    plate(b,'Muffle_floor',(.35,.98,z),(3.18,.13,1.18),refractory)
    for x in (-.64,.37,1.38):
        plate(b,'Lid_seating_flange',(x,2.084,z),(.99,.055,1.27),cast_grey)
        jacket(b,'Hero_Element_cover',x-.477,x+.477,z,2.10,.61,.192,blue)
        plate(b,'Furnace_service_door',(x,1.48,.883),(.87,.88,.065),cast_grey,.027)
        for dx in (-.34,.34):
            for yy in (1.09,1.86):
                turn(b,'Inspection_stud',(x+dx,yy,.934),.028,.043,'z',n=6)
            turn(b,'Lid_stud',(x+dx,2.275,-.19),.033,.042,n=6)
            turn(b,'Lid_stud',(x+dx,2.275,.62),.033,.042,n=6)
        for yy in (1.19,1.72):turn(b,'Door_hinge',(x-.44,yy,.938),.038,.115)
        plate(b,'Latch_dog',(x+.37,1.50,.96),(.11,.055,.055))
        pipe(b,'Door_pull',[(x+.22,1.43,.92),(x+.22,1.43,1.01),(x+.22,1.60,1.01),(x+.22,1.60,.92)],.016,iron,bend=.018)
        for dx in (-.29,.29):
            pipe(b,'Lid_lifting_eye',[(x+dx,2.31,-.02),(x+dx,2.39,-.02),(x+dx,2.39,.11),(x+dx,2.31,.11)],.018,iron,bend=.025)
        for yy in (1.19,1.72):
            plate(b,'Hinge_leaf',(x-.383,yy,.928),(.13,.086,.033),iron)
            turn(b,'Hinge_pin_head',(x-.44,yy+.069,.938),.042,.024)
        for dx in (-.47,.47):
            for yy in (.91,1.99):turn(b,'Casing_seam_rivet',(x+dx,yy,.882),.027,.035,'z',cast_grey,n=8)
    for yy in (.88,2.0):
        plate(b,'Furnace_face_angle',(.34,yy,.871),(3.21,.06,.045),iron)
    # Integral hood above entry; refractory jambs frame the actual slot.
    hood=-1.40
    for zz in (-.30,.74):plate(b,'Entry_jamb',(hood,1.32,zz),(.39,.60,.11),refractory)
    frustum(b,'Entry_hood',hood,z,1.59,2.11,(.61,1.21),(.35,.43),cast_grey)
    rolled(b,'Burnoff_stack',hood,z,[(2.09,.185),(4.70,.185),(5.03,.195),(5.43,.32),(5.48,.33)],cast_grey)
    for yy in (2.15,2.73,3.62,4.55):flange(b,'Stack_joint',(hood,yy,z),'y',.224,.047,8)
    annulus(b,'Rolled_stack_lip',(hood,5.48,z),'y',.31,.34,.030,iron)
    for yy in (2.73,3.62,4.55):
        annulus(b,'Stack_lap_collar',(hood,yy,z),'y',.184,.216,.09,cast_grey,n=lod_pick(b,48,24,12))
        for dz in (-.16,.16):
            turn(b,'Collar_clamp_bolt',(hood-.14,yy,z+dz),.029,.06,'z',n=6)
    # Belt and cross transfer present real load-bearing surfaces at each open mouth.
    def belt():
        plate(b,'Mesh_belt',(.22,1.085,z),(4.26,.045,.55),dark)
        for i in range(lod_pick(b,27,17,9)):
            xx=-1.92+.69*i/(lod_pick(b,27,17,9)-1)
            plate(b,'Belt_wire',(xx,1.115,z),(.012,.012,.53),iron,0)
        turn(b,'Belt_drive_drum',(2.23,1.0,z),.095,.64,'z')
    moving(b,'FurnaceBelt',(2.23,1.0,z),belt)
    plate(b,'Cooling_sill',(2.22,.83,z),(.66,.16,1.15))
    for zz in (-.30,.74):plate(b,'Cooling_jacket_side',(2.23,1.46,zz),(.72,1.10,.11),iron)
    jacket(b,'Cooling_jacket_crown',1.865,2.595,z,1.85,.585,.365,cast_grey)
    for xx in (1.98,2.46):
        jacket(b,'Cooling_strap',xx-.025,xx+.025,z,1.85,.596,.378,iron)
    # Hood-side dial, siphon and test cock are on a reinforced boss beside the entry slot.
    plate(b,'Pyrometer_mount',(hood,1.76,.772),(.26,.30,.085),cast_grey)
    gauge(b,'Muffle_pyrometer',(hood,1.79,.83),'z',.143)
    pipe(b,'Hood_tapping',[(hood+.06,1.62,.80),(hood+.06,1.48,.83),(hood+.16,1.48,.83),(hood+.16,1.32,.79)],
         .022,iron,bend=.037)
    # Visible hand-regulated branch feeds the top of the first zone.
    pipe(b,'Zone_regulation_leg',[(-.38,2.76,-1.17),(-.38,2.76,-.22),
         (-.38,2.68,-.22),(-.08,2.68,-.22),(-.08,2.26,-.22)],.055,cast_grey,bend=.072)
    valve(b,'Zone_regulator',(-.25,2.68,-.22),'x',.052,stem_length=.14,wheel_r=.115)
    pipe(b,'Gauge_socket',[(-.08,2.55,-.22),(-.08,2.55,-.075),(-.08,2.86,-.075)],.023,iron,bend=.04)
    gauge(b,'Regulator_pressure',(-.08,2.91,-.055),'z',.093)
    for yy in (2.44,2.60):flange(b,'Zone_union',(-.08,yy,-.22),'y',.083,.033,6)


    for xx in (-1.70,-1.49,2.43):annulus(b,'Green_compact',(xx,1.17,z),'y',.031,.072,.10,iron)

def sizing(b):
    x=2.78;z=.11
    anchors(b,x,z,.77,.94)
    plate(b,'Sizing_bed',(x,.56,z),(.70,.60,.88))
    plate(b,'Sizing_die',(x,.91,z),(.58,.11,.60))
    for zz in (-.24,.46):
        plate(b,'Sizing_columns',(x,1.41,zz),(.29,.95,.13))
    plate(b,'Sizing_crown',(x,1.94,z),(.69,.21,.90))
    turn(b,'Adjuster_screw',(x,2.17,z),.066,.37,'y',iron)
    for n in range(lod_pick(b,10,6,3)):
        turn(b,'Adjuster_thread',(x,2.06+n*.26/(lod_pick(b,10,6,3)-1),z),.078,.014,'y',cast_grey)
    for dx in (-.25,.25):
        for dz in (-.31,.31):turn(b,'Sizing_crown_nut',(x+dx,2.069,z+dz),.047,.06,n=6)
    for side in (-1,1):
        plate(b,'Sizing_guide_flange',(x+side*.20,1.41,z-.20),(.12,.49,.15),cast_grey)
    turn(b,'Sizing_die_sleeve',(x,1.00,z),.143,.13,'y',cast_grey)
    shaft(b,'Sizing_lever_pivot',(x, .58,z+.43),(x,.58,z+.53),.077,cast_grey)
    b.beam('Sizing_hand_lever',(x,.58,z+.53),(x+.21,1.05,z+.55),.040,iron)
    turn(b,'Lever_grip',(x+.21,1.05,z+.55),.045,.13,'z',cable_black)
    handwheel(b,'Sizing_adjuster',(x,2.38,z),'y',.185)
    turn(b,'Sizing_punch',(x,1.48,z),.13,.48)
    plate(b,'Sizing_outfeed_chute',(3.03,.85,.08),(.36,.055,.62))

def services(b):
    cx=.99;cz=-1.74
    for xx in (cx-.31,cx+.31):
        plate(b,'Gas_skid_foot',(xx,.37,cz),(.15,.30,.76))
    turn(b,'Generator_shell',(cx,1.12,cz),.35,1.26)
    for yy in (.53,1.59,1.78):flange(b,'Retort_flange',(cx,yy,cz),'y',.38,.055,8)
    rolled(b,'Generator_head',cx,cz,[(1.76,.32),(1.88,.23),(1.94,.09)],iron)
    pipe(b,'Fuel_feed',[(1,.45,-2.83),(1,.45,-2.20),(.99,.72,-2.20),(.99,.72,-2.05)],.075,iron,bend=.10)
    valve(b,'Fuel_isolator',(1,.45,-2.48),'z',.065,wheel_r=.11)
    # A single riser feeds a header on two standards; each tee serves a separate furnace zone.
    header_y=2.76
    header_z=-1.17
    pipe(b,'Atmosphere_riser',[(cx,1.51,cz+.29),(cx,1.51,header_z),
                                (cx,header_y,header_z)],.072,iron,bend=.13)
    shaft(b,'Atmosphere_header',(-.77,header_y,header_z),(1.54,header_y,header_z),.068,cast_grey)
    flange(b,'Header_makeup_union',(.08,header_y,header_z),'x',.094,.05,6)
    for xx in (-.77,1.54):flange(b,'Header_blank',(xx,header_y,header_z),'x',.095,.04,6)
    for xx in (-.65,.36,1.38):
        pipe(b,'Atmosphere_branch',[(xx,header_y,header_z),(xx,header_y,-.61),
                                    (xx,1.68,-.61),(xx,1.68,-.37)],.045,iron,bend=.10)
        flange(b,'Branch_union',(xx,header_y,-.99),'z',.071,.034,4)
        flange(b,'Oven_inlet',(xx,1.68,-.41),'z',.087,.04,4)
    for xx in (-.51,1.22):
        plate(b,'Pipe_saddle',(xx,header_y-.09,header_z),(.16,.08,.19))
        plate(b,'Rack_standard',(xx,(header_y+.16)/2,header_z),(.070,header_y-.24,.070))
    pipe(b,'Burner_flue',[(cx,1.94,cz),(cx,3.43,cz),(-.83,3.43,cz),
                          (-.83,3.43,.22),(-1.25,3.43,.22)],.082,cast_grey,bend=.15)
    flange(b,'Flue_stack_nozzle',(-1.22,3.43,.22),'x',.115,.055,8)
    for z in (-1.21,-.66):flange(b,'Flue_joint',(-.83,3.43,z),'z',.120,.035,6)
    for j,yy in enumerate((1.49,1.22)):
        pipe(b,'Cooling_main',[(2.25+j*.18,yy,-.30),(2.25+j*.18,yy,-1.08),(2.04+j*.20,yy,-1.08),(2.04+j*.20,.79,-1.63)],.045,iron,bend=.09)
    plate(b,'Coolant_header',(2.16,.84,-1.71),(.56,.70,.39),iron)
    anchors(b,2.16,-1.71,.68,.55,.55)
    plate(b,'Accent_Cast_switchboard',(-.31,1.20,-1.99),(.70,1.16,.42),cabinet_grey)
    for xx in (-.51,-.12):plate(b,'Switchboard_leg',(xx,.45,-1.99),(.085,.47,.10))
    for x in (-.47,-.16):gauge(b,'Switchboard_dial',(x,1.48,-1.74),'z',.078)
    plate(b,'Accent_Operator_panel',(2.23,1.43,.878),(.48,.60,.19),cabinet_grey,.035)
    for xx in (2.12,2.34):gauge(b,'Panel_dial',(xx,1.54,.989),'z',.087,stem=.03)
    for xx in (2.11,2.32):
        turn(b,'Panel_switch',(xx,1.29,.989),.045,.04,'z')
        b.beam('Switch_lever',(xx,1.29,1.02),(xx+.034,1.35,1.05),.027,iron)
    pipe(b,'Accent_Panel_wiring',[(2.23,1.14,.92),(2.23,.99,.92),(2.14,.99,.92),(2.14,.96,.78)],.038,cable_black,bend=.066)
    # Armoured supply raceway and cleated leads remain legible at the rear camera.
    plate(b,'Accent_Cable_trough',(.35,1.26,-.54),(3.24,.20,.20),cable_black)
    for j,x in enumerate((-.66,.35,1.38)):
        plate(b,'Accent_Cast_terminal',(x,1.59,-.47),(.34,.35,.23),cabinet_grey)
        pipe(b,'Accent_Flexible_lead',[(x-.20,1.28,-.59),(x-.20,1.56,-.69),(x,1.61,-.69),(x,1.61,-.51)],.041,cable_black,bend=.075)
    pipe(b,'Accent_Motor_lead',[(-.62,.93,-2.12),(-.99,.93,-2.12),(-1.10,.65,-2.25),(-1.89,.65,-2.25),(-1.89,.95,-2.25)],.045,cable_black,bend=.11)
    plate(b,'Accent_Belt_drive',(2.19,.78,.72),(.53,.55,.30),cabinet_grey)
    for n in range(5):plate(b,'Drive_louvre',(2.02+n*.078,.79,.881),(.023,.24,.025),iron)

def build(b):
    base(b)
    intake(b)
    press(b)
    furnace(b)
    sizing(b)
    services(b)
    # Match the major cast masses. Seals, pins, grilles and handwheels retain their distinct surfaces.
    cast_prefixes=('Hero_Furnace_sill','Hero_Muffle_side','Muffle_soffit','Oven_leg','Cooling_sill',
                   'Cooling_jacket_side','Sizing_bed','Sizing_columns','Sizing_crown','Generator_shell',
                   'Atmosphere_header','Atmosphere_branch','Burner_flue','Stack_joint','Tipper_standard',
                   'Press_bolster','Die_table','Transfer_guide','Entry_jamb')
    for ob in b.col.objects:
        if ob.type=='MESH' and ob.name.startswith(cast_prefixes):
            for slot in ob.material_slots:
                if slot.material in (iron,brown,refractory):slot.material=cast_grey
    finish_castings(b)

export_candidate(build,port_markers())
