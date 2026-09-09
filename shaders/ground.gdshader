shader_type spatial;
varying vec3 world;
float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
void vertex() { world = (MODEL_MATRIX*vec4(VERTEX,1.0)).xyz; }
void fragment() {
	float broad = noise(world.xz*0.10)*0.6+noise(world.xz*0.32)*0.4;
	float detail_fade = 1.0-smoothstep(0.1,0.5,max(fwidth(world.x),fwidth(world.z)));
	float grain = mix(0.5,noise(world.xz*5.3),detail_fade);
	float stone = noise(world.xz*1.8);
	vec3 grass = mix(vec3(0.24,0.29,0.105),vec3(0.39,0.43,0.21),broad);
	grass = mix(grass,vec3(0.40,0.35,0.23),smoothstep(0.57,0.74,broad)*0.65);
	vec3 gravel = mix(vec3(0.25,0.235,0.19),vec3(0.47,0.44,0.34),stone);
	float shore = COLOR.r;
	ALBEDO = mix(grass,gravel,smoothstep(0.01,0.32,shore))*(0.88+grain*0.20);
	ALBEDO = mix(ALBEDO,vec3(0.17,0.19,0.13),smoothstep(0.48,0.85,shore)*0.6);
	ALBEDO = mix(ALBEDO,gravel,smoothstep(1.0,7.0,world.y)*0.65);
	ROUGHNESS = 0.94;
}
