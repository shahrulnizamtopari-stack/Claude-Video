"""List Mixkit free stock videos for a search slug: python3 tools/mixkit_search.py traffic-jam [more-slugs]"""
import re, sys, urllib.request, html
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
for slug in sys.argv[1:]:
    url = f"https://mixkit.co/free-stock-video/{slug}/"
    try:
        page = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read().decode()
    except Exception as e:
        print(f"== {slug}: {e}"); continue
    print(f"== {slug}")
    seen = set()
    for m in re.finditer(r'href="/free-stock-video/([a-z0-9-]+)-(\d+)/"', page):
        title, vid = m.group(1), m.group(2)
        if vid in seen: continue
        seen.add(vid)
        print(f"  {vid}\t{title}")
