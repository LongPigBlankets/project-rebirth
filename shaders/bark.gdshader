shader_type spatial;
uniform bool birch = false;
varying vec3 local_pos;
float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) { vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
void vertex() { local_pos = VERTEX; }
void fragment() {
	float grain = noise(vec2(local_pos.x*29.0+local_pos.z*37.0,local_pos.y*1.4));
	float scars = smoothstep(0.64,0.78,noise(vec2(local_pos.x*9.0+local_pos.z*7.0,local_pos.y*24.0)));
	ALBEDO = birch ? mix(vec3(0.66,0.65,0.55),vec3(0.23,0.24,0.20),scars*0.72) : COLOR.rgb*(0.66+grain*0.42);
	ROUGHNESS = 0.94;
}
