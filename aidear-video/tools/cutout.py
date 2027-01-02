"""cutout.py model.onnx name... : people cutouts (alpha only, pixels of the people untouched)"""
import sys,time,numpy as np,onnxruntime as ort
from PIL import Image
o=ort.SessionOptions();o.intra_op_num_threads=4
s=ort.InferenceSession(sys.argv[1],o,providers=['CPUExecutionProvider']);n=s.get_inputs()[0].name
for k in sys.argv[2:]:
    t=time.time();im=Image.open(f'assets/photos/{k}.jpg').convert('RGB')
    x=np.asarray(im.resize((1024,1024),Image.LANCZOS),np.float32)/255
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    m=s.run(None,{n:x})[0].squeeze();m=1/(1+np.exp(-m))
    a=Image.fromarray((m*255).astype('uint8')).resize(im.size,Image.LANCZOS)
    im.putalpha(a);im.save(f'assets/cut/{k}.png');print(k,round(time.time()-t,1),flush=True)
