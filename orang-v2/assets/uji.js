// test stage for the person: show(pose, t, [cam x,y,z], [look x,y,z], fov)
import * as T from "three"; import { loadOrang } from "./orang2.js"; import { RoomEnvironment } from "./lib/jsm/environments/RoomEnvironment.js";
const q = new URLSearchParams(location.search), r = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(innerWidth, innerHeight); document.body.append(r.domElement);
r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap; r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
const s = new T.Scene(); s.background = new T.Color(0x6f777c); s.environment = new T.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.03).texture; s.environmentIntensity = 0.42;
const k = new T.DirectionalLight(0xfff0dc, 2.6); k.position.set(2.2, 3.6, 2.6); k.castShadow = true; k.shadow.mapSize.set(4096, 4096); Object.assign(k.shadow.camera, { left: -1.4, right: 1.4, top: 2, bottom: -1, near: 1, far: 9 }); k.shadow.normalBias = 0.006; k.shadow.bias = -0.0004; k.shadow.radius = 4; s.add(k, k.target); k.target.position.set(0, 0.9, 0);
const rim = new T.DirectionalLight(0xbfd6ff, 1.2); rim.position.set(-2, 2.5, -3); s.add(rim);
const g = new T.Mesh(new T.CircleGeometry(8, 48), new T.MeshStandardMaterial({ color: 0x7a7468, roughness: 1 })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; s.add(g);
const cam = new T.PerspectiveCamera(30, innerWidth / innerHeight, 0.05, 50), M = await loadOrang(s, "assets/orang2.glb"), props = new T.Group(); s.add(props);
window.show = (pose, t, c, l, fov = 30) => { props.clear(); M.put([0, 0, 0], 0); (M.poses[pose] || (() => {}))(t, props); cam.position.set(...c); cam.lookAt(...l); cam.fov = fov; cam.updateProjectionMatrix(); r.render(s, cam); return 1; }; window.ready = 1;
window.clay = (on) => M.mesh.forEach((m) => { m.userData.o ??= m.material; const n = m.userData.o.name; m.material = on ? new T.MeshStandardMaterial({ color: n === "eyes" ? 0x3355ff : n === "lash" ? 0xff2222 : 0xc8b8a8, roughness: 0.7, wireframe: on === 2 && n === "body" }) : m.userData.o; m.visible = !(on && n === "hair"); });
