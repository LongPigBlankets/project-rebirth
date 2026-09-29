shader_type spatial;
// Review water: a transparent volume over the real riverbed instead of an opaque,
// painted surface. Everything below the surface comes from the rendered scene
// (depth + colour), so the bed, rocks, shadows and banks show through and are
// tinted by the water actually above them. Runs on Compatibility and Forward+.
// Scene ambient is excluded: the shader adds its own sky reflection, and the renderers
// disagree on ambient (Forward+ lights the water body with the full sky, Compatibility
// barely at all), which made the same water milky on Forward+.
render_mode depth_draw_opaque, cull_back, ambient_light_disabled;

// Existing inputs, bound by terrain_layer.gd and river_details.gd.
uniform sampler2D shore_mask : filter_linear, repeat_disable;
uniform sampler2D flow_map : filter_linear, repeat_disable;
// River centrelines x (metres) per 2 m row over z -160...360 m, from terrain_layer.gd:
// red the floodplain river, green the western river.
uniform sampler2D channel_centre : filter_linear, repeat_disable;
uniform float motion_time = -1.0;
uniform float interaction_strength : hint_range(0.0, 1.0) = 1.0;
// Water field (scripts/water_field.gd): surface, depth and current per 2 m cell over the
// whole landscape, plus turbulence, sediment, pollutant and wet memory.
uniform sampler2D field_a : filter_linear, repeat_disable;
uniform sampler2D field_b : filter_linear, repeat_disable;
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
// The detailed rapid (rapid_detail.gd): a quarter-metre surface over one patch, with
// height (m), aeration and current (m/s, x and z). A zero-width rect means none.
uniform sampler2D water_detail : filter_linear, repeat_disable;
uniform vec4 detail_rect = vec4(0.0);
uniform vec2 detail_texels = vec2(1.0);

// Baked by tools/bake_water_textures.py.
uniform sampler2D water_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D water_foam : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D water_caustics : filter_linear_mipmap, repeat_enable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear, repeat_disable;

// Optics, per metre of water. Red is absorbed first; silt scatters grey-green.
uniform vec3 absorption = vec3(0.42, 0.13, 0.18);
uniform vec3 scattering = vec3(0.22, 0.24, 0.23);
uniform vec3 scatter_albedo = vec3(0.085, 0.152, 0.138);
uniform vec3 pond_scatter_albedo = vec3(0.060, 0.135, 0.098);
// Suspended-silt plumes stretched along the current, plus murkier water near banks.
uniform float streak_strength : hint_range(0.0, 1.0) = 0.0;
uniform vec3 streak_albedo = vec3(0.21, 0.20, 0.17);
uniform float refraction = 0.024;
uniform float caustic_strength = 1.6;
// Sky, bound from the lighting controller so reflections follow the day.
uniform vec3 sky_zenith : source_color = vec3(0.47, 0.61, 0.69);
uniform vec3 sky_horizon : source_color = vec3(0.81, 0.84, 0.84);
uniform float sky_energy = 1.0;
// The procedural sky is tuned as ambient fill; a real sky is brighter than lit ground.
uniform float reflection_boost = 1.9;
// Share of the sky's light that reaches the water body and foam.
uniform float sky_fill = 0.15;
uniform float cloud_amount : hint_range(0.0, 1.0) = 0.4;
uniform float sun_visibility = 1.0;
// Surface and quality knobs (quality tiers lower these).
uniform float ripple_strength = 0.26;
uniform float current_speed = 0.8; // metres per second at flow-map speed 1
uniform float foam_strength = 1.0;
uniform vec3 foam_color = vec3(0.60, 0.65, 0.63);
uniform int ssr_steps : hint_range(0, 48) = 28;
uniform float ssr_strength : hint_range(0.0, 1.0) = 1.0;
// 0 final, 1 volume, 2 bed through water, 3 reflection, 4 reflection-hit confidence, 5 water column (m)
uniform int debug_view = 0;

varying vec3 world;
// The clouds' shadows on the sun (clouds.gdshaderinc).
#include "res://shaders/clouds.gdshaderinc"
varying float water_clouds;

