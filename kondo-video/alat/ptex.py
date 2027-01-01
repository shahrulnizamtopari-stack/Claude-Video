import json,sys,glob,os
from PIL import Image
src,out,dst=sys.argv[1:4]; big={'sofa_03','potted_plant_01','potted_plant_02','dining_chair_02','covered_car','ornate_mirror_01'}; os.makedirs(dst,exist_ok=True); tot=0
for n in sys.argv[4:]:
    j=json.load(open(f'{out}/{n}.json')); T={os.path.basename(p):p for p in glob.glob(f'{src}/{n}/**/*.*',recursive=True)}; s=1024 if n in big else 512
    for p in j['parts']:
        al=p['alpha']!='OPAQUE'
        for k in('map','nor','arm'):
            if not p[k]: continue
            b,e=os.path.splitext(p[k]); q=b.replace('_1k','')+('.png' if al and k=='map' else '.jpg'); im=Image.open(T[p[k]])
            if al and k=='map':
                a=next((T[x] for x in T if 'alpha' in x or 'opacity' in x or '_mask' in x),None); im=im.convert('RGBA')
                if a and im.getextrema()[3][0]==255: im.putalpha(Image.open(a).convert('L').resize(im.size))
            else: im=im.convert('RGB')
            im=im.resize((s,s),Image.LANCZOS); im.save(f'{dst}/{q}',**({} if q.endswith('png') else dict(quality=86))); p[k]=q
    json.dump(j,open(f'{dst}/{n}.json','w')); open(f'{dst}/{n}.bin','wb').write(open(f'{out}/{n}.bin','rb').read())
print(sum(os.path.getsize(f) for f in glob.glob(dst+'/*'))/1e6,'MB')
