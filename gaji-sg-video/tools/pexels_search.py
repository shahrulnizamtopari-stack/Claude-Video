"""Search Pexels videos and list candidates.

python3 tools/pexels_search.py "query" [n] [orientation]
Auth header is injected by the session proxy (no key in code).
"""
import json
import sys
import urllib.parse
import urllib.request

q = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
orient = sys.argv[3] if len(sys.argv) > 3 else "portrait"
url = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode(
    {"query": q, "per_page": n, "orientation": orient, "size": "medium"})
req = urllib.request.Request(url, headers={"Authorization": "proxy-injected", "User-Agent": "gaji-sg-video/1.0"})
d = json.load(urllib.request.urlopen(req, timeout=30))
for v in d.get("videos", []):
    files = sorted([f for f in v["video_files"] if f.get("height")], key=lambda f: f["height"])
    best = next((f for f in files if f["height"] >= 1920), files[-1] if files else None)
    print(f'{v["id"]}\t{v["width"]}x{v["height"]}\t{v["duration"]}s\t{v["url"]}\t{best and best["link"]}\t{v["image"]}')
