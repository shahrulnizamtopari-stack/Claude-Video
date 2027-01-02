import * as E from './eng.js';const{W,H,TAU,mk,cloth,emb,embImg,put,curve,resample,thread,dashes,patch,label,props,IMG,rnd}=E;
const cv=document.getElementById('c'),x=cv.getContext('2d');
// ---- timing helpers (cuts sit on a 120 BPM grid) ----
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),P=(u,a,d)=>cl((u-a)/d),lerp=(a,b,t)=>a+(b-a)*t;
const out=t=>1-(1-t)**3,inn=t=>t**3,io=t=>t<.5?4*t**3:1-(-2*t+2)**3/2,outX=t=>t>=1?1:1-2**(-10*t);
const spr=(u,a,f=2.1,d=6.5)=>u<=a?0:1-Math.exp(-d*(u-a))*Math.cos(TAU*f*(u-a));
const bg=o=>x.drawImage(cloth(o),0,0);
const at=(cx,cy,s,r,f)=>{x.save();x.translate(cx,cy);x.rotate(r||0);x.scale(s,s);x.translate(-cx,-cy);f();x.restore()};
const txt=(s,cx,y,size,col,font,wt=600,o={})=>{x.save();x.font=`${wt} ${size}px ${font}`;x.textAlign='center';x.fillStyle=col;if(o.ls)x.letterSpacing=o.ls+'px';if(o.sh){x.shadowColor=o.sh;x.shadowBlur=14;x.shadowOffsetY=4}x.globalAlpha=o.a??1;x.fillText(s,cx,y);x.restore()};
// needle sprite for the thread head (tip points to +x)
let ns;const needle=()=>{if(ns)return ns;const d=props([{k:'needle',p:[0,-6,3],r:[0,.35,0],s:.95}]);const c=mk(240,1700);c.getContext('2d').drawImage(d,-420,-110);return ns=c};
const TIP=[120,1502],EYE=[120,160]; // refined below from the sprite itself
function needleAt(px,py,a,s){const n=needle();x.save();x.translate(px,py);x.rotate(a-Math.PI/2);x.scale(s,s);x.shadowColor='rgba(60,10,30,.45)';x.shadowBlur=14;x.shadowOffsetX=8;x.shadowOffsetY=16;x.drawImage(n,-EYE[0],-EYE[1]);x.restore()}
// thread that is pulled through the frame by the needle
const TC={};function pull(key,pts,p,o={}){const q=TC[key]||(TC[key]=resample(curve(pts),6));if(p<=0)return;const n=Math.max(3,Math.floor(q.length*p)),s=q.slice(0,n);const t=o.t||0;
  thread(x,s.map((a,i)=>[a[0],a[1]+Math.sin(i*.03+t*2.4)*5]),{w:o.w||14});if(p<1){const a=s.at(-1),b=s.at(-3);needleAt(a[0],a[1],Math.atan2(a[1]-b[1],a[0]-b[0]),.3)}}
// stitched reveal: chalk line first, then thread fills it
function sew(im,cx,cy,p,o={}){const s=o.s||1,w=im.width,h=im.height;x.save();x.translate(cx,cy);x.rotate(o.r||0);x.scale(s,s);
  if(p<1&&im.chalk){x.globalAlpha=cl((o.ch??1));x.drawImage(im.chalk,-w/2,-h/2);x.globalAlpha=1}
  if(p>0){if(p<1){x.beginPath();x.moveTo(-w,-h);const f=-w/2-h*.3+p*(w+h*.6);for(let y=-h/2;y<=h/2;y+=6)x.lineTo(f-y*.3+((y/6&1)?16:-10)+rnd(y)*10,y);x.lineTo(-w,h);x.closePath();x.clip()}
    x.shadowColor='rgba(60,15,30,.55)';x.shadowBlur=o.sh||24;x.shadowOffsetX=5;x.shadowOffsetY=10;x.drawImage(im,-w/2,-h/2)}x.restore()}
