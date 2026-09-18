"""Long integrated blast-furnace-inspired Basic Furnace.
Metres, Godot Y-up; 12x6m, single east Ventilation dock at (6,1.05,0).
Inclined enclosed charging lift, capped throat and integrated exhaust return.
"""
from pathlib import Path
import sys
project=sys.argv[sys.argv.index('--project')+1]
source=Path(project,'tools/blender/exhaust_builder.py').read_text()
exec(compile(source.split("\nexport_asset('exhaust_tower'")[0],'furnace_shared','exec'))
brick.name='Furnace_Brick'; iron.name='Furnace_Iron'; refractory.name='Furnace_Refractory'
dark.name='Furnace_Soot'; ember.name='Furnace_Hot'
dark.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.006,.006,.006,1)
accent=iron
LIFT_ANGLE=math.radians(55)
LIFT_TOP=.77+5.03*math.tan(LIFT_ANGLE)
TOP_RISE=LIFT_TOP-6.90
SHAFT_RISE=LIFT_TOP-5.80
RAIL_TOP=.77+4.18*math.tan(LIFT_ANGLE)
EXHAUST_Y=6.83+TOP_RISE
# Preserve both horizontal endpoints while changing the rise to 55 degrees.
def lift_x(height): return -5.6218+(height-.77)/math.tan(LIFT_ANGLE)

def lathe(b,name,rings,m):
    n={'near':40,'medium':24,'far':14}[b.lod]
    points=[(r*math.cos(i*math.tau/n),y,r*math.sin(i*math.tau/n)) for y,r in rings for i in range(n)]
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n)]
    ob=surface(b,name,points,faces,m,True)
    for face in ob.data.polygons:
        face.use_smooth=abs(face.normal.z)<.85
        seam=any(ob.data.loops[k].vertex_index%n==n-1 for k in face.loop_indices)
        for li in face.loop_indices:
            idx=ob.data.loops[li].vertex_index; i=idx%n; j=idx//n
            u=1 if i==0 and seam else i/n
            ob.data.uv_layers.active.data[li].uv=(u*5.2,rings[j][0]*.7)
    return ob

