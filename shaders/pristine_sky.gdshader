shader_type sky;
// The "Pristine" look's sky (lighting_controller.gd): deep blue overhead, pale and hazy at
// the mountains, the sun's disc and glow, and fair-weather clouds on a layer a kilometre
// up (clouds.gdshaderinc), the same layer whose shadows cross the land. Its colours come
// from the lighting controller, so dawn, dusk and moonlit night follow the day.
render_mode use_quarter_res_pass;
uniform vec3 zenith : source_color = vec3(0.24,0.43,0.72);
uniform vec3 horizon : source_color = vec3(0.71,0.80,0.86);
// The warm band low around the sun at dawn and dusk.
uniform vec3 glow_color : source_color = vec3(1.0,0.78,0.52);
uniform float glow_amount = 0.0;
uniform vec3 ground_color : source_color = vec3(0.30,0.33,0.28);
uniform float energy = 1.0;
uniform float sun_size = 0.9995; // cosine of the disc's angular radius
uniform float sun_strength = 22.0;
uniform float haze = 0.55; // brightening toward the horizon, most around the sun
// The clouds are drawn as seen from the valley: the camera moves little against clouds a
// kilometre up, and a sky that followed it would redraw its lighting at every move.
uniform vec3 cloud_eye = vec3(100.0, 0.0, 100.0);
uniform vec3 cloud_lit : source_color = vec3(1.0,0.98,0.95);
uniform vec3 cloud_shade : source_color = vec3(0.58,0.64,0.73);
// How far toward a cloudy day's thick grey cloud the sky has turned (0 to 1), toward a
// day of full cloud's even grey deck, and how hard it rains under it.
uniform float overcast = 0.0;
uniform float deck = 0.0;
uniform float rain = 0.0;
// How much bluer the low sky is drawn on a clear day (0 to 2), as seen only.
uniform float horizon_blue = 0.0;
// The sunset round the sun (lighting_controller.gd, 0 to 1 each), as seen: the sun's glare,
// rays through gaps in the clouds, clouds lit from the side and below, and the earth's
// shadow with the Belt of Venus opposite the sun.
uniform float sun_glare = 0.0;
uniform float sun_rays = 0.0;
uniform float cloud_sunset = 0.0;
uniform float venus_belt = 0.0;
uniform float stars = 0.0;
// The sky lights the scene through its cubemap (ambient light and reflections): there it
// is drawn light_boost times brighter, so the fill it gives is set apart from how bright
// it looks (AgX bleaches a sky drawn as bright as the light it gives).
uniform float light_boost = 1.0;
// How saturated the sky looks, apart from the light it gives: the fill keeps the designed
// colours (a deeper blue fill would turn shade on green grass teal).
uniform float seen_saturation = 1.0;
// And turned this far (radians) round the grey axis toward blue, as seen: the designed
// colours lean cyan.
uniform float seen_hue = 0.0;
#define CLOUD_SKY
#include "res://shaders/clouds.gdshaderinc"

float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }

// The sky as seen: deeper than the light it gives, most low down (the designed colours are
// pale there), and turned toward blue; overhead a clear sky is blue, not azure. Only the
// sky: deepened with it, a cloud's grey shade turned blue and read as sky through thin cloud.
vec3 seen_sky(vec3 c,float h) {
	float deepen=mix(seen_saturation,mix(1.0,seen_saturation,0.1),smoothstep(0.1,0.8,h));
	c=max(mix(vec3(dot(c,vec3(0.2126,0.7152,0.0722))),c,deepen),vec3(0.0));
	vec3 grey_axis=vec3(0.57735);
	return max(c*cos(seen_hue)+cross(grey_axis,c)*sin(seen_hue)+grey_axis*dot(grey_axis,c)*(1.0-cos(seen_hue)),vec3(0.0));
}

