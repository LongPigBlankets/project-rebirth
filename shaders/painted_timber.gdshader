shader_type spatial;
render_mode cull_back;
uniform sampler2D timber_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D timber_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D timber_roughness : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 paint_color : source_color = vec4(0.60, 0.76, 0.81, 1.0);
void fragment() {
	vec3 timber = texture(timber_color, UV).rgb;
	float grain = dot(timber, vec3(0.2126, 0.7152, 0.0722));
	float wear = smoothstep(0.035, 0.16, grain);
	vec3 painted = paint_color.rgb * (0.78 + clamp(grain * 2.0, 0.0, 1.0) * 0.28);
	ALBEDO = mix(timber * 0.7, painted, 0.85 + wear * 0.15) * COLOR.rgb;
	ROUGHNESS = clamp(texture(timber_roughness, UV).r, 0.8, 1.0);
	METALLIC = 0.0;
	NORMAL_MAP = texture(timber_normal, UV).rgb;
	NORMAL_MAP_DEPTH = 0.35;
}
