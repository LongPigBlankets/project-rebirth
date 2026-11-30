"""Timber laboratory shell and cold-work fume enclosure; shared 4x4m room contract."""
import math
import bpy
from pipe_shapes import rounded_path
from forge_extraction import hollow_path
from fabricated_ducts import ring
from curved_shapes import smooth
from laboratory_shapes import vessel


def revise(b,wood,iron,brick,concrete,slate,lead,glass,sash_glass,green,brass,paint):
    B=b.box
    def surface(builder,n,v,f,m,curved):
        o=builder.mesh(n,v,f,m)
        if curved:smooth(o)
        return o
    def cut(o,c):
        mod=o.modifiers.new('Open_connection','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=c;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    def remove(o):bpy.data.objects.remove(o,do_unlink=True)
    for ob in list(b.col.objects):
        shell=ob.get('assembly') in ['RoomShell','Roof','ChemicalStack'] and not ob.name.startswith('Independent_concrete_raft')
        hot=ob.name.startswith(('Retort_','Hood_spirit_lamp','Lamp_wick','Cupboard_gathering','Cupboard_exhaust','Cupboard_stack_socket','Cupboard_inlet_flange'))
        if shell or hot or ob.name.startswith('Tank_bracket_post'):remove(ob)
    b.group='RoomShell'
    # Tank support now bears on the concrete curb, not the removed tall brick wall.
    B('Tank_bracket_post',(1.80,1.18,.50),(.07,1.24,.08),iron)
    # A cast concrete curb isolates boarding from the slab; doorway stays open.
    for x in [-1.84,1.84]:B('Lab_concrete_curb',(x,.43,1.98),(.18,.26,3.80),concrete)
    for x in [-1.43,1.43]:B('Lab_rear_concrete_curb',(x,.43,.10),(.96,.26,.18),concrete)
    for x in [-1.84,1.84]:
        for z in [.23,1.42,2.56,3.72]:
            B('Lab_timber_post',(x+(.06 if x>0 else -.06),1.805,z),(.10,2.49,.14),wood)
            B('Lab_post_shoe',(x+(.06 if x>0 else -.06),.625,z),(.12,.13,.16),iron)
        for i in range(1 if b.lod=='far' else 5):B('Lab_lower_board',(x,.80 if b.lod=='far' else .61+i*.095,1.98),(.07,.469 if b.lod=='far' else .089,3.66),wood)
        B('Lab_sill_rail',(x,1.06,1.98),(.10,.065,3.72),iron)
        B('Lab_eave_beam',(x,3.045,1.98),(.16,.15,3.86),wood)
        for z in [.83,2.0,3.13]:
            B('Lab_high_window',(x,2.51,z),(.018,.40,1.08),glass)
            for zz in [z-.55,z+.55]:B('Lab_window_mullion',(x,2.51,zz),(.04,.44,.03),iron)
        for y in [2.295,2.725]:B('Lab_window_rail',(x,y,1.98),(.05,.035,3.46),iron)
    for x in [-1.43,1.43]:
        for i in range(1 if b.lod=='far' else 12):B('Lab_rear_board',(x,1.635 if b.lod=='far' else .645+i*.18,.10),(.96,2.151 if b.lod=='far' else .171,.07),wood)
        for xx in [x-.43,x+.43]:B('Lab_rear_strap',(xx,1.49,.15),(.034,1.78,.015),iron)
    for x in [-.86,.86]:B('Lab_door_post',(x,1.475,.10),(.12,2.35,.16),wood)
    B('Lab_door_lintel',(0,2.58,.10),(1.84,.13,.17),iron)
    B('Lab_front_tie',(0,3.045,3.72),(3.80,.15,.16),wood)
    B('Lab_back_tie',(0,3.045,.23),(3.80,.15,.16),wood)
    for x in [-1.84,1.84]:b.beam('Lab_corner_knee',(x,2.36,3.72),(x,2.98,3.12),.075,iron)
    B('Lab_category_fascia',(0,3.13,3.825),(1.35,.17,.045),paint)
    # A symmetrical gable along Z replaces the forge's mono-pitch roof.
    def ry(x):return 4.03-abs(x)*.47
    b.group='Roof'
    for side in [-1,1]:
        xa,xb=sorted([0,side*1.97]);z0,z1=.03,3.94
        pts=[(x,ry(x)+dy,z) for dy in [-.025,.025] for x,z in [(xa,z0),(xb,z0),(xb,z1),(xa,z1)]]
        ob=b.mesh('Lab_roof_sheet',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],iron)
        cutter=b.cyl('Temporary_vent_roof_hole',(-1.35,3.5,3.25),.225,1.5,iron);cut(ob,cutter);remove(cutter)
        for z in ([.18,2.02,3.86] if b.lod=='far' else [.18,.64,1.10,1.56,2.02,2.48,2.94,3.40,3.86]):
            seam=b.beam('Lab_roof_seam',(side*.035,ry(.035)+.044,z),(side*1.96,ry(1.96)+.044,z),.020,iron)
            cutter=b.cyl('Temporary_seam_bore',(-1.35,3.5,3.25),.225,1.5,iron);cut(seam,cutter);remove(cutter)
        for z in ([.23,3.72] if b.lod=='far' else [.23,1.42,2.56,3.72]):b.beam('Lab_roof_rafter',(0,3.94,z),(side*1.84,3.075,z),.10,wood)
        for x in [side*.72,side*1.65]:B('Lab_roof_purlin',(x,ry(x)-.12,1.985),(.075,.075,3.79),wood)
    b.beam('Lab_ridge_cap',(0,4.075,.03),(0,4.075,3.94),.075,iron)
    for z in [.13,3.83]:
        for i in range(7 if b.lod=='far' else 19):
            step=3.61/(7 if b.lod=='far' else 19);x=-1.805+(i+.5)*step;top=ry(x)-.11;bottom=3.13
            B('Lab_gable_board',(x,(top+bottom)/2,z),(step-.01,top-bottom,.055),wood)
        for side in [-1,1]:b.beam('Lab_gable_edge',(0,3.985,z),(side*1.85,3.115,z),.065,iron)
        # Small slatted high-level vent in the gable, mounted on the board face.
        for y in [3.45,3.52,3.59]:B('Lab_gable_louvre',(0,y,z+(.035 if z>2 else -.035)),(.43,.035,.045),iron)
    pts=[(x,ry(x)+.035+dy,z) for dy in [0,.015] for x,z in [(-1.69,2.91),(-1.01,2.91),(-1.01,3.59),(-1.69,3.59)]]
    flash=b.mesh('Lab_vent_flashing',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],lead)
    cutter=b.cyl('Temporary_flashing_hole',(-1.35,3.5,3.25),.208,1.0,iron);cut(flash,cutter);remove(cutter)
    ring(b,surface,'Lab_vent_weather_collar',(-1.35,3.445,3.25),(0,1,0),.202,.234,.20,lead)
    # Slender fume vent with open bore, founded independently; no masonry chimney.
    b.group='ChemicalStack'
    B('Lab_vent_footing',(-1.35,.39,3.25),(.64,.18,.64),concrete)
    vent=ring(b,surface,'Chemical_stack_iron_vent',(-1.35,4.84,3.25),(0,1,0),.18,.20,8.72,iron)
    cutter=b.cyl('Temporary_fume_entry',(-1.35,2.99,3.075),.132,.42,iron,axis='z');cut(vent,cutter);remove(cutter)
    b.cyl('Lab_vent_base_cap',(-1.35,.495,3.25),.21,.03,iron)
    for y in [.56,2.02,3.64,5.42,7.20,9.12]:ring(b,surface,'Lab_vent_joint',(-1.35,y,3.25),(0,1,0),.20,.228,.075,iron)
    for x in [-1.63,-1.07]:
        B('Lab_vent_anchor_foot',(x,.50,3.25),(.10,.04,.28),iron)
        b.beam('Lab_vent_anchor',(x,.52,3.25),(-1.35+(x+1.35)*.65,1.28,3.25),.035,iron)
    # Two broad collars have short braces to the neighbouring eave frame.
    b.group='Static'
    b.beam('Lab_vent_roof_brace',(-1.54,3.47,3.25),(-1.84,3.08,3.25),.04,iron)
    # A shallow cabinet top/plenum reads as laboratory furniture, not a furnace hood.
    for ob in b.col.objects:
        if ob.name.startswith(('Cupboard_side','Cupboard_back')):
            ob.data.materials.clear();ob.data.materials.append(iron)
    top=B('Cupboard_flat_extract_top',(-1.205,2.50,2.21),(1.15,.08,1.24),iron)
    cutter=b.cyl('Temporary_cupboard_throat',(-1.205,2.5,2.21),.13,.2,iron);cut(top,cutter);remove(cutter)
    route=rounded_path([(-1.205,2.54,2.21),(-1.205,2.99,2.21),(-1.35,2.99,2.66),(-1.35,2.99,3.25)],.16,8 if b.lod=='near' else 5)
    hollow_path(b,'Cupboard_exhaust',route,.13,.117,iron)
    # Trim the projecting branch inside the stack to leave an unobstructed chimney bore.
    branch=next(o for o in b.col.objects if o.name.startswith('Cupboard_exhaust'))
    cutter=b.cyl('Temporary_stack_clear_bore',(-1.35,3.0,3.25),.179,1.0,iron);cut(branch,cutter);remove(cutter)
    ring(b,surface,'Cupboard_inlet_flange',(-1.35,2.99,3.035),(0,0,1),.13,.16,.05,iron)
    # Timber lower drawer face replaces the open firebox-like bay under the cabinet.
    for z in [1.85,2.53]:
        B('Lab_hood_lower_cabinet',(-1.205,.76,z),(1.07,.67,.63),wood)
        B('Lab_hood_drawer',(-.655,.93,z),(.035,.22,.60),wood)
        b.beam('Lab_hood_handle',(-.62,.95,z-.12),(-.62,.95,z+.12),.019,iron)
    # Cold chemistry: stand-mounted burette above a receiving flask, no burner/hearth.
    B('Titration_stand_base',(-1.46,1.245,2.02),(.25,.03,.30),iron)
    b.cyl('Titration_stand_rod',(-1.39,1.76,2.02),.014,1.0,iron)
    vessel(b,'Titration_burette',(-1.02,1.51,2.02),[(0,.018),(.06,.026),(.65,.026),(.65,.018),(.08,.018)],green)
    b.beam('Titration_clamp',(-1.39,1.94,2.02),(-1.05,1.94,2.02),.018,brass)
    ring(b,surface,'Titration_clamp_ring',(-1.02,1.94,2.02),(0,1,0),.026,.039,.034,brass)
    b.cyl('Titration_stopcock',(-1.02,1.56,2.02),.028,.11,brass,axis='z')
    vessel(b,'Titration_receiver',(-1.02,1.23,2.02),[(0,.085),(.025,.09),(.16,.034),(.22,.034),(.22,.023),(.16,.023)],green)
    vessel(b,'Hood_beaker',(-1.05,1.23,2.48),[(0,.072),(.018,.080),(.22,.080),(.22,.065),(.03,.065)],green)
    return route