// Filtered water fraction at 2 m tile corners from world -160 m (terrain_layer.gd).
vec2 shore_uv(vec2 p) { return ((p + 160.0) * 0.5 + 0.5) / 261.0; }
vec2 field_uv(vec2 p) { return (p - field_rect.xy) / field_rect.zw; }
vec2 detail_uv(vec2 p) { return ((p - detail_rect.xy) / 0.25 + 0.5) / detail_texels; }
// None at the patch's edge and all of it 1.5 m in, so the patch meets the field's
// surface exactly where the main water mesh stops (rapid_detail.gd weight()).
float detail_weight(vec2 p) {
	if (detail_rect.z <= 0.0) return 0.0;
	vec2 inside = min(p - detail_rect.xy, detail_rect.xy + detail_rect.zw - p);
	return smoothstep(0.0, 1.5, min(inside.x, inside.y));
}

float hash(vec2 p) { vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
	float v = 0.0, a = 0.5;
	for (int i = 0; i < 5; i++) { v += a * noise(p); p = p * 2.03 + vec2(17.1, 3.7); a *= 0.5; }
	return v;
}

vec3 view_from_depth(vec2 uv, float d, mat4 inv_proj) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(uv, d) * 2.0 - 1.0;
#else
	vec3 ndc = vec3(uv * 2.0 - 1.0, d);
#endif
	vec4 v = inv_proj * vec4(ndc, 1.0);
	return v.xyz / v.w;
}

vec3 sky_color(vec3 dir, float t) {
	// Matches ProceduralSkyMaterial's gradient (sky_curve 0.15), plus soft fair-weather
	// clouds that exist only in reflections: the strategy camera never sees the sky.
	float c = asin(clamp(dir.y, 0.0, 1.0)) / 1.5707963;
	vec3 sky = mix(sky_horizon, sky_zenith, clamp(1.0 - pow(1.0 - c, 1.0 / 0.15), 0.0, 1.0)) * sky_energy;
	if (cloud_amount > 0.0 && dir.y > 0.03) {
		vec2 plane = dir.xz / dir.y * 0.0022 + vec2(t * 0.0021, t * 0.0009);
		float cover = fbm(plane * 3.0);
		float cloud = smoothstep(0.62 - cloud_amount * 0.22, 0.86, cover) * smoothstep(0.03, 0.3, dir.y);
		vec3 lit = mix(sky_horizon * 1.12, vec3(dot(sky_horizon, vec3(0.3333))) * 1.18, 0.5) * sky_energy;
		sky = mix(sky, lit, cloud * 0.8);
	}
	return sky;
}

vec2 ripple(vec2 uv) { return texture(water_normal, uv).rg * 2.0 - 1.0; }

vec4 trace_reflection(vec3 origin, vec3 dir, mat4 proj, mat4 inv_proj, int steps) {
	float t = 0.12;
	float previous = 0.0;
	for (int i = 0; i < 48; i++) {
		if (i >= steps) break;
		vec3 pos = origin + dir * t;
		vec4 clip = proj * vec4(pos, 1.0);
		if (clip.w <= 0.0) break;
		vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
		if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) break;
		vec3 scene = view_from_depth(uv, texture(depth_tex, uv).r, inv_proj);
		float behind = scene.z - pos.z;
		if (behind > 0.0 && behind < 0.5 + t * 0.12) {
			float lo = previous, hi = t;
			for (int j = 0; j < 5; j++) {
				float mid = (lo + hi) * 0.5;
				vec4 mc = proj * vec4(origin + dir * mid, 1.0);
				vec2 muv = mc.xy / mc.w * 0.5 + 0.5;
				vec3 ms = view_from_depth(muv, texture(depth_tex, muv).r, inv_proj);
				if (ms.z - (origin + dir * mid).z > 0.0) hi = mid; else lo = mid;
			}
			vec4 hc = proj * vec4(origin + dir * hi, 1.0);
			vec2 huv = hc.xy / hc.w * 0.5 + 0.5;
			vec2 edge = smoothstep(vec2(0.0), vec2(0.07), huv) * smoothstep(vec2(0.0), vec2(0.07), 1.0 - huv);
			float fade = edge.x * edge.y * (1.0 - smoothstep(30.0, 60.0, hi));
			return vec4(textureLod(screen_tex, huv, 0.0).rgb, fade);
		}
		previous = t;
		t *= 1.27;
	}
	return vec4(0.0);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	water_clouds = cloud_transmittance(world);
	// The surface follows the water field, so a changing level needs no new mesh.
	float level = textureLod(field_a, field_uv(world.xz), 0.0).r;
	float detail = detail_weight(world.xz);
	if (level > -500.0 && detail > 0.0) level = mix(level, textureLod(water_detail, detail_uv(world.xz), 0.0).r, detail);
	if (level > -500.0) { VERTEX.y += level - world.y; world.y = level; }
}

