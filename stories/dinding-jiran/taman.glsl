// Malaysian terrace-house taman for "Dinding Jiran".
// Custom materials 80+ reach paint() with col = ink * light + .067 * grit; the light term is recovered
// and multiplied by our own albedo. The terrain (k 20) is recoloured into concrete, grass and road.
void deform(inout vec3 P,inout vec3 N){}
vec3 lightOf(vec3 col,float grit){return max(col-.067*grit,0.)/ink;}

// running-bond bricks: x along the wall face, y up. Returns (mortar 0..1, brick id hash)
vec2 bond(vec2 q){
    float row=floor(q.y/.2);
    vec2 c=vec2(q.x/.46+.5*mod(row,2.),q.y/.2);
    vec2 f=fract(c);
    float jy=smoothstep(.10,.0,min(f.y,1.-f.y));
    float jx=smoothstep(.05,.0,min(f.x,1.-f.x));
    return vec2(max(jx,jy),hash(floor(c)));
}

vec3 albedo(int k,vec3 P,vec3 n,float grit){
    if(k==110||k==115){                                                  // raw brick, mortar oozing out
        vec2 q=vec2(P.z,P.y);
        vec2 b=bond(q);
        vec3 brick=mix(vec3(.56,.20,.12),vec3(.78,.34,.20),b.y)*(.9+.2*grit);
        vec3 mortar=vec3(.62,.60,.56);
        vec3 c=mix(brick,mortar,b.x);
        // blobs of mortar squeezed out of the joints
        float ooze=smoothstep(.62,.8,noise(q*vec2(2.2,9.)))*b.x;
        c=mix(c,vec3(.74,.72,.68),ooze);
        // cement drips running down from the joints
        float col_=floor(q.x*2.3);
        float h=hash(vec2(col_,3.));
        float x=abs(fract(q.x*2.3)-.5);
        float top=6.+3.*hash(vec2(col_,9.));
        float len=1.2+2.6*hash(vec2(col_,5.));
        float drip=step(.55,h)*smoothstep(.10,.03,x)*step(top-len,P.y)*step(P.y,top);
        c=mix(c,vec3(.80,.78,.74),drip*.9);
        return c;
    }
    if(k==111)return vec3(.47,.51,.57)+.02*grit;                         // smooth grey paint (neighbour)
    if(k==112)return vec3(.78,.75,.69)+.04*grit;                         // fresh cement plaster
    if(k==113)return vec3(.98,.90,.76);                                  // Kak Ros: cream house
    if(k==114)return vec3(.70,.86,.80);                                  // mint house
    if(k==116)return vec3(.72,.82,.94);                                  // pale blue house
    if(k==117)return vec3(.98,.78,.66);                                  // peach house
    if(k==118){                                                          // grey roof tiles
        float row=fract(P.y*3.2+P.z*.0);
        return mix(vec3(.24,.25,.29),vec3(.38,.39,.44),smoothstep(.1,.7,row));
    }
    if(k==119)return vec3(.10,.10,.12);                                  // window grilles, gates
    if(k==120)return vec3(.97,.93,.84);                                  // kitchen wall, inside
    if(k==121){                                                          // floor tiles
        vec2 t=abs(fract(P.xz*.8)-.5);
        return mix(vec3(.80,.78,.74),vec3(.55,.52,.48),step(.47,max(t.x,t.y)));
    }
    if(k==124)return mix(vec3(.85,.12,.50),vec3(1.,.35,.70),grit);       // bougainvillea
    if(k==125)return vec3(.18,.48,.16)+.06*grit;                         // leaves
    if(k==126)return vec3(.66,.32,.18);                                  // clay pot
    if(k==127){                                                          // moss
        float f=noise(P.xy*9.+P.zy*9.);
        return mix(vec3(.10,.26,.08),vec3(.32,.50,.14),f);
    }
    if(k==128)return vec3(.80,.74,.58);                                  // damp stain
    if(k==129)return vec3(1.,.97,.90);                                   // peeling paint flakes
    if(k==132)return vec3(.16,.36,.72);                                  // lorry cab
    if(k==133)return vec3(.40,.41,.43);                                  // lorry bed, wheels hub
    if(k==134)return vec3(.88,.14,.14);                                  // red plastic
    if(k==135)return vec3(.42,.27,.15);                                  // kuaci
    if(k==136){                                                          // curtain with small flowers
        float d=length(fract(P.xy*3.)-.5);
        return mix(vec3(.78,.88,.98),vec3(.95,.55,.70),smoothstep(.16,.1,d));
    }
    if(k==137)return vec3(.45,.27,.14);                                  // wooden door, table
    if(k==138)return vec3(.08,.08,.09);                                  // tyres
    if(k==139)return vec3(.95,.70,.10);                                  // yellow helmet, can
    if(k==140)return vec3(.25,.62,.82);                                  // watering can
    if(k==141)return vec3(.42,.42,.44);                                  // rebar, rusty steel
    if(k==142){                                                          // mural: big flowers and a sun
        vec2 q=vec2(P.z,P.y);
        float a=atan(q.y-6.5,q.x+12.5);
        float r=length(q-vec2(-12.5,6.5));
        vec3 c=mix(vec3(.28,.70,.95),vec3(.55,.85,1.),q.y/9.);
        c=mix(c,vec3(1.,.80,.18),smoothstep(1.25,1.15,r));
        c=mix(c,vec3(1.,.65,.10),smoothstep(.06,0.,abs(r-1.6-.25*sin(a*12.)))*.9);
        for(int i=0;i<4;i++){
            vec2 f=vec2(-17.0+1.1*float(i),1.8+.9*mod(float(i),2.));
            float rr=length(q-f);
            float pet=.75+.25*sin(atan(q.y-f.y,q.x-f.x)*5.);
            c=mix(c,vec3(.18,.55,.20),smoothstep(.07,0.,abs(q.x-f.x))*step(q.y,f.y));
            c=mix(c,i==1?vec3(.98,.35,.55):i==2?vec3(1.,.55,.15):vec3(.85,.25,.75),smoothstep(.75*pet,.68*pet,rr));
            c=mix(c,vec3(1.,.92,.35),smoothstep(.25,.2,rr));
        }
        c=mix(c,vec3(.30,.70,.25),smoothstep(.9,.7,q.y));
        return c;
    }
    if(k==143)return mix(vec3(.93,.55,.68),vec3(.98,.66,.77),grit);     // pink tudung
    if(k==86)return vec3(1.05,1.04,1.0);                                 // white trim, columns
    if(k==90)return vec3(.09,.08,.08);                                   // dark
    if(k==92)return vec3(.35,.36,.40);                                   // iron
    if(k==95){                                                           // window glass
        return vec3(.12,.18,.26)+.25*smoothstep(.2,.9,fract((P.x+P.y+P.z)*.5));
    }
    return vec3(1.,0.,1.);
}

