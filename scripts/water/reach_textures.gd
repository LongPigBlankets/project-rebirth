extends RefCounted
## A 10 km × 22.6 km world needs one lookup texel per 32 m square.
## Surface data is two RGBA texels per active cell, not per world cell.
const N:=16
const COLUMNS:=16
const OFFSET:=Vector2i(157,313)
const SIZE:=Vector2i(314,708)
var previous:Dictionary={}
var lookup:ImageTexture
var atlas:ImageTexture
var _shader:Shader

func sync(frame:Dictionary,regional:ShaderMaterial,valley:ShaderMaterial) -> void:
	var changed:=not is_same(previous,frame)
	if not changed and _shader==valley.shader: return
	_shader=valley.shader
	if changed and not frame.is_empty():
		if lookup==null or previous.keys()!=frame.keys():
			var table:=Image.create(SIZE.x,SIZE.y,false,Image.FORMAT_RF)
			var page:=1
			for k in frame:
				table.set_pixelv(k+OFFSET,Color(page,0.,0.))
				page+=1
			if lookup==null: lookup=ImageTexture.create_from_image(table)
			else: lookup.update(table)
		var pixels:=Image.create(2*N*COLUMNS,N*ceili(frame.size()/float(COLUMNS)),false,Image.FORMAT_RGBAF)
		var slot:=0
		for data:PackedFloat32Array in frame.values():
			var image:=Image.create_from_data(2*N,N,false,Image.FORMAT_RGBAF,data.to_byte_array())
			pixels.blit_rect(image,Rect2i(0,0,2*N,N),Vector2i(slot%COLUMNS*2*N,slot/COLUMNS*N))
			slot+=1
		if atlas==null or Vector2i(atlas.get_size())!=pixels.get_size(): atlas=ImageTexture.create_from_image(pixels)
		else: atlas.update(pixels)
	for material in [regional,valley]:
		material.set_shader_parameter("reaches_enabled",not frame.is_empty())
		material.set_shader_parameter("reach_index",lookup)
		material.set_shader_parameter("reach_data",atlas)
	previous=frame
