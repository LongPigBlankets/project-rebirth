shader_type spatial;
render_mode cull_disabled;
// A hall (scripts/enclosure_builder.gd) in one material. A face's vertex colour names its
// surface in the alpha (the builder's ids below) and tints it in the rgb (a port
// opening's band, sRGB); its UV runs in metres along it. Colours follow the style tokens
// (data/catalog/style_tokens.json): Shared_Brick and Shared_Concrete, the Metallurgy paint
// on the steel frame, safety yellow on the door jambs; the sheet is a plain grey plate
// (the two-tone rule: brick below the waist, plain plate above), the roof darker than
// Shared_Roof so a hall's roof does not glare over the meadow.
// - Brick: running bond, each brick a little different, in a pale mortar.
// - Cladding, roof and liner: box-profile steel sheet, a trapezoidal rib every 0.2 m
//   (upright on the walls, down the slope on the roof), weathered in long streaks.
// - Louvres: the ridge vent's slats, dark between.
// The ribs' and slats' shading is averaged over each pixel (the profile's rise across the
// pixel), so they fade evenly into the sheet's mean shade with distance.
// Cut away (enclosure_view.gd), nothing above cut_height is drawn, and where the cut
// opens a wall its inside shows dark, as a section through it.
instance uniform float cut_height = 10000.0;
uniform vec3 paint : source_color = vec3(0.212, 0.278, 0.353);
varying vec3 world;
// Default lighting, with the clouds' shadows on the sun (sunlight.gdshaderinc).
#include "res://shaders/sunlight.gdshaderinc"

const int BRICK = 0;
const int CLADDING = 1;
const int STEEL = 2;
const int SHUTTER = 3;
const int LOUVRE = 4;
const int BAND = 5;
const int DARK = 6;
const int ROOF = 7;
const int CONCRETE = 8;
const int INNER = 9;
const int HAZARD = 10;

float hash(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	sun_clouds = cloud_transmittance(world);
}

// Box-profile sheet: how high the sheet stands (metres) a distance u across its ribs.
// Every 0.2 m a rib 35 mm deep (20 mm flanks, a 30 mm crest), and a shallow stiffener in
// each pan.
float box_profile(float u) {
	float t = fract(u / 0.2) * 0.2;
	float rib = clamp(t / 0.02, 0.0, 1.0) * clamp((0.07 - t) / 0.02, 0.0, 1.0) * 0.035;
	float stiffener = clamp(1.0 - abs(t - 0.135) / 0.012, 0.0, 1.0) * 0.004;
	return rib + stiffener;
}

// A louvre: slats 0.11 m apart, each tilted out and down, and how far down a slat a
// point lies (the dark gap under each).
float louvre_profile(float v) {
	float t = fract(v / 0.11);
	return t * 0.06;
}

// How much of 0..t lies on a yellow stripe (half of each unit).
float stripes(float t) {
	return floor(t) * 0.5 + min(fract(t), 0.5);
}

// A profile's mean slope across a pixel `w` metres wide: its rise from one side to the
// other over the width.
float mean_slope(float u, float w, float depth) {
	float h = max(w, 0.002);
	return depth * (box_profile(u + h * 0.5) - box_profile(u - h * 0.5)) / h;
}

// The normal of a surface whose height rises by slope.x per metre of u and slope.y per
// metre of v (u and v in metres along it), from the screen-space change of position and
// UV (a cotangent frame, so nothing depends on the mesh's tangents).
vec3 bump(vec3 n, vec3 p, vec2 uv, vec2 slope) {
	vec3 dp1 = dFdx(p);
	vec3 dp2 = dFdy(p);
	vec2 duv1 = dFdx(uv);
	vec2 duv2 = dFdy(uv);
	vec3 dp2perp = cross(dp2, n);
	vec3 dp1perp = cross(n, dp1);
	vec3 t = dp2perp * duv1.x + dp1perp * duv2.x;
	vec3 b = dp2perp * duv1.y + dp1perp * duv2.y;
	float scale = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-20));
	return normalize(n - (t * slope.x + b * slope.y) * scale);
}

