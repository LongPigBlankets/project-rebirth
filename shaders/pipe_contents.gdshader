shader_type spatial;
render_mode cull_back;
uniform vec4 contents_color : source_color = vec4(.35,.72,.86,1.0);
uniform vec4 body_color : source_color = vec4(.65,.416,.267,1.0);
uniform bool paired = false;
uniform float gas_gap_half_m = .045;
void fragment() {
    // Only the intermittent identifier surface receives this material. The gap
    // between the two gas bands shows copper, not transparency or a false opening.
    float phase = abs(fract(UV.y + .5) - .5);
    float gap = paired && phase < gas_gap_half_m ? 1.0 : 0.0;
    ALBEDO = mix(contents_color.rgb, body_color.rgb, gap);
    ROUGHNESS = mix(.48, .42, gap);
    METALLIC = .80 * gap;
}