// odometer made of embroidered digits
const DG={};function dig(d,size,col){return emb(String(d),size,col)}
function roll(n,cx,cy,size,col,u,a,dur,o={}){const str=String(n),base=o.base||860,s=size/base,ims=[...str].map(c=>dig(c,base,col)),gap=-80+base*.035,tw=ims.reduce((t,i)=>t+i.width+gap,-gap);
  const p=P(u,a,dur),land=u-a-dur,k=s*(1+(land>0?.13*Math.exp(-7*land)*Math.cos(land*16):0));if(u<a)return;
  x.save();x.translate(cx,cy);x.rotate(o.r||0);x.scale(k,k);let X=-tw/2;const hh=ims[0].height;
  [...str].forEach((c,i)=>{const im=ims[i],place=10**(str.length-1-i),total=Math.floor(n/place)+(place==1?0:0),v=Math.max(0,lerp(total-Math.min(total,place==1?16:7),total,1-(1-p)**2.6));const fl=Math.floor(v),fr=v-fl;
    for(const[q,off]of fr>1e-4?[[fl,-fr],[fl+1,1-fr]]:[[fl,0]]){const e=Math.abs(off);if(e>=.98)continue;const g=dig(((q%10)+10)%10,base,col);x.save();x.globalAlpha=cl(1.15-e*1.2)*P(u,a,.12);if(!fr||land>=0){x.shadowColor='rgba(60,15,30,.55)';x.shadowBlur=28;x.shadowOffsetX=5;x.shadowOffsetY=10}x.drawImage(g,X+im.width/2-g.width/2,-g.height/2+off*hh*.92);x.restore()}
    X+=im.width+gap});x.restore()}
// person patch: thrown on, then sewn down
function person(k,cx,top,h,u,a,o={}){if(u<a)return;const p=patch(k,o.felt),s0=h/p.height,e=spr(u,a,1.7,7),d=o.from||[0,900,.25],cy=top+h*.5,z=1+.022*(u-a);
  x.save();x.translate(cx+d[0]*(1-e),cy+d[1]*(1-e)+Math.sin(u*1.7)*4);x.rotate((o.r||0)+d[2]*(1-e)+Math.sin(u*1.3)*.006);const s=s0*lerp(.82,1,cl(e,0,1.1))*z;x.scale(s,s);x.translate(-p.width/2,-p.height/2);
  x.shadowColor='rgba(60,10,30,.55)';x.shadowBlur=45;x.shadowOffsetX=10;x.shadowOffsetY=24+50*(1-cl(e));x.drawImage(p,0,0);x.shadowColor='transparent';
  const sp=io(P(u,a+.3,.75));if(sp>=1){p.sewn||(p.sewn=(()=>{const c=mk(p.width,p.height);dashes(c.getContext('2d'),p.seam,{w:5,len:17,gap:10});return c})());x.drawImage(p.sewn,0,0)}else if(sp>0)dashes(x,p.seam,{w:5,len:17,gap:10,p:sp});
  x.restore()}
