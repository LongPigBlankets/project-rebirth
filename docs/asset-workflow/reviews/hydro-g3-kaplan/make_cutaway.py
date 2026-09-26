"""Inspection-only half-shell derived from the editable source. Never install this GLB."""
import bpy,bmesh,sys,math
from pathlib import Path
from mathutils import Vector
W=Path(sys.argv[sys.argv.index('--project')+1]);B=W/'.asset-image/hydro-g3-kaplan/build-13';D=W.parent/'review/hydro-g3-kaplan'
bpy.ops.wm.open_mainfile(filepath=str(B/'kaplan_turbine.blend'))
keep=set(bpy.data.collections['kaplan_turbine_near_editable'].objects)
for ob in list(bpy.data.objects):
 if ob not in keep:bpy.data.objects.remove(ob,do_unlink=True)
for col in bpy.data.collections:col.hide_render=False;col.hide_viewport=False
for ob in keep:
 ob.hide_render=False;ob.hide_viewport=False;ob.hide_set(False)
 if ob.name.startswith(('Runner_pressure_case','Inlet_pipe','Draft_elbow','Pressure_flange','Intake_socket','Discharge_flange','PortFitting_water_')):
  bm=bmesh.new();bm.from_mesh(ob.data);local=ob.matrix_world.inverted()@Vector((0,0,1.06));normal=ob.matrix_world.to_3x3().transposed()@Vector((0,0,1))
  bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,plane_co=local,plane_no=normal,clear_outer=True,clear_inner=False)
  bm.to_mesh(ob.data);bm.free()
# Keep a named rotor so an inspection viewer can show the actual motion contract.
root=bpy.data.objects.new('KaplanRotor',None);bpy.context.scene.collection.objects.link(root);root.location=(0,0,1.05)
bpy.context.view_layer.update()
for ob in keep:
 if ob.get('assembly')=='KaplanRotor':
  world=ob.matrix_world.copy();ob.parent=root;ob.matrix_world=world
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(D/'kaplan-cutaway.glb'),export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_apply=True,export_vertex_color='MATERIAL')
print('Inspection cutaway exported; production GLB unchanged')
