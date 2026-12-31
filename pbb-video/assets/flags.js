// Flags drawn on a canvas, shared by film.js and room.js. FLAG(ctx, code, w, h)
window.FLAG=(x,c,w,h)=>{const R=(f,a,b,d,e)=>{x.fillStyle=f;x.fillRect(a*w,b*h,d*w,e*h);},P=(f,p)=>{x.fillStyle=f;x.beginPath();p.forEach(([a,b],i)=>x[i?"lineTo":"moveTo"](a*w,b*h));x.closePath();x.fill();},
 star=(f,cx,cy,r,rot=0)=>{x.fillStyle=f;x.beginPath();for(let i=0;i<10;i++){const a=rot-Math.PI/2+i*Math.PI/5,q=i%2?r*.382:r;x[i?"lineTo":"moveTo"](cx*w+Math.cos(a)*q*h,cy*h+Math.sin(a)*q*h);}x.closePath();x.fill();},
 line=(f,lw,a,b,d,e)=>{x.strokeStyle=f;x.lineWidth=lw*h;x.beginPath();x.moveTo(a*w,b*h);x.lineTo(d*w,e*h);x.stroke();};
 x.save();x.beginPath();x.rect(0,0,w,h);x.clip();
 if(c=="us"){for(let i=0;i<13;i++)R(i%2?"#fff":"#b22234",0,i/13,1,1/13+.002);R("#3c3b6e",0,0,.4,7/13);for(let r=0;r<9;r++)for(let k=0;k<(r%2?5:6);k++)star("#fff",.4*(k*2+1+(r%2))/12,(r+1)*.0538,.03);}
 if(c=="gb"){R("#012169",0,0,1,1);for(const[a,b,d,e]of[[0,0,1,1],[1,0,0,1]])line("#fff",.2,a,b,d,e);x.save();x.beginPath();[[0,0,.5,0,.5,.5],[.5,.5,1,.5,1,1],[0,1,.5,1,.5,.5],[.5,.5,1,.5,1,0]].forEach(()=>0);x.restore();const o=.033;for(const[a,b,d,e,k]of[[0,0,.5,.5,1],[.5,.5,1,1,-1],[0,1,.5,.5,1],[.5,.5,1,0,-1]]){const s=k*o*(b<e?1:1);line("#c8102e",.067,a,b+s,d,e+s);}R("#fff",0,1/3,1,1/3);R("#fff",.4,0,.2,1);R("#c8102e",0,.4,1,.2);R("#c8102e",.44,0,.12,1);}
 if(c=="fr"){R("#0b2a6b",0,0,.334,1);R("#fff",.333,0,.334,1);R("#d4202c",.666,0,.334,1);}
 if(c=="ru"){R("#fff",0,0,1,.334);R("#0b39a6",0,.333,1,.334);R("#d52b1e",0,.666,1,.334);}
 if(c=="cn"){R("#de2910",0,0,1,1);star("#ffde00",.167,.25,.15);[[.333,.1,.4],[.4,.2,.9],[.4,.35,0],[.333,.45,.5]].forEach(([a,b,r])=>star("#ffde00",a,b,.05,r));}
 if(c=="il"){R("#fff",0,0,1,1);R("#0038b8",0,.09,1,.16);R("#0038b8",0,.75,1,.16);x.strokeStyle="#0038b8";x.lineWidth=h*.03;for(const s of[1,-1]){x.beginPath();for(let i=0;i<3;i++){const a=-Math.PI/2*s+i*Math.PI*2/3;x[i?"lineTo":"moveTo"](w/2+Math.cos(a)*h*.17,h/2+Math.sin(a)*h*.17);}x.closePath();x.stroke();}}
 if(c=="cr"){R("#002b7f",0,0,1,1);R("#fff",0,1/6,1,4/6);R("#ce1126",0,2/6,1,2/6);}
 if(c=="ae"){R("#00732f",0,0,1,.334);R("#fff",0,.333,1,.334);R("#000",0,.666,1,.334);R("#e0001b",0,0,.25,1);}
 if(c=="gy"){R("#009e49",0,0,1,1);P("#fff",[[0,0],[1,.5],[0,1]]);P("#fcd116",[[0,.04],[.95,.5],[0,.96]]);P("#000",[[0,0],[.5,.5],[0,1]]);P("#ce1126",[[0,.06],[.45,.5],[0,.94]]);}
 x.restore();};
