"""Owner-approved G1 gas turbine, compact open cycle, Godot metres.

G2 is deliberately absent. This authors editable rest-pose mechanisms and
physical access/flow envelopes; it does not assert gear ratios or performance.
"""
from pathlib import Path
import math
import sys

project = sys.argv[sys.argv.index('--project')+1]
exec(compile(Path(project, 'tools/blender/candidate_kit.py').read_text(), 'candidate_kit', 'exec'))
import industrial_finishes
from mathutils import Matrix
assert SPEC['id'] == 'gas_turbine_g1', 'Only the owner-approved G1 is modeled'
FINISHES = {n: paint(n) for n in ('FineConcrete', 'ForgedIron', 'SatinSteel', 'WorkingSteel', 'InsulationLagging', 'CoatedCabinet')}
WORKING = FINISHES['WorkingSteel']
industrial_finishes.bind(WORKING, project, 'WorkingSteel')


def recoloured_map(material, factor, name):
    """Save fresh family-only colour pixels before packing; shared PBR stays intact."""
    bs = material.node_tree.nodes.get('Principled BSDF')
    link = next(iter(bs.inputs['Base Color'].links))
    source = link.from_node.image
    image = bpy.data.images.new(name, width=source.size[0], height=source.size[1], alpha=True)
    image.colorspace_settings.name = source.colorspace_settings.name
    import numpy as np
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    source.pixels.foreach_get(pixels)
    pixels.reshape(-1, 4)[:, :3] *= factor
    np.clip(pixels, 0, 1, out=pixels)
    image.pixels.foreach_set(pixels)
    target = Path(a.output, 'textures', name+'.png')
    target.parent.mkdir(parents=True, exist_ok=True)
    image.filepath_raw = str(target)
    image.file_format = 'PNG'
    image.save()
    image.pack()
    link.from_node.image = image


LAGGING = paint('GasTurbineLagging')
industrial_finishes.bind(LAGGING, project, 'InsulationLagging')
recoloured_map(LAGGING, 1.5, 'GasTurbine_G1_InsulationLagging')
FINISHES['ForgedIron'] = paint('GasTurbineIron')
industrial_finishes.bind(FINISHES['ForgedIron'], project, 'ForgedIron')
recoloured_map(FINISHES['ForgedIron'], 2.0, 'GasTurbine_G1_ForgedIron')
AXLE = 1.90
_annulus = annulus
_cylinder = Build.cyl


def annulus(b, name, center, axis, inner, outer, depth, m=None, n=None):
    from curved_shapes import segments
    minimum = lod_pick(b, 24, 16, 10) if outer > .40 else lod_pick(b, 14, 8, 6)
    return _annulus(b, name, center, axis, inner, outer, depth, m, segments(outer, b.lod, min(minimum, n) if n else minimum))


def compact_cylinder(self, name, p, r, h, m=iron, axis='y', n=None):
    minimum = lod_pick(self, 14, 8, 6)
    return _cylinder(self, name, p, r, h, m, axis, min(minimum, n) if n else minimum)


Build.cyl = compact_cylinder


