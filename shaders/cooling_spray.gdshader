shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform float phase=0.0;
void fragment() {
	// Bounded crossed fans. Flow is sampled from recipe progress, never TIME.
	float strands=pow(max(0.0,sin(UV.x*63.0+floor(UV.x*17.0)*2.4)),6.0);
	float droplets=smoothstep(.60,.92,fract(UV.y*18.0-phase+sin(UV.x*42.0)));
	float edge=smoothstep(0.0,.16,UV.x)*smoothstep(0.0,.16,1.0-UV.x);
	float distance_fade=1.0-smoothstep(22.0,31.0,length(VERTEX));
	ALBEDO=vec3(.78,.87,.90);
	ALPHA=(.10+strands*droplets*.48)*edge*distance_fade;
}
