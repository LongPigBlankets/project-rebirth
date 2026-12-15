// How much of the sky the tree crowns leave open over the ground (canopy_map.gd: 1 in the
// open, less under a crown), one texel a metre over the map. Surfaces take it as ambient
// occlusion: under a crown the sky's fill drops, since the crown hides most of the sky,
// while sunflecks through its gaps stay as bright as open sun.
// The Compatibility renderer binds too few textures to a material for the ground's sixteen
// and this map as well, so there the crowns leave the sky open.
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
float canopy_sky(vec2 xz) {
	return 1.0;
}
#else
uniform sampler2D canopy_open : hint_default_white, filter_linear, repeat_disable;

float canopy_sky(vec2 xz) {
	return texture(canopy_open, (xz - vec2(-260.0, -150.0)) / vec2(510.0, 670.0)).r;
}
#endif

// The AO_LIGHT_AFFECT that keeps a surface's direct light dimmed by its own occlusion only
// (own, with `affect`), when AO also carries the canopy's (AO = own * canopy): the sun
// through a gap in the crown is not shaded by the crown.
float canopy_light_affect(float own, float canopy, float affect) {
	return affect * (1.0 - own) / max(1.0 - own * canopy, 1e-3);
}
