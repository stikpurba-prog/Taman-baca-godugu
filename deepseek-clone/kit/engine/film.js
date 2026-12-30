// FILM light: every picture is drawn many times with moving lights, lens and clock and added up.
// Two real lights with soft shadows (sun, lamp, window beam), sky light with dark corners, light beams in the air, cloth and wood you can feel, thin outlines, film colours.
import * as T from "./three.js";
export const G = {}; const u = (n, v) => (G[n] = { value: v }), v3 = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), m4 = () => new T.Matrix4(), hal = (i, b) => { let f = 1, r = 0; while (i) { f /= b; r += f * (i % b); i = (i / b) | 0; } return r; };
for (const l of ["A", "B"]) { u("u" + l + "m", m4()); u("u" + l + "s", null); u("u" + l + "p", v3()); u("u" + l + "d", v3(0, 1, 0)); u("u" + l + "c", v3()); u("u" + l + "t", new T.Vector4(0, 0.5, 0.7, 0.002)); u("u" + l + "k", new T.Vector4(0, 1, 0.1, 0)); }
u("uSm", m4()); u("uSs", null); u("uSd", v3(0, 1, 0)); u("uSc", v3()); u("uTop", v3(0.2, 0.4, 0.9)); u("uHor", v3(0.7, 0.8, 0.95)); u("uGnd", v3(0.3, 0.25, 0.2)); u("uAmb", v3()); u("uFogC", v3()); u("uFog", new T.Vector2(0, 0)); u("uRimC", v3()); u("uRimD", v3(0, 0.4, -1)); u("uTime", 0); u("uRes", new T.Vector2(1080, 1920)); u("uOl", 3); u("uEnv", 1);
u("uPt", [0, 1, 2, 3].map(() => new T.Vector4(0, 0, 0, 0))); u("uPc", [0, 1, 2, 3].map(() => v3()));
export const KINDS = "plastic skin hair knit cloth denim cord wood plank wall road grass leaf snow slab brick siding tiles tile check carpet metal rubber paper stripe dots quilt leather fur sand matte flannel".split(" ");
const NOISE = `precision highp float;precision highp int;precision highp sampler2DShadow;
#define sat(x) clamp(x,0.,1.)
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+1.),f.x),f.y),f.z);}
float fbm2(vec2 p){float a=.5,s=0.;mat2 m=mat2(.8,.6,-.6,.8);for(int i=0;i<4;i++){s+=a*vn2(p);p=m*p*2.03+7.1;a*=.5;}return s;}
float fbm5(vec2 p){float a=.5,s=0.;mat2 m=mat2(.8,.6,-.6,.8);for(int i=0;i<6;i++){s+=a*vn2(p);p=m*p*2.03+7.1;a*=.5;}return s;}
`;
const LIGHT = `
uniform mat4 uAm,uBm,uSm;uniform sampler2DShadow uAs,uBs,uSs;uniform vec3 uAp,uAd,uAc,uBp,uBd,uBc,uSd,uSc;uniform vec4 uAt,uAk,uBt,uBk;
float cookie(vec2 q,vec4 k){if(k.x<.5)return 1.;float s=k.z;vec2 p=q*k.y;
 if(k.x<1.5){vec2 a=abs(p);float o=smoothstep(1.+s,1.-s,a.x)*smoothstep(1.3+s,1.3-s,a.y);float b=smoothstep(.05,.05+s*1.4,a.x)*smoothstep(.05,.05+s*1.4,abs(a.y-.0))*smoothstep(.04,.04+s*1.4,abs(a.y-.66));return mix(k.w,1.,o*b);}
 if(k.x<2.5){vec2 a=abs(p);float o=smoothstep(1.+s,1.-s,a.x)*smoothstep(1.3+s,1.3-s,a.y);float b=smoothstep(.18,.18+s*2.,abs(fract(p.y*4.5)-.5));return mix(k.w,1.,o*b);}
 float n=fbm2(p*2.2+3.)+.35*vn2(p*9.);return mix(k.w,1.,smoothstep(.62-s*2.,.62+s*2.,n));}
float shd(sampler2DShadow S,mat4 M,vec3 p,float b){vec4 q=M*vec4(p,1.);if(q.w<=0.)return 0.;vec3 c=q.xyz/q.w*.5+.5;if(any(lessThan(c.xy,vec2(.002)))||any(greaterThan(c.xy,vec2(.998)))||c.z>1.)return 1.;return texture(S,vec3(c.xy,c.z-b));}
// type 0 = far away (sun, moon), 1 = near (lamp): gives direction, returns brightness here
float lit(int w,vec3 p,vec3 n,out vec3 L){vec4 t=w==0?uAt:uBt,k=w==0?uAk:uBk;vec3 lp=w==0?uAp:uBp,ld=w==0?uAd:uBd;mat4 M=w==0?uAm:uBm;float a=1.;vec3 q=p+n*t.w*6.;
 if(t.x<.5)L=ld;else{L=lp-p;float d=length(L);L/=d;a=1./(1.+d*d*.32);float c=dot(-L,-ld);a*=smoothstep(t.z,t.y,c);}
 if(a<.0005)return 0.;vec4 c=M*vec4(p,1.);float ck=cookie(c.xy/max(c.w,.0001),k);if(k.x>2.5&&dot(n,n)>.5)ck=mix(.5+.5*k.w,ck,smoothstep(.12,.5,abs(dot(n,L))));if(ck<.001)return 0.;float s=w==0?shd(uAs,M,q,t.x<.5?.0006:.00012):shd(uBs,M,q,t.x<.5?.0006:.00012);return a*ck*s;}
`;
const VS = `${NOISE}
in vec3 position,normal;
#ifdef VC
in vec3 color;in vec3 lp;in vec3 ln;in vec4 pd;
out vec3 vCol,vL,vLn;flat out vec4 vD;
#endif
#ifdef MAP
in vec2 uv;out vec2 vU;
#endif
uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform float uWind;uniform float uTime;out vec3 vP,vN;
void main(){vec4 w=modelMatrix*vec4(position,1.);
#ifdef VC
 vCol=color;vL=lp;vLn=ln;vD=pd;
#endif
#ifdef MAP
 vU=uv;
#endif
 vP=w.xyz;vN=normalize(transpose(inverse(mat3(modelMatrix)))*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const FS = `${NOISE}${LIGHT}
