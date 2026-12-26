// Volume integration and scattering adapted from Cloud Lab's engine/trace.glsl
// (Lovis Odin, MIT, docs/licenses/Cloud-Lab.txt). Weather replaces the lab's
// authored shape volume. Keep the broad footprint shared with ground shadows.
uniform sampler3D erosion : repeat_enable, filter_linear;

float cloud_medium(vec3 p,float altitude) {
	float h=(p.y-altitude+96.0)/390.0;
	if(h<=0.0 || h>=1.0) return 0.0;
	float mass=cloud_density(p.xz)-cloud_layer.z-0.065*(1.0-overcast);
	if(mass< -0.09 && deck<0.01) return 0.0;
	vec3 uv=(p+vec3(cloud_offset.x,0.0,cloud_offset.y))/1000.0;
	float billow=textureLod(erosion,uv,0.0).r;
	float detail=textureLod(erosion,uv*3.0,0.0).r;
	float profile=smoothstep(0.0,0.16,h)*(1.0-smoothstep(0.42,1.0,h));
	float carve=0.24*(billow-0.5)+0.09*(detail-0.5);
	float field=mass+carve-0.13*h*h;
	float shape=mix(smoothstep(-0.04,0.14,field),0.78+0.22*billow,deck);
	return shape*profile;
}

float phase_lobe(float mu,float g) {
	return (1.0-g*g)/pow(max(1.0+g*g-2.0*g*mu,0.001),1.5);
}

vec4 trace_clouds(vec3 eye,vec3 ray,vec3 sun,bool ambient) {
	if(ray.y<=0.012 || cloud_layer.z>=0.999) return vec4(0.0);
	float altitude=cloud_layer.x;
	float start=max(0.0,(altitude-96.0-eye.y)/ray.y);
	float finish=min(41000.0,(altitude+294.0-eye.y)/ray.y);
	if(finish<=start) return vec4(0.0);
	float fade=smoothstep(0.016,0.125,ray.y);
	// The reflected sky needs the broad weather pattern only.
	if(ambient) {
		float cover=cloud_cover(eye.xz+ray.xz*(altitude-eye.y)/ray.y,0.09)*fade;
		return vec4(mix(cloud_shade,cloud_lit,0.56)*cover,cover);
	}
	float mu=dot(ray,sun);
	float phase=0.22+0.335*phase_lobe(mu,0.64)+0.043*phase_lobe(mu,0.89)+0.13*phase_lobe(mu,-0.28);
	// Decorrelate samples between rays to avoid terracing along the horizon.
	float jitter=mix(0.5,hash(floor(ray.xz*7900.0+ray.y*3700.0)),0.72);
	float ds=(finish-start)/28.0;
	float transmission=1.0;
	vec3 result=vec3(0.0);
	vec3 dark=mix(cloud_shade,cloud_shade*0.43,rain);
	vec3 bright=mix(cloud_lit,glow_color*1.55,cloud_sunset*0.58)*(1.0-rain*0.38);
	for(int i=0;i<28;i++) {
		vec3 p=eye+ray*(start+(float(i)+jitter)*ds);
		float density=cloud_medium(p,altitude);
		if(density<0.003) continue;
		float tau=1.35*density+2.6*cloud_medium(p+sun*72.0,altitude)+4.6*cloud_medium(p+sun*185.0,altitude);
		float multiple=(0.406+0.103*mu)*exp(-0.32*tau)+(0.221+0.02*mu)*exp(-0.094*tau)+0.068*exp(-0.034*tau);
		float lit=clamp(phase*exp(-tau)+multiple,0.0,2.35)*(1.0-0.24*overcast);
		vec3 scattered=mix(dark,bright,lit);
		float weight=transmission*(1.0-exp(-density*ds*(0.017+0.007*rain)));
		result+=weight*scattered;
		transmission-=weight;
		if(transmission<0.012) break;
	}
	float opacity=1.0-transmission;
	result=mix(result,horizon*opacity,(1.0-exp(-start/18000.0))*0.74);
	return vec4(result,opacity)*fade;
}
