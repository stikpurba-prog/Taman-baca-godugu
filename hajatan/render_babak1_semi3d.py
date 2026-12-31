"""Render babak 1 SEMI-3D 'Demi Hajatan, Pohon Mangga Tetangga Ditebang' 1280x720.

Perintah Bos 2026-12-31: "Buat semi 3d". Diorama low-poly three.js ala
Cerita Harian Pak Hendra: rumah dua tetangga, pagar bambu, pohon mangga
detail bervolume, tenda hajatan, tungku, keranjang, tangga — semua punya
volume/kedalaman, kamera 3D mengelilingi/mengikuti tokoh, bayangan nyata.
Tokoh chibi bervolume memakai pakaian/rambut terkunci (Mbah Painem kebaya
ungu + rok batik cokelat + rambut abu; Pak Budi kemeja garis merah + celana
khaki + botak), sendi lengan/kaki beranimasi: jalan melangkah sungguhan,
gestur berganti per kalimat dikunci kata VO (timing kata-babak1.json).
Setiap ucapan = kejadian bergerak di layar pada kata itu. 22 potongan
kamera ala RISATO/Pak Hendra. Subtitle karaoke + musik lembut seperti v2.
Tanpa papan nama/teks selain subtitle. VO tempo tidak diubah.
Pakai: python render_babak1_semi3d.py sheet | video
"""
import io, json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).parent
W, Hh, FPS, DUR = 1280, 720, 25, 61.37
VO = ROOT / "vo-babak1-utuh-v2.mp3"
if not VO.exists():
    VO = pathlib.Path.home() / "workspace/naskah-hajatan-mangga/vo/vo-babak1-utuh-v2.mp3"
MUSIK = ROOT / "musik-lembut.mp3"
KATA_FILE = ROOT / "kata-babak1.json"
if not KATA_FILE.exists():
    KATA_FILE = pathlib.Path.home() / "workspace/naskah-hajatan-mangga/render/kata-babak1.json"

KOREKSI = {"Tagi": "Pagi", "direbohkan,": "dirobohkan,", "9.": "sembilan."}
def muat_baris():
    kata = json.loads(KATA_FILE.read_text(encoding="utf-8"))
    bersih = []
    for k in kata:
        k = dict(k, w=KOREKSI.get(k["w"], k["w"]))
        if k["w"].startswith("-") and bersih:
            bersih[-1]["w"] += k["w"]; bersih[-1]["e"] = k["e"]
        else:
            bersih.append(k)
    kalimat, kini = [], []
    for k in bersih:
        kini.append(k)
        if k["w"].endswith("."):
            kalimat.append(kini); kini = []
    if kini:
        kalimat.append(kini)
    baris = []
    for kal in kalimat:
        kini = []
        for k in kal:
            kini.append(k)
            if len(kini) >= 8 or (k["w"].endswith(",") and len(kini) >= 5):
                baris.append(kini); kini = []
        if kini:
            baris.append(kini)
    return baris

HTML = r"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>html,body{margin:0;overflow:hidden;background:#79d4f7}
#hangat{position:fixed;inset:0;background:#ffb703;opacity:0;pointer-events:none}
#sub{position:fixed;left:50%;transform:translateX(-50%);bottom:26px;max-width:1080px;
background:rgba(0,0,0,.45);border-radius:14px;padding:8px 26px;text-align:center;
font:800 34px "DejaVu Sans","Noto Sans",sans-serif;color:#fff;white-space:nowrap;
text-shadow:2px 2px 0 #000,-2px 2px 0 #000,2px -2px 0 #000,-2px -2px 0 #000}
#sub .nyala{color:#ffe600}</style></head><body>
<div id="hangat"></div><div id="sub" style="display:none"></div>
<script type="importmap">{"imports":{"three":"./three.module.js"}}</script>
<script type="module">
import * as THREE from 'three';
const BARIS = __BARIS__;
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(1280,720); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x79d4f7);
scene.fog = new THREE.Fog(0x9fd8f5, 26, 60);
const camera = new THREE.PerspectiveCamera(42, 1280/720, 0.1, 120);
scene.add(new THREE.HemisphereLight(0xffffff, 0x4d7a4a, 1.05));
const sunLight = new THREE.DirectionalLight(0xfff2d8, 2.4);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048,2048);
sunLight.shadow.camera.left=-16; sunLight.shadow.camera.right=16;
sunLight.shadow.camera.top=16; sunLight.shadow.camera.bottom=-16;
sunLight.shadow.camera.far=60; sunLight.shadow.bias=-0.0006;
scene.add(sunLight); scene.add(sunLight.target);

// ---------- util ----------
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ramp=(t,a,b)=>{const u=clamp((t-a)/(b-a));return u*u*(3-2*u);};
const lerp=(a,b,u)=>a+(b-a)*u;
const denyut=(t,a,b)=>(t>=a&&t<=b)?Math.sin(Math.PI*clamp((t-a)/(b-a))):0;
const dalam=(t,w)=>w.some(([a,b])=>t>=a&&t<b);
function kunci(t,titik){ // [[waktu,nilai],...] interpolasi halus
  if(t<=titik[0][0])return titik[0][1];
  for(let i=0;i<titik.length-1;i++){const [t0,v0]=titik[i],[t1,v1]=titik[i+1];
    if(t<=t1)return lerp(v0,v1,ramp(t,t0,t1));}
  return titik[titik.length-1][1];}
let seed=31; const rnd=()=>{seed=(seed*1103515245+12345)%2147483648;return seed/2147483648;};
const mat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.92,metalness:0,...o});
function mesh(geo,m,x=0,y=0,z=0,parent=scene){
  const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);
  o.castShadow=true;o.receiveShadow=true;parent.add(o);return o;}
const box=(w,h,d,m,x,y,z,p)=>mesh(new THREE.BoxGeometry(w,h,d),m,x,y,z,p);
const cyl=(rt,rb,h,m,x,y,z,p,seg=14)=>mesh(new THREE.CylinderGeometry(rt,rb,h,seg),m,x,y,z,p);
const sph=(r,m,x,y,z,p)=>mesh(new THREE.SphereGeometry(r,18,14),m,x,y,z,p);
const ico=(r,m,x,y,z,p)=>mesh(new THREE.IcosahedronGeometry(r,1),m,x,y,z,p);
function tube(p1,p2,r,m,parent=scene){
  const a=new THREE.Vector3(...p1),b=new THREE.Vector3(...p2);
  const d=b.clone().sub(a),len=d.length();
  const o=mesh(new THREE.CylinderGeometry(r*0.72,r,len,10),m,0,0,0,parent);
  o.position.copy(a).add(b).multiplyScalar(0.5);
  o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());
  return o;}
function prisma(w,h,d,m,x,y,z,p){ // atap pelana: segitiga di x-y, memanjang z
  const hw=w/2,hd=d/2;
  const v=[[-hw,0,-hd],[hw,0,-hd],[0,h,-hd],[-hw,0,hd],[hw,0,hd],[0,h,hd]];
  const f=[[0,2,1],[3,4,5],[0,3,5,2],[1,2,5,4],[0,1,4,3]];
  const pos=[];
  for(const q of f){const idx=q.length===3?[0,1,2]:[0,1,2,0,2,3];
    for(const i of idx)pos.push(...v[q[i]]);}
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
  const uv=[];for(let i=0;i<pos.length;i+=3)uv.push((pos[i]+hw)/2.2,(pos[i+2]+hd)/2.2);
  g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
  g.computeVertexNormals();
  return mesh(g,m,x,y,z,p);}
function tekstur(gambar,w=256,h=256,ulang=[1,1]){
  const c=document.createElement('canvas');c.width=w;c.height=h;
  gambar(c.getContext('2d'),w,h);
  const t=new THREE.CanvasTexture(c);
  t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...ulang);
  t.colorSpace=THREE.SRGBColorSpace;return t;}
const texPaving=tekstur((g,w,h)=>{g.fillStyle='#e8d9b0';g.fillRect(0,0,w,h);
  g.strokeStyle='#c3ab7c';g.lineWidth=5;
  for(let i=0;i<=4;i++){g.beginPath();g.moveTo(i*w/4,0);g.lineTo(i*w/4,h);g.stroke();
    g.beginPath();g.moveTo(0,i*h/4);g.lineTo(w,i*h/4);g.stroke();}
  g.fillStyle='rgba(160,130,80,.18)';
  for(let i=0;i<160;i++)g.fillRect(rnd()*w,rnd()*h,4,3);},256,256,[7,7]);
const texRumput=tekstur((g,w,h)=>{g.fillStyle='#58b368';g.fillRect(0,0,w,h);
  for(let i=0;i<900;i++){g.strokeStyle=['#2e9e4f','#7cc46a','#46a35a'][i%3];
    g.lineWidth=2;const x=rnd()*w,y=rnd()*h;
    g.beginPath();g.moveTo(x,y);g.lineTo(x+3-rnd()*6,y-7-rnd()*6);g.stroke();}},256,256,[8,8]);
