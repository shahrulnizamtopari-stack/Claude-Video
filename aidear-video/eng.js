import * as THREE from './assets/lib/three.module.min.js';
import {PATCH} from './assets/patch/patches.js';
export const W=1080,H=1920,TAU=Math.PI*2;
export const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
export const rnd=s=>{let x=Math.sin(s*127.1+311.7)*43758.5453;return x-Math.floor(x)};
export const hex=h=>[1,3,5].map(i=>parseInt(h.substr(i,2),16));
export const IMG={};
export async function load(){
  for(const[n,f]of[['Yeseva','Yeseva'],['Jost','Jost'],['Script','Great']]){const ff=new FontFace(n,`url(assets/fonts/${f}.woff2)`,n=='Jost'?{weight:'400 800'}:{});document.fonts.add(await ff.load())}
  const im=(k,u)=>new Promise((r,j)=>{const i=new Image();i.onload=()=>{IMG[k]=i;r()};i.onerror=j;i.src=u});
  await Promise.all([...Object.keys(PATCH).map(k=>im(k,`assets/patch/${k}.png`)),im('mark','assets/patch/mark.png'),im('word','assets/patch/word.png'),im('floral','assets/patch/floral.jpg'),...Object.keys(PATCH).map(k=>im('p_'+k,`assets/photos/${k}.jpg`))]);
}
// ---------- cloth: one shader, real folds + weave ----------
const clothC=mk(W,H),R=new THREE.WebGLRenderer({canvas:clothC,antialias:false,preserveDrawingBuffer:true});
const cu={c:{value:new THREE.Color()},c2:{value:new THREE.Color()},t:{value:0},fold:{value:1},dir:{value:.5},pat:{value:0},satin:{value:.5},off:{value:new THREE.Vector2()}};
const cs=new THREE.Scene(),cc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
cs.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),new THREE.ShaderMaterial({uniforms:cu,vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`
uniform vec3 c,c2;uniform float t,fold,dir,pat,satin;uniform vec2 off;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float H(vec2 p){float a=cos(dir),b=sin(dir);vec2 q=vec2(a*p.x+b*p.y,-b*p.x+a*p.y);
 q.x+=.35*n(q*1.1+t*.15)+.12*n(q*2.7+9.);float u=q.x*3.1+n(vec2(q.x*.7,q.y*.45)+t*.1)*2.2;
 return fold*(.5*pow(.5+.5*sin(u*2.),1.6)+.2*sin(u*4.3+q.y)+.5*n(q*1.3+3.));}
void main(){vec2 p=(gl_FragCoord.xy+off)/1080.;float e=.004;float h0=H(p);
 vec3 N=normalize(vec3((h0-H(p+vec2(e,0)))/e*.16,(h0-H(p+vec2(0,e)))/e*.16,1.));
 vec2 w=(gl_FragCoord.xy+off)+h0*26.;vec2 k=w/5.;vec2 ci=floor(k),cf=fract(k)-.5;float chk=mod(ci.x+ci.y,2.);
 float wv=chk>.5?cos(cf.x*3.14)*(.75+.25*cos(cf.y*6.28)):cos(cf.y*3.14)*(.75+.25*cos(cf.x*6.28));
 vec3 L=normalize(vec3(-.45,.6,.72));float d=max(dot(N,L),0.);vec3 Hv=normalize(L+vec3(0,0,1));
 float s=pow(max(dot(N,Hv),0.),22.)*satin;
 vec3 col=c;
 if(pat>.5&&pat<1.5){vec2 g=step(.5,fract(w/96.));col=mix(c,c2,.5*(g.x+g.y));}
 if(pat>1.5&&pat<2.5){float g=smoothstep(.46,.5,abs(fract(w.x/120.)-.5)*1.25);col=mix(c,c2,g);}
 if(pat>2.5){vec2 q=w/110.;q.x+=.5*mod(floor(q.y),2.);float g=1.-smoothstep(.1,.12,length(fract(q)-.5));col=mix(c,c2,g);}
 col*=.42+.98*d;col*=.9+.14*wv+.05*(h(ci)-.5);col+=s*mix(vec3(1),c,.3)*.55;
 vec2 v=gl_FragCoord.xy/vec2(1080.,1920.)-.5;col*=1.-.3*dot(v,v);
 gl_FragColor=vec4(col,1.);}`})));
export function cloth(o={}){const set=(u,h)=>u.value.setRGB(...hex(h).map(v=>v/255));
  set(cu.c,o.c||'#e9b8bd');set(cu.c2,o.c2||o.c||'#ffffff');cu.t.value=o.t||0;cu.fold.value=o.fold??.7;cu.dir.value=o.dir??.5;cu.pat.value=o.pat||0;cu.satin.value=o.satin??.3;cu.off.value.set(...(o.off||[0,0]));
  R.render(cs,cc);return clothC}
