shader_type spatial;
// Steel that has just been cast: white-yellow when poured, then yellow, orange and dull red. The mesh lies along +X from the inner end.
render_mode specular_disabled;
instance uniform float heat = 1.0;
instance uniform float reach = 100.0; // Nothing is drawn beyond this X: a mould still filling, or ingots that have left the plot.
varying vec3 at;
varying vec3 up;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void vertex() { at = VERTEX; up = MODEL_NORMAL_MATRIX * NORMAL; }
void fragment() {
	if (at.x > reach) discard;
	float ingot = hash(vec2(floor((at.x - 2.92) / .455), step(0.0, at.z)));
	float t = clamp(heat + .07 * (ingot - .5) - .10 * noise(at.xz * 7.0) * (1.0 - heat), 0.0, 1.0);
	vec3 glow = mix(vec3(.10, .006, .001), vec3(.62, .055, .005), smoothstep(.0, .30, t));
	glow = mix(glow, vec3(1.0, .20, .018), smoothstep(.30, .58, t));
	glow = mix(glow, vec3(1.0, .42, .05), smoothstep(.58, .92, t));
	glow = mix(glow, vec3(1.25, .92, .42), smoothstep(.90, 1.0, t));
	float skin = smoothstep(.55, .85, noise(at.xz * 16.0 + ingot * 9.0)) * smoothstep(1.0, .6, t);
	ALBEDO = vec3(.07, .035, .02);
	ROUGHNESS = 1.0;
	EMISSION = glow * (1.0 - .45 * skin) * mix(.62, 1.0, smoothstep(-.2, .8, normalize(up).y));
}
