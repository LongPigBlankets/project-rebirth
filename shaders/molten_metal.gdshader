shader_type spatial;
// Liquid metal in an open channel: bright where it is hottest, with darker skin drifting over it.
render_mode specular_disabled;
varying vec3 at;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void vertex() { at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	// World coordinates, so the surface runs on from piece to piece.
	vec2 p = at.xz * 2.6;
	vec2 bend = vec2(noise(p * .7 + TIME * .12), noise(p * .7 + 19.0 - TIME * .10));
	float slow = noise(p + bend * 2.2 + TIME * vec2(.10, -.07));
	float skin = smoothstep(.60, .80, noise(p * 2.7 + bend * 3.0 - TIME * .06));
	vec3 hot = mix(vec3(.95, .25, .022), vec3(1.0, .50, .09), smoothstep(.25, .75, slow));
	ALBEDO = vec3(.05, .02, .01);
	ROUGHNESS = 1.0;
	EMISSION = mix(hot, vec3(.55, .075, .008), skin * .8);
}
