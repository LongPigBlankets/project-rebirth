shader_type spatial;
render_mode diffuse_burley;

void fragment() {
	vec2 cell = UV * 100.0;
	vec2 width = max(fwidth(cell), vec2(0.0001));
	vec2 edge = min(fract(cell), 1.0 - fract(cell));
	float grid = 1.0 - smoothstep(0.0, max(width.x, width.y) * 0.65, min(edge.x, edge.y));
	float variation = sin(UV.x * 70.0) * sin(UV.y * 55.0) * 0.035;
	vec3 grass = vec3(0.43, 0.51, 0.32) + variation;
	ALBEDO = mix(grass, vec3(0.38, 0.43, 0.30), grid * 0.32);
	ROUGHNESS = 1.0;
}
