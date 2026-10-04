// The fair-weather cloud layer, shared by the sky (pristine_sky.gdshader) and everything
// that takes the clouds' shadows (sunlight.gdshaderinc), so a cloud's shadow falls where
// the cloud is. lighting_controller.gd sets these globals (project.godot [shader_globals]).
// The Compatibility renderer has no cloud layer (the Pristine sky is Forward+ only), and a
// global texture there unbinds a material's own textures (the water went black): outside
// the sky, it reads no noise and nothing is clouded.
#ifndef CLOUD_SKY
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
#define CLOUDS_OFF
#endif
#endif
// The layer's noise, tiling it every cloud_layer.y metres: red is cloud (cumulus, a few
// hundred metres across), green gathers them into fields and clear spells kilometres wide.
#ifndef CLOUDS_OFF
global uniform sampler2D cloud_noise : repeat_enable, filter_linear_mipmap;
#endif
// x: the layer's altitude (m); y: metres per repeat of cloud_noise; z: the density above
// which the sky is cloud (so the controller's share of cloud comes out); w: how much of the
// sun a cloud holds back (0 turns the shadows off).
global uniform vec4 cloud_layer;
// How far the wind has carried the layer (m).
global uniform vec2 cloud_offset;
// Toward the sun (world, unit).
global uniform vec3 cloud_sun;
// How wet rain has left the land, and how hard it rains (0 to 1; weather.gd).
global uniform float rain_wetness;
global uniform float rain_amount;

// Cloud density from a sample of the noise.
float cloud_mix(vec2 noise) {
	return noise.r * (0.7 + 0.6 * noise.g);
}

// Cloud density at a point of the layer (world x and z, metres), without mipmaps (for
// vertex and light functions).
float cloud_density(vec2 cloud_p) {
#ifdef CLOUDS_OFF
	return 0.0;
#else
	return cloud_mix(textureLod(cloud_noise, (cloud_p + cloud_offset) / cloud_layer.y, 0.0).rg);
#endif
}

// Share of cloud at a point of the layer, over an edge `soft` density units wide.
float cloud_cover(vec2 cloud_p, float cloud_soft) {
	return smoothstep(cloud_layer.z - cloud_soft * 0.5, cloud_layer.z + cloud_soft * 0.5, cloud_density(cloud_p));
}

// The share of sunlight the clouds let through to a point (world). Shadows soften and fade
// as the sun sinks toward the horizon, where it is weak and they would stretch for miles.
float cloud_transmittance(vec3 cloud_at) {
	if (cloud_layer.w <= 0.0 || cloud_sun.y < 0.05) return 1.0;
	vec2 cloud_p = cloud_at.xz + cloud_sun.xz / cloud_sun.y * (cloud_layer.x - cloud_at.y);
	return 1.0 - cloud_layer.w * cloud_cover(cloud_p, 0.08) * smoothstep(0.05, 0.16, cloud_sun.y);
}
