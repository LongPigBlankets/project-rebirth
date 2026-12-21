shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/meadow_variation.gdshaderinc"
varying vec3 branch;
varying vec3 foliage;

void vertex() {
	vec3 origin=MODEL_MATRIX[3].xyz;
	float tint=fract(dot(origin.xz,vec2(.78,.29)));
	foliage=mix(vec3(.014,.033,.013),vec3(.042,.061,.016),tint);
	branch=VERTEX+origin;
	foliage*=COLOR.r*(.73+.56*COLOR.g);
	foliage=mix(foliage,vec3(.042,.026,.015),COLOR.b);
	sun_clouds=cloud_transmittance(origin);
}

void fragment() {
	vec2 p=branch.xz+vec2(.42,.81)*branch.y;
	float light=.45+.73*noise(p*1.43)+.37*noise(p*3.77);
	ALBEDO=foliage*light*(1.-.12*rain_wetness);
	ROUGHNESS=.84;
	SPECULAR=.04;
	sun_specular=SPECULAR;
}
