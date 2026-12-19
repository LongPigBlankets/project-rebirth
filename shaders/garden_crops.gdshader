shader_type spatial;
render_mode cull_disabled;

#include "res://shaders/sunlight.gdshaderinc"

void vertex() {
	sun_clouds = cloud_transmittance((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}

// Only the near plant meshes have blade coordinates. Timber, fruit and
// stems use Blender's (0,0), exported at (0,1) by the glTF exporter.
void fragment() {
	vec3 tint = COLOR.rgb;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 0.76;
	sun_specular = 0.36;
	float t = clamp(0.9 - UV.y, 0.0, 1.0);
	float side = abs(UV.x * 2.0 - 1.0);
	float pixel = fwidth(t) + fwidth(side);
	if (UV.y < 0.95) {
		// Broaden subpixel veins and fade them before they start shimmering.
		float rib = 1.0 - smoothstep(0.0, 0.046 + 0.4 * pixel, side);
		float branch = abs(fract((t - side * (0.13 + 0.09 * side)) * 5.0) - 0.5);
		float veins = (1.0 - smoothstep(0.0, 0.13 + 0.4 * pixel, branch)) * (1.0 - side * side);
		float detail = 1.0 - smoothstep(0.05, 0.28, pixel);
		tint *= vec3(0.85, 0.94, 1.03) * (0.39 + t * 0.61 + 0.17 * side);
		tint += vec3(0.12, 0.145, 0.055) * (rib + 0.44 * veins) * detail * (1.0 - t * 0.65);
		BACKLIGHT = tint * 0.45;
	}
	ALBEDO = tint;
}
