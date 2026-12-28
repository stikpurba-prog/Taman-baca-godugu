// Ditempel pasang_sinyal.py ke salinan scene-map Godugu v5 (maps Kampung Kita asli).
// Adegan 1: kampung pagi dari maps asli + menara sinyal di bukit utara, lampu MATI.
// Adegan 2: Bu Lastri (sprite 27_ibu asli) depan joglo barat, tangan terangkat.
async function siapkanSinyal() {
  // SALINAN khusus latar Sinyal Mati: file maps asli tidak diubah.
  renderer.toneMappingExposure = 1.34;
  hemi.intensity = 1.65;
  scene.traverse(o => {
    const nama = (o.name || '').toLowerCase();
    const pos = new THREE.Vector3(); o.getWorldPosition(pos);
    const dekatWarkop = Math.abs(pos.x - 8) < 9 && Math.abs(pos.z - 76) < 9;
    const dekatJoglo = Math.abs(pos.x + 74) < 7 && Math.abs(pos.z + 13) < 7;
    if (dekatWarkop && /pagar|fence|pohon|tree/.test(nama)) o.visible = false;
    if (dekatJoglo && /pagar|semak|hedge/.test(nama)) o.visible = false;
    if (o.isMesh) {
      const bb = new THREE.Box3().setFromObject(o);
      const c = bb.getCenter(new THREE.Vector3());
      const uk = bb.getSize(new THREE.Vector3());
      // pagar tanaman depan joglo + pagar kayu depan warkop: sembunyikan di salinan
      if (c.x > -81 && c.x < -70 && c.z > -22 && c.z < -4 && c.y < 1.3 && uk.y > .5 && (uk.x > 1.5 || uk.z > 2)) o.visible = false;
      if (c.x > 2 && c.x < 7 && Math.abs(c.z - 76) < 7.5 && c.y < 1.3 && uk.y > .4) o.visible = false;
      if (c.x > 4 && c.x < 10 && Math.abs(c.z - 76) < 2 && c.y > 2 && c.y < 3.6 && uk.z > 4 && uk.y > 1) o.visible = false;
    }
  });
  sun.intensity = 1.55;
  // gaya referensi Bos: low-poly polos matte, warna rata kalem.
  // Warna tiap permukaan diambil dari rata-rata tekstur aslinya, lalu tekstur dilepas.
  const kanvasRata = document.createElement('canvas'); kanvasRata.width = kanvasRata.height = 8;
  const ctxRata = kanvasRata.getContext('2d', { willReadFrequently: true });
  const warnaRata = (tex) => {
    try {
      ctxRata.drawImage(tex.image, 0, 0, 8, 8);
      const d = ctxRata.getImageData(0, 0, 8, 8).data;
      let r = 0, g = 0, b = 0, n = 0;
      for (let i = 0; i < d.length; i += 4) { if (d[i + 3] < 40) continue; r += d[i]; g += d[i + 1]; b += d[i + 2]; n++; }
      if (!n) return null;
      return new THREE.Color(r / n / 255, g / n / 255, b / n / 255);
    } catch (e) { return null; }
  };
  scene.traverse(o => {
    if (!o.material) return;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    for (const m of mats) {
      const papan = /papan|sign|nama/i.test(o.name || '');
      if (!papan && m.map && m.map.image) {
        const rata = warnaRata(m.map);
        if (rata && m.color) m.color.copy(rata);
        m.map = null;
      }
      if (m.color) {
        const c = m.color, abu = (c.r + c.g + c.b) / 3;
        c.setRGB(c.r + (abu - c.r) * .22, c.g + (abu - c.g) * .22, c.b + (abu - c.b) * .22);
        c.multiplyScalar(1.04);
      }
      m.roughness = 1; m.flatShading = true; m.needsUpdate = true;
    }
  });
  // --- menara sinyal: rangka baja 3 kaki di arah pegunungan utara ---
  const baja = new THREE.MeshStandardMaterial({ color: 0x4a5058, roughness: .6, metalness: .4 });
  const menara = new THREE.Group();
  const TINGGI = 56;
  for (let k = 0; k < 3; k++) {
    const a = k / 3 * Math.PI * 2;
    const kaki = new THREE.Mesh(new THREE.CylinderGeometry(.35, .5, TINGGI, 6), baja);
    kaki.position.set(Math.cos(a) * 4.2, TINGGI / 2, Math.sin(a) * 4.2);
    kaki.rotation.z = Math.cos(a) * .17; kaki.rotation.x = -Math.sin(a) * .17;
    kaki.castShadow = true; menara.add(kaki);
  }
  for (let i = 1; i <= 6; i++) {
    const y = i * TINGGI / 7, r = 4.6 - i * .55;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(r, .16, 6, 3), baja);
    ring.rotation.x = Math.PI / 2; ring.rotation.z = Math.PI / 6; ring.position.y = y; menara.add(ring);
  }
  const platform = new THREE.Mesh(new THREE.BoxGeometry(7, .6, 7), baja);
  platform.position.y = TINGGI; menara.add(platform);
  for (const dx of [-2.2, 2.2]) {
    const panel = new THREE.Mesh(new THREE.BoxGeometry(1.1, 4.6, .5), baja);
    panel.position.set(dx, TINGGI + 2.6, 0); menara.add(panel);
  }
  const tiang = new THREE.Mesh(new THREE.CylinderGeometry(.14, .14, 7, 6), baja);
  tiang.position.y = TINGGI + 3.5; menara.add(tiang);
  const lampuMati = new THREE.Mesh(new THREE.SphereGeometry(.85, 16, 12),
    new THREE.MeshStandardMaterial({ color: 0x8a8f96, roughness: .8 })); // abu, tanpa cahaya = mati
  lampuMati.position.y = TINGGI + 7.4; menara.add(lampuMati);
  menara.position.set(-46, 4, -182);   // di lereng arah pegunungan utara maps
  scene.add(menara);

  // --- Bu Lastri sprite asli depan joglo barat ---
  const loader2 = new THREE.TextureLoader();
  const tex = await loader2.loadAsync('../lembar-lambai/27_ibu.png');
  tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
  tex.repeat.set(1 / 8, 1); tex.offset.x = 2 / 8;   // frame lambai: tangan terangkat
  const px = 1.7 / 310;
  const geo = new THREE.PlaneGeometry(200 * px, 340 * px); geo.translate(0, 156 * px, 0);
  const buLastri = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, alphaTest: .4, side: THREE.DoubleSide, toneMapped: false, fog: false }));
  buLastri.position.set(-74.6, .03, -13);
  const bayang = new THREE.Mesh(new THREE.CircleGeometry(.32, 20),
    new THREE.MeshBasicMaterial({ color: 0x14301c, transparent: true, opacity: .34, depthWrite: false }));
  bayang.rotation.x = -Math.PI / 2; bayang.scale.y = .55; bayang.position.set(-74.6, .025, -13);
  scene.add(buLastri, bayang); window.__buLastri = buLastri; window.__texBu = tex;
  const hp = new THREE.Mesh(new THREE.BoxGeometry(.09, .17, .02),
    new THREE.MeshStandardMaterial({ color: 0x14181d, roughness: .35 }));
  hp.position.set(-74.6, 1.62, -13); scene.add(hp); window.__hp = hp;

  const kanvasPapan = document.createElement('canvas'); kanvasPapan.width = 1024; kanvasPapan.height = 256;
  const xp = kanvasPapan.getContext('2d');
  xp.fillStyle = '#5a3a2e'; xp.fillRect(0, 0, 1024, 256);
  xp.strokeStyle = '#d9b77c'; xp.lineWidth = 10; xp.strokeRect(18, 18, 988, 220);
  xp.fillStyle = '#f3e9d2'; xp.textAlign = 'center';
  xp.font = 'bold 92px sans-serif'; xp.fillText('WARKOP RUSDI', 512, 118);
  xp.font = '44px sans-serif'; xp.fillText('kopi tubruk - gorengan - indomie', 512, 196);
  const papanBaru = new THREE.Mesh(new THREE.PlaneGeometry(7.4, 1.85),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(kanvasPapan) }));
  papanBaru.position.set(6.7, 2.75, 76); papanBaru.rotation.y = -Math.PI / 2;
  scene.add(papanBaru);

  // tambahan naskah: rak buku, tikar, meja, lampu teras di balai desa; benda lapisan depan di tepi frame
  const kayu = new THREE.MeshStandardMaterial({ color: 0xa97c50, roughness: 1, flatShading: true });
  const kayu2 = new THREE.MeshStandardMaterial({ color: 0x8a6238, roughness: 1, flatShading: true });
  const balok = (w,h,d,mat,x,y,z,ry=0) => { const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),mat);
    m.position.set(x,y,z); m.rotation.y=ry; m.castShadow=m.receiveShadow=true; scene.add(m); return m; };
  // rak buku di teras balai (-33,-34)
  balok(2.2,1.7,.45,kayu,-36.5,.85,-31.5,.5);
  const warnaBuku=[0xc46a5a,0x6a8ab5,0xd9b36c,0x7d9a6e,0xa88ab5];
  for(let r=0;r<3;r++) for(let i=0;i<6;i++){
    const b=balok(.24,.4,.3,new THREE.MeshStandardMaterial({color:warnaBuku[(i+r)%5],roughness:1,flatShading:true}),
      -37.25+i*.32,.42+r*.52,-31.15-i*.17,.5);
  }
  balok(3.2,.05,2.2,new THREE.MeshStandardMaterial({color:0xc4a460,roughness:1,flatShading:true}),-33,.06,-29.5,.2); // tikar
  balok(1.6,.08,.9,kayu,-30.5,.62,-30.8,.2); // meja
  for(const dx of [-.7,.7]) for(const dz of [-.35,.35]) balok(.08,.6,.08,kayu2,-30.5+dx,.3,-30.8+dz);
  // lampu teras joglo + balai (bola hangat, tangkai)
  for(const [x,y,z] of [[-72.35,2.35,-10.7],[-33,3.0,-30.4]]){
    balok(.05,.5,.05,kayu2,x,y+.35,z);
    const bola=new THREE.Mesh(new THREE.SphereGeometry(.12,12,10),
      new THREE.MeshStandardMaterial({color:0xffe2a0,emissive:0xffc46b,emissiveIntensity:.85,roughness:1}));
    bola.position.set(x,y,z); scene.add(bola);
  }
  // benda lapisan depan tepi frame: pot tanaman + tiang
  for(const [x,z] of [[-78.6,-5.4],[3.4,66.8]]){
    const pot=new THREE.Mesh(new THREE.CylinderGeometry(.2,.15,.3,10),
      new THREE.MeshStandardMaterial({color:0xb56a4a,roughness:1,flatShading:true}));
    pot.position.set(x,.15,z); pot.castShadow=true; scene.add(pot);
    const daun=new THREE.Mesh(new THREE.IcosahedronGeometry(.3,0),
      new THREE.MeshStandardMaterial({color:0x7ba468,roughness:1,flatShading:true}));
    daun.position.set(x,.55,z); daun.castShadow=true; scene.add(daun);
  }
  const KANDIDAT = {
    // adegan 1: kampung + menara
    a1a: { cam: [16, 13, 26], look: [-42, 24, -182], fokus: [-30, 0, -80], radius: 470 },
    a1b: { cam: [-2, 7, -30], look: [-46, 30, -182], fokus: [-35, 0, -100], radius: 470 },
    a1c: { cam: [34, 30, 70], look: [-40, 18, -170], fokus: [-20, 0, -60], radius: 470 },
    a1d: { cam: [-20, 4.5, -86], look: [-46, 34, -182], fokus: [-40, 0, -130], radius: 470 },
    // adegan 2: Bu Lastri di teras joglo, HP terangkat
    a2a: { cam: [-81.5, 1.9, -9.2], look: [-74.6, 1.15, -13], fokus: [-74.6, 0, -13], radius: 170 },
    a2b: { cam: [-80.5, 1.6, -16.8], look: [-74.6, 1.1, -13], fokus: [-74.6, 0, -13], radius: 170 },
    // FOTO LATAR A-G (1920x1080, bersih tanpa teks)
    latarA: { cam: [34, 92, 164], look: [-30, 6, -120], fokus: [-15, 0, -50], radius: 470 },
    latarBsedang: { cam: [-85, 2.8, -5.5], look: [-70, 1.7, -13], fokus: [-74, 0, -13], radius: 170 },
    latarBdekat: { cam: [-79.5, 1.9, -9.3], look: [-72.5, 1.35, -13], fokus: [-74, 0, -13], radius: 170 },
    latarC: { cam: [-27, 2.5, 4], look: [24, 2.6, -8], fokus: [0, 0, -2], radius: 200 },
    latarD: { cam: [1.5, 2.3, 67], look: [11.7, 1.9, 76], fokus: [11.7, 0, 76], radius: 180 },
    latarE: { cam: [-65, 2.5, 92], look: [-57, 1.7, 106], fokus: [-58, 0, 102], radius: 180 },
    latarFjauh: { cam: [-60, 8, -4], look: [-33, 2.6, -34], fokus: [-33, 0, -34], radius: 220 },
    latarFsedang: { cam: [-48, 2.7, -19], look: [-33, 2.1, -34], fokus: [-33, 0, -34], radius: 180 },
    latarFdekat: { cam: [-41.5, 1.95, -26.5], look: [-33, 1.7, -34], fokus: [-33, 0, -34], radius: 170 },
    latarG: { cam: [-48, 2.7, -19], look: [-33, 2.1, -34], fokus: [-33, 0, -34], radius: 180, mode: 'malam' },
    contohJoglo: { cam: [-74.8, 1.6, -9.8], look: [-68, 1.35, -13.6], fokus: [-72, 0, -13], radius: 170 },
    contohWarkop: { cam: [1.8, 1.65, 76], look: [12.2, 1.7, 76], fokus: [11.7, 0, 76], radius: 180 },
  };
  window.sinyalView = async (nama) => {
    buLastri.visible = false; bayang.visible = false; hp.visible = false;
    const v = KANDIDAT[nama];
    applyMode(v.mode || 'pagi');
    const fokus = new THREE.Vector3(...v.fokus);
    await ensureZones(fokus, v.radius);
    camera.position.set(...v.cam); camera.lookAt(...v.look);
    applyZoneVisibility(fokus, v.radius);
    lampGlowGroup.children.forEach(sp => sp.visible = false);
    sun.position.set(fokus.x - 60, 150, fokus.z + 48); sun.target.position.copy(fokus); sun.target.updateMatrixWorld();
    setSkyTime(2);
    buLastri.rotation.y = Math.atan2(camera.position.x - buLastri.position.x, camera.position.z - buLastri.position.z);
    hp.rotation.y = buLastri.rotation.y;
    hp.position.set(buLastri.position.x + Math.cos(buLastri.rotation.y) * .34, 1.66,
                    buLastri.position.z - Math.sin(buLastri.rotation.y) * .34);
    for (const id of ['judul', 'info', 'fade']) { const e = document.getElementById(id); if (e) e.style.display = 'none'; }
    renderer.shadowMap.needsUpdate = true; renderer.render(scene, camera);
    return nama;
  };
  window.siapSinyal = Object.keys(KANDIDAT);
}
siapkanSinyal().catch(e => { window.galat = String(e && e.stack || e); });

