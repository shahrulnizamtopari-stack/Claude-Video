// Pictures for approval. Each look fills the scene and returns { center, labels: [[x %, y %, name, sub], ...] }.
const put = (s, o, x, z = 0, ry = 0) => { o.position.set(x, 0, z); o.rotation.y = ry; s.scene.add(o); return o; };
const aim = (s, p, t, fov) => { s.cam.fov = fov; s.cam.position.set(...p); s.cam.lookAt(...t); s.cam.updateProjectionMatrix(); };
export const LOOKS = {
  barisan(s, C, backdrop) {
    s.scene.add(backdrop()); put(s, C.makeTok({ head: [0.04, 0.16, -0.05] }), -1.12, 0, 0.16); put(s, C.makeMat({ head: [-0.06, 0.04, 0.06] }), 0, 0.05, 0); put(s, C.makeAdik({ head: [-0.08, -0.2, 0.08] }), 1.06, 0.1, -0.14);
    aim(s, [0, 1.12, 8.2], [0, 0.8, 0], 17.5); return { center: new s.THREE.Vector3(0, 0.8, 0), labels: [[24.5, 85.5, "TOK", "“Tahu dok?”"], [50, 85.5, "MAT TAHU", "“Alah, aku tahu lah!”"], [74.5, 85.5, "ADIK", "“Kan Tok dah cakap…”"]] };
  },
  mimik(s, C, backdrop) {
    s.scene.add(backdrop(0x3d4db5)); [["yakin", "bangga", [-0.06, 0.1, 0.07]], ["terkejut", "terkejut", [-0.05, 0, 0]], ["menyesal", "menyesal", [0.16, -0.12, -0.08]], ["gelak", "gelak", [-0.16, -0.08, 0.1]]].forEach(([f, a, h], i) => put(s, C.makeMat({ face: f, arms: a, head: h }), (i - 1.5) * 1.17, 0, (1.5 - i) * 0.08));
    aim(s, [0, 1.1, 9], [0, 0.82, 0], 17.5); return { center: new s.THREE.Vector3(0, 0.9, 0), labels: [[14, 85.5, "YAKIN", "sebelum"], [38, 85.5, "TERKEJUT", "bila padah sampai"], [62, 85.5, "MENYESAL", "lepas kena"], [86, 85.5, "GELAK", "bila selamat"]] };
  },
};
for (const k of ["Mat", "Tok", "Adik"]) LOOKS["dekat" + k] = (s, C, b) => { s.scene.add(b()); put(s, C["make" + k](), 0, 0, -0.35); const y = { Mat: 1.0, Tok: 0.9, Adik: 0.72 }[k]; aim(s, [0, y + 0.25, 6], [0, y - 0.06, 0], k === "Adik" ? 16 : 20.5); return { center: new s.THREE.Vector3(0, 0.8, 0) }; };
