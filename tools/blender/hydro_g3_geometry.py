"""Pipe-fed horizontal Kaplan with an owner-requested front runner section.
The rear shell and connected pipes remain; the visual opening is not a simulated leak.
"""
import math
from mathutils import Vector
from curved_shapes import segments
import industrial_finishes


def hollow_sweep(b, e, name, path, radius, wall, material):
    """Continuous open-ended shell with parallel-transported rings and real wall thickness."""
    n=segments(max(radius,.82),b.lod,28 if b.lod=='near' else 16 if b.lod=='medium' else 10)
    verts=[];previous=None
    for j,point in enumerate(path):
        p=Vector(point);t=(Vector(path[min(j+1,len(path)-1)])-Vector(path[max(0,j-1)])).normalized()
        u=Vector((0,1,0)) if previous is None else previous-t*previous.dot(t)
        if u.length<.01:u=t.cross(Vector((1,0,0)))
        u.normalize();v=t.cross(u).normalized();previous=u
        for r in (radius,radius-wall):
            for k in range(n):verts.append(tuple(p+(u*math.cos(k*math.tau/n)+v*math.sin(k*math.tau/n))*r))
    faces=[]
    for j in range(len(path)-1):
        for k in range(n):
            a=j*2*n+k;c=j*2*n+(k+1)%n
            faces.extend([(a,c,c+2*n,a+2*n),(a+n,a+3*n,c+3*n,c+n)])
    for j in (0,len(path)-1):
        for k in range(n):
            a=j*2*n+k;c=j*2*n+(k+1)%n;faces.append((a,a+n,c+n,c))
    return e['surface'](b,name,verts,faces,material,True)


