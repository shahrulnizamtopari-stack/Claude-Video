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
const sweep=(c,times)=>$$("u",c).forEach((u,i)=>tl.fromTo(u,{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:.7,ease:"power1.inOut",immediateRender:false},times[i]));
const CUT=(f,x,y,w,h,pos)=>`<div class="ph" style="background:url(${P+f}) ${pos}/cover no-repeat #16222f"></div>`;
{ // 0 hook: the man in question, colour drains on "hilang"
  const z=cut(shots[0].pic,"zahid-cut.png",150,228,770,925); $(".bg",shots[0].e).style.filter="brightness(.34) sepia(1) hue-rotate(-50deg) saturate(3.6)";
  tl.fromTo(z,{scale:1.0,x:-14},{scale:1.1,x:14,duration:D(0),ease:"none",transformOrigin:"50% 60%"},0);
  tl.fromTo(z,{filter:"grayscale(0) contrast(1.06) brightness(.95) drop-shadow(0 0 60px rgba(0,0,0,.55))"},{filter:"grayscale(1) contrast(1.2) brightness(.72) drop-shadow(0 0 60px rgba(0,0,0,.55))",duration:.3,immediateRender:false},K.hilang); shake(K.hilang+.05,1.2); tl.set("#flash",{opacity:.4},K.hilang).to("#flash",{opacity:0,duration:.25},K.hilang+.03);
  const m=el(`<div class="abs" style="left:775px;top:250px;width:300px;text-align:center;font:700 430px/430px Barlow;color:var(--yel);text-shadow:0 14px 50px rgba(0,0,0,.7)">?</div>`,H(0)); slam(m,K.umno+.08,8); shake(K.umno+.08,1.1); burst(K.umno+.08,920,480,46);
}
{ // 1 calendar runs back from 30 to 21
  const c=cal(H(1),340,335,"DISEMBER","30",1.15); from(c,[{y:160,opacity:0},{y:0,opacity:1}],.2,A(1));
  const o={v:30}; tl.fromTo(o,{v:30},{v:21,duration:.62,ease:"power1.inOut",immediateRender:false,onUpdate(){$("p",c).textContent=Math.round(o.v)}},A(1)+.12);
  tl.fromTo($(".pg",c),{rotationX:0},{rotationX:-13,duration:.07,yoyo:true,repeat:7,ease:"none",immediateRender:false},A(1)+.14); tl.to(c,{scale:1.36,duration:.1},A(1)+.78).to(c,{scale:1.22,duration:.35},A(1)+.88); shake(A(1)+.8,1); burst(A(1)+.8,540,560,46);
}
{ // 2 every hand goes up (3D)
  [0,.14,.28].forEach(d=>shake(K.sebulat+.1+d,.4)); 
}
{ // 3 support withdrawn
  const an=cut(shots[3].pic,"anwar-cut.png",60,245,960,1184); tl.fromTo(an,{x:-150,scale:1.02},{x:0,scale:1.05,duration:.45,immediateRender:false},A(3)).to(an,{scale:1.1,duration:D(3)-.45,ease:"none"},A(3)+.45);
  stamp(H(3),150,772,104,"SOKONGAN DITARIK",K.tarik+.5,-6,"background:rgba(255,255,255,.95)"); shake(K.tarik+.5,1.5); burst(K.tarik+.5,540,830,50,1.1);
}
{ // 4 the doors last night (3D)
  const p=el(`<div class="pill" style="left:75px;top:838px;font-size:30px"><b style="color:var(--yel)">Menara Dato\u2019 Onn</b>, hampir 4 jam</div>`,H(4)); pop(p,K.malam,.35); shake(K.beza,1); tl.set("#flash",{opacity:.25},K.beza).to("#flash",{opacity:0,duration:.25},K.beza+.03);
}
shake(K.awani,.6);
shake(K.gagal,2.2); burst(K.gagal,540,620,110,1.5); tl.set("#flash",{opacity:.3},K.gagal).to("#flash",{opacity:0,duration:.25},K.gagal+.03); shake(K.sepakat,.7);
{ // 6 label on the crack
  stamp(H(6),215,735,92,"TIADA KATA PUTUS",K.sepakat,-4,"background:rgba(3,10,18,.9)");
}
{ // 7 cabinet cards flip over
  const ic=`<svg viewBox="0 0 100 100" width="104"><circle cx="50" cy="32" r="20" fill="#c5d0da"/><path d="M12 96c2-30 18-40 38-40s36 10 38 40z" fill="#c5d0da"/></svg>`;
  [...Array(8)].forEach((_,i)=>{const r=i==1||i==6,x=75+(i%4)*238,y=285+(i/4|0)*296; const c=el(`<div class="abs p3" style="left:${x}px;top:${y}px;width:216px;height:274px;background:${r?"var(--red)":"linear-gradient(170deg,#22384c,#0f1b28)"};border:3px solid ${r?"#fff":"#48607a"};border-radius:16px;text-align:center;padding-top:${r?34:46}px;box-shadow:0 24px 50px rgba(0,0,0,.55)">${ic}<div style="font:700 ${r?(i==6?37:48):30}px/50px Barlow;color:#fff;margin-top:12px">${i==1?"TPM":i==6?"MENTERI KPT":"MENTERI"}</div></div>`,H(7));
    tl.fromTo(c,{rotationY:i%2?180:-180,scale:.4,opacity:0},{rotationY:0,scale:1,opacity:1,duration:.42,immediateRender:false},A(7)+.03+i*.045);
    if(r){tl.to(c,{y:i==1?-14:14,scale:1.14,rotationZ:i==1?-6:6,duration:.2,ease:"back.out(2)"},K.kabinet-.05+(i==6?.12:0));shake(K.kabinet+(i==6?.12:0),.8);} else tl.to(c,{opacity:.35,duration:.2},K.kabinet-.05);});
}
{ // 9 pages race to 9 January
  const c=cal(H(9),340,335,"JANUARI","9",1.12);
  [["DISEMBER",31],...[1,2,3,4,5,6,7,8].map(n=>["JANUARI",n])].forEach(([m,d],i)=>{const p=el(`<div class="pg" style="z-index:${20-i};box-shadow:0 5px 14px rgba(0,0,0,.16)"><h4>${m}</h4><p>${d}</p></div>`,c); gsap.set(p,{z:10-i}); const t=A(9)+.05+i*.055; tl.fromTo(p,{rotationX:0,y:0},{rotationX:105,y:-150,duration:.17,ease:"power2.in",immediateRender:false},t); tl.set(p,{opacity:0},t+.17);});
  tl.to(c,{scale:1.36,duration:.1,ease:"power3.out"},K.jan9+.16).to(c,{scale:1.2,duration:.5},K.jan9+.26); shake(K.jan9+.18,1.2); burst(K.jan9+.18,540,560,56);
  const l=el(`<div class="pill" style="left:75px;top:262px;font-size:30px"><b style="color:var(--yel)">9 hari</b> lagi</div>`,H(9)); pop(l,K.jan9+.55,.35);
}
{ // 10 two nights side by side
  const [a,b]=[["21 DIS","SEBULAT","SUARA","#ffc533",75,"#0b1016"],["30 DIS","TIADA KATA","SEPAKAT*","#ff4530",625,"#fff"]].map(([d,t1,t2,c,x,f])=>el(`<div class="abs p3" style="left:${x}px;top:330px;width:380px;height:430px;background:rgba(5,14,24,.92);border:6px solid ${c};border-radius:26px;text-align:center;box-shadow:0 0 60px ${c}55"><div style="background:${c};color:${f};font:700 104px/132px Barlow">${d}</div><div style="font:700 80px/86px Barlow;margin-top:52px">${t1}</div><div style="font:700 80px/86px Barlow">${t2}</div></div>`,H(10)));
  from(a,[{x:-560,rotationY:50},{x:0,rotationY:10}],.5,A(10)+.05); from(b,[{x:560,rotationY:-50},{x:0,rotationY:-10}],.5,A(10)+.5); tl.to(a,{rotationY:-3,duration:2.6,ease:"sine.inOut"},A(10)+.6).to(b,{rotationY:3,duration:2.4,ease:"sine.inOut"},A(10)+1.02);
  const n=el(`<div class="abs" style="left:455px;width:170px;top:455px;text-align:center;font:700 190px/180px Barlow;color:#fff;text-shadow:0 10px 40px #000">?</div>`,H(10)); slam(n,K.ubah,0); shake(K.ubah,1.3); burst(K.ubah,540,540,50);
  const g=el(`<div class="abs" style="left:75px;top:795px;width:930px;display:flex;justify-content:space-between">${[21,22,23,24,25,26,27,28,29,30].map(d=>`<i style="font:700 44px/76px Barlow;width:76px;height:76px;border-radius:50%;background:#1a2836;border:3px solid #48607a;text-align:center;font-style:normal;color:#fff">${d}</i>`).join("")}</div>`,H(10)); $$("i",g).forEach((d,i)=>{pop(d,A(10)+1.2+i*.03,.25);tl.to(d,{backgroundColor:i==9?"#ff4530":i?"#7a5a10":"#b98900",borderColor:i==9?"#ff4530":"#ffc533",duration:.08},K.tempoh+i*.1);});
  el(`<div class="abs" style="left:75px;top:272px;font:600 25px/32px Mont;color:#f1f5f8">*Menurut laporan Astro Awani</div>`,H(10));
}
{ // 11 the post is gone: the plate drops off
  const z=cut(shots[11].pic,"zahid-cut.png",155,235,770,925); tl.fromTo(z,{x:120,scale:1},{x:0,scale:1.03,duration:.5,immediateRender:false},A(11)).to(z,{scale:1.1,duration:D(11)-.5,ease:"none"},A(11)+.5);
  tl.fromTo(z,{filter:"grayscale(0) brightness(.95)"},{filter:"grayscale(1) brightness(.7)",duration:.22,immediateRender:false},K.tpm+.1);
  const n=el(`<div class="abs" style="left:100px;top:808px;width:880px;height:112px;white-space:nowrap;background:linear-gradient(180deg,#f7d98a,#c8932b);color:#1c1204;border-radius:10px;text-align:center;font:700 78px/106px Barlow;letter-spacing:.5px;box-shadow:0 26px 60px rgba(0,0,0,.6);transform-origin:4% 50%">TIMBALAN PERDANA MENTERI</div>`,H(11)); pop(n,A(11)+.1,.35);
  tl.to(n,{rotation:17,duration:.4,ease:"bounce.out"},K.hilangj+.25).to(n,{y:700,rotation:46,opacity:0,duration:.42,ease:"power2.in"},K.tpm-.05); shake(K.hilangj+.33,.8); shake(K.tpm+.1,1.3);
  const s=stamp(H(11),255,735,112,"BUKAN LAGI TPM",K.tpm+.22,-6,"background:rgba(255,255,255,.95)"); burst(K.tpm+.22,540,760,44);
  const p=el(`<div class="pill" style="left:75px;top:262px;font-size:28px">Ditawar jawatan <b style="color:var(--yel)">Menteri di JPM</b></div>`,H(11)); pop(p,A(11)+.35,.35);
}
{ // 13 letterhead
  const p=paper(H(13),1,860,110,270,[[312,205,656,32]]); tl.fromTo(p,{rotationY:80,rotationX:20,x:700,z:-500},{rotationY:-13,rotationX:9,x:0,z:0,duration:.5,immediateRender:false},A(13)).to(p,{rotationY:5,rotationX:3,z:120,duration:D(13)-.5,ease:"sine.inOut"},A(13)+.5);
  tl.fromTo($(".mk",p),{scaleX:0},{scaleX:1,duration:.4,ease:"power2.inOut",immediateRender:false},K.jelas+.3);
}
{ // 14 item 5, straight to "Fasal 8"
  const p=paper(H(14),2,1500,-200,185,[[842,162,290,32],[146,194,282,32]]); gsap.set(p,{transformOrigin:"62% 20%"}); tl.fromTo(p,{rotationX:40,rotationY:-24,rotationZ:7,y:460,scale:.6},{rotationX:10,rotationY:-7,rotationZ:1.5,y:170,scale:.72,duration:.42,immediateRender:false},A(14)).to(p,{rotationX:4,rotationY:3,rotationZ:-.6,scale:.8,duration:D(14)-.42,ease:"sine.inOut"},A(14)+.42);
  const m=$$(".mk",p); tl.fromTo(m[0],{scaleX:0},{scaleX:1,duration:.35,ease:"power2.inOut",immediateRender:false},K.fasal-.12); tl.fromTo(m[1],{scaleX:0},{scaleX:1,duration:.4,ease:"power2.inOut",immediateRender:false},33.4);
  stamp(H(14),330,700,130,"FASAL 8",33.2,-6,"background:rgba(255,255,255,.95)"); shake(33.2,1.1); burst(33.2,560,770,36);
}
[[15,"A","var(--red)","#fff",A(15)+.62],[16,"B","var(--yel)","#0b1016",A(16)+.18]].forEach(([i,l,c,f,t])=>{const b=el(`<div class="abs" style="left:75px;top:716px;width:176px;height:176px;background:${c};color:${f};text-align:center;font:700 172px/168px Barlow;box-shadow:0 18px 50px rgba(0,0,0,.55)">${l}</div>`,H(i)); slam(b,t,-4); shake(t,.8);});
[K.makin,K.hilangc,K.cengkam].forEach((t,i)=>{shake(t+.1,[.9,1.2,1.9][i]);burst(t+.1,540,540,24+i*20,1);});
{ // 17 the vote
  const [a,b]=[["A","HORMATI","DEMOKRASI","#ff4530",75],["B","HILANG","CENGKAMAN","#ffc533",555]].map(([L,t1,t2,c,x])=>el(`<div class="abs p3" style="left:${x}px;top:285px;width:450px;height:580px;background:rgba(5,14,24,.9);border:6px solid ${c};border-radius:26px;text-align:center;box-shadow:0 0 60px ${c}66"><div style="font:700 330px/330px Barlow;color:${c}">${L}</div><div style="font:700 72px/76px Barlow">${t1}</div><div style="display:inline-block;margin-top:14px;background:${c};color:${L=="A"?"#fff":"#0b1016"};font:700 68px/88px Barlow;padding:0 28px">${t2}</div></div>`,H(17)));
  [[a,A(17)-.05,30],[b,A(17)+.04,-30]].forEach(([e,t,r])=>{tl.set(e,{opacity:0},0).set(e,{opacity:1},t);from(e,[{y:760,rotationY:r},{y:0,rotationY:0}],.45,t);});
  [[a,42.5],[b,42.85],[a,43.2],[b,43.55]].forEach(([e,t])=>tl.to(e,{scale:1.05,duration:.12,ease:"power2.out"},t).to(e,{scale:1,duration:.2},t+.12));
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 78px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7);z-index:5">KOMEN A ATAU B</div>`,shots[17].e); pop(p,K.end+.02,.35); tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:5,ease:"sine.inOut"},K.end+.4);
}
[["zahid",0],["zahid",11]].forEach(([_,i])=>{const c=$(".cut",shots[i].pic),g="linear-gradient(90deg,transparent 0,#000 17%,#000 86%,transparent 100%)";c.style.webkitMaskImage=c.style.maskImage=g;});
// ---------- header, wipes, cut accents
tl.fromTo("#bar b",{scaleX:0.012},{scaleX:1,duration:DUR-1.2,ease:"none"},0);
WIPES.forEach(t=>{tl.set("#slash",{visibility:"visible"},t-.17).fromTo("#slash",{x:-620},{x:1180,duration:.4,ease:"power1.inOut",immediateRender:false},t-.17).set("#slash",{visibility:"hidden"},t+.24);});
S.slice(1).forEach((t,i)=>{ if(!WIPES.includes(t)) tl.fromTo(shots[i+1].pic,{scale:1.16,filter:"brightness(1.7) blur(7px)"},{scale:1,filter:"brightness(1) blur(0px)",duration:.32,immediateRender:false},t); });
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
