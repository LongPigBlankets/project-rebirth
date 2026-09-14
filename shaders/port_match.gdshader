shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
void fragment() {
	float pulse = 0.5 + 0.5 * sin(TIME * 7.0);
	ALBEDO = mix(vec3(0.04, 0.32, 0.08), vec3(0.28, 1.0, 0.38), pulse);
}
