// Direct light as Godot 4.6 draws it by default (scene_forward_lights_inc.glsl: Lambert
// diffuse, backlight, Schlick-GGX specular with Filament's specular occlusion in f90;
// with the clouds off it matches the built-in light to within one level in 255), with
// two changes:
// - The sun (any directional light) is held back where a cloud shades the ground
//   (clouds.gdshaderinc).
// - With SUNLIGHT_SHEEN defined, part of the sky's reflection is drawn here instead of
//   by Godot, as a sheen that sun shadows block: see the sheen below.
// A shader including it writes sun_specular (the SPECULAR its surface has for the sun)
// in fragment(), and sun_clouds (cloud_transmittance at the surface) in vertex() or
// fragment(). The Compatibility renderer has no clouds and keeps Godot's own light, so
// with SUNLIGHT_SHEEN a surface there keeps its whole sky reflection in SPECULAR.
#include "res://shaders/clouds.gdshaderinc"
varying float sun_specular;
varying float sun_clouds;
#ifdef SUNLIGHT_SHEEN
// The sky's radiance in reflections at a graze, as a share of the sun's LIGHT_COLOR
// (lighting_controller.gd; 0 at night).
global uniform vec3 sky_sheen;
// This surface's sheen: its f90 and how much of the sky it sees (crowns overhead).
varying float sheen_f90;
varying float sheen_sky;
#endif

float sun_schlick(float u) {
	float m = 1.0 - u;
	float m2 = m * m;
	return m2 * m2 * m;
}

#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
void light() {
	float sl_NdotL = min(dot(NORMAL, LIGHT), 1.0);
	float sl_cNdotL = max(sl_NdotL, 0.0);
	float sl_cNdotV = max(dot(NORMAL, VIEW), 1e-4);
	vec3 sl_H = normalize(VIEW + LIGHT);
	float sl_cLdotH = clamp(dot(LIGHT, sl_H), 0.0, 1.0);
	float sl_cNdotH = clamp(dot(NORMAL, sl_H), 0.0, 1.0);
	float sl_attenuation = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? sun_clouds : 1.0);
	float sl_diffuse_brdf_NL = sl_cNdotL * (1.0 / PI);
	DIFFUSE_LIGHT += LIGHT_COLOR * sl_diffuse_brdf_NL * sl_attenuation;
	DIFFUSE_LIGHT += LIGHT_COLOR * (vec3(1.0 / PI) - sl_diffuse_brdf_NL) * BACKLIGHT * sl_attenuation;
	if (ROUGHNESS > 0.0) {
		float sl_alpha_ggx = ROUGHNESS * ROUGHNESS;
		float sl_a = sl_cNdotH * sl_alpha_ggx;
		float sl_k = sl_alpha_ggx / (1.0 - sl_cNdotH * sl_cNdotH + sl_a * sl_a);
		float sl_D = sl_k * sl_k * (1.0 / PI);
		float sl_G = 0.5 / mix(2.0 * sl_cNdotL * sl_cNdotV, sl_cNdotL + sl_cNdotV, sl_alpha_ggx);
		vec3 sl_f0 = mix(vec3(0.16 * sun_specular * sun_specular), ALBEDO, METALLIC);
		float sl_f90 = clamp(dot(sl_f0, vec3(16.5)), METALLIC, 1.0);
		vec3 sl_F = sl_f0 + (sl_f90 - sl_f0) * sun_schlick(sl_cLdotH);
		SPECULAR_LIGHT += sl_cNdotL * sl_D * sl_F * sl_G * LIGHT_COLOR * sl_attenuation * SPECULAR_AMOUNT;
	}
#ifdef SUNLIGHT_FORWARD
	// Looking toward the sun through thin leaves and blades, the light they let through comes
	// mostly forward: sunlit ones glow, at the rims of backlit crowns and tufts above all
	// (inner ones lie in the outer ones' shadow). SUNLIGHT_FORWARD sets how strongly.
	if (LIGHT_IS_DIRECTIONAL) {
		float sl_forward = pow(clamp(dot(-VIEW, LIGHT), 0.0, 1.0), 8.0);
		DIFFUSE_LIGHT += LIGHT_COLOR * BACKLIGHT * sl_forward * sl_attenuation * SUNLIGHT_FORWARD;
	}
#endif
#ifdef SUNLIGHT_SHEEN
	// The sky mirrored at a graze. Godot draws a sky reflection wherever the sky is, shadow
	// or not, from its lighting sky (drawn brighter than the sky on screen to lift the
	// fill). In a tree's shadow most of what a blade would mirror is hidden by the trees,
	// the tufts round it and the ground, so here part of the reflection is drawn as a
	// sheen that the sun's shadow takes away (the surface's SPECULAR keeps the rest).
	// Clouds do not take it: under a cloud the sky is still open, and the sun's shadow,
	// with the sun dimmed, no longer marks where the sky is hidden, so the sheen follows it
	// only as far as the sun shines. Karis's analytic environment BRDF gives its grazing
	// term.
	if (LIGHT_IS_DIRECTIONAL) {
		vec4 sl_r = ROUGHNESS * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04);
		float sl_a004 = min(sl_r.x * sl_r.x, exp2(-9.28 * sl_cNdotV)) * sl_r.x + sl_r.y;
		float sl_grazing = max(1.04 * sl_a004 + sl_r.w, 0.0);
		float sl_facing = -1.04 * sl_a004 + sl_r.z;
		// f90 at a graze, and f0 (a fiftieth of f90 below its cap) at every angle.
		SPECULAR_LIGHT += LIGHT_COLOR * sky_sheen * (sl_grazing + 0.02 * sl_facing) * sheen_f90 * sheen_sky * mix(1.0, ATTENUATION, sun_clouds);
	}
#endif
}
#endif
