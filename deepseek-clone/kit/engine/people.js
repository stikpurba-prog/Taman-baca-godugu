export let INK='#240C78';export const setInk=c=>{INK=c};
const T=Math.PI*2;
export function rng(s){return()=>((s=Math.imul(s^s>>>15,1|s)+0x6D2B79F5|0),((s^s>>>14)>>>0)/4294967296)}
const GC=new Map();
export function grade(c){if(typeof c!='string')return c;if(GC.has(c))return GC.get(c);let m,r;if(m=/^#([0-9a-f]{6})$/i.exec(c)){r=[0,2,4].map(i=>parseInt(m[1].slice(i,i+2),16)).concat(1)}else if(c=='#fff')r=[255,255,255,1];else if(m=/^rgba?\(([^)]+)\)$/.exec(c)){r=m[1].split(',').map(Number);if(r.length<4)r.push(1)}else return c;
 const v=r.slice(0,3).map(x=>x/255),L=v[0]*.3+v[1]*.59+v[2]*.11,o=v.map(x=>{x=Math.max(0,Math.min(1,L+(x-L)*1.2));x+=.22*(x*x*(3-2*x)-x);return Math.round(x*255)});const q=`rgba(${o},${r[3]})`;GC.set(c,q);return q}
export function graded(g){if(g.__gr)return g;g.__gr=1;for(const p of['fillStyle','strokeStyle']){const d=Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype,p);Object.defineProperty(g,p,{get(){return d.get.call(this)},set(v){d.set.call(this,grade(v))}})}return g}
export function mk(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
// units: head radius = 100, origin = head centre
export function character(o){
 const k=o.k||3,X0=-230,Y0=-215,W=460,H=o.h||520,c=mk(W*k,H*k),g=graded(c.getContext('2d'));const part=o.part;g.scale(k,k);g.translate(-X0,-Y0);g.lineCap=g.lineJoin='round';
 const lw=o.lw||4,fx=o.fx||0,fy=o.fy||0,rot=o.tilt||0;
 const blur=(px,f)=>{g.save();g.filter=`blur(${px*k}px)`;f();g.restore()};
 const shape=(p,fill,sh,hl,off=[7,5],line=lw)=>{g.beginPath();p();g.fillStyle=sh||fill;g.fill();g.save();g.clip();if(sh)blur(5,()=>{g.translate(...off);g.beginPath();p();g.fillStyle=fill;g.fill()});
  if(hl)hl();g.restore();g.beginPath();p();g.strokeStyle=INK;g.lineWidth=line;if(line)g.stroke()};
 const line=(pts,w,col=INK,a=1)=>{g.save();g.globalAlpha*=a;g.strokeStyle=col;g.lineWidth=w;g.beginPath();g.moveTo(...pts[0]);if(pts.length==3)g.quadraticCurveTo(...pts[1],...pts[2]);else if(pts.length==4)g.bezierCurveTo(...pts[1],...pts[2],...pts[3]);else for(const p of pts.slice(1))g.lineTo(...p);g.stroke();g.restore()};
 const limb=(pts,w,col,sh,hi)=>{const m=(d,e)=>pts.map(p=>[p[0]+d,p[1]+e]);line(pts,w+2*lw,INK);line(pts,w,col);const M=mk(c.width,c.height),q=graded(M.getContext('2d'));const G=g;q.setTransform(G.getTransform());q.lineCap=q.lineJoin='round';
  const ln=(P,W,C,a,b)=>{q.save();q.filter=b?`blur(${b*k}px)`:'none';q.globalAlpha=a;q.strokeStyle=C;q.lineWidth=W;q.beginPath();q.moveTo(...P[0]);P.length==3?q.quadraticCurveTo(...P[1],...P[2]):P.slice(1).forEach(p=>q.lineTo(...p));q.stroke();q.restore()};
  ln(m(-w*.36,w*.3),w*.34,sh,.8,3);ln(m(w*.1,-w*.2),w*.13,hi,.38,2);ln(m(w*.2,w*.12),w*.07,sh,.55,.8);q.globalCompositeOperation='destination-in';ln(pts,w,'#000',1,0);G.save();G.setTransform(1,0,0,1,0,0);G.drawImage(M,0,0);G.restore()};
 const pill=(x,y,l,w,a,f='#fff')=>{g.save();g.translate(x,y);g.rotate(a);shape(()=>g.roundRect(-w/2,-l,w,l+w*.3,w/2),f,'#DDD0F6',null,[2,-1.5],lw*.72);g.restore()};
 const hand=(x,y,a,s=1,type='fist',flip=1)=>{g.save();g.translate(x,y);g.rotate(a);g.scale(s*flip,s);
  if(type=='point'){pill(-7,-9,34,12,-.06);shape(()=>g.roundRect(-17,-14,35,32,13),'#fff','#DDD0F6',null,[3,-2],lw*.8);for(const i of[0,1,2]){g.save();g.translate(2+i*7.5,-2+i*1.2);shape(()=>g.roundRect(-5,-9,10.5,19,5),'#fff','#E4D9F9',null,[1.5,-1],lw*.65);g.restore()}pill(-13,10,17,11,.75)}
  else if(type=='open'){pill(-14,-10,22,11,-.35);pill(-2,-14,25,11.5,-.04);pill(11,-11,22,11,.3);shape(()=>g.roundRect(-20,-17,40,36,15),'#fff','#DDD0F6',null,[3,-2],lw*.7);pill(17,8,21,11.5,1.15)}
  else{shape(()=>g.roundRect(-20,-14,40,33,14),'#fff','#DDD0F6',null,[3,-2],lw*.8);for(const i of[0,1,2]){g.save();g.translate(-12+i*12,-10+Math.abs(i-1)*2);g.rotate((i-1)*.12);shape(()=>g.roundRect(-6.5,-8,13,24,6.5),'#fff','#E4D9F9',null,[1.5,-1],lw*.7);g.restore()}pill(15,12,20,12,-1.1)}
  g.restore()};
 const uni=(L,q=0)=>{g.beginPath();for(const[x,y,r]of L){g.moveTo(x+r+q,y);g.arc(x,y,r+q,0,T)}};
 const curls=(L,col,sh,hi,sd=3,front)=>{const r=rng(sd);g.save();if(front){g.beginPath();g.arc(0,0,98.5,0,T);g.clip()}uni(L,lw*.5);g.strokeStyle=INK;g.lineWidth=lw;g.stroke();g.restore();
  const inner=()=>{g.fillStyle=col;uni(L,.8);g.fill();if(front){g.beginPath();g.ellipse(0,-96,80,24,0,0,T);g.fill()}};inner();
  g.save();uni(L);g.clip();blur(6,()=>{for(const[x,y,q]of L){g.strokeStyle=sh;g.globalAlpha=.6;g.lineWidth=q*.42;g.beginPath();g.arc(x,y,q*.98,.25,2.5);g.stroke()}});
  blur(2.4,()=>{for(const[x,y,q]of L){g.strokeStyle=hi;g.globalAlpha=.5;g.lineWidth=q*.17;g.beginPath();g.arc(x+q*.05,y+q*.1,q*.68,3.7,5.3);g.stroke()}});g.restore();
  for(const[x,y,q]of L){const a=r()*T,d=r()<.5?-1:1;g.save();g.translate(x,y);g.rotate(a);g.scale(d,1);g.strokeStyle=INK;g.globalAlpha=.82;g.lineWidth=lw*.5;g.beginPath();const E=2.6+r()*1.7;for(let i=0;i<=34;i++){const t=i/34,R=q*(.86-.6*t),A=t*E;g[i?'lineTo':'moveTo'](Math.cos(A)*R,Math.sin(A)*R)}g.stroke();
   g.strokeStyle=hi;g.globalAlpha=.7;g.lineWidth=lw*.45;g.beginPath();g.arc(0,0,q*.5,3.4,4.7);g.stroke();g.restore()}};
 const strands=(n,col,w,f,a=.6)=>{for(let i=0;i<n;i++)line(f(i/(n-1)),w,col,a)};
 // ---------- hair behind
 const hair=o.hair||'none',hc=o.hc||['#7A3E1D','#4E230F','#A9622F'];
 const headT=f=>{g.save();g.rotate(part?0:rot);f();g.restore()};
 const ST=o.stick;
 // stick people: a small bean body, thin black arms and legs, ball hands
 const wire=(P,w)=>{g.save();g.strokeStyle=INK;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.beginPath();P.forEach((p,i)=>g[i?'lineTo':'moveTo'](...p));g.stroke();g.restore()};
 const legs2=()=>{const F=o.stand,D=o.dir||0,H=196,q=(F-H)/2;for(const v of[-1,1]){let h=[v*17,H],k,f;
   if(o.sit){k=D?[D*66+v*5,H+14+v*4]:[v*44,H+30];f=D?[D*62+v*9,F-6]:[v*46,F-6]}
   else if(o.wk!==undefined){const a=o.wk*T/12+(v<0?Math.PI:0),up=Math.max(0,Math.cos(a))*(D?46:34);f=[D?Math.sin(a)*66:v*20,F-6-up];const dx=f[0]-h[0],dy=f[1]-h[1],d=Math.hypot(dx,dy)||1,b=Math.sqrt(Math.max(0,(q*1.03)**2-d*d/4)),n=D||v;k=[(h[0]+f[0])/2+dy/d*b*n*(D?1:.5),(h[1]+f[1])/2-dx/d*b*n*(D?1:.5)]}
   else{f=[v*24,F-6];k=[v*22,H+q]}
   wire([h,k,f],11);g.fillStyle=INK;g.beginPath();g.ellipse(f[0]+(D?D*11:v*5),f[1]+1,20,9.5,0,0,T);g.fill()}
  if(o.skirt){const y=o.robe?330:276,w=o.robe?84:92;shape(()=>{g.moveTo(-54,170);g.quadraticCurveTo(-66,y-50,-w,y);g.quadraticCurveTo(0,y+16,w,y);g.quadraticCurveTo(66,y-50,54,170);g.closePath()},o.skirt[0],o.skirt[1],()=>{for(const x of[-30,4,34])line([[x,196],[x*1.4,y-4]],lw*.6,INK,.4)})}};
 const arms2=()=>{for(const A of o.arms||[]){const n=A.p.length,e=A.p[n-1],q=A.p[n-2],a=Math.atan2(e[1]-q[1],e[0]-q[0]),h=[e[0]+Math.cos(a)*30,e[1]+Math.sin(a)*30],d=(A.h??a+Math.PI/2)-Math.PI/2;wire([A.p[0],...A.p.slice(1,-1),h],11);
   if(A.t=='point')wire([h,[h[0]+Math.cos(d)*36,h[1]+Math.sin(d)*36]],8.5);if(A.t=='open')for(const s of[-.62,0,.62])wire([h,[h[0]+Math.cos(d+s)*25,h[1]+Math.sin(d+s)*25]],7);g.fillStyle=INK;g.beginPath();g.arc(h[0],h[1],13.5,0,T);g.fill()}};
 const legs=()=>{if(!o.stand)return;if(ST)return legs2();const F=o.stand,st=o.step||0,[lc,ls]=o.legs||['#3B5FA8','#27407A'],sc=o.shoe||'#FF6B57';
  for(const v of[-1,1]){const up=Math.max(0,v*st)*14,x=v*30;
   if(!o.skirt)shape(()=>{g.moveTo(x-25,215);g.lineTo(x-21,F-14-up);g.lineTo(x+21,F-14-up);g.lineTo(x+25,215);g.closePath()},lc,ls,()=>blur(3,()=>line([[x-8,235],[x-7,F-20]],6,'#ffffff',.18)));
   shape(()=>{g.moveTo(x-20,F-16-up);g.lineTo(x+20,F-16-up);g.quadraticCurveTo(x+34+v*4,F-4-up,x+30+v*5,F+4-up);g.lineTo(x-30+v*5,F+4-up);g.quadraticCurveTo(x-34+v*4,F-4-up,x-20,F-16-up)},sc,'#C9402F',null,[2,-2],lw*.9)}
  if(o.skirt)shape(()=>{g.moveTo(-74,215);g.quadraticCurveTo(-92,F-90,-86+st*5,F-26);g.quadraticCurveTo(st*4,F-12,86+st*5,F-26);g.quadraticCurveTo(92,F-90,74,215);g.closePath()},o.skirt[0],o.skirt[1],()=>{for(const x of[-44,-6,34])line([[x,240],[x*1.12+st*4,F-30]],lw*.6,INK,.4);blur(3,()=>line([[-58,240],[-66,F-40]],8,o.skirt[2],.6))})};
 const body=()=>{const[tc,ts,th]=o.top;const p=()=>{if(ST){g.moveTo(-46,78);g.bezierCurveTo(-80,94,-90,130,-90,176);g.bezierCurveTo(-90,236,-68,254,0,254);g.bezierCurveTo(68,254,90,236,90,176);g.bezierCurveTo(90,130,80,94,46,78);g.closePath();return}g.moveTo(-46,78);g.bezierCurveTo(-74,92,-84,118,-88,160);if(o.stand){g.bezierCurveTo(-90,190,-88,215,-84,236);g.quadraticCurveTo(0,250,84,236)}else{g.lineTo(-90,300);g.lineTo(90,300)}g.lineTo(88,160);g.bezierCurveTo(84,118,74,92,46,78);g.closePath()};
  // hood / collar behind head
  if(o.coat&&!o.behind){shape(()=>{g.moveTo(-60,134);g.bezierCurveTo(-112,112,-100,52,-62,50);g.lineTo(62,50);g.bezierCurveTo(100,52,112,112,60,134);g.closePath()},tc,ts,()=>blur(3,()=>line([[-84,78],[-92,100],[-74,118]],7,th,.8)))}
  shape(p,tc,ts,()=>{blur(4,()=>{line([[-58,130],[-68,190],[-62,290]],10,th,.65);line([[34,150],[40,210],[36,290]],9,th,.4);line([[70,130],[80,200],[74,300]],22,ts,.75)});if(o.pattern)o.pattern(g)});
  if(o.straps)for(const v of[-1,1]){line([[v*50,92],[v*62,140],[v*60,o.stand?236:300]],15+lw*2,INK);line([[v*50,92],[v*62,140],[v*60,o.stand?236:300]],15,o.straps)}
  if(o.behind){line([[0,100],[0,o.stand?232:296]],lw*.6,INK,.4)}else if(o.robe){shape(()=>{g.moveTo(-30,80);g.lineTo(-13,150);g.lineTo(-13,236);g.lineTo(13,236);g.lineTo(13,150);g.lineTo(30,80);g.closePath()},o.robe,'#DDD0F6',null,[2,2],lw*.7)}else if(o.uniform){const[u1,u2]=o.uniform;shape(()=>{g.moveTo(-26,84);g.lineTo(0,128);g.lineTo(26,84);g.closePath()},'#fff','#DDD0F6',null,[2,2],lw*.7);shape(()=>{g.moveTo(-7,96);g.lineTo(7,96);g.lineTo(10,142);g.lineTo(0,154);g.lineTo(-10,142);g.closePath()},u1,u2,null,[1,1],lw*.7);for(const v of[-1,1])shape(()=>{g.moveTo(v*28,78);g.lineTo(v*56,90);g.lineTo(v*40,126);g.lineTo(v*8,130);g.closePath()},tc,ts,null,[2,2],lw*.8);line([[0,154],[0,212]],lw*.7);for(const y of[168,190])shape(()=>g.arc(9,y,4.5,0,T),'#FFD23F','#D9960F',null,[1,1],lw*.5);shape(()=>g.roundRect(-87,208,174,20,4),u1,u2,null,[2,2],lw*.7);shape(()=>g.roundRect(-13,205,26,26,5),'#FFD23F','#D9960F',null,[2,2],lw*.7);shape(()=>{for(let i=0;i<10;i++){const a=-Math.PI/2+i*Math.PI/5,q=i%2?6:14;g[i?'lineTo':'moveTo'](-48+Math.cos(a)*q,152+Math.sin(a)*q)}g.closePath()},'#FFD23F','#D9960F',null,[1,1],lw*.6)}else if(o.blazer){shape(()=>{g.moveTo(-34,84);g.lineTo(0,176);g.lineTo(34,84);g.closePath()},o.shirt||'#FFF6E4',o.shirt2||'#E7D3E6',null,[3,2]);for(const v of[-1,1])shape(()=>{g.moveTo(v*30,80);g.lineTo(v*58,90);g.lineTo(v*52,128);g.lineTo(v*36,126);g.lineTo(v*2,184);g.closePath()},tc,ts,null,[2,2],lw*.85);shape(()=>g.arc(-4,206,5.5,0,T),'#FFD23F','#D9960F',null,[1,1],lw*.6)}else
  if(o.coat){ // placket, zip, collar
   shape(()=>g.roundRect(-13,112,26,o.stand?130:200,4),tc,ts,null,[4,0],lw*.7);const ZE=o.stand?238:300;line([[0,120],[0,ZE]],7,INK);line([[0,120],[0,ZE]],3.6,'#C9CFE6');for(let y=124;y<ZE;y+=7)line([[-2.4,y],[2.4,y]],1.6,'#5A5F9A');
   g.save();g.translate(0,o.zip||158);shape(()=>g.roundRect(-9,-8,18,28,6),'#FF7A3D','#D9501D',null,[2,-1],lw*.7);g.beginPath();g.arc(0,13,3,0,T);g.fillStyle=INK;g.fill();g.restore();
   for(const s of[-1,1])shape(()=>{g.moveTo(s*4,132);g.quadraticCurveTo(s*30,134,s*66,92);g.quadraticCurveTo(s*72,84,s*56,74);g.lineTo(s*8,104);g.closePath()},tc,ts,()=>blur(2,()=>line([[s*22,116],[s*42,106],[s*58,88]],5,th,.7)));
   for(const s of[-1,1])shape(()=>g.roundRect(s*46-20,214,40,46,7),tc,ts,null,[3,-2],lw*.7),shape(()=>g.roundRect(s*46-22,208,44,15,5),tc,ts,null,[3,-1],lw*.7)}
  else if(o.pj){for(const s of[-1,1])shape(()=>{g.moveTo(0,140);g.lineTo(s*52,116);g.quadraticCurveTo(s*70,92,s*52,76);g.lineTo(0,104);g.closePath()},'#FFF6E4','#E7D3E6',null,[4,3]);line([[0,140],[0,o.stand?240:300]],lw*.8);for(const y of o.stand?[166,206]:[166,212,256])shape(()=>g.arc(0,y,6.5,0,T),'#FFF6E4','#E7D3E6',null,[1,1],lw*.7)}
  else{shape(()=>g.roundRect(-50,82,100,28,14),tc,ts,()=>{for(let x=-44;x<48;x+=9)line([[x,86],[x-1,108]],lw*.35,INK,.45)});if(o.stripe){g.save();g.beginPath();p();g.clip();for(const y of o.stand?[150,186]:[150,186,222])line([[-100,y],[0,y+9],[100,y]],12,o.stripe,.95);g.restore();g.beginPath();p();g.stroke()}}};
 const arms=()=>{if(ST)return arms2();const[tc,ts,th]=o.sleeve||o.top,w=o.aw||42;for(const A of o.arms||[]){limb(A.p,w,tc,ts,th);const n=A.p.length,e=A.p[n-1],q=A.p[n-2],a=Math.atan2(e[1]-q[1],e[0]-q[0]);
   if(A.crease)line([[A.p[1][0]-9,A.p[1][1]-6],[A.p[1][0]+2,A.p[1][1]+1],[A.p[1][0]+6,A.p[1][1]+9]],lw*.6,INK,.8);
   g.save();g.translate(e[0]+Math.cos(a)*w*.36,e[1]+Math.sin(a)*w*.36);g.rotate(a);const cf=o.cuff||[tc,ts];shape(()=>g.roundRect(-9,-w*.56,18,w*1.12,7),cf[0],cf[1],null,[2,-2],lw*.85);g.restore();
   hand(e[0]+Math.cos(a)*(w*.36+22),e[1]+Math.sin(a)*(w*.36+22),A.h??a+Math.PI/2,A.s||1.12,A.t||'fist',A.f||1)}};
 const ell=(x,y,a,b)=>()=>g.ellipse(x,y,a,b,0,0,T);
 if(!part||part=='body'){legs();if(ST){g.save();g.translate(0,80);g.scale(.78,.78);g.translate(0,-80);if(!o.behind&&o.skirt&&!o.robe)0;body();g.restore()}else body()}if(!part&&!o.armsFront)arms();
 if(!part||part=='head')headT(()=>{
  if(hair=='curly')curls(o.back,...hc,o.seed||5);
  if(hair=='long')shape(()=>{g.moveTo(-100,-10);g.bezierCurveTo(-96,-90,96,-90,100,-10);g.bezierCurveTo(118,60,110,110,84,132);g.lineTo(-84,132);g.bezierCurveTo(-110,110,-118,60,-100,-10)},hc[0],hc[1],()=>strands(7,hc[2],3,t=>[[-90+t*180,-90],[-112+t*224,20],[-86+t*172,130]]));
  if(hair=='puffs')for(const s of[-1,1])shape(ell(s*98,-62,40,40),hc[0],hc[1],()=>line([[s*98-18,-76],[s*98,-92],[s*98+20,-72]],5,hc[2]));
  if(hair=='pony')shape(()=>{g.moveTo(62,-88);g.bezierCurveTo(150,-120,176,-30,142,52);g.bezierCurveTo(134,78,112,70,112,46);g.bezierCurveTo(118,-6,104,-40,62,-52);g.closePath()},hc[0],hc[1],()=>strands(5,hc[2],3,t=>[[80+t*20,-80+t*20],[140+t*14,-50],[122+t*10,44]]));
  if(hair=='tall')for(const[y,a,b]of[[-118,44,30],[-152,37,28],[-182,28,24]])shape(ell(0,y,a,b),hc[0],hc[1],()=>line([[-a*.55,y-6],[0,y-b*.75],[a*.55,y-4]],5,hc[2]));
  if(hair=='bun')shape(ell(0,-118,38,34),hc[0],hc[1],()=>line([[-18,-124],[0,-142],[20,-120]],5,hc[2]));
  if(o.ears)for(const s of[-1,1]){shape(ell(s*103+fx*.15,14,25,31),'#fff','#E6D8FA',null,[-2*s,3]);line([[s*114,4],[s*98,6],[s*106,24]],lw*.75)}
  // head
  g.beginPath();g.arc(0,0,100,0,T);g.fillStyle=ST?'#C9CBD6':'#DECBF8';g.fill();g.save();g.clip();blur(7,()=>{g.beginPath();g.arc(11,6,95,0,T);g.fillStyle='#FFFFFF';g.fill()});
  if(!ST||o.blush)blur(9,()=>{g.fillStyle=o.blush?'rgba(255,120,150,.62)':'rgba(255,176,190,.38)';for(const s of[-1,1]){g.beginPath();g.ellipse(fx+s*50,44+fy,15,9,0,0,T);g.fill()}});g.restore();
  g.beginPath();g.arc(0,0,100,0,T);g.strokeStyle=INK;g.lineWidth=lw;g.stroke();
  if(o.behind){if(hair!='none'||o.hat){const D=hair=='curly'?null:()=>g.arc(0,-1,101,0,T);if(D){shape(D,hc[0],hc[1],()=>strands(9,hc[2],3,t=>[[-10+t*20,-104],[-96+t*192,-40],[-80+t*160,84]],.5));if(hair=='bob'||hair=='long')shape(()=>{g.moveTo(-103,-10);g.lineTo(-98,hair=='long'?150:92);g.quadraticCurveTo(0,hair=='long'?176:112,98,hair=='long'?150:92);g.lineTo(103,-10);g.bezierCurveTo(100,-70,-100,-70,-103,-10)},hc[0],hc[1],()=>strands(8,hc[2],3,t=>[[-80+t*160,-40],[-86+t*172,30],[-80+t*160,100]],.5));if(hair=='pony')shape(()=>{g.moveTo(-20,-40);g.bezierCurveTo(-44,20,-30,90,0,128);g.bezierCurveTo(30,90,44,20,20,-40);g.closePath()},hc[0],hc[1])}else curls([...o.back,...o.front,[-60,-30,34],[0,-36,36],[60,-30,34],[-68,24,34],[-22,18,36],[26,18,36],[70,24,34],[-44,66,30],[2,70,32],[46,66,30]],...hc,3)}if(o.hat){g.save();o.hat(g,{shape,line,ell,blur,lw,fx:0,behind:1});g.restore()};return}
  // face
  const ey=6+fy,d=o.ed||(o.glasses?38:35);
  if(o.glasses){const[a,b]=o.glasses,G=32,gy=ey+2;g.save();g.translate(fx,gy);g.rotate(o.gt||0);
   for(const v of[-1,1]){line([[v*(d+G),-5],[v*99-fx,-10]],lw+4);line([[v*(d+G),-5],[v*97-fx,-10]],3.4,a)}
   const LP=(v,r)=>o.gs=='square'?g.roundRect(v*d-r,-r*.86,r*2,r*1.72,8):g.arc(v*d,0,r,0,T);
   for(const v of[-1,1]){g.fillStyle='#F1F7FF';g.beginPath();LP(v,G);g.fill();g.save();g.beginPath();LP(v,G-3);g.clip();line([[v*d+10,-36],[v*d+30,-12]],6,'#CFE6FF');line([[v*d+19,-38],[v*d+36,-17]],2.4,'#CFE6FF');g.restore()}
   for(const v of[-1,1]){g.beginPath();LP(v,G);g.strokeStyle=INK;g.lineWidth=5+lw*1.15;g.stroke();g.strokeStyle=a;g.lineWidth=5;g.stroke();g.strokeStyle=b;g.lineWidth=1.6;g.beginPath();if(o.gs=='square'){g.moveTo(v*d-G*.7,-G*.86);g.lineTo(v*d+G*.1,-G*.86)}else g.arc(v*d,0,G+1,3.5,5);g.stroke()}g.restore()}
  for(const s of[-1,1]){const x=fx+s*d,sq=1-Math.max(0,s*fx)*.004;
   const op=o.open||0,r=ST?13:17.5,es=ST?.74:1;g.fillStyle=INK;
   if(ST&&op>.7&&!o.closed){shape(ell(x,ey+1,22,24),'#fff',null);g.fillStyle=INK;g.beginPath();g.arc(x+fx*.12,ey+2,7,0,T);g.fill()}else
   if(o.closed==2){line([[x-21,ey+11],[x,ey-13],[x+21,ey+11]],lw*2)}else if(o.closed){line([[x-20,ey+4],[x,ey+17],[x+20,ey+4]],lw*1.9)}
   else if(op>.7){g.beginPath();g.ellipse(x,ey+3,16.5,23,0,0,T);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(x-5,ey-6,5.6,0,T);g.arc(x+6,ey+11,3,0,T);g.fill()}
   else{const u=op*14-(o.lid||0)*12;g.save();g.beginPath();g.rect(x-30,ey-u,60,60);g.clip();g.beginPath();g.ellipse(x+(o.look||0),ey-1,r*sq,r+2,0,0,T);g.fill();if(op>.2){g.fillStyle='#fff';g.beginPath();g.arc(x-5+(o.look||0),ey-1,4,0,T);g.fill()}g.restore();line([[x-25*sq*es,ey-u],[x+25*sq*es,ey-u]],lw*1.75);
    }
   const b=o.brow||[0,0],bt=o.by??-34;if(o.ang){const a=o.ang*12;line([[x-s*24,bt+fy+a],[x+s*2,bt+fy-6+a*.1],[x+s*25,bt+fy-a*.75+2]],lw*2.15)}else if(s<0)line([[x-23,bt+fy+b[0]+2],[x,bt+fy-5+(b[2]||0)],[x+23,bt+fy-b[0]+2]],lw*2.15);else line([[x-23,bt+fy+4-b[1]*.2],[x+2,bt+fy-9-b[1]],[x+24,bt+fy+2-b[1]*.3]],lw*2.15)}
  if(o.beard)shape(()=>{g.moveTo(-97,22);g.bezierCurveTo(-78,58,-44,30,fx,33+fy);g.bezierCurveTo(44,30,78,58,97,22);g.bezierCurveTo(103,92,52,124,0,124);g.bezierCurveTo(-52,124,-103,92,-97,22)},o.beard,o.beard2,()=>strands(7,'#ffffff',2.4,t=>[[-60+t*120,62],[-52+t*104,90],[-40+t*80,112]],.18));if(o.beard){g.fillStyle='#fff';g.beginPath();g.ellipse(fx,54+fy,24,13,0,0,T);g.fill()}
  const mx=fx+(o.mx||0),my=(o.glasses?59:52)+fy;const m=o.mouth||'smirk';
  if(m=='smirk')line([[mx-17,my],[mx-2,my+15],[mx+17,my-7]],lw*1.9);
  if(m=='flat')line([[mx-13,my+2],[mx+13,my+1]],lw*1.8);
  if(m=='smile')line([[mx-17,my-3],[mx,my+15],[mx+17,my-3]],lw*1.9);
  if(m=='open'){shape(()=>{g.moveTo(mx-15,my-6);g.quadraticCurveTo(mx,my-13,mx+17,my-8);g.bezierCurveTo(mx+21,my+24,mx-13,my+28,mx-15,my-6)},INK,null,()=>{g.fillStyle='#FF6F7D';g.beginPath();g.ellipse(mx+2,my+19,11,8,0,0,T);g.fill()})}
  if(m=='talk'){const v=o.mv||[.5,.5],a=11+v[1]*9,b=3+v[0]*16;shape(()=>{g.moveTo(mx-a,my-3);g.quadraticCurveTo(mx,my-7-v[0]*3,mx+a,my-4);g.bezierCurveTo(mx+a*1.05,my+b,mx-a*.85,my+b*1.15,mx-a,my-3)},INK,null,()=>{if(b>9){g.fillStyle='#FF6F7D';g.beginPath();g.ellipse(mx+1,my+b*.82,a*.62,b*.36,0,0,T);g.fill()}})}
  if(m=='o')shape(ell(mx,my+2,8,10),INK);if(m=='sad')line([[mx-16,my+10],[mx,my-7],[mx+16,my+10]],lw*1.9);if(m=='wavy')line([[mx-18,my+4],[mx-7,my-9],[mx+7,my+14],[mx+18,my]],lw*1.9);
  const dr=(x,y,q)=>shape(()=>{g.moveTo(x,y-q*1.5);g.bezierCurveTo(x+q*1.1,y-q*.1,x+q*.8,y+q,x,y+q);g.bezierCurveTo(x-q*.8,y+q,x-q*1.1,y-q*.1,x,y-q*1.5)},'#8FD8FF','#4AA3EE',null,[2,2],lw*.7);
  if(o.tear)for(const v of o.tear2?[-1,1]:[1])dr(fx+v*(d+9),ey+26+o.tear*34,9);if(o.sweat)dr(fx>=0?-74:74,-34+o.sweat*24,9);
  if(o.freckles)for(const v of[-1,1])for(const[x,y]of[[-9,0],[0,5],[9,-1]]){g.fillStyle='#E08A6A';g.beginPath();g.arc(fx+v*50+x,37+fy+y,2.6,0,T);g.fill()}
  if(o.moustache)shape(()=>{g.moveTo(mx,my-19);g.quadraticCurveTo(mx+20,my-31,mx+42,my-10);g.quadraticCurveTo(mx+20,my-7,mx,my-11);g.quadraticCurveTo(mx-20,my-7,mx-42,my-10);g.quadraticCurveTo(mx-20,my-31,mx,my-19)},o.moustache[0],o.moustache[1]);
  // hair front
  const cap=(low,ex)=>()=>{const q=(-109-.25*low)/.75;g.moveTo(-102,low);g.bezierCurveTo(-112,q,112,q,102,low);ex()};
  if(hair=='curly')curls(o.front,...hc,(o.seed||5)+7,1);
  if(hair=='crop')shape(()=>{g.moveTo(-101,-8);g.bezierCurveTo(-112,-70,-84,-112,-34,-118);g.quadraticCurveTo(-22,-140,8,-146);g.quadraticCurveTo(-2,-132,6,-120);g.quadraticCurveTo(30,-140,46,-134);g.quadraticCurveTo(38,-124,44,-114);g.bezierCurveTo(88,-104,110,-60,101,-8);for(const[a,b,x,y]of[[96,-34,84,-46],[70,-40,60,-34],[52,-56,38,-60],[26,-48,14,-42],[4,-60,-12,-62],[-24,-46,-38,-40],[-46,-56,-60,-54],[-76,-44,-84,-34],[-92,-30,-101,-8]])g.quadraticCurveTo(a,b,x,y);g.closePath()},hc[0],hc[1],()=>{strands(7,hc[2],2.6,t=>[[-74+t*146,-56],[-66+t*130,-86],[-26+t*66,-110]],.6);strands(6,hc[1],2.4,t=>[[-62+t*130,-52],[-54+t*118,-76],[-16+t*56,-100]],.8)});
  if(hair=='long'||hair=='bob')shape(cap(hair=='bob'?66:40,()=>{g.quadraticCurveTo(84,40,82,-30);g.quadraticCurveTo(30,-52,-20,-66);g.quadraticCurveTo(-60,-48,-82,-26);g.quadraticCurveTo(-84,40,-102,hair=='bob'?66:40);g.closePath()}),hc[0],hc[1],()=>strands(7,hc[2],3.4,t=>[[-10,-108],[-60+t*140,-90],[-96+t*192,-20]],.6));
  if(hair=='under'||hair=='bun'||hair=='puffs'||hair=='tall'||hair=='pony')shape(cap(-16,()=>{g.quadraticCurveTo(70,-60,0,-66);g.quadraticCurveTo(-70,-60,-102,-16);g.closePath()}),hc[0],hc[1],()=>strands(7,hc[2],3,t=>[[0,-112],[-60+t*120,-96],[-92+t*184,-34]],.6));
  if(hair=='spike')shape(()=>{g.moveTo(-100,-18);const P=[[-118,-60],[-88,-66],[-96,-112],[-58,-98],[-46,-140],[-14,-108],[14,-144],[34,-106],[72,-124],[70,-84],[112,-72],[100,-18]];P.forEach(p=>g.lineTo(...p));g.quadraticCurveTo(60,-60,0,-54);g.quadraticCurveTo(-60,-60,-100,-18)},hc[0],hc[1],()=>strands(6,hc[2],3,t=>[[-70+t*140,-60],[-60+t*124,-86]],.6));
  if(hair=='cap'){shape(cap(-30,()=>{g.quadraticCurveTo(0,-60,-102,-30);g.closePath()}),hc[0],hc[1],()=>strands(3,hc[1],2.5,t=>[[-60+t*120,-44],[-44+t*88,-92],[-6+t*12,-124]],.7));const q=fx>=0?1:-1;shape(()=>{g.moveTo(-q*62,-50);g.quadraticCurveTo(q*30,-70,q*100,-38);g.quadraticCurveTo(q*158,-28,q*150,-14);g.quadraticCurveTo(q*70,-26,-q*62,-30);g.closePath()},hc[2],hc[0]);shape(ell(0,-109,10,6),hc[2],hc[0])}
  if(hair=='beanie'){shape(cap(-34,()=>{g.quadraticCurveTo(0,-62,-102,-34);g.closePath()}),hc[0],hc[1],()=>strands(9,hc[1],2.5,t=>[[-84+t*168,-40],[-70+t*140,-90],[-10+t*20,-130]],.7));shape(()=>{g.moveTo(-106,-28);g.quadraticCurveTo(0,-70,106,-28);g.lineTo(103,-50);g.quadraticCurveTo(0,-92,-103,-50);g.closePath()},hc[2],hc[0],null)}
  if(o.hat){g.save();o.hat(g,{shape,line,ell,blur,lw,fx});g.restore()}
 });
 if(part=='arms'||(!part&&o.armsFront))arms();
 if((!part||part=='arms')&&o.over)o.over(g,{shape,line,blur,hand,pill});
 return{c,w:W/100,h:H/100,cx:(-X0/W),cy:(-Y0/H)}
}
// a round cloud of curls; m=1 adds stray curls
export const curlHair=(hc,m=0)=>({hair:'curly',hc,
 back:[[-104,26,24],[104,26,24],[-112,-10,27],[112,-10,27],[-104,-48,30],[104,-48,30],[-82,-84,32],[82,-84,32],[-46,-108,33],[46,-108,33],[0,-116,34]].concat(m?[[-126,-34,17],[122,-62,16],[24,-148,15],[-62,-138,16]]:[]),
 front:[[-90,-50,20],[90,-50,20],[-70,-73,23],[72,-73,23],[-36,-86,25],[38,-87,25],[0,-82,26],[-54,-101,20],[56,-102,20],[18,-108,21],[-20,-110,20]]});
export const starPattern=g=>{const st=(x,y,r,a)=>{g.save();g.translate(x,y);g.rotate(a);g.beginPath();for(let i=0;i<10;i++){const R=i%2?r*.5:r;g[i?'lineTo':'moveTo'](Math.sin(i*Math.PI/5)*R,-Math.cos(i*Math.PI/5)*R)}g.closePath();g.fillStyle='#FFF7DA';g.fill();g.restore()};[[-60,136,9,.2],[-34,176,8,-.3],[-66,212,9,.5],[32,164,9,.1],[64,196,8,.4],[60,140,8,-.2],[28,220,9,.3],[-30,240,8,0]].forEach(a=>st(...a))};