void fragment() {
	if (world.y > cut_height) discard;
	int id = int(COLOR.a * 16.0);
	vec2 uv = UV;
	vec2 w = fwidth(uv);
	vec3 color = vec3(0.2);
	float rough = 0.85;
	float metal = 0.0;
	float spec = 0.5;
	vec2 slope = vec2(0.0);
	// Long, faint streaks where rain runs down a wall, and blotches.
	float streaks = noise(vec2(uv.x * 1.7, uv.y * 0.11)) * 0.6 + noise(vec2(uv.x * 7.0, uv.y * 0.4)) * 0.4;
	float blotch = noise(world.xz * 0.35 + world.y * 0.2);
	bool outdoors = true;
	if (id == BRICK) {
		vec2 b = vec2(uv.x / 0.225, uv.y / 0.075);
		float row = floor(b.y);
		b.x += mod(row, 2.0) * 0.5;
		vec2 cell = floor(b);
		vec2 f = fract(b);
		float edge = min(min(f.x, 1.0 - f.x) * 0.225, min(f.y, 1.0 - f.y) * 0.075);
		float pixel = max(w.x, w.y);
		float mortar = 1.0 - smoothstep(0.005 - pixel * 0.5, 0.005 + pixel * 0.5, edge);
		float shade = hash(cell + vec2(17.0, 3.0));
		vec3 fired = vec3(0.23, 0.115, 0.065) * (0.72 + 0.55 * shade);
		fired = mix(fired, vec3(0.115, 0.06, 0.05), step(0.88, hash(cell)) * 0.7);
		// Beyond a few pixels a brick, the mortar is a share of the colour, not lines.
		float far = smoothstep(0.012, 0.03, pixel);
		fired = mix(fired, vec3(0.2, 0.105, 0.062), far);
		mortar = mix(mortar, 0.15, far);
		color = mix(fired, vec3(0.3, 0.285, 0.26), mortar);
		color *= 0.88 + 0.24 * blotch;
		rough = 0.9;
		spec = 0.35;
	} else if (id == CLADDING || id == ROOF || id == INNER) {
		float depth = id == INNER ? 0.5 : 1.0;
		slope.x = mean_slope(uv.x, w.x, depth);
		if (id == ROOF) {
			color = vec3(0.085, 0.095, 0.09) * (0.82 + 0.3 * blotch);
			// Weathered unevenly, in broad patches down the slope.
			color *= 0.9 + 0.15 * noise(vec2(uv.x * 0.6, uv.y * 0.8));
			rough = 0.78;
			metal = 0.1;
			spec = 0.35;
		} else if (id == CLADDING) {
			color = vec3(0.115, 0.125, 0.12) * (0.86 + 0.2 * streaks) * (0.92 + 0.12 * blotch);
			rough = 0.6;
			spec = 0.4;
		} else {
			color = vec3(0.34, 0.345, 0.34) * (0.92 + 0.1 * blotch);
			rough = 0.6;
			outdoors = false;
		}
		// Each rib's crest catches a little more wear than the pans.
		float crest = smoothstep(0.03, 0.035, box_profile(uv.x)) * (1.0 - smoothstep(0.01, 0.03, w.x));
		color *= 1.0 + crest * 0.08;
	} else if (id == STEEL) {
		color = paint * (0.9 + 0.15 * blotch);
		rough = 0.5;
	} else if (id == HAZARD) {
		// Diagonal stripes 0.1 m wide, averaged over the pixel.
		float t = (uv.x + uv.y) / 0.2;
		float wide = max(fwidth(t), 1e-4);
		float yellow = (stripes(t + wide * 0.5) - stripes(t - wide * 0.5)) / wide;
		color = mix(vec3(0.02, 0.02, 0.022), vec3(0.9, 0.42, 0.0) * 0.85, yellow);
		rough = 0.5;
	} else if (id == SHUTTER) {
		color = vec3(0.21, 0.22, 0.22) * (0.9 + 0.15 * blotch);
		rough = 0.45;
		metal = 0.5;
	} else if (id == LOUVRE) {
		float h = max(w.y, 0.002);
		slope.y = (louvre_profile(uv.y + h * 0.5) - louvre_profile(uv.y - h * 0.5)) / h;
		float t = fract(uv.y / 0.11);
		float gap = 1.0 - smoothstep(0.0, 0.3, t);
		gap = mix(gap, 0.3, smoothstep(0.02, 0.06, w.y));
		color = mix(vec3(0.17, 0.18, 0.18), vec3(0.012), gap);
		rough = 0.6;
		metal = 0.3;
	} else if (id == BAND) {
		color = pow(COLOR.rgb, vec3(2.2));
		rough = 0.5;
	} else if (id == DARK) {
		color = vec3(0.03, 0.03, 0.03);
		rough = 0.95;
		spec = 0.2;
		outdoors = false;
	} else if (id == CONCRETE) {
		// A works floor: worn concrete, darker where soot and scale have settled.
		color = vec3(0.14, 0.135, 0.12) * (0.75 + 0.4 * noise(world.xz * 0.6) + 0.12 * noise(world.xz * 9.0));
		color = mix(color, vec3(0.045, 0.043, 0.04), smoothstep(0.55, 0.85, noise(world.xz * 0.22 + 7.0)) * 0.55);
		// Saw-cut joints every 4 m.
		vec2 joint = abs(fract(world.xz / 4.0 + 0.5) - 0.5) * 4.0;
		float cutline = 1.0 - smoothstep(0.004, 0.012 + fwidth(world.x), min(joint.x, joint.y));
		color *= 1.0 - cutline * 0.45;
		rough = 0.88;
		spec = 0.3;
		outdoors = false;
	}
	// Rain wets what stands outside: darker and glossier.
	if (outdoors) {
		color *= 1.0 - rain_wetness * 0.3;
		rough = mix(rough, rough * 0.45, rain_wetness);
	}
	// The cut opens the wall: its inside reads as a dark section.
	if (!FRONT_FACING && cut_height < 5000.0) {
		color = vec3(0.045, 0.04, 0.038);
		rough = 1.0;
		spec = 0.1;
		slope = vec2(0.0);
	}
	if (abs(slope.x) + abs(slope.y) > 0.0) NORMAL = bump(NORMAL, VERTEX, uv, slope);
	ALBEDO = color;
	ROUGHNESS = rough;
	METALLIC = metal;
	SPECULAR = spec;
	sun_specular = spec;
}