// ===== ANIMASI ADEGAN 1-2 (durasi mengikuti narator + jeda visual) =====
// 0-2 jeda pembuka | 2-13.39 narator 1 | 13.39-17.39 jeda visual adegan 2 | 17.39-31.10 narator 2
const DUR_ANIM = 31.10;
function buatOverlay() {
  if (document.getElementById('teksSinyal')) return;
  const t = document.createElement('div'); t.id = 'teksSinyal';
  const sk = innerWidth / 1920;
  t.style.cssText = 'position:fixed;left:0;right:0;bottom:0;height:' + (132*sk) + 'px;background:rgba(16,32,46,.62);' +
    'color:#fff;font:600 ' + (37*sk) + 'px "DejaVu Sans",sans-serif;display:flex;align-items:center;justify-content:center;' +
    'text-align:center;padding:0 ' + (120*sk) + 'px;box-sizing:border-box;z-index:9';
  document.body.appendChild(t);
  const ins = document.createElement('div'); ins.id = 'insetSinyal';
  ins.style.cssText = 'position:fixed;right:' + (90*sk) + 'px;top:' + (65*sk) + 'px;width:' + (300*sk) + 'px;height:' + (300*sk) + 'px;transform-origin:top right;transform:scale(' + sk + ');border-radius:50%;' +
    'background:rgba(16,32,46,.85);border:6px solid #fff;z-index:9;display:none;overflow:hidden';
  ins.innerHTML = '<div style="position:absolute;left:52px;bottom:88px;width:28px;height:34px;background:#8a8f96"></div>' +
    '<div style="position:absolute;left:96px;bottom:88px;width:28px;height:64px;background:#8a8f96"></div>' +
    '<div style="position:absolute;left:140px;bottom:88px;width:28px;height:94px;background:#8a8f96"></div>' +
    '<div style="position:absolute;left:184px;bottom:88px;width:28px;height:124px;background:#8a8f96"></div>' +
    '<div style="position:absolute;left:20px;top:145px;width:260px;height:20px;background:#dc322f;transform:rotate(-42deg)"></div>';
  document.body.appendChild(ins);
}
const TEKS_ANIM = [
  [2.0, 6.1, 'Di kampung Godugu, ayam bukan lagi yang pertama membangunkan orang.'],
  [6.6, 8.3, 'Yang pertama adalah bunyi HP.'],
  [9.5, 13.39, 'Sampai pagi itu, ketika menara di atas bukit mendadak diam.'],
  [17.39, 19.8, 'Bu Lastri yang pertama sadar.'],
  [20.0, 26.5, 'Ia mematikan HP, menyalakannya lagi, lalu mengangkatnya ke langit, seolah sinyal bisa dipancing.'],
  [26.9, 28.2, 'Tidak ada yang turun.'],
  [28.4, 31.10, 'Bahkan kabar dari grup arisan pun tidak.'],
];
window.sinyalAnim = async (t) => {
  buatOverlay();
  const halus = (a, b, x) => { const k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
  const lerp3 = (A, B, k) => A.map((v, i) => v + (B[i] - v) * k);
  let cam, look, fokus, radius;
  if (t < 13.39) {           // adegan 1: kamera meluncur pelan mendekati kampung+menara
    const k = halus(0, 13.39, t);
    cam = lerp3([22, 16, 42], [10, 10, 8], k); look = lerp3([-40, 22, -182], [-44, 26, -182], k);
    fokus = [-30, 0, -80]; radius = 470;
  } else {                   // adegan 2: kamera mendekat Bu Lastri di depan joglo
    const k = halus(13.39, DUR_ANIM, t);
    cam = lerp3([-83.5, 2.3, -7.6], [-79.8, 1.7, -10.4], k); look = [-74.6, 1.15, -13];
    fokus = [-74.6, 0, -13]; radius = 170;
  }
  applyMode('pagi');
  const f = new THREE.Vector3(...fokus);
  const kunci = fokus.join(',') + radius;
  if (window.__zonaKunci !== kunci) { window.__zonaKunci = kunci; await ensureZones(f, radius); }
  camera.position.set(...cam); camera.lookAt(...look);
  applyZoneVisibility(f, radius);
  lampGlowGroup.children.forEach(sp => sp.visible = false);
  sun.position.set(f.x - 60, 150, f.z + 48); sun.target.position.copy(f); sun.target.updateMatrixWorld();
  setSkyTime(2 + t * .05);
  // Bu Lastri: frame lambai berganti (tangan+HP naik turun mencari sinyal)
  const fr = [2, 3, 4, 3][Math.floor(t * 2) % 4];
  window.__texBu && (window.__texBu.offset.x = fr / 8);
  const bl = window.__buLastri, hp = window.__hp;
  if (bl) {
    bl.rotation.y = Math.atan2(camera.position.x - bl.position.x, camera.position.z - bl.position.z);
    hp.rotation.y = bl.rotation.y;
    hp.position.set(bl.position.x + Math.cos(bl.rotation.y) * .34, 1.62 + Math.sin(t * 4) * .05,
                    bl.position.z - Math.sin(bl.rotation.y) * .34);
  }
  for (const id of ['judul', 'info', 'fade']) { const e = document.getElementById(id); if (e) e.style.display = 'none'; }
  const teks = TEKS_ANIM.find(([a, b]) => t >= a && t < b);
  document.getElementById('teksSinyal').textContent = teks ? teks[2] : '';
  document.getElementById('teksSinyal').style.display = teks ? 'flex' : 'none';
  document.getElementById('insetSinyal').style.display = t >= 13.39 ? 'block' : 'none';
  renderer.shadowMap.needsUpdate = true; renderer.render(scene, camera);
  return t;
};
window.DUR_ANIM = DUR_ANIM;
