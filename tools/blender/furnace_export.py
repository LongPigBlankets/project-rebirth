"""Shared furnace staging export; expects builder globals and editable collections."""
contract=json.loads((ROOT/'docs/asset-workflow/reviews/furnace-finishes/CONTRACT.json').read_text())['grades'][a.kind]
assert FOOTPRINT==contract['footprint_m'] and HEIGHT==contract['height_max']
assert {k:list(v) for k,v in markers.items()}==contract['markers_godot_metres']
assert {k:list(v) for k,v in PIVOTS.items()}==contract['pivots_godot_metres']
runtime=[];metrics={}
for lod,col in zip(['near','medium','far'],cols):
 obs=list(col.objects);metrics[lod]={'triangles':0,'surfaces':0,'assemblies':{}}
 for name in sorted({o.get('assembly','Steel') for o in obs}):
  bpy.ops.object.select_all(action='DESELECT');copies=[]
  for original in obs:
   if original.get('assembly','Steel')!=name:continue
   cp=original.copy();cp.data=original.data.copy();scene.collection.objects.link(cp);cp.hide_viewport=False;cp.hide_render=False;cp.select_set(True);copies.append(cp)
  bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();ob=bpy.context.object;ob.name=name+'_'+lod;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);ob.data.calc_loop_triangles()
  t=len(ob.data.loop_triangles);s=len(ob.data.materials);metrics[lod]['triangles']+=t;metrics[lod]['surfaces']+=s;metrics[lod]['assemblies'][name]={'triangles':t,'surfaces':s}
  for v in ob.data.vertices:assert abs(v.co.x)<=FOOTPRINT[0]/2+.001 and abs(v.co.y)<=FOOTPRINT[1]/2+.001 and -.001<=v.co.z<=HEIGHT+.001,(lod,ob.name,tuple(v.co))
  if name!='Steel':
   parent=next((o for o in runtime if o.name==name),None)
   if parent is None:parent=bpy.data.objects.new(name,None);scene.collection.objects.link(parent);parent.location=xyz(PIVOTS[name]);runtime.append(parent)
   for v in ob.data.vertices:v.co-=parent.location
   ob.parent=parent
  runtime.append(ob)
 ceiling=({'near':18000,'medium':9000,'far':5000} if GRADE==1 else {'near':65000,'medium':34000,'far':18000})[lod]
 assert metrics[lod]['triangles']<=ceiling,(lod,metrics[lod]);assert metrics[lod]['surfaces']<=(8 if GRADE==1 else 40),metrics[lod]
for name,p in markers.items():
 ob=bpy.data.objects.new(name,None);scene.collection.objects.link(ob);ob.location=xyz(p);runtime.append(ob)
bpy.ops.object.select_all(action='DESELECT')
for ob in runtime:ob.select_set(True)
bpy.context.view_layer.objects.active=next(o for o in runtime if o.type=='MESH')
bpy.ops.export_scene.gltf(filepath=str(OUT/(a.kind+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False,export_vertex_color='NAME',export_vertex_color_name='Weathering')
for ob in runtime:bpy.data.objects.remove(ob,do_unlink=True)
for col in cols:col.hide_render=col.hide_viewport=col!=cols[0]
scene.view_settings.view_transform='AgX';bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(a.kind+'.blend')))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
paths=['tools/blender/furnace_export.py','tools/blender/furnace_finishes.py','tools/blender/curved_shapes.py','tools/blender/ventilation_builder.py','tools/blender/chamber_gasholder_finishes.py','tools/blender/tokens.py','docs/asset-workflow/reviews/furnace-finishes/CONTRACT.json','docs/asset-workflow/reviews/furnace-finishes/source-brief-g2.json','tools/blender/'+('furnace_square_g1.py' if GRADE==1 else 'furnace_arc_g2.py'),'tools/blender/blast_furnace_builder.py','tools/blender/steel_builder.py','tools/blender/ventilation_ladder_builder.py','tools/blender/candidate_kit.py','tools/blender/industrial_finishes.py','data/catalog/style_tokens.json','docs/asset-workflow/reviews/furnace-finishes/BRIEF.md']
report={'id':a.kind,'grade':GRADE,'tech_level':TL,'height_max':HEIGHT,'footprint_m':FOOTPRINT,'metrics':metrics,'markers':markers,'pivots':PIVOTS,'checks':CHECKS,'surface_guards':guards,'blender_version':bpy.app.version_string,'sources':{p:sha(ROOT/p) for p in paths},'kit_sha256':sha(a.kit),'artifacts':{ext:sha(OUT/(a.kind+ext)) for ext in ['.blend','.glb']},'textures':{im.name:hashlib.sha256(im.packed_file.data).hexdigest() for im in bpy.data.images if im.packed_file}}
(OUT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n');print('FURNACE_COMPLETE',a.kind,json.dumps(metrics))
