// Tropical kampung palette for the animation engine.
// Custom materials 80-99 reach paint() with col = ink * light + .067 * grit, so the light term is recovered
// and multiplied by our own albedo. The terrain (k 20) is snow-shaded; its brightness picks a grass tone.
void deform(inout vec3 P,inout vec3 N){}
vec3 lightOf(vec3 col,float grit){return max(col-.067*grit,0.)/ink;}

vec3 albedo(int k,vec3 P,vec3 n,float grit){
    if(k==81)return vec3(.30,.16,.09)+.03*grit;                        // dark timber battens, stilts
    if(k==82){                                                           // rusty corrugated zinc
        float rib=.5+.5*sin(P.x*9.+P.z*9.);
        vec3 zinc=mix(vec3(.46,.48,.50),vec3(.62,.64,.66),rib);
        float rust=smoothstep(.45,.75,noise(P.xz*.07+P.y*.05));
        return mix(zinc,vec3(.55,.27,.13)+.06*rib,rust*.75);
    }
    if(k==84){                                                           // palm frond
        float vein=smoothstep(.03,0.,abs(fract(P.x*2.1+P.z*2.1)-.5)-.44);
        return mix(vec3(.13,.42,.12),vec3(.36,.62,.16),.5+.5*grit)+.06*vein;
    }
    if(k==85){                                                           // palm trunk with rings
        float ring=smoothstep(.2,.5,abs(fract(P.y*2.2)-.5));
        return mix(vec3(.33,.27,.21),vec3(.50,.43,.34),ring);
    }
    if(k==86)return vec3(1.1,1.09,1.05);                                   // kopiah, moustache, white paint
    if(k==87||k==88){                                                    // kain pelikat check
        vec2 g=fract(vec2(P.x+P.z,P.y)*3.2);
        float a=step(.5,g.x),b=step(.5,g.y);
        vec3 base=k==87?vec3(.10,.40,.24):vec3(.42,.25,.14);
        vec3 band=k==87?vec3(.18,.58,.36):vec3(.62,.42,.24);
        return mix(base,band,.5*a+.5*b)+.05*step(.92,max(g.x,g.y));
    }
    if(k==89){                                                           // woven straw
        float weave=step(.5,fract(P.x*7.))*.5+step(.5,fract(P.z*7.))*.5;
        return mix(vec3(.80,.62,.30),vec3(.93,.78,.45),weave);
    }
    if(k==90)return vec3(.09,.07,.06);                                   // dark interior, window openings
    if(k==91)return vec3(.62,.38,.20);                                   // hammer handle
    if(k==92)return vec3(.35,.36,.40);                                   // hammer head, iron
    if(k==93)return vec3(.52,.52,.50);                                   // stone footings
    if(k==94)return vec3(.47,.31,.14);                                   // coconut
    return vec3(1.,0.,1.);
}

void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k==83){                                                           // murky teh-tarik river reflecting the sky
        vec2 q=P.xz*vec2(.045,.016)+vec2(0.,-sec*.04);
        float e=.004;
        float h0=noise(q),hx=noise(q+vec2(e,0.)),hz=noise(q+vec2(0.,e));
        vec3 wn=normalize(vec3((h0-hx)*4.,1.,(h0-hz)*4.));
        vec3 Vw=normalize(eye-P);
        float fres=.10+.45*pow(1.-sat(dot(Vw,wn)),3.);
        vec3 refl=sky(reflect(-Vw,wn));
        float murk=noise(P.xz*.05+vec2(0.,sec*.03));
        vec3 body=mix(vec3(.47,.29,.12),vec3(.66,.44,.21),murk)*(.75+.35*sat(nl));
        col=mix(body,refl,fres);
        col+=.5*pow(sat(dot(reflect(-light,wn),Vw)),60.)*vec3(1.,.95,.8);
        return;
    }
    if(k>=80){col=albedo(k,P,n,grit)*lightOf(col,grit)+.02*grit;return;}
    if(k==20){
        float b=dot(col,vec3(.3,.5,.2));
        float lit=smoothstep(.30,1.02,b);
        float pz=noise(P.xz*.035)+.35*grit;
        vec3 grass=mix(vec3(.09,.22,.10),mix(vec3(.36,.62,.20),vec3(.50,.70,.26),pz),lit);
        // paddy fields: bright young rice with dark bunds
        if(P.x>14.&&P.z<-8.){
            vec2 f=abs(fract(vec2(P.x*.11,P.z*.09))-.5);
            grass=mix(vec3(.12,.30,.10),vec3(.55,.80,.28),lit);
            grass+=.04*sin(P.x*8.+P.z*3.);
            if(max(f.x,f.y)>.47)grass=mix(vec3(.18,.14,.08),vec3(.45,.36,.20),lit);
        }
        // red-earth path from the stairs
        float path=abs(P.x-2.5-.6*sin(P.z*.25));
        if(P.z>10.&&path<1.3)grass=mix(grass,mix(vec3(.26,.14,.08),vec3(.66,.40,.22),lit),smoothstep(1.3,.9,path));
        // bare earth around the house
        float yard=length(P.xz*vec2(.11,.13));
        grass=mix(mix(vec3(.24,.16,.09),vec3(.62,.46,.27),lit),grass,smoothstep(.55,.95,yard+.25*noise(P.xz*.2)));
        // muddy banks
        grass=mix(grass,mix(vec3(.20,.14,.09),vec3(.48,.35,.22),lit),smoothstep(-.1,-.7,P.y));
        // distant hills a little bluer
        grass=mix(grass,vec3(.20,.38,.26)*(.6+.5*lit),smoothstep(60.,140.,-P.z));
        col=grass;
    }
}