void paint0(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k==100||k==103||k==99){                                           // lamps, phone screen
        vec3 c=k==100?vec3(1.6,1.15,.55):k==99?vec3(1.25,1.2,1.05):vec3(.75,.95,1.35);
        col=c;
        return;
    }
    if(k>=80){
        col=albedo(k,P,n,grit)*lightOf(col,grit)+.02*grit;
        if(k==111||k==134){                                              // a little sheen
            vec3 Vw=normalize(eye-P);
            col+=.18*pow(sat(dot(reflect(-light,n),Vw)),30.)*(1.-.7*storm);
        }
        if(k==110||k==115)col*=1.-.30*storm*(1.-n.y);                    // wet bricks go darker
        else col*=1.-.15*storm;
        return;
    }
    if(k==20){
        float b=dot(col,vec3(.3,.5,.2));
        float lit=smoothstep(.30,1.02,b);
        vec3 conc=mix(vec3(.30,.30,.31),vec3(.74,.73,.70),lit)*(.94+.08*noise(P.xz*.6));
        vec3 c=conc;
        // asphalt road in front
        if(P.z>16.5&&P.z<26.)c=mix(vec3(.12,.12,.14),vec3(.33,.33,.35),lit);
        // back lane
        if(P.z<-18.5)c=mix(vec3(.20,.19,.18),vec3(.52,.50,.47),lit);
        // lawns: Kak Ros's back yard, front lawns
        float g=0.;
        if(P.x>-8.8&&P.x<-.1&&P.z>-18.&&P.z<-13.2)g=1.;
        if(P.z>9.5&&P.z<15.5&&mod(P.x+9.,9.)>5.5)g=1.;
        vec3 grass=mix(vec3(.10,.24,.10),mix(vec3(.34,.60,.20),vec3(.46,.68,.24),noise(P.xz*.5)),lit);
        c=mix(c,grass,g);
        // wet: darker, with puddle sheen
        c*=1.-.35*storm;
        float pud=smoothstep(.55,.7,noise(P.xz*.25))*storm;
        vec3 Vw=normalize(eye-P);
        c=mix(c,sky(reflect(-Vw,vec3(0.,1.,0.)))*.55,pud*.6*(1.-g));
        col=c;
    }
}

// the kitchen interior gets a soft fill (bounce light), warmer once the ceiling light is on
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    paint0(col,k,P,n,nl,a,grit);
    if(k==100||k==99||k==103)return;
    float kin=step(-9.,P.x)*step(P.x,-.2)*step(-13.05,P.z)*step(P.z,-7.9)*step(P.y,4.35);
    if(kin>0.){
        float lamp=smoothstep(43.25,43.45,sec);
        col*=(1.6+.8*storm+.2*lamp)*vec3(1.08,1.0,.86);
        col+=lamp*vec3(.05,.04,.02);
    }
}
