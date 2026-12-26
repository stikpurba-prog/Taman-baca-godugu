// Map Desa Godugu v5 — video mulus 30fps anti-glitch + sumur/prop dipindah dari jalan
// Map Desa Godugu v4 — 28 tokoh hidup Diam/Jalan/Lambai + motor PCX/CRF
// + video keliling desa (perintah Bos 2026-12-25: "Gass", "Bawa aku keliling deso ne").
// Basis v3 langit 3 mode + lahan kosong diisi, tata v2 dipertahankan.
// (perintah Bos 2026-12-25: "Langit nya", "Matahari bulan",
// "Bintang , hujan", "Masih banyak yang kosong ya").
// Tata jalan/rumah mepet/logika v2 DIPERTAHANKAN persis.
// Langit 3 mode: pagi (matahari + bulan pucat berlawanan, awan
// berlapis, burung jauh), malam (bintang + bulan terang + lampu
// desa menyala), hujan (awan gelap, rintik, genangan + riak).
// Lahan kosong diisi logika kampung: rumah warga tambahan mepet
// gang, musholla lingkungan, kebun singkong/pisang berbaris,
// kolam ikan, kandang kecil, jemuran, tumpukan kayu, gerobak,
// sumur, pagar hidup, sawah selatan, pohon lebih rapat.
//
// LOGIKA KAMPUNG ASLI:
// - Gapura GODUGU = pintu masuk utara di jalan utama; jalan utama
//   lurus gapura -> tengah desa -> keluar selatan lewat sawah.
// - Balai/masjid/sekolah/pasar lahan luas di tengah, empat kuadran
//   persimpangan utama, muka + gerbang + apron parkir menghadap
//   jalan timur-barat tengah (dekat jalan utama, mudah dijangkau).
// - Warung Mbak Warti di persimpangan gang barat x jalan tengah,
//   warkop Pak Rusdi di persimpangan jalan utama x gang selatan:
//   warung di titik ramai.
// - Rumah keluarga mepet gang barat/timur/selatan, muka langsung ke
//   jalan, pagar depan nempel bahu jalan, halaman depan pendek,
//   antar rumah tetap berjarak (tidak berdempetan).
// - Gang barat-selatan-timur membentuk ring nyambung ke jalan
//   tengah; tidak ada jalan putus/buntu tanpa tujuan.
// - Sawah di pinggir selatan dekat keluar desa + sungai barat laut;
//   kandang hewan belakang rumah barat dekat sawah/tegalan;
//   lapangan di pinggir timur ujung jalan tengah; taman danau
//   dekat sungai; hutan+gunung jauh utara; pos ronda dekat gapura.
// Sekolah = KANDIDAT menunggu nilai Bos (belum cocok, belum lock).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const VIDEO_MODE = new URLSearchParams(location.search).has('video');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = !new URLSearchParams(location.search).has('noshadow'); // v5 bayangan tersnap anti-flicker
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false; // v5: update bayangan berkala, anti-flicker + enteng
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x9fd0ee);
scene.fog = new THREE.Fog(0xd8ecf2, 220, 850);
const camera = new THREE.PerspectiveCamera(46, innerWidth / innerHeight, 0.5, 1600);

const hemi = new THREE.HemisphereLight(0xdff2ff, 0x6a8f5a, 0.95); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xfff2d8, 2.4);
sun.position.set(160, 230, 90);
sun.castShadow = true;
sun.shadow.mapSize.set(512, 512);
sun.shadow.camera.left = -58; sun.shadow.camera.right = 58;
sun.shadow.camera.top = 58; sun.shadow.camera.bottom = -58;
sun.shadow.camera.near = 20; sun.shadow.camera.far = 420; sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.06;
scene.add(sun);

function canvasTex(draw, w = 512, h = 512, rx = 1, ry = 1) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 2;
  return t;
}
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

// ================= LANGIT v3: kubah gradasi + matahari/bulan/bintang/awan/hujan
const skyUniforms = {
  topColor: { value: new THREE.Color(0x2f7fd0) },
  midColor: { value: new THREE.Color(0x7fc0ea) },
  horizonColor: { value: new THREE.Color(0xdff3f7) },
  sunDir: { value: new THREE.Vector3(0.45, 0.34, -0.82).normalize() },
  sunGlow: { value: 0.55 },
};
const skyDome = new THREE.Mesh(new THREE.SphereGeometry(1050, 32, 18),
  new THREE.ShaderMaterial({
    uniforms: skyUniforms, side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position);
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `uniform vec3 topColor, midColor, horizonColor, sunDir;
      uniform float sunGlow; varying vec3 vDir;
      void main(){ float h = clamp(vDir.y, -0.08, 1.0);
        vec3 col = mix(horizonColor, midColor, smoothstep(0.0, 0.22, h));
        col = mix(col, topColor, smoothstep(0.18, 0.75, h));
        float s = max(dot(normalize(vDir), normalize(sunDir)), 0.0);
        col += vec3(1.0, 0.82, 0.52) * (pow(s, 90.0) * 0.55 + pow(s, 8.0) * 0.16) * sunGlow;
        gl_FragColor = vec4(col, 1.0); }`,
  }));
skyDome.renderOrder = -10; scene.add(skyDome);

function discTex(draw) {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  draw(c.getContext('2d')); const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; return t;
}
// matahari pagi: cakram hangat + halo lembut (bukan bola tempelan)
const sunGroup = new THREE.Group();
{
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: discTex(g => {
      const gr = g.createRadialGradient(128,128,10,128,128,128);
      gr.addColorStop(0,'rgba(255,244,200,0.95)'); gr.addColorStop(0.25,'rgba(255,220,140,0.55)');
      gr.addColorStop(0.6,'rgba(255,205,110,0.18)'); gr.addColorStop(1,'rgba(255,200,100,0)');
      g.fillStyle = gr; g.fillRect(0,0,256,256); }),
    transparent: true, depthWrite: false, fog: false }));
  glow.scale.setScalar(300);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(34, 40),
    new THREE.MeshBasicMaterial({ color: 0xfff3c0, fog: false }));
  disc.position.z = 1; sunGroup.add(glow, disc);
  sunGroup.position.set(300, 195, -540); sunGroup.lookAt(0, 10, 120);
  scene.add(sunGroup);
}
// bulan: tekstur kawah, pucat di pagi / terang di malam
const moonMat = new THREE.MeshBasicMaterial({ transparent: true, opacity: 0.55, fog: false,
  map: discTex(g => {
    g.clearRect(0,0,256,256);
    const gr = g.createRadialGradient(105,100,20,128,128,118);
    gr.addColorStop(0,'#fdfdf4'); gr.addColorStop(0.8,'#e8ead9'); gr.addColorStop(1,'#cfd4bd');
    g.fillStyle = gr; g.beginPath(); g.arc(128,128,116,0,7); g.fill();
    g.fillStyle = 'rgba(165,172,150,0.5)';
    [[90,95,26],[160,80,17],[140,150,30],[85,165,15],[185,135,13],[115,120,11]].forEach(([x,y,r])=>{
      g.beginPath(); g.arc(x,y,r,0,7); g.fill(); });
    g.strokeStyle = 'rgba(140,148,128,0.55)'; g.lineWidth = 3;
    g.beginPath(); g.arc(128,128,114,0,7); g.stroke();
  }) });
