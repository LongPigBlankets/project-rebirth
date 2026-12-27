shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/extent.gdshaderinc"
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/meadow_variation.gdshaderinc"

uniform sampler2D local_cover : hint_default_black, filter_linear, repeat_disable;
uniform vec3 cover_rect = vec3(0.,0.,1.);
uniform bool show_canopy = true;
#include "res://shaders/channel_bed.gdshaderinc"
uniform sampler2D grass : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D straw : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
#include "res://shaders/cliff.gdshaderinc"
uniform sampler2D granite : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D delta_map : filter_linear, repeat_disable;
uniform vec2 delta_origin;
uniform vec4 primary;
varying vec3 point;
varying vec3 slope;

uniform sampler2D road_table : filter_nearest, repeat_disable;
uniform sampler2D road_atlas : filter_linear, repeat_disable;

vec4 road_at(vec2 p, out float lanes) {
	vec2 cell=(p-FIELD)/64.;
	vec4 addr=textureLod(road_table,(floor(cell)+.5)/vec2(textureSize(road_table,0)),0.);
	lanes=round(addr.b*255.);
	if(addr.a==0.) return vec4(0.);
	vec2 px=round(addr.rg*255.)*65.+fract(cell)*64.;
	return textureLod(road_atlas,(px+.5)/vec2(textureSize(road_atlas,0)),0.);
}
#define PASS_ROADS
#include "res://shaders/ridge.gdshaderinc"

uniform sampler2D trail_atlas : filter_linear, repeat_disable;
uniform vec3 trail_rect = vec3(0.,0.,-1.);
vec4 trail(vec2 p) {
	vec2 px=(p-trail_rect.xy)*2.;
	if(trail_rect.z<0. || any(lessThan(px,vec2(0.))) || any(greaterThan(px,vec2(640.)))) return vec4(0.);
	px.y+=641.*trail_rect.z;
	return textureLod(trail_atlas,(px+.5)/vec2(textureSize(trail_atlas,0)),0.);
}

float ground(vec2 p) {
	float height=surface_level(p);
	vec4 cut=trail(p);
	height=mix(height,dot(cut.rg,vec2(2.55,652.8)),cut.a);
	vec2 uv=(p-delta_origin)/1024.0;
	if(all(greaterThan(uv,vec2(0.0))) && all(lessThan(uv,vec2(1.0)))) height+=textureLod(delta_map,uv,0.0).r;
	return height-0.035;
}

void vertex() {
	// Spend more vertices in the 300–1200 m band of a survey view.
	vec2 q=VERTEX.xz;
	vec2 p=survey_grid(q,CAMERA_POSITION_WORLD.xz);
	bool detail=VERTEX.y>.5;
	if(detail) p=trail_rect.xy+160.+q;
	point=vec3(p.x,ground(p),p.y);
	// Expose a real bed to the refracting water surface. Leave gameplay
	// elevations, the sea floor and the original carved valley untouched.
	vec4 river=regional_field(p);
	float bank=river.b-128.;
	float fill=estuary_at(p).r;
	if(bank<2.) point.y-=channel_depth(river,bank,fill)*(1.-smoothstep(-.8,1.6,bank));
	// The sea floor already slopes down offshore. Raise only submerged
	// deposits to the surveyed bar profile. The sand stays put as water moves.
	if(fill>.0) point.y=max(point.y,-.185-shoal_depth(fill));
	// Let the two grids overlap on untouched slopes, bury the coarse
	// surface before reaching the first cut or embankment.
	if(trail_rect.z>=0.) {
		vec2 r=abs(p-trail_rect.xy-160.);
		float rim=160.-max(r.x,r.y);
		point.y-=detail ? 10.*(1.-smoothstep(1.,7.,rim)) : 60.*smoothstep(8.,20.,rim);
	}
	VERTEX=point;
	float dx=ground(p+vec2(1,0))-ground(p-vec2(1,0));
	float dz=ground(p+vec2(0,1))-ground(p-vec2(0,1));
	slope=normalize(vec3(-dx,2.0,-dz));
	NORMAL=slope;
	sun_clouds=cloud_transmittance(point)*sunlight(point);
}

