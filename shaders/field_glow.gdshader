shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

void vertex() {
	// Face the viewer just in front of the luminous lens, still occluded by terrain.
	POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX[3] + vec4(VERTEX.xy, 0.11, 0.0));
}

void fragment() {
	float r = length(UV - vec2(0.5)) * 2.0;
	ALBEDO = vec3(1.0, 0.048, 0.002);
	ALPHA = 1.6 * pow(max(0.0, 1.0 - r), 3.4);
}
