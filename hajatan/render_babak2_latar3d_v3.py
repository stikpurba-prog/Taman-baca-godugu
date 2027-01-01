"""Render babak 2 LATAR-3D v3 hajatan-mangga 1280x720.
Cara uji lima detik yang Bos setujui (satu kejadian per potongan, 27 shot
sudut baru tiap +-2-3 detik, kamera diam lalu bergerak karena alasan,
tersentak pada kejadian besar, bergegas ke wajah) diterapkan ke babak
utuh 70,88 dtk. Render ulang v2 persis, hanya kode karakter v5:
tokoh baru terkunci v5 dipanggil sendiri-sendiri dari KARAKTER_BARU
lewat karakter_baru.rig (leher+pinggang mulus, baju dan tangan tidak
terpisah — Bos setujui sheet v5 2027-01-01 "Ya"); Mbah tua + Pak Budi
dewasa terkunci tidak digambar ulang, hanya grup lengan kulit+bajunya
digabung (_gabung_grup v5) supaya tangannya juga tidak lepas. Latar 3D
three.js layout terkunci, kilas balik tenda+pawon tidak tampil, pagar
utuh, pohon tumbuh dari bibit di titik sama. Subtitle karaoke, musik
lembut, VO tempo tidak diubah, tanpa papan nama.
Pakai: python render_babak2_latar3d_v3.py sheet | chunk <0-7> | gabung
"""
import base64, io, json, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).parent
W, Hh, FPS, DUR = 1280, 720, 25, 70.88
VO = ROOT / "vo-babak2-utuh-v1.mp3"
if not VO.exists():
    VO = pathlib.Path.home() / "workspace/naskah-hajatan-mangga/vo/vo-babak2-utuh-v1.mp3"
MUSIK = ROOT / "musik-lembut.mp3"
KATA_FILE = ROOT / "kata-babak2.json"
if not KATA_FILE.exists():
    KATA_FILE = pathlib.Path.home() / "workspace/naskah-hajatan-mangga/render/kata-babak2.json"

KOREKSI = {}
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
            if len(kini) >= 6 or (k["w"].endswith(",") and len(kini) >= 4):
                baris.append(kini); kini = []
        if kini:
            baris.append(kini)
    return baris

