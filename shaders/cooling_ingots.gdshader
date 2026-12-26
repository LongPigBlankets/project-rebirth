shader_type spatial;
// The ingots on the Cooling Station, laid along their way in the vertex stage: rollers with a bend, a slide, the bath, the climb out.
// The same way is written in scripts/cooling_ubend_model.gd and tools/blender/cooling_ubend_builder.py: keep them alike.
render_mode specular_schlick_ggx;
instance uniform float turn = 0.0;   // Rows that have come in, kept between 0 and 2.
instance uniform float filled = 0.0; // Rows that have come in since the station was built, up to 400.
instance uniform float seed = 0.0;
instance uniform float warm = 1.0;
const float PITCH = .455, EAST = 2.0, WEST = -.9, BEND = -7.5, IN_Z = .80, END_Z = 1.65, END_Y = 8.4, BX = -4.37;
const float L1 = 18.5, L2 = 4.5553093, L3 = 15.9;
varying float heat;
varying float wet;
varying float id;
varying vec3 grain;
varying vec3 at;
varying vec3 up;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float slide(float x) { return x > -1.98 ? END_Z : x > -2.80 ? END_Z + .62 * (x + 1.98) : max(.42, 1.1416 + (x + 2.80) * 2.4); }
float bed(float y) { return y > -1.6 ? .42 : y > -6.1 ? .42 + .96 * (-1.6 - y) / 4.5 : 1.38 - .58 * (-6.1 - y) / 4.9; }
void vertex() {
	float j = INSTANCE_CUSTOM.x, k = INSTANCE_CUSTOM.y, age = turn + j - 1.0;
	bool lead = mod(j, 2.0) > .5;
	vec3 v = vec3(VERTEX.x, -VERTEX.z, VERTEX.y); // Blender's axes: long side, way of travel, up.
	vec3 n = vec3(NORMAL.x, -NORMAL.z, NORMAL.y), p = v;
	float s = age * PITCH, whole = L1 + L2 + L3, last = whole / PITCH;
	id = mod(seed + 1.0 - j + 1024.0, 1024.0) * 2.0 + k; grain = VERTEX; wet = 0.0;
	if (s < whole) {
		heat = mix(.78, .11, pow(clamp(s / whole, 0.0, 1.0), .85)); // As hot as the casting wheel hands them over.
		vec2 c = vec2(EAST, 11.0 - s); float h = -PI / 2.0, z = IN_Z, slope = 0.0;
		if (s > L1 + L2) { c = vec2(WEST, BEND + s - L1 - L2); h = PI / 2.0; slope = (END_Z - IN_Z) / L3; z += slope * (s - L1 - L2); }
		else if (s > L1) { float r = (EAST - WEST) / 2.0, a = -(s - L1) / r; c = vec2((EAST + WEST) / 2.0 + r * cos(a), BEND + r * sin(a)); h = a - PI / 2.0; }
		vec2 across = vec2(sin(h), -cos(h)), along = vec2(cos(h), sin(h));
		p = vec3(c + across * (k * .47 + v.x) + along * v.y, z + slope * v.y + v.z);
		n = vec3(across * n.x + along * n.y, n.z);
	} else {
		float t = clamp(age - last, 0.0, 1.0), u = smoothstep(.05, .75, t), b = (age - last - (lead ? 2.0 : 1.0)) / 2.0;
		float x = mix(WEST, BX + (lead ? -.81 : .81), u) + k * mix(.47, .405, u);
		float y = END_Y - .5 * (b < 0.0 ? 0.0 : floor(b) + smoothstep(0.0, .3, fract(b)));
		float tilt = (slide(x + .3) - slide(x - .3)) / .6 * step(u, .999), rise = (bed(y - .1) - bed(y + .1)) / .2;
		float z = u < .999 ? slide(x) : bed(y);
		p = vec3(x + v.x, y + v.y, z + tilt * v.x - rise * v.y + v.z);
		heat = max(0.0, mix(.11, 0.0, (age - last) / 16.0)); wet = smoothstep(2.0, -1.0, y) * smoothstep(-11.0, -4.0, y);
		if (u < 1.0) wet = 0.0;
	}
	heat *= warm;
	if (age < 0.0 || age > filled) p = vec3(0.0, 0.0, -1.0); // Not come in yet, or none so old.
	VERTEX = vec3(p.x, p.z, -p.y); NORMAL = vec3(n.x, n.z, -n.y); at = VERTEX; up = MODEL_NORMAL_MATRIX * NORMAL;
}
void fragment() {
	if (abs(at.z) > 11.0) discard; // The next module shows the rest.
	float one = hash(vec2(id, 3.0)), t = clamp(heat * (1.0 + .20 * (one - .5)) - .05 * noise(grain.xz * 5.0 + one * 9.0) * step(.001, heat), 0.0, 1.0);
	vec3 glow = mix(vec3(.10, .006, .001), vec3(.62, .055, .005), smoothstep(.0, .30, t));
	glow = mix(glow, vec3(1.0, .20, .018), smoothstep(.30, .58, t));
	glow = mix(glow, vec3(1.0, .42, .05), smoothstep(.58, .92, t));
	float skin = smoothstep(.50, .80, noise(grain.xz * 16.0 + one * 19.0));
	float cold = smoothstep(.10, .0, heat);
	ALBEDO = mix(vec3(.07, .035, .02), vec3(.040, .043, .050) * (.7 + .6 * one) * (1.0 - .25 * skin), cold);
	ROUGHNESS = mix(1.0, mix(.62, .28, wet), cold);
	METALLIC = .35 * cold;
	EMISSION = glow * (1.0 - .30 * skin) * mix(.42, 1.0, smoothstep(-.2, .8, normalize(up).y)) * smoothstep(.0, .08, t);
}