uniform vec3 cameraPosition,uTop,uHor,uGnd,uAmb,uFogC,uRimC,uRimD;uniform vec2 uFog;uniform float uOp,uRim,uGlow,uEnv,uRough;uniform vec4 uPt[4];uniform vec3 uPc[4];in vec3 vP,vN;out vec4 o;
#ifdef VC
in vec3 vCol,vL,vLn;flat in vec4 vD;
#endif
#ifdef MAP
uniform sampler2D map;in vec2 vU;
#endif
float fd(float s,float w){return smoothstep(.75,.2,w/s);} // detail fades out when it gets smaller than a pixel
float board(vec2 u,out vec2 id,float w,float l){float c=floor(u.x/w);float y=u.y/l+h11(c+3.)*7.;id=vec2(c,floor(y));vec2 f=vec2(fract(u.x/w)*w,fract(y)*l);vec2 e=min(f,vec2(w,l)-f);return min(e.x,e.y);}
float grain(vec2 u,float s){return fbm2(vec2(u.x*26.+3.*vn2(u*vec2(3.,.7)+s),u.y*1.7+s*9.));}
float hgt(int k,vec2 u,vec3 H,float s,float w){
 if(k==3){vec2 c=vec2(.021,.017);float x=u.x/c.x,f=abs(fract(x)-.5),y=u.y/c.y+f*1.1,d=(f-.25)*4.;return (1.-d*d)*(.6+.4*cos(6.2832*y))*.0042*fd(.017,w)+(vn2(u*7.+s*9.)-.5)*.008;}
 if(k==4||k==31)return (sin(u.x*840.)*sin(u.y*840.))*.00035*fd(.0075,w)+(vn2(u*vec2(5.5,3.2)+s*11.)-.5)*.014+(vn2(u*vec2(15.,9.)+s*4.)-.5)*.003;
 if(k==5)return sin((u.x*.8+u.y)*620.)*.0006*fd(.01,w)+(vn2(u*vec2(7.,4.)+s*7.)-.5)*.013+(vn2(u*vec2(19.,11.)+s*3.)-.5)*.003;
 if(k==6){float f=fract(u.x/.026)-.5;return sqrt(max(0.,1.-4.*f*f))*.006*fd(.026,w)+(vn2(u*6.+s)-.5)*.012;}
 if(k==1)return (vn2(u*160.)-.5)*.0001*fd(.006,w);
 if(k==2)return (vn2(vec2(u.x*190.+vn2(u*5.)*2.,u.y*4.)+s*5.)-.5)*.0011*fd(.0055,w)+(vn2(vec2(u.x*42.+vn2(u*4.)*1.5,u.y*2.)+s*5.)-.5)*.0022*fd(.017,w);
 if(k==7)return grain(H.x>H.y?u.yx:u,s)*.0045*fd(.03,w);
 if(k==8){vec2 id;float e=board(u,id,.17,1.9);return smoothstep(0.,.006,e)*.006*fd(.03,w)+grain(u+id*3.7,id.x)*.0035*fd(.03,w);}
 if(k==9)return fbm2(u*14.+s)*.005*fd(.05,w);
 if(k==10)return vn2(u*75.)*.006*fd(.013,w)+vn2(u*9.)*.004;
 if(k==11)return vn2(u*vec2(60.,22.))*.012*fd(.03,w)+fbm2(u*5.)*.03*fd(.2,w);
 if(k==12){vec2 q=u*11.+s*7.;return abs(vn2(q)-.5)*.05*fd(.09,w)+vn2(q*3.)*.018*fd(.03,w);}
 if(k==13)return fbm2(u*4.)*.03*fd(.2,w)+vn2(u*60.)*.0015*fd(.016,w);
 if(k==14){vec2 f=fract(u/.9)*.9,e=min(f,.9-f);return smoothstep(0.,.018,min(e.x,e.y))*.012*fd(.05,w)+fbm2(u*16.)*.004*fd(.06,w);}
 if(k==15){float r=floor(u.y/.1);vec2 q=vec2(u.x+mod(r,2.)*.14,u.y),f=vec2(mod(q.x,.28),mod(q.y,.1)),e=min(f,vec2(.28,.1)-f);return smoothstep(.002,.012,min(e.x,e.y))*.012*fd(.03,w)+vn2(u*60.)*.002*fd(.016,w);}
 if(k==16)return (1.-fract(u.y/.2))*.022*fd(.06,w)+vn2(u*vec2(4.,60.))*.0015*fd(.016,w);
 if(k==17){float r=floor(u.y/.24);vec2 f=vec2(fract(u.x/.26+mod(r,2.)*.5),fract(u.y/.24));return ((1.-f.y)*.03+smoothstep(0.,.06,min(f.x,1.-f.x))*.01)*fd(.06,w);}
 if(k==18||k==19){float z=k==18?.42:.5;vec2 f=fract(u/z)*z,e=min(f,z-f);return smoothstep(0.,.01,min(e.x,e.y))*.005*fd(.03,w);}
 if(k==20)return (vn2(u*170.+s)*.0045+vn2(u*vec2(70.,95.))*.003)*fd(.009,w)+fbm2(u*4.)*.008; if(k==28)return (vn2(u*95.+s)*.012+vn2(u*vec2(38.,60.))*.008)*fd(.013,w)+fbm2(u*4.)*.01;
 if(k==21)return vn2(vec2(u.x*3.,u.y*160.))*.0004*fd(.007,w);
 if(k==26){vec2 f=abs(fract(u/.3)-.5)*2.;return (1.-max(f.x*f.x*f.x*f.x,f.y*f.y*f.y*f.y))*.03*fd(.1,w)+(fbm2(u*12.)-.5)*.01;}
 if(k==27)return vn2(u*130.)*.0004*fd(.008,w)+vn2(u*5.)*.004;
 if(k==29)return vn2(u*110.)*.003*fd(.01,w)+(sin(u.y*9.+fbm2(u*2.)*7.))*.008*fd(.2,w);
 if(k==0)return (vn2(u*3.+s*9.)-.5)*.004;
 return 0.;}
