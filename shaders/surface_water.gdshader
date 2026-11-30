shader_type spatial;
render_mode cull_disabled;
uniform sampler2D motion_field : filter_linear, repeat_disable;
uniform sampler2D current_field : filter_linear, repeat_disable;
uniform float simulation_time = 0.0;
uniform sampler2D water_field : filter_linear, repeat_disable;
uniform sampler2D scene_colour : hint_screen_texture, filter_linear_mipmap;
uniform sampler2D scene_depth : hint_depth_texture, filter_nearest;
uniform vec2 map_size=vec2(80.0,112.0);
uniform vec3 pollution_colour : source_color = vec3(0.38,0.34,0.19);
uniform float sediment_visible_start = 0.15;
uniform float sediment_visible_full = 0.75;
uniform float sediment_max_haze : hint_range(0.0, 0.2) = 0.12;
varying vec2 flow;
float hash(vec2 p) { return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
float noise(vec2 p) {
	vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
float ripple_height(vec2 p) {
	return sin(p.y*7.0+sin(p.x*1.7)*.7)*.033+sin(p.x*4.1-p.y*2.6)*.011;
}
vec2 ripple_slope(vec2 p) {
	float base=ripple_height(p);
	return vec2(ripple_height(p+vec2(.025,0.0))-base,ripple_height(p+vec2(0.0,.025))-base)/.025;
}
void vertex() {
	flow=texture(current_field,UV/map_size).rg;
	float wet_edge=smoothstep(.04,.30,COLOR.r*16.0);
	VERTEX.y+=texture(motion_field,UV/map_size).r*wet_edge;
}
void fragment() {
	vec4 field=texture(water_field,UV/map_size);
	float depth=max(COLOR.r*16.0,0.015);
	vec4 current=texture(current_field,UV/map_size);
	vec4 motion=texture(motion_field,UV/map_size);
	vec2 velocity=current.rg;
	float speed=length(velocity);
	float moving=smoothstep(0.025,.35,speed);
	// Small wind capillary waves remain in lakes; currents add longer ripples.
	vec2 direction=normalize(velocity+vec2(.0001,.0001));
	vec2 cross_flow=vec2(-direction.y,direction.x);
	float t=simulation_time;
	// World-space phases are warped by advected noise, breaking up straight stripes.
	float phase=fract(t*.16);
	vec2 a=UV-velocity*phase/.16,b=UV-velocity*fract(phase+.5)/.16;
	float blend=abs(phase*2.0-1.0);
	float warp=mix(noise(a*.75),noise(b*.75),blend);
	float ripple=mix(ripple_height(a),ripple_height(b),blend);
	vec2 slope=motion.gb*2.0;
	slope+=mix(ripple_slope(a),ripple_slope(b),blend)*moving;
	slope+=vec2(cos(UV.x*3.7+UV.y*2.1-t*.45),cos(UV.y*4.3-UV.x*1.5-t*.39))*.012;
	slope*=smoothstep(.02,.24,depth);
	NORMAL=normalize((VIEW_MATRIX*vec4(normalize(vec3(-slope.x,1.0,-slope.y)),0.0)).xyz);
	float pattern=mix(noise(a*5.5),noise(b*5.5),blend);
	float filaments=mix(noise(a*vec2(9.0,2.7)),noise(b*vec2(9.0,2.7)),blend);
	float foam=smoothstep(.025,.28,motion.a)*smoothstep(.38,.72,pattern)*mix(.45,1.0,filaments);
	foam=max(foam,smoothstep(.26,.85,field.g)*smoothstep(.64,.83,pattern)*.5);
	// Sparse silver crest glints show moving water between turbulent patches.
	float crest=smoothstep(.018,.041,ripple)*smoothstep(.30,.62,warp)*moving;
	float sediment=smoothstep(sediment_visible_start,sediment_visible_full,field.b);
	float pollution=1.0-exp(-max(field.a,0.0)*110.0);
	vec3 tint=mix(vec3(.065,.24,.20),vec3(.022,.12,.15),1.0-exp(-depth*.65));
	tint=mix(tint,vec3(.08,.18,.155),sediment*sediment_max_haze);
	tint=mix(tint,pollution_colour,pollution*.92);
	// Compatibility renderer: opaque screen-colour refraction + PBR reflection
	// probes. No unsupported SSR, no alpha sorting through river banks.
	vec2 refract_uv=SCREEN_UV+slope*.018*smoothstep(.03,.4,depth);
	float raw=texture(scene_depth,refract_uv).r;
	vec4 behind=INV_PROJECTION_MATRIX*vec4(refract_uv*2.0-1.0,raw*2.0-1.0,1.0);
	behind.xyz/=behind.w;
	if (-behind.z < -VERTEX.z-.03) { refract_uv=SCREEN_UV; }
	vec3 bottom=textureLod(scene_colour,refract_uv,0.0).rgb;
	float transmission=exp(-depth*(.70+pollution*3.0+sediment*.2));
	// Screen colour is already lit. Emission avoids applying lighting twice.
	EMISSION=(bottom*transmission*.9+tint*(1.0-transmission)*.20)*(1.0-foam)+vec3(.075,.115,.12)*crest*(1.0-pollution*.8);
	ALBEDO=tint*(1.0-transmission);
	ALBEDO=mix(ALBEDO,vec3(.75,.83,.79),foam*.9);
	ROUGHNESS=mix(.085,.12,moving)+foam*.38+pollution*.12;
	METALLIC=0.0; SPECULAR=.5;
}