void fragment() {
	if (texture(shore_mask, shore_uv(world.xz)).r < 0.42) discard;
	float t = motion_time >= 0.0 ? motion_time : TIME;
	float river = 1.0 - smoothstep(75.0, 100.0, world.x);
	vec2 p = world.xz;
	float camera_distance = distance(CAMERA_POSITION_WORLD, world);

	// Current from the water field everywhere, refined near the camera by the baked
	// obstacle-aware flow map (river_details.gd). Speeds are in flow-map units.
	float interaction = interaction_strength * (1.0 - smoothstep(95.0, 180.0, camera_distance));
	if (p.x < 0.0 || p.x > 200.0 || p.y < 0.0 || p.y > 200.0) interaction = 0.0;
	vec4 cell = texture(field_a, field_uv(p));
	vec2 cell_current = cell.zw / 0.8;
	float cell_speed = length(cell_current);
	vec4 field = vec4(cell_speed > 0.001 ? cell_current / cell_speed * 0.5 + 0.5 : vec2(0.5, 1.0), cell_speed, texture(field_b, field_uv(p)).r);
	vec4 local = field;
	if (interaction > 0.0) local = texture(flow_map, p / 200.0);
	vec2 direction = normalize(mix(field.rg * 2.0 - 1.0, local.rg * 2.0 - 1.0, interaction) + vec2(0.0001));
	float speed = mix(field.b, local.b, interaction);
	float turbulence = mix(field.a, local.a, interaction);
	// On the detailed rapid, its own current, aeration and surface slope take over.
	float detail = detail_weight(p);
	float detail_aeration = 0.0;
	vec2 detail_slope = vec2(0.0);
	if (detail > 0.0) {
		vec4 d = texture(water_detail, detail_uv(p));
		float d_speed = length(d.zw);
		direction = normalize(mix(direction, d_speed > 0.01 ? d.zw / d_speed : direction, detail) + vec2(0.0001));
		speed = mix(speed, d_speed / 0.8, detail);
		turbulence = mix(turbulence, d.y, detail);
		detail_aeration = d.y;
		float hx = texture(water_detail, detail_uv(p + vec2(0.2, 0.0))).r - texture(water_detail, detail_uv(p - vec2(0.2, 0.0))).r;
		float hz = texture(water_detail, detail_uv(p + vec2(0.0, 0.2))).r - texture(water_detail, detail_uv(p - vec2(0.0, 0.2))).r;
		detail_slope = -vec2(hx, hz) / 0.4 * detail;
	}
	vec2 velocity = direction * speed * current_speed;

	// Two-phase flow-map advection with a per-area phase offset (no global pulsing).
	float cycle = 1.8;
	float phase_a = fract(t / cycle + texture(water_foam, p * 0.021).b * 2.0);
	float phase_b = fract(phase_a + 0.5);
	float weight_a = 1.0 - abs(2.0 * phase_a - 1.0);
	float weight_b = 1.0 - weight_a;
	float renorm = inversesqrt(weight_a * weight_a + weight_b * weight_b);
	vec2 offset_a = velocity * (phase_a - 0.5) * cycle;
	vec2 offset_b = velocity * (phase_b - 0.5) * cycle;
	vec2 fine = (ripple((p - offset_a) / 1.9 + vec2(0.37, 0.71)) * weight_a + ripple((p - offset_b) / 1.9 + vec2(0.37, 0.71)) * weight_b) * renorm;
	vec2 mid = (ripple((p - offset_a) / 4.6) * weight_a + ripple((p - offset_b) / 4.6) * weight_b) * renorm;
	vec2 broad = ripple(p / 19.0 + velocity * t * 0.012 + vec2(t * 0.004, -t * 0.003));
	// Slicks and boils: an advected broad field varies chop so the surface is not one
	// uniform texture; calm patches also read glassier in the reflection.
	float calm = texture(water_foam, (p - offset_a) / 13.0).b * weight_a + texture(water_foam, (p - offset_b) / 13.0).b * weight_b;
	float agitation = mix(mix(0.30, 1.0, clamp(speed, 0.0, 1.0)), 0.45, 1.0 - river) * mix(0.35, 1.35, smoothstep(0.25, 0.75, calm)) + turbulence * 1.4;
	vec2 slope = (mid * 0.74 + fine * 0.22) * ripple_strength * agitation + broad * ripple_strength * 0.35 + detail_slope;
	// Whitewater where fast water tumbles down a rapid (turbulence and speed from the
	// water field): standing waves stay put across the current while aerated streaks
	// race along it. Slow water, even around rocks, keeps the ordinary foam below.
	float white = smoothstep(0.35, 0.85, turbulence) * smoothstep(1.3, 2.4, speed);
	white = mix(white, detail_aeration, detail);
	float aerated = 0.0;
	if (white > 0.001 && detail < 1.0) {
		vec2 across_dir = vec2(-direction.y, direction.x);
		float along = dot(p, direction);
		float across = dot(p, across_dir);
		// Uneven spacing and broken crests: no two waves line up.
		float wobble = texture(water_foam, vec2(across / 6.0, along / 9.0)).b * 7.0 + texture(water_foam, vec2(across / 2.5 + 0.21, along / 3.2)).b * 3.5 + sin(across * 0.8) * 1.6;
		float crest = sin(along * 4.4 + wobble + sin(t * 2.7 + across * 1.3) * 0.35);
		vec2 qa = p - offset_a;
		vec2 qb = p - offset_b;
		float sa = texture(water_foam, vec2(dot(qa, across_dir) / 1.3, dot(qa, direction) / 5.5), 0.8).r;
		float sb = texture(water_foam, vec2(dot(qb, across_dir) / 1.3 + 0.37, dot(qb, direction) / 5.5), 0.8).r;
		float streaks = smoothstep(0.42, 0.85, (sa * weight_a + sb * weight_b) * renorm * 0.8);
		// White on the crests, thinner streaks in the darker troughs between them.
		float crests = smoothstep(0.55, 0.98, crest) * smoothstep(0.2, 0.62, texture(water_foam, vec2(across / 2.2 + 0.53, along / 1.7)).b);
		aerated = clamp(crests * 0.85 + streaks * 0.55 * (0.4 + 0.6 * crests), 0.0, 1.0) * white;
		// Crests tilt the surface toward the current and break up the reflection.
		slope += direction * cos(along * 4.4 + wobble) * 0.45 * white * (1.0 - detail);
		aerated *= 1.0 - detail;
	}
	if (detail > 0.0) {
		// The detailed rapid's whitewater: bubbly foam wherever its water is aerated,
		// broken up by the advected lace, and streaks that trail downstream from it with
		// clear water between them.
		float lace_a = texture(water_foam, (p - offset_a) / 1.7, 0.4).r;
		float lace_b = texture(water_foam, (p - offset_b) / 1.7 + vec2(0.31, 0.17), 0.4).r;
		float bubbles = (lace_a * weight_a + lace_b * weight_b) * renorm * 0.8;
		float cover = smoothstep(1.0 - detail_aeration - 0.12, 1.0 - detail_aeration + 0.3, bubbles) * smoothstep(0.04, 0.35, detail_aeration);
		float trail = 0.0;
		for (int i = 1; i <= 4; i++) {
			trail = max(trail, texture(water_detail, detail_uv(p - direction * float(i) * 0.9)).g * (1.0 - float(i) * 0.18));
		}
		vec2 across_dir = vec2(-direction.y, direction.x);
		vec2 qa = p - offset_a;
		vec2 qb = p - offset_b;
		float sa = texture(water_foam, vec2(dot(qa, across_dir) / 0.9, dot(qa, direction) / 4.5), 0.6).r;
		float sb = texture(water_foam, vec2(dot(qb, across_dir) / 0.9 + 0.37, dot(qb, direction) / 4.5), 0.6).r;
		float streak = smoothstep(0.45, 0.8, (sa * weight_a + sb * weight_b) * renorm * 0.8) * smoothstep(0.15, 0.6, trail) * (1.0 - smoothstep(0.3, 0.7, detail_aeration));
		aerated += max(cover, streak * 0.6) * detail;
		// Foam lumps catch the light: rougher ripples where the water is white.
		slope += fine * ripple_strength * 1.6 * cover * detail;
	}
	vec3 n = normalize(vec3(slope.x, 1.0, slope.y));
	vec3 flat_view = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz;
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);

	// What lies beneath: depth under this pixel, then a refracted look-up of the bed.
	vec3 bed_view = view_from_depth(SCREEN_UV, texture(depth_tex, SCREEN_UV).r, INV_PROJECTION_MATRIX);
	float column = max(world.y - (INV_VIEW_MATRIX * vec4(bed_view, 1.0)).y, 0.0);
	vec2 refracted_uv = SCREEN_UV + (NORMAL.xy - flat_view.xy) * refraction * clamp(column * 2.5, 0.0, 1.0) * 12.0 / max(-VERTEX.z, 4.0);
	vec3 refracted_bed = view_from_depth(refracted_uv, texture(depth_tex, refracted_uv).r, INV_PROJECTION_MATRIX);
	if (refracted_bed.z > VERTEX.z - 0.02) { refracted_uv = SCREEN_UV; refracted_bed = bed_view; }
	vec3 bed_world = (INV_VIEW_MATRIX * vec4(refracted_bed, 1.0)).xyz;
	float bed_depth = max(world.y - bed_world.y, 0.0);
	float view_path = length(refracted_bed - VERTEX);
	vec3 bed = textureLod(screen_tex, refracted_uv, 0.0).rgb;

	// Caustics focus a little below the surface and fade with depth. Multiplying the
	// already-lit bed keeps them out of tree and building shadows.
	vec2 drift = velocity * t * 0.35;
	float caustic_a = texture(water_caustics, bed_world.xz / 2.6 - drift / 2.6 + vec2(t * 0.013, 0.0)).r;
	float caustic_b = texture(water_caustics, bed_world.xz / 3.3 + vec2(-t * 0.017, t * 0.011) - drift / 3.3).g;
	float caustic = min(caustic_a, caustic_b) * 2.2 + caustic_a * caustic_b * 1.5;
	caustic *= smoothstep(0.02, 0.3, bed_depth) * exp(-bed_depth * 1.1) * sun_visibility * caustic_strength;
	bed *= 1.0 + caustic;

	vec3 silt_scatter = scattering;
	vec3 albedo = mix(pond_scatter_albedo, scatter_albedo, river);
	if (streak_strength > 0.0) {
		// Plumes stretched along the channel: sample noise in channel coordinates
		// (across = distance from the centreline, along = z), drifting downstream with
		// the same two phases. A shear follows the bends without rotation moire.
		vec2 channel = p;
		vec2 centres = texture(channel_centre, vec2(clamp((p.y + 160.0) / 520.0, 0.0, 1.0), 0.5)).rg;
		if (river > 0.5) channel.x -= p.x < 0.0 ? centres.g : centres.r;
		float drift_a = speed * current_speed * (phase_a - 0.5) * cycle * 0.7;
		float drift_b = speed * current_speed * (phase_b - 0.5) * cycle * 0.7;
		float sa = texture(water_foam, vec2(channel.x / 3.4, (channel.y - drift_a) / 20.0)).b * 0.65 + texture(water_foam, vec2(channel.x / 1.1 + 0.31, (channel.y - drift_a) / 6.0)).b * 0.35;
		float sb = texture(water_foam, vec2(channel.x / 3.4, (channel.y - drift_b) / 20.0)).b * 0.65 + texture(water_foam, vec2(channel.x / 1.1 + 0.31, (channel.y - drift_b) / 6.0)).b * 0.35;
		float streaks = smoothstep(0.28, 0.72, sa * weight_a + sb * weight_b);
		float bankside = 1.0 - smoothstep(0.1, 0.7, column);
		// Clearer lanes (scatter_albedo) alternate with dense, dusty plumes (streak_albedo).
		float plume = clamp(streaks * 0.9 + bankside * 0.35 + turbulence * 0.3, 0.0, 1.0);
		silt_scatter *= mix(1.0, mix(0.62, 1.30, plume), streak_strength);
		albedo = mix(albedo, streak_albedo, streak_strength * plume);
	}
	// Silt and pollution carried by the water field (a simulation's sediment and pollutant)
	// blend each cell toward the silty and polluted presets.
	vec4 quality = texture(field_b, field_uv(p));
	vec3 absorb = mix(mix(absorption, vec3(0.26, 0.24, 0.31), quality.g), vec3(0.30, 0.55, 0.95), quality.b);
	silt_scatter = mix(mix(silt_scatter, vec3(1.05, 1.02, 0.95), quality.g), vec3(1.6, 1.3, 0.9), quality.b);
	albedo = mix(mix(albedo, vec3(0.150, 0.158, 0.140), quality.g), vec3(0.17, 0.115, 0.05), quality.b);
	vec3 foam_tint = mix(foam_color, vec3(0.55, 0.52, 0.42), quality.b);
	vec3 extinction = absorb + silt_scatter;
	vec3 transmit_bed = exp(-extinction * (view_path + bed_depth));
	vec3 transmit_view = exp(-extinction * view_path);
	vec3 volume = albedo * (1.0 - transmit_view);
	// Air churned into a rapid turns the water milky and hides the bed.
	volume = mix(volume, vec3(0.30, 0.35, 0.33), white * 0.55);
	transmit_bed *= 1.0 - white * 0.6;

	// Foam: contact lines at banks, rocks and driftwood (from depth), obstacle rims and
	// wakes (flow-field turbulence), and sparse flecks in the fast channel. The baked
	// lace is advected with the same two phases as the ripples and thresholded.
	float contact = 1.0 - smoothstep(0.0, 0.09, column);
	// Foam made at an obstacle keeps travelling: look back upstream along the current.
	float trail = turbulence;
	if (interaction > 0.0) {
		for (int i = 1; i <= 5; i++) {
			vec4 upstream = texture(flow_map, (p - direction * float(i) * 1.8) / 200.0);
			trail = max(trail, upstream.a * interaction * (1.0 - float(i) * 0.14));
		}
	}
	// A positive mip bias softens the lace so foam reads as bubbles, not cracks.
	float lace = texture(water_foam, (p - offset_a) / 4.0, 0.6).r * weight_a + texture(water_foam, (p - offset_b) / 4.0, 0.6).r * weight_b;
	float amount = clamp(turbulence * 0.5 + trail * 0.7 + contact * mix(0.06, 0.26, speed) + max(speed - 0.6, 0.0) * 0.12, 0.0, 0.9) * foam_strength;
	float foam = smoothstep(1.0 - amount - 0.08, min(1.0, 1.0 - amount + 0.5), lace) * amount * 1.5;
	foam = max(foam * (1.0 - white * 0.85), aerated * 0.9);
	foam = clamp(foam, 0.0, 0.92) * smoothstep(0.0, 0.03, column);

	// Reflection: Schlick Fresnel for water (F0 = 0.02) over the sky, replaced by
	// screen-space hits on banks, trees and buildings where the trace finds them.
	vec3 v = normalize(CAMERA_POSITION_WORLD - world);
	float fresnel = 0.02 + 0.98 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.0);
	vec3 reflected = sky_color(reflect(-v, n), t) * reflection_boost;
	float hit_confidence = 0.0;
	int steps = int(mix(float(ssr_steps), float(min(ssr_steps, 10)), smoothstep(90.0, 200.0, camera_distance)));
	if (ssr_strength > 0.0 && steps > 0) {
		vec4 hit = trace_reflection(VERTEX, reflect(normalize(VERTEX), NORMAL), PROJECTION_MATRIX, INV_PROJECTION_MATRIX, steps);
		reflected = mix(reflected, hit.rgb, hit.a * ssr_strength);
		hit_confidence = hit.a;
	}

	// Skylight on the water body and foam, from the same sky the reflections use, so
	// both renderers light them alike (scene ambient is excluded above).
	vec3 skylight = mix(sky_horizon, sky_zenith, 0.6) * sky_energy * sky_fill;
	// Fade the whole surface out at the contact line so the bank meets the bed cleanly.
	float surface = smoothstep(0.0, 0.035, column);
	ALBEDO = mix(volume, foam_tint, foam) * surface;
	EMISSION = bed * transmit_bed * (1.0 - fresnel * surface) * (1.0 - foam * surface) + reflected * fresnel * surface * (1.0 - foam)
		+ mix(volume, foam_tint, foam) * skylight * surface;
	float footprint = length(fwidth(p));
	ROUGHNESS = clamp(0.075 + 0.04 * smoothstep(0.3, 0.8, calm) + turbulence * 0.06 + footprint * 0.45 + foam * 0.55, 0.07, 0.8);
	SPECULAR = 0.0; // reflections are handled above; light() adds the sun and moon glints
	METALLIC = 0.0;
	if (debug_view == 6) {
		// Contours on the water surface every 10 cm (white) and 50 cm (amber), a few
		// pixels wide whatever the slope: the surface's real shape, not its shading.
		float grad = max(length(vec2(dFdx(world.y), dFdy(world.y))), 1e-6);
		float minor = 1.0 - smoothstep(2.0, 3.5, abs(fract(world.y / 0.1 + 0.5) - 0.5) * 0.1 / grad);
		float major = 1.0 - smoothstep(3.5, 5.5, abs(fract(world.y / 0.5 + 0.5) - 0.5) * 0.5 / grad);
		ALBEDO = vec3(0.0);
		EMISSION = mix(mix(vec3(0.07, 0.20, 0.22) + vec3(0.05) * n.x, vec3(0.92), minor), vec3(1.0, 0.72, 0.18), major) * surface;
		ROUGHNESS = 1.0;
	} else if (debug_view > 0) {
		vec3 shown = debug_view == 1 ? volume : debug_view == 2 ? bed * transmit_bed : debug_view == 3 ? reflected * fresnel : debug_view == 4 ? vec3(hit_confidence, fresnel * 10.0, 0.0) : vec3(column);
		if (debug_view == 1) { ALBEDO = volume; EMISSION = vec3(0.0); } else { ALBEDO = vec3(0.0); EMISSION = shown; }
	}
}

