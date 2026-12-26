shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/extent.gdshaderinc"
#include "res://shaders/sunlight.gdshaderinc"

#include "res://shaders/meadow_variation.gdshaderinc"
#include "res://shaders/channel_bed.gdshaderinc"
#include "res://shaders/hydraulics.gdshaderinc"
#include "res://shaders/river_shoals.gdshaderinc"
#include "res://shaders/surface_water.gdshaderinc"
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
#include "res://shaders/river_reflections.gdshaderinc"
uniform bool local_reflections=true;
uniform vec4 swell[12]; // Wave vector, wrapped phase and amplitude (Swash).
uniform sampler2D ripples : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D foam : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 drift;
varying vec3 point;
varying vec2 gradient;
varying float crest;

// A single mesh follows the channel grade inland and Swash offshore.
// The swell loses height over the last 80 m of an estuary.
float salt_fraction(float reach,float bank) {
	float mouth=1.-smoothstep(0.,14.,bank);
	return mix(1.,smoothstep(-78.,56.,reach),mouth);
}
void vertex() {
	vec2 p=survey_grid(VERTEX.xz,CAMERA_POSITION_WORLD.xz);
	vec4 field=regional_field(p);
	float bank=field.b-128.;
	float reach=coastal_reach(p);
	float sea=salt_fraction(reach,bank);
	float stage=dot(field.rg,vec2(1.,256.))*.01-16.-.035;
	float wave=0.;
	gradient=vec2(0.);
	if(reach>-84.) {
		float shoal=1.-smoothstep(0.,80.,reach);
		for(int i=0;i<12;i++) {
			vec4 c=swell[i];
			float phase=dot(c.xy,p)+c.z+shoal*(2.5-.05*reach);
			wave+=c.w*sin(phase);
			gradient+=c.w*cos(phase)*(c.xy+vec2(0.,.065*shoal));
		}
		wave*=sea;
		gradient*=sea;
		stage=mix(stage,-.15,smoothstep(-65.,-20.,reach));
	}
	crest=wave;
	wave*=mix(.82,1.+rain_amount*.68,smoothstep(0.,15.,reach));
	if(bank<1. && reach<0.) {
		vec4 hydro,quality;
		sample_reach(p,hydro,quality);
		stage+=hydro.z*quality.a*smoothstep(0.,3.,-bank);
		// Short wind waves survive on quiet lakes. Current ripples die at the lip.
		wave+=.018*sin(dot(p,vec2(.68,.92))-drift.y*TAU)*smoothstep(0.,2.,-bank)*(1.-sea);
	}
	stage+=tide_at(reach);
	point=vec3(p.x,stage+wave,p.y);
	VERTEX=point;
	NORMAL=normalize(vec3(-gradient.x,1.,-gradient.y));
	sun_clouds=cloud_transmittance(point);
}

vec3 refracted_bed(vec2 uv,vec2 shift,float front,mat4 inv_proj) {
	vec2 ray=clamp(uv+shift,vec2(.001),vec2(.999));
	float raw=textureLod(depth_tex,ray,0.).r;
	if(-view_from_depth(ray,raw,inv_proj).z < front-.03) ray=uv;
	return textureLod(screen_tex,ray,0.).rgb;
}