void surf(int k,vec2 u,vec3 H,float s,float w,inout vec3 c,out float r,out float m,out float ss){r=.5;m=0.;ss=0.;float n;
 if(k==0){r=.36;c*=.96+.08*vn2(u*2.5+s*9.);}
 else if(k==1){r=.46;ss=1.;c*=.97+.06*vn2(u*5.+s);}
 else if(k==2){n=vn2(vec2(u.x*190.+vn2(u*5.)*2.,u.y*4.)+s*5.);float b=vn2(vec2(u.x*60.+vn2(u*4.)*1.5,u.y*2.)+s*5.);c*=mix(1.,.92+.15*n,fd(.0055,w))*(.93+.13*b)*(.93+.16*h11(s*77.));r=.46;}
 else if(k==3){vec2 q=vec2(.021,.017);float x=u.x/q.x,f=abs(fract(x)-.5),y=u.y/q.y+f*1.1,d=(f-.25)*4.;n=(1.-d*d)*(.6+.4*cos(6.2832*y));c*=mix(.86,.52+.62*n,fd(.017,w));r=.92;}
 else if(k==4){r=.86;c*=.94+.1*fbm2(u*9.+s*7.);}
 else if(k==31){r=.9;float a=smoothstep(.42,.5,abs(fract(u.x/.15)-.5)),b=smoothstep(.42,.5,abs(fract(u.y/.15)-.5)),e=step(.25,abs(fract(u.x/.15+.5)-.5)),g=step(.25,abs(fract(u.y/.15+.5)-.5));c*=mix(1.,.42,e*.5+g*.5);c+=.12*a*b;c*=.92+.16*fbm2(u*9.+s);}
 else if(k==5){n=fbm2(u*vec2(12.,7.)+s*5.);float e=max(abs(u.x)/max(H.x,.01),abs(u.y)/max(H.y,.01));c=mix(c*.78,c*1.35+.03,sat(n*.9+.35*smoothstep(.8,1.,e)-.1));c*=.88+.12*mix(1.,sin((u.x*.8+u.y)*620.),fd(.01,w));r=.86;}
 else if(k==6){float f=fract(u.x/.026)-.5;c*=mix(.85,.55+.6*sqrt(max(0.,1.-4.*f*f)),fd(.026,w));r=.9;}
 else if(k==7){vec2 q=H.x>H.y?u.yx:u;n=grain(q,s);c*=.62+.72*n+.2*(h11(s*31.)-.5);r=.42+.2*n;}
 else if(k==8){vec2 id;float e=board(u,id,.17,1.9);n=grain(u+id*3.7,id.x);c*=(.66+.55*n)*(.8+.4*h21(id+.5));c*=mix(.8,mix(.28,1.,smoothstep(.001,.007,e)),fd(.03,w));r=.3+.25*n;}
 else if(k==9){n=fbm2(u*2.1+s);c*=.88+.2*n+.05*vn2(u*30.);r=.93;}
 else if(k==10){n=vn2(u*75.);c*=mix(1.,.72+.56*n,fd(.013,w));c*=.85+.3*fbm2(u*.9);r=.88;}
 else if(k==11){n=fbm2(u*1.3);float b=vn2(u*vec2(60.,22.));c*=mix(vec3(.72,.8,.6),vec3(1.25,1.15,.95),sat(n*1.3-.1))*mix(1.,.65+.7*b,fd(.03,w));r=.95;ss=.25;}
 else if(k==12){vec2 q=u*11.+s*7.;n=abs(vn2(q)-.5)*2.;c*=(.55+.8*n)*mix(vec3(.85,.95,.8),vec3(1.2,1.1,.9),h11(s*9.));r=.8;ss=.3;}
 else if(k==13){c*=.93+.07*fbm2(u*5.);r=.7;ss=.5;}
 else if(k==14){vec2 id=floor(u/.9),f=fract(u/.9)*.9,e=min(f,.9-f);c*=(.86+.24*h21(id+s))*(.86+.28*fbm2(u*3.))*mix(.92,mix(.4,1.,smoothstep(.002,.02,min(e.x,e.y))),fd(.05,w));r=.85;}
 else if(k==15){float y=floor(u.y/.1);vec2 q=vec2(u.x+mod(y,2.)*.14,u.y),f=vec2(mod(q.x,.28),mod(q.y,.1)),e=min(f,vec2(.28,.1)-f);n=h21(vec2(floor(q.x/.28),y));c*=.7+.55*n;c=mix(mix(vec3(dot(c,vec3(.33))),vec3(.55),.4),c,mix(.85,smoothstep(.003,.01,min(e.x,e.y)),fd(.03,w)));r=.9;}
 else if(k==16){n=fract(u.y/.2);c*=mix(.95,.72+.34*smoothstep(0.,.16,1.-n),fd(.06,w))*(.93+.1*fbm2(u*vec2(2.,9.)+s));r=.7;}
 else if(k==17){float y=floor(u.y/.24);n=h21(vec2(floor(u.x/.26+mod(y,2.)*.5),y));c*=(.72+.5*n)*(.8+.3*fract(u.y/.24));r=.8;}
 else if(k==18){vec2 id=floor(u/.42),f=fract(u/.42)*.42,e=min(f,.42-f);c*=(.93+.1*h21(id))*mix(.95,mix(.45,1.,smoothstep(.002,.01,min(e.x,e.y))),fd(.03,w));r=.2;}
 else if(k==19){vec2 id=floor(u/.5);if(mod(id.x+id.y,2.)<.5)c=vec3(.78,.74,.66);c*=.94+.1*fbm2(u*3.);r=.22;}
 else if(k==20){n=vn2(u*150.+s);c*=mix(.94,.72+.46*n,fd(.008,w))*(.85+.3*fbm2(u*2.));r=.98;}
 else if(k==28){n=vn2(u*vec2(80.,30.)+s);c*=.65+.6*n;r=.9;}
 else if(k==21){m=1.;r=.24+.1*vn2(u*8.);}
 else if(k==22){r=.62;c*=.92+.14*vn2(u*30.);}
 else if(k==23){r=.9;c*=.96+.06*vn2(u*40.);}
 else if(k==24){c*=step(.5,fract(u.x/.22))<.5?1.:.84;c*=.92+.12*fbm2(u*2.);r=.9;}
 else if(k==25){vec2 f=fract(u/.12+vec2(mod(floor(u.y/.12),2.)*.5,0.))-.5;c=mix(c,vec3(.85,.8,.7),smoothstep(.2,.15,length(f)));r=.88;}
 else if(k==26){vec2 id=floor(u/.3),f=abs(fract(u/.3)-.5)*2.;n=mod(id.x+id.y,2.);vec3 d=c.brg*.8+.05;c=n<.5?c:mix(c*1.35+.05,d,step(.55,h21(id+3.)));if(n<.5&&h21(id)>.6){vec2 g=fract(u/.06)-.5;c=mix(c,vec3(.85),smoothstep(.22,.16,length(g)));}c*=.72+.28*smoothstep(1.,.85,max(f.x,f.y));r=.92;}
 else if(k==27){r=.45;c*=.86+.24*fbm2(u*8.);}
 else if(k==29){c*=.88+.2*vn2(u*110.)*fd(.01,w)+.08*fbm2(u*3.);r=.95;}
 else {r=.95;}}
