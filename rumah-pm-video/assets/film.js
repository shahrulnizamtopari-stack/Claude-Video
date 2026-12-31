const {DUR,S,WIPES,K,SHOTS,CAPS,HOT}=STORY, P="assets/photos/", q=new URLSearchParams(location.search);
const cam=document.getElementById("cam"), $=(s,r=document)=>r.querySelector(s), $$=(s,r=document)=>[...r.querySelectorAll(s)];
const tl=gsap.timeline({paused:true,defaults:{ease:"power3.out"}});
// every element waits in its start state: the first fromTo on a property also sets that start value before the timeline runs
const seen=new Map(), rawFromTo=tl.fromTo.bind(tl);
tl.fromTo=(t,a,b,at)=>{ if(b.immediateRender===false) gsap.utils.toArray(t.nodeType||typeof t=="string"||Array.isArray(t)?t:[]).forEach(e=>{const k=seen.get(e)||seen.set(e,new Set()).get(e),v={};for(const p in a)if(!k.has(p)){v[p]=a[p];k.add(p);}if(Object.keys(v).length)gsap.set(e,{...v,...(b.transformOrigin?{transformOrigin:b.transformOrigin}:{})});}); return rawFromTo(t,a,b,at); };
const el=(h,p)=>{const d=document.createElement("div");d.innerHTML=h.trim();const e=d.firstChild;p.appendChild(e);return e;};
if(q.get("scale"))$("#root").style.transform=`scale(${q.get("scale")})`;
const shots=SHOTS.map((s,i)=>{
  const a=S[i],b=S[i+1]??DUR,g=s.bg, cr=s.cr;
  const e=el(`<div class="shot ${s.vid?"v"+s.vid[5]:""}" id="s${i}"><div class="pic ${g&&g[5]?["","dim","lift"][g[5]]:""}">${g?`<div class="bg" style="background-image:url(${P+g[0]});${g[1]=="palace"?"background-size:2130px auto;background-repeat:no-repeat;background-position:-742px -168px":g[1]=="skyline"?"background-size:3000px auto;background-repeat:no-repeat;background-position:-40px 40px;background-color:#031a2a":"background-position:"+g[1]}"></div>`:""}${s.map||s.vid?`<canvas width="1080" height="1420" style="position:absolute;left:0;top:0"></canvas>`:""}</div><div class="hero"></div><div class="scrim ${s.hard?"hard":""}"></div><div class="txt"><div class="tag">${s.tag.replace("/","&nbsp;/&nbsp;")}</div><div class="hl"><span>${s.h[0]}</span></div><div class="hl h2"><span>${s.h[1]}</span></div></div><div class="rule"></div><div class="cr">${cr}</div></div>`,cam);
  const IN=WIPES.includes(a)?a-.17:a, OUT=WIPES.includes(b)?b+.24:b; if(i)tl.set(e,{visibility:"visible"},IN);else e.style.visibility="visible"; if(i<SHOTS.length-1)tl.set(e,{visibility:"hidden"},OUT);
  if(g)tl.fromTo($(".bg",e),{scale:g[2],x:0},{scale:g[3],x:g[4],duration:b-a+.05,ease:"none",immediateRender:false},a);
  const H=$$(".hl span",e),T=$(".tag",e),R=$(".rule",e);
  if(i>0){
    tl.fromTo(T,{clipPath:"inset(0 100% 0 0)"},{clipPath:"inset(0 0% 0 0)",duration:.3,immediateRender:false},a+.02);
    tl.fromTo(H[0],{yPercent:100},{yPercent:0,duration:.38,ease:"power4.out",immediateRender:false},a+.04);
    tl.fromTo(H[1],{yPercent:100},{yPercent:0,duration:.42,ease:"power4.out",immediateRender:false},a+.12);
    tl.fromTo(R,{scaleX:0},{scaleX:1,duration:.7,immediateRender:false},a+.1);
  } else tl.fromTo(e.querySelector(".txt"),{scale:1.015,transformOrigin:"0 50%"},{scale:1,duration:.5},0);
  return {map:s.map,vid:s.vid,cv:$("canvas",e),e,pic:$(".pic",e),hero:$(".hero",e),a,b};
});
// fit long headlines to 900 px
document.fonts.ready.then(()=>{ $$(".hl span").forEach(s=>{const r=document.createRange();r.selectNodeContents(s);s.style.display="inline-block";const w=s.offsetWidth;s.style.display="block";if(w>930)s.style.fontSize=172*930/w+"px";});
  $$(".cap").forEach(c=>{c.style.width="auto";const w=c.offsetWidth;c.style.width="1080px";if(w>940)c.style.fontSize=52*940/w+"px";}); const go=()=>window.MAP?Promise.all([MAP.ready,...clips]).then(()=>{__renderAt(0);document.body.dataset.ready=1;}):setTimeout(go,30);go(); });
// ---------- parts
function cal(p,x,y,m,d,s=1){const c=el(`<div class="cal" style="left:${x}px;top:${y}px"><div class="pg base"><h4>${m}</h4><p>${d}</p></div><i class="ring" style="left:90px"></i><i class="ring" style="left:290px"></i></div>`,p);gsap.set(c,{scale:s});return c;}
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
// ---------- real footage: one jpeg per film frame (assets/clip/<name>/001.jpg ...), drawn by film time; the last frame holds
const CL={},clips=[]; SHOTS.forEach(s=>{if(!s.vid||CL[s.vid[0]])return;const a=CL[s.vid[0]]=[];for(let i=1;i<=s.vid[1];i++){const m=new Image();m.src=`assets/clip/${s.vid[0]}/${String(i).padStart(3,"0")}.jpg`;a.push(m);clips.push(m.decode());}});
function vdraw(s,t){const [n,N,f0,z0,z1]=s.vid,x=s.cv.getContext("2d"),lead=WIPES.includes(s.a)?.17:0,f=Math.max(0,Math.min(N-1,f0-1+Math.floor((t-s.a+lead)*30+.01))),k=Math.max(0,Math.min(1,(t-s.a)/(s.b-s.a))),z=z0+(z1-z0)*k,m=CL[n][f],w=1080*z,h=830*z,y=120;
  x.fillStyle="#030a12";x.fillRect(0,0,1080,1420);x.drawImage(m,(1080-w)/2,y-(h-830)*.3,w,h);x.fillRect(0,0,1080,y);
  const g=x.createLinearGradient(0,y,0,y+150);g.addColorStop(0,"rgba(3,10,18,1)");g.addColorStop(1,"rgba(3,10,18,0)");x.fillStyle=g;x.fillRect(0,y,1080,150);
  const q=x.createLinearGradient(0,800,0,950);q.addColorStop(0,"rgba(3,10,18,0)");q.addColorStop(1,"rgba(3,10,18,1)");x.fillStyle=q;x.fillRect(0,800,1080,150);x.fillStyle="#030a12";x.fillRect(0,949,1080,471);}
const yr=(i,t,txt="ARKIB 2019")=>{const e=el(`<div class="abs yr">${txt}</div>`,H(i));from(e,[{x:-420},{x:0}],.35,t);return e;};
const card=(h,f,pos,x,y,w,hh,n,r,c="var(--red)",fg="#fff")=>el(`<div class="card p3" style="left:${x}px;top:${y}px;width:${w}px;height:${hh}px"><div class="ph" style="background:url(${P+f}) ${pos}/cover no-repeat #16222f"></div><div class="ft" style="background:${c};color:${fg};font-size:62px;line-height:68px;padding:8px 0 14px">${n}<div style="font:700 26px/30px Mont;letter-spacing:.4px">${r}</div></div></div>`,h);
{ // 0 the new prime minister, counting his days
  const p=el(`<div class="abs p3" style="left:700px;top:560px;width:310px;height:310px;background:var(--red);text-align:center;box-shadow:0 30px 70px rgba(0,0,0,.6)"><div class="n" style="font:700 230px/205px Barlow">1</div><div style="font:700 60px/62px Barlow">HARI JADI PM</div></div>`,H(0)); slam(p,.3,4); shake(.3,.9); burst(.3,855,715,36,.9);
  const o={d:1}; tl.fromTo(o,{d:1},{d:21,duration:1.25,ease:"power2.inOut",immediateRender:false,onUpdate(){$(".n",p).textContent=Math.round(o.d);}},.55); tl.to(p,{scale:1.14,duration:.1},K.minggu+.04).to(p,{scale:1,duration:.4},K.minggu+.14); shake(K.minggu+.04,.7);
}
{ // 1 hotel (3D)
  shake(3.46,.5); shake(4.86,.6);
}
{ // 2 the glance
  yr(2,A(2)+.15); const n=el(`<div class="abs" style="left:75px;top:796px;background:#f1f5f8;color:#0b1016;padding:14px 24px 16px"><div style="font:700 66px/64px Barlow">BENJAMIN NETANYAHU</div><div style="font:700 28px/34px Mont;color:#c2331f">Bekas Perdana Menteri Israel</div></div>`,H(2)); from(n,[{x:-900},{x:0}],.36,6.0); shake(K.keluar+.06,1.2);
}
{ // 3 sworn in: date, then both faces
  const c=cal(H(3),340,330,"DISEMBER","10",1.05); from(c,[{y:-520,rotationX:-50},{y:0,rotationX:0}],.32,A(3)+.02,"back.out(1.4)"); shake(K.dis10+.06,.9); burst(K.dis10+.06,540,560,40); tl.to(c,{y:-700,rotationX:40,duration:.3,ease:"power2.in"},K.eisen-.24);
  const a=card(H(3),"eisen-kad.jpg","50% 0%",75,265,450,600,"GADI EISENKOT","PM BAHARU"), b=card(H(3),"netan-kad.jpg","50% 0%",555,265,450,600,"NETANYAHU","BEKAS PM","#5a6670");
  from(a,[{x:-640,rotationY:50},{x:0,rotationY:5}],.42,K.eisen-.1); shake(K.eisen+.1,.7); tl.to(a,{rotationY:-3,duration:3.2,ease:"sine.inOut"},K.eisen+.4);
  const v=el(`<div class="abs" style="left:560px;top:300px;width:440px;text-align:center"><div style="font:700 34px/1.2 Mont;color:#c5d0da">UNDIAN KNESSET</div><div style="font:700 210px/230px Barlow;white-space:nowrap"><span style="color:var(--yel)">58</span><span style="font-size:110px;vertical-align:30px;margin:0 6px;color:#8a96a2">\u2013</span><span>50</span></div></div>`,H(3)); pop(v,10.4,.35); shake(K.sumpah,.6); tl.to(v,{opacity:0,scale:.6,duration:.16},K.netan-.2);
  from(b,[{x:640,rotationY:-50},{x:0,rotationY:-5}],.42,K.netan-.12); shake(K.netan+.1,.7); tl.fromTo($(".ph",b),{filter:"grayscale(0) brightness(1)"},{filter:"grayscale(1) brightness(.62)",duration:.2,immediateRender:false},K.ganti); stamp(H(3),622,590,100,"DIGANTI",K.ganti+.05,-7,"background:rgba(255,255,255,.94)"); shake(K.ganti+.05,1.2); burst(K.ganti+.05,780,520,36);
}
{ // 4 dive to Balfour
  shake(14.64,1.0); shake(K.scaf,.5); const s=stamp(H(4),300,760,112,"SEJAK 2021",K.sejak+.08,-4,"background:rgba(3,10,18,.9)"); shake(K.sejak+.08,1.2); burst(K.sejak+.08,540,820,40);
}
{ // 5 the temporary apartment
  shake(K.apt+.1,.5); shake(K.sini,1.1);
}
{ // 6 the deal
  yr(6,A(6)+.12); const s=stamp(H(6),650,300,92,"SETUJU",K.setuju+.1,7,"color:#fff;border-color:#fff;background:rgba(18,140,80,.92)"); shake(K.setuju+.1,1.0); burst(K.setuju+.1,800,360,30,.8);
  tl.fromTo(shots[6].cv,{filter:"brightness(1) blur(0px)"},{filter:"brightness(.42) blur(5px)",duration:.25,immediateRender:false},K.jan10-.42);
  const c=cal(H(6),340,405,"JANUARI","10",.94); tl.set(c,{opacity:0},0).set(c,{opacity:1},K.jan10-.35); from(c,[{y:640,rotationX:70},{y:0,rotationX:0}],.36,K.jan10-.36,"back.out(1.3)"); tl.to($(".yr",H(6)),{x:-460,duration:.2},K.jan10-.4); shake(K.jan10,1.1); burst(K.jan10,540,620,50); tl.to(c,{scale:1.02,duration:1.3,ease:"sine.out"},K.jan10+.05);
  tl.to(s,{opacity:0,duration:.12},K.jan10-.4);
  const w=el(`<div class="abs" style="left:0;width:1080px;top:270px;text-align:center"><span class="warn" style="display:inline-block;font-size:62px">DIA KELUAR</span></div>`,H(6)); pop(w,27.72,.35);
}
{ // 7 now he wants to wait
  yr(7,A(7)+.12); stamp(H(7),560,730,120,"TUNGGU DULU",K.tunggu-.04,-6,"background:rgba(3,10,18,.88);left:auto;right:75px"); shake(K.tunggu-.04,1.3);
}
{ // 8 how far is that house
  shake(31.98,.7); shake(K.jauh,1.0);
  const d=el(`<div class="abs" style="left:0;width:1080px;top:640px;text-align:center;font:700 110px/118px Barlow;color:var(--yel);-webkit-text-stroke:14px #030a12;paint-order:stroke fill;white-space:nowrap">BEBERAPA RATUS METER</div>`,H(8)); slam(d,K.jauh+.1,0); burst(K.jauh+.1,540,700,40);
}
{ // 9 the denial
  const a=card(H(9),"netan-kad.jpg","50% 0%",290,262,500,610,"NETANYAHU","BEKAS PERDANA MENTERI"); from(a,[{y:680,rotationY:40},{y:0,rotationY:-8}],.45,A(9)-.05); tl.to(a,{rotationY:6,scale:1.05,duration:D(9)-.4,ease:"sine.inOut"},A(9)+.4);
  stamp(H(9),470,640,130,"NAFIKAN",K.nafi+.1,-8,"background:rgba(255,255,255,.95)"); shake(K.nafi+.1,1.6); burst(K.nafi+.1,540,640,60,1.2);
}
{ // 10 the statement, quoted
  const c=el(`<div class="abs p3 news" style="left:75px;top:262px;width:930px;padding-bottom:36px"><div class="bar"><b>KENYATAAN MEDIA</b><i>Disember 2026</i></div><p style="font:700 50px/70px Mont;padding-top:28px;color:#0b1016">\u201cTiada pengubahsuaian di rumah bekas Perdana Menteri, <u>hanya kerja keselamatan yang diwajibkan Shin Bet.</u>\u201d</p><em style="padding:18px 40px 0;margin:0">Pejabat Netanyahu (terjemahan)</em></div>`,H(10));
  tl.fromTo(c,{rotationX:50,rotationY:-26,rotationZ:8,y:560,scale:.8},{rotationX:9,rotationY:-7,rotationZ:1.2,y:0,scale:.98,duration:.55,immediateRender:false},A(10)).to(c,{rotationX:2,rotationY:4,rotationZ:-.5,scale:1.02,duration:D(10)-.55,ease:"sine.inOut"},A(10)+.55); sweep(c,[K.arahan-.1]); shake(K.shin,.5);
  const p=el(`<div class="abs" style="left:0;width:1080px;top:798px;text-align:center"><span class="warn" style="display:inline-block;font-size:54px">SHIN BET = AGENSI KESELAMATAN ISRAEL</span></div>`,H(10)); pop(p,K.agensi,.35);
}
{ // 11 the threat he speaks of
  shake(44.74,.7); shake(K.iran,1.4);
}
{ // 12 rewind
  shake(47.7,1.4); burst(47.7,540,470,60,1.3); tl.set("#flash",{opacity:.35},47.7).to("#flash",{opacity:0,duration:.25},47.73);
}
{ // 13 Bennett takes over; four real photos of the convoy leaving
  const f=[2,3,4].map((n,i)=>{const e=el(`<div class="abs" style="left:-40px;top:-40px;width:1160px;height:1500px;background:url(${P}balfour${n}.jpg) 50% 0%/cover"></div>`,shots[13].pic); tl.set(e,{opacity:0},0).set(e,{opacity:1},[51.98,52.72,53.4][i]); tl.fromTo(e,{scale:1.12},{scale:1.02,duration:1.4,ease:"power2.out",immediateRender:false},[51.98,52.72,53.4][i]); shake([51.98,52.72,53.4][i],.5); return e;});
  yr(13,A(13)+.1,"FOTO SEBENAR, 11 JULAI 2021");
  const b=card(H(13),"bennett.jpg","50% 0%",590,345,415,520,"BENNETT","PM BAHARU, 13 JUN 2021","var(--yel)","#0b1016"); $(".ft div",b).style.fontSize="23px"; from(b,[{x:620,rotationY:-50},{x:0,rotationY:-6}],.4,K.bennett-.1); shake(K.bennett+.1,.8); tl.to(b,{x:640,rotationY:40,duration:.28,ease:"power2.in"},K.konvoi+.1);
  const d=el(`<div class="abs" style="left:75px;top:345px"><div style="font:700 36px/1 Mont;text-shadow:0 3px 16px #000">SELEPAS HILANG JAWATAN</div><div class="big"><span class="n">HARI 1</span></div></div>`,H(13)); from(d,[{x:-900},{x:0}],.35,K.konvoi+.3); const o={d:1}; tl.fromTo(o,{d:1},{d:28,duration:1.95,ease:"power1.inOut",immediateRender:false,onUpdate(){$(".n",d).textContent="HARI "+Math.round(o.d);$(".n",d).style.color=o.d>27.4?"#ffc533":"";}},51.4); tl.to(d,{scale:1.1,transformOrigin:"0 60%",duration:.1},53.36).to(d,{scale:1,duration:.4},53.46); shake(53.36,1.0);
}
{ // 14 pages run to 10 January
  const c=cal(H(14),340,405,"JANUARI","10",.94); from(c,[{y:120,opacity:0,rotationX:-30},{y:0,opacity:1,rotationX:0}],.22,A(14)+.01);
  [["DISEMBER",31],...[1,2,3,4,5,6,7,8,9].map(n=>["JANUARI",n])].forEach(([m,d],i)=>{const p=el(`<div class="pg" style="z-index:${20-i};box-shadow:0 5px 14px rgba(0,0,0,.16)"><h4>${m}</h4><p>${d}</p></div>`,c); gsap.set(p,{z:11-i}); const t=A(14)+.3+i*.1; tl.fromTo(p,{rotationX:0,y:0},{rotationX:105,y:-150,duration:.2,ease:"power2.in",immediateRender:false},t); tl.set(p,{opacity:0},t+.2);});
  tl.to(c,{scale:1.14,duration:.1,ease:"power3.out"},K.jan10b+.06).to(c,{scale:1.02,duration:.5},K.jan10b+.16); shake(K.jan10b+.08,1.2); burst(K.jan10b+.08,540,600,56);
  const w=el(`<div class="abs" style="left:0;width:1080px;top:262px;text-align:center"><span class="warn" style="display:inline-block;font-size:58px">10 HARI LAGI</span></div>`,H(14)); pop(w,A(14)+.2,.3);
}
{ // 15 the vote
  yr(15,A(15)+.12); tl.to($(".yr",H(15)),{x:-460,duration:.2},K.a-.55); tl.fromTo(shots[15].cv,{filter:"brightness(1) blur(0px)"},{filter:"brightness(.4) blur(6px)",duration:.35,immediateRender:false},K.a-.5);
  const [a,b]=[["A","SOAL","KESELAMATAN","#ffc533",75,K.a],["B","BELUM BOLEH","LEPAS KUASA","#ff4530",555,K.b-1.3]].map(([L,t1,t2,c,x,at])=>{const e=el(`<div class="abs p3" style="left:${x}px;top:285px;width:450px;height:580px;background:rgba(5,14,24,.9);border:6px solid ${c};border-radius:26px;text-align:center;box-shadow:0 0 60px ${c}66"><div style="font:700 330px/330px Barlow;color:${c}">${L}</div><div style="font:700 62px/68px Barlow">${t1}</div><div style="display:inline-block;margin-top:14px;background:${c};color:${L=="B"?"#fff":"#0b1016"};font:700 62px/86px Barlow;padding:0 24px;white-space:nowrap">${t2}</div></div>`,H(15)); shake(at+.1,.8); return e;});
  [[a,K.a-.44],[b,K.b-1.39]].forEach(([e,t])=>tl.set(e,{opacity:0},0).set(e,{opacity:1},t)); from(a,[{y:760,rotationY:30},{y:0,rotationY:0}],.45,K.a-.45); from(b,[{y:760,rotationY:-30},{y:0,rotationY:0}],.45,K.b-1.4);
  tl.to(a,{scale:1.06,duration:.12},K.a+.05).to(a,{scale:1,duration:.3},K.a+.17); tl.to(b,{scale:1.06,duration:.12},K.b).to(b,{scale:1,duration:.3},K.b+.12); shake(K.b,1.2); burst(K.b,780,560,40);
  [[a,61.5],[b,61.85],[a,62.2],[b,62.55]].forEach(([e,t])=>tl.to(e,{scale:1.04,duration:.14,ease:"power2.out"},t).to(e,{scale:1,duration:.2},t+.14));
  const p=el(`<div class="abs" style="left:250px;top:1440px;width:580px;height:118px;background:#f1f5f8;color:#0b1016;border-radius:60px;text-align:center;font:700 78px/112px Barlow;box-shadow:0 20px 60px rgba(0,0,0,.7);z-index:5">KOMEN A ATAU B</div>`,shots[15].e); pop(p,K.end+.08,.35); tl.to(p,{scale:1.06,duration:.22,yoyo:true,repeat:5,ease:"sine.inOut"},K.end+.45);
}
// ---------- header, wipes, cut accents
tl.fromTo("#bar b",{scaleX:0.012},{scaleX:1,duration:DUR-1.2,ease:"none"},0);
WIPES.forEach(t=>{tl.set("#slash",{visibility:"visible"},t-.17).fromTo("#slash",{x:-620},{x:1180,duration:.4,ease:"power1.inOut",immediateRender:false},t-.17).set("#slash",{visibility:"hidden"},t+.24);});
S.slice(1).forEach((t,i)=>{ if(!WIPES.includes(t)&&i+1!=1) tl.fromTo(shots[i+1].pic,{scale:1.16,filter:"brightness(1.7) blur(7px)"},{scale:1,filter:"brightness(1) blur(0px)",duration:.32,immediateRender:false},t); });
// ---------- captions
const caps=$("#caps"), hot=new Set(HOT);
CAPS.forEach(([a,b],i)=>{const e=el(`<div class="cap">${WORDS.slice(a,b+1).map((w,k)=>`<u>${w[2]}</u>`).join("")}</div>`,caps);
  const t0=i?Math.max(WORDS[a][0]-.06,WORDS[a-1][1]-.02):0,t1=i<CAPS.length-1?Math.max(WORDS[b+1][0]-.06,WORDS[b][1]-.02):K.end+.06;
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
window.__renderAt=t=>{tl.seek(Math.max(.0001,Math.min(t,DUR-.001)),false);fx(t);const w=WIPES.findIndex(c=>t>=c-.17&&t<c+.24),X=+gsap.getProperty("#slash","x");shots.forEach((q,i)=>{const c=w>=0&&q.a==WIPES[w]?`polygon(0 -60px,${X+415}px -60px,${X+85}px 1980px,0 1980px)`:"none";if(q.e.style.clipPath!=c)q.e.style.clipPath=c;});const[x,y,z]=sh(t);if(window.MAP)shots.forEach((q,i)=>{if(!q.cv)return;const a=WIPES.includes(q.a)?q.a-.17:q.a,b=WIPES.includes(q.b)?q.b+.24:q.b;if(t>=a-.001&&t<b)q.map?MAP.draw(q.map,t,q.cv):vdraw(q,t);});cam.style.transform=`translate(${x}px,${y}px) scale(${1+z})`;};
if(q.get("layer")=="plate")caps.style.display="none";
if(q.get("layer")=="caps"){$("#plate").style.display=$("#fx").style.display=$("#hdr").style.display=$("#slash").style.display=$("#flash").style.display="none";$("#root").style.background="transparent";document.documentElement.style.background=document.body.style.background="transparent";}
window.__timelines=window.__timelines||{};window.__timelines.main=tl;tl.eventCallback("onUpdate",()=>{});__renderAt(0);
