const {DUR,S,WIPES,K,SHOTS,CAPS,HOT}=STORY, P="assets/photos/", q=new URLSearchParams(location.search);
const cam=document.getElementById("cam"), $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const tl=gsap.timeline({paused:true,defaults:{ease:"power3.out"}});
// every element waits in its start state: the first fromTo on a property also sets that start value before the timeline runs
const seen=new Map(), rawFromTo=tl.fromTo.bind(tl);
tl.fromTo=(t,a,b,at)=>{ if(b.immediateRender===false) gsap.utils.toArray(t.nodeType||typeof t=="string"||Array.isArray(t)?t:[]).forEach(e=>{const k=seen.get(e)||seen.set(e,new Set()).get(e),v={};for(const p in a)if(!k.has(p)){v[p]=a[p];k.add(p);}if(Object.keys(v).length)gsap.set(e,{...v,...(b.transformOrigin?{transformOrigin:b.transformOrigin}:{})});}); return rawFromTo(t,a,b,at); };
const el=(h,p)=>{const d=document.createElement("div");d.innerHTML=h.trim();const e=d.firstChild;p.appendChild(e);return e;};
if(q.get("scale"))$("#root").style.transform=`scale(${q.get("scale")})`;
const shots=SHOTS.map((s,i)=>{
  const a=S[i],b=S[i+1]??DUR,g=s.bg, cr=s.cr=="!"?"Ilustrasi 3D":"Foto&nbsp; /&nbsp; "+s.cr;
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
const FR={"khaled-cut.png":1385/1100,"johari-cut.png":1234/1100,"noraini-cut.png":1649/1100,"azalina-cut.png":1303/1100,"kurup-cut.png":1463/1100,"tokmat-cut.png":1439/1100,"ksn-cut.png":1222/1100,"zahid-cut.png":1081/900,"anwar-cut.png":1100/892};
const face=(p,f,x,y,w)=>{const c=cut(p,f,x,y,w,w*FR[f]);c.style.webkitMaskImage=c.style.maskImage="linear-gradient(90deg,transparent 0,#000 7%,#000 93%,transparent 100%),linear-gradient(180deg,#000 82%,transparent 100%)";c.style.webkitMaskComposite="source-in";c.style.maskComposite="intersect";return c;};
const tint=(i,f)=>$(".bg",shots[i].e).style.filter=f, RED="brightness(.36) sepia(1) hue-rotate(-50deg) saturate(3.6)", BLU="brightness(.5) sepia(1) hue-rotate(170deg) saturate(2.6)";
const plate=(p,x,y,t,s)=>el(`<div class="abs" style="left:${x}px;top:${y}px;background:rgba(3,10,18,.88);border-left:9px solid var(--yel);padding:14px 28px 16px;white-space:nowrap"><div style="font:700 54px/56px Barlow">${t}</div><div style="font:600 25px/34px Mont;color:#c5d0da">${s}</div></div>`,p);
const flash=(t,o=.3)=>tl.set("#flash",{opacity:o},t).to("#flash",{opacity:0,duration:.25},t+.03);
// the four ministers as slanted strips. [file, width, head centre 0..1, tint]
const F4=[["khaled-cut.png",470,.49,"#8d1f14"],["johari-cut.png",690,.60,"#20486b"],["noraini-cut.png",600,.53,"#20486b"],["azalina-cut.png",535,.47,"#8d1f14"]];
const strips=(p,flt)=>(el(`<div class="abs" style="inset:0;background:#c9d2da"></div>`,p),F4).map(([f,w,c,bg],i)=>{const x=i*270,k=46,s=el(`<div class="abs" style="left:0;top:0;width:1080px;height:1420px;clip-path:polygon(${x+k+(i?4:-90)}px 0,${x+270+k-(i<3?4:-90)}px 0,${x+270-k-(i<3?4:-90)}px 1420px,${x-k+(i?4:-90)}px 1420px)"><div class="abs" style="inset:0;background:linear-gradient(180deg,${bg},#0a1420 78%)"></div></div>`,p);const q=el(`<div class="abs" style="inset:0"></div>`,s);const g=cut(q,f,x+135-w*c+8,372,w,w*FR[f]);g.style.filter=flt;return{s,q,g};});
{ // 0 hook: four ministers in the dark, the party says wait
  const f=strips(shots[0].pic,"brightness(.78) grayscale(.45)"); f.forEach(({q},i)=>tl.fromTo(q,{scale:1.06,transformOrigin:"50% 40%"},{scale:1,duration:D(0),ease:"none"},0));
  const c=cal(H(0),340,318,"JANUARI","9",1.12); tl.set(c,{opacity:0},0); tl.fromTo(c,{opacity:0,scale:2.9,rotation:-14},{opacity:1,scale:1.12,rotation:-4,duration:.18,ease:"power4.in",immediateRender:false},K.tunggu-.1); shake(K.tunggu+.08,1.9); burst(K.tunggu+.08,540,600,80,1.3); flash(K.tunggu+.08,.4); stamp(H(0),325,778,118,"TUNGGU",K.jan9+.12,-7,"background:rgba(255,255,255,.96)"); shake(K.jan9+.12,1.2);
}
{ // 1 but four of them have confirmed: the strips light up one after another
  const f=strips(shots[1].pic,"none"); f.forEach(({s,q},i)=>{const at=K.empat-.05+i*.3; const v=el(`<div class="abs" style="inset:0;background:rgba(2,6,12,.78)"></div>`,s); tl.set(v,{opacity:1},0); tl.to(v,{opacity:0,duration:.1},at); tl.fromTo(q,{scale:1.1},{scale:1,duration:.35,ease:"power4.out",immediateRender:false,transformOrigin:"50% 40%"},at); shake(at,.9);
    const n=el(`<div class="abs" style="left:${i*270+34}px;top:808px;width:196px;text-align:center;background:var(--yel);color:#0b1016;font:700 45px/60px Barlow">${["KHALED","JOHARI","NORAINI","AZALINA"][i]}</div>`,H(1)); pop(n,at+.04,.25);});
  shake(K.sahkan,1.3); flash(K.sahkan,.2);
}
shake(S[2]+.05,1); shake(K.jan6,.9);
shake(K.rasmi,1.9); flash(K.rasmi,.25); burst(K.rasmi,660,790,44,.9);
const one=(i,f,w,c,y,tn,nm,sub,at,num)=>{tint(i,tn);const s=i%2?-1:1,g=face(shots[i].pic,f,540-w*c,y,w);tl.fromTo(g,{x:170*s,scale:1},{x:0,scale:1.02,duration:.4,immediateRender:false},A(i)).to(g,{scale:1.02+.028*D(i),duration:D(i)-.4,ease:"none"},A(i)+.4);
  if(nm){const p=plate(H(i),75,784,nm,sub);from(p,[{x:-960},{x:0}],.38,at??A(i)+.14,"power4.out");}
  if(num){const b=el(`<div class="abs" style="left:${i%2?800:75}px;top:270px;width:205px;height:205px;background:var(--yel);color:#0b1016;text-align:center;font:700 230px/196px Barlow;box-shadow:0 18px 50px rgba(0,0,0,.5)">${num}</div>`,H(i));slam(b,A(i)+.2,i%2?5:-5);shake(A(i)+.2,1.1);burst(A(i)+.2,i%2?900:178,372,26,.6);}return g;};
one(4,"ksn-cut.png",800,.44,268,BLU,"TAN SRI SHAMSUL AZRI ABU BAKAR","Ketua Setiausaha Negara",A(4)+.4); shake(A(4)+.1,.7);
[0,1,2,3].forEach(i=>shake(K.empat2+i*.2,.7));
one(6,"anwar-cut.png",690,.5,268,BLU,"DATUK SERI ANWAR IBRAHIM","Perdana Menteri",A(6)+.35); shake(K.anwar,1);
{ // 7 who are they? the same strips as black shapes
  const f=strips(shots[7].pic,"brightness(0)"); f.forEach(({q},i)=>{tl.fromTo(q,{scale:1},{scale:1.05,duration:D(7),ease:"none",immediateRender:false,transformOrigin:"50% 40%"},A(7)); const m=el(`<div class="abs" style="left:${i*270+20}px;top:470px;width:230px;text-align:center;font:700 270px/270px Barlow;color:var(--yel);text-shadow:0 10px 40px #000">?</div>`,H(7)); slam(m,K.empat*0+A(7)+.3+i*.16,i%2?7:-7); shake(A(7)+.3+i*.16,.6);});
}
one(8,"khaled-cut.png",690,.49,268,RED,"MENTERI PERTAHANAN","Naib Presiden UMNO",0,1);
one(9,"johari-cut.png",930,.60,262,BLU,"PELABURAN, PERDAGANGAN & INDUSTRI","Naib Presiden UMNO",0,2);
one(10,"noraini-cut.png",900,.53,266,RED,"PERLADANGAN & KOMODITI","Ketua Wanita UMNO",0,3);
one(11,"azalina-cut.png",780,.47,268,BLU,"UNDANG-UNDANG & REFORMASI INSTITUSI","Ketua Penerangan UMNO",0,4); shake(K.azalina,1);
one(12,"kurup-cut.png",720,.46,268,BLU,"SUMBER ASLI & KELESTARIAN ALAM","Naib Pengerusi BN",A(12)+.4); { const s=stamp(H(12),625,290,84,"SAH HADIR",K.disah,7,"background:rgba(255,255,255,.95)"); shake(K.disah,1.3); burst(K.disah,820,370,40,.8); }
shake(K.senarai,.8); shake(K.itu,1);
one(14,"tokmat-cut.png",700,.43,268,RED,"DATUK SERI MOHAMAD HASAN","Timbalan Presiden UMNO \u00b7 \u201cTok Mat\u201d",A(14)+.4); shake(K.tokmat,1);
{ // 15 two names that are not on the list so far
  tint(15,RED); const p=shots[15].pic,L=el(`<div class="abs" style="inset:0;clip-path:polygon(0 0,590px 0,480px 1420px,0 1420px)"><div class="abs" style="inset:0;background:linear-gradient(180deg,#20486b,#0a1420 78%)"></div></div>`,p),Rr=el(`<div class="abs" style="inset:0;clip-path:polygon(602px 0,1080px 0,1080px 1420px,492px 1420px)"></div>`,p);
  el(`<div class="abs" style="inset:0;background:var(--yel);clip-path:polygon(590px 0,602px 0,492px 1420px,480px 1420px)"></div>`,p);
  const a=cut(L,"tokmat-cut.png",-8,300,640,640*FR["tokmat-cut.png"]),b=cut(Rr,"zahid-cut.png",502,300,585,585*FR["zahid-cut.png"]);
  b.style.webkitMaskImage=b.style.maskImage="linear-gradient(180deg,#000 78%,transparent 100%)"; from(b,[{x:420},{x:0}],.4,A(15)+.1,"power4.out"); [a,b].forEach(e=>{tl.fromTo(e,{filter:"brightness(1) grayscale(0)"},{filter:"brightness(.5) grayscale(1)",duration:.15,immediateRender:false},K.tidak-.1);});
  [["TOK MAT",70],["ZAHID",660]].forEach(([n,x],i)=>{const e=el(`<div class="abs" style="left:${x}px;top:806px;width:350px;text-align:center;background:rgba(3,10,18,.9);border-bottom:7px solid var(--yel);font:700 62px/82px Barlow">${n}</div>`,H(15)); if(i)pop(e,K.zahid,.25);}); shake(K.zahid,1);
  stamp(H(15),95,570,112,"TIDAK TERSENARAI",K.tidak,-5,"background:rgba(255,255,255,.96);white-space:nowrap"); shake(K.tidak,1.9); burst(K.tidak,540,640,80,1.2); flash(K.tidak,.25);
  const w=el(`<div class="abs warn" style="left:320px;top:285px;font-size:78px;z-index:6">SETAKAT INI</div>`,H(15)); slam(w,K.setakat+.05,3); shake(K.setakat+.05,1);
}
[0,1,2,3].forEach(i=>shake(K.masuk2+.23+i*.11,.55)); [0,1,2].forEach(i=>shake(K.tiga+.2+i*.24,.7)); shake(K.awal,.8);
shake(K.pau,1.5); burst(K.pau,540,520,60,1.1); shake(K.jan9b,.9);
[[18,"A","var(--red)","#fff",K.a],[19,"B","var(--yel)","#0b1016",K.b]].forEach(([i,l,c,f,t])=>{const b=el(`<div class="abs" style="left:75px;top:270px;width:176px;height:176px;background:${c};color:${f};text-align:center;font:700 172px/168px Barlow;box-shadow:0 18px 50px rgba(0,0,0,.55)">${l}</div>`,H(i)); slam(b,t,-4); shake(t,.9);});
shake(K.kekal+.12,2); burst(K.kekal+.12,540,760,60,1.1); flash(K.kekal+.12,.2); shake(K.tugas+.1,.8); shake(K.tunggu2+.35,1);
{ // 20 the vote
  const [a,b]=[["A","PILIH KEKAL DALAM","KERAJAAN","#ff4530",75],["B","TUGAS SEMENTARA,","TUNGGU 9 JAN","#ffc533",555]].map(([L,t1,t2,c,x])=>el(`<div class="abs p3" style="left:${x}px;top:285px;width:450px;height:580px;background:rgba(5,14,24,.9);border:6px solid ${c};border-radius:26px;text-align:center;box-shadow:0 0 60px ${c}66"><div style="font:700 330px/330px Barlow;color:${c}">${L}</div><div style="font:700 53px/76px Barlow">${t1}</div><div style="display:inline-block;margin-top:14px;background:${c};color:${L=="A"?"#fff":"#0b1016"};font:700 68px/92px Barlow;padding:0 20px">${t2}</div></div>`,H(20)));
  [[a,A(20)-.05,30],[b,A(20)+.04,-30]].forEach(([e,t,r])=>{tl.set(e,{opacity:0},0).set(e,{opacity:1},t);from(e,[{y:760,rotationY:r},{y:0,rotationY:0}],.45,t);});
  [[a,0],[b,.35],[a,.7],[b,1.05]].forEach(([e,t])=>tl.to(e,{scale:1.05,duration:.12,ease:"power2.out"},K.end+.1+t).to(e,{scale:1,duration:.2},K.end+.22+t));
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 78px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7);z-index:5">KOMEN A ATAU B</div>`,shots[20].e); pop(p,K.end+.02,.35); tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:5,ease:"sine.inOut"},K.end+.4);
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