const moon = new THREE.Mesh(new THREE.CircleGeometry(30, 40), moonMat);
moon.position.set(-252, 252, -545); moon.lookAt(0, 10, 120); scene.add(moon);
// bintang malam
const starMat = new THREE.PointsMaterial({ color: 0xffffff, size: 2.6, sizeAttenuation: false,
  transparent: true, opacity: 0, depthWrite: false, fog: false });
{
  const pos = [];
  for (let i = 0; i < 1400; i++) {
    const a = rnd() * Math.PI * 2, e = Math.asin(0.12 + rnd() * 0.88), r = 980;
    pos.push(Math.cos(a)*Math.cos(e)*r, Math.sin(e)*r, Math.sin(a)*Math.cos(e)*r);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const stars = new THREE.Points(geo, starMat); stars.renderOrder = -9; scene.add(stars);
}
// awan berlapis: gumpalan ellipsoid pipih bertumpuk, bergerak pelan
const cloudTex = discTex(g => { const gr = g.createRadialGradient(128,128,8,128,128,126);
  gr.addColorStop(0,'rgba(255,255,255,0.92)'); gr.addColorStop(0.55,'rgba(255,255,255,0.55)');
  gr.addColorStop(1,'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0,0,256,256); });
const cloudMat = new THREE.SpriteMaterial({ map: cloudTex, color: 0xffffff,
  transparent: true, opacity: 0.62, depthWrite: false, fog: false });
const cloudMat2 = cloudMat.clone(); cloudMat2.opacity = 0.6;
const clouds = [];
{
  const puff = null;
  const defs = [[-260,118,-430,1.25],[40,132,-480,1.5],[320,112,-420,1.1],[-420,104,-260,1.0],
    [430,122,-240,1.2],[-95,84,-300,0.8],[120,86,-330,0.85],[-340,128,60,1.15],[360,108,120,1.05],
    [-60,140,260,1.35],[240,126,300,1.1],[-300,112,300,1.0],[90,92,-210,0.62],[-110,88,-190,0.55]];
  defs.forEach(([x,y,z,s], ci) => {
    const grp = new THREE.Group();
    const n = 9 + (ci % 5);
    for (let i = 0; i < n; i++) {
      const m = new THREE.Sprite(i % 3 ? cloudMat : cloudMat2);
      const px = (i - n/2) * 13 + rnd()*9, py = rnd()*10 - Math.abs(i-n/2) * 1.6;
      m.position.set(px, py, rnd()*22 - 11);
      m.scale.set((46 + rnd()*30) * s, (17 + rnd()*9) * s, 1);
      grp.add(m);
    }
    grp.position.set(x, y, z); grp.userData.speed = 0.55 + rnd() * 0.5; grp.userData.baseX = x;
    scene.add(grp); clouds.push(grp);
  });
}
// burung jauh pagi: siluet V kecil berkelompok
const birds = new THREE.Group();
{
  const mat = new THREE.LineBasicMaterial({ color: 0x2c3e50, transparent: true, opacity: 0.8 });
  for (let i = 0; i < 9; i++) {
    const bx = -150 + (i % 3) * 26 + rnd()*8, by = 74 + Math.floor(i/3) * 9, bz = -315 - rnd()*30;
    const w = 3.2 + rnd();
    const geo = new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(bx-w, by+1.1, bz), new THREE.Vector3(bx, by, bz),
      new THREE.Vector3(bx+w, by+1.1, bz)]);
    birds.add(new THREE.Line(geo, mat));
  }
  scene.add(birds);
}
// hujan: rintik garis miring + genangan + riak
const rainGroup = new THREE.Group(); rainGroup.visible = false;
let rainGeo, rainBase;
{
  const N = 1100; rainBase = new Float32Array(N * 3);
  const pos = new Float32Array(N * 6);
  for (let i = 0; i < N; i++) {
    rainBase[i*3] = -190 + rnd()*380; rainBase[i*3+1] = rnd()*75; rainBase[i*3+2] = -210 + rnd()*380;
  }
  rainGeo = new THREE.BufferGeometry();
  rainGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const rain = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({
    color: 0xcfe4f2, transparent: true, opacity: 0.55 }));
  rain.frustumCulled = false; rainGroup.add(rain);
}
const puddleGroup = new THREE.Group(); puddleGroup.visible = false;
{
  const pMat = new THREE.MeshStandardMaterial({ color: 0x6d8fa3, roughness: 0.12,
    metalness: 0.35, transparent: true, opacity: 0.88 });
  const rMat = new THREE.MeshBasicMaterial({ color: 0xdceef6, transparent: true,
    opacity: 0.65, side: THREE.DoubleSide });
  const spots = [[2,60,5,2.2],[-3,18,4,1.8],[1,-60,5.5,2.4],[-40,2,4.5,2],[44,-2,4,1.8],
    [-76,44,3.4,1.6],[80,64,3.6,1.7],[-30,93,4,1.8],[30,97,3.6,1.6],[0,-120,5,2.2],
    [-66,-20,3,1.4],[68,40,3.2,1.5],[-98,-122,4,2],[-128,-104,4.5,2.2]];
  spots.forEach(([x,z,rx,rz]) => {
    const p = new THREE.Mesh(new THREE.CircleGeometry(1, 22), pMat);
    p.rotation.x = -Math.PI/2; p.scale.set(rx * 0.68, rz, 1); p.position.set(x, 0.075, z);
    puddleGroup.add(p);
    for (let i = 0; i < 3; i++) {
      const ring = new THREE.Mesh(new THREE.RingGeometry(0.32, 0.4, 20), rMat);
      ring.rotation.x = -Math.PI/2;
      ring.position.set(x + (rnd()-0.5)*rx, 0.09, z + (rnd()-0.5)*rz);
      ring.scale.setScalar(0.8 + rnd()*1.4); puddleGroup.add(ring);
    }
  });
  // riak danau + sungai
  [[-98,-128],[-106,-120],[-90,-136],[-132,-104],[-126,-114],[-138,-96]].forEach(([x,z]) => {
    for (let i = 0; i < 4; i++) {
      const ring = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.6, 22), rMat);
      ring.rotation.x = -Math.PI/2;
      ring.position.set(x + (rnd()-0.5)*16, 0.35, z + (rnd()-0.5)*12);
      ring.scale.setScalar(1 + rnd()*2); puddleGroup.add(ring);
    }
  });
}
scene.add(rainGroup, puddleGroup);
// cahaya lampu desa malam/hujan: glow sprite di kepala lampu (diisi setelah lampu dibuat)
const lampGlowGroup = new THREE.Group(); lampGlowGroup.visible = false; scene.add(lampGlowGroup);
let skyTime = 0;
function setSkyTime(t) { // deterministik dari t: awan/burung tidak lompat antar segmen render
  skyTime = t;
  clouds.forEach(c => { let x = c.userData.baseX + c.userData.speed * t;
    x = ((x + 560) % 1120 + 1120) % 1120 - 560; c.position.x = x; });
  birds.position.x = Math.sin(t * 0.05) * 26;
  birds.position.y = Math.sin(t * 0.7) * 1.6;
  if (rainGroup.visible) {
    const pos = rainGeo.attributes.position.array, fall = (skyTime * 46) % 75;
    for (let i = 0; i < rainBase.length / 3; i++) {
      const x = rainBase[i*3], y = 75 - ((rainBase[i*3+1] + fall) % 75), z = rainBase[i*3+2];
      pos.set([x, y, z, x + 0.55, y - 2.6, z], i * 6);
    }
    rainGeo.attributes.position.needsUpdate = true;
  }
}
let currentMode = 'pagi';
function applyMode(mode) {
  currentMode = mode;
  const M = {
    pagi:  { top:0x2f7fd0, mid:0x7fc0ea, hor:0xdff3f7, fog:0xd8ecf2, glow:0.55,
             hemi:0.95, hemiSky:0xdff2ff, hemiGnd:0x6a8f5a, sun:2.4, sunCol:0xfff2d8,
             sunPos:[160,230,90], expo:1.12, cloud:0xffffff, cloudOp:0.62, cloudEm:0.12,
             moon:0.55, star:0, sunVis:true, birds:true, rain:false, lamp:0.55, lampGlow:false,
             ground:0xffffff, outer:0xffffff },
    malam: { top:0x0a1a3d, mid:0x1d3464, hor:0x3d5578, fog:0x24354f, glow:0.0,
             hemi:0.5, hemiSky:0x8fb0e0, hemiGnd:0x24351f, sun:0.55, sunCol:0xbdd2f2,
             sunPos:[-180,240,60], expo:1.08, cloud:0x36486a, cloudOp:0.42, cloudEm:0.02,
             moon:1.0, star:0.95, sunVis:false, birds:false, rain:false, lamp:2.6, lampGlow:true,
             ground:0x8fa3b8, outer:0x5d7186 },
    hujan: { top:0x54687c, mid:0x7e95a9, hor:0xb9c9d2, fog:0xaebfca, glow:0.05,
             hemi:0.62, hemiSky:0xc4d4de, hemiGnd:0x4d5f4a, sun:0.8, sunCol:0xdfe8ee,
             sunPos:[120,240,60], expo:1.02, cloud:0x5d6d7e, cloudOp:0.78, cloudEm:0.03,
             moon:0.0, star:0, sunVis:false, birds:false, rain:true, lamp:1.5, lampGlow:true,
             ground:0xb9c4bd, outer:0xa9b8b2 },
  }[mode];
  skyUniforms.topColor.value.set(M.top); skyUniforms.midColor.value.set(M.mid);
  skyUniforms.horizonColor.value.set(M.hor); skyUniforms.sunGlow.value = M.glow;
  scene.fog.color.set(M.fog); scene.background.set(M.hor);
  hemi.intensity = M.hemi; hemi.color.set(M.hemiSky); hemi.groundColor.set(M.hemiGnd);
  sun.intensity = M.sun; sun.color.set(M.sunCol); sun.position.set(...M.sunPos);
  renderer.toneMappingExposure = M.expo;
  cloudMat.color.set(M.cloud); cloudMat.opacity = M.cloudOp;
  cloudMat2.color.set(M.cloud); cloudMat2.opacity = M.cloudOp * 0.72;
  moonMat.opacity = M.moon; moon.visible = M.moon > 0.02;
  starMat.opacity = M.star; sunGroup.visible = M.sunVis; birds.visible = M.birds;
  rainGroup.visible = M.rain; puddleGroup.visible = M.rain;
  lampGlowGroup.visible = M.lampGlow;
  if (window.__lampHeadMat) window.__lampHeadMat.emissiveIntensity = M.lamp;
  if (window.__groundMat) window.__groundMat.color.set(M.ground);
  if (window.__outerMat) window.__outerMat.color.set(M.outer);
  setSkyTime(skyTime);
}


const grassTex = canvasTex((g, w, h) => {
  g.fillStyle = '#5d9c46'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 9000; i++) {
    g.fillStyle = ['#4c8a38', '#6cab52', '#7ab85e', '#558f3e'][i % 4];
    g.fillRect(rnd() * w, rnd() * h, 2, 5 + rnd() * 6);
  }
}, 512, 512, 90, 76);
window.__groundMat = new THREE.MeshStandardMaterial({ map: grassTex, roughness: 1 });
const ground = new THREE.Mesh(new THREE.CircleGeometry(258, 56), window.__groundMat);
ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);

const outerTex = canvasTex((g, w, h) => {
  const gr = g.createRadialGradient(w/2, h/2, w*0.16, w/2, h/2, w*0.5);
  gr.addColorStop(0, '#5f9c4a'); gr.addColorStop(0.45, '#6fa85c');
  gr.addColorStop(0.75, '#87b878'); gr.addColorStop(1, '#a8c8a4');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
}, 512, 512);
window.__outerMat = new THREE.MeshBasicMaterial({ map: outerTex });
const outer = new THREE.Mesh(new THREE.CircleGeometry(760, 48), window.__outerMat);
outer.rotation.x = -Math.PI / 2; outer.position.y = -0.25; scene.add(outer);

// ---------- jaringan jalan: segmen dari->ke, lebar konsisten ----------
// aspal: bahu tanah + aspal + garis kuning putus-putus + garis tepi putih
// tanah: jalan tanah coklat berkerikil, tanpa garis
const asphaltTex = canvasTex((g, w, h) => {
  g.fillStyle = '#4a4d52'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 5000; i++) { g.fillStyle = i % 2 ? '#55585e' : '#404347';
    g.fillRect(rnd() * w, rnd() * h, 2, 2); }
}, 256, 256, 1, 1);
const dirtTex = canvasTex((g, w, h) => {
  g.fillStyle = '#9a7d55'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 4200; i++) { g.fillStyle = ['#8a6d47','#ab8c60','#7d6240'][i % 3];
    g.fillRect(rnd() * w, rnd() * h, 3, 3); }
  g.fillStyle = 'rgba(110,86,55,.55)';
  g.fillRect(w*0.18, 0, w*0.13, h); g.fillRect(w*0.69, 0, w*0.13, h); // bekas roda
}, 256, 256, 1, 1);
const bahuMat = new THREE.MeshStandardMaterial({ color: 0x8f7550, roughness: 1 });
const garisMat = new THREE.MeshBasicMaterial({ color: 0xf5d76e });
const tepiMat = new THREE.MeshBasicMaterial({ color: 0xe8e8e2 });

function roadSeg(x1, z1, x2, z2, wid, type = 'aspal') {
  const len = Math.hypot(x2 - x1, z2 - z1);
  const grp = new THREE.Group();
  const tex = (type === 'aspal' ? asphaltTex : dirtTex).clone();
  tex.needsUpdate = true; tex.repeat.set(1, Math.max(1, len / 9));
  const bahu = new THREE.Mesh(new THREE.PlaneGeometry(wid + 2.4, len + wid * 0.6), bahuMat);
  bahu.rotation.x = -Math.PI / 2; bahu.position.y = 0.015; bahu.receiveShadow = true;
  const surf = new THREE.Mesh(new THREE.PlaneGeometry(wid, len + wid * 0.6),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 0.95 }));
  surf.rotation.x = -Math.PI / 2; surf.position.y = 0.04; surf.receiveShadow = true;
  grp.add(bahu, surf);
  if (type === 'aspal') {
    for (let d = -len / 2 + 4; d < len / 2 - 3; d += 8) {
      const s = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 3.4), garisMat);
      s.rotation.x = -Math.PI / 2; s.position.set(0, 0.055, d); grp.add(s);
    }
    [-wid / 2 + 0.35, wid / 2 - 0.35].forEach(off => {
      const e = new THREE.Mesh(new THREE.PlaneGeometry(0.22, len), tepiMat);
      e.rotation.x = -Math.PI / 2; e.position.set(off, 0.05, 0); grp.add(e);
    });
  }
  grp.position.set((x1 + x2) / 2, 0, (z1 + z2) / 2);
  grp.rotation.y = Math.atan2(x2 - x1, z2 - z1);
  scene.add(grp);
}
// cakram persimpangan/belokan: sudut rapi melengkung, tidak lancip
function junction(x, z, r, type = 'aspal') {
  const bahu = new THREE.Mesh(new THREE.CircleGeometry(r + 1.2, 28), bahuMat);
  bahu.rotation.x = -Math.PI / 2; bahu.position.set(x, 0.017, z); bahu.receiveShadow = true;
  const surf = new THREE.Mesh(new THREE.CircleGeometry(r, 28),
    new THREE.MeshStandardMaterial({ map: type === 'aspal' ? asphaltTex : dirtTex, roughness: 0.95 }));
  surf.rotation.x = -Math.PI / 2; surf.position.set(x, 0.042, z); surf.receiveShadow = true;
  scene.add(bahu, surf);
}