void fragment() {
	vec2 p=point.xz;
	// Let the detailed, carved valley mesh own its rectangle.
	if(p.x>-540.0 && p.x<468.0 && p.y>-300.0 && p.y<708.0) discard;
	vec3 n=normalize(slope);
	float hollow=ridge(p).g;
	vec3 facet=normalize(cross(dFdy(point),dFdx(point)));
	if(facet.y<0.) facet=-facet;
	n=normalize(mix(n,facet,.31*smoothstep(.26,.64,length(n.xz))));
	NORMAL=mat3(VIEW_MATRIX)*n;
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
	float shore=-coastal_reach(p);
	vec4 inlet=estuary_at(p);
	float salt=0.;
	float damp=0.;
	if(shore<80. || inlet.a>0. || inlet.r>0.) {
		float strand=inlet.b*255.-128.;
		float dune=26.*(fleck-.17)+2.*sin(p.x*.1);
		salt=1.-smoothstep(16.,45.,shore+dune);
		salt=max(salt,inlet.a*(1.-smoothstep(11.,38.,strand+dune+8.*(macro-.5))));
		float wash=1.6*shore_wash(p,primary)+grit.r*3.;
		// Water leaves a darker, glossy ribbon along the exposed sand.
		damp=max(1.-smoothstep(3.,7.5,shore-wash-tide_level/.093),inlet.a*(1.-smoothstep(3.,9.,strand-wash)));
		if(inlet.r>.0 && point.y<-.15) {
			float freeboard=point.y+.185-tide_at(-shore);
			float wet=1.-smoothstep(.04,.82,freeboard+.23*(macro-.5)+.08*(wash-1.));
			float deposit=smoothstep(.0,.2,-.15-point.y);
			damp=mix(damp,.16+.84*wet,deposit*smoothstep(.42,.80,inlet.r));
			salt=max(salt,deposit*smoothstep(.35,.78,inlet.r));
		}
		vec3 beach=vec3(0.59,0.44,0.29)*(0.48+0.55*grit.r+0.88*fleck+0.32*macro+0.08*patch)*(1.0-0.56*damp);
		land=mix(land,beach,salt);
	}
	vec4 field=regional_field(p);
	float bank=scalloped_bank(p,field,shore,macro,patch);
	float cobble=0.;
	float bar=0.;
	if(bank<19.) {
		cobble=texture(sand,p/2.1).r;
		bar=smoothstep(.32,.76,noise(p*.042+vec2(.54*patch))+.22*(macro-.5));
	}
	float silt=1.-smoothstep(.1,1.7+10.*bar+3.*macro,bank+4.9*(patch-.5)+2.4*(grit.g-.24));
	float reed=(1.-smoothstep(3.,42.,bank+23.*(macro-.42)))*smoothstep(3.,42.,shore);
	// Wet silt grades into sand around the seaward side of each lip.
	reed*=1.-inlet.a;
	silt*=1.-inlet.a*.92;
	land*=mix(vec3(1.),vec3(.59,.86,.61),reed);
	vec3 stones=mix(vec3(.24,.206,.146),vec3(.178,.174,.149),patch);
	stones*=(.28+grit.r+fleck+1.18*cobble)*(.62+.38*smoothstep(.0,2.4,bank));
	land=mix(land,stones,silt);
	// Leave level shelves in turf. The first stones break through along
	// shoulders, then exposed faces take over beyond the walking grade.
	vec2 local=(p-cover_rect.xy)/cover_rect.z;
	vec2 margin=min(local,1.-local);
	vec3 cover=texture(local_cover,local).rgb*smoothstep(.0,.045,min(margin.x,margin.y));
	float grade=length(n.xz)/max(.08,n.y);
	float upland=smoothstep(24.,65.,point.y);
	land*=mix(vec3(1.),vec3(.77,.94,.79)+.12*patch,upland);
	if(bank>0. && shore>20. && (grade>.09 || point.y>105. || cover.b>.03)) {
		vec3 axis=pow(abs(n),vec3(3.));
		axis/=dot(axis,vec3(1.));
		float fold=noise(p*.007+vec2(3.7,1.2));
		float shear=noise(p*.018+vec2(fold,1.2));
		float plane=point.y+dot(p,vec2(.096,-.049))+23.*fold+5.*shear;
		// Lean the beds, then split them again at a different angle. Large
		// blocks and small chips share the same packed, mipmapped surface.
		vec3 q=vec3(point.x-.24*point.y,plane,point.z+.31*point.y);
		q+=vec3(fold*6.-shear*3.,macro*1.6,fold*5.+shear*3.);
		vec3 large,small;
		vec2 block=broken_stone(q/vec3(102.,296.,88.),axis,large);
		vec2 chips=broken_stone((point+vec3(.34,-.11,-.12)*point.y)/vec3(29.,39.,24.),axis,small);
		float ragged=.48*(macro-.5)+.21*(block.y-.5)+.21*(patch-.5);
		float rock=smoothstep(.18,.39,grade+ragged)*smoothstep(.09,.18,grade);
		float scree=smoothstep(.12,.87,cover.b+.74*ragged)*(.58+.42*smoothstep(.035,.19,grade));
		rock=max(rock,scree);
		rock=max(rock,smoothstep(105.,145.,point.y+ragged*48.));
		float face=smoothstep(.28,.56,grade+ragged);
		// Let turf and gravel follow benches partway up the lower range.
		float bench=(1.-smoothstep(.40,.91,grade+ragged))*(1.-smoothstep(78.,133.,point.y));
		rock*=1.-.73*bench*smoothstep(.32,.65,fold+.41*(macro-.5));
		// Fans of broken stone and turf climbing into hollows at the toe.
		float apron=smoothstep(.49,.79,n.y+.17*(patch-.5)+.21*(macro-.5));
		apron*=(1.-smoothstep(74.,138.,point.y))*smoothstep(129.,143.,field.a);
		rock*=1.-.92*apron*smoothstep(.11,.76,shear+.54*hollow);
		// At a distance, tiny cuts in a sheer wall catch the midday sun
		// as bright streaks. Keep broad fractures, soften the finer tilt.
		float distant=smoothstep(180.,610.,distance(CAMERA_POSITION_WORLD,point));
		vec3 detail=mix(small,1.06*large+mix(.55,.28,distant)*small,face);
		detail.y*=1.-.52*distant*(1.-smoothstep(.14,.63,n.y));
		vec3 granite_n=normalize(n+.77*(detail-n*dot(n,detail)));
		// Mineral beds run across the whole wall. Break them into displaced
		// sections where near-vertical joints cut across the bedding.
		vec3 beds=strata(point,fold,shear,macro);
		vec3 bed=granite_face(q/vec3(79.,96.,70.),axis);
		vec3 rubble=granite_face((point+vec3(.49,0.,-.32)*point.y)/vec3(16.,23.,19.),axis);
		vec3 grain=mix(rubble,bed,face*(.31+.48*fold));
		float tone=.49+.63*(beds.r-.46)+.22*(block.y-.5)+.12*(macro-.5)-.08*beds.g*face;
		// Fragments of pale quartz follow the finer cracks across darker rock.
		float quartz=smoothstep(.67,.91,beds.b)*smoothstep(.31,.54,rubble.r);
		vec3 stone=mineral_colour(tone)*(.39+2.78*grain);
		float rust=smoothstep(.57,.85,.52*beds.b+.26*macro+.22*fold);
		stone*=mix(vec3(1.),vec3(1.37,.97,.65),rust);
		stone+=vec3(.082,.078,.067)*quartz;
		stone*=mix(1.,.43,beds.g*face)*(.59+.58*chips.x)*(.53+.61*block.x);
		// High gullies retain drifts. Exposed vertical spurs shed snow
		// even above the snow line, with small caps on upward-facing ledges.
		float shelter=.61*n.y+.39*granite_n.y;
		float drift=point.y+24.*(fold-.5)+23.*(macro-.5)+29.*(.5-block.y)+38.*hollow;
		float snow=smoothstep(173.,195.,drift+52.*(shelter-.71)+42.*(bed.r-.25));
		snow*=smoothstep(.52,.77,shelter+.18*(.5-block.y)+.08*(patch-.5)+.36*(bed.r-.25)+.17*hollow);
		stone=mix(stone,vec3(.55,.61,.68)*(.81+.21*block.x),snow);
		land=mix(land,stone,rock);
		NORMAL=mat3(VIEW_MATRIX)*normalize(mix(n,granite_n,rock*(1.-.84*snow)));
	}
	float shade=cover.g*.61+(show_canopy ? cover.r*.80 : 0.);
	land*=(1.-min(.9,shade))*(1.-.62*hollow);
	vec4 track=trail(p);
	if(track.b>0. && track.a>.02){
		float gravel=texture(granite,p/2.4).g;
		float edge=smoothstep(.04,.76,track.b+.54*(patch-.5)+.63*(gravel-.22));
		vec3 dust=vec3(.287,.202,.126)*(.19+.84*grit.r+.9*gravel+.44*macro+.23*patch);
		dust*=.41+.59*track.b;
		land=mix(land,dust,edge*track.a);
		NORMAL=normalize(mix(NORMAL,mat3(VIEW_MATRIX)*n,edge));
	}
	float lanes=0.;
	vec4 road=past_border(p)>0. ? vec4(0.) : road_at(p,lanes);
	float offset_m=abs(road.b*25.5-12.8);
	float aa=clamp(length(fwidth(p))*.46,.03,1.);
	if(lanes==3.) {
		// Works roads and yards. The blue channel holds the wear itself:
		// tarmac above .55, trodden earth and broken stone below, zero for turf.
		if(road.a>.02 && road.b>.0) {
			float gravel=texture(granite,p/1.8).g;
			float mottle=.53+.68*grit.r+.9*gravel+.35*patch;
			float wear=road.b+.13*(patch-.5)+.16*(gravel-.24);
			vec3 earth=mix(vec3(.25,.165,.095),vec3(.21,.185,.15),smoothstep(.35,.7,macro))*mottle;
			earth*=.80+.42*road.b;
			vec3 asphalt=vec3(.074,.076,.075)*mottle*(.86+.3*macro);
			// Old seams and frost cracks, filled with dust and moss.
			vec2 seam=abs(fract(p/vec2(7.3,8.9)+.24*vec2(noise(p*.23),noise(p*.19+7.)))-.5);
			float crack=1.-smoothstep(.0,.011+aa*.05,min(seam.x,seam.y));
			crack=max(.55*crack,smoothstep(.70,.86,.62*noise(p*.41+vec2(3.1*macro))+.38*noise(p*1.7)+.5*(gravel-.24)));
			asphalt=mix(asphalt,earth*vec3(.72,.86,.62),.62*crack*(1.-smoothstep(.1,.5,aa)));
			vec3 worn=mix(earth,asphalt,smoothstep(.545,.60+aa*.1,road.b+.07*(gravel-.24)+.05*(patch-.5)));
			float cover_mix=smoothstep(.09,.34,wear)*smoothstep(.0,.06,road.b)*road.a;
			land=mix(land,worn,cover_mix);
			NORMAL=normalize(mix(NORMAL,mat3(VIEW_MATRIX)*n,cover_mix));
		}
	} else if(lanes>0. && road.a>.02) {
		float gravel=texture(granite,p/1.8).g;
		float texture_mix=.53+.68*grit.r+.9*gravel+.35*patch;
		vec3 dirt=vec3(.25,.155,.081)*texture_mix;
		float half_width=lanes==1. ? 2.25 : (lanes==2. ? 4.25 : 7.75);
		float verge=1.-smoothstep(half_width-.45,half_width+1.,offset_m+.55*(patch-.5)+.48*(gravel-.2));
		if(lanes==1.) {
			float ruts=1.-smoothstep(.16,.42+aa,abs(offset_m-.85));
			dirt*=.84+.32*ruts+.2*(macro-.5);
		} else {
			vec3 pavement=vec3(.059,.063,.065)*texture_mix;
			float line=.10+aa;
			float border=1.-smoothstep(.0,line,abs(offset_m-half_width+.56));
			float centre=1.-smoothstep(.0,line,offset_m);
			float dash=1.-smoothstep(.0,line,abs(offset_m-3.5));
			if(lanes>2. && fract(dot(p,vec2(.109,.081)))<.46) border=max(border,dash);
			float paint=min(1.,.17/line)*(.74+.22*patch);
			pavement=mix(pavement,vec3(.75,.73,.62),border*paint);
			pavement=mix(pavement,vec3(.91,.58,.16),centre*paint);
			dirt=mix(dirt*.65,pavement,1.-smoothstep(half_width-.25-aa,half_width+aa,offset_m));
		}
		land=mix(land,dirt,verge*road.a);
		NORMAL=normalize(mix(NORMAL,mat3(VIEW_MATRIX)*n,verge*road.a));
	}
	ALBEDO=land*(1.0-0.32*rain_wetness);
	ROUGHNESS=0.9-0.53*max(damp*salt,rain_wetness*0.68);
	sun_specular=0.23+0.15*damp;
	SPECULAR=sun_specular;
}