const texKulit=tekstur((g,w,h)=>{g.fillStyle='#6b4426';g.fillRect(0,0,w,h);
  for(let i=0;i<46;i++){g.strokeStyle=i%2?'#4e331f':'#845632';g.lineWidth=3+rnd()*5;
    const x=rnd()*w;g.beginPath();g.moveTo(x,0);
    g.bezierCurveTo(x+14-rnd()*28,h*.33,x+14-rnd()*28,h*.66,x+10-rnd()*20,h);g.stroke();}},256,256,[2,2]);
const texGaris=tekstur((g,w,h)=>{for(let y=0;y<h;y+=32){g.fillStyle='#d8553f';
  g.fillRect(0,y,w,19);g.fillStyle='#f6e7c8';g.fillRect(0,y+19,w,13);}},128,128,[2,2]);
const texBatik=tekstur((g,w,h)=>{g.fillStyle='#73502f';g.fillRect(0,0,w,h);
  g.fillStyle='#a9743f';for(let y=16;y<h;y+=42)for(let x=16;x<w;x+=42){
    g.beginPath();g.arc(x+((y/42)%2)*21,y,8,0,7);g.fill();}
  g.strokeStyle='#4e331f';g.lineWidth=3;
  for(let y=0;y<h;y+=42){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke();}},256,256,[3,2]);
const texTenda=tekstur((g,w,h)=>{for(let x=0;x<w;x+=64){g.fillStyle='#c0392b';
  g.fillRect(x,0,32,h);g.fillStyle='#f6ead2';g.fillRect(x+32,0,32,h);}},256,128,[3,1]);
const texAnyam=tekstur((g,w,h)=>{g.fillStyle='#b07a3f';g.fillRect(0,0,w,h);
  g.strokeStyle='#7c4a26';g.lineWidth=6;
  for(let y=0;y<h;y+=32){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke();}
  for(let x=0;x<w;x+=32){g.beginPath();g.moveTo(x,0);g.lineTo(x,h);g.stroke();}},128,128,[4,2]);
function texAtap(warna,garis){return tekstur((g,w,h)=>{g.fillStyle=warna;
  g.fillRect(0,0,w,h);g.strokeStyle=garis;g.lineWidth=4;
  for(let y=0;y<h;y+=26){g.beginPath();g.moveTo(0,y);g.lineTo(w,y);g.stroke();}
  for(let x=0;x<w;x+=34){g.beginPath();g.moveTo(x,0);g.lineTo(x,h);g.stroke();}},256,256,[4,3]);}

// ---------- tanah & latar ----------
const tanah=mesh(new THREE.PlaneGeometry(70,44),mat(0xffffff,{map:texRumput}),0,-0.02,-4);
tanah.rotation.x=-Math.PI/2;tanah.castShadow=false;
const paving=mesh(new THREE.PlaneGeometry(13.5,17),mat(0xffffff,{map:texPaving}),6.9,0.0,1.6);
paving.rotation.x=-Math.PI/2;paving.castShadow=false;
const jalan=mesh(new THREE.PlaneGeometry(2.0,13),mat(0xe6d7ae),-3.4,0.005,1.2);
jalan.rotation.x=-Math.PI/2;jalan.castShadow=false;
for(let i=0;i<6;i++){const s=cyl(0.42,0.46,0.07,mat(0xcbb98f),-3.4,0.035,4.6-i*1.55);s.scale.z=0.72;}
// bukit + pohon jauh
for(const [x,z,r,c] of [[-15,-17,8,0x7cc46a],[2,-20,10,0x69b45e],[16,-17,8,0x7cc46a]]){
  const b=sph(r,mat(c,{flatShading:true}),x,-r*0.55,z);b.castShadow=false;}
for(let i=0;i<14;i++){const x=-17+i*2.7+rnd()*1.4,z=-11.5-rnd()*3;
  cyl(0.09,0.13,1.1,mat(0x6b4426),x,0.55,z);
  ico(0.85+rnd()*0.5,mat([0x25934a,0x2fa653,0x1e7a3c][i%3],{flatShading:true}),x,1.75,z);}
const matahari=new THREE.Group();scene.add(matahari);
const sunBall=sph(1.15,mat(0xffd93b,{emissive:0xffc400,emissiveIntensity:.85}),0,0,0,matahari);
sunBall.castShadow=false;
const awan=new THREE.Group();scene.add(awan);
for(const [cx,cy,cz,s] of [[-11,8.6,-14,1.15],[9,9.6,-16,0.95],[1,10.6,-18,0.8]]){
  const g=new THREE.Group();g.position.set(cx,cy,cz);awan.add(g);
  for(const [dx,dy,r] of [[-1.1,0,0.85],[0,0.35,1.2],[1.15,0,0.9],[0,-0.25,1.0]]){
    const o=sph(r*s,mat(0xffffff,{flatShading:true}),dx*s,dy*s,0,g);o.castShadow=false;}}
// semak, bunga, rumput tuft
for(const [x,z] of [[-8.9,-1.6],[-4.3,-2.4],[3.1,-2.9],[9.3,-2.2],[-9.4,2.8],[10.2,4.6]])
  ico(0.55,mat(0x2e9e4f,{flatShading:true}),x,0.42,z);
for(let i=0;i<46;i++){const x=-10+rnd()*8.6,z=-2.6+rnd()*8.4;
  if(Math.abs(x+3.4)<1.2)continue;
  const t=mesh(new THREE.ConeGeometry(0.13,0.34,6),mat(0x2e9e4f,{flatShading:true}),x,0.17,z);
  t.rotation.z=(rnd()-.5)*.5;}
for(let i=0;i<20;i++){const x=-9.6+rnd()*8,z=-2+rnd()*7.6;
  if(Math.abs(x+3.4)<1.2)continue;
  sph(0.075,mat([0xef6aa5,0xffd23f,0xffffff][i%3]),x,0.2,z);
  cyl(0.02,0.02,0.2,mat(0x2e9e4f),x,0.1,z);}

// ---------- rumah ----------
function rumah(x,z,warnaAtap,garisAtap){
  const g=new THREE.Group();g.position.set(x,0,z);scene.add(g);
  box(6.4,0.28,5.4,mat(0xd8cdb4),0,0.14,0.4,g);                    // teras
  box(5.6,2.9,4.2,mat(0xf3ead8),0,1.72,-0.5,g);                    // dinding
  box(5.9,0.22,4.5,mat(0x8a5a34),0,3.24,-0.5,g);                   // lisplang
  const atap=prisma(6.6,1.85,5.3,mat(0xffffff,{map:texAtap(warnaAtap,garisAtap)}),0,3.32,-0.5,g);
  atap.rotation.y=Math.PI/2; // pelana memanjang x
  for(const px of [-2.75,2.75])box(0.24,2.9,0.24,mat(0x8a5a34),px,1.72,1.95,g);
  // jendela
  for(const wx of [-1.85,1.85]){
    box(1.15,1.3,0.1,mat(0x7c4a26),wx,1.95,1.63,g);
    box(0.95,1.1,0.12,mat(0x2b4a67,{roughness:.25}),wx,1.95,1.64,g);
    box(0.08,1.1,0.14,mat(0x7c4a26),wx,1.95,1.65,g);
    box(0.95,0.08,0.14,mat(0x7c4a26),wx,1.95,1.65,g);
    box(1.3,0.12,0.24,mat(0x8a5a34),wx,1.24,1.66,g);}
  // pintu berengsel
  box(1.06,2.16,0.12,mat(0x2e2018),0,1.36,1.62,g);
  const engsel=new THREE.Group();engsel.position.set(-0.5,0.28,1.7);g.add(engsel);
  const daun=box(1.0,2.12,0.09,mat(0x7c4a26),0.5,1.06,0,engsel);
  box(0.72,0.78,0.05,mat(0x96633a),0.5,1.52,0.06,engsel);
  box(0.72,0.86,0.05,mat(0x96633a),0.5,0.55,0.06,engsel);
  sph(0.07,mat(0xf2c14e),0.86,1.02,0.09,engsel);
  // pot tanaman
  for(const px of [-2.45,2.45]){
    cyl(0.3,0.22,0.44,mat(0xb56545),px,0.5,2.15,g);
    ico(0.42,mat(0x2e9e4f,{flatShading:true}),px,0.98,2.15,g);
    sph(0.07,mat(0xef6aa5),px+0.24,1.12,2.42,g);
    sph(0.06,mat(0xffd23f),px-0.26,1.04,2.4,g);}
  return {g,engsel};
}
const rumahMbah=rumah(-6.9,-4.6,'#14535e','#0d3d45');
const rumahBudi=rumah(6.1,-4.9,'#9c4a2f','#74341f');
rumahBudi.engsel.rotation.y=-0.12;
// meja + kursi hijau di teras Budi
box(1.5,0.1,0.7,mat(0x8a5a34),8.7,0.78,-2.2);
for(const dx of [-0.62,0.62])box(0.1,0.74,0.6,mat(0x7c4a26),8.7+dx,0.4,-2.2);
function kursi(x,z,ry=0,parent=scene){
  const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;parent.add(g);
  box(0.52,0.08,0.5,mat(0x35a06b),0,0.48,0,g);
  box(0.52,0.62,0.08,mat(0x2e7d5b),0,0.86,-0.23,g);
  for(const dx of [-0.21,0.21])for(const dz of [-0.2,0.2])
    box(0.07,0.48,0.07,mat(0x256b4c),dx,0.24,dz,g);
  return g;}
