// Shot 1 - an acorn adrift at a spacecraft window, sunrise on the limb of the Earth.
import * as T from 'three'; import {NOISE} from './common.js';
export function acornShot(){
 const u={uT:{value:0},uRes:{value:new T.Vector2()},uJit:{value:new T.Vector2()},uLens:{value:new T.Vector2()}};
 const m=new T.ShaderMaterial({glslVersion:T.GLSL3,uniforms:u,depthTest:false,vertexShader:`void main(){gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:NOISE+/* glsl */`
 uniform float uT;uniform vec2 uRes,uJit,uLens;out vec4 o;
 const vec3 SUN=normalize(vec3(.40,-.365,-1.)),KEY=normalize(vec3(.74,.16,-.62));
 mat3 rot;
 float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
 // y up: nut below, cap above
 vec2 acorn(vec3 p){
   float r=length(p.xz),y=p.y;
   // nut: superellipse with a small pointed tip
   float t=clamp((y+1.02)/1.35,0.,1.);
   float R=.60*pow(max(1.-pow(abs(1.-t*1.12),2.6),0.),.52);
   float nut=max((r-R)*.62,-(y+1.02));
   nut=max(nut,y-.33);
   float tip=length(vec3(p.x,(y+1.03)*.55,p.z))-.045; nut=smin(nut,tip,.10);
   // cap
   vec3 q=p-vec3(0,.16,0); float a=atan(p.z,p.x); float v=clamp((y-.02)/.62,0.,1.);
   float bump=0.; {float n=26.; float row=v*8.5; float ir=floor(row); 
     for(int k=0;k<2;k++){float rr=ir+float(k); float fa=(a/6.28318+.5)*n+mod(rr,2.)*.5; vec2 c=vec2(fract(fa)-.5,(row-rr)*.62-.05);
       bump=max(bump,(1.-smoothstep(.18,.58,length(c*vec2(1.,.95))))*(.55+.45*smoothstep(1.,0.,row-rr)));}}
   float cap=(length(q*vec3(1.,1.38,1.))-.665)*.72; 
   cap-=bump*.036*smoothstep(1.02,.75,v)+.012;
   cap=max(cap,-(y-.02+.03*r)); 
   cap=max(cap,-(length(q*vec3(1.,1.5,1.)+vec3(0,.1,0))-.60));
   vec3 s=p-vec3(0,.62,0); s.x-=.16*s.y*s.y*2.; float st=(length(s.xz)-.055-.02*smoothstep(.25,.36,s.y))*.8; st=max(st,abs(s.y-.16)-.2);
   cap=smin(cap,st,.07);
   return nut<cap?vec2(nut,1.):vec2(cap,2.);}
 float map(vec3 p){return acorn(rot*p).x;}
 vec3 nor(vec3 p){vec2 e=vec2(.0016,-.0016);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}
 // the view through the glass: Earth, air, stars, Sun
 vec3 space(vec3 d){
   const float RE=6371.; float H=620.; vec3 ro=vec3(0,RE+H,0); 
   float b=dot(ro,d),c=dot(ro,ro)-RE*RE,D=b*b-c; vec3 col=stars(d,.02)*.8;
   float sa=acos(clamp(dot(d,SUN),-1.,1.))*57.3;
   float tca=-b; vec3 cp=ro+d*max(tca,0.); float hc=length(cp)-RE; 
   float day=smoothstep(-.18,.35,dot(normalize(cp),SUN)+.18*exp(-sa/30.));
   if(D>0.&&tca>0.){ vec3 p=ro+d*(-b-sqrt(D)); vec3 n=p/RE; float mu=dot(n,-d);
     float l=max(dot(n,SUN)+.13,0.);
     vec3 q=n*9.+vec3(uT*.012,0,uT*.02); float land=smoothstep(.50,.56,fbm(q*.8+4.,5));
     vec3 g=mix(vec3(.012,.045,.115),mix(vec3(.05,.085,.035),vec3(.22,.16,.09),fbm(q*3.,3)),land);
     vec3 w=q*2.2;w+=1.3*vec3(fbm(q*2.7,3),fbm(q*2.3+9.,3),0); float cl=smoothstep(.46,.74,fbm(w*vec3(1.,1.,1.8),6));
     g=mix(g,vec3(.85,.88,.93),cl*.92);
     vec3 sc=mix(vec3(1.5,.55,.22),vec3(1.7,1.55,1.4),smoothstep(.05,.38,l));
     col=g*l*sc*2.4+vec3(.004,.008,.018);
     vec3 h=normalize(SUN-d); col+=(1.-land)*(1.-cl)*pow(max(dot(n,h),0.),70.)*vec3(1.6,.9,.5)*.8;
     float ci=smoothstep(.58,.8,fbm(q*7.,4))*land*(1.-cl)*smoothstep(.12,.0,l); col+=ci*vec3(1.4,.75,.28)*pow(vn(q*160.),3.)*2.;
     float air=pow(1.-mu,3.5); col=mix(col,vec3(.16,.42,1.05)*(day*1.5+.015),clamp(air*.85,0.,1.));
   } else { float h=max(hc,0.); vec3 lay=vec3(.20,.50,1.25)*exp(-h/26.)*1.7+vec3(1.3,.55,.2)*exp(-h/9.)*exp(-sa/22.)*2.2;
     col+=lay*(day+.02);
   }
   col+=vec3(1.,.86,.68)*(.9*exp(-sa/2.6)+.13*exp(-sa/12.)); col+=vec3(90.,82.,70.)*smoothstep(.62,.4,sa);
   return col;}
 vec3 env(vec3 r){ // what the varnish reflects: the window and the dark cabin
   vec3 c=mix(vec3(.010,.011,.014),vec3(.03,.028,.026),r.y*.5+.5);
   c+=vec3(.35,.62,1.2)*smoothstep(.25,.9,-r.y+(-r.z)*.35)*.6;
   float s=max(dot(r,KEY),0.); c+=vec3(1.,.85,.66)*(pow(s,260.)*26.+pow(s,18.)*.6);
   vec2 w=abs(r.xy-vec2(-.55,.5)); c+=vec3(.95,.8,.62)*.55*smoothstep(.17,.13,max(w.x,w.y*.6))*step(0.,r.z); return c;}
 void main(){
   vec2 uv=(gl_FragCoord.xy+uJit-.5*uRes)/uRes.y; float z=mix(6.2,5.55,uT/3.3);
   vec3 ro=vec3(0,0,z); float F=z; vec3 d=normalize(vec3(uv,-1.75)); vec3 fp=ro+d*(F/-d.z); ro.xy+=uLens*.10; d=normalize(fp-ro);
   // porthole at z=-2.4
   vec3 w=ro+d*((ro.z+2.4)/-d.z); vec2 wp=w.xy-vec2(.95,.05); float rw=length(wp);
   vec3 col; const float RW=2.32;
   if(rw<RW){ vec3 sd=normalize(vec3((w.xy-vec2(.95,0.))*.17+(uv-vec2(.2,0.))*.30,-1.)); sd=normalize(sd+vec3(0,-.215,0)); 
     float ro_=.16; sd.xy=mat2(cos(ro_),sin(ro_),-sin(ro_),cos(ro_))*sd.xy; col=space(sd);
     float smear=fbm(w.xy*vec2(2.,9.)+4.,4); col+=smear*vec3(.010,.013,.02)*smoothstep(1.2,2.3,rw)*3.;
   } else { float e=rw-RW; float a=atan(wp.y,wp.x); 
     float ring=exp(-pow((e-.07)/.05,2.)); float ln=smoothstep(.36,.34,e);
     vec3 rn=normalize(vec3(-wp/rw*(1.-e*2.),.6)); float up=max(dot(rn,normalize(vec3(.1,-1.,.1))),0.),su=max(dot(rn.xy,normalize(SUN.xy*vec2(-1,-1))),0.);
     col=mix(vec3(.012,.012,.014),vec3(.03,.031,.034),ln)*(.7+.6*fbm(w.xy*3.,3));
     col+=ring*(vec3(.10,.22,.48)*pow(max(dot(-wp/rw,vec2(-.1,.98)),0.),1.5)*.55+vec3(.9,.55,.3)*pow(max(dot(wp/rw,normalize(vec2(-.9,-.45))),0.),5.)*.5);
     float bn=16.; vec2 bp=vec2((fract(a/6.28318*bn)-.5)*6.28318*rw/bn,e-.22); float bd=length(bp); 
     col+=smoothstep(.055,.045,bd)*(vec3(.03)+vec3(.12,.16,.22)*smoothstep(-.02,.05,-bp.y))*.7;
   }
   // acorn
   float T0=uT; vec3 c0=vec3(.12+.10*T0,-.02+.03*T0,0.); float a1=.62+.05*T0,a2=T0*.42+.5,a3=.38+.03*T0;
   mat3 Rz=mat3(cos(a1),-sin(a1),0,sin(a1),cos(a1),0,0,0,1),Ry=mat3(cos(a2),0,sin(a2),0,1,0,-sin(a2),0,cos(a2)),Rx=mat3(1,0,0,0,cos(a3),-sin(a3),0,sin(a3),cos(a3));
   rot=Ry*Rx*Rz; vec3 oo=ro-c0; float bb=dot(oo,d),cc=dot(oo,oo)-1.75,D=bb*bb-cc; 
   if(D>0.){ float t=-bb-sqrt(D),te=-bb+sqrt(D); bool hit=false; for(int i=0;i<90;i++){float h=map(oo+d*t); if(h<.0008){hit=true;break;} t+=h*.8; if(t>te)break;}
     if(hit){ vec3 p=oo+d*t,n=nor(p),q=rot*p; float id=acorn(q).y; 
       float ao=clamp(.35+map(p+n*.12)/.12*.65,0.,1.); vec3 alb; float gl,ro2;
       float an=atan(q.z,q.x);
       if(id<1.5){ float st=fbm(vec2(an*26.,q.y*1.3),4),bl=fbm(q*3.,4); alb=mix(vec3(.20,.085,.025),vec3(.44,.225,.075),smoothstep(.25,.75,st*.6+bl*.5));
         alb=mix(alb,vec3(.42,.36,.13),smoothstep(-.1,.22,q.y)*.45); alb*=.75+.5*smoothstep(.3,.7,vn(vec2(an*60.,q.y*2.)))*.6; alb=mix(alb,vec3(.10,.05,.02),smoothstep(-.88,-1.02,q.y));
         n=normalize(n+.03*(vec3(vn(q*vec3(40,3,40)),vn(q*vec3(40,3,40)+9.),vn(q*vec3(40,3,40)+5.))-.5)); gl=.9;}
       else { float g=fbm(q*14.,4); alb=mix(vec3(.13,.082,.045),vec3(.40,.29,.175),g); alb*=.55+.6*ao; n=normalize(n+.35*(vec3(vn(q*45.),vn(q*45.+9.),vn(q*45.+5.))-.5)); gl=.07;}
       float nl=max(dot(n,KEY),0.),wr=max((dot(n,KEY)+.35)/1.35,0.); float fr=.04+.96*pow(1.-max(dot(n,-d),0.),5.);
       vec3 L=vec3(4.6,3.7,2.7)*nl+vec3(.9,.5,.25)*wr*.35;
       L+=vec3(.16,.33,.72)*1.0*max(dot(n,normalize(vec3(.1,-.75,-.55)))*.6+.4,0.)*ao;
       L+=vec3(.85,.70,.54)*.62*max(dot(n,normalize(vec3(-.55,.5,.75))),0.)*ao; L+=vec3(.05,.047,.045)*ao;
       vec3 rf=env(reflect(d,n)); col=alb*L+rf*fr*gl*ao*(id<1.5?1.6:1.); 
       col+=vec3(.9,.55,.28)*pow(1.-max(dot(n,-d),0.),3.)*wr*.5*(id<1.5?.5:1.);
     }}
   o=vec4(min(col,vec3(60.)),1.);
 }`});
 const s=new T.Scene();s.add(new T.Mesh(new T.PlaneGeometry(2,2),m));s.children[0].frustumCulled=false;
 return{scene:s,u};
}
