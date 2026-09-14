shader_type spatial;
render_mode cull_disabled;
uniform sampler2D soil_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 world;
void vertex() { world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment() {
	vec2 uv=world.xz*0.5+vec2(world.y*0.23);
	vec3 soil=texture(soil_color,uv).rgb*vec3(0.64,0.47,0.32);
	vec3 ore=texture(rock_color,uv*0.8).rgb*vec3(0.62,0.30,0.23);
	float hematite=1.0-smoothstep(-2.04,-1.96,world.y);
	ALBEDO=mix(soil,ore,hematite);
	ROUGHNESS=mix(0.97,0.80,hematite);
}
