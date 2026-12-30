const {DUR,S,WIPES,K,SHOTS,CAPS,HOT}=STORY, P="assets/photos/", q=new URLSearchParams(location.search);
const cam=document.getElementById("cam"), $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const tl=gsap.timeline({paused:true,defaults:{ease:"power3.out"}});
// every element waits in its start state: the first fromTo on a property also sets that start value before the timeline runs
const seen=new Map(), rawFromTo=tl.fromTo.bind(tl);
tl.fromTo=(t,a,b,at)=>{ if(b.immediateRender===false) gsap.utils.toArray(t.nodeType||typeof t=="string"||Array.isArray(t)?t:[]).forEach(e=>{const k=seen.get(e)||seen.set(e,new Set()).get(e),v={};for(const p in a)if(!k.has(p)){v[p]=a[p];k.add(p);}if(Object.keys(v).length)gsap.set(e,{...v,...(b.transformOrigin?{transformOrigin:b.transformOrigin}:{})});}); return rawFromTo(t,a,b,at); };
const el=(h,p)=>{const d=document.createElement("div");d.innerHTML=h.trim();const e=d.firstChild;p.appendChild(e);return e;};
if(q.get("scale"))$("#root").style.transform=`scale(${q.get("scale")})`;
// ---------- pictures: [file, background-position, zoom from, zoom to, x drift, dim]
const BG=[["pputra3.jpg","50% 60%",1.18,1.06,0,1],["istana.jpg","skyline",1.0,1.1,-30,2],["istana.jpg","skyline",1.16,1.08,-10,0],["azalina.jpg","50% 0%",1.03,1.13,-14,0],["parlimen.jpg","50% 30%",1.1,1.2,0,1],["parlimen.jpg","40% 50%",1.1,1.2,0,1],["parlimen.jpg","60% 40%",1.2,1.1,0,1],["pputra3.jpg","50% 60%",1.15,1.25,0,1],["parlimen.jpg","40% 40%",1.25,1.15,0,1],["istana.jpg","palace",1.0,1.08,-20,2],["pputra3.jpg","50% 60%",1.05,1.2,0,1],["pputra3.jpg","50% 50%",1.3,1.15,0,1],["istana.jpg","palace",1.12,1.04,0,1],["anwar3.jpg","50% 0%",1.03,1.14,12,0],["pputra3.jpg","50% 50%",1.15,1.28,0,1],null,["parlimen.jpg","50% 50%",1.12,1.2,0,1],["parlimen.jpg","50% 50%",1.2,1.28,0,1]];
const shots=SHOTS.map((s,i)=>{
  const a=S[i],b=S[i+1]??DUR,g=BG[i];
  const e=el(`<div class="shot" id="s${i}"><div class="pic ${g&&g[5]?["","dim","lift"][g[5]]:""}">${g?`<div class="bg" style="background-image:url(${P+g[0]});${g[1]=="palace"?"background-size:2130px auto;background-repeat:no-repeat;background-position:-742px -168px":g[1]=="skyline"?"background-size:3000px auto;background-repeat:no-repeat;background-position:-40px 40px;background-color:#031a2a":"background-position:"+g[1]}"></div>`:""}</div><div class="hero"></div><div class="scrim ${[4,6,8].includes(i)?"hard":""}"></div><div class="txt"><div class="tag">${s.tag.replace("/","&nbsp;/&nbsp;")}</div><div class="hl"><span>${s.h[0]}</span></div><div class="hl h2"><span>${s.h[1]}</span></div></div><div class="rule"></div><div class="cr">Foto&nbsp; /&nbsp; ${s.cr}</div></div>`,cam);
  const IN=WIPES.includes(a)?a-.17:a, OUT=WIPES.includes(b)?b+.24:b; if(i)tl.set(e,{visibility:"visible"},IN);else e.style.visibility="visible"; if(i<SHOTS.length-1)tl.set(e,{visibility:"hidden"},OUT);
  if(g)tl.fromTo($(".bg",e),{scale:g[2],x:0},{scale:g[3],x:g[4],duration:b-a+.05,ease:"none",immediateRender:false},a);
  const H=$$(".hl span",e),T=$(".tag",e),R=$(".rule",e), same=i==17;
  if(i>0){
    tl.fromTo(T,{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:.3,immediateRender:false},a+.02);
    tl.fromTo(H[0],{yPercent:100},{yPercent:0,duration:.38,ease:"power4.out",immediateRender:false},a+.04);
    tl.fromTo(H[1],{yPercent:100},{yPercent:0,duration:.42,ease:"power4.out",immediateRender:false},a+.12);
    tl.fromTo(R,{scaleX:0},{scaleX:1,duration:.7,immediateRender:false},a+.1);
  } else tl.fromTo(e.querySelector(".txt"),{scale:1.07,transformOrigin:"0 50%"},{scale:1,duration:.5},0);
  return {e,pic:$(".pic",e),hero:$(".hero",e),a,b};
});
// fit long headlines to 900 px
document.fonts.ready.then(()=>{ $$(".hl span").forEach(s=>{const r=document.createRange();r.selectNodeContents(s);s.style.display="inline-block";const w=s.offsetWidth;s.style.display="block";if(w>930)s.style.fontSize=172*930/w+"px";});
  $$(".cap").forEach(c=>{c.style.width="auto";const w=c.offsetWidth;c.style.width="1080px";if(w>940)c.style.fontSize=52*940/w+"px";}); document.body.dataset.ready=1; });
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

{ // 0 hook: Anwar in front, calendar lands on "31"
  const an=cut(shots[0].pic,"anwar-cut.png",-60,250,960,1184);
  tl.fromTo(an,{scale:1.1,x:-20},{scale:1.02,x:10,duration:D(0),ease:"none",transformOrigin:"50% 60%"},0);
  const c=cal(H(0),610,330,"DISEMBER","31",1); tl.set(c,{opacity:0},0);
  tl.fromTo(c,{opacity:0,scale:2.4,rotationY:50,rotationZ:16},{opacity:1,scale:1,rotationY:-14,rotationZ:4,duration:.26,ease:"power4.in",immediateRender:false},K.d31-.2);
  tl.to(c,{rotationY:-4,duration:1.2,ease:"sine.out"},K.d31+.06); shake(K.d31+.06,1.3); burst(K.d31+.06,810,560,46);
}
{ // 1 meeting clock
  const c=el(`<svg class="abs" style="left:330px;top:350px;overflow:visible" width="420" height="420" viewBox="-210 -210 420 420"><circle r="200" fill="rgba(3,10,18,.86)" stroke="#f1f5f8" stroke-width="12"/>${[...Array(12)].map((_,i)=>`<circle cx="${Math.sin(i*Math.PI/6)*164}" cy="${-Math.cos(i*Math.PI/6)*164}" r="${i%3?6:10}" fill="#ffc533"/>`).join("")}<path id="arc" fill="none" stroke="#ff4530" stroke-width="22" d="M0 0"/><line id="hh" y1="16" y2="-92" stroke="#f1f5f8" stroke-width="17" stroke-linecap="round"/><line id="mh" y1="22" y2="-142" stroke="#ff4530" stroke-width="11" stroke-linecap="round"/><circle r="15" fill="#ffc533"/></svg>`,H(1));
  from(c,[{scale:.6,opacity:0},{scale:1,opacity:1}],.5,A(1)+.08,"back.out(1.6)");
  const o={h:0}; tl.fromTo(o,{h:0},{h:3.9,duration:2.2,ease:"power2.inOut",immediateRender:false,onUpdate(){const h=o.h,x=8+h;$("#hh").setAttribute("transform",`rotate(${x*30})`);$("#mh").setAttribute("transform",`rotate(${h*360})`);
    const a0=240*Math.PI/180,a1=x*30*Math.PI/180;$("#arc").setAttribute("d",h<.01?"M0 0":`M${Math.sin(a0)*200} ${-Math.cos(a0)*200}A200 200 0 ${a1-a0>Math.PI?1:0} 1 ${Math.sin(a1)*200} ${-Math.cos(a1)*200}`);}},A(1)+.3);
}
{ // 2 pages tear off from 31 to 9
  const c=cal(H(2),340,330,"JANUARI","9",1.12); from(c,[{y:120,opacity:0,rotationX:-30},{y:0,opacity:1,rotationX:0}],.45,A(2)+.05);
  const seq=[["DISEMBER",31],...[1,2,3,4,5,6,7,8].map(n=>["JANUARI",n])];
  seq.forEach(([m,d],i)=>{const p=el(`<div class="pg" style="z-index:${20-i};box-shadow:0 5px 14px rgba(0,0,0,.16)"><h4>${m}</h4><p>${d}</p></div>`,c); gsap.set(p,{z:10-i});
    const t=K.tunggu-.5+i*.115; tl.fromTo(p,{rotationX:0,y:0,x:0,rotationZ:0},{rotationX:105,y:-150,duration:.3,ease:"power2.in",immediateRender:false},t); tl.set(p,{visibility:"hidden"},t+.3);});
  tl.to(c,{scale:1.3,duration:.12,ease:"power3.out"},K.jan9+.42).to(c,{scale:1.16,duration:.5},K.jan9+.54); shake(K.jan9+.45,.9); burst(K.jan9+.45,540,560,50);
}
{ // 3 Azalina: thin frame line that draws round the face
  const f=el(`<svg class="abs" style="left:0;top:0" width="1080" height="920"><path d="M850 300 h120 v120" pathLength="1" fill="none" stroke="#f1f5f8" stroke-width="8" stroke-dasharray="1" /><path d="M230 860 h-120 v-120" pathLength="1" fill="none" stroke="#ffc533" stroke-width="8" stroke-dasharray="1"/></svg>`,H(3));
  tl.fromTo($$("path",f),{strokeDashoffset:1},{strokeDashoffset:0,duration:.7,stagger:.15,immediateRender:false},A(3)+.35);
}
{ // 4 letter page 2, item 5
  const p=paper(H(4),2,980,50,320,[[484,130,314,32],[146,162,702,32]]);
  tl.fromTo(p,{rotationX:46,rotationY:-24,rotationZ:9,y:460,scale:.8},{rotationX:14,rotationY:-9,rotationZ:2.5,y:0,scale:1.12,duration:.75,immediateRender:false},A(4)).to(p,{rotationX:6,rotationY:3,rotationZ:-1,scale:1.24,y:26,duration:D(4)-.75,ease:"sine.inOut"},A(4)+.75);
  const m=$$(".mk",p); tl.fromTo(m[0],{scaleX:0},{scaleX:1,duration:.4,ease:"power2.inOut",immediateRender:false},12.1); tl.fromTo(m[1],{scaleX:0},{scaleX:1,duration:.75,ease:"power2.inOut",immediateRender:false},13.1);
  const s=el(`<div class="stamp" style="left:470px;top:690px;background:rgba(255,255,255,.93)">DITANGGUH</div>`,H(4)); slam(s,K.ditangguh+.12,-7); shake(K.ditangguh+.12,1.1); burst(K.ditangguh+.12,700,750,36);
}
{ // 5 the hall: 191 seats fill up, one per division
  const N=191,rows=8,seats=[];const R=[...Array(rows)].map((_,r)=>170+r*42),sum=R.reduce((a,b)=>a+b);let n=0;
  R.forEach((r,j)=>{const c=j==rows-1?N-n:Math.round(N*r/sum);n+=c;for(let k=0;k<c;k++){const th=Math.PI*(.02+.96*k/(c-1));seats.push([540-Math.cos(th)*r,860-Math.sin(th)*r*1.12,j,k/(c-1)]);}});
  const s=el(`<svg class="abs" style="left:0;top:0;overflow:visible" width="1080" height="940">${seats.map(([x,y])=>`<circle cx="${x}" cy="${y}" r="13" fill="#ff4530"/>`).join("")}</svg>`,H(5));
  const cs=$$("circle",s),ord=seats.map((v,i)=>[v[3]+v[2]*.05,i]).sort((a,b)=>a[0]-b[0]).map(v=>v[1]);
  ord.forEach((i,k)=>tl.fromTo(cs[i],{attr:{r:4},fill:"#33424f"},{attr:{r:13},fill:k%7==3?"#ffc533":"#ff4530",duration:.22,ease:"back.out(2.5)",immediateRender:false},A(5)+.25+k*.0062));
  const c=el(`<div class="abs" style="left:340px;width:400px;top:705px;text-align:center"><div class="n" style="font:700 170px/150px Barlow">0</div><div style="font:700 25px/30px Mont;color:#ffc533;letter-spacing:1px">BAHAGIAN UMNO</div></div>`,H(5));
  const o={v:0};tl.fromTo(o,{v:0},{v:191,duration:1.35,ease:"power1.inOut",immediateRender:false,onUpdate(){$(".n",c).textContent=Math.round(o.v)}},A(5)+.2);
  const pl=el(`<div class="pill" style="left:75px;top:262px">Notis dah dihantar ke 191 Bahagian</div>`,H(5)); pop(pl,A(5)+1.5,.35);
}
{ // 6 letterhead flies in
  const p=paper(H(6),1,860,110,270,[[312,205,656,32]]);
  tl.fromTo(p,{rotationY:80,rotationX:20,x:700,z:-500},{rotationY:-13,rotationX:9,x:0,z:0,duration:.6,immediateRender:false},A(6)).to(p,{rotationY:5,rotationX:3,z:90,duration:D(6)-.55,ease:"sine.inOut"},A(6)+.6);
  tl.fromTo($(".mk",p),{scaleX:0},{scaleX:1,duration:.5,ease:"power2.inOut",immediateRender:false},A(6)+.75);
}
{ // 7 two posts
  [["zahid-cut.png","TIMBALAN PM",75,K.tpm,"50% 0%","contain"],["zambry.jpg","MENTERI PEND. TINGGI",555,K.kpt,"50% 10%","cover"]].forEach(([f,l,x,t,pos,sz],i)=>{
    const c=el(`<div class="card p3" style="left:${x}px;top:275px;width:450px;height:590px"><div class="ph" style="background:url(${P+f}) ${pos}/${sz=="contain"?"auto 540px":"cover"} no-repeat,linear-gradient(160deg,#30475c,#0d1722)"></div><div class="ft">${l}</div></div>`,H(7));
    from(c,[{y:700,rotationY:i?-40:40},{y:0,rotationY:i?-5:5}],.55,A(7)+i*.12); tl.to(c,{rotationY:i?3:-3,duration:2.4,ease:"sine.inOut"},A(7)+.7);
    tl.fromTo($(".ph",c),{filter:"grayscale(0) brightness(1)"},{filter:"grayscale(1) brightness(.6)",duration:.2,immediateRender:false},t+.18);
    const s=el(`<div class="stamp" style="left:${x+58}px;top:${655+i*8}px;font-size:66px;border-width:8px;background:rgba(3,10,18,.86)">DIGUGURKAN</div>`,H(7)); slam(s,t+.2,i?6:-7); shake(t+.2,.8); burst(t+.2,x+225,700,26);});
}
{ // 8 letter page 1 macro: item 4
  const p=paper(H(8),1,1700,-285,-1270,[[218,1392,908,31,""],[140,1424,985,31,""],[140,1456,190,31,"r"]]);
  gsap.set(p,{transformOrigin:"48% 80%"}); tl.fromTo(p,{scale:.5,rotationX:34,rotationZ:-9},{scale:.64,rotationX:12,rotationZ:-3,duration:.55,immediateRender:false},A(8)).to(p,{scale:.72,rotationX:5,rotationZ:.6,duration:D(8)-.55,ease:"sine.inOut"},A(8)+.55);
  const m=$$(".mk",p);[23.0,23.4,K.quo-.05].forEach((t,i)=>tl.fromTo(m[i],{scaleX:0},{scaleX:1,duration:i==2?.28:.42,ease:"power2.inOut",immediateRender:false},t));
}
{ // 10 Anwar and Perdana Putra
  const an=cut(shots[10].pic,"anwar-cut.png",60,235,960,1184); tl.fromTo(an,{x:160,scale:1.02},{x:0,scale:1.04,duration:.6,immediateRender:false},A(10)).to(an,{scale:1.1,x:-22,duration:D(10)-.6,ease:"none"},A(10)+.6);
}
{ // 11 the deadline: calendar with a countdown ring
  const g=el(`<svg class="abs" style="left:220px;top:250px;overflow:visible" width="640" height="640" viewBox="-320 -320 640 640"><circle r="300" fill="none" stroke="rgba(255,255,255,.18)" stroke-width="14"/><circle r="300" fill="none" stroke="#ff4530" stroke-width="14" pathLength="1" stroke-dasharray="1" transform="rotate(-90)"/></svg>`,H(11));
  tl.fromTo($$("circle",g)[1],{strokeDashoffset:1},{strokeDashoffset:0,duration:2.2,ease:"power1.inOut",immediateRender:false},A(11)+.2);
  const c=cal(H(11),340,350,"DISEMBER","31",1); from(c,[{rotationY:-90,scale:.8},{rotationY:0,scale:1}],.5,A(11)+.05); tl.to(c,{scale:1.12,duration:.1},K.d31b+.05).to(c,{scale:1,duration:.4},K.d31b+.15); shake(K.d31b+.1,.7);
}
{ // 12 timeline 31 Dec to early Jan
  const g=el(`<div class="abs" style="inset:0"><div class="abs ln" style="left:235px;top:560px;width:610px;height:10px;background:linear-gradient(90deg,#ff4530,#ffc533);transform-origin:0 50%"></div>
   <div class="abs nd" style="left:100px;top:430px;width:270px;height:270px;border-radius:50%;background:#030a12;border:11px solid #ff4530;text-align:center;font:700 122px/150px Barlow;padding-top:22px">31<div style="font:700 28px/30px Mont">DISEMBER</div></div>
   <div class="abs nd" style="left:710px;top:430px;width:270px;height:270px;border-radius:50%;background:#030a12;border:11px solid #ffc533;text-align:center;font:700 92px/150px Barlow;padding-top:22px">AWAL<div style="font:700 28px/30px Mont">JANUARI</div></div>
   <div class="lbl" style="left:100px;width:270px;text-align:center;top:730px">Tarikh akhir</div><div class="lbl" style="left:690px;width:310px;text-align:center;top:730px;color:#ffc533">Angkat sumpah</div></div>`,H(12));
  const nd=$$(".nd",g),lb=$$(".lbl",g); pop(nd[0],A(12)+.05,.4); pop(lb[0],A(12)+.15,.4); tl.fromTo($(".ln",g),{scaleX:0},{scaleX:1,duration:.8,ease:"power2.inOut",immediateRender:false},A(12)+.35); pop(nd[1],K.sumpah,.45); pop(lb[1],K.sumpah+.1,.4); burst(K.sumpah+.1,845,565,30);
}
{ // 13 waiting for an answer
  const c=el(`<div class="abs" style="right:45px;top:690px;width:264px;height:132px;border-radius:34px 34px 6px 34px;background:var(--red);display:flex;align-items:center;justify-content:center;gap:24px">${"<i style='width:34px;height:34px;border-radius:50%;background:#fff'></i>".repeat(3)}</div>`,H(13));
  pop(c,K.tiada-.1,.4); $$("i",c).forEach((d,i)=>{for(let k=0;k<3;k++)tl.fromTo(d,{y:0},{y:-24,duration:.16,yoyo:true,repeat:1,ease:"sine.inOut",immediateRender:false},K.tiada+.35+k*.6+i*.12)});
}
{ // 14 resignation letter: stamped, then torn in two
  const L=`<div style="position:absolute;inset:0;background:linear-gradient(180deg,#fff,#e6ecf0);color:#0b1016;padding:46px 48px"><div style="font:700 60px/60px Barlow">PELETAKAN JAWATAN</div><div style="font:700 26px/40px Mont;color:#68737d">Menteri Barisan Nasional</div>${[94,86,92,60,90,74,40].map(w=>`<div style="height:13px;margin-top:29px;width:${w}%;background:#aeb9c2;border-radius:6px"></div>`).join("")}</div>`;
  const z="polygon(0 0,52% 0,47% 12%,55% 25%,46% 40%,54% 55%,47% 70%,55% 84%,49% 100%,0 100%)",y="polygon(52% 0,100% 0,100% 100%,49% 100%,55% 84%,47% 70%,54% 55%,46% 40%,55% 25%,47% 12%)";
  const w=el(`<div class="abs p3" style="left:270px;top:265px;width:540px;height:620px;filter:drop-shadow(0 40px 60px rgba(0,0,0,.6))"><div class="abs hf" style="inset:0;clip-path:${z}">${L}</div><div class="abs hf" style="inset:0;clip-path:${y}">${L}</div><div class="abs wh" style="inset:0">${L}</div></div>`,H(14)); tl.set($(".wh",w),{visibility:"hidden"},K.terbatal+.5);
  from(w,[{y:600,rotationZ:-14},{y:0,rotationZ:-3}],.6,A(14)+.03); tl.to(w,{rotationZ:0,duration:1.2,ease:"sine.inOut"},A(14)+.65);
  const s=el(`<div class="stamp" style="left:300px;top:510px;font-size:130px;background:rgba(255,255,255,.94)">TERBATAL</div>`,H(14)); slam(s,K.terbatal+.1,-9); shake(K.terbatal+.1,1.4); burst(K.terbatal+.1,540,590,60);
  const h=$$(".hf",w); tl.to(h[0],{x:-85,rotation:-7,y:22,duration:.55},K.terbatal+.5).to(h[1],{x:85,rotation:7,y:34,duration:.55},K.terbatal+.5);
}
{ // 15 collision
  const pic=shots[15].pic; const l=el(`<div class="abs" style="inset:0;clip-path:polygon(0 0,58% 0,42% 100%,0 100%)"><div class="bg" style="right:300px;background-image:url(${P}pputra3.jpg);background-position:50% 60%;filter:brightness(.6) saturate(.8)"></div></div>`,pic), r=el(`<div class="abs" style="inset:0;clip-path:polygon(58% 0,100% 0,100% 100%,42% 100%)"><div class="bg" style="left:300px;background-image:url(${P}istana.jpg);background-position:12% 0%;filter:brightness(.55) saturate(.8)"></div></div>`,pic);
  from(l,[{xPercent:-40},{xPercent:0}],.5,A(15)); from(r,[{xPercent:40},{xPercent:0}],.5,A(15));
  const a=cal(H(15),110,390,"DISEMBER","31",1), b=cal(H(15),570,390,"JANUARI","9",1), t=K.tembung;
  tl.fromTo(a,{x:-600,rotationY:40},{x:-60,rotationY:22,duration:.5,immediateRender:false},A(15)+.1).to(a,{x:-110,duration:t-A(15)-.76,ease:"sine.inOut"},A(15)+.6).to(a,{x:42,rotationY:-10,duration:.16,ease:"power4.in"},t-.12).to(a,{x:-34,rotationZ:-9,rotationY:16,y:20,duration:.7,ease:"elastic.out(1,.5)"},t+.05);
  tl.fromTo(b,{x:600,rotationY:-40},{x:60,rotationY:-22,duration:.5,immediateRender:false},A(15)+.1).to(b,{x:110,duration:t-A(15)-.76,ease:"sine.inOut"},A(15)+.6).to(b,{x:-42,rotationY:10,duration:.16,ease:"power4.in"},t-.12).to(b,{x:34,rotationZ:9,rotationY:-16,y:20,duration:.7,ease:"elastic.out(1,.5)"},t+.05);
  shake(t+.04,2.4); burst(t+.04,540,600,150,1.7); tl.set("#flash",{opacity:.45},t+.03).to("#flash",{opacity:0,duration:.3,ease:"power2.out"},t+.05);
  [["KERAJAAN",75,"left","#ff4530"],["UMNO",75,"right","#ffc533"]].forEach(([n,x,sd,c],i)=>{const e=el(`<div class="abs" style="${sd}:${x}px;top:272px;font:700 72px/1 Barlow;color:${c};text-shadow:0 4px 20px #000">${n}</div>`,H(15));from(e,[{opacity:0,y:30},{opacity:1,y:0}],.35,A(15)+.35+i*.1);});
}
{ // 16+17 the vote: same two cards run through both shots
  const mk=(h,first)=>[["A","TUNGGU","PAU Khas UMNO","9 JANUARI","#ff4530",75],["B","TERUS","Majlis Angkat Sumpah","AWAL JANUARI","#ffc533",555]].map(([L,t1,t2,t3,c,x])=>el(`<div class="abs p3" style="left:${x}px;top:285px;width:450px;height:580px;background:rgba(5,14,24,.88);border:6px solid ${c};border-radius:26px;text-align:center;box-shadow:0 0 0 ${c}"><div style="font:700 290px/300px Barlow;color:${c}">${L}</div><div style="font:700 80px/84px Barlow">${t1}</div><div style="font:600 27px/50px Mont;color:#c5d0da">${t2}</div><div style="display:inline-block;margin-top:12px;background:${c};color:${L=="A"?"#fff":"#0b1016"};font:700 44px/68px Barlow;padding:0 26px">${t3}</div></div>`,h));
  const [a,b]=mk(H(16)); from(a,[{y:760,rotationY:30},{y:0,rotationY:0}],.55,A(16)+.05); from(b,[{y:760,rotationY:-30},{y:0,rotationY:0}],.55,A(16)+.16);
  const on=(e,o,c,t)=>{tl.to(e,{scale:1.05,boxShadow:`0 0 90px ${c}`,opacity:1,duration:.25},t);tl.to(o,{scale:.94,opacity:.38,boxShadow:"0 0 0px rgba(0,0,0,0)",duration:.3},t);};
  on(a,b,"#ff4530cc",K.a); shake(K.a+.05,.6);
  const [c,d]=mk(H(17)); tl.set(c,{scale:1.05,boxShadow:"0 0 90px #ff4530cc"},A(17)).set(d,{scale:.94,opacity:.38},A(17)); on(d,c,"#ffc533cc",K.b); shake(K.b+.05,.6);
  tl.to([c,d],{scale:1,opacity:1,boxShadow:"0 0 50px rgba(255,255,255,.22)",duration:.3},K.asal);
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 78px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7)">KOMEN A ATAU B</div>`,shots[17].e); pop(p,K.end+.02,.35); gsap.set(p,{zIndex:5});
  tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:3,ease:"sine.inOut"},K.end+.35);
}
// ---------- header, wipes, cut accents
tl.fromTo("#bar b",{scaleX:0.012},{scaleX:1,duration:DUR-1.2,ease:"none"},0);
WIPES.forEach(t=>{tl.set("#slash",{visibility:"visible"},t-.17).fromTo("#slash",{x:-620},{x:1180,duration:.4,ease:"power1.inOut",immediateRender:false},t-.17).set("#slash",{visibility:"hidden"},t+.24);});
S.slice(1).forEach((t,i)=>{ if(!WIPES.includes(t)&&i+1!=17) tl.fromTo(shots[i+1].pic,{scale:1.16,filter:"brightness(1.7) blur(7px)"},{scale:1,filter:"brightness(1) blur(0px)",duration:.32,immediateRender:false},t); });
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
window.__renderAt=t=>{tl.seek(Math.max(.0001,Math.min(t,DUR-.001)),false);fx(t);const w=WIPES.findIndex(c=>t>=c-.17&&t<c+.24),X=+gsap.getProperty("#slash","x");shots.forEach((q,i)=>{const c=w>=0&&q.a==WIPES[w]?`polygon(0 -60px,${X+415}px -60px,${X+85}px 1980px,0 1980px)`:"none";if(q.e.style.clipPath!=c)q.e.style.clipPath=c;});const[x,y,z]=sh(t);cam.style.transform=`translate(${x}px,${y}px) scale(${1+z})`;};
if(q.get("layer")=="plate")caps.style.display="none";
if(q.get("layer")=="caps"){$("#plate").style.display=$("#fx").style.display=$("#hdr").style.display=$("#slash").style.display=$("#flash").style.display="none";$("#root").style.background="transparent";document.documentElement.style.background=document.body.style.background="transparent";}
window.__timelines=window.__timelines||{};window.__timelines.main=tl;tl.eventCallback("onUpdate",()=>{});__renderAt(0);
