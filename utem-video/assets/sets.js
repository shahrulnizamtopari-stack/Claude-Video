// Four 3D sets, rendered ONCE to jpeg sequences by tools/sets.cjs (never live in the film). SET.draw(name, k 0..1, t seconds).
// kampus = daytime gathering, malam = hostel block with patrol cars, koridor = hostel corridor, dewan = empty lecture hall. Figures have no faces.
import * as THREE from "./lib/three.module.min.js";
await Promise.all(["700 100px Barlow","800 30px Mont"].map(f=>document.fonts.load(f)));
const W=1080,H=1420,R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.ACESFilmicToneMapping;R.outputColorSpace=THREE.SRGBColorSpace;
const rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x);},mix=(a,b,k)=>a+(b-a)*k;
const M=(c,r=.8,m=0,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m,...o}),E=(c,i=1)=>new THREE.MeshStandardMaterial({color:"#000",emissive:c,emissiveIntensity:i});
const box=(w,h,d)=>new THREE.BoxGeometry(w,h,d),cyl=(a,b,h,n=20)=>new THREE.CylinderGeometry(a,b,h,n),sph=(r,n=20)=>new THREE.SphereGeometry(r,n,n);
const add=(p,g,m,x=0,y=0,z=0,sh=1)=>{const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=!!sh;p.add(o);return o;};
const tex=(w,h,f,rx,ry)=>{const c=document.createElement("canvas");c.width=w;c.height=h;f(c.getContext("2d"),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;if(rx){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);}return t;};
const grain=(base,d,l,rx,ry)=>tex(512,512,(x)=>{x.fillStyle=base;x.fillRect(0,0,512,512);for(let i=0;i<16000;i++){x.fillStyle=i%2?l:d;const s=1+rnd(i+.3)*2.4;x.fillRect(rnd(i)*512,rnd(i+.5)*512,s,s);}},rx,ry);
const GL=tex(256,256,x=>{const g=x.createRadialGradient(128,128,0,128,128,128);g.addColorStop(0,"#fff");g.addColorStop(.25,"rgba(255,255,255,.4)");g.addColorStop(1,"rgba(255,255,255,0)");x.fillStyle=g;x.fillRect(0,0,256,256);});
const glow=(p,s,c,o,x,y,z)=>{const m=new THREE.Sprite(new THREE.SpriteMaterial({map:GL,color:c,opacity:o,transparent:true,blending:THREE.AdditiveBlending,depthWrite:false,fog:false}));m.scale.set(s,s,1);m.position.set(x,y,z);p.add(m);return m;};
const text=(s,w,h,font,col,bg)=>new THREE.MeshBasicMaterial({transparent:!bg,map:tex(w,h,x=>{if(bg){x.fillStyle=bg;x.fillRect(0,0,w,h);}x.fillStyle=col;x.font=font;x.textAlign="center";x.textBaseline="middle";s.split("|").forEach((l,i,a)=>x.fillText(l,w/2,h/2+(i-(a.length-1)/2)*h*.36+h*.03));})});
// a standing adult, no face. o: {top,leg,hair,scarf,cap,vest,walk,arm}
const mem=new Map(),mm=(c,r=.85)=>mem.get(c)||mem.set(c,M(c,r)).get(c);
const TOR=new THREE.LatheGeometry([[0,.8],[.17,.8],[.172,.95],[.165,1.08],[.185,1.25],[.212,1.37],[.205,1.42],[.15,1.465],[.06,1.5],[0,1.5]].map(p=>new THREE.Vector2(...p)),24),SHD=new THREE.PlaneGeometry(.95,.95),SHM=new THREE.MeshBasicMaterial({map:GL,color:"#000",transparent:true,opacity:.75,depthWrite:false});
function person(p,x,z,ry,o){const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;const k=.94+.1*rnd(x*3+z);g.scale.setScalar(k);p.add(g);const w=o.walk||0;
  for(const s of[-1,1]){const l=new THREE.Group();l.position.set(s*.095,.86,0);l.rotation.x=s*w;g.add(l);add(l,cyl(.085,.06,.84,10),mm(o.leg||"#20242c"),0,-.42,0);add(l,box(.1,.07,.25),mm("#14161a"),0,-.83,.04);
    const a=new THREE.Group();a.position.set(s*.225,1.4,0);const up=o.arm&&(s>0||o.arm>1);a.rotation.set(up?-2.75:-s*w*.9,0,up?-s*.22:s*.1);g.add(a);add(a,cyl(.055,.045,.32,9),mm(o.top),0,-.16,0);const f=new THREE.Group();f.position.y=-.3;f.rotation.x=up?-.25:-.25;a.add(f);add(f,cyl(.045,.036,.28,9),mm(o.slv||"#b98260"),0,-.13,0);add(f,sph(.045,9),mm("#b98260"),0,-.29,0);}
  add(g,TOR,mm(o.top),0,0,0).scale.z=.62;add(g,SHD,SHM,0,.012,0,0).rotation.x=-Math.PI/2;add(g,cyl(.055,.06,.12,10),mm("#b98260"),0,1.5,0);
  const h=add(g,sph(.112,18),mm("#b98260"),0,1.64,.01);h.scale.set(.9,1.14,1);
  if(o.scarf){const c=add(g,sph(.137,18),mm(o.scarf),0,1.645,-.022);c.scale.set(.95,1.13,1);add(g,cyl(.1,.25,.32,20),mm(o.scarf),0,1.45,-.005).scale.z=.92;}
  else{const c=add(g,sph(.122,16),mm(o.hair||"#15110f"),0,1.675,-.022);c.scale.set(.94,1.04,1);}
  if(o.cap){add(g,cyl(.13,.125,.075,20),mm("#0c1222"),0,1.755,0);add(g,cyl(.1,.11,.015,18),mm("#0c1222"),0,1.72,.085).scale.z=.8;}
  if(o.vest){const v=add(g,TOR,o.vest,0,-.03,0);v.scale.set(1.13,1.02,.84);for(const y of[1.0,1.2])add(g,cyl(.196,.19,.04,24),o.strip,0,y,0).scale.set(1.055,1,.8);}
  return g;}