// ---------- embroidery: satin-stitched text ----------
const blur=(c,r)=>{const b=mk(c.width,c.height),x=b.getContext('2d');x.filter=`blur(${r}px)`;x.drawImage(c,0,0);return x.getImageData(0,0,c.width,c.height).data};
export function embImg(k,w,col,per,jag=1,ang=-.75){const key='I'+k+w+col;if(cache[key])return cache[key];const i=IMG[k],h=Math.round(i.height*w/i.width),c=mk(w,h);c.getContext('2d').drawImage(i,0,0,w,h);return cache[key]=stitch(c,col,ang,per,Math.max(3,per*1.6),jag,.55)}
function stitch(mask,col,ang,per,puff,jag=5,lift=0){const w=mask.width,h=mask.height,A=mask.getContext('2d').getImageData(0,0,w,h).data,B=blur(mask,puff),out=mk(w,h),x=out.getContext('2d'),D=x.createImageData(w,h),O=D.data,C=hex(col),ca=Math.cos(ang),sa=Math.sin(ang);
  for(let j=2;j<h-2;j++)for(let i=2;i<w-2;i++){const k=(j*w+i)*4;if(B[k+3]<8)continue;
    const u=(-sa*i+ca*j)/per,v=ca*i+sa*j,id=Math.floor(u),f=u-id,r=rnd(id),jj=(r-.5)*jag;
    const ii=Math.round(i+ca*jj),jy=Math.round(j+sa*jj),q=(Math.min(h-1,Math.max(0,jy))*w+Math.min(w-1,Math.max(0,ii)))*4;const a=A[q+3];if(!a)continue;
    const nx=(B[k-5]-B[k+11])/255*puff*.5,ny=(B[k-8*w+3]-B[k+8*w+3])/255*puff*.5;
    const len=64,g=((v+r*len*3.1)%len+len)%len,br=Math.min(1,Math.min(g,len-g)/3);
    const p=Math.sin(Math.PI*f);let l=.5+.42*p+.22*(rnd(id+9)-.5);l*=.72+.28*br;l*=1+Math.max(-.5,Math.min(.45,(-nx*.5-ny*.85)*-0.55));
    const edge=Math.min(1,B[k+3]/255*1.5-.25);l*=.62+.45*edge;
    l=l*(1-lift)+.97*lift;
    const sp=Math.pow(p,6)*Math.max(0,.34-Math.abs(((v/210+u*.01)%1+1)%1-.5))*1.1;
    O[k]=Math.min(255,C[0]*l*1.12+sp*200);O[k+1]=Math.min(255,C[1]*l*1.12+sp*195);O[k+2]=Math.min(255,C[2]*l*1.12+sp*185);O[k+3]=a}
  x.putImageData(D,0,0);return out}
const cache={};
export function emb(text,size,col='#c9305f',edge='#e2b04a',font='Yeseva',o={}){const key=[text,size,col,edge,font].join();if(cache[key])return cache[key];
  let c=mk(10,10),x=c.getContext('2d');x.font=`${o.wt||400} ${size}px ${font}`;const m=x.measureText(text),pad=40,w=Math.ceil(m.actualBoundingBoxRight+m.actualBoundingBoxLeft)+pad*2,h=Math.ceil(m.actualBoundingBoxAscent+m.actualBoundingBoxDescent)+pad*2;
  const mask=s=>{const c=mk(w,h),x=c.getContext('2d');x.font=`${o.wt||400} ${size}px ${font}`;x.lineJoin='round';const X=pad+m.actualBoundingBoxLeft,Y=pad+m.actualBoundingBoxAscent;x.lineWidth=s;s?x.strokeText(text,X,Y):x.fillText(text,X,Y);return c};
  const out=mk(w,h),q=out.getContext('2d'),sw=Math.max(7,size*.032);
  q.drawImage(stitch(mask(0),col,-.75,Math.max(3.2,size*.011),Math.max(4,size*.03)),0,0);
  if(edge)q.drawImage(stitch(mask(sw),edge,.7,Math.max(3,size*.009),Math.max(2,sw*.3)),0,0);
  const ch=mk(w,h),z=ch.getContext('2d');z.font=`${o.wt||400} ${size}px ${font}`;z.setLineDash([14,11]);z.lineWidth=4;z.strokeStyle='rgba(255,255,255,.85)';z.strokeText(text,pad+m.actualBoundingBoxLeft,pad+m.actualBoundingBoxAscent);out.chalk=ch;
  return cache[key]=out}