// jalan utama utara(gapura)-tengah-selatan(keluar lewat sawah)
roadSeg(0, -218, 0, 168, 7);
// jalan tengah timur-barat: barat (ke sungai) - persimpangan - lapangan timur
roadSeg(-112, 0, 124, 0, 6);
// ring gang kampung: barat, selatan, timur (nyambung semua)
roadSeg(-78, -108, -78, 95, 5);      // gang barat, utara ke taman/sungai
roadSeg(78, -62, 78, 95, 5);         // gang timur
roadSeg(-78, 95, 78, 95, 5);         // gang selatan
// jalan tanah cabang: taman danau + sungai/jembatan, kandang, sawah
roadSeg(-78, -108, -150, -108, 4.2, 'tanah');   // ke taman danau & jembatan
roadSeg(-132, -108, -132, -150, 3.6, 'tanah');  // seberang jembatan ke hutan
roadSeg(-78, 78, -98, 78, 3.6, 'tanah');        // ke kandang hewan
roadSeg(-78, 118, 78, 118, 3.6, 'tanah');       // pematang sawah utara
roadSeg(78, -62, 78, -108, 4.2, 'tanah');       // gang timur lanjut ke kebun utara
roadSeg(78, -108, 132, -108, 4.2, 'tanah');
// persimpangan rapi
[[0,0,4.6],[-78,0,4.2],[78,0,4.2],[-78,95,4],[78,95,4],[0,95,4.4],
 [-78,-108,3.8],[78,-108,3.8],[0,118,3.4],[-78,78,3.2]].forEach(([x,z,r]) => junction(x, z, r));
// apron gerbang fasilitas ke jalan tengah (parkir/akses masuk)
function apron(x, z1, z2, wid = 11) {
  const len = Math.abs(z2 - z1);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(wid, len),
    new THREE.MeshStandardMaterial({ color: 0xb9b3a4, roughness: 1 }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, 0.035, (z1 + z2) / 2);
  m.receiveShadow = true; scene.add(m);
}
apron(-33, -17, 0); apron(33, -17, 0);   // balai, masjid
apron(-33, 0, 17);  apron(33, 0, 17);    // sekolah, pasar

// pagar hidup lahan fasilitas dengan celah gerbang menghadap jalan tengah
function hedgeGap(cx, cz, w, d, gapSide) { // gapSide: 'S' celah selatan, 'N' utara
  const m = new THREE.MeshStandardMaterial({ color: 0x3e7d33, roughness: 1 });
  const t = 0.7, h = 1.1, gap = 12;
  const seg = (px, pz, pw, pd) => {
    const b = new THREE.Mesh(new THREE.BoxGeometry(pw, h, pd), m);
    b.position.set(px, h / 2, pz); b.castShadow = b.receiveShadow = true; scene.add(b);
  };
  seg(cx - w/2, cz, t, d); seg(cx + w/2, cz, t, d);
  const side = (z, withGap) => {
    if (!withGap) { seg(cx, z, w, t); return; }
    const lw = (w - gap) / 2;
    seg(cx - gap/2 - lw/2, z, lw, t); seg(cx + gap/2 + lw/2, z, lw, t);
  };
  side(cz - d/2, gapSide === 'N'); side(cz + d/2, gapSide === 'S');
}
hedgeGap(-33, -34, 46, 40, 'S');  // balai
hedgeGap(33, -34, 42, 38, 'S');   // masjid
hedgeGap(-33, 34, 48, 38, 'N');   // sekolah kandidat
hedgeGap(33, 34, 46, 37, 'N');    // pasar

// lampu jalan: sepanjang utama/tengah/gang, selang-seling sisi, di bahu
{
  const spots = [];
  for (let z = -150; z <= 140; z += 36) spots.push([5.4, z], [-5.4, z + 18]);
  for (let x = -104; x <= 104; x += 36) if (Math.abs(x) > 14) spots.push([x, 4.9], [x + 18, -4.9]);
  for (let z = -88; z <= 80; z += 42) spots.push([-73.4, z], [73.4, z + 21]);
  for (let x = -62; x <= 62; x += 42) if (Math.abs(x) > 14) spots.push([x, 90.4]);
  const pole = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.09, 0.12, 5.4, 6),
    new THREE.MeshStandardMaterial({ color: 0x5a6068, roughness: 0.6, metalness: 0.5 }), spots.length);
  window.__lampHeadMat = new THREE.MeshStandardMaterial({ color: 0xfff3c4, emissive: 0xffe9a0, emissiveIntensity: 0.55 });
  const head = new THREE.InstancedMesh(new THREE.SphereGeometry(0.32, 10, 8),
    window.__lampHeadMat, spots.length);
  const M = new THREE.Matrix4();
  spots.forEach(([x, z], i) => {
    M.makeTranslation(x, 2.7, z); pole.setMatrixAt(i, M);
    M.makeTranslation(x, 5.55, z); head.setMatrixAt(i, M);
  });
  pole.castShadow = true; scene.add(pole, head);
  const glowTex = discTex(g => { const gr = g.createRadialGradient(128,128,4,128,128,128);
    gr.addColorStop(0,'rgba(255,232,170,0.9)'); gr.addColorStop(0.4,'rgba(255,214,130,0.35)');
    gr.addColorStop(1,'rgba(255,205,110,0)'); g.fillStyle = gr; g.fillRect(0,0,256,256); });
  spots.forEach(([x, z]) => {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, transparent: true,
      depthWrite: false, opacity: 0.6 }));
    sp.scale.setScalar(4.4); sp.position.set(x, 5.55, z); lampGlowGroup.add(sp);
  });
}

// papan penanda sekolah kandidat di tepi jalan tengah, dekat gerbangnya
{
  const tex = canvasTex((g, w, h) => {
    g.fillStyle = '#fff7e0'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#b3541e'; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
    g.fillStyle = '#8a3b12'; g.textAlign = 'center';
    g.font = 'bold 64px system-ui,sans-serif';
    g.fillText('SEKOLAH', w / 2, 105);
    g.font = 'bold 44px system-ui,sans-serif';
    g.fillText('kandidat — menunggu nilai Bos', w / 2, 175);
  }, 1024, 256);
  const board = new THREE.Mesh(new THREE.BoxGeometry(12, 3, 0.18),
    [0,0,0,0,1,0].map(i => new THREE.MeshStandardMaterial(
      i ? { map: tex } : { color: 0x8a6a42, roughness: 0.9 })));
  board.position.set(-48, 3.1, 8.5); board.rotation.y = Math.PI; board.castShadow = true; // muka papan ke jalan utara scene.add(board);
  [-52.5, -43.5].forEach(x => {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 2.6, 6),
      new THREE.MeshStandardMaterial({ color: 0x6b4f30 }));
    p.position.set(x, 1.3, 8.5); scene.add(p);
  });
}

// kebun/tegalan pengisi: di luar ring gang + utara tengah, tidak kena jalan
function plot(x, z, w, d, color, rows) {
  const tex = canvasTex((g, cw, ch) => {
    g.fillStyle = color; g.fillRect(0, 0, cw, ch);
    g.fillStyle = rows;
    for (let i = 0; i < 14; i++) g.fillRect(0, i * ch / 14 + 4, cw, 7);
    for (let i = 0; i < 2600; i++) { g.fillStyle = i % 2 ? rows : color;
      g.fillRect(rnd() * cw, rnd() * ch, 3, 6); }
  }, 256, 256, Math.max(1, w / 14), Math.max(1, d / 14));
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d),
    new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, 0.025, z);
  m.receiveShadow = true; scene.add(m);
}
plot(-122, -44, 56, 72, '#7a5c38', '#5d8f3e');   // tegalan barat laut
plot(124, -72, 58, 52, '#6f9c44', '#4c7a30');    // kebun timur laut
plot(-130, 128, 62, 44, '#7a5c38', '#6aa653');   // tegalan barat daya dekat sawah
plot(126, 72, 60, 72, '#6f9c44', '#4c7a30');     // kebun tenggara
plot(-38, -88, 62, 42, '#7fae52', '#557f36');    // kebun utara tengah barat
plot(42, -88, 66, 42, '#7a5c38', '#5d8f3e');     // kebun utara tengah timur
plot(-16, 72, 20, 34, '#7a5c38', '#5d8f3e'); plot(16, 72, 20, 34, '#7a5c38', '#5d8f3e'); // kebun tengah selatan, jalan utama bebas