HTML = r"""<!DOCTYPE html><html><head><meta charset="utf-8">
<style>html,body{margin:0;overflow:hidden;background:#79d4f7}
#hangat{position:fixed;inset:0;background:#ffb703;opacity:0;pointer-events:none}
#sub{position:fixed;left:50%;transform:translateX(-50%);bottom:26px;max-width:1080px;
background:rgba(0,0,0,.45);border-radius:14px;padding:8px 26px;text-align:center;
font:800 30px "DejaVu Sans","Noto Sans",sans-serif;color:#fff;white-space:nowrap;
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
const paving=mesh(new THREE.PlaneGeometry(15.5,18),mat(0xffffff,{map:texPaving}),7.6,0.0,0.8);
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
for(const [x,z] of [[-8.9,-1.6],[-4.3,-2.4],[3.1,-2.9],[14.7,-0.8],[-9.4,2.8],[14.9,3.8]])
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
// Perintah Bos: "Pohon nya perbaiki juga" — lebih mirip mangga sungguhan:
// batang besar beralur kulit kasar, cabang menyebar lebar, kanopi rimbun
// berlapis daun memanjang menjuntai, buah banyak bertangkai, akar menyebar,
// bayangan kanopi di tanah. Posisi tetap di halaman Mbah, tidak berpindah.
const POHON_X=-0.9,POHON_Z=-1.3;
const pohon=new THREE.Group();pohon.position.set(POHON_X,0,POHON_Z);scene.add(pohon);
const matKulit=mat(0xffffff,{map:texKulit});
const matKulitGelap=mat(0x4e331f),matKulitTerang=mat(0x8a5f36);
{ // akar permukaan menyebar + buku akar
  for(let i=0;i<9;i++){const a=i/9*Math.PI*2+0.25,len=1.15+rnd()*0.45;
    const mx=Math.cos(a)*len*0.55,mz=Math.sin(a)*len*0.55;
    tube([Math.cos(a)*0.3,0.42,Math.sin(a)*0.3],[mx,0.14,mz],0.15,matKulit,pohon);
    tube([mx,0.14,mz],[Math.cos(a)*len,0.02,Math.sin(a)*len],0.09,matKulitGelap,pohon);
    const buku=sph(0.15,matKulit,mx,0.15,mz,pohon);buku.scale.y=0.65;}
  // batang besar: pangkal melebar + batang utama
  cyl(0.47,0.8,0.95,matKulit,0,0.47,0,pohon,18);
  const batang=cyl(0.37,0.53,2.55,matKulit,0.04,1.95,0,pohon,18);
  batang.rotation.z=0.035;
  // alur kulit kasar memanjang mengikuti batang
  for(let i=0;i<16;i++){const a=i/16*Math.PI*2+rnd()*0.2;
    const r0=0.72,r1=0.4;
    tube([Math.cos(a)*r0,0.18,Math.sin(a)*r0],
         [0.12+Math.cos(a+0.35)*r1,3.05,Math.sin(a+0.35)*r1],
         0.035+rnd()*0.025,i%2?matKulitGelap:matKulitTerang,pohon);}
  for(const [x,y,z,r] of [[0.42,1.55,0.34,0.15],[-0.38,2.15,0.36,0.12],
      [0.14,0.95,0.6,0.13],[-0.5,1.1,-0.28,0.11],[0.3,2.6,-0.34,0.1]]){
    const m=sph(r,matKulitGelap,x,y,z,pohon);m.scale.z=0.55;
    const inti=sph(r*0.45,mat(0x2e1d10),x,y,z+0.05,pohon);inti.scale.z=0.4;}
  // cabang utama menyebar lebar, dua ruas bertekuk alami
  const cabang=[[[0,2.75,0],[-1.55,3.65,0.35],[-3.05,4.15,0.75],0.23],
    [[0.05,2.9,0],[1.65,3.8,-0.25],[3.15,4.25,-0.1],0.22],
    [[0.05,3.0,0],[0.4,4.35,-0.45],[0.55,5.35,-0.7],0.19],
    [[-0.05,2.5,0.1],[-1.7,3.0,0.85],[-3.2,3.35,1.35],0.17],
    [[0.1,2.55,-0.1],[1.8,3.1,0.7],[3.3,3.5,1.15],0.17],
    [[0,2.85,0.15],[-0.95,4.0,1.05],[-1.7,4.75,1.65],0.15],
    [[0,2.85,-0.15],[1.1,4.05,-1.05],[1.95,4.8,-1.6],0.15],
    [[-0.05,2.65,-0.1],[-1.5,3.45,-0.95],[-2.75,3.95,-1.55],0.16],
    [[0.1,2.7,0.05],[1.55,3.5,0.35],[2.9,3.9,0.65],0.14]];
  for(const [p0,p1,p2,r] of cabang){
    tube(p0,p1,r,matKulit,pohon);tube(p1,p2,r*0.68,matKulit,pohon);
    // ranting dari ujung cabang
    tube(p2,[p2[0]*1.14,p2[1]+0.55,p2[2]+0.3],0.055,matKulitGelap,pohon);
    tube(p2,[p2[0]*1.1,p2[1]+0.18,p2[2]-0.45],0.05,matKulitGelap,pohon);}
}
const kanopi=new THREE.Group();pohon.add(kanopi);
// kanopi payung lebar berlapis: inti gelap, lapisan tengah, pucuk terang
const pusatKanopi=[[0,4.9,0,1.95],[-1.85,4.35,0.4,1.45],[1.9,4.4,-0.15,1.5],
  [-2.85,3.7,0.85,1.1],[2.95,3.8,0.65,1.12],[0,4.05,1.0,1.3],[0.25,4.4,-1.25,1.3],
  [-1.35,4.9,1.25,1.05],[1.5,5.0,-1.15,1.05],[-3.15,3.25,1.3,0.85],
  [3.3,3.35,1.1,0.88],[0.55,5.55,-0.55,1.1]];
const hijau=[0x176332,0x1e7a3c,0x25934a,0x2fa653,0x35b45c,0x6abf4b];
const matDaun=hijau.map(c=>mat(c,{flatShading:true}));
for(const [x,y,z,r] of pusatKanopi){
  const inti=ico(r,matDaun[0],x,y-0.16,z,kanopi);
  inti.scale.y=0.78;inti.rotation.set(rnd()*3,rnd()*3,rnd()*3);
  const o=ico(r*0.88,matDaun[1+Math.floor(rnd()*3)],x,y+0.1,z,kanopi);
  o.scale.y=0.8;o.rotation.set(rnd()*3,rnd()*3,rnd()*3);
  const pucuk=ico(r*0.52,matDaun[4+Math.floor(rnd()*2)],x+(rnd()-.5)*0.5,
    y+r*0.52,z+(rnd()-.5)*0.5,kanopi);
  pucuk.scale.y=0.7;pucuk.rotation.set(rnd()*3,rnd()*3,rnd()*3);}
// ratusan helai daun mangga memanjang menjuntai di permukaan kanopi
const daunGeo=new THREE.SphereGeometry(0.17,6,5);
for(let i=0;i<540;i++){
  const [cx,cy,cz,cr]=pusatKanopi[Math.floor(rnd()*pusatKanopi.length)];
  const th=rnd()*Math.PI*2,ph=Math.acos(1.55*rnd()-0.85); // bias ke bawah: menjuntai
  const x=cx+Math.sin(ph)*Math.cos(th)*cr*1.0;
  const y=cy+Math.cos(ph)*cr*0.78;
  const z=cz+Math.sin(ph)*Math.sin(th)*cr*1.0;
  const d=mesh(daunGeo,matDaun[Math.floor(rnd()*6)],x,y,z,kanopi);
  d.scale.set(0.3,1.7+rnd()*1.0,0.13);
  d.rotation.set(Math.sin(th)*0.85+(rnd()-.5)*0.7,th,
                 Math.cos(th)*0.85+(rnd()-.5)*0.7);
  d.castShadow=false;}
// untaian daun menjuntai di tepi kanopi
for(let i=0;i<38;i++){
  const [cx,cy,cz,cr]=pusatKanopi[3+Math.floor(rnd()*8)];
  const th=rnd()*Math.PI*2;
  const x0=cx+Math.cos(th)*cr*0.95,z0=cz+Math.sin(th)*cr*0.95;
  for(let j=0;j<4;j++){
    const d=mesh(daunGeo,matDaun[2+Math.floor(rnd()*4)],
      x0+Math.cos(th)*j*0.07,cy-cr*0.55-j*0.3,z0+Math.sin(th)*j*0.07,kanopi);
    d.scale.set(0.3,1.8,0.13);
    d.rotation.set(Math.sin(th)*0.5,th,Math.cos(th)*0.5);
    d.castShadow=false;}}
// buah mangga banyak bergelantungan bertangkai, bentuk ginjal berujung
const buahPohon=new THREE.Group();kanopi.add(buahPohon);
const warnaBuah=[0xffb703,0xffd23f,0x8ac926,0xfb8500,0xf4a259];
const matBuah=warnaBuah.map(c=>mat(c,{roughness:.5}));
for(let i=0;i<54;i++){
  const [cx,cy,cz,cr]=pusatKanopi[Math.floor(rnd()*pusatKanopi.length)];
  const th=rnd()*Math.PI*2,rr=cr*(0.72+rnd()*0.3);
  const x=cx+Math.cos(th)*rr,y=cy-cr*0.68-rnd()*0.42,z=cz+Math.sin(th)*rr;
  const r=0.18+rnd()*0.055;
  tube([x-Math.cos(th)*0.12,y+r+0.42,z-Math.sin(th)*0.12],[x,y+r*0.95,z],
       0.026,matKulitGelap,buahPohon);                 // tangkai jelas
  const b=sph(r,matBuah[i%5],x,y,z,buahPohon);
  b.scale.set(0.9,1.24,0.9);b.rotation.z=(rnd()-.5)*.45;
  const pipi=sph(r*0.72,matBuah[i%5],x+r*0.34,y-r*0.34,z,buahPohon);
  pipi.scale.set(0.85,1.1,0.85);
  sph(0.04,mat(0x8a5a34),x+r*0.42,y-r*1.18,z,buahPohon); // ujung buah
  const daunKecil=mesh(daunGeo,matDaun[3],x+0.12,y+r+0.34,z,buahPohon);
  daunKecil.scale.set(0.28,1.4,0.12);daunKecil.rotation.z=-0.9;
  daunKecil.castShadow=false;}
// bayangan kanopi berbintik di tanah halaman Mbah
const bayanganKanopi=new THREE.Group();scene.add(bayanganKanopi);
const matBayanganKanopi=[];
for(const [dx,dz,r,op] of [[0.7,0.75,3.1,0.3],[-1.5,1.15,1.7,0.26],
    [2.6,0.5,1.8,0.26],[0.4,2.15,1.9,0.24],[-2.4,0.2,1.3,0.22],
    [3.4,1.5,1.25,0.22],[1.5,-0.7,1.6,0.2],[-0.9,-0.5,1.5,0.2]]){
  const m=new THREE.MeshBasicMaterial({color:0x14532d,transparent:true,
    opacity:op,depthWrite:false});
  m.userData.op=op;matBayanganKanopi.push(m);
  const e=new THREE.Mesh(new THREE.CircleGeometry(r,26),m);
  e.rotation.x=-Math.PI/2;e.position.set(POHON_X+dx,0.015,POHON_Z+dz);
  e.scale.set(1,0.72,1);bayanganKanopi.add(e);}
// tunggul + batang roboh
const roboh=new THREE.Group();scene.add(roboh);
{
  cyl(0.52,0.7,0.82,mat(0xffffff,{map:texKulit}),POHON_X,0.41,POHON_Z,roboh,18);
  const atas=cyl(0.53,0.53,0.06,mat(0xe8cf9e),POHON_X,0.84,POHON_Z,roboh,18);
  for(const r of [0.4,0.27,0.15,0.06]){
    const ring=mesh(new THREE.TorusGeometry(r,0.018,6,24),mat(0xc99a5b),POHON_X,0.84,POHON_Z,roboh);
    ring.position.y=0.88;ring.rotation.x=Math.PI/2;ring.castShadow=false;}
  for(let i=0;i<5;i++){const a=i/5*Math.PI*2;
    tube([POHON_X+Math.cos(a)*0.2,0.3,POHON_Z+Math.sin(a)*0.2],
         [POHON_X+Math.cos(a)*0.95,0.02,POHON_Z+Math.sin(a)*0.95],0.11,mat(0x5d3a20),roboh);}
  const log=cyl(0.42,0.54,4.6,mat(0xffffff,{map:texKulit}),0,0,0,roboh,16);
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

// ---------- tenda hajatan: TETAP di samping rumah Pak Budi ----------
// LAYOUT TERKUNCI: rumah Pak Budi berpusat (6.1,-4.9), dinding timur x=8.9.
// Tenda di sisi timurnya berpusat (11.25,-4.55), diputar 90 derajat
// memanjang utara-selatan sejajar rumah, muka tenda menghadap timur.
// Posisi ini jangan diubah-ubah antarshot / babak berikutnya.
const TENDA_X=11.25,TENDA_Z=-4.55;
const tenda=new THREE.Group();tenda.position.set(TENDA_X,0,TENDA_Z);
tenda.rotation.y=Math.PI/2;scene.add(tenda);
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
// PAWON TERKUNCI: empat tungku tetap berkelompok 2x2 di ujung selatan
// tenda, di samping rumah Pak Budi. Jangan dipindah antarshot/babak.
for(const [tx,tz] of [[10.35,-0.55],[11.65,-0.55],[10.35,0.8],[11.65,0.8]])
  buatTungku(tx,tz);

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
// ---------- babak 2 v3: cara uji 5 detik, 27 shot, karakter baru v5 ----------
// Kilas balik: tenda+pawon TIDAK tampil, pagar utuh, pohon tumbuh dari bibit
// di titik sama. Satu kejadian per potongan; kamera diam lalu bergerak
// karena alasan, tersentak pada kejadian besar, bergegas ke wajah.
// Anti badan beku: badan/root bergerak duluan, bidang sprite (lengan+kaki)
// tiba terlambat 0,09 dtk dan tertinggal, bayangan menyusul paling akhir;
// pose+wajah berganti per kalimat. Yang penting saja dianimasikan.
const SPRITE = __SPRITE__;
const texCache = {};
function teksturSprite(nama){
  if(!texCache[nama]){
    const img = new Image(); img.src = SPRITE[nama];
    const tex = new THREE.Texture(img);
    tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
    img.onload = () => { tex.needsUpdate = true; };
    texCache[nama] = tex;
  }
  return texCache[nama];
}
function buatAktor(tinggi){
  const grup = new THREE.Group(); scene.add(grup);
  const lebar = tinggi * 520 / 720;
  const geo = new THREE.PlaneGeometry(lebar, tinggi);
  geo.translate(0, tinggi/2 - tinggi*20/720, 0);
  const bahan = new THREE.MeshStandardMaterial({transparent:true, alphaTest:0.08,
    side:THREE.DoubleSide, roughness:1, metalness:0});
  const bidang = new THREE.Mesh(geo, bahan);
  bidang.rotation.order = 'YXZ'; bidang.castShadow = true; grup.add(bidang);
  const bayang = new THREE.Mesh(new THREE.CircleGeometry(0.58, 24),
    new THREE.MeshBasicMaterial({color:0x14532d, transparent:true, opacity:0.34, depthWrite:false}));
  bayang.rotation.x = -Math.PI/2; bayang.position.y = 0.02; bayang.scale.set(1,0.55,1);
  grup.add(bayang);
  return {root:grup, bidang, bahan, bayang, tinggi, namaKini:'', fase:Math.random()*6};
}
const A = {
  mbahTua: buatAktor(1.9), budiDewasa: buatAktor(2.02),
  mbahMuda: buatAktor(1.88), budiKecil: buatAktor(1.7),
  buTini: buatAktor(1.85), anak1: buatAktor(1.7), anak2: buatAktor(1.65),
  anak3: buatAktor(1.55), penjual: buatAktor(1.85),
  galih: buatAktor(2.0), nadia: buatAktor(1.9), anakBudi: buatAktor(1.5),
};
const semuaSpriteSiap = Promise.all(Object.keys(SPRITE).map(nama =>
  new Promise(res => {
    const tex = teksturSprite(nama), img = tex.image;
    if (img.complete && img.naturalWidth) { tex.needsUpdate = true; res(); }
    else { img.onload = () => { tex.needsUpdate = true; res(); }; img.onerror = res; }
  })));
function gantiPose(tok,nama){
  if(tok.namaKini!==nama){
    tok.namaKini=nama; tok.bahan.map=teksturSprite(nama); tok.bahan.needsUpdate=true;
    tok.bidang.customDepthMaterial=new THREE.MeshDepthMaterial({
      depthPacking:THREE.RGBADepthPacking,map:tok.bahan.map,alphaTest:0.08});
  }
}
// taruh tokoh diam berakting: napas/sway kecil, wajah dari pose per kalimat
function taruh(tok,t,x,z,pose,opt={}){
  tok.root.visible = true;
  tok.root.position.set(x,0,z);
  tok.root.scale.setScalar(opt.skala||1);
  const duduk = opt.duduk||0;
  tok.bidang.position.set(opt.lagX||0,(opt.bob||0)-0.24*duduk,opt.lagZ||0);
  tok.bidang.rotation.y = Math.atan2(camera.position.x-x,camera.position.z-z);
  tok.bidang.rotation.z = (opt.condong||0) + Math.sin(t*2.0+tok.fase)*0.018;
  tok.bidang.scale.set(opt.balik||1,1-0.2*duduk,1);
  tok.bayang.position.set((opt.lagX||0)*1.7,0.02,(opt.lagZ||0)*1.7);
  tok.bayang.scale.set(1,0.55,1);
  gantiPose(tok,pose);
}
// jalan/lari menyamping: badan duluan, siklus kaki+lengan terlambat 0,09 dtk
function jalanKe(tok,t,jalur,awalan,poseDiam,opt={}){
  const pos = tt => [kunci(tt,jalur.map(p=>[p[0],p[1]])),
                     kunci(tt,jalur.map(p=>[p[0],p[2]]))];
  const [x,z] = pos(t), [xL,zL] = pos(t-0.09), [x2,z2] = pos(t+0.05);
  const kecepatan = Math.hypot(x2-x,z2-z)/0.05;
  const bergerak = kecepatan>0.35 && kecepatan<8;
  let pose = poseDiam, bob = 0;
  if(bergerak){
    pose = awalan+'_jalan_'+(Math.floor((t-0.09)*(opt.langkah||10))%8);
    bob = -Math.abs(Math.cos((t-0.09)*Math.PI*(opt.langkah||10)/2))*0.05;
  }
  const kanan = new THREE.Vector3();
  camera.getWorldDirection(kanan);
  kanan.crossVectors(kanan,new THREE.Vector3(0,1,0));
  const balik = bergerak && ((x2-x)*kanan.x+(z2-z)*kanan.z)<0 ? -1 : 1;
  taruh(tok,t,x,z,pose,{...opt,bob:(opt.bob||0)+bob,balik,
    lagX:(xL-x)*0.85,lagZ:(zL-z)*0.85,
    condong:(opt.condong||0)+(bergerak?0.1:0)});
  return {x,z,bergerak};
}
// properti babak 2
const bibit=new THREE.Group();scene.add(bibit);
{ cyl(0.03,0.045,0.55,mat(0x6b4426),0,0.27,0,bibit,8);
  for(let i=0;i<7;i++){const d=mesh(new THREE.SphereGeometry(0.14,6,5),
    mat(0x2fa653,{flatShading:true}),(rnd()-.5)*0.4,0.55+rnd()*0.35,(rnd()-.5)*0.4,bibit);
    d.scale.set(0.3,1.6,0.13);d.rotation.z=(rnd()-.5)*1.4;d.castShadow=false;} }
bibit.position.set(POHON_X,0,POHON_Z);
const lubang=cyl(0.55,0.42,0.16,mat(0x4e331f),POHON_X+0.75,0.05,POHON_Z+0.55);
const gundukan=sph(0.42,mat(0x6b4426),POHON_X+1.35,0.1,POHON_Z+0.75);gundukan.scale.y=0.45;
const cangkul=new THREE.Group();scene.add(cangkul);
{ const gagang=cyl(0.03,0.03,1.15,mat(0xa9743f),0,0.57,0,cangkul,8);gagang.rotation.z=0.5;
  box(0.34,0.05,0.2,mat(0x74879a,{roughness:.4}),0.32,0.06,0,cangkul); }
const gayung=new THREE.Group();scene.add(gayung);
{ cyl(0.17,0.13,0.24,mat(0xd62828),0,0.12,0,gayung,14);
  mesh(new THREE.TorusGeometry(0.15,0.025,8,18,Math.PI),mat(0xb71c1c),0,0.24,0,gayung);
  tube([0.1,0.2,0.1],[0.16,0.02,0.13],0.012,mat(0x5d1010),gayung); } // retak
const airSiraman=[];
for(let i=0;i<14;i++){const a=sph(0.03,mat(0x5ec8f2),0,-5,0);a.castShadow=false;airSiraman.push(a);}
const manggaJatuh=sph(0.11,mat(0xffb703,{roughness:.5}));manggaJatuh.scale.set(0.9,1.24,0.9);
const keranjangBibit=buatKeranjang();
// lapak pasar sederhana (shot bibit dibeli): meja, payung, keranjang bibit
const lapak=new THREE.Group();lapak.position.set(-8.3,0,4.3);scene.add(lapak);
{ box(2.2,0.12,1.0,mat(0x8a5a34),0,0.82,0,lapak);
  for(const dx of [-0.95,0.95])for(const dz of [-0.4,0.4])
    box(0.1,0.82,0.1,mat(0x7c4a26),dx,0.41,dz,lapak);
  cyl(0.04,0.04,2.3,mat(0x7c4a26),0.85,1.15,-0.3,lapak,8);
  const payung=mesh(new THREE.ConeGeometry(1.65,0.55,12),
    mat(0x2e9e4f,{flatShading:true}),0.85,2.45,-0.3,lapak);
  for(let i=0;i<5;i++){const b=sph(0.15,mat(warnaBuah[i%4]),-0.8+i*0.38,1.0,0.22,lapak);
    b.scale.y=1.15;}
  for(let i=0;i<3;i++){const d=mesh(new THREE.SphereGeometry(0.13,6,5),
      mat(0x2fa653,{flatShading:true}),-0.6+i*0.5,1.12,-0.25,lapak);
    d.scale.set(0.3,1.6,0.13);d.castShadow=false;} }
const koin=cyl(0.09,0.09,0.025,mat(0xf2c14e,{roughness:.35}),0,-5,0);koin.rotation.x=Math.PI/2;
// cahaya jendela dapur malam
const lampuDapur=mesh(new THREE.PlaneGeometry(0.95,1.1),
  mat(0xffd93b,{emissive:0xffb703,emissiveIntensity:1.6}),4.25,1.95,-3.24);
lampuDapur.castShadow=false;
// kamera 27 shot: [mulai,selesai,posAwal,posAkhir,lihatAwal,lihatAkhir]
const SHOT=[
 [0,2.62,[0.6,1.8,7.6],[0.3,1.75,6.7],[-0.2,1.25,0.6],[-0.2,1.25,0.6]],
 [2.62,5.54,[1.5,2.4,9.5],[0.5,4.2,13.5],[-0.5,1.6,-1.2],[-0.5,1.8,-1.6]],
 [5.54,8.9,[-10.5,2.6,7.5],[4.5,2.4,8.6],[-4.5,1.7,-3.2],[2.5,1.7,-3.4]],
 [8.9,12.38,[3.6,1.9,6.4],[2.2,1.75,4.9],[0.4,1.2,-0.4],[0.2,1.2,-0.6]],
 [12.38,15.0,[-3.4,1.75,3.4],[-4.1,1.68,2.7],[-5.6,1.25,-1.55],[-5.6,1.25,-1.55]],
 [15.0,18.72,[-0.5,1.9,5.6],[4.9,1.8,3.5],[2.0,1.3,-1.8],[5.7,1.25,-1.75]],
 [18.72,21.3,[2.8,2.0,6.2],[-3.4,1.9,6.0],[-1.2,0.9,-0.6],[-1.3,0.85,-0.7]],
 [21.3,24.84,[-3.6,1.6,4.4],[-2.9,1.35,3.2],[-1.4,0.7,-0.4],[-1.2,0.6,-0.6]],
 [24.84,27.3,[-4.6,1.7,8.6],[-4.75,1.68,8.45],[-8.0,1.1,4.1],[-8.0,1.05,4.1]],
 [27.3,30.06,[-5.4,1.55,7.6],[-6.3,1.4,6.6],[-7.7,1.05,4.15],[-7.8,1.0,4.15]],
 [30.06,32.5,[2.9,1.7,6.4],[1.6,1.6,5.6],[0.9,0.85,1.6],[0.3,0.8,0.7]],
 [32.5,35.36,[1.15,1.3,4.9],[1.0,1.22,4.55],[0.0,0.65,0.1],[0.0,0.6,0.1]],
 [35.36,38.0,[-5.6,1.9,6.4],[-4.4,1.8,5.8],[-3.0,1.0,1.0],[-2.4,0.95,0.8]],
 [38.0,40.84,[-4.2,1.6,5.0],[-3.5,1.45,4.1],[-1.7,0.75,0.0],[-1.5,0.7,-0.2]],
 [40.84,44.32,[4.8,2.6,8.6],[3.2,3.1,10.2],[-0.6,1.5,-0.4],[-0.8,1.7,-0.7]],
 [44.32,47.5,[-4.7,1.85,5.8],[-5.4,1.75,4.0],[-0.8,1.0,0.9],[-0.8,0.95,0.9]],
 [47.5,49.5,[2.4,2.0,7.4],[2.35,1.98,7.3],[-0.85,1.95,-0.4],[-0.85,1.9,-0.35]],
 [49.5,51.2,[-4.2,1.45,6.6],[-1.6,1.3,5.6],[-0.9,0.9,1.1],[-0.25,0.9,1.15]],
 [51.2,52.36,[1.15,1.5,4.9],[0.45,1.4,3.6],[-0.2,1.0,1.2],[-0.2,1.05,1.2]],
 [52.36,54.8,[0.8,1.6,5.6],[-1.8,1.6,5.2],[-0.6,1.05,1.0],[-2.6,1.2,0.9]],
 [54.8,57.06,[-1.2,1.65,5.0],[-1.7,1.6,4.2],[-3.1,1.25,0.9],[-3.15,1.3,0.9]],
 [57.06,59.32,[-1.55,1.62,3.6],[-1.6,1.6,3.5],[-3.25,1.42,0.9],[-3.25,1.42,0.9]],
 [59.32,62.36,[-1.6,1.6,3.7],[-1.5,1.75,4.3],[-3.2,1.9,0.7],[-3.25,1.42,0.9]],
 [62.36,65.0,[-3.4,1.5,5.4],[0.6,1.5,5.6],[-1.8,1.0,1.15],[0.1,1.0,1.15]],
 [65.0,67.5,[0.5,1.9,6.4],[0.2,2.6,9.6],[-0.7,1.4,0.6],[-0.7,1.6,-0.2]],
 [67.5,69.8,[3.3,1.8,6.6],[2.7,1.75,5.6],[1.0,1.1,1.1],[1.0,1.1,1.1]],
 [69.8,70.89,[1.2,2.6,10.0],[0.6,3.8,13.2],[-0.4,1.6,-0.8],[-0.4,1.8,-1.2]],
];
function kamera(t){
  for(const [a,b,p0,p1,l0,l1] of SHOT){
    if((t>=a&&t<b)||(t>=70.88&&b===70.89)){
      const u=clamp((t-a)/(b-a)),ue=u*u*(3-2*u)*0.7+u*0.3;
      camera.position.set(lerp(p0[0],p1[0],ue),lerp(p0[1],p1[1],ue),lerp(p0[2],p1[2],ue));
      // tersentak: batuk, cangkul kena tanah, mangga mendarat
      let sentak=0;
      for(const s of [13.35,13.95,49.58]) sentak+=denyut(t,s,s+0.32);
      if(t>=33.14&&t<34.9) sentak+=Math.max(0,Math.sin(t*2*Math.PI*1.6))*0.5;
      camera.position.y+=Math.sin(t*90)*0.03*Math.min(sentak,1);
      camera.position.x+=Math.cos(t*77)*0.022*Math.min(sentak,1);
      camera.lookAt(lerp(l0[0],l1[0],ue),lerp(l0[1],l1[1],ue),lerp(l0[2],l1[2],ue));
      return;}}
}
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
  kamera(t);
  for(const tok of Object.values(A)) tok.root.visible=false;
  const malam=dalam(t,[[12.38,18.72]]);
  // --- tokoh per kejadian ---
  if(t<12.38){ // masa kini: dua tetangga
    const poseM=t<2.62?'mbahTua_tunjuk':t<5.54?'mbahTua_senyum':t<8.9?'mbahTua_bawah':'mbahTua_lambai';
    const poseB=t<2.62?'budiDewasa_bawah':t<5.54?'budiDewasa_dada':t<8.9?'budiDewasa_senyum':'budiDewasa_lambai';
    taruh(A.mbahTua,t,-1.95,1.2,poseM);
    taruh(A.budiDewasa,t,2.45,1.55,poseB);
  } else if(malam){ // batuk malam-malam, Bu Tini dengar dari dapur
    if(t<15.0){
      const batuk=denyut(t,13.3,14.9);
      taruh(A.mbahTua,t,-5.6,-1.55,batuk>0.25?'mbahTua_dada':'mbahTua_bawah',
        {condong:batuk*0.14,bob:-batuk*0.05});
    } else {
      taruh(A.buTini,t,5.7,-1.75,t<17.1?'buTini_kaget':'buTini_raih',
        {condong:-0.06});
      taruh(A.mbahTua,t,-5.6,-1.55,'mbahTua_bawah',{skala:0.92});
    }
  } else if(t<24.84){ // kilas balik: Mbah muda menanam sendiri
    const condong=t>=20.24?0.16+Math.sin(t*2*Math.PI*0.9)*0.06:0.04;
    taruh(A.mbahMuda,t,-2.15,0.45,t<20.24?'mbahMuda_raih':'mbahMuda_bawah',{condong});
  } else if(t<30.06){ // bibit dibeli di pasar lima ribu
    taruh(A.penjual,t,-9.0,3.45,t<27.3?'penjual_tunjuk':'penjual_senyum');
    taruh(A.mbahMuda,t,-7.15,4.85,t<27.3?'mbahMuda_raih':t<28.52?'mbahMuda_tunjuk':'mbahMuda_atas');
  } else if(t<35.36){ // Budi kecil kelas enam SD menggali lubangnya
    jalanKe(A.budiKecil,t,[[30.06,1.15,3.6],[31.6,0.8,1.7],[32.5,0.45,0.4],[35.36,0.45,0.4]],
      'budiKecil','budiKecil_raih',
      {condong:t>=33.14?0.2+Math.sin(t*2*Math.PI*1.6)*0.1:0,langkah:11});
    taruh(A.mbahMuda,t,-2.9,1.35,t<33.14?'mbahMuda_dada':'mbahMuda_tunjuk');
  } else if(t<41.8){ // menyiram setiap sore, gayung merah retak
    const p=jalanKe(A.mbahMuda,t,[[35.36,-3.6,2.0],[36.84,-2.15,0.55],[41.8,-2.15,0.55]],
      'mbahMuda','mbahMuda_raih',
      {condong:t>=36.84?0.1+Math.sin(t*2*Math.PI*0.8)*0.05:0});
    gayung.visible=true; gayung.scale.setScalar(0.9);
    gayung.position.set(p.x+0.52,0.86+Math.sin(t*2*Math.PI*0.8)*0.07,p.z+0.3);
    gayung.rotation.z=-0.75+Math.sin(t*2*Math.PI*0.8)*0.28;
    taruh(A.budiKecil,t,0.9,1.9,'budiKecil_senyum');
  } else if(t<52.36){ // anak-anak akrab, berteduh, mangga jatuh direbut
    taruh(A.mbahTua,t,-3.7,-0.3,t<47.5?'mbahTua_senyum':'mbahTua_bawah',{skala:0.95});
    const awal=[[3.2,2.8],[3.9,2.2],[2.6,3.4]];
    const teduh=[[-1.9,1.6],[-0.6,2.1],[0.45,1.5]];
    const tujuan=[[-0.2,1.28],[-1.15,1.35],[0.4,1.2]]; // anak1 paling cepat
    const mulai=[49.62,49.88,49.8], sampai=[51.12,51.25,51.2];
    const nama=['anak1','anak2','anak3'];
    nama.forEach((n,i)=>{
      const tok=A[n];
      if(t<44.32){ // berlari datang ke pohon
        jalanKe(tok,t,[[40.84,awal[i][0],awal[i][1]],[43.4,teduh[i][0],teduh[i][1]],[44.32,teduh[i][0],teduh[i][1]]],
          n,n+'_senyum',{langkah:11});
      } else if(t<49.5){ // berteduh, lalu menengadah mangga goyang
        const duduk=1-ramp(t,48.2,49.0);
        taruh(tok,t,teduh[i][0],teduh[i][1],
          t<47.5?n+'_senyum':n+'_atas',{duduk,condong:-0.05*(1-duduk)});
      } else { // berebut: badan duluan, lengan/kaki terlambat, bayangan akhir
        const u=ramp(t,mulai[i],sampai[i]),uL=ramp(t-0.09,mulai[i],sampai[i]);
        const x=lerp(teduh[i][0],tujuan[i][0],u),z=lerp(teduh[i][1],tujuan[i][1],u);
        const xL=lerp(teduh[i][0],tujuan[i][0],uL),zL=lerp(teduh[i][1],tujuan[i][1],uL);
        const lari=t>=mulai[i]&&t<sampai[i];
        const kaget=denyut(t,49.55,49.95);
        let pose=n+'_bawah';
        if(lari)pose=n+'_jalan_'+(Math.floor((t-0.09)*11)%8);
        if(i===0&&t>=51.45)pose='anak1_atas';
        if(i!==0&&t>=51.45)pose=n+'_tunjuk';
        let bob=-0.2*(1-ramp(t,49.55,49.85))+kaget*0.09;
        if(lari)bob+=-Math.abs(Math.cos((t-0.09)*Math.PI*5.5))*0.055;
        if(i===0)bob-=denyut(t,51.12,51.5)*0.16;
        if(i===0&&t>=51.5)bob+=Math.abs(Math.sin((t-51.5)*Math.PI*2.2))*0.06;
        taruh(tok,t,x,z,pose,{bob,lagX:(xL-x)*0.85,lagZ:(zL-z)*0.85,
          condong:(lari?0.13:0)+kaget*0.05*(i-1)});
        tok.bidang.scale.y=1-denyut(t,51.12,51.5)*(i===0?0.14:0);
      }
    });
  } else if(t<62.36){ // nggak pernah marah, dialog close-up
    let pose='mbahTua_senyum';
    if(t>=54.8&&t<57.06)pose='mbahTua_tunjuk';
    if(t>=57.06)pose=(Math.sin(t*9)+Math.sin(t*5.3)>0)?'mbahTua_bicara':'mbahTua_tunjuk';
    if(t>=60.92)pose=(Math.sin(t*9)>0)?'mbahTua_bicara':'mbahTua_bawah';
    taruh(A.mbahTua,t,-3.25,0.9,pose,
      {condong:t>=60.92?Math.sin(t*7)*0.05:0.02}); // geleng jangan dilempari
    const anakPos=[[0.25,1.3],[-0.55,1.45],[0.95,1.25]];
    ['anak1','anak2','anak3'].forEach((n,i)=>
      taruh(A[n],t,anakPos[i][0],anakPos[i][1],
        i===0?'anak1_atas':n+'_senyum'));
  } else if(t<65.0){ // anak-anak ingat pesan, mengangguk
    taruh(A.mbahTua,t,-3.25,0.9,'mbahTua_senyum');
    const anakPos=[[-1.7,1.25],[-0.5,1.45],[0.7,1.25]];
    ['anak1','anak2','anak3'].forEach((n,i)=>
      taruh(A[n],t,anakPos[i][0],anakPos[i][1],n+'_senyum',
        {bob:-Math.abs(Math.sin(t*3.2+i*1.1))*0.035})); // angguk
  } else if(t<67.5){ // sampai mereka dewasa
    taruh(A.galih,t,-1.9,1.1,'galih_senyum');
    taruh(A.nadia,t,-0.5,1.35,'nadia_lambai');
    taruh(A.budiDewasa,t,0.95,1.1,'budiDewasa_dada');
    taruh(A.mbahTua,t,-3.4,0.7,'mbahTua_senyum',{skala:0.95});
  } else { // Pak Budi sendiri punya anak, penutup
    taruh(A.budiDewasa,t,0.5,1.15,t<69.8?'budiDewasa_senyum':'budiDewasa_lambai');
    taruh(A.buTini,t,1.35,1.3,'buTini_senyum');
    taruh(A.anakBudi,t,0.95,1.85,'budiKecil_atas',{bob:Math.abs(Math.sin(t*4.5))*0.04});
    taruh(A.mbahTua,t,-2.9,1.0,'mbahTua_lambai');
    if(t>=69.8){taruh(A.galih,t,-0.6,1.5,'galih_lambai');
                taruh(A.nadia,t,0.35,1.7,'nadia_senyum');}
  }
  if(!dalam(t,[[35.36,41.8]])) gayung.visible=false;
  // --- matahari rendah satu, menerangi tokoh juga ---
  const sore=dalam(t,[[35.36,41.8]]);
  matahari.position.set(malam?11:-14,malam?8.5:5.6,-19);
  sunBall.material.color.set(malam?0xf4f1de:0xffd93b);
  sunLight.position.set(malam?8:-10,malam?9:7.5,6);
  sunLight.intensity=malam?0.75:2.45;
  sunLight.color.set(sore?0xffd9a0:malam?0xbcd3ff:0xfff2d8);
  scene.background.set(malam?0x2b3a67:sore?0x8fd0e8:0x79d4f7);
  lampuDapur.visible=malam;
  awan.position.x=((t*0.14)%3)-1.5;
  hangatEl.style.opacity=(sore?0.14:dalam(t,[[18.72,30.06]])?0.1:0).toFixed(3);
  // --- layout terkunci, kilas balik tanpa tenda/pawon, pagar utuh ---
  tenda.visible=false; kursiBawa.visible=false; tangga.visible=false;
  gergaji.visible=false; roboh.visible=false;
  tungkuList.forEach(tk=>tk.g.visible=false);
  keranjang.forEach(k=>k.g.visible=false);
  keranjangBawahPohon.g.visible=false;
  tiangPagar.forEach(p=>p.rotation.z=0);
  relPagar.forEach(r=>r.visible=true);
  lapak.visible=dalam(t,[[24.84,30.06]]);
  // pohon tumbuh dari bibit di titik yang sama
  const skalaPohon=kunci(t,[[0,1],[18.72,1],[19.4,0.08],[24.84,0.1],[30.06,0.16],
    [35.36,0.3],[41.8,0.7],[44.88,1],[70.89,1]]);
  pohon.visible=skalaPohon>0.17;
  pohon.scale.setScalar(Math.max(skalaPohon,0.001));
  pohon.rotation.z=Math.sin(t*1.7)*0.006;
  buahPohon.scale.setScalar(ramp(t,43.5,45.5));
  bayanganKanopi.visible=skalaPohon>0.5;
  bibit.visible=dalam(t,[[18.72,41.8]]);
  bibit.scale.setScalar(kunci(t,[[18.72,1.15],[24.84,1.3],[30.06,1.4],[35.36,2.0],[41.8,2.6]]));
  if(dalam(t,[[24.84,30.06]])){ // bibit di lapak, lalu diangkat pembeli
    const u=ramp(t,28.52,29.4);
    bibit.position.set(lerp(-8.05,-7.15,u),lerp(0.88,0.75,u),lerp(4.05,4.6,u));
  } else bibit.position.set(POHON_X,0,POHON_Z);
  lubang.visible=dalam(t,[[32.5,41.8]]); gundukan.visible=lubang.visible;
  if(lubang.visible){const s=0.4+0.6*ramp(t,33.14,34.9);lubang.scale.set(s,1,s);}
  keranjangBibit.g.visible=dalam(t,[[24.84,30.06]]);
  keranjangBibit.g.position.set(-8.05,0.88,4.05);keranjangBibit.g.scale.setScalar(0.5);
  keranjangBibit.isi.scale.setScalar(0.2);
  koin.visible=dalam(t,[[27.3,29.2]]);
  if(koin.visible){const u=ramp(t,28.04,28.52);
    koin.position.set(lerp(-7.55,-8.35,u),1.15+Math.sin(u*Math.PI)*0.12,lerp(4.55,3.95,u));}
  // cangkul menggali pas kata menggali, tanah beterbangan
  cangkul.visible=dalam(t,[[30.06,35.36]]);
  if(cangkul.visible){
    const ayun=t>=33.14&&t<34.9?Math.sin(t*2*Math.PI*1.6)*0.5:0.12;
    const px=kunci(t,[[30.06,1.15],[31.6,0.8],[32.5,0.45],[35.36,0.45]]);
    const pz=kunci(t,[[30.06,3.6],[31.6,1.7],[32.5,0.4],[35.36,0.4]]);
    cangkul.position.set(px+0.5,0.12,pz+0.15);
    cangkul.rotation.set(0,-0.7,ayun);
  }
  serbuk.forEach((s,i)=>{
    const aktif=t>=33.14&&t<34.9;
    s.visible=aktif;
    if(aktif){const u=((t-33.14)*1.6+i*0.13)%1;
      s.material.color.set(0x6b4426);
      s.position.set(-0.15+Math.cos(i*2.4)*u*0.55,0.15+Math.sin(u*Math.PI)*0.6,
                     -0.7+Math.sin(i*2.4)*u*0.45);
      s.scale.setScalar(1.6);}
  });
  airSiraman.forEach((a,i)=>{
    if(dalam(t,[[36.84,40.84]])){
      const u=(t*1.4+i*0.09)%1;
      a.visible=true;
      a.position.set(-1.55+u*0.65,0.9-u*u*0.85,0.85-u*0.9+Math.sin(i*7)*0.1);
    } else a.visible=false;
  });
  // satu mangga: goyang di cabang, jatuh pas kata jatuh, mendarat berdebu,
  // diambil anak1 paling cepat lalu diangkat (cara uji 5 detik)
  manggaJatuh.visible=dalam(t,[[47.5,62.36]]);
  if(t<49.04){
    manggaJatuh.position.set(-0.2+Math.sin(t*2.6)*0.05,2.9+Math.sin(t*3.4)*0.03,1.35);
    manggaJatuh.rotation.z=Math.sin(t*2.6)*0.3;
  } else if(t<49.55){
    const u=clamp((t-49.04)/0.51);
    manggaJatuh.position.set(-0.2,2.9-u*u*2.75,1.35-u*0.25);
    manggaJatuh.rotation.z=u*2.2;
  } else if(t<51.12){
    const pantul=Math.abs(Math.sin((t-49.55)*Math.PI*3.2))*0.16*Math.exp(-(t-49.55)*2.6);
    manggaJatuh.position.set(-0.2+Math.min((t-49.55)*0.05,0.04),0.16+pantul,1.1);
    manggaJatuh.rotation.z=2.2+(t-49.55)*1.5;
  } else if(t<51.55){
    const u=ramp(t,51.12,51.55);
    manggaJatuh.position.set(lerp(-0.16,0.02,u),lerp(0.14,1.24,u),1.3);
    manggaJatuh.rotation.z=lerp(2.2,0.15,u);
  } else {
    manggaJatuh.position.set(0.02,1.24+Math.abs(Math.sin((t-51.5)*Math.PI*2.2))*0.05,1.3);
    manggaJatuh.rotation.z=0.15+Math.sin(t*4)*0.08;
  }
  debu.forEach((d,i)=>{
    const u=clamp((t-49.55)/0.55), aktif=(t>=49.55&&t<50.1);
    d.visible=aktif;
    if(aktif){
      d.position.set(-0.2+Math.cos(i*1.05)*(0.15+u*0.55),0.16+u*0.22,
                     1.1+Math.sin(i*1.05)*(0.12+u*0.4));
      d.scale.setScalar(0.35+u*0.8); d.scale.y=0.4;
      d.material.opacity=0.5*(1-u);
    }
  });
  rumahMbah.engsel.rotation.y=-kunci(t,[[0,0.7],[12.38,0.7],[13.2,0.15],
    [18.72,0.15],[19.4,0.7],[70.89,0.7]])*1.85;
  daunJatuh.forEach((d,i)=>{
    let op=0;
    if(i<7&&t>=44.32&&t<62.36){const u=((t-44.32)/9+i*0.09)%1;op=1-u;
      d.position.set(POHON_X-1.6+(i%9)*0.42+Math.sin(t*3+i*1.7)*0.35,
        3.6-u*3.45,POHON_Z+0.6+((i*37)%10)*0.16);}
    d.visible=op>0.02; d.rotation.set(t*2.6+i,t*1.9+i*2,t*2.2);});
  subtitle(t);
  renderer.render(scene,camera);
};
semuaSpriteSiap.then(() => { window.setTime(0); window.siap = true; });
"""

