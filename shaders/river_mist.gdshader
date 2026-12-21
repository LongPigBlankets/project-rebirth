shader_type spatial;
// Mist lying on the rivers and the pond (scripts/river_mist.gd): thick at dawn, a faint
// veil at night, gone by mid-morning. Lit by the scene, so dawn tints it warm.
render_mode blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
uniform float mist_amount : hint_range(0.0, 1.0) = 0.0;
uniform float motion_time = -1.0;
#include "res://shaders/river_coordinates.gdshaderinc"
uniform sampler2D shore_mask : filter_linear, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
varying vec3 world;

float hash(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0, a = 0.5;
	for (int i = 0; i < 4; i++) { v += a * noise(p); p = p * 2.07 + vec2(11.3, 5.9); a *= 0.5; }
	return v;
}
float linear_depth(vec2 uv, float d, mat4 inv_proj) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(uv, d) * 2.0 - 1.0;
#else
	vec3 ndc = vec3(uv * 2.0 - 1.0, d);
#endif
	vec4 v = inv_proj * vec4(ndc, 1.0);
	return -v.z / v.w;
}

void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	if (mist_amount <= 0.001) discard;
	float t = motion_time >= 0.0 ? motion_time : TIME;
	// Two drifting layers of billows.
	float billows = fbm(world.xz * 0.07 + vec2(t * 0.004, t * 0.010)) * 0.65 + fbm(world.xz * 0.21 - vec2(t * 0.008, t * 0.003)) * 0.35;
	float density = smoothstep(0.32, 0.82, billows);
	// Hug the water: thin out over the banks.
	density *= smoothstep(0.08, 0.6, texture(shore_mask, shore_uv(world.xz)).r);
	// Soft where the sheet meets banks, rocks and reeds.
	float scene = linear_depth(SCREEN_UV, texture(depth_tex, SCREEN_UV).r, INV_PROJECTION_MATRIX);
	density *= clamp((scene + VERTEX.z) / 2.0, 0.0, 1.0);
	ALBEDO = vec3(0.86, 0.9, 0.92);
	ALPHA = density * mist_amount * 0.5;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