def build(b,e):
    import bpy
    box=e['lbox'];bar=e['lbar'];surface=e['surface'];ann=e['annulus'];shaft=e['shaft'];rev=e['revolve']
    iron=e['iron'];paint=e['blue'];stone=e['refractory'];steel=e['stainless'];grey=e['cabinet_grey']
    near=b.lod=='near';detail=b.lod!='far';Y=1.05;n=segments(.70,b.lod,20 if near else 14 if detail else 10)
    def block(name,p,s,m=iron):return box(b,name,p,s,m)
    def ring(name,p,axis,ri,ro,w,m=iron):return ann(b,name,p,axis,ri,ro,w,m,n=segments(max(ro,.82),b.lod,28 if near else 16 if detail else 10))
    def bolt(name,p,axis='y',r=.025,h=.06):return b.cyl(name,p,r,h,iron,axis=axis,n=6)
    def bolted(name,x,ri=.69,ro=.78,w=.075):
        ring(name,(x,Y,0),'x',ri,ro,w,paint)
        if detail:
            for k in range(12 if near else 6):
                a=math.tau*k/(12 if near else 6);bolt(name+'_stud',(x,Y+.716*math.cos(a),.716*math.sin(a)),'x')
    # Individual foundations leave visible dry service space and a separate wet discharge.
    for x in (-2.60,-1.32):
        block('Wet_intake_concrete_foot',(x,-.385,0),(.70 if x<-2 else .58,1.19,1.82),stone)
        block('Intake_saddle_stem',(x,.275,0),(.62,.13,1.35),stone)
        # Curved cradle exactly follows the outside of the barrel; not a flat block through it.
        from waterwheel_geometry import arc_x
        arc_x(b,surface,'Cast_cradle',x,Y,0,.695,.78,.42,math.pi*.50,math.pi*1.50,iron)
    block('Shaft_foundation',(1.85,.09,0),(1.90,.18,1.08),stone)
    for x in (1.0,2.45):block('Journal_concrete_pier',(x,.41,0),(.48,.64,.64),stone)
    # Real open inlet and closed barrel; no decorative inlet pond.
    ring('Inlet_pipe',(-2.42,Y,0),'x',.62,.69,.84,paint)
    # Rear/north half remains; south/viewer-facing half exposes the working rotor.
    # arc_x closes the sector edges and preserves real wall thickness at every LOD.
    arc_x(b,surface,'Runner_rear_casing',-1.45,Y,0,.60,.69,1.10,math.pi,math.tau,paint)
    for x in (-2.88,-2.18,-1.96,-.90):bolted('Pressure_flange',x)
    # The kit labels a full-size opening; our own annular fitting keeps its bore genuinely open.
    e['port_fitting'](b,'water_in',own_body=True)
    ring('Intake_socket',(-2.92,Y,0),'x',.62,.775,.16,iron)
    # Wicket gate ring and synchronising link ring (fixed operating setting).
    ring('Wicket_regulating_ring',(-2.37,Y,0),'x',.69,.80,.06,iron)
    for k in range(10 if detail else 6):
        a=math.tau*k/(10 if detail else 6)
        cy=Y+.72*math.cos(a);cz=.72*math.sin(a)
        if detail:bolt('Wicket_link_pin',(-2.37,cy,cz),'x',.027,.10)
        # Internal stationary guide vane, safely ahead of the runner nose.
        c=Vector((-2.52,Y,0));u=Vector((0,math.cos(a),math.sin(a)));v=Vector((0,-math.sin(a),math.cos(a)))
        pts=[]
        for xx in (-.12,.12):
            for r in (.28,.605):
                for thickness in (-.012,.012):pts.append(tuple(c+Vector((xx,0,0))+u*r+v*(xx*.32+thickness)))
        surface(b,'Guide_vane',pts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],steel)
    # Hollow draft elbow bends south. The shaft exits through a bored pressure gland.
    steps=20 if near else 12 if detail else 8
    path=[(-.9+.9*math.cos(-math.pi/2+j*math.pi/2/steps),Y,.9+.9*math.sin(-math.pi/2+j*math.pi/2/steps)) for j in range(steps+1)]+[(0,Y,2.97)]
    shell=hollow_sweep(b,e,'Draft_elbow',path,.69,.07,paint)
    cutter=b.cyl('Shaft_bore_tool',(.25,Y,0),.115,1.25,iron,axis='x',n=32 if near else 20)
    bpy.context.view_layer.objects.active=shell
    mod=shell.modifiers.new('Bored shaft passage','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cutter,do_unlink=True)
    from curved_shapes import smooth
    smooth(shell)
    ring('Draft_shaft_sleeve',(.50,Y,0),'x',.115,.15,.56,iron)
    ring('Draft_shaft_seal',(.78,Y,0),'x',.110,.205,.10,paint)
    if detail:
        for k in range(6):
            a=k*math.tau/6;bolt('Gland_stud',(.845,Y+.175*math.cos(a),.175*math.sin(a)),'x',.015,.05)
    ring('Discharge_flange',(0,Y,2.90),'z',.69,.775,.14,paint)
    e['port_fitting'](b,'water_out',own_body=True)
    if detail:
        for k in range(12):
            a=k*math.tau/12;bolt('Discharge_stud',(0+.72*math.cos(a),Y+.72*math.sin(a),2.90),'z')
    # Elbow support is a circular cradle and footing, with no obstruction in the bore.
    block('Draft_footing',(0,.105,1.72),(1.83,.21,.75),stone)
    block('Draft_saddle',(0,.29,1.72),(1.48,.16,.44),stone)
    ring('Draft_support_band',(0,Y,1.72),'z',.694,.76,.20,iron)
    # The one moving assembly is coaxial; no guessed open gearing or floating transmission.
    e['port_fitting'](b,'mechanical_out',own_body=True)
    def rotor():
        b.cyl('Output_half_coupling',(2.96,Y,0),.21,.08,steel,axis='x',n=20 if near else 12)
        shaft(b,'Kaplan_output_shaft',(-1.70,Y,0),(2.96,Y,0),.092,steel)
        rev(b,'Runner_hub',[(-2.17,.01),(-2.12,.13),(-2.0,.21),(-1.86,.255),(-1.2,.255),(-1.05,.20),(-.99,.094)],(0,Y,0),'x',steel,n)
        for k in range(4):
            a=k*math.tau/4
            shaft(b,'Blade_pitch_trunnion',(-1.54,Y+.22*math.cos(a),.22*math.sin(a)),(-1.54,Y+.27*math.cos(a),.27*math.sin(a)),.085,steel)
        # Twisted hydrofoil shells: finite thickness and rounded chord distribution.
        radial=9 if near else 6 if detail else 4;chord=10 if near else 7 if detail else 5
        for blade in range(4):
            base=blade*math.tau/4;verts=[]
            for side in (-1,1):
                for j in range(radial):
                    t=j/(radial-1);r=.235+.345*t;beta=-.62+.28*t;span=.44-.12*t
                    for k in range(chord):
                        c=k/(chord-1);offset=(c-.5)*span
                        # Chord turns toward -azimuth as it advances downstream (+X),
                        # so flow deflection delivers positive-X torque.
                        # Both blade tips retain casing clearance.
                        thick=.014*math.sin(math.pi*c)+.003
                        x=-1.54+offset*math.cos(beta)+side*thick*math.sin(beta)
                        tangent=offset*math.sin(beta)-side*thick*math.cos(beta)
                        theta=base+tangent/r
                        verts.append((x,Y+r*math.cos(theta),r*math.sin(theta)))
            faces=[];count=radial*chord
            for side in range(2):
                for j in range(radial-1):
                    for k in range(chord-1):
                        a=side*count+j*chord+k;faces.append((a,a+1,a+chord+1,a+chord) if side==0 else (a,a+chord,a+chord+1,a+1))
            boundary=list(range(chord))+[j*chord+chord-1 for j in range(1,radial)]+list(range(count-2,count-chord-1,-1))+[j*chord for j in range(radial-2,0,-1)]
            for a,c in zip(boundary,boundary[1:]+boundary[:1]):faces.append((a,c,c+count,a+count))
            surface(b,'Kaplan_blade',verts,faces,steel,True)
        if detail:
            for x in (1.38,2.72):ring('Shaft_collar',(x,Y,0),'x',.091,.125,.075,steel)
    e['moving'](b,'KaplanRotor',(0,Y,0),rotor)
    for x in (1.0,2.45):
        block('Journal_sole',(x,.75,0),(.52,.055,.56),paint)
        ring('Journal_bore',(x,Y,0),'x',.110,.205,.29,paint)
        for zz in (-.19,.19):
            block('Journal_leg',(x,.855,zz),(.29,.19,.13),paint)
            if detail:bolt('Journal_anchor',(x,.805,zz),r=.026,h=.11)
        if detail:b.cyl('Journal_oiler',(x,1.285,0),.035,.085,iron,n=8)
    # Hydraulic regulation cabinet, reachable at ground level on the north service side.
    block('Control_plinth',(-.35,.10,-1.65),(1.20,.20,.84),stone)
    block('Governor_cabinet',(-.35,.88,-1.65),(1.02,1.36,.67),grey)
    block('Cabinet_recess',(-.35,.90,-2.0),(.88,1.18,.025),iron)
    block('Cabinet_door',(-.35,.90,-2.02),(.83,1.13,.035),grey)
    if detail:
        block('Cabinet_handle',(-.05,1.0,-2.056),(.035,.20,.055),steel)
        for yy in (.48,.57,.66):block('Cabinet_louvre',(-.35,yy,-2.044),(.56,.024,.025),iron)
        e['gauge'](b,'Pressure_gauge',(-.35,1.30,-2.055),'z',.095,.025)
    # External gate actuator aligned with, and pinned to, the regulating ring.
    shaft(b,'Gate_servo_body',(-2.85,1.85,0),(-2.65,1.85,0),.095,paint)
    shaft(b,'Gate_servo_rod',(-2.65,1.85,0),(-2.37,1.85,0),.035,steel)
    for x in (-2.80,-2.70):block('Servo_bracket',(x,1.74,0),(.08,.22,.12),iron)
    if detail:
        for k in range(2):e['pipe'](b,'Hydraulic_line',[(-.70+k*.12,1.5,-1.3),(-1.8+k*.12,1.5,-.9),(-2.80+k*.10,1.85,-.10)],.018,iron,bend=.12)
    # Maintenance gantry: grounded columns, clear of the pressure envelope and access controls.
    for zz in (-1.15,1.15):
        block('Wet_gantry_foot',(-1.35,-.405,zz),(.50,1.15,.42),stone)
        block('Gantry_anchor_plate',(-1.35,.195,zz),(.36,.05,.30),iron)
        e['i_beam'](b,'Gantry_column',(-1.35,.22,zz),(-1.35,3.28,zz),.15,.17,iron)
        if detail:
            for xx in (-1.47,-1.23):bolt('Gantry_anchor',(xx,.235,zz),r=.022)
    e['i_beam'](b,'Gantry_bridge',(-1.35,3.29,-1.40),(-1.35,3.29,1.40),.21,.18,iron)
    block('Hoist_trolley',(-1.35,3.11,.42),(.30,.16,.40),paint)
    b.cyl('Hoist_motor',(-1.35,2.94,.42),.145,.33,paint,axis='z',n=16 if near else 10)
    for zz in (.32,.52):shaft(b,'Hoist_chain',(-1.35,2.87,zz),(-1.35,2.32,zz),.014,iron)
    ring('Hoist_hook',(-1.35,2.25,.42),'x',.075,.10,.035,iron)
    # Short guards keep the open shaft accessible without blocking port mating.
    for zz in (-.58,.58):e['rail'](b,'Shaft_guard',[(.90,zz),(2.70,zz)],.18,height=1.22,m=iron)
    def choose(ob,old):
        if old==paint:return 'DarkAlloy' if ob.name.startswith(('Draft_elbow','Inlet_pipe')) else 'CleanEnamel'
        if old==stone:return 'FineConcrete'
        if old==grey:return 'SheetGrey'
        if old==steel:return 'PolishedMetal' if ob.name.startswith('Gate_servo_rod') else 'SatinSteel'
        if old==iron:return 'ForgedIron'
        return None
    industrial_finishes.apply(b.col.objects,e['project'],e['paint'],choose,uv_scale=lambda ob,old,role:3 if role=='ForgedIron' else 1,weathering_retention=.18)
    if near:e['ENGINEERING'].update({'type':'horizontal pipe-fed Kaplan','rotor_axis':'X','flow_path':'west intake -> axial runner -> south draft pipe','runner_radius_m':.58,'runner_bore_radius_m':.60,'runner_tip_clearance_m':.02,'shaft_radius_m':.092,'bearing_bore_radius_m':.110,'shaft_radial_clearance_m':.018,'hydraulic_contract':e['FAMILY']['hydraulic_contracts'][e['SPEC']['hydraulic_contract']],'visualisation_exception':e['SPEC']['visualisation_exception'],'discharge_contract':'closed return pipe; submerged remote outlet, priming and cavitation margin are site requirements, not a fixed water plane in this model','hydraulic_simulation':'not implemented; next phase','blade_pitch':'fixed operating setting; regulation animation pending'})
