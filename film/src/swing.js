// Shot 3 - Hellas Planitia, 2088. Units are metres. The camera pulls back from a child on a swing to the planet they live on.
import * as T from 'three'; import {NOISE,SKY,rng,lerp,ss,smoother,clamp} from './common.js';
const D2R=Math.PI/180, V=(x,y,z)=>new T.Vector3(x,y,z);
export const PIVOT=V(1.3,4.62,3), ROPE=4, DOME=20;
export const FOV=36;
export function swingAngle(P,t){return P.swing.amp_deg*D2R*Math.cos(2*Math.PI*t/P.swing.mars)} // t=0: forward extreme
const LAMPS=[V(-2.6,3.9,1.5),V(3.6,4.7,.6),V(-1.2,5.4,3.4),V(2.6,6.4,-2.2),V(-4.4,5.2,-1.2),V(.4,7.2,2.6)];

// ---------- value noise for the terrain mesh ----------
const hh=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5453;return s-Math.floor(s)};
const vn=(x,y)=>{const i=Math.floor(x),j=Math.floor(y);let f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);return lerp(lerp(hh(i,j),hh(i+1,j),f),lerp(hh(i,j+1),hh(i+1,j+1),f),g)};
const fb=(x,y,n)=>{let a=.5,s=0;for(let i=0;i<n;i++){s+=a*vn(x,y);[x,y]=[1.6*x-1.2*y+7.3,1.2*x+1.6*y+3.1];a*=.5}return s};
function height(x,z){const r=Math.hypot(x,z);
 const wx=x+18*fb(x*.012,z*.012,3),wz=z+30*fb(x*.01+5,z*.01,3);
 let d=1-Math.abs(2*(((wz*.017+wx*.006+1.5*fb(x*.006,z*.006,2))%1+1)%1)-1); d=d*d*(3-2*d);
 const near=ss(21,60,r); let h=near*(d*4.6*(.4+.9*vn(x*.008+3,z*.008))-1.2)+(fb(x*.09,z*.09,4)-.47)*1.1*ss(20.5,30,r);
 h-=2.2*ss(30,60,z)*ss(40,10,Math.abs(x-4)); // a shallow hollow under the camera's path
 // mesas on the horizon, leaving a gap for the Sun
 const az=Math.atan2(x,-z)/D2R; const far=ss(900,1500,r);
 if(far>0){const m=ss(.44,.56,fb(az*.085+20,r*.0011,4)); const gap=lerp(.40,1,ss(9,22,Math.abs(az+15)));
  h+=far*(m*(95+70*fb(az*.2,3,3))*gap+30*fb(x*.004,z*.004,5))*(1+.55*ss(1700,3400,r)*ss(2,25,az));}
 return h;}

const LIGHT=/* glsl */`
uniform sampler2D uShadow;uniform mat4 uSM;uniform float uPass;uniform vec3 uCam;uniform float uTime;uniform vec3 uLamp[6];uniform float uSeed;
float shadow(vec3 p){vec4 q=uSM*vec4(p,1.);vec3 c=q.xyz*.5+.5;if(c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.)return 1.;float s=0.;
  float a=h21(gl_FragCoord.xy+uSeed)*6.283;for(int i=0;i<4;i++){float b=a+float(i)*1.5708;vec2 o=vec2(cos(b),sin(b))*(float(i)+.6)*.00026;s+=step(c.z-.00022,texture(uShadow,c.xy+o).r);}return s*.25;}
vec3 hazeC(vec3 d){float a=acos(clamp(dot(d,uSun),-1.,1.))*57.3;return vec3(.46,.245,.140)*(.62+.38*smoothstep(150.,20.,a))+vec3(.16,.40,.80)*.66*exp(-a/9.5)+vec3(.55,.80,1.10)*.8*exp(-a/3.2);}
vec3 amb(vec3 n){float u=n.y*.5+.5;vec3 f=normalize(vec3(uSun.x,.0,uSun.z));return mix(vec3(.12,.075,.05),vec3(.30,.215,.19),u)+vec3(.30,.31,.36)*max(dot(n,f)*.5+.5,0.)*.45;}
vec3 lamps(vec3 p,vec3 n){vec3 s=vec3(0);for(int i=0;i<6;i++){vec3 l=uLamp[i]-p;float r=dot(l,l);s+=vec3(1.,.56,.22)*(.5+.5*max(dot(n,normalize(l)),0.))/(r+.25);}return s*1.05;}
const vec3 SUNC=vec3(6.4,4.6,2.9);
vec3 fog(vec3 c,vec3 p){vec3 v=p-uCam;float d=length(v);v/=d;return mix(hazeC(v),c,exp(-d/2300.));}
`;
const U={uSun:{value:V()},uEarth:{value:V()},uDusk:{value:0},uShadow:{value:null},uSM:{value:new T.Matrix4()},uPass:{value:0},uCam:{value:V()},uTime:{value:0},uLamp:{value:LAMPS},uSeed:{value:0}};
function mat(vs,fs,o={},extra={}){return new T.ShaderMaterial({glslVersion:T.GLSL3,uniforms:{...U,...extra},
 vertexShader:`precision highp float;uniform float uTime;out vec3 wp;out vec3 wn;out vec2 vuv;out vec4 vk;`+vs,
 fragmentShader:NOISE+SKY+LIGHT+`in vec3 wp;in vec3 wn;in vec2 vuv;in vec4 vk;out vec4 o;\n`+fs,...o});}
const BASIC=`void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;wn=mat3(modelMatrix)*normal;vuv=uv;vk=vec4(0);gl_Position=projectionMatrix*viewMatrix*w;}`;
const HEAD=`void main(){ if(uPass>.5){o=vec4(1);return;}`;

