#version 300 es
#include "common.glsl"
#include "surface.glsl"
in vec2 ndc;
out vec4 frag;

void main() {
    vec2 uv = ndc * vec2(resolution.x/resolution.y,1.);
    float radial = 1. - smoothstep(.12,1.96,length(uv + vec2(.34,-.13)));
    vec3 color = mix(daylight(vec3(.43,.68,.84),vec3(.78,.44,.44),vec3(.04,.1,.2)),
                     daylight(vec3(.98,.95,.84),vec3(1.,.84,.54),vec3(.36,.48,.71)),radial);
    float guide = grid(uv*9.);
    vec3 board = vec3(.024,.108,.164)+vec3(.022,.087,.125)*guide;
    frag = vec4(finish(mix(color,board,plan())),1.);
}
