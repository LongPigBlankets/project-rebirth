"""Exposed full-height laboratory tank in the workshop-front side bay (local -X)."""
import math
import bpy
from fabricated_ducts import ring
from laboratory_shapes import vessel
from curved_shapes import smooth


def build(b,metal,iron,concrete,lead,wood,paint):
    B=b.box;cx,cz=-1.32,.82;r=.54
    def surface(builder,n,v,f,m,curved):
        ob=builder.mesh(n,v,f,m)
        if curved:smooth(ob)
        return ob
    def cut(ob,cutter):
        mod=ob.modifiers.new('Tank_bay_clearance','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
    def remove(ob):bpy.data.objects.remove(ob,do_unlink=True)
    # Bulk tank replaces this storage bay; bench bottles and the lab aisle remain.
    for ob in list(b.col.objects):
        if ob.name.startswith(('Rack_','Carboy_','Stock_carboy','Reagent_divider')):remove(ob)
    # Recess the wall beside the tank instead of growing into a neighbouring room slot.
    cutter=B('Temporary_tank_bay',(-1.58,1.75,.825),(.82,3.0,1.19),iron)
    for ob in list(b.col.objects):
        if ob.name.startswith(('Lab_lower_board','Lab_sill_rail','Lab_high_window','Lab_window_mullion','Lab_window_rail','Lab_timber_post','Lab_post_shoe','Lab_concrete_curb','Lab_eave_beam')):
            cut(ob,cutter)
            if not ob.data.polygons:remove(ob)
    remove(cutter)
    b.group='RoomShell'
    B('Tank_bay_recess_post',(-.70,2.10,.30),(.08,3.08,.08),wood)
    B('Tank_bay_recess_post',(-.70,2.10,1.38),(.08,3.08,.08),wood)
    for z in [.25,1.44]:B('Tank_bay_tie',(-1.30,3.015,z),(1.20,.10,.08),iron)
    B('Tank_bay_roof_trimmer',(-.70,3.65,.84),(.10,.08,1.16),wood)
    # Proper roof opening and raised flashing around the penetrating tank shoulder.
    b.group='Roof'
    cutter=b.cyl('Temporary_tank_roof', (cx,3.45,cz),r+.035,1.4,iron)
    for ob in list(b.col.objects):
        if ob.name.startswith(('Lab_roof_sheet','Lab_roof_seam','Lab_roof_rafter','Lab_roof_purlin')):cut(ob,cutter)
    remove(cutter)
    pts=[(x,4.03+.47*x+.034+dy,z) for dy in [0,.014] for x,z in [(cx-.64,cz-.64),(cx+.64,cz-.64),(cx+.64,cz+.64),(cx-.64,cz+.64)]]
    flash=b.mesh('Tank_roof_flashing',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],lead)
    cutter=b.cyl('Temporary_tank_flashing',(cx,3.45,cz),r+.01,1.4,iron);cut(flash,cutter);remove(cutter)
    # Sloped annular boot seals the clearance to the straight tank shell.
    n=32 if b.lod=='near' else 16
    pts=[(cx+rr*math.cos(i*math.tau/n),4.03+.47*(cx+rr*math.cos(i*math.tau/n))+.054+dy,cz+rr*math.sin(i*math.tau/n)) for rr,dy in [(r,0),(r+.035,0),(r+.035,.02),(r,.02)] for i in range(n)]
    b.mesh('Tank_roof_sealing_boot',pts,[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)],lead)
    # All tank components live in one separate non-animated group.
    b.group='SideTank'
    B('Side_tank_pad',(cx,.355,cz),(1.16,.11,1.16),concrete)
    for dx,dz in [(-.32,-.32),(.32,-.32),(-.32,.32),(.32,.32)]:
        B('Side_tank_foot',(cx+dx,.43,cz+dz),(.15,.04,.15),iron)
        B('Side_tank_leg',(cx+dx,.675,cz+dz),(.075,.45,.075),iron)
    profile=[(0,.19),(.04,.32),(.11,.45),(.20,.525),(.26,r),(3.07,r),(3.17,.515),(3.27,.43),(3.35,.29),(3.39,.17)]
    vessel(b,'Side_tank_shell',(cx,.68,cz),profile,metal,cap_top=True)
    for y in [.95,2.02,3.30]:ring(b,surface,'Side_tank_hoop',(cx,y,cz),(0,1,0),r,r+.017,.045,iron)
    b.cyl('Side_tank_inspection_neck',(cx,4.10,cz),.17,.06,iron)
    b.cyl('Side_tank_hatch',(cx,4.14,cz),.205,.025,metal)
    for dx in [-.10,.10]:B('Side_tank_hatch_handle_foot',(cx+dx,4.175,cz),(.025,.045,.03),iron)
    b.beam('Side_tank_hatch_handle',(cx-.10,4.20,cz),(cx+.10,4.20,cz),.02,iron)
    # Outward service boss with an explicitly closed valve; no invented good/pipe port.
    b.cyl('Side_tank_service_boss',(cx-.565,1.00,cz),.055,.085,metal,axis='x')
    b.cyl('Side_tank_closed_valve',(cx-.625,1.00,cz),.066,.045,iron,axis='x')
    B('Side_tank_valve_handle',(cx-.625,1.105,cz),(.02,.13,.02),iron)
    b.beam('Side_tank_valve_lever',(cx-.625,1.17,cz-.07),(cx-.625,1.17,cz+.07),.018,iron)
    # Riveted horizontal seams communicate early fabricated metal, not stainless TL4.
    if b.lod=='near':
        for y in [.95,2.02,3.30]:
            for i in range(16):
                t=i*math.tau/16;x=cx+(r+.023)*math.cos(t);z=cz+(r+.023)*math.sin(t)
                # Small studs on the hoops; only near LOD pays for them.
                b.cyl('Side_tank_hoop_rivet',(x,y,z),.010,.022,iron,axis='y')
    # Discrete category badge mounted to the outer-facing tank surface.
    B('Side_tank_badge',(cx-r-.006,2.53,cz),(.018,.26,.20),paint)
    b.group='Static'
    return {'center':[cx,cz],'radius':r,'top':4.22,'side':'local -X; workshop front (+Z) on east_north mount'}
