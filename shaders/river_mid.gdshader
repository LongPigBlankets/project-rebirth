shader_type spatial;
// Medium water: the High water's surface, current, foam, whitewater and optics without
// copying the screen. The surface is a translucent layer blended over the real riverbed
// (premultiplied alpha): it adds the light the water scatters and reflects, and lets the
// bed through by the transmittance it computes. The water column comes from the water
// field and the shore profile instead of the depth buffer; reflections show the sky
// only, and there is no refraction or caustics.
render_mode blend_premul_alpha, cull_back, ambient_light_disabled, depth_draw_opaque;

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
#include "res://shaders/river_coordinates.gdshaderinc"
// The detailed rapid (rapid_detail.gd): a quarter-metre surface over one patch, with
// height (m), aeration and current (m/s, x and z). A zero-width rect means none.
uniform sampler2D water_detail : filter_linear, repeat_disable;
uniform vec4 detail_rect = vec4(0.0);
uniform vec2 detail_texels = vec2(1.0);

// Baked by tools/bake_water_textures.py.
uniform sampler2D water_normal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D water_foam : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D water_caustics : filter_linear_mipmap, repeat_enable;
// The terrain's riverbed pebbles (terrain_layer.gd): an estimate of the bed behind the
// surface, used to give the real bed the water's colour (see the tint below).
uniform sampler2D bed_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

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
// 0 final, 1 volume, 2 bed through water, 3 reflection, 4 reflection-hit confidence, 5 water column (m)
uniform int debug_view = 0;

varying vec3 world;
// The clouds' shadows on the sun (clouds.gdshaderinc).
#include "res://shaders/clouds.gdshaderinc"
varying float water_clouds;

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

vec3 sky_color(vec3 dir, vec3 at) {
	float c = asin(clamp(dir.y, 0.0, 1.0)) / 1.5707963;
	vec3 sky = mix(sky_horizon, sky_zenith, clamp(1.0 - pow(1.0 - c, 1.0 / 0.15), 0.0, 1.0)) * sky_energy;
	if (cloud_layer.z < 0.999 && dir.y > 0.03) {
		vec2 plane = at.xz + dir.xz * (cloud_layer.x - at.y) / dir.y;
		float cloud = cloud_cover(plane,0.08) * smoothstep(0.03,0.3,dir.y);
		vec3 lit = mix(sky_horizon * 1.12, vec3(dot(sky_horizon, vec3(0.3333))) * 1.18, 0.5) * sky_energy;
		sky = mix(sky, lit, cloud * 0.8);
	}
	return sky;
}

vec2 ripple(vec2 uv) { return texture(water_normal, uv).rg * 2.0 - 1.0; }

#include "res://shaders/hydraulics.gdshaderinc"
#include "res://shaders/surface_water.gdshaderinc"

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	water_clouds = cloud_transmittance(world);
	// The surface follows the water field, so a changing level needs no new mesh.
	float level = textureLod(field_a, field_uv(world.xz), 0.0).r;
	float detail = detail_weight(world.xz);
	if (level > -500.0 && detail > 0.0) level = mix(level, textureLod(water_detail, detail_uv(world.xz), 0.0).r, detail);
	vec4 hydraulic,tracers;
	sample_reach(world.xz,hydraulic,tracers);
	level+=hydraulic.z*tracers.a;
	if (level > -500.0) { VERTEX.y += level - world.y; world.y = level; }
}