export function put(x,im,cx,cy,o={}){const s=o.s||1;x.save();x.translate(cx,cy);x.rotate(o.r||0);x.scale(s,s);x.globalAlpha=o.a??1;if(o.sh!==0){x.shadowColor='rgba(60,15,30,.55)';x.shadowBlur=o.sh||16;x.shadowOffsetX=5;x.shadowOffsetY=10}x.drawImage(im,-im.width/2,-im.height/2);x.restore()}
// ---------- gold thread ----------
export function curve(P,n=14){const o=[];for(let i=0;i<P.length-1;i++){const a=P[i-1]||P[i],b=P[i],c=P[i+1],d=P[i+2]||c;for(let k=0;k<n*4;k++){const t=k/(n*4),f=j=>.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t*t*t);o.push([f(0),f(1)])}}o.push(P.at(-1));return o}
export function resample(p,step){const o=[p[0]];let L=0;for(let i=1;i<p.length;i++){let[a,b]=p[i-1],[c,d]=p[i],l=Math.hypot(c-a,d-b);while(l>0&&L+l>=step){const t=(step-L)/l;a+=(c-a)*t;b+=(d-b)*t;o.push([a,b]);l=Math.hypot(c-a,d-b);L=0}L+=l}return o}
const trace=(x,p)=>{x.beginPath();p.forEach((q,i)=>i?x.lineTo(...q):x.moveTo(...q))};
export function thread(x,pts,o={}){const w=o.w||13,c=o.c||['#7c4d10','#d79f35','#ffe9a6'],p=resample(pts,w*.52);x.save();x.lineCap=x.lineJoin='round';
  x.save();x.shadowColor='rgba(50,10,25,.6)';x.shadowBlur=w*.9;x.shadowOffsetX=w*.35;x.shadowOffsetY=w*(o.lift||.9);x.strokeStyle=c[0];x.lineWidth=w;trace(x,p);x.stroke();x.restore();
  x.strokeStyle=c[1];x.lineWidth=w*.74;trace(x,p);x.stroke();
  for(let i=1;i<p.length-1;i++){const a=Math.atan2(p[i+1][1]-p[i-1][1],p[i+1][0]-p[i-1][0]);x.save();x.translate(...p[i]);x.rotate(a+.75);x.fillStyle=c[1];x.beginPath();x.ellipse(0,0,w*.56,w*.25,0,0,TAU);x.fill();x.strokeStyle=c[0];x.globalAlpha=.55;x.lineWidth=w*.07;x.stroke();x.globalAlpha=.9;x.fillStyle=c[2];x.beginPath();x.ellipse(-w*.1,-w*.06,w*.32,w*.09,0,0,TAU);x.fill();x.restore()}
  x.restore()}
export function dashes(x,pts,o={}){const pr=o.p??1;const len=o.len||24,gap=o.gap||13,w=o.w||7,c=o.c||['#8a5414','#dca63c','#fff0b8'],p=resample(pts,1),N=p.length;for(let i=0;i+len<N*pr;i+=len+gap){const a=p[i],b=p[i+len>>0],m=p[i+(len>>1)];x.save();x.lineCap='round';x.shadowColor='rgba(60,20,30,.5)';x.shadowBlur=4;x.shadowOffsetY=3;const L=(s,c,dy=0)=>{x.strokeStyle=c;x.lineWidth=s;x.beginPath();x.moveTo(a[0],a[1]+dy);x.quadraticCurveTo(m[0],m[1]+dy,b[0],b[1]+dy);x.stroke()};L(w,c[0]);x.shadowColor='transparent';L(w*.7,c[1]);L(w*.22,c[2],-w*.12);x.restore()}}
// ---------- a person as a sewn-on felt patch ----------
const inset=(P,d)=>{const n=P.length;return P.map((p,i)=>{const a=P[(i-3+n)%n],b=P[(i+3)%n],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1;return[p[0]+(b[1]-a[1])/l*d*inset.s,p[1]-(b[0]-a[0])/l*d*inset.s]})};inset.s=-1;
export function patch(k,felt='#fff6ee',st){const key='P'+k+felt+st;if(cache[key])return cache[key];const q=PATCH[k],c=mk(q.w,q.h),x=c.getContext('2d');
  const P=q.pts;let A=0;P.forEach((p,i)=>{const b=P[(i+1)%P.length];A+=p[0]*b[1]-b[0]*p[1]});inset.s=A>0?-1:1;
  x.save();trace(x,P);x.closePath();x.clip();x.fillStyle=felt;x.fillRect(0,0,q.w,q.h);
  for(let i=0;i<q.w*q.h/55;i++){x.fillStyle=rnd(i)>.5?'rgba(255,255,255,.35)':'rgba(120,70,70,.10)';const X=rnd(i+.3)*q.w,Y=rnd(i+.7)*q.h;x.fillRect(X,Y,1+rnd(i+.1)*5,1.3)}
  x.restore();x.strokeStyle='rgba(120,60,70,.35)';x.lineWidth=2;trace(x,P);x.closePath();x.stroke();
  c.seam=inset(P,11);
  x.save();x.shadowColor='rgba(70,20,35,.45)';x.shadowBlur=7;x.shadowOffsetY=3;x.drawImage(IMG[k],0,0);x.restore();if(k=='tshirt')for(const[a,b,s,o]of[[452,462,6.6,'#d4496f'],[668,1062,6.8,'#e9899c'],[1070,905,7,'#d4496f'],[1310,975,4.6,'#e2b04a']])heart(x,a,b,s,o);return cache[key]=c}
