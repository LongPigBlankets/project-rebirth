"""Paint the middle half of an existing X-axis cylinder without overlapping shell geometry."""
import bmesh
from mathutils import Vector


def centred_half(ob, material, outer_radius, axis_y, axis_z):
    """Blender-world axis coordinates. Split existing faces; leave end faces and bore metal."""
    bm=bmesh.new();bm.from_mesh(ob.data)
    world=ob.matrix_world;inverse=world.inverted()
    lo=min((world@v.co).x for v in bm.verts);hi=max((world@v.co).x for v in bm.verts)
    left=lo+(hi-lo)*.25;right=lo+(hi-lo)*.75
    normal=(world.to_3x3().transposed()@Vector((1,0,0))).normalized()
    for x in (left,right):
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-7,
            plane_co=inverse@Vector((x,0,0)),plane_no=normal,clear_inner=False,clear_outer=False)
    bm.normal_update()
    slot=ob.data.materials.find(material.name)
    if slot<0:ob.data.materials.append(material);slot=len(ob.data.materials)-1
    total=painted=0.0
    for face in bm.faces:
        points=[world@v.co for v in face.verts]
        # All vertices on the outer radius, with nonzero axial extent: excludes bore and end caps.
        outside=all(abs(((p.y-axis_y)**2+(p.z-axis_z)**2)**.5-outer_radius)<1e-5 for p in points)
        if not outside or max(p.x for p in points)-min(p.x for p in points)<1e-6:continue
        area=face.calc_area();total+=area
        centre=sum(p.x for p in points)/len(points)
        if left-1e-6<centre<right+1e-6:face.material_index=slot;painted+=area
    assert total>0 and abs(painted/total-.5)<1e-5,('Band area must equal half of outer cylindrical surface',painted,total)
    bm.to_mesh(ob.data);bm.free();ob.data.update()
    ob['category_band_middle_half']=True
    ob['category_band_axis_bounds']=[left,right]
    ob['category_band_outer_area_fraction']=painted/total
    return ob