kursi(7.75,-2.2,0.5);kursi(9.65,-2.2,-0.5);

// ---------- pohon mangga detail bervolume ----------
const POHON_X=-0.9,POHON_Z=-1.3;
const pohon=new THREE.Group();pohon.position.set(POHON_X,0,POHON_Z);scene.add(pohon);
{ // akar menyebar
  for(let i=0;i<7;i++){const a=i/7*Math.PI*2+0.3;
    tube([Math.cos(a)*0.22,0.34,Math.sin(a)*0.22],[Math.cos(a)*1.05,0.02,Math.sin(a)*1.05],
      0.13,mat(0x5d3a20),pohon);}
  const batang=cyl(0.34,0.58,2.9,mat(0xffffff,{map:texKulit}),0,1.45,0,pohon,16);
  batang.rotation.z=0.03;
  for(const [x,y,z,r] of [[0.34,1.5,0.3,0.13],[-0.3,2.05,0.34,0.1],[0.1,0.9,0.52,0.11]]){
    const m=sph(r,mat(0x4e331f),x,y,z,pohon);m.scale.z=0.55;}
  // cabang bertingkat
  const cabang=[[[0,2.7,0],[-1.7,3.9,0.3],0.21],[[0,2.85,0],[1.8,4.0,-0.2],0.2],
    [[0,2.9,0],[0.35,4.7,-0.4],0.18],[[-0.1,2.45,0.1],[-2.15,3.15,0.7],0.15],
    [[0.1,2.5,-0.1],[2.25,3.25,0.5],0.15],[[0,2.8,0.15],[-0.9,4.35,0.9],0.13],
    [[0,2.8,-0.15],[1.05,4.4,-0.95],0.13]];
  for(const [a,b,r] of cabang)tube(a,b,r,mat(0xffffff,{map:texKulit}),pohon);
  const ranting=[[[-1.7,3.9,0.3],[-2.5,4.5,0.7]],[[-1.7,3.9,0.3],[-2.2,3.6,1.1]],
    [[1.8,4.0,-0.2],[2.6,4.6,0.2]],[[1.8,4.0,-0.2],[2.5,3.7,0.6]],
    [[0.35,4.7,-0.4],[-0.3,5.5,-0.7]],[[0.35,4.7,-0.4],[1.1,5.45,-0.2]],
    [[-2.15,3.15,0.7],[-2.9,3.5,1.1]],[[2.25,3.25,0.5],[3.0,3.6,0.9]]];
  for(const [a,b] of ranting)tube(a,b,0.07,mat(0x5d3a20),pohon);
}
const kanopi=new THREE.Group();pohon.add(kanopi);
const pusatKanopi=[[0,4.55,0,1.85],[-1.65,4.05,0.35,1.35],[1.7,4.1,-0.15,1.4],
  [-2.35,3.35,0.65,1.0],[2.4,3.4,0.45,1.02],[0,3.75,0.75,1.25],[0.2,4.1,-1.0,1.2]];
const hijau=[0x1e7a3c,0x25934a,0x2fa653,0x35b45c];
for(const [x,y,z,r] of pusatKanopi){
  const o=ico(r,mat(hijau[Math.floor(rnd()*3)],{flatShading:true}),x,y,z,kanopi);
  o.scale.y=0.82;o.rotation.set(rnd()*3,rnd()*3,rnd()*3);}
// ratusan helai daun mangga memanjang di permukaan kanopi
const daunGeo=new THREE.SphereGeometry(0.16,6,5);
for(let i=0;i<240;i++){
  const [cx,cy,cz,cr]=pusatKanopi[Math.floor(rnd()*pusatKanopi.length)];
  const th=rnd()*Math.PI*2,ph=Math.acos(2*rnd()-1);
  const x=cx+Math.sin(ph)*Math.cos(th)*cr*0.98;
  const y=cy+Math.cos(ph)*cr*0.8;
  const z=cz+Math.sin(ph)*Math.sin(th)*cr*0.98;
  const d=mesh(daunGeo,mat(hijau[Math.floor(rnd()*4)],{flatShading:true}),x,y,z,kanopi);
  d.scale.set(0.32,1.5+rnd()*0.8,0.14);
  d.rotation.set(rnd()*3,rnd()*3,rnd()*3);d.castShadow=false;}
// buah bertangkai bergelantungan
const buahPohon=new THREE.Group();kanopi.add(buahPohon);
const warnaBuah=[0xffb703,0xffd23f,0x8ac926,0xfb8500];
for(let i=0;i<30;i++){
  const [cx,cy,cz,cr]=pusatKanopi[Math.floor(rnd()*pusatKanopi.length)];
  const th=rnd()*Math.PI*2;
  const x=cx+Math.cos(th)*cr*0.92,y=cy-cr*0.62-rnd()*0.35,z=cz+Math.sin(th)*cr*0.92;
  cyl(0.022,0.022,0.3,mat(0x5d3a20),x,y+0.3,z,buahPohon,6);
  const b=sph(0.17,mat(warnaBuah[i%4],{roughness:.55}),x,y,z,buahPohon);
  b.scale.set(0.88,1.18,0.88);b.rotation.z=(rnd()-.5)*.4;
  sph(0.035,mat(0x8a5a34),x+0.04,y-0.19,z,buahPohon);}
// tunggul + batang roboh
const roboh=new THREE.Group();scene.add(roboh);
{
  cyl(0.42,0.56,0.78,mat(0xffffff,{map:texKulit}),POHON_X,0.39,POHON_Z,roboh,16);
  const atas=cyl(0.43,0.43,0.06,mat(0xe8cf9e),POHON_X,0.8,POHON_Z,roboh,16);
  for(const r of [0.3,0.18,0.08]){
    const ring=mesh(new THREE.TorusGeometry(r,0.018,6,24),mat(0xc99a5b),POHON_X,0.84,POHON_Z,roboh);
    ring.rotation.x=Math.PI/2;ring.castShadow=false;}
  for(let i=0;i<5;i++){const a=i/5*Math.PI*2;
    tube([POHON_X+Math.cos(a)*0.2,0.3,POHON_Z+Math.sin(a)*0.2],
         [POHON_X+Math.cos(a)*0.95,0.02,POHON_Z+Math.sin(a)*0.95],0.11,mat(0x5d3a20),roboh);}
  const log=cyl(0.34,0.44,4.6,mat(0xffffff,{map:texKulit}),0,0,0,roboh,14);
  log.position.set(POHON_X+2.6,0.4,POHON_Z+0.55);
  log.rotation.z=Math.PI/2;log.rotation.y=-0.16;
  const ujung=cyl(0.35,0.35,0.07,mat(0xe8cf9e),POHON_X+4.88,0.4,POHON_Z+0.18,roboh,14);
  ujung.rotation.z=Math.PI/2;ujung.rotation.y=-0.16;
  tube([POHON_X+1.6,0.55,POHON_Z+0.5],[POHON_X+2.1,1.35,POHON_Z+0.9],0.1,mat(0x5d3a20),roboh);
  tube([POHON_X+3.2,0.55,POHON_Z+0.35],[POHON_X+3.9,1.25,POHON_Z+0.75],0.09,mat(0x5d3a20),roboh);
  for(const [x,z,r] of [[1.5,0.9,0.85],[2.7,0.35,0.95],[3.9,0.85,0.8],[2.1,1.5,0.7]]){
    const o=ico(r,mat(0x25934a,{flatShading:true}),POHON_X+x,0.5,POHON_Z+z,roboh);
    o.scale.y=0.55;}
  for(let i=0;i<9;i++){
    const b=sph(0.15,mat(warnaBuah[i%4]),POHON_X+0.9+rnd()*3.8,0.16,POHON_Z+0.9+rnd()*1.1,roboh);
    b.scale.y=1.15;}
}

// ---------- pagar bambu batas ----------
const tiangPagar=[];
const pagar=new THREE.Group();scene.add(pagar);
for(let i=0;i<11;i++){
  const z=-3.4+i*0.74,h=1.14;
  const pivot=new THREE.Group();pivot.position.set(1.65,0,z);pagar.add(pivot);
  const t=cyl(0.042,0.05,h,mat(0xd9b45c),0,h/2,0,pivot,10);
  for(const fy of [0.3,0.55,0.8])
    cyl(0.054,0.054,0.06,mat(0xb28c3a),0,h*fy,0,pivot,10);
  const ujung=mesh(new THREE.ConeGeometry(0.042,0.13,10),mat(0xeed488),0,h+0.06,0,pivot);
  tiangPagar.push(pivot);}
const relPagar=[];
for(const fy of [0.42,0.92]){
  const r=tube([1.65,fy,-3.4],[1.65,fy,4.0],0.038,mat(0xa98a3f),pagar);
  relPagar.push(r);}

