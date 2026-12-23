#!/usr/bin/env python3
"""Contact sheet of index.html at given times: tools/sheet.py out.jpg cols t1 t2 ...  (3 browsers in parallel)"""
import subprocess,sys,tempfile,os
out,cols,ts=sys.argv[1],int(sys.argv[2]),sys.argv[3:]; d=tempfile.mkdtemp(); R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=[subprocess.Popen(['node',R+'/tools/stills.cjs',d+'/s']+ts[i::3]) for i in range(3) if ts[i::3]]; [p.wait() for p in P]
W,H=1080//3,1920//3; a=sum([['-i',f'{d}/s-{t}.jpg'] for t in ts],[]); n=len(ts)
fc=''.join(f'[{i}]scale={W}:{H}[a{i}];' for i in range(n))+''.join(f'[a{i}]' for i in range(n))+f'xstack=inputs={n}:layout='+'|'.join(f'{i%cols*W}_{i//cols*H}' for i in range(n))+':fill=black'
subprocess.run(['ffmpeg','-v','error','-y',*a,'-filter_complex',fc,out],check=True)
