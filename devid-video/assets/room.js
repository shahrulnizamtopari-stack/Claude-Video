// 3D sets for the Devid film. ROOM.draw(name, t, canvas): t is film time, every set is a pure function of it (times come from STORY).
import * as THREE from "./lib/three.module.min.js";
await Promise.all(["700 100px Barlow","700 30px Mont"].map(f=>document.fonts.load(f)));
const W=1080,H=1420,ST=window.STORY,C3=h=>new THREE.Color(h),cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,k)=>a+(b-a)*k,sm=x=>{x=cl(x);return x*x*(3-2*x);},out=(t,a,d)=>1-Math.pow(1-cl((t-a)/d),4),rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x);};
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(1);R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=.95;
const tex=(w,h,f)=>{const c=document.createElement("canvas");c.width=w;c.height=h;f(c.getContext("2d"),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;};
const M=o=>new THREE.MeshStandardMaterial(o),em=(c,i=1)=>M({color:"#000",emissive:c,emissiveIntensity:i});
const box=(w,h,d)=>new THREE.BoxGeometry(w,h,d),cyl=(a,b,h,n=32,o=false)=>new THREE.CylinderGeometry(a,b,h,n,1,o),sph=r=>new THREE.SphereGeometry(r,28,20);
const add=(p,g,m,x=0,y=0,z=0)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o;};
const Tg=tex(256,256,x=>{const g=x.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,"#fff");g.addColorStop(.3,"rgba(255,255,255,.35)");g.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g;x.fillRect(0,0,256,256);});
const glow=(p,s,c,o,x,y,z)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:Tg,color:c,opacity:o,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false}));m.scale.set(s,s,1);m.position.set(x,y,z);p.add(m);return m;};
const plane=(w,h,map,o={})=>new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshBasicMaterial({map,transparent:true,toneMapped:false,...o}));
const conc=tex(1024,1024,(x,w,h)=>{x.fillStyle="#3b444d";x.fillRect(0,0,w,h);for(let i=0;i<26000;i++){x.fillStyle=i%2?"rgba(255,255,255,.045)":"rgba(0,0,0,.11)";const s=1+rnd(i*3)*3;x.fillRect(rnd(i)*w,rnd(i+.5)*h,s,s);}for(let i=0;i<26;i++){const g=x.createRadialGradient(0,0,0,0,0,90);g.addColorStop(0,"rgba(0,0,0,.22)");g.addColorStop(1,"rgba(0,0,0,0)");x.save();x.translate(rnd(i+40)*w,rnd(i+70)*h);x.scale(1+rnd(i)*2,1);x.fillStyle=g;x.fillRect(-90,-90,180,180);x.restore();}x.strokeStyle="rgba(0,0,0,.5)";x.lineWidth=4;x.strokeRect(0,0,w,h);});
conc.wrapS=conc.wrapT=THREE.RepeatWrapping;conc.repeat.set(7,7);
// one lit stage per set: own scene, so nothing leaks between shots
function stage(o={}){const s=new THREE.Scene();s.background=C3(o.bg||"#050b13");s.fog=new THREE.Fog(o.bg||"#071019",o.near||9,o.far||30);
  const c=new THREE.PerspectiveCamera(o.fov||40,W/H,.05,90);c.setViewOffset(W,H,0,120,W,H);
  s.add(new THREE.HemisphereLight("#9fc0e0","#1a0f0c",o.hemi??.5));
  const key=new THREE.SpotLight(o.key||"#fff0dc",o.ki||140,30,o.ang||.55,.6,1.5);key.position.set(...(o.kp||[3,7,5]));key.target.position.set(...(o.kt||[0,.5,0]));key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0006;key.shadow.radius=5;s.add(key,key.target);
  const red=new THREE.PointLight("#ff4530",o.red??22,16,1.6);red.position.set(...(o.rp||[-4,2,2]));s.add(red);
  const rim=new THREE.DirectionalLight("#9cc8ff",o.rim??1.3);rim.position.set(2,4,-6);s.add(rim);
  const f=add(s,new THREE.PlaneGeometry(70,70),M({map:conc,roughness:.62,metalness:.15}));f.rotation.x=-Math.PI/2;
  return{s,c,key,red,rim,f,look(x,y,z,a,b,d){const q=o.d||1;c.position.set(a+(x-a)*q,b+(y-b)*q,d+(z-d)*q);c.lookAt(a,b,d);}};}
const rbox=(w,h,d,r=.06)=>{const s=new THREE.Shape(),a=w/2-r,b=h/2-r;s.absarc(a,b,r,0,Math.PI/2);s.absarc(-a,b,r,Math.PI/2,Math.PI);s.absarc(-a,-b,r,Math.PI,Math.PI*1.5);s.absarc(a,-b,r,Math.PI*1.5,Math.PI*2);const g=new THREE.ExtrudeGeometry(s,{depth:d-2*r,bevelEnabled:true,bevelSize:r*.6,bevelThickness:r,bevelSegments:4,curveSegments:6});g.translate(0,0,-(d-2*r)/2);return g;};
// duffel bag wrapped in plastic
const bagM=["#1c2733","#2a1f1c","#20302a","#26263a","#33241c"].map(c=>M({color:c,roughness:.75})),wrapM=new THREE.MeshPhysicalMaterial({color:"#dfe9f2",transparent:true,opacity:.2,roughness:.14,clearcoat:1,depthWrite:false}),strapM=M({color:"#0a0d11",roughness:.8}),zipM=M({color:"#c8d0d8",metalness:.9,roughness:.3});
function bag(p,i,x,z,ry){const g=new THREE.Group();p.add(g);const b=add(g,new THREE.CapsuleGeometry(.36,.72,8,24),bagM[i%5],0,.35,0);b.rotation.z=Math.PI/2;b.scale.set(.93,1,1);const w=add(g,new THREE.CapsuleGeometry(.385,.74,8,24),wrapM,0,.35,0);w.rotation.z=Math.PI/2;w.castShadow=false;
  for(const s of[-.27,.27]){const t=add(g,new THREE.TorusGeometry(.375,.022,8,40),strapM,s,.35,0);t.rotation.y=Math.PI/2;}add(g,box(.86,.014,.03),zipM,0,.715,0);
  for(const s of[-.09,.09]){const h=add(g,new THREE.TorusGeometry(.27,.02,8,30,Math.PI),strapM,0,.66,s);h.rotation.x=s*2.4;}
  g.position.set(x,0,z);g.rotation.y=ry;return g;}
