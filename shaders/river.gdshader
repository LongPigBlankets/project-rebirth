shader_type spatial;
// Forward+ lights the water with the full sky radiance, which turned this opaque water
// cyan; there it draws its own fill and sky reflection instead, fitted to the look it
// has on Compatibility (docs/renderer-look-match.md).
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
render_mode cull_disabled;
#else
render_mode cull_disabled, ambient_light_disabled;
#endif
uniform sampler2D shore_mask : filter_linear, repeat_disable;
uniform sampler2D riverbed_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float motion_time = -1.0;
uniform sampler2D flow_map : filter_linear, repeat_disable;
uniform float interaction_strength : hint_range(0.0,1.0) = 1.0;
// Sky, bound by water_look.gd; used on Forward+ only.
uniform vec3 sky_zenith : source_color = vec3(0.47, 0.61, 0.69);
uniform vec3 sky_horizon : source_color = vec3(0.81, 0.84, 0.84);
uniform float sky_energy = 1.0;
// Fitted on water pixels against Compatibility captures (baseline and overgrown looks).
uniform float forward_fill = 0.3;
uniform float forward_reflection = 0.8;
// Water field (scripts/water_field.gd): surface, depth and current per 2 m cell over the
// whole landscape, plus turbulence, sediment, pollutant and wet memory.
uniform sampler2D field_a : filter_linear, repeat_disable;
uniform sampler2D field_b : filter_linear, repeat_disable;
#include "res://shaders/river_coordinates.gdshaderinc"
// The detailed rapid (rapid_detail.gd): a quarter-metre surface over one patch, with
// height (m), aeration and current (m/s, x and z). A zero-width rect means none.
uniform sampler2D water_detail : filter_linear, repeat_disable;
uniform vec4 detail_rect = vec4(0.0);
uniform vec2 detail_texels = vec2(1.0);
varying vec3 world;
// Default lighting, with the clouds' shadows on the sun (sunlight.gdshaderinc).
#include "res://shaders/sunlight.gdshaderinc"
vec2 detail_uv(vec2 p) { return ((p-detail_rect.xy)/0.25+0.5)/detail_texels; }
// None at the patch's edge and all of it 1.5 m in (rapid_detail.gd weight()).
float detail_weight(vec2 p) {
	if(detail_rect.z<=0.0) return 0.0;
	vec2 inside=min(p-detail_rect.xy,detail_rect.xy+detail_rect.zw-p);
	return smoothstep(0.0,1.5,min(inside.x,inside.y));
}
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
#include "res://shaders/hydraulics.gdshaderinc"
#include "res://shaders/surface_water.gdshaderinc"

