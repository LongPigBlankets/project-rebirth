shader_type spatial;
render_mode cull_disabled;
varying float height;
void vertex() {
	height = VERTEX.y;
	vec3 origin = MODEL_MATRIX[3].xyz;
	VERTEX.x += sin(TIME*1.2+origin.x*0.4+VERTEX.y*0.9)*0.025*max(VERTEX.y-2.0,0.0);
	VERTEX.z += sin(TIME*0.8+origin.z*0.3+VERTEX.x*1.8)*0.018*max(VERTEX.y-2.0,0.0);
}
void fragment() {
	ALBEDO = COLOR.rgb * mix(0.72,1.06,clamp(height/7.0,0.0,1.0));
	ROUGHNESS = 0.87;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
