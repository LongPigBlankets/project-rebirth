#include "res://shaders/survey_frame.gdshaderinc"
// Height of deposited sand, sediment plume, signed distance to dry land,
// and the transition to beach. The extra 400 m covers the offshore plume.
uniform sampler2D estuary_map : filter_linear, repeat_disable;
vec4 estuary_at(vec2 p) {
	if(p.y>=FIELD.y+2000. || p.y<FIELD.y-400.) return vec4(0.);
	p=folded(p);
	vec2 pixel=(p-FIELD+vec2(0.,400.))*.2+.5;
	return textureLod(estuary_map,pixel/vec2(textureSize(estuary_map,0)),0.);
}

// Inland of the coastal strip every shore blend has already faded out.
// Avoid a coastline texture read for every inland water vertex and pixel.
float coastal_reach(vec2 p) {
	if(p.y>=FIELD.y+2000.) return -500.;
	return shoreline(p.x)-p.y;
}

// Visual offset in metres. Keep the same phase across a curved mouth,
// then lose the tide upstream before reaching the first crossings.
uniform float tide_level=0.;
float tide_at(float reach) {
	return tide_level*smoothstep(-310.,-42.,reach);
}

// Continue the sandy ridges across the old river/sea boundary. Use the
// 4.46 m deep-channel limit and 16 cm crest from the hydraulic profile.
float shoal_depth(float fill) {
	return mix(4.46,.16,fill);
}

// Metres below the surveyed stage. Keep the stone lips of fords shallow.
float channel_depth(vec4 field,float bank,float fill) {
	float wet=max(0.,-bank);
	float depth=.12+min(3.8,.17*wet)+.54*smoothstep(0.,3.,wet);
	depth=mix(depth,min(depth,.16),fill);
	return mix(min(depth,.20),depth,smoothstep(32.,126.,field.a));
}

float scalloped_bank(vec2 p,vec4 field,float shore,float macro,float patch) {
	float bank=field.b-128.;
	if(abs(bank)<5. && field.a>126. && shore>25. && p.y<FIELD.y+19560.) {
		float wave=.37*sin(.78*p.x+.61*p.y+4.8*macro)
			+.18*sin(1.53*p.x-2.13*p.y+5.*patch)+.2*(noise(p*3.2)-.5);
		bank+=wave*(1.-smoothstep(.2,5.,abs(bank)));
	}
	return bank;
}

// Identical tessellation for the bed and water so they agree at long range.
vec2 survey_grid(vec2 q,vec2 eye) {
	vec2 q2=q*q;
	vec2 q4=q2*q2;
	return floor(eye)+q*(315.+q2*(1680.+1461.*q4*q4));
}
