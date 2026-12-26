// jalan2d.js — buatan Y sendiri: karakter 2D jalan di maps three.js.
// Lembar sprite dibuat dari code karakter kita (bangun.py + animasi.py).
function buatJalan2D(THREE, scene, o) {
  const tex = {};
  for (const sudut of ['depan','samping','belakang']) {
    tex[sudut] = [];
    for (let n = 0; n < 8; n++) {
      const t = new THREE.TextureLoader().load(`sprite-jalan/${o.id}/${sudut}/${n}.png`);
      t.colorSpace = THREE.SRGBColorSpace; tex[sudut].push(t);
    }
  }
  const gambar = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.9),
    new THREE.MeshBasicMaterial({ map: tex.samping[0], transparent: true, alphaTest: 0.05, side: THREE.DoubleSide }));
  const bayang = new THREE.Mesh(new THREE.CircleGeometry(0.4, 20),
    new THREE.MeshBasicMaterial({ color: 0, transparent: true, opacity: 0.25 }));
  bayang.rotation.x = -Math.PI / 2; bayang.scale.y = 0.45;
  scene.add(gambar, bayang);
  const pos = o.mulai.clone(); let arah = o.arah || 0, jarak = 0;
  function update(dt, camera, putar) {
    arah += putar * dt;
    const vx = Math.sin(arah), vz = Math.cos(arah), laju = o.laju || 1.1;
    pos.x += vx * laju * dt; pos.z += vz * laju * dt; jarak += laju * dt;
    const frame = Math.floor(jarak / 0.18) % 8;
    const keKamera = camera.position.clone().sub(pos); keKamera.y = 0; keKamera.normalize();
    const dot = vx * keKamera.x + vz * keKamera.z;
    const kanan = vx * keKamera.z - vz * keKamera.x;
    const sudut = Math.abs(dot) < 0.6 ? 'samping' : (dot > 0 ? 'depan' : 'belakang');
    gambar.material.map = tex[sudut][frame]; gambar.material.needsUpdate = true;
    gambar.scale.x = (sudut === 'samping' && kanan < 0) ? -1 : 1;
    gambar.position.set(pos.x, 0.95, pos.z);
    gambar.lookAt(camera.position.x, 0.95, camera.position.z);
    bayang.position.set(pos.x, 0.06, pos.z);
  }
  return { posisi: pos, update, get arah() { return arah; } };
}
