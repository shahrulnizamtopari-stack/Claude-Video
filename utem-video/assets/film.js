const {DUR,S,WIPES,K,SHOTS,CAPS,HOT,CONT}=STORY, P="assets/photos/", q=new URLSearchParams(location.search);
const cam=document.getElementById("cam"), $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const tl=gsap.timeline({paused:true,defaults:{ease:"power3.out"}});
// every element waits in its start state: the first fromTo on a property also sets that start value before the timeline runs
const seen=new Map(), rawFromTo=tl.fromTo.bind(tl);
tl.fromTo=(t,a,b,at)=>{ if(b.immediateRender===false) gsap.utils.toArray(t.nodeType||typeof t=="string"||Array.isArray(t)?t:[]).forEach(e=>{const k=seen.get(e)||seen.set(e,new Set()).get(e),v={};for(const p in a)if(!k.has(p)){v[p]=a[p];k.add(p);}if(Object.keys(v).length)gsap.set(e,{...v,...(b.transformOrigin?{transformOrigin:b.transformOrigin}:{})});}); return rawFromTo(t,a,b,at); };
const el=(h,p)=>{const d=document.createElement("div");d.innerHTML=h.trim();const e=d.firstChild;p.appendChild(e);return e;};
if(q.get("scale"))$("#root").style.transform=`scale(${q.get("scale")})`;
const ILL="Ilustrasi 3D, bukan lokasi atau orang sebenar";
const shots=SHOTS.map((s,i)=>{
  const a=S[i],b=S[i+1]??DUR;
  const e=el(`<div class="shot" id="s${i}"><div class="pic ${["","dim","half"][s.dim||0]}"><canvas class="bg" width="1080" height="1420" style="inset:0"></canvas></div><div class="hero"></div><div class="scrim"></div><div class="txt"><div class="tag">${s.tag.replace("/","&nbsp;/&nbsp;")}</div><div class="hl"><span>${s.h[0]}</span></div><div class="hl h2"><span>${s.h[1]}</span></div></div><div class="rule"></div><div class="cr">${s.note||s.src?`${s.note?"Nota":"Sumber"}&nbsp; /&nbsp; ${s.note||s.src}`:ILL}</div></div>`,cam);
  const IN=WIPES.includes(a)?a-.17:a, OUT=WIPES.includes(b)?b+.24:b; if(i)tl.set(e,{visibility:"visible"},IN);else e.style.visibility="visible"; if(i<SHOTS.length-1)tl.set(e,{visibility:"hidden"},OUT);
  tl.fromTo($(".bg",e),{scale:s.dim?1.06:1.0},{scale:s.dim?1.15:1.04,duration:b-a+.05,ease:"none",immediateRender:false},a);
  const H=$$(".hl span",e),T=$(".tag",e),R=$(".rule",e);
  if(i>0){ if(CONT.includes(i)){tl.fromTo(H[0],{yPercent:100},{yPercent:0,duration:.38,ease:"power4.out",immediateRender:false},a+.04);tl.fromTo(H[1],{yPercent:100},{yPercent:0,duration:.42,ease:"power4.out",immediateRender:false},({3:K.negatif-.06,14:K.bantuan+.08})[i]??a+.12);}else{
    tl.fromTo(T,{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:.3,immediateRender:false},a+.02);
    tl.fromTo(H[0],{yPercent:100},{yPercent:0,duration:.38,ease:"power4.out",immediateRender:false},a+.04);
    tl.fromTo(H[1],{yPercent:100},{yPercent:0,duration:.42,ease:"power4.out",immediateRender:false},({3:K.negatif-.06,14:K.bantuan+.08})[i]??a+.12);
    tl.fromTo(R,{scaleX:0},{scaleX:1,duration:.7,immediateRender:false},a+.1);}
  } else tl.fromTo(e.querySelector(".txt"),{scale:1.025,transformOrigin:"0 50%"},{scale:1,duration:.5},0);
  return {s,cv:$("canvas",e),e,pic:$(".pic",e),hero:$(".hero",e),a,b};
});
// fit long headlines to 900 px
document.fonts.ready.then(()=>{ $$(".hl span").forEach(s=>{const r=document.createRange();r.selectNodeContents(s);s.style.display="inline-block";const w=s.offsetWidth;s.style.display="block";if(w>930)s.style.fontSize=172*930/w+"px";});
  $$(".cap").forEach(c=>{c.style.width="auto";const w=c.offsetWidth;c.style.width="1080px";if(w>940)c.style.fontSize=52*940/w+"px";}); document.body.dataset.ready=1; });