const mk=()=>{const s=new THREE.Scene();return s;},cam=new THREE.PerspectiveCamera(44,W/H,.05,260);cam.setViewOffset(W,H,0,290,W,H);
const SETS={};
// ------------------------------------------------------------------ kampus
{const s=mk();s.background=tex(16,512,x=>{const g=x.createLinearGradient(0,0,0,512);g.addColorStop(0,"#3f78a8");g.addColorStop(.45,"#9cc0d4");g.addColorStop(.68,"#f2dcb6");g.addColorStop(1,"#e8c48d");x.fillStyle=g;x.fillRect(0,0,16,512);});s.fog=new THREE.Fog("#e3cfae",16,95);
 s.add(new THREE.HemisphereLight("#d6e8f5","#8a7350",1.25));const sun=new THREE.DirectionalLight("#ffdba6",3.6);sun.position.set(-16,17,9);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-20,right:20,top:20,bottom:-20,far:60});sun.shadow.bias=-.0006;s.add(sun);
 add(s,new THREE.PlaneGeometry(200,200),M("#fff",.95,0,{map:grain("#8f8a80","rgba(0,0,0,.14)","rgba(255,255,255,.1)",60,60)})).rotation.x=-Math.PI/2;
 const gr=M("#fff",1,0,{map:grain("#5f7f3c","rgba(20,40,0,.3)","rgba(200,220,120,.18)",14,5)});for(const x of[-17,17])add(s,box(20,.12,26),gr,x,.06,-16);
 const wall=M("#eee8dc",.8),bl=M("#1d4f8f",.5),gl=M("#3a566b",.12,.6),con=M("#cfc8ba",.85);
 const B=new THREE.Group();B.position.z=-30;s.add(B);add(B,box(46,13,8),wall,0,6.5,-4);for(let f=0;f<4;f++){add(B,box(46.4,.32,8.9),con,0,f*3.2+3.2,-3.9);add(B,box(45,1.75,.1),gl,0,f*3.2+1.75,.05);for(let i=0;i<31;i++)add(B,box(.14,2.9,.35),wall,-22.5+i*1.5,f*3.2+1.6,.15);}
 add(B,box(47,.9,9.4),bl,0,13.3,-3.7);for(let i=0;i<7;i++)add(B,cyl(.32,.32,5.2),wall,-7.5+i*2.5,2.6,4.2);add(B,box(18,.9,5.4),bl,0,5.5,2.4);
 const tr=M("#6b5138",.95),lf=[M("#3f6a2c",.95),M("#557f35",.95),M("#31581f",.95)];for(let i=0;i<14;i++){const x=(i%2?1:-1)*(8.2+rnd(i)*9),z=-6-Math.floor(i/2)*3.4,h=3.2+rnd(i+3)*1.6;add(s,cyl(.1,.17,h,8),tr,x,h/2,z);for(let j=0;j<13;j++){const a=rnd(i*9+j)*6.28,r=rnd(i*5+j)*1.35;add(s,new THREE.IcosahedronGeometry(.75+rnd(j+i)*.55,1),lf[j%3],x+Math.cos(a)*r,h+rnd(j*3+i)*1.7,z+Math.sin(a)*r);}}
 const tops=["#1f3f74","#8d2f2a","#e6e2d8","#2d5b52","#33363d","#c6913b","#56789a","#6b2c4c","#dfe5ea","#26282e"],sc=["#1c2d4a","#8f6f83","#c9bda9","#262626","#4d6f7a","#7a2f36"],pl=["MANA|KETELUSAN?","KAMI MAHU|JAWAPAN","TELUS","ADIL","SUARA|MAHASISWA"];
 let n=0;for(let r=0;r<13;r++)for(let c=0;c<13;c++){const x=(c-6)*.86+(rnd(r*31+c)-.5)*.5,z=1.6-r*.98+(rnd(r*17+c*3)-.5)*.5;if(Math.abs(x)<.45&&r<3)continue;if(rnd(r*7+c*5)<.12)continue;n++;const sf=rnd(n+.7)<.45,sign=rnd(n*2.3)<.2&&r<11,g=person(s,x,z,Math.PI+(rnd(n)-.5)*.5,{top:tops[n%10],slv:sf?tops[n%10]:undefined,leg:["#20242c","#2c3b55","#3a342c"][n%3],scarf:sf&&sc[n%6],arm:sign?2:rnd(n*1.7)<.28?1:0});g.userData.ph=rnd(n)*6.28;(SETS.kampusP||=[]).push(g);
  if(sign){const b=new THREE.Group();b.position.set(0,2.32,-.05);g.add(b);add(b,box(.92,.58,.025),mm("#f3efe4"));const q=add(b,new THREE.PlaneGeometry(.88,.54),text(pl[n%5],512,314,"700 104px Barlow",n%2?"#b3261a":"#14181f","#f6f2e8"),0,0,-.016,0);q.rotation.y=Math.PI;const q2=add(b,new THREE.PlaneGeometry(.88,.54),q.material,0,0,.016,0);}}
 glow(s,46,"#ffcf8a",.5,-20,16,-42);
 SETS.kampus=(k,t)=>{SETS.kampusP.forEach(g=>{g.position.y=Math.max(0,Math.sin(t*3.4+g.userData.ph))*.035;g.rotation.z=Math.sin(t*2.1+g.userData.ph)*.025;});cam.position.set(mix(-2.2,1.1,k),mix(1.95,2.7,k),mix(6.6,5.2,k));cam.lookAt(0,mix(2.5,3.2,k),-9);R.toneMappingExposure=.82;return s;};
 SETS.kampus2=(k,t)=>{SETS.kampus(0,t);cam.position.set(mix(5.2,3.4,k),mix(6.6,4.4,k),mix(6.4,5.4,k));cam.lookAt(-.6,1.6,-6);return s;};}
