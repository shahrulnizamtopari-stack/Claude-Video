// Terrace-house interior for "Dapur Siapa?".
// Custom materials 80+ reach paint() with col = ink * light + .067 * grit; the light term is recovered
// and multiplied by our own albedo. The terrain (k 20) outside is recoloured into a concrete yard.
void deform(inout vec3 P,inout vec3 N){}
vec3 lightOf(vec3 col,float grit){return max(col-.067*grit,0.)/ink;}

vec3 albedo(int k,vec3 P,vec3 n,float grit){
    if(k==145)return vec3(1.,.93,.74);                                   // kitchen wall, butter yellow
    if(k==146){                                                          // white tiles
        vec2 t=abs(fract(vec2(P.x,P.y)*3.2)-.5);
        return mix(vec3(.97,.97,.95),vec3(.70,.74,.76),step(.46,max(t.x,t.y)));
    }
    if(k==147)return vec3(.30,.31,.34)+.08*noise(P.xz*14.);              // granite top
    if(k==148)return vec3(.42,.70,.68);                                  // teal cabinets
    if(k==150)return vec3(.85,.16,.10);                                  // chilli
    if(k==151)return vec3(.98,.72,.10);                                  // turmeric
    if(k==152)return vec3(.55,.33,.16);                                  // cumin
    if(k==153)return vec3(.35,.62,.22);                                  // dried leaves
    if(k==154)return vec3(.96,.95,.92);                                  // salt
    if(k==155)return vec3(.18,.15,.13);                                  // pepper
    if(k==156)return vec3(.95,.38,.42);                                  // jar lids
    if(k==157){                                                          // labels: white with a dark stripe
        return mix(vec3(1.,.99,.95),vec3(.15,.15,.18),smoothstep(.02,.0,abs(fract(P.y*7.15)-.5)-.07));
    }
    if(k==158)return vec3(1.,1.,.97);                                    // rice
    if(k==159)return vec3(.92,.30,.10);                                  // asam pedas
    if(k==162)return mix(vec3(.47,.12,.20),vec3(.58,.18,.27),grit);      // Mak's maroon tudung
    if(k==143)return mix(vec3(.74,.62,.92),vec3(.82,.72,.97),grit);      // Mira's lilac tudung
    if(k==163){                                                          // blanket, checked
        vec2 c=floor(P.xz*1.4);
        return mix(vec3(.30,.45,.75),vec3(.55,.70,.92),mod(c.x+c.y,2.));
    }
    if(k==166)return vec3(.78,.80,.84);                                  // steel
    if(k==167){                                                          // calendar: red header, grid
        if(P.y>3.55)return vec3(.88,.18,.18);
        vec2 g=abs(fract(vec2(P.x*3.5,P.y*3.5))-.5);
        return mix(vec3(1.),vec3(.4),step(.44,max(g.x,g.y)));
    }
    if(k==168)return vec3(1.,1.,.96);                                    // clock face
    if(k==169)return vec3(1.,.90,.35);                                   // sticky note
    if(k==170)return vec3(1.,.78,.25);                                   // gold balance
    if(k==171)return vec3(.80,.86,.98);                                  // bedroom wall
    if(k==172){                                                          // rug with a border
        vec2 q=vec2(P.x-3.4,P.z-.3);
        float b=step(max(abs(q.x)/2.4,abs(q.y)/1.9),.85);
        return mix(vec3(.80,.35,.30),vec3(.95,.80,.55),b);
    }
    if(k==121){                                                          // floor tiles
        vec2 t=abs(fract(P.xz*.6)-.5);
        return mix(vec3(.90,.86,.80),vec3(.62,.58,.52),step(.47,max(t.x,t.y)));
    }
    if(k==137)return vec3(.62,.40,.22);                                  // wood
    if(k==134)return vec3(.88,.16,.14);                                  // red kuali / bag
    if(k==125)return vec3(.18,.50,.18)+.06*grit;                         // plant
    if(k==126)return vec3(.70,.36,.20);                                  // pot
    if(k==86)return vec3(1.05,1.04,1.0);                                 // white
    if(k==90)return vec3(.09,.08,.08);                                   // dark
    if(k==92)return vec3(.35,.36,.40);                                   // iron
    if(k==95){                                                           // window glass
        return vec3(.45,.70,.92)+.25*smoothstep(.2,.9,fract((P.x+P.y+P.z)*.5));
    }
    return vec3(1.,0.,1.);
}

void paint0(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k==100||k==103||k==99){                                           // lamps, phone screen
        vec3 c=k==100?vec3(1.6,1.15,.55):k==99?vec3(1.5,1.25,.8):vec3(.75,.95,1.35);
        col=c;
        return;
    }
    if(k>=80){
        col=albedo(k,P,n,grit)*lightOf(col,grit)+.02*grit;
        if(k==166||k==170||k==147||k==134){                              // a little sheen
            vec3 Vw=normalize(eye-P);
            col+=.25*pow(sat(dot(reflect(-light,n),Vw)),30.);
        }
        return;
    }
    if(k==20){
        float b=dot(col,vec3(.3,.5,.2));
        float lit=smoothstep(.30,1.02,b);
        col=mix(vec3(.30,.30,.31),vec3(.74,.73,.70),lit)*(.94+.08*noise(P.xz*.6));
        if(P.x>8.&&P.x<11.&&P.z>-6.&&P.z<5.)col=mix(vec3(.10,.24,.10),vec3(.40,.64,.22),lit);
    }
}

// a soft fill inside the set, and a colour per beat (time = voiceover seconds)
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    paint0(col,k,P,n,nl,a,grit);
    if(k==100||k==99||k==103)return;
    float inside=step(P.z,5.5)*step(-7.3,P.x)*step(P.x,22.3);
    col*=mix(vec3(1.),vec3(1.12,1.08,1.02),inside);
    float dinner=step(21.62,sec)*step(sec,29.78)+step(31.62,sec)*step(sec,33.26);
    float night=step(34.62,sec)*step(sec,41.66);
    float dawn=step(41.66,sec)*step(sec,48.3);
    col*=mix(vec3(1.),vec3(1.10,.96,.80),dinner);
    col=mix(col,col*vec3(.66,.74,1.0)+vec3(.0,.01,.03),night);
    col=mix(col,col*vec3(1.05,.92,.90)+vec3(.03,.01,.02),dawn);
}