// ---- isi lahan kosong v3 (logika kampung, tidak nabrak jalan) ----
plot(-138, -18, 64, 58, '#7a5c38', '#5d8f3e');   // kebun singkong barat luar
plot(-138, 38, 64, 40, '#6f9c44', '#4c7a30');    // kebun pisang barat
plot(-40, -150, 70, 36, '#7fae52', '#557f36');   // kebun utara barat gapura
plot(45, -150, 70, 36, '#7a5c38', '#5d8f3e');    // tegalan utara timur gapura
plot(-42, 68, 36, 18, '#7a5c38', '#5d8f3e');     // kebun sayur selatan sekolah
plot(42, 68, 36, 18, '#7a5c38', '#4c7a30');      // kebun sayur selatan pasar
plot(-48, 178, 72, 34, '#a8b85e', '#d9c95e');    // sawah selatan barat jalan keluar
plot(48, 178, 72, 34, '#c9b95e', '#8fbf6a');     // sawah selatan timur
plot(150, -128, 56, 40, '#6f9c44', '#4c7a30');   // kebun timur laut jauh
plot(-152, -150, 52, 44, '#7a5c38', '#6aa653');  // tegalan barat laut dekat hutan
plot(128, 128, 58, 40, '#7a5c38', '#5d8f3e');    // tegalan tenggara dekat sawah
// tanaman berbaris di petak kebun: batang + daun memanjang menyebar
function cropField(cx, cz, w, d, kind) {
  const spots = [];
  for (let x = cx - w/2 + 3; x < cx + w/2 - 2; x += kind === 'pisang' ? 5.6 : 4.3)
    for (let z = cz - d/2 + 3; z < cz + d/2 - 2; z += kind === 'pisang' ? 5.6 : 4.3)
      spots.push([x + rnd()*1.4 - 0.7, z + rnd()*1.4 - 0.7]);
  const stem = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.05, 0.09, 1, 5),
    new THREE.MeshStandardMaterial({ color: kind === 'pisang' ? 0x7a9a4e : 0x8a6d47, roughness: 1 }), spots.length);
  const leafGeo = new THREE.PlaneGeometry(0.27, kind === 'pisang' ? 1.8 : 0.85);
  leafGeo.translate(0, kind === 'pisang' ? 0.9 : 0.42, 0);
  const leaves = new THREE.InstancedMesh(leafGeo,
    new THREE.MeshStandardMaterial({ color: kind === 'pisang' ? 0x4e9c3a : 0x5da244,
      roughness: 1, side: THREE.DoubleSide }), spots.length * 5);
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(),
        V = new THREE.Vector3(), S = new THREE.Vector3();
  const hgt = kind === 'pisang' ? 2.1 : 1.0;
  spots.forEach(([x, z], i) => {
    E.set(0, rnd()*6.28, 0); Q.setFromEuler(E); V.set(x, hgt/2, z); S.set(1, hgt, 1);
    M.compose(V, Q, S); stem.setMatrixAt(i, M);
    for (let k = 0; k < 5; k++) {
      E.set(0.75 + rnd()*0.35, k * 1.256 + rnd()*0.4, 0, 'YXZ'); Q.setFromEuler(E);
      V.set(x, hgt * 0.92, z); S.setScalar(0.85 + rnd()*0.4);
      M.compose(V, Q, S); leaves.setMatrixAt(i * 5 + k, M);
    }
  });
  stem.castShadow = leaves.castShadow = false; scene.add(stem, leaves);
}
cropField(-122, -44, 52, 68, 'singkong'); cropField(-138, -18, 60, 54, 'singkong');
cropField(-138, 38, 60, 36, 'pisang');    cropField(124, -72, 54, 48, 'pisang');
cropField(-38, -88, 58, 38, 'singkong');  cropField(42, -88, 62, 38, 'singkong');
cropField(-40, -150, 66, 32, 'pisang');   cropField(45, -150, 66, 32, 'singkong');
cropField(-16, 72, 20, 30, 'singkong'); cropField(16, 72, 20, 30, 'singkong');     cropField(-42, 68, 32, 15, 'singkong');
cropField(42, 68, 32, 15, 'pisang');      cropField(126, 72, 56, 68, 'pisang');
cropField(-130, 128, 58, 40, 'singkong'); cropField(150, -128, 52, 36, 'singkong');
// kolam ikan berpematang dekat sawah/kandang
function fishPond(x, z, w, d) {
  const bund = new THREE.Mesh(new THREE.BoxGeometry(w + 1.6, 0.55, d + 1.6),
    new THREE.MeshStandardMaterial({ color: 0x7d6240, roughness: 1 }));
  bund.position.set(x, 0.27, z); bund.receiveShadow = bund.castShadow = true; scene.add(bund);
  const water = new THREE.Mesh(new THREE.PlaneGeometry(w, d),
    new THREE.MeshStandardMaterial({ color: 0x3f7d96, roughness: 0.15, metalness: 0.3 }));
  water.rotation.x = -Math.PI/2; water.position.set(x, 0.58, z); scene.add(water);
  for (let i = 0; i < 7; i++) { // riak + ikan sesekali
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.3, 0.38, 18),
      new THREE.MeshBasicMaterial({ color: 0xcfe8f2, transparent: true, opacity: 0.55, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI/2;
    ring.position.set(x + (rnd()-0.5)*(w-3), 0.62, z + (rnd()-0.5)*(d-3));
    ring.scale.setScalar(0.8 + rnd()*1.6); scene.add(ring);
  }
}
fishPond(-150, 104, 17, 12); fishPond(112, 112, 15, 11); fishPond(-112, -66, 14, 10);
// musholla lingkungan gang barat utara, muka timur ke gang
{
  const g = new THREE.Group();
  const cream = new THREE.MeshStandardMaterial({ color: 0xf2ead2, roughness: 0.95 });
  const green = new THREE.MeshStandardMaterial({ color: 0x2e7d4f, roughness: 0.8 });
  const wood = new THREE.MeshStandardMaterial({ color: 0x7a5230, roughness: 0.95 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(10, 0.7, 9), cream);
  base.position.y = 0.35; g.add(base);
  const hall = new THREE.Mesh(new THREE.BoxGeometry(7.6, 3.4, 7.6), cream);
  hall.position.set(-0.8, 2.4, 0); g.add(hall);
  const roof1 = new THREE.Mesh(new THREE.ConeGeometry(6.4, 2.2, 4), green);
  roof1.rotation.y = Math.PI/4; roof1.position.set(-0.8, 5.2, 0); roof1.scale.z = 0.92; g.add(roof1);
  const roof2 = new THREE.Mesh(new THREE.ConeGeometry(3.6, 1.7, 4), green);
  roof2.rotation.y = Math.PI/4; roof2.position.set(-0.8, 6.9, 0); g.add(roof2);
  const dome = new THREE.Mesh(new THREE.SphereGeometry(1.05, 18, 12, 0, 7, 0, 1.9), green);
  dome.position.set(-0.8, 7.6, 0); g.add(dome);
  const cres = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.09, 8, 20, 4.2),
    new THREE.MeshStandardMaterial({ color: 0xd9a83c, metalness: 0.7, roughness: 0.35 }));
  cres.position.set(-0.8, 8.95, 0); cres.rotation.z = 2.2; g.add(cres);
  [[3.4,-3.4],[3.4,3.4],[3.4,0]].forEach(([px,pz]) => {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.14, 3.1, 8), wood);
    p.position.set(px, 2.25, pz); g.add(p);
  });
  const porch = new THREE.Mesh(new THREE.BoxGeometry(3.2, 0.18, 8.6), green);
  porch.position.set(3.6, 3.95, 0); porch.rotation.z = -0.16; g.add(porch);
  const door = new THREE.Mesh(new THREE.BoxGeometry(0.15, 2.3, 1.5), wood);
  door.position.set(3.05, 1.85, 0); g.add(door);
  [-2.4, 2.4].forEach(pz => {
    const win = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.5, 1.3),
      new THREE.MeshStandardMaterial({ color: 0x9fd4e8, roughness: 0.2, metalness: 0.4 }));
    win.position.set(3.05, 2.5, pz); g.add(win);
  });
  const signTex = canvasTex((c2, w, h) => {
    c2.fillStyle = '#14532d'; c2.fillRect(0,0,w,h);
    c2.fillStyle = '#fff7d6'; c2.textAlign = 'center';
    c2.font = 'bold 92px system-ui,sans-serif'; c2.fillText('MUSHOLLA', w/2, 118);
    c2.font = 'bold 52px system-ui,sans-serif'; c2.fillText('AL-IKHLAS · GODUGU', w/2, 196);
  }, 1024, 256);
  const sign = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.5, 6.4),
    [0,1,0,0,0,0].map(i => new THREE.MeshStandardMaterial(i ? { map: signTex } : { color: 0x14532d })));
  sign.position.set(4.1, 4.9, 0); g.add(sign);
  g.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
  g.position.set(-88.7, 0, -78); scene.add(g);
}
// kandang kecil + pagar, jemuran, tumpukan kayu, gerobak, sumur
function smallPen(x, z, rot) {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x8a6a42, roughness: 1 });
  for (let i = -3; i <= 3; i++) {
    [[i*1.5,-3],[i*1.5,3]].forEach(([px,pz]) => {
      const p = new THREE.Mesh(new THREE.BoxGeometry(0.16, 1.25, 0.16), wood);
      p.position.set(px, 0.62, pz); g.add(p);
    });
  }
  [-3, 3].forEach(pz => [0.55, 1.05].forEach(py => {
    const rail = new THREE.Mesh(new THREE.BoxGeometry(9.4, 0.13, 0.13), wood);
    rail.position.set(0, py, pz); g.add(rail);
  }));
  const roof = new THREE.Mesh(new THREE.BoxGeometry(6.4, 0.16, 4.6),
    new THREE.MeshStandardMaterial({ color: 0xb08a4e, roughness: 1 }));
  roof.position.set(-1.4, 2.45, 0); roof.rotation.z = 0.14; g.add(roof);
  [[-4.2,-1.8],[-4.2,1.8],[1.4,-1.8],[1.4,1.8]].forEach(([px,pz]) => {
    const p = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 2.4, 6), wood);
    p.position.set(px, 1.2, pz); g.add(p);
  });
  const hay = new THREE.Mesh(new THREE.ConeGeometry(1.5, 1.7, 12),
    new THREE.MeshStandardMaterial({ color: 0xd9b95e, roughness: 1 }));
  hay.position.set(2.8, 0.85, 0); g.add(hay);
  g.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
  g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g);
}
smallPen(-104, 58, 0.2); smallPen(98, 84, -0.3); smallPen(-60, 129, 0.1); // kandang di pekarangan/tepi sawah, bukan jalan tanah
function clothesline(x, z, rot) {
  const g = new THREE.Group();
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x7a5230, roughness: 1 });
  [-3, 3].forEach(px => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06,0.06,2.3,6), poleMat);
    p.position.set(px, 1.15, 0); g.add(p); });
  const line = new THREE.Mesh(new THREE.CylinderGeometry(0.015,0.015,6,4),
    new THREE.MeshBasicMaterial({ color: 0xeeeeee }));
  line.rotation.z = Math.PI/2; line.position.y = 2.22; g.add(line);
  [0xd94f4f,0x3f7fd0,0xf2d13c,0xffffff,0x59b06a,0xf28bb4].forEach((col, i) => {
    const cloth = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.05),
      new THREE.MeshStandardMaterial({ color: col, roughness: 1, side: THREE.DoubleSide }));
    cloth.position.set(-2.5 + i, 1.66, 0); cloth.rotation.y = rnd()*0.3 - 0.15; g.add(cloth);
  });
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g);
}
clothesline(-60, -44, 0.4); clothesline(-95, 36, 1.2); clothesline(60, 44, -0.5);
clothesline(-34, 76, 0.2); clothesline(94, -40, 1.0); clothesline(44, 109, 0.7); // jemuran halaman rumah selatan, bukan bahu gang
function woodPile(x, z, rot) {
  const g = new THREE.Group();
  const mat = new THREE.MeshStandardMaterial({ color: 0x8a6238, roughness: 1 });
  const end = new THREE.MeshStandardMaterial({ color: 0xd9bc8a, roughness: 1 });
  [[0,0.28,0],[0.62,0.28,0],[-0.62,0.28,0],[0.31,0.78,0],[-0.31,0.78,0],[0,1.26,0]].forEach(([px,py]) => {
    const log = new THREE.Mesh(new THREE.CylinderGeometry(0.27, 0.27, 3.4, 10), [mat, end, end]);
    log.rotation.x = Math.PI/2; log.position.set(px, py, 0); g.add(log);
  });
  g.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
  g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g);
}
woodPile(-62, 52, 0.3); woodPile(94, 66, 1.1); woodPile(-96, -60, 0.8); woodPile(36, 60, 0.1);
function cart(x, z, rot) {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x9a7038, roughness: 1 });
  const bed = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.18, 1.5), wood);
  bed.position.y = 0.95; g.add(bed);
  [-0.72, 0.72].forEach(pz => { const side = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.55, 0.1), wood);
    side.position.set(0, 1.3, pz); g.add(side); });
  [-0.8, 0.8].forEach(pz => {
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.52, 0.09, 8, 20),
      new THREE.MeshStandardMaterial({ color: 0x4a3a28, roughness: 1 }));
    wheel.position.set(-0.2, 0.52, pz); g.add(wheel);
  });
  [ -0.5, 0.5 ].forEach(pz => { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.045,0.045,1.9,6), wood);
    h.rotation.z = 1.15; h.position.set(1.85, 0.62, pz); g.add(h); });
  const load = new THREE.Mesh(new THREE.SphereGeometry(0.85, 12, 9),
    new THREE.MeshStandardMaterial({ color: 0xd9b95e, roughness: 1 }));
  load.scale.set(1.35, 0.62, 0.85); load.position.y = 1.45; g.add(load);
  g.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
  g.position.set(x, 0, z); g.rotation.y = rot; scene.add(g);
}
cart(18, 24, 0.5); cart(-60, 20, 1.3); cart(-24, 112, 0.2); cart(64, -18, 2.2);
function well(x, z) {
  const g = new THREE.Group();
  const stone = new THREE.MeshStandardMaterial({ color: 0x9a958c, roughness: 1 });
  const ring = new THREE.Mesh(new THREE.CylinderGeometry(0.85, 0.95, 0.95, 14, 1, true), stone);
  ring.position.y = 0.48; g.add(ring);
  const water = new THREE.Mesh(new THREE.CircleGeometry(0.78, 14),
    new THREE.MeshStandardMaterial({ color: 0x2f5d75, roughness: 0.15 }));
  water.rotation.x = -Math.PI/2; water.position.y = 0.72; g.add(water);
  [-0.95, 0.95].forEach(px => { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.07,0.07,2.1,6),
    new THREE.MeshStandardMaterial({ color: 0x7a5230 })); p.position.set(px, 1.05, 0); g.add(p); });
  const roof = new THREE.Mesh(new THREE.ConeGeometry(1.55, 0.8, 4),
    new THREE.MeshStandardMaterial({ color: 0xa84a32, roughness: 0.95 }));
  roof.rotation.y = Math.PI/4; roof.position.y = 2.45; g.add(roof);
  const bucket = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.19, 0.36, 10),
    new THREE.MeshStandardMaterial({ color: 0x3f7fd0, roughness: 0.7 }));
  bucket.position.set(1.25, 0.18, 0.4); g.add(bucket);
  g.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
  g.position.set(x, 0, z); scene.add(g);
}
well(-59.5, -19); well(59.5, 49); well(-94, -68); well(20, 82); // sumur halaman/samping rumah, BUKAN di jalan (v4: -61,-2 kena jalan tengah)
// pagar hidup tepi kebun/pekarangan
function hedgeLine(x1, z1, x2, z2) {
  const len = Math.hypot(x2-x1, z2-z1);
  const m = new THREE.Mesh(new THREE.BoxGeometry(len, 0.95, 0.65),
    new THREE.MeshStandardMaterial({ color: 0x3e7d33, roughness: 1 }));
  m.position.set((x1+x2)/2, 0.48, (z1+z2)/2);
  m.rotation.y = -Math.atan2(z2-z1, x2-x1);
  m.castShadow = m.receiveShadow = true; scene.add(m);
}
hedgeLine(-170, 12, -106, 12); hedgeLine(-106, -47, -106, -7); hedgeLine(-106, 7, -106, 58); // pagar tidak menyeberang jalan tengah
hedgeLine(-75, -132, -6, -132); hedgeLine(11, -132, 80, -132);
hedgeLine(-84, 161, -14, 161); hedgeLine(14, 161, 84, 161);
hedgeLine(96, 36, 96, 108); hedgeLine(-96, -80, -96, -8);
// kebun pengapit jalan masuk utara + luar ring timur/barat
plot(-55, -195, 80, 55, '#7a5c38', '#5d8f3e'); plot(55, -195, 80, 55, '#6f9c44', '#4c7a30');
cropField(-55, -195, 76, 51, 'singkong'); cropField(55, -195, 76, 51, 'pisang');
plot(172, 68, 44, 68, '#7a5c38', '#5d8f3e'); cropField(172, 68, 40, 64, 'pisang');
plot(-160, 62, 44, 56, '#6f9c44', '#4c7a30'); cropField(-160, 62, 40, 52, 'singkong');
hedgeLine(-95, -168, -16, -168); hedgeLine(16, -168, 95, -168);