// ------------------------------------------------------------------ malam
const vestM=M("#c9e51f",.6,0,{emissive:"#8fae00",emissiveIntensity:.35}),stripM=M("#e8eef2",.3,0,{emissive:"#c8d4dc",emissiveIntensity:.45});
function patrol(p,x,z,ry){const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;p.add(g);const body=M("#e9edf1",.28,.25),blue=M("#123a86",.3,.3),glass=M("#0a0f16",.08,.7),blk=M("#0d0f12",.7);
 const prof=(pts,d,m,b=.05)=>{const sh=new THREE.Shape();pts.forEach(([a,c],i)=>i?sh.lineTo(a,c):sh.moveTo(a,c));const q=new THREE.ExtrudeGeometry(sh,{depth:d-2*b,bevelEnabled:true,bevelSize:b,bevelThickness:b,bevelSegments:3});q.translate(0,0,-d/2+b);return add(g,q,m);};
 prof([[-2.2,.36],[2.15,.36],[2.25,.62],[2.1,.84],[1.1,.96],[-1.55,1.0],[-2.2,.94]],1.74,body);prof([[-1.5,.98],[1.02,.96],[.42,1.43],[-.95,1.46]],1.5,glass,.07);prof([[-.98,1.43],[.44,1.42],[.3,1.475],[-.85,1.49]],1.36,body,.03);
 for(const s of[-1,1]){add(g,box(4.1,.2,.02),blue,-.05,.72,s*.885);const q=add(g,new THREE.PlaneGeometry(1.25,.34),text("POLIS",512,140,"700 150px Barlow","#fff","#123a86"),-.1,.72,s*.9,0);if(s<0)q.rotation.y=Math.PI;add(g,box(.07,.5,1.5),body,-.28,1.2,0).scale.z=s>0?1:.001;
  for(const a of[-1.38,1.4]){const w=add(g,cyl(.335,.335,.22,28),blk,a,.335,s*.8);w.rotation.x=Math.PI/2;const r=add(g,cyl(.2,.2,.235,14),M("#aeb6bd",.3,.8),a,.335,s*.8);r.rotation.x=Math.PI/2;}
  add(g,box(.06,.14,.42),E("#ff2014",3),-2.24,.8,s*.62,0);glow(g,.9,"#ff2a18",.5,-2.34,.8,s*.62);}
 add(g,box(.5,.11,1.25),M("#1a1d22",.4),-.2,1.56,0);const rd=E("#ff1a10",1),bu=E("#1a50ff",1);add(g,box(.42,.13,.56),rd,-.2,1.64,-.33,0);add(g,box(.42,.13,.56),bu,-.2,1.64,.33,0);add(g,box(.02,.13,.55),mm("#f4f4f4"),-2.27,.58,0);
 const gr=glow(g,5,"#ff2a18",1,-.2,1.7,-.33),gb=glow(g,5,"#2d66ff",1,-.2,1.7,.33);return{g,rd,bu,gr,gb};}
{const s=mk();s.background=new THREE.Color("#050b16");s.fog=new THREE.Fog("#0a1424",14,70);s.add(new THREE.HemisphereLight("#5577aa","#1a1612",.55));const moon=new THREE.DirectionalLight("#7f9fd0",.55);moon.position.set(-10,20,12);s.add(moon);
 const g=new THREE.Group();s.add(g);const wall=M("#c9c2b2",.85),con=M("#a39c8e",.9),rail=M("#3d6a9a",.5,.3),dk=M("#4a3628",.8);
 for(let f=0;f<5;f++){const y=f*3;add(g,box(34,3,.3),wall,0,y+1.5,-13.2);add(g,box(34.4,.22,2.3),con,0,y+3,-12.1);if(f)add(g,box(34,.06,.06),rail,0,y+1.05,-11,0);if(f)add(g,box(34,.34,.1),wall,0,y+.25,-11,0);
  for(let i=0;i<9;i++){const x=-16+i*4;add(g,box(.42,3,.42),wall,x,y+1.5,-11);for(let j=0;j<2;j++){const xx=x+1.0+j*2,l=rnd(f*13+i*7+j*3),on=l>.5;add(g,box(.85,2.1,.08),dk,xx-.2,y+1.15,-13);add(g,box(.72,.95,.06),on?E(l>.85?"#cfe4ff":"#ffc673",.9+l*.7):M("#16202c",.2,.4),xx+.66,y+1.75,-13.02,0);}
   if(rnd(f*5+i)>.25){add(g,box(.9,.07,.14),E("#e9f4ff",2.6),x+2,y+2.84,-12,0);glow(g,2.6,"#bcd6ff",.22,x+2,y+2.75,-11.7);}
   if(f)for(let j=0;j<16;j++)add(g,box(.035,.62,.035),rail,x+.25+j*.235,y+.72,-11,0);}}
 add(g,box(36,.7,4),con,0,15.4,-12.4);add(g,box(3.6,15,.5),M("#2b4f7c",.7),0,7.5,-10.9);add(g,box(2.5,2.6,.1),E("#ffdca0",1.3),0,1.3,-10.6,0);glow(g,6,"#ffcf8a",.5,0,1.6,-10.2);add(g,new THREE.PlaneGeometry(3.2,1),text("KOLEJ KEDIAMAN",700,150,"700 104px Barlow","#fff","#123a86"),0,3.35,-10.6,0);
 const c1=patrol(g,-2.5,-1.6,1.15),c2=patrol(g,2.9,-4.6,2.05);const ps=[[.2,-4.4,.35],[.95,-5.6,-.4],[-.45,-6.3,.3]].map(([x,z,w])=>person(g,x,z,Math.PI,{top:"#111a33",slv:"#111a33",leg:"#0e1528",cap:1,vest:vestM,strip:stripM,walk:w}));
 for(const x of[-9,9]){add(g,cyl(.06,.09,6,10),mm("#30353c"),x,3,-5);glow(g,5,"#ffb965",.7,x*.93,6,-5);const l=new THREE.PointLight("#ffb060",26,16,1.6);l.position.set(x*.9,5.8,-4.6);s.add(l);}
 const mir=g.clone();mir.scale.y=-1;s.add(mir);const fl=add(s,new THREE.PlaneGeometry(90,60),M("#0c1016",.5,.2,{transparent:true,opacity:.86,map:grain("#767c86","rgba(0,0,0,.35)","rgba(255,255,255,.1)",30,20)}),0,.002,0,0);fl.rotation.x=-Math.PI/2;
 const LR=new THREE.PointLight("#ff2314",0,26,1.3),LB=new THREE.PointLight("#2357ff",0,26,1.3);LR.position.set(-2.4,2.3,-2.2);LB.position.set(2.7,2.3,-4.2);s.add(LR,LB);
 SETS.malam=(k,t)=>{const q=Math.sin(t*Math.PI*2*1.25),a=.06+.94*Math.max(0,q)**.6,b=.06+.94*Math.max(0,-q)**.6;for(const c of[c1,c2]){c.rd.emissiveIntensity=.3+a*9;c.bu.emissiveIntensity=.3+b*9;c.gr.material.opacity=a*.95;c.gb.material.opacity=b*.95;}LR.intensity=a*120;LB.intensity=b*170;
  cam.position.set(mix(-1.3,.9,k),mix(1.25,1.9,k),mix(7.2,4.4,k));cam.lookAt(mix(-.3,.2,k),mix(3.3,2.7,k),-9);R.toneMappingExposure=1.15;return s;};
 SETS.malam2=(k,t)=>{SETS.malam(0,t);cam.position.set(mix(6,4.6,k),mix(3.8,3.2,k),mix(3.5,2.6,k));cam.lookAt(-.4,2.5,-9);return s;};}
