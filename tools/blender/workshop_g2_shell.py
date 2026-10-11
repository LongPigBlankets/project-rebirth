"""G2 modular shell; Blender Z-up, four outward-facing room sockets in Godot metres."""
import math
import bpy
from mathutils import Vector

def rebuild(col,lod,K,box,beam,cylinder,wood,iron,brick,roof,glass,project):
    B=lambda n,p,s,**kw:box(K,n,p,s,lod,**kw)
    removed=('Upright','Knee_brace','Eave_beam','Left_brick_core','Left_wall_brick','Cross_beam','Salvaged_sheet','Sheet_rib','Roof_fastener','Roof_edge','Roof_drip_edge','Roof_flashing','Equipment_shelf','Parts_bin','Bar_stock')
    for ob in list(col.objects):
        if ob.name.startswith(removed):bpy.data.objects.remove(ob,do_unlink=True)
    # Keep the working equipment, but leave the four side door approaches clear.
    bench_names=('Workbench_','Bench_','Vise_','Hammer_','Metal_stock','Drawer_pull')
    for ob in list(col.objects):
        if ob.name.startswith('Drill_'):ob.location.x-=.50
        if ob.name.startswith('Anvil_'):ob.location.y+=.80
        if ob.name.startswith(('Kiln_','Extraction_','Hood_','Sheet_flue_','Flue_','Rain_cap_','Improvised_rain_cap')):ob.location.y+=.82
        if ob.name.startswith(bench_names):
            points=[ob.matrix_world@v.co for v in ob.data.vertices]
            cx=sum(p.x for p in points)/len(points);cy=sum(p.y for p in points)/len(points)
            if cy>1.6 and abs(cx)>1.3:ob.location.x+=-.48 if cx>0 else .48
    # Frame columns sit BETWEEN the passage intervals, never in a future doorway.
    for side in [-1,1]:
        for y in [-3.20,0,3.20]:
            B('G2_Post',(side*3.43,y,1.49),(.18,.18,2.42))
            B('G2_Post_shoe',(side*3.43,y,.36),(.23,.23,.12),mat=iron)
        B('G2_Eave_beam',(side*3.43,0,2.72),(.18,6.65,.20))
        # Two 1.6m-wide doorways, framed as removable room docking bays.
        for y,end in [(-2.0,'south'),(2.0,'north')]:
            sid=('west' if side<0 else 'east')+'_'+end
            for dy in [-.86,.86]:
                B('Bay_jamb_'+sid,(side*3.43,y+dy,1.435),(.20,.12,2.27),mat=iron)
                if lod!='far':
                    for z in [.53,1.20,2.33]:
                        cylinder(K,'Bay_anchor_bolt',(side*3.55,y+dy,z),.027,.045,lod,iron,axis='X')
            B('Bay_lintel_'+sid,(side*3.43,y,2.53),(.22,1.86,.16),mat=iron)
            # Flush walkable bridge to the module boundary at x +/-4.
            B('Bay_threshold_'+sid,(side*3.70,y,.25),(.60,1.60,.10),mat=iron)
            B('Bay_flashing_'+sid,(side*3.57,y,2.66),(.50,1.88,.045),mat=roof,rot=(0,side*.07,0))
            for dy in [-.94,.94]:
                B('Bay_coupling_lug_'+sid,(side*3.64,y+dy,1.95),(.18,.09,.25),mat=iron)
            # A removable bolted timber cassette, separate at every LOD.
            count=8 if lod=='near' else 4 if lod=='medium' else 1
            for i in range(count):
                ob=B('BayCover_panel_'+sid,(side*3.46,y-.8+(i+.5)*1.6/count,1.375),(.075,1.6/count-.008,2.13))
                ob['assembly']='BayCover_'+sid
            for z in [.62,2.10]:
                ob=B('BayCover_batten_'+sid,(side*3.51,y,z),(.035,1.60,.09));ob['assembly']='BayCover_'+sid
            # Bricked piers on the forge side; openings remain genuine holes.
        if side<0:
            for lo,hi in [(-3.25,-2.88),(-1.12,1.12),(2.88,3.25)]:
                B('G2_Brick_core',(side*3.43,(lo+hi)/2,1.42),(.23,hi-lo,2.24),mat=brick,tint=.63,bevel=0)
                if lod=='near':
                    for row in range(12):
                        for i in range(math.ceil((hi-lo)/.40)):
                            start=lo+i*.40;end=min(hi,start+.385)
                            if end>start:B('G2_Pier_brick',(side*3.43,(start+end)/2,.39+row*.18),(.27,end-start,.16),mat=brick,bevel=.002)
        for y in [-3.2,0,3.2]:
            # Tie beams and rafters support both slopes and the roof monitor.
            if side<0:B('G2_Tie_beam',(0,y,2.71),(6.80,.14,.16))
            beam(K,'G2_Rafter',(side*3.43,y,2.81),(side*.67,y,3.29),.13,lod)
            if lod!='far':beam(K,'G2_Knee_brace',(side*3.43,y,2.2),(side*2.97,y,2.62),.10,lod)
    # Two roof slopes, segmented sheeting, raised monitor and ridge-cap seams.
    xlo,xhi=.70,3.73
    zlo,zhi=3.39,2.88
    angle=math.atan((zlo-zhi)/(xhi-xlo));length=math.hypot(xhi-xlo,zlo-zhi)
    for side in [-1,1]:
        count=8 if lod=='near' else 4 if lod=='medium' else 1
        for i in range(count):
            y=-3.61+(i+.5)*7.22/count
            # Cut around the flue on the left central sheet pair, not through a solid roof.
            ya,yb=y-7.22/count/2+.004,y+7.22/count/2-.004
            spans=[(xlo,xhi,ya,yb)]
            if side<0 and ya<.23 and yb>-.23:
                spans=[]
                for a,b in [(ya,min(yb,-.23)),(max(ya,.23),yb)]:
                    if b>a:spans.append((xlo,xhi,a,b))
                for a,b in [(xlo,2.45),(2.91,xhi)]:spans.append((a,b,max(ya,-.23),min(yb,.23)))
            for xa,xb,aa,bb in spans:
                mid=(xa+xb)/2;z=zlo-(mid-xlo)*math.tan(angle)
                B('G2_Roof_sheet',(side*mid,(aa+bb)/2,z),(math.hypot(xb-xa,(xb-xa)*math.tan(angle)),bb-aa,.045),mat=roof,rot=(0,side*angle,0))
        if lod!='far':
            for i in range(17 if lod=='near' else 9):
                y=-3.60+i*7.20/(16 if lod=='near' else 8)
                # Skip seam over the actual flue hole.
                if side<0 and abs(y)<.26:continue
                B('G2_Standing_seam',(side*(xlo+xhi)/2,y,(zlo+zhi)/2+.027),(length,.025,.025),mat=roof,rot=(0,side*angle,0),bevel=0)
        B('G2_Fascia',(side*3.74,0,2.82),(.10,7.28,.15),mat=roof)
        # Open gutters: base and two lips; square downpipes at front corners.
        B('G2_Gutter_base',(side*3.84,0,2.76),(.15,7.25,.03),mat=iron)
        for dx in [-.075,.075]:B('G2_Gutter_lip',(side*3.84+dx,0,2.81),(.022,7.25,.11),mat=iron)
        B('G2_Downpipe',(side*3.84,-3.51,1.43),(.09,.09,2.60),mat=iron)
        for z in [.80,2.05]:
            beam(K,'G2_Downpipe_stay',(side*3.43,-3.20,z),(side*3.84,-3.51,z),.035,lod,iron)
            B('G2_Downpipe_strap',(side*3.84,-3.51,z),(.12,.12,.05),mat=iron)
        for y in [-3.1,-1.05,1.05,3.1]:B('Monitor_post',(side*.66,y,3.54),(.08,.09,.49))
        B('Monitor_sill',(side*.66,0,3.34),(.12,6.30,.08),mat=iron)
        B('Monitor_head',(side*.66,0,3.76),(.12,6.40,.08),mat=iron)
        if side>0:
            for i in range(6):B('Monitor_glazing',(side*.66,-2.62+i*1.05,3.55),(.04,.94,.33),mat=glass,bevel=0)
        else:
            for i in range(4):B('Monitor_louvre',(side*.66,0,3.405+i*.085),(.13,6.2,.065),mat=roof,rot=(0,-.35,0),bevel=0)
        # Cap is double-pitched, maximum 3.95m.
        B('Monitor_cap',(side*.39,0,3.84),(.80,6.65,.045),mat=roof,rot=(0,side*.16,0))
        for y in [-3.25,3.25]:B('Monitor_end_cheek',(side*.33,y,3.55),(.65,.07,.44),mat=roof)
    B('Monitor_ridge_cap',(0,0,3.91),(.16,6.74,.05),mat=iron)
    # Flashing wraps an actual roof aperture; four strips leave the flue open.
    z=3.39-(2.68-.70)*math.tan(angle)
    for dy in [-.255,.255]:B('G2_Flue_flashing',(-2.68,dy,z+.055),(.64,.07,.035),mat=roof,rot=(0,-angle,0))
    for dx in [-.255,.255]:B('G2_Flue_flashing',(-2.68+dx,0,z+dx*math.tan(angle)+.055),(.07,.44,.035),mat=roof,rot=(0,-angle,0))
    # Bring the G1 support repairs forward into this independently rebuilt grade.
    for x in [1.85,3.05]:B('Tool_rack_post',(x,.72,1.06),(.075,.075,1.52))
    for x in [1.70,2.42]:
        B('Grinder_bearing',(x,-1.50,1.115),(.15,.16,.095),mat=iron)
        B('Grinder_foot',(x,-1.50,.345),(.16,.64,.09))
    B('Grinder_tie',(2.06,-1.50,.52),(.72,.10,.10))
    bpy.context.view_layer.update()
