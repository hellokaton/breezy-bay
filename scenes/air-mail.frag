#version 300 es
#include "common.glsl"
#include "surface.glsl"
in vec2 ndc;
out vec4 frag;

void main() {
    vec2 uv = ndc*vec2(resolution.x/resolution.y,1.);
    vec2 q = uv - vec2(-.56*resolution.x/resolution.y,.475);
    float h = clamp(.54+.53*uv.y,0.,1.);
    vec3 day = mix(vec3(1.,.92,.727),vec3(.51,.823,.957),smoothstep(0.,.52,h));
    day = mix(day,vec3(.124,.532,.895),smoothstep(.41,1.05,h));
    vec3 evening = mix(vec3(.982,.529,.389),vec3(.303,.231,.57),smoothstep(.0,1.,h));
    vec3 sky = mix(day,evening,sunset);
    float sun = length(q);
    sky += vec3(.53,.36,.163)*exp(-sun*4.6);
    sky = mix(sky,vec3(1.,.976,.795),1.-smoothstep(.142,.146,sun));
    for(int i=0; i<3; i++) {
        float k = float(i);
        float axis = uv.x + clockTime*(.019+k*.006) + eye.x*.14;
        float layer = .16*noise2(vec2(axis*(1.74+k*.6),k*11.21));
        layer += .046*noise2(vec2(axis*7.1,k));
        float mist = 1.-smoothstep(-.719-.116*k+layer,-.70-.116*k+layer,uv.y);
        sky = mix(sky,mix(vec3(.988,.97,.963),vec3(.388,.257,.426),sunset),mist*(.337+.22*k));
    }
    vec3 sheet = vec3(.024,.104,.17)+vec3(.037,.119,.143)*(grid(uv*6.)+.28*grid(uv*30.));
    sheet += vec3(.19,.54,.66)*(1.-smoothstep(.001,.004,abs(sun-.144)));
    frag = vec4(finish(mix(sky,sheet,plan())),1.);
}