export function heart(x,cx,cy,s,c){x.save();x.translate(cx,cy);x.rotate(-.1);const P=[];for(let a=0;a<=TAU;a+=.05)P.push([16*Math.sin(a)**3*s,-(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))*s]);x.shadowColor='rgba(50,10,25,.5)';x.shadowBlur=12;x.shadowOffsetY=5;x.fillStyle=c;x.beginPath();P.forEach(p=>x.lineTo(...p));x.fill();x.shadowColor='transparent';dashes(x,P.map(p=>[p[0]*.82,p[1]*.82]),{w:4.5,len:14,gap:9,c:['#c99','#fff','#fff']});x.restore()}
// ---------- woven label ----------
export function label(text,o={}){const key='L'+text+JSON.stringify(o);if(cache[key])return cache[key];const size=o.size||74,t=mk(9,9).getContext('2d');t.font=`${o.wt||400} ${size}px ${o.font||'Yeseva'}`;const tw=t.measureText(text).width,w=Math.ceil(tw+size*1.5),h=Math.ceil(size*1.75),c=mk(w,h),x=c.getContext('2d');
  x.fillStyle=o.bg||'#fffaf3';x.beginPath();x.roundRect(0,0,w,h,8);x.fill();x.save();x.clip();for(let j=0;j<h;j+=3){x.fillStyle='rgba(120,60,70,.07)';x.fillRect(0,j,w,1)}for(let i=0;i<w;i+=3){x.fillStyle='rgba(255,255,255,.10)';x.fillRect(i,0,1,h)}x.restore();
  const m=11;dashes(x,[[m,m],[w-m,m],[w-m,h-m],[m,h-m],[m,m]],{w:4,len:13,gap:8,c:o.st});
  x.font=t.font;x.fillStyle=o.fg||'#7a1f3d';x.textAlign='center';x.textBaseline='alphabetic';x.fillText(text,w/2,h/2+size*.34);return cache[key]=c}
