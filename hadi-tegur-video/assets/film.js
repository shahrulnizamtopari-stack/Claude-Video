const {DUR,S,WIPES,K,SHOTS,CAPS,HOT}=STORY, P="assets/photos/", q=new URLSearchParams(location.search);
const cam=document.getElementById("cam"), $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const tl=gsap.timeline({paused:true,defaults:{ease:"power3.out"}});
// every element waits in its start state: the first fromTo on a property also sets that start value before the timeline runs
const seen=new Map(), rawFromTo=tl.fromTo.bind(tl);
tl.fromTo=(t,a,b,at)=>{ if(b.immediateRender===false) gsap.utils.toArray(t.nodeType||typeof t=="string"||Array.isArray(t)?t:[]).forEach(e=>{const k=seen.get(e)||seen.set(e,new Set()).get(e),v={};for(const p in a)if(!k.has(p)){v[p]=a[p];k.add(p);}if(Object.keys(v).length)gsap.set(e,{...v,...(b.transformOrigin?{transformOrigin:b.transformOrigin}:{})});}); return rawFromTo(t,a,b,at); };
const el=(h,p)=>{const d=document.createElement("div");d.innerHTML=h.trim();const e=d.firstChild;p.appendChild(e);return e;};
if(q.get("scale"))$("#root").style.transform=`scale(${q.get("scale")})`;
const shots=SHOTS.map((s,i)=>{
  const a=S[i],b=S[i+1]??DUR,g=s.bg, cr=s.cr=="!"?"Ilustrasi 3D":s.cr=="*"?"Ilustrasi 3D. Tiada watak manusia digambarkan dalam kisah ini":"Foto&nbsp; /&nbsp; "+s.cr;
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
const face=(p,f,x,y,w,css="")=>{const c=cut(p,f,x,y,w,w*({"hadi-cut.png":1331/1200,"saif-cut.png":1271/1060,"zul-cut.png":1385/1200})[f]);const g="linear-gradient(90deg,transparent 0,#000 9%,#000 91%,transparent 100%)";c.style.webkitMaskImage=c.style.maskImage=css||g+",linear-gradient(180deg,#000 82%,transparent 100%)";c.style.webkitMaskComposite="source-in";c.style.maskComposite="intersect";return c;};
const tint=(i,f)=>$(".bg",shots[i].e).style.filter=f, RED="brightness(.36) sepia(1) hue-rotate(-50deg) saturate(3.6)", BLU="brightness(.5) sepia(1) hue-rotate(170deg) saturate(2.6)", GRN="brightness(.42) sepia(1) hue-rotate(75deg) saturate(1.9)";
const plate=(p,x,y,t,s)=>el(`<div class="abs" style="left:${x}px;top:${y}px;background:rgba(3,10,18,.86);border-left:9px solid var(--yel);padding:16px 28px 18px;white-space:nowrap"><div style="font:700 58px/60px Barlow">${t}</div><div style="font:600 26px/36px Mont;color:#c5d0da">${s}</div></div>`,p);
{ // 0 hook: two halves of the screen, the minister and the PAS president
  tint(0,RED); const p=shots[0].pic;
  const L=el(`<div class="abs" style="inset:0;clip-path:polygon(0 0,600px 0,420px 1420px,0 1420px)"><div class="abs" style="inset:0;background:url(${P}pputra3.jpg) 50% 50%/cover;filter:${BLU}"></div></div>`,p), Rr=el(`<div class="abs" style="inset:0;clip-path:polygon(612px 0,1080px 0,1080px 1420px,432px 1420px)"></div>`,p);
  const z=face(L,"zul-cut.png",-150,300,800), h=face(Rr,"hadi-cut.png",415,262,830);
  el(`<div class="abs" style="inset:0;background:var(--yel);clip-path:polygon(600px 0,612px 0,432px 1420px,420px 1420px);box-shadow:0 0 40px #ffc533"></div>`,p);
  tl.fromTo(z,{x:-26,scale:1},{x:14,scale:1.05,duration:D(0),ease:"none"},0); tl.fromTo(h,{x:26,scale:1,filter:"brightness(.42) grayscale(.7)"},{x:-10,scale:1.06,duration:D(0),ease:"none"},0); tl.to(h,{filter:"brightness(1) grayscale(0)",duration:.18},K.hadi-.12);
  const m=el(`<div class="abs" style="left:430px;top:430px;width:200px;text-align:center;font:700 330px/330px Barlow;color:var(--yel);text-shadow:0 14px 50px rgba(0,0,0,.9)">?</div>`,H(0)); slam(m,K.tegur+.1,8); shake(K.tegur+.1,1.6); burst(K.tegur+.1,530,600,60,1.1); tl.set("#flash",{opacity:.35},K.tegur+.1).to("#flash",{opacity:0,duration:.25},K.tegur+.13); shake(K.hadi,1.1);
}
{ // 1 it starts with a criticism
  tint(1,GRN); const h=face(shots[1].pic,"hadi-cut.png",175,238,730); tl.fromTo(h,{x:170,scale:1},{x:0,scale:1.03,duration:.5,immediateRender:false},A(1)).to(h,{scale:1.1,duration:D(1)-.5,ease:"none"},A(1)+.5);
  const p=plate(H(1),75,772,"TAN SRI ABDUL HADI AWANG","Presiden PAS"); from(p,[{x:-820},{x:0}],.45,A(1)+.35,"power4.out"); shake(K.kritik,1.2); burst(K.kritik,540,520,34,.9);
}
{ // 2 the chair as bait (3D): his claim, always labelled as a claim
  const l=el(`<div class="pill" style="left:75px;top:262px;font-size:30px">Menurut <b style="color:var(--yel)">dakwaan Hadi</b></div>`,H(2)); pop(l,K.dakwa,.35); shake(K.jawatan,.7); shake(K.kekal,1.3); shake(K.kuasa,.7); burst(K.kekal+.05,540,520,34,.8);
}
{ // 4 the offer in the sirah (3D): three things that were offered
  ["Kekayaan","Kedudukan","Kekuasaan"].forEach((w,i)=>{const l=el(`<div class="pill" style="left:${[75,325,600][i]}px;top:262px;font-size:30px">${w}</div>`,H(4)); pop(l,A(4)+.35+i*.22,.3); tl.to(l,{opacity:.4,y:10,duration:.2},K.tolak+.3);});
  shake(K.tolak+.34,1.7); burst(K.tolak+.34,430,560,46,.9); tl.set("#flash",{opacity:.2},K.tolak+.34).to("#flash",{opacity:0,duration:.25},K.tolak+.37);
}
shake(K.analogi,.7); shake(K.keras,2); burst(K.keras,540,480,90,1.4); tl.set("#flash",{opacity:.3},K.keras).to("#flash",{opacity:0,duration:.25},K.keras+.03);
{ // 7 Saifuddin
  tint(7,RED); const s=face(shots[7].pic,"saif-cut.png",105,262,870); tl.fromTo(s,{x:-170,scale:1},{x:0,scale:1.03,duration:.45,immediateRender:false},A(7)).to(s,{scale:1.1,duration:D(7)-.45,ease:"none"},A(7)+.45);
  const p=plate(H(7),75,755,"SAIFUDDIN NASUTION ISMAIL","Ketua Setiausaha Pakatan Harapan"); from(p,[{x:-820},{x:0}],.45,A(7)+.3,"power4.out"); shake(K.ingat,.9);
}
{ // 8 his words, from the statement
  const q=el(`<div class="abs strip" style="left:75px;top:262px;width:930px"><i>Saifuddin, kenyataan 29 Dis 2026</i><p>\u201cSirah Nabawiyyah <u>tidak boleh ditafsir secara selektif</u>\u201d</p></div>`,H(8)); $("p",q).style.fontSize="28px"; from(q,[{y:-60,opacity:0},{y:0,opacity:1}],.4,A(8)+.5); sweep(q,[K.pilih-.2]); shake(K.pilih,1);
}
{ // 9 the next day
  const c=cal(H(9),340,335,"DISEMBER","30",1.2),p=el(`<div class="pg" style="z-index:9"><h4>DISEMBER</h4><p>29</p></div>`,c); from(c,[{y:160,opacity:0},{y:0,opacity:1}],.25,A(9));
  tl.fromTo(p,{rotationX:0,y:0},{rotationX:105,y:-170,duration:.34,ease:"power2.in",immediateRender:false},K.sehari-.1); tl.set(p,{opacity:0},K.sehari+.24); tl.to(c,{scale:1.38,duration:.1},K.sehari+.24).to(c,{scale:1.25,duration:.4},K.sehari+.34); shake(K.sehari+.26,1.2); burst(K.sehari+.26,540,560,50);
}
{ // 10 the minister
  tint(10,BLU); const z=face(shots[10].pic,"zul-cut.png",120,250,840); tl.fromTo(z,{x:170,scale:1},{x:0,scale:1.03,duration:.45,immediateRender:false},A(10)).to(z,{scale:1.11,duration:D(10)-.45,ease:"none"},A(10)+.45);
  const p=plate(H(10),75,755,"DR. ZULKIFLI HASAN","Menteri di JPM (Hal Ehwal Agama)"); from(p,[{x:-820},{x:0}],.45,K.zul-.25,"power4.out"); shake(K.bersuara,1.2); burst(K.bersuara,540,520,36,.9);
}
shake(K.semua,1);
{ // 12 what was reported, with its two sources
  tint(12,BLU); const n=el(`<div class="abs news p3" style="left:75px;top:275px;width:930px"><div class="bar"><span>30 DISEMBER 2026</span><i>Ipoh, Perak</i></div><p style="font-size:42px;line-height:63px"><em>Laporan RTM: semua pihak diminta</em><u>tidak menggunakan analogi sirah Nabawiyyah yang tidak bersesuaian</u></p><p style="font-size:33px;line-height:50px"><em>Petikan Dr. Zulkifli (RTM)</em>\u201c\u2026menghormati dan mengamalkan <u>adab perbezaan pandangan</u>\u201d</p></div>`,H(12));
  tl.fromTo(n,{rotationY:-60,rotationX:18,x:-700,z:-400},{rotationY:7,rotationX:4,x:0,z:0,duration:.5,immediateRender:false},A(12)-.02).to(n,{rotationY:-5,rotationX:1,z:40,duration:D(12)-.5,ease:"sine.inOut"},A(12)+.5); const u=$$("u",n); tl.fromTo(u[0],{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:1.5,ease:"power1.inOut",immediateRender:false},K.sesuai-1.1); tl.fromTo(u[1],{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:.6,ease:"power1.inOut",immediateRender:false},K.beza); shake(K.sesuai,.8);
}
{ // 13 no name was given
  tint(13,RED); const h=face(shots[13].pic,"hadi-cut.png",85,250,930); tl.fromTo(h,{scale:1.02},{scale:1.09,duration:D(13),ease:"none",immediateRender:false},A(13)); tl.fromTo(h,{filter:"brightness(.9)"},{filter:"brightness(.05)",duration:.2,immediateRender:false},K.nama+.35); /* one tween per property: two on "filter" flicker */
  stamp(H(13),185,640,120,"TIADA NAMA",K.sebut,-6,"background:rgba(255,255,255,.95)"); shake(K.sebut,1.5); burst(K.sebut,540,720,46);
}
{ // 14 one day apart
  const [a,b]=[["29 DIS","saif-cut.png","SAIFUDDIN","#ff4530",75,"#fff",-20],["30 DIS","zul-cut.png","ZULKIFLI","#ffc533",575,"#0b1016",-5]].map(([d,f,n,c,x,k,o])=>{const e=el(`<div class="abs p3" style="left:${x}px;top:285px;width:430px;height:540px;background:linear-gradient(180deg,#1c3148,#0a1420);border:6px solid ${c};border-radius:26px;overflow:hidden;box-shadow:0 0 60px ${c}55"><div class="abs" style="left:${o}px;top:112px;width:450px;height:540px;background:url(${P+f}) 50% 0/contain no-repeat"></div><div class="abs" style="left:0;top:0;width:100%;background:${c};color:${k};text-align:center;font:700 88px/104px Barlow">${d}</div><div class="abs" style="left:0;bottom:0;width:100%;background:rgba(3,10,18,.88);text-align:center;font:700 58px/82px Barlow">${n}</div></div>`,H(14));return e;});
  from(a,[{x:-560,rotationY:50},{x:0,rotationY:8}],.45,A(14)+.02); from(b,[{x:560,rotationY:-50},{x:0,rotationY:-8}],.45,A(14)+.3); tl.to(a,{rotationY:-3,duration:2.2,ease:"sine.inOut"},A(14)+.5).to(b,{rotationY:3,duration:2.0,ease:"sine.inOut"},A(14)+.8);
  const m=el(`<div class="abs" style="left:415px;top:470px;width:250px;height:122px;background:#f1f5f8;color:#0b1016;border-radius:70px;text-align:center;font:700 76px/114px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.8);z-index:5">1 HARI</div>`,H(14)); slam(m,K.soal-1.1,0); shake(K.soal-1.1,1); const q=el(`<div class="abs" style="left:415px;top:560px;width:250px;text-align:center;font:700 260px/260px Barlow;color:var(--yel);text-shadow:0 10px 50px #000;z-index:6">?</div>`,H(14)); slam(q,K.soal,8); shake(K.soal,1.4); burst(K.soal,540,680,56);
}
[[15,"A","var(--red)","#fff",A(15)+.3],[16,"B","var(--yel)","#0b1016",K.lampau+.36]].forEach(([i,l,c,f,t])=>{const b=el(`<div class="abs" style="left:75px;top:716px;width:176px;height:176px;background:${c};color:${f};text-align:center;font:700 172px/168px Barlow;box-shadow:0 18px 50px rgba(0,0,0,.55)">${l}</div>`,H(i)); slam(b,t,-4); shake(t,.8);});
shake(K.tepat,.8); shake(K.batas-.2,2); burst(K.batas-.2,540,640,80,1.3); tl.set("#flash",{opacity:.25},K.batas-.2).to("#flash",{opacity:0,duration:.25},K.batas-.17); shake(K.politik,.6);
{ // 17 the vote
  const [a,b]=[["A","PERBANDINGAN","TEPAT","#ff4530",75],["B","MELAMPAUI","BATAS","#ffc533",555]].map(([L,t1,t2,c,x])=>el(`<div class="abs p3" style="left:${x}px;top:285px;width:450px;height:580px;background:rgba(5,14,24,.9);border:6px solid ${c};border-radius:26px;text-align:center;box-shadow:0 0 60px ${c}66"><div style="font:700 330px/330px Barlow;color:${c}">${L}</div><div style="font:700 70px/76px Barlow">${t1}</div><div style="display:inline-block;margin-top:14px;background:${c};color:${L=="A"?"#fff":"#0b1016"};font:700 80px/98px Barlow;padding:0 34px">${t2}</div></div>`,H(17)));
  [[a,A(17)-.05,30],[b,A(17)+.04,-30]].forEach(([e,t,r])=>{tl.set(e,{opacity:0},0).set(e,{opacity:1},t);from(e,[{y:760,rotationY:r},{y:0,rotationY:0}],.45,t);});
  [[a,0],[b,.35],[a,.7],[b,1.05]].forEach(([e,t])=>tl.to(e,{scale:1.05,duration:.12,ease:"power2.out"},K.end+.1+t).to(e,{scale:1,duration:.2},K.end+.22+t));
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 78px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7);z-index:5">KOMEN A ATAU B</div>`,shots[17].e); pop(p,K.end+.02,.35); tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:5,ease:"sine.inOut"},K.end+.4);
}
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