// ---------- oak ----------
function buildTree(){
 const R=rng(2033),pos=[],nor=[],uv=[],idx=[],leaves=[];
 const G=()=>R()+R()+R()-1.5;
 function tube(P,r,sides){let base=pos.length/3,L=0;let up=V(0,0,1);if(Math.abs(P[1].clone().sub(P[0]).normalize().z)>.8)up=V(1,0,0);
  for(let i=0;i<P.length;i++){const t=P[Math.min(i+1,P.length-1)].clone().sub(P[Math.max(i-1,0)]).normalize();const a=up.clone().cross(t).normalize(),b=t.clone().cross(a);up=b.clone().cross(t).multiplyScalar(-1).length()>0?t.clone().cross(a).cross(t).normalize():up;up=b;
   const aa=b.clone().cross(t).normalize(); if(i)L+=P[i].distanceTo(P[i-1]);
   for(let j=0;j<=sides;j++){const th=j/sides*2*Math.PI;const n=aa.clone().multiplyScalar(Math.cos(th)).addScaledVector(b,Math.sin(th));
    pos.push(P[i].x+n.x*r[i],P[i].y+n.y*r[i],P[i].z+n.z*r[i]);nor.push(n.x,n.y,n.z);uv.push(j/sides*Math.max(1,Math.round(r[0]*14)),L);}
   if(i)for(let j=0;j<sides;j++){const p=base+(i-1)*(sides+1)+j,q=p+sides+1;idx.push(p,p+1,q,p+1,q+1,q);}
   up=b;}}
 const clear=p=>p.z>.6&&p.y<4.75&&Math.abs(p.x-1.6)<5.2||p.y<3.35;
 const mass=q=>.5*vn(q.x*.62+q.y*.35+20,q.z*.62-q.y*.5+20)+.5*vn(q.y*.8+q.x*.3+7,q.z*.45-q.x*.45+31);
 function leaf(p,d,n){for(let i=0;i<n;i++){const q=p.clone().add(V(G()*.20,G()*.17,G()*.20));if(clear(q)||mass(q)<.43)continue;
   const e=new T.Euler(G()*1.5+.5,R()*6.283,G()*1.5);const k=new T.Quaternion().setFromEuler(e);leaves.push([q.x,q.y,q.z,.105+.075*R(),k.x,k.y,k.z,k.w,R(),R()]);}}
 function grow(p,d,r,len,lvl){ if(lvl>1&&clear(p.clone().addScaledVector(d,len*.6)))d.y+=.7,d.normalize();
  const n=lvl<2?9:lvl<4?6:4,P=[p.clone()],rr=[r];const g=[.05,.34,.40,.42,.42,.4][lvl];d=d.clone();
  for(let i=1;i<=n;i++){d.x+=G()*g;d.y+=G()*g*.8+(lvl==1?.0:lvl>2?.025:.03);d.z+=G()*g;d.normalize();
   const h=Math.hypot(p.x,p.z);if(h>7.4){d.x-=p.x/h*.16;d.z-=p.z/h*.16;d.y+=.05;d.normalize();} {const cy=(p.y-6.2)/6.4;if((h/8.4)**2+cy*cy>.92&&cy>0)d.y-=.22;}
   p=p.clone().addScaledVector(d,len/n);P.push(p.clone());rr.push(r*(1-.42*i/n));
   if(lvl>=1&&lvl<5&&i>=n*.3&&R()<[0,.62,.72,.85,.75][lvl]){side(p,d,rr[i],len*lerp(.78,.5,i/n),lvl);}
   if(lvl>=4)leaf(p,d,lvl==5?4:3);}
  {const e=p.clone().addScaledVector(d,rr[n]*.9);P.push(e);rr.push(rr[n]*.55);P.push(e.clone().addScaledVector(d,rr[n]*.4));rr.push(.0005);}
  tube(P,rr,lvl<1?22:lvl<2?14:lvl<3?8:lvl<4?5:3);
  if(lvl<5&&lvl>0){if(lvl<3)grow(p,d.clone(),rr[n]*.97,len*.6,lvl+1);else side(p,d,rr[n]*1.15,len*.62,lvl,.38);side(p,d,rr[n]*1.15,len*.62,lvl,.55);}
  if(lvl==5)leaf(p,d,5);}
 function side(p,d,r,len,lvl,a0){const q=V(G(),G()*.6+.12,G()).cross(d).normalize();const a=(a0||.72)+G()*.25;const e=d.clone().multiplyScalar(Math.cos(a)).addScaledVector(q,Math.sin(a)).normalize();
  if(lvl<3&&e.y<-.05)e.y=.1;grow(p,e.normalize(),Math.max(.007,r*(.5+.2*R())),len,lvl+1);}
 // trunk with a flared foot
 const tp=[],tr=[];for(let i=0;i<=14;i++){const y=i/14*3.5-.3;tp.push(V(.10*Math.sin(y*1.1),y,.07*Math.sin(y*1.7+1)));tr.push(.42*(1-.09*y)+.34*Math.exp(-(y+.3)*2.6));}tube(tp,tr,40);
 for(let k=0;k<7;k++){const a=k/7*6.283+.9+G()*.2;if(Math.abs(((a-Math.PI/2+Math.PI)%(2*Math.PI))-Math.PI)<.42)continue;const e=.16+.34*R();grow(V(.06,2.55+.13*k,0),V(Math.cos(a)*Math.cos(e),Math.sin(e),Math.sin(a)*Math.cos(e)),.19+.05*R(),4.2+R()*.9,1);}
 grow(V(0,3.1,0),V(.05,1,-.05),.26,4.4,1);grow(V(0,3.1,0),V(-.4,1,.3).normalize(),.2,4.2,1);grow(V(0,3.0,0),V(.45,1,.25).normalize(),.2,4.2,1);
 // the limb that holds the swing
 const c=new T.CatmullRomCurve3([V(0,2.6,0),V(.35,3.55,.7),V(.95,4.35,1.75),V(1.26,4.66,2.7),V(1.36,4.70,3.35),V(1.5,4.95,4.3),V(1.95,5.45,5.2)]);
 const LP=c.getSpacedPoints(26);tube(LP,LP.map((_,i)=>lerp(.215,.075,Math.pow(i/26,.8))),16);
 for(let i=9;i<=26;i++)if(R()<.62||i>22){const a=G()*1.1;grow(LP[i],V(Math.sin(a)*.9+(R()-.5),.75+R()*.4,.3*G()+.12).normalize(),.05,1.9,3);}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('normal',new T.Float32BufferAttribute(nor,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);
 return{g,leaves};}

function inst(geo,data,strides,names,n){const g=new T.InstancedBufferGeometry();g.index=geo.index;for(const k in geo.attributes)g.setAttribute(k,geo.attributes[k]);
 const tot=strides.reduce((a,b)=>a+b),buf=new T.InstancedInterleavedBuffer(new Float32Array(data),tot);let o=0;names.forEach((k,i)=>{g.setAttribute(k,new T.InterleavedBufferAttribute(buf,strides[i],o));o+=strides[i]});g.instanceCount=n;return g;}
const QROT=`vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}`;

export function swingShot(P){
 const S=new T.Scene(),add=(g,m,o=0)=>{const x=new T.Mesh(g,m);x.frustumCulled=false;x.renderOrder=o;S.add(x);return x};
 const az=-14*D2R,el=4*D2R; U.uSun.value.set(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el));
 const ea=az+P.earth_daz*D2R,ee=P.earth_alt*D2R; U.uEarth.value.set(Math.sin(ea)*Math.cos(ee),Math.sin(ee),-Math.cos(ea)*Math.cos(ee));
 // sky
 const skyM=mat(`uniform mat4 iVP;void main(){vec4 a=iVP*vec4(position.xy,1.,1.);wp=a.xyz/a.w;wn=vec3(0);vuv=uv;vk=vec4(0);gl_Position=vec4(position.xy,.99999,1.);}`,
  HEAD+`o=vec4(sky(normalize(wp-uCam),true),1.);}`,{depthWrite:false},{iVP:{value:new T.Matrix4()}});
 const skyMesh=add(new T.PlaneGeometry(2,2),skyM,1);
 // terrain
 {const nr=330,na=900,p=[],ix=[];for(let i=0;i<=nr;i++){const r=20.2*Math.pow(5200/20.2,Math.pow(i/nr,1.0));for(let j=0;j<=na;j++){const a=j/na*6.28318530718,x=Math.sin(a)*r,z=Math.cos(a)*r;p.push(x,height(x,z),z);if(i&&j){const q=i*(na+1)+j,w=q-na-1;ix.push(w-1,q-1,q,w-1,q,w);}}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(p.length/3*2),2));g.setIndex(ix);g.computeVertexNormals();
  add(g,mat(BASIC,HEAD+/* glsl */`
   float r=length(wp-uCam);vec3 n=normalize(wn);float k=exp(-r/90.);
   vec2 q=wp.xz;float w=fbm(q*.05,3)*7.;
   float ph=(q.y*.95+q.x*.32)*4.6+w*2.4+vn(q*.6)*1.6;float amp=smoothstep(.35,.62,vn(q*.045+7.))*k; n.xz+=vec2(.32,.95)*cos(ph)*.17*amp;
   vec2 e=vec2(.06,0);float b0=fbm(q*2.2,5);n.xz-=vec2(fbm(q*2.2+e.xy*2.2,5)-b0,fbm(q*2.2+e.yx*2.2,5)-b0)*4.5*(.12+.88*k)*.8; n=normalize(n);
   vec3 alb=mix(vec3(.34,.150,.075),vec3(.56,.300,.165),smoothstep(.25,.7,fbm(q*.07+2.,5)));alb*=.80+.45*b0;
   float st=1.-smoothstep(.72,.93,normalize(wn).y);float ly=.6+.8*fbm(vec2(wp.y*.11+fbm(q*.01,3)*2.,2.),4);alb=mix(alb,vec3(.42,.20,.115)*ly,st*smoothstep(500.,900.,r));
   float nl=max(dot(n,uSun),0.);vec3 c=alb*(SUNC*vec3(.95,1.,1.18)*nl*shadow(wp+n*.05)+amb(n)*.95);
   float g=exp(-max(length(wp.xz)-20.,0.)/5.);c+=alb*vec3(1.,.58,.26)*.20*g;
   o=vec4(fog(c,wp),1.);}`),.5);}
 // rocks
 {const R=rng(7),d=[];let n=0;const ge=new T.IcosahedronGeometry(1,3);{const a=ge.attributes.position;for(let i=0;i<a.count;i++){const v=V().fromBufferAttribute(a,i).normalize();const s=.62+.62*fb(v.x*1.7+v.z*.9+9,v.y*1.7-v.z*1.3+4,3)-.18*Math.max(0,vn(v.x*2+5,v.z*2+v.y*2)-.5);a.setXYZ(i,v.x*s,v.y*s*.72,v.z*s);}ge.computeVertexNormals();}
  while(n<5200){const r=21.8+Math.pow(R(),1.6)*240,a=R()*6.283,x=Math.sin(a)*r,z=Math.cos(a)*r;if(vn(x*.05,z*.05)<.42&&R()<.8)continue;if(Math.hypot(x-5,z-68)<7)continue;const s=.05+.75*Math.pow(R(),7)+.09*R();d.push(x,height(x,z)-.12*s,z,s,R()*6.28,R());n++;}
  add(inst(ge,d,[4,2],['iA','iB'],n),mat(`in vec4 iA;in vec2 iB;void main(){float c=cos(iB.x),s=sin(iB.x);mat3 m=mat3(c,0,-s,0,1,0,s,0,c);vec3 q=position*vec3(1.,.7+.6*iB.y,.8);wp=m*q*iA.w+iA.xyz;wn=m*normal;vuv=iB;vk=iA;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
   HEAD+`vec3 n=normalize(wn+.5*(vec3(vn(wp*9.),vn(wp*9.+7.),vn(wp*9.+3.))-.5));vec3 a=mix(vec3(.20,.10,.065),vec3(.40,.22,.14),vuv.y)*(.7+.6*fbm(wp*4.,3));a=mix(a,vec3(.5,.27,.15),smoothstep(.5,1.,n.y)*.6);
   o=vec4(fog(a*(SUNC*max(dot(n,uSun),0.)*shadow(wp+n*.04)+amb(n)*.85),wp),1.);}`));}
 // soil inside the dome
 const mound=(x,z)=>.28*Math.exp(-(x*x+z*z)/14)+.10*Math.sin(x*.45+1)*Math.cos(z*.38);
 const worn=(x,z)=>Math.exp(-(((x-1.3)/1.35)**2+((z-3)/.5)**2)*1.1);
 {const g=new T.PlaneGeometry(41,41,160,160);g.rotateX(-Math.PI/2);const a=g.attributes.position;for(let i=0;i<a.count;i++){a.setY(i,mound(a.getX(i),a.getZ(i)))}g.computeVertexNormals();
  add(g,mat(BASIC,HEAD+`if(length(wp.xz)>20.3)discard;float w=exp(-(pow((wp.x-1.3)/1.35,2.)+pow((wp.z-3.)/.5,2.))*1.1);float f=fbm(wp.xz*5.,4);
   vec3 a=mix(vec3(.050,.062,.018),vec3(.105,.100,.035),f);a=mix(a,vec3(.27,.165,.095)*(.6+.8*f),smoothstep(.25,.7,w+.3*(f-.5)));vec3 n=normalize(wn+vec3(vn(wp.xz*9.)-.5,0,vn(wp.xz*9.+4.)-.5)*.5);
   o=vec4(a*(SUNC*(max(dot(n,uSun),0.)+.12)*shadow(wp+vec3(0,.03,0))+amb(n)*.8+lamps(wp,n)),1.);}`,{side:T.DoubleSide}));}
 // grass and flowers
 {const R=rng(11),d=[];let n=0;while(n<125000){let x,z;if(R()<.62){x=1.6+(R()+R()-1)*8.5;z=4.5+(R()+R()-1)*8.5}else{const r=19.6*Math.sqrt(R()),a=R()*6.283;x=r*Math.cos(a);z=r*Math.sin(a)}const rr=Math.hypot(x,z);if(rr>19.6||rr<.45||worn(x,z)>.30+.5*R())continue;const s=(.13+.20*R()*(.5+vn(x*.7,z*.7)))*(1-.5*worn(x,z));d.push(x,mound(x,z)-.02,z,s,R()*6.283,R(),R(),vn(x*.5+3,z*.5));n++;}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-1,0,0, 1,0,0, -.7,.5,0, .7,.5,0, 0,1,0],3));g.setIndex([0,1,2,1,3,2,2,3,4]);
  add(inst(g,d,[4,4],['iA','iB'],n),mat(`in vec4 iA;in vec4 iB;void main(){float h=position.y;float c=cos(iB.x),s=sin(iB.x);float w=.0062+.004*iB.y;vec3 side=vec3(c,0,s),f=vec3(-s,0,c);
    float b=(.25+.75*iB.z)*iA.w*.75+ .02*sin(uTime*1.1+iA.x*.9+iA.z*.6+iB.y*2.);wp=iA.xyz+side*position.x*w+vec3(0,h*iA.w*(1.-.25*iB.z),0)+f*b*h*h;wn=normalize(cross(side,vec3(0,1,0)+f*b*2.*h/iA.w));vuv=vec2(position.x,h);vk=iB;gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
   HEAD+`vec3 n=normalize(wn);vec3 v=normalize(uCam-wp);if(dot(n,v)<0.)n=-n;vec3 a=mix(vec3(.060,.085,.020),vec3(.165,.160,.045),vk.y*.6+vk.w*.4);a=mix(a,vec3(.33,.27,.10),step(.87,vk.z)*.8);float ao=.18+.82*vuv.y;float s=shadow(wp);
   float tr=pow(max(dot(-v,uSun),0.),3.);vec3 c=a*(SUNC*s*(max(dot(n,uSun),0.)*.45+.13+1.1*tr*vuv.y)+amb(vec3(0,1,0))*.95+lamps(wp,n))*ao;c+=SUNC*s*.03*pow(max(dot(reflect(-uSun,n),v),0.),12.)*vuv.y;o=vec4(c,1.);}`,{side:T.DoubleSide}));
  const f=[];let m=0;while(m<900){const r=18*Math.sqrt(R()),a=R()*6.283,x=r*Math.cos(a),z=r*Math.sin(a);if(vn(x*.6+9,z*.6)<.5||worn(x,z)>.1)continue;f.push(x,mound(x,z)+.17+.12*R(),z,.016+.012*R(),R(),R());m++;}
  add(inst(new T.IcosahedronGeometry(1,1),f,[4,2],['iA','iB'],m),mat(`in vec4 iA;in vec2 iB;void main(){wp=iA.xyz+position*iA.w*vec3(1.,.55,1.);wn=normal;vuv=iB;vk=vec4(0);gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
   HEAD+`vec3 n=normalize(wn);vec3 a=vuv.x<.7?vec3(.85,.82,.72):vec3(.9,.62,.12);o=vec4(a*(SUNC*shadow(wp)*(.35+max(dot(n,uSun),0.)*.6)+amb(n)+lamps(wp,n)),1.);}`));}
 // tree
 const tree=buildTree();
 add(tree.g,mat(BASIC,HEAD+/* glsl */`vec3 n=normalize(wn);float f=fbm(vec2(vuv.x*9.,vuv.y*2.6),5),g=abs(fbm(vec2(vuv.x*15.+f*2.,vuv.y*3.4),4)-.47)*3.2;
   vec3 a=mix(vec3(.050,.036,.026),vec3(.21,.155,.11),clamp(g*.8+f*.35,0.,1.));a=mix(a,vec3(.12,.15,.055),smoothstep(.55,.72,fbm(wp*1.8,4))*.55);
   n=normalize(n+.55*(vec3(vn(vec3(vuv*vec2(24.,5.),1.)),vn(vec3(vuv*vec2(24.,5.),7.)),vn(vec3(vuv*vec2(24.,5.),4.)))-.5));
   o=vec4(a*(SUNC*(max(dot(n,uSun),0.)*.9+.1*max(dot(n,uSun)+.4,0.))*shadow(wp+n*.05)+amb(n)*(.4+.6*clamp(g,0.,1.))*.85+lamps(wp,n)),1.);}`));
 {const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute([-.5,0,.10, 0,0,0, .5,0,.10, -.5,1,.02, 0,1,-.10, .5,1,.02],3));g.setIndex([0,1,3,1,4,3,1,2,4,2,5,4]);
  const d=[];for(const l of tree.leaves)d.push(...l);
  add(inst(g,d,[4,4,2],['iA','iB','iC'],tree.leaves.length),mat(QROT+`in vec4 iA;in vec4 iB;in vec2 iC;void main(){vec3 q=position*vec3(.62,1.,1.);q.z+=.10*sin(uTime*(1.2+iC.x)+iC.y*40.)*q.y;vec3 n=normalize(vec3(sign(position.x)*.2,.1,1.));wp=iA.xyz+qr(iB,q)*iA.w;wn=qr(iB,n);vuv=vec2(position.x,position.y);vk=vec4(iC,0,0);gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
   `void main(){float y=vuv.y,x=abs(vuv.x)*2.;float w=(.30+.62*smoothstep(0.,.62,y))*sqrt(max(1.-pow(max(y-.45,0.)/.55,2.6),0.))*(.74+.26*cos(y*21.));if(x>w)discard;if(uPass>.5){o=vec4(1);return;}
   vec3 n=normalize(wn),v=normalize(uCam-wp);if(dot(n,v)<0.)n=-n;float s=shadow(wp);vec3 a=mix(vec3(.050,.095,.018),vec3(.145,.185,.035),vk.x);a=mix(a,vec3(.36,.20,.035),smoothstep(.86,1.,vk.y)*.85);
   float vein=smoothstep(.05,.0,x)*.4;float nl=dot(n,uSun);vec3 c=a*(SUNC*s*max(nl,0.)*.75+amb(n)*.85+lamps(wp,n)*1.4);
   c+=mix(vec3(.25,.255,.028),vec3(.60,.27,.035),smoothstep(.8,1.,vk.y))*(1.-vein)*SUNC*s*(max(-nl,0.)*.62+.10)*(.5+vk.x*.7);
   c+=SUNC*s*pow(max(dot(reflect(-uSun,n),v),0.),24.)*.07;o=vec4(c,1.);}`,{side:T.DoubleSide}));}
 // lanterns
 for(const l of LAMPS){const m=add(new T.SphereGeometry(.075,16,12),mat(BASIC,`void main(){o=vec4(vec3(7.,3.7,1.35),1.);}`));m.position.copy(l);
  const w=add(new T.CylinderGeometry(.004,.004,.9,4),mat(BASIC,HEAD+`o=vec4(.03,.025,.02,1.);}`));w.position.set(l.x,l.y+.5,l.z);}
 // drifting motes and a few falling leaves (terminal speed scales with sqrt(g): 0.62 of Earth's)
 {const R=rng(5),d=[];for(let i=0;i<420;i++)d.push(1.5+(R()-.5)*9,.3+R()*4.4,-4+R()*9.5,.003+.003*R(),R(),R());
  add(inst(new T.IcosahedronGeometry(1,0),d,[4,2],['iA','iB'],420),mat(`in vec4 iA;in vec2 iB;void main(){vec3 c=iA.xyz+.35*vec3(sin(uTime*.33+iB.x*50.),.5*sin(uTime*.27+iB.y*60.),cos(uTime*.29+iB.x*30.));wp=c+position*iA.w;wn=normal;vuv=iB;vk=vec4(0);gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,
   `void main(){if(uPass>.5)discard;vec3 v=normalize(wp-uCam);o=vec4(vec3(1.,.8,.5)*(.12+1.6*pow(max(dot(v,uSun),0.),10.)*shadow(wp)),1.);}`));}
 // swing: rope + plank, one rigid pendulum
 const pend=new T.Group();pend.position.copy(PIVOT);S.add(pend);
 const ropeM=mat(BASIC,HEAD+`vec3 n=normalize(wn);float tw=.6+.4*sin(wp.y*150.+vuv.x*12.566);o=vec4(vec3(.42,.31,.19)*tw*(SUNC*(max(dot(n,uSun),0.)+.12)*shadow(wp+n*.03)+amb(n)+lamps(wp,n)),1.);}`);
 const woodM=mat(BASIC,HEAD+`vec3 n=normalize(wn);float f=fbm(vec2(wp.z*3.,wp.x*50.),4);o=vec4(mix(vec3(.20,.11,.055),vec3(.40,.25,.13),f)*(SUNC*(max(dot(n,uSun),0.)+.05)*shadow(wp+n*.03)+amb(n)+lamps(wp,n)),1.);}`);
 const pa=(g,m,x,y,z)=>{const k=new T.Mesh(g,m);k.position.set(x,y,z);k.frustumCulled=false;pend.add(k);return k};
 for(const z of[-.25,.25]){pa(new T.CylinderGeometry(.0125,.0125,ROPE+.12,8),ropeM,0,-ROPE/2+.06,z);const t=pa(new T.TorusGeometry(.135,.02,8,20),ropeM,0,.03,z);pa(new T.SphereGeometry(.026,10,8),ropeM,0,-ROPE-.03,z);}
 pa(new T.BoxGeometry(.21,.032,.62),woodM,0,-ROPE,0);
 // the child, ray-marched so the figure is one soft continuous form
 const kidU={uInv:{value:new T.Matrix4()},uFwd:{value:new T.Matrix4()},uVP:{value:new T.Matrix4()},uQ:{value:0},uVel:{value:0},uRd:{value:V()}};
 const kid=pa(new T.BoxGeometry(1.9,1.75,.85),mat(BASIC,/* glsl */`
  uniform mat4 uInv,uFwd,uVP;uniform float uQ,uVel;uniform vec3 uRd;
  float sm(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
  float cap(vec3 p,vec3 a,vec3 b,float r1,float r2){vec3 q=p-a,e=b-a;float h=clamp(dot(q,e)/dot(e,e),0.,1.);return length(q-e*h)-mix(r1,r2,h);}
  float ell(vec3 p,vec3 r){float k=length(p/r),l=length(p/(r*r));return k*(k-1.)/l;}
  vec2 U2(vec2 a,vec2 b){return a.x<b.x?a:b;}
  vec2 kidmap(vec3 p){ // 1 skin, 2 dress, 3 hair, 4 shoes, 5 collar
    float q=uQ,be=.10+.27*q;vec3 sd=vec3(-sin(be),cos(be),0);vec3 H=vec3(-.03,.105,0),C=H+sd*.31,N=H+sd*.415;float hb=be*.45-.10;vec3 hd=vec3(-sin(hb),cos(hb),0);vec3 E=N+hd*.155;
    vec3 a=vec3(p.xy,abs(p.z));
    float g=mix(-.62,1.22,smoothstep(-1.,1.,q));vec3 K=vec3(.315,.125+.035*q,.075),A=K+.30*vec3(sin(g),-cos(g),0.);
    float legs=min(cap(a,vec3(H.xy,.055),K,.066,.050),cap(a,K,A,.047,.031));
    vec3 ft=vec3(cos(g*.8),sin(g*.8),0.);float shoe=cap(a,A+vec3(0,0,0)-ft*.015-.02*vec3(-sin(g),cos(g),0),A+ft*.105-.025*vec3(-sin(g),cos(g),0),.041,.032);
    vec3 Sh=vec3(C.xy+sd.xy*.045,.105),Hn=vec3(.0,.53,.25),El=mix(Sh,Hn,.5)+vec3(-.075,-.085,.03);
    float arms=min(cap(a,Sh,El,.036,.029),cap(a,El,Hn,.028,.023));arms=min(arms,length((a-Hn)*vec3(1.,.8,1.))-.034);
    float sl=cap(a,Sh,mix(Sh,El,.55),.050,.047);
    float body=sm(ell((a-vec3(C.xy,0.)-0.)*1.,vec3(.088,.135,.128)),cap(a,vec3(H.xy+sd.xy*.03,0),vec3(C.xy,0),.098,.088),.08);
    vec3 K2=vec3(K.xy,.0);float sk=cap(vec3(a.xy,a.z*.72),vec3(H.xy,0),K2+vec3(-.045,.0,0),.108,.094);
    float hem=cap(vec3(a.xy,a.z*.66),vec3(.06,.02,0),vec3(.235,-.045+.02*q-uVel*.02,0),.05,.062);sk=sm(sk,hem,.09);sk+=.006*sin(p.z*46.+p.x*9.)*smoothstep(.0,.25,p.x);
    float dress=sm(sm(body,sk,.07),sl,.03);
    float neck=cap(p,N-sd*.03,N+hd*.07,.036,.034);
    vec3 h=p-E;h.xy=vec2(h.x*hd.y-h.y*hd.x,h.x*hd.x+h.y*hd.y);
    float head=sm(ell(h-vec3(0,.012,0),vec3(.098,.110,.088)),ell(h-vec3(.026,-.050,0),vec3(.066,.060,.060)),.05);
    head=sm(head,length(h-vec3(.103,-.020,0))-.010,.028);head=sm(head,length((h-vec3(.082,-.062,0))*vec3(1,1.6,1))-.016,.025);head=min(head,ell(vec3(h.xy,abs(h.z))-vec3(-.008,-.018,.090),vec3(.017,.024,.010)));
    float hair=ell(h-vec3(-.022,.028,0),vec3(.110,.112,.101));hair=max(hair,-(dot(h.xy-vec2(.045,.028),normalize(vec2(-1.,.72)))+.0));
    float fr=ell(h-vec3(.030,.075,0),vec3(.080,.048,.080));hair=sm(hair,fr,.03);
    vec2 pt=vec2(-.105,.035);float sw=uVel*.55;vec2 p1=pt+vec2(-.075-.03*sw,-.035),p2=p1+vec2(-.035-.12*sw,-.125+.05*abs(sw)),p3=p2+vec2(-.005-.16*sw,-.10+.06*abs(sw));
    float pony=sm(cap(h,vec3(pt,0),vec3(p1,0),.026,.042),sm(cap(h,vec3(p1,0),vec3(p2,0),.044,.036),cap(h,vec3(p2,0),vec3(p3,0),.034,.007),.03),.02);
    float band=length(vec3(h.xy-pt-vec2(-.012,-.002),h.z))-.033;
    hair=min(hair,pony)-.0025*sin(h.y*230.+h.z*160.+h.x*70.);
    vec2 r=vec2(min(min(legs,arms),sm(neck,head,.02)),1.);r=U2(r,vec2(dress,2.));r=U2(r,vec2(hair,3.));r=U2(r,vec2(shoe,4.));r=U2(r,vec2(band,5.));return r;}
  void main(){vec3 rd=uPass>.5?uRd:normalize(wp-uCam);vec3 ro=(uInv*vec4(wp,1.)).xyz+vec3(0,4.,0),d=mat3(uInv)*rd;float t=0.;bool hit=false;
    for(int i=0;i<80;i++){float h=kidmap(ro+d*t).x;if(h<.0012){hit=true;break;}t+=h*.85;if(t>2.4)break;}if(!hit)discard;
    vec3 p=ro+d*t,w=(uFwd*vec4(p-vec3(0,4.,0),1.)).xyz;vec4 c=uVP*vec4(w,1.);gl_FragDepth=c.z/c.w*.5+.5;if(uPass>.5){o=vec4(1);return;}
    vec2 e=vec2(.0018,-.0018);vec3 n=normalize(e.xyy*kidmap(p+e.xyy).x+e.yyx*kidmap(p+e.yyx).x+e.yxy*kidmap(p+e.yxy).x+e.xxx*kidmap(p+e.xxx).x);float ao=clamp(.4+.6*kidmap(p+n*.07).x/.07,0.,1.);
    float id=kidmap(p).y;n=mat3(uFwd)*n;vec3 a=id<1.5?vec3(.40,.215,.125):id<2.5?vec3(.62,.115,.060):id<3.5?vec3(.030,.018,.013):id<4.5?vec3(.62,.56,.46):vec3(.75,.62,.3);
    if(id>1.5&&id<2.5){a*=.85+.3*fbm(p*60.,2);}
    float nl=dot(n,uSun);vec3 v=-rd;float rim=pow(1.-max(dot(n,v),0.),3.);float s=shadow(w+n*.03);
    vec3 col=a*(SUNC*s*(max(nl,0.)+(id<3.5?.10:.0)*max(nl+.5,0.))+amb(n)*1.25*ao+lamps(w,n)*ao*1.2);
    col+=SUNC*s*rim*max(nl+.55,0.)*(id==3.?vec3(.30,.17,.08):a*.55+.07);if(id<1.5)col+=vec3(.5,.10,.03)*SUNC*s*.05*smoothstep(-.4,.2,nl);
    o=vec4(col,1.);}`,{},kidU),0,-ROPE+.33,0);
 // dome: geodesic struts, glass, foundation
 {const g=new T.IcosahedronGeometry(DOME,4),a=g.attributes.position,E=new Map(),k=v=>[v.x,v.y,v.z].map(q=>Math.round(q*50)).join();
  for(let i=0;i<a.count;i+=3){const v=[0,1,2].map(j=>V().fromBufferAttribute(a,i+j));for(let j=0;j<3;j++){const p=v[j],q=v[(j+1)%3];if(Math.max(p.y,q.y)<.1)continue;const id=[k(p),k(q)].sort().join('|');E.set(id,[p,q]);}}
  const d=[],nd=new Map();for(const[p,q]of E.values()){const m=p.clone().add(q).multiplyScalar(.5),l=p.distanceTo(q),u=q.clone().sub(p).normalize(),r=new T.Quaternion().setFromUnitVectors(V(0,1,0),u);d.push(m.x,m.y,m.z,l,r.x,r.y,r.z,r.w);nd.set(k(p),p);nd.set(k(q),q);}
  const met=HEAD+`vec3 n=normalize(wn);vec3 v=normalize(uCam-wp);vec3 rf=reflect(-v,n);vec3 c=vec3(.34,.32,.30)*(SUNC*max(dot(n,uSun),0.)*.8+amb(n)*.8)+hazeC(rf)*.16*(.4+.6*pow(1.-max(dot(n,v),0.),3.));float i=max(dot(n,normalize(-wp)),0.);c+=vec3(1.,.6,.28)*.05*i;c+=SUNC*pow(max(dot(rf,uSun),0.),12.)*.06;o=vec4(fog(c,wp),1.);}`;
  add(inst(new T.CylinderGeometry(.052,.052,1,8),d,[4,4],['iA','iB'],E.size),mat(QROT+`in vec4 iA;in vec4 iB;void main(){wp=iA.xyz+qr(iB,position*vec3(1.,iA.w,1.));wn=qr(iB,normal);vuv=uv;vk=vec4(0);gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,met));
  const nn=[];for(const p of nd.values())nn.push(p.x,p.y,p.z,.13);
  add(inst(new T.IcosahedronGeometry(1,2),nn,[4],['iA'],nd.size),mat(`in vec4 iA;void main(){wp=iA.xyz+position*iA.w;wn=normal;vuv=uv;vk=vec4(0);gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);}`,met));
  const conc=mat(BASIC,HEAD+`vec3 n=normalize(wn);float f=fbm(wp*1.7,4);vec3 a=mix(vec3(.40,.25,.17),vec3(.52,.38,.29),f);float an=atan(wp.x,wp.z)*38.;float led=smoothstep(.06,.02,abs(wp.y-.78))*step(.25,fract(an/3.));
    vec3 c=a*(SUNC*max(dot(n,uSun),0.)*shadow(wp+n*.05)+amb(n));if(length(wp.xz)>20.3)c+=led*vec3(2.6,1.45,.6);o=vec4(fog(c,wp),1.);}`,{side:T.DoubleSide});
  const prof=[[19.75,-1],[19.75,.62],[19.95,.70],[20.35,.70],[20.45,.62],[20.45,-1.5]].map(q=>new T.Vector2(...q));add(new T.LatheGeometry(prof,160),conc);
  const gl=g.clone();gl.computeVertexNormals();
  const glass=mat(BASIC,/* glsl */`void main(){if(uPass>.5)discard;if(wp.y<.4)discard;vec3 n=normalize(wn),v=normalize(uCam-wp);if(dot(n,v)<0.)n=-n;float F=.035+.965*pow(1.-max(dot(n,v),0.),5.);F=min(F,.65);vec3 r=reflect(-v,n);r.y=abs(r.y);
    vec3 c=(r.y>=0.?hazeC(r)*mix(1.,.35,smoothstep(0.,.8,r.y)):vec3(.2,.1,.06));c+=SUNC*3.*pow(max(dot(r,uSun),0.),400.);float du=(.02+.10*smoothstep(5.,.3,wp.y))*(.5+fbm(wp*.8,4));float sc=pow(max(dot(-v,uSun),0.),8.);
    vec3 dc=vec3(.55,.36,.25)*(.6+1.6*sc);float A=clamp(F+du,0.,1.);o=vec4(c*F+dc*du,A);}`,{side:T.DoubleSide,transparent:true,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendEquation:T.AddEquation});
  add(gl,glass,3);
  // habitat modules and their neighbours across the plain
  const hull=mat(BASIC,HEAD+`vec3 n=normalize(wn);float a=vuv.x*6.28318;float win=0.;vec2 q=vec2(vuv.y*7.,abs(vuv.x-.5)*2.);
    float seam=smoothstep(.012,.0,abs(fract(vuv.y*4.)-.5));vec3 al=vec3(.62,.55,.49)*(1.-.4*seam)*(.75+.4*fbm(wp*.9,4));al=mix(al,vec3(.45,.24,.14),smoothstep(1.8,.0,wp.y)*.7);
    vec2 w=abs(vec2(fract(wp.x*.55)-.5,wp.y-1.55));win=smoothstep(.24,.21,w.x)*smoothstep(.36,.33,w.y)*step(.6,n.z);vec3 c=al*(SUNC*max(dot(n,uSun),0.)*shadow(wp+n*.05)+amb(n));c=mix(c,vec3(3.0,1.75,.8)*(.6+.5*vn(wp.xy*4.)),win);o=vec4(fog(c,wp),1.);}`);
  const hab=(x,z,l,r)=>{const m=add(new T.CapsuleGeometry(r,l,12,40),hull);m.rotation.z=Math.PI/2;m.position.set(x,r*.55+height(x,z)*.6,z)};
  hab(28.5,5,9,2.4);hab(35,-6,8,2.1);hab(-26,-5,6,2);
  const mini=mat(BASIC,HEAD+`vec3 n=normalize(wn),v=normalize(uCam-wp);vec3 q=normalize(wp-vk.xyz);float az=atan(q.x,q.z)*5.093,al=asin(clamp(q.y,-1.,1.))*7.;float gr=max(max(smoothstep(.07,.02,abs(fract(az+al*.5)-.5)),smoothstep(.07,.02,abs(fract(az-al*.5)-.5))),smoothstep(.07,.02,abs(fract(al+.5)-.5)));
    float inner=smoothstep(.05,.7,dot(n,v))*smoothstep(.75,.05,q.y);vec3 c=mix(hazeC(-v)*.8,vec3(.10,.14,.05)+vec3(1.1,.62,.26)*.55*fbm(wp*.12,4),inner*.85);c=mix(c,vec3(.12,.09,.08),gr*.5);c+=vec3(1.5,.8,.35)*smoothstep(.06,.0,q.y)*.8;c+=hazeC(reflect(-v,n))*.3*pow(1.-max(dot(n,v),0.),3.);o=vec4(fog(c,wp),1.);}`.replace('vk.xyz','vk.xyz'));
  mini.vertexShader=mini.vertexShader.replace('vk=vec4(0)','vk=modelMatrix*vec4(0,0,0,1)');
  for(const[x,z,r]of[[122,-250,20],[205,-330,24],[60,-420,18],[-185,-300,20]]){const m=add(new T.SphereGeometry(r,48,24,0,6.2832,0,1.5708),mini);m.position.set(x,height(x,z)-.5,z);}
 }
 // shadow map
 const SR=4096,sh=new T.WebGLRenderTarget(SR,SR,{depthTexture:new T.DepthTexture(SR,SR,T.FloatType),minFilter:T.NearestFilter,magFilter:T.NearestFilter});
 const sc=new T.OrthographicCamera(-24,24,22,-6,1,190);sc.position.copy(U.uSun.value).multiplyScalar(60);sc.lookAt(0,0,0);sc.updateMatrixWorld();
 U.uSM.value.multiplyMatrices(sc.projectionMatrix,sc.matrixWorldInverse);
 const dummy=new T.DataTexture(new Uint8Array([255,255,255,255]),1,1);dummy.needsUpdate=true;
 const cam=new T.PerspectiveCamera(FOV,16/9,.1,9000);
 const A={p:V(.55,1.75,10.25),l:V(-.22,2.52,3)},B={p:V(4.5,7.4,70),l:V(4.5-70*Math.tan(3.6*D2R),7.4+70*Math.tan(6.2*D2R),0)};
 function pose(t){ // t: seconds since the swing's extreme
  const k=smoother(1.7,8.1,t),d=.5*ss(-.5,3,t);const u=(Math.exp(lerp(Math.log(9),Math.log(68),k))-9)/59; // distance grows geometrically
  const p=A.p.clone().lerp(B.p,u);p.z-=d*(1-k);p.y=lerp(A.p.y,B.p.y,Math.pow(u,.85));p.z+=.32*Math.max(0,t-6);
  const la=A.l.clone().sub(A.p).normalize(),lb=B.l.clone().sub(B.p).normalize();const dir=la.lerp(lb,ss(.05,.95,k)).normalize();
  return{p,dir,focus:lerp(7.3,70,u),ap:lerp(.021,.0,Math.min(1,u*2.2)),k};}
 function setSwing(t){const th=swingAngle(P,t);pend.rotation.z=th;pend.updateMatrixWorld();kidU.uFwd.value.copy(pend.matrixWorld);kidU.uInv.value.copy(pend.matrixWorld).invert();
  kidU.uQ.value=th/(P.swing.amp_deg*D2R);kidU.uVel.value=-Math.sin(2*Math.PI*t/P.swing.mars);U.uTime.value=t;}
 function shadows(r,t){setSwing(t);U.uPass.value=1;U.uShadow.value=dummy;kidU.uRd.value.copy(U.uSun.value).negate();kidU.uVP.value.copy(U.uSM.value);skyMesh.visible=false;r.setRenderTarget(sh);r.clear();r.render(S,sc);skyMesh.visible=true;U.uPass.value=0;U.uShadow.value=sh.depthTexture;}
 function setup(t,asp,W,H,jx,jy,lx,ly,seed){setSwing(t);const q=pose(t);cam.aspect=asp;cam.position.copy(q.p);cam.up.set(0,1,0);cam.lookAt(q.p.clone().add(q.dir));cam.clearViewOffset();cam.updateProjectionMatrix();
  const h=Math.tan(FOV/2*D2R)*.1,sx=lx*q.ap,sy=ly*q.ap; // thin-lens shift: the focus plane stays put
  const ox=-sx*.1/q.focus+jx*2*h/H,oy=-sy*.1/q.focus+jy*2*h/H;cam.projectionMatrix.makePerspective(-h*asp+ox,h*asp+ox,h+oy,-h+oy,.1,9000);cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
  cam.updateMatrixWorld();cam.translateX(sx);cam.translateY(sy);cam.updateMatrixWorld();cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
  U.uCam.value.copy(cam.position);U.uSeed.value=seed*13.7;U.uDusk.value=ss(4.2,7.2,t);kidU.uVP.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);skyM.uniforms.iVP.value.copy(kidU.uVP.value).invert();return q;}
 function project(v){const q=v.clone().project(cam);return[q.x*cam.aspect,q.y]}
 return{scene:S,cam,shadows,setup,project,U,stats:{leaves:tree.leaves.length}};
}
