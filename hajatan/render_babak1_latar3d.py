"""Render babak 1 LATAR-3D 'Demi Hajatan, Pohon Mangga Tetangga Ditebang' 1280x720.

Koreksi Bos 2026-12-31: "Latar 3d maksud ku" — yang 3D itu LATARNYA:
diorama low-poly three.js (rumah dua tetangga, pagar bambu per tiang, pohon
mangga detail bervolume, tenda, tungku, keranjang, tangga), kamera 3D
mengelilingi/mengikuti. TOKOH tetap karakter 2D terkunci bangun.py
(Mbah Painem 16_tua, Pak Budi 34_bapak) sebagai sprite berakting di ruang
3D, kaki menapak, bayangan di tanah, skala masuk akal — bukan chibi 3D.
Tambahan Bos: "yang nggak penting jangan dianimasikan semuanya ambil yang
penting tiru channel lain" — tokoh gaya boneka pose berganti per kalimat,
gerakan besar hanya kejadian penting (menggergaji, pohon tumbang, pagar
roboh, dialog, membagi keranjang, menyentuh tunggul), sisanya pose berubah
+ kamera bergerak + 22 potongan cepat ala RISATO/Pak Hendra.
LAYOUT TERKUNCI (perintah Bos 2026-12-31 18:25 WIB): tenda hajatan +
pawon (empat tungku) + meja prasmanan/kursi hajatan TETAP di SAMPING
rumah Pak Budi (sisi timur rumahnya), jangan diubah-ubah antarshot dan
jadi patokan babak berikutnya. Rumah Mbah + pohon mangga di halamannya,
pagar bambu batas, rumah Pak Budi, tenda+pawon tetap di samping rumahnya.
Kamera boleh bergerak, benda-benda itu tidak berpindah tempat.
Subtitle karaoke + musik lembut, tanpa papan nama/teks selain subtitle.
VO tempo tidak diubah. Pakai: python render_babak1_latar3d.py sheet | video
"""
import base64, io, json, pathlib, subprocess, sys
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
// ---------- tokoh 2D terkunci bangun.py sebagai sprite di latar 3D ----------
// Perintah Bos: "Latar 3d maksud ku" + "yang nggak penting jangan dianimasikan
// semuanya, ambil yang penting, tiru channel lain". Tokoh gaya boneka:
// pose berganti per kalimat, gerakan besar hanya kejadian penting
// (menggergaji, pohon tumbang, pagar roboh, dialog, membagi keranjang,
// menyentuh tunggul); sisanya pose berubah + kamera bergerak + potong cepat.
const SPRITE = __SPRITE__;
const texCache = {};
function teksturSprite(nama){
  if(!texCache[nama]){
    const img = new Image();
    img.src = SPRITE[nama];
    const tex = new THREE.Texture(img);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    img.onload = () => { tex.needsUpdate = true; };
    texCache[nama] = tex;
  }
  return texCache[nama];
}
function buatSpriteTokoh(tinggi){
  const grup = new THREE.Group(); scene.add(grup);
  const lebar = tinggi * 520 / 720;
  const geo = new THREE.PlaneGeometry(lebar, tinggi);
  geo.translate(0, tinggi/2 - tinggi*20/720, 0);   // origin di telapak kaki
  const bahan = new THREE.MeshStandardMaterial({transparent:true, alphaTest:0.08,
    side:THREE.DoubleSide, roughness:1, metalness:0});
  const bidang = new THREE.Mesh(geo, bahan);
  bidang.rotation.order = 'YXZ';
  bidang.castShadow = true;
  grup.add(bidang);
  const bayang = new THREE.Mesh(new THREE.CircleGeometry(0.58, 24),
    new THREE.MeshBasicMaterial({color:0x14532d, transparent:true, opacity:0.34,
      depthWrite:false}));
  bayang.rotation.x = -Math.PI/2; bayang.position.y = 0.02;
  bayang.scale.set(1, 0.55, 1);
  grup.add(bayang);
  return {root:grup, bidang, bahan, bayang, tinggi, namaKini:''};
}
const mbah = buatSpriteTokoh(1.9);
const budi = buatSpriteTokoh(2.02);
// muat semua sprite dulu supaya tokoh tidak hilang di frame pertama
const semuaSpriteSiap = Promise.all(Object.keys(SPRITE).map(nama =>
  new Promise(res => {
    const tex = teksturSprite(nama), img = tex.image;
    if (img.complete && img.naturalWidth) { tex.needsUpdate = true; res(); }
    else { img.onload = () => { tex.needsUpdate = true; res(); }; img.onerror = res; }
  })));
