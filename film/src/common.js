// Shared GLSL and maths. Everything is a pure function of time and seed, so any frame can be rendered alone.
export const NOISE = /* glsl */`
precision highp float; precision highp int; precision highp sampler2D;
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec2 p,int n){float a=.5,s=0.;for(int i=0;i<n;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
float fbm(vec3 p,int n){float a=.5,s=0.;for(int i=0;i<n;i++){s+=a*vn(p);p=p.yzx*2.03+vec3(3.1,1.7,5.3);a*=.5;}return s;}
vec3 stars(vec3 d,float dens){vec3 c=vec3(0);for(int k=0;k<2;k++){float s=k==0?90.:210.;vec3 p=d*s,i=floor(p);float r=h31(i+float(k)*17.);
  if(r>1.-dens){vec3 o=vec3(h31(i+3.),h31(i+5.),h31(i+9.))*.6+.2;float q=length(p-i-o);
  float b=pow(h31(i+11.),6.)*3.+.25;c+=b*exp(-q*q*(k==0?90.:40.))*mix(vec3(1.,.8,.62),vec3(.7,.83,1.),h31(i+13.));}}return c;}
`;
// Martian dusk: tan dust everywhere, blue forward-scattered halo round a small white Sun (0.35 deg across).
export const SKY = /* glsl */`
uniform vec3 uSun; uniform vec3 uEarth; uniform float uDusk;
vec3 sky(vec3 d,bool disc){
  float h=max(d.y,0.); float ca=clamp(dot(d,uSun),-1.,1.); float a=acos(ca)*57.29578;
  vec3 c=mix(vec3(.46,.245,.140),vec3(.045,.032,.050),pow(smoothstep(0.,.62,h),.62));
  c*=.62+.38*smoothstep(150.,20.,a);
  c+=vec3(.16,.40,.80)*.66*exp(-a/9.5)+vec3(.50,.80,1.20)*.85*exp(-a/3.2)+vec3(.9,1.,1.15)*3.*exp(-a/.75);
  float cl=fbm(vec2(d.x/(h+.12)*1.1,d.z/(h+.12)*.35+3.),5);
  c+=smoothstep(.47,.85,cl)*smoothstep(.02,.2,h)*mix(vec3(.06,.032,.028),vec3(.20,.34,.52),exp(-a/20.));
  if(disc){c+=vec3(60.,62.,66.)*smoothstep(.21,.15,a);
    float e=acos(clamp(dot(d,uEarth),-1.,1.))*57.29578; float on=uDusk;
    c+=on*vec3(.55,.8,1.25)*(26.*exp(-e*e/.0016)+.30*exp(-e/.16));
    c+=stars(d,.012)*.30*on*smoothstep(.12,.6,h);}
  return c;}
`;
export function rng(seed){let a=seed>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const lerp=(a,b,t)=>a+(b-a)*t;
export const ss=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*(3-2*t)};
export const smoother=(a,b,x)=>{const t=clamp((x-a)/(b-a));return t*t*t*(t*(6*t-15)+10)};