def enclosed_lift(b):
    # Inclined housing is entirely outboard of the platform.
    # The straight 55-degree incline enters the intermediate-height furnace directly.
    x,z=-2.48,0.0 # Furnace centre plane: inlet, lift and supports all share z=0.
    plate(b,'Lift_foundation',(x,.15,z),(.83,.30,.88),refractory)
    plate(b,'Lift_base_shoe',(x,.34,z),(.75,.12,.79),iron)
    # Four uninterrupted sheet-metal walls with an open end inside the furnace.
    for side in [-1,1]:
        plate(b,'Lift_front_back_skin',(x,(LIFT_TOP+.38)*.5,z+side*.36),(.70,LIFT_TOP-.38,.045),iron)
    for side in [-1,1]:
        plate(b,'Lift_side_skin',(x+side*.35,(LIFT_TOP+.38)*.5,z),(.045,LIFT_TOP-.38,.72),iron)
    for side in [-1,1]:
        b.beam('Lift_front_stiffener',(x+side*.28,.40,z+.39),(x+side*.28,LIFT_TOP,z+.39),.043,iron)
    for y in [1.90,3.50,5.10,6.70]:
        for side in [-1,1]: plate(b,'Lift_panel_joint',(x,y,z+side*.39),(.73,.045,.045),iron)
    for y in [2.65,4.25]:
        plate(b,'Lift_service_hatch',(x,y,z+.40),(.46,.57,.045),iron)
        if b.lod=='near':
            b.beam('Lift_hatch_handle',(x+.12,y-.09,z+.44),(x+.12,y+.09,z+.44),.025,iron)
            for side in [-1,1]: b.cyl('Lift_hatch_bolt',(x+side*.18,y+.21,z+.43),.023,.024,iron,axis='z',n=6)
    # Ground-level loading door and hand-operated reduction drive, both reachable.
    plate(b,'Lift_loading_recess',(x,.77,z+.40),(.46,.46,.05),dark)
    plate(b,'Lift_loading_sill',(x,.53,z+.55),(.59,.07,.35),iron)
    plate(b,'Lift_drive_housing',(x-.50,1.25,z),(.34,.37,.49),iron)
    b.wheel('Lift_operator_handwheel',(x-.77,1.31,z),.24,axis='x')
    b.cyl('Lift_crank_grip',(x-.87,1.53,z),.025,.16,iron,axis='x',n=8)
    # Internal head drive is retained in editable source; the sheet-metal shroud
    # encloses the moving equipment rather than exposing a rail through a walkway.
    b.cyl('Lift_head_drive',(x,LIFT_TOP-.25,z),.22,.42,iron,axis='z')
    # Shear the enclosed elevator to 55 degrees, preserving the receiving point.
    # Transform actual vertices so joined runtime meshes retain the same shape.
    bpy.context.view_layer.update()
    for ob in b.col.objects:
        if not ob.name.startswith('Lift_'): continue
        inverse=ob.matrix_world.inverted()
        for vertex in ob.data.vertices:
            p=ob.matrix_world@vertex.co
            height=ob.location.z if ob.name.startswith('Lift_foundation') else p.z
            p.x+=lift_x(height)-x
            vertex.co=inverse@p
        ob.data.update()
    # Open masonry receiving box, with a real rear throat into the loading door.
    # No decorative ore pile: the bin can receive whichever recipe input is used.
    intake_x=lift_x(.77)
    plate(b,'Lift_intake_plinth',(intake_x,.14,z+1.15),(1.55,.28,1.86),refractory)
    plate(b,'Lift_intake_floor',(intake_x,.34,z+1.17),(1.13,.12,1.53),dark)
    for side in [-1,1]:
        plate(b,'Lift_intake_brick_side',(intake_x+side*.65,.76,z+1.18),(.23,.99,1.72),brick)
        plate(b,'Lift_intake_rim',(intake_x+side*.65,1.28,z+1.18),(.29,.09,1.77),refractory)
    plate(b,'Lift_intake_front',(intake_x,.76,z+1.93),(1.1,.99,.23),brick)
    plate(b,'Lift_intake_front_rim',(intake_x,1.28,z+1.93),(1.1,.09,.29),refractory)
    for side in [-1,1]:
        plate(b,'Lift_intake_throat_jamb',(intake_x+side*.43,.76,z+.43),(.29,.99,.22),brick)
    plate(b,'Lift_intake_throat_lintel',(intake_x,1.13,z+.43),(.58,.25,.22),brick)
    # Two continuous load-bearing underrails run along the inward/underside face.
    # Build supports from this spine: identical 1.20 x 1.05m scaffold bays,
    # never stretched diagonals spanning towers of different heights.
    def rail_x(height): return lift_x(height)+.46
    def support_beam(name,p,q,width):
        # Square section without tiny bevel faces: retain the structural form
        # while spending geometry on repeated bays instead of subpixel edges.
        p,q=Vector(xyz(p)),Vector(xyz(q))
        ob=b.k.box(name,0,0,0,width,width,(q-p).length,iron)
        ob.location=(p+q)*.5; ob.rotation_euler=(q-p).to_track_quat('Z','Y').to_euler()
        return decorate(ob,b.lod,bevel=0)
    for side in [-1,1]:
        support_beam('Lift_underrail', (rail_x(.40),.40,z+side*.24),
               (rail_x(RAIL_TOP),RAIL_TOP,z+side*.24),.16)
    for i in range(7):
        if b.lod=='far' and i%2!=0: continue
        height=.65+i*.95
        support_beam('Lift_underrail_tie',(rail_x(height),height,z-.37),
               (rail_x(height),height,z+.37),.10)
    brace_lengths=[]
    for bays in [2,3,4]:
        height=.40+bays*1.05
        post_x=rail_x(height)
        for side in [-1,1]:
            zz=z+side*.60
            plate(b,'Lift_scaffold_foot',(post_x,.20,zz),(.40,.40,.40),brick)
            support_beam('Lift_scaffold_upright',(post_x,.40,zz),(post_x,height,zz),.12)
        for j in range(bays+1):
            if b.lod=='far' and j%2!=0: continue
            yy=.40+j*1.05
            support_beam('Lift_scaffold_crossbeam',(post_x,yy,z-.66),(post_x,yy,z+.66),.10)
        for j in range(bays):
            if b.lod=='far' and j%2!=0: continue
            yy=.40+j*1.05
            start=(post_x,yy,z-.60); end=(post_x,yy+1.05,z+.60)
            support_beam('Lift_scaffold_uniform_brace',start,end,.065)
            brace_lengths.append((Vector(end)-Vector(start)).length)
            if b.lod!='far':
                support_beam('Lift_scaffold_uniform_brace',(post_x,yy,z+.60),(post_x,yy+1.05,z-.60),.065)
    assert max(brace_lengths)-min(brace_lengths)<.00001,'Scaffold bays must use equal-length braces'
    # No secondary chute, elbow or separate pipe: all lift wall edges remain
    # collinear from the receiving bin through the furnace's inclined socket.
    # Assert platform clearance at each LOD on actual generated bounds.
    bpy.context.view_layer.update()
    def bounds(ob):
        corners=[ob.matrix_world@Vector(p) for p in ob.bound_box]
        return ([min(p[i] for p in corners) for i in range(3)],
                [max(p[i] for p in corners) for i in range(3)])
    elevator=[o for o in b.col.objects if o.name.startswith(('Lift_','Feed_'))]
    platform=[o for o in b.col.objects if o.name.startswith(('Service_walkway','Rear_walkway','Guardrail_post','Side_guardrail','Rear_guardrail','Platform_column','Platform_brace','Platform_foot'))]
    from mathutils.bvhtree import BVHTree
    geometry={}
    def collision_mesh(ob):
        if ob.name not in geometry:
            bm=bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
            geometry[ob.name]=BVHTree.FromBMesh(bm); bm.free()
        return geometry[ob.name]
    for lift in elevator:
        low,high=bounds(lift)
        for deck in platform:
            dl,dh=bounds(deck)
            if all(min(high[i],dh[i])-max(low[i],dl[i])>.002 for i in range(3)):
                assert not collision_mesh(lift).overlap(collision_mesh(deck)), (b.lod,lift.name,deck.name,'platform collision')
    assert math.hypot(lift_x(LIFT_TOP),z)<.96,'Direct discharge must end inside the upper furnace'

