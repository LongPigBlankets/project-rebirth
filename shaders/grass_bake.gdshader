shader_type spatial;
// Bakes the meadow's ground textures from real tufts (tools/bake_meadow_ground.gd): an
// orthographic camera looks straight down on a seamless tile of dense grass and each
// pass writes one kind of data. The viewport stores colour as sRGB, so data passes
// write the linear value that stores as the number they mean.
render_mode unshaded, cull_disabled, shadows_disabled;
#include "res://shaders/grass_atlas.gdshaderinc"
// 0: albedo. 1: plane normal (x, z), roughness. 2: height, occlusion.
uniform int bake_pass = 0;
// The soil floor under the tufts (a plane drawn with this shader and ground = true).
uniform bool ground = false;
uniform vec3 floor_color : source_color = vec3(0.17,0.14,0.09);
uniform float top = 0.9; // height stored as 1
varying vec3 albedo;
varying vec3 world_normal;
varying float height;
varying float occlusion;
varying float roughness;

vec3 stored(vec3 value) {
	// sRGB decode, so the viewport's encode writes value itself.
	return mix(value/12.92,pow((value+0.055)/1.055,vec3(2.4)),step(0.04045,value));
}

void vertex() {
	if(ground) {
		albedo=floor_color;
		world_normal=vec3(0.0,1.0,0.0);
		height=0.0;
		occlusion=0.3;
		roughness=0.95;
	} else {
		GrassVertex g=grass_vertex(int(INSTANCE_CUSTOM.a+0.5),0,int(UV.x+0.5));
		VERTEX=g.position;
		albedo=grass_albedo(g,INSTANCE_CUSTOM);
		world_normal=(MODEL_MATRIX*vec4(grass_normal(g),0.0)).xyz;
		height=(MODEL_MATRIX*vec4(g.position,1.0)).y;
		occlusion=g.occlusion;
		float rough[8]=float[](0.55,0.72,0.60,0.75,0.42,0.50,0.45,0.70);
		roughness=rough[g.part];
	}
}

void fragment() {
	vec3 n=normalize(world_normal);
	// The face the camera sees: seen from above, a blade shows its upward side.
	if(n.y<0.0) n=-n;
	if(bake_pass==0) ALBEDO=albedo;
	else if(bake_pass==1) ALBEDO=stored(vec3(n.x*0.5+0.5,n.z*0.5+0.5,roughness));
	else ALBEDO=stored(vec3(clamp(height/top,0.0,1.0),occlusion,0.0));
}
