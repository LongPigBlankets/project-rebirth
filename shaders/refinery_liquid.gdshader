shader_type spatial;
#include "res://shaders/sunlight.gdshaderinc"

// Metres from the rake spindle in the thickener, or yard coordinates in the settlers.
// Using the same angle as the mechanical drive keeps each wake behind its own arm.
uniform bool thickener = false;
uniform float surface_alpha = .83;
instance uniform float rake_angle = 0.0;
varying vec2 at;

void vertex() {
	at = vec2(VERTEX.x, -VERTEX.z);
	sun_clouds = cloud_transmittance((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

void fragment() {
	float r = length(at);
	float fine = 1.0 - smoothstep(.11, .52, length(fwidth(at)));
	float phase = rake_angle * 7.0;
	// Two crossing waves, with a shorter train travelling out from the centre.
	vec2 slope = vec2(.066 * cos(dot(at, vec2(5., 3.)) + phase),
		.095 * cos(7. * at.y + 1.7 * sin(2. * at.x) - phase));
	// Short, irregular wavelets soften the regular rings from the spindle.
	float crest = sin(dot(at,vec2(7.7,18.4)) + 2.8*sin(at.x*3.2+phase) + 1.6*cos(at.y*3.1-phase) - phase*2.);
	float cross_wave = cos(dot(at,vec2(10.8,-7.2)) + 2.3*cos(at.y*2.4-phase) + phase);
	slope += vec2(.07*cross_wave,.11*crest);
	float glint = 0.;
	float depth = 1.;
	if (thickener) {
		vec2 radial = at / max(r, .01);
		float angle = atan(at.y,at.x);
		float arc = mod(rake_angle + .25 - angle, TAU / 3.0);
		float behind = (1. - smoothstep(.0, .44, arc)) * smoothstep(.0, .045, arc);
		float ripple = 9. * r + .75 * sin(8. * angle) - phase + .9*cross_wave;
		slope += radial * cos(ripple) * (.056 + .105 * behind);
		slope += vec2(-radial.y,radial.x) * behind * .11 * cos(arc * r * 8.);
		glint = behind * (.5 + .5 * cos(ripple)) * fine;
		depth = .57 + .43 * smoothstep(1.35, 4., r) * (1. - smoothstep(11.65, 12.76, r));
	}
	vec3 tilt = mat3(VIEW_MATRIX * MODEL_MATRIX) * vec3(-slope.x, 0., slope.y);
	NORMAL = normalize(NORMAL + tilt * fine);
	float fresnel = pow(1. - clamp(dot(NORMAL, VIEW), 0., 1.), 4.);
	float sheen = fine * smoothstep(.065,.32,fresnel) * (thickener ? .56 : .35);
	ALBEDO = COLOR.rgb * depth + vec3(.042,.095,.104) * glint + vec3(.19,.25,.29) * sheen;
	ROUGHNESS = mix(.19, .09, fine);
	sun_specular = .49;
	SPECULAR = sun_specular;
	ALPHA = mix(surface_alpha, .98, fresnel);
}
