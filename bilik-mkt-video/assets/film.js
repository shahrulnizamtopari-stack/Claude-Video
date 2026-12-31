const {DUR,S,WIPES,K,SHOTS,CAPS,HOT}=STORY, P="assets/photos/", q=new URLSearchParams(location.search);
const cam=document.getElementById("cam"), $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const tl=gsap.timeline({paused:true,defaults:{ease:"power3.out"}});
// every element waits in its start state: the first fromTo on a property also sets that start value before the timeline runs
const seen=new Map(), rawFromTo=tl.fromTo.bind(tl);
tl.fromTo=(t,a,b,at)=>{ if(b.immediateRender===false) gsap.utils.toArray(t.nodeType||typeof t=="string"||Array.isArray(t)?t:[]).forEach(e=>{const k=seen.get(e)||seen.set(e,new Set()).get(e),v={};for(const p in a)if(!k.has(p)){v[p]=a[p];k.add(p);}if(Object.keys(v).length)gsap.set(e,{...v,...(b.transformOrigin?{transformOrigin:b.transformOrigin}:{})});}); return rawFromTo(t,a,b,at); };
const el=(h,p)=>{const d=document.createElement("div");d.innerHTML=h.trim();const e=d.firstChild;p.appendChild(e);return e;};
if(q.get("scale"))$("#root").style.transform=`scale(${q.get("scale")})`;
const shots=SHOTS.map((s,i)=>{
  const a=S[i],b=S[i+1]??DUR,g=s.bg, cr=s.cr=="!"?"Ilustrasi 3D, bukan bilik atau orang sebenar":"Foto&nbsp; /&nbsp; "+s.cr;
  const e=el(`<div class="shot" id="s${i}"><div class="pic ${g&&g[5]?["","dim","lift"][g[5]]:""}">${g?`<div class="bg" style="background-image:url(${P+g[0]});${g[1]=="palace"?"background-size:2130px auto;background-repeat:no-repeat;background-position:-742px -168px":g[1]=="skyline"?"background-size:3000px auto;background-repeat:no-repeat;background-position:-40px 40px;background-color:#031a2a":"background-position:"+g[1]}"></div>`:""}${s.room?`<canvas width="1080" height="1420" style="position:absolute;left:0;top:0"></canvas>`:""}</div><div class="hero"></div><div class="scrim ${s.hard?"hard":""}"></div><div class="txt"><div class="tag">${s.tag.replace("/","&nbsp;/&nbsp;")}</div><div class="hl"><span>${s.h[0]}</span></div><div class="hl h2"><span>${s.h[1]}</span></div></div><div class="rule"></div><div class="cr">${cr}</div></div>`,cam);
  const IN=WIPES.includes(a)?a-.17:a, OUT=WIPES.includes(b)?b+.24:b; if(i)tl.set(e,{visibility:"visible"},IN);else e.style.visibility="visible"; if(i<SHOTS.length-1)tl.set(e,{visibility:"hidden"},OUT);
  if(g)tl.fromTo($(".bg",e),{scale:g[2],x:0},{scale:g[3],x:g[4],duration:b-a+.05,ease:"none",immediateRender:false},a);
  const H=$$(".hl span",e),T=$(".tag",e),R=$(".rule",e);
  if(i>0){
    tl.fromTo(T,{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:.3,immediateRender:false},a+.02);
    tl.fromTo(H[0],{yPercent:100},{yPercent:0,duration:.38,ease:"power4.out",immediateRender:false},a+.04);
    tl.fromTo(H[1],{yPercent:100},{yPercent:0,duration:.42,ease:"power4.out",immediateRender:false},a+.12);
    tl.fromTo(R,{scaleX:0},{scaleX:1,duration:.7,immediateRender:false},a+.1);
  } else tl.fromTo(e.querySelector(".txt"),{scale:1.015,transformOrigin:"0 50%"},{scale:1,duration:.5},0);
  return {room:s.room,cv:$("canvas",e),e,pic:$(".pic",e),hero:$(".hero",e),a,b};
});
// fit long headlines to 900 px
document.fonts.ready.then(()=>{ $$(".hl span").forEach(s=>{const r=document.createRange();r.selectNodeContents(s);s.style.display="inline-block";const w=s.offsetWidth;s.style.display="block";if(w>930)s.style.fontSize=172*930/w+"px";});
  $$(".cap").forEach(c=>{c.style.width="auto";const w=c.offsetWidth;c.style.width="1080px";if(w>940)c.style.fontSize=52*940/w+"px";}); const go=()=>window.ROOM?ROOM.ready.then(()=>document.body.dataset.ready=1):setTimeout(go,30);go(); });
// ---------- parts
function cal(p,x,y,m,d,s=1){const c=el(`<div class="cal" style="left:${x}px;top:${y}px"><div class="pg base"><h4>${m}</h4><p>${d}</p></div><i class="ring" style="left:90px"></i><i class="ring" style="left:290px"></i></div>`,p);gsap.set(c,{scale:s});return c;}
function paper(p,n,w,x,y,marks){const [W,H]=n==1?[2576,3610]:[2554,1930],k=w/W;return el(`<div class="paper p3" style="left:${x}px;top:${y}px;width:${w}px;height:${H*k}px;background-image:url(${P}surat${n}.jpg)">${marks.map(m=>`<div class="mk ${m[4]||""}" style="left:${m[0]*2*k}px;top:${m[1]*2*k}px;width:${m[2]*2*k}px;height:${m[3]*2*k}px"></div>`).join("")}</div>`,p);}
const cut=(p,f,x,y,w,h)=>el(`<div class="cut" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px;background-image:url(${P+f})"></div>`,p);
const from=(e,v,t,at,ease="power3.out")=>tl.fromTo(e,v[0],{...v[1],duration:t,ease,immediateRender:false},at);
const slam=(e,at,rot=-8)=>{tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,scale:2.6,rotation:rot-6},{opacity:1,scale:1,rotation:rot,duration:.17,ease:"power4.in",immediateRender:false},at-.17);};
const pop=(e,at,d=.45)=>{tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,scale:.5},{opacity:1,scale:1,duration:d,ease:"back.out(1.9)",immediateRender:false},at);};
const shakes=[],bursts=[];
const shake=(t,g=1)=>shakes.push([t,g]), burst=(t,x,y,n=60,g=1)=>bursts.push([t,x,y,n,g]);
let H=i=>shots[i].hero, A=i=>shots[i].a, D=i=>shots[i].b-shots[i].a;