vec3 sky(vec3 d){float y=d.y;vec3 c=mix(uHor,uTop,pow(sat(y),.55));return y<0.?mix(uHor*.6,uGnd,sat(-y*4.)):c;}
float ggx(float nh,float a){float a2=a*a,d=nh*nh*(a2-1.)+1.;return a2/(3.1416*d*d);}
void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 V=normalize(cameraPosition-vP);vec3 c=vec3(1);float r=uRough,m=0.,ss=0.,al=uOp;float fc=0.;
#ifdef FACE
 fc=1.;
#endif

#ifdef VC
 c=vCol;int k=int(vD.w+.01);float sd=fract(vD.w)*7.3;vec3 a=abs(vLn),dx=dFdx(vL),dy=dFdy(vL);float w=max(length(dx),length(dy));int ax=a.y>a.x&&a.y>a.z?1:a.x>a.z?0:2;
 #define PJ(q) (ax==1?q.xz:ax==0?q.zy:q.xy)
 vec3 H=vec3(PJ(vD.xyz),0.);vec2 u=PJ(vL);if(k==9||k==16||k==15||k==11||k==10)w=max(length(dx),length(dy));
 if(k!=30){float h=hgt(k,u,H,sd,w),hx=hgt(k,u+PJ(dx),H,sd,w)-h,hy=hgt(k,u+PJ(dy),H,sd,w)-h;vec3 sx=dFdx(vP),sy=dFdy(vP),R1=cross(sy,N),R2=cross(N,sx);float dt=dot(sx,R1);vec3 g=sign(dt)*(hx*R1+hy*R2);N=normalize(abs(dt)*N-g*1.15);}
 surf(k,u,H,sd,w,c,r,m,ss);
#endif
#ifdef MAP
 vec4 tx=texture(map,vU);
 c=tx.rgb;al*=tx.a;if(al<.004)discard;
