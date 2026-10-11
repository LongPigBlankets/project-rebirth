"""Chemical Room G1: works laboratory within the established workshop annex contract."""
import argparse,hashlib,json,math,random,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1])]
from workshop_mesh import Build
from contract_checks import anchors
from pipe_shapes import rounded_path
from fabricated_ducts import rectangle_to_round,ring
from forge_extraction import hollow_path
from laboratory_shapes import vessel,bottle
from masonry_uv import shared_planar_uv
from curved_shapes import smooth
import industrial_finishes as finishes
import shared_materials
import tokens
p=argparse.ArgumentParser();p.add_argument('--project',required=True);p.add_argument('--output',required=True)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);root=Path(a.project).resolve();out=Path(a.output).resolve()
spec=json.loads((root/'docs/asset-workflow/reviews/chemical-g1/scoped-contract.json').read_text());source=root/spec['base_source']
assert hashlib.sha256(source.read_bytes()).hexdigest()==spec['base_source_sha256']
out.mkdir(parents=True,exist_ok=False);bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene
for c in bpy.data.collections:c.hide_render=c.hide_viewport=False
iron=next(m for m in bpy.data.materials if m.get('token')=='Local_ForgedIron');steel=next(m for m in bpy.data.materials if m.get('token')=='Local_WorkingSteel')
concrete=next(m for m in bpy.data.materials if m.get('token')=='Local_FineConcrete');sheet=next(m for m in bpy.data.materials if m.get('token')=='Local_ReclaimedSheet')
wood=bpy.data.materials['Workshop_Timber'];brick=next(m for m in bpy.data.materials if m.get('token')=='Shared_Brick')
slate,lead,green,amber=[shared_materials.material(root,'Local_'+n,'workshop') for n in ['LabSlate','LabLead','LabBottleGreen','LabBottleAmber']]
brass=shared_materials.material(root,'Accent_Brass','workshop');paint=shared_materials.material(root,'Shared_BlueShell','workshop')
# Shared shell texture is neutral grey; chemistry tint is applied by the game factory.
bs=paint.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*tokens.hex_to_linear(tokens.load(root).industries['chemistry']['paint_color']),1)
from vaulted_rooflight import workshop_glass
glass=workshop_glass()
sash_glass=shared_materials.material(root,'Local_LabSashGlass','workshop')
sash_glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.18
sash_glass.surface_render_method='DITHERED' 

def bounds(o):
    ps=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices];return [min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]
def signature(obs):
    return hashlib.sha256(json.dumps([(o.name,[tuple(v.co) for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons],[m.name for m in o.data.materials],[[list(d.uv) for d in uv.data] for uv in o.data.uv_layers],[list(d.color) for d in o.data.color_attributes['Weathering'].data]) for o in obs]).encode()).hexdigest()