// ---------- 3D props (scrunchie, needle, button) ----------
export const gl=new THREE.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});gl.setSize(W,H);gl.toneMapping=THREE.ACESFilmicToneMapping;gl.toneMappingExposure=1.15;
const cam=new THREE.PerspectiveCamera(30,W/H,1,200);cam.position.z=36;
const env=(()=>{const s=new THREE.Scene();const b=(c,i,p,z)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(...z),new THREE.MeshBasicMaterial({color:new THREE.Color(c).multiplyScalar(i),side:2}));m.position.set(...p);m.lookAt(0,0,0);s.add(m)};s.background=new THREE.Color('#8a5b64');b('#fff',9,[-6,8,6],[7,5]);b('#ffd9df',4,[8,2,5],[4,9]);b('#fff1d8',3,[0,-8,4],[9,3]);b('#fff',6,[0,9,-3],[10,2]);return new THREE.PMREMGenerator(gl).fromScene(s,.03).texture})();
let ck;const crinkle=()=>{if(ck)return ck;const c=mk(2048,512),x=c.getContext('2d');x.fillStyle='#808080';x.fillRect(0,0,2048,512);for(let i=0;i<1500;i++){const X=rnd(i)*2048,Y=rnd(i+.5)*512,l=60+rnd(i+.2)*260;x.strokeStyle=rnd(i+.9)>.5?'rgba(255,255,255,.16)':'rgba(0,0,0,.18)';x.lineWidth=2+rnd(i+.4)*9;x.beginPath();x.moveTo(X,Y);x.quadraticCurveTo(X+(rnd(i+.6)-.5)*60,Y+l/2,X+(rnd(i+.7)-.5)*40,Y+l);x.stroke()}const d=x.getImageData(0,0,2048,512);for(let i=0;i<d.data.length;i+=4){const p=i/4,n=((p%2048>>1)+(p/2048>>1))%2?9:-9;d.data[i]+=n;d.data[i+1]+=n;d.data[i+2]+=n}x.putImageData(d,0,0);ck=new THREE.CanvasTexture(c);ck.wrapS=ck.wrapT=THREE.RepeatWrapping;ck.repeat.set(2,1);ck.anisotropy=4;return ck};
let sg;const scrG=()=>{if(sg)return sg;const g=new THREE.TorusGeometry(1.15,.56,40,240),p=g.attributes.position,v=new THREE.Vector3();
  for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);const a=Math.atan2(v.y,v.x),cx=Math.cos(a)*1.15,cy=Math.sin(a)*1.15;const d=new THREE.Vector3(v.x-cx,v.y-cy,v.z),b=Math.atan2(d.z,d.x*Math.cos(a)+d.y*Math.sin(a));
    const aw=a+.16*Math.sin(a*3+1)+.09*Math.sin(a*7),tw=b*.55*Math.sin(a*2+.6);const ru=.13*Math.sin(aw*9+tw*2)+.10*Math.sin(aw*14-tw*3+1.3)+.045*Math.sin(aw*31+b*1.7+2*Math.sin(a*4))+.10*Math.sin(a*4+b*1.3)+.06*Math.sin(a*6-b*2);d.multiplyScalar(.98+ru*1.5);p.setXYZ(i,cx+d.x,cy+d.y,d.z)}
  g.computeVertexNormals();return sg=g};
export function props(list){const s=new THREE.Scene();s.environment=env;const L=new THREE.DirectionalLight('#fff4ea',2.6);L.position.set(-6,10,12);s.add(L);
  for(const o of list){let m=o.k=='scr'&&0;if(o.k=='scr')m=new THREE.Mesh(scrG(),new THREE.MeshPhysicalMaterial({color:o.c||'#0f4a2c',roughness:.86,bumpMap:crinkle(),bumpScale:2.2,envMapIntensity:.75,sheen:1,sheenRoughness:.5,sheenColor:new THREE.Color(o.c||'#0f4a2c').multiplyScalar(2.5)}));
    if(o.k=='needle'){const g=new THREE.Group(),mt=new THREE.MeshStandardMaterial({color:'#ffffff',metalness:.75,roughness:.2});
      const prof=[[0,0],[.05,.5],[.16,2],[.23,5],[.25,9],[.25,11.5]].map(p=>new THREE.Vector2(...p));g.add(new THREE.Mesh(new THREE.LatheGeometry(prof,40),mt));
      const sh=new THREE.Shape();sh.moveTo(-.25,0);sh.bezierCurveTo(-.42,.8,-.42,2.4,-.2,3);sh.quadraticCurveTo(0,3.3,.2,3);sh.bezierCurveTo(.42,2.4,.42,.8,.25,0);const ho=new THREE.Path();ho.absellipse(0,1.65,.15,.95,0,TAU);sh.holes.push(ho);const e=new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:.22,bevelSize:.07,bevelThickness:.1,bevelSegments:5,curveSegments:30}),mt);e.position.set(0,11.4,-.11);g.add(e);m=g}
    if(o.k=='btn'){const g=new THREE.Group(),mt=new THREE.MeshPhysicalMaterial({color:o.c||'#fff',roughness:.22,clearcoat:1,iridescence:.5});const sh=new THREE.Shape();sh.absarc(0,0,1,0,TAU);for(const[a,b]of[[1,1],[-1,1],[1,-1],[-1,-1]]){const h=new THREE.Path();h.absarc(a*.25,b*.25,.12,0,TAU);sh.holes.push(h)}g.add(new THREE.Mesh(new THREE.ExtrudeGeometry(sh,{depth:.16,bevelSize:.08,bevelThickness:.08,bevelSegments:6,curveSegments:60}),mt));const r=new THREE.Mesh(new THREE.TorusGeometry(.86,.12,20,80),mt);r.position.z=.24;g.add(r);m=g}
    m.position.set(...o.p);m.rotation.set(...(o.r||[0,0,0]));m.scale.setScalar(o.s||1);s.add(m)}
  gl.setClearColor(0,0);gl.render(s,cam);return gl.domElement}
export function proj(p){const v=new THREE.Vector3(...p).project(cam);return[(v.x+1)/2*W,(1-v.y)/2*H]}