// ---------- tenda hajatan ----------
const tenda=new THREE.Group();tenda.position.set(6.3,0,0.6);tenda.rotation.y=-0.06;scene.add(tenda);
{
  for(const dx of [-2.5,2.5])for(const dz of [-1.7,1.7])
    cyl(0.06,0.06,2.5,mat(0x8a5a34),dx,1.25,dz,tenda,10);
  const atap=prisma(4.1,1.25,5.9,mat(0xffffff,{map:texTenda}),0,2.5,0,tenda);
  atap.rotation.y=Math.PI/2;
  box(5.9,0.34,0.08,mat(0xc0392b),0,2.34,2.02,tenda);
  for(let i=0;i<11;i++){const x=-2.65+i*0.53;
    const s=sph(0.17,mat(0xc0392b),x,2.18,2.02,tenda);s.scale.y=0.72;}
  const warnaUmbul=[0xffd23f,0x35a06b,0xef6aa5,0x5ec8f2];
  for(let i=0;i<10;i++){const x=-2.4+i*0.53;
    const tri=mesh(new THREE.ConeGeometry(0.17,0.42,3),mat(warnaUmbul[i%4],{flatShading:true}),
      x,1.92,2.05,tenda);
    tri.rotation.x=Math.PI;tri.scale.z=0.25;}
  box(3.6,0.12,1.0,mat(0xf6ead2),0,0.92,-0.7,tenda);           // meja prasmanan
  box(3.6,0.78,0.9,mat(0xc0392b),0,0.48,-0.7,tenda);
  for(let i=0;i<5;i++){cyl(0.3,0.34,0.22,mat(0xb8c4cc,{roughness:.4}),-1.4+i*0.7,1.09,-0.7,tenda,14);
    sph(0.09,mat(0x3a2a20),-1.4+i*0.7,1.25,-0.7,tenda);}
  kursi(-1.7,1.15,0,tenda);kursi(-0.55,1.15,0,tenda);
  kursi(0.6,1.15,0,tenda);kursi(1.75,1.15,0,tenda);
}
const kursiBawa=kursi(0,0,0);

// ---------- tungku ----------
const tungkuList=[];
function buatTungku(x,z){
  const g=new THREE.Group();g.position.set(x,0,z);scene.add(g);
  cyl(0.34,0.44,0.62,mat(0xb56545),0,0.31,0,g,14);
  const mulut=cyl(0.2,0.2,0.06,mat(0x3a2a20),0,0.24,0.4,g,14);
  mulut.rotation.x=Math.PI/2;
  const api=mesh(new THREE.ConeGeometry(0.15,0.34,8),
    mat(0xfb8500,{emissive:0xff6d00,emissiveIntensity:1.4,flatShading:true}),0,0.26,0.42,g);
  cyl(0.4,0.36,0.3,mat(0x74879a,{roughness:.45}),0,0.78,0,g,16);
  cyl(0.42,0.42,0.07,mat(0xaebfd0,{roughness:.4}),0,0.96,0,g,16);
  sph(0.07,mat(0x3a2a20),0,1.05,0,g);
  const uap=[];
  for(let i=0;i<4;i++){
    const u=sph(0.13,mat(0xffffff,{transparent:true,opacity:.55}),0,1.2,0,g);
    u.castShadow=false;uap.push(u);}
  tungkuList.push({g,api,uap,x,z});
  return g;}
for(let i=0;i<4;i++)buatTungku(3.55+i*1.28,3.55);

// ---------- keranjang ----------
function buatKeranjang(){
  const g=new THREE.Group();scene.add(g);
  cyl(0.42,0.32,0.42,mat(0xffffff,{map:texAnyam}),0,0.21,0,g,16);
  const bibir=mesh(new THREE.TorusGeometry(0.42,0.045,8,24),mat(0x7c4a26),0,0.43,0,g);
  bibir.rotation.x=Math.PI/2;
  const isi=new THREE.Group();g.add(isi);
  for(const [dx,dz,dy] of [[-0.2,-0.1,0.46],[0.05,-0.18,0.52],[0.24,0.05,0.46],
                           [-0.08,0.16,0.5],[0.16,-0.02,0.58],[-0.22,0.12,0.44]]){
    const b=sph(0.16,mat(warnaBuah[Math.floor(rnd()*4)],{roughness:.55}),dx,dy,dz,isi);
    b.scale.y=1.15;}
  const gagang=mesh(new THREE.TorusGeometry(0.4,0.035,8,20,Math.PI),mat(0x7c4a26),0,0.43,0,g);
  return {g,isi};}
const keranjang=[buatKeranjang(),buatKeranjang(),buatKeranjang()];
const keranjangBawahPohon=buatKeranjang();
keranjangBawahPohon.g.position.set(POHON_X-0.95,0,POHON_Z+1.15);

// ---------- tangga & gergaji ----------
const tangga=new THREE.Group();scene.add(tangga);
{
  for(const dx of [-0.3,0.3])cyl(0.045,0.045,3.1,mat(0xa9743f),dx,1.55,0,tangga,10);
  for(let i=0;i<7;i++){const r=cyl(0.035,0.035,0.6,mat(0xc99a5b),0,0.35+i*0.42,0,tangga,8);
    r.rotation.z=Math.PI/2;}
}
const gergaji=new THREE.Group();scene.add(gergaji);
{
  const bilah=box(0.78,0.16,0.03,mat(0xc7d0d8,{roughness:.35}),0.28,0,0,gergaji);
  bilah.rotation.z=-0.06;
  for(let i=0;i<9;i++){const gigi=mesh(new THREE.ConeGeometry(0.035,0.07,4),
      mat(0x9fb0bc),-0.02+i*0.085,-0.11,0,gergaji);
    gigi.rotation.x=Math.PI;}
  box(0.2,0.26,0.07,mat(0x8a5a34),-0.22,0.02,0,gergaji);
  const lubang=mesh(new THREE.TorusGeometry(0.075,0.03,8,16),mat(0x5d3a20),-0.22,0.02,0.02,gergaji);
}

// ---------- partikel: daun jatuh, serbuk, debu ----------
const daunJatuh=[];
for(let i=0;i<26;i++){
  const d=mesh(new THREE.SphereGeometry(0.13,6,5),
    mat(i%3?0x35b45c:0xffd23f,{flatShading:true}),0,-5,0);
  d.scale.set(0.35,1.5,0.15);d.castShadow=false;daunJatuh.push(d);}
const serbuk=[];
for(let i=0;i<16;i++){
  const s=sph(0.035,mat(0xe8cf9e),0,-5,0);s.castShadow=false;serbuk.push(s);}
const debu=[];
for(let i=0;i<6;i++){
  const d=sph(0.55,mat(0xe8d9b0,{transparent:true,opacity:0}),0,0.3,0);
  d.scale.y=0.45;d.castShadow=false;debu.push(d);}
