shader_type spatial;
render_mode cull_disabled;
uniform sampler2D water_depth : filter_linear, repeat_disable;
uniform vec2 map_size = vec2(80.0,112.0);
float hash(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
void fragment() {
	float depth=texture(water_depth,UV/map_size).r;
	float wet=smoothstep(.002,.14,depth);
	float grain=hash(floor(UV*90.0));
	float gravel=hash(floor(UV*5.0));
	ALBEDO=mix(COLOR.rgb*.57,vec3(.32,.31,.24),wet)*mix(1.0,.74,wet)*(0.97+grain*.025+gravel*.045);
	ROUGHNESS=mix(.96,.67,wet);
}
