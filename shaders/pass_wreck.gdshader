shader_type spatial;
render_mode cull_disabled;

// Vehicle geometry, vertex colours and flatbed UVs come from the game models.
uniform sampler2D flatbed : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform bool tractor = false;
uniform bool burned = false;
uniform float roof = 1.6;
varying vec3 panel;
varying vec3 tone;

float hash(vec2 a) {
	vec3 v=fract(a.xyx*vec3(.1031,.103,.0973));
	v+=dot(v,v.yzx+31.32);
	return fract((v.x+v.y)*v.z);
}
float grain(vec2 p) {
	vec2 k=floor(p);
	vec2 t=smoothstep(vec2(0.),vec2(1.),fract(p));
	return mix(mix(hash(k),hash(k+vec2(1.,0.)),t.x),
		mix(hash(k+vec2(0.,1.)),hash(k+vec2(1.)),t.x),t.y);
}
void vertex(){
	float seed=INSTANCE_CUSTOM.a;
	tone=INSTANCE_CUSTOM.rgb;
	panel=VERTEX+vec3(seed*23.,0.,seed*61.);
	// Buckled roof and bonnet. Leave the wheels seated on the road.
	float high=smoothstep(.28,.91,VERTEX.y/roof);
	float crush=smoothstep(.25,1.45,VERTEX.z+VERTEX.x*(seed-.5));
	float dent=high*(.47+.53*sin(2.1*VERTEX.z+VERTEX.x+seed*13.));
	VERTEX.y-=roof*(burned ? .32 : .095)*dent;
	VERTEX.z-=crush*(burned ? .42 : .19)*smoothstep(.1,.55,VERTEX.y);
	VERTEX.x+=(seed-.5)*high*(burned ? .31 : .12);
}
void fragment(){
	vec2 p=panel.xz+panel.y*vec2(.76,-.49);
	float dirt=grain(p*1.8);
	float pit=grain(p*13.);
	float fleck=grain(p*51.);
	float scab=.62*dirt+.26*pit+.12*fleck;
	vec3 paint=tractor ? texture(flatbed,UV).rgb : COLOR.rgb;
	float metal=smoothstep(.04,.23,max(paint.r,max(paint.g,paint.b)));
	paint=mix(paint,mix(vec3(dot(paint,vec3(.3,.56,.14)))*tone,paint,.11),metal);
	vec3 rust=mix(vec3(.025,.008,.004),vec3(.122,.042,.019),pit)*(.49+.83*fleck);
	float edge=burned ? .598 : .685;
	float oxide=smoothstep(edge-.044,edge+.05,scab);
	vec3 base=burned ? mix(vec3(.016,.014,.013),paint*.32,.64*dirt) : paint*.71;
	ALBEDO=mix(base,rust,oxide*(.13+.72*metal))*(.64+.46*pit+.25*fleck);
	ROUGHNESS=.71+.27*oxide;
	METALLIC=.17*(1.-oxide);
}