#endif
 if(uGlow>0.){o=vec4(c*uGlow,al);return;}
 float nv=sat(dot(N,V)),a2=max(r*r,.02);vec3 F0=mix(vec3(.04),c,m),L,sum=vec3(0),df=c*(1.-m);
 for(int i=0;i<2;i++){vec3 lc=i==0?uAc:uBc;if(lc.x+lc.y+lc.z<.0001)continue;vec3 pq=vP;if(ss>.9||fc>0.){vec3 ll=normalize(i==0?(uAt.x<.5?uAd:uAp-vP):(uBt.x<.5?uBd:uBp-vP));pq+=N*.12*smoothstep(.55,.2,dot(N,ll));}float s=lit(i,pq,N,L);float nl=dot(N,L);vec3 d=df*max(nl,0.);if(ss>0.)d+=df*vec3(1.,.42,.26)*ss*.34*smoothstep(-.35,.25,nl)*smoothstep(.75,.0,nl);if(fc>0.)d+=df*vec3(1.,.84,.74)*.55*smoothstep(-.35,.2,nl)*smoothstep(.75,.0,nl);if(nl>-.35&&s>0.){vec3 h=normalize(L+V);float nh=sat(dot(N,h)),vh=sat(dot(V,h)),D=ggx(nh,a2),g=.25/mix(max(nl,.05)*max(nv,.05)*2.,1.,a2);vec3 F=F0+(1.-F0)*pow(1.-vh,5.);sum+=lc*s*(d+F*min(D*g,14.)*max(nl,0.));}}
 float sv=shd(uSs,uSm,vP+N*.02,.0008),sn=dot(N,uSd);sum+=df*uSc*max(sn,0.)*sv*2.;
 float dn=.5-.5*N.y;sum+=df*(uAmb+uGnd*dn)*mix(.55,1.15,sv);
 vec3 R=reflect(-V,N);vec3 e=mix(sky(R),sky(normalize(R+N)),r);vec3 Fr=F0+(max(vec3(1.-r),F0)-F0)*pow(1.-nv,5.);sum+=e*Fr*uEnv*mix(.12,1.,sv)*(1.-r*.55)*(m>.5?1.5:1.);
 for(int i=0;i<4;i++){if(uPt[i].w<=0.)continue;vec3 q=uPt[i].xyz-vP;float d=length(q);q/=d;float t=pow(sat(1.-pow(d/uPt[i].w,4.)),2.)/(1.+d*d*1.6);sum+=df*uPc[i]*t*sat(dot(N,q)*.8+.2);}
 if(uRim>0.)sum+=uRimC*uRim*pow(1.-nv,2.6)*sat(dot(N,uRimD)*.75+.35)*(.35+.65*c);
 float ds=length(cameraPosition-vP),f=1.-exp(-max(ds-uFog.y,0.)*uFog.x);sum=mix(sum,uFogC,f);o=vec4(min(sum,vec3(40.)),al);}`;
export const FM = (o = {}) => { const D = {}; if (o.map) D.MAP = 1; else D.VC = 1; if (o.face) D.FACE = 1; const m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VS, fragmentShader: FS, defines: D, uniforms: { ...G, map: { value: o.map ?? null }, uOp: { value: o.opacity ?? 1 }, uRim: { value: o.rim ?? 0 }, uGlow: { value: o.glow ?? 0 }, uRough: { value: o.rough ?? 0.6 }, uWind: { value: 0 } }, side: o.side ?? T.DoubleSide }); m.transparent = !!(o.trans || o.face); m.depthWrite = !m.transparent; if (o.face) { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; m.premultipliedAlpha = false; } m.isFM = 1; m.isGlow = !!o.glow; return m; };
// ---------------------------------------------------------------- outline: a slightly bigger dark shell behind every part
const OLM = (() => { let m; return () => m ?? (m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, side: T.BackSide, uniforms: { uOl: G.uOl, uRes: G.uRes }, vertexShader: `precision highp float;in vec3 position,normal;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform float uOl;uniform vec2 uRes;void main(){vec4 w=viewMatrix*modelMatrix*vec4(position,1.);vec3 n=mat3(viewMatrix)*(transpose(inverse(mat3(modelMatrix)))*normal);vec4 p=projectionMatrix*w;vec2 d=normalize(vec2(projectionMatrix[0][0]*n.x*uRes.x/uRes.y,projectionMatrix[1][1]*n.y)+1e-6);float k=uOl*clamp(3.4/max(-w.z*(1.9/projectionMatrix[1][1])*1.,.01),.32,1.15);p.xy+=d*k*2./uRes*p.w;p.z+=.00004*p.w;gl_Position=p;}`, fragmentShader: `precision highp float;out vec4 o;void main(){o=vec4(.010,.007,.016,1.);}` })); })();
export const outline = (g) => { const L = []; g.traverse((m) => { if (m.isMesh && m.material.isFM && !m.material.isGlow && !m.material.transparent && !m.userData.ol) L.push(m); }); for (const m of L) { const o = new T.Mesh(m.geometry, OLM()); o.userData.ol = 1; o.frustumCulled = false; m.add(o); } return g; };
// ---------------------------------------------------------------- soft smoke, dust, snow: little cards with real light on them
export class Puffs { constructor(n = 220) { this.n = n; const g = new T.InstancedBufferGeometry(), q = new T.PlaneGeometry(1, 1); g.index = q.index; g.setAttribute("position", q.attributes.position); this.a = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.b = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.c = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute("ia", this.a); g.setAttribute("ib", this.b); g.setAttribute("ic", this.c); g.instanceCount = 0; this.k = 0;
    this.m = new T.Mesh(g, new T.RawShaderMaterial({ glslVersion: T.GLSL3, transparent: true, depthWrite: false, uniforms: { ...G }, vertexShader: `precision highp float;in vec3 position;in vec4 ia,ib,ic;uniform mat4 viewMatrix,projectionMatrix;out vec2 v;flat out vec4 B,C;out vec3 vP;void main(){float s=sin(ib.x),c=cos(ib.x);v=position.xy*2.;vec2 q=mat2(c,s,-s,c)*position.xy*ia.w;vec3 R=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),U=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);vP=ia.xyz+R*q.x+U*q.y;B=ib;C=ic;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`,
      fragmentShader: `${NOISE}${LIGHT}uniform vec3 cameraPosition,uAmb,uGnd,uHor,uTop;in vec2 v;in vec3 vP;flat in vec4 B,C;out vec4 o;void main(){float d=length(v);if(d>1.)discard;float a;if(C.w>.5){a=smoothstep(1.,.55,d)*B.y;o=vec4(C.rgb*(C.w>1.5?1.:.9),a);if(C.w>1.5)return;}else{vec2 q=v*1.5+B.z*31.;float n=fbm5(q+fbm2(q*1.3+B.w)*1.1);a=smoothstep(1.,.25,d+(.5-n)*1.35)*B.y;}if(a<.004)discard;vec3 N=vec3(v,sqrt(max(0.,1.-d*d)));vec3 L;float s0=lit(0,vP,vec3(0),L);vec3 V=normalize(cameraPosition-vP);vec3 X=normalize(cross(vec3(0,1,0),V)),Y=cross(V,X);vec3 W=X*N.x+Y*N.y+V*N.z;vec3 c=uAc*s0*(.45+.55*max(0.,dot(W,L)))*.62;float s1=lit(1,vP,vec3(0),L);c+=uBc*s1*(.45+.55*max(0.,dot(W,L)))*.62;c+=uAmb+uSc*.55+uGnd*.25;o=vec4(C.rgb*c,a);}` })); this.m.frustumCulled = false; this.m.renderOrder = 6; this.m.userData.fx = 1; }
  reset() { this.k = 0; } // x y z size, turn, alpha, kind 0 smoke 1 dot 2 glowing dot
  put(x, y, z, s, al, col, o = {}) { if (this.k >= this.n || al < 0.004 || s < 0.002) return; const i = this.k++; this.a.setXYZW(i, x, y, z, s); this.b.setXYZW(i, o.rot ?? 0, al, o.seed ?? 0, o.t ?? 0); this.c.setXYZW(i, col[0], col[1], col[2], o.kind ?? 0); }
  done() { this.a.needsUpdate = this.b.needsUpdate = this.c.needsUpdate = true; this.m.geometry.instanceCount = this.k; this.m.visible = this.k > 0; } }
// ---------------------------------------------------------------- the sky, with painted clouds
export const skyMesh = (o = {}) => { const m = new T.Mesh(new T.SphereGeometry(300, 40, 24), new T.RawShaderMaterial({ glslVersion: T.GLSL3, side: T.BackSide, depthWrite: false, uniforms: { ...G, uCl: { value: o.clouds ?? 0.5 }, uSt: { value: o.stars ?? 0 }, uSk: { value: o.sun ?? 1 } }, vertexShader: `precision highp float;in vec3 position;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;out vec3 d;void main(){d=position;gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);gl_Position.z=gl_Position.w*.99999;}`, fragmentShader: `${NOISE}uniform vec3 uTop,uHor,uAd,uAc;uniform float uCl,uSt,uSk,uTime;in vec3 d;out vec4 o;void main(){vec3 D=normalize(d);float y=max(D.y,0.);vec3 c=mix(uHor,uTop,pow(y,.5));float s=max(dot(D,uAd),0.);c+=uAc*uSk*(pow(s,6.)*.035+pow(s,60.)*.12+smoothstep(.9992,.9996,s)*3.);if(uSt>0.){vec2 q=vec2(atan(D.x,D.z)*90.,D.y*150.);vec2 i=floor(q);float h=h21(i);c+=uSt*step(.965,h)*smoothstep(.35,.0,length(fract(q)-.5))*(.4+1.6*h21(i+9.))*smoothstep(.02,.3,D.y);}if(uCl>0.&&D.y>.0){vec2 q=D.xz/(D.y+.16)*1.05+vec2(uTime*.012,0.);float n=fbm5(q),n2=fbm5(q+normalize(uAd.xz+.001)*.16);float a=smoothstep(.62-uCl*.3,.86-uCl*.22,n)*smoothstep(.0,.16,D.y);vec3 k=mix(uHor*.62+uTop*.12,vec3(1.)*(.35*uHor+uAc*.2),sat(.55+(n-n2)*3.2));c=mix(c,k,a*.92);}o=vec4(c,1.);}` })); m.renderOrder = -10; m.frustumCulled = false; m.userData.wall = 1; return m; };
// ---------------------------------------------------------------- the moods: A = main light, B = second light, dome = sky light
// dir = where the light comes from (sun), or pos + at (lamp). size = how soft the shadow is. ck = pattern in the light: [1 window | 2 blinds | 3 leaves, scale, softness, rest light]
export const TIME = {
  day: { A: { dir: [-0.86, 0.56, 0.2], c: "#ffdca6", i: 3.9, size: 0.045 }, dome: 0.3, top: "#1f5cbc", hor: "#8fbfee", gnd: "#5b5c3c", bounce: 0.2, amb: "#0c1424", fog: "#8fb4dc", fd: 0.0035, rim: "#cfe4ff", ri: 0.5, vol: 0.0006, exp: 0.86, cl: 0.55, tint: ["#08162e", "#ffdca8"] },
  morning: { A: { dir: [-0.9, 0.38, 0.2], c: "#ffba74", i: 4.3, size: 0.045 }, dome: 0.27, top: "#2c5fb0", hor: "#e8b98e", gnd: "#6a5038", bounce: 0.2, amb: "#0e1428", fog: "#d2a884", fd: 0.005, rim: "#ffe0b8", ri: 0.7, vol: 0.0022, exp: 0.86, cl: 0.45, tint: ["#0a1634", "#ffd096"] },
  sunset: { A: { dir: [-0.9, 0.3, 0.16], c: "#ffa35c", i: 4.7, size: 0.045 }, dome: 0.46, top: "#2f4a9a", hor: "#d9a08c", gnd: "#3f3a5a", bounce: 0.2, amb: "#1b2450", fog: "#a9809a", fd: 0.005, rim: "#ffc07a", ri: 1.3, vol: 0.0032, exp: 0.9, cl: 0.62, tint: ["#140e3c", "#ffb46a"] },
  night: { A: { dir: [-0.5, 0.66, 0.3], c: "#86a8ff", i: 1.15, size: 0.045 }, dome: 0.2, top: "#050a22", hor: "#1a2a5e", gnd: "#0e1430", bounce: 0.2, amb: "#060a1c", fog: "#0e1840", fd: 0.009, rim: "#9fc0ff", ri: 0.9, vol: 0.006, exp: 1.0, cl: 0.42, stars: 1, lamp: 1, tint: ["#050a26", "#ffd2a0"] },
  room: { A: { dir: [-0.74, 0.58, 0.46], c: "#ffcb8a", i: 4.6, size: 0.03, ck: [1, 3.1, 0.035, 0.015], w: 3.2, at: [0.1, 0.8, -0.2] }, B: { pos: [2.6, 3.0, 3.4], at: [0, 0.8, -0.6], c: "#a9c4ff", i: 1.5, size: 0.9, ang: 62 }, dome: 0.17, top: "#7d9cc8", hor: "#b0a490", gnd: "#6a4628", bounce: 0.26, amb: "#0f0f18", fog: "#6a5a4a", fd: 0.0, rim: "#ffe6c0", ri: 0.8, vol: 0.007, exp: 0.95, lampK: 0.12, tint: ["#0a1230", "#ffdcaa"] },
  roomnight: { A: { pos: [-1.7, 1.75, 0.5], at: [0.4, 0.7, 0.0], c: "#ffa456", i: 5.0, size: 0.12, ang: 78 }, B: { dir: [0.76, 0.5, -0.02], c: "#5f8cff", i: 2.3, size: 0.03, ck: [1, 3.6, 0.03, 0.0], w: 3.2, at: [-0.2, 0.5, -0.4] }, dome: 0.13, top: "#2a3f8a", hor: "#2a3a70", gnd: "#4a2c18", bounce: 0.26, amb: "#0a0e22", fog: "#141433", fd: 0.0, rim: "#7fa8ff", ri: 1.3, vol: 0.012, exp: 1.0, lampK: 0.12, tint: ["#060a2c", "#ffc488"] } };
// ---------------------------------------------------------------- full-screen steps
const K = {}; const TRI = () => { if (K.sc) return K; const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); const sh = (f, un, add) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: "in vec3 position;out vec2 v;void main(){v=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: NOISE + "in vec2 v;out vec4 o;uniform sampler2D t;" + f, uniforms: { t: { value: null }, ...un }, depthTest: false, depthWrite: false, transparent: true, blending: add ? T.CustomBlending : T.NoBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor });
  K.add = sh("uniform float w;void main(){o=vec4(min(texture(t,v).rgb,vec3(24.))*w,w);}", { w: { value: 1 } }, 1);
  K.vol = sh(`${LIGHT}uniform mat4 uIVP;uniform vec3 uCam;uniform vec4 uV;uniform float it,w;void main(){float z=texture(t,v).r;vec4 q=uIVP*vec4(v*2.-1.,z*2.-1.,1.);vec3 P=q.xyz/q.w,d=P-uCam;float L=min(length(d),uV.y);d=normalize(d);vec3 s=vec3(0),l;float j=fract(h21(gl_FragCoord.xy)+it*.618034);for(int k=0;k<5;k++){float x=(float(k)+j)/5.*L;vec3 p=uCam+d*x;float e=uV.x*(.45+1.1*vn(p*vec3(1.1,1.6,1.1)+vec3(uV.w*.12,uV.w*-.05,0.)))*exp(-max(p.y,0.)*uV.z);for(int i=0;i<2;i++){vec3 c=i==0?uAc:uBc;if(c.x+c.y+c.z<.0001)continue;float a=lit(i,p,vec3(0),l);float g=dot(d,l);s+=c*a*e*(.5+.9*pow(max(g,0.),4.))*L/5.;}}o=vec4(s*w,w);}`, { ...G, uIVP: { value: m4() }, uCam: { value: v3() }, uV: { value: new T.Vector4() }, it: { value: 0 }, w: { value: 1 } }, 1);
  K.lo = sh("uniform vec2 px;void main(){vec3 s=vec3(0.);for(int i=0;i<4;i++)for(int j=0;j<4;j++)s+=min(texture(t,v+px*(vec2(float(i),float(j))-1.5)).rgb,vec3(8.));s/=16.;float m=max(max(s.r,s.g),s.b);o=vec4(s*smoothstep(.7,2.2,m),1.);}", { px: { value: new T.Vector2() } });
  K.bl = sh("uniform vec2 px;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-7;i<8;i++){float k=exp(-float(i*i)/18.);s+=texture(t,v+px*float(i)).rgb*k;w+=k;}o=vec4(s/w,1.);}", { px: { value: new T.Vector2() } });
  K.end = sh(`uniform sampler2D g1,g2,vl;uniform float e,sat,vig,asp,con;uniform vec3 ts,th;vec3 aces(vec3 x){mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081);return clamp(b*x,0.,1.);}
