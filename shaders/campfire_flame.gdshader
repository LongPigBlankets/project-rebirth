shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_back;
void fragment() {
	ALBEDO = COLOR.rgb * 0.85;
	float facing = abs(dot(normalize(NORMAL), normalize(VIEW)));
	ALPHA = COLOR.a * smoothstep(0.05, 0.85, facing);
}