// ---------- manifest asset per zona ----------
// Rumah mepet jalan: pusat rumah = tepi bahu gang (3,7) + setengah
// tapak (7,5) - sedikit = 10,7 dari sumbu gang; pagar depan nempel
// bahu, muka langsung ke jalan. Antar rumah >= 20 m (tapak 13 m).
const R = '../paket-maps-asli/asset-ringan/', P = '../paket-maps-asli/asset-pohon/'; // bangunan asli (decimate ngrusak gendheng), wit+tokoh ringan v5
const MANIFEST = [
  [R+'pegunungan_v3-ringan.glb', 'utara', [[-72,-252,0.06,2.5],[128,-244,-0.12,2.05]]],
  [R+'hutan_v3-ringan.glb', 'utara', [[-140,-192,0.35,1.5],[58,-210,-0.2,1.5],[162,-148,1.25,1.35],[170,-62,1.57,1.2],[-168,-160,0.9,1.3]]],
  [R+'sungai_jembatan_v3-ringan.glb', 'utara', [[-132,-108,0,1]]],
  [R+'taman_danau_v3-ringan.glb', 'utara', [[-98,-128,0.1,1]]],
  [R+'jalan_gapura_v3-ringan.glb', 'utara', [[0,-158,Math.PI,1]]],
  [R+'pos_ronda_v3-ringan.glb', 'utara', [[15,-134,-Math.PI/2,1]]],
  [R+'balai-desa-v3-interior-detail-ringan.glb', 'tengah', [[-33,-34,0,1]]],
  [R+'masjid-al-ikhlas-v3-gapura-gagah-ringan.glb', 'tengah', [[33,-34,0,1]]],
  [R+'pasar_desa-ringan.glb', 'tengah', [[33,34,Math.PI,1]]],
  [R+'sekolah_kampung_v3-ringan.glb', 'tengah', [[-33,34,Math.PI,1]]], // KANDIDAT
  [R+'lapangan_bola_v3-ringan.glb', 'timur', [[138,0,Math.PI/2,1]]],
  [R+'sawah_v3-ringan.glb', 'selatan', [[-46,140,0,1],[46,140,0,1]]],
  [R+'hewan_v3-ringan.glb', 'barat', [[-112,78,Math.PI/2,1]]],
  // gang barat sisi timur (muka barat ke gang): Azis, Pak Nonot, warung, Tuhu-Siti
  [R+'rumah-limasan-bata-ringan.glb', 'barat', [[-67.3,-34,-Math.PI/2,1],[-67.3,38,-Math.PI/2,1],[-67.3,-62,-Math.PI/2,1],[-67.3,62,-Math.PI/2,1]]],
  [R+'rumah-joglo-kayu-ringan.glb', 'barat', [[-67.3,-13,-Math.PI/2,1],[-88.7,2,Math.PI/2,1],[-88.7,54,Math.PI/2,1]]],
  [R+'warung-mbak-warti-ringan.glb', 'barat', [[-67.3,14,-Math.PI/2,1]]],
  // gang barat sisi barat (muka timur): Pak Sugio, Pak Jaslan
  [R+'rumah-bertingkat-ringan.glb', 'barat', [[-88.7,-24,Math.PI/2,1],[-88.7,-52,Math.PI/2,1]]],
  [R+'rumah-joglo-kayu-ringan.glb', 'barat', [[-88.7,26,Math.PI/2,1]]],
  // gang timur: Bayu-Ajeng dekat pasar, Riyan dekat pasar/gudang
  [R+'rumah-bertingkat-ringan.glb', 'timur', [[67.3,28,Math.PI/2,1],[67.3,-20,Math.PI/2,1],[67.3,58,Math.PI/2,1]]],
  [R+'rumah-limasan-bata-ringan.glb', 'timur', [[88.7,52,-Math.PI/2,1],[88.7,-28,-Math.PI/2,1]]],
  // gang selatan sisi utara (muka selatan): Arifin-Dewi dekat kandang/sawah
  [R+'rumah-limasan-bata-ringan.glb', 'selatan', [[-42,84.3,0,1],[-14,84.3,0,1],[42,84.3,0,1]]],
  // warkop Pak Rusdi persimpangan utama x gang selatan, muka barat ke utama
  [R+'warkop-pak-rusdi-ringan.glb', 'selatan', [[11.7,76,-Math.PI/2,1]]],
  // warga tambahan sisi selatan gang selatan (muka utara), mepet jalan
  [R+'rumah-joglo-kayu-ringan.glb', 'selatan', [[-58,105.7,Math.PI,1],[-28,105.7,Math.PI,1]]],
  [R+'rumah-limasan-bata-ringan.glb', 'selatan', [[58,105.7,Math.PI,1],[28,105.7,Math.PI,1]]],
];
const ZONE_CENTER = { utara:[0,-170], tengah:[0,0], barat:[-95,10], selatan:[0,115], timur:[115,-10] };

// paving pendek depan tiap rumah: pagar -> bahu jalan
{
  const mat = new THREE.MeshStandardMaterial({ color: 0xcac2ae, roughness: 1 });
  const fronts = [ // [x,z,rotY] sama dengan rumah di manifest
    [-67.3,-34,-Math.PI/2],[-67.3,38,-Math.PI/2],[-67.3,-13,-Math.PI/2],[-67.3,14,-Math.PI/2],
    [-88.7,-24,Math.PI/2],[-88.7,26,Math.PI/2],[67.3,28,Math.PI/2],[88.7,52,-Math.PI/2],
    [88.7,-28,-Math.PI/2],[-42,84.3,0],[11.7,76,-Math.PI/2],[-58,105.7,Math.PI],[58,105.7,Math.PI],
    [-67.3,-62,-Math.PI/2],[-67.3,62,-Math.PI/2],[-88.7,2,Math.PI/2],[-88.7,54,Math.PI/2],
    [-88.7,-52,Math.PI/2],[67.3,-20,Math.PI/2],[67.3,58,Math.PI/2],[-14,84.3,0],[42,84.3,0],
    [-28,105.7,Math.PI],[28,105.7,Math.PI]];
  fronts.forEach(([x, z, r]) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(4.4, 0.06, 1.4), mat);
    m.rotation.y = r;
    m.position.set(x + Math.sin(r) * 7.8, 0.03, z + Math.cos(r) * 7.8);
    m.receiveShadow = true; scene.add(m);
  });
}

