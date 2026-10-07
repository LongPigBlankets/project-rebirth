shader_type spatial;
// River-bank stones: one shared mesh, each instance tinted from a mixed palette
// (basalt, slate, brown, ochre, sandstone), darker and glossier near the water.
uniform sampler2D rock_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 world;
varying vec3 world_normal;
varying vec3 tint;
// Default lighting, with the clouds' shadows on the sun (sunlight.gdshaderinc).
#include "res://shaders/sunlight.gdshaderinc"
float hash(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
void vertex() {
	vec3 origin = MODEL_MATRIX[3].xyz;
	float h = hash(origin.xz * 3.17);
	float shade = 0.85 + 0.3 * hash(origin.zx * 5.9);
	tint = h < 0.18 ? vec3(0.22) : h < 0.34 ? vec3(0.42, 0.42, 0.40) : h < 0.52 ? vec3(0.55, 0.56, 0.53)
		: h < 0.70 ? vec3(0.52, 0.43, 0.34) : h < 0.82 ? vec3(0.40, 0.32, 0.25) : h < 0.91 ? vec3(0.6, 0.5, 0.39) : vec3(0.66, 0.61, 0.52);
	// River stones are mostly mid to dark greys and browns.
	tint *= shade * 0.8;
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	sun_clouds = cloud_transmittance(world);
}
void fragment() {
	sun_specular = 0.5;
	vec3 weights = pow(abs(world_normal), vec3(4.0));
	weights /= max(dot(weights, vec3(1.0)), 0.001);
	vec3 rock = texture(rock_color, world.zy * 2.1).rgb * weights.x + texture(rock_color, world.xz * 2.1).rgb * weights.y + texture(rock_color, world.xy * 2.1).rgb * weights.z;
	float grain = dot(rock, vec3(0.333)) / 0.42;
	float wet = max(1.0 - smoothstep(-0.14, 0.06, world.y), rain_wetness * 0.8);
	ALBEDO = tint * mix(0.78, 1.18, clamp(grain * 0.5, 0.0, 1.0)) * 0.55 * mix(1.0, 0.55, wet);
	ROUGHNESS = mix(0.86, 0.34, wet);
	SPECULAR = mix(0.25, 0.55, wet);
}
