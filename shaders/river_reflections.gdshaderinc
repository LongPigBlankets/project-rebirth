vec3 view_from_depth(vec2 uv, float d, mat4 inv_proj) {
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec3 ndc = vec3(uv, d) * 2.0 - 1.0;
#else
	vec3 ndc = vec3(uv * 2.0 - 1.0, d);
#endif
	vec4 v = inv_proj * vec4(ndc, 1.0);
	return v.xyz / v.w;
}

vec4 trace_reflection(vec3 origin, vec3 dir, mat4 proj, mat4 inv_proj, int steps) {
	float t = 0.12;
	float previous = 0.0;
	for (int i = 0; i < 48; i++) {
		if (i >= steps) break;
		vec3 pos = origin + dir * t;
		vec4 clip = proj * vec4(pos, 1.0);
		if (clip.w <= 0.0) break;
		vec2 uv = clip.xy / clip.w * 0.5 + 0.5;
		if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) break;
		vec3 scene = view_from_depth(uv, texture(depth_tex, uv).r, inv_proj);
		float behind = scene.z - pos.z;
		if (behind > 0.0 && behind < 0.5 + t * 0.12) {
			float lo = previous, hi = t;
			for (int j = 0; j < 5; j++) {
				float mid = (lo + hi) * 0.5;
				vec4 mc = proj * vec4(origin + dir * mid, 1.0);
				vec2 muv = mc.xy / mc.w * 0.5 + 0.5;
				vec3 ms = view_from_depth(muv, texture(depth_tex, muv).r, inv_proj);
				if (ms.z - (origin + dir * mid).z > 0.0) hi = mid; else lo = mid;
			}
			vec4 hc = proj * vec4(origin + dir * hi, 1.0);
			vec2 huv = hc.xy / hc.w * 0.5 + 0.5;
			vec2 edge = smoothstep(vec2(0.0), vec2(0.07), huv) * smoothstep(vec2(0.0), vec2(0.07), 1.0 - huv);
			float fade = edge.x * edge.y * (1.0 - smoothstep(30.0, 60.0, hi));
			return vec4(textureLod(screen_tex, huv, 0.0).rgb, fade);
		}
		previous = t;
		t *= 1.27;
	}
	return vec4(0.0);
}
