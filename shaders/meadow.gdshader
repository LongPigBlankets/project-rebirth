shader_type spatial;
uniform vec3 meadow_tint=vec3(0.47,0.66,0.57);
uniform float look_saturation : hint_range(0.0,1.0) = 1.0;
render_mode cull_disabled;
uniform sampler2D building_clearings : filter_linear, repeat_disable;
uniform float motion_time = -1.0;
uniform vec3 lod_camera_position = vec3(100.0,60.0,160.0);
uniform vec3 lod_camera_forward = vec3(0.0,-0.7,-0.7);
uniform float lod_pixel_scale = 1000.0;
// Water field (terrain_layer.gd): grass the water covered recently stays dark while it dries.
uniform sampler2D field_a : filter_linear, repeat_disable;
uniform sampler2D field_b : filter_linear, repeat_disable;
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
uniform bool field_bound = false;
varying float blade_height;
varying float flooded;
void vertex() {
	vec3 origin=(MODEL_MATRIX*vec4(0,0,0,1)).xyz;
	flooded=0.0;
	if(field_bound){
		vec2 field_uv=(origin.xz-field_rect.xy)/field_rect.zw;
		flooded=textureLod(field_b,field_uv,0.0).a*(1.0-smoothstep(0.3,2.5,origin.y-textureLod(field_a,field_uv,0.0).r));
	}
	// Main-camera parameters also apply during shadow rendering; a light's
	// projection must not choose a different blade silhouette or culling LOD.
	float dist=distance(lod_camera_position,origin);
	float depth=max(0.1,dot(origin-lod_camera_position,lod_camera_forward));
	float pixels=lod_pixel_scale/depth;
	float lod=smoothstep(0.6,1.6,pixels);
	if(COLOR.a>0.75) lod*=1.0-smoothstep(38.0,52.0,dist);
	else if(COLOR.a>0.25) lod*=1.0-smoothstep(110.0,160.0,dist);
	// Soften the fixed landscape boundary into the existing hill material.
	// This is the main meadow + western annex outline, NOT a camera radius.
	float notch=length(max(vec2(origin.x,origin.z-100.0),vec2(0.0)));
	float edge=min(min(origin.x+100.0,250.0-origin.x),min(origin.z+50.0,200.0-origin.z));
	edge=min(edge,notch);
	lod*=smoothstep(0.0,12.0+sin(origin.x*0.3+origin.z*0.21)*3.0,edge);
	lod*=1.0-texture(building_clearings,(origin.xz+vec2(100.0,50.0))/vec2(350.0,250.0)).r;
	blade_height=clamp(VERTEX.y/0.76,0.0,1.0);
	float clock=motion_time<0.0 ? TIME : motion_time;
	vec2 prevailing=normalize(vec2(0.88,0.47));
	vec2 across=vec2(-prevailing.y,prevailing.x);
	float along=dot(origin.xz,prevailing);
	float phase=along*0.16-clock*1.1+sin(dot(origin.xz,across)*0.05)*0.8;
	float gust=pow(0.5+0.5*sin(phase),2.0);
	float breeze=0.07+gust*0.17+sin(clock*2.4-along*0.65)*0.02;
	vec2 wind=prevailing*breeze+across*sin(clock*0.6-along*0.09)*0.025;
	vec3 world_wind=vec3(wind.x,-gust*0.035,wind.y);
	// Each tuft has random yaw. Convert the SAME world-space wind back into
	// its local axes; applying local X made adjacent tufts blow different ways.
	vec3 local_wind=vec3(dot(world_wind,normalize(MODEL_MATRIX[0].xyz)),dot(world_wind,normalize(MODEL_MATRIX[1].xyz)),dot(world_wind,normalize(MODEL_MATRIX[2].xyz)));
	VERTEX+=local_wind*blade_height*blade_height;
	VERTEX*=lod;
}
void fragment() {
	ALBEDO=mix(vec3(0.14,0.19,0.075),vec3(0.34,0.39,0.17),blade_height)*COLOR.rgb*meadow_tint;
	ALBEDO=mix(vec3(dot(ALBEDO,vec3(0.2126,0.7152,0.0722))),ALBEDO,look_saturation);
	ALBEDO*=mix(1.0,0.62,flooded);
	ROUGHNESS=mix(0.95,0.5,flooded);
	// Bent-grass lighting avoids black paper-like back faces at grazing angles.
	NORMAL=normalize(mix(NORMAL,(VIEW_MATRIX*vec4(0,1,0,0)).xyz,0.65));
	BACKLIGHT=vec3(0.045,0.055,0.018)*blade_height;
	BACKLIGHT=mix(vec3(dot(BACKLIGHT,vec3(0.2126,0.7152,0.0722))),BACKLIGHT,look_saturation);
}
