const {DUR,S,WIPES,K,SHOTS,CAPS,HOT}=STORY, P="assets/photos/", q=new URLSearchParams(location.search);
const cam=document.getElementById("cam"), $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const tl=gsap.timeline({paused:true,defaults:{ease:"power3.out"}});
// every element waits in its start state: the first fromTo on a property also sets that start value before the timeline runs
const seen=new Map(), rawFromTo=tl.fromTo.bind(tl);
tl.fromTo=(t,a,b,at)=>{ if(b.immediateRender===false) gsap.utils.toArray(t.nodeType||typeof t=="string"||Array.isArray(t)?t:[]).forEach(e=>{const k=seen.get(e)||seen.set(e,new Set()).get(e),v={};for(const p in a)if(!k.has(p)){v[p]=a[p];k.add(p);}if(Object.keys(v).length)gsap.set(e,{...v,...(b.transformOrigin?{transformOrigin:b.transformOrigin}:{})});}); return rawFromTo(t,a,b,at); };
const el=(h,p)=>{const d=document.createElement("div");d.innerHTML=h.trim();const e=d.firstChild;p.appendChild(e);return e;};
if(q.get("scale"))$("#root").style.transform=`scale(${q.get("scale")})`;
const shots=SHOTS.map((s,i)=>{
  const a=S[i],b=S[i+1]??DUR,g=s.bg, cr=s.cr=="!"?"Ilustrasi 3D, bukan tempat atau orang sebenar":(s.map?"":"Foto&nbsp; /&nbsp; ")+s.cr;
  const e=el(`<div class="shot" id="s${i}"><div class="pic ${g&&g[5]?["","dim","lift"][g[5]]:""}">${g?`<div class="bg" style="background-image:url(${P+g[0]});${g[1]=="palace"?"background-size:2130px auto;background-repeat:no-repeat;background-position:-742px -168px":g[1]=="skyline"?"background-size:3000px auto;background-repeat:no-repeat;background-position:-40px 40px;background-color:#031a2a":"background-position:"+g[1]}"></div>`:""}${s.room||s.map?`<canvas width="1080" height="1420" style="position:absolute;left:0;top:0"></canvas>`:""}</div><div class="hero"></div><div class="scrim ${s.hard?"hard":""}"></div><div class="txt"><div class="tag">${s.tag.replace("/","&nbsp;/&nbsp;")}</div><div class="hl"><span>${s.h[0]}</span></div><div class="hl h2"><span>${s.h[1]}</span></div></div><div class="rule"></div><div class="cr">${cr}</div></div>`,cam);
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
  $$(".cap").forEach(c=>{c.style.width="auto";const w=c.offsetWidth;c.style.width="1080px";if(w>940)c.style.fontSize=52*940/w+"px";}); const go=()=>window.ROOM?Promise.all([ROOM.ready,window.MAPREADY]).then(()=>{__renderAt(0);document.body.dataset.ready=1}):setTimeout(go,30);go(); });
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

const num=(h,css,to,fmt,at,d)=>{const e=el(`<div class="abs big" style="${css}"></div>`,h),o={v:0};e.textContent=fmt(0);tl.fromTo(o,{v:0},{v:to,duration:d,ease:"power2.out",immediateRender:false,onUpdate(){e.textContent=fmt(o.v)}},at);return e;};
const rm=n=>Math.round(n).toLocaleString("en-US");
const sum=(h,x,y,w,a,b,c,at)=>{const e=el(`<div class="abs plate" style="left:${x}px;top:${y}px;width:${w}px"><b>${a}</b><i style="color:${c||"#ffc533"}">${b}</i></div>`,h);pop(e,at,.35);return e;};
{ // 0 hook: stamp on "tentera"
  tl.set({},{},0); const s=el(`<div class="stamp" style="left:560px;top:292px;font-size:84px;background:rgba(3,10,18,.86)">DAKWAAN</div>`,H(0)); slam(s,K[0][1]+.1,6); shake(K[0][1]+.1,1.1); burst(K[0][1]+.1,760,350,40);
}
{ shake(K[1][1]+.05,.7); burst(K[1][1]+.05,540,420,40); } // 1 the "?" lands (3D)
{ // 2 date, then the weight
  const c=cal(H(2),60,262,"NOVEMBER","17",.62); gsap.set(c,{transformOrigin:"0 0"}); tl.set(c,{opacity:0},0); tl.fromTo(c,{opacity:0,scale:1.5,rotationZ:12},{opacity:1,scale:.62,rotationZ:-4,duration:.22,ease:"power4.in",immediateRender:false},K[2][0]-.14); shake(K[2][0]+.08,.7);
  const n=num(H(2),"right:75px;top:262px;font-size:190px",96.64,v=>v.toFixed(2),K[2][1]-.1,.75); pop(n,K[2][1]-.1,.3); const u=el(`<div class="abs lbl" style="right:80px;top:440px;color:#ffc533;font-size:36px">KILOGRAM</div>`,H(2)); pop(u,K[2][1]+.1,.3);
}
{ // 3 counters
  const n=num(H(3),"left:75px;top:258px;font-size:160px",1136,v=>rm(v)+" KG",A(3)+.1,K[3][1]-A(3)+.1); pop(n,A(3)+.1,.3);
  const m=el(`<div class="abs warn" style="right:75px;top:800px;font-size:64px">RM56.88 JUTA</div>`,H(3)); slam(m,K[3][2],-3); shake(K[3][2],1); burst(K[3][2],780,840,44);
}
{ // 4 two counts
  const a=num(H(4),"left:75px;top:255px;font-size:210px",38,rm,A(4)+.05,1.1),al=el(`<div class="abs lbl" style="left:80px;top:450px">ORANG DITAHAN</div>`,H(4)); pop(al,A(4)+.2,.3);
  const b=num(H(4),"right:75px;top:255px;font-size:210px;color:#ff4530",13,rm,K[4][1]-.05,.6),bl=el(`<div class="abs lbl" style="right:80px;top:450px;color:#ff8a78">DIDAKWA</div>`,H(4)); pop(b,K[4][1]-.05,.3); pop(bl,K[4][1]+.1,.3); shake(K[4][1]+.05,.7);
}
{ // 5 name plate
  sum(H(5),75,650,930,"DEVID UDIN, 47","Ahli perniagaan, Tawau, Sabah","",K[5][0]); shake(K[5][0]+.1,.9);
  const p=el(`<div class="pill" style="left:75px;top:842px;font-size:27px">Bekas Timbalan Ketua UMNO Bahagian Kalabakan</div>`,H(5)); pop(p,K[5][1],.35);
}
{ // 6 map labels live in MAP(); hit on Tarakan
  shake(K[6][1]+.05,.9);
}
{ // 7 stamp
  shake(K[7][0],.8); const s=el(`<div class="stamp" style="left:330px;top:640px;font-size:150px;background:rgba(3,10,18,.88)">SOSMA</div>`,H(7)); slam(s,K[7][1]+.1,-7); shake(K[7][1]+.1,1.2); burst(K[7][1]+.1,540,730,50);
}
const quote=(i,who,date,h3,body)=>{const c=el(`<div class="abs p3 news" style="left:75px;top:285px;width:930px"><div class="bar"><b>${who}</b><i>${date}</i></div><h3>${h3}</h3><p>${body}</p></div>`,H(i));from(c,[{y:640,rotationX:40,rotationY:-18,opacity:0},{y:0,rotationX:7,rotationY:-7,opacity:1}],.55,A(i)+.05);tl.to(c,{rotationX:2,rotationY:4,duration:D(i)-.6,ease:"sine.inOut"},A(i)+.6);return c;};
const sweepU=(c,at,d=.5)=>tl.fromTo($("u",c),{backgroundSize:"0% 100%"},{backgroundSize:"100% 100%",duration:d,ease:"power2.inOut",immediateRender:false},at);
{ // 8 UMNO Sabah
  const c=quote(8,"UMNO SABAH","7 Dis 2026","Kenyataan Setiausaha UMNO Sabah","\u201c\u2026<u>sudah tidak mempunyai hubungan keahlian dengan Umno.</u>\u201d<em style='margin-top:16px'>Dipetik oleh Malaysiakini</em>"); $("p",c).style.cssText="font-size:46px;line-height:64px"; sweepU(c,K[8][0]-.4,.8);
}
{ // 9 membership form, still open
  const c=el(`<div class="abs p3" style="left:230px;top:262px;width:620px;height:630px;background:linear-gradient(180deg,#fff,#e6ecf0);color:#0b1016;padding:40px 46px;box-shadow:0 50px 110px rgba(0,0,0,.65)"><div style="font:700 62px/62px Barlow">PERMOHONAN AHLI</div><div style="font:600 24px/40px Mont;color:#68737d">Parti Harapan Rakyat Sabah</div>${["Dihantar","Diproses","Diluluskan"].map((n,i)=>`<div style="display:flex;align-items:center;gap:26px;margin-top:34px;font:700 38px/64px Mont"><i class="bx" style="width:64px;height:64px;border:6px solid #0b1016;display:block;font:700 62px/50px Barlow;text-align:center;color:#ff4530"></i>${n}</div>`).join("")}<div style="position:absolute;left:46px;bottom:26px;font:600 20px/1 Mont;color:#68737d">*ilustrasi. Status setakat 9 Dis 2026, The Star</div></div>`,H(9));
  from(c,[{y:640,rotationZ:12},{y:0,rotationZ:-2}],.55,A(9)+.05); const b=$$(".bx",c); b[0].innerHTML="<s style='text-decoration:none'>\u2713</s>"; b[0].style.color="#1f8a5b"; pop($("s",b[0]),A(9)+.9,.3);
  const s=el(`<div class="stamp" style="left:395px;top:668px;font-size:112px;background:rgba(255,255,255,.95)">BELUM</div>`,H(9)); slam(s,K[9][0]+.05,-8); shake(K[9][0]+.05,1); burst(K[9][0]+.05,560,740,40);
}
const phone=i=>el(`<div class="abs p3 phone" style="left:340px;top:255px"><div class="scr"><div class="top">TRANSKRIP TULAR</div>${[["",0,3],["",1,2],["",0,4],["",1,2]].map(([,s,n])=>`<div class="msg ${s?"r":""}">${[...Array(n)].map((_,k)=>`<span style="display:block;height:13px;margin:7px 0;width:${150+((k*67+n*31)%90)}px;background:${s?"#b98a1c":"#9fabb7"};border-radius:6px"></span>`).join("")}</div>`).join("")}<div class="nt">*ilustrasi, kandungan disembunyikan</div></div></div>`,H(i));
{ // 10 transcript spreads
  const ph=phone(10); $(".nt",ph).style.fontSize="16px"; tl.fromTo(ph,{y:700,rotationY:-60,rotationX:20},{y:0,rotationY:-14,rotationX:4,duration:.6,immediateRender:false},A(10)+.05).to(ph,{rotationY:10,rotationX:0,duration:D(10)-.65,ease:"sine.inOut"},A(10)+.65);
  $$(".msg",ph).forEach((m,i)=>pop(m,A(10)+.6+i*.55,.3)); const t=K[10][1];
  [["DIKONGSI",60,330],["DIDAKWA",790,420],["TULAR",80,720]].forEach(([n,x,y],i)=>{const e=el(`<div class="abs buzz" style="left:${x}px;top:${y}px;background:${i==1?"#ffc533;color:#0b1016":"#ff4530"}">${n}</div>`,H(10));pop(e,t+i*.35,.35);});
}
{ // 11 stamped
  const ph=phone(11); $(".nt",ph).style.fontSize="16px"; tl.fromTo(ph,{rotationY:10},{rotationY:-6,duration:D(11),ease:"sine.inOut",immediateRender:false},A(11)); const t=K[11][0]; tl.fromTo($(".scr",ph),{filter:"grayscale(0) brightness(1)"},{filter:"grayscale(1) brightness(.6)",duration:.2,immediateRender:false},t+.1);
  const s=el(`<div class="stamp" style="left:130px;top:490px;font-size:128px;background:rgba(255,255,255,.95)">BELUM DISAHKAN</div>`,H(11)); slam(s,t+.1,-8); shake(t+.1,1.4); burst(t+.1,540,570,60);
}
{ shake(K[12][1]+.05,.9); burst(K[12][1]+.05,800,520,36); } // 12 board (3D)
{ [0,1].forEach(j=>shake(K[13][j]+.03,.5)); } // 13 empty chairs (3D)
{ // 14 money freezes (3D)
  shake(K[14][1]+.05,1.2); burst(K[14][1]+.05,540,560,60); tl.set("#flash",{opacity:.35},K[14][1]+.03).to("#flash",{opacity:0,duration:.3,ease:"power2.out"},K[14][1]+.06);
}
{ // 15 a blank registration certificate: stamped, torn in two
  const L=`<div style="position:absolute;inset:0;background:linear-gradient(180deg,#fff,#e6ecf0);color:#0b1016;padding:40px 48px"><div style="font:700 64px/64px Barlow">SIJIL PENDAFTARAN</div><div style="font:600 25px/40px Mont;color:#68737d">Parti politik</div><div style="margin-top:34px;border-bottom:7px dashed #ff4530;height:60px;font:600 24px/60px Mont;color:#8a949d">Nama parti</div>${[94,86,92,60].map(w=>`<div style="height:13px;margin-top:29px;width:${w}%;background:#aeb9c2;border-radius:6px"></div>`).join("")}<div style="position:absolute;right:44px;bottom:60px;width:110px;height:110px;border-radius:50%;border:8px double #aeb9c2"></div><div style="position:absolute;left:48px;bottom:24px;font:600 19px/1 Mont;color:#68737d">*ilustrasi</div></div>`;
  const z="polygon(0 0,52% 0,47% 12%,55% 25%,46% 40%,54% 55%,47% 70%,55% 84%,49% 100%,0 100%)",y="polygon(52% 0,100% 0,100% 100%,49% 100%,55% 84%,47% 70%,54% 55%,46% 40%,55% 25%,47% 12%)",t=K[15][1];
  const w=el(`<div class="abs p3" style="left:270px;top:265px;width:540px;height:620px;filter:drop-shadow(0 40px 60px rgba(0,0,0,.6))"><div class="abs hf" style="inset:0;clip-path:${z}">${L}</div><div class="abs hf" style="inset:0;clip-path:${y}">${L}</div><div class="abs wh" style="inset:0">${L}</div></div>`,H(15)); tl.set($(".wh",w),{opacity:0},t+.45);
  from(w,[{y:640,rotationZ:-14},{y:0,rotationZ:-3}],.6,A(15)+.03); tl.to(w,{rotationZ:0,duration:1.2,ease:"sine.inOut"},A(15)+.65);
  const s=el(`<div class="stamp" style="left:345px;top:520px;font-size:150px;background:rgba(255,255,255,.94)">BATAL</div>`,H(15)); slam(s,t+.08,-9); shake(t+.08,1.6); burst(t+.08,540,600,70);
  const h=$$(".hf",w); tl.to(h[0],{x:-85,rotation:-7,y:22,duration:.5},t+.45).to(h[1],{x:85,rotation:7,y:34,duration:.5},t+.45);
}
{ // 16 lights go out in the party hall (3D), headline lines land on their words
  [0,1].forEach(j=>{shake(K[16][j]+.05,1.7);burst(K[16][j]+.05,540,j?760:420,30);});
  const h=$$(".hl span",shots[16].e); h.forEach((e,j)=>{tl.fromTo(e,{opacity:0},{opacity:1,duration:.01,immediateRender:false},K[16][j]-.05);tl.fromTo(e,{scale:1.5},{scale:1,duration:.2,ease:"power4.in",immediateRender:false},K[16][j]-.05);});
}
{ // 18 comment pill
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 72px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7)">KOMEN DI BAWAH</div>`,shots[18].e); pop(p,STORY.end+.75,.35); gsap.set(p,{zIndex:5}); tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:3,ease:"sine.inOut"},STORY.end+1.1);
}
// ---------- map: Borneo, Tawau and Tarakan (Natural Earth 1:10m), drawn by film time
let GEO=null; window.MAPREADY=fetch("assets/lib/countries-10m.json").then(r=>r.json()).then(w=>{const f=topojson.feature(w,w.objects.countries).features;const near=f.filter(x=>["458","360","096","608"].includes(String(x.id).padStart(3,"0")));
  GEO=near.map(x=>({id:String(x.id).padStart(3,"0"),P:(x.geometry.type=="Polygon"?[x.geometry.coordinates]:x.geometry.coordinates).filter(p=>p[0].some(([a,b])=>a>107&&a<127&&b>-6&&b<10)).map(p=>p.map(r=>r))}));});