void light() {
	float water_lit = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? water_clouds : 1.0);
	// Diffuse light for the water volume and foam (shadowed by ATTENUATION), plus a
	// GGX glint with water's Fresnel so shadows remove highlights, not the colour.
	float n_dot_l = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	DIFFUSE_LIGHT += n_dot_l * water_lit * LIGHT_COLOR / PI;
	vec3 h = normalize(VIEW + LIGHT);
	float n_dot_h = clamp(dot(NORMAL, h), 0.0, 1.0);
	float n_dot_v = clamp(dot(NORMAL, VIEW), 0.001, 1.0);
	float a = ROUGHNESS * ROUGHNESS;
	float a2 = a * a;
	float d = n_dot_h * n_dot_h * (a2 - 1.0) + 1.0;
	float distribution = a2 / (PI * d * d);
	float k = a * 0.5;
	float visibility = 1.0 / ((n_dot_l * (1.0 - k) + k) * (n_dot_v * (1.0 - k) + k));
	float f = 0.02 + 0.98 * pow(1.0 - clamp(dot(VIEW, h), 0.0, 1.0), 5.0);
	SPECULAR_LIGHT += distribution * visibility * f * 0.25 * n_dot_l * water_lit * LIGHT_COLOR * SPECULAR_AMOUNT;
}