# ---------- sprite tokoh: karakter baru v5 + terkunci ----------
# Tokoh baru dipanggil sendiri-sendiri dari KARAKTER_BARU lewat
# karakter_baru.rig (WAJIB, bukan B.rig langsung) supaya leher/pinggang/
# sambungan mulus tidak terlihat potongannya saat bergerak. Mbah tua +
# Pak Budi dewasa terkunci memakai B.rig apa adanya, tidak digambar ulang.
# Pose depan berganti per kalimat + siklus jalan samping 8 rangka.
POSE_DEPAN = {
    # nama: (lengan_kanan, siku_kanan, lengan_kiri, siku_kiri, kepala, mulut)
    "bawah":  (8, 14, -8, 14, 0, "netral"),
    "tunjuk": (46, 16, -10, 20, -4, "netral"),
    "atas":   (118, 14, -16, 24, -6, "senyum"),
    "dada":   (24, 82, -22, 76, 3, "netral"),
    "raih":   (62, 24, -14, 30, -5, "netral"),
    "senyum": (18, 34, -16, 30, 4, "senyum"),
    "kaget":  (70, 52, -62, 48, -3, "kaget"),
    "bicara": (46, 34, -12, 24, -3, "buka"),
    "lambai": (122, 42, -12, 20, 5, "senyum"),
}
# tokoh: (awalan sprite, nama KARAKTER_BARU atau kode terkunci, jalan?)
TOKOH = [
    ("mbahTua", "16", False), ("budiDewasa", "34", False),
    ("mbahMuda", "Mbah Painem muda", True), ("budiKecil", "Budi kecil (SD)", True),
    ("buTini", "Bu Tini", False), ("anak1", "Anak kampung 1", True),
    ("anak2", "Anak kampung 2", True), ("anak3", "Anak kampung 3", True),
    ("penjual", "Ibu pawon", False), ("galih", "Galih", False),
    ("nadia", "Nadia", False),
]

