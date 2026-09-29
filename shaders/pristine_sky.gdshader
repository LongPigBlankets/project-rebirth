shader_type sky;
// The "Pristine" look's sky (lighting_controller.gd): deep blue overhead, pale and hazy at
// the mountains, the sun's disc and glow, and slow fair-weather clouds. Its colours come
// from the lighting controller, so dawn, dusk and moonlit night follow the day. The sky
// also lights the scene (ambient and reflections), so it changes only when the
// controller updates it (cloud_time), not every frame.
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
uniform float cloud_cover = 0.42;
uniform float cloud_time = 0.0;
uniform vec3 cloud_lit : source_color = vec3(1.0,0.98,0.95);
uniform vec3 cloud_shade : source_color = vec3(0.58,0.64,0.73);
uniform float stars = 0.0;
// The sky lights the scene through its cubemap (ambient light and reflections): there it
// is drawn light_boost times brighter, so the fill it gives is set apart from how bright
// it looks (AgX bleaches a sky drawn as bright as the light it gives).
uniform float light_boost = 1.0;
// How saturated the sky looks, apart from the light it gives: the fill keeps the designed
// colours (a deeper blue fill would turn shade on green grass teal).
uniform float seen_saturation = 1.0;

float hash(vec2 p) { vec3 a=fract(vec3(p.xyx)*0.1031); a+=dot(a,a.yzx+33.33); return fract((a.x+a.y)*a.z); }
float noise(vec2 p) {
	vec2 i=floor(p),f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);
}
float fbm(vec2 p) {
	float v=0.0; float a=0.5;
	for(int i=0;i<5;i++) { v+=a*noise(p); p=p*2.03+vec2(1.7,9.2); a*=0.5; }
	return v;
}

void sky() {
	vec3 dir=EYEDIR;
	float up=dir.y;
	vec3 sun=LIGHT0_ENABLED ? LIGHT0_DIRECTION : vec3(0.0,1.0,0.0);
	float to_sun=max(dot(dir,sun),0.0);
	// Rayleigh-like gradient: blue overhead, pale and bright in the lowest few degrees.
	float h=clamp(up,0.0,1.0);
	vec3 color=mix(horizon,zenith,pow(h,0.45));
	// Mie haze: the air brightens toward the horizon and most of all around the sun.
	color+=horizon*haze*pow(1.0-h,6.0)*0.35;
	color+=mix(horizon,glow_color,glow_amount)*haze*pow(to_sun,8.0)*0.55;
	color=mix(color,glow_color,glow_amount*pow(1.0-h,3.0)*(0.35+0.65*pow(to_sun,2.0)));
	// Fair-weather clouds on a flattened dome, sunlit on top and grey-blue beneath.
	if(up>0.0) {
		vec2 uv=dir.xz/(up+0.12)*1.6+vec2(cloud_time*0.006,cloud_time*0.0025);
		float shape=fbm(uv);
		float cover=smoothstep(1.0-cloud_cover,1.0-cloud_cover+0.28,shape);
		float thick=fbm(uv*1.7+vec2(3.3,1.1));
		vec3 cloud=mix(cloud_shade,cloud_lit,smoothstep(0.35,0.8,thick)*0.7+0.3*to_sun);
		cloud=mix(cloud,glow_color*1.2,glow_amount*0.6);
		cover*=smoothstep(0.0,0.12,up);
		color=mix(color,cloud*(0.55+0.45*h)*mix(1.0,1.6,pow(to_sun,4.0)),cover*0.92);
	}
	// Below the horizon: the valley's far ground, seen only past the hills.
	color=mix(color,ground_color,smoothstep(0.0,-0.08,up));
	// The sun itself, soft-edged, with a bright aureole.
	if(LIGHT0_ENABLED && !AT_CUBEMAP_PASS) {
		float disc=smoothstep(sun_size,sun_size+0.0002,dot(dir,sun));
		color+=LIGHT0_COLOR*disc*sun_strength*smoothstep(-0.02,0.02,sun.y);
	}
	// A few stars on moonlit nights.
	if(stars>0.0 && up>0.0) {
		vec2 cell=floor(dir.xz/(up+0.2)*220.0);
		float star=step(0.9975,hash(cell));
		color+=vec3(star*stars*smoothstep(0.05,0.3,up));
	}
	// The light the sky gives is less blue than it looks: open shade under a clear sky
	// otherwise turns cyan.
	if(AT_CUBEMAP_PASS) color=mix(vec3(dot(color,vec3(0.2126,0.7152,0.0722))),color,0.7);
	else color=max(mix(vec3(dot(color,vec3(0.2126,0.7152,0.0722))),color,seen_saturation),vec3(0.0));
	COLOR=color*energy*(AT_CUBEMAP_PASS ? light_boost : 1.0);
}
