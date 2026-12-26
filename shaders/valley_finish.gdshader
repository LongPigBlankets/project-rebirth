shader_type spatial;
#include "res://shaders/sunlight.gdshaderinc"

// Project in plant coordinates. The same geometry can go back to work
// after repair without carrying any of the station's grime with it.
uniform sampler2D map_color : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D map_normal : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D map_roughness : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D contact : hint_default_black, repeat_disable, filter_linear;
uniform float pad_depth = 0.;
uniform float metres;
uniform float metal;
uniform float relief;
uniform bool cladding;
uniform vec3 roll;
varying vec3 local;
varying vec3 axis;

float hash(vec2 p) {
	vec3 a=fract(p.xyx*vec3(.1031,.103,.0973));
	a+=dot(a,a.yzx+33.33);
	return fract((a.x+a.y)*a.z);
}
float field(vec2 p) {
	vec2 a=floor(p), f=fract(p);
	f=f*f*(3.-2.*f);
	return mix(mix(hash(a),hash(a+vec2(1,0)),f.x),mix(hash(a+vec2(0,1)),hash(a+1.),f.x),f.y);
}
void vertex() {
	local=VERTEX;
	axis=NORMAL;
	sun_clouds=cloud_transmittance((MODEL_MATRIX*vec4(VERTEX,1.)).xyz);
}
void fragment() {
	vec3 n=normalize(axis);
	vec3 a=abs(n);
	vec2 p=a.y>max(a.x,a.z) ? local.xz : vec2(a.x>a.z?local.z:local.x,-local.y);
	if (cladding) p=vec2(local.z,local.x-local.y*.48);
	vec2 radial=local.xz-roll.xy;
	if (roll.z>0. && abs(length(radial)-roll.z)<.4 && a.y<.6) {
		float turns=round(TAU*roll.z/metres);
		p=vec2(atan(radial.y,radial.x)*turns/TAU*metres,-local.y);
	}
	vec2 uv=p/metres;
	// Preserve the original paint and hazard markings under the texture.
	vec3 grain=texture(map_color,uv).rgb;
	float rough=texture(map_roughness,uv).g;
	vec2 bump=texture(map_normal,uv).xy*2.-1.;
	float scale=length(fwidth(p));
	float fine=1.-smoothstep(.09,.42,scale);
	float wash=field(p*.61)*.68+field(p*2.2)*.32;
	float runs=field(p*vec2(4.7,.32)+13.);
	float foot=1.-smoothstep(.16,2.7,local.y);
	float up=smoothstep(.43,.87,n.y);
	float dirt=smoothstep(.47,.87,wash*.7+runs*.3+.16*foot);
	float stains=0.;
	float damp=0.;
	vec3 pigment=COLOR.rgb;
	// Dust on the broken brick and red-oxide beams softens the exposed cuts.
	float earth=smoothstep(.042,.23,pigment.r-pigment.g);
	float soot=field(p*.42+7.)*.54+wash*.46;
	pigment=mix(pigment,mix(pigment,vec3(dot(pigment,vec3(.28,.61,.11))),.28)*(.44+.42*soot),earth);
	if (metal>0.) pigment=mix(pigment,vec3(dot(pigment,vec3(.28,.61,.11))),.12);

	if (pad_depth>0.) {
		stains=texture(contact,local.xz/vec2(40.,pad_depth)+.5).r;
		// Oil and soil collect at the machinery bases and in broken joints.
		vec2 grid=abs(fract(local.xz/4.+.5)-.5)*4.;
		float edge=1.-smoothstep(.01,.26,min(grid.x,grid.y));
		damp=smoothstep(.62,1.,wash+.38*stains+.21*edge);
		pigment=mix(pigment,vec3(.33,.32,.29),.4);
		pigment*=1.-.27*edge*(.3+wash);
	}
	vec3 coating=grain*(metal>0.?1.53:1.91);
	coating=mix(vec3(metal>0. ? .72 : .67),coating,.56+.44*fine);
	vec3 paint=pigment*coating*(.91+.22*(wash-.5));
	if (metal>0.) {
		float oxidation=smoothstep(.57,.89,.54*runs+.46*wash+.12*foot);
		paint=mix(paint,vec3(.184,.057,.019)*(.49+.74*wash),oxidation*.66);
		rough=mix(rough,.91,oxidation);
		METALLIC=metal*(1.-oxidation);
	}
	float moss=smoothstep(.59,.91,field(local.xz*.86)*.42+wash*.58+.22*damp)*max(.26*foot,up*foot);
	paint=mix(paint,vec3(.068,.082,.029),moss*.72);
	ALBEDO=paint*(1.-.24*dirt-.16*foot-.19*damp)*(1.-.68*stains);
	ROUGHNESS=clamp(rough+.13*dirt-.29*damp-.2*rain_wetness,.27,.99);
	AO=1.-stains*.49;
	// The plant GLBs have vertex colour but no UV tangents. Derive the
	// projected tangent frame on each face, including the curved tank shells.
	vec3 dx=dFdx(VERTEX), dy=dFdy(VERTEX);
	vec2 du=dFdx(p), dv=dFdy(p);
	vec3 tx=cross(dy,NORMAL), ty=cross(NORMAL,dx);
	vec3 tangent=tx*du.x+ty*dv.x;
	vec3 bitangent=tx*du.y+ty*dv.y;
	float norm=inversesqrt(max(max(dot(tangent,tangent),dot(bitangent,bitangent)),1e-12));
	NORMAL=normalize(NORMAL+(bump.x*tangent-bump.y*bitangent)*norm*relief*fine);
	sun_specular=.35;
	SPECULAR=sun_specular;
}
