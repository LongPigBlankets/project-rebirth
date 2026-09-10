shader_type spatial;
render_mode cull_disabled;
uniform sampler2D building_clearings : filter_nearest, repeat_disable;
varying float blade_height;
void vertex() {
	vec3 origin=(MODEL_MATRIX*vec4(0,0,0,1)).xyz;
	float lod=1.0-smoothstep(28.0,80.0,distance(CAMERA_POSITION_WORLD,origin));
	lod*=1.0-texture(building_clearings,origin.xz/200.0).r;
	blade_height=clamp(VERTEX.y/0.35,0.0,1.0);
	VERTEX.x+=sin(TIME*1.3+origin.x*0.7+origin.z*0.5)*VERTEX.y*0.14;
	VERTEX*=lod;
}
void fragment() {
	ALBEDO=mix(vec3(0.10,0.145,0.055),vec3(0.29,0.34,0.13),blade_height)*COLOR.rgb;
	ROUGHNESS=0.95;
	// Bent-grass lighting avoids black paper-like back faces at grazing angles.
	NORMAL=normalize(mix(NORMAL,(VIEW_MATRIX*vec4(0,1,0,0)).xyz,0.65));
	BACKLIGHT=vec3(0.045,0.055,0.018)*blade_height;
}