</script>
</body></html>
"""

# bagian kedua JS ditempel sebelum </script> penutup di bawah
JS2 = r"""
// ---------- tokoh chibi bervolume, pakaian terkunci ----------
function buatTokoh(o){
  const root=new THREE.Group();scene.add(root);
  const badan=new THREE.Group();root.add(badan);       // condong/bob
  const kulit=mat(0xf0b183),kulitGelap=mat(0xd99a68);
  // kaki: pinggul -> paha -> lutut -> betis -> sepatu
  function kaki(sisi){
    const pinggul=new THREE.Group();pinggul.position.set(0.15*sisi,0.8,0);badan.add(pinggul);
    const paha=cyl(0.105,0.09,0.4,o.celana?mat(o.celana):kulit,0,-0.2,0,pinggul,12);
    if(o.rok){const betisAwal=cyl(0.085,0.075,0.24,kulit,0,-0.5,0,pinggul,12);}
    const lutut=new THREE.Group();lutut.position.set(0,-0.4,0);pinggul.add(lutut);
    cyl(0.08,0.065,0.36,kulit,0,-0.18,0,lutut,12);
    const sepatu=box(0.17,0.1,0.32,mat(0xf5f2ea),0,-0.37,0.06,lutut);
    sepatu.geometry.translate(0,0,0);
    sph(0.085,mat(0xf5f2ea),0,-0.37,0.2,lutut).scale.set(1,0.6,1);
    return {pinggul,lutut};}
  const kakiR=kaki(-1),kakiL=kaki(1);
  if(o.rok){ // rok batik kerucut
    const rok=cyl(0.34,0.5,0.66,mat(0xffffff,{map:texBatik}),0,0.7,0,badan,18);
    const pinggang=mesh(new THREE.TorusGeometry(0.34,0.05,8,22),mat(0x4e331f),0,1.0,0,badan);
    pinggang.rotation.x=Math.PI/2;}
  else{ // celana pendek khaki
    cyl(0.37,0.39,0.34,mat(o.celana),0,0.88,0,badan,16);
    box(0.78,0.1,0.52,mat(0x7d7049),0,1.02,0,badan);}
  // torso
  const torsoMat=o.garis?mat(0xffffff,{map:texGaris}):mat(o.baju);
  const torso=cyl(0.3,0.38,0.62,torsoMat,0,1.28,0,badan,16);
  torso.scale.z=0.82;
  sph(0.31,torsoMat,0,1.56,0,badan).scale.set(1.08,0.62,0.85); // bahu
  if(o.kancing)for(let i=0;i<4;i++)sph(0.032,mat(0x4e331f),0,1.48-i*0.15,0.3,badan);
  // lengan: bahu -> lengan atas -> siku -> lengan bawah -> telapak berjari
  function lengan(sisi){
    const bahu=new THREE.Group();bahu.position.set(0.36*sisi,1.5,0);badan.add(bahu);
    sph(0.14,torsoMat,0,0.02,0,bahu);
    cyl(0.095,0.08,0.36,o.lenganPanjang?torsoMat:kulit,0,-0.18,0,bahu,12);
    const siku=new THREE.Group();siku.position.set(0,-0.36,0);bahu.add(siku);
    sph(0.085,o.lenganPanjang?torsoMat:kulit,0,0,0,siku);
    cyl(0.075,0.062,0.32,o.lenganPanjang?torsoMat:kulit,0,-0.16,0,siku,12);
    const telapak=sph(0.095,kulit,0,-0.36,0,siku);telapak.scale.set(0.9,1.15,0.55);
    for(let i=0;i<4;i++){
      const jari=cyl(0.02,0.017,0.11,kulit,-0.045+i*0.03,-0.47,0.01,siku,6);
      jari.rotation.x=0.25;}
    const jempol=cyl(0.021,0.018,0.1,kulit,0.085*sisi,-0.4,0.03,siku,6);
    jempol.rotation.z=-0.7*sisi;
    return {bahu,siku};}
  const lenganR=lengan(-1),lenganL=lengan(1);
  // kepala besar chibi
  const kepala=new THREE.Group();kepala.position.set(0,1.66,0);badan.add(kepala);
  cyl(0.11,0.13,0.18,kulit,0,0.02,0,kepala,12);
  const tengkorak=sph(0.37,kulit,0,0.34,0,kepala);tengkorak.scale.set(0.96,1.04,0.94);
  sph(0.09,kulit,-0.35,0.32,0,kepala);sph(0.09,kulit,0.35,0.32,0,kepala); // telinga
  const hidung=mesh(new THREE.ConeGeometry(0.055,0.14,10),kulitGelap,0,0.3,0.36,kepala);
  hidung.rotation.x=Math.PI/2.3;
  const mataR=sph(0.045,mat(0x241a16,{roughness:.3}),-0.14,0.42,0.33,kepala);
  const mataL=sph(0.045,mat(0x241a16,{roughness:.3}),0.14,0.42,0.33,kepala);
  mataR.scale.set(0.85,1.25,0.55);mataL.scale.set(0.85,1.25,0.55);
  sph(0.016,mat(0xffffff),-0.125,0.46,0.365,kepala);
  sph(0.016,mat(0xffffff),0.155,0.46,0.365,kepala);
  const alisR=box(0.15,0.035,0.03,mat(o.alis),-0.14,0.56,0.34,kepala);
  const alisL=box(0.15,0.035,0.03,mat(o.alis),0.14,0.56,0.34,kepala);
  const pipiR=sph(0.07,mat(0xf2a18a,{transparent:true,opacity:.65}),-0.22,0.24,0.3,kepala);
  const pipiL=sph(0.07,mat(0xf2a18a,{transparent:true,opacity:.65}),0.22,0.24,0.3,kepala);
  pipiR.scale.set(1,0.7,0.4);pipiL.scale.set(1,0.7,0.4);
  const mulut=mesh(new THREE.TorusGeometry(0.085,0.022,8,18,Math.PI),
    mat(0x8a4630),0,0.17,0.335,kepala);
  if(o.rambut==='abu'){ // rambut abu panjang + sanggul samping
    const atas=sph(0.39,mat(0xb9bcc2,{flatShading:true}),0,0.44,-0.05,kepala);
    atas.scale.set(1.0,0.92,0.98);
    for(const s of [-1,1]){
      const sisiRambut=sph(0.2,mat(0xa9adb5,{flatShading:true}),0.33*s,0.12,-0.04,kepala);
      sisiRambut.scale.set(0.55,1.7,0.8);}
    const belakang=sph(0.34,mat(0xa9adb5,{flatShading:true}),0,0.08,-0.2,kepala);
    belakang.scale.set(1.0,1.45,0.62);
    sph(0.16,mat(0xc6c9cf,{flatShading:true}),0.3,0.62,-0.18,kepala); // sanggul
    // wajah dibuka lagi: geser massa rambut ke belakang atas
    atas.position.z=-0.11;atas.position.y=0.5;}
  else{ // botak, rambut hitam di sisi + belakang
    for(const s of [-1,1]){
      const sisiRambut=sph(0.17,mat(0x2a2422,{flatShading:true}),0.32*s,0.42,-0.08,kepala);
      sisiRambut.scale.set(0.5,1.05,0.95);}
    const belakang=sph(0.35,mat(0x2a2422,{flatShading:true}),0,0.42,-0.17,kepala);
    belakang.scale.set(0.98,0.95,0.6);}
  root.scale.setScalar(o.skala);
  return {root,badan,kepala,lenganR,lenganL,kakiR,kakiL,
          mataR,mataL,alisR,alisL,mulut,skala:o.skala};
}
const mbah=buatTokoh({baju:0x8a5fc0,rok:true,lenganPanjang:true,kancing:true,
  rambut:'abu',alis:0x8a8d94,skala:0.92});
const budi=buatTokoh({garis:true,celana:0xa99a6b,lenganPanjang:false,
  rambut:'botak',alis:0x2a2422,skala:1.0});

// pose lengan: [bahuR.x, bahuR.z-keluar, sikuR.x, bahuL.x, bahuL.z-keluar, sikuL.x, condong, kepala.x, kepala.y]
const POSE={
  bawah:      [0.08,0.14,-0.25, 0.08,0.14,-0.25, 0.03,0.05,0],
  tunjuk:     [-1.45,0.25,-0.08, 0.1,0.3,-0.9, 0.1,-0.05,0.25],
  pinggang:   [0.15,0.85,-1.55, 0.15,0.85,-1.55, 0.04,0,0],
  tutupMulut: [-0.75,0.25,-2.15, -0.75,0.25,-2.15, 0.08,0.12,0],
  tanganAtas: [-2.75,0.45,-0.25, -2.75,0.45,-0.25, -0.05,-0.28,0],
  ukur:       [-0.55,1.35,-0.15, -0.55,1.35,-0.15, 0.06,0.1,0.4],
  raih:       [-2.5,0.3,-0.35, 0.1,0.25,-0.7, 0.1,-0.32,0.2],
  hitung:     [-0.95,0.35,-0.75, 0.15,0.4,-1.1, 0.1,0.3,0.15],
  dada:       [-0.55,0.3,-1.95, 0.1,0.25,-0.6, 0.1,0.18,0.1],
  sentuh:     [-0.95,0.3,-0.35, 0.12,0.2,-0.4, 0.52,0.35,0.1],
  gergaji:    [-1.05,0.2,-0.55, -1.05,0.35,-0.75, 0.22,0.15,-0.3],
  bawa:       [-0.35,0.4,-0.85, -0.35,0.4,-0.85, 0.1,0.08,0],
  dorong:     [-1.35,0.15,-0.25, -1.35,0.15,-0.25, 0.34,0.12,0],
  lap:        [-2.35,0.55,-1.9, 0.1,0.2,-0.4, 0.08,0.2,0.2],
  angkatBahu: [-0.5,1.05,-0.55, -0.5,1.05,-0.55, 0.02,-0.05,0.15],
  garuk:      [-2.5,0.75,-2.25, 0.15,0.75,-1.4, 0.08,0.22,0.3],
  genggam:    [-0.45,0.25,-1.15, -0.45,0.25,-1.15, 0.14,0.3,0],
  pegangTangga:[-2.2,0.35,-0.5, -1.25,0.3,-0.6, 0.06,-0.3,0],
  tunjukTenda:[-1.5,0.3,-0.1, 0.1,0.2,-0.5, 0.05,-0.08,0.45],
};
const LINI_MBAH=[[0,'tunjuk'],[6.0,'pinggang'],[10.8,'bawah'],[14.78,'tutupMulut'],
  [16.76,'pinggang'],[18.78,'tunjuk'],[22.08,'tanganAtas'],[24.26,'ukur'],
  [28.44,'ukur'],[30.0,'raih'],[32.86,'hitung'],[34.44,'bawa'],[40.38,'tunjuk'],
  [43.68,'dada'],[45.34,'tunjuk'],[47.95,'bawah'],[54.8,'bawah'],[58.74,'sentuh']];
const LINI_BUDI=[[0,'bawa'],[3.3,'gergaji'],[5.95,'bawa'],[8.3,'tunjukTenda'],
  [10.8,'bawa'],[14.78,'dorong'],[16.76,'bawa'],[18.4,'lap'],[18.78,'gergaji'],
  [22.54,'tanganAtas'],[24.2,'bawah'],[40.3,'bawa'],[43.68,'garuk'],[45.34,'dada'],
  [46.52,'angkatBahu'],[48.94,'pegangTangga'],[54.8,'genggam']];
function poseLini(t,lini){
  let kini=lini[0][1];
  for(let i=0;i<lini.length;i++){
    if(t>=lini[i][0]){kini=lini[i][1];
      if(i+1<lini.length&&lini[i+1][0]-0.4<=t&&t<lini[i+1][0]){
        const u=ramp(t,lini[i+1][0]-0.4,lini[i+1][0]);
        return POSE[kini].map((v,j)=>lerp(v,POSE[lini[i+1][1]][j],u));}}}
  return POSE[kini];}
