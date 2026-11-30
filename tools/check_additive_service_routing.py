"""Find mesh intersections in the posed editable model for each electrical, wire or hose run."""
import bpy, json, math, re, sys
from mathutils import Matrix, Vector
from pathlib import Path
from mathutils.bvhtree import BVHTree
d=Path(sys.argv[-1]).resolve()
src=next(d.glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(src))
# Hidden editable collections do not update the transforms of oriented spokes and brackets on reopen.
for collection in bpy.data.collections:
    if collection.name.endswith('_editable'):
        collection.hide_viewport=False
bpy.context.view_layer.update()
prefixes={2:('Twin_wire','Accent_Festoon_loop','Accent_Festoon_downlead','Accent_Festoon_feeder','Torch_service_loop','Shield_mixed','Service_hardline','Shield_supply','Regulator_outlet','Carriage_oil','Payout_','Wire_liner','Power_drop','Torch_umbilical','Torch_wire','Festoon_tail'),3:('Armoured_fibre_conduit','Accent_Utility_chiller_line','Regulated_gas','Gas_feed_','Instrument_capillary','Accent_Optics_recirculation','Powder_transfer','Powder_recovery','Blower_outlet','Sealed_tote_dock')}
grade=int(src.stem[-1])
def name(o):return re.sub(r'\.\d+$','',o.name)
# Only named entry fittings, terminations, cable saddles and the continuous strand-to-liner joints
# may intersect a route. Asset triangles are checked after transforming them into the same world space.
allowed={
    'Carriage_oil_line': {'Oiler_union'},
    'Shield_supply': {'Regulator','PortFitting_gas_area__shield_argon_in_band','PortFitting_gas_area__shield_carbon_dioxide_in_band'},
    'Regulator_outlet': {'Regulator','Gas_mixer'},
    'Shield_mixed_hose': {'Gas_mixer','Service_distributor','Shield_inlet'},
    'Torch_umbilical': {'Service_distributor','Distributor_outlet','Torch_service_gland'},
    'Torch_wire_neck': {'Head_inlet','Torch_front_ferrule'},
    'Accent_Festoon_loop': {'Travelling_cable_trolley','Festoon_terminal'},
    'Power_drop': {'Festoon_terminal','Distributor_gland'},
    'Festoon_tail': {'Festoon_terminal','Floor_cable_gland'},
    'Service_hardline': {'Gland_nut','Cooler_distribution_block','Hardline_union','Union_seat'},
    'Instrument_capillary': {'Filter_controller','Sensor_union'},
    'Accent_Optics_recirculation': {'Optics_lid','Argon_filter_shell','Return_intake','Secondary_filter_inlet','Optics_roof_collar','Pipe_saddle'},
    'Blower_outlet': {'Argon_filter_shell','Blower_volute'},
    'Gas_feed': {'Meter_body'},
    'Regulated_gas': {'Meter_body','Purge_inlet_boss','Argon_inlet_boss'},
    'Sealed_tote_dock': {'Tote_docking_socket','Powder_receiver'},
    'Powder_transfer': {'Powder_transfer_union','Powder_receiver'},
    'Accent_Utility_chiller_line': {'Chiller_outlet','Chamber_coolant_union'},
    'Armoured_fibre_conduit': {'Cable_gland','Fibre_bulkhead'},
    'Powder_recovery': {'Reclaim_return_boss','Sieve_cassette','Sieve_flex_cuff'}
}
for tag in ('A','B'):
    allowed['Payout_'+tag]={'Wire_winding','Pinch_roll','Wire_liner_'+tag}
    allowed['Wire_liner_'+tag]={'Payout_'+tag,'Feed_eye','Liner_socket','Liner_cradle'}
