shader_type spatial;
// Loose ground carbon on a belt. UV is metres from the middle and metres along the belt; a side branch adds 10 to the first.
render_mode specular_schlick_ggx;
uniform vec2 speed = vec2(0.0);
uniform vec3 tone = vec3(.020, .020, .022);
uniform float lumps = 0.0; // 0 fine powder, 1 broken ore, coal or slag
// Repeats every 2 m along the belt, so the bed runs on from piece to piece.
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p, float per_metre) {
	p *= per_metre;
	float turn = per_metre * 2.0;
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = mod(i.y, turn), b = mod(i.y + 1.0, turn);
	return mix(mix(hash(vec2(i.x, a)), hash(vec2(i.x + 1.0, a)), f.x), mix(hash(vec2(i.x, b)), hash(vec2(i.x + 1.0, b)), f.x), f.y);
}
float height(vec2 p) { return noise(p, 9.0) * .60 + noise(p + 3.1, 23.0) * .28 + noise(p + 7.7, 60.0) * .12; }
void fragment() {
	bool side = UV.x > 5.0;
	// glTF turns the second coordinate over.
	vec2 p = vec2(side ? UV.x - 10.0 : UV.x, 1.0 - UV.y);
	p.y = mod(p.y - TIME * (side ? speed.y : speed.x), 2.0);
	float h = height(p);
	// Fine, even powder: a little grain, and faint clods that make the movement show.
	float grain = noise(p + 5.3, 60.0) * .6 + noise(p + 1.7, 31.0) * .4;
	float clods = smoothstep(.45, .85, noise(p + 3.1, 14.0));
	ALBEDO = tone * (1.0 + 1.05 * grain * grain) + tone * .82 * clods * grain;
	ALBEDO *= mix(1.0, .55 + .9 * smoothstep(.25, .75, h), lumps);
	ROUGHNESS = .92;
	SPECULAR = .25;
	// The lumps in screen space, so no tangents are needed.
	vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX);
	vec3 r1 = cross(dy, NORMAL), r2 = cross(NORMAL, dx);
	float det = dot(dx, r1);
	vec3 slope = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2) * mix(.045, .11, lumps);
	NORMAL = normalize(abs(det) * NORMAL - slope);
}