// ekspresi: [sudut alis, bukaan mata, mulut putar z, mulut skala y]
const EKSPRESI={netral:[0,1,Math.PI,0.55],senyum:[0.12,0.72,Math.PI,0.8],
  sedih:[-0.5,0.8,0,0.75],marah:[0.55,0.78,0,0.6],kaget:[-0.15,1.3,Math.PI,1.5],
  bicara:[0.05,0.95,Math.PI,1.25]};
function ekspresi(t,siapa){
  if(siapa==='mbah'){
    if(t<5.95)return EKSPRESI.marah;
    if(dalam(t,[[14.78,16.7],[22.08,24.2]]))return EKSPRESI.kaget;
    if(t>=24.2&&t<40.3)return EKSPRESI.senyum;
    if(t>=40.3&&t<48.9)return EKSPRESI.marah;
    if(t>=54.8)return EKSPRESI.sedih;
    return EKSPRESI.netral;}
  if(t>=46.52&&t<48.1)return EKSPRESI.bicara;
  return EKSPRESI.sedih;}
// posisi tokoh: [waktu,x,z,hadap ry] — lompatan di batas potongan kamera
const JALUR_MBAH=[[0,-2.7,1.05,1.15],[10.75,-2.7,1.05,1.15],[13.2,-5.6,-2.1,-0.5],
  [14.69,-5.6,-2.1,-0.5],[14.7,-2.55,0.75,1.2],[24.19,-2.55,0.75,1.2],
  [24.2,-2.25,0.45,0.75],[29.95,-1.95,0.25,0.95],[34.34,-2.0,0.95,0.35],
  [36.6,-5.6,-2.1,-0.5],[37.04,-5.6,-2.1,-0.5],[37.05,-1.7,1.05,1.45],
  [39.8,3.5,1.7,1.15],[40.29,3.5,1.7,1.15],[40.3,-2.7,1.05,1.15],
  [48.89,-2.7,1.05,0.5],[51.5,-5.6,-2.1,-0.5],[54.79,-5.6,-2.1,-0.5],
  [54.8,-3.5,0.7,1.3],[58.6,-1.8,0.2,1.35],[61.4,-1.8,0.2,1.2]];
const JALUR_BUDI=[[0,3.1,1.6,-1.45],[3.3,0.3,0.3,-1.5],[5.94,0.3,0.3,-1.5],
  [5.95,0.6,0.8,1.2],[8.3,4.55,2.1,0.55],[10.75,4.55,2.1,0.2],[12.5,2.7,2.4,-0.9],
  [14.7,0.9,1.25,1.55],[16.75,0.9,1.25,1.55],[16.76,1.4,2.6,1.35],
  [18.7,4.6,3.1,-0.7],[18.77,4.6,3.1,-0.7],[18.78,0.3,0.3,-1.5],
  [24.19,0.3,0.3,-1.5],[24.2,2.8,1.9,-1.1],[40.29,2.8,1.9,-1.1],
  [40.3,5.4,2.5,-1.45],[43.26,0.65,0.95,-1.15],[46.5,0.65,0.95,-0.45],
  [48.89,0.65,0.95,-0.45],[48.9,1.6,1.6,1.1],[51.84,4.35,-1.35,2.65],
  [54.79,4.35,-1.35,2.65],[54.8,3.0,1.85,-1.25],[61.4,3.0,1.85,-1.25]];
function jalur(t,j){
  const x=kunci(t,j.map(p=>[p[0],p[1]])),z=kunci(t,j.map(p=>[p[0],p[2]]));
  let ry=kunci(t,j.map(p=>[p[0],p[3]]));
  const x2=kunci(t+0.05,j.map(p=>[p[0],p[1]])),z2=kunci(t+0.05,j.map(p=>[p[0],p[2]]));
  const dx=x2-x,dz=z2-z,kecepatan=Math.hypot(dx,dz)/0.05;
  const jalan=kecepatan>0.45&&kecepatan<6;
  if(jalan)ry=Math.atan2(dx,dz);
  return {x,z,ry,jalan,kecepatan};}
function aturTokoh(tok,t,siapa,pos,pose){
  const p=[...pose];
  // osilasi kejadian dikunci kata
  if(siapa==='budi'&&dalam(t,[[3.3,5.95],[18.78,22.08]])){ // menggergaji
    const ayun=Math.sin(t*2*Math.PI*2.6)*0.34;
    p[0]+=ayun;p[2]+=ayun*0.5;p[3]+=ayun;p[5]+=ayun*0.5;p[6]+=ayun*0.16;}
  if(siapa==='mbah'&&dalam(t,[[30.0,32.86]])){ // memetik raih-turun
    const u=0.5+0.5*Math.sin(t*2*Math.PI*0.85);
    p[0]=lerp(-0.7,-2.5,u);p[2]=lerp(-1.5,-0.35,u);}
  if(siapa==='mbah')p[0]+=Math.sin(t*2*Math.PI*1.6)*0.09*denyut(t,4.54,5.95);
  if(siapa==='mbah')p[0]+=Math.sin(t*2*Math.PI*1.4)*0.08*denyut(t,32.86,34.0);
  if(siapa==='budi'&&dalam(t,[[46.52,47.95]])){ // shrug dialog
    const u=Math.sin(t*2*Math.PI*1.8)*0.13;p[1]+=u;p[4]+=u;p[7]-=u*0.5;}
  if(siapa==='budi'&&dalam(t,[[14.78,16.76]])) // mendorong pagar berdenyut
    p[6]+=Math.sin(t*2*Math.PI*1.1)*0.07;
  const langkah=pos.jalan?Math.sin(t*2*Math.PI*1.55):0;
  const ayunKaki=pos.jalan?0.62:0;
  tok.kakiR.pinggul.rotation.x=langkah*ayunKaki+(dalam(t,[[14.7,16.76]])&&siapa==='budi'?-0.42:0);
  tok.kakiL.pinggul.rotation.x=-langkah*ayunKaki+(dalam(t,[[14.7,16.76]])&&siapa==='budi'?0.3:0);
  tok.kakiR.lutut.rotation.x=pos.jalan?Math.max(0,-Math.cos(t*2*Math.PI*1.55))*0.85:0.04;
  tok.kakiL.lutut.rotation.x=pos.jalan?Math.max(0,Math.cos(t*2*Math.PI*1.55))*0.85:0.04;
  const lenganAyun=pos.jalan?0.5:0;
  const poseJalan=pos.jalan&&dalam(t,[[10.75,13.2],[34.35,36.6],[37.05,39.8],[48.9,51.5],[54.8,58.6],[0,3.3],[5.95,8.3],[10.75,14.7],[16.76,18.7],[40.3,43.26],[48.9,51.84]]);
  tok.lenganR.bahu.rotation.set(p[0]+(poseJalan?langkah*lenganAyun*0.55:0),0,-p[1]);
  tok.lenganR.siku.rotation.x=p[2];
  tok.lenganL.bahu.rotation.set(p[3]+(poseJalan?-langkah*lenganAyun*0.55:0),0,p[4]);
  tok.lenganL.siku.rotation.x=p[5];
  const bob=pos.jalan?-Math.abs(Math.cos(t*2*Math.PI*1.55))*0.055:Math.sin(t*1.9)*0.012;
  let naik=0;
  if(siapa==='budi')naik=0.42*ramp(t,52.96,53.86)*(1-ramp(t,54.2,54.8)); // naik tangga
  const lompat=siapa==='budi'?denyut(t,22.54,23.3):0; // kaget pohon tumbang
  tok.root.position.set(pos.x+lompat*0.55,naik+lompat*0.3,pos.z);
  tok.root.rotation.y=pos.ry;
  tok.badan.position.y=bob;
  tok.badan.rotation.x=p[6]+(pos.jalan?0.07:0);
  tok.badan.rotation.z=pos.jalan?Math.sin(t*2*Math.PI*1.55)*0.045:Math.sin(t*1.4)*0.012;
  tok.kepala.rotation.x=p[7]+(pos.jalan?0.06:0);
  tok.kepala.rotation.y=p[8]+Math.sin(t*0.9)*0.05;
  if(siapa==='mbah'&&dalam(t,[[47.95,48.9]])) // geleng reaksi dialog
    tok.kepala.rotation.y+=Math.sin(t*2*Math.PI*2.2)*0.3;
  const e=ekspresi(t,siapa);
  tok.alisR.rotation.z=-e[0];tok.alisL.rotation.z=e[0];
  const kedip=(t%3.7)>3.58?0.12:1;
  tok.mataR.scale.y=1.25*e[1]*kedip;tok.mataL.scale.y=1.25*e[1]*kedip;
  tok.mulut.rotation.z=e[2];
  let mulutY=e[3];
  if(siapa==='budi'&&dalam(t,[[46.52,48.1]]))mulutY*=0.75+0.45*Math.abs(Math.sin(t*2*Math.PI*3.4));
  tok.mulut.scale.set(1,mulutY,1);
}
// ---------- kamera 22 potongan, orbit/pan/push-in ----------
const SHOT=[
 [0,3.3,[8.2,3.4,10.2],[5.6,2.7,8.6],[-0.4,1.7,-0.4],[-0.6,1.6,-0.6]],
 [3.3,5.95,[2.9,1.8,4.6],[2.3,1.55,3.9],[-0.7,1.25,-0.8],[-0.75,1.2,-0.9]],
 [5.95,8.3,[0.6,2.6,9.2],[2.6,2.3,8.6],[5.9,1.5,0.4],[6.1,1.5,0.4]],
 [8.3,10.75,[1.7,2.0,6.6],[2.2,2.2,5.9],'budi','budi'],
 [10.75,14.7,[-8.6,4.4,11.2],[6.4,4.1,11.2],[0,1.4,-1.2],[0.4,1.4,-1.2]],
 [14.7,16.76,[5.6,2.1,6.8],[4.9,1.85,5.9],[1.35,1.0,0.9],[1.45,0.95,1.1]],
 [16.76,18.78,[9.8,2.7,9.8],[6.0,2.35,9.3],[5.5,0.85,3.35],[5.1,0.85,3.35]],
 [18.78,22.08,[-3.9,1.9,4.9],[-3.3,1.65,4.2],[-0.5,1.35,-0.7],[-0.6,1.3,-0.8]],
 [22.08,24.2,[-7.4,3.7,10.8],[-6.5,3.35,10.0],[0.3,1.9,-0.9],[0.6,1.55,-0.8]],
 [24.2,26.6,[-6.0,2.6,7.2],[-5.3,2.35,6.5],[-1.5,1.9,-0.7],[-1.6,1.85,-0.8]],
 [26.6,29.95,[2.1,1.8,4.7],[1.7,1.65,4.1],[-1.3,1.35,-0.9],[-1.35,1.3,-1.0]],
 [29.95,34.35,[3.8,3.7,8.1],[3.3,2.1,7.6],[-0.85,3.7,-1.2],[-0.7,0.85,0.7]],
 [34.35,37.05,[-0.6,2.3,7.9],[-4.7,2.3,5.7],'mbah','mbah'],
 [37.05,40.3,[-3.1,2.6,8.8],[3.1,2.6,8.8],'mbah','mbah'],
 [40.3,43.26,[9.0,2.8,9.2],[4.9,2.4,8.2],'budi','budi'],
 [43.26,46.5,[0.1,2.05,9.0],[0.5,1.95,8.3],[-1.05,1.3,0.6],[-1.0,1.28,0.6]],
 [46.5,47.95,[0.75,1.8,4.9],[0.8,1.74,4.35],'budiKepala','budiKepala'],
 [47.95,48.9,[-2.62,1.7,4.7],[-2.58,1.65,4.15],'mbahKepala','mbahKepala'],
 [48.9,51.84,[0.6,3.0,11.8],[-0.9,2.85,11.3],[-1.3,1.25,-0.5],[-1.9,1.25,-0.8]],
 [51.84,54.8,[1.5,2.2,6.2],[2.0,2.45,5.6],[4.4,1.6,-1.7],[4.4,1.75,-1.8]],
 [54.8,58.7,[-5.4,2.25,7.0],[-3.7,2.0,6.1],'mbah','mbah'],
 [58.7,61.4,[-0.1,1.55,4.5],[6.2,3.6,10.8],[-1.25,0.95,-0.5],[0,1.55,-0.9]],
];
function titikKamera(v,posM,posB){
  if(v==='mbah')return [posM.x,1.25,posM.z];
  if(v==='budi')return [posB.x,1.3,posB.z];
  if(v==='mbahKepala')return [posM.x,1.62,posM.z];
  if(v==='budiKepala')return [posB.x,1.78,posB.z];
  return v;}