function drop(im,cx,cy,r,u,a,sh=20){const e=spr(u,a,2.3,8);if(u<a)return;x.save();x.translate(cx,cy);x.rotate(r+(1-e)*-.25);x.scale(lerp(.3,1,e),lerp(.3,1,e));x.globalAlpha=P(u,a,.08);x.shadowColor='rgba(60,15,30,.5)';x.shadowBlur=sh;x.shadowOffsetY=10;x.drawImage(im,-im.width/2,-im.height/2);x.restore()}
function tags(name,n,y,u,a=.45){drop(label(name,{size:96}),540,y,-.025,u,a,22);drop(label(n+' PESERTA',{size:42,font:'Jost',wt:700,bg:'#7a1f3d',fg:'#fff1e6'}),540,y+127,-.025,u,a+.14,12);foot(u,a+.3)}
const FL=()=>label('*anggaran kasar',{size:30,font:'Jost',wt:600,st:['#0000','#0000','#0000']});
const foot=(u,a,y=1648)=>drop(FL(),540,y,0,u,a,8);
function cut(pts,o,dy=0){x.save();x.shadowColor='rgba(50,10,25,.6)';x.shadowBlur=40;x.shadowOffsetY=14;x.beginPath();pts.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.closePath();x.fillStyle='#000';x.fill();x.clip();x.shadowColor='transparent';bg(o);x.restore()}
// ---- cover shapes shared by the end of one scene and the start of the next ----
function purple(y,t){const Q=[[0,1930],[0,y]];for(let i=0;i<=54;i++){const k=i/54;Q.push([1080*k,y-120*Math.sin(k*3.6+.4)+26*Math.sin(k*13+t*3)])}Q.push([1080,1930]);cut(Q,{c:'#99708a',fold:1,satin:.7,dir:1.2,t:t*2,off:[0,(y-1410)*.9]})}
function curtains(c,t){for(const S of[0,1]){const pt=[[S*1080,-5]],seam=[];for(let i=0;i<=40;i++){const k=i/40,w=lerp(225-108*Math.sin(k*2.6)+13*Math.sin(k*17+t*3),560,c),X=S?1080-w:w;pt.push([X,1925*k]);seam.push([S?X+22:X-22,1925*k])}pt.push([S*1080,1925]);cut(pt,{c:'#3a343c',fold:1,satin:.45,dir:S?-.05:.05,off:[S?300+c*300:-c*300,0],t});dashes(x,seam,{w:6})}}
function fan(R,sp){if(R<=0)return;const o=[540,1560],N=18;x.save();x.shadowColor='rgba(50,10,25,.5)';x.shadowBlur=30;for(let i=0;i<N;i++){const a0=(-N/2+i)*.115*sp,a1=a0+.119*sp,q=t=>[o[0]+Math.sin(t)*R,o[1]-Math.cos(t)*R];x.beginPath();x.moveTo(...o);x.lineTo(...q(a0));x.lineTo(...q(a1));x.closePath();const g=x.createLinearGradient(...q(a0),...q(a1));g.addColorStop(0,'#15131c');g.addColorStop(.45,'#4a4456');g.addColorStop(1,'#1b1823');x.fillStyle=g;x.fill();x.shadowColor='transparent'}x.restore()}
const pin=(cx,cy,s,c)=>{x.save();x.translate(cx,cy);x.scale(s,s);x.fillStyle=c;x.beginPath();x.arc(0,-16,13,Math.PI*.86,Math.PI*.14);x.quadraticCurveTo(8,0,0,12);x.quadraticCurveTo(-8,0,-12.1,-10.5);x.fill();x.fillStyle='#fffaf3';x.beginPath();x.arc(0,-16,5,0,TAU);x.fill();x.restore()};
const K=['tudung','tshirt','cardigan','opah','palazo','sling','tote','scrunchie'],C=['#f6dfdc','#bfe0d4','#eec3c4','#f8ead9','#e9a7ae','#c9d3ee','#c9d8ac','#f3c0c9'],SW=252,SH=370,cellXY=i=>[36+i%4*SW,i<4?240:950];
const CC={};function cell(i){if(CC[i])return CC[i];const k=K[i],c=mk(SW,SH),q=c.getContext('2d');q.save();q.beginPath();q.rect(5,5,SW-10,SH-10);q.clip();q.drawImage(cloth({c:C[i],fold:.3,satin:.1}),0,0,1080,1920,0,0,540,960);
  const p=patch(k),h={tudung:820,tshirt:390,cardigan:700,opah:700,palazo:640,sling:700,tote:640,scrunchie:285}[k],w=p.width*h/p.height;q.shadowColor='rgba(60,10,30,.5)';q.shadowBlur=14;q.drawImage(p,SW/2-w*(k=='tudung'?.52:.5),h<300?75:h<400?60:25,w,h);q.restore();dashes(q,[[18,18],[SW-18,18],[SW-18,SH-18],[18,SH-18],[18,18]],{w:5,len:18,gap:11});return CC[i]=c}
