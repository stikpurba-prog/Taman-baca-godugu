// pejalan2d.js — karakter 2D (lembar sprite) berjalan di maps three.js: maju, mundur, samping.
// const orang = buatPejalan2D(THREE, scene, { lembar:'lembar2d/30_muda.png', langkah:232, peta:[meshTanah] });
// tiap frame: orang.update(dt, camera, { maju:-1..1, samping:-1..1 (+ = kanan), putar:-1..1 });
function buatPejalan2D(THREE, scene, o) {
  const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
  const px = (o.tinggi || 1.7) / 310, laju = o.laju || 1.3;
  const tex = new THREE.TextureLoader().load(o.lembar);
  tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter; tex.repeat.set(1 / 9, 1 / 3);
  const geo = new THREE.PlaneGeometry(200 * px, 340 * px); geo.translate(0, 156 * px, 0);   // titik asal = telapak
  const gambar = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, alphaTest: .4, side: THREE.DoubleSide }));
  const bayang = new THREE.Mesh(new THREE.CircleGeometry(.26, 20), new THREE.MeshBasicMaterial({ color: 0, transparent: true, opacity: .28, depthWrite: false }));
  bayang.rotation.x = -Math.PI / 2; bayang.scale.y = .55; scene.add(gambar, bayang);
  const sinar = new THREE.Raycaster();
  const tanah = (x, z, dari) => { if (!o.peta) return 0; sinar.set(V(x, dari + .7, z), V(0, -1, 0));
    const h = sinar.intersectObjects(o.peta, true)[0]; return h ? h.point.y : dari; };
  const pos = (o.mulai || V()).clone(); pos.y = tanah(pos.x, pos.z, pos.y);
  let arah = o.arah || 0, fase = 0, baris = 0, cermin = 1;

  function update(dt, camera, k = {}) {
    dt = Math.min(dt, .05); arah -= (k.putar || 0) * 2 * dt;
    const depan = V(Math.sin(arah), 0, Math.cos(arah)), kanan = V(-Math.cos(arah), 0, Math.sin(arah));
    const gerak = depan.clone().multiplyScalar(k.maju || 0).addScaledVector(kanan, k.samping || 0);
    if (gerak.length() > 1) gerak.normalize();
    const menyamping = Math.abs(k.samping || 0) > Math.abs(k.maju || 0), mundur = !menyamping && (k.maju || 0) < 0;
    const siklus = o.langkah * px, v = laju * (mundur ? .65 : 1) * gerak.length();
    if (gerak.lengthSq() > 0) pos.addScaledVector(gerak.clone().normalize(), v * dt);
    pos.y = tanah(pos.x, pos.z, pos.y);
    // frame ditentukan oleh JARAK tempuh, bukan waktu: kaki tidak meluncur
    fase = v > .02 ? (fase + (mundur ? -1 : 1) * v * dt / siklus + 1) % 1 : 0;
    const kam = camera.position.clone().sub(pos); kam.y = 0; kam.normalize();
    const kamKanan = V(kam.z, 0, -kam.x), hadap = menyamping ? gerak.clone().normalize() : depan, d = hadap.dot(kam);
    if (menyamping || Math.abs(d) < .6) { baris = 1; cermin = hadap.dot(kamKanan) < 0 ? -1 : 1; }
    else { baris = d > 0 ? 0 : 2; cermin = 1; }
    const kolom = v > .02 ? Math.floor(fase * 8) % 8 : 8;
    tex.offset.set(kolom / 9, 1 - (baris + 1) / 3);
    gambar.position.copy(pos); gambar.scale.x = cermin; gambar.rotation.y = Math.atan2(kam.x, kam.z);
    bayang.position.set(pos.x, pos.y + .015, pos.z);
  }
  return { gambar, posisi: pos, update, get arah() { return arah; }, hapus() { scene.remove(gambar, bayang); tex.dispose(); } };
}
