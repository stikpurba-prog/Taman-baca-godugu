// Ditempel oleh pasang_lambai.py ke salinan scene-map (satu modul: scene, camera, renderer tersedia).
// ===== ATURAN ADEGAN: ubah angka di sini =====
const RUMAH = { z: -13, depan: -75.3 };      // joglo barat di (-67.3,-13), pintunya menghadap barat
const BARIS = [-78.7, -77.3, -75.9];         // x baris depan, tengah, belakang (dekat rumah)
const JARAK = 1.2, DURASI = 15;              // jarak antar orang (m), lama video (detik)
const KAMERA = { jarak: 15, tinggi: 3.4, sudut: 18 };   // lengkung -18..+18 derajat; lebih lebar menabrak rumah seberang
// =============================================
const rombongan = [];
async function siapkanLambai() {
  const tinggi = await (await fetch('../lembar-lambai/tinggi.json')).json();
  const urut = Object.keys(tinggi).sort((a, b) => tinggi[a] - tinggi[b]);   // pendek di depan
  const px = 1.7 / 310, loader2 = new THREE.TextureLoader();
  const isi = [urut.slice(0, 9), urut.slice(9, 18), urut.slice(18)];
  for (let b = 0; b < 3; b++) for (let i = 0; i < isi[b].length; i++) {
    const tex = await loader2.loadAsync('../lembar-lambai/' + isi[b][i] + '.png');
    tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter; tex.repeat.set(1 / 8, 1);
    const geo = new THREE.PlaneGeometry(200 * px, 340 * px); geo.translate(0, 156 * px, 0);   // titik asal = telapak
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, alphaTest: .4, side: THREE.DoubleSide, toneMapped: false, fog: false }));
    const n = isi[b].length, u = (i - (n - 1) / 2) / ((n - 1) / 2);
    // setengah lingkaran: ujung barisan agak maju ke kamera; baris tengah digeser setengah jarak
    m.position.set(BARIS[b] - .5 * u * u, .03, RUMAH.z + (i - (n - 1) / 2) * JARAK + (b === 1 ? JARAK / 2 : 0));
    const bayang = new THREE.Mesh(new THREE.CircleGeometry(.3, 20), new THREE.MeshBasicMaterial({ color: 0x14301c, transparent: true, opacity: .32, depthWrite: false }));
    bayang.rotation.x = -Math.PI / 2; bayang.scale.y = .55; bayang.position.set(m.position.x, .025, m.position.z);
    scene.add(m, bayang);
    rombongan.push({ m, tex, awal: (b * 3 + i * 5) % 8 });
  }
  const fokus = new THREE.Vector3(-76.5, 1.3, RUMAH.z);
  await ensureZones(fokus, 170);
  let modeKamera = 'melengkung';
  window.setKamera = (m) => { modeKamera = m; };
  window.lambai = (t) => {
    const k = Math.min(1, t / DURASI), halus = k * k * (3 - 2 * k);
    const lengkung = (jarak, tinggi, sudut) => {
      const s = (-1 + 2 * halus) * sudut * Math.PI / 180;
      camera.position.set(fokus.x - Math.cos(s) * jarak, tinggi, fokus.z + Math.sin(s) * jarak);
    };
    applyMode('pagi');
    if (modeKamera === 'dekat') lengkung(9.5, 2.2, 10);
    else if (modeKamera === 'rendah') lengkung(12, 1.5, 14);
    else if (modeKamera === 'tinggi') lengkung(19, 9, 16);
    else if (modeKamera === 'geser') camera.position.set(fokus.x - 11, 2.6, fokus.z - 9 + 18 * halus);
    else if (modeKamera === 'dorong') lengkung(19 - 9.5 * halus, 4.5 - 2.3 * halus, 0);
    else if (modeKamera === 'tarik') lengkung(9.5 + 9.5 * halus, 2.2 + 2.3 * halus, 0);
    else lengkung(KAMERA.jarak, KAMERA.tinggi, KAMERA.sudut);
    camera.lookAt(fokus); applyZoneVisibility(fokus, 165);
    lampGlowGroup.children.forEach(sp => sp.visible = false);
    sun.position.set(fokus.x - 60, 150, fokus.z + 48); sun.target.position.copy(fokus); sun.target.updateMatrixWorld();
    setSkyTime(t);
    for (const r of rombongan) {
      r.tex.offset.x = ((Math.floor(t * 12) + r.awal) % 8) / 8;
      r.m.rotation.y = Math.atan2(camera.position.x - r.m.position.x, camera.position.z - r.m.position.z);
    }
    for (const id of ['judul', 'info', 'fade']) { const e = document.getElementById(id); if (e) e.style.display = 'none'; }
    renderer.shadowMap.needsUpdate = true; renderer.render(scene, camera);
  };
  window.DURASI = DURASI; window.siapLambai = rombongan.length;
}
siapkanLambai().catch(e => { window.galat = String(e && e.stack || e); });
