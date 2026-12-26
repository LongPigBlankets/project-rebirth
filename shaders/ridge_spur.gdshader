shader_type spatial;
#include "res://shaders/extent.gdshaderinc"
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/meadow_variation.gdshaderinc"
#include "res://shaders/cliff.gdshaderinc"
#include "res://shaders/ridge.gdshaderinc"

uniform vec2 focus;
varying vec3 point;
varying vec2 wear;

void vertex() {
	// Split each group at a different angle, including repeated meshes.
	vec2 anchor=MODEL_MATRIX[3].xz;
	vec2 lean=vec2(.32*(hash(anchor)-.5),-.21*hash(anchor.yx));
	float crown=(hash(anchor*.37)-.5)*.48;
	VERTEX.y+=VERTEX.x*crown;
	VERTEX.xz+=lean*VERTEX.y;
	point=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	// Root every slab in the displaced surface. Its skirt runs downhill,
	// even where the slope falls away sharply under just one corner.
	float original_y=point.y;
	float ground=surface_level(point.xz);
	float depth=length(MODEL_MATRIX[2].xyz);
	float exposed=point.y-ground;
	float crown_height=depth*mix(.18,1.04,COLOR.g)*mix(.76,1.3,hash(anchor*.11));
	if(COLOR.g<.01) {
		point.y=min(point.y,ground-7.);
	} else {
		point.y=original_y-.81*max(0.,exposed-crown_height);
	}
	// A cluster may straddle the edge of a plateau. Embed its ends on
	// gentle ground and sink distant groups before unloading their sector.
	float sink=smoothstep(1320.,1590.,length(anchor-focus));
	if(regional_field(point.xz).a<129.) {
		vec2 x=vec2(3.,0.);
		vec2 z=x.yx;
		vec2 rise=vec2(surface_level(point.xz+x)-surface_level(point.xz-x),
			surface_level(point.xz+z)-surface_level(point.xz-z));
		sink=max(sink,1.-smoothstep(1.5,2.8,length(rise)));
	}
	point.y=mix(point.y,min(point.y,ground-5.),sink);
	VERTEX.y+=(point.y-original_y)/MODEL_MATRIX[1].y;
	wear=COLOR.rg;
	sun_clouds=cloud_transmittance(point)*sunlight(point);
}

void fragment() {
	// Recompute face planes after fitting the mesh to the slope.
	vec3 n=normalize(cross(dFdy(point),dFdx(point)));
	if(dot(n,CAMERA_POSITION_WORLD-point)<0.) n=-n;
	vec3 w=pow(abs(n),vec3(4.));
	w/=dot(w,vec3(1.));
	vec2 p=point.xz;
	float fold=noise(p*.007+vec2(3.7,1.2));
	float shear=noise(p*.018+vec2(fold,1.2));
	float macro=meadow_macro(p);
	vec3 bed=strata(point,fold,shear,macro);
	vec3 q=point+vec3(-.21,.0,.33)*point.y;
	q.y+=dot(p,vec2(.096,-.049))+7.*shear;
	vec3 tilt;
	vec2 cracks=broken_stone(q/vec3(29.,52.,32.),w,tilt);
	vec3 grain=granite_face(q/vec3(31.,38.,26.),w);
	float tone=.51+.48*(bed.r-.46)+.28*(wear.x-.5)+.19*(cracks.y-.5)-.075*bed.g;
	vec3 rock=mineral_colour(tone)*(.38+2.6*grain);
	float rust=smoothstep(.53,.82,.52*bed.b+.26*macro+.22*fold);
	rock*=mix(vec3(1.),vec3(1.36,.99,.65),rust)*(.41+.69*cracks.x);
	float seam=abs(fract((q.y+6.*macro+grain.r*2.+18.*fold)*.089)-.5);
	rock*=1.-.32*(1.-smoothstep(.009,.043,seam))*smoothstep(.39,.68,cracks.y);
	float hollow=ridge(p).g;
	float snow=smoothstep(181.,215.,point.y+31.*(fold-.5)+13.*hollow);
	snow*=smoothstep(.47,.74,n.y+.21*hollow+.25*(grain.r-.25));
	rock=mix(rock,vec3(.55,.61,.68),snow);
	// Soil on broken, low shoulders, thinning out on exposed ribs.
	float moss=smoothstep(.57,.92,n.y)*(1.-smoothstep(63.,125.,point.y));
	rock=mix(rock,vec3(.11,.13,.048)*(.44+2.3*grain),moss*smoothstep(.29,.69,macro));
	float foot=smoothstep(-.1,1.6,point.y-surface_level(p)+.35*(macro-.5));
	rock*=mix(.53,1.,foot)*(.58+.42*wear.y)*(1.-.24*hollow);
	NORMAL=mat3(VIEW_MATRIX)*normalize(n+.56*(tilt-n*dot(n,tilt)));
	ALBEDO=rock*(1.-.32*rain_wetness);
	ROUGHNESS=.91-.31*rain_wetness;
	SPECULAR=.2;
	sun_specular=SPECULAR;
}