function MAP(t,a,b,cv){if(!GEO)return;const x=cv.getContext("2d"),u=Math.max(0,Math.min(1,(t-a)/(b-a))),e=1-Math.pow(1-Math.min(1,(t-a+.2)/1.3),3),z=130+(330-130)*e+30*u,cx=114.6+(117.35-114.6)*e,cy=2.4+(3.8-2.4)*e,X=l=>540+(l-cx)*z,Y=l=>560-(l-cy)*z;
  const g=x.createLinearGradient(0,0,0,1420);g.addColorStop(0,"#071626");g.addColorStop(1,"#0a1c30");x.fillStyle=g;x.fillRect(0,0,1080,1420);x.strokeStyle="rgba(150,190,230,.07)";x.lineWidth=1.5;for(let l=106;l<128;l+=.5){x.beginPath();x.moveTo(X(l),0);x.lineTo(X(l),1420);x.stroke();}for(let l=-8;l<12;l+=.5){x.beginPath();x.moveTo(0,Y(l));x.lineTo(1080,Y(l));x.stroke();}
  for(const c of GEO){x.beginPath();for(const p of c.P)for(const r of p){r.forEach(([l,m],i)=>i?x.lineTo(X(l),Y(m)):x.moveTo(X(l),Y(m)));x.closePath();}x.save();x.shadowColor="rgba(0,0,0,.7)";x.shadowBlur=40;x.shadowOffsetY=18;x.fillStyle={458:"#2b4159",360:"#4a1b18"}[c.id]||"#1a2836";x.fill("evenodd");x.restore();x.strokeStyle=c.id=="360"?"#ff4530":"rgba(200,220,240,.55)";x.lineWidth=c.id=="360"?3.5:2.5;x.stroke();}
  const A0=[117.89,4.25],B0=[117.63,3.3],lab=(s,sz,px,py,c,al)=>{x.globalAlpha=al;x.font=`700 ${sz}px Barlow`;x.textAlign="center";x.fillStyle=c;x.fillText(s,px,py);x.globalAlpha=1;};
  lab("SABAH",66,X(116.45),Y(4.43),"rgba(241,245,248,.34)",e);lab("KALIMANTAN UTARA",56,X(116.6),Y(3.72),"rgba(255,150,130,.42)",e);
  const k=Math.max(0,Math.min(1,(t-K[6][0]+.1)/Math.max(.35,K[6][1]-K[6][0]+.1))),ax=X(A0[0]),ay=Y(A0[1]),bx=X(B0[0]),by=Y(B0[1]),mx=Math.max(ax,bx)+150,my=(ay+by)/2;
  x.strokeStyle="#ffc533";x.lineWidth=8;x.setLineDash([22,16]);x.beginPath();for(let i=0;i<=40*k;i++){const s=i/40,q=(1-s)*(1-s)*ax+2*s*(1-s)*mx+s*s*bx,r=(1-s)*(1-s)*ay+2*s*(1-s)*my+s*s*by;i?x.lineTo(q,r):x.moveTo(q,r);}x.stroke();x.setLineDash([]);
  const pin=(px,py,n,sb,c,at,side)=>{const o=Math.max(0,Math.min(1,(t-at)/.25));if(!o)return;x.globalAlpha=o;const pu=(t*1.3)%1;x.strokeStyle=c;x.lineWidth=5*(1-pu);x.beginPath();x.arc(px,py,18+70*pu,0,7);x.stroke();x.fillStyle=c;x.beginPath();x.arc(px,py,17,0,7);x.fill();x.fillStyle="#fff";x.beginPath();x.arc(px,py,7,0,7);x.fill();
    x.font="700 74px Barlow";const w=x.measureText(n).width+44,lx=side<0?px-w-38:px+38;x.fillStyle=c;x.fillRect(lx,py-48,w,92);x.fillStyle=c=="#ffc533"?"#0b1016":"#fff";x.textAlign="left";x.fillText(n,lx+22,py+25);x.font="600 25px Mont";x.fillStyle="#f1f5f8";x.fillText(sb,lx+4,py+82);x.globalAlpha=1;};
  pin(ax,ay,"TAWAU","Sabah, Malaysia","#ffc533",a+.25,-1);pin(bx,by,"TARAKAN","Ditahan polis Indonesia","#ff4530",K[6][1]-.05,-1);}
