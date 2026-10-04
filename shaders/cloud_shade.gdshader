shader_type spatial;
// Cloud shadows for what Godot's standard materials draw: buildings, settlers, carts and
// goods (cloud_shade.gd makes this their material_overlay). Those materials light
// themselves and cannot take sunlight.gdshaderinc, so this pass, drawn over them, scales
// what they drew by the share of their light the clouds leave. A face's light is the sky's
// fill plus the sun, as much of it as the face's angle and its shadow let through (from
// Godot's own light pass); a cloud holds back only the sun's part. Out of cloud, and by
// night, it scales by exactly 1.
render_mode blend_mul, depth_draw_never, cull_disabled, ambient_light_disabled, fog_disabled;
#include "res://shaders/clouds.gdshaderinc"
// The sky's fill on a face, as a share of the sun's light on a face turned to it
// (lighting_controller.gd).
global uniform float cloud_fill;
varying float shade_clouds;
varying vec3 shade_sun;

void vertex() {
	shade_clouds = cloud_transmittance((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
	shade_sun = (VIEW_MATRIX * vec4(cloud_sun, 0.0)).xyz;
}

void fragment() {
	ALBEDO = vec3(0.0);
	SPECULAR = 0.0;
	ROUGHNESS = 1.0;
	// Wet with rain, a surface is darker (weather.gd).
	EMISSION = vec3(1.0 - 0.22 * rain_wetness);
}

void light() {
	// The sun alone (the moon shares the sky at dusk).
	if (LIGHT_IS_DIRECTIONAL && shade_clouds < 1.0 && dot(LIGHT, normalize(shade_sun)) > 0.999) {
		float sun = ATTENUATION * max(dot(NORMAL, LIGHT), 0.0);
		SPECULAR_LIGHT -= vec3((1.0 - shade_clouds) * sun / (sun + max(cloud_fill, 0.02)) * (1.0 - 0.22 * rain_wetness));
	}
}
