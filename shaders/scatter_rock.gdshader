shader_type spatial;
uniform sampler2D rock_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D building_clearings : filter_nearest, repeat_disable;
varying vec3 world;
varying vec3 world_normal;
varying float moss;
void vertex() {
	vec3 origin=MODEL_MATRIX[3].xyz;
	float keep=1.0-texture(building_clearings,(origin.xz+vec2(260.0,150.0))/vec2(510.0,350.0)).r;
	keep*=1.0-smoothstep(180.0,220.0,distance(CAMERA_POSITION_WORLD,origin));
	VERTEX*=keep;
	world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz;
	world_normal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	moss=fract(sin(dot(origin.xz,vec2(12.9898,78.233)))*43758.5453);
}
void fragment() {
	vec3 weights=pow(abs(world_normal),vec3(4.0));
	weights/=max(dot(weights,vec3(1.0)),0.001);
	vec3 stone=texture(rock_color,world.zy*0.85).rgb*weights.x+texture(rock_color,world.xz*0.85).rgb*weights.y+texture(rock_color,world.xy*0.85).rgb*weights.z;
	ALBEDO=stone*mix(vec3(0.63,0.65,0.61),vec3(0.69,0.73,0.57),moss*max(world_normal.y,0.0));
	ROUGHNESS=0.95;
	SPECULAR=0.20;
}