const stamp=(p,x,y,size,txt,t,rot,css="")=>{const s=el(`<div class="stamp" style="left:${x}px;top:${y}px;font-size:${size}px;border-width:${Math.round(size*.1)}px;${css}">${txt}</div>`,p);slam(s,t,rot);return s;};
const news=(h,date,title,body)=>{const c=el(`<div class="abs p3 news" style="left:75px;top:285px;width:930px"><div class="bar"><b>FREE MALAYSIA TODAY</b><i>${date}</i></div><h3>${title}</h3><p>${body}</p></div>`,h);return c;};
const sweep=(c,times)=>$$("u",c).forEach((u,i)=>tl.fromTo(u,{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:.7,ease:"power1.inOut",immediateRender:false},times[i]));
const CUT=(f,x,y,w,h,pos)=>`<div class="ph" style="background:url(${P+f}) ${pos}/cover no-repeat #16222f"></div>`;
{ // 0 the closed door, four hours on the clock (3D)
  const p=el(`<div class="pill" style="right:75px;top:262px;font-size:30px"><b class="hr">8 MALAM</b></div>`,H(0)); const o={h:0};
  tl.fromTo(o,{h:0},{h:1,duration:3.15,ease:"none",onUpdate(){const k=o.h,h=3.9*k*k*(3-2*k);$(".hr",p).textContent=h<1?"8 MALAM":h<2?"1 JAM":h<3?"2 JAM":h<3.72?"3 JAM":"HAMPIR 4 JAM";}},.05);
}
{ // 1 doors open, microphones, padlock (3D) + stamp
  shake(K.kunci+.02,1.5); burst(K.kunci+.02,540,600,54,1.1); shake(K.mulut-.02,.6);
  stamp(H(1),215,745,84,"TIADA SIDANG MEDIA",K.sidang+.08,-4,"background:rgba(3,10,18,.9)"); shake(K.sidang+.08,.9);
}
{ // 2 the report, quoted
  const c=news(H(2),"31 Dis 2026","Umno buat keputusan muktamad pada perhimpunan khas 9 Jan ini",`\u201cDifahamkan, <u>beberapa pemimpin kanan tidak menghadiri mesyuarat itu</u>, termasuk Naib Presiden Johari Ghani dan Khaled Nordin, serta Setiausaha Agung Asyraf Wajdi Dusuki.\u201d`);
  tl.fromTo(c,{rotationX:50,rotationY:-26,rotationZ:8,y:560,scale:.8},{rotationX:10,rotationY:-8,rotationZ:1.5,y:0,scale:.98,duration:.7,immediateRender:false},A(2)).to(c,{rotationX:3,rotationY:4,rotationZ:-.6,scale:1.03,duration:D(2)-.7,ease:"sine.inOut"},A(2)+.7); sweep(c,[9.55]);
}
{ // 3 three names, one card each on its word
  [["johari","50% 0%","JOHARI GHANI","NAIB PRESIDEN",K.johari],["khaled","50% 0%","KHALED NORDIN","NAIB PRESIDEN",K.khaled],["asyraf","50% 0%","ASYRAF WAJDI","SETIAUSAHA AGUNG",K.asyraf]].forEach(([f,pos,n,r,t],i)=>{const x=60+i*325;
    const c=el(`<div class="card p3" style="left:${x}px;top:285px;width:310px;height:580px">${CUT(f+"-kad.jpg",0,0,0,0,pos)}<div class="ft" style="font-size:47px;line-height:58px;padding:9px 0 13px">${n}<div style="font:700 19px/22px Mont;letter-spacing:.4px">${r}</div></div></div>`,H(3)); tl.set(c,{opacity:0},0);
    tl.fromTo(c,{opacity:0,y:-300,rotationX:-55,scale:1.25},{opacity:1,y:0,rotationX:0,scale:1,duration:.34,ease:"back.out(1.5)",immediateRender:false},t-.1); tl.fromTo(c,{rotationY:i?(i-1)*-14:12},{rotationY:i?(i-1)*-4:3,duration:2.2,ease:"sine.out",immediateRender:false},t-.1); shake(t+.12,.6); burst(t+.12,x+155,560,18,.8);});
}
{ // 4 empty chairs (3D) + place
  [0,1,2].forEach(i=>shake(14.14+i*.28,.35)); const p=el(`<div class="pill" style="left:75px;top:262px;font-size:30px"><b style="color:var(--yel)">Menara Dato\u2019 Onn</b>, Kuala Lumpur</div>`,H(4)); pop(p,K.menara,.4);
}
{ // 5 hybrid meeting (3D screen) + the line from the statement
  const [a,b]=[["BERSEMUKA","left:75px","#ff4530"],["DALAM TALIAN","right:75px","#2f6bff"]].map(([n,x,c])=>el(`<div class="pill" style="${x};top:262px;background:${c};border:0;font-size:32px">${n}</div>`,H(5))); pop(a,19.5,.35); pop(b,19.84,.35);
  const l=el(`<div class="abs strip" style="left:90px;top:742px;width:900px"><i>Kenyataan media UMNO, 30 Dis 2026</i><p>\u201c\u2026malam ini <u>secara hibrid-bersemuka dan atas talian</u>\u2026\u201d</p></div>`,H(5)); tl.fromTo(l,{y:420,rotationX:60,opacity:0},{y:0,rotationX:0,opacity:1,duration:.45,immediateRender:false},20.2); sweep(l,[20.6]);
}
const phone=(h,x,grey)=>el(`<div class="abs p3 phone" style="left:${x}px;top:255px"><div class="scr"><div class="top">KHABAR ANGIN</div>${[["3 ahli MKT keluar awal??",1],["Betul ke ni?",0],["Ada yang tak puas hati",1],["Siapa tahu cerita sebenar?",0]].map(([t,s])=>`<div class="msg ${s?"r":""}">${t}</div>`).join("")}<div class="nt">*ilustrasi</div></div></div>`,h);
{ // 6 the rumour spreads
  const ph=phone(H(6),340); tl.fromTo(ph,{y:700,rotationY:-60,rotationX:20},{y:0,rotationY:-14,rotationX:4,duration:.6,immediateRender:false},A(6)).to(ph,{rotationY:10,rotationX:0,duration:D(6)-.6,ease:"sine.inOut"},A(6)+.6);
  $$(".msg",ph).forEach((m,i)=>pop(m,[21.86,22.34,22.76,23.4][i],.35));
  [[70,330,-8,"KONGSI"],[760,300,7,"KATANYA\u2026"],[60,560,5,"DENGAR CERITA"],[770,540,-6,"KONGSI"],[85,770,-4,"KATANYA\u2026"],[745,770,6,"BETUL KE?"]].forEach(([x,y,r,t],i)=>{const b=el(`<div class="abs buzz" style="left:${x}px;top:${y}px;background:${i%2?"var(--yel);color:#0b1016":"var(--red)"}">${t}</div>`,H(6)); tl.set(b,{opacity:0},0); const at=K.tular+i*.17; tl.fromTo(b,{opacity:0,scale:.2,x:x<500?300:-300,rotation:0},{opacity:1,scale:1,x:0,rotation:r,duration:.4,ease:"back.out(1.6)",immediateRender:false},at); tl.to(b,{y:-26,duration:1.4,ease:"sine.inOut"},at+.4);});
}
{ // 7 three shapes walk out (3D)
  const p=el(`<div class="abs warn" style="left:610px;top:776px;rotate:-4deg">BELUM DISAHKAN</div>`,H(7)); pop(p,A(7)+.25,.35); [0,1,2].forEach(i=>shake(24.62+i*.95+.3,.25)); tl.to(p,{scale:1.12,duration:.14,yoyo:true,repeat:1},27.5);
}
{ // 8 warning: tapes cross, sign slams
  [[-9,470,"BELUM DISAHKAN"],[8,690,"SEMAK DULU"]].forEach(([r,y,t],i)=>{const b=el(`<div class="abs tape" style="top:${y}px;transform:rotate(${r}deg)"><div>${(t+" \u00a0/\u00a0 ").repeat(9)}</div></div>`,H(8)); tl.fromTo(b,{rotation:r,x:i?1500:-1500},{x:0,duration:.34,ease:"power4.out",immediateRender:false},A(8)+.02+i*.09); tl.fromTo(b.firstChild,{x:i?-500:0},{x:i?-250:-250,duration:1.4,ease:"none",immediateRender:false},A(8));});
  const w=el(`<svg class="abs" style="left:300px;top:320px;overflow:visible" width="480" height="440" viewBox="0 0 480 440"><path d="M240 22 L462 414 H18 Z" fill="#ffc533" stroke="#0b1016" stroke-width="30" stroke-linejoin="round"/><path d="M240 22 L462 414 H18 Z" fill="none" stroke="#ffc533" stroke-width="8" stroke-linejoin="round"/><path d="M218 150 h44 l-9 150 h-26 z" fill="#0b1016"/><circle cx="240" cy="346" r="25" fill="#0b1016"/></svg>`,H(8)); slam(w,A(8)+.32,0); shake(A(8)+.32,1.9); burst(A(8)+.32,540,560,70,1.3); tl.set("#flash",{opacity:.55},A(8)+.005).to("#flash",{opacity:0,duration:.28,ease:"power2.out"},A(8)+.03); tl.to(w,{scale:1.1,duration:.12},K.hati+.02).to(w,{scale:1,duration:.4},K.hati+.14);
}
{ // 9 what the reporters could check
  const c=news(H(9),"31 Dis 2026","Umno leadership defers Cabinet decision to Jan 9 assembly",`<em>Tentang dakwaan tiga ahli MKT keluar:</em>\u201c<u>Reporters could not confirm this with those who were present.</u>\u201d`); $("p",c).style.cssText="font-size:48px;line-height:66px";
  tl.fromTo(c,{rotationX:50,rotationY:26,rotationZ:-8,y:560,scale:.8},{rotationX:9,rotationY:8,rotationZ:-1.5,y:0,scale:.98,duration:.65,immediateRender:false},A(9)).to(c,{rotationX:3,rotationY:-4,rotationZ:.6,scale:1.04,duration:D(9)-.65,ease:"sine.inOut"},A(9)+.65); sweep(c,[K.tidak-.08]); 
}
{ // 10 the same phone, now stamped
  const ph=phone(H(10),340); tl.fromTo(ph,{rotationY:14,scale:1},{rotationY:-8,scale:1.06,duration:D(10),ease:"sine.inOut",immediateRender:false},A(10)); tl.fromTo($(".scr",ph),{filter:"grayscale(0) brightness(1)"},{filter:"grayscale(1) brightness(.6)",duration:.2,immediateRender:false},35.1);
  stamp(H(10),150,520,104,"TIADA PENGESAHAN",35.1,-9,"background:rgba(255,255,255,.95)"); shake(35.1,1.4); burst(35.1,540,590,50,1.1);
}
{ // 11 Lokman, short answer coming
  const c=el(`<div class="card p3" style="left:270px;top:275px;width:540px;height:600px">${CUT("lokman.jpg",0,0,0,0,"50% 12%")}</div>`,H(11)); tl.fromTo(c,{y:640,rotationY:40,scale:.9},{y:0,rotationY:-9,scale:1,duration:.55,immediateRender:false},A(11)-.05).to(c,{rotationY:5,scale:1.05,duration:D(11)-.5,ease:"sine.inOut"},A(11)+.5);
  const b=el(`<div class="abs" style="left:690px;top:640px;width:250px;height:126px;border-radius:34px 34px 34px 6px;background:var(--red);display:flex;align-items:center;justify-content:center;gap:22px">${"<i style='width:32px;height:32px;border-radius:50%;background:#fff'></i>".repeat(3)}</div>`,H(11)); pop(b,37.36,.35); $$("i",b).forEach((d,i)=>{for(let k=0;k<2;k++)tl.fromTo(d,{y:0},{y:-22,duration:.14,yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false},37.6+k*.45+i*.1)});
}
{ // 12 pages race to 9 January
  const c=cal(H(12),400,335,"JANUARI","9",1.12); from(c,[{y:120,opacity:0,rotationX:-30},{y:0,opacity:1,rotationX:0}],.22,A(12)+.01);
  [["DISEMBER",31],...[1,2,3,4,5,6,7,8].map(n=>["JANUARI",n])].forEach(([m,d],i)=>{const p=el(`<div class="pg" style="z-index:${20-i};box-shadow:0 5px 14px rgba(0,0,0,.16)"><h4>${m}</h4><p>${d}</p></div>`,c); gsap.set(p,{z:10-i}); const t=A(12)+.14+i*.075; tl.fromTo(p,{rotationX:0,y:0},{rotationX:105,y:-150,duration:.2,ease:"power2.in",immediateRender:false},t); tl.set(p,{opacity:0},t+.2);});
  tl.to(c,{scale:1.32,duration:.1,ease:"power3.out"},K.jan9+.12).to(c,{scale:1.18,duration:.5},K.jan9+.22); shake(K.jan9+.14,1.1); burst(K.jan9+.14,620,560,50);
  const f=el(`<div class="abs" style="left:95px;top:600px;width:270px;height:270px;border-radius:50%;border:9px solid var(--red);background:url(${P}lokman.jpg) 50% 8%/118% auto no-repeat #16222f;box-shadow:0 24px 60px rgba(0,0,0,.6)"></div>`,H(12)); pop(f,A(12)+.02,.35);
}
{ // 13 Azalina
  const f=el(`<svg class="abs" style="left:0;top:0" width="1080" height="920"><path d="M850 300 h120 v120" pathLength="1" fill="none" stroke="#f1f5f8" stroke-width="8" stroke-dasharray="1"/><path d="M230 860 h-120 v-120" pathLength="1" fill="none" stroke="#ffc533" stroke-width="8" stroke-dasharray="1"/></svg>`,H(13)); tl.fromTo($$("path",f),{strokeDashoffset:1},{strokeDashoffset:0,duration:.6,stagger:.12,immediateRender:false},A(13)+.25);
}
{ // 14 the statement, item 5
  const p=paper(H(14),2,980,50,320,[[484,130,314,32],[146,162,702,32]]); tl.fromTo(p,{rotationX:46,rotationY:24,rotationZ:-9,y:460,scale:.8},{rotationX:12,rotationY:8,rotationZ:-2,y:0,scale:1.14,duration:.45,immediateRender:false},A(14)).to(p,{rotationX:5,rotationY:-3,rotationZ:1,scale:1.24,y:26,duration:D(14)-.45,ease:"sine.inOut"},A(14)+.45);
  const m=$$(".mk",p); tl.fromTo(m[0],{scaleX:0},{scaleX:1,duration:.25,ease:"power2.inOut",immediateRender:false},42.0); tl.fromTo(m[1],{scaleX:0},{scaleX:1,duration:.45,ease:"power2.inOut",immediateRender:false},42.2);
  stamp(H(14),470,690,100,"DITANGGUH",K.ditangguh+.12,-7,"background:rgba(255,255,255,.94)"); shake(K.ditangguh+.12,1.2); burst(K.ditangguh+.12,700,750,36);
}
{ // 15 what happened in there? (3D)
  const q=el(`<div class="abs" style="left:0;width:1080px;top:345px;text-align:center;font:700 560px/520px Barlow;color:var(--yel);text-shadow:0 14px 50px rgba(0,0,0,.65)">?</div>`,H(15)); slam(q,K.bilik+.1,0); shake(K.bilik+.1,1.5); burst(K.bilik+.1,540,600,50,1.2);
}
[[16,"A","var(--red)","#fff",K.a],[17,"B","var(--yel)","#0b1016",K.b+.04]].forEach(([i,l,c,f,t])=>{const b=el(`<div class="abs" style="left:75px;top:716px;width:176px;height:176px;background:${c};color:${f};text-align:center;font:700 172px/168px Barlow;box-shadow:0 18px 50px rgba(0,0,0,.55)">${l}</div>`,H(i)); slam(b,t,-4); shake(t,.8);});
shake(K.tegang,.8); shake(K.pecah,2.4); burst(K.pecah,540,640,120,1.5); tl.set("#flash",{opacity:.3},K.pecah).to("#flash",{opacity:0,duration:.25},K.pecah+.03);
{ // 18 the vote
  const [a,b]=[["A","TEGANG DAN","BERPECAH","#ff4530",75],["B","STRATEGI TUNGGU","PERWAKILAN","#ffc533",555]].map(([L,t1,t2,c,x])=>el(`<div class="abs p3" style="left:${x}px;top:285px;width:450px;height:580px;background:rgba(5,14,24,.9);border:6px solid ${c};border-radius:26px;text-align:center;box-shadow:0 0 60px ${c}66"><div style="font:700 330px/330px Barlow;color:${c}">${L}</div><div style="font:700 62px/68px Barlow">${t1}</div><div style="display:inline-block;margin-top:14px;background:${c};color:${L=="A"?"#fff":"#0b1016"};font:700 58px/82px Barlow;padding:0 28px">${t2}</div></div>`,H(18)));
  from(a,[{y:760,rotationY:30},{y:0,rotationY:0}],.5,A(18)-.05); from(b,[{y:760,rotationY:-30},{y:0,rotationY:0}],.5,A(18)+.04);
  [[a,53.25],[b,53.65],[a,54.05],[b,54.45]].forEach(([e,t])=>tl.to(e,{scale:1.05,duration:.14,ease:"power2.out"},t).to(e,{scale:1,duration:.25},t+.14));
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 78px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7);z-index:5">KOMEN A ATAU B</div>`,shots[18].e); pop(p,K.end+.02,.35); tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:5,ease:"sine.inOut"},K.end+.4);
}
// ---------- header, wipes, cut accents
tl.fromTo("#bar b",{scaleX:0.012},{scaleX:1,duration:DUR-1.2,ease:"none"},0);
WIPES.forEach(t=>{tl.set("#slash",{visibility:"visible"},t-.17).fromTo("#slash",{x:-620},{x:1180,duration:.4,ease:"power1.inOut",immediateRender:false},t-.17).set("#slash",{visibility:"hidden"},t+.24);});
S.slice(1).forEach((t,i)=>{ if(!WIPES.includes(t)&&i+1!=1&&i+1!=8) tl.fromTo(shots[i+1].pic,{scale:1.16,filter:"brightness(1.7) blur(7px)"},{scale:1,filter:"brightness(1) blur(0px)",duration:.32,immediateRender:false},t); });
// ---------- captions
const caps=$("#caps"), hot=new Set(HOT);
CAPS.forEach(([a,b],i)=>{const e=el(`<div class="cap">${WORDS.slice(a,b+1).map((w,k)=>`<u>${w[2]}</u>`).join("")}</div>`,caps);
  const t0=i?Math.max(WORDS[a][0]-.06,WORDS[a-1][1]-.02):0,t1=i<CAPS.length-1?Math.max(WORDS[b+1][0]-.06,WORDS[b][1]-.02):K.end+.02;
  if(i)tl.set(e,{visibility:"visible"},t0);else e.style.visibility="visible";tl.set(e,{visibility:"hidden"},t1);
  if(i)tl.fromTo(e,{y:14},{y:0,duration:.18,immediateRender:false},t0);
  $$("u",e).forEach((u,k)=>tl.to(u,{opacity:1,color:hot.has(a+k)?"#ffc533":"#f1f5f8",duration:.09,ease:"none"},Math.max(0,WORDS[a+k][0]-.03)));});
