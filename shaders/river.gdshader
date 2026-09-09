shader_type spatial;
render_mode cull_disabled;
uniform sampler2D shore_mask : filter_linear, repeat_disable;
uniform float motion_time = -1.0;
varying vec3 world;
float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float waves(vec2 p, float t) {
	return noise(vec2(p.x*1.8,p.y*3.1-t*2.1))*0.5
		+noise(vec2(p.x*4.7+0.4*t,p.y*7.3-t*3.7))*0.28
		+noise(vec2(p.x*11.1,p.y*15.7-t*4.2))*0.12;
}
void vertex() { world = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz; }
void fragment() {
	vec2 sample_pos = world.xz;
	sample_pos.x += sin((sample_pos.y-clamp(sample_pos.y,0.0,200.0))*0.06)*3.0;
	float depth = texture(shore_mask,(sample_pos*0.5+0.5)/101.0).r;
	if(depth < 0.49) discard;
	float t = motion_time >= 0.0 ? motion_time : TIME;
	vec2 p = world.xz;
	float river = 1.0-smoothstep(75.0,100.0,p.x);
	t *= 0.7*river+0.12;
	float w = waves(p,t);
	float wx = waves(p+vec2(0.04,0),t)-w;
	float wz = waves(p+vec2(0,0.04),t)-w;
	vec3 surface_normal = normalize(vec3(-wx*2.3,1.0,-wz*2.3));
	NORMAL = normalize((VIEW_MATRIX*vec4(surface_normal,0.0)).xyz);
	float bank = 1.0-smoothstep(0.49,0.89,depth);
	vec3 deep = vec3(0.065,0.145,0.15);
	vec3 shallow = vec3(0.27,0.32,0.24);
	ALBEDO = mix(deep,shallow,bank*0.9)+(w-0.45)*0.045;
	float eddy = smoothstep(0.58,0.72,w)*bank*0.14;
	ALBEDO += vec3(0.32,0.36,0.32)*eddy;
	METALLIC = 0.15;
	ROUGHNESS = 0.18 + bank*0.11;
	SPECULAR = 0.8;
}