// ---------- parts
function cal(p,x,y,m,d,s=1){const c=el(`<div class="cal" style="left:${x}px;top:${y}px"><div class="pg base"><h4>${m}</h4><p>${d}</p></div><i class="ring" style="left:90px"></i><i class="ring" style="left:290px"></i></div>`,p);gsap.set(c,{scale:s});return c;}
const from=(e,v,t,at,ease="power3.out")=>tl.fromTo(e,v[0],{...v[1],duration:t,ease,immediateRender:false},at);
const slam=(e,at,rot=-8)=>{tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,scale:2.6,rotation:rot-6},{opacity:1,scale:1,rotation:rot,duration:.17,ease:"power4.in",immediateRender:false},at-.17);};
const pop=(e,at,d=.45)=>{tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,scale:.5},{opacity:1,scale:1,duration:d,ease:"back.out(1.9)",immediateRender:false},at);};
const shakes=[],bursts=[];
const shake=(t,g=1)=>shakes.push([t,g]), burst=(t,x,y,n=60,g=1)=>bursts.push([t,x,y,n,g]);
let H=i=>shots[i].hero, A=i=>shots[i].a, D=i=>shots[i].b-shots[i].a;

const big=(e,t,s=1.12)=>tl.to(e,{scale:s,duration:.1,ease:"power3.out"},t).to(e,{scale:1,duration:.4},t+.1);
// background clips: one jpeg per film frame, loaded when needed (never all at once)
const IMG=new Map();
const frameOf=(q,t)=>{const [n,N,f0=1]=q.s.vid,lead=WIPES.includes(q.a)?.17:0,f=N==1?f0:Math.max(1,Math.min(N,f0+Math.floor((t-q.a+lead)*30+.01)));return `assets/clip/${n}/${String(f).padStart(4,"0")}.jpg`;};
const live=t=>shots.filter(q=>t>=q.a-.18&&t<q.b+.25);
window.__prep=async t=>{const need=live(t).map(q=>frameOf(q,t));for(const k of IMG.keys())if(!need.includes(k)&&IMG.size>6)IMG.delete(k);await Promise.all(need.map(async u=>{if(IMG.has(u))return;const m=new Image();m.src=u;await m.decode();IMG.set(u,m);}));};
const vdraw=t=>live(t).forEach(q=>{const u=frameOf(q,t),m=IMG.get(u);if(m&&q.cur!=u){q.cv.getContext("2d").drawImage(m,0,0);q.cur=u;}});

// ---------- props, one block per shot
const cups=(h,i)=>[0,1,2].map(n=>el(`<div class="abs cup" style="left:${100+n*305}px;top:395px"><svg width="270" height="400" viewBox="0 0 270 400"><defs><linearGradient id="g${i}${n}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset=".25" stop-color="#fff" stop-opacity=".12"/><stop offset=".8" stop-color="#fff" stop-opacity=".1"/><stop offset="1" stop-color="#fff" stop-opacity=".45"/></linearGradient></defs><path d="M38 92 L58 372 Q60 392 82 392 H188 Q210 392 212 372 L232 92Z" fill="rgba(12,26,40,.72)"/><path d="M46 200 L58 372 Q60 392 82 392 H188 Q210 392 212 372 L224 200Z" fill="#ffc533" opacity=".9"/><ellipse cx="135" cy="200" rx="89" ry="13" fill="#ffe28f"/><path d="M38 92 L58 372 Q60 392 82 392 H188 Q210 392 212 372 L232 92Z" fill="url(#g${i}${n})" stroke="#dfe8ef" stroke-width="4"/><rect x="18" y="34" width="234" height="62" rx="14" fill="#f1f5f8"/>${[...Array(13)].map((_,k)=>`<rect x="${34+k*16.4}" y="40" width="4" height="50" fill="#b9c4cd"/>`).join("")}<rect x="62" y="246" width="146" height="96" rx="8" fill="#fff"/><text x="135" y="316" font-family="Barlow" font-weight="700" font-size="76" text-anchor="middle" fill="#0b1016">${n+1}</text></svg></div>`,h));
const phone=(h)=>el(`<div class="abs p3 ph1" style="left:315px;top:262px;width:450px;height:650px;border-radius:56px;background:#0a0f16;border:7px solid #39434e;box-shadow:0 50px 110px rgba(0,0,0,.75),0 0 90px rgba(255,69,48,.35);overflow:hidden;text-align:center"><div class="abs" style="inset:0;background:radial-gradient(420px 420px at 50% 34%,#41201e,#0a0f16 75%)"></div><div style="position:relative;margin-top:54px;font:700 27px/1 Mont;color:#c5d0da;letter-spacing:1px">PANGGILAN MASUK</div><div style="position:relative;margin-top:12px;font:700 46px/1 Barlow">BALAI POLIS</div><div class="av" style="position:relative;margin:38px auto 0;width:210px;height:210px;border-radius:50%;background:#f1f5f8;color:#0b1016;font:700 170px/205px Barlow">?</div><div class="who" style="position:relative;margin-top:26px;font:700 58px/62px Barlow;color:#ffc533;white-space:nowrap">SIAPA?</div><div class="abs" style="left:62px;bottom:46px;width:92px;height:92px;border-radius:50%;background:#ff4530"></div><div class="abs" style="right:62px;bottom:46px;width:92px;height:92px;border-radius:50%;background:#2fbf63"></div><svg class="abs" style="left:82px;bottom:66px" width="52" height="52" viewBox="0 0 24 24"><path transform="rotate(135 12 12)" fill="#fff" d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.58 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg><svg class="abs" style="right:82px;bottom:66px" width="52" height="52" viewBox="0 0 24 24"><path fill="#fff" d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.58 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></div>`,h);
const rings=(h,t0,t1)=>{const g=el(`<svg class="abs" style="left:0;top:0" width="1080" height="920">${[0,1,2].map(()=>`<circle cx="540" cy="587" r="300" fill="none" stroke="#ff4530" stroke-width="7" opacity="0"/>`).join("")}</svg>`,h);const c=$$("circle",g);for(let t=t0,i=0;t<t1;t+=.34,i++)tl.fromTo(c[i%3],{attr:{r:230},opacity:.85},{attr:{r:620},opacity:0,duration:.95,ease:"power1.out",immediateRender:false},t);return g;};
const buzz=(e,t0,t1)=>{for(let t=t0;t<t1-.3;t+=.68)tl.to(e,{keyframes:[{rotation:3.2},{rotation:-3.2},{rotation:2.6},{rotation:-2.6},{rotation:1.5},{rotation:0}],duration:.36,ease:"none"},t);};
const qcard=(h,c,who,body,y=300)=>el(`<div class="abs p3 qc" style="left:75px;top:${y}px;width:930px;background:#f6f8fa;color:#0b1016;border-left:18px solid ${c};padding:36px 42px 42px;box-shadow:0 50px 110px rgba(0,0,0,.65)"><div style="font:800 30px/1.2 Mont;color:#5a6672;letter-spacing:.5px">${who}</div><div style="font:700 84px/90px Barlow;margin-top:18px">${body}</div></div>`,h);
const hi=(c,t)=>$$("mark",c).forEach((m,i)=>tl.fromTo(m,{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:.45,ease:"power2.inOut",immediateRender:false},t[i]));
const fly=(e,at,d=.55,s=1)=>{from(e,[{y:620,rotationY:30*s,rotationZ:-5*s,opacity:0},{y:0,rotationY:-7*s,rotationZ:0,opacity:1}],d,at);tl.to(e,{rotationY:5*s,duration:4,ease:"sine.inOut"},at+d);};

