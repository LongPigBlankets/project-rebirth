shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/extent.gdshaderinc"
#include "res://shaders/sunlight.gdshaderinc"

uniform vec4 swell[12]; // Wave vector, wrapped phase and amplitude (Swash).
uniform sampler2D ripples : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D foam : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 drift;
varying vec3 point;
varying vec2 gradient;
varying float crest;

void vertex() {
	float z=floor(CAMERA_POSITION_WORLD.z)+grid_span(VERTEX.z);
	float q=VERTEX.x*0.5+0.5;
	float reach=q*(104.0+q*q*q*3690.0)-10.0;
	vec2 p=vec2(shoreline(z)-reach,z);
	float shoal=1.0-smoothstep(0.0,80.0,reach);
	float wave=0.0;
	gradient=vec2(0.0);
	for(int i=0;i<12;i++) {
		vec4 c=swell[i];
		// Crests bunch up in the shallows and turn toward the beach.
		float phase=dot(c.xy,p)+c.z+shoal*(2.5-0.05*reach);
		wave+=c.w*sin(phase);
		gradient+=c.w*cos(phase)*(c.xy+vec2(0.065*shoal,0.0));
	}
	crest=wave;
	wave*=mix(0.82,1.0+rain_amount*0.68,smoothstep(0.0,15.0,reach));
	point=vec3(p.x,-0.15+wave,p.y);
	VERTEX=point;
	NORMAL=normalize(vec3(-gradient.x,1.0,-gradient.y));
	sun_clouds=cloud_transmittance(point);
}

void fragment() {
	vec2 p=point.xz;
	float reach=shoreline(p.y)-p.x;
	float depth=0.093*reach+point.y+0.185;
	if(depth<0.0) discard;
	float far_fade=smoothstep(22.0,700.0,distance(CAMERA_POSITION_WORLD,point));
	vec2 chop=texture(ripples,p/18.0-drift).rg*2.0-1.0;
	chop+=0.60*(texture(ripples,p.yx/6.2+drift.yx*2.0).rg*2.0-1.0);
	chop+=0.35*(texture(ripples,p/1.8-drift*3.0).rg*2.0-1.0);
	vec2 slope=gradient+chop*mix(0.23+0.11*rain_amount,0.05,far_fade);
	vec3 n=normalize(vec3(-slope.x,1.0,-slope.y));
	NORMAL=mat3(VIEW_MATRIX)*n;
	vec2 churn=p+chop*0.62;
	float bubbles=texture(foam,churn/3.5-drift*2.0).r;
	float streak=texture(foam,churn/vec2(11.0,23.0)-drift).b;
	float patches=texture(foam,p/vec2(57.0,89.0)+drift*2.0).b;
	float backwash=texture(foam,p/vec2(4.3,10.5)+drift.yx).b;
	float edge=depth+0.1*chop.x+0.33*(streak-0.5)+0.12*(bubbles-0.34);
	if(edge<0.075 && depth<0.17) discard;
	float froth=1.0-smoothstep(0.03,0.26+0.35*backwash,edge);
	float roller=sin((reach*0.34-dot(swell[0].xy,vec2(0.0,p.y))-swell[0].z)+streak*1.8+chop.y+2.2*sin(p.y*0.045)+1.8*patches);
	froth+=smoothstep(0.49,1.0,roller)*(1.0-smoothstep(2.0,5.0,depth))*smoothstep(0.2,0.8,streak);
	froth+=smoothstep(0.24,0.48,crest+0.11*chop.x)*smoothstep(0.38,0.83,backwash)*(0.16+rain_amount)*smoothstep(0.44,0.72,patches)*(1.0-far_fade);
	froth=clamp(froth*(0.58+bubbles+0.36*streak),0.0,1.0);
	vec3 sea=mix(vec3(0.037,0.29,0.24),vec3(0.004,0.047,0.085),smoothstep(0.5,9.2,depth+1.7*streak));
	sea=mix(vec3(0.46,0.39,0.24),sea,smoothstep(-0.10,1.12,depth));
	sea*=mix(0.66,1.20,patches)*mix(0.79,1.12,streak)*(1.0-0.38*rain_amount);
	ALBEDO=mix(sea,vec3(0.89,0.97,1.0),froth);
	// Fresnel reflection uses the weather sky's own radiance map.
	ROUGHNESS=mix(0.23+0.18*far_fade+0.06*rain_amount,0.65,froth);
	sun_specular=mix(0.38,0.16,froth);
	SPECULAR=0.16;
}
