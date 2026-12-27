#include "res://shaders/survey_frame.gdshaderinc"
// Five metre residual and sky occlusion, registered to the 10 m region map.
uniform sampler2D ridge_map : filter_linear, repeat_disable;
// One seamless square of peaks, repeated past the borders (tools/terrain/border.py).
// Height in centimetres from -16 m in RG, sky occlusion in B.
uniform sampler2D border_map : filter_linear, repeat_enable;
vec3 border(vec2 p) {
	return textureLod(border_map,((p-FIELD)*.2+.5)/vec2(textureSize(border_map,0)),0.).rgb;
}
vec2 surveyed_ridge(vec2 p) {
	vec2 uv=((p-FIELD)*.2+.5)/vec2(textureSize(ridge_map,0));
	return textureLod(ridge_map,uv,0.).rg;
}
vec2 ridge(vec2 p) {
	float share=border_share(p);
	vec2 relief=surveyed_ridge(folded(p));
	return share>0. ? vec2(relief.r,mix(relief.g,border(p).b,share)) : relief;
}

float surveyed_level(vec2 p) {
	float base=dot(surveyed_field(p).rg,vec2(1.,256.))*.01-16.;
	return base+(surveyed_ridge(p).r*255.-128.)*.5;
}

// The land past the borders. RidgeSpurs.border_surface matches this.
float border_level(vec2 p) {
	float share=border_share(p);
	float peaks=share>0. ? dot(border(p).rg,vec2(2.55,652.8))-16. : 0.;
	if(share>=1.) return peaks;
	// Carry the slope on through the border: above its edge where the land inside
	// lies below, levelling off after some 70 m so that cliffs do not grow horns.
	// Then the repeated peaks take over up to the horizon.
	float along=p.y-coast_shift(p.x)*(1.-smoothstep(2000.,3000.,p.y-FIELD.y));
	float rim=surveyed_level(vec2(clamp(p.x,FIELD.x,FIELD_END.x),min(along,FIELD_END.y)));
	float rise=rim-surveyed_level(folded(p));
	return mix(max(rim+rise/(1.+max(0.,rise)/70.),-16.),peaks,share);
}

float surface_level(vec2 p) {
	if(past_border(p)>0.) return border_level(p);
	float height=surveyed_level(p);
#ifdef PASS_ROADS
	float lanes;
	vec4 cut=road_at(p,lanes);
	height=mix(height,dot(cut.rg,vec2(2.55,652.8)),cut.a);
#endif
	return height;
}

// The camera's shadow maps cover the settlement. Trace a short horizon
// towards the current sun so distant spurs can shade the next face.
float sunlight(vec3 pos) {
	if(pos.y<22. || cloud_sun.y<=.0) return 1.;
	vec3 ray=cloud_sun/max(.10,length(cloud_sun.xz));
	float shade=0.;
	float span=12.;
	for(int i=0;i<6;i++) {
		vec3 q=pos+ray*span;
		shade=max(shade,smoothstep(1.,3.+.12*span,surface_level(q.xz)-q.y));
		span*=1.83;
	}
	return 1.-.88*shade*smoothstep(22.,45.,pos.y);
}
