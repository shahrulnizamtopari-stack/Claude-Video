#!/usr/bin/env python3
"""Cover (1080x1920 JPG) for kuiz-malaysia-video: the arch path world + big title. Run: python3 tools/make_cover.py (needs node + playwright)"""
import os, sys, runpy
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv; sys.argv = ["build.py"]
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    B = runpy.run_path(os.path.join(ROOT, "tools", "build.py"))  # also rebuilds the project (idempotent)
sys.argv = _argv

defs, far, mid, near = B["bg_path"](1)
boy = B["person_back"](540, 1760, 1.05)
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;background:#1d2a33;font-family:Inter,sans-serif}}
svg{{position:absolute;left:0;top:0}}
.shade{{position:absolute;left:0;right:0;top:0;height:1100px;background:linear-gradient(to bottom,rgba(8,8,14,.88),rgba(8,8,14,.55) 60%,rgba(8,8,14,0))}}
.pill{{position:absolute;left:0;right:0;top:300px;text-align:center}}
.pill span{{display:inline-block;padding:14px 34px;border-radius:44px;background:#ff9a2e;color:#1a1208;font:900 40px Inter;letter-spacing:6px}}
.t{{position:absolute;left:50px;right:50px;top:400px;text-align:center;color:#fff;font:900 140px/.98 Inter;letter-spacing:-3px;
  text-shadow:0 8px 0 rgba(0,0,0,.4),0 0 50px rgba(0,0,0,.7)}}
.t b{{color:#ffb85c}}
.s{{position:absolute;left:60px;right:60px;top:1000px;text-align:center;color:#fff;font:800 54px/1.2 Inter;text-shadow:0 4px 20px rgba(0,0,0,.9)}}
.s u{{text-decoration-color:#ff9a2e;text-decoration-thickness:7px;text-underline-offset:8px;color:#ffb85c}}
.bub{{position:absolute;left:640px;top:1230px;width:250px;height:156px;border-radius:36px;background:#fff;color:#1a1208;font:900 88px/156px Inter;
  text-align:center;box-shadow:0 18px 50px rgba(0,0,0,.45);transform:rotate(6deg)}}
.bub i{{position:absolute;left:34px;bottom:-28px;border-left:24px solid transparent;border-right:24px solid transparent;border-top:36px solid #fff}}
.mark{{position:absolute;left:0;right:0;top:96px;text-align:center}}.mark img{{width:186px;height:auto}}
</style></head><body>
<svg viewBox="0 0 1080 1920" width="1080" height="1920"><defs>{defs}</defs>
<g transform="translate(540 1080) scale(1.08) translate(-540 -900)">{far}{mid}{near}</g>{boy}</svg>
<div class="shade"></div>
<div class="mark"><img src="../assets/animoro-logo.png"></div>
<div class="pill"><span>KUIZ 7 LEVEL</span></div>
<div class="t">KAU KENAL<br><b>BADAN</b><br><b>SENDIRI?</b></div>
<div class="s">Ramai tersangkut kat <u>soalan 4</u></div>
<div class="bub">?/7<i></i></div>
</body></html>"""
out_html = os.path.join(ROOT, "tools", "cover.html")
open(out_html, "w").write(html)
JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+process.argv[1]);await p.waitForTimeout(300);await p.screenshot({path:process.argv[2],type:'jpeg',quality:92});await b.close();})();"""
subprocess.run(["node", "-e", JS, out_html, os.path.join(ROOT, "cover.jpg")], check=True)
print("cover.jpg")
