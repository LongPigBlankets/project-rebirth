shader_type spatial;
// Laid over a module that nobody has repaired yet: rust runs, grime and moss.
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley;
varying vec3 at;
varying vec3 up;

float hash(vec3 p) {
	p = fract(p*vec3(.1031, .1030, .0973));
	p += dot(p, p.yxz+33.33);
	return fract((p.x+p.y)*p.z);
}

float noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f*f*(3.-2.*f);
	return mix(mix(mix(hash(i), hash(i+vec3(1,0,0)), f.x), mix(hash(i+vec3(0,1,0)), hash(i+vec3(1,1,0)), f.x), f.y),
		mix(mix(hash(i+vec3(0,0,1)), hash(i+vec3(1,0,1)), f.x), mix(hash(i+vec3(0,1,1)), hash(i+vec3(1,1,1)), f.x), f.y), f.z);
}

void vertex() {
	at = (MODEL_MATRIX*vec4(VERTEX, 1.)).xyz;
	up = normalize(mat3(MODEL_MATRIX)*NORMAL);
}

void fragment() {
	float broad = noise(at*.62);
	float streak = noise(at*vec3(5.1, .7, 5.1));
	float grain = noise(at*13.);
	float rust = smoothstep(.40, .64, broad*.55+streak*.36+grain*.12);
	float moss = smoothstep(.35, .8, up.y)*smoothstep(.46, .66, noise(at*1.3+17.)*.75+grain*.25);
	vec3 stain = mix(vec3(.19, .085, .04), vec3(.36, .165, .065), grain);
	ALBEDO = mix(stain, vec3(.085, .125, .04)*(.7+.6*grain), moss);
	ROUGHNESS = .96;
	SPECULAR = .1;
	ALPHA = clamp(max(.22+rust*.62, moss*.9), 0., .9);
}
