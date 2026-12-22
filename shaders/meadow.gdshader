shader_type spatial;
instance uniform bool raised_turf = false;
// Meadow tufts near the camera (grass_library.gd, grass_field.gd, grass_batch.gd). A
// template mesh per level of detail carries only vertex numbers; each instance's variant
// id picks its strips from the atlas. Strips a coarser level drops shrink away across
// that level's band while the strips it keeps widen to hold the cover, and past
// vanish_band the tufts sink into the ground, which shows the same grass baked from
// above (tools/bake_meadow_ground.gd).
//
// Grass is mostly vertices: everything that can be is worked out per vertex and passed
// on in two small varyings.
render_mode cull_disabled;
#include "res://shaders/grass_atlas.gdshaderinc"
#include "res://shaders/meadow_variation.gdshaderinc"
// Default lighting, with the clouds' shadows on the sun and the sky's sheen that sun
// shadows take away; the crowns' shade over the ground.
#define SUNLIGHT_SHEEN
#define SUNLIGHT_FORWARD 1.2
#include "res://shaders/sunlight.gdshaderinc"
#include "res://shaders/canopy.gdshaderinc"
// The sky the crowns leave open over the tuft.
varying float grass_canopy;
// Global tint over the variants' own colours (grass_library.gd); neutral by default.
uniform vec3 meadow_tint=vec3(1.0,1.0,1.0);
uniform float look_saturation : hint_range(0.0,1.0) = 1.0;
// Where buildings stand (terrain_layer.gd: footprints plus a quarter metre, 4 texels/m).
uniform sampler2D building_clearings : filter_nearest, repeat_disable;
uniform float motion_time = -1.0;
uniform vec3 lod_camera_position = vec3(100.0,60.0,160.0);
// Worn ground (WorldState.foot_traffic via terrain_layer.gd): half-metre squares, 0-1.
uniform sampler2D ground_wear : hint_default_black, filter_linear, repeat_disable;
// Water field (terrain_layer.gd): grass the water covered recently stays dark while it dries.
uniform sampler2D field_a : filter_linear, repeat_disable;
uniform sampler2D field_b : filter_linear, repeat_disable;
uniform vec4 field_rect = vec4(-160.0, -160.0, 520.0, 520.0);
uniform bool field_bound = false;
uniform vec2 lod1_band = vec2(8.0,11.0);
uniform vec2 lod2_band = vec2(16.0,20.0);
uniform vec2 lod3_band = vec2(24.0,28.0);
// Far off the tufts thin out one by one: all are drawn to x metres from the camera, and
// the share drawn falls cubically to none at y (grass_batch.gd VANISH_BAND).
uniform vec2 vanish_band = vec2(44.0,110.0);
// Tufts carry on past the map's edge over the apron (grass_field.gd), all of them to x
// metres outside it, thinning the same way to none at y.
uniform vec2 apron = vec2(55.0,90.0);
// For a low camera the vanish band reaches this much further up the hills past the edge
// (grass_batch.gd APRON_REACH): a slope facing the camera needs its tufts further out.
uniform float apron_reach = 1.0;
// ... and thins out more gently there: the share kept falls as (1 - u) to this power
// rather than cubically (grass_batch.gd HILL_THINNING).
uniform float hill_thinning = 3.0;
// Far tufts on a hillside facing the camera: extra width and height (grass_batch.gd).
uniform vec2 hill_fill = vec2(0.8,-0.2);
// Width factors survivors take on as levels 1, 2 and 3 drop strips (grass_batch.gd).
uniform vec3 widen = vec3(1.4,1.8,2.0);
// Albedo (shade, flooding and the look's saturation already applied).
varying vec3 tuft_color;
// Roughness, translucency, ambient occlusion.
varying vec3 surface;