// pose berganti per kalimat (nama sprite dari rig bangun.py)
const LINI_MBAH=[[0,'mbah_tunjuk'],[6.0,'mbah_pinggang'],[10.8,'mbah_bawah'],
  [14.78,'mbah_tutup'],[16.76,'mbah_pinggang'],[18.78,'mbah_tunjuk'],
  [22.08,'mbah_tangan_atas'],[24.26,'mbah_ukur'],[30.0,'mbah_raih'],
  [32.86,'mbah_hitung'],[34.44,'mbah_bawah'],[40.38,'mbah_tunjuk'],
  [43.68,'mbah_dada'],[45.34,'mbah_tunjuk'],[47.95,'mbah_bawah'],
  [58.74,'mbah_sentuh']];
const LINI_BUDI=[[0,'budi_bawa'],[3.3,'budi_gergaji'],[5.95,'budi_bawa'],
  [8.3,'budi_tunjuk_tenda'],[10.8,'budi_bawa'],[14.78,'budi_dorong'],
  [16.76,'budi_bawa'],[18.4,'budi_lap'],[18.78,'budi_gergaji'],
  [22.54,'budi_tangan_atas'],[24.2,'budi_bawah'],[40.3,'budi_bawa'],
  [43.68,'budi_garuk'],[45.34,'budi_dada'],[46.52,'budi_angkat_bahu'],
  [48.94,'budi_pegang_tangga'],[54.8,'budi_genggam']];
function poseLini(t,lini){
  let kini=lini[0][1];
  for(const [waktu,nama] of lini) if(t>=waktu) kini=nama;
  return kini;
}
const JALUR_MBAH=[[0,-2.7,1.05,1.15],[10.75,-2.7,1.05,1.15],[13.2,-5.6,-2.1,-0.5],
  [14.69,-5.6,-2.1,-0.5],[14.7,-2.55,0.75,1.2],[24.19,-2.55,0.75,1.2],
  [24.2,-2.25,0.45,0.75],[29.95,-1.95,0.25,0.95],[34.34,-2.0,0.95,0.35],
  [36.6,-5.6,-2.1,-0.5],[37.04,-5.6,-2.1,-0.5],[37.05,-1.7,1.05,1.45],
  [39.8,3.5,1.7,1.15],[40.29,3.5,1.7,1.15],[40.3,-2.7,1.05,1.15],
  [48.89,-2.7,1.05,0.5],[51.5,-5.6,-2.1,-0.5],[54.79,-5.6,-2.1,-0.5],
  [54.8,-3.5,0.7,1.3],[58.6,-1.62,-0.28,1.35],[61.4,-1.62,-0.28,1.2]];
const JALUR_BUDI=[[0,3.1,1.6,-1.45],[3.3,0.3,0.3,-1.5],[5.94,0.3,0.3,-1.5],
  [5.95,0.6,0.8,1.2],[8.3,9.85,0.75,0.55],[10.75,9.85,0.75,0.2],[12.5,2.7,2.4,-0.9],
  [14.7,0.9,1.25,1.55],[16.75,0.9,1.25,1.55],[16.76,1.4,2.6,1.35],
  [18.2,8.8,0.35,-0.7],[18.77,8.8,0.35,-0.7],[18.78,0.3,0.3,-1.5],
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
  return {x,z,ry,jalan,kecepatan,dx,dz};}
