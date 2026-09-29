shader_type spatial;
// Bakes leaf sprays (scripts/leaf_shapes.gd) into the leaf atlas (tools/bake_leaves.gd):
// seen from above, pass 0 writes colour, pass 1 the normal's x and z and each leaf's own
// random number (vertex colour alpha; 0 on twigs). The viewport stores sRGB, so pass 1
// writes the linear value that stores as the number it means.
render_mode unshaded, cull_disabled, shadows_disabled;
uniform int bake_pass = 0;
varying vec3 world_normal;
vec3 stored(vec3 value) {
	return mix(value/12.92,pow((value+0.055)/1.055,vec3(2.4)),step(0.04045,value));
}
void vertex() {
	world_normal=(MODEL_MATRIX*vec4(NORMAL,0.0)).xyz;
}
void fragment() {
	vec3 n=normalize(world_normal);
	if(n.y<0.0) n=-n;
	if(bake_pass==0) ALBEDO=COLOR.rgb;
	else ALBEDO=stored(vec3(n.x*0.5+0.5,n.z*0.5+0.5,COLOR.a));
}
