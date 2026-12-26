// Only active 32 m reaches have a page. Keys are aligned to simulation tiles,
// with a half-page shift along Z to centre the starter bridge in its reach.
uniform sampler2D reach_index : filter_nearest, repeat_disable, hint_default_black;
uniform sampler2D reach_data : filter_linear, repeat_disable;
uniform bool reaches_enabled=false;

void sample_reach(vec2 p,out vec4 hydraulic,out vec4 quality) {
	hydraulic=vec4(0.);
	quality=vec4(0.);
	if(!reaches_enabled) return;
	vec2 key=(p+vec2(0.,16.))/32.;
	vec2 address=floor(key)+vec2(157.,313.);
	float page=textureLod(reach_index,(address+.5)/vec2(textureSize(reach_index,0)),0.).r-1.;
	if(page<0.) return;
	// Paired RGBA cells: velocity, stage offset, depth / mixing, kg/m³,
	// kg/m³ pollutant and edge weight. Never filter across unrelated pages.
	vec2 cell=clamp(fract(key)*16.,vec2(.5),vec2(15.5));
	vec2 size=vec2(textureSize(reach_data,0));
	cell+=vec2(mod(page,16.)*32.,floor(page/16.)*16.);
	hydraulic=textureLod(reach_data,cell/size,0.);
	quality=textureLod(reach_data,(cell+vec2(16.,0.))/size,0.);
}