const cardM=M({color:"#a5784c",roughness:.85}),tapeM=M({color:"#d8c39a",roughness:.4});
function carton(p,x,z,ry){const g=new THREE.Group();p.add(g);add(g,box(.8,.6,.62),cardM,0,.3,0);add(g,box(.81,.012,.12),tapeM,0,.603,0);add(g,box(.02,.25,.12),tapeM,.395,.48,0);g.position.set(x,0,z);g.rotation.y=ry;return g;}
// faceless person
const LT=new THREE.LatheGeometry([[0,.78],[.165,.78],[.178,.86],[.165,1.0],[.172,1.14],[.196,1.27],[.2,1.35],[.178,1.41],[.11,1.455],[.062,1.475],[.056,1.54],[.06,1.58],[0,1.6]].map(v=>new THREE.Vector2(...v)),36);LT.computeVertexNormals();
const limb=(a,b,l)=>{const g=new THREE.LatheGeometry([[0,0],[b*.9,0],[b,.03],[(a+b)/2,l*.5],[a,l*.93],[a*.7,l],[0,l]].map(v=>new THREE.Vector2(...v)),20);return g;},LA=limb(.066,.042,.6),LL=limb(.1,.062,.84),HD=(()=>{const g=new THREE.SphereGeometry(.112,32,24),p=g.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i),k=y<0?1+y*1.9:1;p.setXYZ(i,p.getX(i)*.86*k,y*1.24,p.getZ(i)*k);}g.computeVertexNormals();return g;})();
function person(p,m,x=0,z=0,s=1){const g=new THREE.Group();p.add(g);const a=(ge,X,Y,Z)=>add(g,ge,m,X,Y,Z);a(HD,0,1.68,.01);a(LT,0,0,0).scale.set(1.13,1,.66);
  for(const k of[-1,1]){const r=a(LA,k*.262,.81,.01);r.rotation.z=k*.07;a(sph(.082),k*.235,1.355,.005);a(sph(.045),k*.263,.79,.02).scale.set(.8,1.3,1);a(LL,k*.096,.03,0);a(rbox(.1,.075,.27,.03),k*.1,.04,.05);}g.position.set(x,0,z);g.scale.setScalar(s);return g;}