const loader = new GLTFLoader();
const cache = new Map();
const placed = [];
function mergeStatic(root) { // gabung mesh statis per material: draw call mudhun drastis
  root.updateMatrixWorld(true);
  const groups = new Map();
  root.traverse(o => {
    if (!o.isMesh || o.isSkinnedMesh) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    mats.forEach((mat, mi) => {
      let geo = o.geometry;
      if (Array.isArray(o.material)) { // ambil grup material ini saja
        const grp = geo.groups[mi]; if (!grp) return;
        geo = geo.clone();
        if (geo.index) geo.setIndex(geo.index.array.slice(grp.start, grp.start + grp.count));
      } else geo = geo.clone();
      geo.applyMatrix4(o.matrixWorld);
      const key = mat.uuid + '|' + Object.keys(geo.attributes).sort().join(',') +
                  '|' + (geo.index ? 'i' : 'n');
      if (!groups.has(key)) groups.set(key, { mat, geos: [] });
      groups.get(key).geos.push(geo);
    });
  });
  const out = new THREE.Group();
  for (const { mat, geos } of groups.values()) {
    let merged = null;
    try { merged = geos.length === 1 ? geos[0] : mergeGeometries(geos, false); } catch (e) { merged = null; }
    if (merged) {
      const m = new THREE.Mesh(merged, mat);
      m.castShadow = true; m.receiveShadow = true; out.add(m);
    } else geos.forEach(geo => { const m = new THREE.Mesh(geo, mat);
      m.castShadow = true; m.receiveShadow = true; out.add(m); });
  }
  return out;
}
function loadTemplate(file) {
  if (!cache.has(file)) cache.set(file, new Promise((res, rej) =>
    loader.load(file, g => { res(mergeStatic(g.scene)); }, undefined, rej)));
  return cache.get(file);
}
async function ensureZones(focus, radius) {
  const jobs = [];
  for (const [file, zone, spots] of MANIFEST) {
    const [zx, zz] = ZONE_CENTER[zone];
    if (Math.hypot(zx - focus.x, zz - focus.z) > radius + 140) continue;
    if (placed.some(p => p.file === file && p.zone === zone)) continue;
    jobs.push(loadTemplate(file).then(tpl => {
      const castBayangan = /rumah|warung|warkop|balai|masjid|pasar|sekolah/.test(file);
      for (const [x, z, rotY, s] of spots) {
        const o = tpl.clone(true);
        o.traverse(m => { if (m.isMesh) m.castShadow = castBayangan; });
        o.position.set(x, 0, z); o.rotation.y = rotY; o.scale.setScalar(s);
        o.userData.zone = zone; scene.add(o);
        placed.push({ group: o, zone, file });
      }
    }));
  }
  await Promise.all(jobs);
}
function applyZoneVisibility(focus, radius) {
  // v5 anti-pop: histeresis jauh di dalam fog (tampil <300 m, sembunyi >340 m
  // dari KAMERA); tidak ada asset kedip muncul-hilang di tengah frame.
  const cam = camera.position;
  for (const p of placed) {
    const d = Math.hypot(p.group.position.x - cam.x, p.group.position.z - cam.z);
    if (radius > 300 || d < 132) p.group.visible = true;
    else if (d > 158) p.group.visible = false; // pop hanya di fog jauh
  }
}

// pohon: sabuk tepi + baris tepi jalan + pekarangan, hindari jalan/bangunan
async function treeBelt() {
  const kinds = [P+'pohon-kelapa-ringan-v5.glb', P+'pohon-jati-ringan-v5.glb', P+'pohon-mangga-ringan-v5.glb', P+'pohon-pisang-ringan-v5.glb'];
  const spots = [[], [], [], []];
  let i = 0;
  const put = (x, z, s) => { spots[i++ % 4].push([x, z, rnd() * 6.28, s || (1.15 + rnd() * 0.9)]); };
  for (let x = -198; x <= 198; x += 27) { if (Math.abs(x) > 34) put(x + rnd()*6-3, -182 - rnd()*10);
                                          if (Math.abs(x) > 16) put(x + rnd()*6-3, 182 + rnd()*10); }
  for (let z = -160; z <= 160; z += 27) { put(-204 - rnd()*10, z + rnd()*6-3); put(204 + rnd()*10, z + rnd()*6-3); }
  // baris pohon peneduh tepi jalan utama & tengah (di luar bahu, selang-seling)
  for (let z = -132; z <= 128; z += 26) { if (Math.abs(z) > 12 && Math.abs(z - 95) > 12)
    put((z / 26) % 2 ? 8.6 : -8.6, z + rnd()*4-2, 0.95 + rnd()*0.4); }
  for (let x = -100; x <= 100; x += 26) { if (Math.abs(x) > 14 && Math.abs(Math.abs(x) - 78) > 12 &&
      Math.abs(x + 33) > 20 && Math.abs(x - 33) > 20)
    put(x + rnd()*4-2, (x / 26) % 2 ? 9.6 : -9.6, 0.95 + rnd()*0.4); }
  const noGo = [[0,0,20,440],[0,0,240,18],[-78,0,18,230],[78,0,18,210],[0,95,180,18],
    [-33,-34,52,46],[33,-34,48,44],[-33,34,54,44],[33,34,52,43],[138,0,44,52],
    [-46,140,48,38],[46,140,48,38],[-78,10,34,190],[78,10,34,170],[0,95,170,34],
    [-112,78,36,36],[0,-158,60,70],[-110,-115,90,50],[0,72,58,40]];
  let tries = 0, added = 0;
  while (added < 115 && tries++ < 2600) {
    const x = -195 + rnd() * 390, z = -175 + rnd() * 350;
    if (noGo.some(([cx,cz,w,d]) => Math.abs(x-cx) < w/2 && Math.abs(z-cz) < d/2)) continue;
    spots[[0,3,0,3,1][added++ % 5]].push([x, z, rnd() * 6.28, 0.85 + rnd() * 0.75]);
  }
  for (let k = 0; k < 4; k++) {
    spots[k] = spots[k].filter((_, i) => i % 5 < 2); // wit 40% konsisten kabeh frame (level v4)
    const tpl = await loadTemplate(kinds[k]);
    tpl.updateMatrixWorld(true);
    tpl.traverse(o => {
      if (!o.isMesh) return;
      const im = new THREE.InstancedMesh(o.geometry, o.material, spots[k].length);
      const M = new THREE.Matrix4(), Q = new THREE.Quaternion(),
            E = new THREE.Euler(), V = new THREE.Vector3(), S = new THREE.Vector3();
      spots[k].forEach(([x, z, r, s], idx) => {
        E.set(0, r, 0); Q.setFromEuler(E); V.set(x, 0, z); S.setScalar(s);
        M.compose(V, Q, S).multiply(o.matrixWorld);
        im.setMatrixAt(idx, M);
      });
      im.castShadow = false; im.receiveShadow = true; scene.add(im);
    });
  }
}


