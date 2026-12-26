shader_type spatial;
// Loose goods falling out of a sleeve: tumbling lumps with gaps between them, two layers deep.
render_mode cull_disabled, specular_schlick_ggx;
uniform vec4 tone : source_color = vec4(.17, .17, .18, 1.0);
instance uniform float clock = 0.0;
varying float tall;
void vertex() { tall = length(MODEL_MATRIX[1].xyz); }
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
// How far inside a lump this point is, and that lump's shade.
vec2 lumps(vec2 p, float seed) {
	vec2 cell = floor(p), at = fract(p) - .5;
	cell.x = mod(cell.x, 9.0);
	vec2 off = vec2(hash(cell + seed), hash(cell + seed + 7.3)) * .5 - .25;
	float turn = hash(cell + seed + 3.7) * 6.283;
	at = mat2(vec2(cos(turn), sin(turn)), vec2(-sin(turn), cos(turn))) * (at - off);
	// A chipped square, not a ball.
	float edge = max(max(abs(at.x), abs(at.y) * 1.25), (abs(at.x) + abs(at.y)) * .72);
	return vec2(.25 + .22 * hash(cell + seed + 1.9) - edge, hash(cell + seed + 5.1));
}
void fragment() {
	// glTF turns the second coordinate over; both faces fall the same way.
	vec2 p = vec2(UV.x * 9.0, (1.0 - UV.y) * tall * 8.0);
	vec2 a = lumps(vec2(p.x, p.y - mod(clock * 26.0, 512.0)), 0.0);
	vec2 b = lumps(vec2(p.x + .5, p.y * .8 - mod(clock * 21.0, 512.0)), 40.0);
	vec2 c = a.x > 0.0 ? a : b;
	if (c.x <= 0.0) discard;
	ALBEDO = tone.rgb * (.55 + .9 * c.y);
	ROUGHNESS = .8;
	SPECULAR = .3;
}