def cut(ob,cutter):
    mod=ob.modifiers.new('Real_opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
def surface(b,n,v,f,m,curved):
    o=b.mesh(n,v,f,m)
    if curved:smooth(o)
    return o


def build(lod):
    random.seed(290941);col=bpy.data.collections['forge_g1_'+lod+'_editable'];col.name='chemical_g1_'+lod+'_editable';b=Build(lod,col,iron,concrete);B=b.box
    keep=('Independent_concrete_raft','Rear_brick_','Rear_door_','Rear_iron_','Side_brick_','Timber_post','Post_shoe','Eave_beam','Corner_knee','Front_tie','Roof_sheet','Standing_seam','Roof_purlin','Category_fascia')
    for ob in list(col.objects):
        if not ob.name.startswith(keep):bpy.data.objects.remove(ob,do_unlink=True)
    protected=[o for o in col.objects if not o.name.startswith('Category_fascia')];before=signature(protected)
    for ob in col.objects:
        if ob.name.startswith('Category_fascia'):ob.data.materials.clear();ob.data.materials.append(paint)
        if ob.get('assembly')!='Roof':ob['assembly']='RoomShell'
    # Narrow independently-founded masonry stack, continuous from open inlet to head.
    b.group='ChemicalStack';cx,cz=-1.35,3.25
    B('Chemical_stack_foundation',(cx,.39,cz),(.94,.18,.94),concrete)
    def masonry(n,p,s):
        o=B(n,p,s,brick);shared_planar_uv(o);return o
    for x in [cx-.30,cx+.30]:masonry('Chemical_stack_side',(x,4.81,cz),(.18,8.66,.78))
    masonry('Chemical_stack_back',(cx,4.81,cz+.30),(.42,8.66,.18))
    masonry('Chemical_stack_front_low',(cx,1.395,cz-.30),(.42,1.83,.18)) # top2.31
    masonry('Chemical_stack_front_high',(cx,5.91,cz-.30),(.42,6.46,.18)) # bottom2.68
    # Insert an open round-to-rectangular entry in the masonry gap.
    for x in [cx-.32,cx+.32]:masonry('Chemical_stack_coping',(x,9.14,cz),(.22,.12,.86))
    for z in [cz-.32,cz+.32]:masonry('Chemical_stack_coping',(cx,9.14,z),(.42,.12,.22))
    for y in [3.15,5.65,8.15]:
        for x in [cx-.40,cx+.40]:B('Chemical_stack_strap',(x,y,cz),(.025,.055,.83),iron)
        for z in [cz-.40,cz+.40]:B('Chemical_stack_strap',(cx,y,z),(.83,.055,.025),iron)
    # Four sloping flashing strips seal the inherited square roof aperture.
    b.group='Roof'
    for xa,xb,za,zb in [(-1.83,-1.74,2.76,3.74),(-.96,-.87,2.76,3.74),(-1.74,-.96,2.76,2.86),(-1.74,-.96,3.64,3.74)]:
        pts=[(x,3.40-z*.13+.025+dy,z) for dy in [0,.012] for x,z in [(xa,za),(xb,za),(xb,zb),(xa,zb)]]
        b.mesh('Chemical_stack_flashing',pts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],lead)
    b.group='Static'
    # Fume cupboard, 1.26m wide along Z, working sill .92m above the room floor.
    for x in [-1.72,-.69]:
        for z in [1.65,2.77]:B('Cupboard_leg',(x,.73,z),(.08,.86,.08),iron)
    B('Cupboard_sill',(-1.205,1.19,2.21),(1.15,.08,1.28),slate)
    B('Cupboard_lower_stretcher',(-1.205,.49,2.21),(1.15,.05,1.16),iron)
    for z in [1.56,2.80]:B('Cupboard_side',(-1.205,1.845,z),(1.15,1.23,.035),sheet)
    B('Cupboard_back',(-1.775,1.845,2.21),(.04,1.23,1.34),sheet)
    B('Cupboard_baffle',(-1.62,1.84,2.21),(.025,1.02,1.25),slate) # free top/bottom slots
    B('Cupboard_header',(-.635,2.38,2.21),(.055,.16,1.34),paint)
    for z in [1.55,2.87]:B('Sash_guide',(-.62,1.92,z),(.075,1.44,.075),iron)
    # Tapered hollow crown. A rectangle-to-round helper stays open at both ends.
    rectangle_to_round(b,surface,'Cupboard_gathering_crown',(-1.205,2.21),2.46,2.72,1.15,1.24,.16,sheet,.015)
    route=rounded_path([(-1.205,2.72,2.21),(-1.205,2.79,2.21),(-1.35,2.79,2.57),(-1.35,2.495,2.77),(-1.35,2.495,3.02)],.055,5 if lod=='near' else 3)
    hollow_path(b,'Cupboard_exhaust',route,.16,.145,sheet)
    # Rectangular steel surround seals the socket round the round duct.
    plate=B('Cupboard_stack_socket',(-1.35,2.495,2.95),(.44,.37,.035),iron)
    cutter=b.cyl('Temporary_socket_bore',(-1.35,2.495,2.95),.161,.15,iron,axis='z');cut(plate,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
    ring(b,surface,'Cupboard_inlet_flange',(-1.35,2.495,2.88),(0,0,1),.16,.19,.035,iron)
    # Raised sash and exposed counterweights: strings loop over real pulleys.
    b.group='FumeSash'
    B('Sash_glass',(-.626,1.985,2.21),(.012,.66,1.18),sash_glass)
    for y in [1.64,2.33]:B('Sash_crossbar',(-.61,y,2.21),(.06,.045,1.26),iron)
    for z in [1.595,2.825]:B('Sash_stile',(-.61,1.985,z),(.06,.735,.04),iron)
    b.beam('Sash_handle',(-.56,1.64,2.02),(-.56,1.64,2.40),.025,brass)
    b.group='Static'
    for z in [1.54,2.88]:
        # Pulley axis Z; two strands at x=-.62/- .78 flank its groove.
        b.cyl('Sash_pulley',(-.70,2.60,z),.08,.04,iron,axis='z')
        B('Pulley_bearing',(-.70,2.60,z+(-.035 if z<2 else .035)),(.10,.10,.03),iron)
        B('Pulley_bracket',(-.70,2.49,z),(.11,.16,.04),iron)
        pts=[(-.62,2.33,z),(-.62,2.60,z)]+[(-.70+.08*math.cos(t),2.60+.08*math.sin(t),z) for t in [i*math.pi/8 for i in range(1,9)]]+[(-.78,1.94,z)]
        b.tube('Sash_counterweight_cord',pts,.007,slate)
        b.cyl('Sash_counterweight',(-.78,1.76,z),.033,.36,iron)
    # Spirit lamp and supported retort, intentionally idle, no gas/electric main.
    vessel(b,'Hood_spirit_lamp',(-1.05,1.23,2.02),[(0,.09),(.08,.10),(.115,.055),(.13,.025)],amber,cap_top=True)
    b.cyl('Lamp_wick_cap',(-1.05,1.365,2.02),.035,.035,brass)
    for z in [1.88,2.16]:B('Retort_tripod_foot',(-1.05,1.245,z),(.22,.03,.05),iron)
    for x in [-1.18,-.92]:b.beam('Retort_support_leg',(x,1.26,2.02),(x,1.52,2.02),.018,iron)
    ring(b,surface,'Retort_support_ring',(-1.05,1.52,2.02),(0,1,0),.095,.113,.02,iron)
    vessel(b,'Retort_flask',(-1.05,1.455,2.02),[(0,.045),(.08,.10),(.16,.12),(.24,.085),(.31,.026),(.36,.026)],green)
    # Glass neck exits toward a receiver. A separate stand supports the neck.
    b.tube('Retort_delivery_neck',rounded_path([(-1.05,1.815,2.02),(-1.05,1.92,2.02),(-1.05,1.92,2.42),(-1.05,1.66,2.48)],.055,4),.023,green)
    vessel(b,'Retort_receiver',(-1.05,1.23,2.48),[(0,.07),(.04,.09),(.18,.075),(.27,.031),(.35,.031),(.35,.022),(.27,.022)],amber)
    B('Retort_stand_base',(-1.42,1.245,2.38),(.20,.03,.22),iron)
    b.cyl('Retort_stand_rod',(-1.42,1.60,2.38),.012,.70,iron)
    b.beam('Retort_neck_clamp',(-1.42,1.92,2.38),(-1.08,1.92,2.38),.018,brass)
    ring(b,surface,'Retort_neck_clamp_ring',(-1.05,1.92,2.38),(0,0,1),.023,.033,.025,brass)
    # Contained crated reagent stores, separated from the hood by a slate divider.
    B('Reagent_divider',(-1.22,1.29,1.46),(1.10,1.80,.035),slate)
    for x in [-1.73,-.70]:
        for z in [.39,1.37]:B('Rack_post',(x,1.05,z),(.055,1.50,.055),iron)
    for y in [.43,1.13]:
        B('Rack_shelf',(-1.215,y,.88),(1.10,.055,1.03),iron)
        for i,z in enumerate([.57,.89,1.21]):
            x=-1.20;floor=y+.0275
            B('Carboy_crate_floor',(x,floor+.02,z),(.43,.04,.28),wood)
            bottle(b,'Stock_carboy',(x,floor+.04,z),.105,.40,green if i!=1 else amber,wood)
            for xx in [x-.19,x+.19]:
                for zz in [z-.12,z+.12]:B('Carboy_crate_corner',(xx,floor+.25,zz),(.035,.44,.035),wood)
                for h in [.13,.32]:B('Carboy_crate_slat',(xx,floor+h,z),(.025,.055,.25),wood)
            for zz in [z-.127,z+.127]:
                for h in [.13,.32]:B('Carboy_crate_slat',(x,floor+h,zz),(.40,.055,.025),wood)
            B('Reagent_label',(x+.21,floor+.25,z),(.006,.08,.13),slate)
    # Opposite slate-topped cabinet bench; sink cut through actual worktop.
    for x in [.77,1.67]:
        for z in [.46,1.78,3.37]:B('Bench_leg',(x,.72,z),(.075,.84,.075),wood)
    top=B('Bench_slate_top',(1.22,1.18,1.92),(1.06,.08,3.12),slate)
    cutter=B('Temporary_sink_opening',(1.20,1.1,.91),(.70,.7,.67),iron);cut(top,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
    B('Bench_back_rail',(1.70,1.29,1.92),(.06,.15,3.12),wood)
    for z in [1.70,2.39,3.07]:
        B('Bench_drawer_carcass',(1.23,.85,z),(.95,.58,.63),wood)
        B('Bench_drawer_front',(.745,.91,z),(.04,.38,.58),wood)
        for zz in [z-.15,z+.15]:b.cyl('Drawer_handle_foot',(.710,.94,zz),.018,.04,brass,axis='x')
        b.beam('Drawer_handle',(.683,.94,z-.15),(.683,.94,z+.15),.021,brass)
    # Lead lining has a real bowl; the bottom is bored into the trap.
    bottom=B('Sink_bottom',(1.20,.955,.91),(.70,.025,.67),lead)
    cutter=b.cyl('Temporary_sink_drain',(1.20,.955,.91),.037,.10,iron);cut(bottom,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
    for x in [.85,1.55]:B('Sink_side',(x,1.09,.91),(.025,.27,.70),lead)
    for z in [.575,1.245]:B('Sink_end',(1.20,1.09,z),(.70,.27,.025),lead)
    for x in [.825,1.575]:B('Sink_rolled_rim',(x,1.231,.91),(.06,.025,.75),lead)
    for z in [.55,1.27]:B('Sink_rolled_rim',(1.20,1.231,z),(.78,.025,.06),lead)
    for x in [.87,1.54]:B('Sink_support',(x,.935,.91),(.05,.04,.67),iron)
    # Hand-fill tank and brackets transfer weight to the side wall.
    vessel(b,'Gravity_water_tank',(1.46,1.73,.50),[(0,.19),(.02,.22),(.48,.22),(.51,.18)],lead,cap_top=True)
    b.cyl('Water_tank_fill_lid',(1.46,2.25,.50),.09,.04,lead)
    for z in [.37,.63]:
        b.beam('Tank_wall_bracket',(1.80,1.68,z),(1.24,1.68,z),.04,iron)
        b.beam('Tank_bracket_knee',(1.80,1.39,z),(1.37,1.68,z),.035,iron)
    B('Tank_bearing_plate',(1.46,1.715,.50),(.49,.03,.48),iron)
    B('Tank_wall_mount',(1.80,1.53,.50),(.045,.42,.43),iron)
    # New upright carries tank bracket down to the brick plinth, not a floating wall pad.
    B('Tank_bracket_post',(1.80,1.43,.50),(.07,.82,.08),iron)
    b.tube('Water_supply',rounded_path([(1.46,1.73,.50),(1.46,1.51,.50),(1.66,1.51,.50),(1.66,1.51,.91),(1.66,1.43,.91),(1.38,1.43,.91),(1.38,1.35,.91)],.045,5),.017,brass)
    b.cyl('Tap_valve',(1.66,1.50,.91),.035,.10,brass)
    b.beam('Tap_cross_handle',(1.59,1.565,.91),(1.73,1.565,.91),.016,brass)
    drain=rounded_path([(1.20,.96,.91),(1.20,.72,.91),(1.20,.66,.78),(1.20,.66,.67),(1.20,.78,.61),(1.20,.78,.52),(1.20,.64,.52)],.04,4)
    hollow_path(b,'Sink_trap_to_receiver',drain,.036,.026,lead)
    vessel(b,'Contained_waste_receiver',(1.20,.30,.52),[(0,.15),(.04,.18),(.28,.18),(.34,.065),(.39,.050),(.39,.039),(.34,.039)],lead)
    # Reagent shelf brackets bear on bench; bottles have closed stoppers and seats.
    for z in [1.79,3.25]:B('Reagent_shelf_post',(1.69,1.64,z),(.035,.86,.035),iron)
    B('Reagent_shelf',(1.54,1.94,2.52),(.33,.035,1.66),wood)
    for i,z in enumerate([1.90,2.18,2.46,2.74,3.02,3.22]):bottle(b,'Bench_reagent',(1.53,1.9575,z),.066,.24 if i%2 else .30,amber if i%2 else green,wood)
    # Beam balance with two suspended pans and a readable brass beam.
    B('Balance_base',(1.20,1.245,2.88),(.56,.05,.46),wood)
    b.cyl('Balance_column',(1.20,1.50,2.88),.025,.46,brass)
    b.beam('Balance_beam',(1.20,1.73,2.61),(1.20,1.73,3.15),.024,brass)
    for z in [2.64,3.12]:
        for dx,dz in [(-.085,0),(.07,-.05),(.07,.05)]:b.beam('Balance_chain',(1.20,1.73,z),(1.20+dx,1.45,z+dz),.006,brass)
        vessel(b,'Balance_pan',(1.20,1.435,z),[(0,.055),(.025,.11)],brass,cap_top=False)
    B('Balance_pointer',(1.196,1.62,2.88),(.012,.19,.008),iron)
    # Test-tube rack on worktop, flasks and mortar beside it.
    B('Tube_rack_base',(1.08,1.24,2.13),(.36,.04,.37),wood)
    for x in [.94,1.22]:B('Tube_rack_end',(x,1.36,2.13),(.035,.24,.37),wood)
    rack=B('Tube_rack_upper',(1.08,1.44,2.13),(.31,.035,.37),wood)
    for z in [2.02,2.13,2.24]:
        cutter=b.cyl('Temporary_tube_hole',(1.08,1.44,z),.030,.10,iron);cut(rack,cutter);bpy.data.objects.remove(cutter,do_unlink=True)
        vessel(b,'Test_tube',(1.08,1.26,z),[(0,.01),(.02,.026),(.29,.026),(.29,.018),(.04,.018)],green)
    vessel(b,'Bench_flask',(.99,1.22,1.59),[(0,.09),(.025,.105),(.23,.035),(.31,.035),(.31,.025),(.23,.025)],green)
    vessel(b,'Mortar',(1.42,1.22,1.56),[(0,.075),(.05,.10),(.13,.13),(.13,.105),(.055,.066)],slate)
    b.beam('Pestle',(1.42,1.29,1.56),(1.50,1.47,1.58),.028,slate)
    # Tidy framed casement strips maintain daylight without hiding the work aisle.
    b.group='RoomShell'
    for x in [-1.84,1.84]:
        for z in [.83,2.0,3.13]:
            B('High_casement_pane',(x,2.51,z),(.022,.40,1.08),glass)
            for zz in [z-.55,z+.55]:B('High_casement_mullion',(x,2.51,zz),(.05,.45,.035),iron)
        for y in [2.295,2.725]:B('High_casement_rail',(x,y,1.98),(.06,.035,3.46),iron)
    # Supports to side posts, no invented window panes floating above a half-wall.
    for x in [-1.84,1.84]:
        for z in [1.42,2.56]:B('Casement_post',(x,1.875,z),(.055,1.71,.055),wood)
    for ob in col.objects:
        if ob.name.startswith(('Chemical_stack_',)) and brick in list(ob.data.materials):shared_planar_uv(ob)
    assert signature(protected)==before,'Inherited structural UV/weathering/geometry changed'
    # Owner revision: preserve equipment finishes while replacing only the shell,
    # chimney, extraction enclosure treatment and heated retort apparatus.
    excluded=('Rack_','Carboy_','Stock_carboy','Reagent_divider','Tank_bracket_post','Retort_','Hood_spirit_lamp','Lamp_wick','Cupboard_gathering','Cupboard_exhaust','Cupboard_stack_socket','Cupboard_inlet_flange','Cupboard_side','Cupboard_back')
    retained=[o for o in col.objects if (o.get('assembly') not in ['RoomShell','Roof','ChemicalStack'] or o.name.startswith('Independent_concrete_raft')) and not o.name.startswith(excluded)]
    retained_before=signature(retained)
    from chemical_room_shell import revise
    route=revise(b,wood,iron,brick,concrete,slate,lead,glass,sash_glass,green,brass,paint)
    from chemical_side_tank import build as side_tank
    b.side_tank=side_tank(b,steel,iron,concrete,lead,wood,paint)
    assert signature(retained)==retained_before,'Unchanged laboratory equipment surfaces changed'
    bpy.context.view_layer.update()
    b.exhaust=route;b.drain=drain
    return b,{'protected_objects':len(retained),'geometry_uv_weathering_material_hash':retained_before,'unchanged':True,'scope':'Existing laboratory equipment and concrete raft; owner-requested shell/extraction/heated-apparatus changes excluded'}


def check(b):
    errors=[];count=0
    def tree(o):
        o.data.calc_loop_triangles();return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(t.vertices) for t in o.data.loop_triangles],all_triangles=True)
    cache={o.name:tree(o) for o in b.col.objects}
    for ob in b.col.objects:
        lo,hi=bounds(ob);count+=1
        if any(mat.get('token')=='Shared_Brick' or 'brick' in mat.name.lower() for mat in ob.data.materials):errors.append(ob.name+' retains brick material')
        if lo[0]<-2.001 or hi[0]>2.001 or lo[2]<-.001 or hi[2]>4.001 or lo[1]<-.001 or hi[1]>9.201:errors.append(ob.name+' outside plot')
        if ob.get('assembly')=='ChemicalStack':
            if lo[0]<-1.84 or hi[0]>-.86 or lo[2]<2.76 or hi[2]>3.74:errors.append(ob.name+' outside chimney allowance')
        elif hi[1]>6.301:errors.append(ob.name+' too high')
        if not ob.name.startswith('Independent_concrete_raft') and all(min(hi[i],[.53,2.44,3.70][i])-max(lo[i],[-.53,.315,0][i])>.004 for i in range(3)):errors.append(ob.name+' blocks centre aisle')
        assert ob.data.uv_layers and ob.data.color_attributes.get('Weathering'),ob.name
    def collision(a,barriers):
        nonlocal count
        for ob in b.col.objects:
            if not ob.name.startswith(a):continue
            for other in b.col.objects:
                if ob==other or not other.name.startswith(barriers):continue
                count+=1
                if cache[ob.name].overlap(cache[other.name]):errors.append(ob.name+' intersects '+other.name)
    collision(('Cupboard_exhaust','Cupboard_flat_extract_top','Cupboard_side','Cupboard_sill','Cupboard_back'),('Lab_roof_','Lab_timber_post','Lab_eave_'))
    collision(('Lab_roof_',),('Chemical_stack_iron_vent','Lab_vent_joint','Sash_','Cupboard_'))
    collision(('Bench_','Sink_','Water_supply','Gravity_water','Reagent_shelf','Balance_'),('Roof_','Standing_seam','Corner_knee','Timber_post','High_casement_','Casement_post'))
    collision(('Sash_glass','Sash_stile','Sash_crossbar'),('Titration_','Hood_beaker','Cupboard_flat_extract_top','Lab_roof_'))
    collision(('Side_tank_shell',),('Lab_timber_post','Lab_lower_board','Lab_high_window','Lab_roof_','Tank_bay_recess_post','Cupboard_','Bench_','Lab_concrete_curb','Lab_eave_beam','Tank_bay_roof_trimmer'))
    collision(('Titration_receiver','Hood_beaker'),('Titration_stand_base','Cupboard_baffle','Sash_'))
    collision(('Contained_waste_receiver','Sink_trap_to_receiver'),('Bench_drawer','Bench_leg','Sink_support'))
    collision(('Stock_carboy',),('Carboy_crate_corner','Carboy_crate_slat','Reagent_divider','Cupboard_'))
    def clear(obs,p,q,label):
        nonlocal count
        start=Vector((p[0],-p[2],p[1]));delta=Vector((q[0],-q[2],q[1]))-start
        for ob in obs:
            count+=1
            if cache[ob.name].ray_cast(start,delta.normalized(),delta.length)[0] is not None:errors.append(label+' blocked by '+ob.name)
    stack=[o for o in b.col.objects if o.get('assembly')=='ChemicalStack']
    for dx,dz in [(0,0),(.12,0),(-.12,0),(0,.12),(0,-.12)]:clear(stack,(-1.35+dx,3.25,3.25+dz),(-1.35+dx,9.25,3.25+dz),'Stack bore')
    duct=[o for o in b.col.objects if o.name.startswith(('Cupboard_exhaust','Cupboard_stack_socket','Chemical_stack_'))]
    for p,q in zip(b.exhaust,b.exhaust[1:]):clear(duct,p,q,'Fume path')
    clear(duct,(-1.35,2.99,2.95),(-1.35,2.99,3.25),'Stack inlet')
    clear([o for o in b.col.objects if o.name.startswith(('Sink_','Bench_slate'))],(1.20,1.4,.91),(1.20,.88,.91),'Open sink/drain')
    for p,q in zip(b.drain,b.drain[1:]):clear([o for o in b.col.objects if o.name.startswith(('Sink_trap','Contained_waste'))],p,q,'Contained liquid route')
    assert not errors,errors
    return {'checks':count,'failures':errors,'scope':'All LOD bounds, clear central aisle, unchanged structural UV/weathering, hood/roof/stack, sash/apparatus, bottles/crates, bench/frame clearances; fume and contained drain bore continuity. Static geometry only.'}

metrics={};checks={};guards={};runtime=[];parents={};sources=[]
for lod in ['near','medium','far']:
 b,guards[lod]=build(lod);checks[lod]=check(b);sources.append(b.col);totals={'triangles':0,'surfaces':0,'parts':len(b.col.objects)}
 for group in sorted({o.get('assembly','Static') for o in b.col.objects}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for src in b.col.objects:
   if src.get('assembly','Static')!=group:continue
   ob=src.copy();ob.data=src.data.copy();scene.collection.objects.link(ob);ob.select_set(True);copies.append(ob)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=group+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles();totals['triangles']+=len(ob.data.loop_triangles);totals['surfaces']+=len(ob.data.materials)
  if group not in parents:
   par=bpy.data.objects.new(group,None);scene.collection.objects.link(par);parents[group]=par;runtime.append(par)
  ob.parent=parents[group];runtime.append(ob)
 metrics[lod]=totals;assert totals['triangles']<=spec['budget'][lod],totals;assert totals['surfaces']<=spec['budget']['surfaces'],totals
anchors(spec,runtime);bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=runtime[0]
bpy.ops.export_scene.gltf(filepath=str(out/'workshop_room_chemical.glb'),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for col in sources:col.hide_render=col.hide_viewport=not col.name.endswith('near_editable')
bpy.data.texts.new('Chemical_G1_scoped_contract.json').write(json.dumps(spec,indent=2));bpy.ops.wm.save_as_mainfile(filepath=str(out/'workshop_room_chemical.blend'))
for name,data in [('metrics',metrics),('retained-surfaces',guards),('geometry-checks',{'passed':True,'lods':checks})]:(out/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
print('CHEMICAL_G1_BUILD_COMPLETE',json.dumps(metrics))