{ // 0 the gathering; full name of the university
  const p=el(`<div class="pill" style="left:75px;top:262px;font-size:31px">Universiti Teknikal Malaysia Melaka</div>`,H(0)); tl.fromTo(p,{x:0},{x:0,duration:.1},0); big(p,1.1,1.07); shake(2.76,.5);
}
{ // 1 patrol cars
  const p=el(`<div class="pill" style="left:75px;top:262px;font-size:31px;background:#ff4530;border-color:#ff4530">MALAM ITU JUGA</div>`,H(1)); pop(p,3.5,.35); shake(3.42,1.5); burst(3.42,540,560,60,1.2); shake(4.5,.8);
}
{ // 2 three sample cups
  const c=cups(H(2),2); c.forEach((e,i)=>{tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,y:-520,rotation:i?12:-12},{opacity:1,y:0,rotation:0,duration:.3,ease:"power3.in",immediateRender:false},K.tiga+.02+i*.2);tl.to(e,{scaleY:.93,transformOrigin:"50% 100%",duration:.06},K.tiga+.32+i*.2).to(e,{scaleY:1,duration:.3,ease:"elastic.out(1,.4)"},K.tiga+.38+i*.2);shake(K.tiga+.32+i*.2,.45);});
}
{ // 3 same cups, stamped one by one
  const c=cups(H(3),3); c.forEach((e,i)=>{const t=[8.86,9.3,K.negatif+.04][i],s=el(`<div class="stamp" style="left:${86+i*305}px;top:${560+(i%2)*26}px;font-size:80px;border-width:9px;padding:4px 18px 10px;color:#1fae5a;border-color:#1fae5a;background:rgba(255,255,255,.95)">NEGATIF</div>`,H(3));slam(s,t,[-8,6,-7][i]);shake(t,.7+.3*i);burst(t,235+i*305,620,26+i*14,.7+i*.15);});
}
{ // 4 who called?
  const g=rings(H(4),A(4)+.15,12.6),p=phone(H(4)); from(p,[{y:700,rotationX:40},{y:0,rotationX:0}],.45,A(4)); buzz(p,A(4)+.5,12.6); big($(".av",p),K.siapa,1.25); shake(12.2,1); burst(12.2,540,560,60);
}
{ // 5 pages fly backwards, 31 to 17
  const c=cal(H(5),340,345,"DISEMBER","17",1.12); from(c,[{rotationY:70,scale:.7},{rotationY:0,scale:1.12}],.35,A(5));
  for(let d=18;d<=31;d++){const i=31-d,p=el(`<div class="pg" style="z-index:${40-i};box-shadow:0 5px 14px rgba(0,0,0,.14)"><h4>DISEMBER</h4><p>${d}</p></div>`,c);gsap.set(p,{z:20-i});const t=12.95+i*.063;tl.fromTo(p,{rotationX:0,y:0,rotationZ:0},{rotationX:-95,y:150,rotationZ:i%2?10:-10,duration:.24,ease:"power2.in",immediateRender:false},t);tl.set(p,{opacity:0},t+.235);}
  tl.to(c,{scale:1.36,duration:.1,ease:"power3.out"},14.02).to(c,{scale:1.18,duration:.5},14.12); shake(14.04,1.1); burst(14.04,540,570,60);
}
{ // 6 six staff passes; five academic
  const g=[...Array(6)].map((_,i)=>{const x=95+(i%3)*305,y=275+Math.floor(i/3)*322,ac=i<5,e=el(`<div class="abs p3" style="left:${x}px;top:${y}px;width:280px;height:296px;border-radius:20px;background:linear-gradient(170deg,#fff,#dfe6ec);box-shadow:0 26px 50px rgba(0,0,0,.55);overflow:hidden;transform-origin:50% 0"><div style="height:56px;background:#1d4f8f;color:#fff;text-align:center;font:700 34px/54px Barlow">KAD STAF</div><svg style="display:block;margin:10px auto 0" width="140" height="140" viewBox="0 0 140 140"><circle cx="70" cy="48" r="31" fill="#8c98a4"/><path d="M12 140c0-36 26-54 58-54s58 18 58 54z" fill="#8c98a4"/></svg><div class="ft2" style="position:absolute;left:0;right:0;bottom:0;text-align:center;font:700 40px/66px Barlow;background:#c9d2da;color:#0b1016">${ac?"AKADEMIK":"PENTADBIRAN"}</div></div>`,H(6));
    tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,y:-420,rotation:i%2?16:-16},{opacity:1,y:0,rotation:0,duration:.34,ease:"back.out(1.5)",immediateRender:false},14.84+i*.11);
    tl.fromTo($("svg",e),{opacity:1},{opacity:.35,duration:.15,immediateRender:false},K.buang+.12);
    if(ac)tl.to($(".ft2",e),{backgroundColor:"#ffc533",duration:.12},K.lima+.05+i*.13).to(e,{scale:1.05,duration:.1},K.lima+.05+i*.13).to(e,{scale:1,duration:.25},K.lima+.15+i*.13); else tl.to(e,{opacity:.42,duration:.3},K.lima+.5);return e;});
  const s=el(`<div class="stamp" style="left:540px;top:500px;font-size:128px;background:rgba(255,255,255,.95)">DIBUANG KERJA</div>`,H(6)); gsap.set(s,{xPercent:-50});slam(s,K.buang+.1,-7); shake(K.buang+.1,1.5); burst(K.buang+.1,540,580,70,1.1); tl.to(s,{opacity:0,scale:.8,duration:.2},K.lima-.08);
  const n=el(`<div class="abs" style="left:400px;top:470px;width:280px;height:230px;border-radius:30px;background:rgba(3,10,18,.92);border:7px solid #ffc533;text-align:center;font:700 176px/158px Barlow;color:#ffc533">5<div style="font:700 29px/34px Mont;color:#f1f5f8">AKADEMIK</div></div>`,H(6)); pop(n,17.25,.4); burst(17.3,540,585,30,.8);
}
{ // 7 the university's list of offences
  const c=el(`<div class="abs p3" style="left:120px;top:275px;width:840px;height:600px;background:linear-gradient(180deg,#fff,#e6ecf0);color:#0b1016;padding:44px 52px;box-shadow:0 50px 110px rgba(0,0,0,.65)"><div style="font:800 28px/1 Mont;color:#5a6672">KATA UNIVERSITI</div><div style="font:700 74px/84px Barlow;border-bottom:5px solid #0b1016;padding-bottom:12px">ANTARA KESALAHAN</div>${["PONTENG KERJA","MENGUGUT","CEROBOH SISTEM"].map((x,i)=>`<div class="rw" style="display:flex;align-items:center;gap:28px;margin-top:26px;font:700 82px/88px Barlow"><b style="width:74px;height:74px;border-radius:14px;background:#ff4530;color:#fff;text-align:center;font:700 62px/70px Barlow">${i+1}</b>${x}</div>`).join("")}</div>`,H(7)); fly(c,A(7),.6);
  $$(".rw",c).forEach((r,i)=>{const t=[K.ponteng,K.ugut,22.74][i];const g=el(`<div style="position:absolute;left:52px;top:${212+i*114}px;width:${[560,430,620][i]}px;height:74px;border-radius:14px;background:#cfd7de"></div>`,c);c.insertBefore(g,c.firstChild);tl.fromTo(g,{opacity:.75},{opacity:.35,duration:.4,yoyo:true,repeat:3,ease:"sine.inOut",immediateRender:false},A(7)+.6);tl.set(g,{opacity:0},t);tl.set(r,{opacity:0},0);tl.fromTo(r,{opacity:0,x:-90},{opacity:1,x:0,duration:.22,ease:"back.out(1.8)",immediateRender:false},t);shake(t+.08,.6);});
}
{ // 8 marks changed on a screen
  const c=el(`<div class="abs p3" style="left:110px;top:285px;width:860px;height:580px;border-radius:24px;background:#071019;border:5px solid #2b3946;box-shadow:0 50px 110px rgba(0,0,0,.7),0 0 120px rgba(255,69,48,.25);overflow:hidden"><div style="height:72px;background:#16222e;font:700 27px/72px Mont;padding-left:34px;color:#9fb0bf">SISTEM MARKAH<i style="position:absolute;right:30px;font-style:normal;color:#ff4530">DAKWAAN: DICEROBOH</i></div>${["PELAJAR 01","PELAJAR 02","PELAJAR 03"].map((n,i)=>`<div style="display:flex;justify-content:space-between;align-items:center;padding:0 60px 0 40px;height:168px;border-top:2px solid #1b2936;font:700 76px/1 Barlow">${n}<b class="gr" style="font-size:136px;color:${i==1?"#ff4530":"#c5d0da"}">${["B","D","C"][i]}</b></div>`).join("")}<div class="sel" style="position:absolute;left:12px;right:12px;top:248px;height:158px;border:6px solid #ff4530;border-radius:14px"></div></div>`,H(8)); from(c,[{scale:.8,rotationX:24,opacity:0},{scale:1,rotationX:5,opacity:1}],.35,A(8)); tl.to(c,{scale:1.06,duration:2,ease:"none"},A(8)+.4);
  const g=$$(".gr",c)[1]; pop($(".sel",c),K.ceroboh+.1,.3); [..."CBXFAB"].forEach((l,i)=>tl.set(g,{textContent:l},24.0+i*.06)); tl.set(g,{textContent:"A",color:"#ffc533"},K.ubah); tl.fromTo(g,{scale:1},{scale:1.5,duration:.1,immediateRender:false},K.ubah).to(g,{scale:1,duration:.4,ease:"back.out(2)"},K.ubah+.1); shake(K.ubah+.04,1.1); burst(K.ubah+.04,880,610,46);
}
{ // 9 five appeal letters
  const L=[...Array(5)].map((_,i)=>{const e=el(`<div class="abs" style="left:325px;top:300px;width:430px;height:560px;background:linear-gradient(180deg,#fff,#e6ecf0);color:#0b1016;padding:36px 38px;box-shadow:0 20px 50px rgba(0,0,0,.45);transform-origin:50% 130%"><div style="font:700 66px/64px Barlow">SURAT<br>RAYUAN</div>${[90,80,92,70,86,60].map(w=>`<div style="height:12px;margin-top:26px;width:${w}%;background:#aeb9c2;border-radius:6px"></div>`).join("")}<b style="position:absolute;right:34px;bottom:26px;font:700 74px/1 Barlow;color:#ff4530">${i+1}</b></div>`,H(9)),t=25.24+i*.14,r=(i-2)*13; tl.set(e,{opacity:0},0);tl.fromTo(e,{opacity:0,y:600,rotation:0},{opacity:1,y:Math.abs(i-2)*16,rotation:r,duration:.42,ease:"back.out(1.3)",immediateRender:false},t);return e;});
  const s=el(`<div class="stamp" style="left:330px;top:470px;font-size:130px;background:rgba(255,255,255,.95)">DINAFIKAN</div>`,H(9)); gsap.set(s,{left:540,xPercent:-50}); slam(s,K.nafi+.14,-7); shake(K.nafi+.14,1.3); burst(K.nafi+.14,540,560,56);
  tl.to(s,{opacity:0,scale:1.4,duration:.18},28.3); L.forEach((e,i)=>tl.to(e,{rotation:0,y:0,x:0,duration:.22,ease:"power3.in"},28.38)); const f=el(`<div class="stamp" style="left:250px;top:620px;font-size:104px;color:#0b1016;border-color:#ffc533;background:#ffc533">RAYUAN DIFAILKAN</div>`,H(9)); gsap.set(f,{left:540,xPercent:-50}); slam(f,K.rayuan+.06,-5); shake(K.rayuan+.06,1.1); burst(K.rayuan+.06,540,690,50);
}
{ // 10 gathering from above
  const p=el(`<div class="pill" style="left:75px;top:262px;font-size:31px">31 DISEMBER 2026</div>`,H(10)); pop(p,29.55,.35); shake(31.98,.6); shake(32.52,1);
}
{ // 11 clock runs to nine
  const c=el(`<svg class="abs" style="left:735px;top:270px;overflow:visible" width="270" height="270" viewBox="-210 -210 420 420"><circle r="200" fill="rgba(3,10,18,.9)" stroke="#f1f5f8" stroke-width="14"/>${[...Array(12)].map((_,i)=>`<circle cx="${Math.sin(i*Math.PI/6)*160}" cy="${-Math.cos(i*Math.PI/6)*160}" r="${i%3?8:14}" fill="#ffc533"/>`).join("")}<g class="hh"><line y1="16" y2="-95" stroke="#f1f5f8" stroke-width="20" stroke-linecap="round"/></g><g class="mh"><line y1="22" y2="-140" stroke="#ff4530" stroke-width="13" stroke-linecap="round"/></g><circle r="17" fill="#ffc533"/></svg>`,H(11)); pop(c,33.08,.35);
  const o={h:5};tl.fromTo(o,{h:5},{h:9,duration:.85,ease:"power2.inOut",immediateRender:false,onUpdate(){$(".hh",c).setAttribute("transform",`rotate(${o.h*30})`);$(".mh",c).setAttribute("transform",`rotate(${o.h*360})`);}},33.1); big(c,33.98,1.16); shake(33.98,.9); shake(K.polis+.05,1.2); shake(35.3,.7);
}
{ // 12 version 1
  const c=qcard(H(12),"#ff4530","LIGA MAHASISWA MALAYSIA KATA",`Yang diperiksa ialah <mark>penganjur himpunan</mark>`,370); fly(c,A(12)); hi(c,[K.anjur]); shake(K.anjur+.3,.9); burst(39.5,540,640,34);
}
{ // 13 version 2
  const c=qcard(H(13),"#1d6fd8","UTeM KATA",`<mark>Tiada kaitan</mark> dengan himpunan`,275); fly(c,A(13),.5,-1); hi(c,[K.tiada]); shake(K.tiada+.1,.9);
  const d=el(`<div class="abs p3" style="left:75px;top:650px;width:930px;background:rgba(3,10,18,.93);border:5px solid #ffc533;padding:28px 40px 34px;box-shadow:0 40px 90px rgba(0,0,0,.6)"><div style="font:700 28px/1 Mont;color:#c5d0da">SUSULAN</div><div style="font:700 76px/82px Barlow;color:#ffc533;margin-top:10px">Laporan pelajar lain, dakwaan dadah</div></div>`,H(13)); d.lastChild.style.cssText+=";font-size:60px;white-space:nowrap"; from(d,[{y:420,opacity:0,rotationX:-40},{y:0,opacity:1,rotationX:0}],.45,K.susulan-.1); shake(K.susulan+.25,.6);
}
{ // 14 the phone again: the caller is named
  const g=rings(H(14),A(14)+.2,K.bantuan-.1),p=phone(H(14)); from(p,[{y:700,rotationY:60},{y:0,rotationY:0}],.5,A(14)); buzz(p,A(14)+.6,K.bantuan-.1); big($(".av",p),K.hubungi,1.2);
  const r=el(`<div class="abs p3" style="left:110px;top:430px;width:860px;height:300px;background:#ffc533;color:#0b1016;border-radius:30px;text-align:center;box-shadow:0 0 140px rgba(255,197,51,.6),0 40px 90px rgba(0,0,0,.6)"><div style="font:800 34px/1 Mont;margin-top:42px">YANG HUBUNGI BALAI</div><div style="font:700 176px/180px Barlow;white-space:nowrap">POLIS BANTUAN</div></div>`,H(14)); gsap.set(r.lastChild,{fontSize:146}); slam(r,K.bantuan+.12,0); tl.to(r,{scale:1.06,duration:1.4,ease:"sine.out"},K.bantuan+.2);
  tl.to(p,{scale:.86,filter:"brightness(.35)",duration:.2},K.bantuan); shake(K.bantuan+.12,2.3); burst(K.bantuan+.12,540,585,150,1.6); tl.set("#flash",{opacity:.4},K.bantuan+.11).to("#flash",{opacity:0,duration:.3,ease:"power2.out"},K.bantuan+.14);
}
const flow=h=>{const e=el(`<div class="abs" style="inset:0">${[["PELAJAR",75,"#f1f5f8"],["POLIS BANTUAN",400,"#ffc533"],["BALAI POLIS",725,"#ff4530"]].map(([t,x,c],i)=>`<div class="abs nd" style="left:${x}px;top:430px;width:280px;height:280px;border-radius:34px;background:rgba(3,10,18,.92);border:8px solid ${c};text-align:center"><svg style="margin-top:34px" width="120" height="120" viewBox="0 0 120 120"><circle cx="60" cy="42" r="26" fill="${c}"/><path d="M12 120c0-32 20-46 48-46s48 14 48 46z" fill="${c}"/>${i?`<path d="M30 26h60l-6-15H36z" fill="#0c1a30" stroke="${c}" stroke-width="4"/>`:""}</svg><div style="font:700 ${i==1?45:52}px/60px Barlow;margin-top:14px">${t}</div></div>`).join("")}<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="920"><path class="a1" d="M215 405 C235 300 500 300 528 396" fill="none" stroke="#f1f5f8" stroke-width="10" stroke-dasharray="22 16"/><path class="a1" d="M505 372 L530 406 L552 368" fill="none" stroke="#f1f5f8" stroke-width="10"/><path class="a2" d="M552 735 C580 840 840 840 862 744" fill="none" stroke="#ffc533" stroke-width="10"/><path class="a2" d="M838 772 L864 734 L888 768" fill="none" stroke="#ffc533" stroke-width="10"/></svg><div class="lbl m1" style="left:250px;width:250px;text-align:center;top:256px;font-size:38px">MUNGKIN?</div><div class="lbl m2" style="left:560px;width:310px;text-align:center;top:846px;color:#ffc533;font-size:30px">KATA KETUA POLIS</div></div>`,h);return e;};
{ // 15 how both can be true
  const e=flow(H(15)); $$(".nd",e).forEach((n,i)=>pop(n,A(15)+.08+i*.12,.4)); const on=(s,t)=>$$(s,e).forEach(x=>from(x,[{opacity:0},{opacity:1}],.25,t)); on(".a2",K.betul-.1);on(".m2",K.betul);on(".a1",K.lapor);on(".m1",51.5); $$(".nd",e).forEach((n,i)=>i<2&&big(n,[K.lapor,52.92][i],1.1)); shake(K.betul,.5); shake(K.lapor,.5);
}
{ // 16 the first step is still unexplained
  const e=flow(H(16)); const q=el(`<div class="abs" style="left:288px;top:205px;width:170px;height:170px;border-radius:50%;background:#ff4530;text-align:center;font:700 150px/160px Barlow;box-shadow:0 0 90px rgba(255,69,48,.8)">?</div>`,H(16)); gsap.set(q,{top:236}); tl.set($(".m1",e),{opacity:0},A(16)+.01); slam(q,K.belum+.08,-6); shake(K.belum+.08,1.1); burst(K.belum+.08,373,320,44); tl.to($$(".a2,.m2,.nd:nth-child(3)",e),{opacity:.4,duration:.25},K.belum);
}
{ // 17 revenge? unproven
  const c=el(`<div class="abs p3" style="left:110px;top:330px;width:860px;height:470px;background:linear-gradient(180deg,#fff,#e3e9ee);color:#0b1016;text-align:center;box-shadow:0 50px 110px rgba(0,0,0,.7)"><div style="font:800 32px/1 Mont;color:#5a6672;margin-top:54px">DAKWAAN</div><div style="font:700 190px/200px Barlow;white-space:nowrap">BALAS DENDAM</div></div>`,H(17)); gsap.set(c.lastChild,{fontSize:142}); fly(c,A(17),.5); big(c.lastChild,K.dendam,1.1);
  const s=el(`<div class="stamp" style="left:540px;top:600px;font-size:128px;background:#fff">BELUM TERBUKTI</div>`,H(17)); gsap.set(s,{xPercent:-50});slam(s,K.terbukti+.12,-7); shake(K.terbukti+.12,1.8); burst(K.terbukti+.12,540,680,80,1.2);
}
{ // 18 the door and the open question
  const rows=[["UJIAN","SELESAI","#1fae5a",K.ujian+.56],["SOALAN","BELUM","#ff4530",K.soalan+.56]].map(([a,b,c,t],i)=>{const r=el(`<div class="abs" style="left:75px;top:${290+i*130}px;width:620px;height:110px;background:rgba(3,10,18,.9);border-left:14px solid ${c};font:700 74px/106px Barlow;padding-left:30px">${a}<b style="position:absolute;right:26px;color:${c}">${b}</b></div>`,H(18));from(r,[{x:-800},{x:0}],.35,[K.ujian,K.soalan][i]+.05);tl.set($("b",r),{opacity:0},0);tl.fromTo($("b",r),{opacity:0,scale:2},{opacity:1,scale:1,duration:.16,immediateRender:false},t);shake(t+.12,.7);return r;});
  const q=el(`<div class="abs" style="left:640px;top:330px;width:400px;height:560px;text-align:center;font:700 620px/540px Barlow;color:#ffc533;text-shadow:0 0 110px rgba(255,197,51,.75)">?</div>`,H(18)); slam(q,K.asas+.1,6); shake(K.asas+.1,1.4); burst(K.asas+.1,840,600,60,1.1); tl.to(q,{rotation:-4,duration:1,ease:"sine.inOut"},K.asas+.15);
}
{ // 19+20 the vote
  const mk=h=>[["A","PENJELASAN","UTeM dah jelaskan","DAH CUKUP","#ff4530",75],["B","SIASATAN","Biar pihak bebas siasat","MASIH PERLU","#ffc533",555]].map(([L,t1,t2,t3,c,x])=>el(`<div class="abs p3" style="left:${x}px;top:285px;width:450px;height:580px;background:rgba(5,14,24,.88);border:6px solid ${c};border-radius:26px;text-align:center"><div style="font:700 290px/300px Barlow;color:${c}">${L}</div><div style="font:700 80px/84px Barlow">${t1}</div><div style="font:600 27px/50px Mont;color:#c5d0da">${t2}</div><div style="display:inline-block;margin-top:12px;background:${c};color:${L=="A"?"#fff":"#0b1016"};font:700 50px/72px Barlow;padding:0 28px">${t3}</div></div>`,h));
  const [a,b]=mk(H(19)); from(a,[{y:760,rotationY:30,opacity:0},{y:0,rotationY:0,opacity:1}],.55,A(19)+.05); from(b,[{y:760,rotationY:-30,opacity:0},{y:0,rotationY:0,opacity:1}],.55,A(19)+.16);
  const on=(e,o,c,t)=>{tl.to(e,{scale:1.05,boxShadow:`0 0 90px ${c}`,opacity:1,duration:.25},t);tl.to(o,{scale:.94,opacity:.38,boxShadow:"0 0 0px rgba(0,0,0,0)",duration:.3},t);};
  on(a,b,"#ff4530cc",K.a+.1); shake(K.a+.1,.8);
  const [c,d]=mk(H(20)); tl.set(c,{scale:1.05,boxShadow:"0 0 90px #ff4530cc"},A(20)).set(d,{scale:.94,opacity:.38},A(20)); on(d,c,"#ffc533cc",K.b+.03); shake(K.b+.06,.8);
  tl.to([c,d],{scale:1,opacity:1,boxShadow:"0 0 50px rgba(255,255,255,.22)",duration:.3},K.end-.1);
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 78px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7)">KOMEN A ATAU B</div>`,shots[20].e); pop(p,K.end+.02,.35); gsap.set(p,{zIndex:5}); burst(K.end+.15,540,1498,50);
  tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:5,ease:"sine.inOut"},K.end+.4);
}
// ---------- header, wipes, cut accents
tl.fromTo("#bar b",{scaleX:0.012},{scaleX:1,duration:DUR-1.2,ease:"none"},0);
WIPES.forEach(t=>{tl.set("#slash",{visibility:"visible"},t-.17).fromTo("#slash",{x:-620},{x:1180,duration:.4,ease:"power1.inOut",immediateRender:false},t-.17).set("#slash",{visibility:"hidden"},t+.24);});
S.slice(1).forEach((t,i)=>{ if(!WIPES.includes(t)&&!CONT.includes(i+1)) tl.fromTo(shots[i+1].pic,{scale:1.16,filter:"brightness(1.7) blur(7px)"},{scale:1,filter:"brightness(1) blur(0px)",duration:.32,immediateRender:false},t); });
// ---------- captions
const caps=$("#caps"), hot=new Set(HOT);
CAPS.forEach(([a,b],i)=>{const e=el(`<div class="cap">${WORDS.slice(a,b+1).map((w,k)=>`<u${w[2][0]=="-"?' class="jn"':""}>${w[2]}</u>`).join("")}</div>`,caps);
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
window.__renderAt=t=>{tl.seek(Math.max(.0001,Math.min(t,DUR-.001)),false);fx(t);vdraw(t);const w=WIPES.findIndex(c=>t>=c-.17&&t<c+.24),X=+gsap.getProperty("#slash","x");shots.forEach((q,i)=>{const c=w>=0&&q.a==WIPES[w]?`polygon(0 -60px,${X+415}px -60px,${X+85}px 1980px,0 1980px)`:"none";if(q.e.style.clipPath!=c)q.e.style.clipPath=c;});const[x,y,z]=sh(t);cam.style.transform=`translate(${x}px,${y}px) scale(${1+z})`;};
if(q.get("layer")=="plate")caps.style.display="none";
if(q.get("layer")=="caps"){$("#plate").style.display=$("#fx").style.display=$("#hdr").style.display=$("#slash").style.display=$("#flash").style.display="none";$("#root").style.background="transparent";document.documentElement.style.background=document.body.style.background="transparent";}
window.__timelines=window.__timelines||{};window.__timelines.main=tl;tl.eventCallback("onUpdate",()=>{});__prep(0).then(()=>__renderAt(0));
