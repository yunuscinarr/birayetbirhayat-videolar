"""Sahne HTML'inden kare üretir. Kullanım: python3 render.py <sahne.html> <çıktı_klasörü> [virgüllü zaman listesi]
Sahne window.ready=true olduğunda window.frame(t) ile JPEG dataURL döndürmeli (bkz. ornek-sahne.html). Zaman listesi yoksa DUR*30 kare."""
import base64, sys, os
from playwright.sync_api import sync_playwright
scene = os.path.abspath(sys.argv[1]); out = sys.argv[2]
times = [float(t) for t in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
os.makedirs(out, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--allow-file-access-from-files"])
    p = b.new_page(viewport={"width": 1080, "height": 1920})
    p.goto("file://" + scene)
    p.wait_for_function("window.ready===true", timeout=20000)
    if times is None:
        dur = p.evaluate("typeof DUR!=='undefined'?DUR:10"); times = [i / 30 for i in range(int(round(dur * 30)))]
    for n, t in enumerate(times):
        d = p.evaluate(f"window.frame({t})")
        open(f"{out}/f{n:04d}.jpg", "wb").write(base64.b64decode(d.split(",", 1)[1]))
    b.close()
print("done", len(times))
