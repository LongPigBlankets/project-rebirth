shader_type spatial;

#include "res://shaders/sunlight.gdshaderinc"

// One crop template fills a whole field, so the field itself carries the variation: broad patches of better and
// poorer growth.
varying vec3 field;

float speck(vec2 p) {
	vec3 a = fract(vec3(p.xyx) * 0.1031);
	a += dot(a, a.yzx + 33.33);
	return fract((a.x + a.y) * a.z);
}

float mottling(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(speck(i), speck(i + vec2(1, 0)), f.x), mix(speck(i + vec2(0, 1)), speck(i + vec2(1, 1)), f.x), f.y) - 0.5;
}

void vertex() {
	vec4 world = MODEL_MATRIX * vec4(VERTEX, 1.0);
	field = world.xyz;
	sun_clouds = cloud_transmittance(world.xyz);
}

void fragment() {
	vec2 p = field.xz;
	float growth = 0.62 * mottling(p * 0.04) + 0.38 * mottling(p * 0.16 + 17.0);
	float fine = mottling(p * 0.9 + 5.0) * (1.0 - smoothstep(0.4, 1.4, length(fwidth(p)) * 0.9));
	vec3 paint = COLOR.rgb * (1.0 + 0.7 * growth + 0.16 * fine);
	// Lush patches are greener, thin ones drier.
	paint *= mix(vec3(1.0), vec3(0.96, 1.0, 0.88), smoothstep(-0.05, -0.3, growth));
	ALBEDO = paint;
	ROUGHNESS = clamp(0.78 - rain_wetness * 0.24, 0.3, 1.0);
	sun_specular = 0.22;
	SPECULAR = sun_specular;
}
