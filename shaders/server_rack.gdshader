shader_type spatial;
#include "res://shaders/sunlight.gdshaderinc"

// Only the teal face and side indicators on the rack mesh are emissive.
// Negative phase means idle. Each centre owns its clock even when paused.
uniform float activity = -1.0;
varying vec3 rack_position;
void vertex() {
	rack_position = VERTEX;
	sun_clouds = cloud_transmittance((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz);
}
void fragment() {
	vec3 paint = COLOR.rgb;
	if (paint.g > 2.0 * paint.r && paint.g > paint.b && paint.b > .12) {
		paint *= .18;
		if (activity >= 0.0) {
			float row = floor((rack_position.y - .29) / .304);
			float pulse = sin(activity * 13.0 + row * 2.1 + rack_position.z * 4.0 + rack_position.x);
			EMISSION = vec3(.045, .94, .75) * (.32 + 1.45 * smoothstep(.3, .8, pulse));
		}
	}
	ALBEDO = paint;
	ROUGHNESS = .54;
	sun_specular = .32;
	SPECULAR = sun_specular;
}
