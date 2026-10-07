shader_type spatial;
// Weathered cast concrete (scripts/concrete_bridge.gd): board-form bands, blotchy
// patina, rain streaks down vertical faces, and dark, mossy staining near the water.
uniform float water_level = 0.0;
varying vec3 world;
// Default lighting, with the clouds' shadows on the sun (sunlight.gdshaderinc).
#include "res://shaders/sunlight.gdshaderinc"

float hash(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sun_clouds = cloud_transmittance(world);
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	vec2 face = abs(n.y) > 0.7 ? world.xz : (abs(n.x) > abs(n.z) ? world.zy : world.xy);
	float patina = noise(face * 0.9) * 0.55 + noise(face * 3.7 + 11.0) * 0.3 + noise(face * 13.0 - 5.0) * 0.15;
	// Old, weathered concrete: darker than new, blotchy.
	vec3 color = vec3(0.34, 0.335, 0.32) * (0.7 + patina * 0.45);
	// Horizontal bands from the formwork boards on vertical faces.
	float vertical = 1.0 - abs(n.y);
	color *= 1.0 - vertical * 0.06 * step(0.5, fract(world.y * 3.3));
	// Rain streaks running down from edges.
	float streak = smoothstep(0.5, 0.85, noise(vec2((world.x + world.z) * 2.6, world.y * 0.22)));
	color *= 1.0 - streak * 0.32 * vertical;
	// Grime on undersides, dirt, lichen and moss on the upward faces.
	color *= n.y < -0.7 ? 0.72 : (n.y > 0.7 ? 0.84 : 1.0);
	float lichen = smoothstep(0.6, 0.85, noise(face * 0.7 + 3.0)) * step(0.7, n.y);
	color = mix(color, vec3(0.25, 0.26, 0.19), lichen * 0.45);
	// Wet, dark and mossy toward the water.
	float damp = max(1.0 - smoothstep(water_level + 0.15, water_level + 1.6, world.y), rain_wetness * 0.6);
	color = mix(color, color * vec3(0.46, 0.55, 0.42), damp * (0.55 + 0.45 * noise(face * 2.1)));
	ALBEDO = color;
	ROUGHNESS = mix(0.92, 0.55, damp);
	SPECULAR = 0.3;
	sun_specular = 0.3;
}
