shader_type spatial;
uniform sampler2D rock_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D building_clearings : filter_nearest, repeat_disable;
uniform bool wood=false;
uniform sampler2D field_a : filter_linear, repeat_disable;
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
uniform bool field_bound = false;
varying vec3 world;
varying vec3 local;
varying vec3 world_normal;
// Default lighting, with the clouds' shadows on the sun (sunlight.gdshaderinc).
#include "res://shaders/sunlight.gdshaderinc"
void vertex() {
	vec3 origin=MODEL_MATRIX[3].xyz;
	float keep=1.0-texture(building_clearings,(origin.xz+vec2(260.0,150.0))/vec2(510.0,670.0)).r;
	keep*=1.0-smoothstep(180.0,220.0,distance(CAMERA_POSITION_WORLD,origin));
	VERTEX*=keep;
	local=VERTEX;
	world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	world_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	sun_clouds=cloud_transmittance(world);
}
void fragment() {
	vec3 color;
	if(wood) {
		float grain=sin(local.z*5.0+sin(local.x*35.0)*2.0+local.y*47.0)*0.5+0.5;
		color=mix(vec3(0.15,0.105,0.064),vec3(0.36,0.27,0.16),grain);
	} else {
		vec3 weights=pow(abs(world_normal),vec3(4.0));
		weights/=max(dot(weights,vec3(1.0)),0.001);
		color=texture(rock_color,world.zy*0.7).rgb*weights.x+texture(rock_color,world.xz*0.7).rgb*weights.y+texture(rock_color,world.xy*0.7).rgb*weights.z;
		color*=vec3(0.69,0.73,0.68);
	}
	float level=field_bound?texture(field_a,(world.xz-field_rect.xy)/field_rect.zw).r:-0.12;
	float wet=1.0-smoothstep(level,level+0.30,world.y);
	ALBEDO=color*mix(1.0,0.52,wet);
	ROUGHNESS=mix(0.92,0.34,wet);
	SPECULAR=mix(0.2,0.55,wet);
	sun_specular=SPECULAR;
}
