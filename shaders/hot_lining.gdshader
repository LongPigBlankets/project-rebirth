shader_type spatial;
// The fire bricks inside the Process Chamber: laid in rings, brightest nearest the liquid steel, dull towards the rim.
render_mode specular_disabled;
uniform bool of_lid = false;
instance uniform float heat = 1.0;
varying vec3 at;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
void vertex() { at = VERTEX; }
void fragment() {
	// The lid is drawn about its hinge, 9.9 m behind its middle.
	vec2 flat_at = of_lid ? at.xz - vec2(0.0, 9.9) : at.xz;
	float r = length(flat_at), turn = atan(flat_at.y, flat_at.x);
	float row = of_lid ? r / .52 : at.y / .36, ring = floor(row);
	float around = of_lid ? max(1.0, floor((ring + .5) * .52 * TAU / .9)) : 60.0;
	float along = (turn / TAU + .5) * around + .5 * mod(ring, 2.0);
	float fine = clamp(fwidth(row) * 1.5, 0.0, 1.0);
	float joint = max(smoothstep(.90, .97, abs(fract(row) * 2.0 - 1.0)), smoothstep(.93, .98, abs(fract(along) * 2.0 - 1.0))) * (1.0 - fine);
	float brick = hash(vec2(ring, mod(floor(along), around)) + 3.0);
	float glow = of_lid ? 1.0 - smoothstep(.8, 7.6, r) : 1.0 - smoothstep(9.3, 14.0, at.y);
	glow *= heat * (.72 + .28 * brick) * (.7 + .5 * noise(flat_at * .9 + vec2(at.y, TIME * .15)));
	ALBEDO = mix(vec3(.17, .14, .11), vec3(.29, .25, .20), brick) * (1.0 - .6 * joint);
	ROUGHNESS = 1.0;
	EMISSION = mix(vec3(.30, .020, .002), vec3(1.0, .30, .035), smoothstep(.15, .95, glow)) * glow * (1.0 - .55 * joint);
}