def furnace(b):
    plate(b,'Heavy_hearth_foundation',(0,.12,0),(3.55,.24,3.65),refractory)
    lathe(b,'Brick_hearth',[(.24,1.39),(.46,1.47),(1.78,1.47),(2.48,1.25)],brick)
    lathe(b,'Bosh_refractory_shoulder',[(2.45,1.25),(2.72,1.36),(2.83,1.35)],refractory)
    shaft=lathe(b,'Riveted_furnace_shaft',[(2.76,1.35),(3.10,1.42),(3.70+SHAFT_RISE*.55,1.23),(4.56+SHAFT_RISE,.88),(4.85+SHAFT_RISE,.80)],iron)
    for y,r in [(.46,1.50),(1.85,1.48),(2.77,1.39),(3.18,1.43),(3.68+SHAFT_RISE*.55,1.27),(4.54+SHAFT_RISE,.92)]:
        lathe(b,'Steel_binding_course',[(y-.07,r),(y+.07,r),(y+.07,r-.045)],iron)
        if b.lod=='near':
            for i in range(8):
                t=i*math.tau/8
                b.lump('Band_rivet',(r*math.cos(t),y,r*math.sin(t)),(.028,.028,.028),iron)
    # Refractory charging throat, bell hopper, and a closed charge bell.
    def top_lathe(name,rings,material): return lathe(b,name,[(y+TOP_RISE,r) for y,r in rings],material)
    throat=top_lathe('Charging_throat',[(5.90,.80),(6.17,.85),(6.17,.65),(5.94,.64)],refractory)
    hopper=top_lathe('Charge_hopper',[(6.14,.66),(6.65,1.05),(6.73,1.05),(6.73,.96),(6.18,.59)],iron)
    top_lathe('Soot_in_hopper',[(6.20,.57),(6.25,.71),(6.30,.70)],dark)
    top_lathe('Charging_bell',[(6.24,.69),(6.60,.16),(6.65,.06)],iron)
    cap=top_lathe('Sealed_charge_cap',[(6.72,1.08),(6.94,1.08),(7.11,.85),(7.19,.25),(7.19,0)],iron)
    # A genuine inclined opening follows the lift instead of hiding its end in
    # a solid wall. Preserve the straight rectangular section through the joint.
    points=[(lift_x(y)+dx,y,dz) for y in [LIFT_TOP-1.9,LIFT_TOP+.025] for dx,dz in [(-.39,-.40),(.39,-.40),(.39,.40),(-.39,.40)]]
    cutter=b.volume('Temporary_direct_lift_socket',points,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],iron)
    for body in [shaft,throat,hopper,cap]:
        bpy.context.view_layer.objects.active=body
        mod=body.modifiers.new('Direct_inclined_lift_socket','BOOLEAN'); mod.operation='DIFFERENCE'; mod.object=cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    # Side takeoff through the upper casing: the crown stays closed above it.
    for body in [cap,hopper]: bore(b,body,(.98,EXHAUST_Y,0),.19,.80,'x')
    # Project the cap texture from above: cylindrical UVs pinch into a star on
    # its closed crown and make the otherwise continuous surface look torn.
    for face in cap.data.polygons:
        for li in face.loop_indices:
            p=cap.data.vertices[cap.data.loops[li].vertex_index].co
            cap.data.uv_layers.active.data[li].uv=(p.x*.7,p.y*.7)
    # Swept bends return top gas to a shared ventilation coupling. This remains
    # part of the furnace model, not a second placeable/snapping connection.
    pts=[(.94,EXHAUST_Y,0),(1.83,EXHAUST_Y,0)]
    segments={'near':6,'medium':4,'far':2}[b.lod]
    pts += [(1.83+.52*math.sin(t),EXHAUST_Y-.52+.52*math.cos(t),0) for t in [i*math.pi/2/segments for i in range(1,segments+1)]]
    pts.append((2.35,1.98,0))
    pts += [(2.90-.55*math.cos(t),1.98-.55*math.sin(t),0) for t in [i*math.pi/2/segments for i in range(1,segments+1)]]
    pts.append((3.53,1.43,0))
    tube(b,'Furnace_exhaust_return',pts,.18,.025,iron)
    tube(b,'Exhaust_side_socket',[(1.03,EXHAUST_Y,0),(1.19,EXHAUST_Y,0)],.23,.04,iron)
    for y in [2.50,4.0,6.4]:
        tube(b,'Exhaust_return_clamp',[(2.35,y-.05,0),(2.35,y+.05,0)],.21,.035,iron)
    plate(b,'Exhaust_downpipe_foot',(2.35,.24,0),(.48,.48,.48),refractory)
    # Hot-blast bustle ring and several short tuyeres into the lower hearth.
    n={'near':24,'medium':16,'far':10}[b.lod]
    pts=[(1.78*math.cos(i*math.tau/n),1.48,1.78*math.sin(i*math.tau/n)) for i in range(n+1)]
    tube(b,'Blast_bustle_ring',pts,.16,.025,iron)
    for i in [0,1,2,4,5]:
        t=i*math.tau/6
        tube(b,'Refractory_tuyere',[(1.38*math.cos(t),1.34,1.38*math.sin(t)),(1.78*math.cos(t),1.48,1.78*math.sin(t))],.115,.026,iron)
    # Continuous swept elbow down to the single established air connector.
    n={'near':10,'medium':6,'far':3}[b.lod]
    pts=[(1.73,1.48,0),(1.95,1.48,0)]
    pts += [(1.95+.43*math.sin(t),1.05+.43*math.cos(t),0) for t in [i*math.pi/2/n for i in range(1,n+1)]]
    pts.append((3.55,1.05,0))
    tube(b,'East_air_elbow',pts,.26,.035,iron)
    b.duct('Ventilation_air_flange',(4,0),(1,0),.55,height=1.05,width=.9,depth=.7,m=iron)
    plate(b,'Shared_air_exhaust_dock',(3.53,1.16,0),(.48,.91,.79),iron)
    plate(b,'Duct_support',(3.53,.32,0),(.48,.64,.60),refractory)
    # South tap face: open black recess, incandescent inner grille and short runner.
    plate(b,'Tap_refractory_surround',(0,.72,1.46),(1.03,.94,.20),refractory)
    plate(b,'Tap_soot',(0,.69,1.58),(.82,.68,.09),dark)
    plate(b,'Hot_tap',(0,.58,1.64),(.56,.32,.025),ember)
    for x in [-.22,-.07,.08,.23]: b.beam('Tap_grille',(x,.42,1.67),(x,.80,1.67),.033,iron)
    for side in [-1,1]: plate(b,'Runner_cheek',(side*.27,.35,2.09),(.10,.35,1.15),refractory)
    plate(b,'Runner_floor',(0,.19,2.09),(.52,.10,1.15),dark)
    plate(b,'Tap_catch_pan',(0,.13,2.58),(.78,.13,.55),iron)
    # Two stout support columns carry an accessible charging platform at the rear.
    for x in [-1.78,1.78]:
        plate(b,'Platform_foot',(x,.13,-1.45),(.46,.26,.48),refractory)
        b.beam('Platform_column',(x,.25,-1.45),(x,3.75,-1.45),.13,iron)
        b.beam('Platform_brace',(x,.80,-1.45),(x*.52,2.25,-1.45),.08,iron)
    for x in [-1.66,1.66]: plate(b,'Service_walkway',(x,3.70,-.70),(.61,.13,2.80),iron)
    plate(b,'Rear_walkway',(0,3.70,-1.82),(3.9,.13,.50),iron)
    for x in [-1.96,1.96]:
        for z in [-2.05,-.80,.60]: b.beam('Guardrail_post',(x,3.72,z),(x,4.77,z),.04,iron)
        for y in [4.22,4.77]: b.beam('Side_guardrail',(x,y,-2.05),(x,y,.60),.035,iron)
    for y in [4.22,4.77]: b.beam('Rear_guardrail',(-1.96,y,-2.05),(1.96,y,-2.05),.035,iron)
    enclosed_lift(b)
    # Independent rear ladder leaves the entry and both worker tiles free.
    for x in [-.65,-.17]: b.beam('Ladder_rail',(x,.25,-2.28),(x,4.52,-2.28),.04,iron)
    for i in range(14): b.beam('Ladder_rung',(-.65,.36+i*.29,-2.28),(-.17,.36+i*.29,-2.28),.026,iron)
    if b.lod=='far':
        for ob in list(b.col.objects):
            if ob.name.startswith(('Ladder_rung','Lift_crank_grip','Lift_operator_handwheel','Lift_head_drive','Tap_grille')): bpy.data.objects.remove(ob,do_unlink=True)
    for ob in b.col.objects: ob.location.x+=2.0

export_asset('basic_blast_furnace',furnace,{'Port_air':(6,1.05,0),'TapOutlet':(2,.28,2.85),'ChargingThroat':(2,7.19+TOP_RISE,0),'LiftDischarge':(lift_x(LIFT_TOP)+2,LIFT_TOP,0),'LiftAxisBase':(lift_x(.77)+2,.77,0),'LiftAxisMid':(lift_x(3.30)+2,3.30,0),'ReceivingBin':(-3.6218,1.28,1.15),'ExhaustTakeoff':(3.02,EXHAUST_Y,0),'ExhaustSideOutlet':(3.70,EXHAUST_Y,0),'ExhaustReturn':(5.53,1.43,0)})