// ------------------------------------------------------------------ koridor
{const s=mk();s.background=new THREE.Color("#04070c");s.fog=new THREE.Fog("#0a121c",7,30);s.add(new THREE.HemisphereLight("#9fb8cc","#2a2620",.32));const g=new THREE.Group();s.add(g);
 const wl=M("#cfd3c8",.8,0,{map:grain("#dfe1d8","rgba(0,0,0,.05)","rgba(255,255,255,.1)",6,2)}),low=M("#3c6b8c",.6),dr=M("#5a3f2c",.6),fr=M("#d8d4c8",.6);
 add(g,box(2.9,.1,28),M("#b9bdb8",.95),0,3.05,-10);for(const q of[-1,1]){add(g,box(.1,3.1,28),wl,q*1.45,1.5,-10);add(g,box(.02,1.05,28),low,q*1.39,.53,-10,0);
  for(let i=0;i<7;i++){const z=1.2-i*3.1;if(q>0&&i==2)continue;add(g,box(.06,2.2,1.06),fr,q*1.385,1.1,z);add(g,box(.08,2.1,.9),dr,q*1.37,1.05,z);add(g,sph(.035,10),M("#d5b25a",.2,.9),q*1.31,1.02,z+.35);add(g,box(.02,.16,.26),M("#e9ecef",.4),q*1.325,1.72,z,0);}}
 const tubes=[];for(let i=0;i<7;i++){const m=E("#dcecff",i==3?.25:3.2);tubes.push(m);add(g,box(.1,.05,1.15),m,0,2.97,.2-i*3.1,0);const gg=glow(g,1.9,"#cfe3ff",i==3?.05:.34,0,2.9,.2-i*3.1);tubes[i].gg=gg;if(i%2==0&&i<6){const l=new THREE.PointLight("#d4e6ff",3.6,6.5,1.5);l.position.set(0,2.7,.2-i*3.1);s.add(l);}}
 // open door, warm room light
 const z0=1.2-6.2;add(g,box(.1,2.24,.07),fr,1.38,1.12,z0+.5);add(g,box(.1,2.24,.07),fr,1.38,1.12,z0-.5);add(g,box(.1,.07,1.06),fr,1.38,2.2,z0);add(g,box(.05,2.12,.94),E("#ffcf85",1.9),1.41,1.06,z0-.02,0);glow(g,3.6,"#ffbf68",.55,1.2,1.3,z0);const wm=new THREE.PointLight("#ffb455",14,5.5,1.5);wm.position.set(.95,1.5,z0);s.add(wm);
 const ps=[[-.42,-9.2,.34],[.36,-10.1,-.36],[-.05,-11.4,.3]].map(([x,z,w])=>person(g,x,z,0,{top:"#101a35",slv:"#101a35",leg:"#0c1326",cap:1,vest:vestM,strip:stripM,walk:w}));
 add(g,box(2.9,3.1,.1),E("#16335f",.8),0,1.5,-21,0);const eg=glow(g,7,"#3f74ff",.5,0,1.6,-19);
 const mir=g.clone();mir.scale.y=-1;s.add(mir);const mp=mir.children.slice(-5,-2);const fl=add(s,new THREE.PlaneGeometry(2.9,28),M("#8d939a",.35,.1,{transparent:true,opacity:.74,map:tex(256,256,x=>{x.fillStyle="#8d9298";x.fillRect(0,0,256,256);x.strokeStyle="#4e545b";x.lineWidth=4;x.strokeRect(0,0,256,256);},5,48)}),0,.002,-10,0);fl.rotation.x=-Math.PI/2;
 const B=new THREE.PointLight("#2f62ff",0,16,1.2);B.position.set(0,2,-14.5);s.add(B);
 SETS.koridor=(k,t)=>{const f=Math.sin(t*41)*Math.sin(t*23)>.1?1.6:.15;tubes[3].emissiveIntensity=f;const q=Math.sin(t*Math.PI*2*1.25),r=q>0;B.color.set(r?"#ff2a18":"#2f62ff");B.intensity=8+62*Math.abs(q)**.6;eg.material.color.set(r?"#ff3a22":"#3f74ff");
  ps.forEach((p,i)=>{const d=k*3.4+i*0;[p,mp[i]].forEach(q=>q.position.z=[-9.2,-10.1,-11.4][i]+d);const w=Math.sin(t*6+i*1.7)*.45;[p,mp[i]].forEach(q=>{q.children[0].rotation.x=-w;q.children[2].rotation.x=w;q.children[1].rotation.x=w*.8;q.children[3].rotation.x=-w*.8;});});
  cam.position.set(mix(-.5,-.15,k),mix(1.25,1.4,k),mix(1.9,.9,k));cam.lookAt(0,1.45,-9);R.toneMappingExposure=.95;ps.concat(mp).forEach(p=>p.visible=true);return s;};
 SETS.pintu=(k,t)=>{SETS.koridor(0,t);ps.concat(mp).forEach(p=>p.visible=false);B.intensity=0;eg.material.color.set("#3f74ff");cam.position.set(mix(-.7,-.35,k),1.35,mix(.6,-2.3,k));cam.lookAt(mix(.2,1.1,k),1.4,-6.2);return s;};}