const SCR=(()=>{const c=['#0f4a2c','#0f4a2c','#b8345c','#0f4a2c','#e7b7bf'],B=[];for(let i=0;i<14;i++){const a=i/14*TAU;B.push({c:c[i%5],p:[Math.cos(a)*6.3+(rnd(i)-.5),1.5+Math.sin(a)*10.3+(rnd(i+5)-.5)*2,-3],r:[rnd(i)*2-1,rnd(i+2)*2-1,i],s:.85+rnd(i+8)*.45,d:.15+rnd(i+3)*.9})}return B})();
const fall=(o,u)=>{const e=spr(u,o.d,1.5,5);return{k:'scr',c:o.c,s:o.s*(1+.25*(1-cl(e))),p:[o.p[0],o.p[1]+24*(1-e)+Math.sin(u*1.6+o.d*9)*.15,o.p[2]],r:[o.r[0]*.55+(1-e)*4+.25*Math.sin(u*1.3+o.d*7),o.r[1]*.55+.3*Math.sin(u*1.1+o.d*11),o.r[2]+(1-e)*3+u*.35]}};
// ---- scenes: u = seconds since the scene's cut ----
const F={
 hook(u,t){bg({c:'#f0a9b4',fold:.75,satin:.55,dir:.7,t:u*1.5});const z=1+.03*u;
  const a=io(P(u,.15,.75)),b=io(P(u,.85,.75)),hit=u>1.95?.05*Math.exp(-9*(u-1.95)):0;
  at(540,880,z+hit,0,()=>{sew(emb('20',600,'#fff4e8'),500,640,a,{r:-.05});sew(emb('26',600,'#b3274f'),560,1130,b,{r:-.05});
   const lx=p=>lerp(160,860,p);let tx,ty,rz,rx,zz=3;
   if(u<.15){const k=out(P(u,-.25,.4));tx=lerp(700,160,k);ty=lerp(1500,700,k);rz=-.4;rx=.5;zz=lerp(18,3,k)}
   else if(u<.9){tx=lx(a);ty=680-40*a+Math.sin(u*44)*55;rz=-.45;rx=-.25+Math.sin(u*44)*.12}
   else if(u<1.6){const k=io(P(u,.85,.12));tx=lx(b)+60;ty=lerp(640,1170,k)-40*b+Math.sin(u*44)*55*k;rz=-.45;rx=-.25+Math.sin(u*44)*.12}
   else{const k=io(P(u,1.6,.35));tx=lerp(920,168,k);ty=lerp(1130,1400,k)-260*Math.sin(k*Math.PI);rz=lerp(-.45,-.72,k);rx=lerp(-.25,-.35,k);zz=3+6*Math.sin(k*Math.PI)}
   const f=.5359*(36-zz)/1920;const bp=spr(u,1.2);
   const L=[{k:'needle',p:[(tx-540)*f,(960-ty)*f,zz],r:[rx,.2,rz],s:.95},{k:'btn',p:[-6.1,10.3+12*(1-bp),0],r:[.4,-.4,.2+u],s:1.1,c:'#ffe3e6'},{k:'btn',p:[6.6,-9.4-12*(1-bp),2],r:[-.4,.5,.2-u],s:.9,c:'#bfe6d8'}];
   // eye of the needle on screen, so the thread really hangs from it
   const s=.95,l=13.05*s,cx=Math.cos(rx),sx=Math.sin(rx),dx=-Math.sin(rz)*l,dy=Math.cos(rz)*cx*l,dz=sx*l;
   const v=E.proj([L[0].p[0]+dx,L[0].p[1]+dy,zz+dz]);
   x.drawImage(props(L),0,0);
   const wv=Math.sin(u*5)*18,lx2=k=>lerp(v[0],-60,k);thread(x,curve([v,[lx2(.1),Math.min(v[1]-60,Math.max(210,v[1]-230))],[lx2(.34),215+wv],[lx2(.62),300-wv],[lx2(.84),235+wv],[-60,285]],10),{w:17})});
  const q=P(u,1.95,.4);txt('BUTIK & KELAS JAHITAN AIDEAR',540,1540+40*(1-out(q)),42,'#7a1f3d','Jost',700,{ls:lerp(16,5,out(q)),a:q})},
 ask(u,t){bg({c:'#fbeee2',fold:.35,satin:.15,dir:1.1,t:u});
  const e=out(P(u,.15,.7)),Pp=[[1085,-5]];for(let i=0;i<=40;i++){const k=i/40;Pp.push([1085-e*760*(1-k)**1.5+40*Math.sin(k*9+u*2)*e,620*k**.8*e+20*Math.sin(k*14+u*3)])}cut(Pp,{c:'#d98796',fold:.9,satin:.6,dir:.9,t:u});
  const Q=[[0,1930],[0,1930-530*e]];for(let i=0;i<=40;i++){const k=i/40;Q.push([1080*k,lerp(1960,1420+330*k**1.3,e)+24*Math.sin(k*11+u*2.5)])}Q.push([1080,1930]);cut(Q,{c:'#a9d8c8',c2:'#fffdf6',pat:1,fold:.5,dir:.3,t:u});
  at(540,900,.9+.02*u,0,()=>{const q=P(u,.3,.7);x.save();x.beginPath();x.rect(150,480,780*io(q),230);x.clip();txt('Setahun di Aidear…',540,640,112,'#b3274f','Script',400);x.restore();
   sew(emb('Berapa ramai',142,'#7a1f3d',null),540,830,io(P(u,.55,.55)),{sh:8,ch:P(u,.3,.2)});sew(emb('dah menjahit?',142,'#c9305f',null),540,1010,io(P(u,.95,.6)),{sh:8,ch:P(u,.6,.2)})});
  pull('ask',[[-30,1180],[160,1130],[330,1190],[500,1130],[610,1180],[640,1260],[560,1280],[560,1190],[720,1130],[900,1180],[1160,1100],[1400,1090]],io(P(u,.9,1.7)),{t});
  if(u>2.55)purple(lerp(2150,-60,io(P(u,2.55,.45))),t)},
 tudung(u,t){bg({c:'#f6dfdc',fold:.5,satin:.3,dir:.4,t:u});sew(emb('2',1000,'#8d5c78'),300,790,io(P(u,.25,.65)),{r:-.06,s:1+.03*u,ch:1});
  pull('tu',[[-30,420],[180,300],[460,330],[700,260],[900,330],[1160,240],[1400,230]],io(P(u,.15,1.2)),{t});
  person('tudung',650,330,1500,u,.15,{r:.02,from:[500,300,.3]});purple(lerp(-60,1410,spr(u,0,1.1,5.5)),t);tags('Tudung Aidear',2,1390,u,.5)},
 tshirt(u,t){bg({c:'#bfe0d4',fold:.3,satin:.15,dir:.2,t:u});
  const k=P(u,.28,.22),s=u<.28?0:lerp(1.9,1,inn(k))+(k>=1?.05*Math.exp(-10*(u-.5))*Math.cos((u-.5)*30):0);if(s){if(k>=1){const r=P(u,.5,.45);x.save();x.globalAlpha=.6*(1-r);x.strokeStyle='#fff';x.lineWidth=26*(1-r)+1;x.strokeRect(540-330-260*r,560-380-260*r,660+520*r,760+520*r);x.restore()}x.save();x.globalAlpha=k;put(x,emb('3',860,'#d4496f'),540,560,{r:.04,s,sh:26,a:k});x.restore()}
  person('tshirt',540,600,1080,u,.5,{from:[0,1000,-.12]});pull('ts',[[-30,330],[120,420],[90,600],[-40,700]],io(P(u,.5,.7)),{t});tags('T-shirt',3,1420,u,.75);
  if(u>1.62)curtains(lerp(-.6,1,io(P(u,1.62,.38))),t)},
 cardigan(u,t){bg({c:'#eec3c4',c2:'#fbe9e6',pat:3,fold:.35,satin:.15,dir:.4,t:u});sew(emb('4',1060,'#c9305f'),520,590,io(P(u,.2,.65)),{s:1+.03*u});
  person('cardigan',560,500,1500,u,.2,{from:[0,1100,.12]});curtains(1-spr(u,.02,1.1,5),t);tags('Cardigan',4,1380,u,.5)},
 opah(u,t){bg({c:'#f8ead9',fold:.45,satin:.2,dir:.8,t:u});const e=spr(u,.1,1.4,6),cx=540,cy=760-1300*(1-e),r=455;
  x.save();x.translate(cx,cy);x.rotate((1-e)*1.2+Math.sin(u*1.5)*.015);x.translate(-cx,-cy);x.save();x.beginPath();x.arc(cx,cy,r,0,TAU);x.fillStyle='#fdf3e6';x.shadowColor='rgba(60,10,30,.55)';x.shadowBlur=50;x.shadowOffsetY=24;x.fill();x.clip();x.shadowColor='transparent';
  const bl=io(P(u,.35,.6));if(bl>0){x.save();x.beginPath();for(let a=0;a<=TAU+.02;a+=.04){const R=bl*560*(1+.16*(1-bl)*Math.abs(Math.sin(a*3.5)));x.lineTo(cx+Math.cos(a)*R,cy+Math.sin(a)*R)}x.clip();for(let i=0;i<2;i++)for(let j=0;j<2;j++){x.save();x.translate(cx+(i-.5)*560,cy+(j-.5)*500);x.scale(i?1:-1,j?1:-1);x.drawImage(IMG.floral,-280,-250,561,501);x.restore()}x.restore()}x.restore();
  for(const[w,c]of[[46,'#8c5a2c'],[38,'#d9a566'],[22,'#edc389'],[6,'#fae0b4']]){x.strokeStyle=c;x.lineWidth=w;x.beginPath();x.arc(cx,cy,r+8,0,TAU);x.stroke()}x.fillStyle='#d9a23c';x.beginPath();x.roundRect(cx-34,cy-r-62,68,74,10);x.fill();x.fillStyle='#fbe2a0';x.fillRect(cx-22,cy-r-54,9,58);x.restore();
  roll(10,540,640,640,'#fff4e8',u,.5,.6);person('opah',540,560,1380,u,.35,{from:[0,1200,-.1]});pull('op',[[-30,1200],[120,1120],[230,1190],[150,1270],[90,1180],[200,1060]],io(P(u,.6,.8)),{t});tags('Baju Opah',10,1400,u,.75);
  if(u>2.1)fan(lerp(0,2300,io(P(u,2.1,.4))),lerp(.2,1.9,io(P(u,2.1,.4))))},
 palazo(u,t){bg({c:'#e9a7ae',fold:.5,satin:.4,dir:.6,t:u});const e=spr(u,.05,1.2,6);fan(lerp(2300,1250,e),lerp(1.9,1,e)+Math.sin(u*2)*.01);
  roll(16,540,500,720,'#f6c9ce',u,.3,.7);person('palazo',540,350,1080,u,.25,{from:[-900,0,-.3]});
  pull('pa',[[-30,1010],[150,960],[345,1010]],io(P(u,.5,.5)),{t});tags('Palazo',16,1445,u,.65)},
 sling(u,t){bg({c:'#24305c',c2:'#e9edf7',pat:2,fold:.35,satin:.25,dir:.1,t:u});roll(24,540,570,860,'#fff4e8',u,.25,.75,{r:-.03});
  const sw=.5*Math.exp(-2.6*Math.max(0,u-.25))*Math.cos((u-.25)*7);at(560,-300,1,sw,()=>person('sling',560,440,1440,u,.25,{r:.03,from:[0,-1500,0]}));
  pull('sl',[[-30,240],[200,330],[330,520],[290,820],[120,960],[-60,930]],io(P(u,.4,.9)),{t});const b=(d)=>spr(u,d,1.8,5);
  x.drawImage(props([{k:'btn',p:[6.9,6.6+10*(1-b(.6)),0],r:[.3,-.5,.2+u],s:1.35,c:'#f6b9c4'},{k:'btn',p:[-7,-4.4+22*(1-b(.75)),0],r:[-.3,.5,.9-u],s:1,c:'#ffe3a8'},{k:'btn',p:[7.3,-8.5+26*(1-b(.9)),0],r:[-.3,-.3,u],s:.8,c:'#bfe6d8'}]),0,0);tags('Sling Bag',24,1420,u,.65)},
 tote(u,t){bg({c:'#c9d8ac',fold:.5,satin:.3,dir:.5,t:u});roll(40,540,560,880,'#c9305f',u,.2,.85,{r:.03});
  const sw=-.45*Math.exp(-2.6*Math.max(0,u-.2))*Math.cos((u-.2)*7);at(540,-300,1,sw,()=>person('tote',540,430,1440,u,.15,{r:-.03,from:[700,-900,0]}));
  pull('to',[[1110,900],[960,980],[880,880],[980,820],[1000,960],[840,1080]],io(P(u,.5,.8)),{t});tags('Tote Bag',40,1420,u,.65)},
 scrunchie(u,t){bg({c:'#eeaab6',fold:.75,satin:.55,dir:.7,t:u});roll(66,540,470,860,'#fff4e8',u,.3,1.2,{r:-.03});
  const sh=l=>{x.save();x.shadowColor='rgba(60,10,30,.5)';x.shadowBlur=24;x.shadowOffsetY=20;x.drawImage(props(l),0,0);x.restore()};sh(SCR.map(o=>fall(o,u-.1)));
  person('scrunchie',540,640,1000,u,.45,{from:[0,1300,.1]});tags('Scrunchies',66,1400,u,1);
  const r=[];for(let i=0;i<9;i++){const k=(u*.42+rnd(i+20))%1.0;if(u<.35+i*.12)continue;const side=i%2?1:-1;r.push({k:'scr',c:['#0f4a2c','#b8345c','#0f4a2c'][i%3],p:[side*(4.3+rnd(i+30)*1.0),12.5-25*k,8],r:[.7*Math.sin(u*2.2+i),.7*Math.sin(u*1.8+i*2),i+u*1.6],s:.42+.3*rnd(i+40)})}
  sh([fall({c:'#0f4a2c',p:[-4.1,-8.6,10],r:[.5,.4,0],s:1.2,d:.7},u),fall({c:'#b8345c',p:[4.3,-8.7,9],r:[-.4,-.5,1],s:1.15,d:.9},u),...r])},
 quilt(u,t){bg({c:'#b3274f',fold:.5,satin:.4,dir:.5,t:u});at(540,780,1+.012*u,0,()=>{K.forEach((k,i)=>{const[X,Y]=cellXY(i),a=i==7?-9:.25+i*.09,e=spr(u,a,1.6,7);if(u<a)return;const an=i*2.4;x.save();x.translate(X+SW/2+(1-e)*Math.cos(an)*900,Y+SH/2+(1-e)*Math.sin(an)*1100);x.rotate((1-e)*(i%2?1:-1)*1.2);x.scale(1+(1-cl(e))*.7,1+(1-cl(e))*.7);x.shadowColor='rgba(50,5,20,.6)';x.shadowBlur=18;x.shadowOffsetY=8;x.drawImage(cell(i),-SW/2,-SH/2);x.restore()});
   roll(165,540,782,400,'#fff4e8',u,.75,1.1)});
  const q=out(P(u,1.5,.5));txt('penyertaan kelas jahitan',540,1425+50*(1-q),72,'#fff1e6','Yeseva',400,{sh:'rgba(60,0,20,.6)',a:q});const q2=io(P(u,1.8,.6));x.save();x.beginPath();x.rect(250,1440,580*q2,130);x.clip();txt('sepanjang 2026',540,1530,88,'#ffd98a','Script',400,{sh:'rgba(60,0,20,.6)'});x.restore();foot(u,1.9,1645);
  pull('qu',[[-30,1760],[200,1725],[420,1775],[640,1730],[860,1780],[1160,1710],[1400,1700]],io(P(u,1,1.6)),{t})},
 end(u,t){bg({c:'#f6b1ba',fold:.55,satin:.5,dir:.7,t:u});at(540,800,1+.008*u,0,()=>{
   const m=embImg('mark',470,'#fffdf8',5.5,3),w=embImg('word',800,'#fffdf8',4,1,.9);sew(m,540,480,io(P(u,.35,.8)),{sh:16});sew(w,540,850,io(P(u,.95,.7)),{sh:10});
   const q=io(P(u,1.5,.8));x.save();x.beginPath();x.rect(110,940,860*q,130);x.clip();txt('Where Dreams are Sewn with Love',540,1025,69,'#8d1f45','Script',400);x.restore();
   drop(label('2027, giliran anda pula',{size:66}),540,1195,-.02,u,2.05,18)});
  const d=spr(u,2.5,2,6.5);if(u>2.5){x.save();x.globalAlpha=P(u,2.5,.15);pin(540,1385-120*(1-d),2.3,'#b3274f');x.restore()}
  const q=out(P(u,2.65,.4));txt('Studio Aidear',540,1492+30*(1-q),66,'#7a1f3d','Yeseva',400,{a:q});txt('BANGI, SELANGOR',540,1556+30*(1-q),42,'#7a1f3d','Jost',700,{ls:6,a:q});
  pull('en',[[-30,1120],[70,1080],[90,1250],[50,1420],[150,1580],[330,1650],[540,1630],[750,1650],[930,1580],[1030,1420],[990,1250],[1010,1090],[1160,1060],[1400,1060]],io(P(u,1.3,1.9)),{t})}
};
const SC=[['hook',0],['ask',3],['tudung',6],['tshirt',8],['cardigan',10],['opah',12],['palazo',14.5],['sling',17],['tote',19.5],['scrunchie',22],['quilt',26],['end',30]],END=35;
// ---- reveals that run just after a cut: old() still moves underneath ----
const half=(s,d)=>{x.beginPath();const y=k=>960+(k-.5)*-900+40*Math.sin(k*12);x.moveTo(-5,s?1930:-5);for(let i=0;i<=40;i++)x.lineTo(1085*i/40,y(i/40));x.lineTo(1085,s?1930:-5);x.closePath()};
const RV={
 ask:[.5,(p,o,n)=>{n();const e=inn(p)*.35+io(p)*.65;for(const s of[0,1]){const g=s?1:-1;x.save();x.translate(g*700*e,g*1250*e);x.rotate(g*-.25*e);x.save();x.shadowColor='rgba(60,10,30,.6)';x.shadowBlur=50;x.fillStyle='#000';half(s);x.fill();x.restore();half(s);x.clip();o();x.restore()}}],
 tshirt:[.28,(p,o,n)=>{o();const e=inn(p),s=lerp(1.35,1,e);x.save();x.translate(540,960);x.rotate(.12*(1-e));x.scale(s,s);x.translate(-540,lerp(-2300,-960,out(p)));x.shadowColor='rgba(40,10,30,.7)';x.shadowBlur=90;x.fillRect(0,0,W,H);x.shadowColor='transparent';x.beginPath();x.rect(0,0,W,H);x.clip();n();x.restore()}],
 opah:[.4,(p,o,n)=>{o();const r=io(p)*1180;x.save();x.beginPath();x.arc(540,900,r,0,TAU);x.clip();n();x.restore();for(const[w,c]of[[60,'#8c5a2c'],[48,'#d9a566'],[26,'#edc389'],[7,'#fae0b4']]){x.strokeStyle=c;x.lineWidth=w;x.beginPath();x.arc(540,900,r,0,TAU);x.stroke()}}],
 sling:[.45,(p,o,n)=>{o();x.save();x.beginPath();for(let i=0;i<9;i++){const e=io(cl(p*1.7-i*.085)),y=i%2?1930*(1-e):-1930*(1-e);x.rect(i*120,y,120.5,1925)}x.shadowColor='rgba(20,10,40,.6)';x.shadowBlur=30;x.fillStyle='#24305c';x.fill();x.shadowColor='transparent';x.clip();n();x.restore()}],
 tote:[.36,(p,o,n)=>{const e=io(p);x.save();x.translate(-1080*e,0);o();x.translate(1080,0);x.beginPath();x.rect(0,0,W,H);x.clip();n();x.restore()}],
 scrunchie:[.55,(p,o,n)=>{o();const e=p*p*(1.2*p+.8)/2,s=.15+e*11;const[cx,cy]=[540,900],R=s*1.0*W*.0995*.62;x.save();x.beginPath();x.arc(cx,cy,R,0,TAU);x.clip();n();x.restore();x.drawImage(props([{k:'scr',c:'#0f4a2c',p:[0,(960-900)*.01005,0],r:[.1,0,p*3],s}]),0,0)}],
 quilt:[.5,(p,o,n)=>{n();const e=io(p),[X,Y]=cellXY(7),s=lerp(1,SW/W,e);x.save();x.globalAlpha=1-P(p,.85,.15);x.translate(lerp(0,X,e),lerp(0,Y-15,e));x.scale(s,s);x.beginPath();x.rect(0,0,W,lerp(H,SH/s*1.04,e));x.shadowColor='rgba(50,5,20,.7)';x.shadowBlur=40;x.fill();x.shadowColor='transparent';x.clip();o();x.restore()}],
 end:[.6,(p,o,n)=>{n();const y=2100*inn(p)*.75+2100*p*p*.25;x.save();x.beginPath();x.moveTo(0,1930);for(let i=0;i<=40;i++){const k=i/40;x.lineTo(1080*k,y-20+90*Math.sin(k*5+p*6)*cl(p*4))}x.lineTo(1080,1930);x.closePath();x.shadowColor='rgba(50,5,20,.6)';x.shadowBlur=50;x.fillStyle='#a3234a';x.fill();x.shadowColor='transparent';x.clip();x.translate(0,y-Math.min(y,150*cl(p*4)));o();x.restore()}]
};
function once(t){let i=SC.length-1;while(SC[i][1]>t)i--;const[n,s]=SC[i],u=t-s,r=RV[n];x.setTransform(1,0,0,1,0,0);x.globalAlpha=1;x.save();
  let sx=0,sy=0;const kick=(a,g)=>{const q=t-a;if(q>=0&&q<.4){sx+=Math.sin(q*95)*g*Math.exp(-q*11);sy+=Math.cos(q*80)*g*Math.exp(-q*11)}};kick(1.95,14);kick(8.28,16);kick(8.5,18);kick(23.5,16);kick(27.85,14);
  if(sx||sy){x.translate(540+sx,960+sy);x.scale(1.02,1.02);x.translate(-540,-960)}
  if(r&&u<r[0])r[1](u/r[0],()=>F[SC[i-1][0]](t-SC[i-1][1],t),()=>F[n](u,t));else F[n](u,t);x.restore()}
