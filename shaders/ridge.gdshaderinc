#include "res://shaders/survey_frame.gdshaderinc"
// Five metre residual and sky occlusion, registered to the 10 m region map.
uniform sampler2D ridge_map : filter_linear, repeat_disable;
vec2 ridge(vec2 p) {
	vec2 uv=((p-FIELD)*.2+.5)/vec2(textureSize(ridge_map,0));
	return textureLod(ridge_map,uv,0.).rg;
}

float surface_level(vec2 p) {
	float base=dot(regional_field(p).rg,vec2(1.,256.))*.01-16.;
	float height=base+(ridge(p).r*255.-128.)*.5;
#ifdef PASS_ROADS
	float lanes;
	vec4 cut=road_at(p,lanes);
	height=mix(height,dot(cut.rg,vec2(2.55,652.8)),cut.a);
#endif
	// Beyond the field let the far side fall away. Clamped border
	// samples alone would extrude each summit all the way to the horizon.
	float outside=max(abs(p.x-FIELD.x-5000.)-5000.,p.y-FIELD.y-22600.);
	return height-max(0.,height-28.)*smoothstep(0.,235.,outside);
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
