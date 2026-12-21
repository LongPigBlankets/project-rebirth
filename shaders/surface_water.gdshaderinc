// Water-lab optics and motion from c08143e. Use world metres in place of
// lab UVs. Both the regional surface and the valley consume the same tracers.
uniform float sediment_visible_start = .15;
uniform float sediment_visible_full = .75;
uniform float sediment_max_haze : hint_range(0.,.5) = .20;
uniform vec3 pollution_colour : source_color = vec3(.38,.34,.19);

vec2 water_load(vec4 quality) {
	return vec2(smoothstep(sediment_visible_start,sediment_visible_full,quality.g),
		1.-exp(-max(quality.b,0.)*110.));
}
float ripple_height(vec2 p) {
	return sin(p.y*7.+sin(p.x*1.7)*.7)*.033+sin(p.x*4.1-p.y*2.6)*.011;
}
vec2 ripple_slope(vec2 p) {
	float base=ripple_height(p);
	return vec2(ripple_height(p+vec2(.025,0.))-base,ripple_height(p+vec2(0.,.025))-base)/.025;
}
void surface_motion(vec2 p,vec2 velocity,float phase,float mixing,out vec2 slope,out float froth,out float glint) {
	float moving=smoothstep(.025,.35,length(velocity));
	vec2 a=p-velocity*(phase-.5)/.16;
	vec2 b=p-velocity*(fract(phase+.5)-.5)/.16;
	float blend=abs(phase*2.-1.);
	float warp=mix(noise(a*.75),noise(b*.75),blend);
	float ripple=mix(ripple_height(a),ripple_height(b),blend);
	slope=mix(ripple_slope(a),ripple_slope(b),blend)*moving;
	float pattern=mix(noise(a*5.5),noise(b*5.5),blend);
	float filaments=mix(noise(a*vec2(9.,2.7)),noise(b*vec2(9.,2.7)),blend);
	froth=smoothstep(.025,.28,mixing)*smoothstep(.38,.72,pattern)*mix(.45,1.,filaments);
	glint=smoothstep(.018,.041,ripple)*smoothstep(.30,.62,warp)*moving;
}
