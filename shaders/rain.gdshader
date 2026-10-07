shader_type spatial;
// Falling rain on one of the sheets rain_view.gd hangs in front of the camera, each farther
// out than the last. Streaks about a pixel wide fall at a raindrop's speed, slanted a
// little by the wind. Their pattern hangs in the world, so the camera moves past it: near
// sheets' streaks sweep by, far ones' drift. Looking down, the fall runs into the view, so
// streaks shorten and slow. Thin and grey, lit by the overcast sky.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled;
// How hard it rains (0 to 1): the share of columns with a drop falling.
uniform float amount = 0.0;
// Metres per pixel on this sheet, so its streaks keep their size on screen.
uniform float pixel = 0.01;
// 1 on the nearest sheet, whose drops are close enough to be wider than a pixel.
uniform float near_drops = 0.0;
uniform vec3 tint : source_color = vec3(0.6, 0.63, 0.67);
// Captures pin the clock (seconds); below 0 it runs.
uniform float motion_time = -1.0;
varying vec3 world;

float rain_hash(float n) {
	return fract(sin(n * 12.9898) * 43758.5453);
}

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float t = motion_time >= 0.0 ? motion_time : TIME;
	vec3 right = INV_VIEW_MATRIX[0].xyz;
	vec3 up = INV_VIEW_MATRIX[1].xyz;
	// Columns of rain across the view, slanted by the wind.
	float columns_px = 13.0;
	float u = (dot(world, right) + dot(world, up) * 0.1) / (columns_px * pixel);
	// Most of a sheet lies between the columns: drop it before blending anything.
	float width_px = mix(1.1, 2.4, near_drops);
	float line = 1.0 - smoothstep(width_px * 0.5, width_px * 0.5 + 1.0, abs(fract(u) - 0.5) * columns_px);
	if (line <= 0.0) discard;
	float column = floor(u);
	float r1 = rain_hash(column);
	float r2 = rain_hash(column + 17.0);
	float r3 = rain_hash(column + 43.0);
	// Drops fall at about 9 m/s, blurred over a thirtieth of a second; looking down, only the
	// part of the fall across the view shows.
	float across_view = max(up.y, 0.15);
	float fall = 9.0 * (0.85 + 0.3 * r1) * across_view;
	float streak = 0.3 * across_view + 3.0 * pixel;
	float period = streak * 3.5;
	float fallen = (dot(world, up) + t * fall) / period + r2;
	float phase = fract(fallen);
	float body = smoothstep(0.0, 0.06, phase) * (1.0 - smoothstep(0.75 * streak / period, streak / period, phase));
	// Each drop comes or not at random, at its own brightness: harder rain, more drops.
	float drop = floor(fallen);
	float here = step(rain_hash(column * 3.1 + drop * 7.7 + r3), amount * 0.5);
	float alpha = body * line * here * (0.45 + 0.55 * rain_hash(column * 1.7 + drop * 5.3 + 11.0)) * mix(0.17, 0.1, near_drops);
	if (alpha < 0.002) discard;
	ALBEDO = tint;
	ALPHA = alpha;
}