void fragment() {
	vec2 p=point.xz;
	if(p.x>-540. && p.x<468. && p.y>-300. && p.y<708.) discard;
	float reach=coastal_reach(p);
	vec4 field=regional_field(p);
	float bank=field.b-128.;
	if(reach< -22. && bank>1.) discard;
	float macro=meadow_macro(p);
	float patch=meadow_patch(p,macro);
	bank=scalloped_bank(p,field,-reach,macro,patch);
	vec4 tide=estuary_at(p);
	float marine=salt_fraction(reach,bank);
	float level=tide_at(reach);
	float over_bar=shoal_depth(tide.r)+point.y+.185;
	float depth=.093*reach+point.y+.185;
	if(reach<0. && bank>=0. && (reach< -22. || depth<0.)) discard;
	float far_fade=smoothstep(22.,700.,distance(CAMERA_POSITION_WORLD,point));
	vec2 chop=texture(ripples,p/18.0-drift).rg*2.0-1.0;
	chop+=0.60*(texture(ripples,p.yx/6.2+drift.yx*2.0).rg*2.0-1.0);
	chop+=0.35*(texture(ripples,p/1.8-drift*3.0).rg*2.0-1.0);
	vec2 slope=gradient+chop*mix(0.23+0.11*rain_amount,0.05,far_fade);
	float patches=texture(foam,p/vec2(89.0,57.0)+drift*2.0).b;
	// Inland reaches replace every marine contribution. Skip the swell
	// optics and foam samples there, including on the reservoir.
	float sandbar=0.;
	float swash=0.;
	float froth=0.;
	vec3 bank_sand=vec3(0.);
	vec3 colour=vec3(0.);
	float roughness=0.;
	sun_specular=.38;
	if(reach>-310. || tide.r>0.) {
		float strand=mix(reach,128.-tide.b*255.,tide.a);
		float inlet=1.-smoothstep(-10.,22.,bank);
		// Shoaling waves turn around the headlands. Use the same swash test on
		// either side of the old shoreline so there is no seam at a hooked lip.
		float apron=.085*strand+point.y+.185;
		strand+=level/.093;
		depth=mix(depth+inlet*2.,apron,tide.a);
		// The opaque terrain depth hides the water where the bed emerges.
		// Match the foam and the shallow-water colour to that same fixed bed.
		depth=mix(depth,over_bar,smoothstep(.42,.89,tide.r));
		vec2 churn=p+chop*0.62;
		float bubbles=texture(foam,churn/3.5-drift*2.0).r;
		float streak=texture(foam,churn/vec2(23.0,11.0)-drift).b;
		float backwash=texture(foam,p/vec2(10.5,4.3)+drift.yx).b;
		float edge=depth+0.1*chop.y+0.33*(streak-0.5)+0.12*(bubbles-0.34);
		if(edge<.075 && depth<.17 && bank>=0.) discard;
		froth=1.0-smoothstep(0.03,0.26+0.35*backwash,edge);
		float roller=sin((strand*0.34-dot(swell[0].xy,vec2(p.x,0.0))-swell[0].z)+streak*1.8+chop.x+2.2*sin(p.x*0.045)+1.8*patches);
		froth+=smoothstep(0.49,1.0,roller)*(1.0-smoothstep(2.0,5.0,depth))*smoothstep(0.2,0.8,streak);
		froth+=smoothstep(0.24,0.48,crest+0.11*chop.y)*smoothstep(0.38,0.83,backwash)*(0.16+rain_amount)*smoothstep(0.44,0.72,patches)*(1.0-far_fade);
		froth=clamp(froth*(0.58+bubbles+0.36*streak),0.0,1.0);
		vec3 sea=mix(vec3(0.037,0.29,0.24),vec3(0.004,0.047,0.085),smoothstep(0.5,9.2,depth+1.7*streak));
		sea=mix(vec3(0.46,0.39,0.24),sea,smoothstep(-0.10,1.12,depth));
		sea*=mix(0.66,1.20,patches)*mix(0.79,1.12,streak)*(1.0-0.38*rain_amount);
		// The plume follows the final bend of the river. Turbulence breaks up
		// its outer edge without carrying the deep colour over the sandbars.
		float tongues=texture(foam,p/vec2(38.,89.)+.022*chop+.14*patches+drift).b;
		float fan=clamp(tide.g+tide.g*(1.-tide.g)*(1.12*(tongues-.5)+.48*(patches-.5)),0.,1.);
		sandbar=clamp(tide.r*(1.+.14*(macro+patch-1.)-.32*level),0.,1.);
		froth*=1.-smoothstep(.06,.77,max(fan,inlet*(1.-marine)));
		froth*=1.-.82*smoothstep(.2,.77,sandbar);
		// Where a submerged crest faces the swell, a broken line of foam
		// outlines the bar. The lee and sheltered inner channel stay quiet.
		float spill=smoothstep(.70,.96,sandbar)*smoothstep(-35.,28.,reach);
		swash=smoothstep(.52,.82,tide.r)*(1.-smoothstep(.04,.38,over_bar+.24*(streak-.5)));
		froth=max(froth,swash*smoothstep(.26,.79,bubbles+.21*backwash+.21*patches));
		froth=max(froth,.54*spill*smoothstep(.48,.73,backwash+.24*(bubbles-.5)+.2*crest));
		vec3 plume=mix(vec3(.016,.088,.101),vec3(.033,.132,.121),smoothstep(.18,.88,tongues+.46*(patches-.5)));
		sea=mix(sea,plume*(.72+.36*streak+.19*patches),fan*.93);
		bank_sand=mix(vec3(.058,.222,.187),vec3(.46,.36,.205),smoothstep(.76,1.,sandbar));
		bank_sand*=.68+.38*macro+.25*patch+.19*(streak-.5)-.25*rain_wetness;
		sea=mix(sea,bank_sand,smoothstep(.16,.99,sandbar));
		colour=mix(sea,vec3(.89,.97,1.),froth);
		roughness=mix(.23+.18*far_fade+.06*rain_amount,.65,froth);
		sun_specular=mix(.38,.16,froth);
	}
	float spec=.16;
	vec3 light=vec3(0.);
	if(bank<0. && reach<56.) {
		vec4 hydro,quality;
		sample_reach(p,hydro,quality);
		vec2 survey=current_at(p);
		vec2 velocity=mix(survey*1.18,hydro.xy,quality.a);
		float channel=smoothstep(.12,.74,length(survey));
		vec3 churn=river_spray(p+.11*chop,velocity);
		vec2 wake=wake_at(p+.14*chop+.54*(churn.rg-.5)+.22*(patch-.5))*channel;
		float mixing=max(smoothstep(.09,.75,quality.r)*quality.a,.58*wake.r);
		// A ford is a shallow gravel riffle. Soften its optical edge along
		// the current, leaving the crossing's depth and navigation intact.
		float shoal=1.-smoothstep(12.,128.,field.a);
		vec4 full=field;
		full.a=128.;
		float column=mix(channel_depth(full,bank,tide.r),hydro.w,quality.a);
		float bar=0.;
		if(field.a<127.9) {
			float gravel=noise(.037*p+.54*macro);
			bar=clamp(shoal*(.63+.5*gravel+.21*patch),0.,1.);
			column=mix(column,min(column,.71+.78*gravel+.38*macro),bar*(1.-quality.a));
			mixing=max(mixing,.15*bar*smoothstep(.56,.86,churn.b+.24*gravel));
		}
		column=max(.0,column+level)*smoothstep(-.03,.85,-bank);
		column=max(column,smoothstep(0.,16.,reach)*min(2.4,over_bar));
		column=max(.015,column+(.24*macro+.14*patch-.19)*smoothstep(.32,1.,column));
		vec2 fine=vec2(0.);
		float white=0.;
		float glint=0.;
		if(far_fade<1.) surface_motion(p+.79*churn.gb+.37*chop+vec2(patch,macro),velocity,river_phase,mixing,fine,white,glint);
		float detail=1.-smoothstep(30.,210.,distance(CAMERA_POSITION_WORLD,point));
		vec2 river_slope=(fine*.31*detail+chop*(.13+.09*rain_amount+.11*wake.r)
			+(churn.rg-.5)*(.18+.52*mixing)*channel)*smoothstep(.025,.35,column);
		white=max(white,smoothstep(.24,.89,wake.r*(.48+.82*churn.r+.5*churn.b+.43*(patch-.42)))*(.31+.65*churn.r));
		white=clamp(white*(.40+.42*churn.g+.2*churn.r),0.,.87);
		white=max(white,swash*froth);
		vec2 load=water_load(quality)*quality.a;
		float silt=clamp(wake.g*(.45+.42*macro+.2*churn.b)+rain_wetness*.22*channel+load.r,0.,1.);
		vec3 tint=mix(vec3(.043,.163,.122),vec3(.008,.059,.064),1.-exp(-column*.72));
		tint=mix(tint,bank_sand,smoothstep(.13,1.,sandbar));
		tint=mix(tint,vec3(.15,.127,.061),silt*(sediment_max_haze+.43*wake.g));
		tint=mix(tint,pollution_colour,load.g*.92);
		tint*=.63+.40*macro+.23*patch+.21*(patches-.5)-.24*rain_wetness;
		vec3 bottom=refracted_bed(SCREEN_UV,river_slope*.018*smoothstep(.03,.4,column),-VERTEX.z,INV_PROJECTION_MATRIX);
		bottom*=mix(vec3(1.),vec3(.41,.85,.79),bar);
		float transmission=exp(-column*(.78+load.g*3.+silt*.65));
		float river=1.-marine;
		// Fade only into actual sea water; on an inland bank taper to the bed.
		if(reach>0.) river*=1.-smoothstep(-1.-.7*reach,0.,bank);
		light=((bottom*transmission*.91+tint*(1.-transmission)*.16)*(1.-white)
			+vec3(.034,.062,.059)*glint*detail*(1.-load.g*.8))*river;
		colour=mix(colour,mix(tint*(1.-transmission),vec3(.65,.76,.72),white*.9),river);
		roughness=mix(roughness,.13+.08*far_fade+.33*white+.12*load.g,river);
		spec=mix(spec,.24*smoothstep(0.,.35,column),river);
		sun_specular=mix(sun_specular,.35,river);
		slope=mix(slope,river_slope,river);
		// Near the viewer use the detailed valley's reflection trace for
		// overhanging trees and stones. Fall back to the weather sky.
		if(local_reflections && detail>.01) {
			vec3 normal=mat3(VIEW_MATRIX)*normalize(vec3(-slope.x,1.,-slope.y));
			vec4 hit=trace_reflection(VERTEX,reflect(normalize(VERTEX),normal),PROJECTION_MATRIX,INV_PROJECTION_MATRIX,25);
			float fresnel=pow(1.-clamp(dot(normal,VIEW),0.,1.),4.);
			float weight=hit.a*detail*river*(.15+.72*fresnel)*(1.-white);
			colour*=1.-weight;
			light=mix(light,hit.rgb,weight);
			spec*=1.-weight;
		}
	}
	NORMAL=mat3(VIEW_MATRIX)*normalize(vec3(-slope.x,1.,-slope.y));
	ALBEDO=colour;
	EMISSION=light;
	ROUGHNESS=roughness;
	SPECULAR=spec;
}