// ---------- canvas: dust, bursts
const cx=$("#fx").getContext("2d"), rnd=s=>{const x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x);};
function fx(t){cx.clearRect(0,0,1080,1920);
  for(let i=0;i<46;i++){const z=.4+rnd(i)*1.2,x=(rnd(i+50)*1180+t*(8+16*z))%1180-50,y=((rnd(i+90)*1300-t*(14+26*z))%1300+1300)%1300+60,a=(.1+.25*rnd(i+7))*(1+Math.sin(t*2+i))/2*(y<260?.3:1);cx.fillStyle=i%4?`rgba(255,225,200,${a})`:`rgba(255,96,64,${a*1.6})`;cx.beginPath();cx.arc(x,y,1.4+z*2,0,7);cx.fill();}
  for(const [b,x,y,n,g] of bursts){const d=t-b;if(d<0||d>1||S.some(c=>c>b+.05&&t>=c))continue;const k=1-Math.pow(1-d,3);
    cx.strokeStyle=`rgba(255,255,255,${.7*(1-d)})`;cx.lineWidth=10*(1-d);cx.beginPath();cx.arc(x,y,40+k*430*g,0,7);cx.stroke();
    for(let i=0;i<n;i++){const an=rnd(i+b*9)*6.283,sp=(.35+rnd(i+3)*.9)*430*g,px=x+Math.cos(an)*sp*k,py=y+Math.sin(an)*sp*k+260*d*d;cx.save();cx.translate(px,py);cx.rotate(an+d*6);cx.globalAlpha=1-d;cx.fillStyle=["#ff4530","#ffc533","#f1f5f8"][i%3];const w=(6+rnd(i+20)*13)*(1-d*.6);cx.fillRect(-w,-w*.28,w*2,w*.56);cx.restore();}}
}
let sh=t=>{let x=0,y=0,z=0;for(const [b,g] of shakes){const d=t-b;if(d>=0&&d<.5){const e=Math.exp(-d*9)*g;x+=Math.sin(d*92)*13*e;y+=Math.cos(d*78)*15*e;z+=.022*e;}}return[x,y,z];};
window.__renderAt=t=>{tl.seek(Math.max(.0001,Math.min(t,DUR-.001)),false);fx(t);const w=WIPES.findIndex(c=>t>=c-.17&&t<c+.24),X=+gsap.getProperty("#slash","x");shots.forEach((q,i)=>{const c=w>=0&&q.a==WIPES[w]?`polygon(0 -60px,${X+415}px -60px,${X+85}px 1980px,0 1980px)`:"none";if(q.e.style.clipPath!=c)q.e.style.clipPath=c;});const[x,y,z]=sh(t);if(window.ROOM)shots.forEach((q,i)=>{if(!q.room)return;const a=WIPES.includes(q.a)?q.a-.17:q.a,b=WIPES.includes(q.b)?q.b+.24:q.b;if(t>=a-.001&&t<b)ROOM.draw(q.room,t,q.cv);});cam.style.transform=`translate(${x}px,${y}px) scale(${1+z})`;};
if(q.get("layer")=="plate")caps.style.display="none";
if(q.get("layer")=="caps"){$("#plate").style.display=$("#fx").style.display=$("#hdr").style.display=$("#slash").style.display=$("#flash").style.display="none";$("#root").style.background="transparent";document.documentElement.style.background=document.body.style.background="transparent";}
window.__timelines=window.__timelines||{};window.__timelines.main=tl;tl.eventCallback("onUpdate",()=>{});__renderAt(0);
