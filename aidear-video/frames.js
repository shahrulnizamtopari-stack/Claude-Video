import * as E from './eng.js';const{W,H,TAU,mk,cloth,emb,put,curve,thread,dashes,patch,label,props,IMG,rnd}=E;
const cv=document.getElementById('c'),x=cv.getContext('2d');
const bg=o=>x.drawImage(cloth(o),0,0);
const txt=(s,cx,y,size,col,font='Jost',wt=600,o={})=>{x.save();x.font=`${wt} ${size}px ${font}`;x.textAlign=o.al||'center';x.fillStyle=col;if(o.ls)x.letterSpacing=o.ls+'px';if(o.sh){x.shadowColor=o.sh;x.shadowBlur=14;x.shadowOffsetY=4}x.fillText(s,cx,y);x.restore()};
const sh=(f,b=40,dy=18)=>{x.save();x.shadowColor='rgba(60,10,30,.5)';x.shadowBlur=b;x.shadowOffsetY=dy;f();x.restore()};
const person=(k,cx,top,h,o={})=>{const p=patch(k,o.felt,o.st),s=h/p.height;x.save();x.translate(cx,top);x.rotate(o.r||0);x.shadowColor='rgba(60,10,30,.55)';x.shadowBlur=45;x.shadowOffsetX=10;x.shadowOffsetY=24;x.drawImage(p,-p.width*s/2,0,p.width*s,h);x.restore();return(px,py)=>[cx+(px-p.width/2)*s,top+py*s]};
const foot=()=>put(x,label('*anggaran kasar',{size:27,font:'Jost',wt:600,bg:'#fffaf3',fg:'#7a1f3d',st:['#0000','#0000','#0000']}),540,1642,{sh:8});
const tag=(name,cy,o={})=>{put(x,label(name,{size:96,...o}),540,cy,{r:-.025,sh:22})};
const unit=(s,cy)=>put(x,label(s,{size:38,font:'Jost',wt:700,bg:'#7a1f3d',fg:'#fff1e6'}),540,cy,{r:-.025,sh:12});
const cut=(pts,o)=>{x.save();x.shadowColor='rgba(50,10,25,.6)';x.shadowBlur=40;x.shadowOffsetY=14;x.beginPath();pts.forEach((p,i)=>i?x.lineTo(...p):x.moveTo(...p));x.closePath();x.fillStyle='#000';x.fill();x.clip();x.shadowColor='transparent';bg(o);x.restore()};
const F={
 hook(){bg({c:'#e3a3ad',fold:.75,satin:.55,dir:.7});
  put(x,emb('20',600,'#fff4e8'),500,640,{r:-.05,sh:24});put(x,emb('26',600,'#b3274f'),560,1130,{r:-.05,sh:24});
  const A=[-5.1,-1.0,8],r=[.25,.3,-.92];x.drawImage(props([{k:'needle',p:[-3.6,-4.2,3],r:[-.35,.2,-.72],s:.95},{k:'btn',p:[-6.1,10.3,0],r:[.4,-.4,.2],s:1.1,c:'#ffe3e6'},{k:'btn',p:[6.6,-9.4,2],r:[-.4,.5,.2],s:.9,c:'#bfe6d8'}]),0,0);
  thread(x,curve([[852,742],[960,640],[1010,420],[880,250],[640,230],[420,300],[250,250],[90,330],[-40,260]]),{w:17});
  txt('BUTIK & KELAS JAHITAN AIDEAR',540,1530,40,'#7a1f3d','Jost',700,{ls:5})},
 ask(){bg({c:'#fbeee2',fold:.35,satin:.15,dir:1.1});
  const P=[[1080,0]];for(let i=0;i<=40;i++){const t=i/40;P.push([1080-760*(1-t)**1.5+40*Math.sin(t*9),620*t**.8+20*Math.sin(t*14)])}cut(P,{c:'#d98796',fold:.9,satin:.6,dir:.9});
  const Q=[[0,1920],[0,1400]];for(let i=0;i<=40;i++){const t=i/40;Q.push([1080*t,1420+330*t**1.3+24*Math.sin(t*11)])}Q.push([1080,1920]);cut(Q,{c:'#a9d8c8',c2:'#fffdf6',pat:1,fold:.5,dir:.3});
  txt('Setahun di Aidear…',540,640,112,'#b3274f','Script',400);
  put(x,emb('Berapa ramai',142,'#7a1f3d',null),540,830,{sh:8});put(x,emb('dah menjahit?',142,'#c9305f',null),540,1010,{sh:8});
  thread(x,curve([[-30,1180],[160,1130],[330,1190],[500,1130],[610,1180],[640,1260],[560,1280],[560,1190],[720,1130],[900,1180],[1110,1110]]),{w:14})},
 tudung(){bg({c:'#f6dfdc',fold:.5,satin:.3,dir:.4});put(x,emb('2',1000,'#8d5c78'),300,800,{r:-.06,sh:26});
  const Q=[[0,1920],[0,1330]];for(let i=0;i<=50;i++){const t=i/50;Q.push([1080*t,1300-150*Math.sin(t*3.6+.4)+26*Math.sin(t*13)])}Q.push([1080,1920]);
  thread(x,curve([[-30,420],[180,300],[460,330],[700,260],[900,330],[1110,250]]),{w:14});
  person('tudung',650,330,1500,{r:.02});cut(Q.map(p=>[p[0],p[1]+110]),{c:'#99708a',fold:1,satin:.7,dir:1.2});
  tag('Tudung Aidear',1390);unit('2 PESERTA',1515);foot('#fff1e6')},
 tshirt(){bg({c:'#bfe0d4',fold:.3,satin:.15,dir:.2});for(let i=0;i<3;i++){x.save();x.translate(540,560);x.rotate(-.08+i*.08);x.strokeStyle='rgba(255,255,255,.5)';x.restore()}
  put(x,emb('3',860,'#d4496f'),540,560,{r:.04,sh:26});
  const m=person('tshirt',540,600,1080);
  thread(x,curve([[-30,330],[120,420],[90,600],[40,760],[160,800],[330,740]].slice(0,4)),{w:14});
  tag('T-shirt',1420);unit('3 PESERTA',1545);foot()},
 cardigan(){bg({c:'#eec3c4',c2:'#fbe9e6',pat:3,fold:.35,satin:.15,dir:.4});put(x,emb('4',1060,'#c9305f'),520,590,{sh:28});
  person('cardigan',560,500,1500);
  const L=[[0,0]],Rr=[[1080,0]];for(let i=0;i<=40;i++){const t=i/40,w=250-120*Math.sin(t*2.6)+14*Math.sin(t*17);L.push([w*.9,1920*t]);Rr.push([1080-w*.9,1920*t])}L.push([0,1920]);Rr.push([1080,1920]);
  cut(L,{c:'#3a343c',fold:1,satin:.45,dir:.05});cut(Rr,{c:'#3a343c',fold:1,satin:.45,dir:-.05,off:[300,0]});
  for(const S of[L,Rr])dashes(x,S.slice(1,-1).map(p=>[p[0]+(S==L?-22:22),p[1]]),{w:6});
  tag('Cardigan',1380);unit('4 PESERTA',1505);foot('#7a1f3d')},
 opah(){bg({c:'#f8ead9',fold:.45,satin:.2,dir:.8});
  const cx=540,cy=760,r=455;x.save();x.beginPath();x.arc(cx,cy,r,0,TAU);x.fillStyle='#1d2347';x.shadowColor='rgba(60,10,30,.55)';x.shadowBlur=50;x.shadowOffsetY=24;x.fill();x.clip();x.shadowColor='transparent';for(let i=-1;i<1;i++)for(let j=-1;j<1;j++){x.save();x.translate(cx+(i+.5)*560,cy+(j+.5)*520);x.scale(i?1:-1,j?1:-1);x.drawImage(IMG.floral,-280,-260,561,521);x.restore()}x.restore();
  for(const[w,c]of[[46,'#8c5a2c'],[38,'#d9a566'],[22,'#edc389'],[6,'#fae0b4']]){x.strokeStyle=c;x.lineWidth=w;x.beginPath();x.arc(cx,cy,r+8,0,TAU);x.stroke()}
  x.fillStyle='#d9a23c';x.beginPath();x.roundRect(cx-34,cy-r-62,68,74,10);x.fill();x.fillStyle='#fbe2a0';x.fillRect(cx-22,cy-r-54,9,58);
  put(x,emb('10',640,'#fff4e8'),540,640,{sh:30});person('opah',540,560,1380);
  thread(x,curve([[-30,1200],[120,1120],[230,1190],[150,1270],[90,1180],[260,1090]]),{w:14});
  tag('Baju Opah',1400);unit('10 PESERTA',1525);foot()},
 palazo(){bg({c:'#e9a7ae',fold:.5,satin:.4,dir:.6});
  for(let i=-9;i<=9;i++){const a=i*.115,a2=a+.115,o=[540,1560],R=1250;const q=t=>[o[0]+Math.sin(t)*R,o[1]-Math.cos(t)*R];x.beginPath();x.moveTo(...o);x.lineTo(...q(a-.0575));x.lineTo(...q(a2-.0575));x.closePath();const g=x.createLinearGradient(...q(a-.0575),...q(a2-.0575));g.addColorStop(0,'#15131c');g.addColorStop(.45,'#4a4456');g.addColorStop(1,'#1b1823');x.fillStyle=g;x.fill()}
  put(x,emb('16',720,'#f6c9ce'),540,500,{sh:30});person('palazo',540,350,1080);
  thread(x,curve([[-30,1010],[150,960],[330,1010]]),{w:14});thread(x,curve([[750,1030],[920,950],[1110,1010]]),{w:14});
  tag('Palazo',1445);unit('16 PESERTA',1565);foot()},
 sling(){bg({c:'#24305c',c2:'#e9edf7',pat:2,fold:.35,satin:.25,dir:.1});put(x,emb('24',860,'#fff4e8'),540,570,{r:-.03,sh:30});
  const m=person('sling',560,440,1440,{r:.03});
  thread(x,curve([[-30,240],[200,330],[330,520],[290,820],[120,960],[-30,930]]),{w:15});x.drawImage(props([{k:'btn',p:[6.9,6.6,0],r:[.3,-.5,.2],s:1.35,c:'#f6b9c4'},{k:'btn',p:[-7,-4.4,0],r:[-.3,.5,.9],s:1,c:'#ffe3a8'}]),0,0);
  tag('Sling Bag',1420);unit('24 PESERTA',1545);foot('#fff1e6')},
 tote(){bg({c:'#c9d8ac',fold:.5,satin:.3,dir:.5});put(x,emb('40',900,'#c9305f'),540,560,{r:.03,sh:30});
  person('tote',540,430,1440,{r:-.03});thread(x,curve([[-30,380],[130,300],[300,360],[360,260],[250,210],[230,330],[420,420]].slice(0,3)),{w:14});
  thread(x,curve([[1110,900],[960,980],[880,880],[980,820],[1000,960],[840,1080]]),{w:14});
  tag('Tote Bag',1420);unit('40 PESERTA',1545);foot()},
 scrunchie(){bg({c:'#eeaab6',fold:.75,satin:.55,dir:.7});put(x,emb('66',860,'#fff4e8'),540,470,{r:-.03,sh:30});
  const c=['#0f4a2c','#0f4a2c','#b8345c','#0f4a2c','#e7b7bf'],B=[];for(let i=0;i<15;i++){const a=i/15*TAU;B.push({k:'scr',c:c[i%5],p:[Math.cos(a)*6.3+(rnd(i)-.5),1.5+Math.sin(a)*10.3+(rnd(i+5)-.5)*2,-3],r:[rnd(i)*2-1,rnd(i+2)*2-1,i],s:.85+rnd(i+8)*.5})}
  x.save();x.shadowColor='rgba(60,10,30,.5)';x.shadowBlur=24;x.shadowOffsetY=20;x.drawImage(props(B),0,0);x.restore();
  person('scrunchie',540,640,1000);
  x.save();x.shadowColor='rgba(60,10,30,.5)';x.shadowBlur=24;x.shadowOffsetY=20;x.drawImage(props([{k:'scr',p:[-4.1,-8.6,10],r:[.5,.4,0],s:1.35},{k:'scr',c:'#b8345c',p:[4.3,-8.7,9],r:[-.4,-.5,1],s:1.3},{k:'scr',p:[4.6,-1.5,11],r:[.6,-.6,2],s:1.15}]),0,0);x.restore();
  tag('Scrunchies',1400);unit('66 PESERTA',1525);foot()},
 quilt(){bg({c:'#b3274f',fold:.5,satin:.4,dir:.5});
  const K=['tudung','tshirt','cardigan','opah','palazo','sling','tote','scrunchie'],C=['#f6dfdc','#bfe0d4','#eec3c4','#f8ead9','#e9a7ae','#c9d3ee','#d8e7b5','#f3c0c9'],SW=252,SH=370;
  K.forEach((k,i)=>{const X=36+i%4*SW,Y=i<4?240:950;x.save();x.beginPath();x.rect(X+5,Y+5,SW-10,SH-10);x.shadowColor='rgba(50,5,20,.6)';x.shadowBlur=18;x.shadowOffsetY=8;x.fill();x.clip();x.shadowColor='transparent';bg({c:C[i],fold:.3,satin:.1,c2:'#fffaf4',pat:i%2?3:0});
   const p=patch(k),h={tudung:820,tshirt:390,cardigan:700,opah:700,palazo:640,sling:700,tote:640,scrunchie:285}[k],w=p.width*h/p.height;x.shadowColor='rgba(60,10,30,.5)';x.shadowBlur=14;x.drawImage(p,X+SW/2-w*(k=='tudung'?.52:.5),Y+(h<300?100:h<400?60:25),w,h);x.restore();dashes(x,[[X+18,Y+18],[X+SW-18,Y+18],[X+SW-18,Y+SH-18],[X+18,Y+SH-18],[X+18,Y+18]],{w:5,len:18,gap:11})});
  put(x,emb('165',400,'#fff4e8'),540,782,{sh:26});
  txt('penyertaan kelas jahitan',540,1425,70,'#fff1e6','Yeseva',400,{sh:'rgba(60,0,20,.6)'});txt('sepanjang 2026',540,1530,84,'#ffd98a','Script',400,{sh:'rgba(60,0,20,.6)'});foot('#ffd9df');
  thread(x,curve([[-30,1740],[200,1710],[420,1755],[640,1715],[860,1760],[1110,1700]]),{w:13})},
 end(){bg({c:'#fbeee6',fold:.6,satin:.5,dir:.7});const s=IMG.sign,w=980;
  sh(()=>x.drawImage(s,540-w/2,400,w,w*s.height/s.width),50,24);
  txt('Terima kasih, semua!',540,1085,104,'#b3274f','Script',400);put(x,emb('2027',230,'#c9305f',null),540,1230,{sh:10});
  put(x,label('giliran anda pula',{size:72}),540,1420,{sh:18});txt('[ WhatsApp / IG / lokasi ]',540,1580,42,'#a3607a','Jost',600);
  thread(x,curve([[-30,1010],[110,960],[190,1010],[150,1070],[70,1040],[60,1180],[120,1300],[60,1420],[-30,1400]]),{w:13});thread(x,curve([[1110,950],[960,1010],[1000,1150],[930,1290],[1010,1400],[1110,1380]]),{w:13})}
};
await E.load();window.NAMES=Object.keys(F);window.draw=n=>{x.clearRect(0,0,W,H);x.save();F[n]();x.restore()};window.ready=1;