function aturTokoh(tok,t,siapa,pos,namaPose){
  let nama=namaPose, balik=1, condong=0, goyangX=0, naik=0, bob=0;
  // jalan samping sungguhan: siklus kaki dari rig samping bangun.py
  if(pos.jalan){
    const rangka=Math.floor(t*1.35*8)%8;
    if(siapa==='mbah')
      nama=(t>=48.9?'mbah_jalan_sedih_':'mbah_jalan_')+rangka;
    else
      nama='budi_jalan_'+rangka;
    bob=-Math.abs(Math.cos(t*2*Math.PI*1.35))*0.045;
    // sprite samping menghadap kanan layar; balik bila jalan ke kiri layar
    const kananKamera=new THREE.Vector3();
    camera.getWorldDirection(kananKamera);
    kananKamera.crossVectors(kananKamera,new THREE.Vector3(0,1,0));
    const arahLayar=pos.dx*kananKamera.x+pos.dz*kananKamera.z;
    balik=arahLayar<0?-1:1;
  }
  // --- gerakan besar hanya kejadian penting ---
  if(siapa==='budi'&&dalam(t,[[3.3,5.95],[18.78,22.08]])){ // menggergaji
    goyangX=Math.sin(t*2*Math.PI*2.6)*0.07;
    condong=Math.sin(t*2*Math.PI*2.6)*0.045;}
  if(siapa==='mbah'&&dalam(t,[[30.0,32.86]])) // memetik: raih <-> masuk keranjang
    nama=(Math.sin(t*2*Math.PI*0.85)>0)?'mbah_raih':'mbah_masuk';
  if(siapa==='mbah'&&dalam(t,[[32.86,34.0]])) // menghitung tiga keranjang
    bob=-Math.abs(Math.sin(t*2*Math.PI*1.4))*0.035;
  if(siapa==='budi'&&dalam(t,[[46.52,47.95]])) // shrug dialog "Cuma buat hajatan"
    bob=Math.abs(Math.sin(t*2*Math.PI*1.8))*0.05;
  if(siapa==='budi'&&dalam(t,[[14.78,16.76]])) // mendorong pagar roboh
    condong=0.1+Math.sin(t*2*Math.PI*1.1)*0.03;
  if(siapa==='mbah'&&t>=58.6) nama='mbah_samping_sentuh'; // menyentuh tunggul
  if(siapa==='budi') naik=0.42*ramp(t,52.96,53.86)*(1-ramp(t,54.2,54.8)); // naik tangga
  const lompat=siapa==='budi'?denyut(t,22.54,23.3):0; // kaget pohon tumbang
  tok.root.position.set(pos.x+lompat*0.55, naik+lompat*0.3, pos.z);
  tok.bidang.position.set(goyangX, bob, 0);
  // billboard tegak menghadap kamera, kaki tetap menapak tanah 3D
  tok.bidang.rotation.y=Math.atan2(camera.position.x-pos.x, camera.position.z-pos.z);
  tok.bidang.rotation.z=condong;
  tok.bidang.scale.x=balik;
  tok.bayang.material.opacity=0.34/(1+naik+lompat*0.3);
  if(tok.namaKini!==nama){
    tok.namaKini=nama;
    tok.bahan.map=teksturSprite(nama);
    tok.bahan.needsUpdate=true;
    tok.bidang.customDepthMaterial=new THREE.MeshDepthMaterial({
      depthPacking:THREE.RGBADepthPacking, map:tok.bahan.map, alphaTest:0.08});
  }
}
// ---------- kamera 22 potongan, orbit/pan/push-in ----------
const SHOT=[
 [0,3.3,[8.2,3.4,10.2],[5.6,2.7,8.6],[-0.4,1.7,-0.4],[-0.6,1.6,-0.6]],
 [3.3,5.95,[2.9,1.8,4.6],[2.3,1.55,3.9],[-0.7,1.25,-0.8],[-0.75,1.2,-0.9]],
 [5.95,8.3,[3.2,2.8,10.6],[7.6,2.6,9.2],[8.2,1.5,-1.6],[10.9,1.5,-3.9]],
 [8.3,10.75,[7.0,2.0,6.0],[7.7,2.2,5.2],'budi','budi'],
 [10.75,14.7,[-8.6,4.4,11.2],[8.6,4.1,12.2],[0,1.4,-1.2],[1.4,1.4,-1.6]],
 [14.7,16.76,[5.6,2.1,6.8],[4.9,1.85,5.9],[1.35,1.0,0.9],[1.45,0.95,1.1]],
 [16.76,18.78,[5.6,2.9,8.8],[7.6,2.5,7.4],[9.6,0.85,0.1],[10.6,0.85,0.1]],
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
  kamera(t,posM,posB); // kamera dulu: sprite billboard menghadap kamera frame ini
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
  const tendaU=ramp(t,6.84,7.6);
  tenda.visible=tendaU>0.01;   // sekali berdiri, tetap di samping rumah
  tenda.scale.set(0.6+0.4*tendaU,0.18+0.82*tendaU,0.6+0.4*tendaU);
  // kursi dibawa Budi berjalan ke tenda
  if(dalam(t,[[5.95,8.3]])){
    kursiBawa.visible=true;
    kursiBawa.position.set(posB.x+Math.sin(posB.ry)*0.62,
      0.32+Math.abs(Math.sin(t*2*Math.PI*1.55))*0.06,posB.z+Math.cos(posB.ry)*0.62);
    kursiBawa.rotation.y=posB.ry;}
  else if(t>=8.3){kursiBawa.visible=true;
    kursiBawa.position.set(9.3,0,0.85);kursiBawa.rotation.y=0.2;}
  else kursiBawa.visible=false;
  // tungku dipindahkan satu-satu + uap + api
  tungkuList.forEach((tk,i)=>{
    const masuk=ramp(t,16.6+i*0.28,17.7+i*0.28);
    tk.g.visible=masuk>0.01;   // sekali masuk pawon, tetap di titik itu
    tk.g.position.x=tk.x;
    tk.g.position.z=tk.z+(1-masuk)*3.2;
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
  bayanganKanopi.visible=robohU<0.92;
  for(const m of matBayanganKanopi)m.opacity=m.userData.op*(1-robohU*0.88);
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
    gergaji.position.set(-0.18+ayun*0.55,1.04,0.62);
    gergaji.rotation.set(0,Math.PI,-0.06);gergaji.scale.setScalar(0.95);}
  else if(dalam(t,[[0,3.3],[40.3,43.26]])){
    gergaji.visible=true;
    gergaji.position.set(posB.x+Math.sin(posB.ry)*0.55,0.72,posB.z+Math.cos(posB.ry)*0.55);
    gergaji.rotation.set(0,posB.ry+1.2,-0.5);gergaji.scale.setScalar(0.95);}
  else if(dalam(t,[[43.26,46.5]])){
    gergaji.visible=t<46.2;
    gergaji.position.set(0.1,0.14,1.75);gergaji.rotation.set(0,0.4,0.05);gergaji.scale.setScalar(0.95);}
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
  subtitle(t);
  renderer.render(scene,camera);
};
semuaSpriteSiap.then(() => { window.setTime(0); window.siap = true; });
"""

# ---------- sprite tokoh 2D terkunci dari rig bangun.py ----------
# Pose berganti per kalimat + siklus jalan samping, dirender transparan dari
# kode yang sama dengan babak1-v2 (bangun.py tidak diubah, wajah/baju terkunci).
SPRITE_SPESIFIKASI = [
    # nama, kode, sudut, waktu contoh, indeks pemain di render_babak1_v2
    ("mbah_tunjuk", "16_tua", "depan", 2.0, 0),
    ("mbah_pinggang", "16_tua", "depan", 7.5, 0),
    ("mbah_bawah", "16_tua", "depan", 12.0, 0),
    ("mbah_tutup", "16_tua", "depan", 15.5, 0),
    ("mbah_tangan_atas", "16_tua", "depan", 23.0, 0),
    ("mbah_ukur", "16_tua", "depan", 26.0, 0),
    ("mbah_raih", "16_tua", "depan", 31.47, 0),
    ("mbah_masuk", "16_tua", "depan", 30.88, 0),
    ("mbah_hitung", "16_tua", "depan", 33.4, 0),
    ("mbah_dada", "16_tua", "depan", 44.5, 0),
    ("mbah_sentuh", "16_tua", "depan", 60.0, 0),
    ("budi_bawa", "34_bapak", "depan", 7.0, 1),
    ("budi_gergaji", "34_bapak", "depan", 4.8, 1),
    ("budi_tunjuk_tenda", "34_bapak", "depan", 9.5, 1),
    ("budi_dorong", "34_bapak", "depan", 15.9, 1),
    ("budi_lap", "34_bapak", "depan", 18.55, 1),
    ("budi_tangan_atas", "34_bapak", "depan", 23.0, 1),
    ("budi_bawah", "34_bapak", "depan", 30.0, 1),
    ("budi_garuk", "34_bapak", "depan", 44.8, 1),
    ("budi_dada", "34_bapak", "depan", 46.0, 1),
    ("budi_angkat_bahu", "34_bapak", "depan", 47.3, 1),
    ("budi_pegang_tangga", "34_bapak", "depan", 50.0, 1),
    ("budi_genggam", "34_bapak", "depan", 57.0, 1),
    ("mbah_samping_sentuh", "16_tua", "samping", 60.0, 2),
] + [(f"mbah_jalan_{k}", "16_tua", "samping", 37.3 + k / 10.8, 2) for k in range(8)] \
  + [(f"mbah_jalan_sedih_{k}", "16_tua", "samping", 55.2 + k / 10.8, 2) for k in range(8)] \
  + [(f"budi_jalan_{k}", "34_bapak", "samping", 0.5 + k / 10.8, 3) for k in range(8)]

def buat_sprite(br):
    for jalur in (ROOT, pathlib.Path.home() / "workspace/toonai-tes",
                  pathlib.Path.home() / "workspace/naskah-hajatan-mangga/gambar"):
        if str(jalur) not in sys.path:
            sys.path.insert(0, str(jalur))
    import render_babak1_v2 as V2
    B = V2.B
    page = br.new_page(viewport={"width": 520, "height": 720})
    sprite = {}
    for nama, kode, sudut, t, idx in SPRITE_SPESIFIKASI:
        st = V2.keadaan(t)
        pose = dict(st["poses"][idx], x=0, y=-672, balik=1)
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-260 -700 520 720" '
               'width="520" height="720">' + B.defs + B.defs_c + B.defs_r + B.filt
               + V2.tokoh(0, kode, sudut) + "</svg>")
        page.set_content('<body style="margin:0;background:transparent">' + svg + "</body>")
        page.evaluate("""(st) => {
          for (const id of ['lengan_mbah','rok_mbah','sepatu_mbah','lengan_budi','kaki_budi']) {
            const e = document.getElementById(id);
            if (e && st[id]) e.innerHTML = st[id];
          }
          document.querySelectorAll('[data-nama=bayangan]')
            .forEach(e => e.setAttribute('opacity', 0));
        }""", {k: st.get(k, "") for k in
               ("lengan_mbah", "rok_mbah", "sepatu_mbah", "lengan_budi", "kaki_budi")})
        page.evaluate(V2.JS_POSE, [pose])
        png = page.screenshot(omit_background=True)
        sprite[nama] = "data:image/png;base64," + base64.b64encode(png).decode()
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
    scene_html = ROOT / "scene-latar3d-v2.html"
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
            times = [1.8, 4.8, 7.4, 9.4, 12.6, 15.9, 17.9, 20.6,
                     23.0, 25.6, 28.8, 33.2, 35.8, 38.8, 42.2, 44.8,
                     47.3, 48.4, 50.6, 53.4, 57.2, 60.2]
            imgs = []
            for t in times:
                im = Image.open(io.BytesIO(frame(t))).convert("RGB")
                im.save(ROOT / f"cek-latar3d-v2-frame-{t:05.1f}.png")
                imgs.append(im.resize((640, 360)))
                print("frame sheet", t, flush=True)
            sheet = Image.new("RGB", (640 * 4, 360 * 6), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
            sheet.save(ROOT / "sheet-babak1-latar3d-v2-cek.jpg", quality=90)
            print("sheet jadi:", ROOT / "sheet-babak1-latar3d-v2-cek.jpg")
            br.close()
            return
        keluar = ROOT / "babak1-latar3d-v2.mp4"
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
