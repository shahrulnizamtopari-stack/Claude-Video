"""Build boards/scene.html: patches tools/source-demo.html (inflation-basket-shrink demo from
doorlessai/explainer-video @ 54a75ec, MIT) with Malaysian goods, the RM coin and tools/panels.js.
usage: python3 tools/build_scene.py"""
import csv,json,pathlib
here=pathlib.Path(__file__).resolve().parent.parent; cpi=here/'assets/data/cpi_november.csv'
s=(here/'tools/source-demo.html').read_text()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
rows=[r for r in csv.DictReader(open(cpi)) if r['date'].endswith('-11-01') and '2011'<=r['date'][:4]<='2026']
ser={d:[float(r['index']) for r in rows if r['division']==d] for d in ('01','overall')}
assert all(len(v)==16 for v in ser.values())
norm={k:[round(100*x/v[0],2) for x in v] for k,v in ser.items()}
rep('</head>','''<style>
@font-face{font-family:Anton;src:url(/assets/fonts/Anton.woff2);font-weight:100 900}
@font-face{font-family:Inter;src:url(/assets/fonts/inter-latin-700-normal.woff2);font-weight:100 900}
</style></head>''')
for a,b in (('/node_modules/three/build/three.module.js','/assets/lib/three.module.min.js'),('/core/runtime/stage.js','/assets/lib/stage.js'),('/core/runtime/motion.js','/assets/lib/motion.js'),('/core/runtime/physical-world.js','/assets/lib/physical-world.js')): rep(a,b)
rep('// U.S. all items','await Promise.all([document.fonts.load("700 90px Anton"),document.fonts.load("700 40px Inter")]);\nconst FOOD=%s, ALL=%s;\n// U.S. all items'%(json.dumps(norm['01']),json.dumps(norm['overall'])))
rep('const value = real.at(-1);','const value = 10000/FOOD.at(-1);')
rep('duration: 24, fps: 30','duration: 12, fps: 30')
rep('"DIN Condensed", Impact, "Arial Narrow", "DejaVu Sans", sans-serif','Anton, sans-serif')
rep("const body = 'Arial, Helvetica, sans-serif';","const body = 'Inter, sans-serif';")
rep('"OATS"','"BISKUT"')
# RM on the coin instead of a dollar sign
cut('const die = new THREE.Shape();','const lostAngle','''
const poly=(pts,hole)=>{const q=new THREE.Shape(pts.map(p=>new THREE.Vector2(...p)));if(hole)q.holes.push(new THREE.Path(hole.map(p=>new THREE.Vector2(...p))));return q;};
const letterR=poly([[-1.16,-.8],[-.84,-.8],[-.84,-.2],[-.66,-.2],[-.42,-.8],[-.07,-.8],[-.36,-.1],[-.17,.04],[-.09,.24],[-.09,.5],[-.2,.72],[-.42,.82],[-1.16,.82]],[[-.84,.12],[-.5,.12],[-.41,.2],[-.41,.44],[-.5,.53],[-.84,.53]]);
const letterM=poly([[.06,-.8],[.36,-.8],[.36,.2],[.55,-.42],[.73,-.42],[.92,.2],[.92,-.8],[1.22,-.8],[1.22,.82],[.86,.82],[.64,.1],[.42,.82],[.06,.82]]);
for(const L of [letterR,letterM]) mesh(coin,new THREE.ExtrudeGeometry(L,{depth:.12,bevelThickness:.04,bevelSize:.03,bevelSegments:4}),bright,-.03,0,.198);
''')
# Malaysian groceries
cut('const blue = paint("#126994")','// Crimp the seams','''
const pouchLabel=(name,sub,c1,c2,ink)=>{const m=printed(surface(1536,1024,(c,w,h)=>{
  c.fillStyle=gradient(c,0,0,0,h,c2,c1,c1,c2);c.fillRect(0,0,w,h);
  c.fillStyle=ink;for(const y of [70,910])c.fillRect(0,y,w,26);
  c.textAlign="center";c.font="700 190px "+display;c.fillText(name,768,520,350);
  c.font="700 96px "+display;c.fillText(sub,768,680,330);disc(c,768,235,70,ink);disc(c,768,235,52,c1);
  }));m.side=THREE.DoubleSide;m.roughness=.45;return m;};
const L={};
const tinLabel=printed(surface(1536,512,(c,w,h)=>{c.fillStyle=gradient(c,0,0,0,h,"#c8241a","#e8402a","#8f150f");c.fillRect(0,0,w,h);
  c.fillStyle="#ffcf36";c.fillRect(0,40,w,34);c.fillRect(0,440,w,34);c.textAlign="center";c.fillStyle="#fff6de";c.font="700 190px "+display;
  for(const x of [384,1152])c.fillText("SARDIN",x,330,440);}));
const flat=(name,c1,ink,w=512,h=512)=>printed(surface(w,h,(c)=>{c.fillStyle=c1;c.fillRect(0,0,w,h);c.fillStyle=ink;c.fillRect(0,h*.1,w,h*.05);c.fillRect(0,h*.86,w,h*.05);
  c.textAlign="center";c.font="700 "+h*.36+"px "+display;c.fillText(name,w/2,h*.64,w*.86);}));
const build={};
function defineGoods(){
 const bag=(m,w,h,d=1)=>g=>{const o=mesh(g,pouch,m,0,0,0);o.scale.set(w/2,h/2.82,d*w/2);return o;};
 build.beras=bag(pouchLabel("BERAS","10 KG","#f3ead2","#d9c69a","#1f6b36"),1.75,2.75);
 build.tepung=bag(pouchLabel("TEPUNG","1 KG","#f7f4ea","#cfd6dc","#1d4f91"),1.12,1.75);
 build.kopi=bag(pouchLabel("KOPI","200 G","#6b2f14","#3a1508","#ffcf36"),1.3,2.1);
 build.gula=bag(pouchLabel("GULA","1 KG","#fdfdfb","#d8dde2","#c42021"),.98,1.4);
 build.minyak=bag(pouchLabel("MINYAK","1 KG","#f4b92c","#d48a10","#8e1a12"),.98,1.45);
 build.kari=bag(pouchLabel("KARI","250 G","#e07a14","#a94a08","#fff6de"),.86,1.2);
 build.sardin=g=>{drum(g,tinLabel,0,.62,0,.43,1.12).rotation.y=-pi/2;for(const y of [.05,1.2]){ring(g,chrome,0,y,0,.43,.035).rotation.x=pi/2;}drum(g,chrome,0,1.2,0,.41,.03);};
 const san=flat("SANTAN","#f5fbf4","#1f7a3a"),mi=flat("MI SEGERA","#f0b21c","#b3170f",900,512);
 build.santan=g=>{box(g,san,0,.62,0,.62,1.2,.42);};
 build.mi=g=>{box(g,mi,0,.42,0,1.25,.8,.5);};
 const shell=paint("#d99a66",.6),tray=paint("#9a948a",.95);
 build.telur=g=>{box(g,tray,0,.1,0,1.95,.2,1.05);for(let i=0;i<6;i++)for(let j=0;j<3;j++)oval(g,shell,-.79+i*.316,.34,-.33+j*.33,.145,.2,.145);};
 const onion=PhysicalMaterials.paper("#c98a35"),stem=paint("#8d5a22");
 build.bawang=g=>{for(const [x,z,r] of [[-.27,.05,.33],[.3,.1,.31],[.02,-.2,.34]]){oval(g,onion,x,r*.9,z,r,r*.9,r);drum(g,stem,x,r*1.86,z,.05,.18,.02);}};
 const hen=paint("#f3cfa3",.5);
 build.ayam=g=>{oval(g,hen,0,.5,0,.74,.5,.52);oval(g,hen,-.2,.66,.1,.45,.38,.42);for(const z of [-.36,.38]){const l=oval(g,hen,.56,.5,z,.4,.21,.21);l.rotation.z=.5;rod(g,ivory,[.82,.66,z],[1.06,.82,z],.055);oval(g,ivory,1.08,.84,z,.08,.08,.08);const wg=oval(g,hen,-.32,.62,z*1.35,.3,.13,.12);wg.rotation.z=-.4;}};
}
''')
rep('const pouch = pouchGeometry();','''const pouch = pouchGeometry();
defineGoods();
for(const [k,x,y,z,ry,sc] of [["beras",-.82,1.0,-.62,.08,1.02],["tepung",.5,1.5,-.66,-.05,1.05],["kopi",1.36,1.25,-.5,-.12,1.06],
  ["gula",-1.62,.2,.55,.1,.95],["santan",-.72,.2,.66,.2,1],["minyak",.12,.2,.6,-.05,.95],["bawang",1.02,.2,.62,0,.95],["mi",1.63,.98,.3,-.2,.86],
  ["telur",-.42,1.62,.42,.05,.92],["sardin",-2.0,1.42,.3,.35,.95],["ayam",.98,1.6,.5,.25,.68],["kari",2.02,1.35,.35,-.2,.95]]){
  const g=item(x,y,z,k==="kopi");g.rotation.y=ry;g.userData.size=sc;build[k](g);}
const rows3=[["sardin","kopi","beras"],["gula","minyak","ayam"]].map((ks,j)=>{const G=group(scene);
  ks.forEach((k,i)=>{const g=group(G,[[-1.95,-.05,1.78],[-1.9,-.02,1.72]][j][i],.01,[.35,.1,-.15][i]);
   g.scale.setScalar([[1.25,1.0,.92],[1.3,1.3,.98]][j][i]);g.rotation.y=[.12,-.03,-.1][i];build[k](g);});return G;});
let row=-1, noProps=false;''')
rep('  floor.visible=basket.visible || scale.visible || compare.visible;','''  if(row>=0||noProps){compare.visible=false;coin.visible=false;}
  rows3.forEach((g,i)=>g.visible=i===row);
  floor.visible=basket.visible || scale.visible || compare.visible || row>=0;''')
rep('object.scale.y*=height*(shot===0 ? .88 : 1)','object.scale.y*=height')
# panels
cut('st.start(t=>{','</script>',(here/'tools/panels.js').read_text()+'\n')
(here/'boards/scene.html').write_text(s)