def bore(b,body,point,radius,length,axis,minimum_segments=None):
    cutter=(_cylinder(b,'Temporary_bore',point,radius,length,iron,axis=axis,n=minimum_segments)
            if minimum_segments else b.cyl('Temporary_bore',point,radius,length,iron,axis=axis,n=16))
    bpy.context.view_layer.objects.active=body
    mod=body.modifiers.new('Physical_connection_bore','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)


def finish(b):
    roles = {iron.name:'ForgedIron', concrete.name:'FineConcrete', stainless.name:'SatinSteel', cabinet_grey.name:'CoatedCabinet'}
    industrial_finishes.apply(b.col.objects, project, lambda n: FINISHES[n],
                             lambda ob, old: roles.get(old.name), uv_scale=2.5, weathering_retention=.20)


def axial_tube(b, name, x0, x1, r0, r1, material, y=AXLE, z=0, wall=.045):
    """Open, circular conical/cylindrical enclosure, with a genuine bore."""
    count = lod_pick(b, 28, 18, 12)
    vertices = [(x, y+r*math.cos(i*math.tau/count), z+r*math.sin(i*math.tau/count))
                for x, r in ((x0,r0),(x1,r1),(x0,r0-wall),(x1,r1-wall)) for i in range(count)]
    faces=[]
    for i in range(count):
        j=(i+1)%count
        faces += [(i,j,count+j,count+i),(2*count+i,3*count+i,3*count+j,2*count+j),
                  (i,2*count+i,2*count+j,j),(count+i,count+j,3*count+j,3*count+i)]
    return surface(b,name,vertices,faces,material,True)


def exact_elbow(b, name, points, radius, material, bend):
    """Swept circular elbows with real tangents, no pinched corner polylines."""
    pts=[Vector(p) for p in points];rings=[(pts[0],(pts[1]-pts[0]).normalized())]
    steps=lod_pick(b,10,6,4);sides=lod_pick(b,28,18,12)
    for i in range(1,len(pts)-1):
        u=(pts[i]-pts[i-1]).normalized();v=(pts[i+1]-pts[i]).normalized()
        assert abs(u.dot(v))<1e-5 and bend>radius,(name,'invalid elbow')
        assert (pts[i]-pts[i-1]).length>bend+(bend if i>1 else 0)+.008,(name,'short tangent')
        start=pts[i]-u*bend;centre=start+v*bend
        for j in range(steps+1):
            angle=j*math.pi*.5/steps
            rings.append((centre-v*bend*math.cos(angle)+u*bend*math.sin(angle),u*math.cos(angle)+v*math.sin(angle)))
    assert (pts[-1]-pts[-2]).length>bend+.008,(name,'short outlet')
    rings.append((pts[-1],(pts[-1]-pts[-2]).normalized()))
    vertices=[]
    for p,tangent in rings:
        reference=Vector((0,1,0)) if abs(tangent.y)<.9 else Vector((0,0,1))
        u=tangent.cross(reference).normalized();v=tangent.cross(u)
        vertices.extend(tuple(p+radius*(u*math.cos(i*math.tau/sides)+v*math.sin(i*math.tau/sides))) for i in range(sides))
    faces=[(j*sides+i,j*sides+(i+1)%sides,(j+1)*sides+(i+1)%sides,(j+1)*sides+i)
           for j in range(len(rings)-1) for i in range(sides)]
    return surface(b,name,vertices,faces,material,True)


def mesh_grid(b, name, a0, a1, h0, h1, fixed, plane='xy', material=iron):
    """Real perforated square mesh. Bars stay present in every LOD."""
    gap=lod_pick(b,.085,.15,.25);w=lod_pick(b,.008,.011,.015)
    na=max(1,math.ceil((a1-a0)/gap));nh=max(1,math.ceil((h1-h0)/gap))
    boxes=[]
    for i in range(na+1):boxes.append(((a0+(a1-a0)*i/na,(h0+h1)/2),(w,h1-h0)))
    for i in range(nh+1):boxes.append((((a0+a1)/2,h0+(h1-h0)*i/nh),(a1-a0,w)))
    vs=[];fs=[];cube=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
    for (a,h),(sa,sh) in boxes:
        k=len(vs)
        for da in (-sa/2,sa/2):
            for dh in (-sh/2,sh/2):
                for df in (-w/2,w/2):
                    vs.append((a+da,h+dh,fixed+df) if plane=='xy' else (fixed+df,h+dh,a+da))
        fs.extend(tuple(k+i for i in face) for face in cube)
    return surface(b,name,vs,fs,material,False)


def dial(b, name, p, facing='z', r=.075):
    sign=-1 if facing.startswith('-') else 1;axis=facing[-1];n=AXES[axis]*sign;c=Vector(p)
    b.cyl(name+'_case',p,r,.045,iron,axis=axis)
    b.cyl(name+'_face',tuple(c+n*.027),r*.82,.009,refractory,axis=axis)
    if b.lod!='far':
        u,v=circle_frame(axis)
        b.beam(name+'_needle',tuple(c+n*.035),tuple(c+n*.035+(u+v)*r*.35),.006,iron)


def base_supports(b):
    for x in (-1.20,1.20,2.65,3.25):
        for z in (-.62,.62):
            b.box('Main_concrete_pad',(x,.10,z),(.55,.20,.42),concrete)
    for z in (-.53,.53):
        b.box('Main_skid_web',(.90,.38,z),(5.30,.36,.09),iron)
        b.box('Main_skid_flange',(.90,.22,z),(5.30,.05,.22),iron)
    for x in (-1.20,1.20,2.65,3.25):
        b.box('Main_skid_crossmember',(x,.40,0),(.12,.32,1.20),iron)
    for x in (-1.15,1.10):
        # The hot support is a narrow central saddle between the two lower
        # combustor transitions, not a broad block intersecting their necks.
        width=.28 if x<0 else .90
        b.box('Turbine_bearing_pedestal',(x,.89,0),(.46,.66,width),iron)
        b.box('Turbine_saddle_foot',(x,1.23,0),(.55,.12,width+.04),iron)
        for z in ((-.10,.10) if x<0 else (-.42,.42)):
            b.cyl('Turbine_hold_down',(x,1.32,z),.036,.08,iron,n=6)
    b.box('Hot_thermal_slide_plate',(-1.15,1.15,0),(.69,.045,.34),stainless)


def turbine_core(b):
    axial_tube(b,'Hero_TurbineCasing_Compressor',-.35,1.60,.70,.70,stainless)
    axial_tube(b,'Hero_TurbineCasing_HotSection',-1.60,-.35,.72,.72,LAGGING)
    for x in (-1.55,-.95,-.38):
        annulus(b,'Hot_lagging_strap',(x,AXLE,0),'x',.715,.745,.055,iron)
    for x in (-.30,.35,1.00,1.57):
        annulus(b,'Compressor_case_joint',(x,AXLE,0),'x',.695,.745,.045,stainless)
    for z in (-.705,.705):
        b.box('Casing_split_flange',(.625,AXLE,z),(1.95,.075,.11),stainless)
        for i in range(lod_pick(b,15,8,4)):
            x=-.25+1.75*i/max(1,lod_pick(b,15,8,4)-1)
            b.cyl('Casing_split_bolt',(x,AXLE+.06,z),.022,.075,iron,n=6)
    moving(b,'Rotor',(0,AXLE,0),lambda:b.cyl('Rotor_HighShaft',(.30,AXLE,0),.09,3.80,WORKING,axis='x'))
    for i in range(6):
        angle=math.radians(30+i*60);cy=AXLE+.95*math.cos(angle);cz=.95*math.sin(angle)
        b.cyl('Combustor_CanBody_%02d'%i,(-.50,cy,cz),.225,1.10,LAGGING,axis='x')
        for x in (-1.05,.05):
            annulus(b,'Combustor_cap_flange_%02d'%i,(x,cy,cz),'x',.175,.245,.045,stainless)
        b.cyl('Combustor_dark_sight_%02d'%i,(.081,cy,cz),.042,.022,cable_black,axis='x')
        if b.lod!='far':bolt_circle(b,'Combustor_cap_bolt',( .08,cy,cz),'x',.197,6,.018,.045,iron)
        end=(-1.45,AXLE+.65*math.cos(angle),.65*math.sin(angle))
        pipe(b,'Combustor_transition_%02d'%i,[(-1.05,cy,cz),end],.15,LAGGING)
        for x in (-.85,-.15):
            b.beam('Combustor_support_%02d'%i,(x,AXLE+.70*math.cos(angle),.70*math.sin(angle)),(x,cy,cz),.065,iron)
        nozzle=(.02,AXLE+1.20*math.cos(angle),1.20*math.sin(angle))
        pipe(b,'Can_fuel_branch_%02d'%i,[nozzle,(.02,cy,cz)],.019,stainless)
    # No glowing combustion or moving guide vanes in this saved rest pose.
    fuel_circle=circle_points((.02,AXLE,0),'x',1.20,lod_pick(b,36,24,16))
    lean_tube(b,'Combustor_fuel_manifold',fuel_circle+[fuel_circle[0]],.025,8,stainless,caps=False)


def intake_and_reduction(b):
    plenum=axial_tube(b,'Intake_annular_plenum',1.60,2.15,.79,.79,stainless,wall=.055)
    axial_tube(b,'Intake_compressor_transition',1.54,1.65,.70,.79,stainless,wall=.055)
    annulus(b,'Intake_sealed_east_annular_wall',(2.15,AXLE,0),'x',.215,.79,.045,stainless)
    cutter=b.box('Temporary_intake_throat',(1.85,2.65,0),(.42,.45,.86),iron,bevel=0)
    bpy.context.view_layer.objects.active=plenum
    mod=plenum.modifiers.new('Real_overhead_air_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
    # Supported central tunnel separates the drive shaft from annular airflow.
    axial_tube(b,'Intake_CentrebodyBore',1.56,2.18,.215,.215,iron,wall=.045)
    for i in range(4):
        t=math.pi*.25+i*math.pi*.5
        b.beam('Intake_centrebody_strut',(1.95,AXLE+.215*math.cos(t),.215*math.sin(t)),(1.95,AXLE+.75*math.cos(t),.75*math.sin(t)),.055,iron)
    for i in range(lod_pick(b,16,10,6)):
        t=i*math.tau/lod_pick(b,16,10,6)
        b.beam('Fixed_inlet_guide_vane',(1.65,AXLE+.25*math.cos(t),.25*math.sin(t)),(1.65,AXLE+.71*math.cos(t),.71*math.sin(t)),.032,stainless)
    def guide_linkage():
        b.beam('Guide_vane_pitch_lever',(1.70,2.58,.30),(1.70,2.77,.42),.04,stainless)
        b.cyl('Guide_vane_pitch_pin',(1.70,2.58,.30),.045,.10,stainless,axis='x')
    moving(b,'GuideVaneLinkage',(1.70,2.58,.30),guide_linkage)
    # Enclosed stepped case: distinct high input and lower output cores end in
    # the gearbox cavity; an external shaft never bends or passes through filters.
    high=b.box('Reduction_high_case',(2.47,1.47,0),(.64,1.70,1.08),iron,bevel=.09)
    low=b.box('Reduction_low_case',(3.08,1.08,0),(.85,1.03,1.02),iron,bevel=.09)
    bore(b,high,(2.20,AXLE,0),.108,.44,'x')
    bore(b,low,(3.42,1.05,0),.108,.60,'x')
    bore(b,low,(3.18,.76,-.50),.075,.30,'z')
    b.box('Reduction_case_web',(2.78,1.42,0),(.33,1.33,1.06),iron,bevel=.06)
    annulus(b,'Reduction_HighInputBore',(2.15,AXLE,0),'x',.105,.245,.15,stainless)
    annulus(b,'Reduction_LowOutputBore',(3.50,1.05,0),'x',.105,.235,.15,stainless)
    moving(b,'OutputShaft',(3.50,1.05,0),lambda:b.cyl('Output_LowShaft',(3.55,1.05,0),.09,.70,WORKING,axis='x'))
    out_end=port_back('mechanical_out')[0]
    for z in (-.27,.27):mesh_grid(b,'Output_guard_mesh',3.50,out_end,.75,1.35,z)
    for y in (.75,1.35):b.box('Output_guard_rail',((3.50+out_end)/2,y,0),(out_end-3.50,.035,.57),iron,bevel=0)
    for x in (3.51,out_end):
        annulus(b,'Output_guard_end',(x,1.05,0),'x',.115,.285,.025,iron)
    b.box('Starter_grounded_pad',(3.18,.10,-1.03),(.80,.20,.62),concrete)
    b.box('Starter_mount',(3.18,.37,-1.03),(.56,.34,.48),iron)
    b.cyl('Starter_motor_body',(3.18,.76,-1.05),.23,.55,iron,axis='z')
    b.cyl('Starter_overrunning_clutch',(3.18,.76,-.67),.15,.22,iron,axis='z')
    def turning():
        b.cyl('Turning_gear_input',(3.18,.76,-.56),.06,.25,WORKING,axis='z')
        b.beam('Turning_gear_release_lever',(3.36,.90,-1.02),(3.36,1.18,-1.12),.035,iron)
    moving(b,'TurningGear',(3.18,.76,-.56),turning)


def exhaust_stack(b):
    axial_tube(b,'Exhaust_short_diffuser',-2.00,-1.60,.76,.72,LAGGING)
    exact_elbow(b,'Exhaust_folded_duct',[(-2.00,1.90,0),(-3.00,1.90,0),(-3.00,1.90,-1.75),(-3.00,3.20,-1.75)],.76,LAGGING,.80)
    body=annulus(b,'Exhaust_common_selector_body',(-3,3.20,-1.75),'y',.70,.76,.70,LAGGING)
    port=next(p for p in SPEC['ports'] if p['id']=='exhaust_out')
    r=asset_contract.fitting(port,TOKENS.data).get('radius_m',.21)
    bore(b,body,(-3,3.20,-2.45),r+.015,.80,'z')
    back=port_back('exhaust_out')
    length=abs(back[2]+1.75)
    branch=annulus(b,'Exhaust_export_branch',(-3,3.20,(-1.75+back[2])/2),'z',r-.035,r,length,LAGGING)
    # This welded socket overlaps both the curved selector wall and branch
    # jacket, closing the clearance around the drilled branch penetration.
    annulus(b,'Exhaust_branch_welded_socket',(-3,3.20,-2.49),'z',r-.003,r+.060,.13,iron)
    annulus(b,'Stack_lower_transition',(-3,3.62,-1.75),'y',.55,.70,.20,LAGGING)
    stack=annulus(b,'Stack_open_vertical_shell',(-3,(3.70+8.55)/2,-1.75),'y',.55,.60,8.55-3.70,LAGGING)
    # Complementary butterfly dampers in the displayed stack-open/export-closed
    # rest pose. These are actual internal discs with through-wall spindles.
    bore(b,branch,(-3,3.20,-2.50),.025,.55,'x')
    bore(b,stack,(-3,4.35,-1.75),.032,1.40,'x')
    b.cyl('Exhaust_export_closed_flap',(-3,3.20,-2.50),r-.037,.020,WORKING,axis='z')
    b.cyl('Exhaust_export_flap_spindle',(-2.99,3.20,-2.50),.020,.48,WORKING,axis='x')
    b.cyl('Stack_open_butterfly_flap',(-3,4.35,-1.75),.543,.025,WORKING,axis='z')
    b.cyl('Stack_flap_spindle',(-2.79,4.35,-1.75),.025,1.82,WORKING,axis='x')
    for x in (-3.62,-2.38):
        annulus(b,'Stack_flap_gland', (x,4.35,-1.75),'x',.028,.065,.11,iron)
    # Enclosed quarter-turn transfer joins the small branch spindle to the
    # common actuator, while the stack's external crank is linked above it.
    b.cyl('Export_selector_extension',(-2.52,3.20,-2.50),.020,.64,WORKING,axis='x')
    for z in (-2.50,-1.75):
        b.box('Selector_transfer_gearcase',(-2.20,3.20,z),(.12,.12,.12),iron)
    b.cyl('Selector_transfer_shaft',(-2.20,3.20,-2.125),.021,.75,WORKING,axis='z')
    b.beam('Selector_stack_crank',(-1.98,4.35,-1.75),(-1.98,4.15,-1.56),.035,iron)
    b.beam('Selector_stack_link',(-1.98,4.15,-1.56),(-1.98,3.00,-1.56),.025,iron)
    b.beam('Selector_stack_lower_link',(-1.98,3.00,-1.56),(-2.12,3.00,-1.56),.035,iron)
    for y in (3.72,5.30,6.95,8.48):
        annulus(b,'Stack_stay_band',(-3,y,-1.75),'y',.595,.635,.085,iron)
    # Independent portal legs stay outside the large folded elbow envelope.
    for x in (-3.88,-2.12):
        for z in (-2.65,-.85):
            b.box('Stack_concrete_foot',(x,.10,z),(.16,.20,.28),concrete)
            b.box('Stack_portal_leg',(x,1.82,z),(.09,3.44,.09),iron)
        b.beam('Stack_portal_brace',(x,.35,-2.65),(x,3.40,-.85),.045,iron)
        b.box('Stack_top_support_beam',(x,3.50,-1.75),(.11,.13,1.90),iron)
    for z in (-2.65,-.85):
        b.box('Stack_top_crossbeam',(-3,3.50,z),(1.85,.13,.10),iron)
    for x in (-3.88,-2.12):
        b.beam('Stack_saddle_stay',(x,3.55,-1.75),(-3+(.61 if x>-3 else -.61),3.72,-1.75),.07,iron)
    for i in range(3):
        theta=i*math.tau/3
        b.box('Stack_cowl_standoff',(-3+.54*math.cos(theta),8.67,-1.75+.54*math.sin(theta)),(.035,.25,.035),iron)
    # Open rain gap and a separate conical cap; the stack is not plugged.
    count=lod_pick(b,24,16,10)
    verts=[(-3+.79*math.cos(i*math.tau/count),8.78,-1.75+.79*math.sin(i*math.tau/count)) for i in range(count)]
    verts +=[(-3,9.0,-1.75)]
    surface(b,'Stack_rain_cowl',verts,[(i,(i+1)%count,count) for i in range(count)],iron,True)
    # Selector links to an accessible ground actuator; no permanently open tee.
    b.cyl('Exhaust_selector_pivot',(-2.20,3.20,-1.75),.075,.16,iron,axis='x')
    b.beam('Exhaust_selector_lever',(-2.12,3.20,-1.75),(-2.12,3.0,-1.56),.045,iron)
    b.box('Selector_ground_pad',(-2.02,.06,-1.68),(.30,.12,.32),concrete)
    b.box('Selector_control_stand',(-2.02,.71,-1.68),(.075,1.18,.075),iron)
    b.beam('Selector_pull_rod',(-2.12,3.0,-1.56),(-2.12,1.25,-1.56),.025,iron)
    b.beam('Selector_lower_bellcrank',(-2.12,1.25,-1.56),(-2.02,1.25,-1.68),.035,iron)
    handwheel(b,'Exhaust_selector_handle',(-1.96,1.25,-1.68),'x',.13,iron)


def rectangular_funnel(b):
    # Offset from the filter footprint to a thin axial throat: the shaft lives
    # in the independent centrebody below, never through solid filter media.
    rings=[[(.40,4.40,-.75),(2.60,4.40,-.75),(2.60,4.40,.75),(.40,4.40,.75)],
           [(1.60,3.20,-.45),(2.10,3.20,-.45),(2.10,3.20,.45),(1.60,3.20,.45)]]
    vs=rings[0]+rings[1];faces=[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    surface(b,'Intake_offset_hopper',vs,faces,blue,False)
    for x in (1.62,2.08):b.box('Intake_vertical_throat_side',(x,2.90,0),(.04,.64,.90),stainless)
    for z in (-.43,.43):b.box('Intake_vertical_throat_side',(1.85,2.90,z),(.50,.64,.04),stainless)
    for yy in (2.76,2.86,2.96,3.06,3.16):
        for x in (1.59,2.11):b.box('Intake_rectangular_bellows',(x,yy,0),(.045,.04,.99),cable_black)
        for z in (-.47,.47):b.box('Intake_rectangular_bellows',(1.85,yy,z),(.56,.04,.045),cable_black)


def filter_house(b):
    for x in (.40,2.60):
        for z in (-1.00,1.00):
            b.box('Filter_concrete_foot',(x,.10,z),(.30,.20,.30),concrete)
            b.box('Filter_support_leg',(x,2.25,z),(.11,4.30,.11),iron)
            b.beam('Filter_top_outrigger',(x,4.35,z),(x,4.35,.75 if z>0 else -.75),.12,iron)
        b.box('Filter_crosshead',(x,4.35,0),(.13,.13,1.62),iron)
    for z in (-1.,1.):
        b.beam('Filter_frame_brace',(.40,.45,z),(2.60,4.25,z),.055,iron)
        b.box('Filter_top_longitudinal',(1.50,4.35,z),(2.31,.13,.12),iron)
    # Doors sit on the north landing at4.4m. Upper red is a meaningful power
    # identity block; steel weather hoods, frames and roof remain distinct.
    for x in (.40,2.60):b.box('Filter_red_end_panel',(x,5.60,0),(.055,2.40,1.50),blue)
    b.box('Filter_red_north_panel',(1.50,5.60,-.75),(2.20,2.40,.055),blue)
    b.box('Filter_front_filter_media',(1.50,5.60,.69),(2.08,2.22,.065),iron)
    for yy in (4.48,5.20,5.92,6.72):
        b.box('Filter_red_header',(1.50,yy,.76),(2.20,.12,.10),blue)
    for yy in (4.85,5.57,6.29):
        b.box('Filter_louver_slot',(1.50,yy,.74),(1.98,.40,.07),cable_black)
        ob=b.box('Filter_weather_hood',(1.50,yy+.13,.91),(2.18,.055,.52),blue)
        centre=Vector(xyz((1.50,yy+.13,.91)))
        rotation=Matrix.Rotation(math.radians(24),3,'X')
        for vertex in ob.data.vertices:
            vertex.co=centre+rotation@(vertex.co-centre)
        ob.data.update()
        for x in (.44,2.56):b.beam('Filter_hood_support',(x,yy+.23,.75),(x,yy+.02,1.10),.035,iron)
    b.box('Filter_roof',(1.50,6.77,0),(2.30,.06,1.61),blue)
    for x in (.40,2.60):
        for z in (-.75,.75):b.box('Filter_corner_frame',(x,5.60,z),(.09,2.45,.09),iron)
    for y in (4.40,6.79):
        for z in (-.76,.76):b.box('Filter_horizontal_frame',(1.50,y,z),(2.30,.08,.08),iron)
    b.box('Filter_door_reveal',(1.60,5.36,-.789),(.84,1.92,.025),iron)
    b.box('Filter_door_leaf',(1.60,5.36,-.815),(.76,1.84,.035),cabinet_grey)
    b.cyl('FilterDoor_Handle',(1.90,5.39,-.86),.025,.15,iron,axis='y')
    for yy in (4.65,6.05):b.box('Filter_door_hinge',(1.22,yy,-.84),(.055,.11,.05),iron)
    rectangular_funnel(b)


def rails(b,name,points,floor,top=1.10):
    for x,z in points:
        b.box(name+'_post',(x,floor+top/2,z),(.04,top,.04),iron)
        b.box(name+'_seat',(x,floor+.012,z),(.09,.024,.09),iron,bevel=0)
    for p,q in zip(points,points[1:]):
        # Thin vertical kickplates retain an actual clear walking width.
        assert abs(p[0]-q[0])<1e-5 or abs(p[1]-q[1])<1e-5
        b.box(name+'_kickplate',((p[0]+q[0])/2,floor+.045,(p[1]+q[1])/2),
              (abs(q[0]-p[0])+.025,.08,abs(q[1]-p[1])+.025),iron,bevel=0)
        for y in (top*.5,top):
            b.beam(name+'_rail',(p[0],floor+y,p[1]),(q[0],floor+y,q[1]),.035,safety_yellow if y==top else iron)


def service_access(b):
    b.box('ServiceWalkway_Deck',(-.325,1.15,1.70),(2.65,.10,.90),iron,bevel=0)
    for z in (1.30,2.10):
        b.box('Walkway_longitudinal_beam',(-.325,1.04,z),(2.65,.12,.075),iron)
        for x in (-1.57,.92):
            b.box('Walkway_ground_pad',(x,.07,z),(.20,.14,.20),concrete)
            b.box('Walkway_leg',(x,.61,z),(.065,.94,.065),iron)
    rails(b,'Accent_01_WalkwayOuter',[(-1.61,1.27),(-1.61,2.13),(-.35,2.13),(.96,2.13)],1.20)
    rails(b,'Accent_01_WalkwayInner',[(-1.61,1.27),(-.40,1.27),(.96,1.27)],1.20)
    for i in range(8):
        x=3.20-.30*i;y=.15*(i+1)
        b.box('ServiceStair_Tread_%02d'%i,(x,y-.035,1.70),(.30,.07,.90),iron,bevel=0)
        for z in (1.31,2.09):
            stringer_y=.04+(3.33-x)*(1.06/2.37)
            low=max(0,min(y-.16,stringer_y-.055))
            high=max(y-.08,stringer_y+.045)
            b.box('ServiceStair_TreadSeat',(x,y-.085,z),(.22,.03,.08),iron)
            b.box('ServiceStair_RiserSupport',(x,(low+high)/2,z),(.035,high-low,.035),iron)
    for z in (1.29,2.11):
        b.beam('ServiceStair_Stringer',(3.33,.04,z),(.96,1.10,z),.09,iron)
        b.box('ServiceStair_GroundFoot',(3.28,.025,z),(.24,.05,.17),iron)
        for x,y in ((3.20,.15),(2.30,.60),(1.10,1.20)):
            rail_top=1.25+(3.30-x)*(1.05/2.34)
            post_top=max(y+1.10,rail_top+.018)
            b.box('ServiceStair_RailPost',(x,(y+post_top)/2,z),(.035,post_top-y,.035),iron)
        for offset in (.55,1.10):
            b.beam('Accent_01_StairRail',(3.30,.15+offset,z),(.96,1.20+offset,z),.035,safety_yellow if offset>1 else iron)
    # Filter landing; no floor extends over the adjacent climb column.
    b.box('FilterLanding_Deck',(1.525,4.35,-1.625),(1.15,.10,1.75),iron,bevel=0)
    for x in (1.02,2.03):
        b.box('FilterLanding_LongBeam',(x,4.24,-1.625),(.08,.12,1.75),iron)
        for z in (-2.43,-1.00):
            b.box('FilterLanding_GroundPad',(x,.08,z),(.18,.16,.18),concrete)
            b.box('FilterLanding_Leg',(x,2.20,z),(.065,4.08,.065),iron)
        b.beam('FilterLanding_Brace',(x,.40,-2.43),(x,4.20,-1.00),.045,iron)
    rails(b,'Accent_01_FilterLanding',[(.99,-.79),(.99,-2.46),(2.06,-2.46)],4.40)
    rails(b,'Accent_01_FilterLandingShort',[(2.06,-.79),(2.06,-1.51)],4.40)
    # Gate is visibly parked outward at90deg, leaving a westward side exit.
    b.box('FilterLanding_GateJamb',(2.06,4.95,-1.51),(.045,1.10,.045),iron)
    for yy in (4.95,5.45):b.beam('FilterLanding_ParkedGate',(2.06,yy,-1.51),(3.00,yy,-1.51),.035,safety_yellow if yy>5.4 else iron)
    b.box('FilterLanding_GateEnd',(3.00,4.95,-1.51),(.035,1.0,.035),iron)
    for x in (2.20,2.80):
        b.box('FilterLadder_Foot',(x,.035,-2.00),(.16,.07,.20),iron)
        b.box('FilterLadder_Stile',(x,2.225,-2.00),(.045,4.35,.055),iron)
        b.box('FilterLadder_Handhold',(x,4.95,-2.00),(.045,1.10,.055),safety_yellow)
        for yy in (1.30,2.80,4.30):
            b.beam('FilterLadder_StandOff',(x,yy,-2.00),(x,yy,-1.50),.035,iron)
    for i in range(15):
        y=.29+4.06*i/14
        b.box('FilterLadder_Rung_%02d'%i,(2.50,y,-2.00),(.60,.035,.085),iron,bevel=0)
    # The ladder has its own two anchored uprights behind the climb plane.
    for x in (2.20,2.80):
        b.box('FilterLadder_BackAnchorFoot',(x,.05,-1.50),(.16,.10,.18),concrete)
        b.box('FilterLadder_BackAnchor',(x,2.20,-1.50),(.06,4.30,.06),iron)


def fuel_system(b):
    b.box('Fuel_skid_pad',(-2.65,.075,2.02),(1.35,.15,1.36),concrete)
    b.box('Fuel_skid_frame',(-2.65,.20,2.02),(1.23,.10,1.24),iron)
    ports={alias:next(p for p in SPEC['ports'] if p['id']==alias or p['id'].endswith('__'+alias))
           for alias in ('fuel_gas_in','fuel_liquid_in')}
    for index,key in enumerate(('fuel_gas_in','fuel_liquid_in')):
        p=port_back(ports[key]);z=p[2]
        end=(-2.10,.65,z)
        pipe(b,'Gas_feed' if index==0 else 'Liquid_feed',[p,end],.065,stainless)
        for x in (-3.25,-2.70,-2.20):
            b.box('Fuel_pipe_stand',(x,.43,z),(.06,.36,.06),iron)
            b.box('Fuel_pipe_stand_foot',(x,.265,z),(.14,.03,.14),iron)
        if index==0:
            b.cyl('Gas_filter_body',(-3.15,.81,z),.13,.40,iron)
            for x in (-2.75,-2.38):
                valve(b,'Gas_double_block', (x,.65,z),'x',.065,stem='y',stem_length=.32,wheel_r=.115,m=iron)
            pipe(b,'Gas_closed_bleed',[(-2.56,.65,z),(-2.56,1.05,z),(-2.95,1.05,z),(-2.95,.89,z)],.018,stainless)
            b.cyl('Gas_control_valve_body',(-2.20,.65,z),.10,.19,iron,axis='x')
            b.cyl('Gas_control_valve_stem',(-2.20,.85,z),.028,.30,iron)
            b.box('Gas_control_positioner',(-2.20,1.10,z),(.18,.23,.17),cabinet_grey)
        else:
            b.cyl('Liquid_strainer',(-3.14,.82,z),.11,.35,iron)
            b.box('Liquid_fuel_pump',(-2.63,.67,z),(.24,.25,.20),iron)
            b.box('Liquid_pump_mount',(-2.63,.40,z),(.28,.30,.24),iron)
            b.cyl('Liquid_pump_motor',(-2.87,.61,z),.10,.24,iron,axis='x')
            b.box('Liquid_motor_mount',(-2.87,.39,z),(.27,.28,.20),iron)
            # A sealed right-angle stem extension presents the control on the
            # south face, beyond the gas row, without entering the deck area.
            b.box('Liquid_selector_bevel_box',(-2.17,1.15,z),(.10,.10,.10),iron)
            b.cyl('Liquid_selector_cross_shaft',(-1.985,1.15,z),.022,.37,iron,axis='x')
            b.box('Liquid_selector_outer_bevel_box',(-1.80,1.15,z),(.09,.09,.09),iron)
            b.cyl('Liquid_selector_remote_shaft',(-1.80,1.15,(z+2.80)/2),.022,2.80-z,iron,axis='z')
            b.box('Liquid_selector_front_stand',(-1.80,.69,2.72),(.045,.92,.045),iron)
            b.box('Liquid_selector_front_foot',(-1.80,.12,2.72),(.18,.24,.18),concrete)
            annulus(b,'Liquid_selector_front_bearing',(-1.80,1.15,2.72),'z',.024,.055,.08,iron)
            handwheel(b,'Liquid_changeover_handle',(-1.80,1.15,2.80),'z',.12,iron)
            b.cyl('Liquid_changeover_stem',(-2.17,.90,z),.025,.50,iron)
    # Separate inlet runs meet only at the explicitly enclosed changeover block.
    b.box('Fuel_changeover_manifold',(-1.98,.69,1.98),(.22,.22,.65),iron)
    for key in ('fuel_gas_in','fuel_liquid_in'):
        z=port_back(ports[key])[2]
        pipe(b,'Fuel_to_changeover_'+key,[(-2.10,.65,z),(-1.98,.65,z),(-1.98,.69,1.98)],.055,stainless)
    pipe(b,'Fuel_common_manifold_feed',[(-1.98,.69,1.98),(-1.98,.69,1.20),(.02,.69,1.20),(.02,AXLE,1.20)],.035,stainless)
    b.box('Fuel_gauge_board',(-2.55,1.35,2.53),(.78,.29,.09),iron)
    for x in (-2.76,-2.34):dial(b,'Fuel_ground_gauge',(x,1.38,2.59),'z',.07)
    for x in (-2.88,-2.22):b.box('Fuel_board_support',(x,.80,2.50),(.045,1.15,.045),iron)


def oil_and_controls(b):
    b.box('Oil_console_pad',(-.10,.075,-2.00),(2.00,.15,1.15),concrete)
    b.box('Oil_tank',(-.35,.60,-1.96),(.92,.90,.72),iron)
    b.box('Oil_filter_mount_bridge',(-.25,1.045,-1.92),(.95,.04,.45),iron)
    b.cyl('Oil_ground_fill',(-.35,1.15,-2.38),.06,.14,iron,axis='z')
    pipe(b,'Oil_fill_neck',[(-.35,1.02,-2.15),(-.35,1.15,-2.15),(-.35,1.15,-2.38)],.035,stainless)
    for x in (-.55,.05):
        b.cyl('Oil_duplex_filter',(x,1.22,-1.92),.12,.35,stainless)
        b.box('Oil_circulation_pump',(x,.36,-2.39),(.22,.20,.18),iron)
        b.box('Oil_pump_foot',(x,.21,-2.39),(.25,.10,.22),iron)
        pipe(b,'Oil_pump_suction',[(x,.36,-2.28),(x,.36,-2.39)],.023,stainless)
        pipe(b,'Oil_pump_discharge_to_filter',[(x,.36,-2.46),(x,.36,-2.50),(x,1.10,-2.50),(x,1.10,-1.92)],.022,stainless)
        pipe(b,'Oil_filter_outlet',[(x,1.30,-1.92),(x,1.30,-1.65)],.023,stainless)
        for yy in (.65,.95):
            b.beam('Oil_discharge_pipe_bracket',(x,yy,-2.32),(x,yy,-2.50),.025,iron)
    b.box('Oil_duplex_changeover_block',(-.25,1.30,-1.65),(.20,.15,.15),iron)
    b.box('Oil_changeover_support',(-.25,1.15,-1.65),(.06,.20,.08),iron)
    b.cyl('Oil_changeover_stem',(-.25,1.36,-1.65),.025,.12,iron)
    b.beam('Oil_filter_changeover_handle',(-.25,1.42,-1.65),(-.25,1.42,-2.36),.035,iron)
    pipe(b,'Oil_filtered_header',[(-.55,1.30,-1.65),(.05,1.30,-1.65)],.025,stainless)
    dial(b,'Oil_ground_gauge',(.05,1.24,-2.45),'-z',.08)
    pipe(b,'Oil_gauge_connection',[(.05,1.24,-1.92),(.05,1.24,-2.42)],.014,stainless)
    cooler=b.box('Oil_cooler_body',(.60,.89,-1.98),(.58,1.08,.85),iron)
    bore(b,cooler,(.60,.91,-2.40),.260,.22,'z',minimum_segments=32)
    b.box('Oil_cooler_foot',(.60,.25,-1.98),(.54,.20,.72),iron)
    mesh_grid(b,'Oil_cooler_guard',.31,.89,.40,1.36,-2.45,'xy')
    def fan():
        b.cyl('OilCoolerFan_Hub',(.60,.91,-2.39),.07,.07,iron,axis='z')
        for i in range(6):
            a=i*math.tau/6
            b.beam('OilCoolerFan_Blade',(.60,.91,-2.39),(.60+.23*math.cos(a),.91+.23*math.sin(a),-2.39),.045,iron)
    moving(b,'OilCoolerFan',(.60,.91,-2.39),fan)
    pipe(b,'Oil_filtered_to_cooler',[(-.25,1.30,-1.65),(.20,1.30,-1.65),(.20,1.15,-1.65),(.33,1.15,-1.65)],.025,stainless)
    pipe(b,'Oil_cooler_to_supply',[(.33,.55,-1.70),(.18,.55,-1.70),(.18,.64,-1.70),(.18,.64,-.80)],.028,stainless)
    for x in (-1.15,1.10,2.65):
        pipe(b,'Oil_bearing_supply',[(x,.64,-.80),(x,1.38,-.80),(x,1.38,-.35)],.022,stainless)
        pipe(b,'Oil_bearing_return',[(x,1.22,-.35),(x,.52,-.72)],.026,stainless)
    pipe(b,'Oil_supply_header',[(-1.15,.64,-.80),(2.65,.64,-.80)],.028,stainless)
    pipe(b,'Oil_return_header',[(-1.15,.52,-.72),(2.65,.52,-.72)],.031,stainless)
    pipe(b,'Oil_return_to_tank',[(.02,.52,-.72),(.02,.52,-1.60)],.031,stainless)
    for x in (-1.15,.20,1.60,2.65):
        b.box('Oil_pipe_rack_pad',(x,.10,-.80),(.20,.20,.20),concrete)
        b.box('Oil_pipe_rack_foot',(x,.215,-.80),(.12,.03,.12),iron)
        b.box('Oil_pipe_rack_post',(x,.42,-.80),(.03,.38,.03),iron)
        b.beam('Oil_return_clip',(x,.52,-.80),(x,.52,-.72),.025,iron)
    b.box('Controls_ground_pad',(2.56,.06,2.53),(.83,.12,.50),concrete)
    for x in (2.25,2.87):b.box('Controls_leg',(x,.62,2.53),(.055,1.12,.055),iron)
    b.box('Accent_03_AnaloguePanel',(2.56,1.38,2.53),(.78,.78,.23),cabinet_grey)
    for x in (2.34,2.58,2.80):dial(b,'Control_ground_dial',(x,1.54,2.66),'z',.073)
    for x in (2.38,2.72):
        b.cyl('Control_ground_handle',(x,1.20,2.69),.035,.055,iron,axis='z')
    pipe(b,'Accent_02_ControlCable',[(2.56,1.02,2.47),(2.56,.38,2.47),(2.56,.38,.84),(-2.25,.38,.84),(-2.25,.38,2.25),(-2.25,1.0,2.25)],.028,cable_black)
    pipe(b,'Starter_control_cable',[(2.56,.38,.84),(3.44,.38,.84),(3.44,.38,-1.03),(3.35,.38,-1.03),(3.35,.76,-1.03)],.023,cable_black)
    b.box('Control_cable_tray',(.25,.34,.84),(5.04,.07,.13),iron)
    b.box('Control_beacon_post',(2.76,1.94,2.53),(.05,.42,.05),iron)
    for y,mat in ((2.18,beacon_green),(2.27,beacon_amber),(2.36,beacon_red)):
        b.cyl('Accent_04_StackLight',(2.76,y,2.53),.065,.075,mat)
        b.cyl('Stacklight_divider',(2.76,y+.042,2.53),.073,.014,iron)


def build(b):
    base_supports(b)
    turbine_core(b)
    intake_and_reduction(b)
    exhaust_stack(b)
    filter_house(b)
    service_access(b)
    fuel_system(b)
    oil_and_controls(b)
    finish(b)
    # Emit the standard fittings once, then seat only the near-LOD west bank
    # bolt heads six millimetres inboard; the shared mating faces stay exact.
    for port in SPEC['ports']:
        port_fitting(b,port)
    for ob in b.col.objects:
        if ob.get('port_part')=='bolt' and str(ob.get('port_fitting','')).startswith('fuel_area__'):
            ob.location.x+=.006


export_candidate(build,port_markers())
