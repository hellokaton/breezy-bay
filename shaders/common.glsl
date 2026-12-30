precision highp float;
precision highp int;

uniform vec3 eye, rightAxis, upAxis, forwardAxis;
uniform vec3 sunDir, sunRight, sunUp;
uniform vec3 tower, boat;
uniform float route, space;
uniform vec2 lens, resolution;
uniform vec4 motion;   // seconds, metres, relative wind, scarf flutter
uniform vec4 weather;  // sunset mix, night mix, wire reveal, bell envelope
uniform int kind, ink;

#define clockTime motion.x
#define sunset weather.x
#define night weather.y
#define reveal weather.z

vec3 daylight(vec3 morning, vec3 evening, vec3 midnight) {
    return mix(mix(morning, evening, sunset), midnight, night);
}

vec3 lightSpace(vec3 w) {
    vec3 v = w - vec3(0., 1.46, 0.);
    return vec3(dot(v, sunRight)/2.98, dot(v, sunUp)/2.98, -dot(v, sunDir)/6.);
}
