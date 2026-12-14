shader_type spatial;
render_mode cull_disabled, specular_disabled;

uniform sampler2D frames : source_color, filter_nearest, repeat_disable;
uniform float pose : hint_range(0,19) = 0.0;
uniform int row = 0;
uniform float ember_light = 0.0;

float bayer2(vec2 p) {
	vec2 bit = mod(floor(p), 2.0);
	return 2.0 * bit.x + 3.0 * bit.y - 4.0 * bit.x * bit.y;
}

void vertex() {
	vec3 right = normalize(vec3(INV_VIEW_MATRIX[0].x, 0.0, INV_VIEW_MATRIX[0].z));
	vec3 up = vec3(0.0, 1.0, 0.0);
	mat4 facing = mat4(vec4(right, 0.0), vec4(up, 0.0), vec4(cross(right, up), 0.0), MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = VIEW_MATRIX * facing;
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
}

void fragment() {
	vec2 pixel = floor(FRAGCOORD.xy);
	float threshold = (4.0 * bayer2(pixel) + bayer2(pixel * 0.5) + 0.5) / 16.0;
	float frame = min(19.0, floor(pose) + step(threshold, fract(pose)));
	vec2 uv = (vec2(frame, float(row)) + clamp(UV, vec2(0.001), vec2(0.999))) / vec2(20.0, 9.0);
	vec4 texel = texture(frames, uv);
	float coverage = (4.0 * bayer2(pixel * 0.5) + bayer2(pixel.yx + vec2(1.0,0.0)) + 0.5) / 16.0;
	if (texel.a < coverage) { discard; }
	ALBEDO = texel.rgb;
	ROUGHNESS = 1.0;
	EMISSION = texel.rgb * ember_light;
}
