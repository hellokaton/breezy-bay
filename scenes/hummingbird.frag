#version 300 es
#include "common.glsl"
#include "surface.glsl"
in vec2 ndc;
out vec4 frag;

void main() {
    vec2 uv = ndc * vec2(resolution.x / resolution.y, 1.);
    float light = 1. - smoothstep(0., 1.58, length((uv - vec2(-.1,.18)) * vec2(.65, 1.)));
    vec3 edge = daylight(vec3(.067,.147,.154),vec3(.16,.091,.075),vec3(.035,.055,.079));
    vec3 center = daylight(vec3(.29,.46,.45),vec3(.51,.31,.19),vec3(.13,.20,.30));
    vec3 planColor = vec3(.022,.099,.129) + grid(uv * 9.) * vec3(.027,.10,.13);
    frag = vec4(finish(mix(mix(edge,center,light),planColor,plan())),1.);
}