// ================= v4: 28 TOKOH HIDUP + MOTOR =================
// Nama tidak diubah. GLB ringan ../asset-ringan/NN-Nama-ringan.glb
// (kompres dari model3d asli, animasi Diam/Jalan/Lambai utuh).
// Tokoh di rumah keluarga / peran masing-masing mepet jalan, jalan
// bolak-balik di gangnya menghadap arah jalan, berhenti Lambai
// menghadap kamera bila kamera dekat (<11 m, setinggi mata).
const TOKOH = [
 // [file, nama, x, z, arahJalan(dx,dz), panjangJalan, tinggiTarget, fase]
 ['01-Azis','Azis',-74.6,-28,0,1,16,1.70,0.0],
 ['19-Mbah-Surip','Mbah Surip',-73.2,-39,0,1,5,1.60,2.1],
 ['13-Pak-Nonot','Pak Nonot',-74.6,-57,0,1,7,1.64,1.2],
 ['10-Lutfi','Lutfi',-73.4,-65,0,1,11,1.70,3.4],
 ['23-Nur','Nur',-75.2,-50,0,1,10,1.60,0.7],
 ['14-Pak-Sugio','Pak Sugio',-82.4,-24,0,1,7,1.66,2.8],
 ['06-Didik','Didik',-27,-11,1,0,13,1.70,1.6],
 ['02-Lukman','Lukman',-38,10.5,1,0,12,1.70,4.2],
 ['21-Mbak-Fitri','Mbak Fitri',-82.4,-16,0,1,9,1.61,0.4],
 ['26-Sinta','Sinta',-27,10.5,1,0,10,1.62,5.1],
 ['15-Pak-Jaslan','Pak Jaslan',-82.4,25,0,1,7,1.66,1.9],
 ['03-Mufit','Mufit',-81.2,33,0,1,12,1.70,2.6],
 ['22-Yulia','Yulia',-83.2,18,0,1,10,1.62,3.9],
 ['05-Tuhu','Tuhu',-74.6,57,0,1,13,1.70,0.9],
 ['28-Siti','Siti',-73.4,65,0,1,10,1.60,4.7],
 ['11-Pian','Pian',-75.4,50,0,1,14,1.50,1.4],
 ['18-Mbah-Saripah','Mbah Saripah',-73.2,70,0,1,5,1.55,5.6],
 ['17-Mbah-Jah','Mbah Jah',5.9,83,0,1,5,1.55,2.3],
 ['16-Pak-Rusdi','Pak Rusdi',5.9,76,0,1,6,1.70,0.2],
 ['07-Bagas','Bagas',5.9,68,0,1,14,1.70,3.1],
 ['08-Arifin','Arifin',-37,91.4,1,0,13,1.70,1.1],
 ['27-Dewi','Dewi',-46,91.4,1,0,10,1.61,4.4],
 ['20-Mbak-Warti','Mbak Warti',-71.6,11.5,0,1,5,1.60,0.6],
 ['24-Vina','Vina',-73.6,19,0,1,11,1.63,2.9],
 ['09-Firdan','Firdan',-19,10.5,1,0,11,1.66,5.9],
 ['12-Bayu','Bayu',74.6,35,0,1,14,1.70,1.8],
 ['25-Ajeng','Ajeng',73.4,25,0,1,10,1.62,3.6],
 ['04-Riyan','Riyan',24,13.5,1,0,12,1.70,0.3],
];
const LANSIA = new Set(['Mbah Surip','Pak Nonot','Pak Sugio','Pak Jaslan','Mbah Saripah','Mbah Jah']);
const actors = [];
let actorsReady = false, lastActorT = 0;
async function loadActors() {
  for (const [file, nama, x, z, dx, dz, len, tinggi, fase] of TOKOH) {
    const gltf = await loader.loadAsync('../asset-ringan-v5/tokoh/' + file + '-ringan.glb') // tokoh decimate 40%, animasi utuh;
    const root = gltf.scene;
    const box = new THREE.Box3().setFromObject(root);
    const hAsli = box.max.y - box.min.y, skala = tinggi / hAsli;
    root.scale.setScalar(skala); root.position.y = -box.min.y * skala;
    root.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } }); // tokoh: bayangan blob
    const holder = new THREE.Group(); holder.add(root);
    const blob = new THREE.Mesh(new THREE.CircleGeometry(0.44, 20),
      new THREE.MeshBasicMaterial({ color: 0x14301c, transparent: true, opacity: 0.32, depthWrite: false }));
    blob.rotation.x = -Math.PI / 2; blob.position.y = 0.06; holder.add(blob);
    holder.position.set(x, 0, z); scene.add(holder);
    const mixer = new THREE.AnimationMixer(root);
    const actions = {};
    for (const clip of gltf.animations) {
      const act = mixer.clipAction(clip); act.enabled = true;
      act.setLoop(THREE.LoopRepeat, Infinity); actions[clip.name] = act;
    }
    actors.push({ nama, x, z, dx, dz, len, fase, holder, mixer, actions, aktif: null,
      speed: LANSIA.has(nama) ? 0.72 : 1.08, tinggiAsli: +hAsli.toFixed(3), skala: +skala.toFixed(3),
      animasi: gltf.animations.map(c => c.name) });
  }
  // motor: PCX parkir depan rumah Azis gang barat muka jalan,
  // CRF parkir dekat pos ronda/gapura. Jok hitam bawaan GLB.
  const motors = [['../trailer/pcx-remeshy.glb', -72.4, -19.2, -Math.PI/2 + 0.12],
                  ['../trailer/crf-remeshy.glb', 10.5, -128.5, Math.PI/2 - 0.15]];
  for (const [file, x, z, rot] of motors) {
    const gltf = await loader.loadAsync(file);
    const o = gltf.scene;
    o.traverse(m => { if (m.isMesh) { m.castShadow = true; m.receiveShadow = true; } });
    o.position.set(x, 0, z); o.rotation.y = rot; scene.add(o);
  }
  actorsReady = true;
  window.infoTokoh = actors.map(a => ({ nama: a.nama, animasi: a.animasi, skala: a.skala }));
}
// ===== v5: simulasi tokoh langkah-tetap deterministik (anti-glitch) =====
// Posisi diintegrasikan per langkah 1/30 dtk; Lambai = berhenti dulu
// (kecepatan meluruh ke 0) baru melambai, tidak meluncur sambil
// melambai. Bobot animasi Diam/Jalan/Lambai dicampur halus, tidak
// reset/crossfade mendadak. Segmen render paralel: pre-roll simulasi
// dari t=0 tanpa render, hasil identik dengan render satu jalan.
const SIM_DT = 1 / 30;
let simT = 0;
function resetActors() {
  simT = 0;
  for (const a of actors) {
    a.s = Math.sin(a.fase * 2.3) * a.len * 0.32;
    a.dir = Math.cos(a.fase * 2.3) >= 0 ? 1 : -1;
    a.speedF = 1; a.pauseT = 0; a.lambai = false;
    a.heading = Math.atan2(a.dx * a.dir, a.dz * a.dir);
    a.w = { Diam: 0, Jalan: 1, Lambai: 0 };
    a.stateNow = 'jalan';
    for (const k in a.actions) { a.actions[k].reset(); a.actions[k].play();
      a.actions[k].setEffectiveWeight(a.w[k] || 0); }
    a.holder.visible = true;
    a.holder.position.set(a.x + a.dx * a.s, 0, a.z + a.dz * a.s);
    a.holder.rotation.y = a.heading;
  }
}
function stepActors(camPos) {
  for (const a of actors) {
    const px = a.x + a.dx * a.s, pz = a.z + a.dz * a.s;
    const dCam = camPos ? Math.hypot(camPos.x - px, camPos.z - pz) : 999;
    // histeresis Lambai: masuk <10,5 m, keluar >13 m (tidak kedip di batas)
    if (camPos && camPos.y < 14 && dCam < 10.5) a.lambai = true;
    else if (!camPos || camPos.y >= 14 || dCam > 13) a.lambai = false;
    if (a.pauseT > 0) a.pauseT -= SIM_DT;
    const mauJalan = !a.lambai && a.pauseT <= 0;
    a.speedF += ((mauJalan ? 1 : 0) - a.speedF) * Math.min(1, SIM_DT * 3.2);
    if (mauJalan || a.speedF > 0.02) {
      a.s += a.dir * a.speed * a.speedF * SIM_DT;
      if (a.s > a.len / 2) { a.s = a.len / 2; a.dir = -1; a.pauseT = 1.6 + (a.fase % 1) * 1.4; }
      if (a.s < -a.len / 2) { a.s = -a.len / 2; a.dir = 1; a.pauseT = 1.6 + (a.fase % 1) * 1.4; }
    }
    const nx = a.x + a.dx * a.s, nz = a.z + a.dz * a.s;
    a.holder.position.set(nx, 0, nz);
    if (!camPos || camPos.y > 40 || dCam < 72) a.holder.visible = true;
    else if (dCam > 88) a.holder.visible = false; // histeresis, tokoh ~12px di jarak itu
    const headingTujuan = a.lambai && camPos
      ? Math.atan2(camPos.x - nx, camPos.z - nz)
      : Math.atan2(a.dx * a.dir, a.dz * a.dir);
    let dh = headingTujuan - a.heading;
    while (dh > Math.PI) dh -= 2 * Math.PI; while (dh < -Math.PI) dh += 2 * Math.PI;
    a.heading += dh * Math.min(1, SIM_DT * 4.5);
    a.holder.rotation.y = a.heading;
    const target = a.lambai ? 'Lambai' : (a.speedF > 0.45 ? 'Jalan' : 'Diam');
    for (const k of ['Diam', 'Jalan', 'Lambai']) {
      const goal = k === target ? 1 : 0;
      a.w[k] += (goal - a.w[k]) * Math.min(1, SIM_DT * 5);
      if (a.actions[k]) a.actions[k].setEffectiveWeight(Math.max(0, a.w[k]));
    }
    if (a.actions.Jalan) a.actions.Jalan.timeScale =
      Math.max(0.12, a.speedF) * a.speed / 1.12;
    if (dCam < 135) a.mixer.update(SIM_DT); // tokoh adoh cilik, pose beku ora ketok
    a.stateNow = target === 'Lambai' ? 'lambai' : target === 'Jalan' ? 'jalan' : 'diam';
    a.posNow = [nx, nz];
  }
  simT += SIM_DT;
}
function updateActors(t, camPos) { // untuk still/interaktif: maju ke t
  if (!actorsReady) return;
  if (actors[0].s === undefined || t < simT - 0.001) resetActors();
  let guard = 0;
  while (simT < t - 0.0001 && guard++ < 4000) stepActors(camPos);
}

// ================= v5: KELILING DESA (video 72 dtk, 30 fps) =================
// Rute sama v4: gapura -> tengah -> gang barat -> gang selatan ->
// gang timur -> lapangan -> [fade hitam penuh] taman danau+jembatan
// -> [fade] pos ronda/gapura -> [fade] aerial tutup. Kamera spline
// Catmull-Rom kecepatan rata (tidak berhenti-jalan tiap titik),
// di tengah badan jalan (tidak tembus wit/tembok), look spline halus.
const TOUR_DUR = 72;
const SHOTS = [
  { t0: 0, t1: 56, keys: [ // [t, camX,camY,camZ, lookX,lookY,lookZ]
    [0, 0,2.4,-198, 0,6,-156], [4, 0,2.0,-168, 8,3,-134], [8, 0,1.9,-132, 10,2,-122],
    [14, 0,1.9,-72, -8,4,-34], [19, 0,1.9,-18, -20,2.5,8], [22, -16,1.9,2, -23,1.8,10.5],
    [26, -42,1.9,-1, -68,2.2,12], [29, -75,1.9,0, -73,2,18], [32, -76,1.9,14, -73,2,32],
    [36, -76.5,1.9,40, -74,2.2,58], [40, -76,1.9,68, -58,2.5,90], [43, -62,1.9,92, -38,2.2,92],
    [46, -20,1.9,92, 4,2.2,80], [48, 16,1.9,92, 48,2.2,92], [50, 60,1.9,92, 76,2.5,68],
    [52, 76.5,1.9,56, 74,2.2,32], [54, 76.5,1.9,22, 92,2.5,2], [55.5, 98,2.6,0, 138,3,0],
    [56, 114,3.0,0, 140,3,0] ] },
  { t0: 57, t1: 61.5, keys: [
    [57, -82,2.2,-94, -108,3,-118], [59.5, -98,2.4,-103, -126,3.5,-108],
    [61.5, -114,3.0,-101, -138,4,-112] ] },
  { t0: 62.5, t1: 65.5, keys: [
    [62.5, 4,2.4,-140, 15,3,-134], [64, 0,3.2,-150, 0,7,-158], [65.5, -2,4.2,-164, 0,7,-158] ] },
  { t0: 66.5, t1: 72, keys: [
    [66.5, 0,42,-232, 0,0,-70], [69.5, 0,86,-228, 0,0,-48], [72, 0,122,-222, 0,0,-34] ] },
];
for (const sh of SHOTS) {
  sh.camCurve = new THREE.CatmullRomCurve3(
    sh.keys.map(k => new THREE.Vector3(k[1], k[2], k[3])), false, 'centripetal');
  sh.lookCurve = new THREE.CatmullRomCurve3(
    sh.keys.map(k => new THREE.Vector3(k[4], k[5], k[6])), false, 'centripetal');
}
const easeShot = u => { // lembut di ujung shot saja, tengah kecepatan rata
  const sm = u * u * (3 - 2 * u); return u * 0.72 + sm * 0.28; };
function tourAt(t) {
  t = Math.max(0, Math.min(TOUR_DUR, t));
  let sh = SHOTS[SHOTS.length - 1];
  for (const s of SHOTS) if (t <= s.t1) { sh = s; break; }
  if (t < sh.t0) sh = SHOTS[Math.max(0, SHOTS.indexOf(sh) - 1)];
  // parameter spline per segmen key berwaktu: alon ning klaster tokoh
  let ki = 0; while (ki < sh.keys.length - 2 && t > sh.keys[ki + 1][0]) ki++;
  const ka = sh.keys[ki], kb = sh.keys[ki + 1];
  const local = easeShot(Math.max(0, Math.min(1, (t - ka[0]) / Math.max(0.001, kb[0] - ka[0]))));
  const u = (ki + local) / (sh.keys.length - 1);
  // fade: hitam PENUH sebelum pindah zona, tahan, baru membuka
  let fade = 0;
  for (const [a, b, c, d] of [[55.6,56.2,56.8,57.4],[61.2,61.7,62.2,62.8],[65.2,65.7,66.2,66.9]]) {
    if (t > a && t < d) fade = Math.max(fade,
      t < b ? (t - a) / (b - a) : t > c ? 1 - (t - c) / (d - c) : 1);
  }
  return { cam: sh.camCurve.getPoint(u), look: sh.lookCurve.getPoint(u), fade };
}
window.TOUR_DUR = TOUR_DUR;
window.prepareTour = (t) => { // pre-roll simulasi deterministik ke t
  resetActors();
  for (let tt = 0; tt < t - 0.0001; tt += SIM_DT) stepActors(tourAt(tt).cam);
  return { simT };
};
let lastFrameT = -1;
window.renderFrame = async (t) => {
  if (t < lastFrameT - 0.001 || t - lastFrameT > 0.2) window.prepareTour(t);
  const { cam, look, fade } = tourAt(t);
  applyMode('pagi');
  camera.position.copy(cam); camera.lookAt(look);
  camera.fov = 46; camera.updateProjectionMatrix();
  applyZoneVisibility(look, cam.y > 40 ? 470 : 165);
  lampGlowGroup.children.forEach(sp => sp.visible = false);
  birds.visible = true;
  // bayangan mengikuti kamera tersnap grid 2 m: tajam, tidak flicker
  const sx = Math.round(look.x / 2) * 2, sz = Math.round(look.z / 2) * 2;
  sun.position.set(sx + 85, 150, sz + 48);
  sun.target.position.set(sx, 0, sz); sun.target.updateMatrixWorld();
  stepActors(cam); simT = Math.max(simT, t);
  setSkyTime(t);
  const fadeEl = document.getElementById('fade');
  if (fadeEl) fadeEl.style.opacity = String(Math.max(0, Math.min(1, fade)));
  const titleEl = document.getElementById('judul');
  if (titleEl) {
    const show = t < 4.5 ? Math.min(1, t / 0.8) * Math.min(1, (4.5 - t) / 1.2)
               : t > 67.5 ? Math.min(1, (t - 67.5) / 1.2) : 0;
    titleEl.style.opacity = String(Math.max(0, show));
    titleEl.textContent = t < 30 ? 'DESA GODUGU' : 'KAMPUNG KITA — DESA GODUGU';
  }
  document.getElementById('info').style.display = 'none';
  if (Math.round(t * 30) % 4 === 0) renderer.shadowMap.needsUpdate = true;
  const _rt = performance.now(); renderer.render(scene, camera);
  window.__renderMs = performance.now() - _rt;
  lastFrameT = t;
  return { tris: renderer.info.render.triangles, calls: renderer.info.render.calls,
           lambai: actors.filter(a => a.stateNow === 'lambai').map(a => a.nama), renderMs: Math.round(window.__renderMs) };
};

