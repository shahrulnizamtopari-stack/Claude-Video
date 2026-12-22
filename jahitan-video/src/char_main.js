import * as THREE from 'three'; import { createStall } from './char.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z), q = new URLSearchParams(location.search), W = +(q.get('w') || 540), H = Math.round(W * 16 / 9), cv = document.querySelector('#gl'); cv.width = W; cv.height = H; const w = createStall(cv, W, H);
const right = { R: [V(-1.18, -1.95, -.25), V(-2.15, -2.85, .1), V(-1.95, -1.55, 1.0)], Rd: V(.42, .62, .62), Rn: V(.85, -.25, -.30), Rs: 1, Rc: [1.15, 1.35, .8], kFlip: 1 };
const left = { L: [V(1.18, -1.95, -.25), V(2.05, -2.95, .55), V(1.32, -2.12, 1.50)], Ld: V(-.85, .10, .12), Ln: V(-.10, -1, .1), Ls: -1, Lc: [.30, .35, .3] };
const S = {
  grin: { ...right, ...left, mouth: { w: .36, h: .13, curve: .55, teeth: true }, look: [.05, .26], lidUp: .42, lidLo: .38, brow: .02, browTilt: .0, tilt: -.07, turn: .08, nod: .08 },
  shock: { ...right, R: [V(-1.18, -1.95, -.25), V(-2.05, -3.0, .3), V(-1.75, -2.55, 1.6)], Rd: V(.45, .35, .8), durX: -.75, durZ: 1.2, L: [V(1.18, -1.95, -.25), V(1.72, -2.95, 1.25), V(.72, -1.80, 2.0)], Ld: V(-.45, .88, .1), Ln: V(-.55, -.2, -.8), Ls: -1, Lc: [.25, .35, .3], cut: 1, cutN: V(-.75, .25, .75),
    shock: 1, mouth: { w: .19, h: .22, curve: 0, teeth: false }, look: [.30, .42], lidUp: .85, lidLo: .62, brow: .13, browTilt: -.45, tilt: .07, turn: .18, nod: .12 },
};
S.akhir = { ...S.grin, glove: 1, look: [.02, .05], lidUp: .50, tilt: .08, turn: .04, nod: .02, brow: .06 };
const F = { akhir: [[-.3, -1.0, 11.0], [0, -1.3, .4], 40, 10.0], grin: [[-.5, -1.0, 12.2], [0, -1.35, .4], 40, 11.2], shock: [[.3, -.7, 9.4], [0, -1.1, .6], 38, 8.1], face: [[.3, .1, 6.0], [0, 0, .5], 30, 5.1] };
window.renderAt = n => { const [p, f] = n.split('-'); w.pose(S[p]); w.shot(...F[f || p]); }; window.ready = true;
