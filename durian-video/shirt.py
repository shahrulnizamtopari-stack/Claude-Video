"""Replaces the software logo on the shirt picture with the page name -> assets/shirt.png"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
im=Image.open('assets/packs/clothes/male_casualsuit02/male_casualsuit02_diffuse.png').convert('RGB'); k=2048/900
box=[int(v*k) for v in(442,92,566,214)]; w,h=box[2]-box[0],box[3]-box[1]; src=im.crop((box[0],int(218*k),box[0]+w,int(218*k)+h)).transpose(Image.FLIP_TOP_BOTTOM)
m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rectangle([14,14,w-14,h-14],fill=255); im.paste(src,box[:2],m.filter(ImageFilter.GaussianBlur(6)))
t=Image.new('RGBA',im.size,0); d=ImageDraw.Draw(t); f=lambda z:ImageFont.truetype('assets/Montserrat-Bold.ttf',z); cx=int(503*k); d.text((cx,int(146*k)),'TAHU',font=f(62),anchor='mm',fill=(238,236,228,235)); d.text((cx,int(173*k)),'DOK?',font=f(62),anchor='mm',fill=(246,135,40,240)); im.paste(t,mask=t); im.save('assets/shirt.png')
