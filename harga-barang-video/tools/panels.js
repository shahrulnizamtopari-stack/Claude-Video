// Twelve storyboard panels. t = panel index; each borrows a camera moment from the source demo.
const PRICE=[["2022", 129.0], ["2023", 130.9], ["2024", 133.3], ["2025", 135.1], ["2026", 137.6]];
function rows(list,y0=188,tag){
  let y=y0; list.forEach(([text,w,h,light],i)=>{strip(text,(st.W-w)/2,y,w,h,light??i===0,31+i*7+Math.round(w),[-.023,.011,-.014][i],1);y+=h+10;});
  if(tag){ctx.font="700 38px "+body;const w=Math.min(930,ctx.measureText(tag).width+70);y+=14;torn((st.W-w)/2,y,w,74,"#100e0deb",83,.44);label(tag,540,y+38,w-40,38,cream);}
}
function cap(parts){ // [text, key?]
  const size=48; ctx.font="700 "+size+"px "+body; const sp=ctx.measureText(" ").width;
  const ws=parts.map(([s])=>ctx.measureText(s).width), W0=ws.reduce((a,b)=>a+b,0)+sp*(parts.length-1), k=Math.min(1,880/W0);
  const w=W0*k+64,y=1548; torn(540-w/2,y-46,w,92,"#0a0909f5",89,.41);
  let x=540-W0*k/2; parts.forEach(([s,key],i)=>{st.drawText(s,x,y,{family:body,weight:700,size:size*k,color:key?yellow:cream,align:"left",baseline:"middle",role:"caption"});x+=(ws[i]+sp)*k;});
}
function src(s){st.drawText(s,540,1640,{family:body,weight:700,size:27,color:"#fff6dea8",align:"center",baseline:"middle",role:"source"});}
function tag(x,y,name,a,b,light,ang,w=300){
  strip(name,x-w/2,y,w,82,light,61+x|0,ang,1);
  torn(x-w/2+6,y+92,w-12,66,cream,x|0,.6);label(a,x,y+126,w-40,38,black);
  if(b)strip(b,x-w/2+16,y+166,w-32,78,false,77+x|0,-ang,1);
}
function scene3(t,shot,u,o={}){row=o.row??-1;noProps=!!o.noProps;backdrop(t,shot,u);shoot(t,shot,u);vignettePass();}
function sheet(top,h){ctx.save();ctx.shadowColor="#070302a6";ctx.shadowBlur=35;torn(-22,top,1124,h,cream,102,2.2);ctx.restore();}
const panels=[
 ()=>{scene3(1.6,0,.5);coin.visible=false;rows([["12 BARANG DAPUR",800,118],["RM101",640,222]],188,"Januari 2022");cap([["Awal"],["2022,"],["RM101",1]]);src("PriceCatcher KPDN · harga median, kedai yang sama");},
 ()=>{scene3(4.2,1,.35);rows([["BARANG SAMA",700,118],["RM123",660,222]],188,"November 2026");sticker("+RM22",872,790,112,1);cap([["Sekarang,"],["RM123",1]]);src("PriceCatcher KPDN · harga median, kedai yang sama");},
 ()=>{scene3(17,4,.5,{row:0});rows([["YANG NAIK",600,118],["PALING RASA",820,170]]);
   tag(205,1236,"SARDIN","RM8.40 → 11.30","+RM2.90",true,-.03,316);tag(540,1236,"KOPI","RM17.70 → 23.73","+RM6",true,.02,316);tag(876,1236,"BERAS 10KG","RM28.98 → 35.99","+RM7",true,-.02,316);cap([["Beras"],["naik"],["tujuh ringgit",1]]);src("Jan 2022 → Nov 2026 · sardin 425g, kopi 200g, beras import 5%");},
 ()=>{scene3(17,4,.5,{row:1});rows([["TAK SEMUA",600,118],["NAIK",430,190]]);
   tag(205,1236,"GULA","RM2.85 → 2.85","SAMA",true,-.03,316);tag(540,1236,"MINYAK","RM2.50 → 2.50","SAMA",true,.02,316);tag(876,1236,"AYAM","RM8.99 → 8.50","−49 SEN",true,-.02,316);cap([["Gula,"],["minyak paket,"],["sama je",1]]);src("Gula kasar 1kg · minyak paket 1kg · ayam standard 1kg");},
 ()=>{scene3(7.3,1,.9);rows([["MASIH BAWA RM101?",840,118],["KOPI KELUAR",800,190]],188,"11 barang = RM99   ·   + kopi = RM123");cap([["Kopi"],["kena"],["keluar",1],["dari bakul"]]);src("RM122.77 − RM23.73 = RM99.04");},
 ()=>{scene3(20,5,.4,{noProps:true});rows([["INFLASI CUMA",640,118],["1.9%",560,250]],188,"Setahun hingga November 2026");
   sheet(850,560);const base=1290;
   const v=PRICE;const X=i=>84+i*187;v.forEach(([yr,val],i)=>{const y=base-val*2.1;torn(X(i),y,165,base-y,i===4?red:black,50+i,.7);label(val.toFixed(1),X(i)+82,y-30,170,38,i===4?red:black);label(yr,X(i)+82,base+38,150,36,black);});
   label("Paras harga (2010 = 100)",540,902,900,34,black);cap([["Naik perlahan,"],["bukan turun",1]]);src("DOSM · Indeks Harga Pengguna, setiap November");},
 ()=>{scene3(20,5,.4,{noProps:true});rows([["15 TAHUN",520,118],["MAKANAN +52%",880,200]]);
   sheet(610,800);const l=130,r=800,tp=730,bt=1270,X=i=>lerp(l,r,i/15),Y=v=>lerp(bt,tp,(v-100)/55);
   label("November 2011 = 100",540,668,900,34,black);
   for(const k of [100,120,140]){line(ctx,[[l,Y(k)],[r,Y(k)]],"#35240c40",2);label(String(k),l-14,Y(k),80,32,black,"right");}
   for(const i of [0,5,10,15])label(String(2011+i),X(i),bt+48,120,34,black);
   const pa=ALL.map((v,i)=>[X(i),Y(v)]),pf=FOOD.map((v,i)=>[X(i),Y(v)]);
   ctx.beginPath();pf.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));[...pa].reverse().forEach(([x,y])=>ctx.lineTo(x,y));ctx.closePath();ctx.fillStyle="#d2442633";ctx.fill();
   line(ctx,pa,black,9);line(ctx,pf,red,13);for(const [p,c] of [[pa.at(-1),black],[pf.at(-1),red]]){disc(ctx,...p,17,cream);disc(ctx,...p,12,c);}
   label("MAKANAN",r+34,Y(FOOD.at(-1))-22,215,32,red,"left");label("+52%",r+34,Y(FOOD.at(-1))+30,215,58,red,"left","body",display);
   label("SEMUA",r+34,Y(ALL.at(-1))-22,215,32,black,"left");label("+32%",r+34,Y(ALL.at(-1))+30,215,58,black,"left","body",display);
   cap([["Makanan"],["naik"],["52 peratus",1]]);src("DOSM · makanan & minuman lawan semua barang dan perkhidmatan");},
 ()=>{scene3(10.6,2,.94);rows([["RM100 HARI NI",720,118],["= RM66",660,222]],188,"Nilai makanan, harga 2011");cap([["Beli makanan"],["macam"],["RM66 dulu",1]]);src("DOSM · 106.3 ÷ 161.6 × RM100 = RM65.78");},
 ()=>{scene3(12.6,3,.4);rows([["HARGA SAMA",640,118],["500 g",620,222]]);sticker("RM5",872,790,104,1);cap([["Tag harga"],["tak berubah",1]]);src("Contoh kiraan, bukan jenama sebenar");},
 ()=>{scene3(17.6,4,.65);measurePacks(2.2);rows([["SETIAP GRAM",680,118],["+11%",640,222]],188,"1.00 sen  →  1.11 sen");strip("500 g",160,1385,298,96,false,54,-.035,1);strip("450 g",622,1385,298,96,true,55,.04,1);cap([["Kau bayar"],["11 peratus",1],["lebih"]]);src("Contoh kiraan: RM5 ÷ 500 g lawan RM5 ÷ 450 g");},
 ()=>{scene3(17.6,4,.65);rows([["JANGAN TENGOK TAG JE",840,118],["HARGA ÷ GRAM",800,180]]);
   for(const [x,p,g,k,l] of [[309,"RM5.30","500 g","1.06 sen/g",true],[771,"RM5.00","450 g","1.11 sen/g",false]]){strip(p,x-160,1200,320,104,l,90+x,l?-.03:.03,1);torn(x-150,1316,300,66,cream,x,.6);label(g,x,1350,260,38,black);torn(x-150,1394,300,72,l?yellow:"#100e0df0",x+3,.6);label(k,x,1431,270,42,l?black:cream);}
   ctx.save();ctx.translate(309,700);ctx.rotate(-.12);ctx.strokeStyle=red;ctx.lineWidth=9;ctx.fillStyle="#fff6dee6";ctx.beginPath();ctx.roundRect(-205,-52,410,104,12);ctx.fill();ctx.stroke();headline("LEBIH MURAH",0,0,350,58,red);ctx.restore();
   cap([["Nampak mahal,"],["sebenarnya"],["lebih murah",1]]);src("Contoh kiraan");},
 ()=>{scene3(2.6,0,.75);coin.visible=false;rows([["BARANG APA",640,118],["PALING NAIK?",840,200]],188,"Komen ↓");cap([["Barang apa"],["kau rasa"],["paling naik?",1]]);src("Bakul penuh semula → sambung ke frame 1 (loop)");}
];
st.start(t=>{const i=Math.min(11,Math.floor(t+1e-6));panels[i]();
  ctx.save();ctx.globalAlpha=.082;ctx.globalCompositeOperation="overlay";ctx.fillStyle=fibers;ctx.fillRect(0,0,st.W,st.H);ctx.restore();});