void vertex() {
	world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	sun_clouds=cloud_transmittance(world);
	// The surface follows the water field, so a changing level needs no new mesh.
	float level=textureLod(field_a,field_uv(world.xz),0.0).r;
	float detail=detail_weight(world.xz);
	if(level>-500.0 && detail>0.0) level=mix(level,textureLod(water_detail,detail_uv(world.xz),0.0).r,detail);
	vec4 hydraulic,tracers;
	sample_reach(world.xz,hydraulic,tracers);
	level+=hydraulic.z*tracers.a;
	if(level>-500.0) { VERTEX.y+=level-world.y; world.y=level; }
}
void fragment() {
	float depth=texture(shore_mask,shore_uv(world.xz)).r;
	if(depth<0.44) discard;
	float t=motion_time>=0.0?motion_time:(river_seconds>=0.?river_seconds:TIME);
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
	// On the detailed rapid, its own current, aeration and surface slope take over.
	float detail=detail_weight(p);
	float detail_aeration=0.0;
	vec2 detail_slope=vec2(0.0);
	if(detail>0.0){
		vec4 d=texture(water_detail,detail_uv(p));
		float d_speed=length(d.zw);
		direction=normalize(mix(direction,d_speed>0.01?d.zw/d_speed:direction,detail)+vec2(0.0001));
		speed=mix(speed,d_speed/0.8,detail);
		turbulence=mix(turbulence,d.y,detail);
		detail_aeration=d.y;
		float hx=texture(water_detail,detail_uv(p+vec2(0.2,0.0))).r-texture(water_detail,detail_uv(p-vec2(0.2,0.0))).r;
		float hz=texture(water_detail,detail_uv(p+vec2(0.0,0.2))).r-texture(water_detail,detail_uv(p-vec2(0.0,0.2))).r;
		detail_slope=-vec2(hx,hz)/0.4*detail;
	}
	vec4 hydraulic,tracers;
	sample_reach(p,hydraulic,tracers);
	vec2 measured=mix(direction*speed*.8,hydraulic.xy,tracers.a);
	if(tracers.a>0.) {
		direction=normalize(measured+vec2(.00001));
		speed=length(measured)/.8;
		turbulence=max(turbulence,tracers.x*tracers.a);
	}
	// Rapids churn the foam, not the ripples: steeper ripples would mirror the sky.
	float wave_turbulence=min(turbulence,0.3);
	float phase=fract(t*0.14);
	vec2 offset_a=direction*speed*phase*3.0;
	vec2 offset_b=direction*speed*fract(phase+0.5)*3.0;
	float blend=abs(phase*2.0-1.0);
	float w=waves(p,fine,wave_turbulence,offset_a,offset_b,blend);
	float dx=waves(p+vec2(0.045,0),fine,wave_turbulence,offset_a,offset_b,blend)-w;
	float dz=waves(p+vec2(0,0.045),fine,wave_turbulence,offset_a,offset_b,blend)-w;
	// The opaque river's shiny finish turns steep faces to glare: half the relief's slope.
	vec3 n=normalize(vec3(-dx*1.6+detail_slope.x*0.5,1.0,-dz*1.6+detail_slope.y*0.5));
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
	// Whitewater on fast, tumbling water: standing waves across the current, streaks along it.
	float white=smoothstep(0.35,0.85,turbulence)*smoothstep(1.3,2.4,speed);
	white=mix(white,detail_aeration,detail);
	if(white>0.001 && detail<1.0){
		vec2 across_dir=vec2(-direction.y,direction.x);
		float along=dot(p,direction);
		float across=dot(p,across_dir);
		float crest=sin(along*4.4+noise(vec2(across/6.0,along/9.0))*7.0+noise(vec2(across/2.5+3.1,along/3.2))*3.5+sin(across*0.8)*1.6+sin(t*2.7+across*1.3)*0.35);
		vec2 qa=p-offset_a;
		vec2 qb=p-offset_b;
		float streaks=smoothstep(0.5,0.85,mix(noise(vec2(dot(qa,across_dir)/1.3,dot(qa,direction)/5.5)*3.0),noise(vec2(dot(qb,across_dir)/1.3+0.37,dot(qb,direction)/5.5)*3.0),blend));
		float crests=smoothstep(0.55,0.98,crest)*smoothstep(0.2,0.62,noise(vec2(across/2.2+5.3,along/1.7)));
		float aerated=clamp(crests*0.85+streaks*0.55*(0.4+0.6*crests),0.0,1.0)*white*(1.0-detail);
		foam=max(foam*(1.0-white*0.85),aerated*0.9);
		ALBEDO=mix(ALBEDO,vec3(0.30,0.35,0.33),white*0.5*(1.0-detail));
	}
	if(detail>0.0){
		// The detailed rapid's whitewater: bubbly foam wherever its water is aerated and
		// streaks trailing downstream from it.
		float bubbles=mix(noise((p-offset_a)*2.2),noise((p-offset_b)*2.2+vec2(3.1,1.7)),blend);
		float cover=smoothstep(1.0-detail_aeration-0.12,1.0-detail_aeration+0.3,bubbles)*smoothstep(0.04,0.35,detail_aeration);
		float trail=0.0;
		for(int i=1;i<=4;i++) trail=max(trail,texture(water_detail,detail_uv(p-direction*float(i)*0.9)).g*(1.0-float(i)*0.18));
		vec2 across_dir=vec2(-direction.y,direction.x);
		vec2 qa=p-offset_a;
		vec2 qb=p-offset_b;
		float streak=smoothstep(0.5,0.85,mix(noise(vec2(dot(qa,across_dir)/0.9,dot(qa,direction)/4.5)*3.0),noise(vec2(dot(qb,across_dir)/0.9+0.37,dot(qb,direction)/4.5)*3.0),blend))*smoothstep(0.15,0.6,trail)*(1.0-smoothstep(0.3,0.7,detail_aeration));
		float aerated=max(cover,streak*0.6)*detail;
		foam=max(foam*(1.0-white*0.85*detail),aerated*0.9);
		ALBEDO=mix(ALBEDO,vec3(0.30,0.35,0.33),detail_aeration*0.5*detail);
	}
	// Silt and pollution from the water field tint the opaque water too.
	vec4 quality=texture(field_b,field_uv(p));
	quality.gb=max(quality.gb,water_load(tracers)*tracers.a);
	ALBEDO=mix(mix(ALBEDO,vec3(0.36,0.35,0.30),quality.g*0.7),vec3(0.24,0.19,0.08),quality.b*0.8);
	ALBEDO=mix(ALBEDO,mix(vec3(0.65,0.73,0.69),vec3(0.55,0.52,0.42),quality.b),foam*0.8);
	METALLIC=0.12;
	ROUGHNESS=0.21+bank*0.15+(1.0-fine)*0.06+foam*0.35+detail_aeration*detail*0.3;
	SPECULAR=0.65;
	sun_specular=0.65;
#if CURRENT_RENDERER != RENDERER_COMPATIBILITY
	vec3 v=normalize(CAMERA_POSITION_WORLD-world);
	float fresnel=0.05+0.95*pow(1.0-clamp(dot(n,v),0.0,1.0),5.0);
	vec3 sky=mix(sky_horizon,sky_zenith,0.35)*sky_energy;
	EMISSION=ALBEDO*sky*forward_fill+sky_horizon*sky_energy*fresnel*forward_reflection*(1.0-foam);
#endif
}
