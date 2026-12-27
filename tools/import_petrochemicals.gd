@tool
extends EditorScenePostImport
## Petrochemicals wear purple (owner, 27 December 2026). The Petroleum Refinery and the Petrochemical Plant carry their
## colours in their vertices, and their files are large, so the purple is added here, on import, and the approved files
## stay as they are. Furnace boxes and chimneys keep their own colours (owner, the same day): each box gets a purple
## stripe round its foot and one round its top. The refinery's red gallery edges, tanks and pipe bridge turn purple.
const PARTS:=["Towerwalkways","Frontprocesstank","Overheadpipebridges"]
## The red of the shells, as the files have it, in linear light. A darker or lighter red becomes as much darker or lighter a purple.
const RED:=.40
## The boxes of each plant: where they stand, and their stripes as [half width, half depth, from, to] in metres. A stripe
## lies just outside the panels and their ribs, and clear of the burners.
const BOXES:={
	"petrochemical_plant_g1":[[Vector2(-8.5,0),Vector2(8.5,0),Vector2(-8.5,17),Vector2(8.5,17)],[[6.47,6.47,4.8,6.4],[6.47,6.47,16.3,17.9]]],
	"petrochemical_plant_g2":[[Vector2(-8.5,0),Vector2(8.5,0),Vector2(-8.5,17),Vector2(8.5,17)],[[6.47,6.47,4.8,6.4],[6.47,6.47,16.3,17.9]]],
	"petroleum_refinery_g1":[[Vector2(-9.24,-42.2),Vector2(-9.24,-53.89)],[[4.41,4.41,3.3,4.1],[4.41,4.41,11.1,12.15]]],
	"petroleum_refinery_g2":[[Vector2(-9.24,-42.2),Vector2(-9.24,-53.89)],[[4.88,4.15,3.75,4.55],[4.77,4.04,14.3,15.4]]],
}

func _post_import(scene:Node) -> Object:
	var purple:=preload("res://scripts/style_tokens.gd").kind_color("process_column_g1","chemistry").srgb_to_linear()
	for part:MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
		if PARTS.any(func(start:String): return str(part.name).begins_with(start)): recolour(part.mesh,purple)
	var plant:Array=BOXES[get_source_file().get_file().get_basename()]
	var stripes:=MeshInstance3D.new(); stripes.name="Boxstripes"; stripes.mesh=rings(plant[0],plant[1],purple)
	scene.add_child(stripes); stripes.owner=scene
	return scene

static func rings(places:Array,bands:Array,purple:Color) -> ArrayMesh:
	var tool:=SurfaceTool.new(); tool.begin(Mesh.PRIMITIVE_TRIANGLES); tool.set_color(purple)
	for at:Vector2 in places:
		for band:Array in bands:
			var corners:=[Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,1)].map(func(c:Vector2): return at+c*Vector2(band[0],band[1]))
			for i in 4:
				var a:Vector2=corners[i]; var b:Vector2=corners[(i+1)%4]; var out:=((a+b)/2.-at).normalized()
				tool.set_normal(Vector3(out.x,0,out.y))
				var low_a:=Vector3(a.x,band[2],a.y); var low_b:=Vector3(b.x,band[2],b.y); var up:=Vector3.UP*(float(band[3])-float(band[2]))
				for point:Vector3 in [low_a,low_b,low_b+up,low_a,low_b+up,low_a+up]: tool.add_vertex(point)
				# The thin top edge, so that a stripe is a plate and not a sheet seen from above.
				tool.set_normal(Vector3.UP); var back:=Vector3(-out.x,0,-out.y)*.2
				for point:Vector3 in [low_a+up,low_b+up,low_b+up+back,low_a+up,low_b+up+back,low_a+up+back]: tool.add_vertex(point)
	return tool.commit()

## The stored surfaces are changed in place, which keeps their simpler versions for the distance.
static func recolour(mesh:ArrayMesh,purple:Color) -> void:
	var surfaces:Array=mesh.get("_surfaces")
	for surface:Dictionary in surfaces:
		if not int(surface.format)&Mesh.ARRAY_FORMAT_COLOR: continue
		var bytes:PackedByteArray=surface.attribute_data
		@warning_ignore("integer_division")
		var step:=bytes.size()/int(surface.vertex_count)
		for at in range(0,bytes.size(),step):
			var r:=bytes[at]; var g:=bytes[at+1]; var b:=bytes[at+2]
			if r<14 or r<g*3 or r<b*3: continue
			var shade:=r/255./RED
			for i in 3: bytes[at+i]=mini(255,roundi(purple[i]*shade*255.))
		surface.attribute_data=bytes
	mesh.set("_surfaces",surfaces)
