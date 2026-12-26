shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/sunlight.gdshaderinc"
uniform sampler2D granite : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

void vertex(){
	sun_clouds=cloud_transmittance(VERTEX);
}
void fragment(){
	vec2 stone=UV*vec2(1.45,3.25);
	stone.x+=mod(floor(stone.y),2.)*.5;
	float variation=fract(sin(dot(floor(stone),vec2(17.31,51.97)))*487.63);
	vec2 joint=abs(fract(stone)-.5);
	float mortar=smoothstep(.423,.492,max(joint.x,joint.y));
	vec3 rock=texture(granite,UV*.47).rgb;
	vec3 block=vec3(.178,.154,.118)*(.54+variation*.51+1.35*rock.g);
	vec3 coping=vec3(.28,.25,.19)*(.57+rock.r+.26*variation);
	ALBEDO=mix(block*(1.-.54*mortar)*(1.-.4*smoothstep(0.,2.,UV.y)),coping,COLOR.r)*(1.-.25*rain_wetness);
	if(!FRONT_FACING) NORMAL=-NORMAL;
	ROUGHNESS=.94;
	sun_specular=.13;
	SPECULAR=sun_specular;
}
