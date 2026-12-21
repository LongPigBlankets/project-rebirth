shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/extent.gdshaderinc"
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/meadow_variation.gdshaderinc"

uniform vec3 edge_phase[3];
uniform sampler2D grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D straw : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D granite : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D delta_map : filter_linear, repeat_disable;
uniform vec2 delta_origin;
uniform vec4 primary;
varying vec3 point;
varying vec3 slope;

float edge_width(float s,vec3 phase) {
	return 125.0+dot(vec3(46.0,21.0,8.0),sin(TAU*s/vec3(1720.0,673.0,229.0)+phase));
}

float ground(vec2 p) {
	float x=p.x, z=p.y;
	float edge=max(max(-540.0-x,x-468.0),max(-300.0-z,z-708.0));
	float dist=x-shoreline(z);
	float meadow=10.0+4.0*sin(x*0.007+z*0.003)+3.0*cos(z*0.009-x*0.004)+1.5*sin(x*0.021-z*0.012);
	float beach=-0.15+clamp(dist*0.093,-12.0,2.5);
	float height=mix(beach,meadow*smoothstep(0.0,280.0,edge),smoothstep(20.0,260.0,dist));
	if(abs(z)>9800.0 || x>4800.0) {
		float foot=min(min((10000.0+z)/edge_width(x,edge_phase[0]),(5000.0-x)/edge_width(z,edge_phase[1])),
				(10000.0-z)/edge_width(x,edge_phase[2]));
		float peak=120.0+34.0*sin(x*0.026+z*0.018)+19.0*cos(z*0.043-x*0.032)+11.0*sin(x*0.079+z*0.068);
		float folds=sin(x*0.059+z*0.047+1.2*sin(z*0.039-x*0.051))+0.46*cos(x*0.112-z*0.077);
		peak+=19.0-31.0*abs(folds)+6.5*sin(0.25*z+0.17*x+folds);
		height+=(1.0-smoothstep(0.0,1.0,foot))*smoothstep(0.0,350.0,dist)*peak;
	}
	vec2 uv=(p-delta_origin)/1024.0;
	if(all(greaterThan(uv,vec2(0.0))) && all(lessThan(uv,vec2(1.0)))) height+=textureLod(delta_map,uv,0.0).r;
	return height-0.035;
}

void vertex() {
	vec2 p=floor(CAMERA_POSITION_WORLD.xz)+vec2(grid_span(VERTEX.x),grid_span(VERTEX.z));
	point=vec3(p.x,ground(p),p.y);
	VERTEX=point;
	float dx=ground(p+vec2(1,0))-ground(p-vec2(1,0));
	float dz=ground(p+vec2(0,1))-ground(p-vec2(0,1));
	slope=normalize(vec3(-dx,2.0,-dz));
	NORMAL=slope;
	sun_clouds=cloud_transmittance(point);
}

void fragment() {
	vec2 p=point.xz;
	// Let the detailed, carved valley mesh own its rectangle.
	if(p.x>-540.0 && p.x<468.0 && p.y>-300.0 && p.y<708.0) discard;
	vec3 n=normalize(slope);
	NORMAL=mat3(VIEW_MATRIX)*n;
	vec3 axis=pow(abs(n),vec3(4.0));
	axis/=dot(axis,vec3(1.0));
	vec3 cliff=texture(granite,point.zy/33.0).rgb*axis.x+texture(granite,p/14.0).rgb*axis.y+texture(granite,point.xy/33.0).rgb*axis.z;
	vec3 grit=texture(sand,p/6.5).rgb;
	float fleck=0.54*texture(granite,p/22.0).r+0.23*noise(p*0.095);
	float macro=meadow_macro(p);
	float patch=meadow_patch(p,macro);
	float mottling=mix(noise(p*0.011),macro,0.55)*0.42;
	float dry=smoothstep(0.14,0.55,mottling+fleck*0.34+0.05*sin(p.y*0.042+p.x*0.023));
	vec3 land=mix(texture(grass,p/8.3).rgb,texture(straw,mat2(vec2(.82,.57),vec2(-.57,.82))*p/11.0).rgb,dry);
	land*=mix(vec3(0.62,0.81,0.69),vec3(1.18,1.07,0.82),dry);
	vec3 meadow=texture(grass,p/3.0+vec2(0.08*macro)).rgb;
	float apron_dist=max(max(-540.0-p.x,p.x-468.0),max(-300.0-p.y,p.y-708.0));
	land=mix(meadow,mix(land,meadow,0.58)*(0.70+1.2*mottling),smoothstep(0.0,65.0,apron_dist));
	land*=meadow_variation(p,macro,patch);
	float shore=p.x-shoreline(p.y);
	float salt=1.0-smoothstep(16.0,45.0,shore+26.0*(fleck-0.17)+2.0*sin(p.y*.1));
	float damp=1.0-smoothstep(3.0,7.5,shore-1.6*shore_wash(p,primary)-grit.r*3.0);
	vec3 beach=vec3(0.59,0.44,0.29)*(0.48+0.55*grit.r+0.88*fleck+0.32*macro+0.08*patch)*(1.0-0.56*damp);
	land=mix(land,beach,salt);
	float rock=smoothstep(0.18,0.48,1.0-n.y+0.0045*(point.y-14.0)+0.58*fleck);
	land=mix(land,cliff*vec3(0.80,0.88,1.01)*(0.66+1.7*fleck),rock);
	float fissure=sin(0.14*p.x+0.073*p.y+1.6*sin(0.036*p.x-0.108*p.y)+fleck*3.4);
	float fault=0.02+0.45*macro+0.28*fissure+0.39*n.y+0.19*sin(p.y*0.083+p.x*0.035)+0.2*sin(0.077*point.y+fissure);
	land*=mix(1.0,0.40+0.68*fault,rock);
	float snow=smoothstep(112.0,138.0,point.y+52.0*(n.y-0.67)+83.0*(fleck-0.2)+fault*7.0);
	land=mix(land,vec3(0.68,0.75,0.83)*(0.49+cliff+0.29*fault),snow);
	ALBEDO=land*(1.0-0.32*rain_wetness);
	ROUGHNESS=0.9-0.53*max(damp*salt,rain_wetness*0.68);
	sun_specular=0.23+0.15*damp;
	SPECULAR=sun_specular;
}
