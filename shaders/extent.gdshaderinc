#include "res://shaders/survey_frame.gdshaderinc"
// One 10 m sample per point plus a header row for the north shore.
// Use linear filtering without colour conversion for packed data.
uniform sampler2D region_map : filter_linear, repeat_disable;
vec4 surveyed_field(vec2 p) {
	vec2 size=vec2(textureSize(region_map,0));
	vec2 cell=clamp((p-FIELD)*.1,vec2(0.),size-vec2(1.,2.));
	return textureLod(region_map,(cell+vec2(.5,1.5))/size,0.)*255.;
}
vec4 regional_field(vec2 p) {
	return surveyed_field(folded(p));
}
float shoreline(float x) {
	float shift=coast_shift(x);
	x=folded(vec2(x,FIELD.y)).x;
	vec2 uv=vec2((x-FIELD.x)*.1+.5,.5)/vec2(textureSize(region_map,0));
	return dot(textureLod(region_map,uv,0.).rg,vec2(255.,65280.))/32.+FIELD.y+shift;
}

// How far the mountains past the border have taken over from the slopes that
// run on through it. They begin along a wavering line, so a flat valley at the
// border does not end in a straight wall, and stay back from the beach.
// RidgeSpurs.border_share matches this.
float border_share(vec2 p) {
	float outside=past_border(p);
	if(outside<=0.) return 0.;
	float start=9.+6.*sin(.019*(p.x+p.y))+3.*sin(.047*(p.x+p.y));
	float share=smoothstep(start,start+85.,outside);
	if(p.y<FIELD.y+2500.) share*=smoothstep(35.,300.,p.y-shoreline(p.x));
	return share;
}

float grid_span(float q) {
	// Concentrate vertices around the lens. Far terrain reaches the clip plane.
	float q2=q*q;
	return q*(156.0+q2*q2*3300.0);
}

float shore_wash(vec2 p, vec4 primary) {
	return sin(dot(p,primary.xy)+primary.z+0.44*sin(0.29*p.x));
}
