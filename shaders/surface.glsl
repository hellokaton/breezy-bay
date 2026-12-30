// Shared by water and solid surfaces, including the wipe between materials.
float hash21(vec2 q) {
    vec3 h = fract(q.xyx * vec3(.1031, .1030, .0973));
    h += dot(h, h.yzx + 33.33);
    return fract((h.x + h.y)*h.z);
}

float noise2(vec2 q) {
    vec2 i = floor(q), f = fract(q);
    f *= f*(3.-2.*f);
    return mix(mix(hash21(i), hash21(i+vec2(1,0)), f.x),
               mix(hash21(i+vec2(0,1)), hash21(i+1.), f.x), f.y);
}

float sq(float a) { return a*a; }
float grain() { return (hash21(gl_FragCoord.xy)-.5)*.008; }

float cut() {
    return (1.15*reveal-.075) - (gl_FragCoord.x+.09*(gl_FragCoord.y-resolution.y*.5))/resolution.x;
}

float plan() {
    if (reveal < .001) return 0.;
    if (reveal > .999) return 1.;
    return smoothstep(-.002, .002, cut());
}

vec3 finish(vec3 col) {
    if (reveal > .001 && reveal < .999)
        col += vec3(.33,.96,.94)*(.25*exp(-abs(cut())*85.) + .9*exp(-abs(cut())*820.));
    return col + grain();
}

float grid(vec2 uv) {
    vec2 edge = abs(fract(uv-.5)-.5)/max(fwidth(uv), vec2(.0001));
    return 1. - min(min(edge.x, edge.y), 1.);
}

float spark(vec2 p, float w) {
    vec2 a = abs(p);
    return exp(-18.*length(p)/w) + .5*exp(-6.*(a.x+a.y+8.*min(a.x,a.y))/w);
}