const SC={};
{ // ---- hangar: generic grey transport, ramp down, bags on the apron
  const S=stage({fov:44,d:1.3,near:18,far:48,ki:210,ang:.6,kp:[5,9,9],kt:[0,.6,2],red:30,rp:[-5,2.4,4],hemi:.65}),g=S.s;
  const sk=M({color:"#7d8890",roughness:.5,metalness:.35,side:THREE.DoubleSide}),dk=M({color:"#3c454d",roughness:.6,metalness:.3}),in_=M({color:"#59636c",roughness:.8,side:THREE.DoubleSide});
  const P=new THREE.Group();g.add(P);P.position.set(0,2.55,-3.4);
  const fu=add(P,cyl(2,2,13,56,true),sk,0,0,-6.5);fu.rotation.x=Math.PI/2;const fi=add(P,cyl(1.9,1.9,13,56,true),in_,0,0,-6.5);fi.rotation.x=Math.PI/2;
  add(P,new THREE.RingGeometry(1.88,2.02,56),dk,0,0,.01);add(P,box(3.3,.1,13),dk,0,-1.1,-6.5);
  for(let i=0;i<9;i++){const r=add(P,new THREE.TorusGeometry(1.84,.045,8,48),dk,0,0,-.7-i*1.35);const l=add(P,box(1.1,.05,.1),em("#ffd9a0",3.4),0,1.66,-.9-i*1.35);l.castShadow=false;}
  for(const s of[-1,1])for(let i=0;i<8;i++)add(P,box(.35,.06,1.1),M({color:"#8e2a1e",roughness:.8}),s*1.5,-.55,-1.4-i*1.35);
  const il=new THREE.PointLight("#ffd29a",46,13,1.5);il.position.set(0,.9,-3);P.add(il);glow(P,5.2,"#ffc27a",.3,0,.1,-2.2);
  const ramp=add(P,box(3.1,.12,4.1),dk,0,-1.78,1.86);ramp.rotation.x=.335;for(let i=0;i<9;i++){const b=add(ramp,box(2.8,.03,.05),M({color:"#aab4bc",roughness:.5}),0,.075,-1.7+i*.42);}
  // upswept tail over the opening, fin and T-tail
  {const nz=14,na=32,v=[],ix=[];for(let i=0;i<=nz;i++){const u=i/nz,r0=mix(2,.5,Math.pow(u,1.15)),hw=mix(Math.PI/2,Math.PI*.62,u);for(let j=0;j<=na;j++){const th=mix(-hw,hw,j/na);v.push(Math.sin(th)*r0,2-r0+Math.cos(th)*r0,u*5);}}for(let i=0;i<nz;i++)for(let j=0;j<na;j++){const q=i*(na+1)+j;ix.push(q,q+1,q+na+1,q+1,q+na+2,q+na+1);}const ge=new THREE.BufferGeometry();ge.setAttribute("position",new THREE.Float32BufferAttribute(v,3));ge.setIndex(ix);ge.computeVertexNormals();add(P,ge,sk);add(P,sph(.5),sk,0,1.5,5).scale.set(1,1,.9);}
  const fs=new THREE.Shape();fs.moveTo(-1.6,0);fs.lineTo(2.4,0);fs.lineTo(3.2,4);fs.lineTo(1.2,4);const fin=add(P,new THREE.ExtrudeGeometry(fs,{depth:.16,bevelEnabled:true,bevelSize:.08,bevelThickness:.06}),sk,.08,1.9,0);fin.rotation.y=-Math.PI/2;add(P,box(7,.16,1.5),sk,0,5.9,2.4);
  add(P,box(26,.34,2.6),sk,0,1.75,-6.5);for(const x of[-9.6,-5.4,5.4,9.6]){const n=add(P,cyl(.55,.4,2.6),dk,x,1.3,-5.4);n.rotation.x=Math.PI/2;}
  for(const s of[-1,1]){const w=add(P,box(.9,1.1,4),sk,s*1.95,-1.6,-6);for(let i=0;i<2;i++){const r=add(P,cyl(.48,.48,.4),M({color:"#0b0d10",roughness:.9}),s*2.1,-2.07,-4.7-i*1.3);r.rotation.z=Math.PI/2;}}
  const bc=glow(P,2.6,"#ff3420",1,0,2.35,-.2),bl=new THREE.PointLight("#ff3420",0,16,1.3);bl.position.set(0,3,1);P.add(bl);
  for(let i=0;i<7;i++){add(g,box(.14,11,.14),dk,-12+i*4,5.5,-22);}for(let i=-3;i<=3;i++)glow(g,2.4,"#ffe2b0",.5,i*4,8.4,-20);
  const line=add(g,box(.16,.012,30),M({color:"#e8b62e",roughness:.7}),-3.4,.008,0);add(g,box(.16,.012,30),line.material,3.4,.008,0);
  const B=[[-1.45,2.9,.3],[-.3,3.35,-.15],[.95,2.95,.25],[-.9,4.15,.1],[.55,4.25,-.35]].map((b,i)=>bag(g,i,...b));B.push(carton(g,1.75,3.9,-.4));
  SC.hangar=[S,(t,a,k)=>{const d=ST.S[1]-a;S.look(mix(1.5,.35,sm((t-a)/d)),mix(1.55,1.9,(t-a)/d),mix(9.9,8.9,(t-a)/d),0,1.45,0);const p=Math.pow(.5+.5*Math.sin(t*6.5+1.2),3);bl.intensity=70*p;bc.material.opacity=.25+.75*p;bc.scale.setScalar(1.6+1.8*p);}];
}
{ // ---- cash drops into a ballot box
  const S=stage({d:1.28,ki:110,kp:[3,6,5],kt:[0,.9,0],ang:.42,red:34,rp:[-3,1.6,1.6]}),g=S.s;
  const gl=new THREE.MeshPhysicalMaterial({color:"#cfe2f2",transparent:true,opacity:.2,roughness:.08,clearcoat:1,depthWrite:false,side:THREE.DoubleSide}),lid=M({color:"#e9eef2",roughness:.4});
  add(g,box(3.4,.5,2.4),M({color:"#1c2835",roughness:.5}),0,.25,0);const bx=new THREE.Group();g.add(bx);bx.position.y=.5;const b=add(bx,box(1.7,1.35,1.25),gl,0,.675,0);b.castShadow=false;
  const e=M({color:"#aeb9c3",roughness:.3,metalness:.6});for(const x of[-.85,.85])for(const z of[-.625,.625])add(bx,box(.045,1.37,.045),e,x,.685,z);
  for(const z of[-.38,.38])add(bx,box(1.84,.13,.62),lid,0,1.41,z*1.0);for(const x of[-.71,.71])add(bx,box(.42,.13,1.38),lid,x,1.41,0);
  const lb=plane(1.16,.36,tex(840,260,(x,w,h)=>{x.fillStyle="#ff4530";x.fillRect(0,0,w,h);x.fillStyle="#fff";x.font="700 190px Barlow";x.textAlign="center";x.textBaseline="middle";x.fillText("POLITIK",w/2,h/2+12);}));lb.position.set(0,.42,.64);bx.add(lb);
  const nt=tex(512,256,(x,w,h)=>{x.fillStyle="#3f8f6b";x.fillRect(0,0,w,h);x.strokeStyle="#cfe9da";x.lineWidth=10;x.strokeRect(18,18,w-36,h-36);x.beginPath();x.arc(w/2,h/2,74,0,7);x.stroke();x.fillStyle="#e4f5ea";x.font="700 92px Barlow";x.textAlign="center";x.textBaseline="middle";x.fillText("RM",w/2,h/2+7);}),side=M({color:"#c6d8cb",roughness:.9}),nm=M({map:nt,roughness:.8});
  const N=9,br=[...Array(N)].map((_,i)=>{const q=new THREE.Group();g.add(q);add(q,box(.62,.14,.3),[side,side,nm,nm,side,side]);add(q,box(.13,.146,.306),M({color:"#ffc533",roughness:.6}));return q;});
  const Q=plane(.95,1.2,tex(400,500,x=>{x.fillStyle="#ffc533";x.font="700 480px Barlow";x.textAlign="center";x.textBaseline="middle";x.fillText("?",200,270);}));g.add(Q);const qg=glow(g,2.6,"#ffc533",0,0,3,0);
  SC.undi=[S,(t,a,k)=>{const u=(t-a)/(ST.S[2]-a);S.look(mix(-1.5,1.0,sm(u)),mix(2.4,2.15,u),mix(6.3,5.5,u),0,1.45,0);
    br.forEach((q,i)=>{const t0=k[0]-.6+i*.17,d=cl((t-t0)/.42),y1=.5+.09+Math.floor(i/2)*.15;q.visible=t>t0;const x1=(i%2?.33:-.33)+(rnd(i)-.5)*.08,y=mix(4.2,y1,d*d);q.position.set(mix(0,x1,cl((1.9-y)/1.2)),y,(rnd(i+5)-.5)*.3);q.rotation.set((1-d)*2.4*rnd(i+2),mix(0,(rnd(i+3)-.5)*.5,d),(1-d)*(rnd(i+1)-.5)*2);if(y>1.5&&y<2.6)q.rotation.set(0,0,Math.PI/2*0);});
    const o=out(t,k[1],.45);Q.visible=o>.01;Q.material.opacity=o;Q.scale.setScalar(mix(.3,1.12,o));Q.position.set(0,2.78+Math.sin(t*3)*.04,.1);Q.quaternion.copy(S.c.quaternion);qg.position.copy(Q.position);qg.material.opacity=.4*o;}];
}
{ // ---- five bags and a box under a scanner line
  const S=stage({fov:38,d:1.5,ki:130,kp:[-3,7,4],kt:[0,.3,0],ang:.5,red:20,rp:[5,1.5,2],hemi:.45}),g=S.s;
  const pos=[[-1.3,-.55,.2],[0,-.7,-.1],[1.32,-.5,.22],[-.78,.55,-.18],[.5,.6,.12]];pos.forEach((b,i)=>bag(g,i,...b));carton(g,1.62,.62,-.25);
  const ls=plane(6.6,3.2,tex(16,256,(x,w,h)=>{const q=x.createLinearGradient(0,0,0,h);q.addColorStop(0,"rgba(255,69,48,0)");q.addColorStop(1,"rgba(255,80,50,.3)");x.fillStyle=q;x.fillRect(0,0,w,h);}),{blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide});g.add(ls);ls.rotation.y=Math.PI/2;const bar=add(g,box(.03,.03,5),em("#ff5a3c",3),0,.02,0);const l=new THREE.PointLight("#ff4530",7,4,1.3);g.add(l);
  for(const s of[-1,1]){add(g,box(.02,.01,3.4),M({color:"#ffc533"}),s*2.35,.006,0);add(g,box(4.7,.01,.02),M({color:"#ffc533"}),0,.006,s*1.7);}
  SC.beg=[S,(t,a,k)=>{const u=(t-a)/(ST.S[3]-a);S.look(mix(.9,-.7,sm(u)),mix(3.2,2.55,u),mix(5.9,4.75,sm(u)),0,.72,0);const x=-2.3*Math.cos((t-a)*1.5);ls.position.set(x,1.6,0);bar.position.x=x;l.position.set(x,.8,.8);}];
}
{ // ---- the pile: 1,136 one-kilo blocks (counted), a person for scale
  const S=stage({fov:40,d:1.4,near:15,far:36,ki:150,kp:[4,8,7],kt:[0,1,0],ang:.5,red:32,rp:[-4.2,1.6,3],hemi:.5}),g=S.s;
  const bw=.27,bh=.115,bd=.18,nx=12,nz=8,N=1136,G=rbox(bw*.95,bh*.92,bd*.93,.018);G.computeVertexNormals();
  const im=new THREE.InstancedMesh(G,new THREE.MeshPhysicalMaterial({color:"#fff",roughness:.32,clearcoat:.8,clearcoatRoughness:.2}),N);im.castShadow=im.receiveShadow=true;im.frustumCulled=false;g.add(im);for(let i=0;i<N;i++)im.setColorAt(i,C3(["#aab4bd","#939fa9","#b5ae9b","#8793a0"][Math.floor(rnd(i)*4)]));
  const o3=new THREE.Object3D(),per=nx*nz;const pal=M({color:"#8a6844",roughness:.9});for(let i=0;i<7;i++)add(g,box(.34,.05,nz*bd+.3),pal,-1.56+i*.52,.13,0);for(const z of[-.6,0,.6])add(g,box(3.5,.1,.12),pal,0,.05,z);
  person(g,M({color:"#16202c",roughness:.6}),2.35,.2);
  SC.timbun=[S,(t,a,k)=>{const u=(t-a)/(ST.S[4]-a);S.look(mix(-2.6,1.5,sm(u)),mix(1.5,2.2,u),mix(6.6,6.2,u),.35,1.16,0);const n=(N+30)*sm((t-a-.1)/(k[1]-a+.15));
    for(let i=0;i<N;i++){const L=Math.floor(i/per),r=i%per,d=cl((n-i)/26);o3.position.set((r%nx-(nx-1)/2)*bw+(rnd(i)-.5)*.014,.16+bh/2+L*bh+(1-d)*(1-d)*1.7,(Math.floor(r/nx)-(nz-1)/2)*bd+(rnd(i+9)-.5)*.01);o3.rotation.set(0,(rnd(i+4)-.5)*.07,(1-d)*.6);o3.scale.setScalar(d>0?1:.0001);o3.updateMatrix();im.setMatrixAt(i,o3.matrix);}im.instanceMatrix.needsUpdate=true;}];
}
{ // ---- 38 faceless figures, 13 turn red
  const S=stage({fov:38,d:1.36,near:13,far:30,ki:190,kp:[0,10,5],kt:[0,0,-1],ang:.55,red:8,hemi:.75}),g=S.s,P=[];const rows=[8,10,10,10];let n=0;const red=new Set([1,4,6,9,12,15,17,20,24,26,29,33,36]);
  rows.forEach((c,r)=>{for(let i=0;i<c;i++){const m=M({color:"#5d6b79",roughness:.6,emissive:"#e01804",emissiveIntensity:0});const q=person(g,m,(i-(c-1)/2)*.62+(r%2?.0:.0),1.4-r*1.05,.95);P.push({q,m,r,i,red:red.has(n++)});}});
  const order=P.map((p,i)=>i).sort((a,b)=>rnd(a+31)-rnd(b+31)),rk=[];order.forEach((i,k)=>rk[i]=k);let rc=0;P.forEach(p=>p.k=p.red?rc++:0);
  SC.orang=[S,(t,a,k)=>{const u=(t-a)/(ST.S[5]-a);S.look(mix(1.7,-.9,sm(u)),mix(3.3,3.75,u),mix(7.9,7.1,u),0,1.5,-.6);P.forEach((p,i)=>{const o=out(t,a-.05+rk[i]*.032,.35);p.q.visible=o>.01;p.q.scale.setScalar(.95*mix(.6,1,o));p.q.position.y=-(1-o)*.8;const e=p.red?out(t,k[1]+p.k*.05,.25):0;p.m.emissiveIntensity=.55*e;p.m.color.set("#5d6b79").lerp(C3(p.red?"#c8200e":"#26313c"),p.red?e:.75*out(t,k[1],.5));});}];
}
{ // ---- one silhouette, no face, nobody's likeness
  const S=stage({fov:34,bg:"#060c14",ki:0,red:20,rp:[-2.6,1.8,-1.5],rim:3.2,hemi:.12}),g=S.s;const q=person(g,M({color:"#04070b",roughness:.95}));q.scale.setScalar(1.5);
  const bm=new THREE.Mesh(new THREE.ConeGeometry(1.9,6,48,1,true),new THREE.MeshBasicMaterial({color:"#cfe0f2",transparent:true,opacity:.05,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}));bm.position.y=3;g.add(bm);const sp=new THREE.SpotLight("#dbe9f8",90,12,.32,.5,1.4);sp.position.set(0,6.4,-.6);sp.target.position.set(0,0,-.1);sp.castShadow=true;g.add(sp,sp.target);
  const y=new THREE.PointLight("#ffc533",5,7,1.5);y.position.set(2.2,2.2,-1);g.add(y);const qm=plane(.3,.38,tex(400,500,x=>{x.fillStyle="#f1f5f8";x.font="700 480px Barlow";x.textAlign="center";x.textBaseline="middle";x.fillText("?",200,270);}));qm.position.set(0,2.52,.3);g.add(qm);glow(g,4.6,"#ff4530",.55,0,2.15,-1.6);glow(g,2.4,"#ffc9a0",.5,0,2.3,-1.4);
  SC.susuk=[S,(t,a,k)=>{const u=(t-a)/(ST.S[6]-a);S.look(mix(1.1,-.5,sm(u)),mix(1.75,1.95,u),mix(3.9,3.1,sm(u)),0,2.12,0);}];
}
{ // ---- cell
  const S=stage({fov:42,ki:0,red:9,hemi:.75,near:7,far:16,rim:0}),g=S.s;const wl=M({color:"#3a4550",roughness:.9});add(g,box(8,5,.2),wl,0,2.5,-3.2);for(const s of[-1,1])add(g,box(.2,5,7),wl,s*2.6,2.5,0);add(g,box(8,.2,7),wl,0,4.2,0);
  const sp=new THREE.SpotLight("#dcecff",95,14,.5,.5,1.3);sp.position.set(1.3,3.95,-2.9);sp.target.position.set(-.3,0,1.6);sp.castShadow=true;sp.shadow.mapSize.set(2048,2048);g.add(sp,sp.target);add(g,box(.95,.55,.06),em("#dcecff",3),1.3,3.3,-3.08);for(let i=0;i<4;i++)add(g,box(.04,.6,.1),strapM,.98+i*.21,3.3,-3.02);glow(g,2.6,"#cfe4ff",.55,1.3,3.3,-2.8);
  add(g,box(1,.12,2.2),M({color:"#525e69",roughness:.8}),-1.9,.55,-1.7);const q=person(g,M({color:"#10161e",roughness:.6}),-.1,-1.1);q.rotation.y=.3;
  const st=M({color:"#a9b5c0",metalness:.85,roughness:.32}),D=new THREE.Group();g.add(D);for(let i=0;i<13;i++)add(D,cyl(.035,.035,3.7,16),st,-2.4+i*.4,1.85,1);for(const y of[.12,1.45,3.6])add(D,box(5,.09,.1),st,0,y,1);add(D,box(.34,.44,.16),M({color:"#d9a441",metalness:.8,roughness:.3}),.6,1.45,1.06);
  SC.sel=[S,(t,a,k)=>{const u=(t-a)/(ST.S[8]-a),c=cl((t-a-.1)/Math.max(.3,k[0]-a));D.position.x=mix(-4.6,0,c*c);const s=t>k[0]?Math.exp(-(t-k[0])*7)*.04:0;S.look(mix(.5,-.2,sm(u))+Math.sin(t*80)*s,1.75,mix(6.3,5.6,sm(u)),0,1.72,0);}];
}
{ // ---- investigation board: three cards and red string
  const S=stage({fov:36,d:1.4,ki:62,kp:[1.5,5,6],kt:[0,1.8,0],ang:.5,red:16,hemi:.55}),g=S.s;const ck=tex(512,512,(x,w,h)=>{x.fillStyle="#3d2a1c";x.fillRect(0,0,w,h);for(let i=0;i<9000;i++){x.fillStyle=["#4a3422","#33221a","#523a26"][i%3];x.globalAlpha=.5;x.fillRect(rnd(i)*w,rnd(i+.5)*h,2+rnd(i+2)*4,2+rnd(i+3)*3);}});
  add(g,box(4.5,3,.1),M({map:ck,roughness:1}),0,1.9,-.1);const fr=M({color:"#1b222b",roughness:.5});for(const s of[-1,1]){add(g,box(.1,3.2,.18),fr,s*2.28,1.9,-.08);add(g,box(4.66,.1,.18),fr,0,1.9+s*1.55,-.08);}
  const card=(x,y,r,f,w=1.15,h=1.45)=>{const q=new THREE.Group();g.add(q);const m=add(q,box(w,h,.014),M({color:"#fff",roughness:.85}));const p=new THREE.Mesh(new THREE.PlaneGeometry(w,h),M({map:tex(460,Math.round(460*h/w),f),roughness:.85}));p.position.z=.009;p.receiveShadow=true;q.add(p);q.position.set(x,y,0);q.rotation.z=r;const pin=add(q,sph(.05),M({color:"#ff4530",roughness:.3}),0,h/2-.1,.05);return q;};
  const T=(x,s,z,X,Y,c="#0b1016")=>{x.fillStyle=c;x.font=`700 ${z}px Barlow`;x.textAlign="center";x.textBaseline="middle";x.fillText(s,X,Y);};
  const A=card(-1.45,2.05,.05,(x,w,h)=>{x.fillStyle="#f4f1e8";x.fillRect(0,0,w,h);x.fillStyle="#1a2430";x.fillRect(30,30,w-60,370);for(let i=0;i<3;i++){x.fillStyle="#7c8a98";x.beginPath();x.arc(120+i*110,190-(i==1?25:0),40,0,7);x.fill();x.beginPath();x.ellipse(120+i*110,350-(i==1?25:0),66,100,0,Math.PI,0);x.fill();}T(x,"SINDIKET",104,w/2,h-88);});
  const Bq=card(0,1.95,-.03,(x,w,h)=>{x.fillStyle="#ffc533";x.fillRect(0,0,w,h);T(x,"?",430,w/2,h/2-30);T(x,"KEMUNGKINAN",80,w/2,h-62);},1.0,1.3);
  const C=card(1.45,2.05,-.05,(x,w,h)=>{x.fillStyle="#f4f1e8";x.fillRect(0,0,w,h);x.fillStyle="#1a2430";x.fillRect(30,30,w-60,370);x.fillStyle="#3f8f6b";for(let i=0;i<4;i++){x.fillRect(90,290-i*62,280,50);}T(x,"RM",96,w/2,210,"#fff");T(x,"DANA POLITIK",86,w/2,h-88);});
  const str=(x0,y0,x1,y1)=>{const c=new THREE.QuadraticBezierCurve3(new THREE.Vector3(x0,y0,.1),new THREE.Vector3((x0+x1)/2,(y0+y1)/2-.2,.14),new THREE.Vector3(x1,y1,.1));const geo=new THREE.TubeGeometry(c,40,.014,8);return add(g,geo,M({color:"#ff4530",roughness:.6,emissive:"#ff2a14",emissiveIntensity:.35}));};
  const s1=str(-1.48,2.66,0,2.5),s2=str(0,2.5,1.42,2.66);
  SC.papan=[S,(t,a,k)=>{const u=(t-a)/(ST.S[13]-a);S.look(mix(-1.5,.9,sm(u)),mix(2.0,1.9,u),mix(6.9,6.1,sm(u)),0,1.9,0);[[A,a+.15],[Bq,k[0]-.05],[C,k[1]-.05]].forEach(([q,t0])=>{const d=cl((t-t0+.2)/.2);q.visible=d>0;q.position.z=mix(1.6,0,d*d);});for(const [s,t0]of[[s1,k[0]+.1],[s2,k[1]+.1]]){s.geometry.setDrawRange(0,Math.floor(s.geometry.index.count*cl((t-t0)/.4)/3)*3);}}];
}
{ // ---- two empty chairs with blank nameplates
  const S=stage({fov:38,d:1.62,ki:0,red:20,rp:[-4,1.2,2.5],hemi:.35,rim:.8}),g=S.s;add(g,box(5,.12,1.4),M({color:"#3a2417",roughness:.4}),0,1,.2);add(g,box(4.8,.95,.1),M({color:"#24160e",roughness:.6}),0,.5,.75);
  const L=[];[["PARTI",-1.15],["PENERIMA",1.15]].forEach(([n,x])=>{const c=new THREE.Group();g.add(c);c.position.set(x,0,-1);const le=M({color:"#222c38",roughness:.45});add(c,rbox(.95,1.35,.16,.07),le,0,1.65,-.25);add(c,rbox(.95,.16,.8,.06),le,0,.85,0);for(const s of[-1,1])add(c,rbox(.1,.3,.7,.04),le,s*.52,1.1,0);
    const sp=new THREE.SpotLight("#fff0d8",0,9,.3,.5,1.3);sp.position.set(x,5.4,.9);sp.target.position.set(x,1,-.7);sp.castShadow=true;g.add(sp,sp.target);
    const p=new THREE.Group();g.add(p);p.position.set(x,1.06,.66);p.rotation.x=-.16;add(p,box(1.36,.52,.05),M({color:"#eef2f5",roughness:.5}),0,.28,0);const f=plane(1.3,.48,tex(980,360,(c2,w,h)=>{c2.fillStyle="#5b6772";c2.font="700 92px Barlow";c2.textAlign="center";c2.textBaseline="middle";c2.fillText(n,w/2,74);c2.strokeStyle="#ff4530";c2.lineWidth=12;c2.setLineDash([54,30]);c2.beginPath();c2.moveTo(120,278);c2.lineTo(w-120,278);c2.stroke();}));f.position.set(0,.28,.03);p.add(f);L.push(sp);});
  SC.kosong=[S,(t,a,k)=>{const u=(t-a)/(ST.S[14]-a);S.look(mix(-.9,.7,sm(u)),mix(2.15,2.0,u),mix(6.0,5.3,sm(u)),0,1.42,0);L[0].intensity=mix(6,70,out(t,k[0],.3));L[1].intensity=mix(6,70,out(t,k[1],.3));}];
}
{ // ---- cash pile turns to ice
  const S=stage({fov:38,d:1.5,ki:75,kp:[3,7,5],kt:[0,.6,0],ang:.45,red:26,rp:[-4,1.5,2],hemi:.5}),g=S.s;
  const nt=tex(512,256,(x,w,h)=>{x.fillStyle="#3f8f6b";x.fillRect(0,0,w,h);x.strokeStyle="#cfe9da";x.lineWidth=10;x.strokeRect(18,18,w-36,h-36);x.beginPath();x.arc(w/2,h/2,74,0,7);x.stroke();x.fillStyle="#e4f5ea";x.font="700 92px Barlow";x.textAlign="center";x.textBaseline="middle";x.fillText("RM",w/2,h/2+7);}),sd=M({color:"#5f8a74",roughness:.9}),tp=M({map:nt,roughness:.8}),bd=M({color:"#ffc533",roughness:.6});
  for(let l=0;l<7;l++)for(let i=0;i<4-(l>4?2:0);i++)for(let j=0;j<3-(l>5?1:0);j++){const q=new THREE.Group();g.add(q);q.position.set((i-(l>4?.5:1.5))*.66+(rnd(l*9+i)-.5)*.05,.08+l*.15,(j-(l>5?.5:1))*.34);q.rotation.y=(rnd(l+i*5+j*3)-.5)*.12;add(q,box(.62,.14,.3),[sd,sd,tp,tp,sd,sd]);add(q,box(.12,.146,.306),bd);}
  const ig=new THREE.BoxGeometry(3.1,1.55,1.55,18,10,10),pp=ig.attributes.position;for(let i=0;i<pp.count;i++){const a=pp.getX(i),b=pp.getY(i),c=pp.getZ(i),n=Math.sin(a*4.1+b*2)*.045+Math.sin(c*6+a*3)*.035+Math.cos(b*7+c*2)*.03;pp.setXYZ(i,a*(1+n*.6),b*(1+n)+(b>0?n*.8:0),c*(1+n));}ig.computeVertexNormals();
  const ice=new THREE.Mesh(ig,new THREE.MeshPhysicalMaterial({color:"#dcecfa",transparent:true,opacity:0,roughness:.12,clearcoat:1,flatShading:true,depthWrite:false}));ice.position.y=.78;g.add(ice);const il=new THREE.PointLight("#dcecff",0,8,1.4);il.position.set(1.5,2,2.4);g.add(il);
  const sp=[...Array(22)].map((_,i)=>{const a=i/22*6.283,c=add(g,new THREE.ConeGeometry(.09+rnd(i)*.1,.5+rnd(i+3)*.7,5),new THREE.MeshPhysicalMaterial({color:"#e6f2fc",transparent:true,opacity:.62,roughness:.1,clearcoat:1,flatShading:true}),Math.cos(a)*1.65,0,Math.sin(a)*.95);c.rotation.set(Math.sin(a)*.7,0,-Math.cos(a)*.7);return c;});
  SC.beku=[S,(t,a,k)=>{const u=(t-a)/(ST.S[15]-a),f=out(t,k[1]-.12,.4);S.look(mix(-1.6,1.1,sm(u)),mix(2.5,2.1,u),mix(5.6,5.0,u),0,.95,0);ice.visible=f>0;ice.material.opacity=.2*f;ice.scale.setScalar(mix(.75,1,f));il.intensity=7*f;S.red.intensity=mix(26,6,f);sp.forEach((c,i)=>{const q=out(t,k[1]-.05+rnd(i+8)*.25,.35);c.visible=q>.01;c.scale.setScalar(Math.max(.01,q));});}];
}
{ // ---- a party hall with no party's name: lights die, the blank banner falls
  const S=stage({fov:44,d:1.12,ki:0,red:0,rim:.25,hemi:.3,near:12,far:30,bg:"#04080e"}),g=S.s;add(g,box(9,.5,3),M({color:"#1c2530",roughness:.7}),0,.25,-4.5);add(g,box(13,7,.2),M({color:"#1a2430",roughness:.9}),0,3.5,-6.1);
  add(g,box(.9,1.15,.55),M({color:"#3a2417",roughness:.5}),0,1.08,-3.9);add(g,cyl(.012,.012,.4),M({color:"#99a4ae",metalness:.8}),0,1.85,-3.8);
  const B=new THREE.Group();g.add(B);const bt=tex(1400,420,(x,w,h)=>{x.fillStyle="#e9eef2";x.fillRect(0,0,w,h);x.fillStyle="#5b6772";x.font="700 130px Barlow";x.textAlign="center";x.textBaseline="middle";x.fillText("PARTI",w/2,120);x.strokeStyle="#ff4530";x.lineWidth=14;x.setLineDash([60,34]);x.beginPath();x.moveTo(190,310);x.lineTo(w-190,310);x.stroke();});
  const bm=add(B,box(5.2,1.56,.05),[0,0,0,0,M({map:bt,roughness:.9}),0].map(v=>v||M({color:"#cfd6dc",roughness:.9})),2.6,-.78,0);B.position.set(-2.6,5.0,-5.8);
  const cs=M({color:"#8e2a1e",roughness:.6}),cm=M({color:"#566370",metalness:.6,roughness:.4});for(let r=0;r<5;r++)for(let i=0;i<8;i++){const x=(i-3.5)*.85+(i>3?.35:-.35),z=-1.3+r*1.15;const c=new THREE.Group();g.add(c);c.position.set(x,0,z);add(c,box(.5,.07,.46),cs,0,.45,0);add(c,box(.5,.55,.06),cs,0,.78,.24);for(const s of[-.21,.21])for(const q of[-.19,.19])add(c,box(.03,.45,.03),cm,s,.22,q);if(r==2&&i==2){c.rotation.z=1.45;c.position.y=.24;}}
  const L=[-3,0,3].map(x=>{const l=new THREE.SpotLight("#ffe9c8",0,16,.52,.6,1.2);l.position.set(x,6.6,-1);l.target.position.set(x*.75,1.5,-5.4);g.add(l,l.target);const b=add(g,cyl(.16,.24,.3),em("#ffe9c8",3),x,6.3,-1.2);return{l,b,g:glow(g,2.4,"#ffe2b0",.6,x,6.2,-1.1)};});
  SC.gelap=[S,(t,a,k)=>{const u=(t-a)/(ST.S[17]-a);S.look(mix(.9,0,sm(u)),mix(3.1,2.5,sm(u)),mix(6.4,7.4,sm(u)),0,2.75,-5);const off=[k[0]+.05,k[1]+.05,k[0]+.05];L.forEach((q,i)=>{const d=t-off[i],v=d<0?1:d<.28?(Math.sin(d*95)>0?.7:.05):(i==1?.07:0);q.l.intensity=150*v;q.b.material.emissiveIntensity=3*v;q.g.material.opacity=.6*v;});
    const d=t-k[1]-.02,f=cl(d/.55);B.rotation.z=d>0?-1.12*(1-Math.exp(-d*5)*Math.cos(d*9)):0;B.position.y=5.0;S.red.position.set(0,2.2,-2);S.red.intensity=d>.25?16:0;}];
}
{ // ---- an empty swing at night
  const S=stage({fov:36,d:1.3,ki:0,red:5,rp:[-5,1,-1],rim:.5,hemi:.28,near:9,far:24,bg:"#060c15"}),g=S.s,st=M({color:"#a83222",metalness:.3,roughness:.5}),ch=M({color:"#aab4bd",metalness:.9,roughness:.35});
  const tb=(p,q,r,m=st)=>{const A=new THREE.Vector3(...p),B=new THREE.Vector3(...q),d=B.clone().sub(A),o=add(g,cyl(r,r,d.length(),16),m);o.position.copy(A).addScaledVector(d,.5);o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());return o;};
  tb([-1.7,2.7,0],[1.7,2.7,0],.055);for(const s of[-1,1])for(const z of[-1,1])tb([s*1.65,2.72,0],[s*1.95,0,z*.95],.05);
  const mk=x=>{const w=new THREE.Group();g.add(w);w.position.set(x,2.7,0);for(const s of[-.24,.24]){for(let i=0;i<30;i++){const c=add(w,new THREE.TorusGeometry(.028,.008,6,12),ch,s,-.06-i*.07,0);c.rotation.y=i%2?Math.PI/2:0;c.scale.y=1.5;}}const q=add(w,rbox(.62,.05,.24,.02),M({color:"#8a6844",roughness:.7}),0,-2.17,0);return w;};const w1=mk(-.62),w2=mk(.72);
  // a small school bag left on the ground
  const sb=new THREE.Group();g.add(sb);sb.position.set(.2,0,.75);sb.rotation.y=-.5;add(sb,rbox(.42,.5,.22,.07),M({color:"#c9982a",roughness:.7}),0,.27,0);add(sb,rbox(.32,.22,.08,.04),M({color:"#a87c1c",roughness:.7}),0,.18,.13);const hl=add(sb,new THREE.TorusGeometry(.07,.014,8,20,Math.PI),M({color:"#1d232b"}),0,.52,0);
  const lp=new THREE.SpotLight("#ffe6bd",230,13,.5,.8,1.3);lp.position.set(1.6,6,1.6);lp.target.position.set(0,.4,.1);lp.castShadow=true;lp.shadow.mapSize.set(2048,2048);lp.shadow.bias=-.0005;g.add(lp,lp.target);
  const f=(t,a,e,z0,z1)=>{const u=(t-a)/(e-a);S.look(mix(-1.9,-.9,sm(u)),mix(1.5,1.35,u),mix(z0,z1,sm(u)),0,.98,0);const T=t-ST.S[17];w1.rotation.x=.42*Math.cos(T*2.15)*Math.exp(-T*.13);w2.rotation.x=.05*Math.sin(T*2.1+1);};
  SC.buai=[S,(t,a)=>f(t,a,ST.DUR,6.3,4.9)];SC.buai2=[S,(t)=>f(t,ST.S[17],ST.DUR,6.3,4.9)];
}
const sB=document.createElement("canvas");sB.width=270;sB.height=355;const bx=sB.getContext("2d"),idx={};ST.SHOTS.forEach((s,i)=>{if(s.room)idx[s.room]=i;});
window.ROOM={ready:Promise.resolve(),draw(name,t,cv){const [S,f]=SC[name],i=idx[name];f(t,ST.S[i],ST.K[i]);R.render(S.s,S.c);const x=cv.getContext("2d");x.globalCompositeOperation="source-over";x.globalAlpha=1;x.drawImage(R.domElement,0,0);
  bx.filter="brightness(.8) contrast(2.4) blur(5px)";bx.clearRect(0,0,270,355);bx.drawImage(R.domElement,0,0,270,355);x.globalCompositeOperation="lighter";x.globalAlpha=.4;x.drawImage(sB,0,0,W,H);x.globalCompositeOperation="source-over";x.globalAlpha=1;}};