void vertex() {
	GrassVertex g=grass_vertex(int(INSTANCE_CUSTOM.a+0.5),int(UV.y+0.5),int(UV.x+0.5));
	vec3 origin=MODEL_MATRIX[3].xyz;
	// Main-camera distance also in shadow passes: a light must not choose other shapes.
	float dist=distance(lod_camera_position,origin);
	float level=smoothstep(lod1_band.x,lod1_band.y,dist)+smoothstep(lod2_band.x,lod2_band.y,dist)+smoothstep(lod3_band.x,lod3_band.y,dist);
	float part_scale=1.0-clamp(level-float(g.keep),0.0,1.0);
	float wide=mix(1.0,widen.x,clamp(level,0.0,1.0))*mix(1.0,widen.y,clamp(level-1.0,0.0,1.0))*mix(1.0,widen.z,clamp(level-2.0,0.0,1.0));
	// The few tufts left far off are a little broader, so the thinning does not read.
	wide*=mix(1.0,1.35,smoothstep(vanish_band.x,vanish_band.y,dist));
	// Far tufts are a few spikes, enough where the ground is seen at a graze (many stand
	// in each line of sight) but not on a hillside facing the camera, where the baked
	// ground would show between them: there many more are kept (hill_thinning), broader
	// and a little shorter, so they read as turf. The slope comes from the tuft's own base
	// (grass_field.gd shears it onto the ground).
	vec3 ground_up=normalize(cross(MODEL_MATRIX[2].xyz,MODEL_MATRIX[0].xyz));
	float facing=dot(ground_up,normalize(lod_camera_position-origin));
	float hillside=smoothstep(0.12,0.35,length(ground_up.xz))*smoothstep(0.06,0.3,facing)*smoothstep(35.0,60.0,dist);
	wide*=1.0+hill_fill.x*hillside;
	float lift=1.0+hill_fill.y*hillside;
	vec3 local=g.position+g.side*g.half_width*g.across*(wide-1.0);
	// Stems are round: a flat strip seen edge-on would vanish and leave its flower
	// floating, so a stem turns its width to the main camera (lod_camera_position, so
	// its shadow matches).
	if(g.part==2) {
		vec3 across_view=cross(vec3(0.0,1.0,0.0),lod_camera_position-origin);
		vec3 side_local=normalize(transpose(mat3(MODEL_MATRIX))*across_view+vec3(1e-5,0.0,0.0));
		local=g.position-g.side*g.half_width*g.across+side_local*g.half_width*g.across*wide;
	}
	// How far outside the map (grass_field.gd outside_map: the main square and the
	// western annex).
	vec2 main_d=abs(origin.xz-vec2(125.0,25.0))-vec2(125.0,175.0);
	vec2 annex_d=abs(origin.xz-vec2(-130.0,310.0))-vec2(130.0,210.0);
	float outside=min(length(max(main_d,vec2(0.0)))+min(max(main_d.x,main_d.y),0.0),length(max(annex_d,vec2(0.0)))+min(max(annex_d.x,annex_d.y),0.0));
	vec2 field_d=abs(origin.xz-vec2(190.0,260.0))-vec2(60.0);
	outside=min(outside,length(max(field_d,vec2(0.0)))+min(max(field_d.x,field_d.y),0.0));
	// Far off, each tuft sinks into the baked ground at its own distance: the lowest ranks
	// (first in a cell's buffer) reach furthest, so no line shows where the tufts end.
	float rank=INSTANCE_CUSTOM.b;
	float thin_rank=1.0-pow(rank,1.0/3.0);
	float uphill=smoothstep(0.0,20.0,outside);
	float far_end=vanish_band.y*mix(1.0,apron_reach,uphill);
	float reach_far=mix(vanish_band.x,far_end,1.0-pow(rank,1.0/mix(3.0,hill_thinning,uphill)));
	float tuft=1.0-smoothstep(reach_far-4.0,reach_far,dist);
	// Past the map's edge the tufts thin out the same way over the apron.
	float reach_out=mix(apron.x,apron.y,thin_rank);
	tuft*=1.0-smoothstep(reach_out-3.0,reach_out,outside);
	// No turf where the ground shows bare rock high on the hills (ground.gdshader).
	float macro=meadow_macro(origin.xz);
	float patch=meadow_patch(origin.xz,macro);
	tuft*=1.0-smoothstep(0.25,0.55,meadow_high_rock(origin.y,patch));
	vec2 clear_uv=(origin.xz+vec2(260.0,150.0))/vec2(510.0,670.0);
	if (!raised_turf) tuft*=step(textureLod(building_clearings,clear_uv,0.0).r,0.5);
	// Flowers on stems above the grass (willowherb, wild carrot, ragwort, hawkbit) keep
	// 45 cm clear of stones and buildings: their heads would otherwise stand over the rock.
	int variant=int(INSTANCE_CUSTOM.a+0.5);
	if(variant>=16 && variant<=19) {
		vec2 r=vec2(0.45)/vec2(510.0,670.0);
		float near_stone=max(max(textureLod(building_clearings,clear_uv+vec2(r.x,0.0),0.0).r,textureLod(building_clearings,clear_uv-vec2(r.x,0.0),0.0).r),max(textureLod(building_clearings,clear_uv+vec2(0.0,r.y),0.0).r,textureLod(building_clearings,clear_uv-vec2(0.0,r.y),0.0).r));
		tuft*=step(near_stone,0.5);
	}
	// Settlers' paths: light wear flattens and yellows the tufts; near a worn tread
	// (0.22 m, give or take 0.1 m per tuft) they thin out, lowest ranks first, and those
	// left at its edge lean out over it.
	vec2 wear_uv=(origin.xz-vec2(-260.0,-150.0))/vec2(510.0,670.0);
	float here=textureLod(ground_wear,wear_uv,0.0).r;
	vec2 reach=vec2(0.22+(fract(INSTANCE_CUSTOM.b*37.0)-0.5)*0.2)/vec2(510.0,670.0);
	float east=textureLod(ground_wear,wear_uv+vec2(reach.x,0.0),0.0).r;
	float west=textureLod(ground_wear,wear_uv-vec2(reach.x,0.0),0.0).r;
	float south=textureLod(ground_wear,wear_uv+vec2(0.0,reach.y),0.0).r;
	float north=textureLod(ground_wear,wear_uv-vec2(0.0,reach.y),0.0).r;
	float worn=max(here,max(max(east,west),max(south,north)));
	tuft*=step(smoothstep(0.34,0.52,max(here,worn*0.9)),INSTANCE_CUSTOM.b);
	float trample=smoothstep(0.1,0.32,max(here,worn*0.8));
	vec2 toward=vec2(east-west,south-north);
	vec2 lean=toward/max(length(toward),1e-3)*smoothstep(0.04,0.25,length(toward))*smoothstep(0.2,0.45,worn);
	float flooded=0.0;
	if(field_bound){
		vec2 field_uv=(origin.xz-field_rect.xy)/field_rect.zw;
		flooded=textureLod(field_b,field_uv,0.0).a*(1.0-smoothstep(0.3,2.5,origin.y-textureLod(field_a,field_uv,0.0).r));
	}
	// Wind: travelling gusts over a prevailing breeze, and each strip's own flutter.
	float clock=motion_time<0.0 ? TIME : motion_time;
	vec2 prevailing=normalize(vec2(0.88,0.47));
	vec2 crosswise=vec2(-prevailing.y,prevailing.x);
	float along=dot(origin.xz,prevailing);
	float phase=along*0.16-clock*1.1+sin(dot(origin.xz,crosswise)*0.05)*0.8;
	float gust=pow(0.5+0.5*sin(phase),2.0);
	float breeze=0.07+gust*0.17+sin(clock*2.4-along*0.65)*0.02;
	vec2 wind=prevailing*breeze+crosswise*sin(clock*0.6-along*0.09)*0.025;
	wind+=crosswise*sin(clock*(3.0+g.phase*2.5)+g.phase*6.2832)*(0.012+0.03*gust);
	float stiffness=g.part==6 ? 0.55 : 1.0;
	vec3 world_wind=vec3(wind.x,-gust*0.035,wind.y)*g.bend*stiffness;
	world_wind+=vec3(lean.x,-0.12*length(lean),lean.y)*0.3*g.bend;
	// Each tuft has its own yaw: express the same world wind in its local axes.
	local+=vec3(dot(world_wind,normalize(MODEL_MATRIX[0].xyz)),dot(world_wind,normalize(MODEL_MATRIX[1].xyz)),dot(world_wind,normalize(MODEL_MATRIX[2].xyz)));
	// Sinking: the tuft flattens into the ground rather than shrinking to its middle;
	// trampled tufts stand at about half height.
	local*=vec3(mix(1.0,part_scale,0.5),1.0,mix(1.0,part_scale,0.5))*vec3(1.0,part_scale*tuft*mix(1.0,0.55,trample)*lift,1.0)*step(0.001,part_scale*tuft);
	VERTEX=local;
	// A cloud's shadow is tens of metres across, a crown's shade metres: the tuft's origin
	// says both for the tuft.
	sun_clouds=cloud_transmittance(origin);
	grass_canopy=canopy_sky(origin.xz);
	NORMAL=grass_normal(g);
	// The same variation over the land as the ground beneath (meadow_variation.gdshaderinc).
	vec3 albedo=grass_albedo(g,INSTANCE_CUSTOM)*meadow_variation(origin.xz,macro,patch)*meadow_tint*mix(1.0,0.62,flooded)*mix(vec3(1.0),vec3(1.12,1.05,0.78),trample);
	tuft_color=mix(vec3(dot(albedo,vec3(0.2126,0.7152,0.0722))),albedo,look_saturation);
	// Blade, dry, stem, head, petal, leaf, rush, bract.
	float rough[8]=float[](0.55,0.72,0.60,0.75,0.42,0.50,0.45,0.70);
	float glow[8]=float[](0.85,0.35,0.50,0.40,0.60,0.70,0.45,0.20);
	// Light through a strip reaches the eye multiplied by its albedo again, so a coloured
	// backlight squares the hue: right for blades (a deeper green), wrong for flowers
	// (squared yellow is orange-red). Petals, heads and bracts pass it neutral, marked by
	// a negative glow.
	float neutral=(g.part==3||g.part==4||g.part==7) ? -1.0 : 1.0;
	surface=vec3(mix(rough[g.part],0.5,flooded),glow[g.part]*mix(0.35,1.0,g.occlusion)*neutral,g.occlusion);
}