def _putar(svg, nama, sudut):
    def ganti(m):
        return (f'<g data-bagian="{nama}" data-px="{m.group(1)}" '
                f'data-py="{m.group(2)}" transform="rotate({sudut} {m.group(1)} {m.group(2)})">')
    return re.sub(rf'<g data-bagian="{nama}" data-px="(-?[\d.]+)" data-py="(-?[\d.]+)">',
                  ganti, svg, count=1)

def _mulut(svg, nama):
    if nama != "netral":
        svg = svg.replace(f'<g data-mulut="{nama}" opacity="0">',
                          f'<g data-mulut="{nama}">')
        svg = svg.replace('<g data-mulut="netral">',
                          '<g data-mulut="netral" opacity="0">')
    return svg

def buat_sprite(br):
    import math
    for jalur in (ROOT, pathlib.Path.home() / "workspace/toonai-tes",
                  pathlib.Path.home() / "workspace/naskah-hajatan-mangga/render"):
        if str(jalur) not in sys.path:
            sys.path.insert(0, str(jalur))
    import bangun as B
    from karakter_baru import KARAKTER_BARU, rig as rig_baru, _gabung_grup
    def rig_terkunci(c, sudut, **kw):
        # tokoh terkunci tidak digambar ulang; hanya grup lengan
        # kulit+baju digabung (perbaikan v5) supaya baju dan tangan
        # tidak terpisah saat pose diputar count=1
        svg = B.rig(c, sudut, **kw)
        for nama in ("lengan_kanan", "lengan_kiri",
                     "siku_kanan", "siku_kiri", "siku"):
            svg = _gabung_grup(svg, nama)
        return svg
    page = br.new_page(viewport={"width": 520, "height": 720})
    sprite = {}
    def jepret(nama, isi):
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-260 -700 520 720" '
               'width="520" height="720">' + B.defs + B.defs_c + B.defs_r + B.filt
               + isi + "</svg>")
        page.set_content('<body style="margin:0;background:transparent">' + svg + "</body>")
        png = page.screenshot(omit_background=True)
        sprite[nama] = "data:image/png;base64," + base64.b64encode(png).decode()
    for awalan, kunci_tokoh, jalan in TOKOH:
        if kunci_tokoh in ("16", "34"):
            c = next(x for x in B.KAR if x["id"] == kunci_tokoh)
            rig = rig_terkunci
        else:
            c = next(x for x in KARAKTER_BARU if x["nama"] == kunci_tokoh)
            rig = rig_baru
        for nama_pose, (lk, sk, lki, ski, kepala, mulut) in POSE_DEPAN.items():
            svg = rig(c, "depan", tangan=True)
            svg = _putar(svg, "lengan_kanan", -lk)
            svg = _putar(svg, "siku_kanan", -sk)
            svg = _putar(svg, "lengan_kiri", -lki)
            svg = _putar(svg, "siku_kiri", -ski)
            svg = _putar(svg, "kepala", kepala)
            jepret(f"{awalan}_{nama_pose}", _mulut(svg, mulut))
        if jalan:
            for k in range(8):
                ph = k / 8 * 2 * math.pi
                s, co = math.sin(ph), math.cos(ph)
                svg = rig(c, "samping")
                svg = _putar(svg, "kaki_dekat", -26 * s)
                svg = _putar(svg, "kaki_jauh", 26 * s)
                svg = _putar(svg, "lutut_dekat", 8 + 38 * max(0, -co))
                svg = _putar(svg, "lutut_jauh", 8 + 38 * max(0, co))
                svg = _putar(svg, "lengan", 22 * s)
                svg = _putar(svg, "siku", -20 - 8 * s)
                svg = _putar(svg, "kepala", -3)
                jepret(f"{awalan}_jalan_{k}", svg)
    page.close()
    print("sprite tokoh jadi:", len(sprite), flush=True)
    return sprite

