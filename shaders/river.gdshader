shader_type spatial;
render_mode cull_disabled;
uniform sampler2D shore_mask : filter_linear, repeat_disable;
uniform sampler2D riverbed_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float motion_time = -1.0;
varying vec3 world;
float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float waves(vec2 p,float t,float fine) {
	vec2 flow=vec2(noise(p*0.13)*0.8,-t*0.55);
	vec2 q=p+flow;
	float broad=noise(q*vec2(0.65,1.5));
	float crest=sin(q.y*5.7+sin(q.x*1.9)+broad*4.0)*0.075;
	float cross=sin(q.x*12.0+q.y*8.0+t*0.8+noise(q)*3.0)*0.028*fine;
	return broad*0.4+noise(q*vec2(2.2,4.1))*0.18+crest+cross;
}
void vertex() { world=(MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment() {
	vec2 sample_pos=world.xz;
	sample_pos.x+=sin((sample_pos.y-clamp(sample_pos.y,0.0,200.0))*0.06)*3.0;
	float depth=texture(shore_mask,(sample_pos*0.5+0.5)/101.0).r;
	if(depth<0.49) discard;
	float t=motion_time>=0.0?motion_time:TIME;
	float river=1.0-smoothstep(75.0,100.0,world.x);
	t*=mix(0.12,0.82,river);
	float fine=1.0-smoothstep(0.035,0.20,max(fwidth(world.x),fwidth(world.z)));
	vec2 p=world.xz;
	float w=waves(p,t,fine);
	float dx=waves(p+vec2(0.045,0),t,fine)-w;
	float dz=waves(p+vec2(0,0.045),t,fine)-w;
	vec3 n=normalize(vec3(-dx*2.0,1.0,-dz*2.0));
	NORMAL=normalize((VIEW_MATRIX*vec4(n,0)).xyz);
	float bank=1.0-smoothstep(0.49,0.95,depth);
	vec3 bed=texture(riverbed_color,p*0.4+vec2(dx,dz)*0.45).rgb;
	vec3 deep=vec3(0.026,0.105,0.13);
	vec3 shallow=bed*vec3(0.68,0.83,0.69)+vec3(0.025,0.07,0.065);
	float caustic=pow(max(0.0,sin(p.x*8.1+w*5.0+t)*sin(p.y*7.2-w*4.0-t)),8.0)*fine;
	ALBEDO=mix(deep,shallow,bank*0.90)+(w-0.2)*0.023;
	ALBEDO+=vec3(0.15,0.19,0.12)*caustic*bank*0.45;
	float contact=(1.0-smoothstep(0.50,0.60,depth))*smoothstep(0.56,0.78,noise(p*3.0+vec2(0,-t)));
	ALBEDO=mix(ALBEDO,vec3(0.36,0.43,0.39),contact*0.32);
	METALLIC=0.12;
	ROUGHNESS=0.14+bank*0.15+(1.0-fine)*0.06;
	SPECULAR=0.85;
}
