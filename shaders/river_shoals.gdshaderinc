#include "res://shaders/survey_frame.gdshaderinc"
// Downstream vectors belong to the original surveyed reaches. At forks
// the interpolated field turns towards the larger branch.
uniform sampler2D river_current : filter_linear, repeat_disable;
uniform sampler2D river_lookup : filter_nearest, repeat_disable;
uniform sampler2D river_wakes : filter_linear, repeat_disable;
uniform sampler2D river_froth : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float river_phase;

vec2 current_at(vec2 p) {
	vec2 uv=((p-FIELD)*.1+.5)/vec2(textureSize(river_current,0));
	return (textureLod(river_current,uv,0.).rg*255.-128.)/127.;
}

vec2 wake_at(vec2 p) {
	vec2 cell=(p-FIELD)/32.;
	vec2 tile=round(textureLod(river_lookup,(floor(cell)+.5)/vec2(textureSize(river_lookup,0)),0.).rg*255.);
	// One shared texel where neighbouring half-metre wake tiles meet.
	vec2 pixel=tile*65.+fract(cell)*64.;
	return textureLod(river_wakes,(pixel+.5)/vec2(textureSize(river_wakes,0)),0.).rg;
}

// Crossfade two moving samples. Neither texture jumps at the phase wrap,
// even on tributaries that flow south or sideways.
vec3 river_spray(vec2 p,vec2 velocity) {
	float a=river_phase;
	float b=fract(a+.5);
	vec2 uv=p/4.3;
	vec2 drift=velocity*(1.0/(.16*4.3));
	return mix(texture(river_froth,uv-drift*(a-.5)).rgb,
		texture(river_froth,uv-drift*(b-.5)).rgb,abs(2.*a-1.));
}