def halaman(sprite):
    baris = json.dumps(muat_baris(), ensure_ascii=False)
    html = HTML.replace("__BARIS__", baris)
    js2 = JS2.replace("__SPRITE__", json.dumps(sprite))
    # sisipkan JS2 sebelum penutup script terakhir
    idx = html.rfind("</script>")
    return html[:idx] + js2 + html[idx:]

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    # three.module.js + three.core.js harus di samping scene.html
    for nama in ("three.module.js", "three.core.js"):
        if not (ROOT / nama).exists():
            for asal in (pathlib.Path.home() / "workspace/your_files/ciri-khas-kita/trailer" / nama,):
                if asal.exists():
                    (ROOT / nama).write_bytes(asal.read_bytes())
                    break
    scene_html = ROOT / "scene-babak2-latar3d-v3.html"
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("playwright tidak ada")
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--allow-file-access-from-files",
                                      "--use-gl=swiftshader",
                                      "--enable-unsafe-swiftshader"])
        sprite = buat_sprite(br)
        scene_html.write_text(halaman(sprite), encoding="utf-8")
        page = br.new_page(viewport={"width": W, "height": Hh})
        page.on("pageerror", lambda e: print("pageerror:", e, flush=True))
        page.goto(scene_html.as_uri())
        page.wait_for_function("window.siap===true", timeout=60000)
        def frame(t):
            page.evaluate(f"window.setTime({t:.4f})")
            return page.screenshot()
        if mode == "sheet":
            from PIL import Image
            times = [1.3, 4.0, 7.2, 10.6, 13.7, 16.8, 20.0, 23.0, 26.0, 28.7,
                     31.3, 34.0, 36.7, 39.4, 42.6, 45.9, 48.5, 50.3, 51.8, 53.6,
                     55.9, 58.2, 60.8, 63.7, 66.2, 68.6, 70.3]
            imgs = []
            for t in times:
                im = Image.open(io.BytesIO(frame(t))).convert("RGB")
                im.save(ROOT / f"cek-babak2v3-frame-{t:05.1f}.png")
                imgs.append(im.resize((640, 360)))
                print("frame sheet", t, flush=True)
            sheet = Image.new("RGB", (640 * 5, 360 * 6), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 5) * 640, (i // 5) * 360))
            sheet.save(ROOT / "sheet-babak2-latar3d-v3-cek.jpg", quality=90)
            print("sheet jadi:", ROOT / "sheet-babak2-latar3d-v3-cek.jpg")
            br.close()
            return
        if mode == "chunk":
            idx = int(sys.argv[2])
            n_total = round(DUR * FPS)
            per = -(-n_total // 8)
            mulai, selesai = idx * per, min(n_total, (idx + 1) * per)
            keluar = ROOT / f"babak2-v3-chunk{idx}.mp4"
            ff = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe",
                 "-framerate", str(FPS), "-i", "-", "-an",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                 "-preset", "medium", str(keluar)], stdin=subprocess.PIPE)
            for k in range(mulai, selesai):
                ff.stdin.write(frame(k / FPS))
                if k % 100 == 0:
                    print(f"chunk{idx} frame {k}/{selesai}", flush=True)
            ff.stdin.close()
            if ff.wait():
                sys.exit("ffmpeg chunk gagal")
            br.close()
            print("chunk jadi:", keluar)
            return
        sys.exit("mode tidak dikenal: " + mode)

def gabung():
    daftar = ROOT / "babak2-v3-chunks.txt"
    daftar.write_text("".join(
        f"file '{ROOT / f'babak2-v3-chunk{i}.mp4'}'\n" for i in range(8)),
        encoding="utf-8")
    keluar = ROOT / "babak2-latar3d-v3.mp4"
    perintah = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat",
                "-safe", "0", "-i", str(daftar), "-i", str(VO)]
    if MUSIK.exists():
        perintah += ["-i", str(MUSIK), "-filter_complex",
                     "[1:a]volume=1.3[vo];[2:a]volume=0.14,afade=t=out:st=67.5:d=3[m];"
                     "[vo][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                     "-map", "0:v", "-map", "[a]"]
    else:
        perintah += ["-map", "0:v", "-map", "1:a"]
    perintah += ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                 "-t", str(DUR), str(keluar)]
    if subprocess.run(perintah).returncode:
        sys.exit("ffmpeg gabung gagal")
    print("video jadi:", keluar)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "gabung":
        gabung()
    else:
        main()