void sky() {
	vec3 dir=EYEDIR;
	float up=dir.y;
	vec3 sun=LIGHT0_ENABLED ? LIGHT0_DIRECTION : vec3(0.0,1.0,0.0);
	float to_sun=max(dot(dir,sun),0.0);
	// Rayleigh-like gradient: blue overhead, pale and bright in the lowest few degrees.
	// Seen on a clear day, the low sky is drawn as if a little higher, with less of the
	// pale haze: bluer down to the hills. The light the sky gives keeps its colours.
	float h=clamp(up,0.0,1.0);
	float blue=AT_CUBEMAP_PASS ? 0.0 : horizon_blue;
	vec3 color=mix(horizon,zenith,pow(h+blue*0.16*(1.0-h)*(1.0-h),0.45));
	// Rays: where clouds stand between the air and a low sun, the air behind them lies in
	// their shadow, in shafts that seem to spread from the sun. Along the view ray, through
	// the haze under the clouds (densest near the ground), how much of the air does the sun
	// reach past them? (The same test that casts their shadows on the land.)
	float shafts=1.0;
	float near_sun=smoothstep(0.55,0.95,to_sun);
	if(!AT_CUBEMAP_PASS && sun_rays>0.0 && near_sun>0.0 && cloud_layer.z<0.999 && sun.y>0.01) {
		float reached=0.0;
		float air=0.0;
		for(int i=0;i<16;i++) {
			float f=(float(i)+0.5)/16.0;
			vec3 at=cloud_eye+dir*(f*f*14000.0);
			if(at.y>=cloud_layer.x) break;
			float thick_air=exp(-at.y/1500.0);
			vec2 under_sun=at.xz+sun.xz/sun.y*(cloud_layer.x-at.y);
			reached+=(1.0-smoothstep(cloud_layer.z-0.08,cloud_layer.z+0.08,cloud_mix(textureLod(cloud_noise,(under_sun+cloud_offset)/cloud_layer.y,1.0).rg)))*thick_air;
			air+=thick_air;
		}
		if(air>0.0) shafts=mix(1.0,mix(0.25,1.25,reached/air),sun_rays*near_sun);
	}
	// Mie haze: the air brightens toward the horizon and most of all around the sun.
	color+=horizon*haze*pow(1.0-h,6.0)*0.35*max(1.0-0.85*blue,0.0);
	color+=mix(horizon,glow_color,glow_amount)*haze*pow(to_sun,8.0)*0.55*shafts;
	color=mix(color,glow_color,glow_amount*pow(1.0-h,3.0)*(0.35+0.65*pow(to_sun,2.0))*mix(1.0,shafts,0.6));
	// Opposite the setting sun: the earth's shadow rises from the horizon as a dusky blue
	// band, under a pink one, the Belt of Venus.
	if(!AT_CUBEMAP_PASS && venus_belt>0.0) {
		float anti=smoothstep(0.0,0.85,dot(normalize(dir.xz+vec2(1e-5)),-normalize(sun.xz+vec2(1e-5))));
		float lum=dot(color,vec3(0.2126,0.7152,0.0722));
		color=mix(color,vec3(1.0,0.66,0.72)*lum*1.45,exp(-pow((h-0.14)/0.08,2.0))*anti*venus_belt*0.6);
		color=mix(color,vec3(0.42,0.47,0.66)*lum*1.2,(1.0-smoothstep(0.015,0.08,h))*anti*venus_belt*0.65);
	}
	// Under a deck of cloud no blue shows, even at the horizon: the haze there is grey.
	color=mix(color,vec3(dot(color,vec3(0.2126,0.7152,0.0722))),deck*0.85);
	// Fair-weather clouds: the layer where this ray meets it. Sunlit where a cloud thins
	// toward the sun, grey-blue where it thickens (a step toward the sun across the
	// layer), with darker middles; fine detail overhead, fading with distance (it would
	// shimmer); far clouds thin into the haze at the horizon.
	float clouded=0.0;
	vec3 cloud_seen=vec3(0.0);
	// As seen, a cloud's shade is a more neutral grey than the light it gives.
	vec3 shade_tone=AT_CUBEMAP_PASS ? cloud_shade : mix(vec3(dot(cloud_shade,vec3(0.2126,0.7152,0.0722))),cloud_shade,0.55);
	if(up>0.0 && cloud_layer.z<0.999) {
		float reach=(cloud_layer.x-cloud_eye.y)/max(up,0.02);
		vec2 p=cloud_eye.xz+dir.xz*reach;
		vec2 uv=(p+cloud_offset)/cloud_layer.y;
		float near=1.0-smoothstep(2500.0,9000.0,reach);
		// Finer octaves overhead make the heaps lumpy; as seen, two more raise billows a few
		// metres across and fray the edges (the lighting sky needs none of it).
		float n1=texture(cloud_noise,uv*3.7+vec2(0.37,0.61)).r-0.5;
		float n2=texture(cloud_noise,uv*9.3+vec2(0.71,0.13)).r-0.5;
		float fine=0.0;
		float n3=0.0;
		// How many of the noise's features (about 68 texels across) a pixel spans: an
		// octave's billows fade before they shrink under about ten pixels, where they would
		// only speckle (far, or seen at a slant).
		float per_px=length(fwidth(uv))*512.0/68.0;
		float keep2=1.0-smoothstep(0.04,0.12,per_px*9.3);
		float keep3=1.0-smoothstep(0.04,0.12,per_px*23.0);
		if(!AT_CUBEMAP_PASS) {
			n3=texture(cloud_noise,uv*23.0+vec2(0.19,0.83)).r-0.5;
			fine=(n3*0.05+(texture(cloud_noise,uv*51.0+vec2(0.53,0.29)).r-0.5)*0.025)*keep3;
		}
		float d=cloud_mix(texture(cloud_noise,uv).rg)+(n1*0.22+n2*0.1+fine)*near;
		// As seen, cumulus have defined edges, as crisp as the pixels allow (soft only where a
		// pixel spans many billows), and low clouds stay solid down to the last degree or two,
		// fading into the haze instead (below). The lighting sky keeps its soft edges and
		// thins its low clouds out, so the light it gives does not change.
		float edge=AT_CUBEMAP_PASS ? mix(0.24,0.06,near) : max(mix(0.12,0.05,near),fwidth(d)*1.5);
		float low=AT_CUBEMAP_PASS ? smoothstep(0.015,0.14,up) : smoothstep(0.003,0.025,up);
		clouded=smoothstep(cloud_layer.z-edge*0.5,cloud_layer.z+edge*0.5,d)*mix(low,1.0,deck);
		vec2 toward_sun=normalize(sun.xz+vec2(1e-5))*140.0;
		float d_sun=cloud_mix(texture(cloud_noise,(p+toward_sun+cloud_offset)/cloud_layer.y).rg);
		float lit=clamp(0.6+(d-d_sun)*4.0,0.0,1.0);
		// As seen, a short step toward the sun finds which way each billow faces: its sunward
		// side is lit and its folds shaded, and a little of it shows even in thin, bright
		// cloud.
		float billow=0.0;
		if(!AT_CUBEMAP_PASS) {
			vec2 toward=normalize(sun.xz+vec2(1e-5))/cloud_layer.y;
			float n1s=texture(cloud_noise,(uv+toward*30.0)*3.7+vec2(0.37,0.61)).r-0.5;
			float n2s=texture(cloud_noise,(uv+toward*30.0)*9.3+vec2(0.71,0.13)).r-0.5;
			// The finest billows step a few metres, across their own size.
			float n3s=texture(cloud_noise,(uv+toward*8.0)*23.0+vec2(0.19,0.83)).r-0.5;
			billow=((n1-n1s)*0.22+(n2-n2s)*0.1*keep2+(n3-n3s)*0.07*keep3)*near;
			lit=clamp(lit+billow*14.0,0.0,1.0);
		}
		// Thin cloud lets the sun through and glows at its edges; thick middles are grey.
		float thick=smoothstep(cloud_layer.z,cloud_layer.z+0.3,d);
		vec3 cloud=mix(shade_tone,cloud_lit,clamp(lit*(1.0-0.5*thick)+0.35*(1.0-thick)+0.25*pow(to_sun,4.0),0.0,1.0));
		// Billows shade softly: the light eases off rather than flattening at a limit.
		float shade=billow*6.0;
		// As seen, thick middles are darker (a cumulus base is grey under its bright edges).
		cloud*=mix(1.0,(AT_CUBEMAP_PASS ? 0.85 : 0.76)-0.15*overcast,thick*thick)*mix(1.0,0.85,overcast)*(1.0+0.12*shade/(1.0+abs(shade)));
		// Seen low, a heap shows its side: its flat base is the edge nearer the eye (lowest on
		// screen) and its top the edge beyond. So where the cloud ends a little nearer it is
		// darker and bluer, and where it ends a little beyond it is brighter. Overhead there is
		// no side to see.
		if(!AT_CUBEMAP_PASS) {
			vec2 along=normalize(dir.xz+vec2(1e-5))*160.0;
			float d_nearer=cloud_mix(texture(cloud_noise,(p-along+cloud_offset)/cloud_layer.y).rg);
			float d_beyond=cloud_mix(texture(cloud_noise,(p+along+cloud_offset)/cloud_layer.y).rg);
			float side=clamp((d_beyond-d_nearer)*3.0,-1.0,1.0)*(1.0-smoothstep(0.25,0.7,up));
			cloud=mix(cloud,shade_tone*0.85,0.45*max(side,0.0))*(1.0+0.15*max(-side,0.0));
		}
		// A deck of full cloud is an even grey, its heaps faint; rain cloud is darker.
		vec3 even=mix(cloud_shade,cloud_lit,0.6);
		even=mix(vec3(dot(even,vec3(0.2126,0.7152,0.0722))),even,0.25)*0.82;
		cloud=mix(cloud,mix(vec3(dot(cloud,vec3(0.2126,0.7152,0.0722))),cloud,0.4),deck*0.7);
		cloud=mix(cloud,even,deck*0.55)*mix(1.0,0.62,rain);
		// Only near sunrise and sunset do clouds catch the sun's glow; a deck of full cloud
		// hides the sun from its own underside.
		float set=AT_CUBEMAP_PASS ? 0.0 : cloud_sunset*(1.0-deck);
		cloud=mix(cloud,glow_color*1.2,clamp(glow_amount-0.4,0.0,0.6)*(1.0-deck)*(1.0-set));
		if(set>0.0) {
			// As seen at sunset, the low sun lights the clouds from the side and below: their
			// undersides glow, orange on its side of the sky and pink beyond. Within about 25
			// degrees of it they are backlit: dark bodies against the bright sky, their thin
			// edges toward the sun lined with gold.
			float facing=dot(normalize(dir.xz+vec2(1e-5)),normalize(sun.xz+vec2(1e-5)));
			vec3 under=mix(glow_color*1.35,vec3(0.98,0.56,0.64)*1.1,smoothstep(0.4,-0.6,facing))*mix(1.1,0.82,thick);
			float lining=(1.0-thick)*(1.0-thick)*smoothstep(0.7,1.0,lit);
			vec3 back=mix(mix(vec3(0.3,0.27,0.32),glow_color*0.45,0.35),vec3(1.0,0.82,0.5)*2.0,lining);
			cloud=mix(cloud,mix(under,back,smoothstep(0.88,0.985,to_sun)),set);
		}
		cloud_seen=cloud*(0.75+0.3*h)*mix(1.0,1.5,pow(to_sun,6.0)*(1.0-set));
		// Far clouds take on the colour of the air between, paler toward the horizon, but stay
		// solid.
		if(!AT_CUBEMAP_PASS) cloud_seen=mix(cloud_seen,seen_sky(color,h),(1.0-exp(-reach/28000.0))*0.65);
	}
	// Below the horizon: the valley's far ground, seen only past the hills.
	color=mix(color,ground_color,smoothstep(0.0,-0.08,up));
	// The sun itself, soft-edged, with a bright aureole, hidden behind cloud (laid over it
	// below).
	if(LIGHT0_ENABLED && !AT_CUBEMAP_PASS) {
		float cosd=dot(dir,sun);
		float disc=smoothstep(sun_size,sun_size+0.0002,cosd);
		// Near the horizon the sun's light crosses many times more air: the disc reddens and
		// dims, low enough to look at, its limb darker than its middle.
		float low_sun=1.0-smoothstep(0.0,0.2,sun.y);
		float r=clamp(acos(clamp(cosd,-1.0,1.0))/acos(sun_size),0.0,1.0);
		float limb=mix(1.0,sqrt(max(1.0-r*r,0.0)),0.5*low_sun);
		vec3 disc_colour=mix(LIGHT0_COLOR,vec3(1.0,0.45,0.16),low_sun*0.75)*mix(1.0,0.25,low_sun);
		color+=disc_colour*disc*limb*sun_strength*smoothstep(-0.02,0.02,sun.y);
		// Its glare: an aureole hugging the disc and a wider warm glow, the stronger and warmer
		// the lower the sun (more haze in the light's path), streaked by the rays.
		float aureole=pow(max(cosd,0.0),400.0)*1.2+pow(max(cosd,0.0),40.0)*0.3;
		color+=mix(LIGHT0_COLOR,glow_color,0.6)*aureole*sun_glare*shafts*smoothstep(-0.03,0.02,sun.y);
	}
	// A few stars on moonlit nights.
	if(stars>0.0 && up>0.0) {
		vec2 cell=floor(dir.xz/(up+0.2)*220.0);
		float star=step(0.9975,hash(cell));
		color+=vec3(star*stars*smoothstep(0.05,0.3,up));
	}
	// The light the sky gives is less blue than it looks: open shade under a clear sky
	// otherwise turns cyan. As seen, the sky is deepened before the clouds go over it.
	if(AT_CUBEMAP_PASS) {
		color=mix(color,cloud_seen,clouded*0.96);
		color=mix(vec3(dot(color,vec3(0.2126,0.7152,0.0722))),color,0.7);
	} else {
		color=mix(seen_sky(color,h),cloud_seen,clouded);
		// In front of the clouds too, the haze toward a low sun glows where the sun reaches it,
		// in the same shafts.
		color+=glow_color*pow(to_sun,6.0)*0.22*sun_rays*clamp(shafts-0.25,0.0,1.0);
	}
	COLOR=color*energy*(AT_CUBEMAP_PASS ? light_boost : 1.0);
}