void fragment() {
	if (texture(shore_mask, shore_uv(world.xz)).r < 0.42) discard;
	float t = motion_time >= 0.0 ? motion_time : (river_seconds>=0.?river_seconds:TIME);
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
	vec4 hydraulic,tracers;
	sample_reach(p,hydraulic,tracers);
	vec2 measured=mix(direction*speed*.8,hydraulic.xy,tracers.a);
	if(tracers.a>0.) {
		direction=normalize(measured+vec2(.00001));
		speed=length(measured)/.8;
		turbulence=max(turbulence,tracers.x*tracers.a);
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
	float live_froth=0.;
	if(tracers.a>0.) {
		vec2 waves;
		float glint;
		surface_motion(p+mid,measured,fract(t*.16),tracers.x,waves,live_froth,glint);
		slope+=waves*.19*tracers.a;
		live_froth=(live_froth+.05*glint)*tracers.a;
	}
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

	// The water column: the field's depth, narrowed near the banks by the shore profile
	// the terrain is cut to (terrain_layer.gd), so it thins out at the real waterline.
	float shore = texture(shore_mask, shore_uv(world.xz)).r;
	float column = min(max(texture(field_a, field_uv(p)).g, 0.0), max(smoothstep(0.43, 0.80, shore) * 1.05 - 0.1, 0.0));
	float cos_view = max(abs(normalize(CAMERA_POSITION_WORLD - world).y), 0.2);
	float view_path = column / cos_view;
	float bed_depth = column;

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
	quality.gb=max(quality.gb,water_load(tracers)*tracers.a);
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
	foam=max(foam,.58*live_froth);
	foam = max(foam * (1.0 - white * 0.85), aerated * 0.9);
	foam = clamp(foam, 0.0, 0.92) * smoothstep(0.0, 0.03, column);

	// Reflection: Schlick Fresnel for water (F0 = 0.02) over the sky, replaced by
	// screen-space hits on banks, trees and buildings where the trace finds them.
	vec3 v = normalize(CAMERA_POSITION_WORLD - world);
	float fresnel = 0.02 + 0.98 * pow(1.0 - clamp(dot(n, v), 0.0, 1.0), 5.0);
	vec3 reflected = sky_color(reflect(-v, n), world) * reflection_boost;

	// Skylight on the water body and foam, from the same sky the reflections use, so
	// both renderers light them alike (scene ambient is excluded above).
	vec3 skylight = mix(sky_horizon, sky_zenith, 0.6) * sky_energy * sky_fill;
	// Fade the whole surface out at the contact line so the bank meets the bed cleanly.
	float surface = smoothstep(0.0, 0.035, column);
	// The real bed shows through with the average of what reaches it and comes back, less
	// what the surface reflects and foam covers. The layer adds the scattered, reflected
	// and foam light, and shifts the bed toward the water's per-channel colour (less red,
	// more green) using the bed texture as an estimate of what lies behind. The shift is
	// exact on Forward+'s float buffer; Compatibility clamps its negative part.
	float gate = (1.0 - fresnel) * (1.0 - foam);
	vec3 bed_albedo = mix(texture(bed_texture, vec2(-world.z, world.x) / 0.62 + vec2(0.37, 0.11)).rgb, texture(bed_texture, world.xz / 1.25).rgb, 0.5) * 0.8;
	float mean_transmit = dot(transmit_bed, vec3(0.3333));
	float through = mean_transmit * gate;
	vec3 tint = bed_albedo * (transmit_bed - mean_transmit) * gate;
	vec3 layer = mix(volume, foam_tint, foam) + tint;
	ALBEDO = layer * surface;
	EMISSION = (reflected * fresnel * (1.0 - foam) + layer * skylight) * surface;
	ALPHA = (1.0 - through) * surface;
	float footprint = length(fwidth(p));
	ROUGHNESS = clamp(0.075 + 0.04 * smoothstep(0.3, 0.8, calm) + turbulence * 0.06 + footprint * 0.45 + foam * 0.55, 0.07, 0.8);
	SPECULAR = 0.0; // reflections are handled above; light() adds the sun and moon glints
	METALLIC = 0.0;
	if (debug_view > 0) {
		vec3 shown = debug_view == 1 ? volume : debug_view == 3 ? reflected * fresnel : vec3(column);
		ALBEDO = vec3(0.0);
		EMISSION = shown;
		ALPHA = 1.0;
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
