shader_type spatial;
render_mode cull_back;
uniform sampler2D belt_texture : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float travel_m=0.0;
uniform float loop_length_m=8.25;
uniform bool canvas=false;
void fragment(){
    vec2 uv=UV;uv.y-=travel_m;
    vec3 color=texture(belt_texture,vec2(uv.x*8.0,uv.y*12.0)).rgb;
    float seam=abs(fract(uv.y/loop_length_m+.5)-.5)*loop_length_m;
    // A moving laced canvas joint or a subtle rubber vulcanized joint.
    float band=1.0-smoothstep(.009,.016,seam);
    if(canvas){
        float stitch=step(.55,fract(uv.x*18.0));
        color=mix(color,vec3(.19,.145,.095),band*.60);
        color=mix(color,vec3(.55,.45,.30),band*stitch);
    }else{
        color*=1.0-band*.28;
        float marking=1.0-smoothstep(.012,.025,abs(fract(uv.y*2.0+.5)-.5)/2.0);
        color*=1.0+marking*.16;
    }
    ALBEDO=color;ROUGHNESS=canvas?.91:.73;METALLIC=0.0;
}
