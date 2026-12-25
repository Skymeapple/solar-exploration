import * as T from 'three';import {NOISE,ss,rng} from './common.js';import {acornShot} from './acorn.js';import {transferShot} from './transfer.js';import {swingShot,PIVOT,ROPE,swingAngle} from './swing.js';
export const DUR=15,CUT1=[3.0,3.5],CUT2=[5.8,6.3],T2=3.0,T3=6.0;
const q=new URLSearchParams(location.search),W=+(q.get('w')||1920),H=+(q.get('h')||1080),N=+(q.get('n')||8);
const P=await(await fetch('/physics.json')).json();
const faces=[['Spectral','300','normal','spectral-latin-300-normal'],['Spectral','300','italic','spectral-latin-300-italic'],['Spectral','200','normal','spectral-latin-200-normal']];
for(const[f,w,s,n]of faces){const F=new FontFace(f,`url(/fonts/${n}.woff2)`,{weight:w,style:s});await F.load();document.fonts.add(F);}
const r=new T.WebGLRenderer({antialias:false,preserveDrawingBuffer:true});r.setPixelRatio(1);r.setSize(W,H);r.autoClear=false;r.outputColorSpace=T.LinearSRGBColorSpace;r.toneMapping=T.NoToneMapping;document.body.appendChild(r.domElement);
r.debug.checkShaderErrors=true;
const rt=(w,h,d=false,f=T.LinearFilter)=>new T.WebGLRenderTarget(w,h,{type:T.HalfFloatType,format:T.RGBAFormat,depthBuffer:d,minFilter:f,magFilter:f});
const hdr=rt(W,H,true),acc=[0,1].map(()=>new T.WebGLRenderTarget(W,H,{type:T.FloatType,format:T.RGBAFormat,depthBuffer:false,minFilter:T.NearestFilter,magFilter:T.NearestFilter}));
const L=6,down=[],up=[];for(let i=0;i<L;i++){const w=Math.max(2,W>>(i+1)),h=Math.max(2,H>>(i+1));down.push(rt(w,h));up.push(rt(w,h));}
const rays=[rt(W>>1,H>>1),rt(W>>1,H>>1)],mixT=rt(W,H);
const fsc=new T.Scene(),fcam=new T.Camera(),fq=new T.Mesh(new T.PlaneGeometry(2,2));fq.frustumCulled=false;fsc.add(fq);
const pm=(u,f,o={})=>new T.ShaderMaterial({glslVersion:T.GLSL3,depthTest:false,depthWrite:false,uniforms:u,vertexShader:`out vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:NOISE+`in vec2 v;out vec4 o;`+f,...o});
const go=(m,t)=>{fq.material=m;r.setRenderTarget(t);r.render(fsc,fcam);};
const tx=()=>({value:null}),fl=(x=0)=>({value:x}),v2=()=>({value:new T.Vector2()});
const mAdd=pm({t:tx(),k:fl()},`uniform sampler2D t;uniform float k;void main(){o=vec4(min(texture(t,v).rgb,vec3(80.))*k,k);}`,{transparent:true,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneFactor,blendEquation:T.AddEquation});
const mMix=pm({a:tx(),b:tx(),k:fl()},`uniform sampler2D a,b;uniform float k;void main(){o=vec4(mix(texture(a,v).rgb,texture(b,v).rgb,k),1.);}`);
const mDown=pm({t:tx(),px:v2(),first:fl()},`uniform sampler2D t;uniform vec2 px;uniform float first;vec3 g(vec2 p){vec3 c=min(texture(t,p).rgb,vec3(24.));if(first>.5){float l=max(c.r,max(c.g,c.b));c*=smoothstep(.75,2.2,l);}return c;}
 void main(){o=vec4((g(v)*4.+g(v+px)+g(v-px)+g(v+vec2(px.x,-px.y))+g(v+vec2(-px.x,px.y)))/8.,1.);}`);
const mUp=pm({t:tx(),b:tx(),px:v2()},`uniform sampler2D t,b;uniform vec2 px;void main(){vec3 c=vec3(0);for(int i=0;i<8;i++){float a=float(i)*.7854;c+=texture(t,v+vec2(cos(a),sin(a))*px*1.4).rgb;}o=vec4(c/8.*.85+texture(b,v).rgb,1.);}`);
const mRay=pm({t:tx(),s:v2(),st:fl(),first:fl()},`uniform sampler2D t;uniform vec2 s;uniform float st,first;void main(){vec3 c=vec3(0);vec2 d=(s-v)*st;for(int i=0;i<24;i++){vec2 p=v+d*(float(i)+h21(gl_FragCoord.xy)*first)/24.;vec3 x=texture(t,p).rgb;if(first>.5){float l=dot(x,vec3(.3,.5,.2));x=min(x,vec3(5.))*smoothstep(.95,1.7,l);}c+=x*(1.-.6*float(i)/24.);}o=vec4(c/17.,1.);}`);
const mFin=pm({t:tx(),b:tx(),ry:tx(),txt:tx(),rk:fl(),bk:fl(),ex:fl(1),fr:fl(),fade:fl(1),tint:fl(),px:v2(),dim:fl()},`uniform sampler2D t,b,ry,txt;uniform float rk,bk,ex,fr,fade,tint,dim;uniform vec2 px;
 vec3 tm(vec3 x){x=max(x,0.);const float a=2.51,bb=.03,c=2.43,d=.59,e=.14;return clamp((x*(a*x+bb))/(x*(c*x+d)+e),0.,1.);}
 void main(){vec2 q=v-.5;float r2=dot(q*vec2(1.6,1.),q*vec2(1.6,1.));vec2 ca=q*r2*.0022;vec3 c=vec3(texture(t,v+ca).r,texture(t,v).g,texture(t,v-ca).b);
  c+=texture(b,v).rgb*bk+texture(ry,v).rgb*rk;c*=ex*(1.-.42*smoothstep(.12,.95,r2));
  c*=1.-dim*smoothstep(.42,.05,v.y)*.42;
  c=tm(c*.80);float l=dot(c,vec3(.25,.6,.15));c=mix(vec3(l),c,1.10);c+=(1.-smoothstep(0.,.4,l))*vec3(-.004,.002,.010)*tint;c=pow(max(c,0.),vec3(1./2.2));
  vec4 x=texture(txt,v);c=mix(c,x.rgb/max(x.a,1e-4),x.a);
  float g=h21(gl_FragCoord.xy+fr*vec2(17.13,9.71))+h21(gl_FragCoord.yx+fr*vec2(5.3,23.7))-1.;c+=g*.013*(1.-l*.6);o=vec4(c*fade,1.);}`);
// ---------- lettering ----------
const cv=document.createElement('canvas');cv.width=W;cv.height=H;const g=cv.getContext('2d'),tt=new T.CanvasTexture(cv);tt.colorSpace=T.NoColorSpace;tt.premultiplyAlpha=true;tt.minFilter=T.LinearFilter;tt.generateMipmaps=false;
const day=s=>new Date(s+'T00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
const CAP=[[.45,2.95,day(P.depart),['An acorn leaves Earth.']],[3.65,5.85,null,[`It falls around the Sun for ${P.tof} days.`]],[6.55,9.15,`Mars, ${day(P.film_day)}`,['The oak is strong enough to hold a swing.']],
 [9.85,12.5,null,['On Earth, each swing would take four seconds.','On Mars, it takes six and a half.']]];
function text(t,lab){g.clearRect(0,0,W,H);const u=H/1080;g.textBaseline='alphabetic';g.textAlign='left';
 const put=(s,x,y,size,a,st='300',ls=0)=>{g.font=`${st} ${size*u}px Spectral`;g.letterSpacing=`${ls*size*u}px`;g.shadowColor=`rgba(0,0,0,${.55*a})`;g.shadowBlur=16*u;g.fillStyle=`rgba(250,243,232,${a})`;g.fillText(s,x*u,y*u);g.shadowBlur=0;};
 for(const[a,b,k,ls]of CAP){ls.forEach((s,i)=>{const d=i*.75;const al=ss(a+d,a+d+.55,t)*(1-ss(b-.4,b,t));if(al<=0)return;const n=ls.length;put(s,110,972-(n-1-i)*56,42,al);});
  if(k){const al=ss(a-.1,a+.4,t)*(1-ss(b-.4,b,t));if(al>0)put(k,111,920,27,al*.82,'italic 300');}}
 const al=ss(12.75,13.6,t);if(al>0){put('A Slower Swing',104,196,112,al,'200',-.012);}
 const e=ss(12.5,13.2,t);if(e>0&&lab){put('Earth',lab[0]/u+17,lab[1]/u+9,25,e*.88,'italic 300');}
 tt.needsUpdate=true;}
// ---------- shots ----------
const A=acornShot(),B=transferShot(P),C=swingShot(P);
const halton=(i,b)=>{let f=1,s=0;while(i>0){f/=b;s+=f*(i%b);i=Math.floor(i/b)}return s};
C.setup(0,W/H,W,H,0,0,0,0,0);const th0=swingAngle(P,0);
const match={pivot:C.project(PIVOT),seat:C.project(PIVOT.clone().add(new T.Vector3(Math.sin(th0)*(ROPE-.32),-Math.cos(th0)*(ROPE-.32),0)))};
function shot(k,t,n,target,fi){r.setRenderTarget(target);r.setClearColor(0,0);r.clear();
 if(k==2)C.shadows(r,t-T3+.25/24);
 for(let s=0;s<n;s++){const tt=t+(s+.5)/n*.5/24;const jx=halton(s+1,2)-.5,jy=halton(s+1,3)-.5,a=(s+halton(fi%16+1,2))*2.39996,R=Math.sqrt((s+.5)/n),lx=Math.cos(a)*R,ly=Math.sin(a)*R;let sc,cam;
  if(k==0){A.u.uT.value=tt;A.u.uRes.value.set(W,H);A.u.uJit.value.set(jx,jy);A.u.uLens.value.set(lx,ly);sc=A.scene;cam=fcam}
  else if(k==1){B.u.uRes.value.set(W,H);B.update(tt-T2,T3-T2,W/H,H,match,jx*2/H,jy*2/H);sc=B.scene;cam=B.cam}
  else{C.setup(tt-T3,W/H,W,H,jx,jy,lx,ly,s+fi*31);sc=C.scene;cam=C.cam}
  r.setRenderTarget(hdr);r.setClearColor(0,1);r.clear();r.render(sc,cam);mAdd.uniforms.t.value=hdr.texture;mAdd.uniforms.k.value=1/n;go(mAdd,target);}}
window.frame=(i,fps=24,only)=>{const t=i/fps;const x1=ss(...CUT1,t),x2=ss(...CUT2,t);let a,b=-1,k=0;
 if(t<CUT1[0])a=0;else if(t<CUT1[1]){a=0;b=1;k=x1}else if(t<CUT2[0])a=1;else if(t<CUT2[1]){a=1;b=2;k=x2}else a=2;
 const n=s=>s==2?(t<10?N+4:N):s==1?N*2:N*3;
 shot(a,t,n(a),acc[0],i);let src=acc[0];if(b>=0){shot(b,t,n(b),acc[1],i);mMix.uniforms.a.value=acc[0].texture;mMix.uniforms.b.value=acc[1].texture;mMix.uniforms.k.value=k;go(mMix,mixT);src=mixT}
 else{mMix.uniforms.a.value=src.texture;mMix.uniforms.b.value=src.texture;mMix.uniforms.k.value=0;go(mMix,mixT);src=mixT}
 let p=src;for(let j=0;j<L;j++){mDown.uniforms.t.value=p.texture;mDown.uniforms.px.value.set(1/p.width,1/p.height);mDown.uniforms.first.value=j==0?1:0;go(mDown,down[j]);p=down[j];}
 for(let j=L-2;j>=0;j--){mUp.uniforms.t.value=p.texture;mUp.uniforms.b.value=down[j].texture;mUp.uniforms.px.value.set(1/p.width,1/p.height);go(mUp,up[j]);p=up[j];}
 const F=mFin.uniforms;const w2=a==2?1:b==2?k:0;let lab=null;
 if(w2>0){C.setup(t-T3,W/H,W,H,0,0,0,0,0);const s=C.cam.position.clone().addScaledVector(C.U.uSun.value,1000).project(C.cam);mRay.uniforms.s.value.set(s.x*.5+.5,s.y*.5+.5);
  mRay.uniforms.t.value=src.texture;mRay.uniforms.st.value=.75;mRay.uniforms.first.value=1;go(mRay,rays[0]);mRay.uniforms.t.value=rays[0].texture;mRay.uniforms.st.value=.03;mRay.uniforms.first.value=0;go(mRay,rays[1]);
  const e=C.cam.position.clone().addScaledVector(C.U.uEarth.value,1000).project(C.cam);lab=[(e.x*.5+.5)*W,(.5-e.y*.5)*H];}
 F.tint.value=.12+.88*w2;F.rk.value=w2*.075;F.ry.value=rays[1].texture;F.bk.value=.085;F.b.value=p.texture;F.t.value=src.texture;F.ex.value=1;F.fr.value=i%97;F.fade.value=ss(0,.5,t)*(1-ss(14.75,15.05,t)*.9);F.px.value.set(1/W,1/H);F.dim.value=w2*(1-ss(12.2,13,t));
 text(t,lab);F.txt.value=tt;go(mFin,null);return C.stats;};
window.grab=async()=>{const b=await new Promise(f=>r.domElement.toBlob(f,'image/png'));const u=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
window.ready=true;
