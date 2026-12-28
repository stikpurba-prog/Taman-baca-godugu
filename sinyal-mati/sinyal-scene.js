// Ditempel pasang_sinyal.py ke salinan scene-map Godugu v5 (maps Kampung Kita asli).
// Adegan 1: kampung pagi dari maps asli + menara sinyal di bukit utara, lampu MATI.
// Adegan 2: Bu Lastri (sprite 27_ibu asli) depan joglo barat, tangan terangkat.
async function siapkanSinyal() {
  // --- menara sinyal: rangka baja 3 kaki di arah pegunungan utara ---
  const baja = new THREE.MeshStandardMaterial({ color: 0x4a5058, roughness: .6, metalness: .4 });
  const menara = new THREE.Group();
  const TINGGI = 42;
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
  menara.position.set(-58, 6, -215);   // di lereng arah pegunungan utara maps
  scene.add(menara);

  // --- Bu Lastri sprite asli depan joglo barat ---
  const loader2 = new THREE.TextureLoader();
  const tex = await loader2.loadAsync('../lembar-lambai/27_ibu.png');
  tex.colorSpace = THREE.SRGBColorSpace; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
  tex.repeat.set(1 / 8, 1); tex.offset.x = 2 / 8;   // frame lambai: tangan terangkat
  const px = 1.7 / 310;
  const geo = new THREE.PlaneGeometry(200 * px, 340 * px); geo.translate(0, 156 * px, 0);
  const buLastri = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, alphaTest: .4, side: THREE.DoubleSide, toneMapped: false, fog: false }));
  buLastri.position.set(-78.7, .03, -13);
  const bayang = new THREE.Mesh(new THREE.CircleGeometry(.32, 20),
    new THREE.MeshBasicMaterial({ color: 0x14301c, transparent: true, opacity: .34, depthWrite: false }));
  bayang.rotation.x = -Math.PI / 2; bayang.scale.y = .55; bayang.position.set(-78.7, .025, -13);
  scene.add(buLastri, bayang);

  const KANDIDAT = {
    // adegan 1: kampung + menara
    a1a: { cam: [46, 42, 96], look: [-34, 14, -170], fokus: [-20, 0, -60], radius: 470 },
    a1b: { cam: [0, 26, 40], look: [-40, 20, -210], fokus: [-30, 0, -80], radius: 470 },
    a1c: { cam: [-6, 64, 150], look: [-30, 8, -150], fokus: [-15, 0, -40], radius: 470 },
    a1d: { cam: [70, 20, -40], look: [-58, 30, -215], fokus: [-40, 0, -120], radius: 470 },
    // adegan 2: Bu Lastri depan joglo
    a2a: { cam: [-86.5, 2.0, -8.5], look: [-78.7, 1.15, -13], fokus: [-78.7, 0, -13], radius: 170 },
    a2b: { cam: [-84.5, 1.7, -16.5], look: [-78.7, 1.1, -13], fokus: [-78.7, 0, -13], radius: 170 },
  };
  window.sinyalView = async (nama) => {
    const v = KANDIDAT[nama];
    applyMode('pagi');
    const fokus = new THREE.Vector3(...v.fokus);
    await ensureZones(fokus, v.radius);
    camera.position.set(...v.cam); camera.lookAt(...v.look);
    applyZoneVisibility(fokus, v.radius);
    lampGlowGroup.children.forEach(sp => sp.visible = false);
    sun.position.set(fokus.x - 60, 150, fokus.z + 48); sun.target.position.copy(fokus); sun.target.updateMatrixWorld();
    setSkyTime(2);
    buLastri.rotation.y = Math.atan2(camera.position.x - buLastri.position.x, camera.position.z - buLastri.position.z);
    for (const id of ['judul', 'info', 'fade']) { const e = document.getElementById(id); if (e) e.style.display = 'none'; }
    renderer.shadowMap.needsUpdate = true; renderer.render(scene, camera);
    return nama;
  };
  window.siapSinyal = Object.keys(KANDIDAT);
}
siapkanSinyal().catch(e => { window.galat = String(e && e.stack || e); });
