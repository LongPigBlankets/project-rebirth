shader_type spatial;
// A bed of burning coal: bright between the lumps and near the grate, dull red and dark above, flickering slowly.
// Surfaces coloured pure red are the brick lining around it, lit yellow near the bed; the red says how hot.
render_mode specular_disabled;
varying vec3 at;
float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float noise(vec3 p) {
	vec3 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
varying vec4 heat;
void vertex() { at = VERTEX; heat = COLOR; }
void fragment() {
	float lumps = noise(at * 7.0) * .65 + noise(at * 15.0) * .35;
	float flicker = .8 + .4 * noise(vec3(at.x * .8, at.y * .8 - TIME * .5, at.z * .8 + TIME * .2));
	float glow = clamp((1.15 - .42 * at.y) * flicker * smoothstep(.22, .78, lumps) * 1.25, 0.0, 1.0);
	if (heat.r > heat.g * 3.0 + .04) {
		vec2 course = UV * vec2(16.0, 40.0);
		course.x += .5 * mod(floor(course.y), 2.0);
		vec2 edge = min(fract(course), 1.0 - fract(course)) * vec2(2.0, 1.0);
		float hot = heat.r * (.86 + .22 * flicker) * (.80 + .3 * hash(vec3(floor(course), 1.0)));
		ALBEDO = vec3(.16, .07, .04);
		ROUGHNESS = 1.0;
		EMISSION = mix(vec3(.10, .008, .0), mix(vec3(.85, .16, .015), vec3(1.25, .66, .13), smoothstep(.45, 1.0, hot)), smoothstep(.0, .6, hot)) * mix(.45, 1.0, smoothstep(.0, .12, min(edge.x, edge.y)));
	} else {
	ALBEDO = vec3(.035, .03, .028);
	ROUGHNESS = 1.0;
	EMISSION = mix(vec3(.22, .012, .001), vec3(1.0, .30, .035), smoothstep(.15, .9, glow)) * (.12 + glow);
	}
}