const acc=mk(W,H),ax=acc.getContext('2d');
window.frame=(f,fps=30,blur=true)=>{const t=f/fps;let i=SC.length-1;while(SC[i][1]>t)i--;const u=t-SC[i][1],L=(SC[i+1]?.[1]??END)-t;
  const n=!blur?1:(u<1.15||L<.5&&i<11||(i==0&&u<2)||(i==9&&u<1.6)||(i==10&&u<1.9))?((RV[SC[i][0]]&&u<RV[SC[i][0]][0])||(L<.5&&[1,3,5].includes(i))?9:5):1;if(n==1){once(t);return cv}
  for(let k=0;k<n;k++){once(Math.max(SC[i][1],t+((k+.5)/n-.5)*.55/fps));ax.globalAlpha=1/(k+1);ax.drawImage(cv,0,0)}x.setTransform(1,0,0,1,0,0);x.drawImage(acc,0,0);return cv};
await E.load();
{// find tip and eye in the sprite
 const n=needle(),d=n.getContext('2d').getImageData(0,0,n.width,n.height).data;let top=1e9,bot=0,bx=0;for(let y=0;y<n.height;y++)for(let X=0;X<n.width;X++)if(d[(y*n.width+X)*4+3]>120){top=Math.min(top,y);if(y>bot){bot=y;bx=X}}TIP[0]=EYE[0]=bx;TIP[1]=bot;EYE[1]=top+170;window.DBG=[top,bot,bx]}
window.DUR=END;window.ready=1;
