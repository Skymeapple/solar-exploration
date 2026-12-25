// Shot 2 - the real 2033-34 transfer orbit, seen from north of the ecliptic, ending as a pendulum.
import * as T from 'three'; import {NOISE,lerp,ss,smoother,clamp} from './common.js';
export function transferShot(P){
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,0,10);
 const bgU={uRes:{value:new T.Vector2()},uJit:{value:new T.Vector2()},uSunP:{value:new T.Vector2()},uZ:{value:1},uRot:{value:0},uC:{value:new T.Vector2()},uFade:{value:1},
  uE:{value:new T.Vector4()},uM:{value:new T.Vector4()},uShip:{value:new T.Vector3()},uT:{value:0}};
 // uE/uM: planet disc x,y,radius (in half-heights) + light angle is towards the Sun
 const bg=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({glslVersion:T.GLSL3,uniforms:bgU,depthTest:false,vertexShader:`void main(){gl_Position=vec4(position.xy,0.,1.);}`,
 fragmentShader:NOISE+/* glsl */`uniform vec2 uRes,uJit,uSunP,uC;uniform float uZ,uRot,uFade,uT;uniform vec4 uE,uM;uniform vec3 uShip;out vec4 o;
 vec4 planet(vec2 p,vec4 e,int k){vec2 q=(p-e.xy)/e.z;float r=length(q);float px=2./uRes.y/e.z;vec3 c=vec3(0);vec2 L2=normalize(uSunP-e.xy);vec3 L=normalize(vec3(L2,.28));
   vec3 at=k==0?vec3(.25,.55,1.3):vec3(.9,.42,.2); float lim=max(dot(normalize(q+1e-5),L2)*.6+.4,0.);
   float g=exp(-max(r-1.,0.)*(k==0?9.:16.))*step(1.,r)*lim*.55; 
   if(r<1.){vec3 n=vec3(q,sqrt(1.-r*r));vec3 s=n*2.4+vec3(uT*.05,0,k*7);float l=max(dot(n,L),0.);vec3 a;
     if(k==0){float cl=smoothstep(.45,.75,fbm(s*2.+fbm(s*2.,3)*1.4,6));a=mix(mix(vec3(.02,.07,.19),vec3(.13,.14,.06),smoothstep(.5,.56,fbm(s,5))),vec3(.9),cl);}
     else {float f=fbm(s*1.4+fbm(s*2.,3),6);a=mix(vec3(.20,.075,.035),vec3(.62,.30,.15),smoothstep(.25,.7,f));a=mix(a,vec3(.85,.8,.78),smoothstep(.80,.9,n.y+.12*fbm(s*3.,3)));}
     c=a*l*2.2+at*pow(1.-n.z,3.)*l*1.4+a*.006;}
   return vec4(c+at*g,smoothstep(1.+px,1.-px,r));}
 void main(){vec2 p=(gl_FragCoord.xy+uJit-.5*uRes)/(.5*uRes.y);
   float c=cos(uRot),s=sin(uRot);vec2 q=mat2(c,s,-s,c)*(p*.35+uC*.05);vec3 d=normalize(vec3(q,1.6+.25*log(uZ+1.)));
   vec3 col=vec3(.0035,.0045,.009)+stars(d,.045)*.75;
   float mw=fbm(d*3.+vec3(5.,2.,0),5);col+=vec3(.028,.022,.030)*pow(mw,3.)*2.4;
   float r=length(p-uSunP);float rs=.030; vec2 sd=p-uSunP;
   float ray=.75+.5*vn(vec2(atan(sd.y,sd.x)*7.,uT*.4));
   col+=vec3(1.,.72,.42)*(.030/(r+.02)*exp(-r*1.3)*ray*.55+.35*exp(-r*r*55.))+vec3(28.,23.,17.)*smoothstep(rs+.004,rs-.004,r);
   col+=vec3(1.,.55,.25)*.045*exp(-r*1.4);
   vec4 e=planet(p,uE,0);col=mix(col,vec3(0),e.a)+e.rgb;vec4 m=planet(p,uM,1);col=mix(col,vec3(0),m.a)+m.rgb;
   float k=length(p-uShip.xy);col+=uShip.z*(vec3(1.,.80,.48)*(9.*exp(-k*k*26000.)+.35*exp(-k*70.)));
   o=vec4(col*uFade,1.);}`}));bg.frustumCulled=false;bg.renderOrder=0;scene.add(bg);
 function ribbon(n,color){const g=new T.BufferGeometry();const pos=new Float32Array(n*2*3),a=new Float32Array(n*2*2);const idx=[];
  for(let i=0;i<n-1;i++){const k=2*i;idx.push(k,k+1,k+2,k+1,k+3,k+2);}
  g.setIndex(idx);g.setAttribute('position',new T.BufferAttribute(pos,3));g.setAttribute('a',new T.BufferAttribute(a,2));
  const m=new T.Mesh(g,new T.ShaderMaterial({glslVersion:T.GLSL3,transparent:true,blending:T.AdditiveBlending,depthTest:false,depthWrite:false,side:T.DoubleSide,uniforms:{c:{value:new T.Color(...color)}},
   vertexShader:`in vec2 a;out vec2 v;void main(){v=a;gl_Position=vec4(position.xy,0.,1.);}`,
   fragmentShader:`precision highp float;in vec2 v;uniform vec3 c;out vec4 o;void main(){float g=exp(-v.x*v.x*5.);o=vec4(c*g*v.y,1.);}`}));
  m.frustumCulled=false;m.renderOrder=1;scene.add(m);
  m.set=(pts,w,alpha,asp,jx,jy)=>{for(let i=0;i<n;i++){const p=pts[i],q=pts[Math.min(i+1,n-1)],r=pts[Math.max(i-1,0)];let tx=q[0]-r[0],ty=q[1]-r[1];const l=Math.hypot(tx,ty)||1;tx/=l;ty/=l;
    for(let s=0;s<2;s++){const k=2*i+s,e=s?1:-1;pos[3*k]=(p[0]-ty*w*e+jx)/asp;pos[3*k+1]=p[1]+tx*w*e+jy;a[2*k]=e;a[2*k+1]=alpha(i/(n-1));}}
   g.attributes.position.needsUpdate=true;g.attributes.a.needsUpdate=true;};
  return m;}
 const N=241,rE=ribbon(N,[.16,.38,.85]),rM=ribbon(N,[.85,.34,.16]),rP=ribbon(N,[2.6,1.75,.85]),rR=ribbon(2,[1.5,1.25,.95]);
 const at=(A,f)=>{const x=clamp(f)*240,i=Math.min(239,Math.floor(x)),t=x-i;return[lerp(A[i][0],A[i+1][0],t),lerp(A[i][1],A[i+1][1],t)]};
 // match = {pivot:[x,y], seat:[x,y]} in half-height units: where the next shot puts the branch and the child
 function update(t,dur,asp,H,match,jx,jy){
  const f=smoother(.10,.97,t/dur)*.55+.45*ss(.0,.98,t/dur); // time along the flight, easing to rest like a swing at its top
  const end=P.path[240],ex=match.seat[0]-match.pivot[0],ey=match.seat[1]-match.pivot[1];
  const S1=Math.hypot(ex,ey)/Math.hypot(...end),rot=Math.atan2(ey,ex)-Math.atan2(end[1],end[0]);
  const c=Math.cos(rot),s=Math.sin(rot),R=p=>[p[0]*c-p[1]*s,p[0]*s+p[1]*c];
  const k=smoother(-.02,.74,t/dur),S=Math.exp(lerp(Math.log(S1*5.2),Math.log(S1),k));
  const e0=R(P.path[0]),ship0=R(at(P.path,f));
  // begin beside the Earth, end with the Sun exactly on the pivot
  const fw=1-k*S1/S,foc=[ship0[0]*fw,ship0[1]*fw],scr=[lerp(.30,match.pivot[0],k),lerp(-.05,match.pivot[1],k*k)];
  const X=p=>{const q=R(p);return[(q[0]-foc[0])*S+scr[0],(q[1]-foc[1])*S+scr[1]]};
  const sun=X([0,0]),E=X(at(P.earth_track,f)),M=X(at(P.mars_track,f)),sh=X(at(P.path,f));
  const u=bgU;u.uSunP.value.set(...sun);u.uZ.value=S/S1;u.uRot.value=.25*k;u.uC.value.set(-scr[0]+foc[0]*S*.2,-scr[1]+foc[1]*S*.2);u.uT.value=t;
  u.uE.value.set(E[0],E[1],lerp(.27,.018,ss(0,.62,k)),0);u.uM.value.set(M[0],M[1],lerp(.03,.085,ss(.5,1,t/dur)),0);
  u.uShip.value.set(sh[0],sh[1],ss(.02,.12,t/dur));u.uJit.value.set(-jx*H/2,-jy*H/2);
  const px=2/H;
  rE.set(P.earth_orbit.map(X),1.6*px,()=>.30*ss(.1,.4,t/dur),asp,jx,jy);rM.set(P.mars_orbit.map(X),1.6*px,()=>.30*ss(.1,.4,t/dur),asp,jx,jy);
  const pts=[];for(let i=0;i<N;i++)pts.push(X(at(P.path,f*i/(N-1))));
  rP.set(pts,2.8*px,x=>.12+.88*Math.pow(x,2.2),asp,jx,jy);
  rR.set([sun,sh],2.*px,()=>.42*ss(.62,.93,t/dur),asp,jx,jy);
 }
 return{scene,cam,update,u:bgU};
}