// ---------- header, wipes, cut accents
tl.fromTo("#bar b",{scaleX:0.012},{scaleX:1,duration:DUR-1.2,ease:"none"},0);
WIPES.forEach(t=>{tl.set("#slash",{visibility:"visible"},t-.17).fromTo("#slash",{x:-620},{x:1180,duration:.4,ease:"power1.inOut",immediateRender:false},t-.17).set("#slash",{visibility:"hidden"},t+.24);});
S.slice(1).forEach((t,i)=>{ if(!WIPES.includes(t)&&!SHOTS[i+1].cont) tl.fromTo(shots[i+1].pic,{scale:1.16,filter:"brightness(1.7) blur(7px)"},{scale:1,filter:"brightness(1) blur(0px)",duration:.32,immediateRender:false},t); });
// ---------- captions
const caps=$("#caps"), hot=new Set(HOT);
CAPS.forEach(([a,b],i)=>{const e=el(`<div class="cap">${WORDS.slice(a,b+1).map((w,k)=>`<u>${w[2]}</u>`).join("")}</div>`,caps);
  const t0=i?Math.max(WORDS[a][0]-.06,WORDS[a-1][1]-.02):0,t1=i<CAPS.length-1?Math.max(WORDS[b+1][0]-.06,WORDS[b][1]-.02):STORY.end+.75;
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
window.__renderAt=t=>{tl.seek(Math.max(.0001,Math.min(t,DUR-.001)),false);fx(t);const w=WIPES.findIndex(c=>t>=c-.17&&t<c+.24),X=+gsap.getProperty("#slash","x");shots.forEach((q,i)=>{const c=w>=0&&q.a==WIPES[w]?`polygon(0 -60px,${X+415}px -60px,${X+85}px 1980px,0 1980px)`:"none";if(q.e.style.clipPath!=c)q.e.style.clipPath=c;});const[x,y,z]=sh(t);shots.forEach((q,i)=>{if(SHOTS[i].map&&t>=q.a-.2&&t<q.b+.3)MAP(t,q.a,q.b,q.cv);});if(window.ROOM)shots.forEach((q,i)=>{if(!q.room)return;const a=WIPES.includes(q.a)?q.a-.17:q.a,b=WIPES.includes(q.b)?q.b+.24:q.b;if(t>=a-.001&&t<b)ROOM.draw(q.room,t,q.cv);});cam.style.transform=`translate(${x}px,${y}px) scale(${1+z})`;};
if(q.get("layer")=="plate")caps.style.display="none";
if(q.get("layer")=="caps"){$("#plate").style.display=$("#fx").style.display=$("#hdr").style.display=$("#slash").style.display=$("#flash").style.display="none";$("#root").style.background="transparent";document.documentElement.style.background=document.body.style.background="transparent";}
window.__timelines=window.__timelines||{};window.__timelines.main=tl;tl.eventCallback("onUpdate",()=>{});__renderAt(0);