const VIEWS = {
  aerial:  { cam:[0,305,350], look:[0,0,-25], radius:470 },
  tengah:  { cam:[4,82,150],  look:[0,2,-28], radius:340 },
  jalan:   { cam:[1.5,2.6,92], look:[-2,5,-90], radius:170 },
  gapura:  { cam:[0,3.2,-214], look:[0,6.5,-156], radius:160 },
  aerialPagi:  { cam:[0,305,350], look:[0,0,-25], radius:470, mode:'pagi' },
  jalanPagi:   { cam:[1.5,2.6,92], look:[-2,9,-90], radius:170, mode:'pagi' },
  gapuraPagi:  { cam:[0,3.2,-214], look:[0,6.5,-156], radius:160, mode:'pagi' },
  tengahPagi:  { cam:[4,82,150],  look:[0,2,-28], radius:340, mode:'pagi' },
  aerialMalam: { cam:[0,305,350], look:[0,0,-25], radius:470, mode:'malam' },
  jalanMalam:  { cam:[1.5,2.6,92], look:[-2,9,-90], radius:170, mode:'malam' },
  aerialHujan: { cam:[0,305,350], look:[0,0,-25], radius:470, mode:'hujan' },
  jalanHujan:  { cam:[1.5,2.6,92], look:[-2,9,-90], radius:170, mode:'hujan' },
  persimpangan: { cam:[-52,26,52], look:[-74,2,-2], radius:190 },
  rumahMepet: { cam:[-78,3.0,58], look:[-70,4,-30], radius:170 },
  selatan: { cam:[26,38,178], look:[-14,2,82], radius:260 },
  tokohGapura: { cam:[0,2.4,-196], look:[4,5,-150], radius:170, mode:'pagi', t:6 },
  tokohTengah: { cam:[-14,1.9,2], look:[-26,2.2,14], radius:180, mode:'pagi', t:24 },
  tokohGangBarat: { cam:[-76.2,1.9,-20.5], look:[-73.6,2.2,-29.5], radius:170, mode:'pagi', t:24 },
  tokohWarung: { cam:[-80.5,1.9,7], look:[-70.5,2.4,13], radius:170, mode:'pagi', t:31 },
  tokohWarkop: { cam:[-4,1.9,84], look:[7,2.2,76], radius:180, mode:'pagi', t:46 },
  tokohSelatan: { cam:[-54,1.9,89.5], look:[-39,2.2,91.5], radius:200, mode:'pagi', t:42 },
  tokohTimur: { cam:[75.6,1.9,17], look:[73.8,2.2,33], radius:180, mode:'pagi', t:54 },
  tokohTaman: { cam:[-84,2.2,-96], look:[-116,3,-116], radius:190, mode:'pagi', t:61 },
  sumurHalaman: { cam:[-52,2.0,-26], look:[-62,1.6,-17], radius:170, mode:'pagi', t:10 },
  tengahBaru: { cam:[-14,1.9,-2], look:[-24,1.8,10.5], radius:180, mode:'pagi', t:22 },
};
window.renderView = async (name, mode) => {
  const v = VIEWS[name];
  applyMode(mode || v.mode || 'pagi');
  const focus = new THREE.Vector3(...v.look);
  await ensureZones(focus, v.radius);
  camera.position.set(...v.cam);
  camera.lookAt(focus);
  applyZoneVisibility(focus, v.radius);
  lampGlowGroup.children.forEach(sp =>
    sp.visible = sp.position.distanceTo(camera.position) > 22);
  birds.visible = currentMode === 'pagi' && v.radius <= 300;
  updateActors(v.t ?? 8, camera.position);
  // embun hanya kejauhan pegunungan, desa tetap tajam
  const fogRange = { pagi:[220,850], malam:[260,900], hujan:[300,950] }[currentMode];
  scene.fog.near = fogRange[0]; scene.fog.far = fogRange[1];
  document.getElementById('info').style.display = 'none';
  renderer.shadowMap.needsUpdate = true;
  renderer.render(scene, camera);
  return { placed: placed.length, visible: placed.filter(p => p.group.visible).length,
           tris: renderer.info.render.triangles, calls: renderer.info.render.calls,
           tokoh: actors.length, lambai: actors.filter(a => a.stateNow === 'lambai').map(a => a.nama) };
};

(async () => {
  await treeBelt();
  /* tokoh GLB dimatikan, karakter 2D sprite */
  await window.renderView('aerialPagi');
  window.infoMap = { placed: placed.length, tris: renderer.info.render.triangles };
  window.ready = true;
})();
if (!new URLSearchParams(location.search).has('still')) {
  let last = performance.now();
  let actorClock = 0;
  const tick = (now) => { const dt = Math.min(0.05, (now - last) / 1000); last = now;
    actorClock += dt; setSkyTime(actorClock); updateActors(actorClock, camera.position);
    renderer.render(scene, camera); requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
}
addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// ===== Karakter 2D Joko di maps asli =====
const texs=[];const tl=new THREE.TextureLoader();
for(let i=0;i<48;i++){const t=tl.load(`../uji-peta3d/sprite/${String(i).padStart(2,'0')}.png`);t.colorSpace=THREE.SRGBColorSpace;texs.push(t)}
const smat=new THREE.MeshBasicMaterial({map:texs[0],transparent:true,alphaTest:0.05,side:THREE.DoubleSide});
const joko=new THREE.Mesh(new THREE.PlaneGeometry(0.85,1.9),smat);joko.position.set(-16,0.95,3.2);scene.add(joko);
const bay=new THREE.Mesh(new THREE.CircleGeometry(0.42,24),new THREE.MeshBasicMaterial({color:0x000000,transparent:true,opacity:0.28}));
bay.rotation.x=-Math.PI/2;bay.position.set(-16,0.06,3.2);bay.scale.set(1,0.45,1);scene.add(bay);
window.gambar2d=async n=>{const t=n/24,x=-16+t*2.2;joko.position.x=x;bay.position.x=x;smat.map=texs[n%48];smat.needsUpdate=true;
applyMode('pagi');await ensureZones(new THREE.Vector3(x,0,0),180);applyZoneVisibility(new THREE.Vector3(x,0,0),180);
camera.position.set(x+2,2.6,13);camera.lookAt(x,1.0,0);camera.fov=46;camera.updateProjectionMatrix();
sun.position.set(x+85,150,48);sun.target.position.set(x,0,0);sun.target.updateMatrixWorld();
const jd=document.getElementById('judul');if(jd){jd.style.opacity=String(Math.max(0,Math.min(1,(t-3.5)/1.2)))}renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera);return true};
window.siap2d=()=>window.ready===true;

// ===== Semua 28 karakter aktif berjalan acak =====
const SEMUA=['01_kecil','03_kecil','05_sd','07_sd','09_sd','10_muda','12_muda','14_muda','15_muda','16_tua','18_tua','19_kecil','20_kecil','21_sd','22_sd','23_muda','24_muda','25_muda','26_tua','27_ibu','28_ibu','29_ibu','30_muda','31_muda','32_muda','33_bapak','34_bapak','35_bapak'];
const acak=(i,k)=>{const x=Math.sin(i*127.1+k*311.7)*43758.5453;return x-Math.floor(x)};
const warga=SEMUA.map((id,i)=>{
 const tex={};for(const sudut of ['depan','belakang','samping','pojok']){const t=tl.load(`../png/${id}/${sudut}.png`);t.colorSpace=THREE.SRGBColorSpace;tex[sudut]=t}
 const m=new THREE.Mesh(new THREE.PlaneGeometry(0.85,1.9),new THREE.MeshBasicMaterial({map:tex.samping,transparent:true,alphaTest:0.05,side:THREE.DoubleSide}));
 const x=-18+acak(i,1)*36,z=1+acak(i,2)*8,a=acak(i,3)*Math.PI*2,sp=0.7+acak(i,4)*0.7;
 m.position.set(x,0.95,z);scene.add(m);
 const b=new THREE.Mesh(new THREE.CircleGeometry(0.4,20),new THREE.MeshBasicMaterial({color:0x000000,transparent:true,opacity:0.25}));
 b.rotation.x=-Math.PI/2;b.position.set(x,0.06,z);b.scale.set(1,0.45,1);scene.add(b);
 return {m,b,tex,x,z,vx:Math.cos(a)*sp,vz:Math.sin(a)*sp*0.45,seed:i};
});
window.gambar2d=async n=>{const t=n/24,dt=1/24;
 for(const w of warga){
  if(n>0){w.x+=w.vx*dt;w.z+=w.vz*dt;
   if(w.x<-19||w.x>19)w.vx*=-1; if(w.z<0.5||w.z>9.5)w.vz*=-1;
   w.x=Math.max(-19,Math.min(19,w.x));w.z=Math.max(0.5,Math.min(9.5,w.z));
   if(n%72===0){const a=acak(w.seed,n)*Math.PI*2,sp=0.7+acak(w.seed,n+1)*0.7;w.vx=Math.cos(a)*sp;w.vz=Math.sin(a)*sp*0.45}
  }
  const sudut=Math.abs(w.vx)>Math.abs(w.vz)*1.6?'samping':(w.vz>0?'depan':'belakang');
  w.m.material.map=w.tex[sudut];w.m.material.needsUpdate=true;
  w.m.scale.x=(sudut==='samping'&&w.vx<0)?-1:1;
  w.m.position.set(w.x,0.95+Math.abs(Math.sin(t*7+w.seed))*0.05,w.z);
  w.b.position.set(w.x,0.06,w.z);
 }
 applyMode('pagi');await ensureZones(new THREE.Vector3(0,0,0),180);applyZoneVisibility(new THREE.Vector3(0,0,0),180);
 const jd=document.getElementById('judul');if(jd)jd.style.opacity=String(Math.max(0,Math.min(1,(t-2.5)/1.2)));
 camera.position.set(0,3.4,25-t*0.7);camera.lookAt(0,1.3,2);camera.fov=46;camera.updateProjectionMatrix();
 sun.position.set(85,150,48);sun.target.position.set(0,0,0);sun.target.updateMatrixWorld();
 renderer.shadowMap.needsUpdate=true;renderer.render(scene,camera);return true};
