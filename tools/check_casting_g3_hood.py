"""Check shared fabricated hood access and real open flow passages, on all editable LODs."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=argparse.ArgumentParser();p.add_argument('--stage',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);stage=Path(a.stage)
bpy.ops.wm.open_mainfile(filepath=str(stage/'casting_mould_g3.blend'))
for c in bpy.data.collections:c.hide_viewport=False
bpy.context.view_layer.update()
failures=[];checks=0
for lod in ['near','medium','far']:
    objects=[o for o in bpy.data.collections['casting_mould_g3_'+lod+'_editable'].objects if o.type=='MESH']
    def mesh(prefixes):
        vertices=[];faces=[]
        for o in objects:
            if not o.name.startswith(prefixes):continue
            o.data.calc_loop_triangles();start=len(vertices);vertices.extend(o.matrix_world@v.co for v in o.data.vertices);faces.extend(tuple(start+i for i in f.vertices) for f in o.data.loop_triangles)
        assert vertices,prefixes
        return BVHTree.FromPolygons(vertices,faces,all_triangles=True)
    hood=('Hood_formed_panel','Hood_top_panel','Hood_vertical_skirt')
    for mover,obstacle in [(('Damper_landing','Landing_rail','Landing_support','Hood_ladder'),hood),(('Fume_hollow_duct',),hood),(('Fan_support_bracket',),('Extraction_fan_casing','Fan_motor_hub'))]:
        overlaps=mesh(mover).overlap(mesh(obstacle));checks+=1
        if overlaps:failures.append({'lod':lod,'check':[mover,obstacle],'pairs':len(overlaps)})
    # Nine rays through the take-off: catch a retained roof cap or solid flange.
    throat=mesh(hood+('Hood_outlet_curb','Hood_tapered_takeoff','Duct_joint','Fume_hollow_duct'))
    for x in [.23,.30,.37]:
        for z in [-1.57,-1.50,-1.43]:
            hit=throat.ray_cast(Vector((x,-z,3.60)),Vector((0,0,1)),.50);checks+=1
            if hit[0] is not None:failures.append({'lod':lod,'check':'open_throat','point':[x,z],'hit':list(hit[0])})
    # The discharge above the fan remains hollow. Fan internals below this are intended.
    discharge=mesh(('Fume_stack','Stack_open_rim','Fan_reducer','Fan_support_bracket'))
    for x in [2.23,2.35,2.47]:
        hit=discharge.ray_cast(Vector((x,2.10,5.55)),Vector((0,0,1)),.25);checks+=1
        if hit[0] is not None:failures.append({'lod':lod,'check':'open_discharge','x':x})
result={'passed':not failures,'checks':checks,'failures':failures,'scope':'All LODs: service landing/ladder versus canopy, duct versus canopy panels, fan bracket versus casing; nine take-off and three discharge opening rays per LOD. Intended seams/fittings excluded. Not ventilation performance or all-pairs certification.'}
(stage/'hood-checks.json').write_text(json.dumps(result,indent=2)+'\n');print('CASTING_HOOD_CHECKS',json.dumps(result));assert result['passed']
