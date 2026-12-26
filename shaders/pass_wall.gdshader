shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/meadow_variation.gdshaderinc"
uniform sampler2D granite : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 point;

void vertex(){
	point=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	sun_clouds=cloud_transmittance(point);
}

float hash_cell(vec2 p){
	vec3 a=fract(p.xyy*vec3(.1061,.1173,.1299));
	a+=dot(a,a.yzx+26.73);
	return fract((a.x+a.y)*a.z);
}
void fragment(){
	if(!FRONT_FACING) NORMAL=-NORMAL;
	float cap=COLOR.r, pier=COLOR.g;
	vec3 grain=texture(granite,UV*.39).rgb;
	vec3 worn=texture(gravel,UV*vec2(.12,.23)+.06*grain.r).rgb;
	vec3 dirt=texture(gravel,point.xz*.24).rgb;
	// Broad concrete buttresses, offset granite courses and coping joints.
	vec2 cell=UV*mix(vec2(1.17,2.52),vec2(.08,1.58),pier);
	cell=mix(cell,UV*vec2(.73,.04),cap);
	cell.x+=.5*mod(floor(cell.y),2.)+.08;
	cell+=vec2(.06,.08)*(grain.r-.19);
	float variation=hash_cell(floor(cell));
	vec2 gap=abs(fract(cell)-.5);
	vec2 aa=min(vec2(.25),.52*fwidth(cell));
	vec2 mortar=smoothstep(vec2(.455,.422)-aa,vec2(.492,.494)+aa,gap);
	float seam=max(mortar.x,mortar.y)*(1.-smoothstep(.24,.95,max(aa.x,aa.y)*3.));
	vec3 base=mix(vec3(.202,.176,.146),vec3(.286,.273,.227),max(pier,cap));
	vec3 stone=base*(.44+grain*.81+worn*.79+.38*variation);
	float streak=texture(granite,UV*vec2(.55,.047)).g;
	float stain=1.-.33*smoothstep(.9,4.,UV.y)*(.65+streak);
	float shadow=1.-.36*(1.-cap)*(1.-smoothstep(.0,.32,UV.y));
	stone*=stain*shadow*(1.-seam*mix(.56,.33,pier));
	float patch=noise(point.xz*.56+.17*dirt.r);
	float soil=smoothstep(.32,.78,patch+.62*(grain.r-.14));
	vec3 fill=mix(vec3(.084,.072,.058),vec3(.058,.074,.028),soil);
	fill*=(.17+1.96*dirt+1.19*grain)*(.52+.72*patch);
	ALBEDO=mix(stone,fill,COLOR.b)*(1.-.31*rain_wetness);
	ROUGHNESS=.91;
	SPECULAR=.14;
}
