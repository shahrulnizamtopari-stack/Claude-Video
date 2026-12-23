"""Head crops (square, dark-blue backing) from the cut-outs in umno-keluar-video."""
from PIL import Image
import os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for n in ("anwar","zahid"):
    im=Image.open(f"{R}/umno-keluar-video/assets/photos/{n}-cut.png").convert("RGBA")
    im=im.crop(im.getbbox()); s=min(im.width,im.height,int(im.width*.86)); x=(im.width-s)//2
    im=im.crop((x,0,x+s,s)).resize((560,560),Image.LANCZOS)
    bg=Image.new("RGBA",(640,640),"#1d2948"); bg.alpha_composite(im,(40,80))
    bg.convert("RGB").save(f"{R}/pru16-video/assets/photos/{n}-sq.jpg",quality=90)
