shader_type spatial;
// Water at the Cooling Station: the bath's surface, the sprays and the spouts. It moves with the recipe's progress, never with TIME.
render_mode cull_disabled, shadows_disabled;
uniform int kind = 0; // 0 the bath, 1 sprays, 2 spouts, 3 a Coolant Tank's still water, 4 steam over the stack
instance uniform float phase = 0.0;
instance uniform float busy = 1.0;
varying vec3 at;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void vertex() { at = VERTEX; }
void fragment() {
	if (kind == 4) {
		// It rises as the ingots move, spreads, and is gone at the top and the sides.
		float high = 1.0 - UV.y;
		float puff = noise(vec2(UV.x * 3.0 + 1.3 * high, high * 3.4 - phase * 1.5)) * .6 + noise(vec2(UV.x * 7.0, high * 8.0 - phase * 3.0)) * .4;
		float side = smoothstep(0.0, .45, UV.x) * smoothstep(1.0, .55, UV.x);
		ALBEDO = vec3(.80, .83, .84); ROUGHNESS = 1.0; SPECULAR = 0.0; EMISSION = vec3(.05);
		ALPHA = busy * side * smoothstep(0.0, .06, high) * (1.0 - smoothstep(.15, .95, high)) * smoothstep(.25, .75, puff) * .6;
	} else if (kind == 3) {
		float wave = noise(at.xz * 1.7) + .5 * noise(at.zx * 4.3);
		ALBEDO = vec3(.006, .021, .024) * (.35 + .9 * wave);
		ROUGHNESS = .10; SPECULAR = .5; ALPHA = .88;
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((noise(at.xz * 2.6) - .5) * .12, 0.0, (noise(at.zx * 3.1) - .5) * .12, 0.0)).xyz);
	} else if (kind == 0) {
		float foam = 0.0;
		for (int i = -1; i < 2; i++) { float d = distance(at.xz, vec2(-4.37 + 1.05 * float(i), -4.0)); foam += smoothstep(.62, .06, d + .34 * noise(at.xz * 9.0 + phase * 2.0)) * (.5 + .5 * noise(at.zx * 14.0 - phase * 3.0)); }
		float wave = noise(at.xz * 2.3 + vec2(phase * .5, 0.0)) + .5 * noise(at.zx * 5.1 - vec2(phase * .7, 0.0));
		ALBEDO = mix(vec3(.007, .020, .020) * (.6 + .6 * wave), vec3(.62, .72, .72), clamp(foam * busy, 0.0, .85));
		ROUGHNESS = .12; SPECULAR = .5; ALPHA = mix(.66, .90, clamp(foam * busy, 0.0, 1.0));
		NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4((noise(at.xz * 3.1 + phase) - .5) * .16, 0.0, (noise(at.zx * 3.7 - phase) - .5) * .16, 0.0)).xyz);
	} else {
		float near = kind == 1 ? 1.0 - smoothstep(55.0, 95.0, length(VERTEX)) : 1.0;
		float streak = noise(vec2(UV.x * (kind == 1 ? 34.0 : 9.0), UV.y * 5.0 - phase * 4.0));
		ALBEDO = vec3(.80, .87, .89); ROUGHNESS = .9; SPECULAR = .1; EMISSION = vec3(.10, .115, .12);
		ALPHA = (kind == 1 ? mix(.50, .05, UV.y) * (.15 + 1.1 * streak * streak) : .45 + .4 * streak) * near;
	}
}