function kamera(t,posM,posB){
  for(const [a,b,p0,p1,l0,l1] of SHOT){
    if((t>=a&&t<b)||(t>=61.4&&b===61.4)){
      const u=clamp((t-a)/(b-a)),ue=u*u*(3-2*u)*0.75+u*0.25;
      camera.position.set(lerp(p0[0],p1[0],ue),lerp(p0[1],p1[1],ue),lerp(p0[2],p1[2],ue));
      const A=titikKamera(l0,posM,posB),B=titikKamera(l1,posM,posB);
      camera.lookAt(lerp(A[0],B[0],ue),lerp(A[1],B[1],ue),lerp(A[2],B[2],ue));
      return;}}
}
// ---------- keadaan per waktu ----------
const subEl=document.getElementById('sub'),hangatEl=document.getElementById('hangat');
function subtitle(t){
  for(const baris of BARIS){
    if(t>=baris[0].s-0.15&&t<=baris[baris.length-1].e+0.35){
      subEl.style.display='block';
      subEl.innerHTML=baris.map(k=>
        `<span class="${k.s<=t&&t<=k.e+0.08?'nyala':''}">${k.w}</span>`).join(' ');
      return;}}
  subEl.style.display='none';}
window.setTime=function(t){
  const memori=t>=24.2&&t<40.3;
  const posM=jalur(t,JALUR_MBAH),posB=jalur(t,JALUR_BUDI);
  aturTokoh(mbah,t,'mbah',posM,poseLini(t,LINI_MBAH));
  aturTokoh(budi,t,'budi',posB,poseLini(t,LINI_BUDI));
  mbah.root.visible=!dalam(t,[[13.45,14.7],[51.75,54.8]]);
  budi.root.visible=!memori;
  // matahari bergerak jam enam -> sembilan
  const uSun=kunci(t,[[0,0],[10.75,0.72],[14.7,1],[61.4,1]]);
  const sunX=lerp(-15,15,uSun),sunY=lerp(4.2,13.5,Math.sin(uSun*Math.PI/2));
  matahari.position.set(sunX,sunY,-19);
  sunLight.position.set(sunX*0.8,sunY+6,7);
  sunLight.intensity=lerp(1.9,2.55,uSun);
  awan.position.x=((t*0.14)%3)-1.5;
  hangatEl.style.opacity=(0.13*ramp(t,24.2,25.0)*(1-ramp(t,39.6,40.3))).toFixed(3);
  // tenda berdiri pada kata hajatan
  const tendaU=ramp(t,6.84,7.6)*(1-ramp(t,23.6,24.2))*(1-ramp(t,40.0,40.3));
  tenda.visible=tendaU>0.01&&t<48.9;
  tenda.scale.set(0.6+0.4*tendaU,0.18+0.82*tendaU,0.6+0.4*tendaU);
  tenda.rotation.z=Math.sin(t*2.2)*0.006;
  // kursi dibawa Budi berjalan ke tenda
  if(dalam(t,[[5.95,8.3]])){
    kursiBawa.visible=true;
    kursiBawa.position.set(posB.x+Math.sin(posB.ry)*0.62,
      0.32+Math.abs(Math.sin(t*2*Math.PI*1.55))*0.06,posB.z+Math.cos(posB.ry)*0.62);
    kursiBawa.rotation.y=posB.ry;}
  else if(t>=8.3&&t<23.6){kursiBawa.visible=true;
    kursiBawa.position.set(4.55,0,2.75);kursiBawa.rotation.y=0.2;}
  else kursiBawa.visible=false;
  // tungku dipindahkan satu-satu + uap + api
  tungkuList.forEach((tk,i)=>{
    const masuk=ramp(t,16.6+i*0.28,17.7+i*0.28)*(1-ramp(t,23.6,24.2));
    tk.g.visible=masuk>0.01;
    tk.g.position.x=tk.x+(1-masuk)*5.2;
    tk.g.position.y=Math.sin(t*9+i)*0.05*masuk*(1-masuk)*4;
    tk.api.scale.set(1,0.85+0.3*Math.abs(Math.sin(t*11+i*2)),1);
    tk.uap.forEach((u,j)=>{
      const uu=(t*0.5+j*0.25+i*0.13)%1;
      u.position.set(Math.sin(uu*7+j)*0.09,1.18+uu*0.85,0);
      const s=0.6+uu*1.5;u.scale.set(s,s*0.8,s);
      u.material.opacity=0.5*(1-uu);});});
  // pagar roboh per tiang pada kata dirobohkan; kilas balik tegak
  tiangPagar.forEach((pivot,i)=>{
    let jatuh;
    if(memori)jatuh=0;
    else if(t<15.34)jatuh=0;
    else jatuh=ramp(t,15.34+i*0.11,15.95+i*0.11);
    const pantul=(jatuh>0&&jatuh<1)?Math.sin(jatuh*Math.PI)*-0.07:0;
    pivot.rotation.z=-(jatuh*1.42+pantul);});
  relPagar.forEach(r=>{r.visible=memori||t<15.34;});
  // pohon: bergetar digergaji, miring, tumbang fisik + pantul
  const gergajiAktif=dalam(t,[[3.3,5.95],[18.78,22.08]]);
  const getar=gergajiAktif?Math.sin(t*34)*0.008:0;
  const goyang=Math.sin(t*1.7)*0.006+Math.sin(t*2.9)*0.003;
  let miring=0,robohU=0;
  if(t<22.08)miring=0.06*ramp(t,4.54,5.95)*(1-ramp(t,5.95,6.84))+0.09*ramp(t,21.2,22.08);
  else if(t<24.2){const u=clamp((t-22.08)/1.25);miring=0.09+1.32*u*u;
    if(u>=1)miring-=0.06*Math.exp(-(t-23.33)*5)*Math.abs(Math.sin((t-23.33)*14));
    robohU=ramp(t,23.3,24.0);}
  else if(memori){miring=0;robohU=0;}
  else{miring=1.41;robohU=1;}
  pohon.visible=robohU<0.98;
  pohon.rotation.z=-(miring+getar+goyang);
  pohon.rotation.x=miring*0.14;
  roboh.visible=robohU>0.02;
  roboh.position.y=-(1-robohU)*0.25;
  const buahSk=memori?0.5+0.5*ramp(t,30.38,31.64):1;
  buahPohon.scale.setScalar(buahSk);
  keranjangBawahPohon.g.visible=(memori&&t<32.0)||t<22.08;
  keranjangBawahPohon.isi.scale.setScalar(memori?0.4+0.6*ramp(t,30.0,33.6):1);
  // pintu Mbah ditutup pelan
  const pintuU=kunci(t,[[0,1],[12.9,1],[14.7,0],[24.2,0],[34.35,1],[36.6,1],
    [37.4,0],[48.9,1],[52.2,1],[54.8,0],[55.5,1],[61.4,1]]);
  rumahMbah.engsel.rotation.y=-pintuU*1.85;
  // tiga keranjang: terisi, disimpan, dibagikan
  const isiSk=ramp(t,30.0,33.6);
  keranjang.forEach((k,i)=>{
    let muncul=ramp(t,32.0+i*0.55,32.5+i*0.55);
    let x=-1.95+i*1.05,z=1.35,y=0;
    if(i===0&&t>=34.35){x=posM.x+Math.sin(posM.ry)*0.55;z=posM.z+Math.cos(posM.ry)*0.55;
      y=0.34+Math.abs(Math.sin(t*2*Math.PI*1.55))*0.05;
      muncul*=1-ramp(t,36.3,36.9);}
    else if(i===1&&t>=37.05){
      if(t<39.8){x=posM.x+Math.sin(posM.ry)*0.55;z=posM.z+Math.cos(posM.ry)*0.55;
        y=0.34+Math.abs(Math.sin(t*2*Math.PI*1.55))*0.05;}
      else{x=4.15;z=2.15;y=0;}}
    else if(i===2&&t>=37.66){x=-0.9+2.1*ramp(t,37.66,39.4);z=1.35+0.5*ramp(t,37.66,39.4);}
    if(t>=40.3)muncul=0;
    k.g.visible=muncul>0.01;
    k.g.position.set(x,y,z);
    k.g.scale.setScalar(0.6+0.4*muncul);
    k.isi.scale.setScalar(Math.max(0.05,isiSk));});
  // gergaji
  if(gergajiAktif){
    gergaji.visible=true;
    const ayun=Math.sin(t*2*Math.PI*2.6)*0.3;
    gergaji.position.set(0.02+ayun,1.02,0.34);
    gergaji.rotation.set(0,0.08,0.1);gergaji.scale.setScalar(1.45);}
  else if(dalam(t,[[0,3.3],[40.3,43.26]])){
    gergaji.visible=true;
    gergaji.position.set(posB.x+Math.sin(posB.ry)*0.55,0.72,posB.z+Math.cos(posB.ry)*0.55);
    gergaji.rotation.set(0,posB.ry+1.2,-0.5);gergaji.scale.setScalar(1.25);}
  else if(dalam(t,[[43.26,46.5]])){
    gergaji.visible=t<46.2;
    gergaji.position.set(0.1,0.14,1.75);gergaji.rotation.set(0,0.4,0.05);gergaji.scale.setScalar(1.25);}
  else gergaji.visible=false;
  // tangga dipinjam, disandarkan, dinaiki
  if(dalam(t,[[48.9,51.84]])){
    tangga.visible=true;
    tangga.position.set(posB.x+Math.sin(posB.ry)*0.5,0.55,posB.z+Math.cos(posB.ry)*0.5);
    tangga.rotation.set(1.15,posB.ry,0);}
  else if(dalam(t,[[51.84,54.8]])){
    tangga.visible=true;
    const sandar=ramp(t,51.84,52.6);
    tangga.position.set(4.35,lerp(0.55,0,sandar),lerp(-0.9,-1.8,sandar));
    tangga.rotation.set(lerp(1.15,-0.3,sandar),0,0);}
  else tangga.visible=false;
  // daun jatuh
  daunJatuh.forEach((d,i)=>{
    let op=0,x=0,y=-5,z=0;
    for(const [a,b] of [[4.54,7.0],[22.3,25.6],[30.0,33.6],[56.5,61.4]]){
      if(t>=a&&t<b){const u=((t-a)/(b-a)+i*0.09)%1;
        op=1-u;x=POHON_X-1.6+(i%9)*0.42+Math.sin(t*3+i*1.7)*0.35;
        y=3.6-u*3.45;z=POHON_Z+0.6+((i*37)%10)*0.16;}}
    d.visible=op>0.02;d.position.set(x,y,z);
    d.rotation.set(t*2.6+i,t*1.9+i*2,t*2.2);});
  // serbuk gergaji
  serbuk.forEach((s,i)=>{
    if(gergajiAktif){const u=(t*2.2+i*0.13)%1;
      s.visible=true;
      s.position.set(POHON_X+0.45+u*0.75,0.95-u*0.85,POHON_Z+1.0+Math.sin(i*7)*0.14);
      s.scale.setScalar(1-u*0.5);}
    else s.visible=false;});
  // debu pagar roboh + pohon tumbang
  const debuU=Math.max(denyut(t,15.6,16.9),denyut(t,23.1,24.4));
  debu.forEach((d,i)=>{
    d.material.opacity=0.4*debuU;
    const diPagar=denyut(t,15.6,16.9)>denyut(t,23.1,24.4);
    d.position.set(diPagar?2.3:POHON_X+1.2+i*0.75,0.32,
      diPagar?-2.2+i*1.15:POHON_Z+0.8);
    const s=0.7+debuU*1.1;d.scale.set(s,s*0.45,s);});
  kamera(t,posM,posB);
  subtitle(t);
  renderer.render(scene,camera);
};
window.setTime(0);
window.siap=true;
"""

def halaman():
    baris = json.dumps(muat_baris(), ensure_ascii=False)
    html = HTML.replace("__BARIS__", baris)
    # sisipkan JS2 sebelum penutup script terakhir
    idx = html.rfind("</script>")
    return html[:idx] + JS2 + html[idx:]

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    # three.module.js + three.core.js harus di samping scene.html
    for nama in ("three.module.js", "three.core.js"):
        if not (ROOT / nama).exists():
            for asal in (pathlib.Path.home() / "workspace/your_files/ciri-khas-kita/trailer" / nama,):
                if asal.exists():
                    (ROOT / nama).write_bytes(asal.read_bytes())
                    break
    scene_html = ROOT / "scene-semi3d.html"
    scene_html.write_text(halaman(), encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright tidak ada")
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--allow-file-access-from-files",
                                      "--use-gl=swiftshader",
                                      "--enable-unsafe-swiftshader"])
        page = br.new_page(viewport={"width": W, "height": Hh})
        page.on("pageerror", lambda e: print("pageerror:", e, flush=True))
        page.goto(scene_html.as_uri())
        page.wait_for_function("window.siap===true", timeout=60000)
        def frame(t):
            page.evaluate(f"window.setTime({t:.4f})")
            return page.screenshot()
        if mode == "sheet":
            from PIL import Image
            times = [1.8, 4.8, 7.4, 9.4, 12.6, 15.9, 17.9, 20.6,
                     23.0, 25.6, 28.8, 33.2, 35.8, 38.8, 42.2, 44.8,
                     47.3, 48.4, 50.6, 53.4, 57.2, 60.2]
            imgs = []
            for t in times:
                im = Image.open(io.BytesIO(frame(t))).convert("RGB")
                im.save(ROOT / f"cek-semi3d-frame-{t:05.1f}.png")
                imgs.append(im.resize((640, 360)))
                print("frame sheet", t, flush=True)
            sheet = Image.new("RGB", (640 * 4, 360 * 6), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
            sheet.save(ROOT / "sheet-babak1-semi3d-cek.jpg", quality=90)
            print("sheet jadi:", ROOT / "sheet-babak1-semi3d-cek.jpg")
            br.close()
            return
        keluar = ROOT / "babak1-semi3d-v1.mp4"
        perintah = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe",
                    "-framerate", str(FPS), "-i", "-", "-i", str(VO)]
        if MUSIK.exists():
            perintah += ["-i", str(MUSIK), "-filter_complex",
                         "[1:a]volume=1.0[vo];[2:a]volume=0.14,afade=t=out:st=58:d=3[m];"
                         "[vo][m]amix=inputs=2:duration=first:normalize=0[a]",
                         "-map", "0:v", "-map", "[a]"]
        else:
            perintah += ["-map", "0:v", "-map", "1:a"]
        perintah += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                     "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                     "-t", str(DUR), str(keluar)]
        ff = subprocess.Popen(perintah, stdin=subprocess.PIPE)
        n = round(DUR * FPS)
        for k in range(n):
            ff.stdin.write(frame(k / FPS))
            if k % 250 == 0:
                print(f"frame {k}/{n}", flush=True)
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg gagal")
        br.close()
    print("video jadi:", keluar)

if __name__ == "__main__":
    main()
