shader_type spatial;
// Reeds, lily pads and lily flowers (scripts/river_plants.gd). Vertex colour blue picks
// the part: 0 reed blade, 0.5 pad, 0.9 flower, 1 cattail head. Red is height along a
// blade or distance from a pad's centre; green a per-blade tint.
render_mode cull_disabled;
uniform sampler2D building_clearings : filter_nearest, repeat_disable;
// Fixed sway time for review captures; negative follows the engine clock.
uniform float motion_time = -1.0;
varying vec3 part;
varying float variety;
// Default lighting, with the clouds' shadows on the sun (sunlight.gdshaderinc).
#include "res://shaders/sunlight.gdshaderinc"

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void vertex() {
	vec3 origin = MODEL_MATRIX[3].xyz;
	float keep = 1.0 - texture(building_clearings, (origin.xz + vec2(260.0, 150.0)) / vec2(510.0, 670.0)).r;
	part = COLOR.rgb;
	variety = hash(origin.xz);
	if (COLOR.b < 0.25 || COLOR.b > 0.95) {
		// Reeds bend from the root; a gust travels across the stand.
		float t = motion_time >= 0.0 ? motion_time : TIME;
		float bend = COLOR.r * COLOR.r;
		float sway = sin(t * 1.6 + origin.x * 0.45 + origin.z * 0.3 + COLOR.g * 5.0) * 0.07 + sin(t * 3.3 + COLOR.g * 11.0) * 0.02;
		VERTEX.x += sway * bend;
		VERTEX.z += sway * 0.55 * bend;
	}
	VERTEX *= keep;
	sun_clouds=cloud_transmittance((MODEL_MATRIX*vec4(VERTEX,1.0)).xyz);
}

void fragment() {
	sun_specular=0.5;
	vec3 color;
	float roughness = 0.75;
	if (part.b > 0.95) {
		color = vec3(0.26, 0.16, 0.09) * (0.85 + variety * 0.3);
	} else if (part.b > 0.7) {
		// Lily flower: white to pink petals, a golden centre.
		color = mix(vec3(0.95, 0.93, 0.88), vec3(0.93, 0.62, 0.72), step(0.55, variety));
		color = mix(vec3(0.85, 0.64, 0.18), color, smoothstep(0.12, 0.3, part.r));
		roughness = 0.6;
	} else if (part.b > 0.25) {
		// Lily pad: glossy dark green, lighter toward the rim, some turning bronze.
		color = mix(vec3(0.07, 0.17, 0.06), vec3(0.16, 0.27, 0.09), variety);
		color = mix(color, vec3(0.30, 0.22, 0.10), step(0.9, variety) * 0.6);
		color *= 0.85 + 0.25 * part.r;
		roughness = 0.32;
	} else {
		// Reed blade: dark at the waterline, sun-bleached toward the tip.
		color = mix(vec3(0.13, 0.20, 0.08), vec3(0.50, 0.53, 0.25), pow(part.r, 1.4)) * (0.85 + part.g * 0.3);
	}
	ALBEDO = color;
	ROUGHNESS = roughness;
	SPECULAR = 0.35;
	if (!FRONT_FACING) NORMAL = -NORMAL;
}
