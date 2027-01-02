import sys,glob
from PIL import Image,ImageDraw
fs=sorted(glob.glob(sys.argv[1]+'/s*_[0-9]*.png')); n=int(sys.argv[3]); w=int(sys.argv[4]); h=w*16//9; S=Image.new('RGB',(n*w,-(-len(fs)//n)*h))
for i,f in enumerate(fs): S.paste(Image.open(f).convert('RGB').resize((w,h)),(i%n*w,i//n*h)); ImageDraw.Draw(S).text((i%n*w+6,i//n*h+4),f[-12:-4],fill='yellow')
S.save(sys.argv[2])