void main(){vec3 q=texture(t,v).rgb+texture(vl,v).rgb;q=q*.96+texture(g1,v).rgb*.09+texture(g2,v).rgb*.1;vec2 p=(v-.5)*vec2(asp,1.);p.y*=.82;q*=1.-vig*smoothstep(.16,.62,length(p));q*=e;q=aces(q*1.3);q=pow(q,vec3(1./2.2));float L=dot(q,vec3(.3,.59,.11));q=mix(q,q*q*(3.-2.*q),con);q+=(ts-.06)*(1.-smoothstep(0.,.4,L))*.22+(th-.85)*smoothstep(.45,1.,L)*.16;L=dot(q,vec3(.3,.59,.11));q=clamp(L+(q-L)*sat,0.,1.);q+=(h21(gl_FragCoord.xy)-.5)*.012;o=vec4(q,1.);}`, { g1: { value: null }, g2: { value: null }, vl: { value: null }, e: { value: 1 }, sat: { value: 1.12 }, vig: { value: 0.5 }, asp: { value: 1 }, con: { value: 0.35 }, ts: { value: v3() }, th: { value: v3() } });
  K.dep = new T.RawShaderMaterial({ glslVersion: T.GLSL3, side: T.DoubleSide, vertexShader: "precision highp float;in vec3 position;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;void main(){gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.);}", fragmentShader: "precision mediump float;out vec4 o;void main(){o=vec4(1.);}" }); K.dep.colorWrite = false;
  K.mesh = new T.Mesh(g, K.add); K.mesh.frustumCulled = false; K.sc = new T.Scene(); K.sc.add(K.mesh); K.cam = new T.Camera(); K.rt = {}; return K; };
const target = (n, w, h, type, depth) => { const k = TRI(); let r = k.rt[n]; if (!r || r.width !== w || r.height !== h) { r?.dispose(); r = k.rt[n] = new T.WebGLRenderTarget(w, h, { type, depthBuffer: !!depth, magFilter: T.LinearFilter, minFilter: T.LinearFilter, generateMipmaps: false }); if (depth) { r.depthTexture = new T.DepthTexture(w, h, T.UnsignedIntType); r.depthTexture.minFilter = r.depthTexture.magFilter = T.NearestFilter; } } return r; };
const shadowT = (n, s) => { const k = TRI(); let r = k.rt[n]; if (!r) { r = k.rt[n] = new T.WebGLRenderTarget(s, s, { depthBuffer: true, generateMipmaps: false }); r.depthTexture = new T.DepthTexture(s, s, T.UnsignedIntType); r.depthTexture.compareFunction = T.LessEqualCompare; r.depthTexture.minFilter = r.depthTexture.magFilter = T.LinearFilter; } return r; };
const blit = (R, m, to, un) => { const k = TRI(); for (const [n, x] of Object.entries(un)) m.uniforms[n].value = x; k.mesh.material = m; R.setRenderTarget(to); R.render(k.sc, k.cam); };
const C1 = new T.Color(), lin = (c, k = 1) => { C1.set(c); return v3(C1.r * k, C1.g * k, C1.b * k); }, srgb = (c) => { const n = parseInt(c.slice(1), 16); return v3((n >> 16) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255); };
const OC = new T.OrthographicCamera(-1, 1, 1, -1, 0.5, 90), PC = new T.PerspectiveCamera(60, 1, 0.12, 40), DC = new T.OrthographicCamera(-1, 1, 1, -1, 0.5, 90); for (const c of [OC, PC, DC]) c.layers.set(1); DC.layers.enable(2); // layer 2: people without a shadow (they still touch the ground)
const depth = (R, S, c, rt) => { S.overrideMaterial = TRI().dep; const bg = S.background; S.background = null; R.setRenderTarget(rt); R.clear(); R.render(S, c); S.overrideMaterial = null; S.background = bg; };
const setLight = (l, L, i, N, at, r, R, S, sz) => { const X = "u" + l; if (!L || !L.i) { G[X + "c"].value.set(0, 0, 0); return; } G[X + "c"].value.copy(lin(L.c, L.i)); const a = hal(i + 1, 5) * 6.2832, q = Math.sqrt(hal(i + 1, 7)) * (L.size ?? 0.05), ck = L.ck ?? [0, 1, 0.1, 0]; G[X + "k"].value.set(...ck); let c; if (L.pos) { c = PC; const p = v3(...L.pos), t = v3(...(L.at ?? [0, 0.8, 0])), d = p.clone().sub(t).normalize(), x = v3(0, 1, 0.01).cross(d).normalize(), y = d.clone().cross(x); p.addScaledVector(x, Math.cos(a) * q).addScaledVector(y, Math.sin(a) * q); const g = L.ang ?? 60; c.fov = Math.min(150, g * 2 + 4); c.position.copy(p); c.lookAt(t); G[X + "p"].value.copy(p); G[X + "d"].value.copy(d); G[X + "t"].value.set(1, Math.cos((g * 0.72 * Math.PI) / 180), Math.cos((g * Math.PI) / 180), 0.0022); c.near = L.near ?? 0.12; } else { c = OC; const d = v3(...L.dir).normalize(), x = v3(0, 1, 0.01).cross(d).normalize(), y = d.clone().cross(x), w = L.ck && L.w ? L.w * 1.6 : r; d.addScaledVector(x, Math.cos(a) * q).addScaledVector(y, Math.sin(a) * q).normalize(); const t = L.ck && L.at ? v3(...L.at) : at; c.left = c.bottom = -w; c.right = c.top = w; c.position.copy(t).addScaledVector(d, 42); c.lookAt(t); G[X + "d"].value.copy(d); G[X + "t"].value.set(0, 0, 0, 0.0012 + w * 0.00038); } c.updateProjectionMatrix(); c.updateMatrixWorld(); G[X + "m"].value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); const rt = shadowT("s" + l, sz); depth(R, S, c, rt); G[X + "s"].value = rt.depthTexture; };
export const layer = (g) => { g.traverse((m) => { if (!m.isMesh) return; if (m.castShadow && !m.userData.ol && !m.userData.fx) m.layers.enable(1); else m.layers.disable(1); }); return g; };
// shootFilm(R, scene, cam, {w, h, n, P: mood, at, r, step(k), focus(), ap})
export const shootFilm = (R, S, cam, o) => { const P = o.P, N = o.n, W = o.w, H = o.h, ex = R.extensions, fl = ex.has("EXT_color_buffer_float") && ex.has("EXT_float_blend") ? T.FloatType : T.HalfFloatType, pb = o.probe ? "p" : "", A = target(pb + "a", W, H, T.HalfFloatType, 1), Bf = target(pb + "b", W, H, fl), w2 = Math.round(W / 2), h2 = Math.round(H / 2), Vf = target(pb + "v", w2, h2, fl), k = TRI(), at = v3(...o.at), dt = shadowT("dS", 1024);
  const dome = lin(P.dc ?? "#ffffff"), top = lin(P.top), hor = lin(P.hor), D = v3(), X = v3(), Y = v3(), sv = { ac: R.autoClear, tm: R.toneMapping, cs: R.outputColorSpace }; R.autoClear = false; R.toneMapping = T.NoToneMapping; R.shadowMap.enabled = false; G.uTop.value.copy(top); G.uHor.value.copy(hor); G.uGnd.value.copy(lin(P.gnd, P.bounce)); G.uAmb.value.copy(lin(P.amb)); G.uFogC.value.copy(lin(P.fog)); G.uFog.value.set(P.fd, P.fs ?? 4); G.uRimC.value.copy(lin(P.rim, P.ri * 1.5)); G.uTime.value = o.t ?? 0; G.uRes.value.set(W, H); G.uOl.value = (P.ol ?? 2.6) * (H / 1920); G.uEnv.value = P.env ?? 0.8;
  const pts = (o.lamps ?? []).slice(0, 4); for (let i = 0; i < 4; i++) { const p = pts[i]; if (p) { G.uPt.value[i].set(p[0], p[1], p[2], p[5] ?? 5); G.uPc.value[i].copy(lin(p[3], p[4])); } else G.uPt.value[i].set(0, 0, 0, 0); }
  R.setClearColor(0, 0); for (const r of [Bf, Vf]) { R.setRenderTarget(r); R.clear(); } const sA = o.q ?? 2048;
  for (let i = 0; i < N; i++) { o.step?.((i + 0.5) / N, i); S.updateMatrixWorld(); R.setClearColor(0, 1); setLight("A", P.A, i, N, at, o.r, R, S, sA); setLight("B", P.B, i, N, at, o.r, R, S, 1024);
    const a = (i + 0.5) * 2.399963, z = 1 - ((i + 0.5) / N) * 0.94, s = Math.sqrt(1 - z * z); D.set(Math.cos(a) * s, z, Math.sin(a) * s); const dr = o.r * 1.15; DC.left = DC.bottom = -dr; DC.right = DC.top = dr; DC.position.copy(at).addScaledVector(D, 42); DC.up.set(0, 0, 1); DC.lookAt(at); DC.updateProjectionMatrix(); DC.updateMatrixWorld(); depth(R, S, DC, dt); G.uSm.value.multiplyMatrices(DC.projectionMatrix, DC.matrixWorldInverse); G.uSs.value = dt.depthTexture; G.uSd.value.copy(D); G.uSc.value.copy(hor).lerp(top, Math.pow(z, 0.55)).multiply(dome).multiplyScalar(P.dome * 1.0);
    const base = cam.position.clone(), pr = cam.projectionMatrix.clone(); X.setFromMatrixColumn(cam.matrixWorld, 0); Y.setFromMatrixColumn(cam.matrixWorld, 1); const j = (i * 7 + 3) % N, q = Math.sqrt((j + 0.5) / N) * (o.ap ?? 0), b = j * 2.399963, dx = Math.cos(b) * q, dy = Math.sin(b) * q, F = o.focus(); cam.position.addScaledVector(X, dx).addScaledVector(Y, dy); const e = cam.projectionMatrix.elements; e[8] += (-e[0] * dx) / F + ((hal(i + 1, 2) - 0.5) * 2) / W; e[9] += (-e[5] * dy) / F + ((hal(i + 1, 3) - 0.5) * 2) / H; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); cam.updateMatrixWorld(); const z0 = v3().setFromMatrixColumn(cam.matrixWorld, 2); G.uRimD.value.copy(z0).multiplyScalar(-0.75).addScaledVector(X, P.rs ?? 0.65).addScaledVector(Y, 0.5).normalize();
    R.setRenderTarget(A); R.setClearColor(0, 1); R.clear(); R.render(S, cam); blit(R, k.add, Bf, { t: A.texture, w: 1 / N }); if (P.vol) blit(R, k.vol, Vf, { t: A.depthTexture, uIVP: m4().multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse), uCam: cam.position, uV: new T.Vector4(P.vol, P.vm ?? 16, P.vh ?? 0.12, o.t ?? 0), it: i, w: 1 / N }); cam.position.copy(base); cam.projectionMatrix.copy(pr); cam.projectionMatrixInverse.copy(pr).invert(); cam.updateMatrixWorld(); }
  if (o.probe) { const buf = fl === T.FloatType ? new Float32Array(W * H * 4) : new Uint16Array(W * H * 4); R.readRenderTargetPixels(Bf, 0, 0, W, H, buf); R.setRenderTarget(null); R.autoClear = sv.ac; R.toneMapping = sv.tm; return fl === T.FloatType ? buf : Float32Array.from(buf, (v) => T.DataUtils.fromHalfFloat(v)); }
  const px = (x, y) => new T.Vector2(x, y), w4 = Math.round(W / 4), h4 = Math.round(H / 4), w8 = w4 >> 2, h8 = h4 >> 2, a = target("g1", w4, h4, T.HalfFloatType), b = target("g2", w4, h4, T.HalfFloatType), c = target("g3", w8, h8, T.HalfFloatType), d = target("g4", w8, h8, T.HalfFloatType), v2 = target("v2", w2, h2, T.HalfFloatType);
  blit(R, k.lo, a, { t: Bf.texture, px: px(1 / W, 1 / H) }); blit(R, k.bl, b, { t: a.texture, px: px(1 / w4, 0) }); blit(R, k.bl, a, { t: b.texture, px: px(0, 1 / h4) }); blit(R, k.bl, d, { t: a.texture, px: px(1.3 / w8, 0) }); blit(R, k.bl, c, { t: d.texture, px: px(0, 1.3 / h8) }); blit(R, k.bl, d, { t: c.texture, px: px(1.6 / w8, 0) }); blit(R, k.bl, c, { t: d.texture, px: px(0, 1.6 / h8) }); blit(R, k.bl, v2, { t: Vf.texture, px: px(0.7 / w2, 0) }); blit(R, k.bl, Vf, { t: v2.texture, px: px(0, 0.7 / h2) });
  blit(R, k.end, null, { t: Bf.texture, g1: a.texture, g2: c.texture, vl: Vf.texture, e: P.exp ?? 1, sat: P.sat ?? 1.0, vig: o.vig ?? P.vig ?? 0.62, asp: W / H, con: P.con ?? 0.42, ts: srgb(P.tint?.[0] ?? "#0c1430"), th: srgb(P.tint?.[1] ?? "#ffe0b0") }); R.autoClear = sv.ac; R.toneMapping = sv.tm; };
