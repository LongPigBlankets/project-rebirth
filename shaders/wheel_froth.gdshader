shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;
// Water-wheel churn. Motion follows the wheel's saved phase, never TIME, so the froth
// freezes with the wheel. Travel uses whole noise periods per turn: the phase wrap is seamless.
uniform float phase=0.0;
uniform float churn=1.0;
uniform float downstream=1.0; // +1 when the river runs toward the model's +Z
uniform bool spray=false;
uniform float x_offset=-1.975; // surface mesh centre across the wet strip
uniform vec2 strip=vec2(-3.0,-0.95); // edges of the surface mesh: foam fades out before them
uniform vec2 rims=vec2(-2.65,-1.08); // paddle span across the strip
uniform float cut=2.71; // metres from the axle where paddles enter and leave the water
varying vec3 local;

float hash(vec2 cell,float period){
	cell.y=mod(cell.y,period);
	return fract(sin(dot(cell,vec2(127.1,311.7)))*43758.5453);
}
float noise(vec2 p,float period){
	vec2 i=floor(p); vec2 f=fract(p); f=f*f*(3.0-2.0*f);
	return mix(mix(hash(i,period),hash(i+vec2(1,0),period),f.x),mix(hash(i+vec2(0,1),period),hash(i+vec2(1,1),period),f.x),f.y);
}
void vertex(){
	local=VERTEX;
}
void fragment(){
	float fade=1.0-smoothstep(55.0,90.0,length(VERTEX));
	float turn=phase/6.2831853;
	if(spray){
		// Crossed sheets where paddles lift out: streaks climb and fall back as the wheel turns.
		float u=clamp((local.x+local.z)/1.9+.5,0.0,1.0);
		float h=clamp(local.y/1.4+.5,0.0,1.0);
		float streak=pow(max(0.0,sin(u*52.0+floor(u*14.0)*2.3)),3.0);
		float drops=smoothstep(.55,.90,fract(h*3.0-turn*12.0+sin(u*31.0)*.35));
		float envelope=pow(1.0-h,1.5)*smoothstep(0.0,.15,u)*smoothstep(0.0,.15,1.0-u);
		ALBEDO=vec3(.88,.93,.92);
		ALPHA=clamp((.16+streak*drops)*envelope*churn*fade,0.0,.9);
	}else{
		float x=local.x+x_offset;
		float z=local.z*downstream; // positive downstream of the axle
		float across=smoothstep(strip.x,rims.x,x)*(1.0-smoothstep(rims.y,strip.y,x));
		vec2 p=vec2(x*3.2,z*1.4-turn*16.0);
		float cells=noise(p,16.0)*.65+noise(p*2.0+vec2(5.3,0.0),32.0)*.35;
		// Fine lace breaks the churn into bubbles and gaps instead of a solid sheet.
		float lace=noise(p*4.0+vec2(1.7,0.0),64.0);
		float exit=exp(-pow((z-cut)/.8,2.0));
		float entry=exp(-pow((z+cut)/.5,2.0))*.85;
		float under=smoothstep(-cut-.4,-cut+.2,z)*(1.0-smoothstep(cut-.2,cut+.4,z))*.42;
		float wake=smoothstep(cut-.2,cut+.3,z)*exp(-max(z-cut,0.0)*.35);
		float mask=clamp((exit+entry+under+wake)*across,0.0,1.0);
		float foam=smoothstep(.38,.78,cells*(.5+mask))*mask*mix(.35,1.0,smoothstep(.25,.75,lace));
		ALBEDO=vec3(.86,.91,.89);
		ALPHA=clamp(foam*churn*fade,0.0,.8);
	}
}
