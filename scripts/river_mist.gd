extends MeshInstance3D
## A sheet of mist a little above every river and the pond, following the water field's
## surface (so it slopes with the western river). Its shader draws the billows; the
## amount follows the time of day (mist_amount). Shown with High water (water_look.gd).
const WaterField=preload("res://scripts/water_field.gd")
const LIFT:=0.35

func build(field,shore_mask:Texture2D) -> void:
	name="RiverMist"
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var levels:PackedFloat32Array=field.dilated
	var size:Vector2i=WaterField.SIZE
	var st:=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for y in range(size.y-1):
		for x in range(size.x-1):
			var corners:=[levels[y*size.x+x],levels[y*size.x+x+1],levels[(y+1)*size.x+x+1],levels[(y+1)*size.x+x]]
			if corners.any(func(level): return level<=WaterField.DRY*0.5): continue
			# Cell centres make the grid: each quad joins four neighbouring cells.
			var origin:=WaterField.ORIGIN+Vector2(x+0.5,y+0.5)*WaterField.CELL
			var points:=[Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,1)]
			for index in [0,1,2,0,2,3]:
				var p:Vector2=origin+points[index]*WaterField.CELL
				st.set_normal(Vector3.UP)
				st.add_vertex(Vector3(p.x,corners[index]+LIFT,p.y))
	st.index()
	mesh=st.commit()
	var material:=ShaderMaterial.new()
	material.shader=preload("res://shaders/river_mist.gdshader")
	material.set_shader_parameter("shore_mask",shore_mask)
	material.set_shader_parameter("field_rect",WaterField.uv_transform())
	material_override=material

## Mist for an hour of the day: thick from first light until about 7:00, gone by 9:00,
## a faint veil through the night.
static func amount_at(hour:float) -> float:
	var dawn:=smoothstep(4.3,5.6,hour)*(1.0-smoothstep(7.0,9.0,hour))
	var night:=0.22*maxf(smoothstep(19.5,21.5,hour),1.0-smoothstep(4.0,5.0,hour))
	return maxf(dawn,night)
