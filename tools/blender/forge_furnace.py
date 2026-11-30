"""G2 enclosed reheat furnace and replaceable wall infill, in Godot metres.

Uses existing refractory/brick finishes. Openings are actual hollow geometry;
burner and flue penetrations are cut before export, not hidden intersections.
"""
import math
import bpy
from mathutils import Vector
from pipe_shapes import rounded_path
from masonry_uv import shared_planar_uv
from fabricated_ducts import ring
import shared_materials


def build(b, root, satin, sheet, steel, iron, blue):
    B=b.box
    refractory=shared_materials.material(root,'Shared_Refractory','workshop')
    brick=bpy.data.materials['Workshop_Brick']
    def surface(builder,name,verts,faces,mat,smooth):
        return builder.mesh(name,verts,faces,mat)
    def bore(target, cutter):
        mod=target.modifiers.new('Real_service_opening','BOOLEAN')
        mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        bpy.context.view_layer.objects.active=target
        bpy.ops.object.modifier_apply(modifier=mod.name)
    def profile(w,h,c):
        # Fabricated chamfered cabinet, deliberately not a polygonal cylinder.
        return [(-w/2+c,-h/2),(w/2-c,-h/2),(w/2,-h/2+c),
                (w/2,h/2-c),(w/2-c,h/2),(-w/2+c,h/2),
                (-w/2,h/2-c),(-w/2,-h/2+c)]
    def tunnel(name,x0,x1,outer,inner,mat):
        verts=[(x,1.52+y,2.17+z) for x,p in [(x0,outer),(x1,outer),(x1,inner),(x0,inner)] for z,y in p]
        faces=[(j*8+i,j*8+(i+1)%8,((j+1)%4)*8+(i+1)%8,((j+1)%4)*8+i) for j in range(4) for i in range(8)]
        return b.mesh(name,verts,faces,mat)
    # Separate load-bearing stand, with no floating corners or combustible parts.
    for x in [-1.61,-.69]:
        for z in [1.78,2.56]:
            B('Furnace_stand_foot',(x,.325,z),(.22,.05,.22),steel)
            B('Furnace_stand_leg',(x,.64,z),(.09,.58,.09),satin)
        B('Furnace_stand_runner',(x,.96,2.17),(.12,.12,1.02),satin)
        B('Furnace_stand_low_tie',(x,.48,2.17),(.07,.07,.78),satin)
    for z in [1.78,2.56]:B('Furnace_stand_crossbar',(-1.15,.96,z),(.92,.12,.10),satin)
    outer=profile(1.04,1.00,.12);middle=profile(.992,.952,.106);inner=profile(.68,.64,.07)
    shell=tunnel('Furnace_steel_shell',-1.716,-.57,outer,middle,satin)
    lining=tunnel('Furnace_refractory_lining',-1.692,-.55,middle,inner,refractory)
    def cap(name,x0,x1,section,mat):
        verts=[(x,1.52+y,2.17+z) for x in [x0,x1] for z,y in section]
        return b.mesh(name,verts,[tuple(range(7,-1,-1)),tuple(range(8,16))]+[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)],mat)
    cap('Furnace_back_plate',-1.740,-1.716,outer,satin)
    cap('Furnace_back_insulation',-1.716,-1.540,middle,refractory)
    # Loading face faces the operator aisle. A thick blue perimeter leaves the bore clear.
    tunnel('Furnace_loading_frame',-.585,-.54,profile(1.07,1.03,.12),profile(.88,.84,.09),blue)
    B('Furnace_charge_sill',(-.64,1.185,2.17),(.32,.06,.66),steel)
    # Two short billets sit on the refractory floor, wholly inside the chamber.
    for z in [2.04,2.30]:B('Heated_billet',(-1.075,1.235,z),(.76,.065,.07),bpy.data.materials['Forge_Embers'])
    # Atmospheric burners: real bores through the roof/liner; no redundant coal blower.
    burners=[]
    for z in [1.96,2.38]:
        cutter=b.cyl('Temporary_burner_bore',(-1.47,1.98,z),.061,.62,iron)
        for ob in [shell,lining]:bore(ob,cutter)
        bpy.data.objects.remove(cutter,do_unlink=True)
        burners.append(ring(b,surface,'Furnace_burner_throat',(-1.47,2.020,z),(0,1,0),.050,.060,.36,steel))
        ring(b,surface,'Burner_mount_collar',(-1.47,2.04,z),(0,1,0),.061,.097,.04,steel)
        ring(b,surface,'Burner_air_mixer',(-1.47,2.30,z),(0,1,0),.055,.085,.20,satin)
        B('Burner_injector_bridge',(-1.47,2.41,z),(.20,.025,.04),steel)
        b.cyl('Burner_gas_injector',(-1.47,2.42,z),.018,.08,iron)
    # Open rectangular flue, lofted upward and back into the preserved stack aperture.
    cutter=B('Temporary_flue_opening',(-.92,1.98,2.33),(.28,.65,.18),iron)
    for ob in [shell,lining]:bore(ob,cutter)
    bpy.data.objects.remove(cutter,do_unlink=True)
    rings=[]
    for wall in [-.016,0]:
        for y in [1.85,2.25]:
            rings.append([(-.92+dx*(.14+wall),y,2.33+dz*(.09+wall)) for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        for z in [2.78,3.05]:
            rings.append([(-1.35+dx*(.21+wall),2.49+dy*(.09+wall),z) for dx,dy in [(-1,1),(1,1),(1,-1),(-1,-1)]])
    faces=[]
    for skin in [0,4]:
        for j in range(3):
            faces += [((skin+j)*4+i,(skin+j)*4+(i+1)%4,(skin+j+1)*4+(i+1)%4,(skin+j+1)*4+i) for i in range(4)]
    for end in [0,3]:faces += [(end*4+i,end*4+(i+1)%4,(end+4)*4+(i+1)%4,(end+4)*4+i) for i in range(4)]
    b.mesh('Furnace_hollow_exhaust',[v for r in rings for v in r],faces,sheet)
    # Solid fasteners sit outside the chamber opening, never across the bore.
    if b.lod!='far':
        for z in [1.72,2.62]:
            for y in [1.15,1.89]:b.cyl('Loading_frame_bolt',(-.515,y,z),.018,.04,steel,axis='x')
        for x in [-1.68,-.65]:
            for z in [1.68,2.66]:B('Casing_seam',(x,1.51,z),(.035,.74,.018),steel)
    # Connected host-service gas train, behind the hot loading face and clear of doors.
    def pipe(name,pts,r=.018):return b.tube(name,rounded_path(pts,.07,5 if b.lod=='near' else 3),r,steel)
    B('Gas_control_cabinet',(-1.44,1.35,.39),(.56,.62,.30),sheet)
    B('Gas_control_face',(-1.44,1.35,.55),(.47,.48,.025),blue)
    for x in [-1.60,-1.29]:b.cyl('Gas_control_dial',(x,1.40,.58),.04,.025,iron,axis='z')
    B('Gas_control_display',(-1.44,1.53,.58),(.17,.07,.02),iron)
    # Cabinet is supported by rear-wall brackets, unlike a floating service box.
    for x in [-1.65,-1.23]:B('Gas_cabinet_wall_bracket',(x,1.35,.18),(.045,.40,.12),steel)
    B('Gas_train_wall_standoff',(-1.08,2.57,.28),(.045,.045,.30),steel)
    pipe('Host_gas_feed',[(-1.44,.69,.19),(-1.44,.69,.39),(-1.44,1.04,.39)],.025)
    pipe('Gas_manifold',[(-1.20,1.35,.43),(-1.08,1.35,.43),(-1.08,2.57,.43),(-1.08,2.57,2.38),(-1.47,2.57,2.38)])
    pipe('Burner_one_feed',[(-1.08,2.57,1.96),(-1.47,2.57,1.96),(-1.47,2.44,1.96)])
    pipe('Burner_two_feed',[(-1.47,2.57,2.38),(-1.47,2.44,2.38)])
    # Existing shared brick remains at plinth height; replace upper rear piers/infill.
    for x in [-1.43,1.43]:
        ob=B('Rear_brick_plinth',(x,.66,.10),(.96,.72,.18),brick);shared_planar_uv(ob)
        B('Rear_infill_panel',(x,1.835,.10),(.96,1.63,.08),sheet)
        for dx in [-.45,.45]:B('Rear_infill_stile',(x+dx,1.825,.145),(.06,1.65,.08),satin)
        for y in [1.04,2.64]:B('Rear_infill_rail',(x,y,.145),(.96,.06,.08),satin)
        for dx in [-.30,0,.30]:B('Rear_panel_stiffener',(x+dx,1.84,.05),(.025,1.52,.028),steel)
        # Side panels behind machinery add enclosure without concealing the hot-work area.
        side=-1.84 if x<0 else 1.84
        B('Side_infill_panel',(side,1.52,.85),(.045,1.0,1.06),sheet)
        for z in [.32,1.38]:B('Side_infill_stile',(side,1.52,z),(.08,1.04,.045),satin)
        for y in [1.04,2.02]:B('Side_infill_rail',(side,y,.85),(.08,.05,1.10),satin)
        for z in [.52,.72,.92,1.12]:B('Side_panel_rib',(side+(-.032 if x<0 else .032),1.51,z),(.025,.92,.025),steel)
        B('Side_brick_coping',(side,1.025,2.50),(.20,.025,2.18),steel)
    B('Rear_door_steel_lintel',(0,2.65,.10),(1.98,.30,.18),satin)
    # New surfaces only: neutral weathering and established masonry density.
    for ob in [shell,lining]:
        for c in ob.data.color_attributes['Weathering'].data:c.color=(1,1,1,1)
    for ob in b.col.objects:
        if refractory in list(ob.data.materials):shared_planar_uv(ob)