void fragment() {
	// Wet with rain, blades are darker and glossier (weather.gd).
	ALBEDO=tuft_color*mix(1.0,0.8,rain_wetness);
	ROUGHNESS=surface.x*mix(1.0,0.8,rain_wetness);
	// Waxier strips (smoother) catch more of the sun: 0.25 for petals down to 0.1 for
	// chaff. Half what a waxy leaf's own reflectance would give: the sky's lighting map,
	// which reflections read too, is drawn two to three times as bright as the sky on
	// screen (to lift the fill in shade), and blades mirrored it in full at a grazing view,
	// so from a low camera grass in a tree's shadow kept half its sunlit brightness and
	// read as lit.
	float spec=mix(0.25,0.1,clamp((surface.x-0.42)/0.33,0.0,1.0))*mix(1.0,1.25,rain_wetness);
	sun_specular=spec;
	// Of the sky's reflection, a fifth is Godot's, everywhere (SPECULAR sets its f90, as
	// 8 * SPECULAR^2 through Filament's specular occlusion); the other four fifths are a
	// sheen that sun shadows take away and the crowns overhead dim (sunlight.gdshaderinc).
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	SPECULAR=spec;
#else
	SPECULAR=spec*0.4472;
	sheen_f90=min(8.0*spec*spec,1.0)*0.8;
	sheen_sky=grass_canopy;
#endif
	BACKLIGHT=surface.y>0.0 ? tuft_color*surface.y : vec3(max(tuft_color.r,max(tuft_color.g,tuft_color.b))*-surface.y);
	AO=surface.z*grass_canopy;
	AO_LIGHT_AFFECT=canopy_light_affect(surface.z,grass_canopy,0.3);
}
