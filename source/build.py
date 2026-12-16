"""Builds the Math Practice app: an artifact page and an installable web-app folder."""
import json, pathlib, re
from PIL import Image, ImageDraw

SRC = pathlib.Path("/home/user/build/src.html").read_text()
OUT = pathlib.Path("/mnt/project-files/math-app")
PWA = OUT / "pwa"
(PWA / "icons").mkdir(parents=True, exist_ok=True)
VERSION = "v1"

# 1) Artifact page: no manifest, icons or service worker (the artifact frame refuses them).
art = re.sub(r"<!--PWA-->.*?<!--/PWA-->\n", "", SRC, flags=re.S).replace("/*PWA-JS*/\n", "")
pathlib.Path("/home/user/build/artifact.html").write_text(art)
(OUT / "artifact-index.html").write_text(art)

# 2) Installable web app (host the pwa folder on any HTTPS static host).
sw_reg = (
    "if('serviceWorker' in navigator){window.addEventListener('load',()=>{"
    "navigator.serviceWorker.register('sw.js').catch(()=>{})})}\n"
)
pwa_html = SRC.replace("<!--PWA-->\n", "").replace("<!--/PWA-->\n", "").replace("/*PWA-JS*/\n", sw_reg)
(PWA / "index.html").write_text(pwa_html)

manifest = {
    "name": "Math Practice",
    "short_name": "Math",
    "description": "Adding and times tables practice for kids.",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#FFF7EC",
    "theme_color": "#FF7A3D",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
        {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
(PWA / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2))

sw = f"""// Offline cache for Math Practice. Bump VERSION when files change.
const VERSION = 'math-practice-{VERSION}';
const CORE = ['./', 'index.html', 'manifest.webmanifest',
  'icons/icon-180.png', 'icons/icon-192.png', 'icons/icon-512.png'];
self.addEventListener('install', e => {{
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
}});
self.addEventListener('activate', e => {{
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
}});
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  const font = /fonts\\.(googleapis|gstatic)\\.com$/.test(url.hostname);
  if (url.origin !== location.origin && !font) return;
  e.respondWith(caches.match(e.request, {{ignoreSearch: url.origin === location.origin}}).then(hit => {{
    const net = fetch(e.request).then(res => {{
      if (res && (res.ok || res.type === 'opaque')) {{
        const copy = res.clone();
        caches.open(VERSION).then(c => c.put(e.request, copy));
      }}
      return res;
    }}).catch(() => hit || caches.match('index.html'));
    return hit || net;
  }}));
}});
"""
(PWA / "sw.js").write_text(sw)

# 3) Icons: orange top-left with a plus, blue bottom-right with a times sign.
def icon(size, pad=0.0):
    S = 1024
    im = Image.new("RGB", (S, S), "#FF7A3D")
    d = ImageDraw.Draw(im)
    d.polygon([(S, 0), (S, S), (0, S)], fill="#4C7DFF")
    inner = 1 - 2 * pad
    def plus(cx, cy, L, W):
        d.rounded_rectangle([cx - L / 2, cy - W / 2, cx + L / 2, cy + W / 2], radius=W / 2, fill="white")
        d.rounded_rectangle([cx - W / 2, cy - L / 2, cx + W / 2, cy + L / 2], radius=W / 2, fill="white")
    L, W = 300 * inner, 92 * inner
    c1 = S * (pad + inner * 0.31)
    c2 = S * (pad + inner * 0.69)
    plus(c1, c1, L, W)
    # times sign: draw a plus on its own layer, rotate 45 degrees, paste
    lay = Image.new("L", (S, S), 0)
    ld = ImageDraw.Draw(lay)
    ld.rounded_rectangle([S / 2 - L / 2, S / 2 - W / 2, S / 2 + L / 2, S / 2 + W / 2], radius=W / 2, fill=255)
    ld.rounded_rectangle([S / 2 - W / 2, S / 2 - L / 2, S / 2 + W / 2, S / 2 + L / 2], radius=W / 2, fill=255)
    lay = lay.rotate(45, resample=Image.BICUBIC)
    off = int(c2 - S / 2)
    im.paste(Image.new("RGB", (S, S), "white"), (off, off), lay)
    return im.resize((size, size), Image.LANCZOS)

icon(180).save(PWA / "icons/icon-180.png")
icon(192).save(PWA / "icons/icon-192.png")
icon(512).save(PWA / "icons/icon-512.png")
icon(512, pad=0.1).save(PWA / "icons/icon-maskable-512.png")
print("built", len(art), len(pwa_html))
