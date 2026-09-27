"""Hydro-driven dual-rotor axial-flux PM alternator; engineering-informed game art.

One fixed coreless stator, 9 coils / 3 phases, 12 alternating poles on each
back-iron disc. Dimensions are illustrative, NOT a validated 8 kW machine.
The review GLB explodes this same geometry; the runtime GLB stays assembled.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
generator_source=Path(project,'tools/blender/power_builder.py').read_text()
exec(compile(generator_source.split('\nBUILD=')[0],'generator_shared','exec'))
assert a.kind=='electric_turbine'
steel=mat('Generator_MachinedSteel',(.24,.27,.28),.44,.85)
magnet=mat('Generator_Ferrite',(.045,.05,.054),.65,.25)  # Kept resource ID; PM grade unspecified.
insulation=mat('Generator_CableRubber',(.025,.029,.028),.85)
ceramic=mat('Generator_Ceramic',(.39,.32,.21),.74)  # Insulating phenolic/potting and terminal bushings.
H=1.05
STATOR=.015
CLEARANCE=.003
MAGNET_T=.015
BACK_T=.012
FACE=STATOR/2+CLEARANCE
BACK=FACE+MAGNET_T
R=.62
FRAME_HALF=.48
FRAME_RADIUS=.86
MARKERS={'Port_mechanical_in':(-3,H,0),'Port_electricity_out':(3,H,0)}
DESIGN={'topology':'dual_rotor_single_coreless_stator','coils':9,'phases':3,
        'magnets_per_rotor':12,'stator_thickness_m':STATOR,
        'mechanical_clearance_each_side_m':CLEARANCE,'magnet_face_separation_m':2*FACE,
        'phase_groups':[[0,3,6],[1,4,7],[2,5,8]],'connection':'series_star',
        'rating_validated':False,'represented_turns_not_electrical_spec':True,
        'sources':['https://scoraigwind.com/SEIpics/axial.htm',
                   'https://scoraigwind.com/axialplans/recipe%20update/index.htm']}

def annulus(b,name,x,outer,inner,width,m,n=None):
    n=n or {'near':32,'medium':24,'far':16}[b.lod]
    verts=[(xx,H+r*math.sin(i*math.tau/n),r*math.cos(i*math.tau/n))
           for xx in [x-width/2,x+width/2] for r in [outer,inner] for i in range(n)]
    faces=[]
    for i in range(n):
        j=(i+1)%n
        faces.extend([(i,n+i,n+j,j),(2*n+i,2*n+j,3*n+j,3*n+i),
                      (i,j,2*n+j,2*n+i),(n+i,3*n+i,3*n+j,n+j)])
    return surface(b,name,verts,faces,m,False)

def radial_rib(b,name,x0,x1,r0,r1,angle,width,m=blue):
    # Wide rectangular radial web, with explicit axial depth rather than a thin rod.
    verts=[coil_point(angle,x,r,t) for x in [x0,x1] for r in [r0,r1] for t in [-width/2,width/2]]
    surface(b,name,verts,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m)

def top_clamp(b):
    # A curved cream saddle follows the rim; its underside does not fill the wheel.
    n={'near':10,'medium':6,'far':4}[b.lod]
    verts=[(x,H+r*math.sin(math.pi/2-.40+.80*i/n),r*math.cos(math.pi/2-.40+.80*i/n))
           for x in [-.54,.54] for r in [FRAME_RADIUS,1.0] for i in range(n+1)]
    k=n+1; faces=[]
    for i in range(n):
        faces.extend([(i,i+1,k+i+1,k+i),(2*k+i,3*k+i,3*k+i+1,2*k+i+1),
                      (i,2*k+i,2*k+i+1,i+1),(k+i,k+i+1,3*k+i+1,3*k+i)])
    faces.extend([(0,k,3*k,2*k),(n,2*k+n,3*k+n,k+n)])
    surface(b,'Cream_rim_saddle',verts,faces,ceramic)
    plate(b,'Cream_top_junction',(0,H+1.04,0),(1.12,.18,.66),ceramic)
    # Paired steel cheek straps and through-bolts grip the fixed frame, never the rotor.
    for x in [-.54,.54]:
        for z in [-.27,.27]:
            b.beam('Clamp_cheek_strap',(x,H+.80,z),(x,H+1.10,z),.055,iron)
            if b.lod=='near': b.cyl('Clamp_through_bolt',(x,H+.94,z),.03,.10,steel,axis='x',n=6)
    for phase in range(3):
        z=(phase-1)*.20
        b.cyl('Top_junction_cable_gland',(.565,H+1.04,z),.041,.07,insulation,axis='x',n=8)

def wire(b,name,points,radius=.003,m=insulation,sides=4):
    # One continuous capped conductor, not disconnected decorative wire rings.
    verts=[]
    for i,p0 in enumerate(points):
        p=Vector(p0); tangent=(Vector(points[min(i+1,len(points)-1)])-Vector(points[max(i-1,0)])).normalized()
        axis=Vector((1,0,0)) if abs(tangent.x)<.9 else Vector((0,0,1))
        u=tangent.cross(axis).normalized(); v=tangent.cross(u).normalized()
        for j in range(sides): verts.append(tuple(p+radius*(u*math.cos(j*math.tau/sides)+v*math.sin(j*math.tau/sides))))
    faces=[(i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j)
           for i in range(len(points)-1) for j in range(sides)]
    faces += [tuple(reversed(range(sides))),tuple((len(points)-1)*sides+j for j in range(sides))]
    surface(b,name,verts,faces,m,True)

def rounded(b,name,points,radius=.023,m=insulation):
    path=[points[0]]
    for i in range(1,len(points)-1):
        p=Vector(points[i]); before=Vector(points[i-1]); after=Vector(points[i+1])
        r=min(.14,(p-before).length*.35,(after-p).length*.35)
        start=p+(before-p).normalized()*r; end=p+(after-p).normalized()*r
        for j in range(4 if b.lod=='near' else 2):
            t=j/(3 if b.lod=='near' else 1); path.append(tuple((1-t)**2*start+2*(1-t)*t*p+t*t*end))
    path.append(points[-1]); wire(b,name,path,radius,m,6 if b.lod=='near' else 4)

def grouped(b,review,fn):
    before=set(b.col.objects); fn()
    for ob in set(b.col.objects)-before: ob['review_group']=review

def coil_point(angle,x,radial,tangent):
    return (x,H+radial*math.sin(angle)+tangent*math.cos(angle),radial*math.cos(angle)-tangent*math.sin(angle))

def stator(b):
    # Open coreless centre leaves the shaft, rotating hub and rotor tie studs clear.
    annulus(b,'Potted_stator',0,.735,.29,STATOR,ceramic)
    endpoints=[]
    for i in range(9):
        angle=i*math.tau/9
        # Representative enamelled spiral bundles, not a claimed calculated turn count.
        # Near: 3 connected turns, lower LODs: 2/1; same physical coil envelope.
        turns={'near':3,'medium':2,'far':1}[b.lod]; steps=turns*8
        path=[]
        for j in range(steps+1):
            t=j/steps; phi=math.tau*turns*t
            radial=.47+(.12-.052*t)*math.cos(phi)
            tangential=(.098-.038*t)*math.sin(phi)
            path.append(coil_point(angle,.0038,radial,tangential))
        wire(b,'Coil_%02d_continuous_spiral'%i,path,.0028,copper)
        # Finish crosses underneath the winding within insulation, never shorts turns.
        start=coil_point(angle,0,.638,-.012)
        finish=coil_point(angle,0,.638,.012)
        wire(b,'Coil_%02d_start'%i,[path[0],coil_point(angle,.0038,.625,-.012),start],.0025)
        wire(b,'Coil_%02d_finish_under_winding'%i,[path[-1],coil_point(angle,-.0038,.538,0),coil_point(angle,-.0038,.625,.012),finish],.0025)
        endpoints.append((start,finish))
        MARKERS['Coil_%02d'%i]=coil_point(angle,0,.47,0)
    # Three series strings: 0-3-6, 1-4-7, 2-5-8. Per-phase rim lanes prevent crossings.
    # Leads emerge to one insulated junction box, with star point and three AC terminals.
    star=(0,H+.76,0)
    for phase in range(3):
        rad=.66+phase*.018
        for first in [phase,phase+3]:
            last=first+3; t0=first*math.tau/9; t1=last*math.tau/9
            segments={'near':10,'medium':6,'far':3}[b.lod]
            arc=[(0,H+rad*math.sin(t0+(t1-t0)*j/segments),rad*math.cos(t0+(t1-t0)*j/segments)) for j in range(segments+1)]
            wire(b,'Phase_%d_series_link'%phase,[endpoints[first][1]]+arc+[endpoints[last][0]],.0025)
        # Brought out on the BACK face of the outer rim, insulated separately.
        for source_point,target,label in [(endpoints[phase][0],star,'star'),(endpoints[phase+6][1],(0,H+.77,.09*(phase+1)),'line')]:
            t0=math.atan2(source_point[1]-H,source_point[2]); t1=math.pi/2
            segments={'near':10,'medium':6,'far':3}[b.lod]
            arc=[(-.004,H+(.719+phase*.004)*math.sin(t0+(t1-t0)*j/segments),(.719+phase*.004)*math.cos(t0+(t1-t0)*j/segments)) for j in range(segments+1)]
            wire(b,'Phase_%d_%s_lead'%(phase,label),[source_point]+arc+[target],.002)
    plate(b,'Insulated_phase_junction',(0,H+.77,.10),(.10,.13,.47),ceramic)
    # Rim mounts are outside BOTH rotating discs; no bearing spider crosses the gap.
    for z in [-.73,.73]:
        plate(b,'Stator_mount',(0,.45,z),(.25,.17,.23),blue)
        b.beam('Fixed_stator_stay',(0,.4,z),(0,H,z),.075,blue)
        if b.lod=='near': shaft(b,'Stator_adjusting_stud',(-.11,H,z),(.11,H,z),.016,steel)

def disc(b,side):
    name='Front' if side>0 else 'Rear'
    annulus(b,name+'_steel_flux_return',side*(BACK+BACK_T/2),R,.092,BACK_T,steel)
    b.cyl(name+'_clamping_hub',(side*.07,H,0),.185,.065,steel,axis='x')
    b.cyl(name+'_shaft_locknut',(side*.13,H,0),.13,.045,iron,axis='x',n=6)
    # Recessed magnet beds retain their rectangular magnets radially; resin fills gaps.
    annulus(b,name+'_magnet_retention_bed',side*(FACE+MAGNET_T/2),.592,.354,MAGNET_T-.001,insulation)
    for i in range(12):
        angle=i*math.tau/12
        ob=b.box(name+'_Magnet_%02d_%s'%(i,'N' if (i+(side<0))%2==0 else 'S'),(0,0,0),(MAGNET_T,.162,.10),magnet)
        # Box radial axis originally Y; rotate about the shaft, then place on its circle.
        ob.location=xyz(coil_point(angle,side*(FACE+MAGNET_T/2),.47,0))
        ob.rotation_euler.x=math.pi/2-angle
        ob['inward_pole']='N' if (i+(side<0))%2==0 else 'S'
        MARKERS[name+'_Pole_%02d_%s'%(i,ob['inward_pole'])]=coil_point(angle,side*FACE,.47,0)
    if b.lod=='near':
        for i in range(6):
            t=i*math.tau/6
            b.cyl(name+'_Hub_nut',(side*.11,H+.14*math.sin(t),.14*math.cos(t)),.021,.025,iron,axis='x',n=6)

def generator(b):
    plate(b,'Generator_foundation',(0,.10,0),(5.65,.20,2.85),refractory)
    for z in [-.73,.73]: plate(b,'Salvaged_skid',(0,.30,z),(4.65,.18,.19),iron)
    for x in [-1.3,.94]:
        plate(b,'Bearing_crossmember',(x,.39,0),(.38,.16,1.7),blue)
        plate(b,'Bearing_pedestal',(x,.66,0),(.30,.53,.45),blue)
        plate(b,'Split_bearing_foot',(x,.89,0),(.42,.12,.64),iron)
        annulus(b,'Open_bearing_bush',x,.153,.086,.30,steel,n=b.n)
        for z in [-.26,.26]: b.cyl('Bearing_cap_bolt',(x,.99,z),.029,.12,steel,n=6)
        if b.lod=='near': b.cyl('Grease_cup',(x,1.24,0),.037,.08,iron,n=8)
    grouped(b,'Stator',lambda:stator(b))
    def rotor():
        shaft(b,'Continuous_driven_shaft',(-3,H,0),(1.26,H,0),.082,steel)
        b.box('Shaft_key',(-.11,H+.085,0),(.40,.025,.032),steel)
        # Tie studs run through the stator's central bore, not through its windings.
        for i in range(6):
            t=i*math.tau/6
            shaft(b,'Rotor_axial_tie',(-.12,H+.14*math.sin(t),.14*math.cos(t)),(.12,H+.14*math.sin(t),.14*math.cos(t)),.012,steel)
        grouped(b,'Front',lambda:disc(b,1))
        grouped(b,'Rear',lambda:disc(b,-1))
        coupling(b,-2.9)
        # Split coupling at the machine end; mechanically coaxial all the way through.
        b.cyl('Keyed_input_coupling',(-1.94,H,0),.18,.30,iron,axis='x')
        if b.lod=='near': bolts(b,-1.94,H,0,.135)
    moving(b,'GeneratorRotor',(0,H,0),rotor)
    # Guard fastenings stay well outside the rotor's swept radius.
    def guard():
        for z in [-.78,.78]: b.beam('Guard_mount_crossbar',(-FRAME_HALF,H,z),(FRAME_HALF,H,z),.065,blue)
        for x in [-FRAME_HALF,FRAME_HALF]:
            annulus(b,'Guard_edge',x,FRAME_RADIUS,.79,.06,steel)
            annulus(b,'Guard_inner_collar',x,.27,.205,.065,blue,n=16 if b.lod=='near' else 12)
        n={'near':32,'medium':20,'far':12}[b.lod]
        pts=[(x,H+FRAME_RADIUS*math.sin(i*math.tau/n),FRAME_RADIUS*math.cos(i*math.tau/n)) for x in [-FRAME_HALF+.03,FRAME_HALF-.03] for i in range(n)]
        shell=surface(b,'Peripheral_splash_guard',pts,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n) if abs((i+.5)*math.tau/n-math.pi/2)>.34],steel,True)
        import category_bands
        category_bands.centred_half(shell,blue,FRAME_RADIUS,0,H)
        # Each rib spans the full frame depth at its rim. Its central relief leaves
        # the fixed stator and rotating magnet discs unobstructed.
        for i in range(8):
            t=i*math.tau/8
            radial_rib(b,'Deep_rib_west',-FRAME_HALF,-.19,.24,.81,t,.10)
            radial_rib(b,'Deep_rib_east',.19,FRAME_HALF,.24,.81,t,.10)
            radial_rib(b,'Deep_rib_full_depth_bridge',-FRAME_HALF,FRAME_HALF,.77,.85,t,.10)
    grouped(b,'Guard',guard)
    top_clamp(b)
    # Accessible three-phase junction, three insulating bushings and a covered dock.
    plate(b,'Terminal_pedestal',(1.78,.62,.0),(.48,.73,.60),iron)
    plate(b,'Terminal_box',(1.78,1.21,0),(.74,.50,.73),blue)
    plate(b,'Electrical_dock',(2.83,H,0),(.32,.36,.61),blue)
    # The edge terminal box needs a load path; cables are not structural supports.
    for z in [-.20,.20]:
        plate(b,'Dock_anchor_foot',(2.72,.23,z),(.16,.06,.16),iron)
        b.beam('Dock_support_post',(2.72,.26,z),(2.72,.87,z),.06,iron)
    for phase in range(3):
        z=(phase-1)*.20
        b.cyl('Phase_%d_bushing_flange'%phase,(1.78,1.49,z),.082,.07,steel,n=b.n)
        b.cyl('Phase_%d_terminal_bushing'%phase,(1.78,1.64,z),.064,.29,ceramic,n=b.n)
        b.cyl('Phase_%d_copper_contact'%phase,(1.78,1.792,z),.034,.025,copper,n=8)
        rounded(b,'Phase_%d_stator_output'%phase,[(0,H+.79,.09*(phase+1)),(.10,H+1.04,z),(.58,H+1.04,z),(.98,2.17,z),(1.40,2.17,z),(1.78,1.78,z)],.013)
        rounded(b,'Phase_%d_electrical_output'%phase,[(1.78,1.78,z),(2.06,1.72,z),(2.30,1.72,z),(2.49,H,z),(3,H,z)],.017)
    # Two-piece insulated strain-relief cleat carried by triangulated steel brackets.
    # Cables pass in the gap between the cream halves; bolts clamp its outer ends.
    for y in [1.664,1.776]: plate(b,'Edge_cable_cleat',(2.24,y,0),(.20,.08,.72),ceramic)
    for z in [-.30,.30]:
        plate(b,'Cable_bracket_base',(2.125,1.26,z),(.07,.30,.10),iron)
        b.beam('Cable_bracket_arm',(2.13,1.39,z),(2.24,1.60,z),.06,iron)
        b.beam('Cable_bracket_diagonal',(2.13,1.13,z),(2.24,1.60,z),.045,iron)
        if b.lod=='near': b.cyl('Cable_cleat_bolt',(2.24,1.74,z),.022,.25,steel,n=6)
    if b.lod!='far':
        plate(b,'Terminal_access_cover',(1.78,1.21,.38),(.58,.34,.035),iron)
        for x in [1.54,2.02]:
            for y in [1.10,1.32]: b.cyl('Cover_screw',(x,y,.41),.016,.02,steel,axis='z',n=6)
    MARKERS.update({'Stator_front_face':(STATOR/2,H,0),'Stator_rear_face':(-STATOR/2,H,0),
                    'Rotor_front_inner_face':(FACE,H,0),'Rotor_rear_inner_face':(-FACE,H,0),
                    'Bearing_west':(-1.3,H,0),'Bearing_east':(.94,H,0)})

def export_review(b):
    # Inspection-only exploded geometry. Not imported by gameplay or Factory.
    copies=[]; bpy.ops.object.select_all(action='DESELECT')
    for original in b.col.objects:
        group=original.get('review_group','')
        if group=='Guard': continue
        ob=original.copy(); ob.data=original.data.copy(); scene.collection.objects.link(ob)
        if original.name.startswith('Potted_stator'):
            # Remove the potting over the copper ONLY in this cutaway review.
            for v in ob.data.vertices:
                radial=Vector((v.co.y,v.co.z-H))
                if radial.length<.31:
                    radial=radial.normalized()*.615
                    v.co.y=radial.x; v.co.z=H+radial.y
        if group in ['Front','Rear']: ob.location.x+=.60 if group=='Front' else -.60
        ob.select_set(True); copies.append(ob)
    bpy.context.view_layer.objects.active=copies[0]
    bpy.ops.export_scene.gltf(filepath=str(Path(a.output,'generator_exploded_review.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
    for ob in copies: bpy.data.objects.remove(ob,do_unlink=True)

def geometry_checks(b):
    # Check actual near mesh coordinates after all object transforms, not only constants.
    magnet_bounds={}; coil_bounds=[]
    for ob in b.col.objects:
        pts=[ob.matrix_world@v.co for v in ob.data.vertices]
        if '_Magnet_' in ob.name:
            side='Front' if ob.name.startswith('Front') else 'Rear'
            magnet_bounds.setdefault(side,[]).extend(p.x for p in pts)
        if ob.name.startswith('Coil_'):
            coil_bounds.extend(p.x for p in pts)
    assert len([ob for ob in b.col.objects if '_Magnet_' in ob.name])==24
    assert min(magnet_bounds['Front'])>=STATOR/2+CLEARANCE-1e-6
    assert max(magnet_bounds['Rear'])<=-STATOR/2-CLEARANCE+1e-6
    assert max(coil_bounds)<STATOR/2 and min(coil_bounds)>-STATOR/2
    assert abs(min(magnet_bounds['Front'])-max(magnet_bounds['Rear'])-2*FACE)<1e-5
    DESIGN['mesh_validated_clearance_each_side_m']=min(magnet_bounds['Front'])-STATOR/2
    ribs=[ob for ob in b.col.objects if ob.name.startswith('Deep_rib_')]
    assert len(ribs)==24
    for ob in ribs:
        pts=[ob.matrix_world@v.co for v in ob.data.vertices]
        # Godot's radial Y/Z plane is Blender's Z/Y plane.
        if 'bridge' in ob.name:
            assert abs(min(p.x for p in pts)+FRAME_HALF)<1e-5
            assert abs(max(p.x for p in pts)-FRAME_HALF)<1e-5
            assert min(math.hypot(p.y,p.z-H) for p in pts)>.75
        else:
            assert min(abs(p.x) for p in pts)>.18
    DESIGN['fixed_frame_depth_m']=2*FRAME_HALF
    DESIGN['fixed_frame_rib_width_m']=.10
    DESIGN['full_depth_ribs']=8

def potted_detail(ob):
    # Retain complete editable winding geometry in the .blend and cutaway, but
    # don't send invisible conductors inside opaque potting to the game GPU.
    return ob.name.startswith('Coil_') or (ob.name.startswith('Phase_') and
        any(part in ob.name for part in ['series_link','star_lead','line_lead']))

# Apply finishes before making the engineering cutaway and runtime copies.
import generator_finishes
_original_generator=generator
def generator(b):
    _original_generator(b)
    generator_finishes.magnetic_g1(b,project,a.output)

# Reuse the established three-LOD join/export path: same two runtime draw groups.
turbine=generator
exporter=generator_source[generator_source.index('\nBUILD='):]
exporter=exporter.replace("BUILD[a.kind](b)","BUILD[a.kind](b)\n    if lod=='near':\n        bpy.context.view_layer.update(); geometry_checks(b); export_review(b)")
exporter=exporter.replace("for name,point in markers[a.kind].items():","for name,point in MARKERS.items():")
exporter=exporter.replace("for ob in b.col.objects: groups.setdefault(ob.get('assembly','Static'),[]).append(ob)","for ob in b.col.objects:\n        if not potted_detail(ob): groups.setdefault(ob.get('assembly','Static'),[]).append(ob)")
exec(compile(exporter,'generator_export','exec'))
Path(a.output,'generator_engineering.json').write_text(json.dumps(DESIGN,indent=2))
