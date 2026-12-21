shader_type spatial;
#include "res://shaders/extent.gdshaderinc"
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/meadow_variation.gdshaderinc"
#include "res://shaders/cliff.gdshaderinc"
uniform bool river_stone=false;
varying vec3 point;
varying vec3 face;
varying vec3 stone;
varying float edge;

void vertex() {
	vec3 origin=MODEL_MATRIX[3].xyz;
	// Derive colour and grain from the anchor, independent of batch order,
	// clearings and the camera. Large outcrops share more of the local tone.
	float id=hash(floor(origin.xz*16.));
	float body=smoothstep(2.5,6.,length(MODEL_MATRIX[0].xyz));
	float value=mix(id,noise(origin.xz*.019),.26);
	// Give the split planes a slightly different pitch on each boulder.
	float shear=.31*(id-.5);
	VERTEX.x+=shear*VERTEX.y;
	NORMAL.y-=shear*NORMAL.x;
	stone=vec3(value,id,body);
	// Fade the edge tint before the simplified mesh drops the inner vertices.
	edge=mix(COLOR.r,.28,smoothstep(32.,76.,distance(CAMERA_POSITION_WORLD,origin)));
	point=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	face=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	sun_clouds=cloud_transmittance(point);
}

void fragment() {
	vec3 n=normalize(face);
	vec3 w=pow(abs(n),vec3(4.));
	w/=dot(w,vec3(1.));
	vec3 q=point+stone.y*vec3(31.,-17.,23.);
	q.y+=.17*q.x-.24*q.z;
	vec3 tilt;
	vec2 relief=broken_stone(q/vec3(11.,17.,9.),w,tilt);
	vec3 grain=granite_face(q/vec3(2.6,3.4,3.),w);
	vec3 bed=granite_face((point-vec3(.25,0.,.33)*point.y)/mix(11.,29.,stone.z),w);
	// Split faces expose brighter minerals along chipped edges. Darken
	// seams and damp feet without baking any fixed light direction.
	float vein=smoothstep(.31,.58,bed.r+.08*(relief.y-.5));
	float value=stone.x;
	if(stone.z>.0) {
		float fold=noise(point.xz*.007+vec2(3.7,1.2));
		float shear=noise(point.xz*.018+vec2(fold,1.2));
		vec3 local=strata(point,fold,shear,meadow_macro(point.xz));
		value=mix(value,local.r-.10*local.g,.79*stone.z);
	}
	value+=.17*(bed.r-.22)+.03*edge;
	vec3 rock=mineral_colour(value)*(.405+1.56*grain+1.06*bed);
	rock+=vec3(.068,.060,.050)*vein+vec3(.003)*edge;
	// Ground contact and mineral flecks, with more texture than the
	// smoother, weathered top. Keep the dark stones readable in shade.
	float grit=smoothstep(.20,.48,grain.r)*smoothstep(.27,.55,bed.r);
	rock+=vec3(.070,.062,.05)*grit;
	// Read the same height field as the slope so the dark foot follows
	// the hillside even when the block itself is tilted.
	float height=dot(regional_field(point.xz).rg,vec2(1.,256.))*.01-16.;
	float exposed=smoothstep(.0,mix(.48,1.65,stone.z),point.y-height+.13*(grain.r-.25));
	rock*=mix(vec3(.18,.21,.15),vec3(1.),exposed)*(.65+.43*relief.x);
	NORMAL=mat3(VIEW_MATRIX)*normalize(n+.62*(tilt-n*dot(n,tilt)));
	float wet=rain_wetness;
	if(river_stone) {
		wet=max(wet,1.-smoothstep(.08,.42,point.y-height+.12*(grain.g-.25)));
		rock*=vec3(.82,.9,.89)*(.83+.45*relief.x);
	}
	ALBEDO=rock*(1.-.32*wet);
	ROUGHNESS=clamp(.87-.13*edge-.11*vein-.36*wet,.34,.94);
	SPECULAR=.18+.04*edge+(river_stone ? .22*wet : 0.);
	sun_specular=SPECULAR;
}