res={}
report={'asset':src.stem,'poses':'as built; reel rotation additionally sampled at 15-degree intervals','lods':{}}
violations=[]
for lod in ('near','medium','far'):
    col=bpy.data.collections[src.stem+'_'+lod+'_editable']
    meshes={}
    for ob in col.objects:
        if ob.type!='MESH': continue
        pts=[ob.matrix_world@v.co for v in ob.data.vertices]
        lo=tuple(min(v[i] for v in pts) for i in range(3));hi=tuple(max(v[i] for v in pts) for i in range(3))
        meshes[ob]=(lo,hi,BVHTree.FromPolygons(pts,[p.vertices[:] for p in ob.data.polygons]))
    selected=[ob for ob in meshes if name(ob).startswith(prefixes[grade]) and not name(ob).endswith(('_joint','_clamp','_collar','_union'))]
    result={}
    for ob in selected:
        lo,hi,bvh=meshes[ob]
        hits=[]
        for other,(lo2,hi2,tree) in meshes.items():
            if ob==other or any(hi[i]<lo2[i] or hi2[i]<lo[i] for i in range(3)): continue
            if bvh.overlap(tree):hits.append(other.name)
        result[ob.name]=hits
    res[lod]=result
    for ob in selected:
        contacts=next(v for k,v in allowed.items() if name(ob).startswith(k))
        for hit in result[ob.name]:
            other=re.sub(r'\.\d+$','',hit)
            if other==name(ob)+'_rolled_joint' or other in contacts:continue
            violations.append((lod,ob.name,hit))
    info={'route_meshes':len(selected)}
    report['lods'][lod]=info
    def face_boxes(ob):
        verts=[ob.matrix_world@v.co for v in ob.data.vertices]
        for face in ob.data.polygons:
            pts=[verts[i] for i in face.vertices]
            yield tuple(min(v[k] for v in pts) for k in range(3)),tuple(max(v[k] for v in pts) for k in range(3))
    def lower_bound(box_a,box_b):
        a,b=box_a;c,d=box_b
        return math.sqrt(sum(max(c[k]-b[k],a[k]-d[k],0)**2 for k in range(3)))
    if grade==3:
        fibre=[o for o in selected if name(o)=='Armoured_fibre_conduit']
        assert len(fibre)==2
        for path in fibre:
            hits={re.sub(r'\.\d+$','',hit) for hit in result[path.name]}
            assert {'Cable_gland','Fibre_bulkhead'}<=hits
        # Bounds of the actual faces give a conservative lower bound on surface-to-surface separation.
        first=list(face_boxes(fibre[0]));second=list(face_boxes(fibre[1]))
        gap=min(lower_bound(a,b) for a in first for b in second)
        assert gap>.04,(lod,gap)
        info['fibre_pair_clearance_lower_bound_mm']=round(gap*1000,1)
        continue
    feed=[o for o in selected if name(o).startswith(('Payout_','Wire_liner_'))]
    mast=[meshes[o][:2] for o in meshes if name(o) in ('Hero_Column_casting','Hero_Lower_column_jacket','Hero_Headstock','Hero_Vertical_way','Hero_Climbing_saddle','Lift_rack')]
    gap=min(lower_bound(face,steel) for o in feed for face in face_boxes(o) for steel in mast)
    assert gap>.10,(lod,gap)
    info['wire_and_liner_to_mast_clearance_lower_bound_mm']=round(gap*1000,1)
    # Derive the actual outgoing line axis from the mesh. Align its last section with the drum tangent.
    for tag,lane in [('A',-1.13),('B',-.73)]:
        ob=next(o for o in selected if name(o)=='Payout_'+tag)
        pts=[ob.matrix_world@v.co for v in ob.data.vertices]
        def xz_average(points):
            return Vector((sum(p.x for p in points)/len(points),sum(p.y for p in points)/len(points)))
        end=xz_average([p for p in pts if abs(p.z-4.392)<.0001])
        heading_origin=xz_average([p for p in pts if abs(p.z-3.58)<.006 and p.x< -2.89])
        horizontal=(end-heading_origin).length
        angle=math.degrees(math.atan2(horizontal,4.392-3.58))
        axis=next(o for o in meshes if name(o)=='Reel_spindle')
        lo,hi,_=meshes[axis]
        center=(Vector(lo)+Vector(hi))*.5
        assert abs(end.y+lane)<.001 and angle<.25,(lod,tag,end,angle)
        outer_radius=max(abs((o.matrix_world@v.co).x-center.x) for o in meshes if name(o)=='Wire_winding' for v in o.data.vertices)
        info['payout_'+tag]={'angle_from_tangent_deg':round(angle,3),'distance_to_axis_m':round(abs(end.x-center.x),4),'measured_winding_extent_x_m':round(outer_radius,4)}
        assert abs(abs(end.x-center.x)-outer_radius-.0039)<.001,(end,center,outer_radius)
    # Rotate the actual drum bodies relative to the feed eyes, fixed axle bearings and platform.
    # A small axial clearance between a cheek and a guide matters even if the drum looks clear end-on.
    rotors=[o for o in meshes if o.get('assembly')=='WireDrums']
    pivot=Vector((-2.59,.93,3.58))
    obstacles=[o for o in meshes if o not in rotors]
    rotor_pts={o:[o.matrix_world@v.co for v in o.data.vertices] for o in rotors}
    faces={o:[f.vertices[:] for f in o.data.polygons] for o in rotors}
    for deg in range(0,360,15):
        move=Matrix.Translation(pivot)@Matrix.Rotation(math.radians(deg),4,'Y')@Matrix.Translation(-pivot)
        for ob in rotors:
            pts=[move@v for v in rotor_pts[ob]]
            lo=tuple(min(v[i] for v in pts) for i in range(3));hi=tuple(max(v[i] for v in pts) for i in range(3))
            tree=None
            for other in obstacles:
                lo2,hi2,fixed=meshes[other]
                if any(hi[i]<lo2[i] or hi2[i]<lo[i] for i in range(3)): continue
                if name(ob)=='Reel_spindle' and name(other) in ('Axle_journal','Axle_hanger'):continue
                if name(ob)=='Wire_winding' and name(other) in ('Payout_A','Payout_B'):continue
                if tree is None:tree=BVHTree.FromPolygons(pts,faces[ob])
                if tree.overlap(fixed):violations.append((lod,deg,ob.name,other.name))
    info['reel_angles_checked']=24
report['unexpected_intersections']=violations
(d/'service-mesh-audit.json').write_text(json.dumps(res,indent=2)+'\n')
(d/'engineering-check.json').write_text(json.dumps(report,indent=2)+'\n')
assert not violations,violations[:15]
print('ENGINEERING_CHECK_PASSED',src.stem)