// ------------------------------------------------------------------ dewan
{const s=mk();s.background=new THREE.Color("#05080d");s.fog=new THREE.Fog("#070c13",9,26);s.add(new THREE.HemisphereLight("#4f6c8c","#1a120a",.45));const wd=M("#4a2f1f",.55),seat=M("#7d1c12",.6),st=M("#16202c",.9),me=M("#8b949c",.3,.8);
 for(let r=0;r<9;r++){const y=r*.34,z=1.6+r*1.02-5;add(s,box(15,.34+y,1.02),st,0,y/2-.17,z);add(s,box(13.4,.05,.34),wd,0,y+.9,z-.42);add(s,box(13.4,.5,.04),wd,0,y+.64,z-.56);for(let i=0;i<17;i++){const x=-6.4+i*.8;if(i==8)continue;add(s,box(.5,.5,.07),seat,x,y+.83,z+.26).rotation.x=-.12;add(s,box(.5,.07,.4),seat,x,y+.5,z+.06);}}
 add(s,box(15,.2,7),wd,0,-.1,-8);add(s,box(15,7,.2),M("#1b2735",.9),0,3.2,-10.5);add(s,box(7.4,3.1,.08),E("#9fc0ea",.3),0,2.9,-10.3,0);glow(s,13,"#cfe0ff",.3,0,2.9,-9.8);add(s,box(.9,1.15,.55),wd,0,.57,-7.4);add(s,box(1,.05,.65),me,0,1.17,-7.4);add(s,cyl(.012,.012,.4),me,0,1.35,-7.5);add(s,sph(.035),me,0,1.56,-7.5);
 const sp=new THREE.SpotLight("#ffe2b0",190,14,.3,.6,1.3);sp.position.set(0,7.5,-5.6);sp.target.position.set(0,.4,-7.5);sp.castShadow=true;s.add(sp,sp.target);const fr=new THREE.PointLight("#bcd3ff",26,16,1.4);fr.position.set(0,3,-8.6);s.add(fr);
 SETS.dewan=(k)=>{cam.position.set(mix(-1.6,.6,k),mix(4.4,3.5,k),mix(5.4,2.6,k));cam.lookAt(0,1.3,-8);R.toneMappingExposure=1.05;return s;};}
const o=document.getElementById("c").getContext("2d");
window.SET={draw(n,k,t){const s=SETS[n](k,t);cam.updateProjectionMatrix();R.render(s,cam);o.globalCompositeOperation="source-over";o.globalAlpha=1;o.filter="none";o.drawImage(R.domElement,0,0);o.globalCompositeOperation="screen";o.globalAlpha=.34;o.filter="blur(22px) brightness(.9) contrast(1.35)";o.drawImage(R.domElement,0,0);o.filter="none";}};
