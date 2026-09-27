shader_type spatial;
render_mode cull_disabled;
uniform sampler2D shore_mask : filter_linear, repeat_disable;
uniform sampler2D riverbed_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float motion_time = -1.0;
uniform sampler2D flow_map : filter_linear, repeat_disable;
uniform float interaction_strength : hint_range(0.0,1.0) = 1.0;
// Water field (scripts/water_field.gd): surface, depth and current per 2 m cell over the
// whole landscape, plus turbulence, sediment, pollutant and wet memory.
uniform sampler2D field_a : filter_linear, repeat_disable;
uniform sampler2D field_b : filter_linear, repeat_disable;
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
varying vec3 world;
// Filtered water fraction at 2 m tile corners from world -160 m (terrain_layer.gd).
vec2 shore_uv(vec2 p) { return ((p+160.0)*0.5+0.5)/261.0; }
vec2 field_uv(vec2 p) { return (p-field_rect.xy)/field_rect.zw; }
float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float water_height(vec2 p,float fine,float turbulence) {
	float broad=noise(p*0.65);
	float crest=sin(p.y*5.7+sin(p.x*1.9)+broad*3.0)*0.035*fine;
	float cross=sin(p.x*9.0+p.y*3.0+broad*4.0)*0.018*fine;
	float eddy=sin(p.x*3.8+sin(p.y*2.3)+broad*5.0)*turbulence*0.045*fine;
	return broad*0.4+crest+cross+eddy;
}
float waves(vec2 p,float fine,float turbulence,vec2 offset_a,vec2 offset_b,float blend) {
	// Crossfade two bounded advection phases. Rotating absolute world UVs
	// with the local current creates tight moire; unbounded TIME stretches UVs.
	return mix(water_height(p-offset_a,fine,turbulence),water_height(p-offset_b,fine,turbulence),blend);
}
void vertex() {
	world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	// The surface follows the water field, so a changing level needs no new mesh.
	float level=textureLod(field_a,field_uv(world.xz),0.0).r;
	if(level>-500.0) { VERTEX.y+=level-world.y; world.y=level; }
}
void fragment() {
	float depth=texture(shore_mask,shore_uv(world.xz)).r;
	if(depth<0.44) discard;
	float t=motion_time>=0.0?motion_time:TIME;
	float river=1.0-smoothstep(75.0,100.0,world.x);
	float fine=1.0-smoothstep(0.035,0.20,max(fwidth(world.x),fwidth(world.z)));
	vec2 p=world.xz;
	float interaction=interaction_strength*(1.0-smoothstep(95.0,180.0,distance(CAMERA_POSITION_WORLD,world)));
	if(p.x<0.0 || p.x>200.0 || p.y<0.0 || p.y>200.0) interaction=0.0;
	// The water field carries the current everywhere; near the camera the baked
	// obstacle-detail flow map refines it (0.8 m/s per flow-map speed unit).
	vec2 current=texture(field_a,field_uv(p)).zw/0.8;
	float cell_speed=length(current);
	vec4 field=vec4(cell_speed>0.001?current/cell_speed*0.5+0.5:vec2(0.5,1.0),cell_speed,texture(field_b,field_uv(p)).r);
	vec4 local=field;
	if(interaction>0.0) local=texture(flow_map,p/200.0);
	vec2 direction=mix(field.rg*2.0-1.0,local.rg*2.0-1.0,interaction);
	direction=normalize(direction+vec2(0.0001));
	float speed=mix(field.b,local.b,interaction);
	float turbulence=mix(field.a,local.a,interaction);
	float phase=fract(t*0.14);
	vec2 offset_a=direction*speed*phase*3.0;
	vec2 offset_b=direction*speed*fract(phase+0.5)*3.0;
	float blend=abs(phase*2.0-1.0);
	float w=waves(p,fine,turbulence,offset_a,offset_b,blend);
	float dx=waves(p+vec2(0.045,0),fine,turbulence,offset_a,offset_b,blend)-w;
	float dz=waves(p+vec2(0,0.045),fine,turbulence,offset_a,offset_b,blend)-w;
	vec3 n=normalize(vec3(-dx*1.6,1.0,-dz*1.6));
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0)).xyz);
	float bank=1.0-smoothstep(0.49,mix(0.95,0.70,river),depth);
	vec3 bed=texture(riverbed_color,p*0.4+vec2(dx,dz)*0.45).rgb;
	vec3 deep=vec3(0.026,0.105,0.13);
	vec3 shallow=mix(bed*vec3(0.68,0.83,0.69)+vec3(0.025,0.07,0.065),bed*vec3(0.24,0.30,0.22)+vec3(0.018,0.035,0.025),river);
	float ambient_phase=t*mix(0.1,0.7,river);
	float caustic=pow(max(0.0,sin(p.x*8.1+w*5.0+ambient_phase)*sin(p.y*7.2-w*4.0-ambient_phase)),8.0)*fine;
	ALBEDO=mix(deep,shallow,bank*0.90)+(w-0.2)*0.023;
	ALBEDO+=vec3(0.15,0.19,0.12)*caustic*bank*mix(0.45,0.12,river);
	float flecks=smoothstep(0.37,0.72,mix(noise((p-offset_a)*3.0),noise((p-offset_b)*3.0),blend));
	// Fine broken bubbles, faded before they become subpixel speckles.
	flecks*=mix(1.0,0.4+0.6*noise(p*16.0-vec2(sin(t),cos(t))*0.2),fine);
	float shore=(1.0-smoothstep(0.50,mix(0.69,0.56,river),depth));
	float wash=0.5+0.5*sin(depth*58.0-ambient_phase*3.0+noise(p*1.5)*3.0);
	float contact=shore*flecks*(0.25+0.5*wash)*mix(0.35,0.18,river);
	float froth=turbulence*flecks*(0.60+0.40*sin(w*22.0+ambient_phase*2.0));
	float foam=clamp(contact+froth,0.0,0.88);
	ALBEDO=mix(ALBEDO,vec3(0.65,0.73,0.69),foam*0.8);
	METALLIC=0.12;
	ROUGHNESS=0.21+bank*0.15+(1.0-fine)*0.06+foam*0.35;
	SPECULAR=0.65;
}
