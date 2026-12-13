shader_type spatial;
render_mode cull_back;
uniform vec4 contents_color : source_color = vec4(.35,.72,.86,1.0);
uniform vec4 body_color : source_color = vec4(.65,.416,.267,1.0);
uniform bool paired = false;
uniform float gas_gap_half_m = .045;
uniform float body_roughness = .42;
uniform float body_metallic = .80;
uniform bool body_has_texture = false;
uniform sampler2D body_texture : source_color, filter_linear_mipmap, repeat_enable;
uniform bool body_has_roughness = false;
uniform sampler2D body_roughness_texture : filter_linear_mipmap, repeat_enable;
void fragment() {
    // Only the intermittent identifier surface receives this material. The gap
    // between the two gas bands shows the actual pipe finish, not transparency or a false opening.
    float phase = abs(fract(UV.y + .5) - .5);
    float gap = paired && phase < gas_gap_half_m ? 1.0 : 0.0;
    vec3 body = body_color.rgb * (body_has_texture ? texture(body_texture, UV).rgb : vec3(1.0));
    ALBEDO = mix(contents_color.rgb, body, gap);
    ROUGHNESS = mix(.48, body_roughness * (body_has_roughness ? texture(body_roughness_texture, UV).r : 1.0), gap);
    METALLIC = body_metallic * gap;
}
